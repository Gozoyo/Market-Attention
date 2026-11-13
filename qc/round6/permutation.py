from AlgorithmImports import *
from datetime import date, datetime, timedelta
from time import perf_counter
import json
import re
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf
from factor_lib import FACTORS, compute_factors, rank_scores, fundamental_snapshot

# Standalone diagnostic: upload as main.py together with the formal factor_lib.py.
# No orders. Row zero is observed; rows 1..199 use persistent seeded streams.



WINDOWS = {
    "IS": ("2015-01-01", "2019-12-31", "etf"),
    "pre": ("2009-08-01", "2014-12-31", "etf"),
    "S": ("2000-01-01", "2009-12-31", "coarse"),
}


CUTOFF = date(2019, 12, 31)


START_CASH = 10_000_000


SHARE_CLASSES = [("GOOG", "GOOGL"), ("FOX", "FOXA"), ("NWS", "NWSA"), ("UA", "UAA")]


def issuer_key(sym, issuer_ids=None):
    group = {t: i for i, pair in enumerate(SHARE_CLASSES) for t in pair}
    if sym.value in group:
        return ("alias", group[sym.value])
    if issuer_ids and issuer_ids.get(sym):
        return ("company", issuer_ids[sym])
    return ("symbol", sym)


def dedupe(ranked, issuer_ids=None):
    seen, out = set(), []
    for sym in ranked:
        issuer = issuer_key(sym, issuer_ids)
        if issuer in seen:
            continue
        seen.add(issuer)
        out.append(sym)
    return out


def trailing_book_return(close, weights):
    """Gross 252-session return with today's names and initial capital weights."""
    if len(close) < 253 or not weights:
        return None
    endpoints = close.reindex(columns=list(weights)).iloc[[-253, -1]]
    prices = endpoints.to_numpy(dtype=float)
    if not np.isfinite(prices).all() or (prices <= 0).any():
        return None
    returns = prices[1] / prices[0] - 1.0
    capital_weights = np.array([weights[s] for s in endpoints.columns])
    return float(returns @ capital_weights)


def capped(raw, cap=0.20):
    """Reference proportional cap/redistribution; infeasible remainder stays cash."""
    w = np.asarray(raw, dtype=float).copy()
    if not len(w) or not np.isfinite(w).all() or (w < 0).any() or w.sum() <= 0:
        return np.zeros(len(w))
    w /= w.sum()
    for _ in range(50):
        over = w > cap + 1e-12
        if not over.any():
            break
        excess = (w[over] - cap).sum()
        w[over] = cap
        free = ~over & (w < cap)
        if not free.any():
            break
        w[free] += excess * w[free] / w[free].sum()
    return w


def buffered_names(ranked, old, k):
    rank = {s: i for i, s in enumerate(ranked)}
    keep = sorted([s for s in old if rank.get(s, 10**9) < 2 * k], key=rank.get)[:k]
    fill = [s for s in ranked if s not in keep][:k - len(keep)]
    return sorted(keep + fill, key=rank.get)


def metrics(r, rf):
    r, rf = np.asarray(r, dtype=float), np.asarray(rf, dtype=float)
    if not len(r) or len(r) != len(rf) or not np.isfinite(r).all() or not np.isfinite(rf).all():
        raise ValueError("Metrics require aligned, finite daily returns")
    wealth = np.cumprod(1 + r)
    drawdown = 1 - wealth / np.maximum.accumulate(np.maximum(wealth, 1.0))
    longest = current = 0
    for x in drawdown:
        current = current + 1 if x > 1e-12 else 0
        longest = max(longest, current)
    excess = r - rf
    sd = float(r.std(ddof=1)) if len(r) > 1 else 0.0
    esd = float(excess.std(ddof=1)) if len(r) > 1 else 0.0
    return dict(cagr=float(wealth[-1] ** (252 / len(r)) - 1),
                vol=sd * np.sqrt(252),
                sharpe=float(excess.mean() / esd * np.sqrt(252)) if esd > 0 else 0.0,
                max_dd=float(drawdown.max()), longest_underwater_months=longest / 21,
                daily_vol=sd, var95_daily=float(-np.percentile(r, 5)),
                worst_day=float(r.min()))


def rounded(value):
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, (float, np.floating)):
        return round(float(value), 6) if np.isfinite(value) else None
    return value


FORM_SOURCES = {
    "V41": "Version 4.1; project IS 2015-2019",
    "F1": "Bender-Wang 2016; Fitzgibbons et al. 2017; protocol rank integration",
    "F2": "MSCI positive score map; protocol liquidity tilt",
    "F3": "MSCI positive score map; protocol broad liquidity tilt",
    "F4": "Ghayur-Heaney-Platt 2018; protocol portfolio blend",
    "F5": "Grinold-Kahn 2000; Ledoit-Wolf 2004; fixed IC=.05, lambda=2.5",
}


