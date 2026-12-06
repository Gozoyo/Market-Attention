# Dollar-volume shares of the five sectors and the split of the F3 sector budget

<!-- table: main -->
| Period | Technology | Communication services | Healthcare | Consumer defensive | Utilities | Five sectors together | F3 budget: technology + communication | F3 budget: three defensive sectors |
|---|---|---|---|---|---|---|---|---|
| 2010–2013 | 22.1% | 6.3% | 10.4% | 6.9% | 2.7% | 48.3% | 59% | 41% |
| 2014–2017 | 16.3% | 9.8% | 13.6% | 7.2% | 2.9% | 49.8% | 52% | 48% |
| 2018–2021 | 22.3% | 10.5% | 11.4% | 5.8% | 2.6% | 52.7% | 62% | 38% |
| 2022–2026 | 33.3% | 8.8% | 9.0% | 4.7% | 2.2% | 57.9% | 72% | 28% |
| 2026 only | 42.2% | 9.1% | 7.4% | 3.8% | 2.1% | 64.6% | 79% | 21% |

**Does the defensive share of the F3 budget rise after the market falls?**

<!-- table: lagged -->
| Months | Number of months | Average change in the defensive share over the next three months (pp) | Share of months in which it rose |
|---|---|---|---|
| After a 63-day SPY return below −5% | 21 | +0.53 | 62% |
| All other months | 176 | −0.45 | 44% |

**Correlations.**

<!-- table: corr -->
| Pair | Months | Correlation [95% interval] |
|---|---|---|
| Same quarter: change in the defensive share over three months against the SPY return over the same 63 days | 200 | +0.02 [−0.14, +0.19] |
| One quarter later: change in the defensive share over the next three months against the SPY return over the past 63 days | 197 | −0.26 [−0.42, −0.08] |
| Same, 2010–2019 | 116 | −0.29 |
| Same, 2020–2026 | 81 | −0.21 |

**Seven sell-offs.**

<!-- table: episodes -->
| Episode | Defensive share before | Highest during | Month of the highest | Rise (pp) | Largest SPY drawdown in the episode |
|---|---|---|---|---|---|
| Summer and autumn 2011 | 40.6% | 41.6% | 2011-07 | +1.0 | 16.3% |
| 2015–16 | 47.0% | 48.5% | 2015-12 | +1.5 | 9.4% |
| Late 2018 | 38.3% | 40.2% | 2019-02 | +1.9 | 14.0% |
| Covid, 2020 | 41.3% | 39.8% | 2020-02 | −1.5 | 23.4% |
| 2022 | 32.4% | 33.6% | 2022-12 | +1.2 | 24.4% |
| Liberation Day, 2025 | 29.4% | 31.4% | 2025-06 | +2.0 | 9.3% |
| Autumn 2026 | 16.4% | 20.5% | 2026-11 | +4.1 | 5.9% |

Notes.

- Columns 2–7: the sector's share of the 63-day average dollar volume of all S&P 500 constituents with a sector label, on each monthly signal day, averaged over the months of the period (204 months, February 2010 to December 2026). The last two columns split the F3 sector budget, in which the five sectors are rescaled to 100%.
- Technology and communication services together were 26.5% of all S&P 500 dollar volume in 2010 and 51.3% in 2026.
- Defensive share = (consumer defensive + healthcare + utilities) ÷ the five sectors. Intervals: block bootstrap, six-month blocks, 5,000 draws, seed 585.
- Sector labels are today's Morningstar classification applied to all history.
- Source: monthly sector dollar-volume shares recorded by the QuantConnect backtests of 2026-12-05 (the sector budget of the eleven-sector version, which equals the engine's own record), `round9/tables/f3_defensive_dv_share_monthly.csv`; method in `round9/code/r9_f3/defensive_dv_share.py` and `round9/第九轮_F3_成交额和防御板块检查.md`. Statistics re-computed by this script and equal to that report.
