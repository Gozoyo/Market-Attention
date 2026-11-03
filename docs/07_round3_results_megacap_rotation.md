# Round 3 results: mega-cap rotation

The protocol and its revision log are in [06](06_round3_protocol_megacap_momentum.md). The review (what was tried in the training period, whether it still works in 2025–2026) and the Round 4 plan are in [08](08_round3_review_and_upgrade_plan.md). Parameters were set only on the 2015–2019 training period. After the freeze, each window was run once only. The official results were run on Vast.ai. See `results_round3/` and `vast_logs/round3/`. All figures are at 10 bp one-way unless stated otherwise.

## The conclusion first

**Version B, "mega-cap rotation + per-stock momentum switch", met the goal after 2015: returns clearly above SPY and QQQ, a higher Sharpe, and a smaller max drawdown.**

| 2015-01 to 2026-10-29 (continuous) | CAGR | Sharpe | Max drawdown | Order days per year | Annual traded value ÷ NAV | Median holding period |
|---|---:|---:|---:|---:|---:|---:|
| **B mega-cap + momentum switch** | **24.2%** | **1.11** | **26.5%** | 12 | 2.6 | 124 days |
| A pure mega-cap rotation | 28.6% | 1.02 | 51.2% | 12 | 1.8 | 65 days |
| C mega-cap + sector switch | 20.2% | 0.92 | 37.2% | 12 | 2.9 | 81 days |
| Original design (Round 3 v1, judged a failure) | 11.9% | 0.62 | 30.3% | 23 | 11.7 | 28 days |
| QQQ | 18.9% | 0.90 | 35.1% | — | — | — |
| SPY | 13.9% | 0.83 | 33.7% | — | — | — |

- **Cost is not the problem.** From 0 to 25 bp, B's annualized return only falls from 24.5% to 23.7%.
- **Cash did not actually earn interest.** The dataset has no BIL, so Version B's average 25% cash position earned 0. Recomputed at the one-month T-bill rate, the annualized return rises to 24.9% and Sharpe to 1.14.
- **Leverage is not needed.** Converted approximately from daily returns, 1.2x leverage (financing cost = T-bill + 0.5%) gives an annualized return of 28.3%, but Sharpe falls to 1.09 and drawdown rises to 31%.

**But the same rules performed badly in 2000–2014.**

| 2000-01 to 2014-12 (appendix, not used for tuning) | CAGR | Sharpe | Max drawdown |
|---|---:|---:|---:|
| B mega-cap + momentum switch | 0.8% | 0.13 | 53% |
| A pure mega-cap rotation | **−5.6%** | 0.00 | **90%** |
| SPY | 4.5% | 0.32 | 55% |
| RSP equal-weight (from 2003-05) | — | — | 60% |

In 2000, the stocks with the highest dollar volume were the tech stocks at the top of the bubble, and Version A fell 90% with them. The momentum switch saved part of Version B, but it made almost no money in 15 years. **This strategy's edge rests on one market regime: "the largest companies keep outperforming".** That held after 2015. It did not hold in 2000–2014. In the final presentation, this must be raised proactively and explained clearly, along with the conditions under which it fails.

## Course windows (each starts from scratch with $10 million, 10 bp)

| | IS 2015–19 | A 2024H1 | B 2021 | C 2026 | COVID | Liberation Day |
|---|---|---|---|---|---|---|
| **Version B: cumulative return** | **+123.6%** | **+34.8%** | **+18.9%** | **+15.2%** | **+21.5%** | **+11.7%** |
| Version B: max drawdown | 19.7% | 9.6% | 8.5% | 17.2% | 26.5% | 6.6% |
| Version B: Sharpe | 1.06 | 2.77 | 1.60 | 1.00 | 1.15 | 2.65 |
| Version A: cumulative return / drawdown | +197.6% / 33.3% | +32.1% / 11.2% | +23.6% / 8.9% | +19.5% / 19.0% | +22.2% / 32.5% | +19.8% / 12.7% |
| QQQ: cumulative return / drawdown | +119.5% / 22.8% | +20.5% / 7.1% | +12.7% / 7.3% | +6.4% / 11.2% | +17.2% / 28.6% | +8.9% / 12.7% |
| SPY: cumulative return / drawdown | +76.0% / 19.3% | +16.7% / 5.4% | +12.0% / 5.0% | +7.6% / 4.5% | +0.2% / 33.7% | +4.3% / 12.1% |

- **Version B's return is above SPY and QQQ in all six windows.** The training-period IS window was used for parameter selection, so it does not count as a test.
- **All Sharpe ratios are ≥ 1.0**, and window C is exactly 1.00.
- **Max drawdown is < 10% in only three windows** (A, B, Liberation Day). IS at 19.7%, C at 17.2% and COVID at 26.5% all exceed the course guideline of 10%.
- **Window C's drawdown is much larger than SPY's** (17.2% vs 4.5%): with holdings concentrated in 10 mega-caps, single-stock volatility shows up directly in the portfolio.

**By year (continuous path)**

| | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 YTD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Version B | 17.3% | 2.1% | 41.6% | 6.9% | 23.4% | 50.9% | 38.3% | **−19.0%** | 58.7% | 44.3% | 22.0% | 22.4% |
| Version A | 28.2% | 14.5% | 40.7% | −6.9% | 54.8% | 54.3% | 43.7% | −45.9% | 105.0% | 44.5% | 37.8% | 33.5% |
| QQQ | 11.3% | 7.1% | 32.7% | −0.1% | 39.0% | 48.4% | 27.4% | −32.6% | 54.8% | 25.6% | 20.8% | 16.8% |
| SPY | 3.1% | 12.0% | 21.7% | −4.6% | 31.2% | 18.4% | 28.7% | −18.2% | 26.2% | 24.9% | 17.7% | 13.7% |

