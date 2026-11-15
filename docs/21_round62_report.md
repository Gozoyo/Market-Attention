# Round 6.2 report: robustness of the factor weights, and a holdings-count experiment

In one sentence: three ways of backing the composite-score weights out of the training data cannot tell 1/2, 1/4, 1/4 from equal weights, so F1's weights stay; in the holdings experiment, 10 holdings beats 15 by 0.054 of training-period Sharpe and passes both veto periods, which meets the protocol's condition for replacing 15; that change has not been made yet.

- The protocol was written before the monthly data were pulled; see [20](20_round62_protocol.md). Anything done differently from it is listed in Section 8.
- Every backtest number comes from QuantConnect; projects and backtest IDs are in Section 9. Starting capital is USD 10 million, costs are 10 bp per side, no leverage.
- Scope: factor weights and the number of holdings only. Risk control stays at the 15% volatility cap. Section 7 maps the risk-management suggestions from the group meeting to what Round 5 already tested.
- The aim of this round is not a higher Sharpe ratio. It is to check whether F1's 1/2, 1/4, 1/4 is robust.

## Results at a glance

CAGR / Sharpe / maximum drawdown:

| | 2015–19 training | 2009-08 to 2014-12 | 2000–09 |
|---|---|---|---|
| F1: 1/2, 1/4, 1/4, 15 holdings | 17.0% / 1.094 / 19.0% | 12.6% / 0.894 / 16.4% | 0.0% / 0.049 / 49.8% |
| IC weights instead (0.350 / 0.346 / 0.304) | 17.3% / 1.119 / 18.8% | 12.6% / 0.904 / 16.9% | 0.4% / 0.071 / 47.1% |
| Same weights, 10 holdings | 18.4% / 1.148 / 19.0% | 15.3% / 1.064 / 12.8% | 0.4% / 0.070 / 47.7% |

- **Weights: the data cannot tell 1/2, 1/4, 1/4 from equal weights.** The weights the training data give by themselves are 0.35 / 0.35 / 0.30, close to equal, but imprecise: the 68% interval of the dollar-volume weight is 0.17–0.52. F1 is inside that range; Version 4.1 (dollar volume only) is outside it (Section 3).
- **Cross-validation cannot tell either.** Across 26 settings of "how hard to pull toward 1/2, 1/4, 1/4", scores in unused months differ by at most 0.009 against an error of 0.024. The rule fixed in advance stays at F1. That means the data give no reason to leave F1; it does not mean the data support F1 (Section 4).
- **The learned weights do not reach the replacement threshold.** The IC weights have a training-period Sharpe of 1.119, which is 0.025 above F1 and short of the 0.05 fixed in advance. F1's weights stay (Section 5).
- **10 holdings meets the condition for replacing 15.** Its training-period Sharpe is 0.054 higher (threshold 0.05), it passes both veto periods, and it is no worse than 15 in any of the three periods. By the protocol's rule the main version should move to 10 holdings; that change has not been made, and Section 6 lists what to keep in mind. Neither 5 nor 20 holdings meets the condition.
- **The risk-management suggestions.** Round 5 ran tests under each of the six headings raised at the group meeting; the two things not tested are cutting exposure on the portfolio's own drawdown and identifying regimes with a statistical model (Section 7).

## 1. The question

The feedback at the group meeting was that the Round 6 weight grid has only 21 points and is not continuous enough; the request was to weight the composite with a machine-learning method, and to look at the number of holdings and the trade-off between concentration and diversification.

This round splits that into two questions:

1. **Weights.** If 1/2, 1/4, 1/4 is not fixed in advance and the training data are left to speak, what weights do they give, and how reliable is that answer?
2. **Holdings.** With 5, 10, 15 or 20 holdings, how do return, drawdown, turnover and diversification change?

When learning weights, the objective is always IC (the correlation between the composite-score ranking and the next-month return ranking), never the backtest Sharpe ratio. Picking the top 15 is a hard cut: a small move in the weights can swap exactly one stock, and Sharpe jumps. Section 5 has an example in which weights that differ by 0.006 give training-period Sharpe ratios 0.023 apart. Learning weights from Sharpe would learn those jumps.

## 2. Data

- The monthly panel for the 2015–2019 training period: at each month end, the 50 stocks with the highest dollar volume, the in-pool ranks of the three factors, and the next-month return. 58 months and 2,900 stock-months. Gross profitability is missing for 332 of them, low accruals for 65, returns for none.
- The panel was exported from a clone of the Round 6 factor-IC project (QC project 39374479, backtest `371bfea6623f20c6b084fcb150b6f4bc`). The clone only adds code that writes each month's panel to the log; the factor and IC calculations are untouched. Its mean ICs and t-values match the Round 6 report exactly.

