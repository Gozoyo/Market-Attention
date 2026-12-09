"""Evaluation statistics for every backtest exported from QuantConnect (final_f5/data/raw/*.json).

Each raw file is the payload an algorithm wrote to its log: daily dates, strategy returns r, T-bill returns rf
(BIL), SPY returns, stock exposure el (and for the research engine: short exposure es, panic flag p), plus
monthly book records. Nothing here changes a backtest; it only measures them.

Output (final_f5/data/):
  metrics.csv          one row per run and period: every statistic named in the course evaluation sheet
  yearly.csv           calendar-year returns of each run and of SPY
  drawdowns.csv        the five deepest drawdown episodes of each long run (start, trough, recovery, cause)
  rolling_sharpe.csv   12-month rolling Sharpe ratio of the main runs
  daily_<name>.csv     daily series of the main runs (for the charts)
"""
import csv
import glob
import json
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
RAW = os.path.join(DATA, "raw")

# The course guideline thresholds (not hard limits, per the evaluation sheet).
GUIDE = dict(mdd=0.10, dd_months=4.0, sharpe=0.6, daily_vol=0.01, stress=-0.15)


def load(name):
    p = json.load(open(os.path.join(RAW, name + ".json")))
    df = pd.DataFrame({"r": p["r"], "rf": p["rf"], "spy": p["spy"], "el": p["el"]},
                      index=pd.to_datetime(p["dates"]))
    for k in ("es", "p", "v21", "vf", "vu"):
        if k in p:
            df[k] = pd.to_numeric(pd.Series(p[k], index=df.index), errors="coerce")
    return df.astype(float), p


def drawdown_table(r, top=5):
    """Drawdown episodes of a daily return series: peak date, trough date, recovery date (None if not
    recovered), depth, days from peak to recovery (or to the end)."""
    w = (1 + r).cumprod()
    peak = w.cummax()
    dd = 1 - w / peak
    episodes, start = [], None
    for d, x in dd.items():
        if x > 0 and start is None:
            start = d
        if x == 0 and start is not None:
            seg = dd[start:d]
            episodes.append((start, seg.idxmax(), d, float(seg.max())))
            start = None
    if start is not None:
        seg = dd[start:]
        episodes.append((start, seg.idxmax(), None, float(seg.max())))
    episodes.sort(key=lambda e: -e[3])
    out = []
    for s, t, e, depth in episodes[:top]:
        prev = r.index[max(0, r.index.get_loc(s) - 1)]     # last day at the peak
        end = e if e is not None else r.index[-1]
        out.append(dict(peak=prev.date(), trough=t.date(), recovered=None if e is None else e.date(),
                        depth=depth, months=(end - prev).days / 30.44))
    return out


