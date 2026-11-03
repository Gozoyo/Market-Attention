"""Round 3 runner (docs/06_round3_protocol_megacap_momentum.md).

Usage: python -B round3.py --data DATA_DIR --out OUT_DIR [--workers N]

Stage 1  grid: 16 parameter sets on the training period only (2015-01-02 .. 2019-12-31, 10 bp).
Stage 2  selection: robust score = mean IS Sharpe of a set and its one-step neighbours.
Stage 3  frozen set + controls: fresh-start course windows (0/10/25 bp), one continuous path
         2015-01-02 .. data end, and a 2000-2014 appendix. All 16 sets are also run on the
         course windows and reported as a sensitivity appendix (not used for selection).
"""
import argparse
import copy
import itertools
import json
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Market, Context, run  # noqa: E402
from megamomentum import MegaCapRotation, MegaMomentum, TopDollarVolume  # noqa: E402
from metrics import perf, turnover, window  # noqa: E402
from strategies import BuyHold, Momentum, Panel  # noqa: E402

CASH = "BIL"
GRID = {"pool_n": [30, 50], "k": [10, 15], "look": [63, 126], "schedule": ["2W", "M"]}
TRAIN = ("2015-01-02", "2020-01-01")
COURSE = {   # [start, exclusive end)
    "IS_2015_2019": ("2015-01-01", "2020-01-01"),
    "OOS_A_2024H1": ("2024-01-01", "2024-07-01"),
    "OOS_B_2021": ("2021-03-01", "2021-10-01"),
    "OOS_C_2026": ("2026-05-01", "2026-11-01"),
    "stress_covid": ("2020-02-01", "2020-08-01"),
    "stress_liberation": ("2025-04-01", "2025-06-01"),
}
CONT = ("2015-01-02", None)
APPENDIX = ("2000-01-03", "2015-01-01")
COSTS = [0.0, 10.0, 25.0]

_M = None


def _init(data):
    global _M
    _M = Market(data)


def name_of(p):
    return f"MEGA_pool{p['pool_n']}_k{p['k']}_L{p['look']}_{p['schedule']}"


def make(spec):
    kind, arg = spec
    if kind == "mega":
        return MegaMomentum(name_of(arg), **arg)
    if kind == "bh":
        return BuyHold(arg)
    if kind == "topdv":
        return TopDollarVolume(f"TopDV{arg}_EW_M", n=arg)
    if kind == "rot":
        return MegaCapRotation({"none": "A_MegaCap10_EW_M", "mom126": "B_MegaCap10_Mom126_M",
                                "sector": "C_MegaCap10_Sector_M"}[arg], n=10, switch=arg)
    if kind == "jt":
        return Momentum("JT_MOM12_1_top50_M", n=50)
    raise ValueError(kind)


def last_day_before(m, end):
    return None if end is None else str(m.dates[m.dates.searchsorted(pd.Timestamp(end)) - 1].date())


def _job(job):
    spec, start, end, cost, keep = job
    s = make(spec)
    t = time.time()
    res = run(s, _M, start, end=last_day_before(_M, end), cost_bps=cost, cash_yield=CASH)
    p = perf(res.daily.ret.iloc[1:], res.daily.exposure)
    tv = turnover(res)
    out = {"strategy": s.name, "start": start, "end": end, "cost_bps": cost, "secs": time.time() - t}
    out.update(p)
    out.update(tv)
    return out, (res.daily if keep else None), (res.fills if keep else None), s.describe()


