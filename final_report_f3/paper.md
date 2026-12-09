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

## 1. Strategy rules and trading decisions

### Data and timing conventions


- **Platform and data.** All backtests run on QuantConnect with its U.S. equity prices, its dated S&P 500 constituent lists, and Morningstar fundamentals and sector codes.

- **Universe.** The S&P 500 constituents of the day that have a full year of daily closes. When a company has two share classes in the index, only the more heavily traded one can be held.

- **Signal day and trade day.** Signals use data up to the close of the last trading day of the month. Orders are decided at 10:00 a.m. on the first trading day of the next month and filled at that day's close.

- **Fundamentals.** Accounting items come from the most recent annual report and are used only after its filing date.

- **Cash and costs.** Starting capital is USD 10 million. Money that is not in stocks is held in BIL, a Treasury-bill fund, with 1% kept as cash. Every trade, including trades in BIL, pays 10 basis points of traded value. There is no leverage and there are no short positions.

### Building the monthly portfolio

1. **Sector budget.** Take five Morningstar sectors: technology, communication services, healthcare, consumer defensive and utilities. Add up the 63-day average dollar volume of every eligible stock in each sector. A sector's budget is its share of the five sectors' total.

2. **Slots.** Split 15 names between the sectors in proportion to their budgets, rounding by the largest-remainder method. Every sector gets at least one name.

3. **Candidate pool.** In each sector the candidates are its most traded stocks: the number of slots × 10 ÷ 3, rounded up. This is the 50-for-15 ratio of F1.

4. **Selection.** Inside the pool, convert three variables to percentile ranks between 0 and 1: dollar volume; gross profitability (gross profit ÷ total assets); and low accruals, where accruals = (net income − operating cash flow) ÷ average total assets and a lower value ranks higher. A missing value is given 0.5. The composite score is 0.50 × dollar volume + 0.25 × gross profitability + 0.25 × low accruals. A stock held last month is kept while its score ranks within twice the sector's slots. Empty slots go to the highest-ranked stocks not yet held.

5. **Sizing.** Inside a sector the budget is split in proportion to dollar volume. No stock may exceed 20% of the stock book. The excess goes to the other holdings of the same sector, and whatever cannot be placed stays in Treasury bills.

Fifteen holdings balance a meaningful stake in each selection with room for several sectors. Holding 20 instead produced a similar design-period Sharpe of 1.06 versus 1.07. [Portfolio comparisons](tables/grid.md)

### Entry, exit and re-entry

Only the first trading day of the month can change the list of names. A holding leaves when it falls outside its retention range, its candidate pool, or the index. An exited stock competes for a new slot at the next rebalance. Micron entered at 2.3% in September 2015, left in January 2016, and qualified again at 4.4% in March 2018. Between rebalances, the volatility cap can scale all positions together. [Trade records](tables/rules_examples.md)

The list of names changes slowly. In 2010–2019 there were 68 entries and 68 exits in ten years, and in 66 of the 119 month-to-month changes no name changed at all. In 2020–2026 there were 42 entries and 42 exits, with no change in 46 of 83 months. About half of the entries, 32 and 19, were stocks that had been held before and had left. F3 changes names more often than F1 did (24 entries in 2010–2019), because a stock now competes inside its own sector's pool, which held between 4 and 37 stocks, and not inside one pool of 50.

## 2. From sector budgets to individual stocks

### The December 2019 rebalance

Table 2 shows how F3 allocated its holdings on the first trading day of December 2019, from the signals of 29 November.

**Table 2. December 2019 sector allocations**

| Sector | Share of S&P 500 dollar volume | Sector budget | 15 × budget | Slots | Candidate pool (stocks) |
|---|---|---|---|---|---|
| Technology | 21.1% | 39.5% | 5.93 | 6 | 20 |
| Communication services | 10.0% | 18.8% | 2.82 | 3 | 10 |
| Healthcare | 12.3% | 23.1% | 3.46 | 3 | 10 |
| Consumer defensive | 6.4% | 12.1% | 1.81 | 2 | 7 |
| Utilities | 3.5% | 6.6% | 0.98 | 1 | 4 |
| Five sectors together | 53.3% | 100.0% | 15.00 | 15 | 51 |
| Six other sectors | 46.7% | not held | — | — | — |

