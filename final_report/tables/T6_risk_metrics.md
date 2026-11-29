# Table 6. Risk measures: SPY, F1 and F2

| Period | Strategy | Daily volatility | Annualised volatility | 1-day VaR 95% | 1-day VaR 99% | Worst day | Daily hit ratio | Monthly hit ratio | Months beating SPY | Max drawdown | Drawdown duration (months) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| In-sample 2015-01 to 2019-12 | SPY | 0.85% | 13.4% | 1.41% | 2.54% | −4.2% | 54.1% | 73.3% | — | 19.3% | 8.9 |
| In-sample 2015-01 to 2019-12 | F1 | 0.92% | 14.6% | 1.58% | 2.73% | −4.6% | 56.0% | 63.3% | 56.7% | 19.0% | 14.0 |
| In-sample 2015-01 to 2019-12 | F2 | 0.73% | 11.6% | 1.01% | 2.25% | −4.6% | 56.1% | 63.3% | 53.3% | 14.1% | 14.5 |
| 2015–2026 (linked) | SPY | 1.10% | 17.5% | 1.64% | 3.07% | −10.9% | 54.5% | 67.6% | — | 33.7% | 23.2 |
| 2015–2026 (linked) | F1 | 0.99% | 15.7% | 1.64% | 2.75% | −4.6% | 55.8% | 61.3% | 54.2% | 22.8% | 18.0 |
| 2015–2026 (linked) | F2 | 0.82% | 13.0% | 1.28% | 2.40% | −4.6% | 55.8% | 61.3% | 52.8% | 18.8% | 17.7 |
| Full period 2000–2026 (linked) | SPY | 1.19% | 19.0% | 1.81% | 3.38% | −10.9% | 53.9% | 63.4% | — | 55.2% | 78.9 |
| Full period 2000–2026 (linked) | F1 | 0.97% | 15.4% | 1.61% | 2.54% | −4.6% | 54.2% | 58.1% | 49.4% | 51.3% | 90.9 |
| Full period 2000–2026 (linked) | F2 | 0.79% | 12.6% | 1.27% | 2.23% | −4.6% | 54.2% | 58.1% | 46.6% | 36.9% | 86.9 |

Notes.

- 1-day VaR is the historical (empirical-quantile) value: the loss exceeded on 5% (1%) of trading days in the period, i.e. minus the 5th (1st) percentile of daily returns, shown as a positive number.
- Daily (monthly) hit ratio = share of trading days (calendar months) with a positive return; days on which the strategy holds no stocks count with their T-bill return. Months beating SPY = share of calendar months in which the strategy's return is above SPY's.
- Annualised volatility = daily volatility × √252. Definitions. All figures are computed from the daily closing equity of the backtests. Period return = total return over the window; annualised return = (1 + period return)^(252 / trading days) − 1; Sharpe = annualised mean over standard deviation of daily returns in excess of the daily return of BIL (SPDR 1–3 Month T-Bill ETF; zero before its first trading day, 2007-05-30); maximum drawdown is measured from the running peak of daily equity, the starting value included; drawdown duration = longest run of consecutive trading days below the previous peak, divided by 21; daily volatility = standard deviation of daily returns.
- In-sample is one backtest (2015-01-02 to 2019-12-31); the other two periods link native backtests as in Table 2.
- Corrected 2026-11-29: two SPY cells had been rounded twice (to four decimals for the CSV, then to one decimal for this table). Daily hit ratio 2015–2026 is 54.5% (1,620 of 2,975 days; was 54.4%) and monthly hit ratio over the full period is 63.4% (204 of 322 months; was 63.3%). The two CSV cells now carry six decimals. No other cell changes.
- SPY = buy-and-hold of the SPDR S&P 500 ETF from QuantConnect daily adjusted closes over the same trading days; it is a benchmark series, not a backtest.
- Source: QuantConnect native backtests, project 39995030 (backtest ids, first 8 characters). F1 (backtest label `F1c`): 2000–09 `5ef5b941`, 2009–14 `06e06762`, 2015–19 `06ed3576`, 2020–26 `85cf4675`. F2 (backtest label `CR12H`): 2000–09 `f20bab1c`, 2009–14 `af47ddc1`, 2015–19 `cfb02c4f`, 2020–26 `cfba6d18`.
