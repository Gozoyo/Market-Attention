"""Round 4 revision (docs/10_round4_results.md section 9): drop the per-stock switch from the eligible set, re-apply the
pre-registered main-effects rule on the training grid, freeze, and run once.

The only change to the protocol is the eligibility rule (switch must be "none" instead of "not none"); the grid,
the selection rule and the candidate check are unchanged, and nothing after 2019 is read before the freeze.

Usage: python -B revise_round4.py RESULTS_ROUND4 DATA_DIR FF3_CSV"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import round4 as R  # noqa: E402

DIMS = ["n", "weight", "buffer", "risk"]


def reselect(res):
    g = pd.read_csv(res / "grid_IS.csv")
    e = g[(g.switch_name == "none") & (g.n >= 15) & (g.risk_name != "novt")]
    rows, win = [], {}
    for d, col in zip(DIMS, ["n", "weight", "buffer", "risk_name"]):
        m = e.groupby(col)[["sharpe", "sharpe_h1", "sharpe_h2", "cagr", "max_dd"]].mean()
        win[d] = m.sharpe.idxmax()
        rows += [{"dim": d, "level": str(k), **v} for k, v in m.to_dict("index").items()]
    risk = {R.risk_name(r): r for r in R.RISK}[win["risk"]]
    chosen = {"n": int(win["n"]), "weight": win["weight"], "buffer": int(win["buffer"]), "switch": ("none",),
              "recheck": "M", "dest": "cash", "risk": risk}
    c = g[g.config == R.name_of(chosen)].iloc[0]
    spy = json.loads((res / "validation_IS.json").read_text())["spy_IS"]
    pct = float((e.sharpe < c.sharpe).mean())
    ok = bool(c.cagr > spy["cagr"] and c.sharpe > spy["sharpe"] and pct >= 0.75)
    sel = {"rule": "main_effects on 224 no-switch configs (n>=15, risk layer on)", "chosen": chosen,
           "config": c.config, "candidate_ok": ok, "pct_of_eligible": pct,
           "IS": {k: float(c[k]) for k in ("cagr", "sharpe", "max_dd", "ann_vol", "avg_exposure",
                                          "trade_days_per_year", "sharpe_h1", "sharpe_h2")}}
    return sel, pd.DataFrame(rows)


def main():
    res, data, ff = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    out = res / "revision"
    (out / "fills").mkdir(parents=True, exist_ok=True)
    sel, me = reselect(res)
    me.to_csv(out / "main_effects_no_switch_IS.csv", index=False, float_format="%.4f")
    (out / "selection_revised.json").write_text(json.dumps(sel, indent=2, default=str))
    print(json.dumps(sel, indent=1, default=str), flush=True)
    assert sel["candidate_ok"]
    spec = ("r4", {**sel["chosen"], "label": "R4_revised"})
    jobs = []
    for s0, e0 in R.COURSE.values():
        for c in (0.0, 10.0, 25.0):
            jobs.append((spec, s0, e0, c, False))
    for c in (0.0, 10.0, 25.0, 50.0):
        jobs.append((spec, R.CONT[0], R.CONT[1], c, c == 10.0))
    jobs.append((spec, R.APPENDIX[0], R.APPENDIX[1], 10.0, True))
    jobs.append((("r4", {**sel["chosen"], "delay": 1, "label": "R4_revised_delay1"}), R.CONT[0], R.CONT[1], 10.0, False))
    rows, daily = [], {}
    with ProcessPoolExecutor(3, initializer=R._init, initargs=(data, ff)) as ex:
        for job, (r, d, f, meta) in zip(jobs, ex.map(R._run_job, jobs)):
            s0, c, keep = job[1], job[3], job[4]
            r["window"] = next((w for w, se in R.COURSE.items() if se == (job[1], job[2])),
                               "continuous_2015" if s0 == R.CONT[0] else "appendix_2000_2014")
            rows.append(r)
            if keep:
                daily[f"{r['strategy']}@{c:g}bp@{r['window']}"] = d.ret
                f.to_csv(out / "fills" / f"{r['strategy']}_{r['window']}_{int(c)}bps.csv.gz", index=False,
                         float_format="%.2f")
    runs = pd.DataFrame(rows)
    runs.to_csv(out / "runs_revised.csv", index=False, float_format="%.6f")
    pd.DataFrame(daily).to_csv(out / "daily_net_returns_revised.csv.gz", float_format="%.8f")
    cols = ["strategy", "window", "cost_bps", "total_return", "cagr", "sharpe_excess", "max_dd", "underwater_months",
            "trade_days_per_year", "avg_exposure"]
    print(runs[cols].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
