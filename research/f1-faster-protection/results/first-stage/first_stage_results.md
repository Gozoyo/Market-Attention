# Faster F1 Protection: First-Stage Results

The original F1 baseline's six short-window runs are reused from the earlier saved project results. New candidates were run in project 39419064. Sharpe below is the round-six custom excess-return Sharpe; the QuantConnect Sharpe is retained in `candidate_metrics.json`.

## Validation score

Four core requirements are scored in each of the four course windows (16 checks); the two stress-window returns add two checks (18 total). The ‘baseline-fail gains’ count only requirements the baseline missed that this candidate passes. ‘New failures’ count requirements the baseline passed that this candidate misses.

| Candidate | Passed | Gains on baseline failures | New failures | Fail-distance closed |
|---|---:|---:|---:|---:|
| B0 | 13/18 | 0 | 0 | 0.000 |
| DD3 | 14/18 | 1 | 0 | 0.633 |
| DD5 | 14/18 | 1 | 0 | 0.999 |
| DD5_REC90_2 | 14/18 | 1 | 0 | 1.611 |
| EW94 | 13/18 | 0 | 0 | 0.000 |
| EW85 | 11/18 | 0 | 2 | 0.179 |
| PUT12 | 11/18 | 0 | 2 | 0.133 |
| PUT24 | 11/18 | 0 | 2 | 0.263 |
| B4_DD3 | 14/18 | 1 | 0 | 1.687 |
| B4_DD5_REC90_2 | 13/18 | 0 | 0 | 0.627 |

## Actual validation values

Underwater duration is measured in calendar days divided by 30.4375. A dagger (†) means the longest underwater episode was still open at the window end. ‘Open at end’ marks any drawdown still in progress on the final day.

### is

| Candidate | Max drawdown | Underwater | Open at end | Sharpe | Daily volatility | CAGR | Net return |
|---|---:|---:|:---:|---:|---:|---:|---:|
| B0 | 19.02% ✗ | 14.0 mo ✗ | Yes | 1.094 ✓ | 0.765% ✓ | 11.39% | 118.65% |
| DD3 | 15.18% ✗ | 22.9 mo ✗ | Yes | 0.810 ✓ | 0.633% ✓ | 8.75% | 51.99% |
| DD5 | 13.96% ✗ | 23.0 mo† ✗ | Yes | 0.914 ✓ | 0.744% ✓ | 11.44% | 71.73% |
| DD5_REC90_2 | 12.80% ✗ | 17.0 mo ✗ | Yes | 0.989 ✓ | 0.766% ✓ | 12.79% | 82.33% |
| EW94 | 19.18% ✗ | 14.7 mo ✗ | Yes | 1.080 ✓ | 0.902% ✓ | 16.39% | 113.32% |
| EW85 | 18.93% ✗ | 12.5 mo ✗ | Yes | 1.101 ✓ | 0.892% ✓ | 16.58% | 115.03% |
| PUT12 | 17.96% ✗ | 14.1 mo ✗ | Yes | 1.057 ✓ | 0.892% ✓ | 15.85% | 108.43% |
| PUT24 | 17.08% ✗ | 14.5 mo ✗ | Yes | 1.015 ✓ | 0.875% ✓ | 14.88% | 99.89% |
| B4_DD3 | 13.74% ✗ | 8.9 mo ✗ | Yes | 1.097 ✓ | 0.655% ✓ | 12.31% | 78.54% |
| B4_DD5_REC90_2 | 16.70% ✗ | 14.0 mo ✗ | Yes | 1.095 ✓ | 0.803% ✓ | 14.90% | 100.00% |

### oos_a