| Factor | Mean monthly IC | Monthly standard deviation | Newey–West t | Months with positive IC | Lowest / highest month |
|---|---:|---:|---:|---:|---|
| Dollar volume | 0.044 | 0.196 | 1.68 | 59% | −0.32 / +0.48 |
| Gross profitability | 0.044 | 0.170 | 2.01 | 59% | −0.32 / +0.33 |
| Low accruals | 0.038 | 0.213 | 1.66 | 60% | −0.51 / +0.50 |

Two facts drive everything that follows:

- **The three factors predict about equally well.** The mean ICs are 0.044, 0.044 and 0.038, only 0.006 apart.
- **Each mean is poorly measured.** The month-to-month swing in IC (about 0.2) is five times the mean, and in four months out of ten the factor points the wrong way. Averaged over 58 months, the error on each mean is about ±0.025, as large as the mean itself.

The three factors barely overlap. The correlations between their monthly ICs are 0.02 (dollar volume and gross profitability), −0.12 (dollar volume and low accruals) and 0.05 (gross profitability and low accruals); the average in-pool correlations between the scores are 0.02, 0.02 and 0.20.

## 3. Method one: weight by IC, then ask how reliable the answer is

**IC weights** give more weight to a factor that predicted better in the past: weights are proportional to mean IC. **IC_IR weights** replace mean IC with mean IC divided by its monthly standard deviation, which rewards stability.

| Method | Dollar volume | Gross profitability | Low accruals |
|---|---:|---:|---:|
| IC weights | 0.350 | 0.346 | 0.304 |
| IC_IR weights | 0.340 | 0.389 | 0.271 |
| Ordinary regression (λ = 0 in Section 4) | 0.378 | 0.351 | 0.271 |
| F1 (fixed in advance) | 0.500 | 0.250 | 0.250 |

All three calculations land close to equal weights, not 1/2, 1/4, 1/4.

**How reliable the answer is: a block bootstrap.** There is only one history and it cannot be rerun. The substitute is to resample the 58 months with replacement (three consecutive months at a time, to keep the link between neighbouring months) and recompute the IC weights for each resample, 10,000 times. If the answer were reliable, the 10,000 results would sit close together.

![Figure 17](../figures/fig17_round62_weight_cloud.png)

How to read Figure 17:

- **Left panel.** Each point in the triangle is one mix of weights; the closer to a corner, the more that factor gets. Darker cells hold more resamples.
- The black dot is the full-sample estimate (0.35 / 0.35 / 0.30), almost on top of equal weights (the ring).
- The orange diamond is F1, inside the cloud: 66% of resamples lie farther from the estimate than it does.
- The top corner is Version 4.1 (dollar volume only), outside the cloud: only 0.7% of resamples lie farther out.
- **Right panel.** The dollar-volume weight on its own. 68% of resamples fall between 0.17 and 0.52, and F1's 0.50 is at the upper edge of that range; 19% of resamples give a dollar-volume weight of 0.50 or more. The tall bar at the left is the 5% of resamples in which the mean IC of dollar volume is not above 0, so its weight is cut to 0.

What it says:

- The data's best estimate is close to equal weights, but it is imprecise: swap a few months and the dollar-volume weight moves from one fifth to one half.
- F1 lies inside that range, so the data cannot reject it. Equal weights cannot be rejected either, and they are closer to the estimate.
- One thing is clear: the two quality factors should not have zero weight.
- Resampling the IC_IR weights or the ordinary-regression weights instead puts F1 at 60% and 77%; block lengths of 1 and 6 months give 64% and 67%. The conclusion does not change.

## 4. Method two: a regression pulled toward 1/2, 1/4, 1/4, with cross-validation

**The method.** Stack the 58 months and regress the rank of the next-month return on the three scores, with a penalty that keeps the weights from moving far from 1/2, 1/4, 1/4. The strength of the penalty is λ:

- λ = 0: follow the data only;
- the larger λ, the closer to the pre-set weights;
- λ = 1 is roughly half and half.

| λ | Dollar volume | Gross profitability | Low accruals |
|---:|---:|---:|---:|
| 0 | 0.378 | 0.351 | 0.271 |
| 0.1 | 0.389 | 0.341 | 0.270 |
| 1 | 0.436 | 0.299 | 0.265 |
| 10 | 0.488 | 0.259 | 0.253 |
| 21.5 | 0.494 | 0.254 | 0.252 |
| 100 | 0.499 | 0.251 | 0.250 |

