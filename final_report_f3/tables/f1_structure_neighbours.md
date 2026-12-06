# Neighbouring parameter values on the F1 structure, 2010–2019

<!-- table: main -->
| Parameter | Setting | Annualised return | Sharpe | Max drawdown | Sharpe minus the setting used [95% interval] |
|---|---|---|---|---|---|
| Score weights (dollar volume / gross profitability / low accruals) | 0.50 / 0.25 / 0.25 (used) | 14.1% | 0.96 | 18.9% | — |
| Score weights (dollar volume / gross profitability / low accruals) | 0.35 / 0.35 / 0.30 | 14.4% | 0.98 | 18.9% | +0.02 [−0.06, +0.11] |
| Score weights (dollar volume / gross profitability / low accruals) | Equal thirds | 14.4% | 0.98 | 19.5% | +0.02 [−0.06, +0.11] |
| Score weights (dollar volume / gross profitability / low accruals) | 0.072 / 0.385 / 0.543 (implied by 2010–2019 information coefficients) | 15.7% | 1.07 | 17.5% | +0.12 [−0.07, +0.29] |
| Score weights (dollar volume / gross profitability / low accruals) | Dollar volume only | 14.0% | 0.97 | 19.0% | +0.01 [−0.09, +0.11] |
| Score weights (dollar volume / gross profitability / low accruals) | Quality only (0 / 0.5 / 0.5) | 15.5% | 1.06 | 18.6% | +0.11 [−0.10, +0.30] |
| Volatility cap | 10% | 10.0% | 0.88 | 13.8% | −0.08 [−0.19, +0.03] |
| Volatility cap | 12.5% | 12.3% | 0.93 | 16.7% | −0.03 [−0.10, +0.03] |
| Volatility cap | 15% (used) | 14.1% | 0.96 | 18.9% | — |
| Volatility cap | 17.5% | 15.4% | 0.98 | 20.1% | +0.02 [−0.02, +0.07] |
| Volatility cap | 20% | 16.0% | 0.97 | 21.9% | +0.01 [−0.06, +0.09] |
| Volatility cap | No cap | 17.4% | 0.92 | 29.6% | −0.04 [−0.20, +0.12] |
| Number of names (pool 50) | 10 | 16.2% | 1.07 | 18.8% | +0.11 [−0.02, +0.24] |
| Number of names (pool 50) | 15 (used) | 14.1% | 0.96 | 18.9% | — |
| Number of names (pool 50) | 20 | 13.9% | 0.97 | 18.6% | +0.01 [−0.09, +0.11] |
| Candidate pool (15 names) | 30 | 14.4% | 0.98 | 19.0% | +0.02 [−0.05, +0.09] |
| Candidate pool (15 names) | 50 (used) | 14.1% | 0.96 | 18.9% | — |
| Candidate pool (15 names) | 75 | 13.6% | 0.94 | 19.5% | −0.02 [−0.10, +0.07] |
| Candidate pool (15 names) | 100 | 14.3% | 0.97 | 19.4% | +0.01 [−0.08, +0.10] |

Notes.

- Each row changes one setting of F1 (no sector step: top-50 dollar-volume pool, 15 names, dollar-volume sizing, 15% volatility cap) and leaves the rest. These runs were made before the sector step; F3 uses the same score weights, the same cap and the same number of names.
- Quality only: the composite score uses gross profitability and low accruals only; dollar volume still defines the pool and the weights.
- Definitions. Annualised return = (1 + period return)^(252 / trading days) − 1; Sharpe = annualised mean over standard deviation of daily returns in excess of the daily return of BIL; maximum drawdown is measured from the running peak of daily equity, the starting value included; drawdown duration = longest run of consecutive trading days below the previous peak, divided by 21.
- Sharpe differences: paired circular block bootstrap of daily excess returns, 21-day blocks, 5,000 draws, seed 585; 95% interval in brackets. An interval that includes zero means the two cannot be told apart.
- Source: QuantConnect native backtests, project `R9 Ten Year` (40431304), run 2026-12-03, 2010-01-04 to 2019-12-31 (`round9/tables/a_stats.csv`, `a_diff.csv`; report `round9/第九轮A_十年重估报告.md`). The platform revised some data between that batch and the batch of 2026-12-05; F1 is the same at the precision printed here.
