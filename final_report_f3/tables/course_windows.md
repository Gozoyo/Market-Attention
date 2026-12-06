# Scorecard on the six course windows: SPY, F1 and F3, run in two ways

**Panel A. Each window started on its own: period return / Sharpe ratio / maximum drawdown.**

<!-- table: separate -->
| Strategy | In-sample<br>2015-01-01 to 2020-01-01 | OOS A<br>2024-01-01 to 2024-07-01 | OOS B<br>2022-04-01 to 2022-10-01 | OOS C<br>2026-05-01 to 2026-11-01 | Covid stress<br>2020-02-01 to 2020-08-01 | Liberation Day stress<br>2025-01-01 to 2025-07-01 | Guidelines met (of 16) | of which in the three OOS windows (of 12) | Stress tests passed |
|---|---|---|---|---|---|---|---|---|---|
| SPY | +72.8% / 0.82 / 19.3% | +15.5% / 2.29 / 5.4% | −20.2% / −1.72 / 21.1% | +5.7% / 0.66 / 4.5% | +2.5% / 0.32 / 33.7% | +6.0% / 0.43 / 18.8% | 10 | 8 | 2 of 2 |
| F1 | +118.9% / 1.09 / 18.8% | +23.8% / 2.37 / 9.3% | −12.1% / −1.72 / 13.0% | +10.6% / 1.05 / 7.9% | +6.5% / 0.71 / 15.6% | +3.8% / 0.28 / 13.2% | 9 | 7 | 2 of 2 |
| F3 | +86.1% / 0.96 / 17.1% | +40.2% / 3.95 / 6.7% | −14.3% / −1.99 / 14.7% | +14.4% / 1.44 / 6.9% | +1.9% / 0.26 / 15.0% | +2.7% / 0.15 / 13.0% | 9 | 7 | 2 of 2 |

**Panel B. The same trading days cut from the continuous backtests.**

<!-- table: cut -->
| Strategy | In-sample<br>2015-01-01 to 2020-01-01 | OOS A<br>2024-01-01 to 2024-07-01 | OOS B<br>2022-04-01 to 2022-10-01 | OOS C<br>2026-05-01 to 2026-11-01 | Covid stress<br>2020-02-01 to 2020-08-01 | Liberation Day stress<br>2025-01-01 to 2025-07-01 | Guidelines met (of 16) | of which in the three OOS windows (of 12) | Stress tests passed |
|---|---|---|---|---|---|---|---|---|---|
| SPY | +72.8% / 0.82 / 19.3% | +15.5% / 2.29 / 5.4% | −20.2% / −1.72 / 21.1% | +5.7% / 0.66 / 4.5% | +2.5% / 0.32 / 33.7% | +6.0% / 0.43 / 18.8% | 10 | 8 | 2 of 2 |
| F1 | +110.2% / 1.04 / 18.9% | +21.8% / 2.14 / 9.3% | −12.1% / −1.72 / 12.9% | +8.9% / 0.87 / 7.6% | +10.3% / 1.06 / 14.8% | −2.3% / −0.45 / 14.1% | 9 | 7 | 2 of 2 |
| F3 | +88.8% / 0.98 / 17.1% | +38.1% / 3.73 / 7.0% | −14.7% / −2.05 / 15.3% | +12.4% / 1.23 / 6.4% | +5.3% / 0.61 / 14.9% | +2.5% / 0.13 / 13.9% | 9 | 7 | 2 of 2 |

**Detail by window.**