**Which λ is good: cross-validation in time order.** Weights computed from the training data will look good when tested on the same data. So the weights are computed from earlier years and tested on the next year, whose data were not used to compute them.

| Fold | Years used for the weights | Year tested | Test months |
|---|---|---|---:|
| 1 | 2015 | 2016 | 12 |
| 2 | 2015–2016 | 2017 | 12 |
| 3 | 2015–2017 | 2018 | 12 |
| 4 | 2015–2018 | 2019 | 10 |

The score of each λ is the mean composite-score IC over these 46 test months. All 26 values of λ are scored this way.

![Figure 18](../figures/fig18_round62_shrinkage_cv.png)

How to read Figure 18:

- **Top panel.** The three weights as λ moves from "data only" on the left to "pre-set weights only" on the right.
- **Bottom panel.** The score of each λ. The black line rises from 0.020 (λ = 0) to about 0.028; the highest point is λ = 21.5 (0.0283, the open circle).
- The grey band is the error on the score, about ±0.024. The whole line spans only 0.009, less than half the error.
- The rule fixed in the protocol (the one-standard-error rule): every λ whose score is at least "the best score minus its error" counts as equally good, and the largest of them is taken. All 26 qualify, so the rule picks the largest value on the grid, λ = 100, which is F1 itself.

**This result should be read for what it is.** When the scores cannot be told apart, this rule picks the end nearest the pre-set weights by construction; the protocol says so. The conclusion is therefore "the data give no reason to leave 1/2, 1/4, 1/4", not "the data support 1/2, 1/4, 1/4".

**Why the line rises from left to right.** The left end is not equal weights. It is "weights re-estimated in each fold from very little data", and those estimates are unstable:

| Data up to | Months | IC weights | Ordinary regression |
|---|---:|---|---|
| 2015 | 12 | 0.413 / 0.228 / 0.359 | 0.446 / 0.174 / 0.380 |
| 2016 | 24 | 0.653 / 0.028 / 0.318 | 0.681 / 0 / 0.319 |
| 2017 | 36 | 0.471 / 0.196 / 0.332 | 0.501 / 0.179 / 0.320 |
| 2018 | 48 | 0.346 / 0.297 / 0.357 | 0.370 / 0.302 / 0.328 |
| 2019 (all) | 58 | 0.350 / 0.346 / 0.304 | 0.378 / 0.351 / 0.271 |

So the line shows that fixed weights beat freshly estimated weights. It does not show that 1/2 beats 1/3.

**Comparisons added afterwards (not in the protocol).** After seeing the curve, we scored a few fixed weight sets over the same 46 months:

| Fixed weights | Mean IC over the 46 test months | Standard error |
|---|---:|---:|
| Equal weights | 0.034 | 0.023 |
| F1: 1/2, 1/4, 1/4 | 0.028 | 0.024 |
| Version 4.1: dollar volume only | 0.021 | 0.027 |

Month-by-month differences (paired comparisons):

| Comparison | Mean difference | Standard error |
|---|---:|---:|
| F1 − equal weights | −0.006 | 0.011 |
| F1 − Version 4.1 | +0.007 | 0.016 |
| Pre-set weights only (λ = 100) − data only (λ = 0) | +0.008 | 0.008 |
| Equal weights − data only (λ = 0) | +0.015 | 0.012 |

- Fixed equal weights score slightly higher than F1 in the test months: a difference of 0.006 with an error of 0.011, which cannot be told apart.
- F1 scores 0.007 higher than Version 4.1 with an error of 0.016; at the level of IC this cannot be told apart either.
- Leave-one-year-out cross-validation (5 folds, reported only, not used for the choice): the score rises from 0.040 to 0.055 and the same λ values are picked.

**Why every mix does about equally well.** This is not a coincidence. The three factors predict about equally well and barely overlap; in that case, as long as each has some weight, the composite's predictive power is insensitive to the mix. Mean composite IC over all 58 months:

| Weights | Mean IC of the composite |
|---|---:|
| IC_IR weights | 0.0595 |
| Equal weights | 0.0582 |
| Ordinary regression | 0.0579 |
| IC weights | 0.0566 |
| F1 | 0.0548 |
| Version 4.1 (dollar volume only) | 0.0443 |

F1 reaches 92% of the best set. The gap of 0.005 is one fifth of the error on a mean monthly IC (0.024). Only setting a factor to zero makes a clear difference.

## 5. QC backtests of the learned weights

Following Section 4 of the protocol, the learned weights were backtested on QC with every other rule identical to F1 (pool of 50, 15 holdings, buffer 30, dollar-volume weighting, 20% cap per stock, 15% volatility cap).

