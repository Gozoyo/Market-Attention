# Three stress episodes: what the volatility cap did

<!-- table: main -->
| Episode | SPY: return / max drawdown | F1: return / max drawdown | F3: return / max drawdown | F3 worst day | F3 average stock exposure | F3 stock exposure: first day → lowest (date) → last day |
|---|---|---|---|---|---|---|
| Covid crash (2020-02-19 to 2020-03-23, 24 trading days) | −33.4% / 33.7% | −13.2% / 14.8% | −14.3% / 14.9% | −3.7% | 48.9% | 98.7% → 24.0% (2020-03-20) → 24.0% |
| Calendar year 2022 (2022-01-03 to 2022-12-30, 251 trading days) | −18.2% / 24.5% | −19.4% / 22.3% | −16.9% / 19.8% | −3.2% | 48.9% | 61.8% → 31.9% (2022-05-24) → 49.6% |
| Nvidia fall (2026-11-02 to 2026-12-03, 23 trading days) | −2.19% / 10.04% | −4.82% / 8.09% | −3.99% / 7.62% | −3.7% | 31.4% | 43.6% → 20.8% (2026-12-02) → 20.9% |

**The two rebalances during the Nvidia fall.**

<!-- table: nvidia -->
| Version | Rebalance | Nvidia, share of the stock book | Stock exposure that day | Nvidia, share of the account | Seven large technology stocks, share of the stock book | share of the account |
|---|---|---|---|---|---|---|
| F3 | 2026-11-02 | 15.0% | 43.6% | 6.5% | 41.1% | 17.9% |
| F3 | 2026-12-01 | 19.0% | 20.9% | 4.0% | 45.3% | 9.5% |
| F1 | 2026-11-02 | 14.6% | 44.4% | 6.5% | 55.9% | 24.8% |
| F1 | 2026-12-01 | 18.5% | 19.4% | 3.6% | 59.0% | 11.5% |

**F3 stock exposure by month in the three episodes.**

<!-- table: path -->
| Month | First trading day | F3 exposure at that close | Month average | Month low | SPY return in the month | F3 return in the month |
|---|---|---|---|---|---|---|
| 2020-01 | 2020-01-02 | 101.7% | 101.7% | 101.6% | 0.0% | +2.0% |
| 2020-02 | 2020-02-03 | 98.6% | 90.9% | 54.4% | −7.9% | −3.6% |
| 2020-03 | 2020-03-02 | 49.6% | 31.3% | 24.0% | −12.5% | −0.9% |
| 2020-04 | 2020-04-01 | 15.2% | 20.6% | 15.2% | +12.7% | +1.6% |
| 2020-05 | 2020-05-01 | 35.4% | 49.6% | 35.4% | +4.8% | +2.4% |
| 2020-06 | 2020-06-01 | 74.7% | 70.8% | 61.7% | +1.8% | +1.0% |
| 2020-07 | 2020-07-01 | 56.1% | 68.6% | 56.1% | +5.9% | +5.0% |
| 2020-08 | 2020-08-03 | 84.0% | 80.2% | 72.2% | +7.0% | +8.2% |
| 2022-01 | 2022-01-03 | 61.8% | 62.2% | 58.2% | −5.3% | −3.7% |
| 2022-02 | 2022-02-01 | 55.8% | 49.1% | 43.4% | −3.0% | −2.7% |
| 2022-03 | 2022-03-01 | 39.5% | 40.0% | 38.4% | +3.8% | +1.7% |
| 2022-04 | 2022-04-01 | 46.6% | 51.3% | 44.8% | −8.8% | −6.5% |
| 2022-05 | 2022-05-02 | 43.3% | 38.8% | 31.9% | +0.2% | −0.5% |
| 2022-06 | 2022-06-01 | 36.5% | 35.2% | 33.8% | −8.2% | −3.5% |
| 2022-07 | 2022-07-01 | 43.7% | 52.1% | 43.7% | +9.2% | +4.7% |
| 2022-08 | 2022-08-01 | 56.2% | 57.7% | 56.1% | −4.1% | −3.4% |
| 2022-09 | 2022-09-01 | 54.5% | 53.4% | 51.6% | −9.2% | −6.0% |
| 2022-10 | 2022-10-03 | 54.8% | 53.6% | 43.1% | +8.1% | +2.7% |
| 2022-11 | 2022-11-01 | 40.8% | 41.7% | 39.8% | +5.6% | +4.0% |
| 2022-12 | 2022-12-01 | 41.2% | 52.3% | 40.3% | −5.8% | −4.3% |
| 2026-09 | 2026-09-01 | 57.8% | 70.1% | 57.8% | −0.3% | +4.0% |
| 2026-10 | 2026-10-01 | 62.7% | 58.9% | 49.0% | −0.9% | −4.6% |
| 2026-11 | 2026-11-02 | 43.6% | 33.0% | 20.9% | −3.0% | −4.5% |
| 2026-12 | 2026-12-01 | 20.9% | 20.9% | 20.8% | +0.9% | +0.5% |

Notes.

- Returns and drawdowns are cut from the continuous 2020–2026 backtests. Stock exposure = value of stock holdings ÷ account equity at the close, as recorded each day by the backtest (stored to 0.1 percentage point). No Sharpe ratio is given for the two short episodes.
- Nvidia share price, adjusted closes on the platform: −26.3% from the close of 2026-10-30 to the close of 2026-12-03 (SPY −2.2%); −37.0% from its high of 2026-10-06 to 2026-12-03 (SPY −5.1%).
- The last day of data is 2026-12-03.
- Source: QuantConnect native backtests, project `R9 Sector` (40439778), run 2026-12-05 (afternoon batch), LEAN 2.5.0.0.18312, 2020-01-02 to 2026-12-03, one continuous backtest per version, USD 10 million, 10 bp per side. `round9/tables/c_f_periods.csv`, `c_f_nvda_rebalances.csv`, `c_f_summary.json`; daily exposure in `round9/data/r9_c/daily_T20.csv.gz`. F3 = `S3n15` (`60f33040`), F1 = `F1` (`5366f93c`).
