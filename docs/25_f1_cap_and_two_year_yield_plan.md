# F1 follow-up: adapt the Treasury signal and volatility cap

Use each completed round to choose the next experiments. The goal is to get F1 from four passing course windows to five or six, or to reduce the remaining misses if no version passes more windows. Improve the two-year Treasury yield signal (M2) as well as its volatility cap.

The 7% cap alone brought training drawdown to 9.91%, just below the 10% limit, but still missed the recovery-time and Sharpe requirements. M2 at the original 15% cap improved all five checks that original F1 missed, including turning two 2022 failures into passes. It also caused a new Sharpe failure in 2026. These results make M2 the starting signal for this objective. They leave open whether its warning comes too late, cuts stock holdings too much, or stays cautious through recoveries. [Prior results](../results_f1_loss_mitigation/findings.md)

This revision replaces the full cap sweep and fixed follow-up with a small opening round, two rounds chosen from the results, and final robustness checks. This is a plan revision. No new backtests have been submitted for it.

## Starting rules

Keep the 15-stock selection, weighting, risk band, monthly rebalances, execution rules and fees unchanged. Each window starts with $10 million. Start with the existing M2 action, which cuts the stock allocation produced by the cap in half and puts the balance in BIL. If the cap calls for 40% in stocks, hold 20% while the signal is active.

The original M2 measures the increase in the two-year yield across 20 equity sessions using ALFRED first-release observations. It triggers above the 80th percentile of strictly prior history, using up to 756 observations within the preceding three years, with at least 252 required. Preserve the existing publication-availability rules and trade at the next equity session’s close. Hold baseline exposure when the signal is unavailable and report gaps.

For every proposed change, freeze the rule and parameters before submitting its tests. Use the same rule in every window. The research adapts between rounds. During a backtest, trading decisions use only information available at the time.

## What counts as better

| Window | Dates | Pass requirements |
|---|---|---|
| Training | Jan 1, 2015–Jan 1, 2020 | Drawdown < 10%, underwater < 4 months, Sharpe ≥ 0.60, daily volatility < 1% |
| A | Jan 1–Jul 1, 2024 | Same as training |
| B | Apr 1–Oct 1, 2022 | Same as training |
| C | May 1–Nov 1, 2026 | Same as training |
| COVID stress | Feb 1–Aug 1, 2020 | Return > −15% |
| Liberation Day stress | Jan 1–Jul 1, 2025 | Return > −15% |

Rank complete, valid versions in this order.

1. More windows passing every applicable check.
2. Smaller worst normalized threshold miss across all required performance checks.
3. Smaller sum of those misses.
4. Fewer failed checks, then the simpler rule if still tied.

For an upper limit, the normalized miss is `max(0, (value - limit) / abs(limit))`. For a lower limit, it is `max(0, (limit - value) / abs(limit))`. Calculate these from unrounded values and show the raw metrics alongside them. Apply the validator's strict inequalities separately, so exactly 10% drawdown still fails even though its distance from the boundary is zero. Starting cash, coverage and identical strategy rules are validity checks. A missing or invalid result cannot be ranked as a pass.

This ranking allows lower raw returns and trade-offs between individual checks when overall validation improves. Newly failed checks enter the score and remain visible. Raw return affects the score through the stress thresholds. Keep the original F1 comparison and the five originally failed checks visible throughout, with particular attention to training recovery time, 2022 Sharpe and the new 2026 Sharpe failure.

## Reuse the group's completed work first

