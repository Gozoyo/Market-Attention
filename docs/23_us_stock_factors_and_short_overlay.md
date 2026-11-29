# F1.5 Round 1 — F1 Short Overlay

The stock study found that low earnings yield and weak gross profitability helped identify next-month losers. The short book itself struggled to turn that finding into a standalone return. As an overlay, it cushioned selloffs and sometimes reduced peak-to-trough losses.

**F1.5** names the fixed 50/50 version with standard F1 longs at a 15% volatility target and 30 inverse-volatility-weighted shorts at a 7% target, without a stop-loss.

- The stock study covers **141 formation months**, January 2015 through September 2026, with outcomes through October 2026. It uses an order-free QuantConnect backtest to run historical data queries.
- The portfolio comparisons cover **January 2018 through October 2026**, beginning in the first year of the historical short-availability data. The sleeves were executed separately in QuantConnect and then combined using their daily equity curves.
- Some rules were specified before their individual runs. The sequence of follow-up questions used overlapping history. Read the results as exploratory historical evidence.

## Results at a glance

**F1.5 was the best combined long/short variation by Sharpe.** The ranking uses Sharpe above Treasury bills as the overall criterion because it measures excess return per unit of volatility. The return and drawdown leaders answer different questions. The rankings cover 52 combined variations and the standalone baselines over January 2018 through October 2026. The cash benchmark is outside the strategy ranking.

| Category won | Strategy | Annualized return | Sharpe above BIL | Max drawdown |
|---|---|---:|---:|---:|
| Best combined Sharpe | **F1.5**, fixed 50/50, 15% long / 7% inverse-volatility short | 9.51% | **0.956** | 8.45% |
| Highest combined return | 12-month SPY split, 15% long / 7% original equal-weight short | **12.54%** | 0.878 | 12.31% |
| Smallest drawdown, including standalone baselines | Fixed 50/50, 7% long / 7% original equal-weight short | 5.60% | 0.634 | **4.37%** |
| Highest Sharpe including standalone baselines | F1 long only, 7% target | 10.34% | **0.966** | 9.91% |
| Highest return including standalone baselines | F1 long only, 15% target | **18.23%** | 0.956 | 22.59% |

All three combined leaders use no stop-loss. F1.5's Sharpe was only about 0.01 below 7%-target F1 long only. F1.5 earned 9.51% annualized versus 10.34% for that long-only baseline, with maximum drawdowns of 8.45% and 9.91%, respectively. The Sharpe ranking is descriptive for this sample.

Annualized return / Sharpe above BIL / maximum drawdown from daily marks, January 2018 through October 2026:

| Strategy | Return | Sharpe | Drawdown |
|---|---:|---:|---:|
| F1 long only, 15% target | 18.23% | 0.96 | 22.59% |
| F1 long only, 7% target | 10.34% | 0.97 | 9.91% |
| Original short only, 15% target | −0.22% | −0.08 | 46.06% |
| Original short only, 7% target | 0.65% | −0.20 | 22.29% |
| Fixed 50/50, 15% long / 7% original short | 9.71% | 0.86 | 8.80% |
| Dynamic, 15% long / 7% original short | 12.54% | 0.88 | 12.31% |
| Fixed 50/50, 7% long / 7% original short | 5.60% | 0.63 | 4.37% |
| **F1.5**, fixed 50/50, 15% long / 7% inverse-volatility short | 9.51% | 0.96 | 8.45% |
| Dynamic, 15% long / 7% inverse-volatility short | 12.46% | 0.91 | 12.24% |

[Standalone results](../research/ethan2/combined_book/runs/standalone_comparison.json), [original short overlay grid](../research/ethan2/combined_book/runs/vol_target_grid.json), and [inverse-volatility overlay results](../research/ethan2/combined_book/runs/inverse_short_comparison.json).

The [course-window comparison](../results_short_overlay/guidelines.md) scores the leaders on the required calendar windows and explains the pre-2018 short-borrow coverage gap.

## 1. The question and the data

Round 6 F1 uses dollar volume, gross profitability and low accruals to rank stocks in a liquid large-cap universe. This work asked whether those and the other Round 6 signals also identified the downside tail across a broad U.S. stock universe. The original Stage A admission test ranked a top-50 dollar-volume universe and evaluated monthly cross-sectional IC. Its rejections are specific to that universe and decision rule. [Original factor admission record](../results_round6/factor_admission.md).

