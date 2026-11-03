"""Round 5 risk-control grid: pre-registered decisions (docs/14_round5_risk_research_protocol.md).

Usage: python -B analyze_round5.py RESULTS_ROUND5 IS_RETURNS_NPY FF3_CSV DATA_DIR"""
import ast
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Market  # noqa: E402
from overfit import cscv_pbo  # noqa: E402
from universe import tbill_daily  # noqa: E402

SPY_IS_MDD, V41_STRESS_MDD = 0.194, 0.448
WIN_MIN, GAIN_MIN, VETO = 0.60, 0.02, -0.02


def parse(g):
    g = g.copy()
    r = g.risk.map(ast.literal_eval)
    g["kind"] = r.map(lambda x: x[0])
    g["est"] = g.kind.map({"none": "none", "vt": "total", "dvt": "down", "tvt": "total", "tdvt": "down"})
    g["trend"] = g.kind.isin(["tvt", "tdvt"])
    g["target"] = r.map(lambda x: x[1] if x[0] in ("vt", "dvt") else (f"{x[1]:g}/{x[2]:g}" if x[0] != "none" else "-"))
    g["win"] = r.map(lambda x: x[2] if x[0] in ("vt", "dvt") else (x[3] if x[0] != "none" else 0))
    return g


def pairs(a, b, keys, label):
    """a: candidate rows, b: reference rows, matched on keys, in both periods."""
    out = {"comparison": label}
    for per, df in (("IS", "is"), ("stress", "st")):
        x = a[per].set_index(keys).sharpe
        y = b[per].set_index(keys).sharpe
        j = pd.concat([x, y], axis=1, keys=["a", "b"]).dropna()
        out[f"{df}_pairs"] = len(j)
        out[f"{df}_win"] = float((j.a > j.b).mean()) if len(j) else np.nan
        out[f"{df}_dsharpe"] = float((j.a - j.b).mean()) if len(j) else np.nan
        if per == "IS":
            xm = a[per].set_index(keys).max_dd
            ym = b[per].set_index(keys).max_dd
            jm = pd.concat([xm, ym], axis=1, keys=["a", "b"]).dropna()
            out["is_dmdd"] = float((jm.a - jm.b).mean())
            for h in ("sharpe_h1", "sharpe_h2"):
                xh = a[per].set_index(keys)[h]
                yh = b[per].set_index(keys)[h]
                jh = pd.concat([xh, yh], axis=1, keys=["a", "b"]).dropna()
                out[f"is_win_{h[-2:]}"] = float((jh.a > jh.b).mean())
        else:
            xm = a[per].set_index(keys).max_dd
            ym = b[per].set_index(keys).max_dd
            jm = pd.concat([xm, ym], axis=1, keys=["a", "b"]).dropna()
            out["st_dmdd"] = float((jm.a - jm.b).mean())
    out["adopt"] = bool(out["is_win"] >= WIN_MIN and out["is_dsharpe"] >= GAIN_MIN and out["st_dsharpe"] >= VETO)
    return out