def stats(df, a=None, b=None):
    x = df.loc[a:b] if (a or b) else df
    r, rf, spy = x["r"], x["rf"], x["spy"]
    n = len(r)
    years = n / 252
    w = float((1 + r).prod())
    ex = r - rf
    sd = r.std(ddof=1)
    sharpe = ex.mean() / ex.std(ddof=1) * math.sqrt(252) if ex.std(ddof=1) > 0 else float("nan")
    downside = np.sqrt((np.minimum(ex, 0) ** 2).mean()) * math.sqrt(252)
    eq = (1 + r).cumprod()
    dd = 1 - eq / eq.cummax()
    eps = drawdown_table(r, top=1000)
    longest = max([e["months"] for e in eps], default=0.0)
    beta = np.cov(r, spy)[0, 1] / spy.var() if spy.var() > 0 else float("nan")
    spy_w = float((1 + spy).prod())
    cagr = w ** (1 / years) - 1
    spy_cagr = spy_w ** (1 / years) - 1
    rf_cagr = float((1 + rf).prod()) ** (1 / years) - 1
    alpha = (ex.mean() - beta * (spy - rf).mean()) * 252
    te = (r - spy).std(ddof=1) * math.sqrt(252)
    monthly = (1 + r).resample("ME").prod() - 1
    spy_eq = (1 + spy).cumprod()
    var95 = -float(np.percentile(r, 5))
    cvar95 = -float(r[r <= np.percentile(r, 5)].mean())
    return dict(
        days=n, start=str(x.index[0].date()), end=str(x.index[-1].date()),
        total_return=w - 1, cagr=cagr, spy_total=spy_w - 1, spy_cagr=spy_cagr, excess_cagr_vs_spy=cagr - spy_cagr,
        excess_cagr_vs_tbill=cagr - rf_cagr,
        ann_vol=sd * math.sqrt(252), daily_vol=sd, sharpe=sharpe,
        sortino=ex.mean() * 252 / downside if downside > 0 else float("nan"),
        max_dd=float(dd.max()), longest_dd_months=longest,
        calmar=cagr / float(dd.max()) if dd.max() > 0 else float("nan"),
        var95_daily=var95, cvar95_daily=cvar95, var99_daily=-float(np.percentile(r, 1)),
        worst_day=float(r.min()), best_day=float(r.max()),
        hit_days=float((r > 0).mean()), hit_months=float((monthly > 0).mean()),
        hit_months_vs_spy=float((monthly > (1 + spy).resample("ME").prod() - 1).mean()),
        beta=beta, alpha_ann=alpha, tracking_error=te,
        info_ratio=(r - spy).mean() * 252 / te if te > 0 else float("nan"),
        avg_exposure=float(x["el"].mean()),
        spy_sharpe=(spy - rf).mean() / (spy - rf).std(ddof=1) * math.sqrt(252),
        spy_max_dd=float((1 - spy_eq / spy_eq.cummax()).max()),
        spy_daily_vol=spy.std(ddof=1),
    )


def guideline(s, stress=False):
    """Which course guidelines a period meets (True/False)."""
    g = dict(mdd_ok=s["max_dd"] < GUIDE["mdd"], dd_duration_ok=s["longest_dd_months"] < GUIDE["dd_months"],
             sharpe_ok=s["sharpe"] >= GUIDE["sharpe"], daily_vol_ok=s["daily_vol"] < GUIDE["daily_vol"])
    if stress:
        g["stress_ok"] = s["total_return"] > GUIDE["stress"]
    return g


def boot(a, b, draws=2000, block=21, seed=12345):
    """Paired circular block bootstrap of the Sharpe difference a - b (95% interval)."""
    j = a.index.intersection(b.index)
    ea = (a.loc[j, "r"] - a.loc[j, "rf"]).to_numpy()
    eb = (b.loc[j, "r"] - b.loc[j, "rf"]).to_numpy()
    n = len(ea)
    sh = lambda x: x.mean() / x.std(ddof=1) * math.sqrt(252)
    rng = np.random.default_rng(seed)
    d = []
    for _ in range(draws):
        starts = rng.integers(0, n, size=n // block + 1)
        idx = (starts[:, None] + np.arange(block)[None, :]).ravel()[:n] % n
        d.append(sh(ea[idx]) - sh(eb[idx]))
    return sh(ea) - sh(eb), float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))

# Strategies and the file prefix of their runs; periods and the file suffix.
STRATS = {"F5": "r13_F5b", "F3": "r11_A0", "F5 HRP only (A1)": "r11_A1", "F3 + always-on junk short (B3)": "r11_B3",
          "F3 + panic junk hedge (B4)": "r11_B4", "F4 (HRP + junk short)": "r11_F4", "G2 regime switch": "r14_G2",
          "G1 regime switch": "r14_G1", "G5 F5 + panic junk hedge": "r14_G5"}
PERIODS = [("IS 2010-2019 (granted)", "L10", None), ("course IS 2015-2019", "IS", None),
           ("2000-2009 (top 500)", "L00", None), ("2020-2026", "L20", None),
           ("OOS A 2024H1", "OA", None), ("OOS B 2022 Apr-Sep", "OB", None), ("OOS C 2026 May-Oct", "OC", None),
           ("Stress Covid 2020 Feb-Jul", "CV", "stress"), ("Stress Liberation Day 2025H1", "LD", "stress")]


def file_for(prefix, suffix):
    names = [prefix + "_" + suffix] + ([prefix] if suffix == "L10" else [])
    return next((n for n in names if os.path.exists(os.path.join(RAW, n + ".json"))), None)


