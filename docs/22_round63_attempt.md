# Round 6.3 (an attempt, not adopted): checking the strategy against the course guidelines

**The main version is still Round 6 F1** (see [19](19_round6_report_F1.md) and [21](21_round62_report.md)). This page records one attempt: can the strategy meet every risk guideline in the course's final-project instructions? The answer is no, so nothing was changed.

- Every number comes from QuantConnect backtests, with USD 10 million starting capital and costs of 10 bp per side. Projects and backtest IDs are in Section 7.
- No protocol was written in advance this time. The evaluation periods in the guidelines are public, and each variant below was tried against those known periods. Read it as exploration, not as a test.

## Results at a glance

- **F1 as it is** meets 9 of the 16 requirements (4 periods × 4 items) and passes both stress tests.
- **Lowering the volatility cap from 15% to 7%** brings the maximum drawdown below 10% in all four periods and meets 13 of the 16. The cost is a training-period CAGR of about 8% instead of about 17%, below SPY's 11.6%.
- **The Sharpe ratio in the 2022 period (out-of-sample B)** cannot be fixed by holding less. Adding "short SPY while the market is below its 200-day average" makes that period pass all four items, but the same rule in the training period takes Sharpe down to 0.37–0.52 and the drawdown up to 12.6%–19.7%.
- **"Drawdown duration under 4 months" in the training period**: every variant is between 14 and 22 months. None comes close.
- No variant was found that meets all the requirements.

## 1. The course guidelines

The instructions say these are not hard limits and serve to guide strategy development. Each period starts on its own and is measured on its own:

| Period | Dates | Requirement |
|---|---|---|
| Training | 2015-01-01 to 2020-01-01 | Max drawdown < 10%; drawdown duration < 4 months; Sharpe ≥ 0.6; daily volatility < 1% |
| Out-of-sample A | 2024-01-01 to 2024-07-01 | Same |
| Out-of-sample B | 2022-04-01 to 2022-10-01 | Same |
| Out-of-sample C | 2026-05-01 to 2026-11-01 | Same |
| Stress test: Covid | 2020-02-01 to 2020-08-01 | Period return > −15% |
| Stress test: Liberation Day | 2025-01-01 to 2025-07-01 | Period return > −15% |

All periods must use the same parameters.

In the tables below each cell reads: period return / Sharpe / maximum drawdown / drawdown duration in months / daily volatility. Items in **bold** do not meet the guideline.

## 2. F1 as it is

| Period | F1 (15% volatility cap) | SPY return, same period |
|---|---|---|
| Training | +118.7% / 1.09 / **19.0%** / **14.0** / 0.92% | about +73% (11.6% a year) |
| A | +23.8% / 2.37 / 9.3% / 2.6 / **1.04%** | +15.5% |
| B | −12.1% / **−1.72** / **13.0%** / **5.9** / 0.95% | −20.2% |
| C | +10.7% / 1.05 / 7.9% / 2.4 / **1.07%** | +5.7% |

Stress tests: Covid +11.0%, Liberation Day +3.8%; both pass.

- In training, the drawdown (19.0%) and its duration (14 months) miss.
- In A and C only the daily volatility is slightly above 1%.
- B is the 2022 bear market: SPY fell 20% in those six months. F1 lost 12.1%, and Sharpe, drawdown and duration all miss.

## 3. Variant one: a lower volatility cap

F1's rules unchanged, with the 15% volatility cap replaced by a lower value.

| Volatility cap | Training | A | B | C |
|---|---|---|---|---|
| 6% | +40.1% / 0.89 / 8.8% / **14.4** / 0.45% | +11.4% / 2.59 / 2.9% / 1.1 / 0.41% | −4.7% / **−1.79** / 5.0% / **5.9** / 0.37% | +4.9% / 0.89 / 3.1% / 2.4 / 0.42% |
| 7% | +47.4% / 0.89 / 9.9% / **14.7** / 0.52% | +13.0% / 2.60 / 3.4% / 1.1 / 0.48% | −5.6% / **−1.78** / 5.9% / **5.9** / 0.43% | +5.2% / 0.86 / 3.6% / 2.4 / 0.50% |
| 8% | +55.8% / 0.92 / **11.2%** / **15.3** / 0.59% | +14.4% / 2.59 / 4.0% / 2.3 / 0.54% | −6.4% / **−1.78** / 6.8% / **5.9** / 0.50% | +5.7% / 0.86 / 4.2% / 2.4 / 0.57% |
| 9% | +62.8% / 0.93 / **12.7%** / **15.4** / 0.65% | +16.0% / 2.59 / 4.5% / 2.4 / 0.61% | −7.2% / **−1.78** / 7.7% / **5.9** / 0.56% | +5.8% / 0.81 / 4.7% / 3.1 / 0.63% |
| 10% | +71.0% / 0.94 / **14.1%** / **15.3** / 0.71% | +15.8% / 2.22 / 6.4% / 2.6 / 0.71% | −8.1% / **−1.77** / 8.6% / **5.9** / 0.62% | +7.4% / 1.02 / 5.4% / 2.4 / 0.69% |
| 12% | +89.7% / 1.00 / **16.4%** / **14.8** / 0.82% | +19.5% / 2.35 / 7.3% / 2.6 / 0.85% | −9.8% / **−1.77** / **10.4%** / **5.9** / 0.75% | +8.4% / 1.00 / 6.5% / 3.1 / 0.83% |

