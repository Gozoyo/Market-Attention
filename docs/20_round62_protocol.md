# 20 · Round 6.2 protocol: robustness of the factor weights, and a holdings-count experiment

> Status: **written before any monthly data were pulled and before any weight was computed.** The training-period monthly panel was pulled only after this file was finished.
> Numbers already seen before writing (unavoidable): the three factors' training-period mean IC and t-values in the Round 6 report, the training-period Sharpe of the 21 grid points, and the weight grid from 2020 onward. No setting in this round was tuned to those numbers.
> Scope: factor weights and the number of holdings only. Risk control stays at the 15% volatility cap.
>
> This is a translation of the Chinese protocol (`20_第六轮6.2协议.md` in the Chinese repository), which is the version that was written first. Its SHA-256 is `60979037b4c910cd6af3cddc95865722aa3f164dc08d5afdf45356f6411d5590`, written locally on 2026-11-13 23:08:59 EST.

## 1. Purpose

Test whether F1's composite-score weights of 1/2, 1/4, 1/4 (dollar volume, gross profitability, low accruals) are robust.
The purpose is **not** to find a higher Sharpe ratio. "The data cannot tell the difference" is among the expected outcomes and will be reported as such if it happens.

## 2. Data

- Training period 2015–2019 only. Signal months run from 2015-01 to 2019-11, each matched to the next month's return: 59 months (the Round 6 factor-IC project also has 59 evaluable months; the "60 months" often quoted is the number of calendar months).
- Candidate pool: at each month end, the 50 S&P 500 constituents with the highest 63-day dollar volume, one share class per company. Same as the Round 6 factor-IC project (QC 39074712).
- Next-month return: month-end close to next month-end close (adjusted prices); a delisted stock uses its last traded price. Same as the Round 6 IC definition.
- Factor definitions are taken unchanged from `qc/round6/factor_lib.py`.
- Monthly IC: Spearman rank correlation, inside the pool, between the factor and the next-month return; stocks with a missing value are left out. Same as Round 6.
- Scores used in the composite: percentile rank inside the pool, with 0.5 for a missing value. Same as F1.

## 3. Methods

The objective is always IC (the correlation between the composite-score ranking and the next-month return ranking), never the backtest Sharpe ratio. Picking the top 15 is a hard cut, so Sharpe jumps as the weights move; optimising Sharpe directly would fit noise (the permutation test puts that noise at about 0.05).

### (a) IC weights and IC_IR weights

- IC weights: w_k ∝ max(mean of the 59 monthly ICs, 0), normalised to sum to 1.
- IC_IR weights: w_k ∝ max(mean IC / monthly standard deviation of IC, 0), normalised.
- Also reported: the correlations between the three factors' monthly ICs, and the average cross-sectional rank correlation between the three scores inside the pool.

### (b) Shrinkage regression with 1/2, 1/4, 1/4 as the prior

- Stack the 59 months. Dependent variable y: the percentile rank of the next-month return inside the pool, minus 0.5. Regressors x: the three scores minus 0.5.
- Let p = (1/2, 1/4, 1/4). First find, on the same training data, the best scale c along p (the slope of y on x·p; set to 0 if negative).
- Objective: Σ(y − x·β)² + λ·N·v·‖β − c·p‖², with v = 1/12 (the variance of a uniform score), so that λ = 1 means roughly "trust the data and the prior equally".
- Weights: w(λ) = max(β, 0), normalised. λ = 0 is ordinary regression (data only); λ → ∞ returns 1/2, 1/4, 1/4.
- λ grid: 0, plus 25 log-spaced points between 0.01 and 100.
- Cross-validation in time order: estimate on all months before year Y, test on the months of year Y, for Y = 2016, 2017, 2018, 2019. Score = the mean monthly IC of the composite over the test months (47 in all); standard error = the standard deviation of those 47 monthly ICs / √47.
- Choice of λ: the one-standard-error rule, that is, the largest λ whose score is at least "the best score minus the standard error at the best point".
- **Stated plainly:** when the scores cannot be told apart, the one-standard-error rule leans toward the prior by construction. The best-scoring λ and its weights are therefore reported as well. If the rule picks the largest value on the grid, the conclusion reads "the data give no reason to leave the prior", not "the data support the prior".
- Sensitivity (reported, not used for the choice): leave-one-year-out cross-validation (5 folds).