The broad study uses historical U.S.-domiciled, exchange-listed common shares, including former listings. It keeps stable share-class identifiers and uses filings available by the last trading close of each signal month. Dollar volume uses 63 sessions of raw closing prices times share volumes. Gross profitability is trailing gross profit divided by assets. Low accruals use cash flow from operations minus net income, scaled by average assets where the comparison balance sheet is available. Market direction uses the realized following month's adjusted VTI return.

The 12-month 2015 pilot had 40,474 eligible stock-months, of which 40,108 had complete returns. It flagged 143 terminal events with unknown proceeds and 223 missing endpoints. Original filing dates were checked on AAPL, MSFT and NFLX. The audit flagged the LO exit with unknown proceeds and checked NFLX across its split. A last-trade price can identify the end of trading while leaving the investor's recovery unknown. The data runner retained such rows in formation ranks and left their outcome blank.

The first full three-factor run had **506,385 eligible stock-months**, with **500,338 complete returns (98.81%)**, **2,373 unknown terminal outcomes**, and **3,674 missing endpoints**. Outcome gaps were more common in the smaller size groups. The expanded staged run had 505,253 eligible stock-months and 500,566 complete returns. The logs also retain universe rows excluded for inadequate classification. The reported results describe the classified universe and observed outcomes. [Pilot validation](../research/ethan2/us_stock_factors/runs/pilot_audited/validation_logs.json) · [Full coverage](../research/ethan2/us_stock_factors/runs/full/audit_summary.json) · [Expanded coverage](../research/ethan2/us_stock_factors/runs/expanded_staged/audit_summary.json).

## 2. Single factors and the downside tail

Per-stock Spearman is the correlation over time between that stock's factor percentile and its next-month return relative to VTI, then summarized across stocks. The table uses the minimum of 24 paired months within each regime. The downside hit rate is the share of the weakest signal decile that actually finished in the worst return decile. A random decile would hit 10%. The return gap is the weak decile's average return minus the factor's middle 80%. The loss rate measures how often the weak group finished below zero. Downside statistics give each month equal weight.

| Factor | Market month | Median Spearman | Bottom-decile hit | Return gap | Weak-group loss | Peer loss |
|---|---|---:|---:|---:|---:|---:|
| Dollar volume | All | −0.094 | 14.3% | +0.95 pp | 51.8% | 48.5% |
| Dollar volume | Up | −0.093 | 15.2% | +0.56 pp | 46.2% | 39.6% |
| Dollar volume | Down | −0.088 | 12.6% | +1.75 pp | 63.4% | 66.8% |
| Gross profitability | All | +0.004 | 21.0% | −0.77 pp | 54.7% | 48.5% |
| Gross profitability | Up | +0.001 | 20.3% | −0.05 pp | 47.2% | 39.6% |
| Gross profitability | Down | +0.010 | 22.3% | −2.28 pp | 70.2% | 66.8% |
| Low accruals | All | +0.009 | 11.5% | −0.03 pp | 49.8% | 48.5% |
| Low accruals | Up | +0.007 | 11.6% | +0.25 pp | 41.0% | 39.6% |
| Low accruals | Down | +0.008 | 11.2% | −0.62 pp | 68.1% | 66.8% |
| Earnings yield | All | −0.011 | 28.8% | −1.00 pp | 59.3% | 48.5% |
| Earnings yield | Up | −0.006 | 28.2% | +0.14 pp | 53.0% | 39.6% |
| Earnings yield | Down | −0.011 | 30.1% | −3.37 pp | 72.3% | 66.8% |

There were 95 up months and 46 down months. Earnings yield was the strongest downside candidate on the combination of hit rate, loss rate and return gap. Weak gross profitability was the clearest candidate among F1's existing inputs. Some variables caught more bottom-decile names but also had a positive average return gap. A few large gains in the weak group can undo many correct loss predictions. The 18-signal table has coverage and six-month block intervals. Standardized unexpected earnings had zero usable coverage because the quarterly EPS series lacked a verified common share basis. [Full factor and regime results](../research/ethan2/us_stock_factors/runs/expanded_staged/results_by_market.csv).

The separate negative-return audit found that about **99.9% of realized bottom-decile observations** in its paired universes had negative returns. That figure describes stocks identified after observing returns. Earnings yield's **28.8% hit rate** and **59.3% loss rate** describe stocks selected before observing returns. [Negative-return audit](../research/ethan2/us_stock_factors/runs/bottom_decile_audit/percent_negative.json).

