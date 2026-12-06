# Risk measures: SPY, F1 and F3

<!-- table: main -->
| Measure | SPY, 2010–2019 | F1, 2010–2019 | F3, 2010–2019 | SPY, 2020–2026 | F1, 2020–2026 | F3, 2020–2026 |
|---|---|---|---|---|---|---|
| Daily volatility | 0.93% | 0.91% | 0.81% | 1.27% | 1.05% | 1.01% |
| Annualised volatility | 14.7% | 14.4% | 12.9% | 20.1% | 16.7% | 16.1% |
| 1-day VaR 95% | 1.54% | 1.52% | 1.31% | 1.77% | 1.69% | 1.60% |
| 1-day VaR 99% | 2.74% | 2.45% | 2.20% | 3.61% | 2.93% | 2.73% |
| Worst day | −6.4% (2011-08-08) | −4.6% (2018-10-10) | −4.3% (2018-02-05) | −10.9% (2020-03-16) | −4.4% (2020-06-11) | −4.4% (2020-06-11) |
| Worst month | −8.8% (2018-12) | −9.4% (2019-05) | −7.3% (2015-08) | −12.5% (2020-03) | −6.3% (2022-12) | −6.5% (2022-04) |
| Daily hit ratio | 55.3% | 55.6% | 56.2% | 54.5% | 55.5% | 55.0% |
| Monthly hit ratio | 69.2% | 62.5% | 61.7% | 63.1% | 59.5% | 63.1% |
| Months above SPY | — | 48.3% | 50.0% | — | 51.2% | 51.2% |
| Max drawdown | 19.3% | 18.9% | 17.1% | 33.7% | 22.9% | 20.2% |
| Drawdown duration (months) | 9.1 | 14.0 | 13.5 | 23.2 | 18.0 | 16.5 |
| Beta to SPY | 1.00 | 0.84 | 0.75 | 1.00 | 0.62 | 0.62 |

Notes.

- 1-day VaR is the historical value: minus the 5th (1st) percentile of daily returns, shown as a positive number.
- Daily (monthly) hit ratio = share of trading days (calendar months) with a positive return. Months above SPY = share of calendar months in which the return is above SPY's. 2010–2019 has 120 months; 2020–2026 has 84 (December 2026 has three trading days).
- Annualised volatility = daily volatility × √252. Beta = covariance of daily returns with SPY ÷ variance of SPY.
- Definitions. Annualised return = (1 + period return)^(252 / trading days) − 1; Sharpe = annualised mean over standard deviation of daily returns in excess of the daily return of BIL; maximum drawdown is measured from the running peak of daily equity, the starting value included; drawdown duration = longest run of consecutive trading days below the previous peak, divided by 21.
- Source: 2010–2019 QuantConnect native backtests, project `R9 Sector` (40439778), run 2026-12-05 (noon batch), LEAN 2.5.0.0.18312, 2010-01-04 to 2019-12-31, one continuous backtest per version, USD 10 million, 10 bp per side. 2020–2026 QuantConnect native backtests, project `R9 Sector` (40439778), run 2026-12-05 (afternoon batch), LEAN 2.5.0.0.18312, 2020-01-02 to 2026-12-03, one continuous backtest per version, USD 10 million, 10 bp per side. Computed by this script from the daily returns of the backtests (`round9/data/r9_c/daily_T10_g.csv.gz`, `daily_T20.csv.gz`); volatility, worst day, drawdown, beta and correlation equal the Round 9 tables.