Technology traded 21.1% of all S&P 500 dollar volume. Rescaled to the five sectors, this gives a budget of 39.5% and 5.93 of the 15 names, which rounds to six. Healthcare and communication services show how the rounding works. Fifteen times the budget is 3.46 for healthcare and 2.82 for communication services; the first is rounded down and the second, which has the larger remainder, is rounded up, so each ends with three names. Utilities receives 6.6% of the money and the one name every sector is entitled to.

Inside technology the pool was the 20 most traded stocks and six were held. The composite score decides *which* stocks are held; dollar volume decides *how much* of each. Apple ranked seventh of the 20 on the composite score and first in the whole index on dollar volume, so it was held and received the largest weight, 16.8% of the stock book. Qualcomm ranked third on the composite score and 36th in the index on dollar volume, and received 1.8%. All six had been held the month before and were still inside the top twelve, so no technology stock was replaced that month.

[December 2019 holdings and sector ranks](tables/example_2019_12.md)

### How the budget moves over time

![Sector allocations. The F3 sector budget, February 2010 to December 2026.](figures/sector_budget.png)

**Figure 1. Monthly sector budgets from 2010 to December 2026.** The bold line tracks the combined share of the three defensive sectors. [Figure data](figures/source_data/sector_budget.csv)

The budget follows a long trend. Technology and communication services together traded 26.5% of all S&P 500 dollar volume in 2010 and 51.3% in 2026. Inside F3, the three defensive sectors received 41% of the money in 2010–2013, 48% in 2014–2017, 38% in 2018–2021 and 28% in 2022–2026. The strategy went where the trading went, which is what the rule is meant to do.

We also checked whether the budget moves towards the defensive sectors when the market falls. It does, slightly and late: after a 63-day SPY return below −5% the defensive share rose by 0.53 points on average over the next three months, and within the same quarter there is no relation. [Sector trading after selloffs](tables/dollar_volume_sector_shares.md)

## 3. Returns across the course windows

We started each QuantConnect run with $10 million in cash and used the same rules throughout. SPY is the buy-and-hold alternative over the same trading days. The course evaluates the total return over each stress window, so Table 3 reports actual period returns alongside annualized returns. Annualizing a six-month result magnifies that episode and should be read with its holding period in mind.

**Table 3. Course windows, each started independently from cash**

| Window | Period return F3 / SPY | Excess (pp) | Annual return F3 / SPY | F3 Sharpe | F3 max drawdown |
|---|---:|---:|---:|---:|---:|
| Training 2015–19 | 86.1% / 72.8% | +13.2 | 13.2% / 11.6% | 0.96 | 17.1% |
| OOS A · Jan–Jul 2024 | 40.2% / 15.5% | +24.8 | 97.7% / 33.6% | 3.95 | 6.7% |
| OOS B · Apr–Sep 2022 | −14.3% / −20.2% | +6.0 | −26.5% / −36.4% | −1.99 | 14.7% |
| OOS C · May–Oct 2026 | 14.4% / 5.7% | +8.7 | 30.5% / 11.6% | 1.44 | 6.9% |
| COVID · Feb–Jul 2020 | 1.9% / 2.5% | −0.6 | 3.8% / 5.1% | 0.26 | 15.0% |
| Liberation Day · Jan–Jul 2025 | 2.7% / 6.0% | −3.4 | 5.5% / 12.7% | 0.15 | 13.0% |

OOS denotes the course’s out-of-sample windows. Excess is F3’s period return less SPY’s, in percentage points. Annualized returns compound each period return over its trading-day count. The course targets maximum drawdown below 10%, time in drawdown under four months, Sharpe of at least 0.6, and daily volatility below 1%. F3 met nine of sixteen checks and finished above the −15% return threshold in both stress windows. Drawdown depth and duration missed in training, daily volatility narrowly exceeded 1% in the two rising out-of-sample windows, and drawdown depth, duration, and Sharpe missed in the 2022 window. Starting with existing holdings changes individual returns but gives the same guideline count. [Dates, thresholds and window results](tables/course_windows.md)

A window that starts from cash builds a fresh portfolio. A continuing account can retain stocks that have slipped below the entry cutoff and can enter with a different equity exposure. COVID illustrates why the starting state matters: the platform first provided constituents on February 4, one trading day after the window opened. The fresh start returned 1.9% over the stress window and the continuing account gained 5.3%. [Starting-state comparison](tables/two_ways.md)

