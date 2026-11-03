"""Re-run every configuration round 3 tried on the training period (2026-11-01 research log) and
measure how much the choice of A/B/C was luck: CSCV PBO, deflated Sharpe on the effective number
of trials, and Hansen's SPA test against SPY. Training period only; settings as in round 3
(10 bp, cash at 0 because the dataset has no BIL).

The 16 grid sets and 27 diagnostic variants are rebuilt here; the throwaway classes MegaV2 and
TopDV are copied from the research log unchanged. The three no-cost rough calculations are not
included (they did not use the engine).

Usage: python -B round3_trials.py DATA_DIR OUT_DIR"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Market, Strategy, run  # noqa: E402
from megamomentum import MegaMomentum, SECTORS, TopDollarVolume, dollar_volume_63, rank_desc  # noqa: E402
from overfit import cscv_pbo, dsr, effective_n, sharpe_cols, spa  # noqa: E402
from strategies import BuyHold, Panel, sector_map  # noqa: E402

GRID = {"pool_n": [30, 50], "k": [10, 15], "look": [63, 126], "schedule": ["2W", "M"]}


class MegaV2(Strategy):
    """dev variant: pool = top pool_n by DV; buy top k by momentum (mom>0 optional); keep while in top hold_pool by DV and mom rank < hold_k; optional sector-alive buy filter; risk switch; monthly/biweekly; resize optional."""
    def __init__(s, name, pool_n=20, k=10, look=126, skip=21, sched="M", hold_pool=30, hold_k=15, risk=True, sector=False, resize=True, posmom=True):
        s.__dict__.update(dict(name=name, pool_n=pool_n, k=k, look=look, skip=skip, schedule=sched, hold_pool=hold_pool, hold_k=hold_k, risk=risk, sector=sector, resize=resize, posmom=posmom))

    def prepare(s, mkt):
        super().prepare(mkt); s.pn = Panel.of(mkt); dollar_volume_63(s.pn)
        we = np.flatnonzero(mkt.week_end); bw = np.zeros(mkt.T, bool); bw[we[::2]] = True
        s.sched = {"2W": bw, "M": mkt.month_end}[s.schedule]; s.started = False; s.sec_cols = [mkt.idx(x) for x in SECTORS]; s.me = np.flatnonzero(mkt.month_end); s.last = None

    def on_close(s, ctx):
        t = ctx.t
        if s.started and not s.sched[t]: return None
        s.started = True; pn = s.pn; P = pn.P; mk = s.mkt
        el = pn.eligible(t, 252); dvr = rank_desc(np.where(el, pn.dv63[t], -np.inf))
        mom = P[t - s.skip] / P[t - s.look] - 1
        pool = el & (dvr < s.pool_n)
        okb = pool & np.isfinite(mom) & ((mom > 0) if s.posmom else True)
        if s.sector:
            live, assign = sector_map(pn, t, s.sec_cols); me = s.me[s.me <= t][-10:]
            alive = P[t, live] > P[me][:, live].mean(0); okb &= alive[assign]
        hp = el & (dvr < s.hold_pool) & np.isfinite(mom)
        mp = np.where(hp, mom, -np.inf); n = int((mp > -np.inf).sum()); mr = np.full(mk.N, np.inf); mr[np.argsort(-mp, kind="stable")[:n]] = np.arange(n)
        held = ctx.weights > 0
        keep = held & mk.member[t] & (mr < s.hold_k)
        c = np.flatnonzero(okb & ~keep); new = c[np.argsort(-mom[c], kind="stable")][:max(s.k - int(keep.sum()), 0)]
        r = 1.0
        if s.risk:
            spy = P[:, pn.spy]; r = 1.0 if spy[t] >= np.nanmean(spy[t - 199:t + 1]) else 0.5
        reset = s.last is not None and r != s.last; s.last = r
        w = np.zeros(mk.N); kept = np.flatnonzero(keep)
        if s.resize or reset: w[kept] = r / s.k
        else: w[kept] = np.where(ctx.weights[kept] > 0.15, 0.15, np.nan)
        w[new] = r / s.k
        return w


class TopDV(Strategy):
    def __init__(s, name, n=10, hold=None, absmom=None, risk=False, sector=False, wt="eq", sched="M", trend=None):
        s.__dict__.update(dict(name=name, n=n, hold=hold or n, absmom=absmom, risk=risk, sector=sector, wt=wt, schedule=sched, trend=trend))

    def prepare(s, mkt):
        super().prepare(mkt); s.pn = Panel.of(mkt); dollar_volume_63(s.pn); s.started = False
        we = np.flatnonzero(mkt.week_end); bw = np.zeros(mkt.T, bool); bw[we[::2]] = True
        s.sched = {"2W": bw, "M": mkt.month_end}[s.schedule]; s.sec_cols = [mkt.idx(x) for x in SECTORS]; s.me = np.flatnonzero(mkt.month_end); s.last = None

    def on_close(s, ctx):
        t = ctx.t
        if s.started and not s.sched[t]: return None
        s.started = True; pn = s.pn; P = pn.P; mk = s.mkt
        el = pn.eligible(t, 252); dv = np.where(el, pn.dv63[t], -np.inf); dvr = rank_desc(dv)
        held = ctx.weights > 0
        keep = held & mk.member[t] & (dvr < s.hold)
        top = np.flatnonzero(dvr < s.n)
        final = set(np.flatnonzero(keep))
        for j in top[np.argsort(dvr[top])]:
            if len(final) >= s.n: break
            final.add(j)
        final = np.array(sorted(final), int)
        ok = np.ones(len(final), bool)
        if s.absmom: ok &= (P[t, final] / P[t - s.absmom, final] - 1) > 0
        if s.trend: ok &= P[t, final] > np.nanmean(P[t - s.trend + 1:t + 1, final], axis=0)
        if s.sector:
            live, assign = sector_map(pn, t, s.sec_cols); me = s.me[s.me <= t][-10:]
            alive = P[t, live] > P[me][:, live].mean(0); ok &= alive[assign[final]]
        r = 1.0
        if s.risk:
            spy = P[:, pn.spy]; r = 1.0 if spy[t] >= np.nanmean(spy[t - 199:t + 1]) else 0.5
        w = np.zeros(mk.N)
        if s.wt == "eq": ww = np.full(len(final), 1.0 / s.n)
        else:
            x = np.sqrt(np.maximum(pn.dv63[t, final], 0)); ww = x / x.sum() * len(final) / s.n
        w[final] = np.where(ok, ww * r, 0)
        return w


class NoSector(MegaMomentum):
    def prepare(self, mkt):
        super().prepare(mkt); self.top_sectors = 99


def trials():
    out = []
    for v in itertools.product(*GRID.values()):
        p = dict(zip(GRID, v))
        out.append(("grid", MegaMomentum(f"MEGA_pool{p['pool_n']}_k{p['k']}_L{p['look']}_{p['schedule']}", **p)))
    out += [("diag", TopDollarVolume("TopDV10", 10)), ("diag", TopDollarVolume("TopDV20", 20)),
            ("diag", NoSector("no_sector_rank", pool_n=50, k=10, look=126, schedule="2W"))]
    for kw in [dict(), dict(risk=False), dict(posmom=False), dict(sector=True), dict(resize=False), dict(sched="2W"),
               dict(look=252), dict(look=252, skip=21, risk=False), dict(pool_n=30), dict(pool_n=30, hold_pool=45),
               dict(k=8, hold_k=12), dict(pool_n=15, k=8, hold_k=12, hold_pool=25)]:
        out.append(("v2", MegaV2("v2_" + "_".join(f"{k}{v}" for k, v in kw.items()), **kw)))
    for nm, kw in [("T7 top10 hold15", dict(hold=15)), ("T5 top8", dict(n=8)), ("T5 top15", dict(n=15)),
                   ("T5 top15 hold22", dict(n=15, hold=22)), ("T2 top10 absmom252", dict(absmom=252)),
                   ("T2 top10 absmom126", dict(absmom=126)), ("trend200", dict(trend=200)),
                   ("trend200 hold15", dict(trend=200, hold=15)), ("T3 risk", dict(risk=True)),
                   ("T6 sector", dict(sector=True)), ("T4 sqrtdv wt", dict(wt="sqrt")), ("2W hold15", dict(sched="2W", hold=15))]:
        out.append(("topdv", TopDV(nm, **kw)))
    return out


def main(data, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    m = Market(data)
    rows, R = [], {}
    for batch, s in trials():
        r = run(s, m, "2015-01-02", end="2019-12-31", cost_bps=10, cash_yield="BIL")
        x = r.daily.ret.iloc[1:]
        R[s.name] = x
        rows.append({"batch": batch, "config": s.name, "sharpe": x.mean() / x.std() * np.sqrt(252),
                     "cagr": (1 + x).prod() ** (252 / len(x)) - 1})
    spy = run(BuyHold("SPY"), m, "2015-01-02", end="2019-12-31", cost_bps=10).daily.ret.iloc[1:]
    led = pd.DataFrame(rows)
    X = pd.DataFrame(R).to_numpy()
    names = list(R)
    pbo, logits, q, chosen = cscv_pbo(X, S=10)
    neff = effective_n(X - spy.to_numpy()[:, None])      # independent bets beyond the market itself
    srd = sharpe_cols(X)
    res = {"n_trials": len(names), "effective_n": neff, "pbo_pick_best": pbo,
           "oos_quantile_median": float(np.median(q)),
           "most_chosen": pd.Series([names[j] for j in chosen]).value_counts().head(5).to_dict()}
    for nm in ("TopDV10", "T2 top10 absmom126"):
        j = names.index(nm)
        for n in (len(names), max(2, round(neff))):
            res[f"dsr_{nm}_N{n}"] = dsr(X[:, j], srd, n)
    res["spa_vs_spy"] = spa(X - spy.to_numpy()[:, None], B=1000)
    res["spa_best_config"] = names[res["spa_vs_spy"]["best"]]
    led.to_csv(out / "round3_trials_rerun.csv", index=False, float_format="%.4f")
    pd.Series(logits).to_csv(out / "round3_cscv_logits.csv", index=False, header=["logit"])
    (out / "round3_overfit.json").write_text(json.dumps(res, indent=2, default=float))
    print(led.round(3).to_string())
    print(json.dumps(res, indent=2, default=float))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