def engine_parse_run(run):
    parts = run.split("@")
    if len(parts) != 2 or parts[1] not in WINDOWS:
        raise ValueError("Use <form>|<weights>|<opts>@IS, @pre or @S")
    fields = parts[0].split("|")
    if len(fields) != 3 or fields[0] not in FORM_SOURCES:
        raise ValueError("Form must be F1, F2, F3, F4, F5 or V41")
    form, weight_text, options = fields
    cfg = dict(form=form, P=30 if form == "F3" else 50, K=15, B=30,
               cap=0.10 if form == "F3" else 0.20, te=0.04, ins="none",
               risk="vc15", source=FORM_SOURCES[form])
    weights = {}
    if form != "V41":
        for item in weight_text.split(","):
            match = re.fullmatch(r"([a-z][a-z0-9]*)=(\d+(?:\.\d*)?|\.\d+)", item)
            if match is None or match[1] not in FACTORS or match[1] in weights:
                raise ValueError("Invalid, duplicate or unavailable factor: " + item)
            weights[match[1]] = float(match[2])
        if (not weights or not np.isfinite(list(weights.values())).all()
                or not np.isfinite(sum(weights.values())) or sum(weights.values()) <= 0):
            raise ValueError("Factor weights must be finite, nonnegative and have positive sum")
        weights = {k: v / sum(weights.values()) for k, v in weights.items() if v > 0}
        if form in ("F2", "F3", "F4") and not any(k != "dv" for k in weights):
            raise ValueError("This form requires a positive non-dv factor weight")
    seen = set()
    for token in options.split("_") if options else []:
        match = re.fullmatch(r"(p|k|b)([1-9]\d*)|(cap|te)(\d+(?:\.\d*)?|\.\d+)|ins(none|fmom)", token)
        if match is None:
            raise ValueError("Invalid option: " + token)
        key = match[1] or match[3] or "ins"
        if key in seen:
            raise ValueError("Duplicate option: " + key)
        seen.add(key)
        if match[1]:
            cfg[{"p": "P", "k": "K", "b": "B"}[key]] = int(match[2])
        elif match[3]:
            cfg[key] = float(match[4]) / 100.0
        else:
            cfg["ins"] = match[5]
    if not 0 < cfg["cap"] <= 1 or not 0 < cfg["te"] <= 1 or cfg["P"] > 500:
        raise ValueError("Require 0 < cap,te <= 100 percent and pool <= 500")
    if cfg["K"] > cfg["P"] or cfg["B"] < cfg["K"]:
        raise ValueError("Require k <= p and b >= k")
    if form == "V41" and (cfg["P"], cfg["K"], cfg["B"], cfg["cap"]) != (50, 15, 30, .20):
        raise ValueError("V41 fixes p50 k15 b30 cap20; weights are ignored")
    if form == "F2" and (cfg["K"], cfg["B"]) != (15, 30):
        raise ValueError("F2 fixes the V41 15/30 holdings rule")
    if form == "F5" and cfg["P"] != 50:
        raise ValueError("F5 is restricted to the top-50 pool")
    cfg["weights"] = weights
    window = WINDOWS[parts[1]]
    if date.fromisoformat(window[1]) > CUTOFF or window[0] > window[1]:
        raise ValueError("Invalid dates or end date beyond 2019-12-31")
    return cfg, window


def buffered(ranked, old, k, buffer):
    rank = {s: i for i, s in enumerate(ranked)}
    keep = sorted([s for s in old if rank.get(s, 10**9) < buffer], key=rank.get)[:k]
    fill = [s for s in ranked if s not in keep][:k - len(keep)]
    return sorted(keep + fill, key=rank.get)


def composite(scores, weights, non_dv=False):
    use = {f: w for f, w in weights.items() if not non_dv or f != "dv"}
    if not use:
        return pd.Series(0.0, index=scores.index)
    total = sum(use.values())
    return sum(scores[f] * (w / total) for f, w in use.items())


def zscores(values):
    sd = float(values.std(ddof=0))
    return (values - values.mean()) / sd if np.isfinite(sd) and sd > 1e-12 else values * 0.0


def score_map(z):
    return pd.Series([1.0 + x if x >= 0 else 1.0 / (1.0 - x) for x in z], index=z.index)


def insurance_book(close, weights, top50):
    diversified = dict(zip(top50, capped(np.ones(len(top50)))))
    concentrated_return = trailing_book_return(close, weights)
    diversified_return = trailing_book_return(close, diversified)
    complete = concentrated_return is not None and diversified_return is not None
    spread = concentrated_return - diversified_return if complete else None
    # Preserve fmom_ew50: equality and incomplete histories also use the fallback.
    use = complete and spread > 0
    return (weights if use else diversified), dict(
        concentrated_return_252=concentrated_return, diversified_return_252=diversified_return,
        spread=spread, history_complete=complete, selected_book="concentrated" if use else "ew50")


def risk_scales(prices, weights):
    """22 prices through the signal close; original ffill/zero-return policy.

    The same fixed monthly weights are applied to all 21 historical returns.
    Missing whole columns invalidate only books that need those columns.
    """
    if len(prices) != 22:
        return np.full(len(weights), np.nan)
    available = prices.notna().any().to_numpy()
    valid = ~np.any((weights > 0) & ~available[None, :], axis=1)
    returns = prices.ffill().pct_change(fill_method=None).iloc[1:].fillna(0).to_numpy(dtype=float)
    book = np.einsum("tn,bn->tb", returns, weights, optimize=False)
    vol = book.std(axis=0, ddof=1) * np.sqrt(252)
    scales = np.ones(len(weights))
    np.divide(0.15, vol, out=scales, where=vol > 0)
    scales = np.minimum(1.0, scales)
    scales[~valid] = np.nan
    return scales


def execute_close(values, cash, target, trade, fee_rate=0.001):
    """Fractional, self-financing close fills; net traded notional includes BIL.

    Targets were decided before this close. Size to post-fee close NAV, rather
    than integer quantities at the morning quote. This is the disclosed shadow
    approximation; it never borrows to pay transaction costs.
    """
    rows = np.flatnonzero(trade)
    fees = np.zeros(len(cash))
    turnover = np.zeros(len(cash))
    if not len(rows):
        return fees, turnover
    old = values[rows].copy()
    weights = target[rows]
    if (weights < 0).any() or (weights.sum(axis=1) > 1 + 1e-10).any():
        raise ValueError("Shadow targets must be long-only and unlevered")
    nav = old.sum(axis=1) + cash[rows]
    post = nav.copy()
    # The cost map is a contraction with coefficient <= 0.001.
    for _ in range(8):
        post = nav - fee_rate * np.abs(weights * post[:, None] - old).sum(axis=1)
    new = weights * post[:, None]
    turnover[rows] = np.abs(new - old).sum(axis=1)
    fees[rows] = fee_rate * turnover[rows]
    values[rows] = new
    cash[rows] = nav - fees[rows] - new.sum(axis=1)
    if (cash[rows] < -1e-7).any() or (post <= 0).any():
        raise RuntimeError("Shadow cash accounting failed")
    return fees, turnover


def metric_vectors(returns, rf):
    r, cash = np.asarray(returns, dtype=float), np.asarray(rf, dtype=float)
    if r.ndim != 2 or len(r) < 2 or len(r) != len(cash) or not np.isfinite(r).all() or not np.isfinite(cash).all():
        raise ValueError("Metrics require aligned finite daily returns")
    if (r <= -1).any():
        raise ValueError("Nonpositive shadow wealth")
    wealth = np.cumprod(1 + r, axis=0)
    excess = r - cash[:, None]
    sd = excess.std(axis=0, ddof=1)
    sharpe = np.divide(excess.mean(axis=0) * np.sqrt(252), sd, out=np.zeros_like(sd), where=sd > 0)
    dd = 1 - wealth / np.maximum.accumulate(np.maximum(wealth, 1), axis=0)
    return dict(sharpe=sharpe, cagr=wealth[-1] ** (252 / len(r)) - 1, max_dd=dd.max(axis=0))