### Design decade and subsequent reference period

**F3 is the less volatile book.** Its annualised volatility was 12.9%, against 14.4% for F1 and 14.7% for SPY, although it held more stock: the average stock exposure was 92.2% for F3 and 85.4% for F1. A book spread over five sectors moves less than a book concentrated in one, so the volatility cap had to cut it less often.

**The two halves differ.** F3 was well ahead of F1 in 2010–2014 (15.2% a year against 12.1%) and behind it in 2015–2019 (13.6% against 16.0%), the years in which a few very large technology stocks led the market and F1 held more of them.

![Figure 2. Equity and drawdown of F3, F1 and SPY.](figures/equity_drawdown.png)

**Figure 2. Growth of one dollar and drawdown in the continuous runs.** Each period starts separately. F1 gives the comparison before sector allocation. [Figure data](figures/source_data/equity_drawdown.csv)

F3 earned 20.4% a year with a Sharpe ratio of 1.07 and a maximum drawdown of 20.2%. F1 earned 17.9% with 0.91 and 22.9%, and SPY 14.4% with 0.63 and 33.7%. The volatility cap was far more active than before: the average stock exposure of F3 was 71.9%, against 92.2% in the design period, and that of F1 was 57.0%. The Sharpe differences point the same way as in the design period and are again inside the noise: +0.16 against F1 (95% interval −0.17 to +0.48) and +0.44 against SPY (−0.07 to +0.89).

[Continuous reference-period results](tables/perf_2020_2026.md)

## 4. Economic rationale and evidence

### What dollar volume measures

Dollar volume is price times shares traded, which is market value times turnover. A ranking by dollar volume is therefore a ranking by size, tilted towards the stocks and sectors whose shares are trading fastest. It is observed every day, it is never revised, and it needs no forecast.

**It defines the candidates.** In every sector the candidates are the most heavily traded stocks. They can be bought and sold at the close in size and at low cost, and they are the stocks investors are watching: individual investors are net buyers of stocks that catch their attention (Barber and Odean, 2008), and stocks with unusually high volume tend to rise over the following month (Gervais, Kaniel and Mingelgrin, 2001).

**It sizes the sectors.** A sector's budget is its share of dollar volume, so the money goes where the market is committing capital now. Turnover is higher for many months after high returns (Statman, Thorley and Vorkink, 2006; Griffin, Nardari and Stulz, 2007), so the budget leans towards the sectors that have been rising. It is a slow form of trend following that needs no prediction. Order flow between sectors also carries information that prices have not fully reflected (Beber, Brandt and Kavajecz, 2011).

**It sizes the stocks.** Inside a sector the more heavily traded of the selected stocks receives more money, up to the 20% cap. Among high-turnover stocks, last month's return tends to continue, most of all among the largest and most liquid stocks (Medhat and Schmeling, 2022).

**First limit: dollar volume does not tell a good company from a bad one.** Trading volume amplifies mispricing in both directions (Han, Huang, Huang and Zhou, 2022), and liquid, heavily traded stocks earn lower returns on average (Amihud, 2002; Brennan, Chordia and Subrahmanyam, 1998; Lee and Swaminathan, 2000). We do not claim that dollar volume earns a premium by itself. It gives the book its exposure to the current leaders, and a second signal has to say which of them are sound.

### Why quality enters the score

Novy-Marx (2013) shows that firms with high gross profit relative to assets earn higher subsequent returns, and profitability later became a factor in the five-factor model of Fama and French (2015). Sloan (1996) shows that the cash part of earnings is more persistent than the accrual part, and that firms whose earnings are mostly accruals subsequently underperform. One measure asks how much the business earns on its assets; the other asks whether those earnings arrive as cash. Asness, Frazzini and Pedersen (2019) group both under "quality".

Assigning half the weight to dollar volume keeps heavily traded firms at the centre of the portfolio. Splitting the other half between profitability and low accruals lets a better business overtake a more heavily traded peer when its earnings are backed by cash. The exact weights express our design judgment. Nearby weights had similar results in F1, and the evidence for the quality signals was measured in F1’s pooled universe. [Signal evidence](tables/information_coefficients.md) · [Weight sensitivity](tables/f1_structure_neighbours.md)

