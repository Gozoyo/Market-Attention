# Round 4 protocol: most-traded large caps + per-stock trend switch + portfolio risk control

Written on 2026-11-02, before running any Round 4 training-period grid.

Before this, the Round 4 code had only run 6 debugging configurations in the training period, to check the code. The results were logged in the trial ledger and were not used for design.

Before finalizing, three things were changed after checking against the literature, all to the original papers' defaults:
- The multi-horizon vote uses 1, 3 and 12 months (Hurst, Ooi & Pedersen 2017). The draft used 1, 3, 6 and 12 months.
- The rank buffer uses "sold only after dropping out of the top 2n" (the 10%/20% rule of Novy-Marx & Velikov). The draft used the top 1.5n.
- The probability of backtest overfitting uses a 16-block split (as Bailey et al. 2017 recommend). The draft used 10 blocks.

## Hard constraints for this round

1. **Parameters may be set only from the 2015-01-01 to 2020-01-01 training period.**
   - Data from 2014 is borrowed as warm-up, only to compute indicators (the longest lookback is 252 trading days).
   - Data from 2020 onward plays no part in any selection, and is not used to test "the parameter selection method" either.
   - All internal validation is done within the training period: a first-half vs second-half comparison and combinatorially symmetric cross-validation (CSCV).
2. **The universe is selected by dollar volume, and does not have to be "mega-caps".** The most-traded stocks are themselves the bet.
3. **Hold at least 15 stocks.** It is no longer the fixed 10. 10 stocks serve only as a control and take no part in selection.
4. **The per-stock switch must be refined**, compared through extensive backtests and informed by existing theory.
5. **No leverage.**

Course requirements (2026-11-01 grading rubric):
- Risk control must be explicit. The rubric names stop-losses, drawdown limits, single-day loss limits and VaR limits.
- Guidelines for each window: max drawdown < 10%, drawdown duration < 4 months, Sharpe ≥ 1.0, daily volatility < 3%.
- All windows use the same set of parameters.

So risk control is required at the portfolio layer.

## Strategy skeleton (the parts not tuned)

- **Universe.** On the last trading day of each month, among that day's S&P 500 constituents (listed for at least 252 trading days), rank by average dollar volume over the past 63 trading days.
  - Each issuer takes only one slot: GOOG/GOOGL, FOX/FOXA, NWS/NWSA, UA/UAA, CMCSA/CMCSK. Keep the class with the higher dollar volume.
  - 63 days carries over from Round 3 and is not tuned further.
- **Execution.** Signal at the close of day t, fill at the close of day t+1, cost 10 bp one-way.
- **Cash.** Accrues interest daily at the 1-month T-bill rate (Ken French monthly RF, split geometrically by trading day), equivalent to a government money market fund with no fees deducted.
- **Sharpe.** Always computed from "daily return minus T-bill".

## Training-period grid (8 dimensions, full factorial)

| Dimension | Values | Basis |
|---|---|---|
| Number of holdings n | 15, 20, 25, 30 (10 as a control) | The universe should be wider |
| Weights | Equal weight; square root of dollar volume; dollar volume (per-stock cap 3/n); inverse volatility | Should higher dollar volume mean a higher weight? |
| Rank buffer | None; replaced only after dropping out of the top 2n (for example, with n = 20, sold only after dropping out of the top 40) | The 10%/20% rule of Novy-Marx & Velikov (2016) |
| Per-stock switch | 10 types (see the table below), plus "no switch" as a control | Time-series momentum literature |
| Switch check frequency | Monthly; every two weeks (recompute the switch only, do not re-rank the universe) | Round 3 problem: recovery after big falls was too slow |
| Where switched-off weight goes | Cash; shared among stocks still switched on (each scaled up to at most 1.5x); SPY (when SPY is above its 10-month moving average, otherwise cash) | Separates "avoiding single stocks" from "avoiding the market" |
| Volatility cap | None; 20%; 15%; 12% | Moreira & Muir (2017); equivalent to a VaR limit |
| Drawdown limit | None; on (when NAV is 8% or more below its 126-day high, halve exposure) | The rubric requires a "drawdown limit" |

**The 10 per-stock switches:**

| Switch | Rule | Source |
|---|---|---|
| 3-month momentum | 63-day return > 0 | Moskowitz, Ooi & Pedersen (2012) |
| 6-month momentum | 126-day return > 0 (Round 3 Version B) | Same as above |
| 12-month momentum | 252-day return > 0 | Same as above; the 12 months used most often in the original paper |
| 6-month absolute momentum | 126-day return > T-bill return over the same period | Antonacci (2014) |
| 12-month absolute momentum | 252-day return > T-bill return over the same period | Antonacci's original |
| 13612W | 12×1-month + 4×3-month + 2×6-month + 12-month return > 0 | Keller & Keuning (2017) VAA |
| Multi-horizon vote | Hold a share based on how many of the 1, 3 and 12 months are positive (0, 1/3, 2/3, all) | Hurst, Ooi & Pedersen (2017) multi-horizon trend |
| Ten-month moving average | Close above the mean of the last 10 month-end closes | Faber (2007) |
| 6-month hysteresis band | Turns off only below −5%, turns on only back above +5% | The buffer idea applied to the switch |
| 12-month hysteresis band | Same as above, using 252 days | Same as above |