- One set is the IC weights: 0.350 / 0.346 / 0.304.
- The shrinkage regression's rule picked λ = 100, whose weights are F1, so that set was not rerun. As the protocol says, the best-scoring λ = 21.5 (0.494 / 0.254 / 0.252) was run as a contrast.

CAGR / Sharpe / maximum drawdown:

| Weights (dollar volume / gross profitability / low accruals) | 2015–19 training | 2009-08 to 2014-12 | 2000–09 | 2020-01 to 2026-10 |
|---|---|---|---|---|
| IC weights 0.350 / 0.346 / 0.304 | 17.3% / 1.119 / 18.8% | 12.6% / 0.904 / 16.9% | 0.4% / 0.071 / 47.1% | 18.4% / 0.949 / 21.7% |
| Best-scoring λ = 21.5: 0.494 / 0.254 / 0.252 | 16.4% / 1.071 / 19.0% | 12.7% / 0.899 / 16.4% | 0.5% / 0.076 / 49.8% | 18.6% / 0.948 / 22.2% |
| F1: 0.5 / 0.25 / 0.25 | 17.0% / 1.094 / 19.0% | 12.6% / 0.894 / 16.4% | 0.0% / 0.049 / 49.8% | 19.0% / 0.972 / 22.8% |
| Equal weights (run in Round 6) | 17.1% / 1.111 / 19.3% | 12.9% / 0.915 / 17.2% | 0.6% / 0.086 / 47.1% | 18.3% / 0.942 / 21.7% |
| Version 4.1: dollar volume only (run in Round 6) | 15.7% / 1.016 / 19.7% | 12.2% / 0.866 / 20.1% | −2.2% / −0.097 / 52.7% | 18.4% / 0.941 / 23.2% |

Equal weights and Version 4.1 were already run in Round 6 and are shown for comparison. Version 4.1's numbers in the two veto periods are taken from the Round 6 report.

**By the protocol's decision rule:**

- **IC weights: F1 is not replaced.** The training-period Sharpe is 1.119, which is 0.025 above F1's 1.094 and below the 0.05 threshold. Both veto periods are passed: 2009–14 Sharpe 0.904 (veto line 0.766) and drawdown 16.9% (veto line 25.1%); 2000–09 drawdown 47.1% (veto line 57.7%).
- **The λ = 21.5 contrast: F1 is not replaced.** The training-period Sharpe is 1.071, which is 0.023 below F1.
- Conclusion: F1's weights stay, and the learned weights are reported as a robustness check only.

How to read the table:

- **The four weight sets that include the quality factors all sit between 1.07 and 1.12 in training.** IC weights 1.119, equal weights 1.111, F1 1.094, the λ = 21.5 set 1.071. Top to bottom is 0.05, the same size as the fill noise measured by the permutation test (0.047).
- **Sharpe jumps even when the weights barely move.** The λ = 21.5 set differs from F1 by at most 0.006 in any weight, yet its training-period Sharpe is 0.023 lower. Many stocks have close composite scores, so a small change in weights swaps the stocks picked in some months. Differences of 0.02–0.03 in this table are therefore not a signal.
- **No set leads in all four periods.** The IC weights are highest in training, equal weights in 2009–14 and 2000–09, and F1 from 2020 onward.
- **Month-by-month return differences (computed afterwards, not in the protocol) cannot tell them apart either.** In training, the IC weights earn 0.03% a month more than F1 (t = 0.45), equal weights 0.01% more (t = 0.14), and the λ = 21.5 set 0.04% less (t = −0.83).
- **Against Version 4.1:** in training and in both veto periods all four sets are above Version 4.1. From 2020 onward the IC weights (0.949), the λ = 21.5 set (0.948) and equal weights (0.942) are level with Version 4.1 (0.941); only F1 is 0.03 higher. That period had been seen before, is not out of sample, and is shown for reference only.

## 6. The holdings-count experiment

F1's weights are unchanged; the number of holdings is 5, 10, 15 or 20; the buffer is always twice the number of holdings; all other rules are as in F1.

- Check: Round 6 ran 10 and 20 holdings with buffers of 20 and 40, which matches "twice", so those two training-period backtests are reused as they are.
- 25 or more holdings are not run separately, because the buffer would cover the whole pool of 50. For reference, Round 6's F3 (all of the top 30 held, tilted toward quality, 10% cap per stock) gave 13.7% / 0.938 / 17.2% in training, with 17.5 effective holdings.
- **Effective holdings** = 1 ÷ (the sum of squared stock weights), computed from each month's target weights and averaged. For 15 equal-weighted stocks it is 15; with dollar-volume weighting the money sits in the few largest stocks and the effective number is only about 10.

