# Round 5 execution protocol

This page was written before any new Round 5 component was run (2026-11-03). The plan comes from [13](13_round5_proposal.md), with four adjustments:
- Leverage is allowed, with a cap of 1.2–1.4x;
- Whether the trend sleeve uses futures or ETFs is chosen by the rule written in advance in Section 3;
- Any shorting method is allowed, but each one must be compared;
- The total-volatility target is made a continuous function and plotted, over a range of 8%–20%, not exceeding 25%.

## 0. Data discipline

1. **All reported numbers come from QC backtests.** The portfolio layer's continuous curve is synthesized from the daily NAV of each sleeve's QC backtest (Section 4), then spot-checked on QC with the complete portfolio algorithm (Section 5).
2. **Selection looks only at the 2015–2019 training period.** 2009-08 to 2014-12 and 2000–2009 are used only to veto, not to pick parameters.
3. **Data from 2020 onward: run once only after the freeze.** Visualizations also plot only periods through 2019.
4. **All trials are counted** (Section 6), and the deflated Sharpe ratio (DSR) is computed at the end.

## 1. Equity sleeve: residual momentum + Black–Litterman (document 13, Section 3.1)

The common parts follow Version 4.1:
- The universe is SPY constituents, rebalanced on the first trading day of each month;
- 15% total-volatility cap (21-day window), trading only when the ratio changes by more than 10%;
- Fills at the closing price, 10 bp one-way, idle cash in BIL.

| Code | Universe | Signal | Weights |
|---|---|---|---|
| E0 | Top 15 by dollar volume, sold only after dropping out of the top 30 | None | By dollar volume, single stock ≤ 20% (this is Version 4.1) |
| E1 | Top 50 by dollar volume | None | By dollar volume, single stock ≤ 20% |
| E2 / E3 / E4 | Top 50 by dollar volume | Residual momentum | Black–Litterman, view strength k = 0.5 / 1 / 2 |
| E5 | The 15 stocks with the highest residual momentum in the top 50 by dollar volume, sold only after dropping out of the top 30 | Residual momentum | By dollar volume, single stock ≤ 20% |

**Residual momentum** (Blitz, Huij & Martens 2011)
- Regress the monthly returns of the past 36 months on three factors. All factors are built from QC ETF data:
  - Market = SPY;
  - Size = IWM − SPY;
  - Value = IWD − IWF.
- Take the residuals from month t−12 to t−2, and use "sum of residuals ÷ residual standard deviation" as the score.
- At least 24 months of data are required. Scores are standardized cross-sectionally and truncated at ±3.

**Black–Litterman**
- Covariance Σ: Ledoit–Wolf shrinkage estimate from daily returns over the past 252 trading days, annualized.
- Prior: δ = 2.5, τ = 0.05, with implied returns Π = δΣw computed from dollar-volume weights.
- Views: P = I, Q = Π + k · sd(Π) · z, where z is the residual momentum score; Ω = diag(τΣ).
- Weights: Using the posterior mean and posterior covariance, solve max w′μ − (δ/2) w′Σw, subject to fully invested, long-only, single stock ≤ 20%.
- The Gârleanu–Pedersen turnover penalty written in document 13 is replaced by the same trading threshold as Version 4.1. The reason is one less parameter to tune.

**Selection rule**
- Among E1–E5, take the one with the highest training-period Sharpe and call it E\*. It is adopted only if all four conditions below hold; otherwise keep E0:
  1. Training-period Sharpe ≥ E0 + 0.05;
  2. If it is Black–Litterman, the adjacent k must also be ≥ E0 + 0.02, so that it is not an isolated spike;
  3. 2009-08 to 2014-12: Sharpe ≥ E0 − 0.10, max drawdown ≤ E0 + 5 percentage points;
  4. 2000–2009 (QC full-market universe, top 500 by dollar volume): max drawdown ≤ E0's 52.7% + 5 percentage points. This test is run only for E\*.

## 2. Risk-control tool comparison (document 13, Section 3.3)

The base is always E0's stock selection and weights, with the same trigger: the equity portfolio's 21-day volatility σ̂ exceeds 15%. The fraction to hedge is h = 1 − 15%/σ̂, which is the fraction Version 4.1 sells.

| Code | Approach |
|---|---|
| H0 | No cap |
| H1 | Selling stocks (Version 4.1) |
| H2 | Stocks unchanged, shorting E-mini S&P 500 (ES) futures: N = h · β · V / (F × 50). β is the equity portfolio's 252-day β to SPY; adjust only when h changes by more than 0.10 |
| H3 | Stocks unchanged, buying SPY put spreads: about 3 months to expiry, buy a put with a strike of about 90% and sell a put at about 80%, notional amount h · β · V. Hold to expiry; top up monthly when the required notional amount grows. QC options data starts in 2012 |

- **Compare only in the 2015–2019 training period.**
- **Metric:** Annualized return given up per 1 percentage point cut in max drawdown, that is, (annualized_H0 − annualized_Hx) ÷ (drawdown_H0 − drawdown_Hx).
- **Adoption rule:** H2 or H3 replaces H1 in the final version only if training-period Sharpe ≥ H1 + 0.03 and max drawdown ≤ H1 + 1 percentage point.

