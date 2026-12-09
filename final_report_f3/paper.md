# Dollar Volume, Quality and Sector Balance

*A long-only U.S. large-cap strategy (F3)*

**Math 585 Final Project Research Report**

Team 5 · Advait Bhaskar Pandit, Ethan Cheng, Haici Song, Zhengyue Guo

Duke University · December 7, 2026

## Portfolio design and results

A stock can trade heavily because investors want to own a profitable business or because they are rushing to sell it. We use dollar volume to identify the companies attracting attention, then use profitability and cash-backed earnings to decide which ones to own. Our earlier strategy, F1, ranked all candidates together. In 2010–2019 it put over half of its stock portfolio in seven large technology-related companies and never held a utility. F3 gives five sectors a share of the portfolio before stocks compete for a place. A daily volatility cap controls how much capital the resulting 15-stock portfolio can put at risk. [Sector allocations](tables/sector_weights.md)

**Table 1. Continuous backtests against the S&P 500 ETF (SPY)**

| Period | Portfolio | Annual return | Sharpe | Max drawdown | Daily volatility | 1-day 95% VaR |
|---|---|---:|---:|---:|---:|---:|
| 2010–2019 | F3 | 14.37% | 1.07 | 17.1% | 0.81% | 1.31% |
| 2010–2019 | SPY | 13.46% | 0.90 | 19.3% | 0.93% | 1.54% |
| 2020–2026 | F3 | 20.45% | 1.07 | 20.2% | 1.01% | 1.60% |
| 2020–2026 | SPY | 14.36% | 0.63 | 33.7% | 1.27% | 1.77% |

Annual returns compound daily account values on a 252-session basis. Sharpe uses daily returns in excess of the Treasury-bill ETF BIL. Historical value at risk (VaR) is the daily loss exceeded on 5% of sessions. The reference period runs from January 2, 2020 to December 3, 2026. [Design period](tables/perf_2010_2019.md) · [Reference period](tables/perf_2020_2026.md) · [Risk measures](tables/risk_measures.md)

F3 earned 0.91 percentage points a year above SPY in the design decade and 6.08 points above it in the reference period. The later result deserves less weight in judging future returns. We had defined the candidate strategies before running them on the later years, but saw both periods when choosing F3. The 95% intervals for F3’s Sharpe advantage over SPY included zero in both periods. Our clearest finding concerns the portfolio we built. Sector allocation spread capital across more businesses, while exposure limits changed how much of a crash and its recovery reached the account. [Sharpe comparisons](tables/sharpe_differences.md)

## 1. Why we select within sectors

**Start with traded dollars.** Our universe is the S&P 500 membership at each date, with a year of daily prices and one eligible share class per company for selection. We average price times shares traded over 63 sessions. A quarter smooths a single earnings-day spike while allowing a sustained change in leadership to enter the rankings. High dollar volume also makes the selected stocks easier to trade. It can rise during selling, so it offers little guidance by itself about direction.

**Give leadership and defence room in the same portfolio.** Technology and communication services bring exposure to the businesses that led trading in our data. Healthcare, consumer defensive, and utilities bring businesses with different sources of demand, including medicines, staple goods, and electricity. We chose this five-sector set. It can miss a rally led by banks, energy, or industrials. Companies outside these five receive no allocation, however heavily they trade. The defensive sectors’ combined weight rose from 4.9% in F1 to 43.8% in F3 over 2010–2019. This was a change in the portfolio’s composition that we could measure directly. The platform applies current Morningstar sector classifications to historical constituents, which limits the precision of that historical comparison. [Sector weights](tables/sector_weights.md)

**Use quality to decide among the heavily traded stocks.** Within each sector’s candidate pool, we add three percentile ranks, with 50% dollar volume, 25% gross profit relative to total assets, and 25% low accruals. We measure accruals as net income less operating cash flow, divided by average total assets. Profitability asks how much the business earns from its assets. Low accruals favour earnings that arrive as operating cash flow. A company can look strong on the first measure while collecting little of its reported income in cash. These are complementary accounting questions (Novy-Marx, 2013 and Sloan, 1996). The split gives trading activity and the two quality measures equal collective influence. The exact weights express our design judgment. Nearby weights had similar results in F1, and the evidence for the quality signals was measured in F1’s pooled universe. [Signal evidence](tables/information_coefficients.md) · [Weight sensitivity](tables/f1_structure_neighbours.md)

**Turn sector budgets into holdings.** Each sector receives its share of the five sectors’ combined dollar volume. Multiply that share by 15 to get its quota. Assign whole slots, with at least one per eligible sector, then award remaining slots to the sectors furthest below quota. Each sector ranks its most-traded candidates, rounding up 10 candidates for every three slots. This preserves F1’s 50-candidate pool for 15 holdings at a sector scale. New positions go to the highest-ranked candidates after eligible incumbents fill their slots. Fifteen holdings balance a meaningful stake in each selection with room for several sectors. Holding 20 instead produced a similar design-period Sharpe of 1.06 versus 1.07. [Portfolio comparisons](tables/grid.md)