### (c) Block bootstrap

- Circular block bootstrap over the 59 months, block length 3 months (matching the 3 lags of the Round 6 Newey–West t-values), 10,000 resamples, random seed 585.
- After each resample, recompute the IC weights (main figure) and also the IC_IR weights and the ordinary-regression weights (tables).
- Reported: the full-sample estimate (the centre), 68% and 90% intervals for each weight, the share of resamples with a dollar-volume weight of at least 0.5, and the share on the boundary of the triangle.
- Where F1, equal weights and Version 4.1 (dollar volume only) sit in the distribution: Mahalanobis distance from the bootstrap covariance of (w_dollar volume, w_gross profitability), reported as "the share of resamples farther from the centre than this point".
- Sensitivity: block lengths 1 and 6.

## 4. Backtests and the decision rule

- Run one QC backtest for each of two learned weight sets: the IC weights and the set chosen by the shrinkage regression. Weights are rounded to three decimals. Everything else is identical to F1 (pool of 50, 15 holdings, buffer 30, dollar-volume weighting, 20% cap per stock, 15% volatility cap, 10 bp per side).
- If the one-standard-error rule picks the largest value on the grid (weights equal to F1), that set is not rerun; the best-scoring λ is run instead as a contrast.
- Periods: training, the two veto periods (2009-08 to 2014-12, and 2000–2009), and 2020-01 to 2026-10.
- **Decision:** learned weights replace F1 only if both hold:
  1. the training-period Sharpe exceeds F1's (1.094) by more than 0.05;
  2. both veto periods are passed (veto lines as in `18_round6_protocol.md`).
  Otherwise F1 stays, and the learned weights are reported as a robustness check only.
- If both sets qualify, take the one with the higher training-period Sharpe; no second round of search.

## 5. Methods considered and not used

- **Non-linear models (trees, neural networks):** the sample is about 3,000 stock-months and 3 features, far below what these methods need (Gu, Kelly & Xiu 2020 used about 30,000 stocks, 60 years and 94 features).
- **Dynamic weights (re-estimated monthly or yearly):** one set of weights is already poorly estimated from 59 months; estimating in pieces can only be worse, and it adds a new parameter (the window length).
- **Optimising the backtest Sharpe directly:** see the start of Section 3.
- **Mean-variance optimal factor combination:** it needs the covariance of factor returns, with the same sample-size problem; equal or simple weights usually do no worse in small samples (DeMiguel, Garlappi & Uppal 2009).

## 6. About the period from 2020 onward

F1 has already been run over 2020-01 to 2026-10, and the weight grid for that period has been seen. Results of new weights over that period are for reference only: **not out of sample**, and not part of the decision.

## 7. Part two: the holdings-count experiment

- F1 weights unchanged; 5, 10, 15 and 20 holdings; the buffer is always twice the number of holdings (10, 20, 30, 40); all other rules as in F1.
- First check the buffer Round 6 used for 10 and 20 holdings; if it differs from "twice", say so in the report and rerun with this protocol's rule.
- Report, for the training period and both veto periods: CAGR, Sharpe, maximum drawdown, turnover, and the effective number of holdings (1/Σw²).
- 25 or more holdings are not run separately: the buffer would cover the whole pool of 50. The Round 6 F3 result (top 30 all held) is cited for reference.
- **15 holdings remains the main version.** It changes only if another count beats it by more than 0.05 in training-period Sharpe and passes both veto periods.

## 8. Deviations

Anything done differently from this protocol is listed in its own section of the report.
