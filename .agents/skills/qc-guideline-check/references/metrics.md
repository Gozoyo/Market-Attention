# Metric definitions

The Sharpe ratio is QuantConnect's own "Sharpe Ratio" backtest statistic, the same number shown on the backtest results page. `scripts/qc_check.py` computes every other metric itself from the backtest's "Strategy Equity" chart, because QuantConnect doesn't report them in the form the guidelines need: drawdown duration and daily PnL volatility have no QuantConnect statistic, and its "Drawdown" statistic is rounded.

## Daily equity series

1. Read the "Equity" series of the "Strategy Equity" chart. Candle points `[time, open, high, low, close]` use the close; line points `[time, value]` use the value.
2. Keep the last value for each UTC calendar date. Days without trading (weekends, holidays) have no point, so returns are per trading day.
3. Daily return `r_t = E_t / E_(t-1) - 1`.

## Formulas

| Metric | Key in report.json | Definition |
| --- | --- | --- |
| Period return | `total_return` | `E_last / E_first - 1` |
| Max drawdown | `max_drawdown` | Largest `(peak - trough) / peak` over the period, where peak is the running maximum before the trough |
| Drawdown duration | `longest_drawdown_months`, `longest_drawdown_days` | Longest stretch from a peak to the first day equity is back at or above that peak, in calendar months (and days) |
| Sharpe ratio | `sharpe_ratio` | QuantConnect's "Sharpe Ratio" statistic (`sharpe_source: "QuantConnect"`) |
| Sharpe from equity curve | `computed_sharpe_ratio` | `(mean(r) - rf / 252) / stdev(r) * sqrt(252)`, sample standard deviation, `rf` = `risk_free_rate` in guidelines.json (default 0). Shown for reference, and scored only when QuantConnect's statistic is missing (`sharpe_source: "computed"`) |
| Daily PnL volatility | `daily_volatility` | `stdev(r)`: the standard deviation of daily PnL divided by the previous day's equity |
| Starting cash | `start_equity` | First daily equity value; passes within 1% of `starting_cash` |

## Rules and edge cases

- **Drawdown duration in months.** Months are calendar months: a drawdown that starts on Jan 31 and recovers on May 30 lasts less than 4 months, while one that recovers on May 31 lasts exactly 4 months and fails `< 4`. The fractional part is days into the current month divided by the length of that month.
- **Drawdowns still open at the end** of a period run until the last date and are marked "not recovered". This may understate how long the drawdown really lasted.
- **Flat equity curve** (no trades): QuantConnect reports a Sharpe ratio of 0, which fails `>= 0.6`. Volatility, drawdown, and duration are 0 and pass.
- **Short periods.** The out-of-sample and stress periods are about 125 trading days, so the Sharpe ratio has a wide confidence band. One bad month can swing it by more than 1.
- **The two Sharpe ratios differ.** QuantConnect subtracts a risk-free rate taken from US Treasury yields by default, so its Sharpe ratio is usually lower than the equity-curve figure (risk-free rate 0) when interest rates are high, as in 2022 to 2026. The scored value is QuantConnect's. If a strategy calls `set_risk_free_interest_rate_model`, QuantConnect's figure follows that model.
- **Missing statistic.** If a backtest result has no "Sharpe Ratio" (for example, results saved by an older version of the script), the equity-curve value is scored instead and the period gets a warning.
- **Coverage warnings.** If the equity curve starts more than 7 days after the period start, ends more than 7 days before the period end, or extends outside the period, the report adds a warning. The usual cause is a strategy that ignores `period_config`.
- **Stress periods.** Only the return rule is scored. Drawdown, Sharpe, and volatility are computed and shown with `(info)`. Change a rule's `applies_to` in guidelines.json to score them.

## Result values

- `PASS` and `FAIL`: the rule was evaluated.
- `ERROR`: the backtest for that period failed (compile error, runtime error, missing chart). The message is in the period's `error` field.
- `NOT CHECKED`: the requirement was skipped, for example live paper trading without `--check-live`.

A requirement's overall result is FAIL if any period fails, otherwise ERROR if any period errored, otherwise PASS. Exit code: 0 when everything passes, 1 when anything fails, 2 when anything could not be evaluated.
