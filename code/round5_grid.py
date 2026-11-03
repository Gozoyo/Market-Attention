"""Round 5 risk-control grid (docs/14_round5_risk_research_protocol.md), run on the training period 2015-2019 and on the
2000-2014 stress period. Nothing after 2019 is read: the panel is sliced to 1998-12 .. 2020-01 before any run.
Stage A: 1,470 configurations (risk layer x leverage x stops x take-profit). Stage B: 144 configurations
(conditional targeting and month-end trend targets x trade threshold x position cap).

Usage: python -B round5_grid.py --data DATA_DIR --ff FF3_CSV --out OUT_DIR --work WORK_DIR [--workers N] [--stage A|B]"""
import argparse
import itertools
import json
import os
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Market, run  # noqa: E402
from metrics import turnover  # noqa: E402
from rotation5 import Rotation5  # noqa: E402
from universe import tbill_daily  # noqa: E402

SLICE = ("1998-12-01", "2020-01-31")
PERIODS = {"IS": ("2015-01-02", "2019-12-31"), "stress": ("2000-01-03", "2014-12-31")}
HALF = "2017-07-01"
RISK = ([("none",)] + [(k, x, w) for k in ("vt", "dvt") for x in (0.12, 0.15, 0.20) for w in (21, 63)]
        + [(k, u, d, 21) for k in ("tvt", "tdvt") for u, d in ((0.20, 0.12), (0.25, 0.15))])
LEV = [1.0, 1.25, 1.5]
STOP = [("none",)] + [("trail", k) for k in (0.10, 0.15, 0.20, 0.25, 0.30)] + [("fixed", k) for k in (0.10, 0.15, 0.20, 0.25)]
TP = [("none",), ("trim", 0.30), ("trim", 0.50)]
BORROW = 0.01

_M = _RF = None


def specs():
    out = []
    for risk, lev, stop, tp in itertools.product(RISK, LEV, STOP, TP):
        if risk[0] == "none" and lev != 1.0:
            continue
        out.append({"risk": risk, "lev": lev, "stop": stop, "tp": tp})
    return out


def specs_b():
    risks = [(("vt", 0.15, 21), "sma200")] + [(("cvt", 0.15, 21, q), "sma200") for q in (0.67, 0.80, 0.90)]
    risks += [(("tvt", up, down, 21), rule) for rule in ("sma200", "sma10m") for down in (0.10, 0.12) for up in (0.15, 0.20, None)]
    return [{"risk": r, "trend_rule": rule, "lev": 1.0, "stop": ("none",), "tp": ("none",), "band": band, "cap": cap}
            for (r, rule), band, cap in itertools.product(risks, (0.05, 0.10, 0.20), (0.20, 0.15, 0.10))]


def specs_c():
    risks = [("vt", 0.15, 21), ("avt", 0.15, 21, 0.20), ("avt", 0.15, 21, 0.25), ("cvt", 0.15, 21, 0.80, 1260)]
    return [{"risk": r, "trend_rule": "sma200", "lev": 1.0, "stop": ("none",), "tp": ("none",), "band": band, "cap": 0.20}
            for r, band in itertools.product(risks, (0.05, 0.10))]


def name_b(s):
    r = s["risk"]
    if r[0] == "cvt":
        rs = f"cvt{int(r[1] * 100)}q{int(round(r[3] * 100))}" + (f"L{r[4]}" if len(r) > 4 else "")
    elif r[0] == "avt":
        rs = f"avt{int(r[1] * 100)}above{int(r[3] * 100)}"
    elif r[0] == "tvt":
        rs = f"tvt{'X' if r[1] is None else int(r[1] * 100)}-{int(r[2] * 100)}{'m' if s['trend_rule'] == 'sma10m' else 'd'}"
    else:
        rs = f"vt{int(r[1] * 100)}"
    return f"R5B_{rs}_band{int(s['band'] * 100)}_cap{int(s['cap'] * 100)}"


def name_of(s):
    if "band" in s:
        return name_b(s)
    r = s["risk"]
    rs = "none" if r[0] == "none" else (f"{r[0]}{int(r[1] * 100)}_{r[2]}" if r[0] in ("vt", "dvt")
                                         else f"{r[0]}{int(r[1] * 100)}-{int(r[2] * 100)}_{r[3]}")
    st = "nostop" if s["stop"][0] == "none" else f"{s['stop'][0]}{int(s['stop'][1] * 100)}"
    tp = "notp" if s["tp"][0] == "none" else f"tp{int(s['tp'][1] * 100)}"
    return f"R5_{rs}_L{s['lev']:g}_{st}_{tp}"