**2015–19 training**

| Holdings / buffer | CAGR | Sharpe | Max drawdown | Volatility | One-way turnover per year | Effective holdings | Largest weight |
|---|---|---|---|---|---|---|---|
| 5 / 10 | 15.2% | 0.946 | 21.4% | 15.5% | 1.86x | 5.0 | 20.0% |
| 10 / 20 | 18.4% | 1.148 | 19.0% | 15.1% | 1.66x | 7.7 | 19.9% |
| 15 / 30 (main version) | 17.0% | 1.094 | 19.0% | 14.6% | 1.49x | 10.2 | 18.7% |
| 20 / 40 | 14.9% | 1.015 | 18.8% | 13.9% | 1.37x | 12.4 | 17.6% |

**2009-08 to 2014-12**

| Holdings / buffer | CAGR | Sharpe | Max drawdown | Volatility | One-way turnover per year | Effective holdings | Largest weight |
|---|---|---|---|---|---|---|---|
| 5 / 10 | 15.9% | 1.097 | 14.4% | 14.4% | 1.21x | 5.0 | 20.0% |
| 10 / 20 | 15.3% | 1.064 | 12.8% | 14.4% | 1.28x | 8.4 | 20.0% |
| 15 / 30 (main version) | 12.6% | 0.894 | 16.4% | 14.5% | 1.35x | 10.8 | 19.7% |
| 20 / 40 | 12.4% | 0.896 | 17.8% | 14.2% | 1.22x | 13.1 | 18.9% |

**2000–09**

| Holdings / buffer | CAGR | Sharpe | Max drawdown | Volatility | One-way turnover per year | Effective holdings | Largest weight |
|---|---|---|---|---|---|---|---|
| 5 / 10 | 1.4% | 0.139 | 40.4% | 15.5% | 1.34x | 5.0 | 20.0% |
| 10 / 20 | 0.4% | 0.070 | 47.7% | 15.3% | 1.23x | 8.1 | 19.5% |
| 15 / 30 (main version) | 0.0% | 0.049 | 49.8% | 15.4% | 1.25x | 11.2 | 16.9% |
| 20 / 40 | −1.1% | −0.027 | 50.9% | 15.3% | 1.23x | 14.6 | 14.2% |

![Figure 19](../figures/fig19_round62_holdings.png)

How to read Figure 19: the horizontal axis is the number of holdings, with the training-period effective holdings in brackets; the three lines are the three periods. The orange dashed line in the left panel is "training-period Sharpe with 15 holdings + 0.05"; another count has to be above that line to matter.

**By the protocol's decision rule:**

- **10 holdings: the condition is met.** The training-period Sharpe is 1.148, which is 0.054 above the 1.094 of 15 holdings and over the 0.05 threshold. Both veto periods are passed: 2009–14 Sharpe 1.064 (veto line 0.766) and drawdown 12.8% (veto line 25.1%); 2000–09 drawdown 47.7% (veto line 57.7%).
- **5 holdings: not met.** The training-period Sharpe is 0.946, which is 0.149 below 15 holdings.
- **20 holdings: not met.** The training-period Sharpe is 1.015, which is 0.079 below 15 holdings.
- **By the rule in Section 7 of the protocol, the main version should move from 15 to 10 holdings.** This report does not make that change: the front page still shows 15 holdings, and the 10-holding version has not been run from 2020 onward. The reason is that it would alter a frozen main version, and the points below should be known first.

How to read the tables:

- **10 holdings is no worse than 15 in any of the three periods.** Sharpe is higher by 0.054, 0.170 and 0.021; CAGR is higher by 1.5, 2.8 and 0.3 points; the maximum drawdown is the same, 3.6 points smaller and 2.1 points smaller.
- **The training-period edge only just clears the threshold.** It is 0.054 against 0.05, a margin of 0.004, while the fill noise is 0.047. Month-by-month return differences (computed afterwards, not in the protocol): 10 holdings earns 0.12% a month more than 15 in training (t = 1.19), 0.20% more in 2009–14 (t = 1.66) and 0.03% more in 2000–09 (t = 0.39). The three periods point the same way, but none on its own reaches conventional significance.
- **The training-period result was known before the protocol was written** (Section 8, item 5). What is new here are the two veto periods, and both also favour 10 holdings.
- **This is an effect of concentration, not of the quality factors.** Version 4.1, which uses dollar volume only, shows the same pattern in training: 1.097 with 10 holdings, 1.016 with 15, 0.978 with 20.
- **What concentration costs.** Effective holdings fall from 10.2 to 7.7; in training, one-way turnover rises from 1.49 to 1.66 times a year and volatility from 14.6% to 15.1%. The cap per stock is still 20%.
- **5 holdings is unstable.** It is the best in 2009–14 and 2000–09 (Sharpe 1.097 and 0.139, with a drawdown of only 40.4% in the long bear market) and the worst in training (0.946, drawdown 21.4%). With 5 holdings every stock sits at the 20% cap, so it is five equal weights, and the outcome depends heavily on which five they are.
- **20 holdings does not buy a meaningfully smaller drawdown.** Its drawdowns are 18.8%, 17.8% and 50.9% against 19.0%, 16.4% and 49.8% for 15 holdings, and its return is lower in all three periods. Portfolio risk is already controlled by the 15% volatility cap (volatility is between 13.9% and 15.5% for all four counts), and adding stocks ranked lower by dollar volume brings no extra protection.

