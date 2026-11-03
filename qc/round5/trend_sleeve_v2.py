# region imports
from AlgorithmImports import *
# endregion
import json
import numpy as np

# Round 5 ETF trend sleeve, version 2 (docs/16_round5_execution_protocol.md, section 3). The stage-0 rules unchanged, plus:
#   - an ETF that is not listed yet gets no position (N stays 11, so the others are not scaled up);
#   - before BIL exists (2007-05) the excess return uses a zero cash rate and idle cash earns nothing;
#   - short positions pay a borrow fee of "borrow" per year on their market value (default 0.5%).
# Used for 2000-2019, the period the stress test needs.
#
# Monthly (first trading day, using closes through the previous month end), for each ETF:
#   signal "mop": sign of its 12-month return in excess of BIL (Moskowitz, Ooi & Pedersen 2012)
#   signal "hop": mean of the signs of its 1-, 3- and 12-month excess returns (Hurst, Ooi & Pedersen 2017)
#   size: weight = signal x (40% / its 60-day realized vol) / number of ETFs (MOP's 40% per asset)
#   side "ls" keeps short positions; "lo" sets negative weights to zero (long only).
#   Gross exposure is capped at "gross"; the rest is in BIL.
# Orders are market-on-close: signal at the close of day t, fill at the close of day t+1; fees 10 bp.
# At the end the algorithm logs "R41_STATS {...}" and sets the same numbers as runtime statistics.

ETFS = ["SPY", "EFA", "EEM", "IWM", "TLT", "IEF", "LQD", "HYG", "GLD", "VNQ", "DBC"]


class BpsFeeModel(FeeModel):
    def __init__(self, bps):
        super().__init__()
        self.rate = bps / 1e4

    def get_order_fee(self, parameters):
        value = abs(parameters.order.quantity) * parameters.security.price
        return OrderFee(CashAmount(self.rate * value, "USD"))


def stats_of(r, rf):
    n = len(r)
    w = np.cumprod(1 + r)
    dd = 1 - w / np.maximum.accumulate(np.maximum(w, 1.0))
    longest, cur = 0, 0
    for x in dd:
        cur = cur + 1 if x > 1e-12 else 0
        longest = max(longest, cur)
    ex = r - rf
    sd = r.std(ddof=1)
    return {"total_return": w[-1] - 1, "cagr": w[-1] ** (252 / n) - 1,
            "sharpe": ex.mean() / ex.std(ddof=1) * np.sqrt(252) if ex.std() > 0 else 0.0,
            "ann_vol": sd * np.sqrt(252), "max_dd": dd.max(), "underwater_months": longest / 21,
            "daily_vol": sd, "var95": -np.percentile(r, 5), "worst_day": r.min(), "days": n}


