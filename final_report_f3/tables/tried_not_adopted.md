# Versions tried in Round 9 and not adopted

<!-- table: main -->
| Version | What it changes | 2010–2019: return / Sharpe / max drawdown | 2020–2026 (reference) | Why it is not the main version |
|---|---|---|---|---|
| F3 (reference) | Five sectors, 15 names, dollar-volume sizing | 14.4% / 1.07 / 17.1% | 20.4% / 1.07 / 20.2% | — |
| F1 (reference) | No sector step | 14.1% / 0.96 / 18.9% | 17.9% / 0.91 / 22.9% | — |
| Eleven sectors, 15 names | All eleven sectors instead of five | 13.6% / 0.98 / 16.6% | 11.6% / 0.59 / 25.3% | Most sectors get a single stock; return and Sharpe below F3 in both periods |
| Eleven sectors, 20 names | All eleven sectors, 20 names | 12.2% / 0.90 / 16.6% | 13.3% / 0.69 / 21.4% | Sector weights close to the index; return below SPY in both periods |
| Five sectors, 20 names | 20 names instead of 15 | 14.1% / 1.06 / 16.2% | 17.6% / 0.90 / 24.7% | Similar on 2010–2019, lower afterwards; 15 names keeps the book of the original design |
| Three-indicator sizing | Money within a sector split by all three indicators, same stocks | 13.5% / 1.02 / 16.7% | 18.9% / 1.00 / 20.7% | Lower concentration and lower return; the team keeps dollar-volume sizing, the original idea of the strategy (Section 8.4) |
| Other sizing rules within the sector (3) | Eleven sectors, 20 names; by composite score, equal weights, or quality ranks only | 11.5% to 11.7% / 0.85 to 0.87 / 16.0% to 16.5% | 13.3% to 13.8% / 0.71 to 0.74 / 20.4% to 20.8% | Return below SPY in both periods |
| Sector weights from the index | Eleven sectors, 20 names; sector money = SPY sector weights | 12.5% / 0.94 / 15.0% | not run | Rejected by the team: too close to holding the index |
| Score weights re-estimated on 2010–2019 | F1 structure; weights 0.072 / 0.385 / 0.543 implied by ten-year information coefficients | 15.7% / 1.07 / 17.5% | not run | Not distinguishable from the weights in use, and fitted on the same ten years it is tested on |

Notes.

- Three figures = annualised return / Sharpe ratio / maximum drawdown. Every version keeps the 15% volatility cap, monthly rebalancing and 10 bp per side.
- The rows come from batches run on different days; the platform revised some data between them, so compare each row with the reference rows only to the first decimal. The index-weight version and the re-estimated score weights were run before 2026-12-05 and were not repeated.
- In the eleven-sector version with 15 names, 7.8 of the 11 sectors held a single stock on average in 2010–2019 and 9.1 in 2020–2026.
- The credit-spread switch is not in this table; it is discussed in Section 6.
- Source: QuantConnect native backtests, projects `R9 Sector` (40439778) and `R9 Ten Year` (40431304): `round9/tables/c_g_stats.csv`, `c_f_periods.csv`, `c_x_stats.csv`, `c_stats.csv`, `a_stats.csv`. The log of all Round 9 runs, including failed and cancelled ones, is `round9/attempts_C.csv` and `round9/attempts.csv`.