def build_slice(data, out):
    z = np.load(Path(data) / "panel.npz", allow_pickle=True)
    dates = pd.to_datetime(z["dates"])
    i0, i1 = dates.searchsorted(pd.Timestamp(SLICE[0])), dates.searchsorted(pd.Timestamp(SLICE[1]))
    tick = z["tickers"].astype(str)
    cols = np.flatnonzero(z["member"][i0:i1].any(0) | (tick == "SPY"))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    np.savez(out / "panel.npz", **{k: (z[k][i0:i1][:, cols] if z[k].ndim == 2 else (z[k][cols] if k != "dates" else z[k][i0:i1]))
                                   for k in z.files})
    for f in ("exit_gaps.csv", "snapshot.json"):
        if (Path(data) / f).exists():
            shutil.copy(Path(data) / f, out / f)
    return len(cols), str(dates[i0].date()), str(dates[i1 - 1].date())


def _init(data, ff):
    global _M, _RF
    try:
        import psutil
        psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    except Exception:
        pass
    _M = Market(data)
    _RF = tbill_daily(_M, ff)


def _job(args):
    k, spec, period = args
    s0, s1 = PERIODS[period]
    s = Rotation5(name_of(spec), _RF, **spec)
    res = run(s, _M, s0, end=s1, cost_bps=10.0, cash_rate=_RF, borrow_spread=BORROW if spec["lev"] > 1 else None)
    d = res.daily.iloc[1:]
    i0 = _M.date_index(s0)
    rf = _RF[i0 + 1:i0 + 1 + len(d)]
    r = d.ret.to_numpy()
    ex = r - rf
    w = np.cumprod(1 + r)
    dd = 1 - w / np.maximum.accumulate(np.maximum(w, 1.0))
    half = np.asarray(d.index >= np.datetime64(HALF))
    sh = lambda x: x.mean() / x.std(ddof=1) * np.sqrt(252)
    tv = turnover(res)
    row = {"k": k, "config": s.name, "period": period, "cagr": w[-1] ** (252 / len(r)) - 1, "sharpe": sh(ex),
           "sharpe_h1": sh(ex[~half]) if period == "IS" else np.nan, "sharpe_h2": sh(ex[half]) if period == "IS" else np.nan,
           "max_dd": dd.max(), "ann_vol": r.std(ddof=1) * np.sqrt(252), "avg_exposure": d.exposure.mean(),
           "max_exposure": d.exposure.max(), "trade_days_per_year": tv["trade_days_per_year"],
           "annual_traded_x_nav": tv["annual_traded_x_nav"]}
    return row, (r.astype(np.float32) if period == "IS" else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--ff", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--stage", choices=["A", "B", "C"], default="A")
    a = ap.parse_args()
    out, work = Path(a.out), Path(a.work)
    out.mkdir(parents=True, exist_ok=True)
    sl = work / "panel_1999_2019"
    ncols, d0, d1 = build_slice(a.data, sl)
    print(f"slice {d0} .. {d1}, {ncols} columns", flush=True)
    sp = {"A": specs, "B": specs_b, "C": specs_c}[a.stage]()
    tag = "" if a.stage == "A" else f"{a.stage}_"
    if a.limit:
        sp = sp[:a.limit]
    jobs = [(k, s, p) for p in PERIODS for k, s in enumerate(sp)]
    t0 = time.time()
    rows, R = [], {}
    with ProcessPoolExecutor(a.workers, initializer=_init, initargs=(str(sl), a.ff)) as ex:
        for i, (row, r) in enumerate(ex.map(_job, jobs, chunksize=4)):
            rows.append(row)
            if r is not None:
                R[row["k"]] = r
            if (i + 1) % 200 == 0:
                print(f"{i + 1}/{len(jobs)} done, {time.time() - t0:.0f}s", flush=True)
    g = pd.DataFrame(rows)
    meta = pd.DataFrame([{"k": k, "risk": str(s["risk"]), "risk_kind": s["risk"][0], "lev": s["lev"], "stop": str(s["stop"]),
                          "tp": str(s["tp"]), "trend_rule": s.get("trend_rule", "sma200"), "band": s.get("band", 0.10),
                          "cap": s.get("cap", 0.20)} for k, s in enumerate(sp)])
    g = g.merge(meta, on="k")
    g[g.period == "IS"].to_csv(out / f"grid_{tag}IS.csv", index=False, float_format="%.5f")
    g[g.period == "stress"].to_csv(out / f"grid_{tag}stress_2000_2014.csv", index=False, float_format="%.5f")
    np.save(work / f"grid_{tag}IS_returns.npy", np.stack([R[k] for k in sorted(R)]))
    (out / f"grid_{tag}info.json").write_text(json.dumps({"slice": [d0, d1, ncols], "periods": PERIODS, "n_configs": len(sp),
                                                    "borrow_spread": BORROW, "seconds": time.time() - t0}, indent=2))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