def distribution(real, random, lower_is_better=False):
    random = np.asarray(random, dtype=float)
    if len(random) != 199 or not np.isfinite(random).all() or not np.isfinite(real):
        raise ValueError("Exactly 199 finite random statistics are required")
    below, equal = int((random < real).sum()), int((random == real).sum())
    q = np.percentile(random, [5, 50, 95])
    ge = int((random >= real).sum())
    out = dict(real=float(real), random_mean=float(random.mean()), random_sd=float(random.std(ddof=1)),
               random_p05=float(q[0]), random_p50=float(q[1]), random_p95=float(q[2]),
               real_percentile=100 * (below + 0.5 * equal) / 199,
               random_ge_real=ge, p=(1 + ge) / 200)
    if lower_is_better:
        # Preserve the requested >= tail literally, and label the favorable DD tail.
        out["p_lower"] = (1 + int((random <= real).sum())) / 200
        out["favorable_percentile"] = 100 - out["real_percentile"]
    return out


SEEDS = tuple(range(1, 200))
GAP_TOLERANCE = .05
DEFAULT_RUN = "perm|F1|dv=0.5,gpa=0.25,accr=0.25|p50_k15_b30_cap20@IS"
# Add only observed traded-engine Sharpe values. Never substitute another form.
TRADED_SHARPE = {
    "F1|dv=1|p50_k15_b30_cap20_te4_insnone@IS": 1.0158,
    "F1|accr=0.25,dv=0.5,gpa=0.25|p50_k15_b30_cap20_te4_insnone@IS": 1.094,
    "F2|accr=0.25,dv=0.5,gpa=0.25|p50_k15_b30_cap20_te4_insnone@IS": .996,
    "F3|accr=0.25,dv=0.5,gpa=0.25|p30_k15_b30_cap10_te4_insnone@IS": .938,
    "F5|accr=0.25,dv=0.5,gpa=0.25|p50_k15_b30_cap20_te4_insnone@IS": 1.067,
}


def parse_run(run):
    if not run.startswith("perm|"):
        raise ValueError("Use perm|F1/F2/F3/F5|weights|options@IS")
    cfg, window = engine_parse_run(run[5:])
    if run.split("@")[-1] != "IS" or cfg["form"] not in ("F1", "F2", "F3", "F5"):
        raise ValueError("Permutation diagnostics support F1, F2, F3 and F5 in IS only")
    return cfg, (window[0], window[1])


def anchor_key(cfg):
    weights = ",".join(f + "=" + format(w, ".12g") for f, w in sorted(cfg["weights"].items()))
    return "%s|%s|p%d_k%d_b%d_cap%s_te%s_ins%s@IS" % (
        cfg["form"], weights, cfg["P"], cfg["K"], cfg["B"],
        format(cfg["cap"]*100, ".12g"), format(cfg["te"]*100, ".12g"), cfg["ins"])


def dollar_volume_order(close, volume):
    enough = close.count() >= 252
    dv = (close * volume).iloc[-63:].mean()[enough].dropna().sort_values(ascending=False)
    dv = dv[np.isfinite(dv) & (dv > 0)]
    return dv, dedupe(list(dv.index))


RISK_AVERSION = 2.5


def covariance_252(close, names):
    prices = close.reindex(columns=names).iloc[-253:]
    if len(prices) != 253 or not names:
        raise ValueError("Need 253 aligned prices for covariance")
    values = prices.to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError("Incomplete covariance price panel")
    returns = values[1:] / values[:-1] - 1.0
    cov = LedoitWolf().fit(returns).covariance_ * 252.0
    cov = (cov + cov.T) / 2
    if not np.isfinite(cov).all():
        raise ValueError("Invalid covariance")
    return cov


def f5_initial_weights(previous, pool, benchmark, cap, cov, te):
    default = benchmark.copy() if benchmark.max() <= cap else np.ones(len(pool))/len(pool)
    if not previous:
        return default, False
    mapped = np.array([previous.get(symbol, 0.0) for symbol in pool])
    if not np.isfinite(mapped).all() or mapped.sum() <= 0:
        return default, False
    mapped += max(0.0, 1.0-mapped.sum()) * benchmark
    mapped /= mapped.sum()
    initial = np.minimum(mapped, cap)
    room = cap-initial
    deficit = 1.0-initial.sum()
    if deficit > 0 and room.sum() > 0:
        initial += deficit * room/room.sum()
    active = initial-benchmark
    active_risk = float(np.sqrt(max(0.0, active @ cov @ active)))
    if benchmark.max() <= cap and active_risk > te:
        initial = benchmark + active * (te/active_risk)
    return initial, True


def solve_f5_shared(cov, benchmark, z, cap, te, initial):
    """Use the traded engine's objective, constraints and validation tolerances."""
    n = len(benchmark)
    if n*cap < 1-1e-12:
        raise ValueError("Infeasible cap")
    alpha = .05 * np.sqrt(np.maximum(0.0, np.diag(cov))) * z
    objective_scale = max(float(np.diag(cov).mean()), 1e-12)
    fun = lambda w: float((.5*RISK_AVERSION*w @ cov @ w-alpha @ w)/objective_scale)
    jac = lambda w: (RISK_AVERSION*cov @ w-alpha)/objective_scale
    result = minimize(fun, initial, jac=jac, method="SLSQP", bounds=[(0.0, cap)]*n,
                      constraints=[dict(type="eq", fun=lambda w: w.sum()-1.0,
                                        jac=lambda w: np.ones(n)),
                                   dict(type="ineq", fun=lambda w: (te**2-(w-benchmark) @ cov @ (w-benchmark))/te**2,
                                        jac=lambda w: -2*cov @ (w-benchmark)/te**2)],
                      options=dict(maxiter=500, ftol=1e-12))
    weights = np.asarray(result.x, dtype=float)
    active = weights-benchmark
    if (not result.success or not np.isfinite(weights).all() or abs(weights.sum()-1) > 1e-8
            or weights.min() < -1e-9 or weights.max() > cap+1e-9
            or active @ cov @ active > te**2+1e-10):
        raise ValueError("Solver validation: "+str(result.message))
    weights = np.maximum(weights, 0.0)
    weights /= weights.sum()
    return weights, int(getattr(result, "nit", 0))