## 7. The risk-management suggestions from the group meeting, and where Round 5 tested them

This round does no risk-management work; the 15% volatility cap is unchanged. The table maps each suggestion to existing results, to help judge which are worth redoing. Round 5 evaluated each component separately, with rules written before the runs ([14](14_round5_risk_research_protocol.md), [16](16_round5_execution_protocol.md)).

| Suggestion | What Round 5 tested | Result | Where |
|---|---|---|---|
| Volatility targeting | Paired comparison with and without the 15% cap; targets of 12% and 20%; downside volatility in place of total volatility; a 63-day window in place of 21 days; a second total-volatility target σ* on top of Version 4.1, continuous from 8% to 20% | The cap beats no cap (training Sharpe +0.035, 2000–14 +0.076); none of the other variants wins consistently; the rule ends at σ* = 18.5% with no scaling up, almost the same as Version 4.1 | [15](15_round5_risk_research_results.md) Section 3; [17](17_round5_report.md) Sections 4 and 6 |
| Drawdown-based exposure reduction | **Per-stock** trailing stops of 10–30%, fixed stops of 10–25%, selling half after a 30% or 50% gain, and an event study of what follows a sharp fall | None adopted. After a sharp fall the average outcome is a rebound, so a stop sells near the low; taking profit clearly hurts | [15](15_round5_risk_research_results.md) Sections 1 and 3 |
| Market regime detection | Switching the volatility target on trend (SPY above or below its 200-day average; a 10-month average at month ends); cutting exposure only in extreme volatility (a quantile over the previous 252 days); cutting only above 25% volatility; the Round 6 factor-momentum switch | Trend switching is slightly better in the stress periods but not strong enough in training; "cut only in extreme volatility" is the best in training and has an 80% drawdown in 2000–14, so it is vetoed; the factor-momentum switch costs 0.066 of training Sharpe, above the 0.05 fixed in advance | [15](15_round5_risk_research_results.md) Sections 3 and 4; [19](19_round6_report_F1.md) Section 6 |
| Defensive asset allocation | Idle cash in BIL; trend sleeves: 11 ETFs (including long and intermediate Treasuries, gold and credit) and 28 futures, long-only and long-short, six candidates | None of the six passes the retention criteria. In 2000–09 a trend sleeve cuts the portfolio drawdown from 49% to 17%, but training-period CAGR falls from 16% to 5% | [17](17_round5_report.md) Section 3; [15](15_round5_risk_research_results.md) Section 5 |
| Options hedging | Buying SPY put spreads (90% / 80%); shorting ES index futures | Put spreads are the cheapest per point of drawdown removed but only take the drawdown from 31.9% to 28.7%; short ES hedges market beta only and leaves a larger drawdown than selling stock. "Sell stock" is kept | [17](17_round5_report.md) Sections 2 and 5 |
| Leverage | Maximum exposure of 125% and 150%; scaling the total-volatility target up to 1.2–1.4 times | Training-period CAGR reaches 18–21%, but drawdowns in all three periods approach or exceed SPY's; not adopted | [15](15_round5_risk_research_results.md) Section 3; [17](17_round5_report.md) Sections 4 and 8 |

Two items have not been tested:

- **Cutting exposure on the portfolio's own drawdown** (for example, reducing positions once the portfolio is more than a set amount below its high). The stops Round 5 tested act on individual stocks; no portfolio-level rule of this kind was run.
- **Identifying market regimes with a statistical model** (for example a hidden Markov model). Round 5 used simple rules fixed in advance (moving averages, volatility quantiles).

If these two are taken up, we suggest keeping the Round 5 discipline: rules written before the runs, selection in the training period only, and the two veto periods used only to veto. The lesson from Round 5 is that the risk variant that looked best in training (cutting only in extreme volatility) was the worst in the long bear market.

