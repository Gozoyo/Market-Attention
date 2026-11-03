"""Build comparison tables from a results directory.

Usage: python -B analyze.py RESULTS_DIR
Writes RESULTS_DIR/tables/*.csv:
  main_10bp.csv          headline numbers per configuration (10 bp, since 2015 and since 1998)
  cost_sensitivity.csv   CAGR / Sharpe at each cost level and the 0->25 bp drag
  windows_10bp.csv       course windows and longer regimes (total return in window)
  exposure_matched.csv   strategies that sit partly in cash vs SPY and JT momentum scaled to the same average exposure
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metrics import perf, window, WINDOWS  # noqa: E402

BASE = "JT_MOM12_1_top50_M"


def main(res_dir):
    res = Path(res_dir)
    out = res / "tables"
    out.mkdir(exist_ok=True)
    tv = pd.read_csv(res / "turnover.csv")
    info = json.loads((res / "run_info.json").read_text())
    rets = pd.read_csv(res / "daily_net_returns.csv.gz", index_col=0, parse_dates=True)
    expo = pd.read_csv(res / "daily_exposure.csv.gz", index_col=0, parse_dates=True)
    meta = info["strategies"]
    # Window statistics are recomputed here from the daily returns, so every window in
    # metrics.WINDOWS is covered even if it was added after the run.
    spy_all = rets["BH_SPY@0bp"] if "BH_SPY@0bp" in rets else rets[[c for c in rets if c.startswith("BH_SPY@")][0]]
    rows = []
    for col in rets.columns:
        name, cost = col.split("@")
        e = [c for c in expo.columns if c.startswith(name + "@")]
        for w, (a, b) in WINDOWS.items():
            r = window(rets[col].dropna(), a, b)
            if len(r) < 20:
                continue
            row = {"strategy": name, "cost_bps": float(cost.replace("bp", "")), "window": w}
            row.update(perf(r, expo[e[0]] if e else None, spy_all))
            rows.append(row)
    s = pd.DataFrame(rows)
    s.to_csv(out / "windows_all.csv", index=False, float_format="%.6f")

    rows = []
    for name in meta:
        for period, w in (("since_2015", "since_2015"), ("full_1998", "full_1998"), ("full_1998", "since_2005")):
            a = s[(s.strategy == name) & (s.cost_bps == 10) & (s.window == w)]
            t = tv[(tv.strategy == name) & (tv.cost_bps == 10) & (tv.period == period)]
            if a.empty:
                continue
            a, t = a.iloc[0], t.iloc[0]
            rows.append({
                "strategy": name, "period": w, "turnover_period": period, "family": meta[name]["family"],
                "reproduction": meta[name]["reproduction"],
                "cagr": a.cagr, "sharpe": a.sharpe, "max_dd": a.max_dd,
                "underwater_days": a.longest_underwater_days, "var95_daily": a.var95_daily,
                "daily_vol": a.daily_vol, "hit_monthly": a.hit_ratio_monthly,
                "avg_exposure": a.avg_exposure, "beta_spy": a.beta_spy,
                "trade_days_yr": t.trade_days_per_year, "traded_x_nav_yr": t.annual_traded_x_nav,
                "replaced_per_rebalance": t.replaced_value_per_trade_day_mean,
                "replaced_names_share": t.replaced_names_share_mean,
                "resize_per_rebalance": t.resize_value_per_trade_day_mean,
                "hold_days_median": t.hold_days_median, "hold_days_mean": t.hold_days_mean,
                "avg_holdings": t.avg_holdings,
            })
    main_t = pd.DataFrame(rows)
    main_t.to_csv(out / "main_10bp.csv", index=False, float_format="%.4f")

    cs = []
    for name in meta:
        for w in ("since_2015", "since_2005", "full_1998"):
            row = {"strategy": name, "window": w}
            for c in sorted(s.cost_bps.unique()):
                a = s[(s.strategy == name) & (s.cost_bps == c) & (s.window == w)]
                if not a.empty:
                    row[f"cagr_{c:g}bp"] = a.cagr.iloc[0]
                    row[f"sharpe_{c:g}bp"] = a.sharpe.iloc[0]
            if "cagr_0bp" in row and "cagr_25bp" in row:
                row["drag_0_to_25bp"] = row["cagr_0bp"] - row["cagr_25bp"]
            cs.append(row)
    cs = pd.DataFrame(cs)
    spy = cs[(cs.strategy == "BH_SPY")].set_index("window")
    for w in ("since_2015", "since_2005", "full_1998"):
        if "sharpe_0bp" not in cs or "sharpe_25bp" not in cs:
            break
        m = cs.window == w
        cs.loc[m, "beats_spy_sharpe_0bp"] = cs.loc[m, "sharpe_0bp"] > spy.loc[w, "sharpe_0bp"]
        cs.loc[m, "beats_spy_sharpe_25bp"] = cs.loc[m, "sharpe_25bp"] > spy.loc[w, "sharpe_25bp"]
    cs.to_csv(out / "cost_sensitivity.csv", index=False, float_format="%.4f")

    wt = s[s.cost_bps == 10].pivot_table(index="strategy", columns="window", values="total_return")
    wt = wt[[w for w in WINDOWS if w in wt.columns]]
    wt.to_csv(out / "windows_10bp.csv", float_format="%.4f")
    wd = s[s.cost_bps == 10].pivot_table(index="strategy", columns="window", values="max_dd")
    wd[[w for w in WINDOWS if w in wd.columns]].to_csv(out / "windows_maxdd_10bp.csv", float_format="%.4f")
    wsh = s[s.cost_bps == 10].pivot_table(index="strategy", columns="window", values="sharpe")
    wsh[[w for w in WINDOWS if w in wsh.columns]].to_csv(out / "windows_sharpe_10bp.csv", float_format="%.4f")

    em = []
    spy_r = rets["BH_SPY@10bp"]
    base_col = f"{BASE}@10bp" if f"{BASE}@10bp" in rets else "MOM_v1_base_top50@10bp"
    base_r = rets[base_col]
    for name in meta:
        col = f"{name}@10bp"
        ecol = [c for c in expo.columns if c.startswith(name + "@")]
        if col not in rets or not ecol:
            continue
        for w in ("since_2015", "since_2005", "full_1998"):
            a, b = WINDOWS[w]
            r = window(rets[col].dropna(), a, b)
            e = expo[ecol[0]].loc[r.index].mean()
            if e > 0.95 or name.startswith("BH_"):
                continue
            row = {"strategy": name, "window": w, "avg_exposure": e}
            for lab, rr in (("strategy", r), ("spy_scaled", window(spy_r, a, b) * e),
                            ("jt_scaled", window(base_r, a, b) * e)):
                p = perf(rr)
                row.update({f"{lab}_cagr": p["cagr"], f"{lab}_sharpe": p["sharpe"], f"{lab}_maxdd": p["max_dd"]})
            em.append(row)
    pd.DataFrame(em).to_csv(out / "exposure_matched.csv", index=False, float_format="%.4f")
    print(main_t[main_t.period == "since_2015"].drop(columns=["family", "reproduction", "period", "turnover_period"]).round(3).to_string())


if __name__ == "__main__":
    main(sys.argv[1])
