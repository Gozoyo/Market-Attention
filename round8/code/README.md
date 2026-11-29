# The delivered code for F2 (QuantConnect project `R8 F2 Final`)

This folder holds one file: [main.py](main.py). It is the file in the QuantConnect project `Final Presentation/R8 F2 Final` (id 40169823), character for character.

## The strategy in one paragraph

Each month, from the 50 most actively traded S&P 500 stocks, pick 15 by a rank that averages dollar volume (0.50), gross profitability (0.25) and low accruals (0.25), and weight them by dollar volume with no stock above 20%. Every day, scale the stock position so that its volatility over the last 21 days stays within 15% a year. At each month-end look at the credit spread (Moody's Baa corporate yield minus the 10-year Treasury yield); when it is above its own average over the past year, the stock position is halved for the following month. Money that is not in stocks is held in a short-term Treasury ETF (BIL). The details of the three layers, the entry and exit rules and the conventions for fills and fees are in the comment at the top of `main.py`.

- **F2** (default) = selection + volatility cap + credit-spread switch.
- **F1** = without the third layer (set the parameter `switch` to `off`).

## How to run it

Open the project on QuantConnect and click Backtest: this runs F2 on the in-sample period (2015-01-01 to 2019-12-31). To change the period or the version, change the project parameters (Project → Parameters); the code is not edited:

| Parameter | Meaning | Default |
|---|---|---|
| `start` | First day of the backtest, `YYYY-MM-DD` | `2015-01-01` |
| `end` | Last day of the backtest, `YYYY-MM-DD` | `2019-12-31` |
| `switch` | `on` = F2; `off` = F1 | `on` |
| `universe` | `sp500` = S&P 500 constituents (the holdings list of SPY, available from mid-2009); `top500` = the 500 U.S. stocks with the highest dollar volume, a price above $5 and fundamental data, used in place of the index before 2009 | `sp500` |

Starting capital is $10 million. The six course windows:

| Window | `start` | `end` |
|---|---|---|
| In-sample | 2015-01-01 | 2019-12-31 |
| OOS A | 2024-01-01 | 2024-07-01 |
| OOS B | 2022-04-01 | 2022-10-01 |
| OOS C | 2026-05-01 | 2026-11-01 |
| Covid stress | 2020-02-01 | 2020-08-01 |
| Liberation Day stress | 2025-01-01 | 2025-07-01 |

The four long periods: 2000-01-01 to 2009-12-31 (`universe` = `top500`), 2009-08-01 to 2014-12-31, 2015-01-01 to 2019-12-31, and 2020-01-01 to 2026-10-31.

## Where the numbers of the strategy are

All of them are in the "parameters" block of `main.py`: about twenty constants in four groups (selection, volatility cap, credit-spread switch, trading). The functions follow the same order: `select_stocks`, `set_weights`, `volatility_cap`, `update_switch`, `place_orders`. `trade_at_10am`, which runs every day at 10:00, calls them in turn.

## What the log contains at the end of a backtest

- `BOOK ...`: one line on each monthly rebalance, with the date of the close the signal comes from, the state of the switch, and the 15 stocks with their weights.
- `SWITCH ...`: one line each time the switch changes.
- `SUMMARY {...}`: period return, annualised return, annualised volatility, Sharpe ratio (in excess of BIL), maximum drawdown, longest time under water (months), daily volatility, average stock exposure, total fees, the date of the first position, the number of months the switch was on, and the same statistics for SPY over the same trading days. Drawdown is computed from closing equity on trading days only.

## Is it the same strategy as the research engine?

Yes. The research backtests were run in another project whose code carried many experimental options. This file contains only what F2 uses. The two were compared on the six course windows and the four long periods, once for F1 and once for F2: the platform's 27 summary statistics, every point of the equity curve and every order are identical.

## One rule for the start of a backtest

If a backtest happens to start on a day for which the constituent list is not available (the QuantConnect list has a gap at the start of February 2020, which the Covid window runs into), the book cannot be built on the first trading day of that month. The code tries again on each following trading day until the book is built, still using the signal from the last close of the previous month. Once there is a position this logic plays no further part, so no other period is affected.
