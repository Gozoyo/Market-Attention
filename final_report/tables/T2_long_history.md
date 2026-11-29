# Table 2. Long history, 2000–2026: SPY, F1 and F2

| Period | SPY annualised return | SPY Sharpe | SPY max drawdown | F1 annualised return | F1 Sharpe | F1 max drawdown | F2 annualised return | F2 Sharpe | F2 max drawdown |
|---|---|---|---|---|---|---|---|---|---|
| 2000-01 to 2009-12 | −1.0% | 0.04 | 55.2% | 0.3% | 0.06 | 51.3% | 2.0% | 0.19 | 36.9% |
| 2009-08 to 2014-12 | 16.9% | 1.06 | 18.7% | 12.6% | 0.89 | 16.4% | 8.7% | 0.72 | 15.1% |
| 2015-01 to 2019-12 | 11.6% | 0.83 | 19.3% | 16.9% | 1.09 | 19.0% | 15.4% | 1.23 | 14.1% |
| 2020-01 to 2026-10 | 14.9% | 0.66 | 33.7% | 19.0% | 0.97 | 22.8% | 15.8% | 0.92 | 18.8% |
| 2000–2014 (linked) | 4.2% | 0.29 | 55.2% | 3.6% | 0.29 | 51.3% | 3.5% | 0.32 | 36.9% |
| 2015–2026 (linked) | 13.5% | 0.70 | 33.7% | 18.1% | 1.02 | 22.8% | 15.6% | 1.03 | 18.8% |
| Full period 2000–2026 (linked) | 8.2% | 0.46 | 55.2% | 9.8% | 0.62 | 51.3% | 8.7% | 0.64 | 36.9% |

Notes.

- The first four rows are four separate QuantConnect backtests, each starting with USD 10 million on the first day of its period (2000-01-03 to 2009-12-31, 2009-08-03 to 2014-12-31, 2015-01-02 to 2019-12-31, 2020-01-02 to 2026-10-30). In the first backtest the starting universe is the 500 stocks with the highest dollar volume (price above USD 5, with fundamental data), standing in for the S&P 500 constituents; the later backtests use the constituents of SPY.
- Linked rows join the daily returns of those backtests end to end: 2000–2014 = first backtest to 2009-07-31, then the second; 2015–2026 = third, then fourth; full period = all four. The first two backtests overlap from August to December 2009; the first is cut at 2009-07-31 in the linked rows so that no day is counted twice.
- Definitions. All figures are computed from the daily closing equity of the backtests. Period return = total return over the window; annualised return = (1 + period return)^(252 / trading days) − 1; Sharpe = annualised mean over standard deviation of daily returns in excess of the daily return of BIL (SPDR 1–3 Month T-Bill ETF; zero before its first trading day, 2007-05-30); maximum drawdown is measured from the running peak of daily equity, the starting value included; drawdown duration = longest run of consecutive trading days below the previous peak, divided by 21; daily volatility = standard deviation of daily returns.
- SPY = buy-and-hold of the SPDR S&P 500 ETF from QuantConnect daily adjusted closes over the same trading days; it is a benchmark series, not a backtest.
- Source: QuantConnect native backtests, project 39995030 (backtest ids, first 8 characters). F1 (backtest label `F1c`): 2000–09 `5ef5b941`, 2009–14 `06e06762`, 2015–19 `06ed3576`, 2020–26 `85cf4675`. F2 (backtest label `CR12H`): 2000–09 `f20bab1c`, 2009–14 `af47ddc1`, 2015–19 `cfb02c4f`, 2020–26 `cfba6d18`.