The effect to expect is small. Published anomalies lose more than half of their return after publication (McLean and Pontiff, 2016), most fail to replicate once micro-caps are removed (Hou, Xue and Zhang, 2020), and we select among the largest and most liquid stocks, where mispricing should be smallest. We use quality as a screen, not as the main source of return. We measured the monthly rank correlation between each signal and the next month’s return. [Factor-screen results](tables/information_coefficients.md)

The two quality signals have a small positive coefficient over the ten years, +0.025 and +0.035. Dollar volume has none on average (+0.005): it was negative in 2010–2014 and positive in 2015–2019. Dollar volume is an exposure whose reward depends on the period, and quality adds a small and steadier tilt. The coefficients were measured in the single pool of F1 and not again inside the sector pools of F3.

### Why these five sectors

F3 holds five of the eleven Morningstar sectors: the two where trading and market leadership have concentrated, balanced by the three that are defensive and pay dividends.

**Offence: technology and communication services.** These two sectors hold five of the seven large technology companies and a growing share of all trading.

**Defence: healthcare, consumer defensive and utilities.** These three are exactly Morningstar's Defensive super sector, which Morningstar describes as the industries with betas below 1 (Morningstar, 2019). They are also the higher-yielding part of the five. On 2 December 2026 the index dividend yields of the State Street sector funds were 2.86% for utilities, 2.42% for consumer staples and 1.45% for health care, against 1.15% for SPY and 0.63% for technology.

The defensive group is taken from a published classification. The decision to hold these five sectors and no others is ours: no published model prescribes this set, and we do not claim one does. Sector-neutral construction should not be expected to raise the Sharpe ratio of a long-only portfolio (Ehsani, Harvey and Li, 2023), and holding a few chosen industries is not a flaw in itself (Kacperczyk, Sialm and Zheng, 2005).

F1 and F3 hold almost the same amount of technology and communication services: 58.7% against 56.2% of the book in 2010–2019. The difference is in the rest. F1 put 36.4% of its book into sectors outside the five, mostly into a few very large stocks such as Amazon (9.7% on average) and Bank of America (7.6%), and held 4.9% in the three defensive sectors. F3 holds 43.8% there.

### One comparison that changes the interpretation

With 15 holdings, distributing slots across eleven sectors often left a sector represented by a single company. In the design period, 7.8 sectors on average had just one holding in that version. Our within-sector quality screen has more room to discriminate when a sector holds several companies. The five-sector choice also exposes us to leadership reversing: a rally led by financials or energy can leave F3 behind. [Sector and sizing comparisons](tables/grid.md)

The alternative of sizing the same stocks by all three indicators reduced the seven large technology names’ share by 6.8 percentage points in 2010–2019 and lowered annual return by 0.86 points. Its Sharpe difference from dollar-volume sizing was small relative to the uncertainty. We kept dollar volume for sizing because the strategy aims to participate in liquid leaders, with a separate portfolio-level rule to control exposure.

## 5. Risk management

### Sizing the equity exposure

We check the volatility of the selected stocks at their target weights over the last 21 daily returns, following the volatility-scaling approach of Moreira and Muir (2017). Target stock exposure is the smaller of 100% and 15% divided by that annualized volatility. At 30% volatility the target is half the account. Remaining funds go into BIL, allowing for a 1% cash reserve. We reset exposure at the monthly rebalance and between rebalances when the target changes by more than ten percentage points. This avoids trading small daily changes. Volatility tends to cluster (Engle, 1982), and a month of observations lets a run of large price moves affect the position while the sector budgets still reflect a quarter of trading. The 15% target sets our risk tolerance. A price gap can produce a loss before the next exposure adjustment. With about half the stock portfolio in five names, that remains a material risk even with a cap. [Concentration](tables/concentration.md) [Implementation and rules](../round9/f3/code/README.md)

**A sharp crash.** Between February 19 and March 23, 2020, F3 lost 14.3% against SPY’s 33.4%. F3 entered with 98.7% in stocks. As large daily moves entered the volatility calculation, exposure fell to 24.0% by March 20. Those same observations kept exposure low after the market turned. From the March 23 close through June 30, F3 recovered 8.8% while SPY gained 38.9%. Downside protection and a slow recovery were consequences of the same rule. [Crash and rebound](tables/risk_cases.md)