def main():
    res, rpath, ff, data = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
    G = {"IS": parse(pd.read_csv(res / "grid_IS.csv")), "stress": parse(pd.read_csv(res / "grid_stress_2000_2014.csv"))}
    sel = lambda f: {p: f(G[p]) for p in G}
    rows = []
    # 1. estimator: downside vs total vol, same target/window/trend/lev/stop/tp
    k = ["trend", "target", "win", "lev", "stop", "tp"]
    rows.append(pairs(sel(lambda g: g[g.est == "down"]), sel(lambda g: g[g.est == "total"]), k, "downside vs total vol"))
    # 2. trend-conditional vs constant target at the middle level
    for est, kt, kc in (("total", "tvt", "vt"), ("down", "tdvt", "dvt")):
        for tt, tc in (("0.2/0.12", 0.15), ("0.25/0.15", 0.20)):
            a = sel(lambda g: g[(g.kind == kt) & (g.target == tt)])
            b = sel(lambda g: g[(g.kind == kc) & (g.target == tc) & (g.win == 21)])
            rows.append(pairs(a, b, ["lev", "stop", "tp"], f"trend {tt} vs constant {tc:g} ({est})"))
    # 3. window 63 vs 21
    a = sel(lambda g: g[g.kind.isin(["vt", "dvt"]) & (g.win == 63)])
    b = sel(lambda g: g[g.kind.isin(["vt", "dvt"]) & (g.win == 21)])
    rows.append(pairs(a, b, ["kind", "target", "lev", "stop", "tp"], "window 63 vs 21"))
    # 4. stops and 5. take-profit, each option vs none
    for s in sorted(G["IS"].stop.unique()):
        if s == "('none',)":
            continue
        rows.append(pairs(sel(lambda g: g[g.stop == s]), sel(lambda g: g[g.stop == "('none',)"]), ["risk", "lev", "tp"], f"stop {s} vs none"))
    for s in sorted(G["IS"].tp.unique()):
        if s == "('none',)":
            continue
        rows.append(pairs(sel(lambda g: g[g.tp == s]), sel(lambda g: g[g.tp == "('none',)"]), ["risk", "lev", "stop"], f"take-profit {s} vs none"))
    # 6. leverage (a risk-level choice, reported only)
    for L in (1.25, 1.5):
        rows.append(pairs(sel(lambda g: g[g.lev == L]), sel(lambda g: g[g.lev == 1.0]), ["risk", "stop", "tp"], f"max exposure {L:g} vs 1"))
    # 7. a risk layer at all
    a = sel(lambda g: g[(g.kind == "vt") & (g.target == 0.15) & (g.win == 21) & (g.lev == 1.0)])
    b = sel(lambda g: g[g.kind == "none"])
    rows.append(pairs(a, b, ["stop", "tp"], "total vol 15% vs no risk layer"))
    P = pd.DataFrame(rows)
    P.to_csv(res / "pairs_IS_and_stress.csv", index=False, float_format="%.4f")

    # Mechanics decisions, defaulting to version 4.1
    dec = {"estimator": "total", "trend": False, "win": 21, "stop": "('none',)", "tp": "('none',)"}
    r = P.set_index("comparison")
    if r.loc["downside vs total vol", "adopt"]:
        dec["estimator"] = "down"
    trend_rows = [c for c in r.index if c.startswith("trend") and f"({dec['estimator']})" in c]
    if trend_rows and all(r.loc[c, "adopt"] for c in trend_rows):
        dec["trend"] = True
    if r.loc["window 63 vs 21", "adopt"]:
        dec["win"] = 63
    stop_rows = r[r.index.str.startswith("stop") & r.adopt]
    if len(stop_rows):
        best = stop_rows.is_dsharpe.idxmax()
        dec["stop"] = best.split(" vs ")[0].replace("stop ", "")
    tp_rows = r[r.index.str.startswith("take-profit") & r.adopt]
    if len(tp_rows):
        dec["tp"] = tp_rows.is_dsharpe.idxmax().split(" vs ")[0].replace("take-profit ", "")

    # Risk level under the stated constraints
    kind = {("total", False): "vt", ("down", False): "dvt", ("total", True): "tvt", ("down", True): "tdvt"}[(dec["estimator"], dec["trend"])]
    m = lambda g: g[(g.kind == kind) & (g.stop == dec["stop"]) & (g.tp == dec["tp"]) & ((g.win == dec["win"]) | g.trend)]
    cand = m(G["IS"]).merge(m(G["stress"])[["k", "max_dd", "sharpe", "cagr"]], on="k", suffixes=("", "_stress"))
    ok = cand[(cand.max_dd <= SPY_IS_MDD) & (cand.max_dd_stress <= V41_STRESS_MDD)]
    pick = ok.sort_values("cagr", ascending=False).iloc[0] if len(ok) else None

    # Neighbours of the pick: one step in target, window, lev, stop, tp
    nb = []
    if pick is not None:
        g = G["IS"]
        for col in ("target", "lev", "stop", "tp", "win"):
            alt = g[(g.kind == pick.kind) & (g.target == pick.target) & (g.lev == pick.lev) & (g.stop == pick.stop)
                    & (g.tp == pick.tp) & (g.win == pick.win)]
            vals = sorted(g[g.kind == pick.kind][col].unique(), key=lambda v: str(v))
            for v in vals:
                if v == pick[col]:
                    continue
                q = dict(kind=pick.kind, target=pick.target, lev=pick.lev, stop=pick.stop, tp=pick.tp, win=pick.win)
                q[col] = v
                x = g[(g.kind == q["kind"]) & (g.target == q["target"]) & (g.lev == q["lev"]) & (g.stop == q["stop"])
                      & (g.tp == q["tp"]) & (g.win == q["win"])]
                if len(x):
                    nb.append({"changed": col, "value": str(v), "config": x.iloc[0].config, "sharpe": x.iloc[0].sharpe,
                               "cagr": x.iloc[0].cagr, "max_dd": x.iloc[0].max_dd, "d_sharpe": x.iloc[0].sharpe - pick.sharpe})
    NB = pd.DataFrame(nb)
    NB.to_csv(res / "pick_neighbours_IS.csv", index=False, float_format="%.4f")

    # CSCV PBO (16 blocks) for "pick the best IS Sharpe" across all 1,470 configurations
    R = np.load(rpath).T.astype(float)
    mkt = Market(data)
    rf = tbill_daily(mkt, ff)
    i0 = mkt.date_index("2015-01-02")
    Rex = R - rf[i0 + 1:i0 + 1 + R.shape[0]][:, None]
    pbo, logits, *_ = cscv_pbo(Rex, S=16)
    info = {"decisions": dec, "risk_kind": kind, "pbo_pick_best_16": pbo,
            "pick": None if pick is None else pick[["config", "cagr", "sharpe", "max_dd", "sharpe_h1", "sharpe_h2", "avg_exposure",
                                                     "max_exposure", "trade_days_per_year", "cagr_stress", "sharpe_stress",
                                                     "max_dd_stress"]].to_dict(),
            "candidates_meeting_constraints": int(len(ok)), "candidates": int(len(cand))}
    (res / "decisions.json").write_text(json.dumps(info, indent=2, default=float))
    cand.sort_values("cagr", ascending=False).to_csv(res / "risk_level_candidates.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 250)
    print(P.round(3).to_string(index=False))
    print(json.dumps(info, indent=1, default=float))
    print(cand.sort_values("cagr", ascending=False)[["config", "cagr", "sharpe", "max_dd", "cagr_stress", "max_dd_stress"]].head(15).round(3).to_string(index=False))
    print(NB.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