Version B lost to SPY in three years:
- In May–July 2016 and January–April 2019, most mega-caps had negative 6-month returns, exposure fell to just 10–30%, and the rebound was missed.
- 2022 was also slightly worse than SPY (−19.0% vs −18.2%).

This is the inherent cost of a slow trend switch: it dodges the decline first, and it also comes back a step late.

## Version B rules (on one page)

1. **After the close on the last trading day of each month**, rank the S&P 500's constituents at that time by average dollar volume over the past 63 trading days, and take the top 10. No names need to be picked in advance. The mega-caps rank at the top on their own.
2. **Each stock gets 10%.** But if a stock's return over the past 126 trading days (about 6 months) is ≤ 0, its 10% goes to cash.
3. **Fill at the next day's close** (matching a next-day market-on-close order in QC). The check runs once a month, and orders go in on about 12 days a year.

## One trade: META, sold in December 2021, bought back in March 2023

- **Why it was sold.** On 2021-11-30, META was still in the top 10 by dollar volume, but its return over the past 6 months was −1.4%, which triggered the switch. It was sold at the close on 2021-12-01, and that 10% went to cash.
- **What happened next.** By the time it was bought back on 2023-03-01, META had fallen another 44%, while SPY fell 11% over the same period.
- **Why it was bought back.** On 2023-02-28, META's 6-month return was back at +8.1%, and it had stayed in the top 10 by dollar volume throughout, so it was bought back on 2023-03-01. It then rose 233% through 2024-10-01.

**2022 as a whole.** NVDA was sold in 2022-05 (it fell another 27% before being bought back in 2023-01), and TSLA was flipped back and forth by the switch during 2022. By October 2022, the 6-month returns of the entire top 10 were negative, **Version B was entirely in cash**, and average exposure for the full year was only 26%. That is why Version B fell only 19% in 2022, while Version A fell 46%.

**Example holdings in 2024**: AAPL, AMD, AMZN, AVGO, GOOGL, META, MSFT, NVDA, SMCI. These are exactly the mega-caps that led the market.

## Its relationship to QQQ

- Its daily-return correlation is 0.84 with QQQ and 0.74 with SPY. **In essence it is "the 10 largest, hottest stocks plus a 6-month trend switch"**: highly correlated with QQQ, but more concentrated, and it will actively move to cash.
- The extra return over QQQ has two sources. One is concentration: 10 stocks at equal weight, rather than 100 stocks weighted by market cap. The other is being in cash in 2022: QQQ fell 33%, Version B fell 19%.

## Known issues (must be stated in the report)

1. **Both share classes of one company are counted.** GOOG and GOOGL are two Alphabet share classes. They often enter the top 10 together, which amounts to a 20% weight in Alphabet. The rules cannot change after the freeze. The fix (keep only one class per company) has to wait for the next round, after it has first been tested on the training period.
2. **Cash earned no interest.** The dataset has no BIL, so the return on cash is 0 and the results are on the conservative side. Recomputing adds about 0.7 percentage points. For the same reason, the T-bill benchmark for GEM in Round 1 used SHY throughout.
3. **The choice of topic carries hindsight.** "Buy the mega-caps" was only proposed after seeing mega-caps lead the market after 2015. Before writing the protocol, I also looked at rough calculations of "top 10 / top 20 by dollar volume" for 2020–2026, so the two out-of-sample course windows B and C are not fully clean for this direction.
4. **A total of 44 different configurations were run in the training period** before the three Versions A, B and C were settled (this originally read "about 25" and has been corrected), so there is training-period overfitting. The itemized list, the selection process and the deflated Sharpe ratio are in section 1 of [08](08_round3_review_and_upgrade_plan.md).
5. **It failed in 2000–2014.** See above. If a market like 2000 appears in the future, with mega-caps collectively overvalued and then falling back, Version B's performance is more likely to resemble 2000–2014 than 2015–2026.

## Compared with Rounds 1 and 2

In Rounds 1 and 2, no strategy had a Sharpe above SPY's since 2015. Round 3 Version B reached 1.11 vs 0.83 over the same period, with lower turnover as well: 12 days a year, and annual traded value of only 2.6 times NAV. There were two key changes. One was to stop picking a diversified set of large caps and to hold the largest group directly. The other was to replace short-term stop-losses with a slow, per-stock 6-month trend switch. The lesson of Round 3 v1 is that using the 50-day moving average for exits only causes whipsaws. But the breakdown in 08 shows that the bigger drags were "picking by momentum among the mega-caps" and the "SPY half-exposure switch": from 2015 to 2019 mega-caps rose steadily, and any rule that took the portfolio away from them lost money.

## Next steps

1. Fix the GOOG/GOOGL double-counting within the training period, and confirm that the results do not depend on Alphabet's double weight.
2. Port to QuantConnect: rebuild the universe with QC's market-cap and dollar-volume data, and run the course windows again as a cross-check. Paper trading also needs to run on QC for at least one week.
3. In the report, present the 2000–2014 failure as the main case of "when it fails", rather than hiding it.
