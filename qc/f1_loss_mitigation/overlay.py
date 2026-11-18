from AlgorithmImports import *
from datetime import date, datetime, timedelta
import json
import re
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf
import factor_lib
from signals import RULES, evaluate, weighted_correlation, training_seed
from feature_payload import DATA
from hedge_rules import FEE, HEDGES
from hedge_book import HedgeBook
from protection_rules import drawdown_state, ewma_annual_volatility
from factor_lib import FACTORS, compute_factors, rank_scores, fundamental_snapshot
try:
    from protection_reference import REFERENCE_EQUITY, REFERENCE_PROVENANCE
except ImportError:
    REFERENCE_EQUITY = {}
    REFERENCE_PROVENANCE = {}


PROTECTION_CANDIDATES = {
    "DD3": (0.03, 0.50, 5),
    "DD5": (0.05, 0.50, 5),
    # Feedback variants respond to the long underwater periods seen in DD3/DD5.
    "DD5_REC75_3": (0.05, 0.75, 3),
    "DD5_REC90_2": (0.05, 0.90, 2),
}



WINDOWS = {
    "c1Scout": ("2011-01-01", "2026-11-01", "etf"),
    "IS": ("2015-01-01", "2020-01-01", "etf"),
    "pre": ("2009-08-01", "2014-12-31", "etf"),
    "S": ("2000-01-01", "2009-12-31", "coarse"),
    # Forward windows, run once after F1 was frozen (2026-11-13).
    "fwd": ("2020-01-01", "2026-10-31", "etf"),
    "all": ("2015-01-01", "2026-10-31", "etf"),
    "covid": ("2020-02-01", "2020-08-01", "etf"),
    "oosB": ("2022-04-01", "2022-10-01", "etf"),
    "oosA": ("2024-01-01", "2024-07-01", "etf"),
    "lday": ("2025-01-01", "2025-07-01", "etf"),
    "oosC": ("2026-05-01", "2026-11-01", "etf"),
}


CUTOFF = date(2026, 11, 12)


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


def market_cap_order(dv_order, caps, issuer_ids):
    """Company market cap is not summed across share classes; DV breaks cap ties."""
    valid = [s for s in dv_order if s in caps and np.isfinite(caps[s]) and caps[s] > 0]
    order = dedupe(sorted(valid, key=lambda s: caps[s], reverse=True), issuer_ids)
    ranks = {issuer_key(s, issuer_ids): i + 1 for i, s in enumerate(order)}
    return order, {s: ranks[issuer_key(s, issuer_ids)] for s in valid}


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


class BpsFeeModel(FeeModel):
    def __init__(self):
        super().__init__()

    def get_order_fee(self, parameters):
        value = abs(parameters.order.quantity) * parameters.security.price
        return OrderFee(CashAmount(0.001 * value, "USD"))


class ContractFeeModel(FeeModel):
    def get_order_fee(self, parameters):
        return OrderFee(CashAmount(FEE * abs(parameters.order.quantity), "USD"))


class FeeInitializer(BrokerageModelSecurityInitializer):
    def __init__(self, brokerage_model, seeder):
        super().__init__(brokerage_model, seeder)

    def initialize(self, security):
        super().initialize(security)
        security.set_fee_model(ContractFeeModel() if security.type == SecurityType.OPTION else BpsFeeModel())


RISK_AVERSION = 2.5
FORM_SOURCES = {
    "V41": "Version 4.1; project IS 2015-2019",
    "F1": "Bender-Wang 2016; Fitzgibbons et al. 2017; protocol rank integration",
    "F2": "MSCI positive score map; protocol liquidity tilt",
    "F3": "MSCI positive score map; protocol broad liquidity tilt",
    "F4": "Ghayur-Heaney-Platt 2018; protocol portfolio blend",
    "F5": "Grinold-Kahn 2000; Ledoit-Wolf 2004; fixed IC=.05, lambda=2.5",
}


def parse_run(run):
    parts = run.split("@")
    if len(parts) != 2 or parts[1] not in WINDOWS:
        raise ValueError("Use <form>|<weights>|<opts>@IS, @pre or @S")
    fields = parts[0].split("|")
    if len(fields) != 3 or fields[0] not in FORM_SOURCES:
        raise ValueError("Form must be F1, F2, F3, F4, F5 or V41")
    form, weight_text, options = fields
    cfg = dict(form=form, P=30 if form == "F3" else 50, K=15, B=30,
               cap=0.10 if form == "F3" else 0.20, te=0.04, ins="none",
               risk="vc15", vc=0.15, mf=0, hs=0, source=FORM_SOURCES[form])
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
        match = re.fullmatch(r"(p|k|b|mf|hs)([1-9]\d*)|(cap|te|vc)(\d+(?:\.\d*)?|\.\d+)|ins(none|fmom)", token)
        if match is None:
            raise ValueError("Invalid option: " + token)
        key = match[1] or match[3] or "ins"
        if key in seen:
            raise ValueError("Duplicate option: " + key)
        seen.add(key)
        if match[1]:
            cfg[{"p": "P", "k": "K", "b": "B", "mf": "mf", "hs": "hs"}[key]] = int(match[2])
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
        raise ValueError("Invalid dates or end date beyond the data cutoff")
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


def tracking_error(weights, benchmark, names, cov):
    delta = np.array([weights.get(s, 0.0) - benchmark.get(s, 0.0) for s in names])
    return float(np.sqrt(max(0.0, delta @ cov @ delta)))


