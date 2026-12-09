# Follow the Market’s Attention
## F5 stock selection and risk control in U.S. large caps

Math 585 Final Project Research Report · Duke University · December 9, 2026

Advait Bhaskar Pandit, Ethan Cheng, Haici Song and Zhengyue Guo

## Executive summary

Our portfolio holds only long positions. A stock can attract heavy trading because its business is improving or because investors are rushing to sell. F5 uses trading activity to find candidates, then ranks their profitability and the cash backing their earnings. Fifteen stocks share the portfolio across five sectors. The portfolio gives smaller weights to companies that tend to move together and moves money into Treasury bills when the stocks become volatile. Its predecessor, F3, bought the same names using dollar-volume weights and a simpler volatility rule. Comparing the two lets us ask what better sizing bought an investor.

In the 2010–2019 design period, F5 earned **13.44% a year**, close to SPY’s **13.46%**, with a **13.6%** maximum drawdown against **19.3%** for SPY and **17.1%** for F3. The benefit changed with the market. During 2020–2026, F5 earned **15.69% annually** against **14.36% for SPY**, but left nearly five percentage points a year on the table relative to F3. Owning less of the heavily traded leaders helped when they fell together and hurt when those same stocks drove the rally. The estimated Sharpe differences between F5 and F3 are too imprecise to establish an advantage.

The six course backtests show what those averages hide. F5 beat SPY in all three designated out-of-sample windows, including a **13.0% loss** in April–September 2022 against **20.2%** for SPY. It finished slightly negative in both stress windows as it missed part of the recoveries. All F5 results are backtests. The team’s paper account ran an earlier strategy, F2, and provides a separate check on execution.

## 1. How attention and business quality select the stocks

### Why start with dollar volume?

A few large companies can account for much of an index’s gains. A portfolio that gives every stock equal consideration can own little of the businesses setting the direction of the market. We start with the money actually changing hands in each company, measured as closing price times shares traded, averaged over 63 sessions. This gives stocks with different share prices a common unit and gives a busy day less influence than a full quarter of sustained interest. Research on attention and investor buying provides a reason to look among these companies (Barber and Odean, 2008). The level of dollar volume also favors large, liquid companies. The measure alone cannot distinguish informed buying, passive trading and selling during a collapse.

For that reason the team kept the stock-selection signal interpretable. In each sector’s candidate pool, half the composite score is the percentile rank of dollar volume. A quarter is gross profitability, gross profit divided by total assets. The other quarter rewards low accruals, measured by how little net income exceeds operating cash flow relative to average total assets. Profitability asks what the assets earn. Accruals ask how much of those reported earnings is backed by cash. A business can rank well on one and poorly on the other (Novy-Marx, 2013, and Sloan, 1996).

**Why 50/25/25?** The team wanted trading interest and the two accounting checks together to have equal influence. Giving both accounting measures equal votes avoids counting one view of business quality twice. The exact split is a team judgment. The empirical case is narrower. In the earlier pooled universe of 50 heavily traded names, average monthly rank correlations with the following month’s return were 0.005 for dollar volume, 0.025 for gross profitability and 0.035 for low accruals during 2010–2019. These small associations support using fundamentals to distinguish among active names. They do not identify an optimal split for F5.

### Why compete inside sectors?

In the earlier pooled strategy, F1, trading interest could fill nearly every slot with related businesses. By December 2019 it held a single healthcare stock at 3.2% of its stock book and no utility. F3 introduced a sector structure that F5 retains. Technology and communication services give market leaders room to enter. Healthcare, consumer defensive and utilities provide opportunities tied to different sources of demand. Giving each eligible sector at least one place lets a profitable healthcare company compete against its peers even in a technology boom.

The five sectors are a judgment about which businesses to compare. For example, gross profit relative to assets has a different economic meaning for a bank, where funding and lending are the business, than for a software company or a drugmaker. The exclusions also create risk. If energy or financials lead the index while the five eligible sectors decline, F5 has no direct position in those leaders. The sector set was chosen with the post-2020 comparison already visible. Performance over those years therefore describes how the choice behaved in a known market.

