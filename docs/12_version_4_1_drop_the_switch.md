# Version 4.1: dropping the per-stock switch (all on QuantConnect data)

The Round 4 frozen version has a per-stock trend switch, but it already added no value in the training period ([10](10_round4_results.md), Section 9). Version 4.1 does one thing only: it removes the switch and leaves everything else unchanged as far as possible.

The biggest difference from earlier rounds: **all numbers come from QuantConnect backtests, on QC data.** The final comparison is done on QC. The local engine is used only for development.

The protocol part of this page was written before any Version 4.1 backtest. The results were added afterwards.

## Protocol

### What stays the same

Exactly the same as the Round 4 frozen version:
- On the first trading day of each month, using data up to the end of the previous month, rank SPY constituents by 63-day average dollar volume. Multiple share classes of one company count as one stock.
- Hold the top 15, weighted by dollar volume, with a 20% cap per stock.
- Portfolio volatility cap of 15%: each day, look at realized volatility over the past 21 days. If it is above the cap, cut exposure proportionally. Trade only when the position changes by more than 10 percentage points. No leverage.
- Fill with market-on-close orders on the day after the signal date. Idle cash buys BIL. Costs are 10 bp per side. Starting capital is $10 million.

**The volatility cap is not reselected.** The lesson from the Round 4 revision is that the cap reflects how much risk can be borne, and should not be picked by training-period Sharpe. The 20% picked by Sharpe doubled the 2022 loss. So Version 4.1 keeps 15%, and the cap is not part of the comparison.

### What changes

1. **Remove the per-stock switch.** The two-week switch check and the redistribution of switched-off positions go with it.
2. **Check the rank buffer once more.** This is the only parameter that was selected together with the switch, and among the 224 local no-switch configurations, "sold only after dropping out of the top 30" and "no buffer" are almost tied (no buffer wins 60%, and the two halves reach opposite conclusions).

### Training-period comparison (QC, 2015-01-01 to 2019-12-31)

| Code name | Per-stock switch | Rank buffer |
|---|---|---|
| `frozen` | Yes (12-month ±5%, checked every two weeks) | Sold only after dropping out of the top 30 |
| `off_b2` | No | Sold only after dropping out of the top 30 |
| `off_b1` | No | No buffer (takes the top 15 directly each month) |

### Selection rule (written in advance)

Compare on Sharpe, computed from daily returns minus daily BIL returns, annualized.
1. **Switch:** Removed by default. The switch is kept only if the training-period Sharpe of `frozen` is more than 0.05 above the better of the two no-switch versions.
2. **Buffer:** By default, keep "sold only after dropping out of the top 30", the same as the frozen version. Change to no buffer only if the training-period Sharpe of `off_b1` is more than 0.05 above that of `off_b2`.
3. Both rules lean toward "no change" or "simpler". A gap within 0.05 counts as a tie, because on 5 years of data a difference this small cannot be judged real or spurious.

### Run once only after the freeze

Once the selection is made, Version 4.1 and the frozen version are each run once from scratch on the windows below. Both are reported, but the choice is settled before this.
- Course windows: A 2024-01 to 2024-06, B 2021-03 to 2021-09, C 2026-05 to 2026-10, COVID 2020-02 to 2020-07, Liberation Day 2025-04 to 2025-05;
- Continuous path: 2015-01-01 to 2026-10-31.

### Metrics

At the end of each backtest, the algorithm itself computes these from QC's daily NAV and prints them to the log:
- Total return, annualized return, Sharpe (minus BIL), annualized volatility, max drawdown, longest underwater months, daily volatility, daily VaR95, worst day;
- Average equity exposure, order days per year, annual traded value ÷ NAV;
- Buy-and-hold SPY return, Sharpe and max drawdown for the same window, also computed on QC data.

The statistics built into the QC page (annualized return, drawdown, Sharpe, PSR) are recorded as well. QC's Sharpe is computed with its own risk-free rate model and cannot be compared directly with the one above.

### Not done in Version 4.1

- No change to the number of holdings, the weighting method or the volatility cap.
- No 2000–2014 appendix.
- None of the new modules in the Round 5 proposal.

## Results

QC project "Final Presentation/Round 4-1 Most-Traded Vol Cap" (ID 38849428), code [qc/round4_1/main.py](../qc/round4_1/main.py), LEAN 2.5.0.0.18222. Each backtest's ID is in `results_round4_1/qc_backtests.json`, and all numbers are in `results_round4_1/qc_runs.csv`.

One thing was checked first: the training-period result of `frozen` exactly matches the Round 4 backtest on QC (total return 107.25%, 1,790 orders). This shows that adding the parameters and statistics code did not change the strategy itself.

### Training-period comparison (QC, 2015-01-01 to 2019-12-31)

