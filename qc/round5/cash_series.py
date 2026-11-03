# region imports
from AlgorithmImports import *
# endregion

# Round 5 helper: buys BIL (1-3 month T-bills) on the first day and holds it, so the equity curve of this
# backtest is the cash return the other sleeves earn on idle money (docs/16_round5_execution_protocol.md, section 4).
# Before BIL lists (2007-05) the account stays in cash and earns nothing, as in the other backtests.


class CashSeries(QCAlgorithm):

    def initialize(self):
        start, end = self.get_parameter("start", "2000-01-01"), self.get_parameter("end", "2019-12-31")
        self.set_start_date(*[int(x) for x in start.split("-")])
        self.set_end_date(*[int(x) for x in end.split("-")])
        self.set_cash(10_000_000)
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.set_benchmark(self.spy)
        self.schedule.on(self.date_rules.every_day(self.spy), self.time_rules.after_market_open(self.spy, 30), self.daily)

    def daily(self):
        if not self.portfolio[self.bil].invested and self.securities[self.bil].price > 0:
            self.set_holdings(self.bil, 0.999)