| Candidate | Max drawdown | Underwater | Open at end | Sharpe | Daily volatility | CAGR | Net return |
|---|---:|---:|:---:|---:|---:|---:|---:|
| B0 | 9.29% ✓ | 2.5 mo ✓ | No | 2.370 ✓ | 0.862% ✓ | 33.97% | 23.80% |
| DD3 | 6.70% ✓ | 2.7 mo ✓ | Yes | 2.034 ✓ | 0.910% ✓ | 39.89% | 18.12% |
| DD5 | 7.82% ✓ | 2.9 mo ✓ | No | 2.189 ✓ | 0.956% ✓ | 45.19% | 20.32% |
| DD5_REC90_2 | 7.82% ✓ | 2.7 mo ✓ | No | 2.363 ✓ | 0.974% ✓ | 50.01% | 22.28% |
| EW94 | 7.99% ✓ | 2.5 mo ✓ | No | 2.390 ✓ | 0.971% ✓ | 50.44% | 22.46% |
| EW85 | 8.29% ✓ | 2.5 mo ✓ | No | 2.183 ✓ | 0.996% ✓ | 46.95% | 21.04% |
| PUT12 | 9.14% ✓ | 2.5 mo ✓ | No | 2.330 ✓ | 1.031% ✗ | 52.21% | 23.17% |
| PUT24 | 8.98% ✓ | 2.5 mo ✓ | No | 2.281 ✓ | 1.023% ✗ | 50.60% | 22.52% |
| B4_DD3 | 6.49% ✓ | 1.3 mo ✓ | No | 2.368 ✓ | 0.745% ✓ | 38.44% | 17.51% |
| B4_DD5_REC90_2 | 8.05% ✓ | 2.5 mo ✓ | No | 2.370 ✓ | 0.910% ✓ | 46.83% | 20.99% |

### oos_b

| Candidate | Max drawdown | Underwater | Open at end | Sharpe | Daily volatility | CAGR | Net return |
|---|---:|---:|:---:|---:|---:|---:|---:|
| B0 | 12.04% ✗ | 5.8 mo† ✗ | Yes | -1.719 ✗ | 0.658% ✓ | -15.56% | -12.14% |
| DD3 | 8.38% ✓ | 5.8 mo† ✗ | Yes | -2.021 ✗ | 0.510% ✓ | -14.45% | -7.51% |
| DD5 | 8.85% ✓ | 5.8 mo† ✗ | Yes | -2.046 ✗ | 0.535% ✓ | -15.32% | -7.98% |
| DD5_REC90_2 | 9.84% ✓ | 5.8 mo† ✗ | Yes | -2.189 ✗ | 0.562% ✓ | -17.14% | -8.97% |
| EW94 | 13.60% ✗ | 5.8 mo† ✗ | Yes | -1.890 ✗ | 0.909% ✓ | -23.84% | -12.73% |
| EW85 | 13.11% ✗ | 5.8 mo† ✗ | Yes | -1.669 ✗ | 0.971% ✓ | -22.77% | -12.12% |
| PUT12 | 12.50% ✗ | 5.8 mo† ✗ | Yes | -1.683 ✗ | 0.929% ✓ | -21.98% | -11.67% |
| PUT24 | 12.01% ✗ | 5.8 mo† ✗ | Yes | -1.641 ✗ | 0.913% ✓ | -21.14% | -11.20% |
| B4_DD3 | 9.16% ✓ | 5.8 mo† ✗ | Yes | -1.725 ✗ | 0.673% ✓ | -16.40% | -8.57% |
| B4_DD5_REC90_2 | 11.28% ✗ | 5.8 mo† ✗ | Yes | -1.721 ✗ | 0.825% ✓ | -20.00% | -10.55% |

### oos_c

