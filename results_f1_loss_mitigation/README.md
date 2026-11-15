# F1 loss mitigation: execution record

Protocol: [test plan](../docs/24_f1_loss_mitigation_test_plan.md), branch `ethan-skill`,
protocol commit `776150dfee89278aab300360b25441a5557164f8`.
Project: [F1 Loss Mitigation](https://www.quantconnect.com/project/39419064).
Window B motivated the rules. All six course periods are already known; no blind
window was supplied. Do not use these results as confirmation on untouched dates.

## Reproduce or resume

The local record root in the Algorithmic Trading workspace is `research/f1-loss-mitigation`.
It holds the raw data files, release archives, payload, runner output, cloud source snapshots,
original API responses, logs, chart requests, chart series, and compile/backtest IDs.
The compact files here are snapshots of that record, with no account information or credentials.
Run from the configured workspace and set `REPO` to the absolute path of this checkout.

```sh
python3 "$REPO/code/f1_loss_mitigation/pull_alfred.py" research/f1-loss-mitigation/data/alfred
python3 "$REPO/code/f1_loss_mitigation/prepare_features.py" \
  research/f1-loss-mitigation/data research/f1-loss-mitigation/data/feature_payload.py
python3 "$REPO/code/f1_loss_mitigation/launch_stage.py" "$PWD" 39419064 bench
python3 "$REPO/code/f1_loss_mitigation/score_matrix.py" research/f1-loss-mitigation
```

The input paths for `prepare_features.py` also require official Cboe files
`cboe/{VIX,VIX3M,COR3M}.csv` from
[the index history feed](https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv)
and [LEAN's market-hours calendar](https://github.com/QuantConnect/Lean/blob/master/Data/market-hours/market-hours-database.json)
as `lean_market_hours.json`. Use the stored input hashes to identify the original values; new
downloads can include later observations and the live calendar can change.

Use `launch_stage.py ... prehistory` to export the F1 holdings-based correlation history
before running C1. Use `chart_to_features.py CHART OUTPUT --type c1` on the chart
under `runs/C1_HISTORY/c1_scout/`. For O2 and O3, run
`run_surface.py WORKSPACE PROJECT START END` on a narrow early and later probe first;
expand in non-overlapping segments only after each probe returns usable synchronized quotes.
Use `chart_to_features.py CHART [CHART ...] OUTPUT --type surface`, and rebuild the
feature module with `prepare_features.py ... --c1 CORRELATION_JSON --surface SURFACE_JSON`.
Archive the old module and audit before regenerating; each run verifies all source file hashes,
so if an input bundle changes, preserve earlier runs and evaluate a candidate only with a
consistent bundle. Run macro and C1, option signals, combinations, hedge comparisons, and
training-matched B4 comparisons in sequence. Never resume an ambiguous submission by
starting a duplicate; inspect the recorded cloud ID first.

## Frozen choices and coverage

- B0–B3 run the saved Round 6.3 engine, with only the IS date boundary changed to the
  validator's Jan 1, 2020 (a market holiday). Original equity handling and 10 bp fee
  model stay intact. B3 retains the original 50% SPY short and 0.5% annual borrow fee.
  In the overlay engine, window starts reset the 15-stock selection and portfolio; prior
  correlation history initializes only the indicator.
- M1–M3 are absolute changes in first-released rates or spread; M4 is a return. Changes
  compare values observable on two dates 20 F1 trading sessions apart. M5 uses the two
  latest consecutive reference months available. ALFRED dates refer to releases; the
  submission executes on the next equity session after the decision date. Daily last
  observations over 12 calendar days old and monthly observations over 75 days old are
  unavailable. No latest-vintage backfill. O1 and C2 use official daily closes on LEAN's
  equity calendar. COR3M history before its [July 2021 launch](https://ir.cboe.com/news/news-details/2021/Cboe-Announces-Launch-of-New-Cboe-3-Month-Implied-Correlation-Index-07-01-2021/default.aspx)
  does not enter the calculation.
- The 80th percentile uses strictly prior observations (at most 756 valid sessions and three
  calendar years, at least 252 valid observations). For a monthly signal, the last released
  signal stays in force while fresh, and contributes one value per decision session.
  A missing constituent makes its combination unknown. A missing value uses baseline exposure
  for exploratory runs; flagged periods cannot count as fully covered. The staged launcher skips
  known coverage below 80%. The timing tables in the feature audit are hypothetical action dates,
  not fill observations.
- C1 uses strict common 21-day daily return history and the cross term of portfolio variance
  divided by cross weights times stock volatilities. The selected basket uses the same monthly
  process as F1. Prehistory must come from observed selections and returns; the current basket
  is never retroactively used to fill the threshold.
- O2/O3 use near-close, same-minute SPXW bid and ask quotes, matched by expiry. Parity estimates
  the forward on paired near-ATM strikes. O2 interpolates total variance between expiries
  bracketing 30 days; O3 interpolates the normalized put slopes around 90% of the forward.
  Bad or missing curves are missing days. The O3 quantity is a risk-neutral option price
  measure and is not a realized crash frequency.
- B4 derives one constant stock multiplier per eligible overlay from the ratio of its
  realized IS stock exposure to B0's; no match from an uncovered IS window. Measure the
  realized difference again in each window. Retain the unscaled reference cap's trade band,
  and apply the candidate multiplier or a trigger change after it. TREND50 is the 50%
  version of the SPY 200-day rule for the X7 timing comparison; B2 keeps the original
  full cut. Compare A, C, and COVID upside as the candidate return divided by the same
  window's positive B0 return. Equal ratios need not imply equal exposure.
- The exact Round 5 volatility-triggered comparison is B5_VOL: near-90/80 three-month SPY
  put spreads, top-ups from the 15% cap reduction, and exits five days before expiration
  as in the saved Round 5 **implementation**. Its F1 adaptation reserves cash for premiums
  and replaces Round 5's V4.1 equity sleeve. B5 is a separate quarterly spread at the
  same planned annual gross long-premium budget as the monthly H95 puts (1.2% of NAV
  before contract granularity and notional limits; report actual spend, including short credits).
  Hedge variants use $0.65 per contract plus observed bid/ask and actual fills, 252-day
  F1-to-SPY beta, 0.5% borrow on short stock, a 2% premium cash reserve, and 6% annualized
  on temporary negative cash. Premia, fill credits, fees, delivered shares and open marks
  must reconcile before evaluating hedge outcomes. HD95 applies the approximate initial
  option delta to the F1 stock target at the next available equity close; report this lag.
  The Black delta, gamma, and theta for American SPY quotes are approximations.
- Validator metrics use the branch's course validator, including QuantConnect's Sharpe
  and calendar-month drawdown duration. The result capture retrieves both the default
  validator API chart and a higher-resolution series. The default API request can return
  binned values for short runs and miss the final close. Score the full chart only after
  confirming the terminal value against QuantConnect's end equity. The original API-chart
  scores are retained as a separate artifact. The validator groups by UTC date; charts
  can contain flat weekend entries. Its volatility can differ from the old report's
  volatility on the trading-session series. Round 6's BIL-relative Sharpe and session
  count underwater are for reconciliation only.

## Interpretation

Reconcile the rerun of B0–B3 before interpreting any overlay. The ready queue runs independent jobs on multiple nodes with `run_ready.py
WORKSPACE PROJECT --jobs 8`. A free slot takes the next test with usable inputs.
Correlation and option-price tests wait for their respective histories.
Conditional hedges wait for their triggering signal's window result, and
exposure-matched tests wait for the training result that sets their multiplier.
The workspace helper serializes uploads, compilation, and submission to the shared
project and then lets the submitted backtests execute concurrently. Existing run IDs
are resumed without submitting them again. An explicit capacity refusal leaves
the original run record in a waiting state and is safe to retry. A submission with
an unclear outcome still needs to be reconciled with QuantConnect first.
Availability, source hashes and submitted IDs do not establish performance.
FX, macro, realized-correlation, option-price, combined, and option P&L comparisons
without completed results are unverified. Paper trading was outside the research scope.

The snapshot shows both QuantConnect net profit (initial cash to terminal value)
and validator return (first daily close to final daily close). A trade or mark on
the first trading day can make the two differ even when the closing chart matches
the backtest's realized ending equity.

The optional `collect_selection.py` and `--selection-replay` path is an
unverified performance optimization. It uses each B0 window's dated selection
and recomputes 63-day dollar-volume weights at full precision, rejecting
departures from the saved selections. Use only after a neutral `B4_PARITY`
rerun matches the original book, fills, and curve. The normal staged runner uses
the original selection engine.