## 3. Trend sleeve (document 13, Section 3.2)

| Code | Instruments | Signal | Direction |
|---|---|---|---|
| T1 / T2 | 11 ETFs (Step 0, code unchanged) | 12-month / 1-3-12-month blend | Long-only |
| T3 / T4 | Same as above | 12-month / 1-3-12-month blend | Long-short |
| T5 / T6 | 28 futures | 12-month / 1-3-12-month blend | Long-short |

**Futures instruments** were picked by liquidity and by whether data exists since 2009, without looking at any returns:

| Category | Instruments |
|---|---|
| Equity indices | ES, NQ, YM, NKD |
| Treasuries | ZF, ZN, ZB |
| FX | 6E, 6J, 6B, 6A, 6C, 6S |
| Energy | CL, NG, HO, RB |
| Metals | GC, SI, HG, PL |
| Agriculture | ZC, ZW, ZS, ZL, LE, HE, SB |

**Rules for the futures sleeve** match Step 0:
- Monthly rebalancing. The signal is the sign of the return (futures returns are already excess returns).
- Each instrument's position is 40% ÷ 60-day volatility ÷ 28. Total notional exposure does not exceed 3 times NAV.
- Signals use continuous contracts rolled by open interest with backward ratio adjustment. Trade the current most-active contract, closing the old one and opening the new one at each roll.
- Execute on hourly data, placing orders at 10:00 (US Eastern) on the first trading day of each month.
- Costs are 3 bp one-way on notional amount, and rolls count too. Idle cash goes in BIL.

**Retention criteria** (already fixed in document 13, relative to E\*, training period 2015–2019):
1. Monthly return correlation with E\* ≤ 0.5;
2. After combining with E\* by equal risk contribution (ERC) (no leverage, no total-volatility target), training-period Sharpe is no lower than E\* alone;
3. In E\*'s worst 12 months, the trend sleeve's average return is positive.

**Selection rule:**
- Among the candidates that pass, take the one with the highest portfolio training-period Sharpe;
- If the gap to second place is under 0.02, choose the ETF version (simpler, and cheaper in live trading);
- If none pass, add no trend sleeve.

## 4. Portfolio layer (document 13, Sections 3.4 and 4.4)

- **Allocation:** Equal risk contribution from the two sleeves. With two sleeves, this means weighting by the inverse of 63-day volatility.
  - Recomputed monthly, trading only when a sleeve deviates from its target by more than 20% (relative);
  - Hierarchical risk parity (with two sleeves, the same as inverse-variance weights) serves only as a comparison.
- **Total-volatility target:** Scale k = min(L, σ\* ÷ 21-day volatility of the unlevered portfolio), trading only when k changes by more than 0.10.
- **Leverage cap L:** 1.0, 1.2, 1.3, 1.4.
  - Any cash shortfall is borrowed at the BIL return + 1%/year;
  - ETF shorts pay a stock-borrow fee of 0.5%/year;
  - Futures use no cash, only margin.
- **Continuous function:** σ\* from 8% to 20%. Plots use a step of 0.25%, and decisions use a step of 0.5%.

**How to choose σ\* and L**: Take the combination that meets all four conditions below, choosing the smallest L first, then the smallest σ\*.
1. Training-period annualized return ≥ SPY over the same period + 2 percentage points (SPY is 11.6%, so it must be ≥ 13.6%);
2. Training-period max drawdown ≤ SPY over the same period (19.4%);
3. Stress-period max drawdown ≤ SPY over the same period, in both 2009-08 to 2014-12 and 2000–2009. There is no futures data for 2000–2009, so the futures sleeve is replaced by the ETF long-short version with the same signal;
4. σ\* ± 1% (same L) also meets conditions 1–3.

If no combination qualifies, take L = 1.0 and, among the σ\* that meet conditions 2 and 3, take the one with the highest training-period annualized return, and state clearly that under the rules it cannot beat SPY.

## 5. The final version

- Write the chosen components into one complete QC algorithm and run three points over the training period: the chosen σ\* and 2% above and below it. Compare with the synthesized results from Section 4.
  - If the QC result at the chosen point does not meet the conditions in Section 4, move σ\* on QC in steps of 0.5% by the same rules.
- After the freeze, 2020-01 to 2026-10 is run once only, and the continuous 2015–2026 period is run at the same time.
- Report: compare with SPY and Version 4.1, and list scale, long equity exposure and futures notional exposure separately.

## 6. Trial count

| Source | Configurations |
|---|---:|
| Round 4 grid | 19,520 |
| Round 5 risk-control research | 1,620 |
| This round's equity sleeve | 6 |
| This round's risk-control tools | 4 |
| This round's trend sleeve | 6 |
| This round's portfolio layer (25 σ\* × 4 L) | 100 |

The deflated Sharpe ratio (DSR) is reported using both the full configuration count and the effective number of independent trials.

## 7. Records

QC project IDs and backtest IDs are recorded in `results_round5/qc_backtests_round5b.json`. Each sleeve's daily NAV is retrieved from QC charts and stored in `results_round5/daily/`.