| Code name | Total return | CAGR | Sharpe | Max drawdown | Longest underwater | Order days per year | Annual traded value ÷ NAV | Fees |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `frozen` | 107.3% | 15.7% | 1.013 | 19.2% | 14.5 months | 31 | 4.2 | 477,000 |
| `off_b2` | 107.4% | 15.7% | 1.016 | 19.7% | 14.8 months | 24 | 2.9 | 365,000 |
| `off_b1` | 109.2% | 15.9% | 1.022 | 19.8% | 15.4 months | 25 | 3.9 | 465,000 |
| SPY | 72.9% | 11.6% | 0.827 | 19.4% | — | — | — | — |

Under the rules written in advance:
1. **Switch:** The Sharpe of `frozen` is 0.008 below the better no-switch version, not more than 0.05 above it, so the switch is removed.
2. **Buffer:** `off_b1` is only 0.006 above `off_b2`, not more than 0.05 above it, so "sold only after dropping out of the top 30" is kept.

**Version 4.1 is `off_b2`.** In the training period, its return and Sharpe are almost the same as the frozen version's, and drawdown is 0.5 percentage points higher. But it trades on 7 fewer days a year, turnover falls from 4.2 times to 2.9 times, and fees are about a quarter lower. This matches the local grid's conclusion: on QC data too, the switch added no value.

### Run once only after the freeze

Return / Sharpe / max drawdown, each window started from scratch, $10 million, 10 bp per side:

| Window | Version 4.1 | Frozen version | SPY |
|---|---|---|---|
| A 2024H1 | 22.4% / 2.28 / 9.1% | 18.0% / 1.86 / 8.4% | 15.2% / 2.27 / 5.4% |
| B 2021 | 7.5% / 0.90 / 7.9% | 7.3% / 0.88 / 7.9% | 13.9% / 1.90 / 5.0% |
| C 2026 | 5.7% / 0.53 / 8.3% | 3.2% / 0.24 / 9.3% | 5.7% / 0.66 / 4.5% |
| COVID | 3.8% / 0.45 / 16.7% | 6.1% / 0.67 / 16.3% | 2.5% / 0.32 / 33.7% |
| Liberation Day | 4.4% / 1.37 / 4.5% | 5.4% / 1.74 / 4.4% | 5.4% / 0.89 / 12.1% |
| **2015–2026 continuous (annualized)** | **17.7% / 0.99 / 22.4%** | 14.7% / 0.84 / 19.2% | 13.5% / 0.70 / 33.7% |

Other metrics for the 2015–2026 continuous path:

| | Version 4.1 | Frozen version |
|---|---:|---:|
| Total return | 586% | 403% |
| Annualized volatility | 15.8% | 15.4% |
| Longest underwater | 18.0 months | 19.5 months |
| Average equity exposure | 69% | 66% |
| Order days per year | 25 | 33 |
| Annual traded value ÷ NAV | 2.9 | 3.9 |
| Fees | $1.84 million | $1.99 million |
| Sharpe / PSR on the QC page | 0.79 / 13.7% | 0.65 / 5.4% |

Figure: [fig11](../figures/fig11_v41_qc_2015.png), month-end NAV and drawdown. Calendar-year returns are in `results_round4_1/calendar_years_cont.csv`, taken from the month-end points of the QC equity curve.

### How to read this

- **Returns are clearly higher without the switch.** Over 2015–2026, annualized return rises from 14.7% to 17.7% and Sharpe from 0.84 to 0.99, with fewer trades too.
- **The difference comes mainly from 2023–2024.** In 2023 Version 4.1 made 51% and the frozen version 24%. In 2024 it was 41% vs 22%. Stocks switched off in the 2022 bear market had to wait for their 12-month return to get back above +5% before being bought again, so they re-entered too late in the rebound. This is exactly the cost of the switch described in [10](10_round4_results.md), Section 9.
- **The cost is 2022.** Version 4.1 lost 19% that year and the frozen version 13%. On the continuous path, max drawdown rises from 19.2% to 22.4%, but is still far below SPY's 33.7%.
- **Drawdowns in the course windows are basically unchanged.** In the four windows A, B, C and Liberation Day, drawdown is within 10%, the same as the frozen version. In the two stress windows, COVID and Liberation Day, the frozen version's return is higher.
- **The difference from the local engine is small.** Local "switch removed only" is 18.6% / 1.03 / 22.8%. On QC it is 17.7% / 0.99 / 22.4%.

### Not done yet

- Paper trading has not been deployed yet.
- The 2000–2014 appendix was not done on QC.
- Window B still underperforms SPY. Window C's return matches SPY's (5.7%), but its Sharpe is lower. Statistical significance is also still insufficient. These are left for Round 5.
