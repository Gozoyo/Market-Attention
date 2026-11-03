"""Round 5 portfolio layer (docs/16_round5_execution_protocol.md, section 4): combine the equity sleeve with a trend sleeve
from their QuantConnect daily NAVs, under a total-volatility target with a leverage cap.

Inputs in results_round5/daily/:
  <run>.csv   date, nav, expo, gross   (one QC backtest; expo = share of NAV that needs cash: stocks or long
                                         ETFs, 0 for futures; gross = traded notional per unit of NAV)
  cash.csv    date, nav                (a BIL buy-and-hold account: the rate earned on idle money)
  spy.csv     date, nav                (SPY total return, the QC benchmark series)

Daily simulation. Decisions use data through the close of day t and trade at the close of day t+1:
  allocation  erc: w_E, w_T proportional to 1 / (63-day vol); with two sleeves this is equal risk contribution.
              ivar: proportional to 1 / variance (hierarchical risk parity with two sleeves), for comparison.
              Recomputed at each month end; traded only when a sleeve's share drifts more than 20% (relative).
  scale       k = min(L, sigma* / 21-day vol of the unscaled mix w_E r_E + w_T r_T); traded when k moves by > 0.10.
  return      r = c + h_E (r_E - c) + h_T (r_T - c) - (1% / 252) max(0, h_E e_E + h_T e_T - 1)
              h = holdings in NAV units, drifting with returns between trades; c = cash return.
  costs       10 bp of traded stock or ETF value, 3 bp of traded futures notional.

Usage: python -B round5_portfolio.py RESULTS_ROUND5 EQUITY_RUN TREND_RUN|none OUT_PREFIX [STRESS_EQUITY STRESS_TREND]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SPREAD, BAND_K, DRIFT, VOL_WIN, W_WIN = 0.01, 0.10, 0.20, 21, 63
COST = {"equity": 10e-4, "etf": 10e-4, "futures": 3e-4}
TARGETS = np.round(np.arange(0.08, 0.2001, 0.0025), 4)
LEVS = (1.0, 1.2, 1.3, 1.4)
PERIODS = {"IS": ("2015-01-01", "2019-12-31"), "pre": ("2009-08-01", "2014-12-31"), "S": ("2000-01-01", "2009-12-31")}


def load(daily, name):
    df = pd.read_csv(daily / f"{name}.csv", index_col=0, parse_dates=True)
    for col, default in (("expo", 1.0), ("gross", 1.0)):
        if col not in df:
            df[col] = default
    return df


def kind_of(name):
    return "futures" if name.startswith("fut") else ("etf" if name.startswith("etf") else "equity")


def panel(daily, eq, tr):
    """Aligned daily arrays for one equity run and one trend run (or none)."""
    e = load(daily, eq)
    cash = load(daily, "cash")
    idx = e.index
    if tr != "none":
        t = load(daily, tr)
        idx = idx.intersection(t.index)
    idx = idx[idx >= idx[0]]
    out = pd.DataFrame(index=idx)
    out["rE"] = e.nav.reindex(idx).pct_change().fillna(0.0)
    out["eE"] = e.expo.reindex(idx).ffill().fillna(1.0).clip(0, 1.5)
    if tr != "none":
        out["rT"] = t.nav.reindex(idx).pct_change().fillna(0.0)
        out["eT"] = t.expo.reindex(idx).ffill().fillna(0.0)
        out["gT"] = t.gross.reindex(idx).ffill().fillna(0.0)
    c = cash.nav.reindex(cash.index.union(idx)).ffill().reindex(idx)
    out["c"] = c.pct_change().fillna(0.0)
    if tr != "none":                                    # QC charges no interest on an ETF sleeve's own borrowing
        out["rT"] -= out["c"] * (out["eT"] - 1).clip(lower=0)
    return out


def simulate(p, target, lev, kind_t, alloc="erc"):
    """Daily NAV of the combined portfolio; returns a DataFrame with nav, k, hE, hT."""
    rE, eE, c = p.rE.values, p.eE.values, p.c.values
    two = "rT" in p
    rT = p.rT.values if two else np.zeros(len(p))
    eT = p.eT.values if two else np.zeros(len(p))
    gT = p.gT.values if two else np.zeros(len(p))
    month_end = np.r_[p.index.month[1:] != p.index.month[:-1], True]
    n = len(p)
    nav, ks, hEs, hTs = np.ones(n), np.zeros(n), np.zeros(n), np.zeros(n)
    hE = hT = k = 0.0
    wE, wT = (0.5, 0.5) if two else (1.0, 0.0)
    pending, started, cur = None, False, 1.0
    for t in range(n):
        r = c[t] + hE * (rE[t] - c[t]) + hT * (rT[t] - c[t]) - SPREAD / 252 * max(0.0, hE * eE[t] + hT * eT[t] - 1.0)
        hE, hT = hE * (1 + rE[t]) / (1 + r), hT * (1 + rT[t]) / (1 + r)
        cost = 0.0
        if pending is not None:
            nE, nT = pending
            cost = abs(nE - hE) * eE[t] * COST["equity"] + abs(nT - hT) * gT[t] * COST[kind_t]
            hE, hT, pending = nE, nT, None
        cur *= 1 + r - cost
        nav[t], ks[t], hEs[t], hTs[t] = cur, k, hE, hT
        if t + 1 < W_WIN:
            continue
        if two and (month_end[t] or not started):
            sE, sT = rE[t - W_WIN + 1:t + 1].std(ddof=1), rT[t - W_WIN + 1:t + 1].std(ddof=1)
            if alloc == "ivar":
                sE, sT = sE ** 2, sT ** 2
            wE = (1 / sE) / (1 / sE + 1 / sT)
            wT = 1 - wE
        u = wE * rE[t - VOL_WIN + 1:t + 1] + wT * rT[t - VOL_WIN + 1:t + 1]
        sp = u.std(ddof=1) * np.sqrt(252)
        k_new = min(lev, target / sp) if sp > 0 else lev
        trade = not started or abs(k_new - k) > BAND_K
        if two and started and month_end[t] and hE + hT > 0:
            sE = hE / (hE + hT)
            trade |= abs(sE - wE) / wE > DRIFT or abs((1 - sE) - wT) / wT > DRIFT
        if trade:
            k, started = k_new, True
            pending = (k * wE, k * wT)
    return pd.DataFrame({"nav": nav, "k": ks, "hE": hEs, "hT": hTs}, index=p.index)


def metrics(nav, c, a, b):
    x = nav[(nav.index >= a) & (nav.index <= b)]
    if len(x) < 60:
        return None
    first = nav.index.get_indexer([x.index[0]])[0]
    base = nav.iloc[first - 1] if first > 0 else x.iloc[0]
    v = np.r_[base, x.values]
    r = v[1:] / v[:-1] - 1
    ex = r - c.reindex(x.index).fillna(0.0).values
    w = v / v[0]
    years = (x.index[-1] - x.index[0]).days / 365.25
    yearly = pd.Series(v[1:], index=x.index).groupby(x.index.year).last()
    yearly = yearly / np.r_[v[0], yearly.values[:-1]] - 1
    return {"cagr": w[-1] ** (1 / years) - 1, "vol": r.std(ddof=1) * np.sqrt(252),
            "sharpe": ex.mean() / ex.std(ddof=1) * np.sqrt(252), "mdd": (1 - w / np.maximum.accumulate(w)).max(),
            "worst_year": yearly.min()}


def grid(p, kind_t, spy, alloc="erc", periods=("IS", "pre")):
    rows = []
    for lev in LEVS:
        for tg in TARGETS:
            sim = simulate(p, tg, lev, kind_t, alloc)
            for per in periods:
                a, b = PERIODS[per]
                m = metrics(sim.nav, p.c, a, b)
                if m is None:
                    continue
                inside = sim[(sim.index >= a) & (sim.index <= b)]
                rows.append({"lev": lev, "target": tg, "period": per, **m, "avg_k": inside.k.mean(),
                             "at_cap": (inside.k >= lev - 1e-9).mean(), "avg_hE": inside.hE.mean(), "avg_hT": inside.hT.mean()})
    return pd.DataFrame(rows)


def spy_metrics(spy, c, per):
    a, b = PERIODS[per]
    return metrics(spy.nav, c, a, b)


def main():
    res = Path(sys.argv[1])
    daily = res / "daily"
    eq, tr, out = sys.argv[2], sys.argv[3], sys.argv[4]
    kind_t = kind_of(tr) if tr != "none" else "equity"
    spy = load(daily, "spy")
    p = panel(daily, eq, tr)
    g = grid(p, kind_t, spy)
    if len(sys.argv) > 6:
        ps = panel(daily, sys.argv[5], sys.argv[6])
        gs = grid(ps, kind_of(sys.argv[6]) if sys.argv[6] != "none" else "equity", spy, periods=("S",))
        g = pd.concat([g, gs], ignore_index=True)
    bench = {per: spy_metrics(spy, p.c if per != "S" else panel(daily, sys.argv[5], "none").c, per) for per in g.period.unique()}
    g.to_csv(res / f"{out}_grid.csv", index=False, float_format="%.5f")
    (res / f"{out}_spy.json").write_text(json.dumps(bench, indent=1, default=float))
    print(pd.DataFrame(bench).T.round(4))
    piv = g[g.target.isin(np.round(np.arange(0.08, 0.2001, 0.02), 4))]
    print(piv.pivot_table(index=["period", "target"], columns="lev", values=["cagr", "mdd"]).round(3).to_string())


if __name__ == "__main__":
    main()