**From sector budgets to stocks.** At each monthly rebalance, a sector’s share of dollar volume across the five sectors sets its initial capital budget and its quota out of 15 slots. The strategy starts with whole slots, keeps at least one in each sector with candidates, and assigns remaining places to the largest shortfalls from quota. If the minimum creates too many slots, it takes one back from an overallocated sector that can still keep a name. This preserves representation without forcing equal representation. With 15 holdings each pick can affect the result. Earlier five-sector tests of 15 and 20 had similar design-period Sharpe ratios.

Within a sector, the candidate pool is its most heavily traded names, rounded up to ten candidates for every three slots. Six slots therefore produce 20 candidates, and one slot produces four. This gives the accounting measures a real choice. Each sector ranks only its own candidates. An incumbent can stay while it remains in the pool and within twice the number of slots in the ranking, subject to the sector’s available places. Outgoing stocks are replaced by the highest-ranked available candidates. A former holding can return at a later monthly rebalance under the same rules. The wider retention threshold avoids paying twice for small rank reversals near the cutoff.

### December 2019, from a sector quota to actual capital

**Table 1. The December 2 rebalance, using information through November 29**

| Sector | Share of five-sector dollar volume | Quota out of 15 | Slots | Final F5 stock weight |
|---|---:|---:|---:|---:|
| Technology | 39.5% | 5.93 | 6 | 23.7% |
| Communication services | 18.8% | 2.82 | 3 | 13.9% |
| Healthcare | 23.1% | 3.46 | 3 | 31.5% |
| Consumer defensive | 12.1% | 1.81 | 2 | 19.9% |
| Utilities | 6.6% | 0.98 | 1 | 11.1% |

The quotas use unrounded trading shares. F5’s monthly record gives stock weights before the daily volatility cap.

Technology received six slots. Apple ranked seventh in its pool, just outside the six that a fresh portfolio would have chosen. It stayed because it was an incumbent within the top twelve. The F3 attention weight would have put 16.8% of the stock book in Apple. F5 held the same company at **7.4%**. NextEra Energy also kept the one utilities slot, but its weight rose from **6.6% to 11.1%**. A slot determines which firm can enter. The risk model can move capital across the selected firms and therefore across sectors after those slots are fixed. Reading technology’s 39.5% trading share as F5’s final technology exposure would materially overstate the position.

Across the 2010–2019 design run, all five groups contributed positively to the invested stock portfolio. Technology had the largest average starting budget (39%) and contributed about 54 percentage points across the recorded monthly holding intervals. Consumer defensive and utilities together accounted for about 20% of the initial budget and contributed about 36 points. These contributions sum the opening weight times the subsequent stock return for each recorded interval. They exclude the volatility cap, fees and compounding. They show where returns came from inside the stock portfolio, while Table 3 measures what the investor earned.

## 2. How F5 sizes a position and when it re-enters

### Sizing fifteen stocks with shared risks

F3 gave each selected name its share of its sector’s dollar volume, subject to a 20% single-name cap. That can give several chipmakers large positions even when the same demand shock moves all of them. Counting the positions would suggest diversification that their returns do not deliver. F5 estimates how the 15 selected names moved together over the preceding 252 trading days. A year provides observations across several earnings cycles while allowing old relationships to roll out.

Hierarchical risk parity (HRP) groups stocks whose daily returns are closely correlated. It arranges them in a tree and repeatedly divides the ordered names into two groups, allocating less capital to the group with the higher estimated variance. This recognizes two sources of risk. A stock can be individually volatile, and a group of individually moderate positions can still move together. The method originally proposed by López de Prado (2016) provides a way to size the group with both effects in view.

**Why blend the weights?** Pure HRP can turn the portfolio into a bet on the quietest businesses. At the end of 2019, the pure-risk version had about 68% in Walmart, Procter & Gamble, Johnson & Johnson, NextEra and Merck. Its 2010–2019 Sharpe was 1.16, but in 2020–2026 it fell to 0.75 against F3’s 1.07. F5 takes the square root of each name’s attention weight multiplied by its HRP weight, normalizes across the 15 stocks and caps each at 20%. This geometric mean gives the two estimates equal weight on a proportional scale. A company needs both trading interest and a place in the risk budget to earn a large position. Apple and NextEra in Table 1 illustrate what that means for an actual trade.

