# Rules tried in Rounds 7 and 8 and not adopted (on the F1 structure)

<!-- table: main -->
| What was tried | Rule | 2000–October 2026: return / Sharpe / max drawdown | 2015–October 2026 | Why it was not adopted |
|---|---|---|---|---|
| F1 (reference) | Dollar volume + quality, 15% volatility cap | 9.8% / 0.62 / 51.3% | 18.1% / 1.02 / 22.8% | — |
| F2 (reference) | F1 + credit-spread switch with halving | 8.7% / 0.64 / 36.9% | 15.6% / 1.03 / 18.8% | Discussed in Section 6 |
| Long-short trend lines on individual stocks | Each candidate is bought and sold on its own trend line | 3.5% / 0.30 / 38.0% | 8.3% / 0.67 / 17.9% | Lowest return and Sharpe of the versions tested; no sign in this pool that the lines predict the next month |
| Trend-line protection on F1 | Exposure capped at 50% when SPY is in a confirmed downtrend; holdings in a downtrend are sold | 6.4% / 0.55 / 23.9% | 10.7% / 0.78 / 17.3% | Smaller drawdown, which came from holding less; return and Sharpe below F1 |
| Unemployment switch | Reduce when the unemployment rate is above its 12-month average | 9.6% / 0.66 / 40.1% | 15.7% / 0.92 / 22.8% | Higher Sharpe than F1 over the full period, lower after 2015 |
| Sahm-rule switch | Reduce when the real-time Sahm indicator is at or above 0.50 | 9.7% / 0.64 / 44.4% | 16.8% / 0.96 / 22.8% | Same pattern: close to F1 over the full period, lower Sharpe after 2015 |
| Dynamic-exposure rules (38) | Market-level rules that vary exposure with the credit spread, the SPY trend line or other market signals; simulated locally, not backtests | 5.8% to 10.2% / 0.50 to 0.68 / 24.9% to 45.6% | 10.4% to 17.8% / 0.85 to 1.04 / 10.6% to 22.8% | None distinguishably higher than F2 in either period |

Notes.

- Three figures = annualised return / Sharpe ratio / maximum drawdown. These are the Round 8 results, carried unchanged from the Round 8 report (`tables/round8_carried/T9_tried_not_adopted.csv`, `T9_local_dynamic_exposure.csv`): four QuantConnect native backtests per version (2000–2009, 2009–2014, 2015–2019, 2020–October 2026) joined end to end, run in November 2026. They were not re-run in Round 9, and the platform has revised some data since, so they are not comparable to the second decimal with the Round 9 tables.
- The dynamic-exposure rules were simulated locally by applying exposure multipliers to the native F1 daily returns; the row gives the range across the rules.
- Trend line = the long-short line built from fast and slow moving averages; "confirmed downtrend" is its down state.
