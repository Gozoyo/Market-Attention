# Entry, exit, re-entry and exposure steps: counts and real examples

**Changes in the list of names.**

<!-- table: counts -->
| Version | Period | Entries | Exits | Entries of a stock held before | Months with no change in the names |
|---|---|---|---|---|---|
| F3 | 2010–2019 | 68 | 68 | 32 | 66 of 119 |
| F3 | 2020–2026 | 42 | 42 | 19 | 46 of 83 |
| F1 | 2010–2019 | 24 | 24 | 5 | 96 of 119 |
| F1 | 2020–2026 | 28 | 28 | 9 | 57 of 83 |

**One stock in F3: Micron.**

<!-- table: micron -->
| Action | Rebalance day | Weight in the stock book |
|---|---|---|
| Entry | 2015-09-01 | 2.3% |
| Exit | 2016-01-04 | sold in full |
| Re-entry | 2018-03-01 | 4.4% |

**F3 stock exposure in 2020: days on which the exposure at the close moved by 8 points or more, and the monthly rebalance days.**

<!-- table: steps -->
| Day | Action | Stock exposure at the close, day before → that day |
|---|---|---|
| 2020-02-24 | Reduce | 98.7% → 87.0% |
| 2020-02-25 | Reduce | 87.0% → 68.4% |
| 2020-02-28 | Reduce | 67.4% → 54.4% |
| 2020-03-02 | Monthly rebalance | 54.4% → 49.6% |
| 2020-03-05 | Reduce | 50.1% → 36.4% |
| 2020-04-01 | Monthly rebalance | 26.6% → 15.2% |
| 2020-04-20 | Restore | 17.4% → 26.2% |
| 2020-05-01 | Monthly rebalance | 26.6% → 35.4% |
| 2020-05-07 | Restore | 35.9% → 47.7% |
| 2020-05-21 | Restore | 48.7% → 61.3% |
| 2020-06-01 | Monthly rebalance | 61.7% → 74.7% |
| 2020-06-03 | Restore | 74.8% → 85.5% |
| 2020-06-12 | Reduce | 85.3% → 61.7% |
| 2020-07-01 | Monthly rebalance | 62.5% → 56.1% |
| 2020-07-14 | Restore | 56.8% → 74.6% |
| 2020-07-31 | Restore | 75.1% → 85.7% |
| 2020-08-13 | Reduce | 84.2% → 72.2% |
| 2020-08-24 | Restore | 72.6% → 83.8% |

Notes.

- Entries and exits are counted between consecutive monthly target books (119 month-to-month transitions in 2010–2019, 83 in 2020–2026). "Entries of a stock held before" counts entries of a ticker that had been in the book earlier in the same backtest and had left.
- Exposure = value of stock holdings ÷ account equity at the close, as recorded each day by the backtest (stored to 0.1 percentage point). A monthly rebalance day is listed when the exposure moved by 3 points or more. The lowest exposure of 2020 was 15.2% on 2020-04-01.
- Over the 204 monthly books of F3 a sector held between 1 and 11 names, so its candidate pool had between 4 and 37 stocks.
- Source: monthly target holdings and daily exposure of the QuantConnect backtests of 2026-12-05 (`round9/data/r9_c/holdings_T10_g.csv.gz`, `holdings_T20.csv.gz`, `daily_T20.csv.gz`), labels `S3n15g`, `F1c4` (2010–2019) and `S3n15`, `F1` (2020–2026). Counts computed by this script.
