# Table 13. Concentration of the stock basket

**Panel A. By period (yearly values averaged).**

| Period | Largest position | Top three positions | Effective number of stocks | Average stock exposure (F1) |
|---|---|---|---|---|
| 2000–2014 | 17.9% | 40% | 11.1 | 72% |
| 2015–2019 | 18.7% | 44% | 10.2 | 85% |
| 2020–Oct 2026 | 19.8% | 50% | 8.5 | 57% |

**Panel B. By year, 2015–2026, with the seven largest technology stocks (NVDA, MSFT, AAPL, TSLA, AMZN, META, GOOGL).**

| Year | Largest position | Top three | Effective number | Stock exposure | Seven stocks: share of basket | share of account | share of SPY |
|---|---|---|---|---|---|---|---|
| 2015 | 20.0% | 40% | 10.9 | 87% | 52% | 46% | — |
| 2016 | 18.6% | 44% | 10.4 | 89% | 59% | 52% | — |
| 2017 | 16.0% | 41% | 10.8 | 98% | 63% | 62% | — |
| 2018 | 19.0% | 46% | 9.7 | 74% | 67% | 51% | — |
| 2019 | 20.0% | 47% | 9.4 | 79% | 68% | 51% | — |
| 2020 | 20.0% | 52% | 8.3 | 57% | 74% | 40% | 21% |
| 2021 | 19.8% | 52% | 8.4 | 74% | 80% | 61% | 25% |
| 2022 | 20.0% | 48% | 8.5 | 36% | 79% | 28% | 25% |
| 2023 | 20.0% | 50% | 8.4 | 60% | 80% | 46% | 26% |
| 2024 | 20.0% | 51% | 8.3 | 62% | 77% | 46% | 30% |
| 2025 | 20.0% | 49% | 8.4 | 57% | 76% | 43% | 33% |
| 2026 | 19.2% | 45% | 9.4 | 55% | 64% | 37% | 33% |

**Panel C. Dependence on a few stocks.**

| Item | Value |
|---|---|
| Seven largest technology stocks, share of the F1 basket, average 2020–Oct 2026 | 76.1% |
| Same, share of the F1 account (after the volatility cap) | 43.7% |
| Same, share of SPY | 27.4% |
| Their share of the total contribution of all holdings, 2020–Oct 2026 | 78% |
| Same, 2015–2019 | 77% |
| Calendar years in which F1 beat SPY, of 27 | 12 |
| Same after removing each year's largest single contributor from F1 | 6 |

**Panel D. Cumulative return from 2000-03-27 to 2002-10-09, the dates of F1's largest drawdown.**

| Portfolio | Return |
|---|---|
| F1 basket without the volatility cap | −86.1% |
| F1 | −51.3% |
| SPY | −47.2% |
| F2 | −36.9% |

**Panel E. Scenario: the three largest positions fall 30% in one month and nothing else moves.**

| Period | Top-three weight: mean / max | Mean stock exposure | Basket loss: mean / max | F1 account loss: mean / max | F2 account loss: mean / max | Month of the largest loss (top three) |
|---|---|---|---|---|---|---|
| 2015–2019 (60 months) | 44% / 50% | 85% | 13.1% / 15.1% | 11.0% / 15.1% | 8.7% / 15.1% | 2018-10 (AMZN, AAPL, FB) |
| 2020–Oct 2026 (82 months) | 50% / 58% | 57% | 14.9% / 17.5% | 8.4% / 16.1% | 7.0% / 16.1% | 2021-01 (TSLA, AMZN, AAPL) |

Notes.

- Weights are weights within the 15-stock basket, which sums to 100%; the account share multiplies by the stock exposure after the volatility cap. Effective number = 1 ÷ sum of squared weights (15 for equal weights). Monthly values averaged within the year.
- Largest position from 2015: computed from the monthly holdings kept by the measurement job (`round7/data/r7_8/conc.json`, weights to 0.01%). A period value is the mean of its yearly values; for 2020–Oct 2026 that is 0.198474 (19.8%). The mean over the 82 months of that period, which gives the ten months of 2026 less weight, is 0.198643 (19.9%).
- Panel C: contribution = weight × return summed over months, before costs. Removing the largest contributor is applied to F1 only, so it measures how much the excess depends on a few names, not whether F1 has an excess.
- Panel E is static arithmetic on recorded holdings (loss = 30% × top-three weight × stock exposure), not a backtest. It ignores falls in the other holdings and the response of the volatility cap. The 20% name cap bounds the basket loss at 18%.
- SPY shares are the SPY constituent weights on the first trading day of each month, available from 2020.
- Source: monthly holdings rebuilt on QuantConnect from the F1 rules by read-only measurement jobs (no orders): project 39983386 (2026-11-25) and project 40066411, backtest `f9a88607` (2026-11-27); SPY constituent weights from the same project. These holdings are those of the F1 run of mid-November 2026; later F1 runs differ by one holding in a few months because the platform revises fundamental data. Panel D: daily returns of native backtests in projects 39984824 and 39995030. Computed by `round7/code/r7_10s/make_tables.py` and `round7/code/r7_8/`.
