# Sector weights of SPY, F1 and F3

<!-- table: main -->
| Sector | Morningstar super sector | Share of S&P 500 dollar volume, 2010–2019 | SPY weight, 2010–2019 | F1, 2010–2019 | F3, 2010–2019 | F1, 2020–2026 | F3, 2020–2026 |
|---|---|---|---|---|---|---|---|
| Technology | Sensitive | 19.4% | 16.5% | 40.3% | 39.0% | 54.1% | 54.0% |
| Communication services | Sensitive | 8.5% | 8.2% | 18.4% | 17.2% | 12.3% | 16.4% |
| Healthcare | Defensive | 12.0% | 14.6% | 2.8% | 24.1% | 0.9% | 16.9% |
| Consumer defensive | Defensive | 7.0% | 9.5% | 2.0% | 14.0% | 1.1% | 8.6% |
| Utilities | Defensive | 2.8% | 3.3% | — | 5.6% | — | 4.0% |
| Consumer cyclical | Cyclical | 12.3% | 8.6% | 11.6% | not held | 27.7% | not held |
| Financial services | Cyclical | 14.5% | 15.1% | 18.3% | not held | 2.2% | not held |
| Industrials | Sensitive | 9.6% | 10.3% | — | not held | 0.2% | not held |
| Energy | Sensitive | 8.2% | 8.9% | 5.3% | not held | 0.4% | not held |
| Basic materials | Cyclical | 3.3% | 2.5% | 1.3% | not held | — | not held |
| Real estate | Cyclical | 2.2% | 2.4% | — | not held | — | not held |
| Outside the five sectors |  | 50.2% | 47.8% | 36.4% | 0.0% | 31.6% | 0.0% |

**Largest F1 positions outside the five sectors (average weight in the stock book over all months of the period).**

<!-- table: outside -->
| Period | Ticker | Average weight in F1 | Months held |
|---|---|---|---|
| 2010–2019 | AMZN | 9.7% | 120 |
| 2010–2019 | BAC | 7.6% | 120 |
| 2010–2019 | C | 5.5% | 112 |
| 2010–2019 | JPM | 5.3% | 118 |
| 2010–2019 | XOM | 4.6% | 93 |
| 2010–2019 | PCLN | 1.8% | 63 |
| 2020–2026 | TSLA | 16.0% | 72 |
| 2020–2026 | AMZN | 10.7% | 84 |
| 2020–2026 | BAC | 1.2% | 43 |
| 2020–2026 | PLTR | 1.2% | 15 |
| 2020–2026 | V | 1.0% | 49 |
| 2020–2026 | HD | 0.9% | 47 |

Notes.

- F1 and F3 columns: share of the stock book at the monthly rebalance, averaged over 120 months (2010–2019) and 84 months (2020–2026); months in which a sector is not held count as zero.
- Dollar-volume share and SPY weight: averages over the 120 months of 2010–2019, from the engine's monthly record of the run of 2026-12-03 (`round9/tables/c_sector_reference.csv`); they do not depend on the strategy version.
- Sums. Technology + communication services: F1 58.7% and F3 56.2% in 2010–2019, F1 66.4% and F3 70.5% in 2020–2026. The three defensive sectors together: F1 4.9% and F3 43.8% in 2010–2019, F1 2.0% and F3 29.5% in 2020–2026.
- Morningstar super sectors: Defensive = consumer defensive, healthcare, utilities; Sensitive = communication services, energy, industrials, technology; Cyclical = basic materials, consumer cyclical, financial services, real estate. Sector labels are today's classification applied to all history.
- Source: monthly target holdings of the QuantConnect backtests of 2026-12-05 (`round9/data/r9_c/holdings_T10_g.csv.gz`, `holdings_T20.csv.gz`), labels `F1c4` and `S3n15g` for 2010–2019, `F1` and `S3n15` for 2020–2026.