**December 2019 illustrates the distinction between a slot and a weight.** Technology had 39.5% of the five sectors’ dollar volume, or 5.93 of 15 slots. It received six slots drawn from its 20 most-traded names. Communication services, healthcare, consumer defensive, and utilities got three, three, two, and one. Incumbents can stay within twice the slot count, reducing turnover at the entry cutoff (Novy-Marx and Velikov, 2016). Apple ranked seventh on quality and volume combined and qualified as an incumbent. Qualcomm ranked third. Dollar volume then set their sizes. Apple received 16.8% of the stock portfolio, Qualcomm 1.8%. A 20% per-stock ceiling caps a holding at three times an equal position. [December holdings and ranks](tables/example_2019_12.md)

## 2. Returns across the course windows

We started each QuantConnect run with $10 million in cash and used the same rules throughout. SPY is the buy-and-hold alternative over the same trading days. The course evaluates the total return over each stress window, so Table 2 reports actual period returns alongside annualized returns. Annualizing a six-month result magnifies that episode and should be read with its holding period in mind.

**Table 2. Course windows, each started independently from cash**

| Window | Period return F3 / SPY | Excess (pp) | Annual return F3 / SPY | F3 Sharpe | F3 max drawdown |
|---|---:|---:|---:|---:|---:|
| Training 2015–19 | 86.1% / 72.8% | +13.2 | 13.2% / 11.6% | 0.96 | 17.1% |
| OOS A · Jan–Jul 2024 | 40.2% / 15.5% | +24.8 | 97.7% / 33.6% | 3.95 | 6.7% |
| OOS B · Apr–Sep 2022 | −14.3% / −20.2% | +6.0 | −26.5% / −36.4% | −1.99 | 14.7% |
| OOS C · May–Oct 2026 | 14.4% / 5.7% | +8.7 | 30.5% / 11.6% | 1.44 | 6.9% |
| COVID · Feb–Jul 2020 | 1.9% / 2.5% | −0.6 | 3.8% / 5.1% | 0.26 | 15.0% |
| Liberation Day · Jan–Jul 2025 | 2.7% / 6.0% | −3.4 | 5.5% / 12.7% | 0.15 | 13.0% |

OOS denotes the course’s out-of-sample windows. Excess is F3’s period return less SPY’s, in percentage points. Annualized returns compound each period return over its trading-day count. The course targets maximum drawdown below 10%, time in drawdown under four months, Sharpe of at least 0.6, and daily volatility below 1%. F3 met nine of sixteen checks and finished above the −15% return threshold in both stress windows. Drawdown depth and duration missed in training, daily volatility narrowly exceeded 1% in the two rising out-of-sample windows, and drawdown depth, duration, and Sharpe missed in the 2022 window. Starting with existing holdings changes individual returns but gives the same guideline count. [Dates, thresholds and window results](tables/course_windows.md)

![Growth of one dollar and drawdown for F3, F1, and SPY](figures/equity_drawdown.png)

**Figure 1. Growth of one dollar and drawdown in the continuous runs.** Each period starts separately. F1 gives the comparison before sector allocation. In the design decade F3’s return advantage over F1 came from 2010–2014. In 2015–2019 the earlier portfolio led, earning 16.0% annually versus 13.6% for F3 within the continuous run. [Figure data](figures/source_data/equity_drawdown.csv)

## 3. What the volatility cap can protect

We check the volatility of the selected stocks at their target weights over the last 21 daily returns, following the volatility-scaling approach of Moreira and Muir (2017). Target stock exposure is the smaller of 100% and 15% divided by that annualized volatility. At 30% volatility the target is half the account. Remaining funds go into BIL, allowing for a 1% cash reserve. We reset exposure at the monthly rebalance and between rebalances when the target changes by more than ten percentage points. This avoids trading small daily changes. Volatility tends to cluster (Engle, 1982), and a month of observations lets a run of large price moves affect the position while the sector budgets still reflect a quarter of trading. The 15% target sets our risk tolerance. A price gap can produce a loss before the next exposure adjustment. With about half the stock portfolio in five names, that remains a material risk even with a cap. [Concentration](tables/concentration.md) [Implementation and rules](../round9/f3/code/README.md)

**A sharp crash.** Between February 19 and March 23, 2020, F3 lost 14.3% against SPY’s 33.4%. F3 entered with 98.7% in stocks. As large daily moves entered the volatility calculation, exposure fell to 24.0% by March 20. Those same observations kept exposure low after the market turned. From the March 23 close through June 30, F3 recovered 8.8% while SPY gained 38.9%. Downside protection and a slow recovery were consequences of the same rule. [Crash and rebound](tables/risk_cases.md)

**A slow decline.** In calendar 2022 F3 held 48.9% in stocks on average and lost 16.9%, close to SPY’s 18.2% loss. A series of modest declines can build a large cumulative loss before volatility signals a further cut. The stocks that remained in the portfolio also fell harder than the index. Nearly identical average stock exposure during the 24-day COVID crash and the full year 2022 produced very different protection against SPY. [Episode comparison](tables/risk_cases.md)

