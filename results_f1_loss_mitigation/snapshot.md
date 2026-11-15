# Completed results and current gaps

6 course backtests are scored in this snapshot.
Scores use the full-resolution equity chart and the course validator formulas. The default chart response is also retained.

| Candidate | Window | QC net profit | Validator return | Max drawdown | Months underwater | QC Sharpe | Daily volatility | Average stock exposure | QC Backtest ID |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| B0 | is | 118.650% | 118.65% | 19.02% | 14.03 | 0.866 | 0.77% | 85.25% | `b276d96d93ba5be176790464dbc13ba0` |
| B0 | oos_a | 23.805% | 23.80% | 9.29% | 2.55 | 2.193 | 0.86% | 67.82% | `47c0b5fba85bd7946e31b62b22c66596` |
| B0 | oos_b | -12.139% | -12.05% | 12.97% | 5.90 | -1.382 | 0.79% | 35.44% | `6e1a7097e8513906c344bf65a3019d62` |
| B0 | oos_c | 10.644% | 10.76% | 7.89% | 2.42 | 0.884 | 0.89% | 48.30% | `3d55cc6d2ab5dd8812157b881027613a` |
| B0 | stress_covid | 10.973% | 10.97% | 7.26% | 2.52 | 1.153 | 0.87% | 36.66% | `5027e63d883a9bd05697c27c161bc3b9` |
| B0 | stress_liberation | 3.798% | 3.80% | 13.16% | 4.27 | 0.133 | 0.90% | 52.09% | `e045b8536bf0183ddfad2ad8369021df` |

Per-rule scores, other trading diagnostics and any warnings: [validator report](validator_reports.json).
Pending names and IDs: [run ledger](ledger.json).

## Point-in-time data

Days with a valid threshold / equity sessions. O2/O3 and C1 require separate cloud history probes.

| Signal | IS | A | B | C | COVID | Liberation Day |
|---|---:|---:|---:|---:|---:|---:|
| M1 | 1258/1258 | 125/125 | 126/126 | 127/127 | 126/126 | 123/123 |
| M2 | 1258/1258 | 125/125 | 126/126 | 127/127 | 126/126 | 123/123 |
| M3 | 1095/1258 | 125/125 | 126/126 | 127/127 | 126/126 | 123/123 |
| M4 | 0/1258 | 125/125 | 126/126 | 127/127 | 99/126 | 123/123 |
| M5 | 218/1258 | 119/125 | 16/126 | 87/127 | 126/126 | 104/123 |
| O1 | 1258/1258 | 125/125 | 126/126 | 127/127 | 126/126 | 123/123 |
| C2 | 0/1258 | 125/125 | 63/126 | 127/127 | 0/126 | 123/123 |

Window B is diagnostic. These dates and counts describe the signal calculation; they do not establish position changes or trading performance.

| Rule | Trigger sessions | First eligible trim | First confirmed clear afterward |
|---|---:|---|---|
| M1 | 88 | 2022-04-01 | 2022-06-01 |
| M2 | 84 | 2022-04-01 | 2022-05-11 |
| M3 | 40 | 2022-04-28 | 2022-06-03 |
| M4 | 57 | 2022-04-26 | 2022-05-24 |
| M5 | 16 | 2022-08-25 | — |
| O1 | 45 | 2022-04-27 | 2022-05-04 |
| C2 | 16 | 2022-07-05 | 2022-07-06 |
| X1 | 31 | 2022-04-28 | 2022-06-01 |
| X3 | 12 | 2022-04-28 | 2022-05-04 |
