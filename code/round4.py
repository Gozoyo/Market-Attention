"""Round 4 runner (docs/09_round4_protocol.md).

Usage:
  python -B round4.py --data DATA_DIR --ff FF3_CSV --out OUT_DIR --work WORK_DIR [--workers N] [--stage grid|frozen|all]

grid    19,520 configurations on the training period only (2015-01-02 .. 2019-12-31, 10 bp), on a
        slice of the panel (2013-06 .. 2020-01, S&P members only) checked to match the full panel.
        Then the pre-registered selection and every training-period validation: halves, CSCV PBO
        (16 blocks) for two selection rules, deflated Sharpe, SPA vs SPY, rebalance-day luck and
        the parameter neighbourhood. Nothing after 2019 is read in this stage.
frozen  The frozen configuration and the controls, run once: fresh-start course windows
        (0/10/25 bp), one continuous path 2015-01-02 .. data end (0/10/25/50 bp, plus a
        one-day-late fill), a 2000-2014 appendix, and post-hoc ablations.
"""
import argparse
import copy
import itertools
import json
import platform
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Context, Market, run  # noqa: E402
from megamomentum import MegaCapRotation  # noqa: E402
from metrics import perf, turnover  # noqa: E402
from overfit import N01, dsr, effective_n, spa  # noqa: E402
from rotation4 import Rotation4  # noqa: E402
from strategies import BuyHold, Panel  # noqa: E402
from universe import tbill_daily  # noqa: E402

TRAIN = ("2015-01-02", "2019-12-31")
HALF = "2017-07-01"
SLICE = ("2013-06-03", "2020-01-31")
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

NS = [10, 15, 20, 25, 30]
WEIGHTS = ["ew", "sqrtdv", "dv", "ivol"]
BUFFERS = [0, 1]                                   # 1 = hold until rank > 2n
SWITCHES = [("tsmom", 63, "zero"), ("tsmom", 126, "zero"), ("tsmom", 252, "zero"), ("tsmom", 126, "tbill"),
            ("tsmom", 252, "tbill"), ("13612w",), ("vote",), ("sma10m",), ("hyst", 126, 0.05), ("hyst", 252, 0.05)]
RECHECK = ["M", "2W"]
DEST = ["cash", "redistribute", "spy"]
RISK = [(None, False), (0.20, False), (0.15, False), (0.12, False), (None, True), (0.20, True), (0.15, True), (0.12, True)]
DIMS = ["n", "weight", "buffer", "switch", "recheck", "dest", "risk"]

_M = _RF = None


def sw_name(sw):
    if sw[0] == "tsmom":
        return f"ts{sw[1]}{'t' if sw[2] == 'tbill' else 'z'}"
    if sw[0] == "hyst":
        return f"hy{sw[1]}"
    return sw[0]


def risk_name(r):
    vt, dd = r
    return (f"vt{int(round(vt * 100))}" if vt else "novt") + ("_dd" if dd else "")


def name_of(s):
    return (f"R4_n{s['n']}_{s['weight']}_b{s['buffer']}_{sw_name(s['switch'])}_{s['recheck']}_{s['dest']}_"
            f"{risk_name(s['risk'])}")


def grid_specs():
    out = []
    for n, w, b in itertools.product(NS, WEIGHTS, BUFFERS):
        for sw in SWITCHES + [("none",)]:
            rd = list(itertools.product(RECHECK, DEST)) if sw[0] != "none" else [("M", "cash")]
            for (rc, de), rk in itertools.product(rd, RISK):
                out.append({"n": n, "weight": w, "buffer": b, "switch": sw, "recheck": rc, "dest": de, "risk": rk})
    return out


def eligible(s):
    return s["n"] >= 15 and s["switch"][0] != "none" and s["risk"] != (None, False)


def make(spec, rf):
    kind, arg = spec
    if kind == "r4":
        a = dict(arg)
        vt, dd = a.pop("risk")
        a["switch"] = tuple(a["switch"])
        a["buffer"] = a["n"] if a["buffer"] == 1 else 0
        extra = {k: a.pop(k) for k in ("offset", "delay", "label") if k in a}
        return Rotation4(extra.get("label") or name_of(arg), rf, vt=vt, dd=dd,
                         offset=extra.get("offset", 0), delay=extra.get("delay", 0), **a)
    if kind == "bh":
        return BuyHold(arg)
    if kind == "rot":
        sw, dedup = arg
        nm = {"none": "A", "mom126": "B", "sector": "C"}[sw]
        return MegaCapRotation(f"{nm}_MegaCap10_{'fixed' if dedup else 'round3'}", n=10, switch=sw, dedupe=dedup)
    raise ValueError(kind)


