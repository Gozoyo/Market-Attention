# The volatility cap in calm and volatile years

**Grouped by the volatility of SPY**

<!-- table: main -->
| Kind of year | Years | Average stock exposure | F3, average yearly return | Same book, always fully invested (estimated) | F3 minus fully invested (pp) | SPY | F3 minus SPY (pp) | Years F3 above SPY |
|---|---|---|---|---|---|---|---|---|
| SPY rose, SPY volatility below 15% | 9: 2012, 2013, 2014, 2016, 2017, 2019, 2021, 2023, 2024 | 92.0% | +28.1% | +33.7% | −5.6 | +22.9% | +5.2 | 6 of 9 |
| SPY rose, SPY volatility 15% or more | 6: 2010, 2011, 2015, 2020, 2025, 2026 | 78.0% | +12.1% | +18.1% | −6.0 | +10.6% | +1.5 | 4 of 6 |
| SPY fell | 2: 2018, 2022 | 64.5% | −11.3% | −19.7% | +8.5 | −11.4% | +0.1 | 1 of 2 |

**The rising years grouped by the volatility of the F3 stock book (estimated)**

<!-- table: by_book_vol -->
| Kind of year | Years | Average stock exposure | F3, average yearly return | Same book, always fully invested (estimated) | F3 minus fully invested (pp) | SPY | F3 minus SPY (pp) | Years F3 above SPY |
|---|---|---|---|---|---|---|---|---|
| SPY rose, book volatility below 15% | 5: 2012, 2013, 2014, 2016, 2017 | 97.8% | +20.0% | +20.8% | −0.8 | +19.1% | +0.9 | 2 of 5 |
| SPY rose, book volatility 15% to 25% | 8: 2010, 2011, 2015, 2019, 2021, 2023, 2024, 2025 | 85.4% | +24.5% | +31.6% | −7.1 | +18.4% | +6.1 | 7 of 8 |
| SPY rose, book volatility 25% or more | 2: 2020, 2026 | 61.8% | +15.1% | +27.9% | −12.7 | +13.8% | +1.3 | 1 of 2 |

Notes.

- Calendar years 2010 to 2026 (2026 to 3 December), cut from the two continuous F3 backtests. A year counts as rising when SPY's return in the year is above zero; volatility = standard deviation of daily returns in the year × √252. The 15% line is the target of the volatility cap. Returns are simple averages over the years of the group.
- "Estimated" figures are not a backtest. The daily return of the stock book is backed out of what the F3 backtest returned: (F3 daily return − (1 − stock exposure at the previous close) × BIL daily return) ÷ stock exposure at the previous close, on days when that exposure is above 5%. Holding this series at 100% every day gives "the same book, always fully invested"; turnover and fees are left as they were.
- "F3 minus fully invested" is what the cap changed: negative when it gave up part of a rise, positive when it reduced a loss.
- Whole periods: the stock exposure of F3 was 95% or more on 69.3% of trading days in 2010–2019 and on 24.4% in 2020–2026; it was below 70% on 11.2% and 45.3% of days.
- The groups hold two to nine years each. The table describes what happened; it is not a statistical test.
- Source: daily returns and daily stock exposure of the QuantConnect backtests of 2026-12-05 (`round9/data/r9_c/daily_T10_g.csv.gz`, `daily_T20.csv.gz`, label `S3n15`). Grouping and averages re-computed by this script and equal to `round9/tables/f3_vol_cap_by_market_state.csv` (report `round9/第九轮_F3_波动上限在不同牛市里的表现.md`).
