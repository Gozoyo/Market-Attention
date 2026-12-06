# F3 delivered code (QuantConnect project `R9 F3 Final`)

This folder holds one file of code: [main.py](main.py). It is the same file, character for character, as the one in the QuantConnect project `Final Presentation/R9 F3 Final` (id 40528275).

## The strategy in one paragraph

Once a month the strategy picks 15 stocks from five sectors of the S&P 500 (technology, communication services, consumer defensive, healthcare, utilities). How much money a sector gets and how many names it holds both follow the sector's share of dollar volume (at least one name per sector). Inside a sector the most traded stocks are the candidates; they are ranked on dollar volume (0.50), gross profitability (0.25) and low accruals (0.25), and the selected names are weighted by dollar volume (no stock above 20%). Every day the stock exposure is cut so that the book's volatility over the last 21 days stays within 15% a year. Money that is not in stocks sits in a T-bill ETF (BIL). The details, the entry and exit rules and the fill and cost conventions are in the header of `main.py`.

F3 has no credit-spread switch. Compared with the earlier version F1 only the layer "which stocks, how much of each" changed; the volatility cap, the orders and the costs are those of F1.

## How to run it

Open the project on QuantConnect and click Backtest: it runs 2010-01-01 to 2019-12-31. To change the period, set the project parameters (Project → Parameters); the code stays as it is.

| Parameter | Meaning | Default |
|---|---|---|
| `start` | first day of the backtest, `YYYY-MM-DD` | `2010-01-01` |
| `end` | last day of the backtest, `YYYY-MM-DD` | `2019-12-31` |

Starting capital is 10 million dollars. The six course windows:

| Window | `start` | `end` |
|---|---|---|
| In-sample | 2015-01-01 | 2019-12-31 |
| Out-of-sample A | 2024-01-01 | 2024-07-01 |
| Out-of-sample B | 2022-04-01 | 2022-10-01 |
| Out-of-sample C | 2026-05-01 | 2026-11-01 |
| Covid stress | 2020-02-01 | 2020-08-01 |
| Liberation Day stress | 2025-01-01 | 2025-07-01 |

Two long periods: 2010-01-01 to 2019-12-31 and 2020-01-01 to 2026-12-03. The index member list only starts in mid-2009, so 2010 is the earliest start.

## Where every number of the strategy is

In the "parameters" block of `main.py`, in three groups: selection, volatility cap, trading. The functions, in order:

- `build_book`: once a month. Sector shares of dollar volume → slots per sector (`sector_slots`) → candidate pool per sector → ranking and selection inside the pool (`keep_with_buffer`) → weights by dollar volume inside the sector (`capped_weights`).
- `sector_labels`: reads each stock's Morningstar sector code.
- `load_snapshots`, `quality_factors`: gross profitability and low accruals, using only reports that were already published.
- `volatility_cap`: once a day, the stock exposure.
- `place_orders`: the orders.
- `trade_at_10am`: runs the steps above every day at 10:00.

## What the log shows at the end of a backtest

- `BOOK ...`: one line per monthly build: the close the signal was taken from, each sector's share of the money and number of names, the 15 stocks and their weights.
- `SUMMARY {...}`: period return, annualised return, annualised volatility, Sharpe ratio (in excess of BIL), maximum drawdown, longest time under water (months), daily volatility, average stock exposure, total fees, the date of the first build, and SPY's figures over the same trading days. Drawdowns use closing values on trading days only.

## Is it the same strategy as the research engine?

The research backtests ran in another project (`R9 Sector`), whose code carries many experimental options; F3 is called `S3n15` there. This file is the part F3 uses, written out on its own. How the two were checked against each other (the platform's statistics, every point of the equity curve, every order) is recorded in the Round 9 record in the Chinese repository (`round9/`, in Chinese).

Where this file comes from: it starts from the Round 8 delivered F2 code (`round8/code/main.py`). The fundamental snapshots, the volatility cap, the orders and the bookkeeping are kept as they were; the selection step is replaced by the sector version and the credit-spread switch is removed. The generator is `round9/code/r9_c/make_f3_main.py`, the local test `round9/code/r9_c/test_f3_main.py`.

## Five things to know

1. **Start-up.** If a backtest starts on a day for which no index member list is available (QuantConnect's list has a gap in early February 2020, which the Covid window hits), no book can be built on the month's first trading day. The code then tries again on every following trading day until it succeeds, always from the signal of the previous month's last close. Once a book exists this logic is never used again.
2. **Sector labels.** The Morningstar sector codes on the platform are today's classification applied to all of history, not the classification of the time.
3. **A sector's dollar volume.** For the sector shares, every eligible stock of the sector counts, including both share classes of one company (GOOG and GOOGL, for example); for the selection only the more traded class of a company is kept.
4. **Stock exposure slightly above 100% on some days.** At 10:00 the number of shares is worked out from the latest price the algorithm can see (with daily data, the previous close) and the portfolio value at that moment; the orders fill at that day's close. On a day when the volatility scale is 100% the stock target is 100% of the portfolio (nothing in BIL). If the stocks rise that day, the shares bought at the close are worth more than the portfolio by that day's rise, cash goes slightly negative, and it stays so until the next order day. In the 2010–2019 continuous backtest 822 of 2,516 trading days are above 100%, 14 are above 101%, and the highest is 101.7% (2010-01-22); on every one of those days the scale in force is 100%. Deciding at 10:00 and filling at the close has been the convention since F1; F3 did not change it.
5. **Orders with the same share count at the same instant have no fixed sequence.** Orders are sent in ascending order of share count (sells before buys). When two orders have exactly the same number of shares, which one goes first is decided by the iteration order of a Python set and can differ between two runs of the same code. They are market-on-close orders submitted at the same moment and filled at the same closing price, so fills, fees and portfolio value are unaffected. In the order-by-order comparison with the research engine, 18 of the 8,856 orders across the 8 regression runs swapped places in this way; everything else is identical.