The repository already records **36 completed cap-only backtests at 6%, 7%, 8%, 9%, 10% and 12%, covering all six course windows at each cap**. The Round 6.3 ledger also records a 15% run for Window C. Our completed B0 series supplies all six 15% windows, B1 supplies all six 7% windows, and M2 supplies all six windows at 15%. [Round 6.3 results](22_round63_attempt.md#3-variant-one-a-lower-volatility-cap) · [Original run IDs](../results_round6_3/backtests.md) · [Prior-test inventory](../results_f1_cap_yield_adaptive/prior_test_inventory.json)

| Cap | Cap-only work already recorded | M2 plus this cap in the inspected ledgers |
|---|---|---|
| 6% | All six windows, Round 6.3 | No completed run found |
| 7% | All six windows, Round 6.3 and B1 | No completed run found |
| 8% | All six windows, Round 6.3 | No completed run found |
| 9% | All six windows, Round 6.3 | No completed run found |
| 10% | All six windows, Round 6.3 | No completed run found |
| 12% | All six windows, Round 6.3 | No completed run found |
| 15% | All six windows, B0, plus prior Round 6/6.3 evidence | All six windows, M2 |

Before queuing any opening or adaptive round, check the repository's ledgers, saved parameters and source snapshots against each proposed version and window. Match the stock-selection and weighting rules, cap, signal and its settings, dates, cash, data availability, fees and execution. Record the matching project/backtest IDs and classify each proposed run as reusable, previously run but needing result recovery or reconciliation, or genuinely new. Apply the same check to altered signal rules and signal combinations. A missing local result file does not make a recorded backtest new.

Reuse matching results. Recover saved equity curves and statistics where possible and score them consistently. The Round 6.3 report uses Sharpe in excess of BIL, while this study uses QuantConnect's Sharpe statistic. Its displayed pass counts therefore cannot be copied directly into this leaderboard. Preserve the historical values and label any unreconciled scores. Re-scoring or reading an existing run takes precedence over rerunning it. A necessary reproduction must identify the exact missing evidence or implementation difference and be counted separately from new research.

The planned cap-only sweep is removed from the new-job queue. Earlier Round 5 volatility-target studies also exist, but their Version 4.1 or combined-sleeve construction must be checked before treating them as equivalent F1 runs.

## Opening round

Start with annualized volatility caps of **7%, 10% and 15%**, each with M2 on and off. These six versions provide a low, middle and original-cap comparison. Reuse the cap-only runs and the saved 15%-cap M2. The new experiments are **7% plus M2 and 10% plus M2**, for **12 new backtests** across six windows. Carry forward the other completed cap-only results as context. Reproduction runs, if necessary after the checks above, count against the overall budget.

For each cap, compare the signal with its cap-only counterpart. Record the six-window scores, stock exposure, time spent defensive, warning transitions, turnover and fees. Examine the warning and trade dates alongside drawdowns and recoveries. Use subsequent returns only to diagnose historical behavior, never as an input to trades.

## Feedback loop

After each complete round, retain the overall leader and, if useful, one alternate with a different strength. Diagnose the remaining failures and write the next round's hypotheses before running it. Choose up to four new versions per round, for at most two adaptive rounds. Every ranked version must complete all six windows.

| What the results suggest | Next experiment to consider |
|---|---|
| Losses build before M2 cuts holdings | Measure yield changes over 10 sessions, or lower the warning threshold to the 70th percentile |
| Short-lived yield moves cause costly exits | Measure changes over 40 sessions, raise the threshold to the 90th percentile, or require two consecutive warning sessions |
| The warning helps, but stocks are cut too much or too little | Change the cut from 50% to 25% or 75% of the capped allocation |
| Holdings stay low through rebounds | Restore normal holdings when the 5-session yield change becomes nonpositive, as an additional exit from the defensive state |
| Frequent switches add costs | Require the yield change to fall below a threshold 10 percentile points below the entry threshold before restoring holdings |
| Yield warnings hurt while stock prices remain strong | Require both M2 and SPY below its existing 50-session moving average before cutting holdings |
| The signal improves timing, but risk remains too high or returns too weak | Test a nearby cap, within 6%–15%, in steps of one percentage point |

These are candidate directions. Select those supported by the latest evidence and the remaining budget. Test changes individually against their parent where practical. Combine changes only after their separate tests show why the combination is worth trying. Reserve at least one proposal in each adaptive round for signal logic, so the work continues to test the warning itself. Use the existing cap-only comparison whenever available. A genuinely untested cap requires a new cap-only comparison, which also consumes the budget.

Entry thresholds use strictly prior history and retain the original history length and minimum coverage. A longer or shorter yield-change horizon requires rebuilding that feature from the dated first-release observations. The existing 20-session flags cannot stand in for another horizon. Apply the same availability rules to the faster exit and SPY confirmation. State-dependent rules start from a documented state and use only prior observations for warmup.

Record each decision with its parent version, observed problem, exact parameter change, expected benefit, possible cost, and the result that would count against the hypothesis. After the round, record whether the evidence supported it. Keep unsuccessful variants in the ledger. A near-miss may remain a research parent when it offers a plausible route to an additional passing window, while the best completed version stays on the scoreboard.

## Final checks and stopping rules

Reserve four complete versions, or **24 backtests**, for final checks. For up to two finalists, include a constant allocation reduction calibrated to the finalist's average training exposure and frozen across the other windows. Use the remaining slots for nearby cap or signal settings. Reuse compatible controls when available. Report realized exposure in every window because a training match does not ensure matching exposure elsewhere.

Use the nearby settings to assess whether the improvement persists around the selected parameters. A version that passes only at one narrow setting remains fragile. Examine results across calendar years and warning episodes using the saved daily equity and signal records. This is a stability check on already used data.

Stop proposing exploratory variants when a version passes all six windows, both adaptive rounds have finished, or the budget is exhausted. Complete the reserved final checks before concluding. If all six still do not pass, report the best completed candidate, the exact remaining misses and which proposed fixes failed. Passing six historical windows does not establish the separate blind-period or live-paper-trading requirements.

## Budget and execution

| Stage | New versions, each covering six windows | New backtests |
|---|---:|---:|
| Opening round, reusing cap-only runs and 15%-cap M2 | 2 | 12 |
| Two adaptive rounds, up to four versions each | 8 | 48 |
| Final controls and nearby settings | 4 | 24 |
| Planned maximum with existing results reused | 14 | 84 |
| Reserve for a documented necessary reproduction or missing comparison | Up to 1 | Up to 6 |
| Hard maximum | 15 | 90 |

Keep a hard budget of **90 new completed backtests** for this phase. Additional reproduction or control work beyond the six-run reserve reduces the adaptive allocation. Record failed attempts and repairs separately. They never count as successful evaluations. Unused slots can move between stages while preserving the final-check reserve. Do not fill spare capacity with repeats of the group's completed experiments.

Use **F1 Loss Mitigation (39419064)** and up to **eight simultaneous backtests** on existing available resources. Run independent jobs within a round in parallel. Next-round selection waits for the results it depends on. Poll in bounded calls, check for errors at least every five minutes, reconcile timed-out submissions before retrying, and continue routine repairs within the authorized project.

Before execution, extend the existing runner and test viewer to accept the new signal parameters and round-specific queues. The current fixed matrix runner alone does not implement this feedback loop. Keep a visible list of planned, running, completed and skipped tests with the reason for each addition. Save this phase under a separate `research/f1-cap-yield-adaptive/` record, preserving the completed study. Save source and data hashes, parameters, parent IDs, compile and backtest IDs, validator reports and round decisions.

All six course windows have already informed the research, and adaptive selection increases the risk of fitting their particular history. Label improvements as development results. Freeze the finalist before evaluating a genuinely untouched period if one becomes available, and report that result even if it fails. Further revisions after viewing that period would make it part of development too.