class PermutationSelector:
    """Permute the weighted mean of non-dv percentile ranks, as one signal."""
    def __init__(self, cfg):
        self.cfg = cfg
        self.rng = [np.random.RandomState(seed) for seed in SEEDS]
        self.count = 200
        self.held = [[] for _ in range(self.count)]
        self.v41_held = []
        self.last_components = None
        self.last_pre_insurance = None
        self.f5_previous = [{} for _ in range(self.count)]
        self.f5_failures = np.zeros(self.count, dtype=int)
        self.f5_months = 0
        self.f5_covariance_fits = 0
        self.f5_covariance_attempts = 0
        self.f5_warm_starts = np.zeros(self.count, dtype=int)
        self.f5_iterations = np.zeros(self.count, dtype=int)
        self.last_f5 = None

    def permuted_components(self, scores):
        observed = composite(scores, self.cfg["weights"], True).to_numpy(dtype=float)
        indices = np.tile(np.arange(len(observed)), (self.count, 1))
        for row, rng in enumerate(self.rng, 1):
            for first in range(0, len(observed), 10):
                indices[row, first:first+10] = rng.permutation(indices[0, first:first+10])
        result = observed[indices]
        self.last_permutations = indices
        self.last_components = result.copy()
        return result

    def rebuild(self, close, volume, raw_factors):
        cfg = self.cfg
        dv, ranked = dollar_volume_order(close, volume)
        pool = ranked[:cfg["P"]]
        if not pool:
            raise RuntimeError("Empty eligible pool")
        raw = raw_factors.reindex(index=pool, columns=list(FACTORS)).copy()
        raw["dv"] = dv.reindex(pool)
        scores = rank_scores(raw, pool)
        components = self.permuted_components(scores)
        # One shared permutation moves the non-dv composite as a unit. Preserve
        # the engine's summation order, including floating-point ties, in all rows.
        total = sum(cfg["weights"].values())
        full = sum((scores[f].to_numpy()[None, :] if f == "dv" else
                    scores[f].to_numpy()[self.last_permutations]) * (w/total)
                   for f, w in cfg["weights"].items())
        full = np.broadcast_to(full, (self.count, len(pool)))
        if cfg["form"] == "F5":
            return self.f5_books(close, pool, ranked, dv, full)
        observed_z = zscores(composite(scores, cfg["weights"], True))
        z = observed_z.to_numpy()[self.last_permutations]
        multipliers = np.empty_like(z)
        pos = z >= 0
        multipliers[pos] = 1 + z[pos]
        multipliers[~pos] = 1 / (1-z[~pos])
        order_indices = np.argsort(-full, axis=1, kind="stable")
        self.v41_held = buffered_names(ranked[:50], self.v41_held, 15)
        pool_index = {s: i for i, s in enumerate(pool)}
        books, pre_insurance = [], []
        for row in range(self.count):
            if cfg["form"] == "F1":
                order = [pool[i] for i in order_indices[row]]
                selected = buffered(order, self.held[row], cfg["K"], cfg["B"])
                raw_weights = [float(dv[s]) for s in selected]
            else:
                selected = list(self.v41_held) if cfg["form"] == "F2" else list(pool)
                raw_weights = [float(dv[s]) * (float(multipliers[row, pool_index[s]])
                                              if s in pool_index else 1.0) for s in selected]
            self.held[row] = selected
            weights = dict(zip(selected, capped(raw_weights, cfg["cap"])))
            pre_insurance.append(weights.copy())
            if cfg["ins"] == "fmom":
                weights, _ = insurance_book(close, weights, ranked[:50])
            books.append(weights)
        self.last_pre_insurance = pre_insurance
        return books

    def f5_books(self, close, pool, ranked, dv, full):
        cfg = self.cfg
        benchmark = np.zeros(len(pool))
        benchmark_raw = np.array([float(dv[symbol]) for symbol in pool[:30]])
        benchmark[:30] = benchmark_raw/benchmark_raw.sum()
        fallback = {symbol: float(weight) for symbol, weight in zip(pool, benchmark) if weight > 0}
        self.f5_months += 1
        cov = None
        covariance_error = None
        self.f5_covariance_attempts += 1
        try:
            cov = covariance_252(close, pool)
            self.f5_covariance_fits += 1
        except Exception as error:
            covariance_error = str(error)[:160]
        failed, reasons = np.zeros(self.count, dtype=bool), {}
        books, pre_insurance = [], []
        for row in range(self.count):
            # The observed row uses the traded engine's initial point for parity.
            previous = self.f5_previous[row] if row > 0 else {}
            try:
                if covariance_error is not None:
                    raise ValueError(covariance_error)
                if len(pool)*cfg["cap"] < 1-1e-12:
                    raise ValueError("Infeasible cap")
                initial, warm = f5_initial_weights(previous, pool, benchmark, cfg["cap"], cov, cfg["te"])
                self.f5_warm_starts[row] += int(warm)
                z = zscores(pd.Series(full[row], index=pool)).to_numpy()
                weights, iterations = solve_f5_shared(cov, benchmark, z, cfg["cap"], cfg["te"], initial)
                self.f5_iterations[row] += iterations
                book = {symbol: float(weight) for symbol, weight in zip(pool, weights) if weight > 0}
            except Exception as error:
                book = fallback.copy()
                failed[row] = True
                self.f5_failures[row] += 1
                reason = str(error)[:160]
                reasons[reason] = reasons.get(reason, 0)+1
            self.f5_previous[row] = book.copy()
            pre_insurance.append(book.copy())
            if cfg["ins"] == "fmom":
                book, _ = insurance_book(close, book, ranked[:50])
            books.append(book)
        self.last_pre_insurance = pre_insurance
        self.last_f5 = dict(failed_rows=np.flatnonzero(failed).tolist(), reasons=reasons,
                           benchmark_exceeds_cap=bool(benchmark.max() > cfg["cap"]+1e-9))
        return books


