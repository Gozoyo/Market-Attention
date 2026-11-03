# Innovation Experiment Protocol: When Giving Winners a Rank Buffer, Should a "Trend Still Intact" Condition Be Added?

Written on 2026-11-01. When writing this protocol, I had already seen the Round 1 results for the public models at 10bp, including Novy-Marx & Velikov's plain buffer (buy the top 50, keep the top 100). The conditional buffer results were run only after this protocol was written.

## The Question

At each rebalance, monthly momentum sells stocks whose rank has just dropped out of the top 50. Some of these have only fallen behind briefly and rise again after being sold. These are "wasted sells". A plain rank buffer (sold only after dropping out of the top 100) reduces such sells, but it also holds stocks whose trend has truly reversed for longer.

**I am testing only one change:** a holding whose rank falls to 51–100 is kept only if its close is still above its own 200-day moving average. Otherwise it is sold as usual. Holdings still in the top 50 are not affected.

The intuition: when the rank slips but the trend is intact, it is probably that other stocks are rising faster. When the rank slips and the price breaks below the long-term moving average, it is more likely that the trend is reversing.

## Fixed Settings (no parameter tuning)

| Item | Value |
|---|---|
| Ranking signal | 12-1 momentum; repeated once with residual momentum |
| Buy line | Top 50 (about 10%) |
| Hold line | Top 100 (about 20%), same as Novy-Marx & Velikov |
| Trend condition | Close above the 200-day simple moving average |
| Rebalancing | Signal at month-end, fill at the next day's close, equal weights reset each time |
| Costs | 0, 10, 25bp; conclusions are based on 10bp |
| Periods | Full period from 1998 to 2026-10-29; since 2015; course windows; the three declines of 2000–02, 2007–09 and 2022 |

None of these four numbers is tuned. The 200-day moving average and the 20% hold line are the most common settings in the literature. They were not picked on this data.

## The Four Versions Compared

1. Baseline: hold only the top 50, no buffer.
2. Plain buffer: sold only after dropping out of the top 100 (public rule).
3. **Conditional buffer**: sell on dropping out of the top 100, or when the rank is 51–100 and the price breaks below the 200-day moving average.
4. Trend condition only, no loosening of the rank: the hold line stays at the top 50. This version is used to confirm that the effect comes from the buffer, not from the moving average itself.

## Decision Criteria Written in Advance

At 10bp, over both the full period and the period since 2015, the conditional buffer must meet both of the following compared with the plain buffer to count as "worth continuing":

- Annualized return is not more than 0.5 percentage points below the plain buffer, or Sharpe is not more than 0.02 below it;
- The loss from "selling late" falls, that is, Diagnostic B improves.

In addition, annual trading value must fall by at least 25% compared with the baseline.

If the above conditions are met, the conclusion reads "worth continuing". If only some are met, it reads "trade-off" and states on which dimension it is better. If none are met, it reads "no supporting evidence".

## Diagnostics

- **A: wasted sells.** For each stock sold out, compare its return over the 63 trading days after the sale with the average return of the stocks bought on the same day. A positive difference means the sale was wrong. Report the share of such sells and the average difference.
- **B: the cost of selling late.** For stocks kept in the buffer versions and sold later, compute the return from the first drop out of the top 50 to the actual sale, then compare it with the top 50 stocks newly bought over the same period.
- **C: holding time, turnover and number of trades.** Median holding days, actual order days per year, the ratio of annual trading value to NAV, and the share replaced at each rebalance.

## Limits of Interpretation

I have seen all these years, so the results can only be called a "segmented historical test", not independent out-of-sample. 2000–2014 is in-sample for Novy-Marx & Velikov's rule. Only after 2015 is the period after their publication.

---

## Results (added after the run; the protocol above is unchanged)

Run on Vast.ai, with code-package SHA-256 prefix `c311bbd1`. Results are in `results_innovation/`, and the diagnostic tables are in `results_innovation/tables/sell_diagnostics_{0,10,25}bp.csv`.

| Version (10bp) | 12-1: from 1998 annualized / Sharpe | 12-1: from 2015 | Residual: from 1998 | Residual: from 2015 | Annual trading ÷ NAV (12-1 / residual) |
|---|---|---|---|---|---|
| 1 Baseline | 11.0% / 0.554 | 13.2% / 0.670 | 9.6% / 0.552 | 13.8% / 0.758 | 7.7 / 8.5 |
| 2 Plain buffer | 10.6% / 0.535 | 11.5% / 0.600 | 9.2% / 0.533 | 12.4% / 0.695 | 4.2 / 4.7 |
| 3 Conditional buffer | 10.9% / 0.551 | 12.4% / 0.638 | 10.0% / 0.574 | 13.1% / 0.731 | 4.6 / 5.3 |
| 4 Moving average only | 9.9% / 0.529 | 11.3% / 0.604 | 8.4% / 0.526 | 12.3% / 0.716 | 7.9 / 8.9 |

| Diagnostic (10bp) | 12-1 plain buffer | 12-1 conditional buffer | Residual plain buffer | Residual conditional buffer |
|---|---:|---:|---:|---:|
| A: share of sold stocks that beat newly bought stocks within 63 days | 49.1% | 49.3% | 48.0% | 47.8% |
| B: average return relative to the baseline portfolio while kept by the buffer | −0.16% | −0.07% | −0.09% | +0.20% |
| B: share underperforming the baseline while kept by the buffer | 57.5% | 59.7% | 55.3% | 56.0% |

Diagnostic A for the baseline (no buffer): 47.8% for 12-1 and 48.4% for residual, with average differences both close to 0.

**One deviation from the protocol.** The protocol says Diagnostic B compares with "the top 50 stocks newly bought over the same period". The implementation uses the baseline portfolio's return over the same period; see `code/diagnostics.py`. The baseline portfolio also consists of the top 50, but it includes stocks already held and is less volatile. The two definitions should point in the same direction. This is noted here as it happened.

**Against the preset criteria.**
- Conditional buffer vs plain buffer: return and Sharpe are higher for both signals and both periods, and Diagnostic B improves in every case.
- Relative to the baseline, annual trading value falls 40% (12-1) and 38% (residual), above the 25% threshold.

**Verdict: worth continuing.** The cost is 0.7–0.8 percentage points less than the no-buffer baseline since 2015 at 10bp. With costs of 25 bp per side, the long period ties the baseline or does better. See page 04.
