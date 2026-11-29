# F1 position weighting by individual-stock volatility

Use the frozen Round 6 F1 implementation in `qc/round6/main.py` from the repository's main branch. The research entry point changes weights after the original stock-selection step. All runs keep the 50-name dollar-volume pool, composite score weights of 50% dollar volume and 25% each gross profitability and low accruals, 15 holdings, 30-name retention buffer, 20% position cap, 15% portfolio volatility target, original fill timing, and 10 basis points of fees per side.

Run the five rules over January 2015 through October 2026. The fixed raw position weights are dollar volume (original F1), equal weight, inverse 21-session stock volatility, inverse 63-session stock volatility, and dollar volume divided by 21-session stock volatility. Estimate stock volatility from trailing daily returns through the signal close. A stock with an unavailable estimate uses the median among selected names. The usual F1 cap and portfolio exposure rules apply after forming the monthly position weights.

The QuantConnect project is `ethan2` (39649459). Run a six-month pilot first. Then run the full baseline and four variants sequentially with `experiment.py`. Later runs may reuse the monthly point-in-time formation data saved in the project's Object Store. The comparison verifies the ordered 15-name selections and signal coverage against the baseline. Each variant has its own LEAN fills, costs, volatility scaling, and equity curve.

Report annualized return, Sharpe, drawdown, exposure, and turnover. Compare the 2015–2019 and 2020–2026 portions of each continuous run plus the COVID selloff and calendar 2022. The later period is a historical robustness check. Six-month block-bootstrap intervals describe paired monthly return differences against the original dollar-volume weights.

Pass `--target 7` to repeat the comparison at a 7% portfolio volatility target. Keep the existing 21-session risk estimator, 10-percentage-point exposure rebalance band, and BIL cash sleeve. The runner keeps the 7% results in `runs/target07/` and checks the monthly selections by security ID against the original 15% runs.
