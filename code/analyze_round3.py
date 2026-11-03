"""Tables for round 3. Usage: python -B analyze_round3.py RESULTS_ROUND3_DIR [FF3_CSV for T-bill cash and financing]"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metrics import perf, window  # noqa: E402

MAIN = ["A_MegaCap10_EW_M", "B_MegaCap10_Mom126_M", "C_MegaCap10_Sector_M"]
CTRL = ["BH_SPY", "BH_QQQ", "BH_RSP", "JT_MOM12_1_top50_M"]
WIN = ["IS_2015_2019", "OOS_A_2024H1", "OOS_B_2021", "OOS_C_2026", "stress_covid", "stress_liberation"]


def main(d, ff=None):
    d = Path(d)
    out = d / "tables"
    out.mkdir(exist_ok=True)
    R = pd.read_csv(d / "runs.csv")
    frozen_v1 = [s for s in R[R.frozen].strategy.unique() if s.startswith("MEGA_")]
    names = MAIN + frozen_v1 + CTRL
    cols = ["total_return", "cagr", "sharpe", "max_dd", "longest_underwater_days", "daily_vol", "var95_daily",
            "avg_exposure", "trade_days_per_year", "annual_traded_x_nav", "hold_days_median"]
    course = R[R.window.isin(WIN) & R.strategy.isin(names)]
    course.pivot_table(index=["strategy", "cost_bps"], columns="window", values="total_return")[WIN].to_csv(out / "course_total_return.csv", float_format="%.4f")
    course.pivot_table(index=["strategy", "cost_bps"], columns="window", values="max_dd")[WIN].to_csv(out / "course_max_dd.csv", float_format="%.4f")
    course.pivot_table(index=["strategy", "cost_bps"], columns="window", values="sharpe")[WIN].to_csv(out / "course_sharpe.csv", float_format="%.4f")
    cont = R[(R.window == "continuous_2015") & R.strategy.isin(names)].set_index(["strategy", "cost_bps"])[cols]
    cont.to_csv(out / "continuous_2015.csv", float_format="%.4f")
    app = R[(R.window == "appendix_2000_2014") & R.strategy.isin(names)].set_index("strategy")[cols]
    app.to_csv(out / "appendix_2000_2014.csv", float_format="%.4f")
    sens = R[R.window.isin(WIN) & R.strategy.str.startswith("MEGA_") & (R.cost_bps == 10)]
    sens.pivot_table(index="strategy", columns="window", values="total_return")[WIN].to_csv(out / "grid_sensitivity_course_windows.csv", float_format="%.4f")

    rets = pd.read_csv(d / "daily_net_returns.csv.gz", index_col=0, parse_dates=True)
    c10 = {c.split("@")[0]: rets[c].dropna() for c in rets if c.endswith("@10bp@continuous_2015")}
    rows = []
    for n in names:
        if n not in c10:
            continue
        r = c10[n]
        row = {"strategy": n}
        for y in sorted(set(r.index.year)):
            row[str(y)] = (1 + r[r.index.year == y]).prod() - 1
        rows.append(row)
    pd.DataFrame(rows).set_index("strategy").to_csv(out / "calendar_years_10bp.csv", float_format="%.4f")
    corr = pd.DataFrame(c10)[[n for n in names if n in c10]].corr()
    corr.to_csv(out / "correlation_daily_10bp.csv", float_format="%.3f")
    # The dataset has no BIL, so the engine's cash_yield="BIL" credited nothing: cash earned 0%.
    # T-bill proxy here: Ken French one-month RF (monthly, spread evenly over trading days).
    rf = None
    if ff:
        from strategies import load_ff3
        f = load_ff3(ff)["RF"] / 100
        idx = rets.index
        per = idx.to_period("M")
        days = pd.Series(1, index=idx).groupby(per).transform("count")
        rf = pd.Series(f.reindex(per).to_numpy(), index=idx).ffill() / days
    expo = pd.read_csv(d / "daily_exposure.csv.gz", index_col=0, parse_dates=True)
    lev, cash = [], []
    for n in MAIN:
        r = c10[n]
        rfn = rf.reindex(r.index).fillna(0) if rf is not None else pd.Series(0.0, index=r.index)
        e = expo[f"{n}@10bp@continuous_2015"].reindex(r.index).shift(1).fillna(1.0)
        rc = r + (1 - e).clip(lower=0) * rfn          # idle cash credited with the T-bill rate
        pc, p0 = perf(rc), perf(r)
        cash.append({"strategy": n, "cagr_cash0": p0["cagr"], "cagr_cash_tbill": pc["cagr"],
                     "sharpe_cash0": p0["sharpe"], "sharpe_cash_tbill": pc["sharpe"], "max_dd_cash_tbill": pc["max_dd"]})
        rl = 1.2 * r - 0.2 * (rfn + 0.005 / 252)        # 1.2x, financing = T-bill + 0.5%/yr on the borrowed 20%
        for lab, x in (("1.0x", r), ("1.2x", rl)):
            p = perf(x)
            lev.append({"strategy": n, "leverage": lab, "cagr": p["cagr"], "sharpe": p["sharpe"], "max_dd": p["max_dd"]})
    pd.DataFrame(lev).to_csv(out / "leverage_approx.csv", index=False, float_format="%.4f")
    pd.DataFrame(cash).to_csv(out / "cash_yield_adjustment.csv", index=False, float_format="%.4f")
    print(cont.round(3).to_string())
    print(pd.read_csv(out / "course_total_return.csv").round(3).to_string())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