Stress-test period returns (Covid / Liberation Day): 6% gives +3.0% / +2.8%, 7% gives +4.9% / +2.9%, 8% gives +5.4% / +3.2%, 10% gives +6.8% / +3.5%, 12% gives +8.5% / +4.1%.

- 7% is the cap at which the training-period drawdown just gets under 10%. Average exposure is then about 48%, with the rest in short-term Treasury bills.
- Holding less does not change the sign of the Sharpe ratio: in B the loss shrinks from −12.1% to −5.6% and Sharpe is still −1.78.
- Drawdown duration does not change either: 14–15 months in training, and in B the strategy loses from start to finish, so the duration is the whole window.

## 4. Variant two: a moving-average filter plus the Round 5 trend sleeve

Two changes:

- **Moving-average filter:** while SPY closes below its own 200-day average, the equity sleeve holds nothing and the money sits in Treasury bills.
- **Trend sleeve:** the Round 5 ETF trend sleeve with its code unchanged (11 ETFs, long or short by the sign of past returns; see [17](17_round5_report.md), Section 3).

Each sleeve on its own:

| | Training | A | B | C |
|---|---|---|---|---|
| Equity sleeve, filter, 15% cap | +72.8% / 0.85 / **18.6%** / **16.2** / 0.86% | +22.1% / 2.23 / 9.3% / 2.6 / **1.04%** | −2.7% / **−2.24** / 4.2% / **4.3** / 0.25% | +13.3% / 1.38 / 6.7% / 2.4 / **1.05%** |
| Equity sleeve, filter, 10% cap | +45.9% / 0.72 / **15.7%** / **16.8** / 0.68% | +14.7% / 2.08 / 6.4% / 2.6 / 0.71% | −1.6% / **−2.28** / 2.8% / **4.3** / 0.17% | +9.3% / 1.40 / 4.4% / 2.4 / 0.67% |
| Equity sleeve, filter, 8% cap | +37.1% / 0.70 / **12.5%** / **16.7** / 0.56% | +13.5% / 2.44 / 4.0% / 2.3 / 0.54% | −1.2% / **−2.31** / 2.3% / **4.3** / 0.13% | +7.2% / 1.22 / 3.4% / 2.4 / 0.55% |
| Trend sleeve, 1-3-12 months, long-short | +1.2% / **−0.02** / **17.3%** / **31.1** / 0.52% | −2.1% / **−1.23** / 6.5% / 3.0 / 0.47% | +3.7% / **0.47** / **13.0%** / 3.3 / **1.09%** | −1.1% / **−0.82** / 3.3% / 1.5 / 0.43% |
| Trend sleeve, 12 months, long-short | −14.2% / **−0.41** / **22.0%** / **58.9** / 0.54% | +4.6% / 0.66 / 2.1% / 2.6 / 0.40% | −17.1% / **−3.14** / **20.0%** / 3.5 / 0.81% | −0.8% / **−0.62** / 4.1% / 2.0 / 0.50% |
| Trend sleeve, 1-3-12 months, long-only | +18.3% / **0.32** / **19.1%** / **29.5** / 0.62% | +3.6% / **0.23** / 5.9% / 2.7 / 0.74% | −1.7% / **−2.13** / 2.8% / 3.7 / 0.14% | −0.8% / **−0.58** / 2.9% / 1.9 / 0.54% |

The two sleeves combined at fixed weights (rebalanced daily, computed from the daily net asset values of their QC backtests):

| | Training | A | B | C |
|---|---|---|---|---|
| Equity sleeve (filter, 15%) 70% + trend sleeve (1-3-12 long-short) 30% | +48.5% / 0.74 / **17.0%** / **18.7** / 0.66% | +14.4% / 1.83 / 7.9% / 2.6 / 0.80% | −0.7% / **−0.41** / 5.5% / **5.7** / 0.36% | +8.9% / 1.14 / 5.3% / 2.3 / 0.80% |
| Equity sleeve (filter, 10%) 50% + trend sleeve 50% | +22.4% / **0.46** / **14.1%** / **24.8** / 0.49% | +6.0% / 0.89 / 5.6% / 2.7 / 0.50% | +1.2% / **0.19** / 6.5% / 3.3 / 0.54% | +4.1% / 0.64 / 3.2% / 1.7 / 0.47% |

