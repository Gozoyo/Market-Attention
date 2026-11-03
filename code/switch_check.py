"""Round 4 revision check: does the per-stock switch add anything on top of the volatility cap?

Training-period evidence comes from grid_IS.csv (no new runs). The 2000-2026 path is a supplementary check on
the two long bear markets the training period lacks; no parameter is chosen from it.

Usage: python -B switch_check.py RESULTS_ROUND4 DATA_DIR FF3_CSV"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import round4 as R  # noqa: E402

START = "2000-01-03"
PERIODS = {"2000_2014": ("2000", "2014"), "2015_2019": ("2015", "2019"), "2020_2026": ("2020", "2026"),
           "2000_2026": ("2000", "2026")}


def specs(res):
    sel = json.loads((res / "selection.json").read_text())
    ch = {**sel["chosen"], "switch": tuple(sel["chosen"]["switch"]), "risk": tuple(sel["chosen"]["risk"])}
    off = {"switch": ("none",), "recheck": "M", "dest": "cash"}
    return [("r4", {**ch, "label": "R4_frozen"}),
            ("r4", {**ch, **off, "label": "R4_no_switch"}),
            ("r4", {**ch, **off, "risk": (0.12, False), "label": "R4_no_switch_vt12"}),
            ("r4", {**ch, "risk": (None, False), "label": "R4_switch_no_vt"}),
            ("r4", {**ch, **off, "risk": (None, False), "label": "R4_bare_list"}),
            ("bh", "SPY")]


def is_pairs(res):
    """Every switch type against no switch, other dimensions equal (n >= 15, risk layer on)."""
    g = pd.read_csv(res / "grid_IS.csv")
    g = g[(g.risk_name != "novt") & (g.n >= 15)]
    key = ["n", "weight", "buffer", "risk_name"]
    no = g[g.switch_name == "none"].set_index(key)[["sharpe", "max_dd", "cagr"]]
    rows = []
    for s, h in g[g.switch_name != "none"].groupby("switch_name"):
        j = h.join(no, on=key, rsuffix="_no")
        rows.append({"switch": s, "pairs": len(j), "win_sharpe": (j.sharpe > j.sharpe_no).mean(),
                     "lower_mdd": (j.max_dd < j.max_dd_no).mean(), "d_cagr": (j.cagr - j.cagr_no).mean(),
                     "d_sharpe": (j.sharpe - j.sharpe_no).mean(), "d_mdd": (j.max_dd - j.max_dd_no).mean()})
    same = g[(g.n == 15) & (g.weight == "dv") & (g.buffer == 1) & (g.risk_name == "vt15")
             & (((g.switch_name == "hy252") & (g.recheck == "2W") & (g.dest == "redistribute")) | (g.switch_name == "none"))]
    return pd.DataFrame(rows).sort_values("d_sharpe", ascending=False), same


def stats(x):
    w = (1 + x).cumprod()
    c = w.iloc[-1] ** (252 / len(x)) - 1
    dd = (1 - w / w.cummax()).max()
    return {"cagr": c, "ann_vol": x.std() * np.sqrt(252), "sharpe": x.mean() / x.std() * np.sqrt(252), "max_dd": dd,
            "calmar": c / dd}


def main():
    res, data, ff = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    out = res / "switch_check"
    out.mkdir(exist_ok=True)
    pairs, same = is_pairs(res)
    pairs.to_csv(out / "IS_switch_vs_none_pairs.csv", index=False, float_format="%.4f")
    same.to_csv(out / "IS_frozen_switch_on_off.csv", index=False, float_format="%.4f")
    jobs = [(sp, START, None, 10.0, True) for sp in specs(res)]
    ret, expo = {}, {}
    with ProcessPoolExecutor(3, initializer=R._init, initargs=(data, ff)) as ex:
        for r, d, f, meta in ex.map(R._run_job, jobs):
            ret[r["strategy"]], expo[r["strategy"]] = d.ret.iloc[1:], d.exposure.iloc[1:]
    ret, expo = pd.DataFrame(ret), pd.DataFrame(expo)
    ret.to_csv(out / "daily_ret_2000_2026.csv.gz", float_format="%.8f")
    rows = []
    for p, (a, b) in PERIODS.items():
        for c in ret:
            rows.append({"period": p, "strategy": c, **stats(ret.loc[a:b, c]), "avg_exposure": expo.loc[a:b, c].mean()})
    pd.DataFrame(rows).to_csv(out / "periods_2000_2026.csv", index=False, float_format="%.4f")
    y = (1 + ret).groupby(ret.index.year).prod() - 1
    y["switch_minus_none"] = y.R4_frozen - y.R4_no_switch
    y.to_csv(out / "calendar_years_2000_2026.csv", float_format="%.4f")
    print(pairs.round(3).to_string(index=False))
    print(pd.DataFrame(rows).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