**A slow decline.** In calendar 2022 F3 held 48.9% in stocks on average and lost 16.9%, close to SPY’s 18.2% loss. A series of modest declines can build a large cumulative loss before volatility signals a further cut. The stocks that remained in the portfolio also fell harder than the index. Nearly identical average stock exposure during the 24-day COVID crash and the full year 2022 produced very different protection against SPY. [Episode comparison](tables/risk_cases.md)

**The Nvidia fall, November 2026.** Nvidia's share price fell 26.3% between the closes of 30 October and 3 December, while SPY lost 2.2%. Dollar-volume sizing raised Nvidia from 15.0% to 19.0% of the stock book, because a stock that is being sold trades heavily. The cap lowered the exposure from 43.6% to 20.9%, so Nvidia went from 6.5% of the account to 4.0%. Over the 23 trading days F3 lost 3.99% and F1 4.82%, against 2.19% for SPY: a 15-stock book feels the fall of one large holding more than the index does.

### Calm markets, volatile rallies and concentration

The cap also decides in which kind of rising market F3 does well.

**A steadily rising market is where F3 is strongest.** In the nine years in which SPY rose with volatility below 15%, the average stock exposure was 92.0%. F3 earned 28.1% a year on average against 22.9% for SPY and was ahead in six of the nine years.

**A volatile rising market is not its strength.** In the six years in which SPY rose with volatility of 15% or more, the cap held the average exposure at 78.0%. The book rose by an estimated 18.1% a year and F3 collected 12.1%, against 10.6% for SPY.

**In a falling market the cap works for F3.** In the two falling years the average exposure was 64.5%. The book lost an estimated 19.7% a year and F3 lost 11.3%, about the same as SPY (11.4%).

The fully invested comparison below estimates the daily return of the stock portfolio from the account return, the previous close’s stock exposure and the return on BIL. It holds the same stock selections at full exposure.

We regard this profile as correct. High volatility is high risk, and holding less when risk is high is what the rule is for. The price is that F3 does not collect a volatile rally in full. Over the whole design period the cap gave up about one point of return a year (14.4% against an estimated 15.5% for the book held in full) and held the maximum drawdown at 17.1% where the book alone would have lost an estimated 25.9%. Since 2020 it has given up about six points a year (20.4% against 26.4%), with a drawdown of 20.2% against an estimated 35.7%.

[Volatility cap by market regime](tables/cap_by_market_state.md) · [Estimated impact of the cap](tables/cap_effect.md)

**The seven large technology stocks.** They made up 40.3% of the F3 stock book in 2010–2019 and 52.9% in 2020–2026, against 51.7% and 75.6% for F1 and 10.3% and 27.6% for SPY. F3 cannot hold Amazon or Tesla, which Morningstar classifies as consumer cyclical. As a share of the account, after the cap, the seven stocks were 37.2% and 37.5%.

The sector step reduced the concentration it was meant to reduce: less in the seven largest stocks, and money in three defensive sectors that F1 hardly held. It did not make F3 a diversified portfolio. About half of the book is in five stocks, and since 2020 more than half has been in one sector. That concentration is the source of the return and of the risk, and it is the reason the position is sized by the volatility cap.

[Concentration and breadth](tables/concentration.md)

### A longer bear market

**When the technology bubble burst, F3 fell more than the index.** From 1 March 2000 to 31 October 2002 SPY lost 32.9% and F3 lost 41.4%, although the volatility cap held its average stock exposure at 40% in 2000 and 38% in 2001. The reason is the sector budget. Technology had 76.9% of the five sectors' dollar volume in 2000 and 70.1% in 2001, and it received 11 of the 15 names in 2000. A budget that follows the trading follows a bubble, on the way up and on the way down. F1, which has no sector step, lost 44.3%.

The 2000–2009 test uses the 500 most-traded stocks each day because dated S&P 500 membership was unavailable. Before BIL’s listing in 2007 the residual balance earned no interest. The result illustrates a vulnerability of the selection rule under a different universe. [Early-decade comparison](tables/early_decade.md)

## 6. Implementation and live trading

### Costs and capacity

