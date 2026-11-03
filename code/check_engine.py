"""Independent checks of the simulator. Run: python -B check_engine.py DATA_DIR FF3_CSV

1. Buy-and-hold SPY at zero cost reproduces SPY's adjusted close-to-close returns.
2. Monthly JT momentum at zero cost equals a separately written buy-and-hold-within-month
   calculation (equal weight at each fill close, drift until the next fill, delisted names
   frozen at their last price).
3. Costs: NAV(0bp) / NAV(10bp) matches the traded notional x 10bp to first order.
4. No look-ahead: targets computed on a panel truncated at the signal day equal those
   computed on the full panel.
"""
import copy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Market, run, Context  # noqa: E402
from strategies import BuyHold, Momentum, Panel  # noqa: E402
from registry import build_registry  # noqa: E402


def main(data, ff):
    m = Market(data)
    j = m.idx("SPY")
    res = run(BuyHold("SPY"), m, "1997-01-02", cost_bps=0)
    spy = pd.Series(m.close[:, j], index=m.dates).pct_change().loc[res.daily.index]
    err = (res.daily.ret.iloc[2:] - spy.iloc[2:]).abs().max()
    print(f"[1] SPY buy-and-hold max daily error {err:.2e}")
    assert err < 1e-10

    strat = Momentum("chk", n=50)
    r0 = run(strat, m, "1997-01-02", cost_bps=0)
    fills = r0.fills[r0.fills.kind == "open"].groupby("date").ticker.apply(set)
    # Membership of each holding period from the engine's own fills is NOT used: recompute picks.
    pn = Panel.of(m)
    sig = [t for t in range(260, m.T - 1) if m.month_end[t] and m.dates[t] >= pd.Timestamp("1997-01-02")]
    P = m.close_ffill
    nav = 1.0
    navs = {}
    for a, b in zip(sig[:-1], sig[1:]):
        mask = pn.eligible(a)
        s = np.where(mask & np.isfinite(pn.mom(a, 252, 21)), pn.mom(a, 252, 21), -np.inf)
        pick = np.argsort(-s, kind="stable")[:50]
        fa, fb = a + 1, b + 1
        if fb >= m.T:
            break
        # Positions that are dead before fb are frozen at their last price.
        end_px = np.where(m.last_valid[pick] < fb, P[np.minimum(m.last_valid[pick], fb), pick], P[fb, pick])
        nav *= np.mean(end_px / P[fa, pick])
        navs[m.dates[fb]] = nav
    alt = pd.Series(navs)
    eng = r0.daily.nav.loc[alt.index] / r0.daily.nav.loc[m.dates[sig[0] + 1]]
    gap = (eng / alt - 1).abs().max()
    print(f"[2] JT momentum vs independent month-by-month calc: max NAV gap {gap:.2e} over {len(alt)} months")
    assert gap < 1e-6

    r10 = run(Momentum("chk", n=50), m, "1997-01-02", cost_bps=10)
    traded = (r10.daily.buy + r10.daily.sell).sum() / r10.daily.nav.mean()
    implied = np.log(r0.daily.nav.iloc[-1] / r10.daily.nav.iloc[-1])
    print(f"[3] log NAV drag {implied:.4f} vs traded/avgNAV x 10bp {traded * 1e-3:.4f}")
    assert abs(implied - traded * 1e-3) / implied < 0.15

    reg = build_registry(ff)
    rng = np.random.default_rng(0)
    for name, s in reg.items():
        full = copy.deepcopy(s)
        full.prepare(m)
        # Month ends that are also week ends exercise monthly, quarterly and weekly schedules.
        days = [t for t in range(1200, m.T - 1) if m.month_end[t] and m.week_end[t]]
        for t in rng.choice(days, 3, replace=False):
            cut = copy.copy(m)
            for attr in ["close", "close_ffill", "tradable", "member", "dollar_volume"]:
                arr = getattr(m, attr).copy()
                arr[t + 1:] = np.nan if arr.dtype.kind == "f" else False
                setattr(cut, attr, arr)
            Panel._cache.pop(id(cut), None)
            part = copy.deepcopy(s)
            part.prepare(cut)
            w0 = np.zeros(m.N)
            ctx = Context(t, w0, 1.0, np.full(m.N, -1), np.full(m.N, np.nan), np.full(m.N, np.nan), {})
            a = copy.deepcopy(full).on_close(copy.deepcopy(ctx))   # fresh state each call
            b = part.on_close(copy.deepcopy(ctx))
            a = None if a is None else (a[0] if isinstance(a, tuple) else a)
            b = None if b is None else (b[0] if isinstance(b, tuple) else b)
            same = (a is None and b is None) or (a is not None and b is not None and np.allclose(np.nan_to_num(a, nan=-1), np.nan_to_num(b, nan=-1)))
            assert same, f"look-ahead in {name} at {m.dates[t].date()}"
        print(f"[4] {name}: targets identical on truncated panel at 3 random month/week ends")
    print("all checks passed")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