def integer_engine_step(shares, cash, prior, current, target, trade):
    """Audit the engine's prior-quote integer sizing; not a second traded run.

    This intentionally preserves the reference's possible fee/gap cash deficit.
    The primary 200 fractional books remain self-financing.
    """
    prior_value = shares * prior
    nav = float(prior_value.sum() + cash)
    delta = np.zeros(len(shares))
    if trade:
        valid = np.isfinite(prior) & (prior > 0)
        delta[valid] = np.trunc(target[valid] * nav / prior[valid]) - shares[valid]
        delta[np.abs(delta) * prior <= 1e-4 * nav] = 0
    if np.any((delta != 0) & (~np.isfinite(current) | (current <= 0))):
        raise RuntimeError("Missing integer audit execution price")
    notional = delta * current
    fee = float(.001 * np.abs(notional).sum())
    cash -= float(notional.sum()) + fee
    shares += delta
    return cash, fee, delta


def execute_f5_close(shares, cash, prior, current, target, trade):
    """Vectorize prior-close integer sizing, the 1-point band and the fee budget."""
    if not np.any(trade):
        return np.zeros(len(cash)), np.zeros(len(cash)), np.zeros_like(shares)
    prior_values = shares*prior[None, :]
    nav = prior_values.sum(axis=1)+cash
    current_weights = prior_values/nav[:, None]
    desired = np.zeros_like(shares)
    np.divide(target*nav[:, None], prior[None, :], out=desired, where=prior[None, :] > 0)
    requested = np.trunc(desired)-shares
    eligible = (trade[:, None] & (prior[None, :] > 0)
                & (np.abs(target-current_weights) > .01+1e-12)
                & (np.abs(requested)*prior[None, :] > 1e-4*nav[:, None]))
    requested = np.where(eligible, requested, 0.0)
    orders = np.argsort(requested, axis=1, kind="stable")
    budget = nav-prior_values.sum(axis=1)
    deltas = np.zeros_like(shares)
    rows = np.arange(len(cash))
    for rank in range(shares.shape[1]):
        columns = orders[:, rank]
        quantity = requested[rows, columns].copy()
        price = prior[columns]
        selling = quantity < 0
        budget[selling] += -quantity[selling]*price[selling]*.999
        buying = quantity > 0
        affordable = np.zeros(len(cash))
        np.divide(np.maximum(0.0, budget), price*1.001, out=affordable, where=price > 0)
        quantity[buying] = np.minimum(quantity[buying], np.floor(affordable[buying]))
        quantity[buying & (quantity*price <= .01*nav)] = 0.0
        budget[buying] -= quantity[buying]*price[buying]*1.001
        deltas[rows, columns] = quantity
    if np.any((deltas != 0) & (~np.isfinite(current) | (current <= 0))[None, :]):
        raise RuntimeError("Missing F5 execution price")
    signed_notional = deltas*current[None, :]
    turnover = np.abs(signed_notional).sum(axis=1)
    fees = .001*turnover
    cash -= signed_notional.sum(axis=1)+fees
    shares += deltas
    return fees, turnover, deltas


def comparison(cfg, observed, audit_sharpe):
    key = anchor_key(cfg)
    anchor = TRADED_SHARPE.get(key)
    gap = None if anchor is None else observed - anchor
    model_gap = observed - audit_sharpe
    convention = "prior-close integer sizing; diagnostic only, not actual QC orders"
    if cfg["form"] == "F5":
        convention = "shared F5 primary integer accounting; model gap is zero by construction"
    return dict(key=key, tolerance=GAP_TOLERANCE, traded_qc=anchor, shadow=observed,
                gap=gap, absolute_gap=None if gap is None else abs(gap),
                within_tolerance=None if gap is None else abs(gap) <= GAP_TOLERANCE,
                status="pending_traded_result" if anchor is None else "observed_traded_anchor",
                engine_model=dict(sharpe=audit_sharpe, gap=model_gap,
                                  within_tolerance=abs(model_gap) <= GAP_TOLERANCE,
                                  independent=cfg["form"] != "F5", convention=convention))


def summarize(cfg, replay):
    vectors = metric_vectors(replay["returns"], replay["rf"])
    audit = metric_vectors(replay["audit_returns"][:, None], replay["rf"])
    out = {key: distribution(x[0], x[1:200], key == "max_dd") for key, x in vectors.items()}
    checks = comparison(cfg, float(vectors["sharpe"][0]), float(audit["sharpe"][0]))
    out.update(comparison=checks, data_checks=replay["data_checks"],
               days=len(replay["dates"]), real_fees=float(replay["fees"][0]),
               random_mean_fees=float(replay["fees"][1:].mean()),
               real_trade_days=int(replay["trade_days"][0]), real_min_scale=float(replay["min_scale"][0]),
               engine_model_fees=float(replay["audit_fees"]),
               diagnostic_validated=bool(checks["within_tolerance"] is True
                                         and checks["engine_model"]["within_tolerance"]
                                         and replay["data_checks"]["clean"]))
    return out


REVIEW_BASE_SHA256 = '2dde58f01e8f0acc16c7fd6780ae193f70c1a5114b15213eb6acaaa8e931e877'


PRIOR_REPLAY_SHA256 = 'b865764a4564a1accfc715734eb64c6c0b3870bc15d84f3f1d1cbd174d0854d4'


