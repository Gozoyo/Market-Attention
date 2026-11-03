"""Sell diagnostics for the buffer experiment (docs/05_innovation_experiment_protocol.md).

Usage: python -B diagnostics.py DATA_DIR FF3_CSV RESULTS_DIR [COST_BPS]

A  wasted sells: for every position closed on a scheduled rebalance, the stock's return over
   the next 63 trading days minus the average return of the names opened that day.
B  late exits: for buffered spells, the period from the first rebalance at which the stock
   ranked outside the buy line (top n) to the actual exit. Its return is compared with the
   baseline strategy's portfolio return over the same dates.
Writes RESULTS_DIR/tables/sell_diagnostics.csv.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Market  # noqa: E402
from registry import build_innovation  # noqa: E402
from strategies import top_n  # noqa: E402

H = 63


def ranks_by_signal(strat, m):
    """Rank (0 = best) of every eligible name at each scheduled signal day."""
    strat.prepare(m)
    out = {}
    for t in np.flatnonzero(strat.sched):
        if t < 300:
            continue
        sc = strat.score(t)
        mask = strat.pn.eligible(t, strat.min_hist) & strat.extra_mask(t)
        _, order = top_n(sc, mask, strat.n)
        valid = int((mask & np.isfinite(sc) & (sc > -np.inf)).sum())
        r = np.full(m.N, np.inf)
        r[order[:valid]] = np.arange(valid)
        out[t] = r
    return out


def main(data, ff, res_dir, cost=10):
    m = Market(data)
    res = Path(res_dir)
    reg = build_innovation(ff)
    rets = pd.read_csv(res / "daily_net_returns.csv.gz", index_col=0, parse_dates=True)
    P = m.close_ffill
    pos = {d: i for i, d in enumerate(m.dates)}
    rows = []
    for sig in ("MOM", "RES"):
        rk = ranks_by_signal(reg[f"{sig}_v1_base_top50"], m)
        sig_days = sorted(rk)
        base_nav = (1 + rets[f"{sig}_v1_base_top50@{cost:g}bp"].fillna(0)).cumprod()
        for v in ("v1_base_top50", "v2_buffer100", "v3_condbuffer100_ma200", "v4_ma200filter_top50"):
            name = f"{sig}_{v}"
            f = pd.read_csv(res / "fills" / f"{name}_{int(cost)}bps.csv.gz", parse_dates=["date"])
            f = f[f.date >= "1998-01-01"]
            # A: wasted sells on rebalance days
            diffs = []
            for d, g in f[f.reason == "rebalance"].groupby("date"):
                i = pos[d]
                if i + H >= m.T:
                    continue
                sold = [m.idx(x) for x in g[g.kind == "close"].ticker]
                bought = [m.idx(x) for x in g[g.kind == "open"].ticker]
                if not sold or not bought:
                    continue
                end = lambda js: np.where(m.last_valid[js] < i + H, P[np.clip(m.last_valid[js], 0, None), js], P[i + H, js]) / P[i, js] - 1
                rb = end(np.array(bought)).mean()
                diffs.extend(end(np.array(sold)) - rb)
            diffs = np.array(diffs)
            # B: late exits (spells that survived a signal day with rank >= n)
            late, late_rel = [], []
            opened = {}
            for r in f[f.kind.isin(["open", "close"])].itertuples():
                if r.kind == "open":
                    opened[r.ticker] = pos[r.date]
                    continue
                a = opened.pop(r.ticker, None)
                if a is None:
                    continue
                e = pos[r.date]
                j = m.idx(r.ticker)
                drop = next((t for t in sig_days if a <= t < e - 1 and rk[t][j] >= 50), None)
                if drop is None:
                    continue
                fd = drop + 1                       # fill day the baseline would have sold
                late.append(P[e, j] / P[fd, j] - 1)
                late_rel.append(late[-1] - (base_nav.loc[m.dates[e]] / base_nav.loc[m.dates[fd]] - 1))
            late, late_rel = np.array(late), np.array(late_rel)
            rows.append({
                "strategy": name, "exits_on_rebalance": len(diffs),
                "A_share_sold_then_beat_buys_63d": float((diffs > 0).mean()) if len(diffs) else np.nan,
                "A_mean_sold_minus_bought_63d": float(diffs.mean()) if len(diffs) else np.nan,
                "B_buffered_spells": len(late),
                "B_mean_return_after_first_drop": float(late.mean()) if len(late) else np.nan,
                "B_mean_vs_baseline_same_dates": float(late_rel.mean()) if len(late) else np.nan,
                "B_share_worse_than_baseline": float((late_rel < 0).mean()) if len(late) else np.nan,
            })
    out = pd.DataFrame(rows)
    (res / "tables").mkdir(exist_ok=True)
    out.to_csv(res / "tables" / "sell_diagnostics.csv", index=False, float_format="%.4f")
    print(out.round(4).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 10)