<!-- table: detail -->
| Window | Version and run | Period return | Sharpe | Max drawdown | Drawdown duration (months) | Daily volatility | Average stock exposure | Guideline items missed |
|---|---|---|---|---|---|---|---|---|
| In-sample | SPY | +72.8% | 0.82 | 19.3% | 8.9 | 0.85% | — | drawdown, duration |
| In-sample | F1, separate start | +118.9% | 1.09 | 18.8% | 14.0 | 0.92% | 85.2% | drawdown, duration |
| In-sample | F1, cut | +110.2% | 1.04 | 18.9% | 14.0 | 0.91% | 85.4% | drawdown, duration |
| In-sample | F3, separate start | +86.1% | 0.96 | 17.1% | 13.5 | 0.81% | 90.8% | drawdown, duration |
| In-sample | F3, cut | +88.8% | 0.98 | 17.1% | 13.5 | 0.82% | 90.7% | drawdown, duration |
| OOS A | SPY | +15.5% | 2.29 | 5.4% | 1.5 | 0.67% | — | none |
| OOS A | F1, separate start | +23.8% | 2.37 | 9.3% | 2.6 | 1.04% | 67.8% | daily volatility |
| OOS A | F1, cut | +21.8% | 2.14 | 9.3% | 2.6 | 1.06% | 68.6% | daily volatility |
| OOS A | F3, separate start | +40.2% | 3.95 | 6.7% | 1.6 | 1.03% | 83.0% | daily volatility |
| OOS A | F3, cut | +38.1% | 3.73 | 7.0% | 1.7 | 1.04% | 84.5% | daily volatility |
| OOS B | SPY | −20.2% | −1.72 | 21.1% | 5.9 | 1.58% | — | drawdown, duration, Sharpe, daily volatility |
| OOS B | F1, separate start | −12.1% | −1.72 | 13.0% | 5.9 | 0.95% | 35.4% | drawdown, duration, Sharpe |
| OOS B | F1, cut | −12.1% | −1.72 | 12.9% | 5.9 | 0.94% | 34.8% | drawdown, duration, Sharpe |
| OOS B | F3, separate start | −14.3% | −1.99 | 14.7% | 5.9 | 0.97% | 44.8% | drawdown, duration, Sharpe |
| OOS B | F3, cut | −14.7% | −2.05 | 15.3% | 5.9 | 0.97% | 48.2% | drawdown, duration, Sharpe |
| OOS C | SPY | +5.7% | 0.66 | 4.5% | 2.0 | 0.77% | — | none |
| OOS C | F1, separate start | +10.6% | 1.05 | 7.9% | 2.4 | 1.07% | 48.3% | daily volatility |
| OOS C | F1, cut | +8.9% | 0.87 | 7.6% | 2.5 | 1.06% | 47.5% | daily volatility |
| OOS C | F3, separate start | +14.4% | 1.44 | 6.9% | 2.5 | 1.07% | 53.3% | daily volatility |
| OOS C | F3, cut | +12.4% | 1.23 | 6.4% | 2.5 | 1.08% | 53.5% | daily volatility |
| Covid stress | SPY | +2.5% | 0.32 | 33.7% | 5.4 | 2.80% | — | stress test passed |
| Covid stress | F1, separate start | +6.5% | 0.71 | 15.6% | 5.4 | 1.24% | 48.5% | stress test passed |
| Covid stress | F1, cut | +10.3% | 1.06 | 14.8% | 4.7 | 1.25% | 49.0% | stress test passed |
| Covid stress | F3, separate start | +1.9% | 0.26 | 15.0% | 5.4 | 1.19% | 54.4% | stress test passed |
| Covid stress | F3, cut | +5.3% | 0.61 | 14.9% | 5.4 | 1.20% | 54.8% | stress test passed |
| Liberation Day stress | SPY | +6.0% | 0.43 | 18.8% | 4.1 | 1.61% | — | stress test passed |
| Liberation Day stress | F1, separate start | +3.8% | 0.28 | 13.2% | 4.2 | 1.10% | 52.1% | stress test passed |
| Liberation Day stress | F1, cut | −2.3% | −0.45 | 14.1% | 5.7 | 1.06% | 42.9% | stress test passed |
| Liberation Day stress | F3, separate start | +2.7% | 0.15 | 13.0% | 5.1 | 1.12% | 58.7% | stress test passed |
| Liberation Day stress | F3, cut | +2.5% | 0.13 | 13.9% | 4.3 | 1.06% | 64.3% | stress test passed |

Notes.

- Separate start: one QuantConnect backtest per window, USD 10 million in cash on the first day of the window, first book on the first trading day with a constituent list. Cut: the same trading days taken from the continuous backtest (2010–2019 for the in-sample window, 2 January 2020 to 3 December 2026 for the other five). SPY is the same in both.
- Course guidelines (not hard limits): maximum drawdown < 10%, drawdown duration < 4 months, Sharpe ≥ 0.6 and daily volatility < 1% in the in-sample and OOS A / B / C windows (4 × 4 = 16 items, 12 of them out of sample); period return > −15% in the two stress windows.
- Definitions. Annualised return = (1 + period return)^(252 / trading days) − 1; Sharpe = annualised mean over standard deviation of daily returns in excess of the daily return of BIL; maximum drawdown is measured from the running peak of daily equity, the starting value included; drawdown duration = longest run of consecutive trading days below the previous peak, divided by 21. Daily volatility = standard deviation of daily returns.
- Covid window: the platform had no S&P 500 constituent list on 2020-02-03, the first trading day of the window, so a separate start builds its first book on 2020-02-04, one trading day late. No other window starts late.
- F1 figures are those of this batch (run 2026-12-05). The Round 8 paper reported +118.0% for F1 in the in-sample window where this batch gives +118.9%; in the five short windows the two differ by at most 0.01 percentage points. The platform's data changed between the two runs.
- Precision: every F3 figure in the report is computed from the daily account values of the backtests (`round9/f3/data`). On that basis the in-sample maximum drawdown of F3 cut from the continuous backtest, the drawdown of 2018, is 17.051% and prints as 17.1%, the figure the platform itself shows. F1 and SPY are computed from daily returns stored to five decimals.
- Source: `round9/tables/f3_a_course_windows_standalone.csv` and `f3_e_two_ways_side_by_side.csv` (stand-alone runs F3w and F1w and the continuous backtests, QuantConnect project 40439778, run 2026-12-05; verified by the main session against the platform, backtest by backtest). F3 re-computed here from the daily account values in `round9/f3/data/`.