### Sizing the stock portfolio as a whole

Even well-chosen stocks can fall together. Each trading day F5 calculates how the current mix of stocks would have moved over the last 21 sessions at its target weights. Measuring the stocks before including cash matters. Once the strategy sells half its stocks, the account itself looks quieter even if the remaining investments are still as risky as before. Using account volatility could prompt it to buy back simply because it had sold.

F5 supplements the last month of measured volatility with a heterogeneous autoregressive (HAR) forecast for the next 21 trading days (Corsi, 2009). Volatility often persists across days, but a single recent week can differ substantially from the quarter. The model fits a relationship between subsequent volatility and volatility over the previous 5, 21 and 63 sessions, using the current holdings’ historical returns. Each training observation ends sufficiently far in the past that its following 21 days were already known at decision time. The forecast is refitted on a rolling history. It can give more weight to the horizon that has recently best described the portfolio’s risk.

**Daily stock target = the smaller of 100% and 15% divided by the higher of measured and forecast annual volatility.** If the stocks have 30% measured volatility and the model forecasts 20%, F5 targets 50% in stocks. If both estimates later fall to 18%, the target rises to about 83%. The 15% target reflects the amount of broad-market risk the team was willing to carry. It limits intended exposure under an estimate of risk. An overnight gap can still produce a larger loss than that estimate implies.

At 10:00 New York time the strategy compares the new target with the exposure scale already in force. It submits closing orders if the difference exceeds ten percentage points, or when it forms the monthly portfolio. Smaller changes would generate fees for little change in risk. All stock weights rise or fall together at this stage. Unallocated funds go into BIL, the short-term Treasury bill ETF, subject to a cash buffer. Stock selection can change once a month, while a daily change in risk can reduce or restore exposure between rebalances. A new market high, an improving stock rank and the passage of a fixed number of days are unnecessary for that daily re-entry.

## 3. Which changes actually made a difference?

### Separating stock sizing from the volatility forecast

The component tests use the same selection rule. Changing one risk decision at a time gives a clearer interpretation than comparing only the first and final versions. Table 2 reports the team’s 2010–2019 design period. The cautious rule in its last row was introduced after observing a problem in the COVID test.

**Table 2. Same stock selection, different sizing rules, 2010–2019**

| Position sizing | Portfolio risk rule | Annual return | Sharpe | Max drawdown |
|---|---|---:|---:|---:|
| Dollar volume (F3) | Last 21 days | 14.37% | 1.07 | 17.1% |
| Blended HRP and attention | Last 21 days | 13.83% | 1.13 | 13.7% |
| Dollar volume | HAR forecast alone | 14.13% | 1.00 | 19.3% |
| Blended HRP and attention | HAR forecast alone | 14.09% | 1.10 | 16.1% |
| Blended HRP and attention (F5) | Higher of forecast and last 21 days | 13.44% | 1.12 | 13.6% |

The largest reduction in the design-period drawdown came from changing the stock weights. Blending the weights with F3’s original cap produced a 13.7% drawdown, close to F5’s 13.6%. A forecast on its own could make the problem worse. In the COVID window the blended portfolio using only forecast volatility suffered a **26.8%** drawdown. The model anticipated a return toward calmer conditions while actual daily moves were still extreme. Taking the higher of the two estimates reduced the drawdown to **14.4%** on the same dates. Seeing the first result motivated the change. COVID illustrates the failure and its repair, so it cannot independently validate the repaired rule.

The alternatives also helped decide where to use statistical learning. Replacing business sectors with groups found from historical correlations produced design-period Sharpe ratios of 0.76–0.84. A model that learned to rank next month’s returns from eight stock characteristics reached 0.92. The latter waited for 24 monthly cross-sections of training data before taking over. A six-month backtest started from cash could therefore finish without ever exercising the model. This is a reason to keep the economic selection rule and use correlations for sizing, where the estimate can act as soon as the stock return history is available.

### How much diversification did the blend deliver?

