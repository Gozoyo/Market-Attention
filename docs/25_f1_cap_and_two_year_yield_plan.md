# F1 follow-up: volatility caps and the two-year Treasury yield

Test whether a lower volatility cap paired with the two-year Treasury yield signal (M2) can get F1 from four passing windows to five or six. If no version passes more windows, measure how much closer it gets to the failed thresholds.

The 7% cap alone brought training drawdown to 9.91%, just below the 10% limit, but still missed the recovery-time and Sharpe requirements. M2 at the original 15% cap improved all five checks that original F1 missed, including turning two 2022 failures into passes. It also caused a new Sharpe failure in 2026. Pairing them tests whether the cap can control the size of losses while M2 improves the timing of stock exposure. [Prior results](../results_f1_loss_mitigation/findings.md)

## First round

Test each annualized volatility cap at **6%, 7%, 8%, 9%, 10%, 12%, and 15%**, once with M2 off and once with M2 on. This gives 14 versions. Use the saved 15%-cap F1, 7%-cap F1, and 15%-cap F1 with M2 as anchors after checking that the data, fees, dates and execution agree. Reusing all three leaves 11 versions and up to 66 new backtests. Previous Round 6.3 cap results can help reconcile the runs.

Keep the 15-stock selection, weighting, risk band, monthly rebalances, execution rules and fees unchanged. Each window starts with $10 million. When M2 triggers, cut the stock allocation produced by the cap in half and put the balance in BIL. For example, if the cap calls for 40% in stocks, hold 20% while the signal is active.

Use the same M2 rule as in the completed study. Measure the increase in the two-year yield across 20 equity sessions using ALFRED first-release observations. Trigger when the increase exceeds the 80th percentile of the prior history, using up to 756 observations with at least 252 required. Apply the existing availability rules and trade at the next equity session’s close. Hold baseline exposure when the signal is unavailable and report any gaps. Freeze one rule per version across all windows.

## What counts as better

| Window | Dates | Pass requirements |
|---|---|---|
| Training | Jan 1, 2015–Jan 1, 2020 | Drawdown < 10%, underwater < 4 months, Sharpe ≥ 0.60, daily volatility < 1% |
| A | Jan 1–Jul 1, 2024 | Same as training |
| B | Apr 1–Oct 1, 2022 | Same as training |
| C | May 1–Nov 1, 2026 | Same as training |
| COVID stress | Feb 1–Aug 1, 2020 | Return > −15% |
| Liberation Day stress | Jan 1–Jul 1, 2025 | Return > −15% |

Rank versions by the number of windows passing every applicable check. For ties, prefer fewer newly failed checks relative to original F1. Then prefer the smaller worst threshold gap, followed by the smaller sum of threshold gaps. Measure each gap as the amount by which a metric misses divided by its threshold’s magnitude, with zero for passing values. This puts percentages, months and Sharpe on a common scale. Show the raw misses alongside the ranking. Use returns only for the two stress thresholds. Mark windows without a valid result as unverified.

For each cap, compare M2 with its cap-only counterpart. Report which checks changed, stock exposure, turnover and fees. Pay particular attention to training recovery time, 2022 Sharpe, and whether Window C still passes. The target is six passing windows. Five is a clear improvement over F1’s four. If no variant reaches five, report the closest candidates and show any checks that got worse.

## One follow-up round if needed

If the best first-round version still misses a threshold, take up to two caps whose M2 version ranked highest. At each selected cap, test cutting stock exposure by **25%** or **75%** when M2 triggers, alongside the existing **50%** cut. Keep the yield threshold and the rest of F1 fixed. This adds at most four versions and 24 backtests. Stop after this round and report any remaining bottleneck, especially if none of the versions comes close to the training recovery limit.

The six course windows have already informed this study. Treat any improvement on them as a development result. Confirm a finalist on the course’s blind window or another genuinely untouched period if one becomes available. Save the validator scores, source and data hashes, and QuantConnect run IDs for every new backtest.
