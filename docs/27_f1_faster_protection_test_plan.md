# F1 faster protection test plan

## Objective

Test six variants across three established risk-management methods to determine how much drawdown protection each buys for its Sharpe and return cost.

Use original F1 on `ethan-skill` and the existing **F1 Loss Mitigation** QuantConnect project, **39419064**. Original F1 provides a consistent baseline for the 2022 problem examined in the prior hedge tests.

The provisional acceptance budget is an **absolute Sharpe reduction of at most 0.05**, alongside a target of **at least 20% less maximum drawdown**. These are proposed research thresholds. Report the full trade-off so smaller improvements remain visible.

## 1. Freeze the experiment

Keep F1's stock selection, weights, starting cash, and execution costs consistent with the saved tests. Use information available at the prior close and trade the next session. Reuse existing backtests where their implementation matches exactly.

| Method | Two variants | Position rule |
|---|---|---|
| Portfolio drawdown trigger | Trigger at **3%** or **5%** below F1's high | Cut the current stock allocation by **50%** and put proceeds in BIL |
| Faster volatility estimate | EWMA with **lambda = 0.94** or **0.85** | Replace the existing 21-day volatility estimate and retain the **15% annual volatility target** |
| Scheduled protective puts | Annual gross premium budgets of **1.2%** or **2.4% of NAV** | Buy a monthly tranche of roughly **90-day SPY puts, 5% out of the money** |

### Portfolio drawdown trigger

Calculate the signal from a continuously tracked original-F1 reference portfolio. Restore exposure after its drawdown falls below half the entry threshold for five consecutive sessions. This makes the recovery rule explicit and lets the signal recover even while the tested portfolio holds less stock.

### Faster volatility estimate

Estimate volatility from historical returns of the current F1 stock basket using only weights and data known at that time. Apply the exposure rule

$$
w_t = \min\left(1, \frac{15\%}{\widehat{\sigma}_{t,\mathrm{annual}}}\right).
$$

The two decay factors give the latest squared return weights of **6%** and **15%**. Test whether faster adjustment improves protection after transaction costs.

### Scheduled protective puts

Allocate one-twelfth of the annual budget to each monthly purchase. Cap outstanding notional at F1's estimated market exposure and retain the existing pre-expiry exit rule. Record bid–ask costs, commissions, unavailable quotes, unfilled trades, and remaining option value. The doubled budget tests whether the earlier weak result primarily reflected insufficient hedge size.

## 2. Evaluate every variant across the same periods

Run all six variants across the six existing course windows, giving **36 candidate/window comparisons**, with reuse of matching completed runs.

| Window | Dates | Purpose |
|---|---|---|
| In-sample | January 1, 2015–January 1, 2020 | Longer-term premium drag, turnover, and drawdown |
| Out-of-sample B | April 1–October 1, 2022 | Slow response and summer rebound |
| Out-of-sample A | January 1–July 1, 2024 | Participation in subsequent gains |
| Out-of-sample C | May 1–November 1, 2026 | Participation in subsequent gains |
| COVID stress | February 1–August 1, 2020 | Response to a sharper shock |
| 2025 stress | January 1–July 1, 2025 | Response to a sharper shock |

Preserve the existing backtests' date-boundary conventions when reproducing these windows.

These periods have already informed the research, so their results provide retrospective evidence. Freeze all six specifications before running them and record every result.

Then run one candidate per method continuously from **2015 through October 2026**, carrying positions and signal state across window boundaries. This checks whether starting each short backtest in cash changes the conclusions, especially for protection that would already have been held.

## 3. Measure speed, protection, and cost together

For each variant, report

- Sharpe, return, maximum drawdown, and longest time underwater.
- First defensive trade and drawdown already incurred at that point.
- Stock exposure and option delta throughout each selloff.
- Recovery participation, turnover, and total trading costs.
- For options, premiums paid, exit proceeds, ending value, and net hedge P&L.

For the strongest exposure-cutting candidates, add a constant-exposure comparison calibrated using training data. This measures how much their timing contributes beyond simply holding fewer stocks.

## 4. Choose the next step from the results

A candidate advances if it meets the proposed Sharpe budget and materially improves drawdown across multiple windows. Faster entry by itself earns no preference. Large increases in recovery time or losses during other stress periods count against it.

