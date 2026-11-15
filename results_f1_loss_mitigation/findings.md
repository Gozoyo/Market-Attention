# F1 loss mitigation findings

The study finished 196 course backtests and 24 data checks in project 39419064. The result ledger records all 220 backtest IDs.

By the number of windows that passed every applicable validator check, the best result was four of six. Original F1 already passed four. B2, C1, and TREND50 tied it on the number of passing windows and each passed 12 of the 16 individual risk checks, versus 11 for F1. All four passed A, C, and both stress tests. All four failed the training and 2022 windows. Every complete variant missed at least one validator requirement.

B3 came closest to passing 2022. Its only miss there was a Sharpe ratio of 0.531 against the required 0.600. It passed three of the six windows overall. M2 also passed three. It had the smallest 2022 loss among the individual warning signals, but its Sharpe fell short in both 2022 and 2026. The 2022 window motivated the study, so those comparisons are diagnostic.

## Progress toward the failed thresholds

M2 moved all five checks that F1 failed closer to their thresholds. It improved the training drawdown from 19.02% to 16.50% and the training drawdown duration from 14.03 to 8.39 months. In 2022, it brought drawdown from 12.97% to 6.42% and duration from 5.90 to 3.81 months, which both passed. Its 2022 Sharpe improved from −1.382 to −0.756 against a threshold of 0.600. The trade-off was a new failure in 2026, where Sharpe fell from 0.884 to 0.416.

Among the variants that kept every check F1 already passed, the VIX ratio (O1) made the largest reduction in training drawdown, from 19.02% to 12.94%. It shortened the training drawdown to 8.90 months. Both training measures still missed their thresholds, and the 2022 Sharpe worsened to −1.519. The downside-skew strategy (O2) also shortened training drawdown to 8.90 months and reduced the depth to 14.96%. Its 2022 results were unchanged. The option signals contain some missing sessions, which used baseline exposure as specified.


| Rule | Training return | 2022 return | 2022 worst drop | 2026 return |
|---|---:|---:|---:|---:|
| Original F1 (B0) | +118.65% | −12.05% | 12.97% | +10.76% |
| Lower risk cap (B1) | +47.38% | −5.46% | 5.92% | +5.33% |
| Step aside below the SPY trend line (B2) | +73.61% | −2.59% | 4.19% | +10.76% |
| Lower cap with a conditional SPY short (B3) | +25.81% | +3.18% | 4.05% | +5.33% |
| Two-year yield signal (M2) | +73.93% | −3.69% | 6.42% | +5.77% |
| Fixed cut matched to M2’s training exposure (B4_M2) | +100.19% | −10.48% | 11.30% | +9.72% |
| Correlation across F1 stocks (C1) | +86.38% | −8.59% | 9.55% | +10.76% |
| Scheduled put spread (B5) | +109.42% | −11.67% | 12.50% | +10.42% |
| Staggered protective puts (H95) | +108.43% | −11.67% | 12.51% | +10.18% |

Returns use the validator’s first and last daily equity marks. QuantConnect also reports profit from initial cash in the [complete results](snapshot.md). All runs used the established F1 stock selection and starting cash. The hedge benchmarks used their specified exposures and premiums.

M2’s training stock exposure averaged 74.5%, close to its matching benchmark. M2 earned 26.3 percentage points less in that window. In 2022, M2 held 23.7% in stocks on average and its benchmark held 30.9%. M2’s better 2022 result combines a lower realized stock exposure and changes in when it held those stocks. The training match alone cannot separate those effects.

Combining signals did little for 2022. The joint real-yield and credit signal lost 11.33%. Requiring an elevated VIX ratio as well increased the loss to 12.92%. The individual stock-correlation signal lowered the 2022 worst drop by 3.42 percentage points. It showed little improvement versus its matched benchmark beyond that window. The individual VIX-ratio signal reduced the training worst drop to 12.94%, versus 17.47% for its training-exposure-matched benchmark, at a cost of 10.5 percentage points of training return.

The scheduled spread and staggered puts each improved the 2022 return by about 0.4 percentage points versus original F1 at almost the same average stock exposure. The staggered puts reduced the training worst drop to 17.91%, versus 18.82% for the spread, and gave up about one additional point of training return. Actual fills, premiums and costs are recorded in the validator report. The separate reproduction of the volatility-triggered put spread used much higher stock exposure, and in some windows available cash prevented planned top-ups. Its returns describe that implementation as a whole.

Twenty tests were skipped for inadequate coverage and six conditional put tests were skipped because the signals fired fewer than five times or were unverified. Most of the coverage gaps involved European gas, the dollar signal’s early history, and implied market correlation. Six course windows had enough observed SPXW quote data to run each option-price signal, with missing sessions noted in the audit. Five signals had sufficient training coverage to build fixed-exposure matches. Other comparisons at matched exposure remain unverified. The study has no untouched validation window.

[Course metrics and fill diagnostics](validator_reports.json) · [Run names and QuantConnect IDs](ledger.json) · [Skipped tests](test_outcomes.json) · [QuantConnect project](https://www.quantconnect.com/project/39419064)