Once a month the final program recorded two counterfactual portfolios for the same 15 names, one with F3 weights and one with F5 weights. Across 204 rebalances from 2010 through December 2026, the average largest stock position fell from **18.1% to 13.6%**. A correlation-based measure of independent bets rose from **2.47 to 2.96**. It divides the weighted average of individual stock volatilities by portfolio volatility and squares that ratio. Fifteen equally weighted, equally volatile, uncorrelated stocks would score 15. Both observed values are much lower because many of the stocks share risks.

The team also measured how much of the variation across the 100 most-traded stocks was explained by their largest common return pattern, the first principal component of their 63-day correlation matrix. Its average share rose from **32% in calm months to 48% in panic months**. Panic was defined at the monthly observation as SPY below its 200-day average with 21-day annualized volatility above 15%. There were 24 such observations in 204 months. This is a portfolio diagnostic. F5’s trading rule does not use that panic flag. It explains why choosing among long stocks can improve diversification in ordinary months yet offer limited protection when many companies fall together.


## 4. Returns against SPY

### What the three long backtests measure

Each continuous run starts with $10 million. Orders pay ten basis points per side, including trades in BIL. SPY is buy-and-hold on the same trading dates. Annualized returns compound at 252 sessions per year. Sharpe uses daily returns in excess of BIL, annualized by the square root of 252. Returns for F5 and the alternatives in this section come from the recorded daily QuantConnect series.

**Table 3. Annual returns and maximum drawdowns across three market periods**

| Period | F5 annual | F3 annual | SPY annual | F5 excess vs. SPY | Max drawdown, F5 / F3 / SPY |
|---|---:|---:|---:|---:|---:|
| 2000–2009, historical comparison | 1.06% | 0.85% | −1.01% | +2.06 pp | 39.9% / 48.5% / 55.2% |
| 2010–2019, design period | 13.44% | 14.37% | 13.46% | −0.02 pp | 13.6% / 17.1% / 19.3% |
| 2020–Dec. 3, 2026, reference | 15.69% | 20.45% | 14.36% | +1.33 pp | 19.5% / 20.2% / 33.7% |

Differences in percentage points use unrounded returns. From 2010 the universe uses the S&P 500 constituents available at each date. Before 2010 the platform lacked that membership history, so the test used the 500 most heavily traded qualifying U.S. stocks with fundamentals and prices above $5. That change limits comparisons across decades. The later years and bear-market results were available during the research. They are useful regime comparisons and do not provide a blind test.

![Figure 1. Growth of $10 million and drawdowns from each portfolio’s own high, 2010–2019. The three portfolios are F5, its F3 predecessor and SPY.](../final_f5/figures/equity_is.png)

In the design decade $10 million grew to about $35.2 million in F5 and $35.3 million in SPY. Figure 1 shows why two investors with nearly the same terminal wealth could have had different experiences. In the 2018 selloff, F5 fell 13.6% from its own peak and SPY fell 19.3% from its peak. F5’s deepest decline ran from August 30 to December 24 and recovered on April 26, 2019. Its longest recovery came in a different episode, from July 2015 to March 2016. A shallower loss and a shorter wait to recover are distinct benefits, and one need not imply the other.

The post-2020 comparison shows the opportunity cost most clearly. F3’s dollar-volume weights directed more money to the stocks attracting the most activity. When leadership persisted, those weights amplified the return. F5’s change in maximum drawdown was just 0.7 percentage points in that period, while the change in annual return was 4.76 points in F3’s favor. F5 still earned 1.33 points a year over SPY. For an investor willing to carry concentrated positions, these are three quite different comparisons.

### One scorecard for the six course windows

Each course run began independently from cash with the same F5 code and rules for stock selection and exposure. The course’s 2015–2019 training window sits inside the 2010–2019 design period granted to the team. For the short windows, period return answers what the investor actually gained or lost. The annual columns translate the same episode to a common horizon. For example, the 70.7% annualized result in OOS A corresponds to a 30.4% gain over that test.

**Table 4. Course windows started from cash. Returns are after simulated trading costs**