def optimize_f5(close, pool, dv, z, cap, te):
    benchmark_names = pool[:30]
    raw = np.array([float(dv[s]) for s in benchmark_names])
    benchmark = dict(zip(benchmark_names, raw / raw.sum()))
    diag = dict(fallback=False, fallback_reason=None, risk_aversion=RISK_AVERSION)
    cov = None
    try:
        cov = covariance_252(close, pool)
        n = len(pool)
        if n * cap < 1 - 1e-12:
            raise ValueError("Infeasible cap")
        b = np.array([benchmark.get(s, 0.0) for s in pool])
        alpha = .05 * np.sqrt(np.maximum(0.0, np.diag(cov))) * z.reindex(pool).to_numpy()
        objective_scale = max(float(np.diag(cov).mean()), 1e-12)
        fun = lambda w: float((.5 * RISK_AVERSION * w @ cov @ w - alpha @ w) / objective_scale)
        jac = lambda w: (RISK_AVERSION * cov @ w - alpha) / objective_scale
        initial = b if b.max() <= cap else np.ones(n) / n
        result = minimize(fun, initial, jac=jac, method="SLSQP", bounds=[(0.0, cap)] * n,
                          constraints=[dict(type="eq", fun=lambda w: w.sum() - 1.0,
                                            jac=lambda w: np.ones(n)),
                                       dict(type="ineq", fun=lambda w: (te**2 - (w-b) @ cov @ (w-b)) / te**2,
                                            jac=lambda w: -2 * cov @ (w-b) / te**2)],
                          options=dict(maxiter=500, ftol=1e-12))
        w = np.asarray(result.x, dtype=float)
        if (not result.success or not np.isfinite(w).all() or abs(w.sum()-1) > 1e-8
                or w.min() < -1e-9 or w.max() > cap + 1e-9
                or (w-b) @ cov @ (w-b) > te**2 + 1e-10):
            raise ValueError("Solver validation: " + str(result.message))
        w = np.maximum(w, 0.0)
        w /= w.sum()
        weights = {s: float(x) for s, x in zip(pool, w) if x > 0}
    except Exception as error:
        weights = benchmark.copy()
        diag.update(fallback=True, fallback_reason=str(error)[:160])
    diag["benchmark_exceeds_cap"] = bool(max(benchmark.values()) > cap + 1e-9)
    diag["ex_ante_te"] = tracking_error(weights, benchmark, pool, cov) if cov is not None else None
    return weights, diag


def combine_issuer_books(books, dv, issuer_ids=None):
    """Merge the union of alias and company-ID links before applying portfolio risk."""
    candidates = list(dict.fromkeys(s for book in books for s in book))
    parent = {s: s for s in candidates}

    def find(s):
        while parent[s] != s:
            parent[s] = parent[parent[s]]
            s = parent[s]
        return s

    aliases = {ticker: i for i, pair in enumerate(SHARE_CLASSES) for ticker in pair}
    seen = {}
    for s in candidates:
        keys = []
        if s.value in aliases:
            keys.append(("alias", aliases[s.value]))
        if issuer_ids and issuer_ids.get(s):
            keys.append(("company", issuer_ids[s]))
        for key in keys:
            if key in seen:
                parent[find(s)] = find(seen[key])
            else:
                seen[key] = s
    reps = {}
    for s in sorted(candidates, key=lambda s: float(dv[s]), reverse=True):
        reps.setdefault(find(s), s)
    weights = dict.fromkeys(reps.values(), 0.0)
    for book in books:
        for s, w in book.items():
            weights[reps[find(s)]] += float(w) / len(books)
    return weights


def form_book(cfg, close, dv, ranked, scores, old, v41_old, issuer_ids=None):
    pool = ranked[:cfg["P"]]
    v41_names = buffered_names(ranked[:50], v41_old, 15)
    v41 = dict(zip(v41_names, capped([float(dv[s]) for s in v41_names])))
    form = cfg["form"]
    diag = {}
    full = composite(scores.reindex(pool), cfg["weights"])
    non_dv = composite(scores.reindex(pool), cfg["weights"], True)
    if form == "V41":
        weights, names = v41.copy(), v41_names
    elif form == "F1":
        order = sorted(pool, key=lambda s: -float(full[s]))
        names = buffered(order, old, cfg["K"], cfg["B"])
        weights = dict(zip(names, capped([float(dv[s]) for s in names], cfg["cap"])))
    elif form in ("F2", "F3"):
        names = v41_names if form == "F2" else pool
        # F2 may keep a V41 name outside a smaller tilt pool: give it neutral z.
        multiplier = score_map(zscores(non_dv)).reindex(names).fillna(1.0)
        weights = dict(zip(names, capped([float(dv[s] * multiplier[s]) for s in names], cfg["cap"])))
    elif form == "F4":
        names = sorted(pool, key=lambda s: -float(non_dv[s]))[:cfg["K"]]
        factor = dict.fromkeys(names, 1.0 / len(names))
        weights = combine_issuer_books((v41, factor), dv, issuer_ids)
    else:
        weights, diag = optimize_f5(close, pool, dv, zscores(full), cfg["cap"], cfg["te"])
        names = list(weights)
    return weights, names, v41_names, v41, diag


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


