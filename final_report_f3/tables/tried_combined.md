# What we tried and did not adopt: one line each

<!-- table: main -->
| What was tried | Rule | Tested on | Return / Sharpe / max drawdown | Reference on the same period | Why it was not adopted |
|---|---|---|---|---|---|
| Long-short trend lines on individual stocks | Each candidate is bought and sold on its own trend line | 2000–Oct 2026, on F1 | 3.5% / 0.30 / 38.0% | F1: 9.8% / 0.62 / 51.3% | Lowest return and Sharpe of the versions tested; no sign in this pool that the lines predict the next month |
| Trend-line protection on F1 | Exposure capped at 50% when SPY is in a confirmed downtrend; holdings in a downtrend are sold | 2000–Oct 2026, on F1 | 6.4% / 0.55 / 23.9% | F1: 9.8% / 0.62 / 51.3% | Smaller drawdown, which came from holding less; return and Sharpe below F1 |
| Unemployment switch | Reduce when the unemployment rate is above its 12-month average | 2000–Oct 2026, on F1 | 9.6% / 0.66 / 40.1% | F1: 9.8% / 0.62 / 51.3% | Higher Sharpe than F1 over the full period, lower after 2015 |
| Sahm-rule switch | Reduce when the real-time Sahm indicator is at or above 0.50 | 2000–Oct 2026, on F1 | 9.7% / 0.64 / 44.4% | F1: 9.8% / 0.62 / 51.3% | Same pattern: close to F1 over the full period, lower Sharpe after 2015 |
| Dynamic-exposure rules (38) | Market-level rules that vary exposure with the credit spread, the SPY trend line or other market signals; simulated locally, not backtests | 2000–Oct 2026, on F1 | 5.8% to 10.2% / 0.50 to 0.68 / 24.9% to 45.6% | F2: 8.7% / 0.64 / 36.9% | None distinguishably higher than F2 in either period |
| Eleven sectors, 15 names | All eleven sectors instead of five | 2010–2019 | 13.6% / 0.98 / 16.6% | F3: 14.4% / 1.07 / 17.1% | Most sectors get a single stock; return and Sharpe below F3 in both periods |
| Eleven sectors, 20 names | All eleven sectors, 20 names | 2010–2019 | 12.2% / 0.90 / 16.6% | F3: 14.4% / 1.07 / 17.1% | Sector weights close to the index; return below SPY in both periods |
| Sector weights from the index | Eleven sectors, 20 names; sector money = SPY sector weights | 2010–2019 | 12.5% / 0.94 / 15.0% | F3: 14.4% / 1.07 / 17.1% | Rejected by the team: too close to holding the index |
| Five sectors, 20 names | 20 names instead of 15 | 2010–2019 | 14.1% / 1.06 / 16.2% | F3: 14.4% / 1.07 / 17.1% | Similar on 2010–2019, lower afterwards; 15 names keeps the book of the original design |
| Three-indicator sizing | Money within a sector split by all three indicators, same stocks | 2010–2019 | 13.5% / 1.02 / 16.7% | F3: 14.4% / 1.07 / 17.1% | Lower concentration and lower return; the team keeps dollar-volume sizing, the original idea of the strategy (Section 8.4) |
| Other sizing rules within the sector (3) | Eleven sectors, 20 names; by composite score, equal weights, or quality ranks only | 2010–2019 | 11.5% to 11.7% / 0.85 to 0.87 / 16.0% to 16.5% | F3: 14.4% / 1.07 / 17.1% | Return below SPY in both periods |
| Score weights re-estimated on 2010–2019 | F1 structure; weights 0.072 / 0.385 / 0.543 implied by ten-year information coefficients | 2010–2019 | 15.7% / 1.07 / 17.5% | F1: 14.1% / 0.96 / 18.9% | Not distinguishable from the weights in use, and fitted on the same ten years it is tested on |

Notes.

- Composed from `tried_earlier_rounds.md` (Rounds 7 and 8, results carried from the Round 8 report) and `tried_not_adopted.md` (Round 9); the cells are copied from those two tables, nothing is recomputed. See their notes for periods, batches and sources.
- Rows from different rounds were run on different periods and on different days of platform data: compare a row with its own reference only.
