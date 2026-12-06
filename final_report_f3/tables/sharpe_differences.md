# Sharpe-ratio differences with 95% intervals

<!-- table: main -->
| Comparison | 2010–2019 | 2010–2014 | 2015–2019 | 2020–2026 (reference) |
|---|---|---|---|---|
| F3 minus F1 | +0.12 [−0.13, +0.38] | +0.30 [−0.04, +0.64] | −0.06 [−0.45, +0.32] | +0.16 [−0.17, +0.48] |
| F3 minus SPY | +0.17 [−0.15, +0.48] | +0.19 [−0.29, +0.65] | +0.16 [−0.28, +0.57] | +0.44 [−0.07, +0.89] |
| F1 minus SPY | +0.05 [−0.26, +0.36] | −0.11 [−0.57, +0.33] | +0.22 [−0.21, +0.66] | +0.28 [−0.31, +0.79] |
| Five sectors minus eleven sectors (15 names, dollar-volume sizing) | +0.09 [−0.17, +0.35] | +0.19 [−0.15, +0.53] | −0.01 [−0.41, +0.38] | +0.47 [+0.17, +0.76] |
| 15 names minus 20 names (five sectors, dollar-volume sizing) | +0.01 [−0.09, +0.11] | −0.02 [−0.14, +0.08] | +0.05 [−0.10, +0.22] | +0.17 [−0.04, +0.37] |
| Three-indicator sizing minus dollar-volume sizing (five sectors, 15 names) | −0.05 [−0.14, +0.03] | −0.07 [−0.21, +0.06] | −0.03 [−0.13, +0.07] | −0.07 [−0.19, +0.04] |

Notes.

- Sharpe differences: paired circular block bootstrap of daily excess returns, 21-day blocks, 5,000 draws, seed 585; 95% interval in brackets. An interval that includes zero means the two cannot be told apart. Daily excess returns of the two versions on the same day are drawn together.
- Of the 24 intervals, 1 exclude zero: Five sectors minus eleven sectors (15 names, dollar-volume sizing), 2020–2026.
- Source: computed by this script from the daily returns of the QuantConnect backtests of 2026-12-05 (`round9/data/r9_c/daily_T10_g.csv.gz`, `daily_T20.csv.gz`) with the Round 9 function (`stats_r9.py`). The F3 minus F1 intervals for 2010–2019 equal `round9/tables/c_g_diff_vs_F1.csv`; the 2020–2026 intervals equal the Round 9 write-up, section 10.8.