- The filter cuts the loss in B from −12.1% to between −1% and −3%. It makes training worse: the return falls (from +118.7% to +72.8%) and the drawdown does not (18.6%). In 2015–2019 the market dropped below its average several times and bounced back quickly, so the filter sold near the lows.
- The trend sleeve earns only 3.7% in B, with high volatility, and earns next to nothing in training, A and C.
- Combined, the Sharpe ratio in B reaches 0.19 at best.

## 5. Variant three: short SPY while the market is below its average

While SPY closes below its 200-day average, short SPY for a set share of net asset value; close the short when SPY is back above the average. Shorts pay a borrow fee of 0.5% a year. Some versions also use the filter (no equity sleeve below the average), some do not.

| Version | Training | B |
|---|---|---|
| 7% cap, short 30% | not run | −0.6% / **−0.69** / 2.4% / **5.9** / 0.20% |
| 7% cap, short 50% | +25.5% / **0.52** / **13.6%** / **19.0** / 0.50% | +2.6% / 0.66 / 4.0% / 3.4 / 0.42% |
| 7% cap, short 60% | +21.6% / **0.43** / **15.0%** / **20.0** / 0.51% | +4.3% / 0.87 / 5.6% / 3.4 / 0.56% |
| 6% cap, short 50% | +20.1% / **0.46** / **12.6%** / **21.1** / 0.43% | not read |
| 8% cap, short 50% | not run | +1.8% / **0.44** / 3.5% / 3.4 / 0.38% |
| 8% cap, filter, short 20% | not run | +2.0% / **0.57** / 3.1% / 3.2 / 0.33% |
| 8% cap, filter, short 30% | +24.8% / **0.45** / **16.3%** / **21.2** / 0.57% | +3.6% / 0.83 / 4.7% / 3.2 / 0.47% |
| 8% cap, filter, short 40% | +20.9% / **0.38** / **17.7%** / **21.6** / 0.58% | +5.2% / 0.96 / 6.2% / 3.3 / 0.62% |
| 10% cap, filter, short 30% | +32.9% / **0.51** / **19.7%** / **21.1** / 0.68% | +3.1% / 0.71 / 4.7% / 3.2 / 0.48% |
| 6% cap, filter, short 30% | +16.8% / **0.37** / **13.6%** / **21.7** / 0.44% | +4.0% / 0.95 / 4.7% / 3.2 / 0.47% |

- With a large enough short, B passes all four items (six versions).
- In training, all six miss on both Sharpe and drawdown. The reason is the same as for the filter: the declines of 2015–2019 were sharp falls followed by sharp rebounds, and the short lost money each time.
- Versions with a smaller short (30% without the filter, 20% with it) already fall short on Sharpe in B (−0.69 and 0.57), so their training periods were not run.

## 6. Why both ends cannot be met

Every rule that makes money in those six months of 2022 belongs to one family: go short or step aside when the market is falling. Such rules work in a sustained decline and lose money in a sharp fall and rebound. 2022 was the first kind and 2015–2019 the second, and the guidelines require the same parameters in every period.

"Drawdown duration under 4 months" requires a new high every four months for five years. SPY itself went more than a year without a new high in 2015–2016.

## 7. Files and QC projects

| Content | Files | QC project |
|---|---|---|
| Engine (the Round 6 engine plus three options) | `qc/round6_3/main.py`, used with `qc/round6/factor_lib.py` | 39410093 |
| Trend sleeve (Round 5 code, unchanged) | `qc/round5/trend_sleeve_v2.py` | 38861789 |
| Cash return (BIL buy-and-hold) | `qc/round6_3/cash_series.py` | 39411642 |
| Parameters and ID of every backtest | `results_round6_3/backtests.md` | |

The new engine options go in the last part of the `run` parameter, for example `F1|dv=0.5,gpa=0.25,accr=0.25|p50_k15_b30_cap20_vc8_mf200_hs30@oosB`:

- `vc8`: an 8% volatility cap (15% if omitted);
- `mf200`: no equity sleeve while SPY is below its 200-day average;
- `hs30`: short SPY for 30% of net asset value under the same condition.

Period names are those of Round 6: `IS`, `oosA`, `oosB`, `oosC`, `covid`, `lday`, with the dates in Section 1. Without the three options the engine reproduces Round 6 (`vc15@oosC`: +10.65% / Sharpe 1.051 / drawdown 7.89%).

The combinations in Section 4 use each backtest's daily net asset value (QC's equity curve). The same calculation on a single sleeve matches the engine's own statistics (7% cap in training: +47.4%, drawdown 9.9%, 14.7 months). Sharpe ratios are in excess of the BIL return.