| Window | Period return F5 / SPY | Annual return F5 / SPY | Annual excess vs. SPY | F5 Sharpe | F5 max drawdown |
|---|---:|---:|---:|---:|---:|
| Course training, 2015–2019 | 75.3% / 72.8% | 11.9% / 11.6% | +0.3 pp | 0.97 | 13.6% |
| OOS A, Jan 2–Jul 1, 2024 | 30.4% / 15.5% | 70.7% / 33.6% | +37.1 pp | 3.73 | 4.5% |
| OOS B, Apr–Sep 2022 | −13.0% / −20.2% | −24.2% / −36.4% | +12.2 pp | −2.15 | 13.3% |
| OOS C, May–Oct 2026 | 13.6% / 5.7% | 28.9% / 11.6% | +17.3 pp | 1.75 | 7.2% |
| COVID, Feb–Jul 2020 | −1.9% / 2.5% | −3.7% / 5.1% | −8.8 pp | −0.14 | 14.4% |
| Liberation Day, Jan 2–Jul 1, 2025 | −1.5% / 6.0% | −3.1% / 12.7% | −15.8 pp | −0.38 | 14.6% |

The course checks maximum drawdown below 10%, duration below four months, Sharpe at least 0.6 and daily volatility below 1% in each training and out-of-sample window. F5 met both Sharpe and volatility in training, all four in A and C, and only volatility in B, for **11 of 16 checks**. Both stress periods cleared their separate −15% total-return floor. F5 still trailed SPY across each stress window. Reducing the worst loss during an episode and outperforming by the end of it are different objectives.

### Why the second out-of-sample period lost money

On April 1, 2022, heavy trading still directed eight of the 15 slots to technology. Risk weighting reduced technology from a 52.3% attention budget to about 38.7% of the stock book. That was still a large long position as prices declined. In the April-to-May rebalance interval, technology took **5.5 percentage points** off the stock book’s return and communication services took another **2.8 points**. All five sectors detracted over that interval. These figures apply to the stocks before the volatility cap, Treasury bills and costs. They explain the source of losses without treating a sector contribution as the return on the whole account.

F5 held **46.6%** of the account in stocks on average across the six months. That reduced the exposure to falling prices, but the target responds to the size of recent moves. A long sequence of moderately bad days can accumulate a substantial loss without producing the volatility spike that would drive the stock allocation close to zero. The lower exposure also affected the recovery. In July, F5 gained **3.0%** while SPY gained **9.2%**. Stocks then fell again in August and September. Unlike a stop-loss or a short position, the cap continued to participate on both sides of each move.

Over the full window F5 lost 13.0%, compared with 14.3% for F3 and 20.2% for SPY. F5’s daily volatility was just 0.82%, inside the course target, yet it remained below its peak for about 5.9 months and its Sharpe was negative. Measured volatility can be low while a patient investor is still losing money. This distinction matters more here than the number of thresholds passed.

![Figure 2. Cumulative return and stock exposure in OOS B, April through September 2022. Lower exposure softened the falls and limited the gain in July.](../final_f5/figures/oos_b_exposure.png)

## 5. When the risk controls helped and what they cost

### Downside risk in the design period

**Table 5. Daily risk and recovery in the continuous 2010–2019 run**

| Measure | F5 | F3 | SPY |
|---|---:|---:|---:|
| Sharpe over Treasury bills | 1.12 | 1.07 | 0.90 |
| Maximum drawdown | 13.6% | 17.1% | 19.3% |
| Longest drawdown, months | 8.3 | 13.6 | 9.2 |
| Daily volatility | 0.72% | 0.81% | 0.93% |
| Historical one-day 95% value-at-risk | 1.16% | 1.31% | 1.54% |
| Average loss on days beyond that threshold | 1.70% | 1.90% | 2.31% |

Daily volatility is the standard deviation of account returns. Historical 95% value-at-risk is the loss at the fifth percentile of observed daily returns. The next row averages the losses in that tail. Drawdown is measured from a prior high in daily closing account values. Duration is elapsed calendar time from peak to recovery, or to the end if unrecovered, in months of 30.44 days. A volatility target constrains intended day-to-day exposure. It places no ceiling on any single realized loss or on the time spent below a peak.

This distribution matters for an investor who cannot wait indefinitely for recovery. The F5 account experienced both a smaller typical bad day and a shallower worst drawdown in the design period, while carrying **93%** stock exposure on average. Some improvement came from changing what the invested dollars owned. F3’s average exposure in the same period was **92%**. Crediting the entire risk reduction to holding more bills would miss the contribution of stock sizing.