def simulate(closes, snapshots, bil, start, end, progress=None, trace=False, form=None):
    """Replay frozen monthly selections with close t decisions / close t+1 fills.

    End-of-run history is only a price tape. At execution index i, selection
    was frozen on i-1 and the volatility slice is [i-22:i], never including i.
    New positions begin earning returns on i+1; old positions earn day i.
    """
    if form is None:
        form = snapshots[0].get("form", "F1")
    px = closes.copy().sort_index()
    px.index = pd.Index(pd.DatetimeIndex(px.index).date)
    if px.index.has_duplicates or any(d > CUTOFF for d in px.index):
        raise ValueError("Duplicate sessions or history beyond 2019-12-31")
    px = px.where(np.isfinite(px) & (px > 0))
    if bil not in px or px[bil].isna().any():
        raise ValueError("BIL must supply every replay/calendar close")
    stocks = [s for s in px.columns if s != bil]
    px = px[stocks + [bil]]
    index = {s: i for i, s in enumerate(stocks)}
    sessions = [d for d in px.index if start <= d <= end]
    if not sessions or sessions[-1] != end:
        raise ValueError("Replay must include the final IS close")
    nbooks = len(snapshots[0]["books"])
    events = {item["execution_date"]: item for item in snapshots}
    if len(events) != len(snapshots) or sessions[0] not in events:
        raise ValueError("Missing first-month selection or duplicate monthly selections")
    positions = np.zeros((nbooks, len(px.columns)))
    f5_shares = np.zeros_like(positions) if form == "F5" else None
    cash = np.full(nbooks, START_CASH, dtype=float)
    audit_shares, audit_cash = np.zeros(len(px.columns)), float(START_CASH)
    audit_previous_nav, audit_fees = float(START_CASH), 0.0
    audit_returns, audit_navs, audit_orders, scale_trace = [], [], [], []
    real_exposure, real_stock_turnover = [], 0.0
    weights = np.zeros((nbooks, len(stocks)))
    scale = np.ones(nbooks)
    pending = np.zeros(nbooks, dtype=bool)
    previous_nav = np.full(nbooks, START_CASH)
    all_returns, rf, navs = [], [], []
    fees, traded, trades = np.zeros(nbooks), np.zeros(nbooks), np.zeros(nbooks, dtype=int)
    # Carry stale closes for valuation, as the traded book does; never backfill.
    # Count every affected held-name/session. A nonzero count invalidates the
    # diagnostic's clean-data check, instead of silently certifying a delisting.
    relatives = px.ffill().pct_change(fill_method=None).to_numpy(dtype=float) + 1
    marks = px.ffill().fillna(0.0).to_numpy(dtype=float)
    stale_held = 0
    stale_days = 0
    risk_gaps = 0
    stale_risk = 0
    min_scale = np.ones(nbooks)
    applied_events = 0
    for i, session in enumerate(px.index):
        if session < start or session > end:
            continue
        if i < 22:
            raise ValueError("Replay needs at least 22 pre-start closes")
        monthly = session in events
        if monthly:
            event = events[session]
            if event["signal_date"] != px.index[i - 1]:
                raise ValueError("Monthly signal must end exactly one session before execution")
            weights.fill(0)
            for row, book in enumerate(event["books"]):
                for sym, weight in book.items():
                    weights[row, index[sym]] = weight
            pending[:] = True
            applied_events += 1
        active = np.flatnonzero(np.any(weights > 0, axis=0))
        risk_prices = px.iloc[i - 22:i, active]
        fresh_scale = risk_scales(risk_prices, weights[:, active])
        risk_gaps += int(np.isnan(fresh_scale).sum())
        stale_risk += int(risk_prices.isna().to_numpy().sum())
        trade = np.isfinite(fresh_scale) & (pending | (np.abs(fresh_scale - scale) > 0.10))
        scale[trade] = fresh_scale[trade]
        pending[trade] = False
        min_scale = np.minimum(min_scale, scale)
        target = np.zeros_like(positions)
        target[:, :-1] = weights * scale[:, None]
        # Reference reserves 1% uninvested cash when there is idle capital.
        target[:, -1] = np.maximum(0, 0.99 - target[:, :-1].sum(axis=1))

        needed = (positions > 0) | (trade[:, None] & (target > 0))
        if np.any(needed & ~np.isfinite(relatives[i])[None, :]):
            raise RuntimeError("Missing first valuation price for a held or purchased name")
        stale = needed & px.iloc[i].isna().to_numpy()[None, :]
        stale_held += int(stale.sum())
        stale_days += int(stale.any())
        positions *= np.where(np.isfinite(relatives[i]), relatives[i], 1)[None, :]
        before_real = positions[0, :-1].copy()
        if form == "F5":
            day_fees, day_traded, deltas = execute_f5_close(
                f5_shares, cash, marks[i-1], marks[i], target, trade)
            positions[:] = f5_shares*marks[i][None, :]
            audit_fee = float(day_fees[0])
            audit_delta = deltas[0]
            audit_nav = float(positions[0].sum()+cash[0])
            executed = np.any(deltas != 0, axis=1)
        else:
            day_fees, day_traded = execute_close(positions, cash, target, trade)
            audit_cash, audit_fee, audit_delta = integer_engine_step(
                audit_shares, audit_cash, marks[i-1], marks[i], target[0], bool(trade[0]))
            audit_nav = float(audit_shares @ marks[i]+audit_cash)
            executed = trade
        real_stock_turnover += float(np.abs(positions[0, :-1] - before_real).sum())
        audit_fees += audit_fee
        audit_returns.append(audit_nav / audit_previous_nav - 1)
        audit_navs.append(audit_nav)
        audit_previous_nav = audit_nav
        if trace:
            audit_orders.append(audit_delta.copy())
            scale_trace.append(scale.copy())
        fees += day_fees
        traded += day_traded
        trades += executed
        nav = positions.sum(axis=1) + cash
        real_exposure.append(float(positions[0, :-1].sum() / nav[0]))
        all_returns.append(nav / previous_nav - 1)
        rf.append(float(relatives[i, -1] - 1))
        navs.append(nav.copy())
        previous_nav = nav
        if progress and monthly:
            progress(session, nav[0])
    if applied_events != len(snapshots):
        raise ValueError("Monthly selection outside replay calendar")
    return dict(returns=np.asarray(all_returns), rf=np.asarray(rf), nav=np.asarray(navs),
                dates=sessions, fees=fees, traded=traded, trade_days=trades, min_scale=min_scale,
                audit_returns=np.asarray(audit_returns), audit_nav=np.asarray(audit_navs),
                audit_fees=audit_fees, audit_orders=np.asarray(audit_orders),
                scale_trace=np.asarray(scale_trace), symbols=list(px.columns),
                real_exposure=np.asarray(real_exposure), real_stock_turnover=real_stock_turnover,
                data_checks=dict(stale_held_book_symbol_days=stale_held, stale_held_sessions=stale_days,
                                 missing_risk_cells=stale_risk, unavailable_risk_book_days=risk_gaps,
                                 clean=stale_held == 0 and risk_gaps == 0 and stale_risk == 0))