## 3. Combinations and moving averages

The rationale for a second signal was to separate severe weakness from noise within the first signal's weak tail. The first four combinations gated on the weakest 20% of the first factor and used the remaining factor ranks to select half the gate. The value, payout and reversal combination averaged ranks across the matched universe. Every comparison kept the eligible stocks and predicted breadth the same within its family.

| Combination | Paired baseline | Difference in bottom-decile hit | Difference in weak-group loss |
|---|---|---:|---:|
| Earnings yield + beta | Earnings yield | −5.63 pp | −4.73 pp |
| Gross profitability + accruals | Gross profitability | −9.97 pp | −4.57 pp |
| Earnings yield + beta + asset growth | Earnings yield + beta | −0.34 pp | +0.15 pp |
| Volatility + earnings yield + accruals | Volatility + earnings yield | −1.44 pp | −0.61 pp |
| Book-to-market + payout + reversal | Book-to-market | +3.17 pp | +2.13 pp |

The payout combination improved hits and losses relative to book-to-market, with a return-gap interval spanning zero. The first two tests showed that the additional factors diluted the two strongest simple signals. The 20-, 50-, 100- and 200-day moving averages tested price trend within the weak-profitability gate. The 200-day rule came closest to the standalone profitability hit rate and widened the negative return gap by **0.92 pp in down months**. Across all months its hit rate fell by 0.86 pp. The follow-up found that the hit-rate increment was **+1.85 pp** in the weakest 12–1 momentum third and **−5.78 pp** in the strongest third. Sorting on lagged weekly return autocorrelation showed less separation. Down-month results use realized market direction, which is only available after the trade window.

[Five paired combinations](../research/ethan2/us_stock_factors/runs/combinations_full/downside_comparisons.csv) · [Four moving-average horizons](../research/ethan2/us_stock_factors/runs/profit_sma_full/paired_results.csv) · [Momentum and autocorrelation follow-up](../research/ethan2/us_stock_factors/runs/ma_context_full/paired_results.csv).

## 4. The original short book and stop tests

The original book reserved 15 slots for low earnings yield and 15 for weak gross profitability. Thirty equal slots bound an issuer's starting size at 3⅓% of sleeve equity before volatility scaling. The count was set before portfolio results, using single-name loss arithmetic and long-stock diversification research as a rough reference. [Statman, How Many Stocks Make a Diversified Portfolio?](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/how-many-stocks-make-a-diversified-portfolio/CE5CDF2C7225FC1E0EDE3E700A3C66A7).

F1's monthly formation and next-session close execution carry over. A held short can stay within the weakest 30 in its sleeve. The short book uses historical Interactive Brokers locates and modeled borrow fees, a $5 minimum price, dollar-volume liquidity screens and a 1% average daily dollar-volume order cap. The 21-session risk estimate feeds a 15% annualized target and a 10-percentage-point exposure multiplier band. The gross sizing ceiling is 100%, with portfolio weights able to drift after fills. Fees were 10 bp and slippage 5 bp per side on $1 million in starting short capital. Cash earned no interest. A missing borrow rate can be treated as zero by LEAN.

The four-month technical pilot checked fills and coverage. The corrected daily production run filled all 30 slots in 106 months, had no rejected orders and had closing trades around 13 held delisting warnings. It earned **+2.74% total** with a **45.25% drawdown**. It averaged **+3.64%** in falling-SPY months and **−1.66%** in rising-SPY months. The matched stop study used minute data for all four versions and left stopped slots idle until the next monthly rebalance.

| Short exit rule, 15% target | Total return | Max drawdown at daily marks | Stops |
|---|---:|---:|---:|
| No stop | −1.89% | 45.63% | 0 |
| 1% above entry | −16.36% | 31.11% | 2,541 |
| 2× recent daily volatility, 2% minimum | −17.50% | 44.44% | 1,119 |
| 3× recent daily volatility, 5% minimum | −14.73% | 45.15% | 800 |

