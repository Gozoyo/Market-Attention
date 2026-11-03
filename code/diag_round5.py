"""Round 5 diagnostics on version 4.1 (no per-stock switch), data through 2019 only.

1. Regimes: does the volatility cap sell too early in violent rallies, help in violent drops, and miss slow
   declines? Each 21-day block is classified by SPY's return and realized volatility; for each class we report
   the average stock exposure and the strategy's return next to SPY's and to the same list without the cap.
2. Single-stock shocks: how often a held name falls hard in one day or one month, how much that cost the
   portfolio, and whether the cap had already cut exposure before it happened.

Usage: python -B diag_round5.py DATA_DIR FF3_CSV OUT_DIR"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Market, run  # noqa: E402
from rotation4 import Rotation4  # noqa: E402
from universe import tbill_daily  # noqa: E402

PERIODS = {"train_2015_2019": ("2015-01-02", "2019-12-31"), "stress_2000_2014": ("2000-01-03", "2014-12-31")}
V41 = dict(n=15, weight="dv", buffer=15, switch=("none",), recheck="M", dest="cash")


class Recorded(Rotation4):
    """Rotation4 that keeps the end-of-day weights of every holding."""
    def prepare(self, mkt):
        super().prepare(mkt)
        self.wlog = {}

    def on_close(self, ctx):
        h = np.flatnonzero(ctx.weights > 1e-6)
        self.wlog[ctx.t] = (h, ctx.weights[h].copy())
        return super().on_close(ctx)


def block_table(d, spy, nocap):
    """21-day blocks classified by SPY return (up/down) and SPY volatility (above/below the period median)."""
    df = pd.DataFrame({"s": d.ret, "spy": spy, "nocap": nocap, "expo": d.exposure}).dropna()
    df["blk"] = np.arange(len(df)) // 21
    g = df.groupby("blk")
    b = pd.DataFrame({"s": g.s.apply(lambda x: (1 + x).prod() - 1), "spy": g.spy.apply(lambda x: (1 + x).prod() - 1),
                      "nocap": g.nocap.apply(lambda x: (1 + x).prod() - 1), "vol": g.spy.std() * np.sqrt(252),
                      "expo": g.expo.mean()})
    hi = b.vol > b.vol.median()
    b["regime"] = np.select([(b.spy > 0) & hi, (b.spy > 0) & ~hi, (b.spy <= 0) & hi, (b.spy <= 0) & ~hi],
                            ["violent rally", "slow rally", "violent drop", "slow decline"], default="?")
    out = b.groupby("regime").agg(blocks=("s", "size"), spy=("spy", "mean"), strat=("s", "mean"), nocap=("nocap", "mean"),
                                  expo=("expo", "mean"))
    out["capture_vs_spy"] = out.strat / out.spy
    out["cap_effect"] = out.strat - out.nocap
    return out, b


def main():
    data, ff, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    m = Market(data)
    rf = tbill_daily(m, ff)
    j_spy = m.idx("SPY")
    rows_reg, rows_shock, rows_summary = [], [], []
    for pname, (s0, s1) in PERIODS.items():
        s = Recorded("v41", rf, vt=0.15, **V41)
        res = run(s, m, s0, end=s1, cost_bps=10.0, cash_rate=rf)
        nc = run(Rotation4("v41_nocap", rf, vt=None, **V41), m, s0, end=s1, cost_bps=10.0, cash_rate=rf)
        d = res.daily.iloc[1:]
        i0, i1 = m.date_index(s0), m.date_index(s1)
        P = m.close_ffill
        spy = pd.Series(P[i0 + 1:i1 + 1, j_spy] / P[i0:i1, j_spy] - 1, index=m.dates[i0 + 1:i1 + 1])
        reg, _ = block_table(d, spy.reindex(d.index), nc.daily.ret.iloc[1:].reindex(d.index))
        reg.insert(0, "period", pname)
        rows_reg.append(reg.reset_index())
        # single-stock shocks: weight at the close of t-1 times the stock's return on t
        R = m.close_ffill[1:] / m.close_ffill[:-1] - 1             # R[t-1] is the return on day t
        contrib = []
        for t, (h, w) in s.wlog.items():
            if t + 1 > i1:
                continue
            r = R[t, h]
            for j, wj, rj in zip(h, w, r):
                if np.isfinite(rj):
                    contrib.append((m.dates[t + 1], m.tickers[j], wj, rj, wj * rj))
        c = pd.DataFrame(contrib, columns=["date", "ticker", "weight", "ret", "contrib"])
        for thr in (0.08, 0.10, 0.15, 0.20):
            x = c[c.ret <= -thr]
            rows_shock.append({"period": pname, "daily_drop_at_least": thr, "events": len(x),
                               "per_year": len(x) / (len(d) / 252), "avg_weight": x.weight.mean(),
                               "avg_portfolio_hit": x.contrib.mean(), "worst_portfolio_hit": x.contrib.min()})
        worst = c.nsmallest(15, "contrib")
        worst.insert(0, "period", pname)
        worst.to_csv(out / f"worst_single_name_days_{pname}.csv", index=False, float_format="%.4f")
        # monthly single-name losses
        c["month"] = pd.to_datetime(c.date).dt.to_period("M")
        mon = c.groupby(["month", "ticker"]).agg(contrib=("contrib", "sum"), ret=("ret", lambda x: (1 + x).prod() - 1))
        port_m = d.ret.groupby(pd.to_datetime(d.index).to_period("M")).apply(lambda x: (1 + x).prod() - 1)
        worst_m = mon.nsmallest(10, "contrib").reset_index()
        worst_m["portfolio_month"] = worst_m.month.map(port_m)
        worst_m.insert(0, "period", pname)
        worst_m.to_csv(out / f"worst_single_name_months_{pname}.csv", index=False, float_format="%.4f")
        w = (1 + d.ret).cumprod()
        rows_summary.append({"period": pname, "cagr": w.iloc[-1] ** (252 / len(d)) - 1, "max_dd": (1 - w / w.cummax()).max(),
                             "worst_day": d.ret.min(), "worst_single_name_day": c.contrib.min(),
                             "share_of_worst_20_days_from_one_name": float(
                                 (c.groupby("date").contrib.min().reindex(d.ret.nsmallest(20).index).fillna(0)
                                  / d.ret.nsmallest(20).values).clip(0, 1).mean())})
    pd.concat(rows_reg).to_csv(out / "regime_capture.csv", index=False, float_format="%.4f")
    pd.DataFrame(rows_shock).to_csv(out / "single_name_shocks.csv", index=False, float_format="%.4f")
    pd.DataFrame(rows_summary).to_csv(out / "summary.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 220)
    print(pd.concat(rows_reg).round(4).to_string(index=False))
    print(pd.DataFrame(rows_shock).round(4).to_string(index=False))
    print(pd.DataFrame(rows_summary).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
