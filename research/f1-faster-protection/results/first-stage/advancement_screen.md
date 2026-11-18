# Advancement screen

The plan's provisional screen allows at most a 0.05 Sharpe reduction in each core window, requires at least 20% lower maximum drawdown in two windows including IS, limits any drawdown or duration worsening to 10% across all six windows, and requires both stress returns above −15%. These are research thresholds, not investment guarantees.

| Candidate | Sharpe budget | ≥20% DD reduction in 2 incl. IS | No >10% DD/duration worsening | Stress returns | Advance screen |
|---|:---:|:---:|:---:|:---:|:---:|
| DD3 | Fail | Pass | Fail | Pass | Fail |
| DD5 | Fail | Pass | Fail | Pass | Fail |
| DD5_REC90_2 | Fail | Fail | Fail | Pass | Fail |
| EW94 | Fail | Fail | Fail | Pass | Fail |
| EW85 | Fail | Fail | Fail | Pass | Fail |
| PUT12 | Pass | Fail | Fail | Pass | Fail |
| PUT24 | Fail | Fail | Fail | Pass | Fail |
| B4_DD3 (control only) | Pass | Pass | Pass | Pass | Pass |
| B4_DD5_REC90_2 (control only) | Pass | Fail | Pass | Pass | Fail |

## Interpretation

`B4_DD3` meets the numeric screen as a constant-exposure control, but it is not a time-varying protection signal: it holds the original F1 target to 71.2% of its original size in every window. This result indicates that simply holding less stock explains a strong part of the risk reduction; compare it with dynamic `DD3` before attributing the improvement to timing.

None of the six frozen signal variants meets every advancement gate. `DD3` and `DD5` materially reduce drawdown in the training and 2022 windows, but their Sharpe costs and longer training drawdowns exceed the provisional budget. `DD5_REC90_2` lowers training drawdown and shortens its training recovery relative to DD5, but it still misses the Sharpe and multiple-window drawdown gates.

## Window-by-window changes

Sharpe and drawdown changes are relative to B0. Duration change is candidate minus B0 in months; positive means longer underwater.

| Candidate | Window | Δ Sharpe | Max DD reduction | Duration change | Net return |
|---|---|---:|---:|---:|---:|
| DD3 | is | -0.284 | +20.2% | +8.87 mo | 51.99% |
| DD3 | oos_a | -0.336 | +28.0% | +0.13 mo | 18.12% |
| DD3 | oos_b | -0.302 | +30.3% | +0.00 mo | -7.51% |
| DD3 | oos_c | +0.393 | +8.8% | +0.66 mo | 11.78% |
| DD3 | stress_covid | — | — | — | 6.15% |
| DD3 | stress_liberation | — | — | — | 2.90% |
| DD5 | is | -0.181 | +26.6% | +9.03 mo | 71.73% |
| DD5 | oos_a | -0.181 | +15.8% | +0.39 mo | 20.32% |
| DD5 | oos_b | -0.327 | +26.4% | +0.00 mo | -7.98% |
| DD5 | oos_c | -0.007 | +1.3% | +1.12 mo | 9.90% |
| DD5 | stress_covid | — | — | — | 8.95% |
| DD5 | stress_liberation | — | — | — | 1.59% |
| DD5_REC90_2 | is | -0.105 | +32.7% | +3.02 mo | 82.33% |
| DD5_REC90_2 | oos_a | -0.007 | +15.8% | +0.13 mo | 22.28% |
| DD5_REC90_2 | oos_b | -0.470 | +18.3% | +0.00 mo | -8.97% |
| DD5_REC90_2 | oos_c | +0.040 | +1.3% | +0.82 mo | 10.37% |
| DD5_REC90_2 | stress_covid | — | — | — | 11.00% |
| DD5_REC90_2 | stress_liberation | — | — | — | 4.06% |
| EW94 | is | -0.014 | -0.9% | +0.69 mo | 113.32% |
| EW94 | oos_a | +0.020 | +14.0% | +0.00 mo | 22.46% |
| EW94 | oos_b | -0.171 | -13.0% | +0.00 mo | -12.73% |
| EW94 | oos_c | -0.258 | -7.2% | +0.66 mo | 7.42% |
| EW94 | stress_covid | — | — | — | 7.94% |
| EW94 | stress_liberation | — | — | — | 1.32% |
| EW85 | is | +0.007 | +0.5% | -1.48 mo | 115.03% |
| EW85 | oos_a | -0.187 | +10.8% | +0.00 mo | 21.04% |
| EW85 | oos_b | +0.050 | -8.9% | +0.00 mo | -12.12% |
| EW85 | oos_c | -0.542 | -29.9% | +1.12 mo | 5.44% |
| EW85 | stress_covid | — | — | — | 12.73% |
| EW85 | stress_liberation | — | — | — | 2.81% |
| PUT12 | is | -0.037 | +5.6% | +0.13 mo | 108.43% |
| PUT12 | oos_a | -0.040 | +1.7% | +0.00 mo | 23.17% |
| PUT12 | oos_b | +0.036 | -3.8% | +0.00 mo | -11.67% |
| PUT12 | oos_c | -0.044 | -20.4% | +0.07 mo | 10.18% |
| PUT12 | stress_covid | — | — | — | 10.52% |
| PUT12 | stress_liberation | — | — | — | 3.58% |
| PUT24 | is | -0.079 | +10.2% | +0.46 mo | 99.89% |
| PUT24 | oos_a | -0.089 | +3.4% | +0.00 mo | 22.52% |
| PUT24 | oos_b | +0.078 | +0.3% | +0.00 mo | -11.20% |
| PUT24 | oos_c | -0.090 | -20.7% | +0.07 mo | 9.71% |
| PUT24 | stress_covid | — | — | — | 10.05% |
| PUT24 | stress_liberation | — | — | — | 3.24% |
| B4_DD3 | is | +0.002 | +27.8% | -5.13 mo | 78.54% |
| B4_DD3 | oos_a | -0.002 | +30.2% | -1.25 mo | 17.51% |
| B4_DD3 | oos_b | -0.006 | +23.9% | +0.00 mo | -8.57% |
| B4_DD3 | oos_c | +0.005 | +15.6% | -0.03 mo | 8.25% |
| B4_DD3 | stress_covid | — | — | — | 7.77% |
| B4_DD3 | stress_liberation | — | — | — | 3.30% |
| B4_DD5_REC90_2 | is | +0.001 | +12.2% | +0.00 mo | 100.00% |
| B4_DD5_REC90_2 | oos_a | -0.000 | +13.4% | +0.00 mo | 20.99% |
| B4_DD5_REC90_2 | oos_b | -0.002 | +6.3% | +0.00 mo | -10.55% |
| B4_DD5_REC90_2 | oos_c | +0.003 | -4.3% | -0.03 mo | 9.60% |
| B4_DD5_REC90_2 | stress_covid | — | — | — | 9.54% |
| B4_DD5_REC90_2 | stress_liberation | — | — | — | 3.58% |
