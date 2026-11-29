# Table 7. Sensitivity to trading costs: F1 at 10, 20 and 30 basis points per side

| Period | Version | Annualised return | Sharpe | Max drawdown | Change in annualised return vs 10 bp (pp) | Annual one-way turnover | Total fees (USD thousand) | Fees per year (% of average equity) |
|---|---|---|---|---|---|---|---|---|
| 2015-01 to 2019-12 | F1, 10 bp per side (default) | 16.9% | 1.09 | 19.0% | — | 1.49× | 389 | 0.53% |
| 2015-01 to 2019-12 | F1, 20 bp per side | 16.3% | 1.06 | 19.1% | −0.61 | 1.49× | 767 | 1.06% |
| 2015-01 to 2019-12 | F1, 30 bp per side | 15.7% | 1.02 | 19.3% | −1.22 | 1.49× | 1134 | 1.59% |
| 2020-01 to 2026-10 | F1, 10 bp per side (default) | 19.0% | 0.97 | 22.8% | — | 1.52× | 724 | 0.56% |
| 2020-01 to 2026-10 | F1, 20 bp per side | 18.4% | 0.94 | 23.0% | −0.65 | 1.52× | 1414 | 1.13% |
| 2020-01 to 2026-10 | F1, 30 bp per side | 17.7% | 0.90 | 23.2% | −1.32 | 1.52× | 2073 | 1.69% |
| 2015–2026 (linked) | F1, 10 bp per side (default) | 18.1% | 1.02 | 22.8% | — | — | — | — |
| 2015–2026 (linked) | F1, 20 bp per side | 17.5% | 0.98 | 23.0% | −0.63 | — | — | — |
| 2015–2026 (linked) | F1, 30 bp per side | 16.8% | 0.95 | 23.2% | −1.28 | — | — | — |

Notes.

- Trading cost is charged as a fixed number of basis points of traded value on every order (both sides). 10 bp per side is the default in all other tables; the 20 bp and 30 bp rows repeat the F1 backtest with only that setting changed.
- Annual one-way turnover = half of the traded value in stocks per year divided by average equity, as recorded by the backtest. Total fees are the fees charged by the backtest over the period on a USD 10 million start (they include trades in the T-bill ETF that holds idle cash); fees per year = total fees ÷ average daily equity ÷ years.
- The two periods are separate backtests with a fresh USD 10 million start; the linked row joins their daily returns, so dollar fees are not added across them.
- Definitions. All figures are computed from the daily closing equity of the backtests. Period return = total return over the window; annualised return = (1 + period return)^(252 / trading days) − 1; Sharpe = annualised mean over standard deviation of daily returns in excess of the daily return of BIL (SPDR 1–3 Month T-Bill ETF; zero before its first trading day, 2007-05-30); maximum drawdown is measured from the running peak of daily equity, the starting value included; drawdown duration = longest run of consecutive trading days below the previous peak, divided by 21; daily volatility = standard deviation of daily returns.
- The 10 bp row is the F1 re-run of the same batch; its daily returns were stored rounded to one basis point, so it can differ from Table 2 in the second decimal.
- Source: QuantConnect native backtests, project 40066274 (run 2026-11-27 UTC, LEAN 2.5.0.0.18288). F1 at 10 bp (backtest label `B8`): 2015–19 `577cae75`, 2020–26 `a213460e`. F1 at 20 bp (backtest label `TC20`): 2015–19 `3be1909a`, 2020–26 `aa866d65`. F1 at 30 bp (backtest label `TC30`): 2015–19 `0a470e1e`, 2020–26 `32a0eaae`.