The worst year of the design period was 2018, when F5 lost 4.1%. Its trailing 12-month Sharpe met the course threshold of 0.6 in roughly 80% of the available design-period windows, versus 71% for F3 and 68% for SPY. These rolling windows overlap and often contain almost identical observations. They describe the consistency of the path without supplying thousands of independent tests.

The design-period Sharpe difference between F5 and F3 was **+0.049**, with a paired 95% bootstrap interval of **−0.120 to +0.217**. For 2020–2026 it was **−0.135**, with an interval of **−0.385 to +0.132**. The estimates resample the two portfolios’ daily excess returns together in circular blocks of 21 sessions, using 2,000 draws. This preserves some clustering of good and bad days. All three long-period intervals include zero. Against SPY, the design-period Sharpe difference was +0.22 (95% interval −0.09 to +0.48), and the difference in the post-2020 reference run was +0.30 (−0.16 to +0.72). The case for F5 rests on the risk the team wanted to hold and the drawdowns observed on these paths. A higher population Sharpe remains unproven.

### The COVID crash and the cost of re-entry

A sharp break can make the previous month’s volatility a more informative warning than a model fitted during a quiet year. On February 28, 2020, the selected stocks’ 21-day volatility was about 23%, while HAR forecast about 14%. F5 ended the day roughly 65% invested. On March 20 those estimates were about **83% and 9%**. Had the forecast alone controlled the position, it would have called for full exposure. The higher-of-two rule kept stock exposure near **20%**.

By March 23, F5 was down 11.5% from its starting capital and SPY was down 30.3%. The lowest observed F5 exposure came later, around 16% on April 1, because the worst March moves were still inside the trailing window. By June 3 the portfolio was back to about 95% in stocks. From the March 23 close to the end of July, F5 gained **10.9%** and SPY **47.1%**. Recent volatility triggers a sale quickly in a crash and delays the repurchase when the rebound begins before the volatility has subsided.

![Figure 3. COVID from February through July 2020. Account returns, measured and forecast volatility, and stock exposure show the timing of the first sale and the slower re-entry.](../final_f5/figures/covid_reentry.png)

The second stress test showed the same cost with less protection. In the first half of 2025, F5’s drawdown was 14.6% versus SPY’s 18.8%. F5 nevertheless finished down 1.5% and SPY up 6.0%. A stock portfolio can fall before a closing order reduces exposure and the position can still be small when prices recover. The blend of weights and daily cap therefore offers conditional protection, and the recovery path helps decide whether that protection was worth its price.

## 6. Bear markets and three ways to hedge them

### When trading activity follows a bubble

The pre-2010 universe lets us study an extended loss of confidence in the very stocks attracting heavy trading. Technology accounted for roughly three quarters of the five sectors’ dollar volume in 2000. The sector rule kept allocating places there as the bubble unwound. From March 2000 through October 2002, F3 lost **41.4%** against **32.9%** for SPY. F5’s risk weighting and revised cap reduced the loss to **31.8%**. Even the better long-only design lost nearly a third. Trading intensity can persist as investors exit a sector, and an accounting-quality screen cannot protect a sound business against a sufficiently large fall in its valuation.

October 2007 through March 2009 provides a different comparison. SPY lost **46.0%**, F3 lost **19.1%** and F5 lost **20.1%**. The restricted sector universe had no direct financials allocation during a banking crisis, and the risk controls left part of the portfolio in bills. The episode therefore cannot identify what fraction of protection came from stock selection, sizing or market exposure. Lower decade-wide maximum drawdown for F5 also did not translate into a smaller loss than F3 during every selloff. Both historical episodes here use full calendar-month returns.

### Can weak fundamentals distinguish a panic from a bust?

The team tested a short portfolio built from ten heavily traded companies with weak profitability and accruals ranks. If the stock market recognizes that a business cannot support investors’ expectations, a short can gain at the same time the long holdings lose. The short also has to be timed well. A weak business can rally sharply as investors reverse a rush to sell. The tests below used a 0.5% annual borrow-cost assumption, and a simple panic signal required SPY to be below its 200-day average with 21-day volatility above 15%.

**Table 6. Calendar-year returns distinguish three ways to use the short basket**

