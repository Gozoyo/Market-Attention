# Scorecard of F3 on the six course windows, both ways of running a window (for the executive summary)

<!-- table: main -->
| Strategy | In-sample<br>2015-01-01 to 2020-01-01 | OOS A<br>2024-01-01 to 2024-07-01 | OOS B<br>2022-04-01 to 2022-10-01 | OOS C<br>2026-05-01 to 2026-11-01 | Covid stress<br>2020-02-01 to 2020-08-01 | Liberation Day stress<br>2025-01-01 to 2025-07-01 | Guidelines met (of 16) | of which in the three OOS windows (of 12) | Stress tests passed |
|---|---|---|---|---|---|---|---|---|---|
| SPY | +72.8% / 0.82 / 19.3% | +15.5% / 2.29 / 5.4% | −20.2% / −1.72 / 21.1% | +5.7% / 0.66 / 4.5% | +2.5% / 0.32 / 33.7% | +6.0% / 0.43 / 18.8% | 10 | 8 | 2 of 2 |
| F3, separate start | +86.1% / 0.96 / 17.1% | +40.2% / 3.95 / 6.7% | −14.3% / −1.99 / 14.7% | +14.4% / 1.44 / 6.9% | +1.9% / 0.26 / 15.0% | +2.7% / 0.15 / 13.0% | 9 | 7 | 2 of 2 |
| F3, cut from long run | +88.8% / 0.98 / 17.1% | +38.1% / 3.73 / 7.0% | −14.7% / −2.05 / 15.3% | +12.4% / 1.23 / 6.4% | +5.3% / 0.61 / 14.9% | +2.5% / 0.13 / 13.9% | 9 | 7 | 2 of 2 |

Notes.

- Cells are period return / Sharpe ratio / maximum drawdown. The rows are copied unchanged from the two scorecards of Section 3.1 (`tables/course_windows.md`, panels `separate` and `cut`), which also give F1.
- Each window started on its own: one QuantConnect backtest per window with USD 10 million in cash on the first day, the way the course runs a window. Cut from the continuous backtest: the same trading days taken from the long backtests (2010–2019 for the in-sample window, 2 January 2020 to 3 December 2026 for the other five).
- Course guidelines (not hard limits): maximum drawdown < 10%, drawdown duration < 4 months, Sharpe ≥ 0.6 and daily volatility < 1% in the in-sample and OOS A / B / C windows (16 items, 12 of them out of sample); period return > −15% in the two stress windows.
- Source: QuantConnect native backtests, project `R9 Sector` (40439778), run 2026-12-05; see `tables/course_windows.md`.
