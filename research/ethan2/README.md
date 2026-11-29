# F1 diagnostics run

This experiment records daily adjusted prices and actual portfolio weights from
the frozen Round 6.3 F1 rules. The only source change is diagnostic logging in
`qc/round6_3/main.py`; selections, risk sizing, orders, and fees remain unchanged.

## Frozen run configuration

- QuantConnect project: `ethan2`
- Algorithm: Round 6.3 `F1`
- Factor weights: dollar volume 0.50, gross profitability 0.25, accruals 0.25
- Portfolio: 50-name candidate pool, 15 holdings, 30-name retention buffer
- Position cap: 20% per stock
- Volatility target: 15%, the frozen default
- Window: 2015-01-01 through 2026-10-31 (`all`)
- Starting cash: USD 10,000,000
- Trading costs: 10 basis points per side

Daily `R6_DAILY` records contain date, NAV, adjusted SPY close and RSI, and each
held stock's actual NAV weight, adjusted close, and 7/14/28/50-session RSI. No
strategy decisions depend on these diagnostics.

## Runs and outputs

- QuantConnect project: [ethan2](https://www.quantconnect.com/project/39649459)
- All-period diagnostic backtest: `deaa421e0c935ae08609486dea7f8aa5`
- Forward-period diagnostic backtest: `c61b0b609468eb1db3b2150d2db65fdb`
- Analyzer: `analyze.py` (Python with NumPy)
- Main report and figures: `results/report.md`

QuantConnect retained 1,964 daily records from the all-period run, ending
2022-10-19. The separate 2020–2026 run retained all 1,717 records. Monthly
returns are close to saved references on average, but daily holdings and trades
from the original runs were unavailable for direct matching. The reproduction
check therefore fails, and report results must be treated as diagnostic-run
measurements rather than verified F1 results. The RSI forward-return chart uses
portfolio-weighted RSI and subsequent portfolio returns; stock-level RSI
forward returns were not captured in these runs.