**When market leadership helps or hurts.** Across nine rising years with SPY volatility below 15%, F3 averaged 92% stock exposure and a 28.1% yearly return versus 22.9% for SPY. These are descriptive averages. Following trading activity can also concentrate the portfolio in a bubble. Technology took 76.9% of the sector budget in 2000. From March 2000 to October 2002, F3 lost 41.4% versus SPY’s 32.9%. For that earlier decade, dated S&P 500 membership was unavailable, so we used the 500 most-traded stocks each day. The episode illustrates a plausible failure mode under a different universe. [Market regimes](tables/cap_by_market_state.md) · [Early-decade evidence](tables/early_decade.md)

## 4. Execution, costs and live paper trading

**Execution and verification.** On the first trading day of each month, we rank stocks at 10 a.m. using prices through the previous close and annual accounts available by their filing date. Orders fill at that day’s close. The delivered QuantConnect algorithm keeps parameters together, takes dates as inputs, and separates stock selection, exposure calculation, and order placement. Across two continuous runs and all six course windows, it reproduced all 8,856 research-engine orders by symbol, time, quantity, and fill price. This lets a reader inspect one implementation and trace any result to its underlying run. [Delivered code](../round9/f3/code/main.py) · [Backtest catalog](tables/backtests_used.md) · [Additional runs](tables/backtests_more.md)

**How much return survives trading costs?** F3 charges 10 basis points per side on every trade, including BIL. At that rate it earned 14.37% annualized during 2010–2019. At 30 basis points the return fell to 13.47%, against 13.46% for buy-and-hold SPY. That nearly eliminated the design-period benchmark advantage. The large-cap universe and retention rule help control turnover, but the backtest uses a flat fee and does not measure F3’s capacity or model closing-auction market impact. [Cost sensitivity](tables/costs.md)

**Why F2 used credit spreads.** When corporate borrowing becomes expensive relative to Treasuries, riskier assets can remain under pressure. F2 halved stock exposure for the next month when the Baa corporate yield less the 10-year Treasury yield exceeded its own one-year average at month end. Spreads can stay elevated into a recovery, making re-entry costly. Applied to F3 over 2010–2019, the switch reduced maximum drawdown from 17.1% to 12.1% and annual return from 14.4% to 11.6%. The team had already examined this rule on historical data when it chose F3’s simpler volatility control. [Switch results](tables/switch_on_f3.md)

**Live paper trading used F2.** The $10 million paper account launched on December 3, 2026, before F3 was selected. On December 4 all 16 closing orders filled, leaving 19.01% of the account in stocks. The paper broker used the one-minute bar ending at 15:59, and the weighted fills were 0.05% above the 16:00 bar. This is observed execution evidence for F2. The available account record covers the first trading day of a week ending December 11. A full-week return and benchmark comparison, and the blind course window, are pending in this report.

**Conclusion.** Giving each sector a budget changed which businesses we owned. Scaling the resulting portfolio by recent volatility reduced the loss in a sudden crash and gave up much of the rebound. The investment case is strongest when liquid leaders continue to rise with moderate daily swings. A prolonged reversal in the most-traded names and higher execution costs can each erode the advantage. Those are the conditions under which we would judge the strategy in future trading.

## Team roles

| Member | Main contributions |
|---|---|
| Haici Song | Strategy conception and design (dollar-volume idea, quality screen, risk-control layers); QuantConnect implementation and backtesting; robustness and overfitting research; report lead |
| Zhengyue Guo | Verification of results and data checks; report and presentation preparation |
| Ethan Cheng | Review of the risk-management design; presentation support |
| Advait Bhaskar Pandit | Literature collection and formatting support |

## Statement on the use of AI tools

We used AI assistants (large language models) in three parts of this project: to discuss ideas for the strategy design, to help write and debug the backtest code, and to assist with the final round of improvement tests and with drafting. The research direction, the key design choices and the final decisions were made by the team. Code, results and text produced with AI assistance were reviewed by team members before use.

## References

- Engle, R. F. (1982). Autoregressive conditional heteroscedasticity with estimates of the variance of United Kingdom inflation. *Econometrica*, 50(4), 987–1007. [DOI](https://doi.org/10.2307/1912773)

- Moreira, A., & Muir, T. (2017). Volatility-managed portfolios. *The Journal of Finance*, 72(4), 1611–1644. [DOI](https://doi.org/10.1111/jofi.12513)

- Novy-Marx, R. (2013). The other side of value: the gross profitability premium. *Journal of Financial Economics*, 108(1), 1–28. [DOI](https://doi.org/10.1016/j.jfineco.2013.01.003)

- Novy-Marx, R., & Velikov, M. (2016). A taxonomy of anomalies and their trading costs. *Review of Financial Studies*, 29(1), 104–147. [DOI](https://doi.org/10.1093/rfs/hhv063)

- Sloan, R. G. (1996). Do stock prices fully reflect information in accruals and cash flows about future earnings? *The Accounting Review*, 71(3), 289–315. [DOI](https://doi.org/10.2308/tar-9608042309)