The 1% stop reduced the 2020 rebound loss from 24.74% to 11.23% and also reduced the preceding crash gain from 25.12% to 5.82%. Fees rose from about $39,000 to $98,000. The wider stop triggered less often and offered little relief during the rebound. The 7% no-stop short backtest earned +5.91% total. On the saved standalone comparison's common daily marks its annualized Sharpe above BIL was −0.20. The cash benchmark matters because the lower-volatility short book earned less than Treasury bills. [Minute-data stop comparison](../research/ethan2/short_book/runs/stop_comparison.json) · [Standalone comparison](../research/ethan2/combined_book/runs/standalone_comparison.json).

## 5. Combining F1 and the short book

F1 uses 50% dollar volume, 25% gross profitability and 25% low accruals in its ranking. It also sizes the selected long stocks by dollar volume with a 20% per-name cap within the sleeve. The original short names begin at equal weights. A fixed 50/50 allocation assigns half the capital budget to each sleeve before volatility scaling. In the dynamic version a positive SPY return through the prior month-end assigns 75% of the active budget to F1, a negative reading assigns 75% to shorts, and a flat reading gives an even split. The new budget takes effect at the close of the first trading session of the month. The combined overlay can scale both budgets down together using its separate 15% target and put the remainder in BIL. The replay applies estimated sleeve-reallocation costs.

Testing the Round 6.3 7% target on the long sleeve alone lowered its drawdown from 22.59% to 9.91%. Leaving the short target at 15% made the fixed mix's drawdown rise from 10.08% to 14.70%. During the 7% / 15% mix's worst stretch, December 26, 2018 through February 10, 2021, the steadier long sleeve contributed +12.5 pp while the short sleeve contributed −27.1 pp. Over that exact stretch standard F1 contributed +26.2 pp in its own 50/50 mix, cushioning the short losses. This explains how a steadier long sleeve could deepen the combined portfolio's drawdown.

Annualized return / Sharpe above BIL / maximum drawdown for the original short selection:

| Long / short volatility targets | Fixed 50/50 | Dynamic, 12-month SPY return |
|---|---|---|
| 15% / 15% | 9.77% / 0.72 / 10.08% | 12.27% / 0.82 / 14.50% |
| 15% / 7% | 9.71% / 0.86 / 8.80% | 12.54% / 0.88 / 12.31% |
| 7% / 15% | 5.54% / 0.39 / 14.70% | 6.64% / 0.58 / 10.43% |
| 7% / 7% | 5.60% / 0.63 / 4.37% | 7.02% / 0.76 / 6.74% |

All rows use no stop. The full grid also includes the wide stop. With 7% on shorts, the wide stop lowered return and increased drawdown in all four tested mixes. Both sleeves at 7% gave the lowest fixed-split drawdown and also reduced the crash payoff. The fixed 7% / 15% mix gained 7.14% in the 2020 crash, versus 1.01% for fixed 7% / 7%. The standalone F1 7% target was the lower-drawdown variant described in [Round 6.3](22_round63_attempt.md). [Volatility-target grid](../research/ethan2/combined_book/runs/vol_target_grid.json).

## 6. Which market signal drives the split?

