"""Trace one position of one strategy: why it was bought, why it was kept, why it was sold.

Usage: python -B trade_story.py DATA_DIR FF3_CSV STRATEGY TICKER [FROM_DATE]
Prints every rebalance from the first buy (on or after FROM_DATE) to the exit: the stock's
rank, score, price relative to its 200-day average, weight, and the action the rule took.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Market, run  # noqa: E402
from registry import build_registry, build_innovation  # noqa: E402
from strategies import RankStrategy, top_n  # noqa: E402


def story(data, ff, name, ticker, start=None, cost=10):
    m = Market(data)
    reg = {**build_registry(ff), **build_innovation(ff)}
    s = reg[name]
    j = m.idx(ticker)
    log = []
    if isinstance(s, RankStrategy):
        orig = s.on_close

        def traced(ctx):
            out = orig(ctx)
            t = ctx.t
            if out is not None and s.sched[t]:
                sc = s.score(t)
                mask = s.pn.eligible(t, s.min_hist) & s.extra_mask(t)
                _, order = top_n(sc, mask, s.n)
                valid = int((mask & np.isfinite(sc) & (sc > -np.inf)).sum())
                pos = np.flatnonzero(order[:valid] == j)
                ma200 = np.nanmean(s.pn.P[t - 199:t + 1, j])
                w = out[0] if isinstance(out, tuple) else out
                log.append({"signal_date": m.dates[t].date(), "rank": int(pos[0]) + 1 if len(pos) else None,
                            "of": valid, "score": sc[j], "px_vs_ma200": s.pn.P[t, j] / ma200 - 1,
                            "weight_before": ctx.weights[j],
                            "action": "keep (no resize)" if np.isnan(w[j]) else ("target %.2f%%" % (100 * w[j]) if w[j] > 0 else "sell" if ctx.weights[j] > 0 else "-")})
            return out
        s.on_close = traced
    res = run(s, m, "1997-01-02", cost_bps=cost)
    f = res.fills[res.fills.ticker == ticker]
    if start:
        f = f[f.date >= pd.Timestamp(start)]
    opens = f[f.kind == "open"]
    if opens.empty:
        print("no position opened")
        return
    a = opens.date.iloc[0]
    closes = f[(f.kind == "close") & (f.date > a)]
    b = closes.date.iloc[0] if len(closes) else m.dates[-1]
    px = m.close_ffill[:, j]
    ia, ib = m.dates.get_loc(a), m.dates.get_loc(b)
    print(f"{name} {ticker}: bought {a.date()} at adj {px[ia]:.2f}, sold {b.date()} at adj {px[ib]:.2f}, "
          f"held {ib - ia} trading days, return {px[ib] / px[ia] - 1:+.1%}; SPY {m.close_ffill[ib, m.idx('SPY')] / m.close_ffill[ia, m.idx('SPY')] - 1:+.1%}")
    lg = pd.DataFrame(log)
    if not lg.empty:
        lg = lg[(pd.to_datetime(lg.signal_date) >= a - pd.Timedelta(days=40)) & (pd.to_datetime(lg.signal_date) <= b)]
        print(lg.to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    print(f[(f.date >= a) & (f.date <= b)].to_string(index=False))


if __name__ == "__main__":
    story(*sys.argv[1:4], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else None)