| Portfolio | When short exposure is allowed | 2002 return | 2008 return | 2010–2019 Sharpe |
|---|---|---:|---:|---:|
| F5 | Long only | −14.8% | −19.5% | 1.12 |
| F3 | Long only | −15.8% | −22.8% | 1.07 |
| B3 | Always, at 30% of the long book | −14.2% | −23.2% | 1.06 |
| B4 | During price panics, sized to offset market exposure | −1.9% | +4.5% | 0.87 |
| G2 | During price panics with broadly falling reported earnings | +3.2% | −22.8% | 1.08 |

**Always hedged.** B3 paid for protection throughout bull markets. It earned 11.7% annually in the design period against 14.4% for F3. It also lost slightly more than F3 in 2008. Being short a weak company says little about when the market will mark it down. A permanent short can incur borrowing costs and offset gains even when the original stock-selection rule is working.

**Hedged in a panic.** B4 gained 4.5% in 2008 while F3 lost 22.8%. Across the bear decade its maximum drawdown was 32.2%, compared with 48.5% for F3. The price signal could react to a breakdown before quarterly reports confirmed it. The same speed became costly in the shorter corrections of 2010–2019. Weak stocks rebounded while the hedge was still on, and B4’s design-period Sharpe fell to 0.87. Delaying a price signal cannot by itself determine whether the underlying businesses are deteriorating.

**Hedged when earnings confirm a panic.** G2 waited until a majority of the 100 most-traded companies reported lower trailing twelve-month net income than a year earlier. It also varied stock sizing with earnings support and used F3’s trailing-volatility cap. Its return is for that entire rule. Earnings breadth first crossed the threshold in November 2001, and G2 gained 3.2% in 2002. In 2008 its filings-based measure stayed below half and did not trigger the hedge. It crossed in May 2009, after the market low. Requiring evidence from filed accounts reduced some false alarms but allowed a fast deterioration in prices to outrun the accounting signal.

![Figure 4. The long-only portfolios and two conditional hedges during 2000–2009. B4 responds to a price panic. G2 also requires evidence that earnings are deteriorating.](../final_f5/figures/equity_bear.png)

The pre-specified screening rule favored G2, whose 2015–2019 Sharpe was 0.976 against 0.971 for F5. Yet the daily positions show just **one day with a short position in 2,516 design-period sessions**, June 28, 2016. It took no short position in any of the five separate out-of-sample and stress windows. Those runs barely exercised the feature the team wanted to validate. One bear episode caught and one missed provide little basis for making it part of the main strategy. The team retained F5. A future test could register a faster measure of earnings deterioration and count how often it acts before a decline and how often it stays short into a recovery.

F2 tested a different warning signal. Corporate borrowing costs can rise as business conditions deteriorate, so F2 cut its equity exposure when the Baa spread over Treasuries rose above its own one-year average. Applied to F3 in a retrospective comparison, that switch reduced the late-2018 drawdown from 17.1% to 12.1%. It remained on for eight months of 2019, when the switched version earned 27.0% against 33.7% for F3. Credit spreads can remain elevated after equity prices turn. Like the hedge experiments, this comparison shows why an economically sensible reason to cut risk also needs a timely way to restore it.

## 7. Trading costs, verification and the live account

### What the execution model charges

F5 forms the equity portfolio on the first trading session of each month using information available at the previous close. Between rebalances it reads existing holdings to compute the risk target. Orders are submitted at 10:00 for the closing auction, with sales before purchases. The program reserves cash for fees and rounds positions to whole shares. Each stock and Treasury-bill trade pays 10 basis points on traded value. The fee convention makes versions comparable, while the eventual closing price, auction liquidity and market impact remain sources of execution uncertainty.

In the 2010–2019 F5 run, cumulative simulated fees were **$832,001** against about **$787,510** for F3 on the same initial $10 million. Correlations can change the size of an F5 position even when its name and sector slot stay the same. As a separate cost sensitivity, raising the fee from 10 to 30 basis points per side in F3 took its annual return from **14.37% to 13.47%**, almost exactly SPY’s 13.46%. F5 already trailed SPY by 0.02 percentage points annually at the base cost. We have no 30-basis-point F5 run from which to quote an exact return. Its case in the design period is lower realized risk at roughly the benchmark return.

