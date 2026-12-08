# Sector ETF ML experiment: shallow GBDT and capped HRP

**The primary development comparison does not support replacing Elastic Net with GBDT. HRP shortened the longest recovery episode, but did not outperform the simple inverse-variance control on return or Sharpe.** This additive experiment does not change the repository's submitted strategy.

[中文完整解读](report_zh.md) · [Frozen protocol](protocol.md) · [Reproduction](REPRODUCTION.md) · [Sources](references.md)

## Primary forward development comparison, 2015–2019

| Arm | Net total return | Net CAGR | Sharpe | Max DD | Longest DD, days | Turnover/year | Daily vol |
|---|---:|---:|---:|---:|---:|---:|---:|
| B: Elastic Net | 53.92% | 9.02% | 0.754 | 13.97% | 414 | 2.38× | 0.700% |
| EW: Equal weight | 47.98% | 8.17% | 0.681 | 15.72% | 414 | 1.14× | 0.702% |
| G: Shallow GBDT | 43.52% | 7.51% | 0.625 | 16.05% | 566 | 4.60× | 0.703% |
| H: Capped HRP | 48.11% | 8.19% | 0.706 | 15.57% | 333 | 1.81× | 0.674% |
| IV: Capped inverse variance | 50.09% | 8.47% | 0.724 | 15.64% | 377 | 1.17× | 0.682% |

All metrics are after 10bp costs on every ETF/BIL fill. Sharpe uses a matched BIL adjusted-return proxy. Turnover is half absolute filled notional divided by prior-close NAV, annualized, including BIL. Drawdown duration uses calendar days; all longest episodes in this table recovered. Monthly allocation and the existing daily volatility cap are common across arms. Native financing costs were zero.

![Primary comparison](results/primary_comparison.png)

Continuous accounts span 2010–2019. B/G use the original momentum fallback during 2010–2014, then quarterly expanding model fits from 2015. The five previously viewed course OOS/stress windows were not used. These are forward-generated predictions within already-observed historical development data, not a new untouched test set.

## Attribution

- **G−B:** −10.40 percentage points total return, −0.129 Sharpe, +2.09 pp maximum drawdown, +152 calendar days longest recovery, and 1.94 times turnover. G beat B in only one of the five primary years. Its mean monthly rank IC was −0.0133 and prediction R² against the trailing training-mean forecast was −0.0501%. All 20 quarterly CV selections chose depth 1 and 50 trees; the grid was not expanded after observing results.
- **H−EW:** only +0.13 pp cumulative return and +0.025 Sharpe, with 81 fewer days in the longest recovery episode. **H−IV:** −1.98 pp return, −0.017 Sharpe, 44 fewer recovery days, approximately 0.07 pp lower MDD and higher turnover. The hierarchy has no demonstrated incremental return benefit over simple variance weighting in this primary period.
- HRP's average sector HHI was 0.1272 versus IV's 0.1148. Its sector weights were more concentrated, with larger staples/utility/healthcare budgets. Do not equate the algorithm's name with an empirical diversification benefit.
- HRP had 95.75% average equity exposure versus EW's 94.10% and IV's 95.12%, while daily volatility was 0.674%, 0.702% and 0.682%, respectively. This is a modest risk-composition benefit observed alongside higher equity exposure, with the return/turnover tradeoff retained.

| Contrast | Δ Sharpe | Simultaneous 95% interval |
|---|---:|---:|
| G-B | -0.129 | [-0.336, 0.078] |
| G-EW | -0.056 | [-0.287, 0.175] |
| H-EW | +0.025 | [-0.199, 0.249] |
| H-B | -0.048 | [-0.321, 0.225] |
| H-IV | -0.017 | [-0.125, 0.091] |

Intervals jointly cover the five prespecified Sharpe contrasts at the primary 21-session block length (2,000 paired circular-block draws, seed58510). The 63-session sensitivity intervals also cross zero. They do not correct all preceding model searches or model-refitting uncertainty. A weak result is retained, not relabeled as evidence of no possible effect.

## Full 2010–2019 disclosure

| Arm | Net total return | Net CAGR | Sharpe | Max DD | Longest DD, days | Turnover/year | Daily vol |
|---|---:|---:|---:|---:|---:|---:|---:|
| B: Elastic Net | 173.62% | 10.61% | 0.867 | 15.37% | 414 | 2.69× | 0.755% |
| EW: Equal weight | 171.64% | 10.53% | 0.867 | 15.72% | 414 | 1.15× | 0.748% |
| G: Shallow GBDT | 155.13% | 9.83% | 0.807 | 16.05% | 566 | 3.80× | 0.756% |
| H: Capped HRP | 185.21% | 11.07% | 0.955 | 15.57% | 333 | 1.65× | 0.706% |
| IV: Capped inverse variance | 187.17% | 11.14% | 0.952 | 15.64% | 377 | 1.10× | 0.714% |

HRP/IV look stronger over the full decade, partly because the first half compares them against B/G's momentum fallback. Do not attribute that whole-period difference to a supervised-learning comparison. [All 65 period/arm rows](results/results.csv), [effects](results/effects.csv), [prediction diagnostics](results/prediction_summary.csv) and [yearly figure](results/yearly_returns.png) are retained.

## Implementation and verification

GBDT reuses B's seven causal features, next-session-close to t+22-close excess-return label, monthly training observations and purged annual forward CV. Four shallow-tree choices are selected on pooled prediction MSE. HRP uses 126 trailing daily returns, correlation distances, single linkage, recursive bisection and a 25% sector cap. IV uses the same covariance and cap; it is a required non-ML diagnostic. Neither H nor IV predicts returns, and these long-only policies have no independent bear-market profit mechanism.

All five native accounts completed with 2,516 sessions and zero rejected orders. Fifteen synthetic/boundary checks passed in QC. Independent risk-weight replay checked 5,032 budgets with maximum discrepancy 2.22e−16. Cash, positions, dividends, sizing, fills, costs and frozen-source provenance passed the native audits. B/EW reproduced every parent-study NAV and fill exactly; B's 52 distance-log discrepancies are at most 1.11e−16 and do not affect trading.

| Arm | QC backtest ID |
|---|---|
| B | `e2b9a88d76fb0986ce4d907c3c7ad779` |
| EW | `2523d792e657842867ca6421faffd8ff` |
| G | `1e947f45074b8bc938b64a792c6e1d47` |
| H | `2112c09683ebf134afa698818b643dd1` |
| IV | `a36316d6db8f38bfd7e0f76605faa6a9` |

Project [40675207](https://www.quantconnect.com/project/40675207), LEAN v2.5.0.0.18316. The two pre-trading initialization failures and the unchanged-input transport fix are documented in [transport_amendment.md](transport_amendment.md). Provider data and full ledgers remain in QC; generated `frozen_payload_*.py` and `execution_input.py` contain cloud-only input resources and are intentionally absent here. The manifest records their hashes. Native completion receipts may contain QC default statistics; the comparable final metrics are in `results/results.csv`.

The GBDT implementation is supervised ML and HRP is unsupervised hierarchical risk allocation. They belong in the technical research record. Actual course credit depends on the professor; complexity alone does not establish economic value. Integration into the F3 individual-stock strategy remains untested.