# ---------------------------------------------------------------------------------------------
def build_slice(data, out):
    """Training-period copy of the panel: dates in SLICE, S&P members plus SPY."""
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
    return len(cols)


def _init(data, ff):
    global _M, _RF
    _M = Market(data)
    _RF = tbill_daily(_M, ff)


def _grid_job(args):
    k, spec = args
    s = make(("r4", spec), _RF)
    res = run(s, _M, TRAIN[0], end=TRAIN[1], cost_bps=10.0, cash_rate=_RF)
    d = res.daily.iloc[1:]
    rf = _RF[_M.date_index(TRAIN[0]) + 1:_M.date_index(TRAIN[1]) + 1]
    ex = d.ret.to_numpy() - rf
    p = perf(d.ret)
    tv = turnover(res)
    row = {"k": k, "config": s.name, "cagr": p["cagr"], "sharpe": ex.mean() / ex.std(ddof=1) * np.sqrt(252),
           "max_dd": p["max_dd"], "ann_vol": p["ann_vol"], "avg_exposure": d.exposure.mean(),
           "trade_days_per_year": tv["trade_days_per_year"], "annual_traded_x_nav": tv["annual_traded_x_nav"]}
    return row, d.ret.to_numpy().astype(np.float32)


def _run_job(job):
    spec, start, end, cost, keep = job
    s = make(spec, _RF)
    e = None if end is None else str(_M.dates[_M.dates.searchsorted(pd.Timestamp(end)) - 1].date())
    res = run(s, _M, start, end=e, cost_bps=cost, cash_rate=_RF)
    d = res.daily
    i0 = _M.date_index(start)
    rf = _RF[i0:i0 + len(d)]
    r = d.ret.iloc[1:]
    ex = r.to_numpy() - rf[1:]
    p = perf(r, d.exposure)
    tv = turnover(res)
    out = {"strategy": s.name, "start": start, "end": end, "cost_bps": cost,
           "sharpe_excess": ex.mean() / ex.std(ddof=1) * np.sqrt(252) if ex.std() > 0 else np.nan,
           "underwater_months": p["longest_underwater_days"] / 21}
    out.update(p)
    out.update(tv)
    return out, (d if keep else None), (res.fills if keep else None), s.describe()


# ---------------------------------------------------------------------------------------------
def codes_of(specs):
    lv = {"n": NS[1:], "weight": WEIGHTS, "buffer": BUFFERS, "switch": SWITCHES, "recheck": RECHECK, "dest": DEST,
          "risk": RISK[1:]}
    C = np.array([[lv[d].index(s[d]) for d in DIMS] for s in specs])
    return C, lv


def main_effects(sh, C, lv):
    out = {}
    for i, d in enumerate(DIMS):
        m = np.bincount(C[:, i], weights=sh, minlength=len(lv[d])) / np.bincount(C[:, i], minlength=len(lv[d]))
        out[d] = m
    return out


def pairwise(sh, C, lv):
    shape = [len(lv[d]) for d in DIMS]
    A = np.full(shape, np.nan)
    A[tuple(C.T)] = sh
    rows = []
    for i, d in enumerate(DIMS):
        for a, b in itertools.permutations(range(shape[i]), 2):
            x, y = np.take(A, a, axis=i), np.take(A, b, axis=i)
            rows.append({"dim": d, "level": str(lv[d][a]), "vs": str(lv[d][b]), "win_share": float((x > y).mean()),
                         "mean_diff": float(np.mean(x - y))})
    return pd.DataFrame(rows)