class TrendSleeveV2(QCAlgorithm):

    def initialize(self):
        gp = self.get_parameter
        self.signal, self.side, self.gross = gp("signal", "mop"), gp("side", "ls"), float(gp("gross", 2.0))
        self.borrow = float(gp("borrow", 0.005))
        start, end = gp("start", "2000-01-01"), gp("end", "2019-12-31")
        self.run_name = gp("label", f"{self.signal}_{self.side}")
        self.set_start_date(*[int(x) for x in start.split("-")])
        self.set_end_date(*[int(x) for x in end.split("-")])
        self.set_cash(10_000_000)
        self.syms = [self.add_equity(t, Resolution.DAILY).symbol for t in ETFS]
        for s in self.syms:
            self.securities[s].set_fee_model(BpsFeeModel(10))
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        self.securities[self.bil].set_fee_model(BpsFeeModel(10))
        self.spy = self.syms[0]
        self.set_benchmark(self.spy)
        self.last_month = None
        self.rec = {"nav": [], "spy": [], "bil": []}
        self.schedule.on(self.date_rules.every_day(self.spy), self.time_rules.after_market_open(self.spy, 30), self.daily)

    def daily(self):
        self.record()
        short = sum(-kv.value.holdings_value for kv in self.portfolio if kv.value.quantity < 0)
        if short > 0:
            self.portfolio.set_cash(self.portfolio.cash - short * self.borrow / 252)
        m = self.time.month
        if m == self.last_month:
            return
        self.last_month = m
        hist = self.history(self.syms + [self.bil], 253, Resolution.DAILY)["close"].unstack(0)
        if len(hist) < 253:
            return
        px = hist.reindex(columns=self.syms)
        bil = hist[self.bil] if self.bil in hist.columns else None
        rets = px.pct_change().iloc[1:]
        vol = rets.iloc[-60:].std() * np.sqrt(252)

        def exc(days):
            cash = 0.0 if bil is None or not np.isfinite(bil.iloc[-1 - days]) else bil.iloc[-1] / bil.iloc[-1 - days] - 1
            return (px.iloc[-1] / px.iloc[-1 - days] - 1) - cash
        if self.signal == "hop":
            sig = (np.sign(exc(21)) + np.sign(exc(63)) + np.sign(exc(252))) / 3
        else:
            sig = np.sign(exc(252))
        w = sig * (0.40 / vol) / len(self.syms)
        if self.side == "lo":
            w = w.clip(lower=0)
        g = w.abs().sum()
        if g > self.gross:
            w = w * self.gross / g
        weights = {s: float(w[s]) for s in self.syms if np.isfinite(w[s])}
        net_long = sum(v for v in weights.values() if v > 0)
        weights[self.bil] = max(0.0, 0.99 - net_long)
        tpv = self.portfolio.total_portfolio_value
        orders = []
        for s in set(weights) | {kv.key for kv in self.portfolio if kv.value.invested}:
            price = self.securities[s].price
            if price <= 0:
                continue
            delta = int(weights.get(s, 0.0) * tpv / price) - self.portfolio[s].quantity
            if delta != 0 and abs(delta) * price > 1e-4 * tpv:
                orders.append((delta, s))
        for delta, s in sorted(orders, key=lambda o: o[0]):      # sells first
            self.market_on_close_order(s, delta)
        self.plot("Sleeve", "Gross", float(w.abs().sum()))
        self.plot("Sleeve", "Net", float(w.sum()))

    def record(self):
        self.rec["nav"].append(float(self.portfolio.total_portfolio_value))
        self.rec["spy"].append(float(self.securities[self.spy].price))
        self.rec["bil"].append(float(self.securities[self.bil].price))

    def on_end_of_algorithm(self):
        self.record()
        nav, spy, bil = (np.array(self.rec[k]) for k in ("nav", "spy", "bil"))
        ok = (bil[:-1] > 0) & (spy[:-1] > 0)
        r = (nav[1:] / nav[:-1] - 1)[ok]
        rf = (bil[1:] / np.where(bil[:-1] > 0, bil[:-1], 1) - 1)[ok]
        rs = (spy[1:] / np.where(spy[:-1] > 0, spy[:-1], 1) - 1)[ok]
        out = {"run": self.run_name, **stats_of(r, rf),
               "spy": {k: v for k, v in stats_of(rs, rf).items() if k in ("total_return", "cagr", "sharpe", "max_dd")}}
        out = {k: (round(float(v), 6) if isinstance(v, (float, np.floating)) else v) for k, v in out.items()}
        out["spy"] = {k: round(float(v), 6) for k, v in out["spy"].items()}
        self.log("R41_STATS " + json.dumps(out))
        for k in ("total_return", "cagr", "sharpe", "ann_vol", "max_dd", "underwater_months", "daily_vol", "var95", "worst_day"):
            self.set_runtime_statistic(f"R41 {k}", f"{out[k]:.4f}")
        for k, v in out["spy"].items():
            self.set_runtime_statistic(f"SPY {k}", f"{v:.4f}")