**How much return survives trading costs?** F3 charges 10 basis points per side on every trade, including BIL. At that rate it earned 14.37% annualized during 2010–2019. At 30 basis points the return fell to 13.47%, against 13.46% for buy-and-hold SPY. That nearly eliminated the design-period benchmark advantage. The large-cap universe and retention rule help control turnover, but the backtest uses a flat fee and does not measure F3’s capacity or model closing-auction market impact. [Cost sensitivity](tables/costs.md)

### Data integrity and code verification

**Prices and timing.** Signals use data to the previous close. Orders are decided at 10:00 a.m. and fill at the same day's close. Nothing is traded on the bar that produced the signal.

**Fundamentals and universe.** Accounting items come from the most recent annual report and enter the score only after its filing date. S&P 500 membership is taken from the platform's dated constituent lists. If the list is not available on the first day of a backtest, the book is built on the first day it is; this affects one course window.

**Sector labels.** The Morningstar sector codes on the platform are today's classification applied to all history. A company that changed sector is placed in its present sector in every year.

The delivered QuantConnect algorithm keeps parameters together, takes dates as inputs, and separates stock selection, exposure calculation, and order placement. Across two continuous runs and all six course windows, it reproduced all 8,856 research-engine orders by symbol, time, quantity, and fill price. This lets a reader inspect one implementation and trace any result to its underlying run. [Delivered code](../round9/f3/code/main.py) · [Backtest catalog](tables/backtests_used.md) · [Additional runs](tables/backtests_more.md)

### Credit-spread rule and paper deployment

**Why F2 used credit spreads.** When corporate borrowing becomes expensive relative to Treasuries, riskier assets can remain under pressure. F2 halved stock exposure for the next month when the Baa corporate yield less the 10-year Treasury yield exceeded its own one-year average at month end. Spreads can stay elevated into a recovery, making re-entry costly. Applied to F3 over 2010–2019, the switch reduced maximum drawdown from 17.1% to 12.1% and annual return from 14.4% to 11.6%. The team had already examined this rule on historical data when it chose F3’s simpler volatility control. [Switch results](tables/switch_on_f3.md)

The course asks for at least one week of paper trading. Our account was deployed on QuantConnect paper trading on 3 December 2026, two days before F3 was chosen, so it runs the earlier version F2 (F1 with the credit-spread switch), and the team decided to leave it on F2 for the week (project `R8 F2 Paper`, 40430674; USD 10 million of virtual money). The week ends at the close of 11 December. This section records the account up to 5 December.

On 4 December at 10:00 the strategy built its book from the signals of 30 November. The switch was off, and the volatility cap set the stock exposure at 19.10%. The 15 names and their weights were the same as in a calculation we had made before the deployment. The strategy submitted 16 market-on-close orders, 15 stocks and BIL, and all 16 filled in full at the close. Fees were USD 9,894.65, which is 10 basis points of the USD 9,894,652.05 traded. At the end of the day the account held 19.01% in stocks, 80.03% in BIL and 0.96% in cash.

The first day also showed one difference from a backtest. The paper broker filled the closing orders at the price of the one-minute bar ending at 15:59, the last bar it had when the clock reached 16:00. A backtest fills at the official close. Against the bar ending at 16:00 the fills were 0.05% higher, weighted by position, so paper results and backtest results will differ by small amounts of this kind.

The full-week return and comparison with SPY remain pending in this account record. The course’s blind window also remains outstanding.

## 7. Parameter choices and limits of the evidence

### How we chose the settings

A quarter of dollar volume gives stock and sector rankings time to respond to sustained leadership. One month of portfolio volatility makes the daily exposure rule respond sooner. The 20% cap lets a liquid leader carry up to three equal-weight positions, while the two-times retention range limits turnover around a close ranking. These settings serve distinct purposes. [Trading rules](../round9/f3/code/README.md)

**Number of names.** In F1, 10 holdings had the highest observed Sharpe among the nearby values, but the confidence interval for the difference from 15 included zero. A smaller book would intensify an existing concentration risk. We kept 15. Expanding or shrinking the 50-stock candidate pool changed Sharpe little. [Neighbouring settings](tables/f1_structure_neighbours.md)

**Volatility target.** In the F1 sensitivity tests, moving from a 10% target to a 20% target kept the Sharpe ratio between 0.88 and 0.98, while the maximum drawdown goes from 13.8% to 21.9%; with no cap it is 29.6%. The target does not select a better strategy. It sets how much risk is taken, and 15% is our choice.

