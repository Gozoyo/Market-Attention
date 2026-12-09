"""Monthly diagnostics recorded by the final F5 code (final_f5/code/main.py), for the report's discussion section.

Reads final_f5/data/raw/final_L00.json, final_L10.json, final_L20.json (whichever exist) and writes:
  data/monthly_diagnostics.csv   month, PC1 share of the 100 most traded stocks, effective bets with F3's and
                                 F5's weights, sector budgets, SPY panic state at the month start
  data/sector_contribution.csv   each sector's contribution to the book's monthly return (weight x return), by period
and prints the summary numbers quoted in the report."""
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
RAW = os.path.join(DATA, "raw")
PERIOD = {"L00": "2000-2009", "L10": "2010-2019", "L20": "2020-2026"}


def spy_panic(dates, spy_returns):
    """Panic = SPY below its 200-day average and 21-day volatility above 15% (Round 11 definition)."""
    px = (1 + pd.Series(spy_returns, index=dates)).cumprod()
    vol = pd.Series(spy_returns, index=dates).rolling(21).std() * np.sqrt(252)
    return (px < px.rolling(200).mean()) & (vol > 0.15)


def main():
    rows, contrib = [], []
    for lab, period in PERIOD.items():
        path = os.path.join(RAW, "final_%s.json" % lab)
        if not os.path.exists(path):
            continue
        p = json.load(open(path))
        dates = pd.to_datetime(p["dates"])
        panic = spy_panic(dates, p["spy"])
        for b in p["books"]:
            d = pd.Timestamp(b["d"])
            row = dict(period=period, month=b["d"], pc1=b["pc1"], bets_f3=b["bets_f3"], bets_f5=b["bets_f5"],
                       panic=bool(panic.asof(d)) if d >= dates[0] else False)
            row.update({"budget_" + k: v[0] for k, v in b["sectors"].items()})
            row["top_weight_f5"] = max(b["book"].values())
            row["top_weight_f3"] = max(b["f3_weights"].values())
            rows.append(row)
            for sector, (c, w) in b["contribution"].items():
                contrib.append(dict(period=period, month=b["d"], sector=sector, contribution=c, weight=w))
    if not rows:
        print("no final runs yet")
        return
    m = pd.DataFrame(rows)
    m.to_csv(os.path.join(DATA, "monthly_diagnostics.csv"), index=False, float_format="%.4f")
    c = pd.DataFrame(contrib)
    c.to_csv(os.path.join(DATA, "sector_contribution.csv"), index=False, float_format="%.5f")
    print("PC1 share by period and state (mean):")
    print(m.groupby(["period", "panic"])["pc1"].agg(["mean", "count"]).round(3).to_string())
    print("PC1 share overall by period:", m.groupby("period")["pc1"].mean().round(3).to_dict())
    print("effective bets (mean):", m.groupby("period")[["bets_f3", "bets_f5"]].mean().round(2).to_dict())
    print("largest single weight (mean):", m.groupby("period")[["top_weight_f3", "top_weight_f5"]].mean().round(3).to_dict())
    budgets = [k for k in m.columns if k.startswith("budget_")]
    print("sector budgets mean/min/max:")
    print(m.groupby("period")[budgets].agg(["mean", "min", "max"]).round(3).T.to_string())
    summary = dict(bets_f5_all=float(m["bets_f5"].mean()), bets_f3_all=float(m["bets_f3"].mean()),
                   top_f5_all=float(m["top_weight_f5"].mean()), top_f3_all=float(m["top_weight_f3"].mean()),
                   pc1_panic=float(m.loc[m.panic, "pc1"].mean()), pc1_calm=float(m.loc[~m.panic, "pc1"].mean()),
                   tech_min=int(round(100 * m["budget_Technology"].min())), tech_max=int(round(100 * m["budget_Technology"].max())),
                   periods=sorted(m["period"].unique().tolist()), sectors_is=[])
    if len(c):
        isc = c[c.period == "2010-2019"] if (c.period == "2010-2019").any() else c
        mm = m[m.period == isc.period.iloc[0]]
        for sector, g in isc.groupby("sector"):
            summary["sectors_is"].append(dict(sector=sector, total=float(g.contribution.sum()),
                                              budget=float(mm["budget_" + sector].mean())))
        summary["sectors_is"].sort(key=lambda r: -r["budget"])
        summary["sector_period"] = str(isc.period.iloc[0])
    json.dump(summary, open(os.path.join(DATA, "diagnostics_summary.json"), "w"), indent=1)
    print(json.dumps(summary, indent=1))
    if len(c):
        # sum of monthly contributions by sector, and share of months each sector added
        s = c.groupby(["period", "sector"]).agg(total=("contribution", "sum"), avg_weight=("weight", "mean"),
                                                 positive=("contribution", lambda x: (x > 0).mean()))
        print(s.round(3).to_string())


if __name__ == "__main__":
    main()
