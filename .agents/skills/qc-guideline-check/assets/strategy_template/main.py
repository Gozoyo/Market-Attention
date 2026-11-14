# region imports
from AlgorithmImports import *
# endregion
import period_config

# Model parameters. The guidelines require the same values for every test period.
UNIVERSE = ["SPY", "TLT", "GLD"]
TREND_DAYS = 200
VOL_LOOKBACK_DAYS = 60
TARGET_ANNUAL_VOL = 0.06
MAX_GROSS_EXPOSURE = 1.0
DRAWDOWN_BRAKE = 0.05


class GuidelineTemplateStrategy(QCAlgorithm):
    """Trend-filtered, volatility-targeted allocation across stocks, bonds, and gold.

    The dates and starting cash come from period_config.py, which qc-guideline-check
    rewrites before each backtest. Keep these three calls when adapting your own strategy.
    """

    def initialize(self):
        self.set_start_date(period_config.START)
        self.set_end_date(period_config.END)
        self.set_cash(period_config.CASH)

        self._symbols = [self.add_equity(ticker, Resolution.DAILY).symbol for ticker in UNIVERSE]
        self._trend = {symbol: self.sma(symbol, TREND_DAYS, Resolution.DAILY) for symbol in self._symbols}
        self._equity_peak = period_config.CASH

        self.set_warm_up(TREND_DAYS, Resolution.DAILY)
        anchor = self._symbols[0]
        self.schedule.on(self.date_rules.week_start(anchor),
                         self.time_rules.after_market_open(anchor, 30),
                         self._rebalance)

    def _rebalance(self):
        if self.is_warming_up:
            return

        equity = self.portfolio.total_portfolio_value
        self._equity_peak = max(self._equity_peak, equity)
        drawdown = 1 - equity / self._equity_peak

        history = self.history(self._symbols, VOL_LOOKBACK_DAYS + 1, Resolution.DAILY)
        if history.empty:
            return
        returns = history["close"].unstack(0).pct_change().dropna()

        in_trend = [s for s in self._symbols
                    if self._trend[s].is_ready and self.securities[s].price > self._trend[s].current.value
                    and s in returns.columns]
        if not in_trend:
            self.liquidate()
            return

        inverse_vol = {s: 1 / max(returns[s].std(), 1e-6) for s in in_trend}
        total = sum(inverse_vol.values())
        weights = {s: w / total for s, w in inverse_vol.items()}

        portfolio_returns = sum(returns[s] * w for s, w in weights.items())
        realized_vol = portfolio_returns.std() * (252 ** 0.5)
        scale = min(TARGET_ANNUAL_VOL / max(realized_vol, 1e-6), MAX_GROSS_EXPOSURE)
        if drawdown > DRAWDOWN_BRAKE:
            scale *= 0.5

        targets = [PortfolioTarget(s, weights.get(s, 0) * scale) for s in self._symbols]
        self.set_holdings(targets)
