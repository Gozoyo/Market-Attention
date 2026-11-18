# F1 faster protection

This implementation tests six frozen variants against original F1 in QuantConnect project 39419064: two portfolio drawdown triggers, two faster EWMA volatility estimates, and two monthly SPY put budgets. It also tests two faster recovery rules and two constant-exposure controls. The exact parameters, windows, common assumptions, and primary metric convention are in `experiment_manifest.json`.

The primary Sharpe uses daily portfolio return less same-session BIL return; QuantConnect Sharpe is retained separately. Drawdown-trigger variants use an independent original-F1 daily reference path. Runs and large raw artifacts are stored in the configured workspace at `research/f1-faster-protection/`; this checkout contains source, orchestration, deterministic rule tests, and compact results.

The first-stage scorecard and actual values are in `results/first-stage/first_stage_results.md`; the plan's advancement screen is in `advancement_screen.md`. `validation_values.csv` and `candidate_metrics.json` retain machine-readable values and run IDs. The completed continuous-run comparison, option-delta summary, and 2022 timeline are in `results/continuous/`.
