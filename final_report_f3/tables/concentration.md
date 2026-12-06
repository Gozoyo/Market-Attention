# Concentration of the stock book: F3 against F1

<!-- table: main -->
| Measure | F3, 2010–2019 | F1, 2010–2019 | F3, 2020–2026 | F1, 2020–2026 |
|---|---|---|---|---|
| Sectors held (average) | 5.0 | 6.6 | 5.0 | 5.3 |
| Technology sector | 39.0% | 40.3% | 54.0% | 54.1% |
| Seven large technology stocks, share of the stock book | 40.3% | 51.7% | 52.9% | 75.6% |
| Same seven stocks, weight in SPY | 10.3% | 10.3% | 27.6% | 27.6% |
| Seven large technology stocks, share of the account | 37.2% | 44.1% | 37.5% | 42.5% |
| Largest position, average over months | 17.9% | 19.3% | 18.4% | 19.8% |
| Months with a position at the 20% cap | 62 of 120 | 84 of 120 | 42 of 84 | 76 of 84 |
| Top five positions | 53.0% | 56.3% | 59.4% | 66.9% |
| Effective number of stocks | 11.2 | 10.5 | 10.1 | 8.6 |
| Different tickers held over the period | 51 | 34 | 38 | 34 |
| Average stock exposure | 92.2% | 85.4% | 71.9% | 57.0% |

Notes.

- Shares are shares of the stock book at the monthly rebalance (before the volatility cap), averaged over 120 months (2010–2019) and 84 months (2020–2026). Share of the account = share of the stock book × the stock exposure at the close of the rebalance day, averaged over months.
- Seven large technology stocks = Apple, Microsoft, Nvidia, Alphabet, Meta (Facebook), Amazon, Tesla. F3 cannot hold Amazon or Tesla: Morningstar classifies both as consumer cyclical.
- Effective number of stocks = 1 ÷ sum of squared weights (15 for equal weights), averaged over months. Different tickers = number of distinct ticker symbols held at any rebalance (a company that changed its ticker counts twice).
- Source: 2010–2019 QuantConnect native backtests, project `R9 Sector` (40439778), run 2026-12-05 (noon batch), LEAN 2.5.0.0.18312, 2010-01-04 to 2019-12-31, one continuous backtest per version, USD 10 million, 10 bp per side. 2020–2026 QuantConnect native backtests, project `R9 Sector` (40439778), run 2026-12-05 (afternoon batch), LEAN 2.5.0.0.18312, 2020-01-02 to 2026-12-03, one continuous backtest per version, USD 10 million, 10 bp per side. `round9/tables/c_g_concentration.csv`, `c_f_holdings_summary.csv`; effective number, top three, different tickers and the share of the account are computed by this script from the monthly target holdings and daily exposure of the same backtests.
