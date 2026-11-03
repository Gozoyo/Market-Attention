"""Replicate total- vs downside-volatility management on the US market factor, July 1926 .. December 2019 only
(Ken French daily factors; nothing after 2019 is used).

Monthly versions (Moreira & Muir 2017; Wang & Yan 2021): next month's market excess return is scaled by
c / RV_t, where RV_t is last month's realized variance (all daily squared returns) or downside variance
(squared negative returns only, times 2 so both have the same scale). c makes the managed series as volatile as
the market over the full sample (this does not change Sharpe ratios). Leverage is capped at L (2 in the main
table, 1 and 1.5 as checks), as a real account would be.
Daily versions (the rule our strategy uses): scale = min(L, target / vol over the last `win` days), with total or
downside vol, target 15%, re-set every day, applied to the next day's return.

Robustness: windows of 1/3/6 months (monthly) and 10/21/42/63 days (daily); three sub-periods.

Usage: python -B replicate_vol_management.py FF_DAILY_CSV OUT_DIR"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SUB = {"1927_1962": ("1927-01-01", "1962-12-31"), "1963_1999": ("1963-01-01", "1999-12-31"),
       "2000_2019": ("2000-01-01", "2019-12-31"), "1927_2019": ("1927-01-01", "2019-12-31")}


def load(path):
    df = pd.read_csv(path, skiprows=4, index_col=0)
    df = df[pd.to_numeric(df.index, errors="coerce").notna()]
    df.index = pd.to_datetime(df.index.astype(str), format="%Y%m%d")
    df = df.astype(float) / 100
    return df.loc[:"2019-12-31"]


def sharpe(x):
    return x.mean() / x.std() * np.sqrt(12 if len(x) < 5000 else 252)


def monthly(d, months, L):
    mkt, rf = d["Mkt-RF"], d["RF"]
    g = mkt.groupby(mkt.index.to_period("M"))
    rv = g.apply(lambda x: (x ** 2).sum())
    dv = g.apply(lambda x: 2 * (np.minimum(x, 0) ** 2).sum())
    ret = (1 + mkt + rf).groupby(mkt.index.to_period("M")).prod() - (1 + rf).groupby(rf.index.to_period("M")).prod()
    out = {"market": ret.iloc[1:]}
    for name, v in (("total", rv), ("down", dv)):
        v = v.rolling(months).mean().shift(1)
        w = 1 / v
        w = w / (w.mean()) * 1.0
        out[name] = (np.minimum(w, L) * ret).iloc[months:]
    df = pd.DataFrame(out).dropna()
    # equalize volatility with the market over the full sample (Sharpe unaffected)
    for c in ("total", "down"):
        df[c] = df[c] / df[c].std() * df.market.std()
    return df


def daily(d, win, L, target=0.15):
    mkt = d["Mkt-RF"]
    tv = mkt.rolling(win).std() * np.sqrt(252)
    dv = np.sqrt(2 * (np.minimum(mkt, 0) ** 2).rolling(win).mean()) * np.sqrt(252)
    out = {"market": mkt}
    for name, v in (("total", tv), ("down", dv)):
        out[name] = np.minimum(L, target / v).shift(1) * mkt
    return pd.DataFrame(out).dropna()


def table(df, kind, par):
    rows = []
    for p, (a, b) in SUB.items():
        x = df.loc[str(a)[:7] if kind == "monthly" else a:str(b)[:7] if kind == "monthly" else b]
        if len(x) < 24:
            continue
        r = {"kind": kind, "param": par, "period": p}
        for c in ("market", "total", "down"):
            r[f"sharpe_{c}"] = sharpe(x[c])
            w = (1 + x[c]).cumprod()
            r[f"mdd_{c}"] = (1 - w / w.cummax()).max()
        # alpha t-stat of down-managed vs total-managed
        X = np.c_[np.ones(len(x)), x.total.values]
        beta, *_ = np.linalg.lstsq(X, x.down.values, rcond=None)
        e = x.down.values - X @ beta
        se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * (e @ e) / (len(x) - 2))
        r["alpha_down_on_total_t"] = beta[0] / se[0]
        rows.append(r)
    return rows


def main():
    d = load(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for months in (1, 3, 6):
        for L in (1.0, 1.5, 2.0):
            dfm = monthly(d, months, L)
            dfm.index = dfm.index.astype(str)
            rows += table(dfm, "monthly", f"{months}m_L{L:g}")
    for win in (10, 21, 42, 63):
        for L in (1.0, 1.5):
            rows += table(daily(d, win, L), "daily", f"{win}d_L{L:g}")
    t = pd.DataFrame(rows)
    t.to_csv(out / "vol_management_replication.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 250)
    cols = ["kind", "param", "period", "sharpe_market", "sharpe_total", "sharpe_down", "mdd_market", "mdd_total", "mdd_down",
            "alpha_down_on_total_t"]
    print(t[cols].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
