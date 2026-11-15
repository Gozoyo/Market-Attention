from AlgorithmImports import *


class CashSeries(QCAlgorithm):
    """BIL buy-and-hold over one window: the cash rate used for Sharpe ratios."""

    def initialize(self):
        start, end = self.get_parameter("start", "2015-01-01"), self.get_parameter("end", "2019-12-31")
        self.set_start_date(*[int(x) for x in start.split("-")])
        self.set_end_date(*[int(x) for x in end.split("-")])
        self.set_cash(10_000_000)
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        self.done = False

    def on_data(self, data):
        if not self.done and self.securities[self.bil].price > 0:
            self.set_holdings(self.bil, 0.999)
            self.done = True