### Selection and statistical uncertainty

For each round we wrote a protocol listing the candidates and what would be reported, and only then submitted backtests. Changes were appended as dated amendments that state what had already been seen.

The sector step was designed on 2010–2019, the period our professor allowed for training. The eight combinations were run on 2020–2026 only after they had been defined, and nothing was changed afterwards. We chose among them with both periods on the table, which is why we call 2020–2026 a reference.

Sharpe-ratio differences carry 95% intervals from a paired circular block bootstrap of daily returns with 21-day blocks and 5,000 draws (Künsch, 1989; Politis and Romano, 1994; Ledoit and Wolf, 2008). Sharpe ratios are estimated with considerable error (Lo, 2002), and trying many versions raises the bar for any single one (White, 2000; Harvey, Liu and Zhu, 2016; Bailey, Borwein, López de Prado and Zhu, 2016).

Our choice of five sectors reflects knowledge of recent market leadership. The comparison with SPY therefore carries both sampling uncertainty and selection risk. The later years give a useful account of how this portfolio behaved, with limited evidence about the premium investors should expect in a new period. [Paired Sharpe differences](tables/sharpe_differences.md)

### Conclusion

Giving each sector a budget changed which businesses we owned. Scaling the resulting portfolio by recent volatility reduced the loss in a sudden crash and gave up much of the rebound. The investment case is strongest when liquid leaders continue to rise with moderate daily swings. A prolonged reversal in the most-traded names and higher execution costs can each erode the advantage. Those are the conditions under which we would judge the strategy in future trading.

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