class Round6MultiFactor(QCAlgorithm):


    def initialize(self):
        self.run_name = self.get_parameter("run", "V41||@IS")
        self.cfg, (start, end, self.uni) = parse_run(self.run_name)
        # Deliberately duplicated here: this is an initialize-time hard boundary.
        if date.fromisoformat(end) > CUTOFF:
            raise ValueError("End date must not exceed the data cutoff")
        self.window = (start, end)
        self.set_start_date(*map(int, start.split("-")))
        self.set_end_date(*map(int, end.split("-")))
        self.set_cash(START_CASH)
        # Session-close stamps make the date checks and benchmark alignment explicit.
        self.settings.daily_precise_end_time = True
        self.set_security_initializer(FeeInitializer(
            self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices)))
        self.universe_settings.resolution = Resolution.DAILY
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.qqq = self.add_equity("QQQ", Resolution.DAILY).symbol
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        self.aux = {self.spy, self.qqq, self.bil}
        self.members, self.lst, self.base = [], [], {}
        self.dv_rank = {}
        self.mcap_rank = {}
        self.scale, self.band, self.vol_target = 1.0, 0.10, self.cfg["vc"]
        self.hedge = 0.0
        self.candidate = self.get_parameter("candidate", "")
        if self.candidate not in (*RULES, *HEDGES, "B4", "C1_HISTORY", *PROTECTION_CANDIDATES, "EW94", "EW85"):
            raise ValueError("Choose a registered F1 overlay")
        replay = self.get_parameter("selection_replay", "false") == "true"
        self.replay_book = None
        if replay:
            key = self.run_name.split("@", 1)[1]
            self.replay_book = DATA.get("selections", {}).get(key, {}).get("rows")
            if not self.replay_book:
                raise ValueError("No dated B0 selections for this window")
        self.multiplier = float(self.get_parameter("multiplier", "1.0"))
        if not 0 <= self.multiplier <= 1:
            raise ValueError("B4 multiplier must be between zero and one")
        self.m2_cut = float(self.get_parameter("m2_cut", "0.5"))
        if not 0 <= self.m2_cut <= 1:
            raise ValueError("M2 cut must be between zero and one")
        if self.cfg["form"] != "F1" or self.cfg["K"] != 15:
            raise ValueError("The overlay requires the fixed 15-stock F1")
        self.raw_scale, self.deployed_multiplier = 1.0, 1.0
        self.decision = None
        self.decision_counts = [0, 0, 0]
        self.transition_rows = []
        self.logged_action_days = set()
        self.borrow_cost = 0.0
        self.corr_state = training_seed(DATA["c1"], date.fromisoformat(start))
        self.option_book = None
        self.finance_cost = 0.
        if self.candidate in HEDGES:
            budget = 0.024 if self.candidate == "PUT24" else 0.012
            self.option_book = HedgeBook(self, HEDGES[self.candidate], budget)
        protection_spec = PROTECTION_CANDIDATES.get(self.candidate)
        self.protection_threshold = protection_spec[0] if protection_spec else None
        self.protection_recovery_fraction = protection_spec[1] if protection_spec else 0.5
        self.protection_recovery_sessions = protection_spec[2] if protection_spec else 5
        self.reference_high = float(START_CASH)
        self.reference_defensive = False
        self.reference_recovery_count = 0
        self.reference_drawdown = 0.0
        self.reference_nav = float(START_CASH)
        self.reference_rows = []
        self.protection_trigger_date = None
        self.protection_restore_date = None
        if self.candidate in PROTECTION_CANDIDATES and not REFERENCE_EQUITY:
            raise ValueError("Drawdown protection requires an independent cached F1 reference path")
        exposure = Chart("F1 Exposure")
        for name in ("Long", "Net", "Target", "State", "Option Delta"):
            exposure.add_series(Series(name, SeriesType.LINE, 0))
        self.add_chart(exposure)
        if self.candidate == "C1_HISTORY":
            chart = Chart("F1 Correlation")
            chart.add_series(Series("C1", SeriesType.LINE, 0))
            self.add_chart(chart)
        self.last_trade_day = None
        self.hedge_rows = []
        self.pending_rebalance = False
        self.rec, self.selection_records = {}, []
        self.trade_days, self.all_trade_days = set(), set()
        self.traded = self.traded_all = 0.0
        self.rebuild_failures = self.risk_data_gaps = 0
        self.mcap_missing_observations = 0
        self.order_failures = 0
        self.stats_written = False
        self.v41_names, self.form_names = [], []
        self.factor_cache = {}
        self.extra_records = []
        self.pending_hold_log = None
        self.hold_logs = set()
        self.fundamental_missing = 0
        self.fundamental_queries = 0
        self.set_runtime_statistic("Run", self.run_name)
        if self.replay_book is None:
            if self.uni == "coarse":
                self.add_universe(self.select_coarse)
            else:
                self.add_universe(self.universe.etf(self.spy, self.universe_settings, self.select_members))
        self.set_benchmark(self.spy)
        self.schedule.on(self.date_rules.every_day(self.spy),
                         self.time_rules.after_market_open(self.spy, 30), self.daily)


    def select_members(self, constituents):
        self.members = [c.symbol for c in constituents]
        return self.members


    def select_coarse(self, coarse):
        top = sorted([c for c in coarse if c.has_fundamental_data and c.price > 5],
                     key=lambda c: c.dollar_volume, reverse=True)[:500]
        self.members = [c.symbol for c in top]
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


    def market_caps_as_of(self, names, signal_time):
        """Freeze Morningstar values at the signal close, including its availability lag."""
        stamp = pd.Timestamp(signal_time).to_pydatetime().replace(tzinfo=None)
        if stamp.date() >= self.time.date() or stamp.date() > CUTOFF:
            raise RuntimeError("Fundamentals must precede the execution session")
        caps, issuers = {}, {}
        for sym in names:
            # ForDate shifts the data date back one day: date T data is available on T+1.
            # No present-day snapshot and no reconstruction from today's share count.
            fundamental = Fundamental.for_date(stamp, sym)
            if not fundamental.has_fundamental_data:
                continue
            cap = float(fundamental.market_cap)
            if np.isfinite(cap) and cap > 0:
                caps[sym] = cap
            company = fundamental.company_reference.company_id
            if company:
                issuers[sym] = str(company)
        self.mcap_missing_observations += len(names) - len(caps)
        return caps, issuers


    def daily(self):
        if self.time.date() > CUTOFF:
            raise RuntimeError("Research boundary exceeded")
        # Record the previous close after its MOC orders have fully settled.
        if self.last_trade_day is not None:
            self.record(self.last_trade_day)
        short_value = sum(-float(kv.value.holdings_value) for kv in self.portfolio if kv.value.quantity < 0 and kv.key.security_type == SecurityType.EQUITY)
        if short_value > 0:                              # borrow fee on shorts, 0.5% a year
            fee = short_value * 0.005 / 252
            self.borrow_cost += fee
            self.portfolio.set_cash(float(self.portfolio.cash) - fee)
        if self.option_book is not None and float(self.portfolio.cash) < 0:
            # Explicit upper bound used for temporary borrowing after exercise
            # or settlement. Ordinary premiums are funded from reserved cash.
            fee = -float(self.portfolio.cash) * .06 / 252
            self.finance_cost += fee
            self.portfolio.set_cash(float(self.portfolio.cash)-fee)
        today = self.time.date()
        first = self.last_trade_day is None or (today.year, today.month) != (
            self.last_trade_day.year, self.last_trade_day.month)
        self.last_trade_day = today
        changed = False
        if first:
            if self.replay_book is not None:
                changed = self.rebuild_from_b0(today)
            elif self.members:
                changed = self.rebuild()
            else:
                self.rebuild_failures += 1
            self.pending_rebalance = self.pending_rebalance or changed
            # Do not replace a missed month-end signal with later intra-month prices.
        if not self.base:
            if self.pending_rebalance:
                self.rebalance()
                self.pending_rebalance = False
            return
        if self.candidate in ("EW94", "EW85"):
            scale = self.ewma_risk_scale(0.94 if self.candidate == "EW94" else 0.85)
        else:
            scale = self.risk_scale() if self.cfg["risk"] == "vc15" else 1.0
        if scale is None:
            return
        hedge, trend = 0.0, None
        if (self.cfg["mf"] or self.cfg["hs"] or self.candidate == "X7"
                or self.candidate == "TREND50" or self.candidate == "M2_TREND"):
            # Market state: SPY's last close against its own moving average (200 days unless mf sets it).
            window = self.cfg["mf"] or (50 if self.candidate == "M2_TREND" else 200)
            spy_hist = self.past_history([self.spy], window)
            if not spy_hist.empty:
                closes = spy_hist["close"]
                if len(closes) >= window:
                    trend = float(closes.iloc[-1]) < float(closes.mean())
                    if trend:
                        if self.cfg["mf"]:
                            scale = 0.0
                        hedge = -self.cfg["hs"] / 100.0
        if self.candidate == "C1_HISTORY":
            if self.correl is not None:
                self.plot("F1 Correlation", "C1", self.correl)
            self.pending_rebalance = False
            return
        if self.candidate == "B4":
            trigger, multiplier = False, self.multiplier
        elif self.candidate in PROTECTION_CANDIDATES:
            trigger = self.update_reference_state()
            multiplier = 0.5 if trigger else 1.0
        elif self.candidate in ("EW94", "EW85"):
            trigger, multiplier = False, 1.0
        else:
            history = self.past_history([self.spy], 1)
            decision_session = history.index.get_level_values(-1)[-1].date() if not history.empty else None
            flags = {k: known.get(decision_session.isoformat()) if decision_session else None
                     for k, known in DATA["flags"].items()}
            flags["TREND50"] = trend
            if self.option_book is not None:
                rule = self.option_book.schedule
                trigger = evaluate(rule, flags) if rule in RULES else False
                self.option_book.prepare(first, trigger, scale)
                if rule == "volatility":
                    scale = 1.
                # Cash reserve includes the annual gross premium envelope.
                multiplier = min(1., .98 / max(scale, 1e-9))
                if self.option_book.delta_only:
                    multiplier = max(0., multiplier-self.option_book.delta_cut/max(scale, 1e-9))
            else:
                if "C1" in RULES[self.candidate][1]:
                    flags["C1"] = self.corr_state.observe(today, self.correl)
                trigger = evaluate(self.candidate, flags)
                multiplier = (1. - self.m2_cut) if trigger else 1.
        self.decision_counts[2 if trigger is None else int(trigger)] += 1
        if self.decision != trigger:
            self.transition_rows.append((today.isoformat(), trigger))
        self.decision = trigger
        # Preserve the baseline cap's band on the unscaled target. Changes in the
        # timing multiplier force a close rebalance independently of that band.
        baseline_rebalance = self.pending_rebalance or abs(scale - self.raw_scale) > self.band
        if baseline_rebalance:
            self.raw_scale = scale
        if baseline_rebalance or multiplier != self.deployed_multiplier or hedge != self.hedge:
            self.deployed_multiplier = multiplier
            self.scale, self.hedge = self.raw_scale * multiplier, hedge
            self.rebalance()
            self.pending_rebalance = False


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


    def rebuild_from_b0(self, today):
        # Use only the reference run with this exact period start and reset.
        # Recover full precision weights from the same trailing 63 price-volume
        # bars, and fail rather than change the equity sleeve if they disagree.
        diagnostic = self.replay_book.get(today.isoformat())
        if diagnostic is None or diagnostic["signal_date"] >= today.isoformat():
            raise RuntimeError(f"Missing or invalid dated B0 selection: {today}")
        names = diagnostic["names"]
        if len(names) != 15:
            raise RuntimeError(f"Reference B0 does not contain 15 stocks: {today}")
        symbols = [self.add_equity(item["symbol"], Resolution.DAILY).symbol for item in names]
        history = self.past_history(symbols, 63)
        px = history["close"].unstack(0).sort_index()
        volume = history["volume"].unstack(0).reindex_like(px)
        dollars = (px*volume).mean().reindex(symbols).to_numpy(float)
        replay = capped(dollars, self.cfg["cap"])
        if not np.allclose(replay, [x["weight"] for x in names], rtol=0, atol=5.00001e-7):
            raise RuntimeError(f"Recomputed B0 weights disagree: {today}")
        self.base = dict(zip(symbols, replay))
        self.lst = symbols
        self.dv_rank = dict(zip(symbols, (x["dv_rank"] for x in names)))
        self.mcap_rank = {s: item["mcap_rank"] for s, item in zip(symbols,names) if item["mcap_rank"] is not None}
        self.selection_records.append(diagnostic)
        self.pending_hold_log = diagnostic
        self.log("R6_SELECTION " + json.dumps(rounded(diagnostic), separators=(",", ":"), allow_nan=False))
        return True


    def rebuild(self):
        syms = [s for s in self.members if s not in self.aux]
        if not syms:
            return False
        hist = self.past_history(syms, 253)
        if hist.empty:
            self.rebuild_failures += 1
            return False
        close = hist["close"].unstack(0).sort_index()
        volume = hist["volume"].unstack(0).reindex_like(close)
        enough = close.count() >= 252
        dv = (close * volume).iloc[-63:].mean()[enough].dropna().sort_values(ascending=False)
        dv = dv[np.isfinite(dv) & (dv > 0)]
        ranked = dedupe(list(dv.index))
        if not ranked:
            self.rebuild_failures += 1
            return False
        signal_time = close.index[-1]
        caps, issuer_ids = self.market_caps_as_of(list(dv.index), signal_time)
        _, mcap_rank = market_cap_order(list(dv.index), caps, issuer_ids)
        pool = ranked[:self.cfg["P"]]
        diagnostic_pool = ranked[:max(50, self.cfg["P"])]
        fundamentals = self.load_fundamentals(diagnostic_pool, signal_time)
        spy_hist = self.past_history([self.spy], 253)
        spy_close = (spy_hist["close"].unstack(0).sort_index()[self.spy]
                     if not spy_hist.empty else pd.Series(dtype=float))
        spy_close = spy_close.loc[pd.DatetimeIndex(spy_close.index).date <= signal_time.date()]
        raw_factors = compute_factors(diagnostic_pool, close.reindex(columns=diagnostic_pool),
                                     volume.reindex(columns=diagnostic_pool), fundamentals,
                                     spy_close, signal_time)
        raw_factors = raw_factors.reindex(index=diagnostic_pool, columns=list(FACTORS))
        # Eligibility, order and numeric DV values are exactly the reference's calculation.
        raw_factors["dv"] = dv.reindex(diagnostic_pool)
        scores = rank_scores(raw_factors, pool)
        weights, form_names, reference_names, reference, construction = form_book(
            self.cfg, close, dv, ranked, scores, self.form_names, self.v41_names, issuer_ids)
        self.form_names, self.v41_names = form_names, reference_names
        insurance = None
        if self.cfg["ins"] == "fmom":
            weights, insurance = insurance_book(close, weights, ranked[:50])
        self.base, self.lst = weights, list(weights)
        self.dv_rank = {s: i + 1 for i, s in enumerate(ranked)}
        self.mcap_rank = mcap_rank
        selected = self.lst
        dv_ranks = [self.dv_rank[s] for s in selected if s in self.dv_rank]
        cap_ranks = [mcap_rank[s] for s in selected if s in mcap_rank]
        diagnostic = dict(signal_date=signal_time.date().isoformat(),
                          execution_date=self.time.date().isoformat(), pool=len(pool),
                          scored=len(pool), held=len(selected),
                          avg_dv_rank=float(np.mean(dv_ranks)) if dv_ranks else None,
                          top15_dv_share=sum(r <= 15 for r in dv_ranks) / len(selected) if selected else None,
                          dv_rank_coverage=len(dv_ranks) / len(selected) if selected else None,
                          avg_mcap_rank=float(np.mean(cap_ranks)) if cap_ranks else None,
                          mcap_rank_coverage=len(cap_ranks) / len(selected) if selected else None,
                          mcap_universe_coverage=len(caps) / len(dv),
                          names=[dict(symbol=s.value, dv_rank=self.dv_rank.get(s),
                                      mcap_rank=mcap_rank.get(s), weight=round(float(weights[s]), 6))
                                 for s in selected])
        if insurance is not None:
            diagnostic["factor_momentum"] = insurance
        if self.cfg["form"] == "F5":
            diagnostic["f5"] = construction
        self.selection_records.append(diagnostic)
        self.log("R6_SELECTION " + json.dumps(rounded(diagnostic), separators=(",", ":"), allow_nan=False))
        all_names = list(dict.fromkeys(list(weights) + list(reference)))
        active = .5 * (sum(abs(weights.get(s, 0.0) - reference.get(s, 0.0)) for s in all_names)
                       + abs(sum(weights.values()) - sum(reference.values())))
        benchmark_names = ranked[:30]
        benchmark_raw = np.array([float(dv[s]) for s in benchmark_names])
        benchmark = dict(zip(benchmark_names, benchmark_raw / benchmark_raw.sum()))
        # Keep the shrinkage universe fixed; F5 diagnostics use its solver covariance.
        te_names = list(dict.fromkeys(diagnostic_pool + list(weights) + benchmark_names))
        try:
            cov = covariance_252(close, te_names)
            te = tracking_error(weights, benchmark, te_names, cov)
        except ValueError:
            te = None
        diagnostic_scores = rank_scores(raw_factors, diagnostic_pool)
        ranks, coverage = {}, {}
        for f in FACTORS:
            valid = raw_factors[f].reindex(selected).notna()
            coverage[f] = float(valid.mean()) if len(valid) else 0.0
            # Missing values contribute neutral ranks only if the factor is available somewhere.
            ranks[f] = (float(diagnostic_scores[f].reindex(selected).mean())
                        if raw_factors[f].notna().any() else None)
        previous = self.extra_records[-1]["weights"] if self.extra_records else {}
        union = set(weights) | set(previous)
        turnover = .5 * (sum(abs(weights.get(s, 0) - previous.get(s, 0)) for s in union)
                          + abs(sum(weights.values()) - sum(previous.values())))
        self.extra_records.append(dict(active_share=active, te=te, factor_ranks=ranks,
                                       factor_coverage=coverage, names=len(weights), weights=weights.copy(),
                                       target_turnover=turnover, fallback=construction.get("fallback", False)))
        self.pending_hold_log = diagnostic
        self.set_runtime_statistic("Names", str(len(weights)))
        self.set_runtime_statistic("Active share", "%.4f" % active)
        self.set_runtime_statistic("Ex ante TE", "NA" if te is None else "%.4f" % te)
        return True


    def log_monthly_holdings(self, session):
        event = self.pending_hold_log
        if event is None or session.isoformat() < event["execution_date"]:
            return
        month = event["execution_date"][:7]
        if month in self.hold_logs:
            return
        nav = float(self.portfolio.total_portfolio_value)
        actual = {kv.key.value: round(float(kv.value.holdings_value) / nav, 6)
                  for kv in self.portfolio if kv.value.invested}
        targets = {s.value: round(float(w * self.scale), 6) for s, w in self.base.items()}
        payload = dict(date=session.isoformat(), signal=event["signal_date"],
                       weights=actual, targets=targets, scale=round(self.scale, 6),
                       cash=round(1.0 - sum(actual.values()), 6), stage="settled_previous_close")
        self.log("R6B_HOLD " + json.dumps(payload, separators=(",", ":"), allow_nan=False))
        self.hold_logs.add(month)


    def extra_stats(self):
        rows = self.extra_records
        def avg(values):
            values = [x for x in values if x is not None and np.isfinite(x)]
            return float(np.mean(values)) if values else None
        return dict(form=self.cfg["form"], source=self.cfg["source"],
                    factor_weights=self.cfg["weights"], insurance=self.cfg["ins"],
                    avg_active_share_v41=avg([r["active_share"] for r in rows]),
                    avg_ex_ante_te_dv30=avg([r["te"] for r in rows]),
                    te_months=sum(r["te"] is not None for r in rows),
                    te_missing_months=sum(r["te"] is None for r in rows),
                    avg_factor_ranks={f: avg([r["factor_ranks"][f] for r in rows]) for f in FACTORS},
                    avg_factor_coverage={f: avg([r["factor_coverage"][f] for r in rows]) for f in FACTORS},
                    avg_names_monthly=avg([r["names"] for r in rows]),
                    avg_target_turnover=avg([r["target_turnover"] for r in rows]),
                    f5_fallback_months=sum(r["fallback"] for r in rows),
                    f5_fallback_share=avg([float(r["fallback"]) for r in rows]) if self.cfg["form"] == "F5" else 0.0,
                    fundamental_missing=self.fundamental_missing,
                    fundamental_queries=self.fundamental_queries,
                    protection_threshold=self.protection_threshold,
                    protection_first_trigger=self.protection_trigger_date,
                    protection_first_restore=self.protection_restore_date,
                    protection_reference_gaps=getattr(self, "reference_data_gaps", 0),
                    protection_recovery_fraction=self.protection_recovery_fraction if self.candidate in PROTECTION_CANDIDATES else None,
                    protection_recovery_sessions=self.protection_recovery_sessions if self.candidate in PROTECTION_CANDIDATES else None,
                    protection_reference_provenance=REFERENCE_PROVENANCE if self.candidate in PROTECTION_CANDIDATES else None,
                    protection_reference_days=len(REFERENCE_EQUITY) if self.candidate in PROTECTION_CANDIDATES else None,
                    ewma_annual_vol=getattr(self, "ewma_annual_vol", None),
                    annual_option_budget=(self.option_book.annual_budget if self.option_book else None),
                    diagnostics_convention="monthly unscaled target books; factor ranks in top max(50,p); TE annual LW252 vs raw DV30")


    def f1_spy_beta(self):
        hist = self.past_history([*self.base, self.spy], 253, DataNormalizationMode.ADJUSTED)
        if hist.empty:
            return None
        names = [*self.base, self.spy]
        prices = hist["close"].unstack(0).sort_index().reindex(columns=names).to_numpy(float)
        if prices.shape != (253, len(names)) or not np.isfinite(prices).all() or (prices <= 0).any():
            return None
        returns = prices[1:] / prices[:-1] - 1
        mkt = returns[:,-1]
        var = mkt.var(ddof=1)
        return float(np.cov(returns[:,:-1] @ list(self.base.values()), mkt)[0,1]/var) if var else None


    def ewma_risk_scale(self, decay):
        """Prior-close, current-basket EWMA volatility estimate, reinitialized on its rolling window."""
        hist = self.past_history(list(self.base), 253, DataNormalizationMode.ADJUSTED)
        if hist.empty:
            self.risk_data_gaps += 1
            return None
        names = list(self.base)
        px = hist["close"].unstack(0).sort_index().reindex(columns=names).to_numpy(float)
        if px.shape != (253, len(names)) or not np.isfinite(px).all() or (px <= 0).any():
            self.risk_data_gaps += 1
            return None
        weights = np.asarray([self.base[s] for s in names], dtype=float)
        self.ewma_annual_vol = ewma_annual_volatility(px, weights, decay)
        if self.ewma_annual_vol is None:
            self.risk_data_gaps += 1
            return None
        return 1.0 if self.ewma_annual_vol <= 0 else min(1.0, self.vol_target / self.ewma_annual_vol)


    def update_reference_state(self):
        """Use the independent F1 reference value at the latest completed session only."""
        hist = self.past_history([self.spy], 1)
        if hist.empty:
            self.reference_data_gaps = getattr(self, "reference_data_gaps", 0) + 1
            return self.reference_defensive
        signal_date = hist.index.get_level_values(-1)[-1].date().isoformat()
        reference = REFERENCE_EQUITY.get(signal_date)
        if reference is None or not np.isfinite(float(reference)) or float(reference) <= 0:
            self.reference_data_gaps = getattr(self, "reference_data_gaps", 0) + 1
            return self.reference_defensive
        self.reference_nav = float(reference)
        self.reference_high = max(self.reference_high, self.reference_nav)
        self.reference_drawdown = 1.0 - self.reference_nav / self.reference_high
        threshold = self.protection_threshold
        self.reference_defensive, self.reference_recovery_count, entered, restored = drawdown_state(
            self.reference_defensive, self.reference_recovery_count,
            self.reference_drawdown, threshold, self.protection_recovery_fraction,
            self.protection_recovery_sessions)
        if entered:
            self.protection_trigger_date = self.time.date().isoformat()
        if restored:
            self.protection_restore_date = self.time.date().isoformat()
        self.reference_rows.append(dict(date=self.time.date().isoformat(), reference_date=signal_date,
                                        nav=self.reference_nav, high=self.reference_high,
                                        drawdown=self.reference_drawdown,
                                        defensive=self.reference_defensive,
                                        recovery_count=self.reference_recovery_count))
        return self.reference_defensive


    def risk_scale(self):
        self.correl = None
        hist = self.past_history(list(self.base), 22)
        if hist.empty:
            self.risk_data_gaps += 1
            return None
        px = hist["close"].unstack(0).sort_index()
        if len(px) < 22 or any(s not in px.columns for s in self.base):
            self.risk_data_gaps += 1
            return None
        if self.candidate in ("C1", "X4", "X5", "C1_HISTORY"):
            prices = px.iloc[-22:].to_numpy(dtype=float)
            if np.isfinite(prices).all() and (prices > 0).all():
                strict_returns = prices[1:] / prices[:-1] - 1
                self.correl = weighted_correlation(strict_returns, [self.base[s] for s in px.columns])
        # Explicit ffill reproduces the reference pct_change() default.
        rets = px.ffill().pct_change(fill_method=None).iloc[1:].fillna(0.0)
        w = np.array([self.base[s] for s in rets.columns])
        vol = float((rets.to_numpy() @ w).std(ddof=1) * np.sqrt(252))
        return 1.0 if vol <= 0 else min(1.0, self.vol_target / vol)


    def rebalance(self):
        nav = float(self.portfolio.total_portfolio_value)
        weights = {s: float(w * self.scale) for s, w in self.base.items()}
        # Retain the reference's 1% residual-cash reserve when there is idle cash.
        # At scale=1 the stock target can be 100%, exactly as in v4.1.
        if self.securities[self.bil].price > 0 and self.securities[self.bil].is_tradable:
            reserve = .98 if self.option_book is not None else .99
            option_ratio = (sum(float(kv.value.holdings_value) for kv in self.portfolio
                                if kv.key.security_type == SecurityType.OPTION) / nav
                            if self.option_book is not None else 0.)
            weights[self.bil] = max(0., reserve - sum(weights.values()) - option_ratio)
        if self.cfg["hs"]:
            weights[self.spy] = self.hedge               # set after BIL, so short proceeds are not reinvested
        held = [kv.key for kv in self.portfolio if kv.value.invested and
                (self.option_book is None or (kv.key != self.spy and kv.key.security_type == SecurityType.EQUITY))]
        orders = []
        for sym in set(held) | set(weights):
            security = self.securities[sym]
            price = float(security.price)
            if price <= 0 or not security.is_tradable:
                continue
            if self.cfg["form"] == "F5":
                current = float(self.portfolio[sym].quantity) * price / nav
                if abs(weights.get(sym, 0.0) - current) <= 0.01 + 1e-12:
                    continue
            delta = int(weights.get(sym, 0.0) * nav / price) - self.portfolio[sym].quantity
            if delta != 0 and abs(delta) * price > 1e-4 * nav:
                orders.append((delta, sym))
        ordered = sorted(orders, key=lambda x: x[0])
        if self.cfg["form"] == "F5":
            # Small untraded legacy positions must not fund additional exposure.
            # Reserve the explicit fee at submission prices; next-close gaps remain.
            budget = nav - sum(float(kv.value.holdings_value) for kv in self.portfolio)
            for delta, sym in ordered:
                price = float(self.securities[sym].price)
                if delta > 0:
                    delta = min(delta, int(max(0.0, budget) / (price * 1.001)))
                    if delta * price <= .01 * nav:
                        continue
                    budget -= delta * price * 1.001
                else:
                    budget += -delta * price * .999
                self.market_on_close_order(sym, delta)
        else:
            for delta, sym in ordered:
                self.market_on_close_order(sym, delta)


    def on_order_event(self, event):
        if event.status == OrderStatus.INVALID:
            self.order_failures += 1
            self.log("R6_ORDER_ERROR " + str(event))
        if event.fill_quantity == 0:
            return
        if self.option_book is not None:
            self.option_book.on_fill(event, self.transactions.get_order_by_id(event.order_id))
        if event.symbol.security_type == SecurityType.OPTION:
            return
        notional = abs(float(event.fill_quantity) * float(event.fill_price))
        self.traded_all += notional
        self.all_trade_days.add(self.time.date())
        if event.symbol != self.bil:
            self.traded += notional
            self.trade_days.add(self.time.date())


    def record(self, session):
        nav = float(self.portfolio.total_portfolio_value)
        amounts, names = [], []
        long = 0.
        for kv in self.portfolio:
            if kv.value.invested and kv.key != self.bil and kv.key.security_type == SecurityType.EQUITY:
                amounts.append(float(kv.value.holdings_value))
                names.append(kv.key)
                if kv.key not in self.aux:
                    long += float(kv.value.holdings_value)
        ranks = [self.dv_rank[s] for s in names if s in self.dv_rank]
        cap_ranks = [self.mcap_rank[s] for s in names if s in self.mcap_rank]
        self.rec[session] = dict(nav=nav,
                                 gross=sum(abs(x) for x in amounts) / nav if nav > 0 else 0.0,
                                 net=sum(amounts) / nav if nav > 0 else 0.0,
                                 avg_dv_rank=float(np.mean(ranks)) if ranks else None,
                                 top15_dv_share=sum(r <= 15 for r in ranks) / len(names) if names else None,
                                 rank_coverage=len(ranks) / len(names) if names else None,
                                 avg_mcap_rank=float(np.mean(cap_ranks)) if cap_ranks else None,
                                 mcap_rank_coverage=len(cap_ranks) / len(names) if names else None)
        self.rec[session]["name_count"] = len(names)
        self.rec[session]["long"] = long / nav if nav > 0 else 0.
        if self.option_book is not None:
            option_delta = self.option_book.daily_delta_dollars()
            option_delta_nav = option_delta / nav if option_delta is not None and nav > 0 else None
            if option_delta_nav is not None:
                self.plot("F1 Exposure", "Option Delta", option_delta_nav)
            self.hedge_rows.append(dict(market_date=self.time.date().isoformat(),
                                        portfolio_session=session.isoformat(), nav=nav,
                                        stock_long_weight=self.rec[session]["long"],
                                        option_delta_dollars=option_delta,
                                        option_delta_nav=option_delta_nav))
        if self.candidate != "C1_HISTORY":
            # Recorded at the next morning after fills settle; the chart timestamps
            # use that observation time. Log transitions by actual execution date.
            row = self.rec[session]
            self.plot("F1 Exposure", "Long", row["long"])
            self.plot("F1 Exposure", "Net", row["net"])
            self.plot("F1 Exposure", "Target", self.scale)
            self.plot("F1 Exposure", "State", -1 if self.decision is None else int(self.decision))
            if (self.transition_rows and self.transition_rows[-1][0] == session.isoformat()
                    and session not in self.logged_action_days):
                self.log("F1_ACTION " + json.dumps(rounded(dict(
                    date=session.isoformat(), trigger=self.decision, actual_long=row["long"],
                    actual_net=row["net"], long_target=self.scale,
                    reference_drawdown=self.reference_drawdown if self.candidate in PROTECTION_CANDIDATES else None,
                    reference_nav=self.reference_nav if self.candidate in PROTECTION_CANDIDATES else None,
                    defensive=self.reference_defensive if self.candidate in PROTECTION_CANDIDATES else None)), allow_nan=False))
                self.logged_action_days.add(session)
        self.log_monthly_holdings(session)


    def benchmark_returns(self, dates):
        # Match v4.1's split/dividend-adjusted price-return convention.
        start = datetime.combine(date.fromisoformat(self.window[0]), datetime.min.time()) - timedelta(days=10)
        end = min(self.time, datetime.combine(date.fromisoformat(self.window[1]), datetime.max.time()))
        hist = self.history([self.spy, self.qqq, self.bil], start, end, Resolution.DAILY,
                            data_normalization_mode=DataNormalizationMode.ADJUSTED)
        if hist.empty:
            raise RuntimeError("QC benchmark history is empty")
        px = hist["close"].unstack(0).sort_index()
        px.index = pd.Index(pd.DatetimeIndex(px.index).date)
        px = px.groupby(level=0).last()
        if any(d > CUTOFF for d in px.index):
            raise RuntimeError("Benchmark history exceeds the research boundary")
        result = {}
        for sym in (self.spy, self.qqq, self.bil):
            if sym not in px.columns:
                if sym == self.bil and dates[-1] < date(2007, 5, 30):
                    result[sym] = np.zeros(len(dates))
                    continue
                raise RuntimeError("Missing benchmark history: " + sym.value)
            p = px[sym].where(px[sym] > 0).dropna()
            if sym != self.bil:
                if not any(d < dates[0] for d in p.index) or not set(dates).issubset(p.index):
                    raise RuntimeError("Incomplete benchmark sessions: " + sym.value)
            r = p.pct_change(fill_method=None).reindex(dates)
            if sym == self.bil:
                # No pre-inception backfill, and the first BIL observation earns zero.
                if len(p):
                    missing_after_start = [d for d in dates if d > p.index[0] and d not in p.index]
                    if missing_after_start:
                        raise RuntimeError("BIL is missing post-inception sessions")
                r = r.fillna(0.0)
            if r.isna().any():
                raise RuntimeError("Benchmark return alignment failed: " + sym.value)
            result[sym] = r.to_numpy(dtype=float)
        return result


    def on_end_of_algorithm(self):
        if self.stats_written:
            return
        if self.last_trade_day is not None:
            self.record(self.last_trade_day)
        if not self.rec:
            raise RuntimeError("No trading sessions recorded")
        dates = sorted(self.rec)
        rows = [self.rec[d] for d in dates]
        nav = np.array([START_CASH] + [r["nav"] for r in rows], dtype=float)
        r = nav[1:] / nav[:-1] - 1.0
        bench = self.benchmark_returns(dates)
        rf = bench[self.bil]
        daily_rows = [[d.isoformat(), float(n), float(ret), float(bil)]
                      for d, n, ret, bil in zip(dates, nav[1:], r, rf)]
        for offset in range(0, len(daily_rows), 50):
            self.log("R6_DAILY " + json.dumps(daily_rows[offset:offset + 50], separators=(",", ":"), allow_nan=False))
        for offset in range(0, len(self.hedge_rows), 50):
            self.log("R6_HEDGE " + json.dumps(self.hedge_rows[offset:offset + 50], separators=(",", ":"), allow_nan=False))
        years = len(r) / 252
        average_nav = float(nav.mean())
        def diagnostic_mean(key):
            x = [row[key] for row in rows if row[key] is not None]
            return float(np.mean(x)) if x else None
        out = dict(run=self.run_name, start=self.window[0], end=self.window[1], uni=self.uni,
                   **metrics(r, rf),
                   avg_exposure=dict(gross=diagnostic_mean("gross"), net=diagnostic_mean("net"),
                                     long=diagnostic_mean("long")),
                   candidate=self.candidate,
                   decision_counts=dict(clear=self.decision_counts[0], triggered=self.decision_counts[1],
                                        missing=self.decision_counts[2]),
                   borrow_cost=self.borrow_cost,
                   financing_cost=self.finance_cost,
                   option_diagnostics=dict(self.option_book.stats) if self.option_book is not None else None,
                   option_end_mark=(sum(float(kv.value.holdings_value) for kv in self.portfolio
                                        if kv.key.security_type == SecurityType.OPTION)
                                    if self.option_book is not None else None),
                   trade_days_per_year=len(self.trade_days) / years,
                   annual_traded_x_nav=self.traded / average_nav / years,
                   fees=float(self.portfolio.total_fees),
                   avg_dv_rank=diagnostic_mean("avg_dv_rank"),
                   top15_dv_share=diagnostic_mean("top15_dv_share"),
                   dv_rank_coverage=diagnostic_mean("rank_coverage"),
                   avg_mcap_rank=diagnostic_mean("avg_mcap_rank"),
                   mcap_rank_coverage=diagnostic_mean("mcap_rank_coverage"),
                   mcap_missing_observations=self.mcap_missing_observations,
                   annual_traded_x_nav_including_bil=self.traded_all / average_nav / years,
                   trade_days_per_year_including_bil=len(self.all_trade_days) / years,
                   days=len(r), rebuilds=len(self.selection_records),
                   rebuild_failures=self.rebuild_failures, risk_data_gaps=self.risk_data_gaps,
                   order_failures=self.order_failures,
                   benchmark_convention="QC split/dividend-adjusted price buy-and-hold, gross of trading costs")
        for name, sym in (("spy", self.spy), ("qqq", self.qqq)):
            st = metrics(bench[sym], rf)
            out[name] = {k: st[k] for k in ("cagr", "sharpe", "max_dd")}
        monthly = {}
        for d, ret in zip(dates, r):
            key = d.strftime("%Y-%m")
            monthly[key] = monthly.get(key, 1.0) * (1.0 + float(ret))
        monthly = {k: round(v - 1.0, 4) for k, v in monthly.items()}
        out.update(self.extra_stats())
        out["avg_names_daily"] = diagnostic_mean("name_count")
        out["annual_one_way_turnover"] = 0.5 * out["annual_traded_x_nav"]
        for key in ("sharpe", "cagr", "max_dd", "avg_active_share_v41", "avg_ex_ante_te_dv30", "avg_names_daily", "f5_fallback_share", "annual_traded_x_nav"):
            value = out.get(key)
            self.set_runtime_statistic(key, "NA" if value is None else "%.6f" % value)
        self.log("R6_STATS " + json.dumps(rounded(out), separators=(",", ":"), allow_nan=False))
        self.log("R6_MONTHLY " + json.dumps(monthly, separators=(",", ":"), allow_nan=False))
        for name, sym in (("SPY", self.spy), ("QQQ", self.qqq)):
            m = {}
            for d, ret in zip(dates, bench[sym]):
                key = d.strftime("%Y-%m")
                m[key] = m.get(key, 1.0) * (1.0 + float(ret))
            m = {k: round(v - 1.0, 4) for k, v in m.items()}
            self.log("R6_BENCH_" + name + " " + json.dumps(m, separators=(",", ":"), allow_nan=False))
        if self.transition_rows:
            for offset in range(0, len(self.transition_rows), 50):
                self.log("F1_TRANSITIONS " + json.dumps(self.transition_rows[offset:offset + 50]))
        self.stats_written = True
