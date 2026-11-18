# Continuous F1 Runs

Each run covers January 2015 through October 2026 without resetting the portfolio at the course-window boundaries. The baseline is instrumented original F1; its strategy logic matches B0.

| Candidate | CAGR | Max drawdown | Underwater | Custom Sharpe | Daily volatility | Net return | Fees | Backtest ID |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| B0_METRIC | 18.78% | 22.60% | 18.0 mo | 1.053 | 0.99% | 662.701% | $1,989,441 | `5084343d8bbc399705509497b56a07d9` |
| DD5_REC90_2 | 14.38% | 14.87% | 18.0 mo | 0.963 | 0.81% | 388.464% | $2,293,958 | `cca66d1a3a369282db335509daa07906` |
| EW85 | 18.00% | 19.96% | 16.5 mo | 1.045 | 0.95% | 605.349% | $4,050,621 | `51b9f6380a6a2c6462464b840a46da16` |
| PUT12 | 17.76% | 22.76% | 18.0 mo | 1.018 | 0.97% | 588.914% | $1,893,802 | `97194ff169ca20675c504e9211cb9c87` |
| EW94 | 17.48% | 21.37% | 18.0 mo | 1.022 | 0.95% | 569.974% | $1,277,160 | `2e92121c8d1a6dd4f1471f61ed0d2f30` |
| PUT24 | 16.84% | 22.92% | 18.0 mo | 0.980 | 0.95% | 528.167% | $1,793,940 | `04e2181986df2d55b77a9b0f1489ca64` |

## Protective put delta and costs

Option delta is marked SPY dollar exposure divided by portfolio NAV. The estimate uses the latest available option mid and the strategy's transparent Black approximation. Marks are logged at the morning decision time and include both market date and the preceding stock-portfolio session.

| Candidate | Valid marks | Full-period delta/NAV min–max | 2022 min delta / max absolute delta | 2022 mean stock exposure | Premium | Exit proceeds | Fees | Net hedge P&L |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| PUT12 | 2315/2326 | -17.93% to -0.31% | -6.01% to 6.01% | 35.02% | $3,861,247 | $878,575 | $8,347 | $-2,878,874 |
| PUT24 | 2315/2326 | -35.87% to -0.63% | -12.07% to 12.07% | 35.01% | $7,324,594 | $1,675,428 | $15,986 | $-5,459,971 |

Both option variants include daily delta histories in `continuous_summary.json`; separate full-period SVGs are written for each budget.
