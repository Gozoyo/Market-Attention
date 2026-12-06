# Calendar-year returns, 2010–2026

<!-- table: main -->
| Year | SPY | F1 | F3 | F3 minus SPY (pp) | F3 minus F1 (pp) | F3 max drawdown in the year | F3 average stock exposure |
|---|---|---|---|---|---|---|---|
| 2010 | +15.1% | +11.4% | +9.9% | −5.2 | −1.5 | 10.5% | 90% |
| 2011 | +1.9% | −6.2% | +7.9% | +6.0 | +14.1 | 11.2% | 85% |
| 2012 | +16.1% | +21.2% | +13.2% | −2.9 | −8.0 | 11.4% | 98% |
| 2013 | +32.2% | +25.9% | +24.5% | −7.7 | −1.4 | 5.9% | 100% |
| 2014 | +13.5% | +11.0% | +21.1% | +7.7 | +10.2 | 5.9% | 96% |
| 2015 | +1.3% | +7.9% | +4.0% | +2.7 | −3.9 | 14.1% | 91% |
| 2016 | +12.0% | +13.1% | +8.3% | −3.7 | −4.9 | 5.7% | 95% |
| 2017 | +21.7% | +33.9% | +32.8% | +11.1 | −1.1 | 3.0% | 100% |
| 2018 | −4.6% | −2.0% | −5.6% | −1.0 | −3.5 | 17.1% | 80% |
| 2019 | +31.2% | +31.3% | +33.7% | +2.5 | +2.5 | 8.4% | 87% |
| 2020 | +18.3% | +20.1% | +17.5% | −0.8 | −2.6 | 14.9% | 64% |
| 2021 | +28.7% | +28.1% | +29.6% | +0.8 | +1.5 | 8.6% | 89% |
| 2022 | −18.2% | −19.4% | −16.9% | +1.3 | +2.5 | 19.8% | 49% |
| 2023 | +26.2% | +48.6% | +49.3% | +23.1 | +0.7 | 8.3% | 81% |
| 2024 | +24.9% | +40.1% | +40.6% | +15.7 | +0.6 | 10.1% | 81% |
| 2025 | +17.7% | +18.5% | +20.6% | +2.9 | +2.1 | 13.9% | 78% |
| 2026 (to 3 Dec) | +9.2% | +2.0% | +12.8% | +3.5 | +10.7 | 13.5% | 59% |

**Counts.**

<!-- table: summary -->
| Item | Value |
|---|---|
| 2010–2019: years F3 above SPY | 5 of 10 |
| 2010–2019: years F3 above F1 | 3 of 10 |
| 2020–2026: years F3 above SPY | 6 of 7 |
| 2020–2026: years F3 above F1 | 6 of 7 |
| Years with a negative F3 return | 2 of 17 (2018, 2022) |
| Years with a negative SPY return | 2 of 17 (2018, 2022) |

Notes.

- Calendar-year returns are cut from two continuous backtests: 2010-01-04 to 2019-12-31 and 2020-01-02 to 2026-12-03. Each backtest starts flat with USD 10 million, so 2010 and 2020 are start-up years. 2026 ends on 3 December.
- Maximum drawdown in the year is measured from the running peak within the year, the value at the start of the year included. Average stock exposure = mean of the daily stock exposure recorded by the backtest.
- Source: 2010–2019 QuantConnect native backtests, project `R9 Sector` (40439778), run 2026-12-05 (noon batch), LEAN 2.5.0.0.18312, 2010-01-04 to 2019-12-31, one continuous backtest per version, USD 10 million, 10 bp per side. 2020–2026 QuantConnect native backtests, project `R9 Sector` (40439778), run 2026-12-05 (afternoon batch), LEAN 2.5.0.0.18312, 2020-01-02 to 2026-12-03, one continuous backtest per version, USD 10 million, 10 bp per side. Daily returns in `round9/data/r9_c/daily_T10_g.csv.gz` and `daily_T20.csv.gz`; yearly returns equal `round9/tables/c_g_yearly.csv` and `c_f_periods.csv`.