- Amihud, Y. (2002). Illiquidity and stock returns: cross-section and time-series effects. *Journal of Financial Markets*, 5(1), 31–56. [DOI](https://doi.org/10.1016/S1386-4181(01)00024-6)

- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2019). Quality minus junk. *Review of Accounting Studies*, 24(1), 34–112. [DOI](https://doi.org/10.1007/s11142-018-9470-2)

- Bailey, D., Borwein, J., López de Prado, M., & Zhu, Q. J. (2016). The probability of backtest overfitting. *The Journal of Computational Finance*. [DOI](https://doi.org/10.21314/JCF.2016.322)

- Barber, B. M., & Odean, T. (2008). All that glitters: the effect of attention and news on the buying behavior of individual and institutional investors. *Review of Financial Studies*, 21(2), 785–818. [DOI](https://doi.org/10.1093/rfs/hhm079)

- Beber, A., Brandt, M. W., & Kavajecz, K. A. (2011). What does equity sector orderflow tell us about the economy? *Review of Financial Studies*, 24(11), 3688–3730. [DOI](https://doi.org/10.1093/rfs/hhr067)

- Brennan, M. J., Chordia, T., & Subrahmanyam, A. (1998). Alternative factor specifications, security characteristics, and the cross-section of expected stock returns. *Journal of Financial Economics*, 49(3), 345–373. [DOI](https://doi.org/10.1016/S0304-405X(98)00028-2)

- Ehsani, S., Harvey, C. R., & Li, F. (2023). Is sector neutrality in factor investing a mistake? *Financial Analysts Journal*, 79(3), 95–117. [DOI](https://doi.org/10.1080/0015198X.2023.2196931)

- Engle, R. F. (1982). Autoregressive conditional heteroscedasticity with estimates of the variance of United Kingdom inflation. *Econometrica*, 50(4), 987–1007. [DOI](https://doi.org/10.2307/1912773)

- Fama, E. F., & French, K. R. (2015). A five-factor asset pricing model. *Journal of Financial Economics*, 116(1), 1–22. [DOI](https://doi.org/10.1016/j.jfineco.2014.10.010)

- French, K. R., Schwert, G. W., & Stambaugh, R. F. (1987). Expected stock returns and volatility. *Journal of Financial Economics*, 19(1), 3–29. [DOI](https://doi.org/10.1016/0304-405X(87)90026-2)

- Gervais, S., Kaniel, R., & Mingelgrin, D. H. (2001). The high-volume return premium. *The Journal of Finance*, 56(3), 877–919. [DOI](https://doi.org/10.1111/0022-1082.00349)

- Griffin, J. M., Nardari, F., & Stulz, R. M. (2007). Do investors trade more when stocks have performed well? Evidence from 46 countries. *Review of Financial Studies*, 20(3), 905–951. [DOI](https://doi.org/10.1093/rfs/hhl019)

- Han, Y., Huang, D., Huang, D., & Zhou, G. (2022). Expected return, volume, and mispricing. *Journal of Financial Economics*, 143(3), 1295–1315. [DOI](https://doi.org/10.1016/j.jfineco.2021.05.014)

- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & Van Hemert, O. (2018). The impact of volatility targeting. *The Journal of Portfolio Management*, 45(1), 14–33. [DOI](https://doi.org/10.3905/jpm.2018.45.1.014)

- Harvey, C. R., Liu, Y., & Zhu, H. (2016). … and the cross-section of expected returns. *Review of Financial Studies*, 29(1), 5–68. [DOI](https://doi.org/10.1093/rfs/hhv059)

- Hou, K., Xue, C., & Zhang, L. (2020). Replicating anomalies. *The Review of Financial Studies*, 33(5), 2019–2133. [DOI](https://doi.org/10.1093/rfs/hhy131)

- Kacperczyk, M., Sialm, C., & Zheng, L. (2005). On the industry concentration of actively managed equity mutual funds. *The Journal of Finance*, 60(4), 1983–2011. [DOI](https://doi.org/10.1111/j.1540-6261.2005.00785.x)

- Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *The Annals of Statistics*, 17(3), 1217–1241. [DOI](https://doi.org/10.1214/aos/1176347265)

- Ledoit, O., & Wolf, M. (2008). Robust performance hypothesis testing with the Sharpe ratio. *Journal of Empirical Finance*, 15(5), 850–859. [DOI](https://doi.org/10.1016/j.jempfin.2008.03.002)

- Lee, C. M. C., & Swaminathan, B. (2000). Price momentum and trading volume. *The Journal of Finance*, 55(5), 2017–2069. [DOI](https://doi.org/10.1111/0022-1082.00280)

- Liu, F., Tang, X., & Zhou, G. (2019). Volatility-managed portfolio: does it really work? *The Journal of Portfolio Management*, 46(1), 38–51. [DOI](https://doi.org/10.3905/jpm.2019.1.107)

- Lo, A. W. (2002). The statistics of Sharpe ratios. *Financial Analysts Journal*, 58(4), 36–52. [DOI](https://doi.org/10.2469/faj.v58.n4.2453)

- McLean, R. D., & Pontiff, J. (2016). Does academic research destroy stock return predictability? *The Journal of Finance*, 71(1), 5–32. [DOI](https://doi.org/10.1111/jofi.12365)

- Medhat, M., & Schmeling, M. (2022). Short-term momentum. *The Review of Financial Studies*, 35(3), 1480–1526. [DOI](https://doi.org/10.1093/rfs/hhab055)

- Moreira, A., & Muir, T. (2017). Volatility-managed portfolios. *The Journal of Finance*, 72(4), 1611–1644. [DOI](https://doi.org/10.1111/jofi.12513)

- Novy-Marx, R. (2013). The other side of value: the gross profitability premium. *Journal of Financial Economics*, 108(1), 1–28. [DOI](https://doi.org/10.1016/j.jfineco.2013.01.003)

- Novy-Marx, R., & Velikov, M. (2016). A taxonomy of anomalies and their trading costs. *Review of Financial Studies*, 29(1), 104–147. [DOI](https://doi.org/10.1093/rfs/hhv063)

- Politis, D. N., & Romano, J. P. (1994). The stationary bootstrap. *Journal of the American Statistical Association*, 89(428), 1303–1313. [DOI](https://doi.org/10.1080/01621459.1994.10476870)

- Sloan, R. G. (1996). Do stock prices fully reflect information in accruals and cash flows about future earnings? *The Accounting Review*, 71(3), 289–315. [DOI](https://doi.org/10.2308/tar-9608042309)

- Statman, M., Thorley, S., & Vorkink, K. (2006). Investor overconfidence and trading volume. *Review of Financial Studies*, 19(4), 1531–1565. [DOI](https://doi.org/10.1093/rfs/hhj032)

- White, H. (2000). A reality check for data snooping. *Econometrica*, 68(5), 1097–1126. [DOI](https://doi.org/10.1111/1468-0262.00152)
