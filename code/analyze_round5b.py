"""Round 5 stage B (docs/14_round5_risk_research_protocol.md): conditional targeting, month-end trend targets, trade threshold and
position cap, each compared with version 4.1 in matched pairs on 2015-2019 and 2000-2014.

Usage: python -B analyze_round5b.py RESULTS_ROUND5"""
import json
import sys
from pathlib import Path

import pandas as pd

SPY_IS_MDD, V41_STRESS_MDD = 0.194, 0.448
WIN_MIN, GAIN_MIN, VETO = 0.60, 0.02, -0.02


def main():
    res = Path(sys.argv[1])
    a = pd.read_csv(res / "grid_B_IS.csv")
    b = pd.read_csv(res / "grid_B_stress_2000_2014.csv")
    for g in (a, b):
        g["rk"] = g.risk + "|" + g.trend_rule.where(g.risk.str.contains("tvt"), "-")
    base = "('vt', 0.15, 21)|-"
    rows = []

    def pair(mask_a, mask_b, keys, label):
        r = {"comparison": label}
        for tag, g in (("is", a), ("st", b)):
            x = g[mask_a(g)].set_index(keys)
            y = g[mask_b(g)].set_index(keys)
            j = x[["sharpe", "max_dd", "cagr"]].join(y[["sharpe", "max_dd", "cagr"]], rsuffix="_ref", how="inner")
            r[f"{tag}_pairs"] = len(j)
            r[f"{tag}_win"] = float((j.sharpe > j.sharpe_ref).mean())
            r[f"{tag}_dsharpe"] = float((j.sharpe - j.sharpe_ref).mean())
            r[f"{tag}_dmdd"] = float((j.max_dd - j.max_dd_ref).mean())
            r[f"{tag}_dcagr"] = float((j.cagr - j.cagr_ref).mean())
            if tag == "is":
                for h in ("sharpe_h1", "sharpe_h2"):
                    jj = x[[h]].join(y[[h]], rsuffix="_ref", how="inner")
                    r[f"is_win_{h[-2:]}"] = float((jj[h] > jj[h + "_ref"]).mean())
        r["adopt"] = bool(r["is_win"] >= WIN_MIN and r["is_dsharpe"] >= GAIN_MIN and r["st_dsharpe"] >= VETO)
        rows.append(r)

    for rk in sorted(a.rk.unique()):
        if rk != base:
            pair(lambda g, rk=rk: g.rk == rk, lambda g: g.rk == base, ["band", "cap"], f"{rk} vs 4.1")
    for band in (0.05, 0.20):
        pair(lambda g, band=band: g.band == band, lambda g: g.band == 0.10, ["rk", "cap"], f"band {band:g} vs 0.1")
    for cap in (0.15, 0.10):
        pair(lambda g, cap=cap: g.cap == cap, lambda g: g.cap == 0.20, ["rk", "band"], f"cap {cap:g} vs 0.2")
    P = pd.DataFrame(rows)
    P.to_csv(res / "pairs_B_IS_and_stress.csv", index=False, float_format="%.4f")

    # adopted mechanics: the best adopted risk layer, band and cap (defaults = 4.1)
    r = P.set_index("comparison")
    risk_rows = r[r.index.str.endswith("vs 4.1") & r.adopt]
    rk = risk_rows.is_dsharpe.idxmax().replace(" vs 4.1", "") if len(risk_rows) else base
    band_rows = r[r.index.str.startswith("band") & r.adopt]
    band = float(band_rows.is_dsharpe.idxmax().split()[1]) if len(band_rows) else 0.10
    cap_rows = r[r.index.str.startswith("cap") & r.adopt]
    cap = float(cap_rows.is_dsharpe.idxmax().split()[1]) if len(cap_rows) else 0.20
    j = a.merge(b[["k", "cagr", "sharpe", "max_dd"]], on="k", suffixes=("", "_stress"))
    pick = j[(j.rk == rk) & (j.band == band) & (j.cap == cap)].iloc[0]
    ok = bool(pick.max_dd <= SPY_IS_MDD and pick.max_dd_stress <= V41_STRESS_MDD)
    info = {"risk": rk, "band": band, "cap": cap, "meets_drawdown_constraints": ok,
            "pick": pick[["config", "cagr", "sharpe", "max_dd", "sharpe_h1", "sharpe_h2", "avg_exposure", "trade_days_per_year",
                          "annual_traded_x_nav", "cagr_stress", "sharpe_stress", "max_dd_stress"]].to_dict()}
    (res / "decisions_B.json").write_text(json.dumps(info, indent=2, default=float))
    pd.set_option("display.width", 260)
    cols = ["comparison", "is_win", "is_dsharpe", "is_dcagr", "is_dmdd", "is_win_h1", "is_win_h2", "st_win", "st_dsharpe", "st_dmdd", "adopt"]
    print(P[cols].round(3).to_string(index=False))
    print(json.dumps(info, indent=1, default=float))
    show = j[(j.band == 0.10) & (j.cap == 0.20)].sort_values("sharpe", ascending=False)
    print(show[["config", "cagr", "sharpe", "max_dd", "sharpe_h1", "sharpe_h2", "avg_exposure", "trade_days_per_year", "cagr_stress",
                "sharpe_stress", "max_dd_stress"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