### Independent implementation check

The final QuantConnect project, **Math585 F5 Final (Attention DV, HRP, HAR)**, project 40728674, implements monthly selection, HRP weighting, the HAR forecast, the exposure band and closing orders in one algorithm. Point-in-time constituents and filing dates guard against selecting companies on information from a later index or report. The price-history check rejects an execution-day bar in a signal. Missing accounting inputs get a neutral within-sector rank. F5 can use measured volatility when a valid forecast is unavailable. These details matter because a strategy can appear to trade sensibly while accidentally using information from after the order decision.

We compared the final program’s exported dates, daily account returns and daily stock exposure with the research engine for the two continuous S&P 500 runs, the three course out-of-sample runs and the two stress runs. All three series matched at the precision of the exports in **seven runs covering 4,883 run-days**. Some dates occur in both a continuous run and a shorter one. The historical 2000–2009 and separate 2015–2019 results come from the F5 research engine. This comparison checks implementation fidelity and leaves questions about future investment performance to independent data.

### F2 paper trading and the limits of the live evidence

The paper account was deployed on December 3, 2026, before the team selected F5, and ran F2, the earlier pooled strategy with a credit-spread switch. It shared F5’s use of prior-close signals, closing orders, a Treasury-bill holding and a fee on each fill. It used different holdings and risk rules. The distinction matters when interpreting its first session.

On December 4 the model targeted 19.10% in stocks. All 16 closing orders filled, spanning 15 stocks and BIL. On $9,894,652.05 traded, the broker charged $9,894.65, consistent with ten basis points. The account ended 19.01% in stocks. The paper broker used its last available one-minute bar, and the fills were about 0.05% higher on a position-weighted basis than the bar ending at 16:00. This is direct evidence about order timing and fees for the shared execution procedure. The available record covers F2’s first trading day. A full-week benchmarked paper return and a live track record for F5 are still outstanding.

## 8. Conclusion

F5 changes how much the team owns of a promising stock and how much equity risk it takes on a given day. The most persuasive evidence for that design is the December portfolio. The same six technology slots that would have claimed 39.5% under F3 received 23.7% under F5. During the design decade the resulting strategy kept roughly the market’s return with a smaller worst loss. In the later rally it still beat SPY while giving up substantial upside relative to F3. Whether that exchange is attractive depends on how costly concentration and drawdowns are to the investor.

The difficult periods set useful limits on the claim. Volatility control left capital out of a rapid COVID recovery, and it could only reduce the losses in a persistent 2022 decline. A short hedge addressed a different risk and needed reliable timing that the historical tests seldom exercised. The final strategy therefore rests on two decisions an investor can inspect in any market. How much common risk do the selected names carry? How much of that risk does the portfolio retain? Its next independent test is how those decisions behave after the research period.

## Team roles and use of AI tools

| Team member | Contribution |
|---|---|
| Zhengyue Guo | HRP and HAR models, risk controls, re-entry rules, risk measurement and final-code verification |
| Haici Song | Long-only selection, sector construction and long-strategy backtests |
| Ethan Cheng | Short and hedge designs, panic and earnings-regime tests, and their backtests |
| Advait Bhaskar Pandit | Research on the indicators, parameter reasoning and test support |

We used AI assistants to discuss design ideas, write and debug code, summarize the backtests and draft the report. The team made the research and portfolio decisions and reviewed the code, results and text.

## References

Barber, B. M., and T. Odean (2008). All that glitters: the effect of attention and news on the buying behavior of individual and institutional investors. *Review of Financial Studies*, 21, 785–818.

Corsi, F. (2009). A simple approximate long-memory model of realized volatility. *Journal of Financial Econometrics*, 7, 174–196.

López de Prado, M. (2016). Building diversified portfolios that outperform out of sample. *Journal of Portfolio Management*, 42, 59–69.

Novy-Marx, R. (2013). The other side of value: the gross profitability premium. *Journal of Financial Economics*, 108, 1–28.

Sloan, R. G. (1996). Do stock prices fully reflect information in accruals and cash flows about future earnings? *The Accounting Review*, 71, 289–315.