The time-series momentum literature motivates the trailing-return baseline. The study then compared 63-, 126- and 252-session SPY returns and price relative to its 200-day average at the same monthly decision time. [Moskowitz, Ooi and Pedersen, Time Series Momentum](https://doi.org/10.1016/j.jfineco.2011.11.003).

| Market signal | 15% / 7% annualized return | 15% / 7% Sharpe | 7% / 7% annualized return | 7% / 7% Sharpe | Switches |
|---|---:|---:|---:|---:|---:|
| 3-month return | 11.05% | 0.79 | 6.15% | 0.62 | 20 |
| 6-month return | 9.52% | 0.65 | 5.27% | 0.48 | 14 |
| 12-month return | 12.54% | 0.88 | 7.02% | 0.76 | 6 |
| 200-day moving average | 9.96% | 0.68 | 5.51% | 0.52 | 20 |
| Fixed 50/50 | 9.71% | 0.86 | 5.60% | 0.63 | 0 |

The 3-month rule shifted toward shorts one month earlier in the 2020 crash. With 15% / 7% targets it lost 3.57% during the crash versus 8.96% for the 12-month rule. It then gained 3.76% in the rebound versus 12.49% for the 12-month rule. With both targets at 7%, the respective crash results were +1.24% and −3.42%, while the rebound results were −1.63% and +4.01%. The 12-month rule had the highest dynamic Sharpe in both tested target pairs. [15% / 7% signal tests](../research/ethan2/combined_book/runs/signal_horizons.json) · [7% / 7% signal tests](../research/ethan2/combined_book/runs/signal_horizons_long7_short7.json).

## 7. Inverse-volatility shorts

The separate short-weighting study screened for weak 12–1 momentum and weak profitability, then ranked by price relative to the 200-day moving average. It tested 20, 30 and 45 equal-weight names and several weighting rules at 30 names. The inverse-volatility version weights stocks in inverse proportion to their estimated individual volatility, using the last 21 adjusted daily returns available at the signal close. The short book still has its own portfolio volatility target. The sizing ceilings are 60% gross and 3⅓% of equity per issuer. This screen and the sizing rules differ from those of the original earnings-yield and profitability shorts.

The standalone inverse-volatility run earned **+1.08% total** at a 15% target and **+2.13% total** at a 7% target. The following allocations use the inverse-volatility sleeve in place of the original short sleeve, with no stops:

| Long / short targets | Fixed 50/50 return / Sharpe / drawdown | Dynamic 12-month return / Sharpe / drawdown |
|---|---|---|
| 15% / 15% | 9.91% / 0.91 / 11.16% | 12.06% / 0.87 / 14.78% |
| 15% / 7% | 9.51% / 0.96 / 8.45% | 12.46% / 0.91 / 12.24% |
| 7% / 15% | 5.70% / 0.50 / 10.83% | 6.40% / 0.61 / 11.13% |
| 7% / 7% | 5.41% / 0.71 / 6.39% | 6.77% / 0.79 / 6.94% |

In the separate comparison holding the moving-average screen and both 15% targets fixed, inverse weights raised fixed-split Sharpe from 0.89 to 0.91 while drawdown rose from 10.50% to 11.16%. The 12-month rule had the highest dynamic Sharpe under each target pair. The original equal-weight 7% / 7% fixed mix held up best on drawdown at 4.37%. These results distinguish diversification across sleeves from improvements due to weighting individual stocks. [Short-weighting protocol](../research/ethan2/short_book/WEIGHTING.md) · [Weighting results](../research/ethan2/short_book/runs/weighting/comparison.csv) · [Inverse-volatility overlay grid](../research/ethan2/combined_book/runs/inverse_short_comparison.json).

## 8. Reproduction and limits

| Component | Code or data |
|---|---|
| Order-free stock tests and output definitions | [Stock-study workflow](../research/ethan2/us_stock_factors/README.md) |
| Short selections, execution rules and stop parameters | [Short strategy](../research/ethan2/short_book/main.py) · [Short position weights](../research/ethan2/short_book/short_weights.py) |
| Daily equity alignment and portfolio replay | [Load marks](../research/ethan2/combined_book/load_marks.py) · [Allocation engine](../research/ethan2/combined_book/compare.py) |
| Market-signal and replacement-sleeve comparisons | [Signal horizons](../research/ethan2/combined_book/signal_horizons.py) · [Inverse-short replay](../research/ethan2/combined_book/replay_inverse_short.py) |
| Cloud run names, parameters and IDs | [Backtest ledger](../results_short_overlay/backtests.md) |

Run the replays from the repository root using the saved sleeve data. The inverse-short replay accepts the installed QuantConnect research skill's scripts directory and reads the completed 7% short equity chart through its authenticated API client.

```sh
python3 research/ethan2/combined_book/compare.py
python3 research/ethan2/combined_book/signal_horizons.py --long-target 15
python3 research/ethan2/combined_book/signal_horizons.py --long-target 7
python3 research/ethan2/combined_book/replay_inverse_short.py /path/to/quantconnect-research/scripts
```

The saved output keeps failed first attempts alongside their replacements. The first full short run stopped on an incomplete fundamental record. The corrected run skips records it cannot score. The first full 1% stop run stopped when QuantConnect canceled a working order during a ticker change. The corrected run reissued canceled protection at the original stop level and passed the targeted replay. Standalone and combined Sharpe in this report use excess daily returns over BIL divided by annualized strategy volatility. QuantConnect's displayed Sharpe can differ, and the raw stop study's daily-mark drawdown can differ slightly from chart-based replay marks.

The separate backtests model borrow and fills at their own position sizes. Shared-account margin, same-issuer offsets and borrow at combined sizes require a single account simulation. Historical borrow data can omit fees or recalls. The monthly signal, stop and sizing research reused the same broad period, so differences between neighboring variants are exploratory.
