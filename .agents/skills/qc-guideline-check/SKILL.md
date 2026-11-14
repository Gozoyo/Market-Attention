---
name: qc-guideline-check
description: Backtest a QuantConnect strategy over the in-sample, out-of-sample, and stress periods from the final project guidelines, and report pass/fail for starting cash, maximum drawdown, drawdown duration, Sharpe ratio, daily PnL volatility, stress-period returns, identical code across periods, and live paper trading. Use when the user wants to validate, test, or score a QuantConnect (LEAN) strategy against these project requirements, or asks which guideline requirements their strategy passes or fails.
---

# QuantConnect guideline check

Runs one QuantConnect strategy through every period in the project guidelines using the QuantConnect REST API, computes the required metrics from each equity curve, and reports which requirements pass and which fail.

Everything is in `scripts/qc_check.py` (Python 3.9+, standard library only, no installs). Paths below are relative to this skill's folder.

## Requirements checked

Defaults live in `assets/guidelines.json` and can be edited there.

| Requirement | Threshold | Periods |
| --- | --- | --- |
| Starting cash | $10,000,000 (within 1%) | all |
| Max drawdown | < 10% | in-sample, out-of-sample |
| Drawdown duration | < 4 calendar months | in-sample, out-of-sample |
| Sharpe ratio (QuantConnect's backtest statistic) | >= 0.6 | in-sample, out-of-sample |
| Daily PnL volatility | < 1% of equity | in-sample, out-of-sample |
| Stress period return | > -15% | stress |
| Same code for every period | identical code hash | all |
| Live paper trading | running >= 7 days before submission | optional, `--check-live` |

Periods: in-sample 2015-01-01 to 2020-01-01; out-of-sample A 2024-01-01 to 2024-07-01, B 2022-04-01 to 2022-10-01, C 2026-05-01 to 2026-11-01; stress Covid 2020-02-01 to 2020-08-01 and Liberation Day 2025-01-01 to 2025-07-01. The blind out-of-sample period is added with `--blind-oos START END` once it is announced. Stress periods also show the other metrics, for information only.

## Workflow

1. **Credentials.** The script reads `QC_USER_ID` and `QC_API_TOKEN` (and `QC_ORGANIZATION_ID`, only needed when it creates a new project) from the environment or from a `.env` file in the current directory. Check them with:

   ```bash
   python scripts/qc_check.py auth
   ```

   If they are missing, tell the user to copy their user ID and API token from https://www.quantconnect.com/settings/ (and their organization ID from https://www.quantconnect.com/organization/) into environment variables or a `.env` file. Never ask the user to paste the token into the chat, and never print it.

2. **Make the strategy read its dates from `period_config.py`.** The API cannot override a backtest's dates, so before each period the script writes a project file `period_config.py` containing `START`, `END`, and `CASH`. The strategy must use them:

   ```python
   import period_config

   class MyStrategy(QCAlgorithm):
       def initialize(self):
           self.set_start_date(period_config.START)
           self.set_end_date(period_config.END)
           self.set_cash(period_config.CASH)
   ```

   If the user's strategy hard-codes `set_start_date`, `set_end_date`, or `set_cash` (or the PascalCase `SetStartDate`, etc.), replace those three calls as shown and change nothing else. `assets/strategy_template/main.py` is a complete working example. The script refuses to run if no project file references `period_config`.

3. **Run the check.** Pick one:

   ```bash
   # Existing cloud project (find the ID in the project URL or the IDE's project panel)
   python scripts/qc_check.py run --project-id 12345678

   # Upload a local strategy (a main.py file, or a folder of .py files) into a new cloud project
   python scripts/qc_check.py run --strategy path/to/main.py

   # Upload local files into an existing project, then run
   python scripts/qc_check.py run --project-id 12345678 --strategy path/to/strategy_dir
   ```

   Useful options:
   - `--blind-oos 2026-08-01 2026-10-01` adds the blind out-of-sample period.
   - `--periods is oos_a` runs only some periods (ids: `is`, `oos_a`, `oos_b`, `oos_c`, `stress_covid`, `stress_liberation`, `oos_blind`).
   - `--check-live [--live-project-id N] [--submission-date YYYY-MM-DD]` checks the live paper trading deployment.
   - `--fresh` ignores cached results. Without it, a period is re-run only when the code or dates changed.
   - `--out DIR` sets the output folder (default `qc_results/<project_id>/`).

   Backtests run one after another in QuantConnect's queue; a full run usually takes several minutes and can take much longer on a free account. Run it in the background or with a long timeout, and let it finish. Progress goes to stderr.

4. **Report the results.** Read `report.json` in the output folder. Tell the user, requirement by requirement, which pass and which fail, giving the measured value next to the threshold and naming the failing periods. `report.md` in the same folder is a ready-to-share version. Exit codes: 0 all pass, 1 at least one requirement fails, 2 a period could not be evaluated (compile error, runtime error, missing data) or the run was misconfigured.

5. **Explain failures, don't overfit.** Point to likely causes: position size or leverage too high for the volatility and drawdown limits, no protection in a crash for the stress periods, too little edge after costs for the Sharpe ratio, or slow recovery for the drawdown duration. The guidelines require one set of model parameters for every period, so never tune parameters per period, and do not edit the strategy unless the user asks. Any change must be re-run across all periods.

## Re-scoring without the API

`report` re-computes metrics and rules from saved results, with no credentials needed. Use it after editing `assets/guidelines.json`, or to try the skill:

```bash
python scripts/qc_check.py report --results qc_results/12345678
python scripts/qc_check.py report --results assets/sample_backtest.json
```

## Troubleshooting

- Metric formulas and edge cases: `references/metrics.md`.
- API endpoints, request signing, and the `period_config` convention: `references/quantconnect_api.md`.
- A coverage warning means the equity curve starts or ends more than 7 days away from the period's dates. Usually the strategy ignores `period_config`, or data for the period is missing.
- Run the self-tests with `python scripts/test_qc_check.py`.
