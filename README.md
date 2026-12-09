# Math 585 final project: rotation among the most-traded S&P 500 large caps

**Final strategy — F5, “Follow the Market’s Attention”.** F3's attention-plus-fundamentals selection, with weights from Hierarchical Risk Parity (√(dollar-volume weight × HRP weight)) and total exposure from a HAR volatility forecast (exposure = min(1, 15% / max(forecast, last month's volatility))). In-sample 2010–2019: Sharpe 1.12, max drawdown 13.6%, daily vol 0.72%.

- Presentation: `final_presentation_f5/Math585_F5_Final_Presentation.pptx` (and `.pdf`)
- Submit the standalone F5 report, revised from the 24-page sector study. [PDF](final_report_f5/submission.pdf) · [Word](final_report_f5/submission.docx) · [Markdown](final_report_f5/submission.md)
- [Blind test results and daily returns](https://github.com/nrsdjjd-spec/math-585-final-en/tree/f9aa809cb0b45fac53d8c3a69bb89d10e155155e/blind_period), March 6–December 6, 2023.
- The [extended research paper](final_report_f5/paper.pdf) contains the full set of experiments.
- Code, data and analysis scripts: `final_f5/` (see its README); QuantConnect project "Math585 F5 Final (Attention DV, HRP, HAR)", id 40728674
- Round 14 (regime switch with a short leg, kept as the future route): `round14/`

The sections below describe the earlier versions.

**Earlier baseline: Round 9, F3 (fixed on 2026-12-05).** Five sectors (technology, communication services, consumer defensive, healthcare, utilities), 15 names, sector money and stock weights by dollar volume, a 15% volatility cap, no credit-spread switch.

- F3 rules, code and data: `round9/f3/`. [Archived F3 report](https://github.com/nrsdjjd-spec/math-585-final-en/blob/61db7c5c1d7a8c5eb98c92da741758dc103df3fd/final_report_f3/paper.pdf).
- F2 code and research: `round8/`. Section 7.4 of the F5 submission reports the F2 paper-account results.

Daily-bar backtests. The universe is each day's S&P 500 constituents at that time. Signals use the close of day t and trades fill at the close of day t+1. Parameters are set using only the 2015–2019 training period, and the strategy runs unchanged from 2020 onward.

**The previous version is Round 8 F2: among the 50 most-traded large US companies, pick the 15 that are heavily traded, run a profitable business and have cash behind their profits; weight them by dollar volume and cap the portfolio's volatility (this part is Round 6 F1, unchanged); then hold half as much while the Baa credit spread is above its own one-year average.**

How the project got here: the main strategy of Rounds 1–3 was Round 3 Version B; Round 4 switched to choosing parameters by rules written in advance; Version 4.1 removed the per-stock switch and moved all numbers to QuantConnect backtests; Round 5 tried, on top of Version 4.1, new signals and portfolio models for the equity sleeve, futures and options hedges, trend sleeves, and a total-volatility target; Round 6 added two quality factors (gross profitability and low accruals) to Version 4.1's stock selection. Round 6.2 used the training data to check F1's composite weights and number of holdings. Round 6.3 tried to meet every risk guideline in the course instructions, did not succeed, and left the main version unchanged. Round 7 tested more than 200 further versions on top of F1 (trend lines on single stocks, market trend filters, macro switches and dynamic exposure rules) and kept one rule, the credit-spread switch. Round 8 is the hand-in version: F2 = F1 plus that switch, with the final research report and the delivered code.

## Working in this repository

`main` holds the current version (Round 9, F3) together with the Round 8 material. The branch `round8` holds the Round 8 hand-in as it was; `round6.2` and `round6.3` are earlier states, and the tag `round5-final` marks the Round 5 version. Please leave `main` as it is:

1. Create your own branch from `main`.
2. Add your work there. New files are best. If you change an existing file, say why in the commit message.
3. Open a pull request when you would like it reviewed or merged into `main`.

## Round 8 F2 (previous version)

Round 8 was the version prepared for hand-in before Round 9: the strategy **F2**, the final research report and the code delivered to the professor. F1's rules and parameters are unchanged; F2 adds one rule on top.

- **F1** (Round 6): the selection and volatility-cap rules described in the next section.
- **F2** = F1 + a credit-spread switch. On the last trading day of each month, compare Moody's Baa corporate yield minus the 10-year Treasury yield (FRED `BAA10Y`) with its own average over the previous 365 days. If it is above that average, every stock weight is multiplied by 0.5 for the following month; otherwise nothing changes. The 50% and the one-year window were written down before the switch's first backtest.

### Where things are

| What | Where |
|---|---|
| Final research report | [Archived Round 8 report and source files](https://github.com/nrsdjjd-spec/math-585-final-en/tree/61db7c5c1d7a8c5eb98c92da741758dc103df3fd/final_report) |
| Tables and figures of the report | [Tables](https://github.com/nrsdjjd-spec/math-585-final-en/tree/61db7c5c1d7a8c5eb98c92da741758dc103df3fd/final_report/tables) and [figures](https://github.com/nrsdjjd-spec/math-585-final-en/tree/61db7c5c1d7a8c5eb98c92da741758dc103df3fd/final_report/figures) |
| Final presentation | [Archived F2 slide deck](https://github.com/nrsdjjd-spec/math-585-final-en/blob/61db7c5c1d7a8c5eb98c92da741758dc103df3fd/final_presentation/Math585_Final_Presentation.pptx) |
| Delivered code (QuantConnect project `R8 F2 Final`, id 40169823) | `round8/code/main.py`, notes in `round8/code/README.md` |
| Round 8 notes: results, how to reproduce, what changed since Round 7 | `round8/README.md` |

The day-by-day research log of Rounds 7 and 8 (protocols, every attempt including the ones that failed, the independent overfitting audit) is written in Chinese and kept in the Chinese repository. Sections 7 to 9 of the report summarise it in English.

### Scorecard on the six course windows

QuantConnect backtests; each window is a separate backtest that starts on the window's first day with $10 million (period return / Sharpe / max drawdown):

| | In-sample 2015–2019 | OOS A | OOS B | OOS C | Covid stress | Liberation Day stress | Guideline items met (of 16) |
|---|---|---|---|---|---|---|---|
| SPY | +72.9% / 0.83 / 19.3% | +15.5% / 2.29 / 5.4% | −20.2% / −1.72 / 21.1% | +5.7% / 0.66 / 4.5% | +2.5% / 0.32 / 33.7% | +6.0% / 0.43 / 18.8% | 10 |
| F1 | +118.0% / 1.09 / 19.0% | +23.8% / 2.37 / 9.3% | −12.1% / −1.72 / 13.0% | +10.6% / 1.05 / 7.9% | +6.5% / 0.71 / 15.6% | +3.8% / 0.28 / 13.2% | 9 |
| **F2** | **+104.3% / 1.23 / 14.1%** | **+23.8% / 2.37 / 9.3%** | **−5.9% / −1.73 / 6.3%** | **+10.6% / 1.05 / 7.9%** | **+1.5% / 0.24 / 12.2%** | **−0.2% / −0.26 / 11.0%** | **10** |

All three pass both stress tests (period return above −15%).

Long history (annualised return / Sharpe / max drawdown): from 2000 to October 2026, SPY 8.2% / 0.46 / 55.2%, F1 9.8% / 0.62 / 51.3%, F2 8.7% / 0.64 / 36.9%; from 2015 to October 2026, SPY 13.5% / 0.70 / 33.7%, F1 18.1% / 1.02 / 22.8%, F2 15.6% / 1.03 / 18.8%.

### How to read these numbers

- The switch is a layer of insurance. It buys smaller drawdowns and it costs return: over the full period the maximum drawdown goes from 51.3% to 36.9% and the annual return from 9.8% to 8.7%; since 2015 it costs 2.5 points a year for 4.0 points less drawdown.
- The 50% reduction and the one-year window were fixed in advance. The choice of the credit spread among three candidate indicators was made after seeing results for 2015 onward, so no period in the data is an out-of-sample test of the switch.
- Since 2015, F1 held at a constant 80% has about the same drawdown as F2 (18.4% against 18.8%). What F2 adds beyond simply holding less comes from 2000–2002.
- Over the full period only the effect of the volatility cap is statistically distinguishable (Sharpe difference +0.20, 95% interval +0.04 to +0.36). For F1 against SPY and for F2 against F1 the intervals include zero.

### One correction to earlier numbers

The pandemic-window figures in the Round 6 section below (F1 +11.0% with a 7.3% drawdown) came from backtests that did not build the book in the first month of that window, because the constituent list was not yet available on the window's first day. The engine now builds the book on the first trading day the list is available (4 February 2020). The corrected figures are in the scorecard above (F1 +6.5% with a 15.6% drawdown). No other window changed.

### Reproducing Round 8

1. Open the QuantConnect project `R8 F2 Final` (id 40169823). Its code is `round8/code/main.py`.
2. Change only the four project parameters, not the code: `start`, `end`, `switch` (`on` = F2, `off` = F1) and `universe` (`sp500`; use `top500` before August 2009). The dates of the six course windows and of the four long periods are in `round8/code/README.md`.
3. The backtest id, run date and LEAN version behind each table of the report are in Appendix D of the report and in [the archived backtest catalog](https://github.com/nrsdjjd-spec/math-585-final-en/blob/61db7c5c1d7a8c5eb98c92da741758dc103df3fd/final_report/tables/native_runs_used.csv).

## Round 6 F1 (the selection and volatility-cap layers of F2; main version until Round 8)

The protocol was written before the round's backtests ([18](docs/18_round6_protocol.md)), and the full report is in [19](docs/19_round6_report_F1.md). All numbers come from QuantConnect backtests on QC data, with $10 million starting capital and 10 bp per side.

### How the stocks are picked each month

1. **Candidates:** the 50 S&P 500 constituents with the highest dollar volume over the past 63 trading days (one share class per company).
2. **Scores:** within these 50, rank by dollar volume, gross profit / total assets (Novy-Marx 2013) and low accruals (Sloan 1996), each turned into a 0-to-1 score. Financial data is aligned to its filing date.
3. **Composite** = 0.5 × dollar volume + 0.25 × gross profitability + 0.25 × low accruals. These weights were fixed before any backtest.
4. **Selection:** buy the top 15 by composite score; a stock already held is sold only after it drops out of the top 30.
5. **Weights:** by dollar volume, with a 20% cap per stock. The quality factors decide what to buy, not how much.
6. **Risk control:** when portfolio volatility goes above 15%, scale exposure down proportionally and hold the rest in BIL; no leverage. Rebalance monthly; trades fill at the next day's close.

- **Gross profitability** measures how much gross profit each dollar of assets produces, that is, whether the business itself makes money.
- **Low accruals** measures how much of the reported profit was actually received in cash: accruals = (net income − operating cash flow) ÷ average total assets, and lower is better.

An example (three made-up companies):

| | Dollar-volume score | Gross-profitability score | Low-accruals score | Composite |
|---|---:|---:|---:|---:|
| A: dollar volume rank 3 | 0.96 | 0.80 | 0.60 | 0.83 |
| B: dollar volume rank 12 | 0.78 | 0.20 | 0.30 | 0.52 |
| C: dollar volume rank 25 | 0.52 | 0.95 | 0.90 | 0.72 |

Version 4.1 would buy A and B; F1 buys A and C, pushing out B, which trades heavily but has thin margins and little cash behind its profit.

### Results at a glance

Annualized return / Sharpe / max drawdown; every period starts from cash at its first day:

| | 2015–19 training | 2009–14 veto | 2000–09 veto | 2020-01 to 2026-10 |
|---|---|---|---|---|
| **F1** | **17.0% / 1.094 / 19.0%** | **12.6% / 0.894 / 16.4%** | **0.0% / 0.049 / 49.8%** | **19.0% / 0.972 / 22.8%** |
| Version 4.1 | 15.7% / 1.016 / 19.7% | 12.2% / 0.866 / 20.1% | −2.2% / −0.097 / 52.7% | 18.4% / 0.941 / 23.2% |
| QQQ | 16.7% / 0.940 / 22.8% | 20.7% / 1.178 / 16.1% | −6.5% / −0.037 / 83.0% | 19.6% / 0.735 / 35.1% |
| SPY | 11.6% / 0.827 / 19.4% | 16.9% / 1.060 / 18.7% | −1.0% / 0.041 / 55.2% | 14.9% / 0.661 / 33.7% |

- F1 beats Version 4.1 in all four periods. Permutation test p = 0.06: when the quality ranks are shuffled at random, only 5.5% of the random versions do as well.
- In the training period and after 2020, F1's Sharpe is higher than both QQQ's and SPY's, with a smaller drawdown.
- 2009–14 was a broad rally, and F1 trails SPY and QQQ there. In the 2000–09 bear market, F1's drawdown is 5 points smaller than SPY's and 33 points smaller than QQQ's, but still about 50%.
- SPY and QQQ are buy-and-hold with no trading costs; every Sharpe uses returns in excess of BIL.

### One continuous backtest, 2015-01 to 2026-10

![2015-01 to 2026-10](figures/fig16_round6_2015_2026.png)

| | Annualized | Sharpe | Max drawdown | $1 grows to |
|---|---:|---:|---:|---:|
| **F1** | **18.8%** | **1.053** | **22.6%** | **$7.63** |
| QQQ | 18.3% | 0.792 | 35.1% | $7.30 |
| Version 4.1 | 17.7% | 0.992 | 22.4% | $6.86 |
| SPY | 13.5% | 0.704 | 33.7% | $4.47 |

### Where the "half dollar volume" comes from: a plateau, not a spike

Giving dollar volume half of the composite was fixed before any backtest. After F1 was set, we swept every mix of the three factors to see whether it had landed on a lucky point.

![Weight grid](figures/fig14_round6_weight_grid.png)

Training-period Sharpe (rows: dollar-volume share; columns: how the quality part is split):

| Dollar-volume share | Gross profitability only | Half and half | Low accruals only |
|---|---:|---:|---:|
| 0 (no dollar volume) | 0.974 | 1.044 | 1.041 |
| 1/6 | 0.911 | **1.107** | 1.024 |
| 1/3 | 1.069 | **1.111** | 1.073 |
| **1/2** | 1.102 | **1.094 (F1)** | 1.021 |
| 2/3 | 1.125 | 0.970 | 0.893 |
| 5/6 | 1.001 | 0.975 | 0.951 |
| 1 (= Version 4.1) | 1.016 | 1.016 | 1.016 |

- With the two quality factors split evenly, a dollar-volume share of 1/6, 1/3 or 1/2 gives 1.09–1.11, and the differences are smaller than the fill noise (about 0.05). F1 is on this plateau.
- Each quality factor alone gives a jagged line; the two together are the most stable.
- In both veto periods, the less dollar volume the better; the quality-only version has a 2009–14 Sharpe of 1.137 and a 2000–09 drawdown of 45.5% (report, section 5).

### From 2020 onward (run once after the freeze)

![2020-01 to 2026-10](figures/fig15_round6_2020_2026.png)

Sharpe for 2020-01 to 2026-10, with the training period for comparison:

| Dollar-volume share | Gross profitability only | Half and half | Low accruals only | Training, half and half |
|---|---:|---:|---:|---:|
| 0 (no dollar volume) | 0.832 | 0.871 | 0.902 | 1.044 |
| 1/6 | 0.900 | 0.896 | 0.812 | 1.107 |
| 1/3 | 0.947 | 0.943 | 0.917 | 1.111 |
| **1/2** | 0.953 | **0.972 (F1)** | 0.877 | **1.094** |
| 2/3 | 0.915 | 0.985 | 0.924 | 0.970 |
| 5/6 | 0.955 | 0.966 | 0.945 | 0.975 |
| 1 (Version 4.1) | 0.941 | 0.941 | 0.941 | 1.016 |

- After 2020 the best region moved right, to 1/2–2/3. 1/2 is the only setting in the good region in both periods.
- This period was known only after the fact; it is reported, and F1's parameters were not changed because of it. Version 4.1's results on this period had already been seen in Round 5, so it is not a clean out-of-sample test of the whole strategy.

Calendar-year returns (2026 through October):

| | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **F1** | 20.1% | 28.1% | −19.4% | 48.6% | 40.1% | 18.5% | 7.2% |
| Version 4.1 | 16.4% | 24.7% | −20.3% | 52.4% | 39.9% | 18.3% | 8.1% |
| QQQ | 48.7% | 27.4% | −32.6% | 54.8% | 25.6% | 20.8% | 12.8% |
| SPY | 18.3% | 28.7% | −18.2% | 26.2% | 24.9% | 17.7% | 11.7% |

Half-year windows (each a separate backtest starting from cash; period return / max drawdown):

| Window | F1 | Version 4.1 | SPY | QQQ |
|---|---|---|---|---|
| 2020-02 to 2020-08 (pandemic) | +11.0% / 7.3% | +8.7% / 7.9% | +2.5% / 33.7% | +21.8% / 28.6% |
| 2022-04 to 2022-10 | −12.1% / 13.0% | −12.4% / 13.3% | −20.2% / 21.2% | −26.0% / 27.4% |
| 2024-01 to 2024-07 | +23.8% / 9.3% | +24.1% / 9.1% | +15.5% / 5.4% | +18.0% / 7.1% |
| 2025-01 to 2025-07 | +3.8% / 13.2% | +0.8% / 11.6% | +6.0% / 18.8% | +7.3% / 22.8% |
| 2026-05 to 2026-11 | +10.7% / 7.9% | +5.7% / 8.3% | +5.7% / 4.5% | +3.6% / 11.2% |

### Code and data

- **Code:** `qc/round6/main.py`, `qc/round6/factor_lib.py`. F1 in the engine: `F1|dv=0.5,gpa=0.25,accr=0.25|p50_k15_b30_cap20@IS` (the part after `@` is the period).
- **QC projects:** 39074713 (training and veto periods), 39074712 (factor IC), 39076162 (permutation test), 39344361 (2020 onward).
- **Data:** `results_round6/`, with every backtest's ID and statistics.
- **Limitations:** the gain is modest (0.08 more training Sharpe, p = 0.06); the 2000–09 drawdown is still about 50%.

## Round 6.2: are the weights robust, and how many stocks to hold

Two checks made after the group meeting. They touch only the composite-score weights and the number of holdings; risk control is unchanged. The protocol was written before the monthly data were pulled ([20](docs/20_round62_protocol.md)); the full report is [21](docs/21_round62_report.md). F1 is still the main version.

**Weights.** Instead of fixing 1/2, 1/4, 1/4 in advance, let the training data estimate them:

- Weighting each factor by its past predictive power (IC) gives 0.35 / 0.35 / 0.30, close to equal weights. The estimate is imprecise: resampling the 58 months 10,000 times, the dollar-volume weight falls between 0.17 and 0.52 in 68% of resamples.
- F1's 1/2, 1/4, 1/4 is inside that range, so the data cannot reject it and cannot say whether it or equal weights is better; Version 4.1 (dollar volume only) is outside the range.
- Backtested on QC, the learned weights reach a training-period Sharpe of 1.119, which is 0.025 above F1's 1.094 and short of the 0.05 fixed in advance. F1's weights stay.

![Figure 17](figures/fig17_round62_weight_cloud.png)

**Holdings.** Same weights, with 5, 10, 15 or 20 holdings and a buffer of twice that number. CAGR / Sharpe / maximum drawdown:

| Holdings | 2015–19 training | 2009-08 to 2014-12 | 2000–09 | Effective holdings in training |
|---|---|---|---|---|
| 5 | 15.2% / 0.946 / 21.4% | 15.9% / 1.097 / 14.4% | 1.4% / 0.139 / 40.4% | 5.0 |
| 10 | 18.4% / 1.148 / 19.0% | 15.3% / 1.064 / 12.8% | 0.4% / 0.070 / 47.7% | 7.7 |
| 15 (main version) | 17.0% / 1.094 / 19.0% | 12.6% / 0.894 / 16.4% | 0.0% / 0.049 / 49.8% | 10.2 |
| 20 | 14.9% / 1.015 / 18.8% | 12.4% / 0.896 / 17.8% | −1.1% / −0.027 / 50.9% | 12.4 |

- With 10 holdings the training-period Sharpe is 0.054 above 15 holdings (the threshold fixed in advance is 0.05), and both veto periods are passed, so by the protocol's rule it meets the condition for replacing 15.
- That change has not been made: the main version still holds 15, and the 10-holding version has not been run from 2020 onward. The training-period edge is only 0.004 over the threshold, and that number was known before the protocol was written; see Sections 6 and 8 of the report.
- 5 holdings is the best in the two veto periods and the worst in training; 20 holdings earns less with no meaningfully smaller drawdown.

**The risk-management suggestions.** Volatility targeting, stops, market regimes, defensive assets, options hedging and leverage were all tested in some form in Round 5; Section 7 of the report maps each to the results. Not yet tested: cutting exposure on the portfolio's own drawdown, and identifying regimes with a statistical model.

- **Code:** `code/round62_weights.py`, `code/round62_figures.py`, `code/round62_backtests.py`; the monthly panel is exported by `qc/round6_2/factor_ic_panel.py`. The strategy engine is still `qc/round6/main.py`; weights and the number of holdings are set through the `run` parameter.
- **QC projects:** 39374479 (monthly panel), 39074713 (training and veto periods), 39344361 (2020 onward).
- **Data:** `results_round6_2/`; `backtests.json` holds each backtest's parameters, ID and statistics.

## Round 6.3 (an attempt, not adopted): checking against the course guidelines

The main version is still Round 6 F1. This was an attempt to meet every risk guideline in the course's final-project instructions (in each evaluation period: maximum drawdown < 10%, drawdown duration < 4 months, Sharpe ≥ 0.6, daily volatility < 1%). The full record is in [22](docs/22_round63_attempt.md). The instructions say these are not hard limits.

Period return / Sharpe / maximum drawdown / drawdown duration in months; items in **bold** miss the guideline:

| | Training 2015–2019 | A: 2024-01 to 07 | B: 2022-04 to 10 | C: 2026-05 to 11 |
|---|---|---|---|---|
| F1 (15% volatility cap) | +118.7% / 1.09 / **19.0%** / **14.0** | +23.8% / 2.37 / 9.3% / 2.6 | −12.1% / **−1.72** / **13.0%** / **5.9** | +10.7% / 1.05 / 7.9% / 2.4 |
| Volatility cap lowered to 7% | +47.4% / 0.89 / 9.9% / **14.7** | +13.0% / 2.60 / 3.4% / 1.1 | −5.6% / **−1.78** / 5.9% / **5.9** | +5.2% / 0.86 / 3.6% / 2.4 |
| 8% cap + moving-average filter + short 30% SPY below the average | +24.8% / **0.45** / **16.3%** / **21.2** | not run | +3.6% / 0.83 / 4.7% / 3.2 | not run |

- F1 as it is meets 9 of the 16 items (daily volatility, not shown in the table, is slightly above 1% in A and C).
- A 7% volatility cap brings the drawdown under 10% in all four periods; the cost is a training-period CAGR of about 8% instead of about 17%.
- A short-SPY hedge makes the 2022 period pass all four items, but the same rule makes the training period miss on both Sharpe and drawdown.
- No variant meets all the requirements, so the main version is unchanged.

- **Code:** `qc/round6_3/main.py` (the Round 6 engine plus the options `vc`, `mf200` and `hs`), `qc/round6_3/cash_series.py`.
- **QC projects:** 39410093 (engine), 38861789 (Round 5 trend sleeve), 39411642 (cash return).
- **Data:** `results_round6_3/backtests.md`, the parameters and IDs of 117 backtests.

## Round 5

Round 5 tried four kinds of improvement on top of Version 4.1, using the course's momentum, portfolio models, futures and options. The rules for each were written before it ran ([16](docs/16_round5_execution_protocol.md)), the full report is in [17](docs/17_round5_report.md), and all numbers come from QuantConnect backtests.

| Improvement | Approach | Result |
|---|---|---|
| Equity sleeve | Residual momentum + Black–Litterman (Ledoit–Wolf covariance) | Training-period Sharpe 0.76–0.87, below Version 4.1's 1.02; not adopted |
| Risk-cutting tools | Selling stocks, shorting ES futures, buying SPY put spreads | Selling stocks is the best value; kept |
| Trend sleeve | Time-series momentum on 11 ETFs or 28 futures, long-only or long-short | Too weak in 2015–2019; all six candidates failed the retention criteria |
| Total-volatility target | σ\* from 8% to 20%, leverage cap 1.0–1.4x | Leverage raises the training-period return, but stress-period drawdowns are all deeper than SPY's; the rule picks σ\* = 18.5% with no leverage |

- **Final version:** Version 4.1, plus one more layer that cuts exposure when Version 4.1's realized volatility exceeds 18.5%, with no leverage. QC project 38862989, code `qc/round5/final.py`.
- **Interactive chart:** [figures/round5_vol_target.html](figures/round5_vol_target.html) (a single HTML file; download it and open it in a browser). Drag σ\* and switch the leverage cap to see return and drawdown in the training period, 2009–2014 and 2000–2009.
- **Long bear market:** Version 4.1 drew down 51% in 2000–2002. None of this round's risk-layer changes can stop this, and the trend sleeve, which can, was not selected because it was too weak in 2015–2019. This is left for the next round.

| 2015-01 to 2026-10 (QC, 10 bp per side) | Annualized | Sharpe | Max drawdown |
|---|---:|---:|---:|
| Round 5 final version | 17.1% | 1.00 | 20.6% |
| Version 4.1 | 17.7% | 0.99 | 22.4% |
| SPY | 13.5% | 0.70 | 33.7% |

Test period run once only after the freeze (2020-01 to 2026-10, started at the beginning of 2020): final version 18.0% / 0.95 / 23.4%, Version 4.1 18.4% / 0.94 / 23.2%, SPY 14.9% / 0.66 / 33.7%. The results of Version 4.1 and earlier rounds on this period had been seen before Round 5, so it is not a clean out-of-sample test of the whole strategy; see [17](docs/17_round5_report.md), section 9.

## Version 4.1

The Round 4 frozen version's per-stock trend switch added no value even in the training period. Version 4.1 removes only the switch and leaves the other rules alone, with the selection rule written in advance; see [12](docs/12_version_4_1_drop_the_switch.md).

- **Rules:** each month, hold the 15 SPY constituents with the highest 63-day average dollar volume, weighted by dollar volume (20% cap per stock), sold only after dropping out of the top 30; 15% portfolio volatility cap, no leverage.
- **Data:** all data and backtests are from QuantConnect, QC project ID 38849428.
- **Training period (QC, 2015–2019):** Sharpe 1.016 without the switch, 1.013 for the frozen version; order days per year fall from 31 to 24.

| 2015-01 to 2026-10 (QC, 10 bp per side) | Annualized | Sharpe | Max drawdown |
|---|---:|---:|---:|
| Version 4.1 | 17.7% | 0.99 | 22.4% |
| Round 4 frozen version | 14.7% | 0.84 | 19.2% |
| SPY | 13.5% | 0.70 | 33.7% |

The Sharpe here is the annualized daily return minus the daily BIL return. Max drawdown is within 10% in course windows A, B, C and Liberation Day.

## Round 4

Three things changed from Round 3:
- **All parameters are chosen by rules written in advance, using only the 2015–2019 training period.** The protocol was written before any training-period grid ran; see [09](docs/09_round4_protocol.md).
- **The universe widens to 15 or more stocks**, chosen by dollar volume, rather than a fixed 10.
- **Implementation problems are fixed:** multiple share classes of one company count as one stock, and cash earns the T-bill rate daily.

Approach:
- All combinations of 8 dimensions, 19,520 configurations, run on the training period only.
- Selection is by dimension, not by taking the top result: combinatorially symmetric cross-validation within the training period shows a 55% probability of overfitting for taking the top result and 28% for main-effects selection.
- Within the training period there were also first-half and second-half comparisons, the deflated Sharpe ratio, the SPA test, parameter neighbourhoods and rebalance-date luck.

| 2015-01 to 2026-10 (continuous, 10 bp) | Annualized | Sharpe | Max drawdown |
|---|---:|---:|---:|
| Frozen version | 15.6% | 0.89 | 18.7% |
| Revised version (switch removed after the freeze, reselected by the original rule) | 21.6% | 1.01 | 31.7% |
| Switch removed only (comparison) | 18.6% | 1.03 | 22.8% |
| Round 3 Version B (corrected) | 23.8% | 1.02 | 26.3% |
| QQQ | 18.9% | 0.81 | 35.1% |
| SPY | 13.9% | 0.72 | 33.7% |

The Sharpe here is net of the T-bill rate.

- **Frozen version:** top 15 by dollar volume, weighted by dollar volume (20% cap per stock), sold only after dropping out of the top 30, a 12-month ±5% per-stock trend switch, and a 15% portfolio volatility cap.
- **Revised version:** the per-stock switch added no value even in the training period (in pairwise comparison, the best of 10 switch types beat "no switch" at most 18% of the time). Reselecting by the original rule after removing it gives "top 15 by dollar volume, weighted by dollar volume, no buffer, 20% volatility cap".
- **Lesson from the revision:** after the switch was removed, the rule chose a wider volatility cap in the training period, and the 2022 drawdown grew as a result. The volatility cap is a risk preference. It should be set in advance from a risk budget, not picked by training-period Sharpe. See [10](docs/10_round4_results.md), section 9.
- **QuantConnect check:** after porting the frozen version to QC, the training period shows 15.7% annualized and a 19.2% max drawdown; the local engine shows 16.4% and 18.7%.

## Round 3 Version B

- At each month end, take the 10 S&P 500 constituents with the highest average dollar volume over the past 63 trading days, 10% each.
- If a stock's return over the past 126 trading days is ≤ 0, its 10% goes to cash until the next check.
- 2015–2026: 24.2% / Sharpe 1.11 / max drawdown 26.5% (not net of the risk-free rate). It fails in 2000–2014 (0.8% annualized, 53% drawdown).

## Documents

| File | Content |
|---|---|
| [22_round63_attempt.md](docs/22_round63_attempt.md) | Round 6.3 (an attempt, not adopted): checking against the course's final-project guidelines with a lower volatility cap, a moving-average filter with a trend sleeve, and a short-SPY hedge |
| [21_round62_report.md](docs/21_round62_report.md) | Round 6.2 report: three ways of backing out the composite weights, backtests of the learned weights, the holdings-count experiment, and how the group's risk-management suggestions map to Round 5 |
| [20_round62_protocol.md](docs/20_round62_protocol.md) | Round 6.2 protocol, written before the training-period monthly data were pulled |
| [19_round6_report_F1.md](docs/19_round6_report_F1.md) | Round 6 report: F1's theory, monthly process, factor admission, five construction forms, permutation test, weight grid, veto periods, results from 2020 onward |
| [18_round6_protocol.md](docs/18_round6_protocol.md) | Round 6 protocol, written before the round's backtests |
| [17_round5_report.md](docs/17_round5_report.md) | Full Round 5 report: equity sleeve, risk tools, shorting tools, trend sleeve, total-volatility target, final version |
| [16_round5_execution_protocol.md](docs/16_round5_execution_protocol.md) | Round 5 execution protocol, written before the new components ran |
| [15_round5_risk_research_results.md](docs/15_round5_risk_research_results.md) | Round 5 risk research: stop-loss, take-profit, downside volatility, trend switching, leverage, and the 2000–2009 stress test |
| [14_round5_risk_research_protocol.md](docs/14_round5_risk_research_protocol.md) | Protocol for the Round 5 risk research |
| [13_round5_proposal.md](docs/13_round5_proposal.md) | Round 5 proposal |
| [figures/round5_vol_target.html](figures/round5_vol_target.html) | Interactive chart of the total-volatility target |
| [12_version_4_1_drop_the_switch.md](docs/12_version_4_1_drop_the_switch.md) | Version 4.1: protocol, QC training-period comparison, windows after the freeze |
| [11_full_story_presentation.md](docs/11_full_story_presentation.md) | The full Round 4 story: idea, theory, how each parameter was chosen in the training period, results after the freeze, failure scenarios |
| [10_round4_results.md](docs/10_round4_results.md) | Round 4 results: training-period selection and validation, windows after the freeze, QC check, one traced trade; section 9 is the revision after the freeze |
| [09_round4_protocol.md](docs/09_round4_protocol.md) | Round 4 protocol, written before any training-period grid ran |
| [08_round3_review_and_upgrade_plan.md](docs/08_round3_review_and_upgrade_plan.md) | Round 3 review: the 44 configurations tried in the training period, overfitting tests, sources of return in 2025–2026 |
| [07_round3_results_megacap_rotation.md](docs/07_round3_results_megacap_rotation.md) | Round 3 results: Version B beats SPY and QQQ after 2015 and fails in 2000–2014 |
| [06_round3_protocol_megacap_momentum.md](docs/06_round3_protocol_megacap_momentum.md) | Round 3 protocol and revision record |
| [05_innovation_experiment_protocol.md](docs/05_innovation_experiment_protocol.md) | Round 2 "rank buffer for winners" experiment: protocol first, results after |
| [04_conclusions_and_walkthroughs.md](docs/04_conclusions_and_walkthroughs.md) | Conclusions of Rounds 1 and 2: the strategies worth continuing, each explained through one trade |
| [03_replication_results.md](docs/03_replication_results.md) | All numbers for the 22 Round 1 configurations: three cost levels, course windows, turnover |
| [02_public_strategy_catalog.md](docs/02_public_strategy_catalog.md) | Public strategies replicated: sources, rules, deviations from the originals |
| [figures/](figures/) | Figures |

## Directory

```
docs/                 The documents listed above
code/                 Engine and strategies (pure Python: numpy, pandas, duckdb, scikit-learn)
  build_snapshot.py   Downloads public data and builds the point-in-time constituent panel (checks SHA-256)
  engine.py           Daily engine: signal at the close of t, fill at the close of t+1, dollar accounting, delistings, optional daily interest on cash
  strategies.py       Strategy classes of Rounds 1 and 2; class comments give sources and deviations
  registry.py         The 22 Round 1 configurations; build_innovation() is the 9 of Round 2
  metrics.py          Return, risk and turnover metrics and window definitions
  check_engine.py     Engine checks: SPY reconciliation, independent momentum recomputation, costs, future-data truncation test
  run_all.py          Batch runs (0/10/25 bp)
  analyze.py          Summary tables
  diagnostics.py      Sell diagnostics for the buffer experiment
  trade_story.py      Traces a single trade: why bought, why kept, why sold
  make_charts.py      Charts (Round 3 charts are in make_charts_round3.py)
  megamomentum.py     Round 3 strategies: MegaMomentum (original design), MegaCapRotation (A/B/C)
  round3.py           Round 3: training-period grid → selection → freeze → course windows and appendix
  analyze_round3.py   Round 3 summary tables
  review_round3.py    Round 3 review: alpha by period, break tests, switch accuracy, stock contributions, deflated Sharpe ratio
  round3_trials.py    Reruns the 43 Round 3 training-period configurations and computes overfitting metrics
  universe.py         Dedupes multiple share classes of one company; daily T-bill rate
  rotation4.py        Round 4 strategy class Rotation4 (each grid dimension is a parameter)
  round4.py           Round 4: training-period grid → selection by dimension → in-training validation → windows after the freeze
  analyze_round4.py   Round 4 tables, charts and per-check decision log
  overfit.py          Probability of backtest overfitting (CSCV), deflated Sharpe ratio, effective number of trials, SPA test
  switch_check.py     Check for the Round 4 revision: did the per-stock switch help in the training period and in 2000–2014
  revise_round4.py    Round 4 revision: remove the switch, reselect by the original rule, freeze, run once only
  qc41_report.py      Version 4.1: tables and charts from the QC backtest results
  rotation5.py        Strategy class for the Round 5 risk research (stop-loss, take-profit, downside volatility, trend switching, leverage)
  round5_grid.py      Local grid for the Round 5 risk research; analyze_round5*.py do the pairwise comparisons
  diag_round5.py      How the volatility cap behaves in sharp rallies, sharp drops and slow declines; event_study_round5.py is the event study after single-stock crashes
  replicate_vol_management.py  Replicates total and downside volatility management on Ken French data
  combo_round5.py     Stage 0: monthly mix of the ETF trend sleeve and Version 4.1
  round5_portfolio.py Round 5 portfolio layer: equal risk contribution, total-volatility target, leverage cap, financing cost (from each sleeve's daily QC NAV)
  build_round5_viz.py Builds the interactive chart figures/round5_vol_target.html (template round5_viz_template.html)
  round6_weight_grid_build.py, round6_weight_grid_plot.py  Round 6 weight grid: summary and chart
  round6_forward_report.py  Round 6 results from 2020 onward: tables and charts
  round62_weights.py, round62_figures.py, round62_backtests.py  Round 6.2: weights, figures 17–18, backtest tables and figure 19
  vast_*.sh           Scripts for the full cloud runs
results/              Round 1 results (summary.csv, turnover.csv, tables/)
results_innovation/   Round 2 buffer experiment results
results_round3/       Round 3 results: training-period grid, window runs, 2000–2014 appendix, tables/
results_review/       Output of the Round 3 review, including the training-period trial ledger trial_ledger_IS.csv
results_round4/       Round 4 results: grid_IS.csv (19,520 configurations), main_effects_IS.csv, validation_IS.json,
                      selection.json, runs.csv, tables/; the revision is in switch_check/ and revision/
vast_logs/            Logs, environments and hashes of the cloud runs
qc/main.py            QuantConnect version of Rounds 1 and 2
qc/round4/main.py     QuantConnect version of the Round 4 frozen version
qc/round4_1/main.py   QuantConnect code for Version 4.1; the parameter run selects the version and window
results_round4_1/     QC backtest results for Version 4.1: qc_runs.csv, qc_backtests.json, monthly NAV, calendar-year returns
qc/round5/            Round 5 QuantConnect code: equity_sleeve.py (equity sleeve and hedging tools), futures_trend.py,
                      trend_sleeve_v2.py, cash_series.py, final.py (final version); main.py and trend_sleeve.py are the risk research and stage 0
results_round5/       Round 5 results: risk-research grids and pairwise tables, diagnostics/, literature/, QC summaries of each sleeve,
                      daily/ (daily QC NAV of each sleeve), qc_backtests_round5*.json (QC backtest IDs)
qc/round6/            Round 6 QuantConnect code: main.py (F1 and the other construction forms, parameter run),
                      factor_lib.py (the 18 factors), factor_ic.py (factor IC), permutation.py (permutation test)
results_round6/       Round 6 results: factor_admission.md, backtests.txt (all training and veto backtests), perm_F1.json,
                      weight_grid* (weight grid), forward* (2020 onward), all_monthly.json, benchmarks.txt (SPY, QQQ)
qc/round6_2/          Round 6.2: factor_ic_panel.py (the factor-IC project plus one log line; exports the training-period monthly panel)
results_round6_2/     Round 6.2 results: monthly panel, weights.json (weights, bootstrap, cross-validation), backtests.json (parameters,
                      ID and statistics of every backtest), tables_en.md, monthly_pairs_vs_F1.json (month-by-month comparisons)
qc/round6_3/          Round 6.3 (attempt): main.py (the Round 6 engine plus volatility-cap, moving-average-filter and short-SPY options), cash_series.py
results_round6_3/     Round 6.3 (attempt): backtests.md (parameters and ID of every backtest)
```

Trade-by-trade fills (`fills/`), daily return matrices and the Round 4 grid's daily returns (about 100 MB) are not in the repository. The commands below regenerate them.

The figures in this repository were redrawn with English labels from saved results. In `fig6` the RSP line comes from the Round 1 buy-and-hold series, which starts one trading day after RSP's first close, so its end value reads 3.6x rather than the 3.7x that `code/make_charts_round3.py` gives from the price panel.

## Reproduction

The data source is the public [Johnbrick123/sp500-data](https://github.com/Johnbrick123/sp500-data) release `data` (updated nightly by the publisher). This project uses the 2026-10-31 version. The SHA-256 of `prices.parquet` is `65d2a2df…7d26`, and the hashes of all files are in `results/snapshot.json`. Results rebuilt after the publisher updates the data may differ; use the hashes to tell whether it is the same version. Fama-French factors come from the Ken French data library, and the file hash is in `vast_logs/ff_sha256.txt`.

```bash
cd code
python -B build_snapshot.py --raw ../work/raw --out ../work/data
python -B check_engine.py ../work/data ../work/ff/F-F_Research_Data_Factors.csv
python -B run_all.py --data ../work/data --ff ../work/ff/F-F_Research_Data_Factors.csv --out ../results --costs 0 10 25
python -B run_all.py --registry build_innovation --data ../work/data --ff ../work/ff/F-F_Research_Data_Factors.csv --out ../results_innovation --costs 0 10 25
python -B analyze.py ../results
python -B diagnostics.py ../work/data ../work/ff/F-F_Research_Data_Factors.csv ../results_innovation 10
python -B round3.py --data ../work/data --out ../results_round3
python -B analyze_round3.py ../results_round3 ../work/ff/F-F_Research_Data_Factors.csv
python -B review_round3.py ../results_round3 ../work/data ../work/ff/F-F_Research_Data_Factors.csv ../results_review ../figures
python -B round3_trials.py ../work/data ../results_review
python -B round4.py --data ../work/data --ff ../work/ff/F-F_Research_Data_Factors.csv --out ../results_round4 --work ../work/r4 --workers 16
python -B analyze_round4.py ../results_round4 ../work/data ../work/ff/F-F_Research_Data_Factors.csv ../figures
python -B switch_check.py ../results_round4 ../work/data ../work/ff/F-F_Research_Data_Factors.csv
python -B revise_round4.py ../results_round4 ../work/data ../work/ff/F-F_Research_Data_Factors.csv
```

The official results of Rounds 1–3 ran on a cloud instance: Python 3.12, numpy 2.3.5, pandas 2.3.3, scikit-learn 1.7.2, with the data downloaded afresh on the instance. Round 4 ran locally on Windows (Python 3.14), and the raw data hashes match on both sides.

Version 4.1's numbers come from QC: put `qc/round4_1/main.py` in a QC project and set the parameter `run` to `frozen@IS`, `off_b2@IS` and `off_b1@IS` in turn. After the choice, run `off_b2@A`, `@B`, `@C`, `@covid`, `@liberation` and `@cont` (the same for the frozen version). At the end of each backtest the algorithm writes its statistics to the top of the results page. Collect them in `results_round4_1/qc_runs.csv`, then run:

```bash
cd code
python -B qc41_report.py ../results_round4_1 ../figures
```

Round 5's numbers also come from QC: put each file in `qc/round5/` in a QC project (as `main.py`). The parameters are in the comments at the top of each file, and the parameters and ID of each backtest are recorded in `results_round5/qc_backtests_round5b.json`. Each sleeve's daily NAV is stored in `results_round5/daily/`. Regenerate the portfolio layer and the interactive chart with:

```bash
cd code
python -B round5_portfolio.py ../results_round5 E0cont none r5_eqonly v41S none
python -B build_round5_viz.py ../results_round5 ../figures/round5_vol_target.html ../results_round5/viz_variants.json
```

Round 6's numbers also come from QC: put `qc/round6/main.py` and `qc/round6/factor_lib.py` in a QC project and set the parameter `run`, for example `F1|dv=0.5,gpa=0.25,accr=0.25|p50_k15_b30_cap20@IS` for F1 or `V41||@IS` for Version 4.1. The periods are `IS`, `pre`, `S`, `fwd` (2020-01 to 2026-10), `all` (2015-01 to 2026-10) and the half-year windows `covid`, `oosB`, `oosA`, `lday`, `oosC`. Each backtest writes its statistics to the log as `R6_STATS`; the IDs are in `results_round6/`. Redraw the round-6 tables and charts with:

```bash
cd code
python -B round6_weight_grid_build.py
python -B round6_weight_grid_plot.py
python -B round6_forward_report.py
```

Round 6.2: put `qc/round6_2/factor_ic_panel.py` (as main.py) and `qc/round6/factor_lib.py` in one QC project, set the parameter `run` to `ic@IS`, and save the log lines that start with `R62P` as the panel file. Backtests of the learned weights and of each holdings count use the Round 6 engine with a different `run` parameter; their statistics are collected in `results_round6_2/backtests.json`. Then:

```bash
cd code
python -B round62_weights.py ../results_round6_2/panel_IS_qc39374479_371bfea6.jsonl ../results_round6_2
python -B round62_figures.py ../results_round6_2 ../figures --lang en --stem-a fig17_round62_weight_cloud --stem-b fig18_round62_shrinkage_cv
python -B round62_backtests.py ../results_round6_2 ../figures --lang en
```

## How to read the result files

- `summary.csv`, `runs.csv`: return, Sharpe, max drawdown, longest underwater days, daily VaR95, monthly hit rate and average exposure for each configuration × cost × window.
- `turnover.csv`: actual order days per year, annual traded value ÷ NAV, share of the book cleared at each rebalance, and the median and mean holding days.
- `tables/`: comparison tables generated by each round's analysis scripts.