After the individual tests, consider a combination such as a small scheduled put position plus a drawdown-triggered exposure cut.

The immediate research deliverable is a comparison table and equity/drawdown plots showing how much protection each method buys for its Sharpe and return cost.

## References

- [Existing F1 loss mitigation test plan](24_f1_loss_mitigation_test_plan.md)
- [Existing F1 loss mitigation results](../results_f1_loss_mitigation/snapshot.md)
- [QuantConnect project](https://www.quantconnect.com/project/39419064)

This document records the proposed plan. The new experiments described here remain pending.

## Execution handoff and frozen implementation details

This section resolves the implementation choices above. Where a general statement above is ambiguous, use the explicit rule below.

### Status and authorization

As of this handoff, no new variants have been implemented and no new backtests for this plan have been submitted. Earlier messages announcing implementation were premature. Existing hedge results belong to the earlier study.

The user authorized implementing and executing this plan in project 39419064. Proceed through ordinary uploads, compilation, runtime repairs, result retrieval, and reporting using existing resources. Run cloud experiments sequentially. Follow applicable repository instructions and the QuantConnect skill. Respect collaboration locks and reconcile uncertain submissions before retrying.

The repository is `nrsdjjd-spec/math-585-final-en`, branch `ethan-skill`. The inspected source revision is `bd13fbb`. Check the actual checkout revision and local changes before editing. At handoff this local branch was 14 commits ahead of its recorded remote tracking ref. A different checkout may therefore need the local commits or equivalent files. This document alone does not transfer those commits.

The configured API workspace on the original computer is `/Users/Ethan/Documents/ChatGPT/Algorithmic Trading`. The branch checkout was `/private/tmp/math-585-results.h0cYVd`. These are independent paths. Run the configured API helper from its credential workspace and pass absolute source paths from the branch checkout. A branch checkout can also use the bundled helper with `QC_WORKSPACE` pointing to the configured workspace. Verify the helper's workspace resolution before using this alternative. Credentials must be loaded only through the shared transport. In Cloud, use the configured raw `QC_USER_ID` and `QC_API_TOKEN` environment variables.

An eight-file cloud backup exists on the original machine under `research/f1-faster-protection/project-backup/` in the API workspace. Recheck write permission and take a fresh backup before new cloud edits if this backup is unavailable or the cloud files have changed.

### Source and data inventory

Start from these repository-relative files:

- `qc/f1_loss_mitigation/overlay.py` contains F1, its daily decision routine, existing 21-day risk estimator, position sizing, and statistics.
- `qc/f1_loss_mitigation/benchmark.py` contains the original benchmark implementation.
- `qc/round6/factor_lib.py` contains factor calculations.
- `qc/f1_loss_mitigation/hedge_book.py`, `hedge_rules.py`, `option_surface.py`, and `signals.py` contain existing option execution and signals.
- `code/f1_loss_mitigation/run_matrix.py` demonstrates stable-helper submission, source verification, charts, logs, and resumable run records.
- `results_f1_loss_mitigation/ledger.json`, `validator_reports.json`, and `snapshot.md` contain previous IDs and results.
- `.agents/skills/quantconnect-research/SKILL.md` and its workflow reference describe the bundled API helpers.

The original computer also has full run artifacts under `research/f1-loss-mitigation/runs/` and feature payloads under `research/f1-loss-mitigation/data/` in the API workspace. These may be absent in another checkout. Retrieve missing baseline results/charts by the IDs in the ledger. Retrieve `feature_payload.py` from the confirmed project's file backup if required. Existing macro features are dependencies of the shared overlay but these six new variants do not use macro flags. Make the new variants work without unrelated macro data when practical, while preserving existing callers.

Use the original F1 run specification `F1|dv=0.5,gpa=0.25,accr=0.25|p50_k15_b30_cap20@IS`, changing only the window suffix. Keep the original 15% volatility target, 10-percentage-point allocation rebalance band, stock selection, fees of 10 basis points per side, BIL handling, and starting cash of $10 million. Read and document the existing fill and slippage models. Any execution-model correction requires equivalent baseline reruns.

### Candidate identifiers and exact rules

Use `DD3`, `DD5`, `EW94`, `EW85`, `PUT12`, and `PUT24` in parameters and output folders.

**Drawdown.** Use the original F1 baseline equity path after costs, generated independently on the same window, as the reference. A dated cached reference is acceptable when each decision reads only completed prior sessions. Record its source hash and backtest ID. Generate the baseline first for any missing window. Never derive the reference from the reduced-exposure candidate itself.

Initialize the reference high-water mark at $10 million at the window start. Update it at every completed trading close and never reset it within the run. Drawdown is `1 - reference_equity / reference_high_water`. Enter the defensive state at drawdown greater than or equal to 0.03 or 0.05. While defensive, target half the allocation that the existing F1 cap and band would otherwise deploy. Restore full capped exposure after five consecutive reference closes strictly below half the entry threshold. Reset that recovery counter whenever the condition fails. State changes force a rebalance, even inside the ordinary band. Evaluate once per session using the prior close and submit stock trades under the existing next-session close convention.

Each short-window run starts with cash, an untriggered state, and a fresh reference high-water mark. The continuous run starts once in 2015 and carries the reference peak and defensive state throughout. Both designs are intentional.

**EWMA.** At each daily decision, retrieve 253 completed adjusted daily prices for the current F1 stock basket and align columns explicitly with its current weights. Use the prior-close information boundary enforced by `past_history`. Compute 252 basket returns `r_i = sum_j weight_j * (price_ij / price_(i-1)j - 1)`. The historical basket uses weights known at the current decision. It is a risk estimate for current holdings.

Initialize variance from the mean of the first 21 squared basket returns, then apply `v_i = lambda * v_(i-1) + (1-lambda) * r_i^2` over the remaining returns in chronological order. Assume zero mean, with no sample-variance correction. Annual volatility is `sqrt(252 * v_last)`. Recompute from the rolling 252-return window each day. Use lambda 0.94 and 0.85. Apply the existing 15% target and rebalance band. With zero variance use a cap of 1. With incomplete, nonfinite, or invalid prices, retain the prior target and record the gap. Initial holdings remain cash until inputs are adequate. Historical observations warm the estimate without pre-start trading.

**Puts.** Use the existing H95 monthly structure. On the first trading session of each month, select the listed put expiry nearest 90 calendar days within 55–125 days, breaking expiry ties toward the earlier date. Select the strike nearest 95% of observable spot, retaining the existing maximum 2-percentage-point strike deviation. Keep the existing 15:35 quote-checked entry and exit process, option fee of $0.65 per contract, multiplier of 100, and exit attempts within five calendar days of expiry. Explicitly record delayed exits, expiration, exercise, assignment, and delivery cleanup.

Set annual gross premium budget `b` to 0.012 or 0.024. Per-entry allowance is the smaller of `b * current_NAV / 12` and `max(0, b * current_NAV - year_to_date_gross_entry_spend)`. Spend includes long premium and entry commission. Exit receipts do not replenish it. Preserve the existing beta estimate from 252 prior daily returns. Cap total outstanding long-put notional at positive beta times the current capped equity allocation times NAV. Existing contracts reduce new capacity. Round purchases down to whole contracts, enforce actual cash affordability, and record any reduction or skipped entry. Record the annual budget's current-NAV convention, which can shrink after losses. Each short window starts without options. Continuous runs carry positions across evaluation boundaries. Keep the existing cash reserve convention in both put variants and report binding cash constraints.

### Baseline and metric reconciliation

Reuse H95 as PUT12 only after confirming exact source, parameters, sizing, dates, and execution conventions. Otherwise rerun it. Existing IS IDs include B0 `b276d96d93ba5be176790464dbc13ba0` and H95 `c19d41372b01f2f7d5974c72df6d6490`. Existing 2022 IDs include B0 `6e1a7097e8513906c344bf65a3019d62` and H95 `7572ff4b9d5adab5c151dc7e5bbe815d`. Use the ledger for the remaining windows.

Earlier reports used differing chart samples and Sharpe conventions. Reconcile this before ranking candidates. Use one settled portfolio value per NYSE trading session, aligned to the economic session represented by the mark. Daily equities may be posted at the following midnight in option runs. Do not treat calendar-day duplicates as trading observations. Include initial cash in return and drawdown calculations.

For the primary comparable Sharpe, use daily portfolio returns less matched daily BIL total returns, annualized as `sqrt(252) * mean(excess) / std(excess, ddof=1)`. Use the same dates for all candidates and baselines. Report QuantConnect Sharpe separately. Apply the 0.05 budget to the consistently recomputed primary measure. Record this convention before evaluating new results. Compute drawdown from each portfolio's own peak, duration in calendar days and days/30.4375, and flag unrecovered drawdowns censored by the window end. Report return, annualized return, daily volatility, average equity exposure, costs, and turnover alongside it.

### Selection and remaining runs

For each candidate and each of IS/A/B/C, report the Sharpe difference from B0, relative maximum-drawdown reduction, and duration change. A provisional advancing candidate must have Sharpe loss no larger than 0.05 in each of those four windows, reduce maximum drawdown by at least 20% in at least two including IS, and avoid worsening maximum drawdown or longest duration by more than 10% in any of the six windows. Stress return must also exceed −15% in both stress windows. Report every failed criterion. These conservative screening criteria are researcher-chosen assumptions, not user-approved investment constraints.

Select one candidate per family for continuous diagnostics using IS alone. Prefer candidates within the IS Sharpe budget, then smaller IS drawdown, then shorter duration, then higher Sharpe, then the less reactive/lower-budget setting. If neither qualifies, choose by that same order and label it a diagnostic selection with a failed budget. Run B0 and those three selections using `@all`, January 1, 2015 through October 31, 2026. These are four continuous runs with state carried across all intermediate boundaries.

For the selected drawdown and EWMA candidates, add two constant-exposure control series across all six windows. Fix each control multiplier to candidate mean IS equity exposure divided by B0 mean IS exposure, bounded to [0,1]. Apply that multiplier to the original F1 capped target and hold residual funds in BIL using the existing B4 implementation. Calibrate once in IS and freeze for all other periods. This adds 12 candidate/window comparisons. The initial scope is therefore 36 main comparisons, four continuous comparisons, and 12 exposure-control comparisons, plus any baseline retrievals or reruns needed for consistent evaluation. Reuse only verified identical work.

Combinations are optional subsequent research and are outside the completion requirement for this plan.

### Execution and completion checklist

1. Verify checkout, relevant files, project access, and backup. Create `research/f1-faster-protection/` in the configured workspace for source snapshots, inputs, manifests, and run directories.
2. Extend existing strategy logic and runner with the six candidates. Keep shared helpers compatible with prior callers. Freeze candidate parameters and metric conventions in a manifest before submitting.
3. Check the new decision rules with small deterministic examples, including five-day recovery, one-session signal lag, EWMA weighting, premium caps, and missing quotes. Compile in QuantConnect and repair failures.
4. Reuse the stable `qc_backtest.py` CLI for cloud operations. Typical command shape is `python3 scripts/qc_backtest.py run 39419064 ABSOLUTE_SOURCE --name BACKTEST_NAME --run-dir ABSOLUTE_RUN_DIRECTORY --parameters JSON_OBJECT`, with `--extra-source` for every imported project module. In a checkout with bundled helpers, use its actual helper path. Inspect `--help` before constructing commands. Upload all required modules and verify their hashes.
5. Submit sequentially and save compile/backtest IDs immediately. For pending work use `qc_backtest.py wait 39419064 BACKTEST_ID --output RESULT_PATH`. On a timed-out mutation, inspect cloud state before retrying. Use bounded polling and keep the user informed. Do not end the task merely because a run is still pending.
6. Retrieve full equity charts, exposure charts, diagnostic logs, and option trades through the existing helpers and runner. Save source/configuration hashes, names, IDs, statuses, errors, and reuse provenance in a ledger. Inspect actual trading activity and execution failures before scoring results.
7. Complete the main comparisons, continuous runs, and exposure controls. Produce a Markdown report, machine-readable metrics and run ledger, equity/drawdown plots, and a 2022 timeline containing trigger dates, loss before action, exposure, option delta, and recovery trades. Report sensitivity to costs and any unresolved data gaps as limitations rather than inventing values.
8. Put the implementation, reproducible orchestration, report, and compact results in the branch checkout. Keep large raw artifacts in the configured research directory and document how another environment retrieves them. Link the QuantConnect project and list exact backtest names and IDs. Never fabricate private backtest URLs or change visibility.

A completed handoff execution has all six variants implemented, completed and audited comparison runs, three continuous candidate runs plus baseline, exposure controls, and the report. Failed hypotheses are valid outcomes. Unsubmitted, pending, or runtime-failed tests are outstanding work.
