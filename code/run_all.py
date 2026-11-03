"""Run every registered configuration at each cost level and write all result files.

Usage: python -B run_all.py --data DATA_DIR --ff FF3_CSV --out RESULTS_DIR [--costs 0 10 25] [--only NAME ...]
"""
import argparse
import json
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Market, run  # noqa: E402
from metrics import summarize, turnover, WINDOWS  # noqa: E402
import registry  # noqa: E402

START = "1997-01-02"          # warm-up: first signals need 12 months of prices
TURNOVER_PERIODS = {"full_1998": ("1998-01-01", None), "since_2015": ("2015-01-01", None)}

_MKT = None
_BUILD = None


def _init(data, which):
    global _MKT, _BUILD
    _MKT = Market(data)
    _BUILD = getattr(registry, which)


def _job(args):
    name, cost, ff, out = args
    strat = _BUILD(ff)[name]
    t = time.time()
    res = run(strat, _MKT, START, cost_bps=cost)
    spy = _MKT.close_ffill[:, _MKT.idx("SPY")]
    spy_ret = pd.Series(np.r_[np.nan, spy[1:] / spy[:-1] - 1], index=_MKT.dates).reindex(res.daily.index)
    summ = summarize(res, spy_ret)
    tov = []
    for p, (a, b) in TURNOVER_PERIODS.items():
        row = {"strategy": name, "cost_bps": cost, "period": p}
        row.update(turnover(res, a, b))
        tov.append(row)
    fdir = Path(out) / "fills"
    fdir.mkdir(parents=True, exist_ok=True)
    res.fills.to_csv(fdir / f"{name}_{int(cost)}bps.csv.gz", index=False, float_format="%.2f")
    d = res.daily[["ret", "exposure", "n_hold", "cost"]].copy()
    return name, cost, summ, pd.DataFrame(tov), d, res.meta, time.time() - t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--ff", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--costs", nargs="+", type=float, default=[0, 10, 25])
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--registry", default="build_registry", help="build_registry or build_innovation")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    names = list(getattr(registry, a.registry)(a.ff).keys())
    if a.only:
        names = [n for n in names if n in a.only]
    jobs = [(n, c, a.ff, str(out)) for n in names for c in a.costs]
    summaries, tovs, daily, metas, log = [], [], {}, {}, []
    with ProcessPoolExecutor(a.workers, initializer=_init, initargs=(a.data, a.registry)) as ex:
        for name, cost, summ, tov, d, meta, secs in ex.map(_job, jobs):
            summaries.append(summ)
            tovs.append(tov)
            daily[(name, cost)] = d
            metas[name] = meta
            log.append(f"{name} {cost:g}bp {secs:.1f}s")
            print(log[-1], flush=True)
    pd.concat(summaries).to_csv(out / "summary.csv", index=False, float_format="%.6f")
    pd.concat(tovs).to_csv(out / "turnover.csv", index=False, float_format="%.6f")
    rets = pd.DataFrame({f"{n}@{c:g}bp": d.ret for (n, c), d in daily.items()})
    rets.to_csv(out / "daily_net_returns.csv.gz", float_format="%.8f")
    expo = pd.DataFrame({f"{n}@{c:g}bp": d.exposure for (n, c), d in daily.items() if c == a.costs[0]})
    expo.to_csv(out / "daily_exposure.csv.gz", float_format="%.5f")
    snap = json.loads((Path(a.data) / "snapshot.json").read_text())
    info = {
        "command": " ".join(sys.argv), "python": platform.python_version(), "numpy": np.__version__,
        "pandas": pd.__version__, "host": platform.node(), "finished": time.strftime("%Y-%m-%d %H:%M:%S"),
        "data": snap, "start": START, "windows": WINDOWS, "costs_bps_per_side": a.costs,
        "strategies": metas, "log": log,
    }
    (out / "run_info.json").write_text(json.dumps(info, indent=2, default=str))


if __name__ == "__main__":
    main()
