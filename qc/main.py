# region imports
from AlgorithmImports import *
import numpy as np
# endregion
"""S&P 500 momentum with an optional rank buffer -- QuantConnect port of the local engine.

Signal: at the first trading day of each month, using daily adjusted closes through the
previous close (the month-end close), rank current SPY constituents by return t-252..t-21.
Orders: market-on-close the same day, i.e. one close after the signal close, matching the
local simulator. Equal weight across the final list each rebalance (resize=1) or keep the
weights of retained names (resize=0).

Parameters (QC project parameters, all optional):
  start / end      YYYY-MM-DD
  n                names to buy (default 50)
  hold_n           keep a held name while its rank < hold_n (default = n, i.e. no buffer)
  trend_keep       days; a buffered name ranked below n must close above its own average of
                   this many days (0 = off)
  resize           1 = reset to equal weight each rebalance, 0 = leave retained names alone
  fee_bps          one-way cost in basis points of traded value (default 10)
"""


class FlatBpsFee(FeeModel):
    def __init__(self, bps):
        self.rate = bps / 1e4

    def get_order_fee(self, parameters):
        sec = parameters.security
        value = abs(parameters.order.absolute_quantity * sec.price)
        return OrderFee(CashAmount(value * self.rate, "USD"))


class MomentumBuffer(QCAlgorithm):

    def initialize(self):
        p = lambda k, d: self.get_parameter(k) or d
        s = [int(x) for x in p("start", "2015-01-01").split("-")]
        e = [int(x) for x in p("end", "2026-10-29").split("-")]
        self.set_start_date(*s)
        self.set_end_date(*e)
        self.set_cash(10_000_000)
        self.n = int(p("n", "50"))
        self.hold_n = int(p("hold_n", str(self.n)))
        self.trend_keep = int(p("trend_keep", "0"))
        self.resize = p("resize", "1") == "1"
        self.fee_bps = float(p("fee_bps", "10"))
        self.settings.minimum_order_margin_portfolio_percentage = 0
        self.settings.free_portfolio_value_percentage = 0.002
        self.universe_settings.resolution = Resolution.DAILY
        self.universe_settings.data_normalization_mode = DataNormalizationMode.ADJUSTED
        self.set_security_initializer(lambda sec: sec.set_fee_model(FlatBpsFee(self.fee_bps)))
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.set_benchmark(self.spy)
        self.members = set()
        self.add_universe(self.universe.etf(self.spy, self.universe_settings, self.on_constituents))
        self.schedule.on(self.date_rules.month_start(self.spy), self.time_rules.after_market_open(self.spy, 10),
                         self.rebalance)
        self.last_log = None

    def on_constituents(self, constituents):
        self.members = {c.symbol for c in constituents}
        return list(self.members)

    def rebalance(self):
        if not self.members:
            return
        syms = list(self.members)
        look = max(253, self.trend_keep + 1)
        hist = self.history(syms, look, Resolution.DAILY)
        if hist.empty:
            return
        close = hist["close"].unstack(0)
        close = close.dropna(axis=1, thresh=int(0.9 * 253))
        if len(close) < 253:
            return
        score = close.iloc[-22] / close.iloc[-253] - 1
        score = score.dropna().sort_values(ascending=False)
        rank = {sym: i for i, sym in enumerate(score.index)}
        chosen = list(score.index[: self.n])
        held = [kvp.key for kvp in self.portfolio if kvp.value.invested and kvp.key != self.spy]
        keep = []
        for sym in held:
            r = rank.get(sym)
            if r is None or r >= self.hold_n:
                continue
            if r >= self.n and self.trend_keep > 0:
                c = close[sym].dropna() if sym in close else None
                if c is None or len(c) < self.trend_keep or c.iloc[-1] <= c.iloc[-self.trend_keep:].mean():
                    continue
            keep.append(sym)
        new = [s for s in chosen if s not in keep][: max(self.n - len(keep), 0)]
        final = keep + new
        tv = self.portfolio.total_portfolio_value
        for sym in held:
            if sym not in final:
                self.market_on_close_order(sym, -self.portfolio[sym].quantity, tag="exit")
        if self.resize:
            targets = {s: 1.0 / len(final) for s in final}
        else:
            kept_w = sum(self.portfolio[s].holdings_value for s in keep) / tv
            room = max(1.0 - kept_w, 0.0)
            targets = {s: room / len(new) for s in new} if new else {}
        for sym, w in targets.items():
            sec = self.securities[sym]
            price = sec.price if sec.price > 0 else close[sym].dropna().iloc[-1]
            qty = int(w * tv * 0.998 / price) - self.portfolio[sym].quantity
            if qty != 0:
                self.market_on_close_order(sym, qty, tag="rebalance")
        self.log(f"{self.time.date()} kept {len(keep)} new {len(new)} universe {len(score)}")