class Round6BPermutation(QCAlgorithm):
    def initialize(self):
        self.run_name = self.get_parameter("run", DEFAULT_RUN)
        self.cfg, (start, end) = parse_run(self.run_name)
        if date.fromisoformat(end) > CUTOFF:
            raise ValueError("End date must not exceed 2019-12-31")
        self.window = (date.fromisoformat(start), date.fromisoformat(end))
        self.set_start_date(*map(int, start.split("-")))
        self.set_end_date(*map(int, end.split("-")))
        self.set_cash(START_CASH)
        self.settings.daily_precise_end_time = True
        self.universe_settings.resolution = Resolution.DAILY
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.qqq = self.add_equity("QQQ", Resolution.DAILY).symbol
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        self.aux = {self.spy, self.qqq, self.bil}
        self.members, self.snapshots = [], []
        self.selector = PermutationSelector(self.cfg)
        self.month, self.stats_written = None, False
        self.factor_cache = {}
        self.fundamental_queries = self.fundamental_missing = 0
        self.coverages = []
        self.started = perf_counter()
        self.add_universe(self.universe.etf(self.spy, self.universe_settings, self.select_members))
        self.set_benchmark(self.spy)
        self.schedule.on(self.date_rules.every_day(self.spy),
                         self.time_rules.after_market_open(self.spy, 30), self.collect_month)
        self.set_runtime_statistic("Diagnostic", self.run_name)
        self.set_runtime_statistic("Shadow books", "200")

    def collect_month(self):
        month = (self.time.year, self.time.month)
        if month == self.month:
            return
        self.month = month
        if self.time.date() > CUTOFF:
            raise RuntimeError("Collection exceeds the research boundary")
        names = [s for s in self.members if s not in self.aux]
        if not names:
            raise RuntimeError("No point-in-time constituents on month start")
        hist = self.past_history(names, 253)
        if hist.empty:
            raise RuntimeError("Empty monthly signal history")
        close = hist["close"].unstack(0).sort_index()
        volume = hist["volume"].unstack(0).reindex_like(close)
        signal_time = close.index[-1]
        dv, ranked = dollar_volume_order(close, volume)
        diagnostic_pool = ranked[:max(50, self.cfg["P"])]
        fundamentals = self.load_fundamentals(diagnostic_pool, signal_time)
        spy_hist = self.past_history([self.spy], 253)
        spy_close = (spy_hist["close"].unstack(0).sort_index()[self.spy]
                     if not spy_hist.empty else pd.Series(dtype=float))
        spy_close = spy_close.loc[pd.DatetimeIndex(spy_close.index).date <= signal_time.date()]
        raw = compute_factors(diagnostic_pool, close.reindex(columns=diagnostic_pool),
                              volume.reindex(columns=diagnostic_pool), fundamentals, spy_close, signal_time)
        books = self.selector.rebuild(close, volume, raw)
        self.snapshots.append(dict(execution_date=self.time.date(), signal_date=signal_time.date(),
                                   form=self.cfg["form"], books=books))
        self.coverages.append({f: float(raw.reindex(ranked[:self.cfg["P"]])[f].notna().mean())
                               for f in self.cfg["weights"]})
        self.set_runtime_statistic("Frozen months", str(len(self.snapshots)))
        if self.cfg["form"] == "F5":
            self.set_runtime_statistic("F5 failed book-months", str(int(self.selector.f5_failures.sum())))
        month_log = dict(
            signal=signal_time.date().isoformat(), execution=self.time.date().isoformat(),
            coverage=self.coverages[-1], real={s.value: round(float(w), 6) for s, w in books[0].items()})
        if self.cfg["form"] == "F5":
            month_log["f5"] = self.selector.last_f5
        self.log("R6B_PERM_MONTH " + json.dumps(month_log, separators=(",", ":"), allow_nan=False))

    def on_end_of_algorithm(self):
        if self.stats_written:
            return
        if len(self.snapshots) != 60:
            raise RuntimeError("IS diagnostic requires all 60 frozen monthly selections")
        stocks = list(dict.fromkeys(s for event in self.snapshots for book in event["books"] for s in book))
        names = list(dict.fromkeys(stocks + [self.bil, self.spy, self.qqq]))
        start, end = self.window
        first = datetime.combine(start, datetime.min.time()) - timedelta(days=60)
        last = min(self.time, datetime.combine(end, datetime.max.time()))
        hist = self.history(names, first, last, Resolution.DAILY, fill_forward=False,
                            data_normalization_mode=DataNormalizationMode.ADJUSTED)
        if hist.empty:
            raise RuntimeError("Empty replay price history")
        prices = hist["close"].unstack(0).sort_index()
        prices.index = pd.Index(pd.DatetimeIndex(prices.index).date)
        if prices.index.has_duplicates or any(d > CUTOFF for d in prices.index):
            raise RuntimeError("Duplicate sessions or replay history beyond cutoff")
        for s in (self.spy, self.qqq, self.bil):
            if s not in prices:
                raise RuntimeError("Missing calendar or benchmark history")
        calendar = prices[self.spy].dropna().index
        prices = prices.reindex(calendar)
        began = perf_counter()
        replay = simulate(prices.reindex(columns=stocks + [self.bil]), self.snapshots, self.bil, start, end,
                          lambda day, nav: self.set_runtime_statistic("Replay month", day.strftime("%Y-%m")),
                          form=self.cfg["form"])
        out = summarize(self.cfg, replay)
        execution = "prior-close signal; next-close fractional post-fee NAV targets; no orders"
        accounting = "real fractional shadow; algorithm places no orders"
        if self.cfg["form"] == "F5":
            execution = "prior-close integer quantities; next-close fills; 1-point band and prior-close fee budget"
            accounting = "real integer F5 shadow"
            out["f5"] = dict(months=self.selector.f5_months,
                             failures_by_book=self.selector.f5_failures.tolist(),
                             real_failure_share=float(self.selector.f5_failures[0]/self.selector.f5_months),
                             random_failure_share=float(self.selector.f5_failures[1:].mean()/self.selector.f5_months),
                             covariance_fits=self.selector.f5_covariance_fits,
                             covariance_attempts=self.selector.f5_covariance_attempts,
                             warm_starts=int(self.selector.f5_warm_starts.sum()),
                             successful_solve_iterations=int(self.selector.f5_iterations.sum()),
                             book_order="0 observed; 1..199 correspond to seeds")
            self.set_runtime_statistic("F5 real fallback share", "%.4f" % out["f5"]["real_failure_share"])
            self.set_runtime_statistic("F5 random fallback share", "%.4f" % out["f5"]["random_failure_share"])
        out.update(run=self.run_name, start=start.isoformat(), end=end.isoformat(),
                   random_books=199, seeds=[1, 199], seed_stream="persistent numpy RandomState per book",
                   months=len(self.snapshots), stock_symbols=len(stocks),
                   replay_seconds=perf_counter()-began, elapsed_seconds=perf_counter()-self.started,
                   avg_factor_coverage={f: float(np.mean([x[f] for x in self.coverages])) for f in self.cfg["weights"]},
                   fundamental_queries=self.fundamental_queries,
                   fundamental_missing=self.fundamental_missing,
                   execution=execution,
                   fee_rate=.001, cash="BIL max(0,0.99-stock weight); residual zero-yield cash",
                   permutation="non-dv weighted percentile composite jointly permuted within fixed DV bands of 10",
                   percentile="midrank percentage among 199 random books",
                   source="Protocol section 6.1; reviewed engine; prior r6_perm vector replay")
        for key, label in (("sharpe", "Sharpe"), ("cagr", "CAGR"), ("max_dd", "Max DD")):
            result = out[key]
            self.set_runtime_statistic(label+" real", "%.6f" % result["real"])
            self.set_runtime_statistic(label+" random mean", "%.6f" % result["random_mean"])
            self.set_runtime_statistic(label+" random SD", "%.6f" % result["random_sd"])
            self.set_runtime_statistic(label+" 5/50/95", "%.4f / %.4f / %.4f" % (
                result["random_p05"], result["random_p50"], result["random_p95"]))
            self.set_runtime_statistic(label+" percentile", "%.2f" % result["real_percentile"])
            self.set_runtime_statistic(label+" p >=", "%.3f" % result["p"])
        self.set_runtime_statistic("Max DD favorable p <=", "%.3f" % out["max_dd"]["p_lower"])
        gap = out["comparison"]["gap"]
        self.set_runtime_statistic("Traded Sharpe gap", "PENDING TRADED RESULT" if gap is None else "%+.6f" % gap)
        self.set_runtime_statistic("Engine-model gap", "SHARED INTEGER ACCOUNTING" if self.cfg["form"] == "F5"
                                   else "%+.6f" % out["comparison"]["engine_model"]["gap"])
        self.set_runtime_statistic("Validation", "PASS" if out["diagnostic_validated"] else
                                   "PENDING TRADED / CHECK DATA" if gap is None else "CHECK DATA / GAP")
        self.log("R6B_PERM " + json.dumps(out, separators=(",", ":"), allow_nan=False))
        returns, rf = replay["returns"][:, 0], replay["rf"]
        years, average_nav = len(returns)/252, float(np.r_[START_CASH, replay["nav"][:, 0]].mean())
        stats = dict(run=self.run_name, start=start.isoformat(), end=end.isoformat(),
                     accounting=accounting, **metrics(returns, rf),
                     avg_exposure=dict(gross=float(replay["real_exposure"].mean()), net=float(replay["real_exposure"].mean())),
                     trade_days_per_year=float(replay["trade_days"][0]/years),
                     annual_traded_x_nav=replay["real_stock_turnover"]/average_nav/years,
                     annual_traded_x_nav_including_bil=float(replay["traded"][0]/average_nav/years),
                     fees=float(replay["fees"][0]), comparison=out["comparison"], data_checks=out["data_checks"])
        for name, sym in (("spy", self.spy), ("qqq", self.qqq)):
            if prices[sym].isna().any():
                raise RuntimeError("Incomplete benchmark sessions: " + name)
            r = prices[sym].pct_change(fill_method=None).reindex(replay["dates"]).to_numpy(dtype=float)
            m = metrics(r, rf)
            stats[name] = {k: m[k] for k in ("cagr", "sharpe", "max_dd")}
        monthly = {}
        for day, ret in zip(replay["dates"], returns):
            key = day.strftime("%Y-%m")
            monthly[key] = monthly.get(key, 1.0) * (1.0+float(ret))
        self.log("R6_STATS " + json.dumps(rounded(stats), separators=(",", ":"), allow_nan=False))
        self.log("R6_MONTHLY " + json.dumps({k: round(v-1, 4) for k, v in monthly.items()}, separators=(",", ":")))
        self.stats_written = True


    def select_members(self, constituents):
        self.members = [c.symbol for c in constituents]
        return self.members

    def past_history(self, names, bars, normalization=None):
        """At 10:00 on session t+1, history ends at session t's close."""
        if normalization is None:
            hist = self.history(names, bars, Resolution.DAILY)
        else:
            hist = self.history(names, bars, Resolution.DAILY, data_normalization_mode=normalization)
        if hist.empty:
            return hist
        stamps = pd.DatetimeIndex(hist.index.get_level_values(-1))
        if any(d >= self.time.date() for d in stamps.date):
            raise RuntimeError("Signal history includes the execution session")
        if any(d > CUTOFF for d in stamps.date):
            raise RuntimeError("Signal history exceeds the research boundary")
        return hist

    def load_fundamentals(self, names, signal_time):
        """Warm scalar snapshots only; do not warm holdings, orders or statistics."""
        signal = pd.Timestamp(signal_time).tz_localize(None)
        if signal.date() >= self.time.date() or signal.date() > CUTOFF:
            raise RuntimeError("Fundamental signal must precede execution and obey cutoff")
        month = signal.to_period("M")
        months = pd.period_range(month - 48, month, freq="M")
        result = {}
        for sym in names:
            cache = self.factor_cache.setdefault(sym, {})
            for period in months:
                stamp = signal if period == month else period.end_time.normalize() + pd.Timedelta(hours=16)
                key = stamp.to_pydatetime()
                if key not in cache:
                    if stamp > signal or stamp.date() > CUTOFF:
                        raise RuntimeError("Future fundamental snapshot requested")
                    fundamental = Fundamental.for_date(key, sym)
                    snapshot = fundamental_snapshot(fundamental, stamp)
                    self.fundamental_queries += 1
                    if not snapshot or not fundamental.has_fundamental_data:
                        self.fundamental_missing += 1
                    cache[key] = snapshot
            # Bound memory while preserving four years of scalar, dated observations.
            earliest = months[0].start_time
            cache = {stamp: snap for stamp, snap in cache.items() if earliest <= stamp <= signal}
            self.factor_cache[sym] = cache
            current = cache[signal.to_pydatetime()]
            result[sym] = dict(current=current, history=[snap for stamp, snap in sorted(cache.items())
                                                        if stamp < signal])
        return result
