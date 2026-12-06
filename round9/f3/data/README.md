# F3 data for the team (daily values and monthly target holdings)

F3 = five sectors (technology, communication services, consumer defensive, healthcare, utilities), 15 names, sector money and stock weights by dollar volume, 15% volatility cap, no switch. Code: `../code/main.py`.

Everything here comes from QuantConnect backtests of F3. The files hold the strategy's own values and holdings only; there are no market prices in them.

## Files

| File | What it is |
|---|---|
| `f3_daily_2010_2019.csv` | one continuous backtest, 2010-01-01 to 2019-12-31, one row per trading day |
| `f3_daily_2020_20261203.csv` | one continuous backtest, 2020-01-01 to 2026-12-03, one row per trading day |
| `f3_monthly_holdings_2010_2019.csv` | target holdings of every monthly rebalance in the first backtest |
| `f3_monthly_holdings_2020_20261203.csv` | the same for the second backtest |
| `f3_course_windows_daily.csv` | the six course windows, each run on its own from cash (the course's way of running a window) |
| `f3_course_windows_monthly_holdings.csv` | target holdings of those six runs |

The two long backtests are separate runs: each starts with 10,000,000 dollars in cash on its own first day. The second one does not continue from the first.

## Columns

Daily files

- `date`: trading day (New York).
- `nav`: portfolio value at that day's close, in dollars, after costs (10 basis points per side on every trade, T-bill ETF included).
- `daily_return`: `nav` today / `nav` on the previous trading day − 1. For the first day the previous value is the starting 10,000,000.
- `stock_exposure`: value of the stock positions / `nav` at that day's close. While the exposure set by the volatility cap is below 99%, the rest is in the T-bill ETF (BIL) plus a 1% cash reserve. When the cap allows more than 99%, there is no BIL and the reserve shrinks; at 100% the stock target is the whole portfolio. Shares are sized at 10:00 from the previous close and filled at that day's close, so on such days the figure can read slightly above 1 (highest 1.017) and cash is slightly negative until the next trade.

Monthly holdings files

- `rebalance_day`: the first trading day of the month. The decision is taken at 10:00 from data up to the previous close; the orders fill at this day's close.
- `ticker`: the stock, under the name the backtest recorded. Two things to know. (1) A stock keeps the name it had when it first entered that backtest: in the 2020-onward continuous file Meta Platforms is `FB` all the way through (it became META in June 2022), while the course-window files that start after that date call it `META`. (2) `GOOG` stands for Alphabet, whichever share class the strategy held: in the in-sample window the orders show class A (today's GOOGL) until October 2019 and class C afterwards, and the file says `GOOG` in every month.
- `sector`: its Morningstar sector.
- `target_weight`: its share of the **stock book**. The weights of one rebalance day add up to 1 (a little less in the rare months when the 20% single-stock cap leaves something unplaced). To get the share of the whole portfolio, multiply by that day's stock exposure.

The course-window files have one more column in front, `window`: In-sample (2015-01-01 to 2020-01-01), OOS A (2024-01-01 to 2024-07-01), OOS B (2022-04-01 to 2022-10-01), OOS C (2026-05-01 to 2026-11-01), Covid stress (2020-02-01 to 2020-08-01), Liberation Day stress (2025-01-01 to 2025-07-01).

## Two ways to look at a course window

- **Run on its own** (`f3_course_windows_*.csv`): the window starts in cash and builds its book on the first trading day.
- **Cut out of a continuous backtest**: take the same dates from `f3_daily_2010_2019.csv` (in-sample window) or `f3_daily_2020_20261203.csv` (the other five). The strategy then enters the window already holding last month's book.

The two give different numbers. The paper sets them side by side, with the reasons (Section 3.1); the full record, in Chinese, is in the Chinese repository under `round9/`.
