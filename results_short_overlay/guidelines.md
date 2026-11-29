# F1.5 and its benchmarks on the course windows

The dates and thresholds match the [Round 6.3 guideline report](../docs/22_round63_attempt.md#1-the-course-guidelines). The five cases are the leaders from the [F1.5 research report](../docs/23_us_stock_factors_and_short_overlay.md#results-at-a-glance).

- Each overlay replay starts at $10 million and resets the top-level allocation at the first session's close. The long and short equity curves come from continuous QuantConnect runs and carry their existing holdings history. The replay applies the same rules and parameters in every window, with no stop-loss.
- The overlay evidence covers A, B, C, and both stress windows. QuantConnect's [U.S. equities short-availability dataset](https://www.quantconnect.com/docs/v2/writing-algorithms/datasets/quantconnect/us-equities-short-availability) starts in January 2018. The 2018–2019 replay is shown separately for context.
- The standalone F1 results below are archived, independently started QuantConnect backtests as reported in Round 6.3. The archived projects are inaccessible with the currently configured credentials. Sharpe here uses the historical report's BIL convention for standalone F1 and the same BIL convention for the overlays. The guideline checker calls for native QuantConnect Sharpe. The overlay rows are screening results from a sleeve replay, with exact native Sharpe and shared-account execution still unverified.
- Blind out-of-sample dates and live paper-trading duration are unscored. The reported standalone configurations each used $10 million and consistent parameters across windows. Their archived source hashes could not be verified.

## Out-of-sample overlay checks

Each row shows the window return followed by maximum drawdown, longest drawdown in calendar months, Sharpe above BIL, and daily volatility. **Bold** marks a threshold miss. The thresholds are drawdown <10%, duration <4 months, Sharpe ≥0.60, and daily volatility <1%.

| Overlay | Window | Return | Max drawdown | Duration | Sharpe | Daily vol |
|---|---|---:|---:|---:|---:|---:|
| F1.5 | A, Jan–Jul 2024 | +11.31% | 3.82% | 1.55 | 2.017 | 0.52% |
| F1.5 | B, Apr–Oct 2022 | -4.51% | 4.57% | **5.87** | **-2.129** | 0.30% |
| F1.5 | C, May–Nov 2026 | +4.02% | 4.60% | 3.60 | **0.584** | 0.49% |
| Highest-return mix | A, Jan–Jul 2024 | +17.71% | 6.36% | 1.42 | 2.320 | 0.77% |
| Highest-return mix | B, Apr–Oct 2022 | -5.42% | 7.17% | **5.87** | **-1.468** | 0.51% |
| Highest-return mix | C, May–Nov 2026 | +7.72% | 5.50% | 2.52 | 0.960 | 0.78% |
| Lowest-drawdown mix | A, Jan–Jul 2024 | +6.87% | 0.92% | 0.83 | 1.789 | 0.29% |
| Lowest-drawdown mix | B, Apr–Oct 2022 | -0.83% | 1.66% | **4.60** | **-0.657** | 0.25% |
| Lowest-drawdown mix | C, May–Nov 2026 | +2.69% | 1.40% | 2.48 | **0.407** | 0.28% |

The highest-return mix passed **10 of 12** available risk checks. F1.5 and the lowest-drawdown mix each passed **9 of 12**. All three missed the Sharpe and recovery-duration thresholds in 2022. In C, F1.5 came within 0.016 of the Sharpe threshold.

## Stress windows and partial training results

The stress rule is a period return above −15%. The training column starts in January 2018 and carries no training-window pass/fail.

| Overlay | Feb–Aug 2020 | Jan–Jul 2025 | 2018–2019 return | 2018–2019 drawdown | 2018–2019 Sharpe |
|---|---:|---:|---:|---:|---:|
| F1.5 | +9.04% | +1.51% | +15.12% | 4.67% | 0.895 |
| Highest-return mix | +3.32% | -0.95% | +12.27% | 12.31% | 0.434 |
| Lowest-drawdown mix | +1.84% | -0.35% | +6.99% | 3.25% | 0.387 |

## Standalone F1, archived report

Period return / Sharpe / maximum drawdown / longest drawdown in months / daily volatility. Bold values miss the corresponding market-window threshold.

| Window | F1 long only, 15% target | F1 long only, 7% target |
|---|---|---|
| Training, 2015–2019 | +118.7% / 1.09 / **19.0%** / **14.0** / 0.92% | +47.4% / 0.89 / 9.9% / **14.7** / 0.52% |
| A, Jan–Jul 2024 | +23.8% / 2.37 / 9.3% / 2.6 / **1.04%** | +13.0% / 2.60 / 3.4% / 1.1 / 0.48% |
| B, Apr–Oct 2022 | −12.1% / **−1.72** / **13.0%** / **5.9** / 0.95% | −5.6% / **−1.78** / 5.9% / **5.9** / 0.43% |
| C, May–Nov 2026 | +10.7% / 1.05 / 7.9% / 2.4 / **1.07%** | +5.2% / 0.86 / 3.6% / 2.5 / 0.50% |
| COVID stress return | +11.0% | +4.9% |
| Liberation Day stress return | +3.8% | +2.9% |

The archived risk-check counts were **9 of 16** for 15%-target F1 and **13 of 16** for 7%-target F1. Both passed both stress returns. Across the available overlay and standalone evidence, April–October 2022 remains the common weak window.

[Overlay metrics and rule outcomes](../research/ethan2/combined_book/runs/guideline_windows.json) · [Window replay code](../research/ethan2/combined_book/guideline_windows.py) · [Published F1 source results](../docs/22_round63_attempt.md#2-f1-as-it-is).