def main():
    rows, yearly = [], {}
    for strat, prefix in STRATS.items():
        for period, suffix, kind in PERIODS:
            name = file_for(prefix, suffix)
            if name is None:
                continue
            df, _ = load(name)
            s = stats(df)
            row = dict(strategy=strat, period=period, run=name, **s, **guideline(s, kind == "stress"))
            rows.append(row)
            if suffix in ("L10", "L00", "L20"):
                y = (1 + df["r"]).groupby(df.index.year).prod() - 1
                yearly.setdefault(strat, {}).update({int(k): float(v) for k, v in y.items()})
                ys = (1 + df["spy"]).groupby(df.index.year).prod() - 1
                yearly.setdefault("SPY", {}).update({int(k): float(v) for k, v in ys.items()})
    # SPY rows from the F5 runs (same dates)
    for period, suffix, kind in PERIODS:
        name = file_for("r13_F5b", suffix)
        if name:
            df, _ = load(name)
            d = df.copy(); d["r"] = d["spy"]; d["el"] = 1.0
            s = stats(d)
            rows.append(dict(strategy="SPY (benchmark)", period=period, run=name + ":spy", **s,
                             **guideline(s, kind == "stress")))
    keys = list(rows[0].keys())
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(os.path.join(DATA, "metrics.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()})
    yrs = sorted({y for v in yearly.values() for y in v})
    with open(os.path.join(DATA, "yearly.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["year"] + list(yearly))
        for y in yrs:
            w.writerow([y] + [round(yearly[k].get(y, float("nan")), 5) for k in yearly])
    # drawdown episodes of the long runs
    with open(os.path.join(DATA, "drawdowns.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["strategy", "period", "rank", "peak", "trough", "recovered", "depth", "months"])
        for strat in ("F5", "F3"):
            for period, suffix, _ in PERIODS[:4]:
                name = file_for(STRATS[strat], suffix)
                if name is None:
                    continue
                df, _ = load(name)
                for i, e in enumerate(drawdown_table(df["r"], 5), 1):
                    w.writerow([strat, period, i, e["peak"], e["trough"], e["recovered"], round(e["depth"], 4),
                                round(e["months"], 1)])
                if strat == "F5":
                    for i, e in enumerate(drawdown_table(df["spy"], 5), 1):
                        w.writerow(["SPY", period, i, e["peak"], e["trough"], e["recovered"], round(e["depth"], 4),
                                    round(e["months"], 1)])
    # rolling 12-month Sharpe and daily series of the main runs
    roll = {}
    for strat in ("F5", "F3"):
        for suffix in ("L00", "L10", "L20"):
            df, _ = load(file_for(STRATS[strat], suffix))
            ex = df["r"] - df["rf"]
            rs = ex.rolling(252).mean() / ex.rolling(252).std() * math.sqrt(252)
            roll.setdefault(strat, []).append(rs)
            if strat == "F5":
                exs = df["spy"] - df["rf"]
                roll.setdefault("SPY", []).append(exs.rolling(252).mean() / exs.rolling(252).std() * math.sqrt(252))
            df.to_csv(os.path.join(DATA, "daily_%s_%s.csv" % (strat, suffix)), float_format="%.7g")
    pd.DataFrame({k: pd.concat(v) for k, v in roll.items()}).dropna(how="all").to_csv(
        os.path.join(DATA, "rolling_sharpe.csv"), float_format="%.4f")
    # bootstrap Sharpe differences F5 - F3 on the long periods
    with open(os.path.join(DATA, "bootstrap.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["comparison", "period", "sharpe_diff", "lo95", "hi95"])
        for a, b in (("F5", "F3"), ("G2 regime switch", "F5"), ("F3 + always-on junk short (B3)", "F3"),
                     ("F3 + panic junk hedge (B4)", "F3")):
            for period, suffix, _ in PERIODS[:4]:
                fa, fb = file_for(STRATS[a], suffix), file_for(STRATS[b], suffix)
                if fa and fb:
                    d, lo, hi = boot(load(fa)[0], load(fb)[0])
                    w.writerow([a + " - " + b, period, round(d, 3), round(lo, 3), round(hi, 3)])
    print("rows", len(rows))


if __name__ == "__main__":
    main()