**How the risk-control layer is executed:**
- Check daily, but trade only when the exposure ratio needs to change by 10 percentage points or more, to avoid frequent orders.
- Volatility is the current portfolio's realized volatility over the past 21 trading days.
- The ratio is capped at 1. Never add leverage.

**Size:**
- In total 5 × 4 × 2 × 61 × 8 = 19,520 configurations, all run on the training period 2015-01-02 to 2019-12-31, at 10 bp one-way.
- **Eligible configurations** meet all three conditions: n ≥ 15, a per-stock switch, and a risk-control layer (at least one of a volatility cap or a drawdown limit). There are 13,440 in total.
- The rest are controls, used only to see what each part does.

## Selection rule (applied mechanically)

**Objective: training-period Sharpe.** The rubric says "the most important thing is Sharpe".

**Step 1: main-effects selection, one dimension at a time.** Do not pick the single best of the 13,440.
- For each value of each dimension, compute the mean training-period Sharpe across all eligible configurations with that value.
- In each dimension, take the value with the highest mean.
- Because the design is full factorial, this amounts to "which option is better, all else equal".
- The winners of each dimension, combined, form the candidate.

**Step 2: check the candidate.** In the training period it must meet all of the following:
- Annualized return above SPY;
- Sharpe above SPY;
- Sharpe rank in the top 25% of eligible configurations.

**Step 3: fallback rule.** If the candidate does not meet Step 2, then among eligible configurations with "training-period annualized return and Sharpe both above SPY", choose the one with the highest robustness score.
- Robustness score = the mean Sharpe of the configuration itself and its neighbours on the numeric dimensions (number of holdings, buffer, volatility cap).
- When scores are within 0.02, choose the one with fewer order days per year.

**Once selected, the parameters are frozen.**

## Validation within the training period (no data from 2020 onward)

1. **First and second halves.** Split the training period into 2015-01 to 2017-06 and 2017-07 to 2019-12.
   - Repeat Step 1 on each, and see whether the winners of each dimension agree.
   - Compute the rank correlation of Sharpe across all eligible configurations between the two halves.
2. **Probability of backtest overfitting (CSCV).** Cut the training period into 16 blocks. Each time, use 8 blocks to select and the other 8 to test, for 12,870 splits in total.
   - Compute it separately for two selection methods: "pick the single best" and this protocol's "main-effects selection".
   - The result is the probability that the selected version falls below the median in the other half.
3. **Deflated Sharpe ratio.** Compute it for both the 13,440 configurations and the "effective number of independent trials". The effective number of independent trials is estimated from the correlation matrix of excess returns over SPY.
4. **SPA test.** After accounting for all eligible configurations, is "the best configuration beats SPY" still significant?
5. **Rebalance-date luck.** Rebalance the frozen version 5, 10 and 15 trading days before month-end, and see how much the training-period results change.
6. **Parameter neighbourhood.** Look at the training-period Sharpe distribution of all the frozen version's "change one dimension only" neighbours, to see whether it sits on a plateau or an isolated peak.

## Run once only after the freeze

- **Course windows, each starting from scratch with $10 million.** They are:
  - Training period 2015-01-01 to 2020-01-01;
  - A: 2024-01-01 to 07-01;
  - B: 2021-03-01 to 10-01;
  - C: 2026-05-01 to the last data day, 10-29;
  - COVID: 2020-02-01 to 08-01;
  - Liberation Day: 2025-04-01 to 06-01.

  Costs of 0, 10 and 25 bp. Compare item by item with the course guidelines: Sharpe ≥ 1, max drawdown < 10%, drawdown duration < 4 months, daily volatility < 3%, return above SPY.
- **Continuous path.** 2015-01-02 to 2026-10-29, costs of 0, 10, 25 and 50 bp, plus a "fill one day late" version.
- **Appendix.** Run the same set of parameters on 2000–2014. It is not used for tuning. It shows performance in different market environments (a bonus item in the rubric).
- **Control groups.**
  - SPY, QQQ, RSP;
  - the corrected Round 3 A, B and C (same-issuer de-duplication + interest on cash, rules unchanged);
  - the frozen version changed to 10 stocks.
- **After-the-fact breakdown.** The frozen version without the switch, without the risk-control layer, with switched-off weight moved to cash, and so on. Used only to explain what each part did. Parameters are not changed afterwards.

## Verdict (written before the results)

- If the continuous path's annualized return and Sharpe are both above SPY, and its max drawdown is not above SPY's: write "met the goal".
- Compare each course window with the guidelines item by item, and write the actual numbers for anything not met.
- Report the frozen version's alpha and t-values against SPY and QQQ as they are. If the t-value is below 3, write "not yet statistically confirmed".