def cscv(Rex, C, lv, S=16, chunk=400):
    """CSCV with block aggregates. Returns PBO and logits for 'pick best' and 'main effects'."""
    T, K = Rex.shape
    blocks = np.array_split(np.arange(T), S)
    n_b = np.array([len(b) for b in blocks], float)
    s1 = np.stack([Rex[b].sum(0) for b in blocks]).astype(np.float64)
    s2 = np.stack([(Rex[b].astype(np.float64) ** 2).sum(0) for b in blocks])
    combos = np.array(list(itertools.combinations(range(S), S // 2)))
    ind = np.zeros((len(combos), S))
    ind[np.arange(len(combos))[:, None], combos] = 1
    onehots = []
    for i, d in enumerate(DIMS):
        oh = np.zeros((K, len(lv[d])))
        oh[np.arange(K), C[:, i]] = 1
        onehots.append(oh / oh.sum(0))
    lookup = {tuple(c): k for k, c in enumerate(C)}

    def sh(I):
        n = I @ n_b
        m = (I @ s1) / n[:, None]
        v = ((I @ s2) - n[:, None] * m ** 2) / (n[:, None] - 1)
        return m / np.sqrt(np.maximum(v, 1e-30))

    out = {"best": [], "main": []}
    for c0 in range(0, len(combos), chunk):
        I = ind[c0:c0 + chunk]
        tr, te = sh(I), sh(1 - I)
        pick = {"best": tr.argmax(1)}
        winners = np.stack([(tr @ oh).argmax(1) for oh in onehots], 1)
        pick["main"] = np.array([lookup[tuple(w)] for w in winners])
        for rule, j in pick.items():
            tj = te[np.arange(len(j)), j]
            w = (te < tj[:, None]).sum(1) + 0.5 * ((te == tj[:, None]).sum(1) - 1)
            q = (w + 1) / (K + 1)
            out[rule].extend(np.log(q / (1 - q)).tolist())
    return {r: {"pbo": float((np.array(v) <= 0).mean()), "median_logit": float(np.median(v)),
                "median_oos_quantile": float(np.median(1 / (1 + np.exp(-np.array(v)))))} for r, v in out.items()}, out


def neighbours(spec, specs_idx, lv):
    out = []
    for d in lv:
        for v in lv[d]:
            if v != spec[d]:
                k = specs_idx.get(name_of({**spec, d: v}))
                if k is not None:
                    out.append((d, v, k))
    return out


def lookahead(m, rf, specs, n=3, seed=1):
    """Targets computed on a panel cut at the signal day must equal those on the full panel."""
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
                s = make(spec, rf)
                Panel._cache.pop(id(mk), None)
                s.prepare(mk)
                ctx = Context(t, np.zeros(m.N), 1.0, np.full(m.N, -1), np.full(m.N, np.nan), np.full(m.N, np.nan), {})
                o = s.on_close(ctx)
                outs.append(None if o is None else np.nan_to_num(o, nan=-1))
            a, b = outs
            assert (a is None and b is None) or np.allclose(a, b), f"look-ahead in {spec} at {m.dates[t].date()}"
        print(f"look-ahead check passed: {make(spec, rf).name} at {n} dates", flush=True)


# ---------------------------------------------------------------------------------------------
def stage_grid(a, out, work):
    sl = Path(work) / "panel_train_slice"
    ncols = build_slice(a.data, sl)
    specs = grid_specs()
    print(f"slice: {ncols} columns; grid: {len(specs)} configurations", flush=True)

    # The slice must reproduce the full panel exactly.
    mf = Market(a.data)
    rff = tbill_daily(mf, a.ff)
    ms = Market(sl)
    rfs = tbill_daily(ms, a.ff)
    for spec in [specs[0], specs[len(specs) // 2], specs[-1]]:
        r1 = run(make(("r4", spec), rff), mf, *TRAIN, cost_bps=10, cash_rate=rff).daily.ret.to_numpy()
        r2 = run(make(("r4", spec), rfs), ms, *TRAIN, cost_bps=10, cash_rate=rfs).daily.ret.to_numpy()
        assert np.allclose(r1, r2, atol=1e-12), f"slice mismatch for {name_of(spec)}"
    print("slice matches the full panel on 3 configurations", flush=True)
    lookahead(mf, rff, [("r4", s) for s in (specs[0], specs[-1],
                                             {"n": 20, "weight": "sqrtdv", "buffer": 1, "switch": ("hyst", 126, 0.05),
                                              "recheck": "2W", "dest": "redistribute", "risk": (0.15, True)},
                                             {"n": 25, "weight": "ivol", "buffer": 0, "switch": ("vote",),
                                              "recheck": "M", "dest": "spy", "risk": (0.12, False)})])
    del mf
    Panel._cache.clear()

    t0 = time.time()
    rows, rets = [None] * len(specs), [None] * len(specs)
    with ProcessPoolExecutor(a.workers, initializer=_init, initargs=(str(sl), a.ff)) as ex:
        for row, r in ex.map(_grid_job, list(enumerate(specs)), chunksize=40):
            rows[row["k"]], rets[row["k"]] = row, r
    print(f"grid done in {time.time() - t0:.0f}s", flush=True)
    g = pd.DataFrame(rows)
    for d in DIMS:
        g[d] = [str(s[d]) if d in ("switch", "risk") else s[d] for s in specs]
    g["switch_name"] = [sw_name(s["switch"]) for s in specs]
    g["risk_name"] = [risk_name(s["risk"]) for s in specs]
    g["eligible"] = [eligible(s) for s in specs]
    R = np.stack(rets, 1)                                          # T x K daily returns
    dates = ms.dates[ms.date_index(TRAIN[0]) + 1:ms.date_index(TRAIN[1]) + 1]
    rf = rfs[ms.date_index(TRAIN[0]) + 1:ms.date_index(TRAIN[1]) + 1]
    Rex = R - rf[:, None].astype(np.float32)
    np.save(Path(work) / "grid_IS_daily_returns.npy", R)
    h1 = np.asarray(dates < pd.Timestamp(HALF))
    for nm, mask in (("sharpe_h1", h1), ("sharpe_h2", ~h1)):
        X = Rex[mask]
        g[nm] = X.mean(0) / X.std(0, ddof=1) * np.sqrt(252)

    spy = run(BuyHold("SPY"), ms, *TRAIN, cost_bps=10, cash_rate=rfs).daily.ret.to_numpy()[1:]
    spy_ex = spy - rf
    spy_cagr = (1 + spy).prod() ** (252 / len(spy)) - 1
    spy_sh = spy_ex.mean() / spy_ex.std(ddof=1) * np.sqrt(252)

    el = np.flatnonzero(g.eligible.to_numpy())
    especs = [specs[k] for k in el]
    C, lv = codes_of(especs)
    sh = g.sharpe.to_numpy()[el]
    me = main_effects(sh, C, lv)
    me_h = {h: main_effects(g[h].to_numpy()[el], C, lv) for h in ("sharpe_h1", "sharpe_h2")}
    me_rows = []
    for i, d in enumerate(DIMS):
        for j, v in enumerate(lv[d]):
            me_rows.append({"dim": d, "level": str(v), "mean_sharpe": me[d][j], "mean_sharpe_h1": me_h["sharpe_h1"][d][j],
                            "mean_sharpe_h2": me_h["sharpe_h2"][d][j],
                            "mean_cagr": float(g.cagr.to_numpy()[el][C[:, i] == j].mean()),
                            "mean_max_dd": float(g.max_dd.to_numpy()[el][C[:, i] == j].mean())})
    pd.DataFrame(me_rows).to_csv(out / "main_effects_IS.csv", index=False, float_format="%.4f")
    pairwise(sh, C, lv).to_csv(out / "pairwise_wins_IS.csv", index=False, float_format="%.4f")

    win = {d: lv[d][int(np.argmax(me[d]))] for d in DIMS}
    cand = {**win}
    idx = {name_of(s): k for k, s in enumerate(specs)}
    kc = idx[name_of(cand)]
    pct = float((sh < g.sharpe.iloc[kc]).mean())
    rule = "main_effects"
    ok = g.cagr.iloc[kc] > spy_cagr and g.sharpe.iloc[kc] > spy_sh and pct >= 0.75
    chosen = cand
    if not ok:
        rule = "fallback_robust_score"
        pool = g.iloc[el][(g.cagr.iloc[el] > spy_cagr) & (g.sharpe.iloc[el] > spy_sh)]
        rs = {}
        for k in pool.k:
            s = specs[k]
            nb = [kk for d, v, kk in neighbours(s, idx, {"n": NS[1:], "buffer": BUFFERS,
                                                          "risk": [r for r in RISK[1:] if r[1] == s["risk"][1]]})
                  if g.eligible.iloc[kk]]
            rs[k] = np.mean([g.sharpe.iloc[k]] + [g.sharpe.iloc[kk] for kk in nb])
        pool = pool.assign(robust=pool.k.map(rs)).sort_values(["robust", "trade_days_per_year"], ascending=[False, True])
        tied = pool[pool.robust >= pool.robust.iloc[0] - 0.02]
        kc = int(tied.sort_values("trade_days_per_year").k.iloc[0])
        chosen = specs[kc]
    g["robust_score"] = np.nan
    g.to_csv(out / "grid_IS.csv", index=False, float_format="%.5f")
    print("main-effect winners:", {d: str(v) for d, v in win.items()}, "candidate ok:", ok, flush=True)
    print("chosen:", name_of(chosen), g.iloc[kc][["cagr", "sharpe", "max_dd", "trade_days_per_year"]].to_dict(), flush=True)

    # ---- training-period validation ---------------------------------------------------------
    val = {"rule_used": rule, "candidate": name_of(cand), "candidate_ok": bool(ok), "candidate_pct": pct,
           "spy_IS": {"cagr": spy_cagr, "sharpe": spy_sh}, "n_grid": len(specs), "n_eligible": len(el)}
    val["halves"] = {"spearman_h1_h2": float(pd.Series(g.sharpe_h1.to_numpy()[el]).corr(pd.Series(g.sharpe_h2.to_numpy()[el]), method="spearman")),
                     "winners_h1": {d: str(lv[d][int(np.argmax(me_h['sharpe_h1'][d]))]) for d in DIMS},
                     "winners_h2": {d: str(lv[d][int(np.argmax(me_h['sharpe_h2'][d]))]) for d in DIMS},
                     "chosen_pct_h1": float((g.sharpe_h1.to_numpy()[el] < g.sharpe_h1.iloc[kc]).mean()),
                     "chosen_pct_h2": float((g.sharpe_h2.to_numpy()[el] < g.sharpe_h2.iloc[kc]).mean())}
    Re = Rex[:, el]
    t0 = time.time()
    val["cscv"], logits = cscv(Re, C, lv, S=16)
    pd.DataFrame(logits).to_csv(out / "cscv_logits_IS.csv", index=False, float_format="%.4f")
    print(f"CSCV done in {time.time() - t0:.0f}s:", val["cscv"], flush=True)
    srd = Re.mean(0) / Re.std(0, ddof=1)
    active = R[:, el] - spy[:, None].astype(np.float32)
    neff = effective_n(active.astype(np.float64))
    val["effective_n"] = neff
    val["dsr"] = {f"N{n}": dsr(Rex[:, kc], srd, n) for n in (len(el), max(2, int(round(neff))))}
    t0 = time.time()
    val["spa_vs_spy"] = spa(active, B=500)
    val["spa_vs_spy"]["best_config"] = name_of(especs[val["spa_vs_spy"]["best"]])
    print(f"SPA done in {time.time() - t0:.0f}s:", val["spa_vs_spy"], flush=True)
    ex_c = (R[:, kc] - spy)
    val["chosen_vs_spy_IS"] = {"active_ann": float(ex_c.mean() * 252), "t": float(ex_c.mean() / ex_c.std(ddof=1) * np.sqrt(len(ex_c)))}

    nb = neighbours(chosen, idx, lv)
    val["neighbourhood"] = {"chosen_sharpe": float(g.sharpe.iloc[kc]),
                            "neighbours": [{"dim": d, "level": str(v), "sharpe": float(g.sharpe.iloc[k]),
                                            "cagr": float(g.cagr.iloc[k]), "max_dd": float(g.max_dd.iloc[k])} for d, v, k in nb]}
    luck = []
    with ProcessPoolExecutor(min(a.workers, 4), initializer=_init, initargs=(str(sl), a.ff)) as ex:
        jobs = [(("r4", {**chosen, "offset": o, "label": f"offset{o}"}), TRAIN[0], "2020-01-01", 10.0, False) for o in (0, 5, 10, 15)]
        for r, *_ in ex.map(_run_job, jobs):
            luck.append({k: r[k] for k in ("strategy", "cagr", "sharpe_excess", "max_dd")})
    val["rebalance_day_luck"] = luck
    sel = {"chosen": {**chosen, "switch": list(chosen["switch"]), "risk": list(chosen["risk"])}, "name": name_of(chosen),
           "rule": rule, "IS": g.iloc[kc][["cagr", "sharpe", "max_dd", "ann_vol", "trade_days_per_year", "avg_exposure"]].to_dict()}
    (out / "selection.json").write_text(json.dumps(sel, indent=2, default=float))
    (out / "validation_IS.json").write_text(json.dumps(val, indent=2, default=float))
    print(json.dumps(val, indent=1, default=float)[:4000], flush=True)
    return sel


def stage_frozen(a, out, sel):
    chosen = {**sel["chosen"], "switch": tuple(sel["chosen"]["switch"]), "risk": tuple(sel["chosen"]["risk"])}
    m = Market(a.data)
    rf = tbill_daily(m, a.ff)
    lookahead(m, rf, [("r4", chosen)])
    main = ("r4", {**chosen, "label": "R4_frozen"})
    refs = [("bh", "SPY"), ("bh", "QQQ"), ("bh", "RSP"), ("rot", ("none", True)), ("rot", ("mom126", True)),
            ("rot", ("sector", True)), ("rot", ("mom126", False)), ("r4", {**chosen, "n": 10, "label": "R4_frozen_n10"})]
    ablate = [("r4", {**chosen, "switch": ("none",), "recheck": "M", "dest": "cash", "label": "R4_no_switch"}),
              ("r4", {**chosen, "risk": (None, False), "label": "R4_no_risk_layer"}),
              ("r4", {**chosen, "switch": ("none",), "recheck": "M", "dest": "cash", "risk": (None, False), "label": "R4_bare_list"}),
              ("r4", {**chosen, "dest": "cash", "label": "R4_dest_cash"})]
    jobs = []
    for spec in [main] + refs:
        for s0, e0 in COURSE.values():
            for c in (0.0, 10.0, 25.0):
                jobs.append((spec, s0, e0, c, False))
        for c in (0.0, 10.0, 25.0) + ((50.0,) if spec is main else ()):
            jobs.append((spec, CONT[0], CONT[1], c, c == 10.0))
        jobs.append((spec, APPENDIX[0], APPENDIX[1], 10.0, True))
    jobs.append((("r4", {**chosen, "delay": 1, "label": "R4_frozen_delay1"}), CONT[0], CONT[1], 10.0, True))
    for spec in ablate:
        for s0, e0 in COURSE.values():
            jobs.append((spec, s0, e0, 10.0, False))
        jobs.append((spec, CONT[0], CONT[1], 10.0, True))
    for s0, e0 in COURSE.values():
        jobs.append((main, s0, e0, 10.0, True))       # keep fills of each course window
    rows, daily, metas = [], {}, {}
    (out / "fills").mkdir(exist_ok=True)
    with ProcessPoolExecutor(min(a.workers, 8), initializer=_init, initargs=(a.data, a.ff)) as ex:
        for job, (r, d, f, meta) in zip(jobs, ex.map(_run_job, jobs)):
            spec, s0, e0, c, keep = job
            wname = next((w for w, se in COURSE.items() if se == (s0, e0)), "continuous_2015" if s0 == CONT[0] else "appendix_2000_2014")
            r["window"] = wname
            rows.append(r)
            metas[r["strategy"]] = meta
            if keep:
                key = f"{r['strategy']}@{c:g}bp@{wname}"
                if wname in COURSE:
                    f.to_csv(out / "fills" / f"{r['strategy']}_{wname}_{int(c)}bps.csv.gz", index=False, float_format="%.2f")
                    continue
                daily[key] = d
                if r["strategy"].startswith("R4_frozen") or r["strategy"].startswith("B_"):
                    f.to_csv(out / "fills" / f"{r['strategy']}_{wname}_{int(c)}bps.csv.gz", index=False, float_format="%.2f")
    pd.DataFrame(rows).drop_duplicates(["strategy", "window", "cost_bps"]).to_csv(out / "runs.csv", index=False, float_format="%.6f")
    pd.DataFrame({k: v.ret for k, v in daily.items()}).to_csv(out / "daily_net_returns.csv.gz", float_format="%.8f")
    pd.DataFrame({k: v.exposure for k, v in daily.items()}).to_csv(out / "daily_exposure.csv.gz", float_format="%.5f")
    snap = json.loads((Path(a.data) / "snapshot.json").read_text())
    (out / "run_info.json").write_text(json.dumps({
        "command": " ".join(sys.argv), "python": platform.python_version(), "numpy": np.__version__,
        "pandas": pd.__version__, "host": platform.node(), "finished": time.strftime("%Y-%m-%d %H:%M:%S"),
        "data": snap, "train": TRAIN, "course_windows": COURSE, "continuous": CONT, "appendix": APPENDIX,
        "frozen": sel, "strategies": metas}, indent=2, default=str))
    print("frozen runs done", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--ff", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--stage", choices=["grid", "frozen", "all"], default="all")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    Path(a.work).mkdir(parents=True, exist_ok=True)
    if a.stage in ("grid", "all"):
        sel = stage_grid(a, out, a.work)
    else:
        sel = json.loads((out / "selection.json").read_text())
    if a.stage in ("frozen", "all"):
        stage_frozen(a, out, sel)


if __name__ == "__main__":
    main()
