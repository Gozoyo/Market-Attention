"""Round 6.2, part 1: data-driven factor weights from the training-period panel.

Input : JSON-lines panel exported by the QC factor-IC clone (one R62P line per
        signal month: ranks*2 of dv, gpa, accr inside the top-50 pool and the
        next-month return * 1e5; "x" marks a missing value).
Output: results JSON, the bootstrap draws (npz) and a monthly IC csv.

Everything here follows 20_第六轮6.2协议.md. Nothing in this file looks at
backtest Sharpe ratios.

Usage: python round62_weights.py <panel.jsonl> <out_dir>
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

FACTORS = ["dv", "gpa", "accr"]
PRIOR = np.array([0.5, 0.25, 0.25])
V = 1.0 / 12.0                      # variance of a uniform percentile score
LAMBDAS = np.concatenate([[0.0], np.logspace(-2, 2, 25)])
SEED, DRAWS, BLOCK = 585, 10_000, 3


# ---------- loading ----------

def _decode(text, scale):
    return np.array([np.nan if t == "x" else float(t) / scale for t in text.split(",")])


def load_panel(path):
    months = []
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if "R62P " not in line:
            continue
        rec = json.loads(line[line.index("R62P ") + 5:])
        ranks = np.column_stack([_decode(rec[k], 2.0) for k in ("d", "g", "a")])
        ret = _decode(rec["r"], 1e5)
        if len(ret) != rec["n"] or ranks.shape[0] != rec["n"]:
            raise ValueError("Length mismatch in " + rec["m"])
        months.append(dict(month=rec["m"], ranks=ranks, ret=ret, ic_qc=rec["ic"]))
    months.sort(key=lambda r: r["month"])
    if len({r["month"] for r in months}) != len(months):
        raise ValueError("Duplicate months in panel")
    return months


# ---------- building blocks ----------

def rank_avg(x):
    return pd.Series(x).rank(method="average").to_numpy()


def spearman(a, b):
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 3 or len(set(a[ok])) < 2 or len(set(b[ok])) < 2:
        return np.nan
    return float(np.corrcoef(rank_avg(a[ok]), rank_avg(b[ok]))[0, 1])


def scores(ranks):
    """F1 scores: percentile rank inside the pool, missing -> 0.5."""
    out = np.full(ranks.shape, 0.5)
    for k in range(ranks.shape[1]):
        ok = np.isfinite(ranks[:, k])
        if ok.any():
            out[ok, k] = rank_avg(ranks[ok, k]) / ok.sum()
    return out


def nw_t(values, lags=3):
    """Same HAC t as the Round 6 factor-IC project (Bartlett, 3 lags)."""
    x = np.asarray(values, float)
    n = len(x)
    resid = x - x.mean()
    meat = float(resid @ resid)
    for lag in range(1, min(lags, n - 1) + 1):
        meat += 2.0 * (1.0 - lag / (lags + 1.0)) * float(resid[lag:] @ resid[:-lag])
    se = np.sqrt(max(meat, 0.0)) / n
    return float(x.mean() / se) if se > 0 else np.nan


def simplex(raw):
    """Clip at zero and normalise. Returns nan if nothing is positive."""
    pos = np.clip(np.asarray(raw, float), 0.0, None)
    total = pos.sum(axis=-1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(total > 0, pos / total, np.nan)


def moments(month):
    """Per-month X'X, X'y and N for the pooled regression (protocol 3b)."""
    ok = np.isfinite(month["ret"])
    x = scores(month["ranks"])[ok] - 0.5
    y = rank_avg(month["ret"][ok]) / ok.sum() - 0.5
    return x.T @ x, x.T @ y, int(ok.sum())


def ridge_beta(xx, xy, n, lam):
    s, sxy = xx / n, xy / n
    c = max(float(PRIOR @ sxy) / float(PRIOR @ s @ PRIOR), 0.0)
    return np.linalg.solve(s + lam * V * np.eye(3), sxy + lam * V * c * PRIOR), c


def composite_ic(month, weights):
    return spearman(scores(month["ranks"]) @ weights, month["ret"])


# ---------- cross-validation ----------

def cv_scores(months, mom, folds):
    """folds: list of (train_idx, test_idx). Returns per-lambda monthly test ICs."""
    per_lambda = {lam: [] for lam in LAMBDAS}
    fallbacks = 0
    for train, test in folds:
        xx = sum(mom[i][0] for i in train)
        xy = sum(mom[i][1] for i in train)
        n = sum(mom[i][2] for i in train)
        for lam in LAMBDAS:
            beta, _ = ridge_beta(xx, xy, n, lam)
            w = simplex(beta)
            if not np.isfinite(w).all():       # every coefficient <= 0
                w, fallbacks = np.full(3, 1 / 3), fallbacks + 1
            per_lambda[lam] += [composite_ic(months[i], w) for i in test]
    table = np.array([per_lambda[lam] for lam in LAMBDAS])
    mean = np.nanmean(table, axis=1)
    se = np.nanstd(table, axis=1, ddof=1) / np.sqrt(np.isfinite(table).sum(axis=1))
    best = int(np.nanargmax(mean))
    one_se = max(i for i in range(len(LAMBDAS)) if mean[i] >= mean[best] - se[best])
    return dict(mean=mean, se=se, best=best, one_se=one_se, n_test=int(table.shape[1]), fallbacks=fallbacks, table=table)


def paired(a, b):
    """Mean and standard error of the month-by-month difference a - b."""
    diff = np.asarray(a, float) - np.asarray(b, float)
    return dict(mean=float(diff.mean()), se=float(diff.std(ddof=1) / np.sqrt(len(diff))), n=int(len(diff)))


# ---------- bootstrap ----------

def block_indices(n, block, draws, rng):
    blocks = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=(draws, blocks))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]) % n
    return idx.reshape(draws, -1)[:, :n]


def bootstrap(ic, mom, block, draws, seed):
    rng = np.random.default_rng(seed)
    idx = block_indices(len(ic), block, draws, rng)
    sample = ic[idx]                                   # draws x months x 3
    mean, sd = sample.mean(axis=1), sample.std(axis=1, ddof=1)
    w_ic, w_ir = simplex(mean), simplex(mean / sd)
    xx = np.array([m[0] for m in mom])[idx].sum(axis=1)
    xy = np.array([m[1] for m in mom])[idx].sum(axis=1)
    w_ols = simplex(np.linalg.solve(xx, xy[:, :, None])[:, :, 0])
    return dict(ic=w_ic, ir=w_ir, ols=w_ols)


def describe(draws, center):
    ok = np.isfinite(draws).all(axis=1)
    d = draws[ok]
    out = dict(valid_draws=int(ok.sum()), mean=d.mean(axis=0).tolist(), center=list(map(float, center)))
    for name, lo, hi in (("p68", 16, 84), ("p90", 5, 95)):
        out[name] = {f: np.percentile(d[:, k], [lo, hi]).tolist() for k, f in enumerate(FACTORS)}
    out["share_dv_ge_half"] = float((d[:, 0] >= 0.5).mean())
    out["share_on_boundary"] = float((d.min(axis=1) <= 1e-12).mean())
    out["share_factor_zero"] = {f: float((d[:, k] <= 1e-12).mean()) for k, f in enumerate(FACTORS)}
    cov = np.cov(d[:, :2].T)
    inv = np.linalg.inv(cov)
    dist = lambda p: np.einsum("ij,jk,ik->i", p - center[:2], inv, p - center[:2])
    cloud = dist(d[:, :2])
    points = dict(F1=PRIOR, equal=np.full(3, 1 / 3), v41=np.array([1.0, 0.0, 0.0]))
    out["position"] = {k: dict(mahalanobis2=float(dist(p[None, :2])[0]),
                               share_farther=float((cloud > dist(p[None, :2])[0]).mean()))
                       for k, p in points.items()}
    return out


# ---------- main ----------

def main(panel_path, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    months = load_panel(panel_path)
    labels = [m["month"] for m in months]
    ic = np.array([[spearman(m["ranks"][:, k], m["ret"]) for k in range(3)] for m in months])
    ic_qc = np.array([[np.nan if v is None else v for v in m["ic_qc"]] for m in months], float)
    if not np.isfinite(ic).all():
        raise ValueError("A monthly IC is missing; the protocol assumes none are")
    mom = [moments(m) for m in months]

    result = dict(panel=str(Path(panel_path).name), months=len(months), first=labels[0], last=labels[-1],
                  pool_size=dict(min=int(min(len(m["ret"]) for m in months)), max=int(max(len(m["ret"]) for m in months))),
                  missing=dict(ret=int(sum(np.isnan(m["ret"]).sum() for m in months)),
                               **{f: int(sum(np.isnan(m["ranks"][:, k]).sum() for m in months)) for k, f in enumerate(FACTORS)}),
                  ic_check_max_abs_diff_vs_qc=float(np.nanmax(np.abs(ic - ic_qc))))

    mean, sd = ic.mean(axis=0), ic.std(axis=0, ddof=1)
    result["ic"] = {f: dict(mean=float(mean[k]), sd=float(sd[k]), ir=float(mean[k] / sd[k]), nw_t=nw_t(ic[:, k]),
                            hit=float((ic[:, k] > 0).mean())) for k, f in enumerate(FACTORS)}
    result["ic_time_corr"] = np.corrcoef(ic.T).tolist()
    cross = np.array([pd.DataFrame(m["ranks"], columns=FACTORS).corr(method="spearman", min_periods=3).to_numpy() for m in months])
    result["score_cross_corr_mean"] = np.nanmean(cross, axis=0).tolist()

    w_ic, w_ir = simplex(mean), simplex(mean / sd)
    xx, xy, n = sum(m[0] for m in mom), sum(m[1] for m in mom), sum(m[2] for m in mom)
    path = []
    for lam in LAMBDAS:
        beta, c = ridge_beta(xx, xy, n, lam)
        path.append(dict(lam=float(lam), beta=beta.tolist(), w=simplex(beta).tolist()))
    w_ols = np.array(path[0]["w"])
    result["weights"] = dict(ic=w_ic.tolist(), ic_ir=w_ir.tolist(), ols=w_ols.tolist(), prior=PRIOR.tolist(), prior_scale_c=c)
    result["full_sample_composite_ic"] = {name: float(np.mean([composite_ic(m, np.asarray(w)) for m in months]))
                                          for name, w in dict(ic=w_ic, ic_ir=w_ir, ols=w_ols, F1=PRIOR,
                                                              equal=np.full(3, 1 / 3), v41=np.array([1.0, 0, 0])).items()}
    result["path"] = path

    years = np.array([int(x[:4]) for x in labels])
    forward = [(np.where(years < y)[0], np.where(years == y)[0]) for y in sorted(set(years))[1:]]
    loyo = [(np.where(years != y)[0], np.where(years == y)[0]) for y in sorted(set(years))]
    for name, folds in (("cv_forward", forward), ("cv_leave_one_year_out", loyo)):
        cv = cv_scores(months, mom, folds)
        result[name] = dict(lambdas=LAMBDAS.tolist(), mean=cv["mean"].tolist(), se=cv["se"].tolist(), n_test=cv["n_test"],
                            fallbacks=cv["fallbacks"],
                            best=dict(lam=float(LAMBDAS[cv["best"]]), w=path[cv["best"]]["w"], score=float(cv["mean"][cv["best"]])),
                            one_se=dict(lam=float(LAMBDAS[cv["one_se"]]), w=path[cv["one_se"]]["w"], score=float(cv["mean"][cv["one_se"]]),
                                        at_grid_max=bool(cv["one_se"] == len(LAMBDAS) - 1)),
                            folds=[dict(train=len(a), test=len(b)) for a, b in folds])
        if name == "cv_forward":
            # Not in the protocol (added after seeing the curve): the grey band is the
            # uncertainty of each level, but every lambda is scored on the same months,
            # so differences between lambdas are better judged month by month. Fixed
            # weights are scored on the same test months as a yardstick.
            test = np.concatenate([b for _, b in folds])
            fixed = {k: np.array([composite_ic(months[i], w) for i in test])
                     for k, w in dict(F1=PRIOR, equal=np.full(3, 1 / 3), v41=np.array([1.0, 0, 0])).items()}
            result["post_hoc"] = dict(
                note="not pre-specified; computed after the cross-validation curve was seen",
                test_months=int(len(test)),
                fixed_weight_score={k: dict(mean=float(v.mean()), se=float(v.std(ddof=1) / np.sqrt(len(v)))) for k, v in fixed.items()},
                paired_prior_end_minus_data_end=paired(cv["table"][-1], cv["table"][0]),
                paired_F1_minus_equal=paired(fixed["F1"], fixed["equal"]),
                paired_F1_minus_v41=paired(fixed["F1"], fixed["v41"]),
                paired_equal_minus_data_end=paired(fixed["equal"], cv["table"][0]))

    result["bootstrap"] = {}
    for block in (BLOCK, 1, 6):
        draws = bootstrap(ic, mom, block, DRAWS, SEED)
        result["bootstrap"][f"block{block}"] = dict(ic=describe(draws["ic"], w_ic), ic_ir=describe(draws["ir"], w_ir),
                                                    ols=describe(draws["ols"], w_ols))
        if block == BLOCK:
            np.savez_compressed(out / "bootstrap_draws.npz", **draws)
    result["settings"] = dict(seed=SEED, draws=DRAWS, block=BLOCK, v=V, lambdas=len(LAMBDAS))

    pd.DataFrame(ic, index=labels, columns=FACTORS).round(6).to_csv(out / "monthly_ic.csv", index_label="signal_month")
    (out / "weights.json").write_text(json.dumps(result, indent=1, ensure_ascii=False))
    return result


if __name__ == "__main__":
    summary = main(sys.argv[1], sys.argv[2])
    print(json.dumps({k: summary[k] for k in ("months", "first", "last", "pool_size", "missing", "ic_check_max_abs_diff_vs_qc")}, indent=1))