## 8. Deviations from the protocol

1. **58 months, not the 59 written in the protocol.** The November 2019 signal needs the return to the end of December, and the backtest ends on 31 December, so that month is not evaluated. The Round 6 factor IC also has 58 months. The cross-validation therefore has 46 test months, not 47.
2. **The protocol reached the repository after the data were pulled.** It was written locally on 2026-11-13 23:08:59 (US Eastern), before the monthly panel was pulled, the weights computed and Figures 17 and 18 drawn. It was committed to the Chinese repository on 14 November with its content unchanged; its SHA-256 is `60979037b4c910cd6af3cddc95865722aa3f164dc08d5afdf45356f6411d5590`. The QC backtests of the learned weights and the holdings-count experiment were all run after the commit.
3. **The "comparisons added afterwards" in Section 4 are not in the protocol:** the fixed-weight scores in the test months, the paired comparisons and the table of weights by year were added after the cross-validation curve was seen. They only help in reading the figure and play no part in the decision. The month-by-month return comparisons in Sections 5 and 6 were also added afterwards; they are stored in `results_round6_2/monthly_pairs_vs_F1.json`.
4. **Round 6 backtests were reused:** F1 in all four periods, equal weights in all four periods, Version 4.1, and F1 with 10 and 20 holdings in training. F1's training-period run was repeated this time and gave a Sharpe ratio of 1.094084, identical to the Round 6 run to the last digit, so the same code and parameters reproduce and the others were not rerun.
5. **The training-period result for 10 holdings was known before the protocol was written.** Section 4.5 of the Round 6 report already lists F1 with 10 holdings at a training-period Sharpe of 1.148, which is 0.054 above 15 holdings. That number was visible when Section 7 of the protocol set the threshold at 0.05. For 10 holdings, only the two veto-period results are new in this round.
6. **Version 4.1's numbers in the two veto periods** are taken from the Round 6 report and were not rerun.

## 9. Files and QC projects

| Content | Files | QC project |
|---|---|---|
| Protocol | [20_round62_protocol.md](20_round62_protocol.md) | |
| Code that exports the monthly panel (the factor-IC project plus one log line) | `qc/round6_2/factor_ic_panel.py`, used with `qc/round6/factor_lib.py` | 39374479, backtest `371bfea6623f20c6b084fcb150b6f4bc` |
| Monthly panel, weights, bootstrap, cross-validation | `results_round6_2/panel_IS_qc39374479_371bfea6.jsonl`, `weights.json`, `monthly_ic.csv`, `bootstrap_draws.npz` | |
| Code that computes the weights | `code/round62_weights.py` | |
| Figures 17 and 18 | `figures/fig17_round62_weight_cloud.png`, `figures/fig18_round62_shrinkage_cv.png` (`code/round62_figures.py --lang en`) | |
| Backtests of the learned weights and the holdings counts | `results_round6_2/backtests.json` (parameters, ID and statistics of every backtest), `results_round6_2/tables_en.md` | 39074713 (training and veto periods); 39344361 (2020 onward) |
| Tables and Figure 19 | `figures/fig19_round62_holdings.png` (`code/round62_backtests.py --lang en`) | |

The strategy engine is unchanged: it is still `qc/round6/main.py`. Weights and the number of holdings are set through the `run` parameter; for example the IC weights are `F1|dv=0.350,gpa=0.346,accr=0.304|p50_k15_b30_cap20@IS` and 10 holdings is `F1|dv=0.5,gpa=0.25,accr=0.25|p50_k10_b20_cap20@IS`.

Backtests run in this round:

| `run` parameter | QC project | Backtest ID | Run in |
|---|---|---|---|
| `F1\|dv=0.350,gpa=0.346,accr=0.304\|p50_k15_b30_cap20@IS` | 39074713 | `f30f7f1eadb3b97b0af2cc53ddc38b90` | this round |
| `F1\|dv=0.350,gpa=0.346,accr=0.304\|p50_k15_b30_cap20@S` | 39074713 | `3098928d9139180f75f2e61997c8f7a8` | this round |
| `F1\|dv=0.350,gpa=0.346,accr=0.304\|p50_k15_b30_cap20@pre` | 39074713 | `dddc66869bad7877d7affd58ea20aa07` | this round |
| `F1\|dv=0.494,gpa=0.254,accr=0.252\|p50_k15_b30_cap20@IS` | 39074713 | `2ccdff0db962bb7a549e9369f74c40d0` | this round |
| `F1\|dv=0.494,gpa=0.254,accr=0.252\|p50_k15_b30_cap20@S` | 39074713 | `ecef574634c19a9a6d5aeab363844b16` | this round |
| `F1\|dv=0.494,gpa=0.254,accr=0.252\|p50_k15_b30_cap20@pre` | 39074713 | `b0bc106134684cae0f1ec23ce7a82333` | this round |
| `F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k10_b20_cap20@S` | 39074713 | `221293a5ce30223d91690062b99eb6ec` | this round |
| `F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k10_b20_cap20@pre` | 39074713 | `c45efb72547c06d925010abaf6e28ce7` | this round |
| `F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@IS` | 39074713 | `7f66973f8df633c5502e5f1c1d00a9ba` | this round |
| `F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k20_b40_cap20@S` | 39074713 | `f49eea6db8de07ba522069146e2ac5bd` | this round |
| `F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k20_b40_cap20@pre` | 39074713 | `f6d1d4344bcc15151b3a5ca6be5964a6` | this round |
| `F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k5_b10_cap20@IS` | 39074713 | `4de8d035e4f3b927c3fad39b67fc8fde` | this round |
| `F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k5_b10_cap20@S` | 39074713 | `c762b4494bffb8bbeab710dd8417d9ce` | this round |
| `F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k5_b10_cap20@pre` | 39074713 | `6f12ebd47b0ccf67d4311ade87688120` | this round |
| `F1\|dv=0.350,gpa=0.346,accr=0.304\|p50_k15_b30_cap20@fwd` | 39344361 | `b49831bcb2672f9d9b3d97e1ec1aa87e` | this round |
| `F1\|dv=0.494,gpa=0.254,accr=0.252\|p50_k15_b30_cap20@fwd` | 39344361 | `0f07e90143975ad2c130e313679ab8dd` | this round |
| `F1\|dv=0.3333333333333333,gpa=0.3333333333333333,accr=0.3333333333333333\|p50_k15_b30_cap20@IS` | 39074713 | `d34dc2484fd29dc457a97a90a574767e` | Round 6 |
| `F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k10_b20_cap20@IS` | 39074713 | `affcc7a60cccad687cc788d25ddd5f40` | Round 6 |
| `F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@IS` | 39074713 | `da44d756222ba2b52968c6d79dca574d` | Round 6 |
| `F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@S` | 39074713 | `e9cfe9f2885058ce124a64fba8852390` | Round 6 |
| `F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@pre` | 39074713 | `380c58c9a467b5aca993cef6d958d100` | Round 6 |
| `F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k20_b40_cap20@IS` | 39074713 | `a4e484c8f31c64332a5c65af684d1314` | Round 6 |
| `F1\|dv=1,gpa=1,accr=1\|p50_k15_b30_cap20@S` | 39074713 | `8c48ff05ee051a6ed5ced8b29fab251d` | Round 6 |
| `F1\|dv=1,gpa=1,accr=1\|p50_k15_b30_cap20@pre` | 39074713 | `8ceaea440467d8aec2d2627bae752bc6` | Round 6 |
| `F1\|dv=1\|p50_k10_b20_cap20@IS` | 39074713 | `670f9830254426cdd892701dece43cb0` | Round 6 |
| `F1\|dv=1\|p50_k20_b40_cap20@IS` | 39074713 | `530d3f53e7ae3dfd93a0315f4c6486e4` | Round 6 |
| `F3\|dv=0.5,gpa=0.25,accr=0.25\|p30_cap10@IS` | 39074713 | `04d82114f680c31b3566e6fa98181ac2` | Round 6 |
| `V41\|\|@IS` | 39074713 | `d58c7652bf11c240f05844efa14c7a1b` | Round 6 |
| `F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@fwd` | 39344361 | `f9176bd48bf7116fcb5c815d921c05af` | Round 6 |
| `F1\|dv=1,gpa=1,accr=1\|p50_k15_b30_cap20@fwd` | 39344361 | `9af9c7f1075169f8bdad0f9b0716720c` | Round 6 |
| `V41\|\|@fwd` | 39344361 | `dc7b54fe98b0e2933e1767671a94fee6` | Round 6 |

## References

- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). Optimal Versus Naive Diversification: How Inefficient is the 1/N Portfolio Strategy? *Review of Financial Studies*, 22, 1915–1953.
- Grinold, R. C., & Kahn, R. N. (2000). *Active Portfolio Management* (2nd ed.). McGraw-Hill.
- Gu, S., Kelly, B., & Xiu, D. (2020). Empirical Asset Pricing via Machine Learning. *Review of Financial Studies*, 33, 2223–2273.
- Künsch, H. R. (1989). The Jackknife and the Bootstrap for General Stationary Observations. *Annals of Statistics*, 17, 1217–1241.