| Candidate | Max drawdown | Underwater | Open at end | Sharpe | Daily volatility | CAGR | Net return |
|---|---:|---:|:---:|---:|---:|---:|---:|
| B0 | 6.57% ✓ | 2.4 mo ✓ | Yes | 1.051 ✓ | 0.733% ✓ | 19.37% | 10.64% |
| DD3 | 5.99% ✓ | 3.1 mo ✓ | Yes | 1.444 ✓ | 0.844% ✓ | 24.73% | 11.78% |
| DD5 | 6.49% ✓ | 3.5 mo ✓ | Yes | 1.044 ✓ | 0.983% ✓ | 20.61% | 9.90% |
| DD5_REC90_2 | 6.49% ✓ | 3.3 mo ✓ | Yes | 1.091 ✓ | 0.990% ✓ | 21.63% | 10.37% |
| EW94 | 7.05% ✓ | 3.1 mo ✓ | Yes | 0.793 ✓ | 0.922% ✓ | 15.26% | 7.42% |
| EW85 | 8.54% ✓ | 3.5 mo ✓ | Yes | 0.509 ✗ | 1.005% ✗ | 11.09% | 5.44% |
| PUT12 | 7.91% ✓ | 2.5 mo ✓ | Yes | 1.007 ✓ | 1.063% ✗ | 21.21% | 10.18% |
| PUT24 | 7.93% ✓ | 2.5 mo ✓ | Yes | 0.962 ✓ | 1.057% ✗ | 20.19% | 9.71% |
| B4_DD3 | 5.55% ✓ | 2.4 mo ✓ | Yes | 1.056 ✓ | 0.764% ✓ | 17.04% | 8.25% |
| B4_DD5_REC90_2 | 6.85% ✓ | 2.4 mo ✓ | Yes | 1.054 ✓ | 0.934% ✓ | 19.94% | 9.60% |

### stress_covid

| Candidate | Max drawdown | Underwater | Open at end | Sharpe | Daily volatility | CAGR | Net return |
|---|---:|---:|:---:|---:|---:|---:|---:|
| B0 | — | — | — | — | — | 15.42% | 10.97% ✓ |
| DD3 | — | — | — | — | — | 12.69% | 6.15% ✓ |
| DD5 | — | — | — | — | — | 18.69% | 8.95% ✓ |
| DD5_REC90_2 | — | — | — | — | — | 23.20% | 11.00% ✓ |
| EW94 | — | — | — | — | — | 16.52% | 7.94% ✓ |
| EW85 | — | — | — | — | — | 27.08% | 12.73% ✓ |
| PUT12 | — | — | — | — | — | 22.15% | 10.52% ✓ |
| PUT24 | — | — | — | — | — | 21.10% | 10.05% ✓ |
| B4_DD3 | — | — | — | — | — | 16.14% | 7.77% ✓ |
| B4_DD5_REC90_2 | — | — | — | — | — | 20.00% | 9.54% ✓ |

### stress_liberation

| Candidate | Max drawdown | Underwater | Open at end | Sharpe | Daily volatility | CAGR | Net return |
|---|---:|---:|:---:|---:|---:|---:|---:|
| B0 | — | — | — | — | — | 5.27% | 3.80% ✓ |
| DD3 | — | — | — | — | — | 6.02% | 2.90% ✓ |
| DD5 | — | — | — | — | — | 3.28% | 1.59% ✓ |
| DD5_REC90_2 | — | — | — | — | — | 8.50% | 4.06% ✓ |
| EW94 | — | — | — | — | — | 2.73% | 1.32% ✓ |
| EW85 | — | — | — | — | — | 5.84% | 2.81% ✓ |
| PUT12 | — | — | — | — | — | 7.47% | 3.58% ✓ |
| PUT24 | — | — | — | — | — | 6.76% | 3.24% ✓ |
| B4_DD3 | — | — | — | — | — | 6.88% | 3.30% ✓ |
| B4_DD5_REC90_2 | — | — | — | — | — | 7.47% | 3.58% ✓ |

## Run IDs and first defensive actions

Exact QuantConnect run names, IDs, configuration parameters, and first observed defensive exposures are recorded in `candidate_metrics.json`. Each result can be opened from the project page; the IDs are not shareable result links.

Project: https://www.quantconnect.com/project/39419064