def lookahead(m, specs, n=4, seed=1):
    """Targets on a panel truncated at the signal day must equal those on the full panel."""
    rng = np.random.default_rng(seed)
    days = [t for t in range(m.date_index("2015-06-01"), m.T - 1) if m.month_end[t] and m.week_end[t]]
    for spec in specs:
        for t in rng.choice(days, n, replace=False):
            cut = copy.copy(m)
            for attr in ["close", "close_ffill", "tradable", "member", "dollar_volume"]:
                arr = getattr(m, attr).copy()
                arr[t + 1:] = np.nan if arr.dtype.kind == "f" else False
                setattr(cut, attr, arr)
            outs = []
            for mk in (m, cut):
                s = make(spec)
                Panel._cache.pop(id(mk), None)
                s.prepare(mk)
                s.started = True          # compare a scheduled check, not the first-day build
                ctx = Context(t, np.zeros(m.N), 1.0, np.full(m.N, -1), np.full(m.N, np.nan), np.full(m.N, np.nan), {})
                o = s.on_close(ctx)
                outs.append(None if o is None else np.nan_to_num(o, nan=-1))
            a, b = outs
            assert (a is None and b is None) or np.allclose(a, b), f"look-ahead in {spec} at {m.dates[t].date()}"
        print(f"look-ahead check passed: {make(spec).name} at {n} dates", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--stage", choices=["grid", "all"], default="all", help="grid = training period only")
    a = ap.parse_args()
    out = Path(a.out)
    (out / "fills").mkdir(parents=True, exist_ok=True)
    m = Market(a.data)
    grid = [dict(zip(GRID, v)) for v in itertools.product(*GRID.values())]

    lookahead(m, [("mega", grid[0]), ("mega", grid[-1]), ("rot", "none"), ("rot", "mom126"), ("rot", "sector")])

    with ProcessPoolExecutor(a.workers, initializer=_init, initargs=(a.data,)) as ex:
        # Stage 1: training period only
        rows = [r for r, *_ in ex.map(_job, [(("mega", p), TRAIN[0], TRAIN[1], 10.0, False) for p in grid])]
        g = pd.DataFrame(rows)
        for key in GRID:
            g[key] = [p[key] for p in grid]
        sh = {name_of(p): r["sharpe"] for p, r in zip(grid, rows)}

        def neighbours(p):
            for key, vals in GRID.items():
                for v in vals:
                    if v != p[key]:
                        yield name_of({**p, key: v})
        g["robust_score"] = [np.mean([sh[name_of(p)]] + [sh[n] for n in neighbours(p)]) for p in grid]
        g = g.sort_values(["robust_score", "trade_days_per_year"], ascending=[False, True]).reset_index(drop=True)
        best = g.robust_score.iloc[0]
        tied = g[g.robust_score >= best - 0.02]
        chosen = tied.sort_values("trade_days_per_year").iloc[0]
        frozen = {k: (int(chosen[k]) if k != "schedule" else chosen[k]) for k in GRID}
        g.to_csv(out / "grid_training.csv", index=False, float_format="%.6f")
        (out / "selection.json").write_text(json.dumps({"frozen": frozen, "name": name_of(frozen),
                                                         "robust_score": float(chosen.robust_score),
                                                         "tie_band": 0.02}, indent=2))
        print("frozen:", name_of(frozen), flush=True)
        print(g[["strategy", "sharpe", "robust_score", "cagr", "max_dd", "trade_days_per_year"]].round(3).to_string(), flush=True)
        if a.stage == "grid":
            return

        # Stage 3: frozen set + controls
        controls = [("bh", "SPY"), ("bh", "QQQ"), ("bh", "RSP"), ("jt", None)]
        # Amendment 1: three frozen mega-cap rotation designs (A is identical to the TopDV10 control).
        amended = [("rot", "none"), ("rot", "mom126"), ("rot", "sector")]
        main_specs = amended + [("mega", frozen)] + controls
        jobs = []
        for spec in main_specs:
            for w, (s0, e0) in COURSE.items():
                for c in COSTS:
                    jobs.append((spec, s0, e0, c, False))
            for c in COSTS:
                jobs.append((spec, CONT[0], CONT[1], c, True))
            jobs.append((spec, APPENDIX[0], APPENDIX[1], 10.0, spec[0] in ("mega", "rot")))
        for p in grid:
            if p != frozen:
                for w, (s0, e0) in COURSE.items():
                    jobs.append((("mega", p), s0, e0, 10.0, False))
        res_rows, daily, metas = [], {}, {}
        for job, (r, d, f, meta) in zip(jobs, ex.map(_job, jobs)):
            spec, s0, e0, c, keep = job
            wname = next((w for w, se in COURSE.items() if se == (s0, e0)), "continuous_2015" if s0 == CONT[0] else "appendix_2000_2014")
            r["window"] = wname
            r["frozen"] = spec == ("mega", frozen) or spec[0] == "rot"
            res_rows.append(r)
            metas[r["strategy"]] = meta
            if keep:
                daily[f"{r['strategy']}@{c:g}bp@{wname}"] = d
                f.to_csv(out / "fills" / f"{r['strategy']}_{wname}_{int(c)}bps.csv.gz", index=False, float_format="%.2f")
    R = pd.DataFrame(res_rows)
    R.to_csv(out / "runs.csv", index=False, float_format="%.6f")
    rets = pd.DataFrame({k: v.ret for k, v in daily.items()})
    rets.to_csv(out / "daily_net_returns.csv.gz", float_format="%.8f")
    expo = pd.DataFrame({k: v.exposure for k, v in daily.items()})
    expo.to_csv(out / "daily_exposure.csv.gz", float_format="%.5f")
    snap = json.loads((Path(a.data) / "snapshot.json").read_text())
    (out / "run_info.json").write_text(json.dumps({
        "command": " ".join(sys.argv), "python": platform.python_version(), "numpy": np.__version__,
        "pandas": pd.__version__, "host": platform.node(), "finished": time.strftime("%Y-%m-%d %H:%M:%S"),
        "data": snap, "grid": GRID, "train": TRAIN, "course_windows": COURSE, "continuous": CONT,
        "appendix": APPENDIX, "costs": COSTS, "cash_yield": CASH, "frozen": frozen, "strategies": metas,
    }, indent=2, default=str))
    print("done", flush=True)


if __name__ == "__main__":
    main()
