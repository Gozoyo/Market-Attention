# Dollar Volume, Quality and Sector Balance

## A long-only U.S. large-cap strategy with risk-based sizing (F5)

**Math 585 Final Project Research Report**

Team 5: Advait Bhaskar Pandit, Ethan Cheng, Haici Song, Zhengyue Guo

Duke University

December 9, 2026

## Executive summary

F5 gives a place in the portfolio to businesses that would rarely win a competition for the 15 most heavily traded stocks across the whole S&P 500. We reserve slots within five sectors, then use trading activity and two measures of business quality to select companies within each. F3 introduced those sector slots. F5 buys the same names and asks how much risk each brings. In December 2019 both versions held six technology firms. F3 put 39.5% of its stock portfolio there. F5 put 23.7% there because several of the firms tended to move together.

**Returns against SPY.** F5 earned 13.44% a year in the 2010–2019 design period against 13.46% for SPY, with a maximum drawdown of 13.6% versus 19.3%. From January 2020 through December 3, 2026 it earned 15.69% a year against 14.36% for SPY. F3 earned 20.45% in that later period. Diversifying away from the largest positions cost return when those stocks led the rally. The Sharpe-difference intervals against SPY include zero in both periods. We had already seen post-2020 results when choosing the sector structure.

**What the risk control bought.** In the COVID course backtest, the model relying on forecast volatility alone drew down 26.8%. The team revised the rule after seeing that result. Keeping the warning from measured volatility as well reduced the drawdown to 14.4%, but the smaller position missed much of the rebound. In the second out-of-sample window F5 lost 13.0% against 20.2% for SPY. Section 3.1 traces the loss to the exposures the strategy actually carried. The live trading record in Section 7.4 belongs to F2.

**Which portfolios the report evaluates**

| Portfolio | Construction and role in the evidence |
|---|---|
| F5 · final strategy | F3 selection with correlation-aware stock weights and a daily cap using measured and forecast volatility. F5 results are backtests. |
| F3 · sector baseline | The same selected names, weighted by dollar volume, with a cap based on the previous 21 trading days. |
| F1 · research comparison | One pooled list with the same quality measures and volatility rule. Comparing its holdings with F3 shows what changed when we reserved sector slots. |
| F2 · live paper account | F1 with a credit-spread switch. Its first session produced 16 closing fills. Section 7.4 compares the paper broker’s fills with the backtest convention. |
| SPY · benchmark | Buy and hold the S&P 500 ETF over the same trading days. Its return measures what the investor could earn by holding the index. |

## 1. Why apply the selection rule within sectors?

Our first observation was simple. In the U.S. large-cap market a small group of very heavily traded companies accounts for a large share of index performance and of investor attention. Bessembinder (2018) documents the long-run version of this fact: most of the net wealth created by U.S. stocks since 1926 comes from a small fraction of listed companies. If leadership is this concentrated, a portfolio that holds the current leaders should take part in most of the market's gains.

Dollar volume says that a stock is in play. It does not say why. A stock can attract buyers as its business improves, or draw just as much trading as investors rush to sell it. The dollar-volume figure is positive in both cases. We therefore looked for signals that describe the business itself, and screened 18 factors from the literature with rules written before the test. Two passed: gross profitability (gross profit over total assets; Novy-Marx, 2013) and low accruals (the share of earnings backed by cash; Sloan, 1996). A composite score puts half of its weight on dollar volume and one quarter on each of the two. The version built on it is **F1**: the 50 most traded stocks are the candidates, 15 are held, and the money is split by dollar volume.

F1 chooses from one list of 50 stocks, so nothing stops it from filling the book from one corner of the market. That is what happened. The seven large technology stocks made up 51.7% of the F1 stock book on average in 2010–2019 and 75.6% in 2020–2026. Healthcare received 2.8% and consumer defensive 2.0% in the first period, and F1 never held a utility. Our professor's comment on 3 December was to spread the holdings across sectors and to apply the same strategy inside each sector.

**F3** does this. It holds five sectors: two that have led the market (technology and communication services) and three defensive, dividend-paying ones (healthcare, consumer defensive and utilities). Each sector receives money in proportion to its dollar volume, and the F1 selection runs inside each sector. Dollar volume therefore does three jobs in F3: it defines the candidates, it sizes the sectors and it sizes the stocks (Section 4.1). A sector slot changes which companies we own. A market-wide shock can still move all five sectors together, so we kept the separate rule that scales the whole stock position. That distinction matters when we compare F3 with F1. Broader sector representation can change how often the same volatility rule cuts the position.

F5 keeps that choice of sectors and stocks. It changes two sizing decisions. At the monthly rebalance it reduces weights on stocks whose returns move closely together. Each day it can also reduce total stock exposure when forecast risk exceeds recently measured risk. Comparisons with F1 isolate what sector selection changed in F3. Comparisons with F3 then show what the two sizing changes contributed to F5.

## 2. Strategy rules

*F5 selects names monthly and sets the overall stock exposure daily. The December 2019 portfolio shows how the sector slots, accounting ranks and risk weights fit together.*

### 2.1 Data and timing conventions

- **Platform and data.** All backtests run on QuantConnect with its U.S. equity prices, its dated S&P 500 constituent lists, and Morningstar fundamentals and sector codes.
- **Universe.** The S&P 500 constituents of the day that have a full year of daily closes. When a company has two share classes in the index, only the more heavily traded one can be held.
- **Signal day and trade day.** Monthly selection signals use data up to the close of the last trading day of the month. Orders are decided at 10:00 a.m. on the first trading day of the next month and filled at that day's close.
- **Fundamentals.** Income and cash-flow measures use filed annual statements. Assets use the latest available quarterly balance sheet, with an annual fallback. Only data available at the signal date can enter the ranks.
- **Cash and costs.** Starting capital is USD 10 million. Money that is not in stocks is held in BIL, a Treasury-bill fund, with 1% kept as cash. Every trade, including trades in BIL, pays 10 basis points of traded value. There is no leverage and there are no short positions.

### 2.2 The monthly book in five steps

1. **Sector budget.** Take five Morningstar sectors: technology, communication services, healthcare, consumer defensive and utilities. Add up the 63-day average dollar volume of every eligible stock in each sector. A sector's budget is its share of the five sectors' total.
2. **Slots.** Split 15 names between the sectors in proportion to their budgets, rounding by the largest-remainder method. Every sector gets at least one name.
3. **Candidate pool.** In each sector the candidates are its most traded stocks: the number of slots × 10 ÷ 3, rounded up. This is the 50-for-15 ratio of F1.
4. **Selection.** Inside the pool, convert three variables to percentile ranks between 0 and 1: dollar volume; gross profitability (gross profit ÷ total assets); and low accruals, where accruals = (net income − operating cash flow) ÷ average total assets and a lower value ranks higher. A missing value is given 0.5. The composite score is 0.50 × dollar volume + 0.25 × gross profitability + 0.25 × low accruals. A stock held last month is kept while its score ranks within twice the sector's slots. Empty slots go to the highest-ranked stocks not yet held.
5. **Sizing.** Start with F3’s attention weights, which split each sector’s budget among its selected names by dollar volume with a 20% single-stock limit. Use the previous 252 daily returns to group the 15 names by correlation. Hierarchical risk parity (HRP) recursively divides those groups, assigning less to the side with greater variance (López de Prado, 2016). For each name take the square root of its attention weight times its HRP weight, normalize across the portfolio and reapply the 20% limit. The final sector weights can differ from the budgets that determined the slots.

### 2.3 A real month: December 2019

Table 1 shows how the trading signals of 29 November determined the sector budgets and slots for December 2019.

**Table 1. From sector dollar volume to slots, December 2019**

| Sector | Share of S&P 500 dollar volume | Sector budget | 15 × budget | Slots | Candidate pool (stocks) |
|---|---|---|---|---|---|
| Technology | 21.1% | 39.5% | 5.93 | 6 | 20 |
| Communication services | 10.0% | 18.8% | 2.82 | 3 | 10 |
| Healthcare | 12.3% | 23.1% | 3.46 | 3 | 10 |
| Consumer defensive | 6.4% | 12.1% | 1.81 | 2 | 7 |
| Utilities | 3.5% | 6.6% | 0.98 | 1 | 4 |
| Five sectors together | 53.3% | 100.0% | 15.00 | 15 | 51 |
| Six other sectors | 46.7% | not held | — | — | — |

*Source: month record of the F3 backtest on QuantConnect (project 40439778, run 5 December 2026).*

**From a share of trading to a number of names.** Technology accounted for 21.1% of trading in the S&P 500. Dividing by the 53.3% traded in the five eligible sectors gave it a 39.5% budget. That budget bought 5.93 of the 15 slots before rounding. First take the whole-number quotas and give each represented sector at least one name. In the order shown in Table 1, that gives 5, 2, 3, 1 and 1, leaving three slots. The largest remaining fractions belong to technology, communication services and consumer defensive. Each gets one additional name. Healthcare keeps its three, while utilities keeps its minimum of one. If the minimum ever puts the total above 15, the rule takes a slot back from the sector furthest above quota that can give one up and still keep a name.

The slots divide research opportunities and the budgets set the initial division of money. Communication services and healthcare each held three companies, although healthcare received more capital. The same distinction matters for a small sector. One utilities slot kept NextEra in the portfolio, while the sector’s 6.6% budget determined its F3 weight. The other companies in the index still mattered to the calculation of market trading shares, even though only the five eligible sectors could receive capital.

**From a candidate to a position.** Six technology slots gave the quality screen 20 candidates. Applying the pool-to-holdings ratio separately left a one-slot sector with four candidates. Choosing only as many candidates as slots would give the quality score no influence. Opening every slot to the whole sector would weaken the original focus on the stocks investors trade most heavily. We carried over the roughly three-to-one ratio from the F1 pool of 50 for 15 holdings. The composite score decides *which* stocks are held; dollar volume determines the starting weight before F5 blends in the estimate of risk. Apple ranked seventh of the 20 on the composite score and first in the whole index on dollar volume, so it was held and received the largest attention weight, 16.8% of the F3 stock book. Qualcomm ranked third on the composite score and 36th in the index on dollar volume, and received 1.8% under F3. Apple’s rank of seventh would have missed the six places in a fresh portfolio. As an existing holding it could stay within the top twelve. All six incumbents met that condition, so no technology stock changed hands that month. The extra room matters when ranks near the cutoff swap places over small differences in the inputs. Selling and buying back the same company at a later rebalance would charge the account on both trades (Novy-Marx and Velikov, 2016).

The same December rebalance shows what a sector slot bought us. F1 placed 54.0% of its stock portfolio in technology and only 3.2% in healthcare, all in Johnson & Johnson. F3 placed 39.5% in technology and 23.1% in healthcare, spread across UnitedHealth, Johnson & Johnson and Merck. Utilities earned a slot for NextEra even though F1 held no utility. Nine of the fifteen names overlapped. Both accounts were essentially fully invested at the close, so this comparison isolates a change in what we held rather than a shift into Treasury bills.

**From the same names to different weights.** In F5, Apple went from a 16.8% attention weight to 7.4%, while Qualcomm went from 1.8% to 2.9%. The one utilities slot still belonged to NextEra, but its weight rose from 6.6% to 11.1%. The final weights across technology, communication services, healthcare, consumer defensive and utilities were 23.7%, 13.9%, 31.5%, 19.9% and 11.1%, respectively, before the daily cap. A sector can keep all its slots and receive less capital if several of its names carry the same risk.

### 2.4 The volatility cap

The cap asks how much the stocks we hold today would have moved together over the previous 21 trading days at their target weights. It combines their daily returns first, then measures the annualised volatility of those portfolio returns. Two sectors whose prices tend to move in different directions can therefore support more equity exposure than holdings that fall together. Measuring volatility on the stock book also matters after a large sale. A partly invested account can look quiet simply because much of its money is already in bills.

The second input is a heterogeneous autoregressive (HAR) volatility forecast (Corsi, 2009). Using the current stock weights, the model relates volatility over the following 21 sessions to volatility over the preceding 5, 21 and 63 sessions. A week responds to a fresh shock, a month reflects whether it has persisted, and a quarter gives a longer reference. The fit uses up to a year of daily stock returns and only training observations whose full forward window has already elapsed. If a forecast is unavailable, the rule uses measured volatility.

> F5 stock exposure = min(1, 15% ÷ max(measured 21-day volatility, forecast 21-day volatility))

The book is held in full when both estimates are at most 15%. The higher estimate governs every reduction. At 30% volatility half is held; at 60%, a quarter. The same formula scales the position back up as volatility falls. A 15% target is a choice about the amount of risk we will carry. An overnight gap can still produce a large loss before the next trade. The calculation is repeated every day at 10:00. To avoid trading on noise, the exposure is changed only when the new figure differs from the exposure in force by more than 0.10, or on the monthly rebalance day. All holdings are scaled by the same factor and the proceeds go to BIL.

### 2.5 Entry, exit and re-entry

Names change only on the first trading day of a month. Between those days only the overall exposure moves. Table 2 gives the conditions with real examples.

**Table 2. Entry, exit, re-entry and scaling in F5**

| Action | Condition | Decided | Traded | Example from the backtest |
|---|---|---|---|---|
| Entry | The stock is among the names selected in its sector (Section 2.2, step 4) | First trading day of the month, on prior month-end data | Same day's close | Micron bought on 2015-09-01, weight 2.3% |
| Exit | The holding's score rank falls outside twice the sector's slots, or the stock leaves the sector's pool or the index | Same | Same | Micron sold on 2016-01-04 |
| Re-entry | Same as entry. No waiting period and no extra condition | Same | Same | Micron bought again on 2018-03-01, weight 2.9% |
| Reduce | The cap target falls more than 0.10 below the scale in force | Every session at 10:00 on data through the prior close | Same day’s close, all names scaled together | By February 28, 2020, measured volatility was 23% and the forecast 14%. Stock exposure closed at 65%. |
| Restore | The cap target rises more than 0.10 above the scale in force | Same | Same | May 7, 2020: 39.4% to 51.7%. June 3: 83.3% to 94.9%. |
| Monthly reset | At the scheduled rebalance use the cap target even if the change is small | First trading day at 10:00 | Same day’s close | April 1, 2020: 22.1% to 16.1%. June 1: 75.2% to 83.2%. |

*Source: monthly target weights and daily closing exposures of the F5 final-code backtests, QuantConnect project 40728674. The Micron examples use the 2010–2019 run. The exposure examples use the 2020–2026 run.*

The shared selection rule changes names slowly. The 2010–2019 F3 baseline recorded 68 entries and 68 exits in ten years, and in 66 of the 119 month-to-month changes no name changed at all. In 2020–2026 there were 42 entries and 42 exits, with no change in 46 of 83 months. About half of the entries, 32 and 19, were stocks that had been held before and had left. F3 changes names more often than F1 did (24 entries in 2010–2019), because a stock now competes inside its own sector's pool, which held between 4 and 37 stocks, and not inside one pool of 50.

### 2.6 Limits of the F5 trading rules

F5 holds long positions without leverage. The single-name cap limits a company’s target weight and the volatility cap sizes the whole portfolio. Neither rule imposes a stop-loss on an individual stock. Section 6 tests two other ways of reducing market exposure, F2’s credit-spread switch and a short hedge. Both remained outside F5.

## 3. Results

*Table 3 measures F5 on the course windows. The two continuous runs compare it with its F3 sector baseline, the pooled F1 portfolio and SPY. The 2010–2019 design period and the post-2020 reference years were both visible during research.*

### 3.1 The six course windows

We started each QuantConnect run with $10 million in cash and used the same rules throughout. We calculate SPY’s buy-and-hold return from adjusted closing prices over the same trading days. The course evaluates the total return over each stress window, so Table 3 reports actual period returns alongside annualized returns. Annualizing a six-month result magnifies that episode and should be read with its holding period in mind.

**Table 3. Course windows, each started independently from cash**

| Window | Period return F5 / SPY | Period excess (pp) | Annual return F5 / SPY | Annual excess (pp) | F5 Sharpe | F5 max drawdown |
|---|---:|---:|---:|---:|---:|---:|
| Training 2015–19 | 75.3% / 72.8% | +2.4 | 11.9% / 11.6% | +0.3 | 0.97 | 13.6% |
| OOS A · Jan–Jul 2024 | 30.4% / 15.5% | +14.9 | 70.7% / 33.6% | +37.1 | 3.73 | 4.5% |
| OOS B · Apr–Sep 2022 | −13.0% / −20.2% | +7.3 | −24.2% / −36.4% | +12.2 | −2.15 | 13.3% |
| OOS C · May–Oct 2026 | 13.6% / 5.7% | +8.0 | 28.9% / 11.6% | +17.3 | 1.75 | 7.2% |
| COVID · Feb–Jul 2020 | −1.9% / 2.5% | −4.4 | −3.7% / 5.1% | −8.8 | −0.14 | 14.4% |
| Liberation Day · Jan–Jul 2025 | −1.5% / 6.0% | −7.5 | −3.1% / 12.7% | −15.8 | −0.38 | 14.6% |

Table 3 uses the daily returns of each standalone F5 backtest. OOS denotes the course’s out-of-sample windows. The excess columns subtract SPY from F5, using unrounded returns. We annualize using 252 sessions. The course targets maximum drawdown below 10%, duration below four months, Sharpe of at least 0.6 and daily volatility below 1%. Duration counts consecutive sessions below a prior account high, using 21 sessions per month. F5 met 11 of the 16 checks, compared with nine for F3. F5 met the Sharpe and volatility guidelines in training, all four in A and C, and only the volatility guideline in B. Both stress-window returns cleared the separate −15% floor.

The two stress windows show the cost of protecting capital in a fall and holding too little during a recovery. F5 finished behind SPY in both. The second out-of-sample window, April–September 2022, poses a different question. Here F5 beat SPY by 7.3 percentage points over the period while losing 13.0% of the account. The relative gain came during a substantial absolute loss.

**Why F5 lost money in OOS B.** Heavy trading still sent eight of the 15 April slots to technology. Risk weighting brought its 52.3% starting budget down to 38.7% of the stock book. In the April-to-May rebalance interval, technology took 5.5 percentage points off the stock book and communication services another 2.8. All five sectors detracted. These contributions precede the exposure cap and fees. F5 averaged 46.6% in equities across the window. The cap responded to the size of recent moves, so a sequence of down days could still accumulate a loss. It also left less capital for the July rebound, when F5 gained 3.0% against 9.2% for SPY. Daily volatility stayed within the 1% target, even as the account spent 5.9 months below its prior high. Figure 3a shows the daily return and exposure paths.

Starting from cash also matters. F5 returned −1.9% over the standalone COVID course window and +0.6% over the same dates inside the continuous 2020–2026 run. For F3 those results were +1.9% and +5.3%. A fresh account has no incumbents and must wait for a usable constituent list. A continuing account can retain stocks that a fresh selection would pass over. The course scorecard consistently uses fresh starts.

### 3.2 The design period, 2010–2019

F5 earned 13.44% a year over the ten design years, almost matching SPY’s 13.46%. Its maximum drawdown was 13.6%, compared with 17.1% for F3 and 19.3% for SPY. The F3 rows show the preceding step in the design, when sector slots changed the portfolio relative to F1. Figure 1 follows all four portfolios through the design and reference periods.

**Table 4. Design period, 2010–2019: F5, F3, F1 and SPY** (annualised return / Sharpe ratio / maximum drawdown)

| Strategy | 2010–2019 | 2010–2014 | 2015–2019 | Annualised volatility | Drawdown duration (months) | Average stock exposure |
|---|---|---|---|---|---|---|
| F5 | 13.4% / 1.12 / 13.6% | 14.7% / 1.25 / 11.0% | 12.2% / 0.99 / 13.6% | 11.5% | 8.2 | 93.3% |
| F3 | 14.4% / 1.07 / 17.1% | 15.2% / 1.17 / 11.4% | 13.6% / 0.98 / 17.1% | 12.9% | 13.5 | 92.2% |
| F1 | 14.1% / 0.96 / 18.9% | 12.1% / 0.87 / 16.4% | 16.0% / 1.04 / 18.9% | 14.4% | 14.0 | 85.4% |
| SPY | 13.5% / 0.90 / 19.3% | 15.4% / 0.98 / 18.7% | 11.6% / 0.82 / 19.3% | 14.7% | 9.1 | 100% |
| Sharpe, F3 minus F1 | +0.12 [−0.13, +0.38] | +0.30 [−0.04, +0.64] | −0.06 [−0.45, +0.32] |  |  |  |
| Sharpe, F3 minus SPY | +0.17 [−0.15, +0.48] | +0.19 [−0.29, +0.65] | +0.16 [−0.28, +0.57] |  |  |  |
| Sharpe, F1 minus SPY | +0.05 [−0.26, +0.36] | −0.11 [−0.57, +0.33] | +0.22 [−0.21, +0.66] |  |  |  |

*Source: continuous QuantConnect runs starting January 4, 2010 with $10 million. F5 is from final project 40728674. F3, F1 and SPY are from the December 5 baseline comparison, project 40439778. Subperiods are slices of these runs.*

- **Sector slots reduced volatility relative to F1.** Its annualised volatility was 12.9%, against 14.4% for F1 and 14.7% for SPY, although it held more stock: the average stock exposure was 92.2% for F3 and 85.4% for F1. A book spread over five sectors moves less than a book concentrated in one, so the volatility cap had to cut it less often.
- **The two halves differ.** F3 was well ahead of F1 in 2010–2014 (15.2% a year against 12.1%) and behind it in 2015–2019 (13.6% against 16.0%), the years in which a few very large technology stocks led the market and F1 held more of them (Section 5.3).
- **The differences are not statistically distinguishable.** The Sharpe ratio of F3 is 0.12 above F1's, with a 95% interval of −0.13 to +0.38, and 0.17 above SPY's, with an interval of −0.15 to +0.48 (Section 8.2). Both intervals include zero. What the sector step changes for certain is the book itself, and Sections 4 and 5 measure that.

![Figure 1. Growth and drawdown of F5, F3, F1 and SPY.](figures/f5_equity_drawdown.png)

**Figure 1. Equity and drawdown of F5, F3, F1 and SPY.** The upper panels show the growth of USD 1 on a log scale in the design period and in 2020–2026. The lower panels show the drawdown from the running peak. Each period is a separate continuous backtest that starts flat.

*Source: daily closing values and daily returns of the continuous backtests identified in Tables 4 and 5.*

### 3.3 The years since 2020

The eight candidate versions of the sector step were defined on 2010–2019 and then run from 2 January 2020 to 3 December 2026 with nothing changed. The team chose F3 among them on 5 December with both periods on the table. The F1 rules that F3 inherits had also been examined over these years in earlier work. We report the seven years as a reference for how a fixed rule behaved in a different market. The size of the return advantage carries less weight as evidence about future performance because we already knew which sectors had led.

**Table 5. Reference period, 2 January 2020 to 3 December 2026**

| Strategy | Period return | Annualised return | Sharpe | Max drawdown | Drawdown duration (months) | Worst day | Daily volatility | Average stock exposure |
|---|---|---|---|---|---|---|---|---|
| F5 | +173.5% | 15.7% | 0.93 | 19.5% | 17.0 | −4.4% (2020-06-11) | 0.86% | 79.9% |
| F3 | +261.3% | 20.4% | 1.07 | 20.2% | 16.5 | −4.4% (2020-06-11) | 1.01% | 71.9% |
| F1 | +212.1% | 17.9% | 0.91 | 22.9% | 18.0 | −4.4% (2020-06-11) | 1.05% | 57.0% |
| SPY | +152.6% | 14.4% | 0.63 | 33.7% | 23.2 | −10.9% (2020-03-16) | 1.27% | 100% |

*Source: the same projects as Table 4. Each portfolio begins on January 2, 2020 and runs for 1,740 trading days.*

F3 earned 20.4% a year with a Sharpe ratio of 1.07 and a maximum drawdown of 20.2% (Table 5). F1 earned 17.9% with 0.91 and 22.9%, and SPY 14.4% with 0.63 and 33.7%. The volatility cap was far more active than before: the average stock exposure of F3 was 71.9%, against 92.2% in the design period, and that of F1 was 57.0%. The Sharpe differences point the same way as in the design period and are again inside the noise: +0.16 against F1 (95% interval −0.17 to +0.48) and +0.44 against SPY (−0.07 to +0.89).

F5 earned 15.69% annually, 1.33 points above SPY and 4.76 points below F3. F5 had more equity exposure than F3 on average, 79.9% versus 71.9%. The cost of the blend is visible in what those invested dollars owned. F3 placed more capital in the most heavily traded leaders during their rally. F5’s maximum drawdown improved by just 0.7 points relative to F3 in this period.

### 3.4 Year by year

The yearly-return figure in Appendix A covers the two continuous runs. F3 was ahead of SPY in 5 of the 10 design years and in 6 of the 7 years since, and ahead of F1 in 3 of 10 and 6 of 7. The largest leads over SPY came in 2023 and 2024 (+49.3% and +40.6%, against +26.2% and +24.9%), two years of the large technology stocks in which F1 did almost exactly as well. F3 lost money in two years, the same two as SPY: 2018 (−5.6%, SPY −4.6%) and 2022 (−16.9%, SPY −18.2%). It is a long-only stock strategy, and in a year when the market falls it falls too.

F5 lost 4.1% in 2018 and 15.4% in 2022. It gained 33.6% in 2023 and 36.4% in 2024. In those two rally years the blend participated in the gains while trailing the larger positions that F3 held in technology. Figure 4 shows all four annual series on the same dates.

## 4. Why it should work

*Dollar volume selects the candidates, allocates sector slots and supplies the starting stock weights. The accounting ranks determine which firms qualify. F5 also estimates how much extra risk a stock brings alongside the other holdings.*

### 4.1 Dollar volume does three jobs

Dollar volume is price times shares traded, which is market value times turnover. A ranking by dollar volume is therefore a ranking by size, tilted towards the stocks and sectors whose shares are trading fastest. It is observed every day, it is never revised, and it needs no forecast.

- **It defines the candidates.** In every sector the candidates are the most heavily traded stocks. They can be bought and sold at the close in size and at low cost, and they are the stocks investors are watching: individual investors are net buyers of stocks that catch their attention (Barber and Odean, 2008), and stocks with unusually high volume tend to rise over the following month (Gervais, Kaniel and Mingelgrin, 2001).
- **It sizes the sectors.** A sector's budget is its share of dollar volume, so sectors with a larger share of trading receive a larger initial budget and generally more stock slots. Trades measure activity on both sides of the market. Turnover is higher for many months after high returns (Statman, Thorley and Vorkink, 2006; Griffin, Nardari and Stulz, 2007), so the budget leans towards the sectors that have been rising. It is a slow form of trend following that needs no prediction. Order flow between sectors also carries information that prices have not fully reflected (Beber, Brandt and Kavajecz, 2011).
- **It sets the attention weight of each stock.** Inside a sector the more heavily traded of the selected stocks receives a larger F3 weight before F5 blends it with HRP, up to the 20% cap. Among high-turnover stocks, last month's return tends to continue, most of all among the largest and most liquid stocks (Medhat and Schmeling, 2022).

**First limit: dollar volume does not tell a good company from a bad one.** Trading volume amplifies mispricing in both directions (Han, Huang, Huang and Zhou, 2022), and liquid, heavily traded stocks earn lower returns on average (Amihud, 2002; Brennan, Chordia and Subrahmanyam, 1998; Lee and Swaminathan, 2000). We do not claim that dollar volume earns a premium by itself. It gives the book its exposure to the current leaders, and a second signal has to say which of them are sound (Section 4.2).

**Second limit: dollar volume does not protect the book in a fall.** It is a 63-day average, so it lags, and a stock that is being sold heavily trades more, not less. During the Nvidia fall of November 2026 its share of the F3 stock book went up from 15.0% to 19.0% between the 2 November and 1 December rebalances. The same holds for a whole sector. In our reference run on 2000–2009 the rule gave technology 76.9% of the sector budget in 2000, and F3 lost more than SPY when the bubble burst (Section 6.1). Protection has to come from the size of the position, which is the volatility cap's job.

Figure 2 shows where the budget has gone since 2010; Table 17 in Appendix A gives the numbers.

![Figure 2. The F3 sector budget, February 2010 to December 2026.](../final_report_f3/figures/sector_budget.png)

**Figure 2. The F3 sector budget, February 2010 to December 2026.** Each sector's share of the five sectors' 63-day dollar volume on the monthly signal day. The bold line is the share of the three defensive sectors together.

*Source: monthly sector dollar-volume shares recorded by the QuantConnect backtests of 5 December 2026 (project 40439778). Sector labels are today's Morningstar classification applied to all history.*

The budget follows a long trend. Technology and communication services together traded 26.5% of all S&P 500 dollar volume in 2010 and 51.3% in 2026. Inside F3, the three defensive sectors received 41% of the money in 2010–2013, 48% in 2014–2017, 38% in 2018–2021 and 28% in 2022–2026. The strategy went where the trading went, which is what the rule is meant to do.

We checked whether the budget moved toward defensive sectors during a market decline. Across 200 month-end observations, the correlation between SPY’s 63-day return and the change in the defensive share over the same period was +0.02. After the 21 month-ends when SPY had lost more than 5%, the defensive share rose by an average of 0.53 percentage points over the next three months. A shift that small, occurring after the decline, offers little protection.

### 4.2 Quality: which of the heavily traded stocks are sound

Novy-Marx (2013) shows that firms with high gross profit relative to assets earn higher subsequent returns, and profitability later became a factor in the five-factor model of Fama and French (2015). Sloan (1996) shows that the cash part of earnings is more persistent than the accrual part, and that firms whose earnings are mostly accruals subsequently underperform. One measure asks how much the business earns on its assets; the other asks whether those earnings arrive as cash. Asness, Frazzini and Pedersen (2019) group both under "quality". The two measures can disagree. A company may report high gross profit per dollar of assets while extending credit to customers and waiting longer to collect cash. Profitability would favour it. A large gap between net income and operating cash flow would temper its accruals rank. Ranking both within a sector also gives a utility a chance to earn a place against businesses with a similar asset base.

The effect to expect is small. Published anomalies lose more than half of their return after publication (McLean and Pontiff, 2016), most fail to replicate once micro-caps are removed (Hou, Xue and Zhang, 2020), and we select among the largest and most liquid stocks, where mispricing should be smallest. We use quality as a screen, not as the main source of return. Table 6 reports the information coefficient of each signal: the rank correlation, each month, between the signal and next month's return across the pool. The 50/25/25 split gives trading activity half the influence, and divides the other half between how profitably a company uses its assets and whether its earnings arrive in cash. The precise split is our judgment. Equal shares for the two accounting measures avoid declaring in advance that one kind of quality is twice as informative as the other. The factor literature motivates the measures. The team chose their weights. In the 2010–2019 test of F1’s pooled universe, equal thirds gave a Sharpe of 0.98 against 0.96 for 50/25/25. The 95% interval for the difference ran from −0.06 to +0.11. A set of weights calculated from the same decade’s signal correlations looked better on those years, but that exercise uses the same returns to set the weights and to judge them.

**Table 6. Average monthly information coefficient in the top-50 pool, 2010–2019** (t-statistic in brackets)

| Signal | 2010–2019 (120 months) | 2010–2014 (60 months) | 2015–2019 (60 months) |
|---|---|---|---|
| Dollar volume | +0.005 (+0.24) | −0.030 (−1.19) | +0.040 (+1.58) |
| Gross profitability | +0.025 (+1.35) | +0.002 (+0.08) | +0.047 (+2.24) |
| Low accruals | +0.035 (+2.18) | +0.030 (+1.32) | +0.040 (+1.74) |
| Composite score 0.50 / 0.25 / 0.25 | +0.021 | −0.011 | +0.053 |

*Source: read-only measurement job on QuantConnect for the F1 pool, 120 months (project 40431537, 3 December 2026).*

The two quality signals have a small positive coefficient over the ten years, +0.025 and +0.035. Dollar volume has none on average (+0.005): it was negative in 2010–2014 and positive in 2015–2019. Dollar volume is an exposure whose reward depends on the period, and quality adds a small and steadier tilt. The coefficients were measured in the single pool of F1 and not again inside the sector pools shared by F3 and F5.

The team also tested replacing the five sectors with groups inferred from stock correlations. Those versions earned design-period Sharpe ratios of 0.76–0.84 against 1.07 for F3. A model that learned to rank the next month’s returns reached 0.92 and needed 24 monthly observations before it began making selections. A six-month backtest started from cash could therefore finish without exercising that model. We kept the business and trading measures for selection and used correlations where their economic meaning is clearer, to measure the risk of holding several stocks together.

### 4.3 Why these five sectors

F5 and F3 use the same five of the eleven Morningstar sectors: the two where trading and market leadership have concentrated, balanced by the three that are defensive and pay dividends.

- **Offence: technology and communication services.** These two sectors hold five of the seven large technology companies and a growing share of all trading.
- **Defence: healthcare, consumer defensive and utilities.** These three are exactly Morningstar's Defensive super sector, which Morningstar describes as the industries with betas below 1 (Morningstar, 2019). They are also the higher-yielding part of the five. On 2 December 2026 the index dividend yields of the State Street sector funds were 2.86% for utilities, 2.42% for consumer staples and 1.45% for health care, against 1.15% for SPY and 0.63% for technology.

The defensive group is taken from a published classification. The decision to hold these five sectors and no others is ours: no published model prescribes this set, and we do not claim one does. Sector-neutral construction should not be expected to raise the Sharpe ratio of a long-only portfolio (Ehsani, Harvey and Li, 2023), and holding a few chosen industries is not a flaw in itself (Kacperczyk, Sialm and Zheng, 2005). Table 7 shows what the choice changes against F1 and against the index.

**Table 7. Sector weights of SPY, F1 and F3** (share of the stock book at the monthly rebalance, averages)

| Sector | Morningstar super sector | Share of S&P 500 dollar volume, 2010–2019 | SPY weight, 2010–2019 | F1, 2010–2019 | F3, 2010–2019 | F1, 2020–2026 | F3, 2020–2026 |
|---|---|---|---|---|---|---|---|
| Technology | Sensitive | 19.4% | 16.5% | 40.3% | 39.0% | 54.1% | 54.0% |
| Communication services | Sensitive | 8.5% | 8.2% | 18.4% | 17.2% | 12.3% | 16.4% |
| Healthcare | Defensive | 12.0% | 14.6% | 2.8% | 24.1% | 0.9% | 16.9% |
| Consumer defensive | Defensive | 7.0% | 9.5% | 2.0% | 14.0% | 1.1% | 8.6% |
| Utilities | Defensive | 2.8% | 3.3% | — | 5.6% | — | 4.0% |
| Consumer cyclical | Cyclical | 12.3% | 8.6% | 11.6% | not held | 27.7% | not held |
| Financial services | Cyclical | 14.5% | 15.1% | 18.3% | not held | 2.2% | not held |
| Industrials | Sensitive | 9.6% | 10.3% | — | not held | 0.2% | not held |
| Energy | Sensitive | 8.2% | 8.9% | 5.3% | not held | 0.4% | not held |
| Basic materials | Cyclical | 3.3% | 2.5% | 1.3% | not held | — | not held |
| Real estate | Cyclical | 2.2% | 2.4% | — | not held | — | not held |
| Outside the five sectors |  | 50.2% | 47.8% | 36.4% | 0.0% | 31.6% | 0.0% |

*Source: monthly target holdings of the QuantConnect backtests of 5 December 2026 (project 40439778); dollar-volume shares and SPY weights from the engine's monthly record of 3 December 2026.*

F1 and F3 hold almost the same amount of technology and communication services: 58.7% against 56.2% of the book in 2010–2019. The difference is in the rest. F1 put 36.4% of its book into sectors outside the five, mostly into a few very large stocks such as Amazon (9.7% on average) and Bank of America (7.6%), and held 4.9% in the three defensive sectors. F3 holds 43.8% there.

F5 starts with the same sector budgets as F3. Across the design-period rebalances, technology’s final stock weight averaged 29.7% and healthcare’s 26.2%, against F3’s 39.0% and 24.1%. In the post-2020 period F5 averaged 39.8% in technology and 25.1% in healthcare. Technology remained the largest use of capital despite the reduction. Across the recorded 2010–2019 holding intervals, it contributed roughly 54 percentage points of arithmetic stock-book return. Consumer defensive and utilities together contributed about 36 points. These contributions use opening weights and exclude the cap, bills, fees and compounding.

### 4.4 How much room should stock selection have?

When we spread 15 holdings across all eleven sectors, an average of 7.8 sectors contained only one holding in 2010–2019. Restricting the universe to five sectors leaves room to choose among companies within each sector and still gives defensive businesses representation. The cost is a deliberate exposure to those five industries. A rally led by banks or energy can pass the portfolio by.

Table 8 holds the number of stocks and the sizing rule fixed so we can compare the two sector universes. Over 2010–2019 the five-sector portfolio earned 14.37% annually against 13.59% for eleven sectors, with Sharpe ratios of 1.07 and 0.98. Table 16 gives a 95% interval of −0.17 to +0.35 for the Sharpe difference. The return difference was larger after 2020, when technology led, but we had seen those years when we chose the five sectors. Our reason for the restriction is the room it gives stock selection and defensive businesses. These runs show the cost or benefit that accompanied that choice in two particular markets.

**Table 8. What changes when the same fifteen slots are spread across more sectors?**

| Period | Sector universe | Seven large technology stocks (% of stock book) | Annual return | Annual excess over SPY (pp) |
|---|---|---:|---:|---:|
| 2010–2019 | Five (F3) | 40.3% | 14.37% | +0.91 |
| 2010–2019 | Eleven | 36.8% | 13.59% | +0.13 |
| 2020–2026 | Five (F3) | 52.9% | 20.45% | +6.08 |
| 2020–2026 | Eleven | 53.2% | 11.63% | −2.74 |

The reference-period rows show why counting large technology stocks gives an incomplete picture of concentration. The two portfolios averaged almost the same weight in those seven companies, yet their annual returns differed by 8.82 percentage points. With fifteen slots, the sector rule also determines who can compete for the *rest* of the book. Table 18 shows where the eleven-sector alternative departed from SPY in the design period. Its sector gap was just 9.4%, alongside an 81.8% gap at the level of individual stocks. It resembled SPY in its industry mix while still carrying substantial company-specific risk. These are averages across months, so they do not identify which holdings earned the return difference.

Expanding from 15 names to 20 spreads the stock-specific risk further, while giving each selected company less influence. Their design-period Sharpe ratios were 1.07 and 1.06 respectively. We kept 15 for a concentrated portfolio with room for several sectors. The distinction between selecting and sizing also has a measurable consequence. Giving the quality ranks a second role in position sizing left every monthly stock list unchanged, but reduced the seven large technology stocks’ combined weight from 40.3% to 33.6% in the design decade. Annual return fell by 0.86 points. We kept quality at the selection stage so that a stock’s trading activity could still determine how much of its sector budget it received once admitted.

### 4.5 How different the portfolios are from the index

A strategy that selects inside every sector and weights the sectors like the market would be close to an index fund with extra costs. F3 is far from the index by every measure (Table 18, Appendix A). Its sector gap, half the sum of the absolute differences between its sector weights and SPY's, is 47.8% in 2010–2019 and 39.7% in 2020–2026, about five and four times that of the eleven-sector version (9.4% and 10.3%). Its beta to SPY is 0.75 and 0.62, and its tracking error is 7.6% and 12.5% a year. F3 is as far from the index as F1 was, in a different direction: F1's distance came from a few very large stocks, and F3's comes from holding five sectors and none of the other six.

F5’s beta to SPY was 0.69 in the design period and 0.57 in the later reference run. Its annualized tracking error, the standard deviation of daily returns relative to SPY scaled to a year, was 7.0% and 11.6%. Risk weighting reduced the size of common bets and still left a portfolio with material exposure to a different mix of companies than SPY.

## 5. Risk management

*The sector experiments show where concentration originates. F5 acts on it in two places, reducing weights on stocks with similar returns and reducing total equity when portfolio risk rises. The comparisons below separate the construction of the book from the exposure held through a selloff.*

### 5.1 The volatility cap in a crash and a slow decline

Volatility clusters, so recent volatility says something about volatility in the coming days (Engle, 1982; French, Schwert and Stambaugh, 1987), and scaling a position by its recent volatility is a standard way to use this (Barroso and Santa-Clara, 2015; Moreira and Muir, 2017; Harvey et al., 2018). Later studies find that the gain in Sharpe ratio is not reliable out of sample (Cederburg, O'Doherty, Wang and Yan, 2020; Liu, Tang and Zhou, 2019). We do not use the cap to raise the Sharpe ratio. We use it to bound the risk of a concentrated book.

Table 9 uses the continuous F3 and F5 backtests. The two F3 episodes had the same average equity exposure, 48.9%, and very different losses relative to SPY. F5 provides a further comparison on the same dates.

**Table 9. Equity exposure and losses in the continuous F5 and F3 runs**

| Continuous-run episode | Strategy return | SPY return | Average equity exposure | Starting exposure | Lowest exposure |
|---|---:|---:|---:|---:|---:|
| F5 · Feb 19–Mar 23, 2020 | −14.4% | −33.4% | 54.0% | 100.0% | 19.6% |
| F3 · Feb 19–Mar 23, 2020 | −14.3% | −33.4% | 48.9% | 98.7% | 24.0% |
| F5 · calendar 2022 | −15.4% | −18.2% | 59.0% | 77.5% | 45.9% |
| F3 · calendar 2022 | −16.9% | −18.2% | 48.9% | 61.8% | 31.9% |

The COVID row covers the February 19–March 23 selloff within the longer course stress window. Exposure is the share of account equity held in stocks at the close.

![Figure 3. Portfolio returns and stock exposure through the COVID crash and the 2022 decline.](figures/f5_two_selloffs.png)

**Figure 3. Portfolio returns and stock exposure through the COVID crash and the 2022 decline.** The top panels follow F5, F3 and SPY from the close before each episode. The bottom panels show the share invested in stocks for each strategy. The shaded band marks the COVID selloff in Table 9. Extending the left panels through June shows how long each strategy took to reinvest after prices turned. Both columns use the same vertical scales.

*Source: daily returns and closing stock exposures from the continuous F5 and F3 runs in Table 5, with SPY on the same dates.*

- **The Covid crash, February and March 2020.** SPY lost 33.4% in 24 trading days; F3 lost 14.3% and F1 13.2%. F3 entered the episode with 98.7% in stocks and was at 24.0% by 20 March. The same episode shows the cost, because the cap is slow in both directions. The lowest exposure of the year, 15.2%, came on 1 April, after the market had turned, and from the close of 23 March to the close of 30 June SPY gained 38.9% and F3 8.8%.
- **The bear market of 2022.** SPY lost 18.2% over the year; F3 lost 16.9% with an average stock exposure of 48.9%, and F1 lost 19.4%. This is the case the cap handles least well. The cap still reacted to swings, but there was no single break like March 2020. For example, F3 had an average of 53.4% in stocks during September 2022. It lost 6.0% that month as SPY lost 9.2%. In October SPY rose 8.1%, but F3 gained only 2.7% with roughly the same average exposure. A succession of such months can leave the account underwater for a long time. The rule responds to the size of recent daily moves and has no signal for the direction of the next one.

**Why F5 kept measured volatility as a safeguard.** In the separate COVID course run, a version using only the HAR forecast suffered a 26.8% drawdown. On March 20, measured volatility in the final portfolio was 83% while HAR forecast only 9%. Using the higher figure held F5 near 20% in stocks. By April 1 the stock position was 16%, and it returned to about 95% on June 3. From the March 23 close to the end of July F5 gained 10.9% against 47.1% for SPY. The rule improved crash protection and made the team wait through the early recovery. The team added the safeguard after observing the forecast-only COVID loss.

![F5 and SPY in the second out-of-sample window](../final_f5/figures/oos_b_exposure.png)

**Figure 3a. F5 through the April–September 2022 course window.** Cumulative returns and the fraction of account equity in stocks come from the standalone F5 backtest. The July recovery and renewed September losses occurred with the same risk rule in force.

### 5.2 How the portfolios behaved in calm and volatile markets

The cap also decides in which kind of rising market F3 does well. Table 10 groups the 17 calendar years by what the market did. Next to F3 it shows an estimate of what F3's own stock book earned before the cap, that is, the same book held at 100% all year. The estimate is backed out of the daily returns of the backtest and the stock exposure at the previous close. It is not a separate backtest, and every figure that rests on it is marked "estimated".

**Table 10. The volatility cap in calm and volatile years** (calendar years 2010–2026; simple averages over the years of each group)

| Kind of year | Years | Average stock exposure | F3, average yearly return | Same book, always fully invested (estimated) | F3 minus fully invested (pp) | SPY | F3 minus SPY (pp) | Years F3 above SPY |
|---|---|---|---|---|---|---|---|---|
| SPY rose, SPY volatility below 15% | 9: 2012, 2013, 2014, 2016, 2017, 2019, 2021, 2023, 2024 | 92.0% | +28.1% | +33.7% | −5.6 | +22.9% | +5.2 | 6 of 9 |
| SPY rose, SPY volatility 15% or more | 6: 2010, 2011, 2015, 2020, 2025, 2026 | 78.0% | +12.1% | +18.1% | −6.0 | +10.6% | +1.5 | 4 of 6 |
| SPY fell | 2: 2018, 2022 | 64.5% | −11.3% | −19.7% | +8.5 | −11.4% | +0.1 | 1 of 2 |

*Source: daily returns and daily stock exposure of the F3 backtests on QuantConnect (project 40439778, run 5 December 2026). A year is calm when the annualised volatility of SPY's daily returns in that year is below 15%, the target of the cap. Estimated daily return of the stock book = (F3 return − (1 − stock exposure at the previous close) × BIL return) ÷ stock exposure at the previous close.*

- **A steadily rising market is where F3 is strongest.** In the nine years in which SPY rose with volatility below 15%, the average stock exposure was 92.0%. F3 earned 28.1% a year on average against 22.9% for SPY and was ahead in six of the nine years.
- **A volatile rising market is not its strength.** In the six years in which SPY rose with volatility of 15% or more, the cap held the average exposure at 78.0%. The book rose by an estimated 18.1% a year and F3 collected 12.1%, against 10.6% for SPY.
- **In a falling market the cap works for F3.** In the two falling years the average exposure was 64.5%. The book lost an estimated 19.7% a year and F3 lost 11.3%, about the same as SPY (11.4%).

We regard this profile as correct. High volatility is high risk, and holding less when risk is high is what the rule is for. The price is that F3 does not collect a volatile rally in full. Over the whole design period the cap gave up about one point of return a year (14.4% against an estimated 15.5% for the book held in full) and held the maximum drawdown at 17.1% where the book alone would have lost an estimated 25.9%. Since 2020 it has given up about six points a year (20.4% against 26.4%), with a drawdown of 20.2% against an estimated 35.7%.

The cap has worked much harder since 2020. F3 was fully invested, with an exposure of 95% or more, on 69.3% of trading days in 2010–2019 and on 24.4% in 2020–2026. The market was more volatile in the second period, and the book more so: its estimated volatility went from 15.1% to 27.2%, as technology and communication services grew from 56.2% of the book to 70.5%. This is not underperformance against the index: F3 finished ahead of SPY in six of the seven years since 2020. What the cap gives up is part of the rise of F3's own book. In 2023 the book rose by an estimated 66.3% and F3 by 49.3%. Appendix A.4 gives the estimates and shows the measured volatility, exposure and account value through the 2020 recovery.

In short, F3 should be expected to do best in a market that rises without much volatility, to trail its own book in a volatile rally, and to lose less than its own book in a fall.

Applying the same calendar-year grouping to F5 gives average returns of +24.3%, +9.4%, −9.8% in calm rising, volatile rising and falling years, respectively. The sample contains only two falling years. These are arithmetic averages across the years in each group, including partial 2026, and the grouping uses volatility known at year end. It describes the outcome after the fact.

### 5.3 Concentration

F3 is a concentrated book by design. Table 11 measures the concentration against F1.

**Table 11. Concentration of the stock book: F3 against F1** (shares of the stock book at the monthly rebalance, averages over months)

| Measure | F3, 2010–2019 | F1, 2010–2019 | F3, 2020–2026 | F1, 2020–2026 |
|---|---|---|---|---|
| Sectors held (average) | 5.0 | 6.6 | 5.0 | 5.3 |
| Technology sector | 39.0% | 40.3% | 54.0% | 54.1% |
| Seven large technology stocks, share of the stock book | 40.3% | 51.7% | 52.9% | 75.6% |
| Same seven stocks, weight in SPY | 10.3% | 10.3% | 27.6% | 27.6% |
| Seven large technology stocks, share of the account | 37.2% | 44.1% | 37.5% | 42.5% |
| Largest position, average over months | 17.9% | 19.3% | 18.4% | 19.8% |
| Months with a position at the 20% cap | 62 of 120 | 84 of 120 | 42 of 84 | 76 of 84 |
| Top five positions | 53.0% | 56.3% | 59.4% | 66.9% |
| Effective number of stocks | 11.2 | 10.5 | 10.1 | 8.6 |
| Different tickers held over the period | 51 | 34 | 38 | 34 |
| Average stock exposure | 92.2% | 85.4% | 71.9% | 57.0% |

*Source: monthly target holdings and daily stock exposure of the QuantConnect backtests of 5 December 2026 (project 40439778). Seven large technology stocks: Apple, Microsoft, Nvidia, Alphabet, Meta, Amazon and Tesla. Effective number of stocks = 1 ÷ the sum of squared weights.*

- **The seven large technology stocks.** They made up 40.3% of the F3 stock book in 2010–2019 and 52.9% in 2020–2026, against 51.7% and 75.6% for F1 and 10.3% and 27.6% for SPY. F3 cannot hold Amazon or Tesla, which Morningstar classifies as consumer cyclical. As a share of the account, after the cap, the seven stocks were 37.2% and 37.5%.
- **Single names.** The largest position averaged 17.9% and 18.4% of the stock book. A position stood at the 20% cap in 62 of 120 months and in 42 of 84, against 84 of 120 and 76 of 84 for F1.
- **Breadth.** The effective number of stocks is 11.2 and 10.1, against 10.5 and 8.6 for F1, and the five largest positions hold 53.0% and 59.4% of the book.

The sector step reduced the concentration it was meant to reduce: less in the seven largest stocks, and money in three defensive sectors that F1 hardly held. It did not make F3 a diversified portfolio. About half of the book is in five stocks, and since 2020 more than half has been in one sector. That concentration is the source of the return and of the risk, and it is the reason the position is sized by the volatility cap.

**How much diversification did F5 add?** On the same 204 monthly selections, the average largest stock weight fell from 18.1% with attention weights to 13.6% with the blend. The estimated number of independent bets, the squared ratio of weighted individual-stock volatility to the volatility of the portfolio, rose from 2.47 to 2.96. Table 11’s effective stock count measures concentration of dollars. The independent-bet measure also counts shared price movement. In the 24 months classified as panics, the largest common return component explained 48% of the variation across the 100 most-traded stocks, against 32% in calm months. The diagnostic uses a price below SPY’s 200-day average and annualized 21-day volatility above 15% at the monthly observation. It helps explain why F5 still needs a control on the whole book.

**Table 12. Continuous backtests against the S&P 500 ETF (SPY)**

| Period | Portfolio | Annual return | Sharpe | Max drawdown | Daily volatility | 1-day 95% VaR |
|---|---|---:|---:|---:|---:|---:|
| 2010–2019 | F5 | 13.44% | 1.12 | 13.6% | 0.72% | 1.16% |
| 2010–2019 | F3 | 14.37% | 1.07 | 17.1% | 0.81% | 1.31% |
| 2010–2019 | SPY | 13.46% | 0.90 | 19.3% | 0.93% | 1.54% |
| 2020–2026 | F5 | 15.69% | 0.93 | 19.5% | 0.86% | 1.31% |
| 2020–2026 | F3 | 20.45% | 1.07 | 20.2% | 1.01% | 1.60% |
| 2020–2026 | SPY | 14.36% | 0.63 | 33.7% | 1.27% | 1.77% |

Annual returns compound daily account values on a 252-session basis. Sharpe uses daily returns in excess of the Treasury-bill ETF BIL. Historical value at risk (VaR) is the daily loss exceeded on 5% of sessions. Table 12 uses the same daily returns as the design-period and reference-period backtests in Tables 4 and 5. The reference period runs from January 2, 2020 to December 3, 2026.

An investor in the design-period backtest saw a daily loss worse than 1.31% about once in twenty sessions, compared with a 1.54% threshold for SPY. Either portfolio could still lose considerably more on an individual day. In the reference period, for example, F3’s 95% threshold was 1.60% and its worst day was a 4.4% loss. Smaller daily swings and a smaller peak-to-trough loss are the two ways the control helped in this sample.

F5’s corresponding 95% daily loss thresholds were 1.16% and 1.31%. On the worst 5% of design-period days F5 lost 1.70% on average, against 1.90% for F3 and 2.31% for SPY. F5 had average equity exposure of 93.3% to F3’s 92.2% in the design decade. The lower risk cannot be explained by a larger average cash allocation.

Time spent waiting to recover is a different risk. In the design period (Table 4), F3’s longest drawdown lasted 13.5 months against 9.1 months for SPY, despite its shallower maximum loss. Once the cap has moved money to bills, a gain on the remaining stocks repairs less of the account. For an investor who needs to withdraw money before the portfolio regains its high, a shallower drawdown can still be a long one.

## 6. Credit spreads and the earlier bear market

**Why F2 used credit spreads.** When corporate borrowing becomes expensive relative to Treasuries, riskier assets can remain under pressure. F2 halved stock exposure for the next month when the Baa corporate yield less the 10-year Treasury yield exceeded its own one-year average at month end. Spreads can stay elevated into a recovery, making re-entry costly. Applied to F3, the switch reduced the loss in the late-2018 drawdown from 17.1% to 12.1%. It was still on for eight months of 2019, when F3 recovered 33.7% over the year and the version with the switch earned 27.0%. That trade-off explains why we retained the volatility control alone in F3. We had already studied the spread rule on historical data, including the earlier bear markets, so all the switch comparisons are retrospective.

### 6.1 Two prolonged declines and the tested hedges

The 2000–2009 decade contains two prolonged bear markets, the dot-com decline and the global financial crisis. We ran F3, F1 and both versions with the credit-spread switch over that decade with their rules unchanged. The team used this decade as a historical reference when it tested the original F3 sector rule. Before 2010 the platform has no S&P 500 constituent list, so the universe is the 500 most traded stocks each day among those priced above $5 with fundamental data. The different stock universe limits comparison with the post-2010 backtests.

**Table 13. The longer-horizon comparison before the credit-spread overlay**

| Portfolio | Annual return, 2000–09 | Sharpe | Max drawdown | Dot-com decline | 2007–09 decline |
|---|---:|---:|---:|---:|---:|
| F5 | 1.06% | 0.11 | 39.9% | −31.8% | −20.1% |
| F3 | 0.85% | 0.10 | 48.5% | −41.4% | −19.1% |
| F1 | 0.25% | 0.06 | 51.3% | −44.3% | −15.3% |
| SPY | −1.01% | 0.04 | 55.2% | −32.9% | −46.0% |

Table 13 uses the 2,515 trading days in the 2000–2009 QuantConnect run. The last two columns are period returns from March 2000 through October 2002 and October 2007 through March 2009.

- **When the technology bubble burst, F3 fell more than the index.** From 1 March 2000 to 31 October 2002 SPY lost 32.9% and F3 lost 41.4%, although the volatility cap held its average stock exposure at 40% in 2000 and 38% in 2001. The reason is the sector budget. Technology had 76.9% of the five sectors' dollar volume in 2000 and 70.1% in 2001, and it received 11 of the 15 names in 2000. A budget that follows the trading follows a bubble, on the way up and on the way down. F1, which has no sector step, lost 44.3%.

- **The 2007–2009 decline tested a different exposure.** F3 had no direct allocation to financial services, and technology’s share of the five-sector budget averaged 49.4% in 2008, well below its share during the dot-com bubble. From October 2007 through March 2009 F3 held an average of 56.6% of the account in stocks and lost 19.1% as SPY lost 46.0%. Both the choice of industries and the money in bills affected the outcome. The comparison with SPY cannot tell us how much protection came from each.

What the two declines reveal is that the size of the cash reserve alone tells us little about the size of the loss. F3 carried *less* stock through the dot-com decline, 41.1% on average, than it did through the financial crisis, yet it lost more than twice as much. In the first episode the market sold off the industry to which F3 had assigned most of its slots. That is the vulnerability a longer test exposes.

F5 lost 31.8% through the same dot-com months, while SPY lost 32.9%. Giving smaller weights to correlated leaders reduced the damage compared with F3’s 41.4% loss, yet a third of the account was still at risk in a prolonged technology reversal. In October 2007–March 2009 the ordering changed. F5 lost 20.1% against F3’s 19.1%. F5’s smaller decade-wide drawdown did not translate into a smaller loss during every decline.

In reconstructing the earlier universe, 27 to 30 of the 500 stocks per year lacked a sector label and could not enter F3. Before BIL’s listing in May 2007, residual cash earned no interest and Sharpe used a zero cash rate. These conventions apply to the historical comparison. The team later examined these years when assessing the F5 sizing and hedge alternatives.

**Could a short hedge distinguish a panic from a bust?** We tested shorting ten heavily traded companies with weak profitability and accruals ranks. A weak business can become overpriced, but its shares can rally sharply when a rush to sell reverses. B3 maintained a 30% short against the long book. B4 hedged market exposure when SPY was below its 200-day average and 21-day annualized volatility exceeded 15%. G2 also required a majority of the 100 most-traded names to have reported lower trailing earnings than a year earlier. G2 varied sizing with earnings support and used the trailing-volatility cap, so its return reflects the entire variant. The short-basket tests assumed a 0.5% annual borrowing cost.

**Table 13a. Hedge timing in two bear markets and the design decade**

| Portfolio | When short exposure is allowed | 2002 return | 2008 return | 2010–2019 Sharpe |
|---|---|---:|---:|---:|
| F5 | Long only | −14.8% | −19.5% | 1.12 |
| F3 | Long only | −15.8% | −22.8% | 1.07 |
| B3 | Always, at 30% of the long book | −14.2% | −23.2% | 1.06 |
| B4 | During price panics, sized to offset market exposure | −1.9% | +4.5% | 0.87 |
| G2 | During price panics with broadly falling reported earnings | +3.2% | −22.8% | 1.08 |

*Source: QuantConnect historical comparison runs, projects R11 and R14, and F5 research backtests. The two return columns are calendar years, unlike the multi-year declines in Table 13.*

B4 gained 4.5% in 2008 against F3’s 22.8% loss, but its Sharpe fell to 0.87 across 2010–2019 as hedges remained on during recoveries. G2 caught the earnings decline in 2002, earning 3.2%. The earnings signal failed to trigger in 2008 and crossed its threshold in May 2009, after the market low. The registered screen favored G2 by 0.005 Sharpe over F5 in 2015–2019. Its daily records show a short on only one of 2,516 sessions in the full design decade, June 28, 2016, and none in the five standalone out-of-sample and stress windows. Those runs gave the team little evidence on the proposed hedge. We retained F5.

## 7. Implementation

### 7.1 Trading costs

**How much return survives trading costs?** F3 charges 10 basis points per side on every trade, including BIL. At that rate it earned 14.37% annualized during 2010–2019. In Table 14 we reran the same strategy with only the fee changed. At 30 basis points the return fell to 13.47%, against 13.46% for buy-and-hold SPY. That nearly eliminated the design-period benchmark advantage. The large-cap universe and retention rule help control turnover, but the backtest uses a flat fee and does not measure F3’s capacity or model closing-auction market impact.

F5’s actual fees in the design backtest totaled $832,001 on $10 million of starting capital, compared with $787,510 for F3. Even retaining the same names can require trades as their risk weights change. At the base fee F5 already trailed SPY by 0.02 percentage points annually. Table 14’s 30-basis-point result applies to F3. An equivalent higher-cost F5 test is unavailable.

**Table 14. How execution costs affect the benchmark advantage, 2010–2019**

| Portfolio | Cost per side | Annual return | Excess over SPY (pp) | Sharpe | Max drawdown |
|---|---:|---:|---:|---:|---:|
| F3 | 10 bp | 14.37% | +0.91 | 1.07 | 17.05% |
| F3 | 20 bp | 13.92% | +0.46 | 1.04 | 17.20% |
| F3 | 30 bp | 13.47% | +0.01 | 1.01 | 17.36% |
| SPY | Buy and hold | 13.46% | — | 0.90 | 19.35% |

In the base run, stock purchases and sales together amounted to 2.61 times account equity per year. That is why charging an extra 10 basis points on each trade can cost considerably more than 10 basis points of annual portfolio return. The account also traded BIL each time it transferred money between stocks and bills. Of about $788 million traded during the design decade, $264 million was in BIL. A month in which the stock list barely changes can still generate several rounds of trades as exposure moves. At the highest charge, the drawdown advantage persisted even as excess return nearly disappeared. SPY is measured without trading costs.

### 7.2 Data integrity and look-ahead control

- **Prices and timing.** Signals use data to the previous close. Orders are decided at 10:00 a.m. and fill at the same day's close. Nothing is traded on the bar that produced the signal.
- **Fundamentals and universe.** Accounting items come from the most recent annual report and enter the score only after its filing date. S&P 500 membership is taken from the platform's dated constituent lists. If the list is not available on the first day of a backtest, the book is built on the first day it is; this affects one course window (Section 3.1).
- **Sector labels.** The Morningstar sector codes on the platform are today's classification applied to all history. A company that changed sector is placed in its present sector in every year. We cannot remove this from the data we have, and the effect on the historical weights is uncertain.

- **Reproducibility.** The platform revises its price and fundamental data. We ran the F3 backtests on 5 December 2026 and compared strategy versions within the same batch. The effect was visible in F1’s in-sample period return. It was 118.0% in the earlier report and 118.9% in the common batch used here. Running the comparison on the same data helps distinguish a change in strategy from a revision to its inputs.

### 7.3 Code

The final QuantConnect project, **Math585 F5 Final (Attention DV, HRP, HAR)**, project 40728674, implements monthly selection, HRP weighting, the HAR forecast, the exposure band and closing orders in one algorithm. Point-in-time constituents and filing dates guard against selecting companies on information from a later index or report. The price-history check rejects an execution-day bar in a signal. Missing accounting inputs get a neutral within-sector rank. F5 can use measured volatility when a valid forecast is unavailable. These details matter because a strategy can appear to trade sensibly while accidentally using information from after the order decision. F3’s baseline code was delivered separately as QuantConnect project 40528275. In the original implementation the monthly selection reads accounting data only for stocks in the candidate pools. Between rebalances the risk calculation works on existing holdings, so scaling the portfolio does not require ranking the universe again. Each run records its portfolio and fees. Both algorithms size closing orders from information available at the previous close.

We compared the final program’s exported dates, daily account returns and daily stock exposure with the research engine for the two continuous S&P 500 runs, the three course out-of-sample runs and the two stress runs. All three series matched at the precision of the exports in **seven runs covering 4,883 run-days**. Some dates occur in both a continuous run and a shorter one. The historical 2000–2009 and separate 2015–2019 results come from the F5 research engine. This comparison checks implementation fidelity and leaves questions about future investment performance to independent data. As a separate order-level check, the F3 delivery reproduced the research engine’s 8,856 orders across eight backtests by symbol, time, quantity and fill price.

### 7.4 Live paper trading with F2

The course asks for at least one week of paper trading. Our account was deployed on QuantConnect paper trading on 3 December 2026, two days before F3 was chosen, so it runs the earlier version F2 (F1 with the credit-spread switch), and the team decided to leave it on F2 for the week (project `R8 F2 Paper`, 40430674; USD 10 million of virtual money). The week ends at the close of 11 December. This section records the account up to 5 December.

On 4 December at 10:00 the strategy built its book from the signals of 30 November. The switch was off, and the volatility cap set the stock exposure at 19.10%. The 15 names and their weights were the same as in a calculation we had made before the deployment. The strategy submitted 16 market-on-close orders, 15 stocks and BIL, and all 16 filled in full at the close. Fees were USD 9,894.65, which is 10 basis points of the USD 9,894,652.05 traded. At the end of the day the account held 19.01% in stocks, 80.03% in BIL and 0.96% in cash.

These fills verify the implementation up to the first close. They let us check the names chosen, actual equity exposure and fees against what the written rule called for. The first day also showed one difference from a backtest. The paper broker filled the closing orders at the price of the one-minute bar ending at 15:59, the last bar it had when the clock reached 16:00. A backtest fills at the official close. Against the bar ending at 16:00 the fills were 0.05% higher, weighted by position, so paper results and backtest results will differ by small amounts of this kind.

The available account record covers the first trading day. The full-week F2 benchmark comparison and the blind course window remain outstanding.

F2’s first closing fills test a shared execution convention. All F5 return and risk figures in this report are backtests.

## 8. Parameters and overfitting control

### 8.1 Origins of the parameters

**Table 15. Origin of the parameters, by how they were set**

| How it was set | Parameters |
|---|---|
| Fixed in the first protocol, before any backtest | Universe of S&P 500 constituents; 63-day dollar-volume window; composite weights 0.50 / 0.25 / 0.25; 20% cap per name; 21-day volatility window; 0.10 threshold between rebalances; monthly rebalancing |
| Passed a screen written in advance | Gross profitability and low accruals, the two of 18 literature factors that passed |
| Inherited from F1, where they were set on in-sample data in early rounds | 15 names (chosen from 15, 20, 25 and 30); a pool of 50 candidates for 15 names; the keep range of twice the holdings; sizing by dollar volume; the 15% volatility target |
| Written in the Round 9 protocol before the backtests | Sector budget by dollar volume; slots by largest remainder, at least one per sector; a sector's pool = slots × 10 ÷ 3 |
| Chosen by the team in Round 9 with results on the table | Five sectors and not all eleven; 15 names and not 20 in the sector versions (Sections 3.3 and 4.4) |

The two lookbacks serve different decisions. We give trading activity roughly a quarter (63 trading days) to establish which companies draw sustained attention. A single earnings announcement can dominate a few days of trading. It should carry less weight in a decision about who belongs in next month’s portfolio. Exposure needs to react more quickly when stocks begin to move together, so the volatility estimate looks back about one month (21 trading days). A large shock enters the calculation immediately and stays in it as the market first recovers, as Figure 3 shows.

The 20% ceiling is three times the weight of one equally sized holding in a 15-stock book. It allows leaders to matter while limiting how much one company can cost the book. The 10-percentage-point trading band deals with a different problem. Moving ten cents of each account dollar from stocks to bills trades about twenty cents across the sale and purchase together, costing roughly two basis points at the assumed fee. A small change in estimated risk would otherwise require resizing every name and trading the bill fund. On the scheduled monthly rebalance we reset exposure even for a small difference, because we are already trading the book.

The 15% volatility target expresses how much risk we are willing to carry. In the original F1 comparison, raising the target from 10% to 20% moved maximum drawdown from 13.8% to 21.9%. The choice affects what an investor has to sit through, even when nearby settings produce similar Sharpe ratios. These tests used the older pooled portfolio.

**Sizing the same names in different ways.** The geometric mean gives attention and HRP equal proportional influence. Doubling either input changes the unnormalized weight by the same factor. This was a team judgment that a large position should have both sustained trading interest and diversification value. Pure HRP concentrated about 68% in five defensive names at the end of 2019. It earned a 1.16 design-period Sharpe but just 0.75 in 2020–2026, against F3’s 1.07. Blending preserved a meaningful stake in the leaders while limiting exposure to groups that moved together.

**Table 15a. Tests isolating the two F5 sizing decisions, 2010–2019**

| Position sizing | Portfolio risk rule | Annual return | Sharpe | Max drawdown |
|---|---|---:|---:|---:|
| Dollar volume (F3) | Last 21 days | 14.37% | 1.07 | 17.1% |
| Blended HRP and attention | Last 21 days | 13.83% | 1.13 | 13.7% |
| Dollar volume | HAR forecast alone | 14.13% | 1.00 | 19.3% |
| Blended HRP and attention | HAR forecast alone | 14.09% | 1.10 | 16.1% |
| Blended HRP and attention (F5) | Higher of forecast and last 21 days | 13.44% | 1.12 | 13.6% |

*Source: continuous QuantConnect backtests of the common sector-selection rule, with only the stated sizing rules changed. Returns are annualized after simulated trading costs.*

Changing the stock weights alone reduced the design-period drawdown from 17.1% to 13.7%, close to the final 13.6%. Replacing the original cap with the forecast alone while keeping dollar-volume weights increased drawdown to 19.3%. The two ideas addressed different risks and the evidence for them was different. A forecast could add caution in a quiet market, but Section 5.1 shows why the team retained the measured-volatility warning during a crash.

### 8.2 How we tried to avoid fooling ourselves

1. **Rules before runs.** For each round we wrote a protocol listing the candidates and what would be reported, and only then submitted backtests. Changes were appended as dated amendments that state what had already been seen.
2. **One design period.** The sector step was designed on 2010–2019, the period our professor allowed for training. The 20-name sector versions were tested first. We added the 15-name comparison in a dated amendment after seeing the initial design-period results. All eight combinations had been defined before they were run on 2020–2026, and the sector rules remained fixed afterwards. We chose among them with both periods on the table, which is why we call 2020–2026 a reference.
3. **Every attempt logged.** We recorded the strategy version, test period and QuantConnect identifier for each run, including failed attempts.
4. **Same data for every comparison.** The platform revised some price and fundamental data during the project, so we ran the original F1 and F3 comparisons together on one day. For F5, we checked the final implementation against the research engine day by day (Section 7.3).
5. **Differences reported with intervals.** Sharpe-ratio differences carry 95% intervals from a paired circular block bootstrap of daily returns with 21-day blocks and 5,000 draws (Künsch, 1989; Politis and Romano, 1994; Ledoit and Wolf, 2008). Sharpe ratios are estimated with considerable error (Lo, 2002), and trying many versions raises the bar for any single one (White, 2000; Harvey, Liu and Zhu, 2016; Bailey, Borwein, López de Prado and Zhu, 2016).

**Table 16. Sharpe-ratio differences with 95% intervals**

| Comparison | 2010–2019 | 2010–2014 | 2015–2019 | 2020–2026 (reference) |
|---|---|---|---|---|
| F3 minus F1 | +0.12 [−0.13, +0.38] | +0.30 [−0.04, +0.64] | −0.06 [−0.45, +0.32] | +0.16 [−0.17, +0.48] |
| F3 minus SPY | +0.17 [−0.15, +0.48] | +0.19 [−0.29, +0.65] | +0.16 [−0.28, +0.57] | +0.44 [−0.07, +0.89] |
| F1 minus SPY | +0.05 [−0.26, +0.36] | −0.11 [−0.57, +0.33] | +0.22 [−0.21, +0.66] | +0.28 [−0.31, +0.79] |
| Five sectors minus eleven sectors (15 names, dollar-volume sizing) | +0.09 [−0.17, +0.35] | +0.19 [−0.15, +0.53] | −0.01 [−0.41, +0.38] | +0.47 [+0.17, +0.76] |
| 15 names minus 20 names (five sectors, dollar-volume sizing) | +0.01 [−0.09, +0.11] | −0.02 [−0.14, +0.08] | +0.05 [−0.10, +0.22] | +0.17 [−0.04, +0.37] |
| Three-indicator sizing minus dollar-volume sizing (five sectors, 15 names) | −0.05 [−0.14, +0.03] | −0.07 [−0.21, +0.06] | −0.03 [−0.13, +0.07] | −0.07 [−0.19, +0.04] |

*Source: daily returns of the QuantConnect backtests of 5 December 2026 (project 40439778). An interval that includes zero means the two versions cannot be told apart.*

Of the 24 intervals in Table 16, one excludes zero: five sectors against eleven in 2020–2026. Every other comparison, including F3 against F1 and F3 against SPY in the design period, is inside the noise. We therefore make no claim that F3 has a higher Sharpe ratio than F1. The claims we do make are about the book: which sectors it holds, how concentrated it is, and how it behaved in the falls of Section 5.

For F5 we repeated the paired comparison with 21-session blocks and 2,000 draws. The design-period Sharpe difference versus F3 was +0.049 (95% interval −0.120 to +0.217). In 2020–2026 it was −0.135 (−0.385 to +0.132). Against SPY the corresponding estimates were +0.22 (−0.09 to +0.48) and +0.30 (−0.16 to +0.72). Each interval includes zero. The observed reduction in concentration and drawdown is a firmer basis for the choice than a claim of superior risk-adjusted returns.

## 9. Conclusion

Giving each sector a budget changed which businesses we owned. F5 then changed how much money those businesses received and when the portfolio returned to stocks after a selloff. In December 2019 the six technology slots that took 39.5% in F3 received 23.7% in F5. In the design decade F5 earned roughly the benchmark return with a shallower worst loss. From 2020 it still beat SPY but gave up nearly five points of annual return to F3. Reweighting the leaders was costly precisely when they kept leading.

A volatility rule can soften a sudden crash and miss the rebound, or leave enough stock exposure to lose money through a quieter decline. The OOS B course window showed the latter. The hedge experiments exposed another limit: waiting for earnings can miss a fast crisis, while acting on prices alone can sell short into a recovery. We chose a long-only strategy whose two sizing decisions can be observed every month. Their value in a genuinely new market remains an open test.

## Team roles

| Member | Main contributions |
|---|---|
| Haici Song | Long-only strategy design and sector selection, implementation and backtests, robustness and overfitting research, and report lead. |
| Zhengyue Guo | HRP and HAR models, risk controls and re-entry, verification of results and final code, and report and presentation preparation. |
| Ethan Cheng | Risk-management review, short and hedge designs, panic and earnings-regime tests, and presentation support. |
| Advait Bhaskar Pandit | Literature collection and formatting, indicator and parameter reasoning, and support for the test program. |

## Statement on the use of AI tools

We used AI assistants (large language models) in three parts of this project: to discuss ideas for the strategy design, to help write and debug the backtest code, and to assist with the final round of improvement tests and with drafting. The research direction, the key design choices and the final decisions were made by the team. Code, results and text produced with AI assistance were reviewed by team members before use.

## References

- Amihud, Y. (2002). Illiquidity and stock returns: cross-section and time-series effects. *Journal of Financial Markets*, 5(1), 31–56. https://doi.org/10.1016/S1386-4181(01)00024-6
- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2019). Quality minus junk. *Review of Accounting Studies*, 24(1), 34–112. https://doi.org/10.1007/s11142-018-9470-2
- Bailey, D., Borwein, J., López de Prado, M., & Zhu, Q. J. (2016). The probability of backtest overfitting. *The Journal of Computational Finance*. https://doi.org/10.21314/JCF.2016.322
- Barber, B. M., & Odean, T. (2008). All that glitters: the effect of attention and news on the buying behavior of individual and institutional investors. *Review of Financial Studies*, 21(2), 785–818. https://doi.org/10.1093/rfs/hhm079
- Barroso, P., & Santa-Clara, P. (2015). Momentum has its moments. *Journal of Financial Economics*, 116(1), 111–120. https://doi.org/10.1016/j.jfineco.2014.11.010
- Beber, A., Brandt, M. W., & Kavajecz, K. A. (2011). What does equity sector orderflow tell us about the economy? *Review of Financial Studies*, 24(11), 3688–3730. https://doi.org/10.1093/rfs/hhr067
- Bessembinder, H. (2018). Do stocks outperform Treasury bills? *Journal of Financial Economics*, 129(3), 440–457. https://doi.org/10.1016/j.jfineco.2018.06.004
- Brennan, M. J., Chordia, T., & Subrahmanyam, A. (1998). Alternative factor specifications, security characteristics, and the cross-section of expected stock returns. *Journal of Financial Economics*, 49(3), 345–373. https://doi.org/10.1016/S0304-405X(98)00028-2
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). On the performance of volatility-managed portfolios. *Journal of Financial Economics*, 138(1), 95–117. https://doi.org/10.1016/j.jfineco.2020.04.015

- Corsi, F. (2009). A simple approximate long-memory model of realized volatility. *Journal of Financial Econometrics*, 7(2), 174–196. https://doi.org/10.1093/jjfinec/nbp001
- Ehsani, S., Harvey, C. R., & Li, F. (2023). Is sector neutrality in factor investing a mistake? *Financial Analysts Journal*, 79(3), 95–117. https://doi.org/10.1080/0015198X.2023.2196931
- Engle, R. F. (1982). Autoregressive conditional heteroscedasticity with estimates of the variance of United Kingdom inflation. *Econometrica*, 50(4), 987–1007. https://doi.org/10.2307/1912773
- Fama, E. F., & French, K. R. (2015). A five-factor asset pricing model. *Journal of Financial Economics*, 116(1), 1–22. https://doi.org/10.1016/j.jfineco.2014.10.010
- French, K. R., Schwert, G. W., & Stambaugh, R. F. (1987). Expected stock returns and volatility. *Journal of Financial Economics*, 19(1), 3–29. https://doi.org/10.1016/0304-405X(87)90026-2
- Gervais, S., Kaniel, R., & Mingelgrin, D. H. (2001). The high-volume return premium. *The Journal of Finance*, 56(3), 877–919. https://doi.org/10.1111/0022-1082.00349
- Griffin, J. M., Nardari, F., & Stulz, R. M. (2007). Do investors trade more when stocks have performed well? Evidence from 46 countries. *Review of Financial Studies*, 20(3), 905–951. https://doi.org/10.1093/rfs/hhl019
- Han, Y., Huang, D., Huang, D., & Zhou, G. (2022). Expected return, volume, and mispricing. *Journal of Financial Economics*, 143(3), 1295–1315. https://doi.org/10.1016/j.jfineco.2021.05.014
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & Van Hemert, O. (2018). The impact of volatility targeting. *The Journal of Portfolio Management*, 45(1), 14–33. https://doi.org/10.3905/jpm.2018.45.1.014
- Harvey, C. R., Liu, Y., & Zhu, H. (2016). … and the cross-section of expected returns. *Review of Financial Studies*, 29(1), 5–68. https://doi.org/10.1093/rfs/hhv059
- Hou, K., Xue, C., & Zhang, L. (2020). Replicating anomalies. *The Review of Financial Studies*, 33(5), 2019–2133. https://doi.org/10.1093/rfs/hhy131
- Kacperczyk, M., Sialm, C., & Zheng, L. (2005). On the industry concentration of actively managed equity mutual funds. *The Journal of Finance*, 60(4), 1983–2011. https://doi.org/10.1111/j.1540-6261.2005.00785.x
- Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *The Annals of Statistics*, 17(3), 1217–1241. https://doi.org/10.1214/aos/1176347265
- Ledoit, O., & Wolf, M. (2008). Robust performance hypothesis testing with the Sharpe ratio. *Journal of Empirical Finance*, 15(5), 850–859. https://doi.org/10.1016/j.jempfin.2008.03.002
- Lee, C. M. C., & Swaminathan, B. (2000). Price momentum and trading volume. *The Journal of Finance*, 55(5), 2017–2069. https://doi.org/10.1111/0022-1082.00280
- Liu, F., Tang, X., & Zhou, G. (2019). Volatility-managed portfolio: does it really work? *The Journal of Portfolio Management*, 46(1), 38–51. https://doi.org/10.3905/jpm.2019.1.107
- Lo, A. W. (2002). The statistics of Sharpe ratios. *Financial Analysts Journal*, 58(4), 36–52. https://doi.org/10.2469/faj.v58.n4.2453

- López de Prado, M. (2016). Building diversified portfolios that outperform out of sample. *The Journal of Portfolio Management*, 42(4), 59–69. https://doi.org/10.3905/jpm.2016.42.4.059
- McLean, R. D., & Pontiff, J. (2016). Does academic research destroy stock return predictability? *The Journal of Finance*, 71(1), 5–32. https://doi.org/10.1111/jofi.12365
- Medhat, M., & Schmeling, M. (2022). Short-term momentum. *The Review of Financial Studies*, 35(3), 1480–1526. https://doi.org/10.1093/rfs/hhab055
- Moreira, A., & Muir, T. (2017). Volatility-managed portfolios. *The Journal of Finance*, 72(4), 1611–1644. https://doi.org/10.1111/jofi.12513
- Morningstar (2019). *Morningstar Global Equity Classification Structure*. Morningstar, Inc., July 2019. https://advisor.morningstar.com/Enterprise/VTC/MorningstarGlobalEquityClassStructure2019v3.pdf
- Novy-Marx, R. (2013). The other side of value: the gross profitability premium. *Journal of Financial Economics*, 108(1), 1–28. https://doi.org/10.1016/j.jfineco.2013.01.003
- Novy-Marx, R., & Velikov, M. (2016). A taxonomy of anomalies and their trading costs. *Review of Financial Studies*, 29(1), 104–147. https://doi.org/10.1093/rfs/hhv063
- Politis, D. N., & Romano, J. P. (1994). The stationary bootstrap. *Journal of the American Statistical Association*, 89(428), 1303–1313. https://doi.org/10.1080/01621459.1994.10476870
- Sloan, R. G. (1996). Do stock prices fully reflect information in accruals and cash flows about future earnings? *The Accounting Review*, 71(3), 289–315. https://doi.org/10.2308/tar-9608042309
- Statman, M., Thorley, S., & Vorkink, K. (2006). Investor overconfidence and trading volume. *Review of Financial Studies*, 19(4), 1531–1565. https://doi.org/10.1093/rfs/hhj032
- White, H. (2000). A reality check for data snooping. *Econometrica*, 68(5), 1097–1126. https://doi.org/10.1111/1468-0262.00152

## Appendix A. Supporting analysis
### A.1 Calendar years (Section 3.4)

Section 3.4 discusses the annual returns plotted in Figure 4.

![Figure 4. Calendar-year returns of SPY, F1, F3 and F5.](figures/f5_yearly.png)

**Figure 4. Calendar-year returns of SPY, F1, F3 and F5, 2010–2026.** Years are cut from the two continuous backtests; 2026 ends on 3 December.

*Source: annual returns compounded from the continuous QuantConnect backtests in Tables 4 and 5.*

### A.2 Dollar volume by sector (Section 4.1)

Table 17 gives the numbers behind Figure 2.

**Table 17. Dollar-volume shares of the five sectors and the split of the F3 sector budget**

| Period | Technology | Communication services | Healthcare | Consumer defensive | Utilities | Five sectors together | F3 budget: technology + communication | F3 budget: three defensive sectors |
|---|---|---|---|---|---|---|---|---|
| 2010–2013 | 22.1% | 6.3% | 10.4% | 6.9% | 2.7% | 48.3% | 59% | 41% |
| 2014–2017 | 16.3% | 9.8% | 13.6% | 7.2% | 2.9% | 49.8% | 52% | 48% |
| 2018–2021 | 22.3% | 10.5% | 11.4% | 5.8% | 2.6% | 52.7% | 62% | 38% |
| 2022–2026 | 33.3% | 8.8% | 9.0% | 4.7% | 2.2% | 57.9% | 72% | 28% |
| 2026 only | 42.2% | 9.1% | 7.4% | 3.8% | 2.1% | 64.6% | 79% | 21% |

*Source: monthly sector dollar-volume shares recorded by the QuantConnect backtests of 5 December 2026 (project 40439778), averages of the monthly values. Sector labels are today's Morningstar classification applied to all history.*

### A.3 Distance from the index

**Table 18. Distance from SPY: F3, F1 and the eleven-sector version**

| Version | Period | Daily correlation with SPY | Beta | Tracking error | Sector gap | Stock gap | Annualised return minus SPY (pp) | Calendar years above SPY |
|---|---|---|---|---|---|---|---|---|
| F3 | 2010–2019 | 0.86 | 0.75 | 7.6% | 47.8% | 82.0% | +0.9 | 5 of 10 |
| F1 | 2010–2019 | 0.86 | 0.84 | 7.8% | 42.7% | 79.0% | +0.6 | 6 of 10 |
| Eleven sectors, 15 names | 2010–2019 | 0.90 | 0.82 | 6.5% | 9.4% | 81.8% | +0.1 | 5 of 10 |
| F3 | 2020–2026 | 0.78 | 0.62 | 12.5% | 39.7% | 72.0% | +6.1 | 6 of 7 |
| F1 | 2020–2026 | 0.75 | 0.62 | 13.5% | 45.6% | 66.4% | +3.6 | 4 of 7 |
| Eleven sectors, 15 names | 2020–2026 | 0.79 | 0.63 | 12.3% | 10.3% | 71.3% | −2.7 | 2 of 7 |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026). Sector gap = half the sum of absolute differences between the version's sector weights and SPY's; stock gap = the same over all constituents; 0 means identical to the index and 100% means no overlap.*

### A.4 The volatility cap (Section 5.2)

**Table 19. F3 as run, the same book always fully invested (estimated), and SPY**

| Period | Series | Annualised return | Sharpe | Maximum drawdown | Annualised volatility |
|---|---|---|---|---|---|
| 2010–2019 | F3 as run | 14.4% | 1.07 | 17.1% | 12.9% |
| 2010–2019 | Same book, always fully invested (estimated) | 15.5% | 1.00 | 25.9% | 15.1% |
| 2010–2019 | SPY | 13.5% | 0.90 | 19.3% | 14.7% |
| 2020–2026 | F3 as run | 20.4% | 1.07 | 20.2% | 16.1% |
| 2020–2026 | Same book, always fully invested (estimated) | 26.4% | 0.90 | 35.7% | 27.2% |
| 2020–2026 | SPY | 14.4% | 0.63 | 33.7% | 20.1% |

*Source: as Table 10. The fully invested series holds the estimated stock-book return at 100% every day; turnover and fees are left as in the backtest. Sharpe over the BIL return.*

**Table 20. Why the cap has worked harder since 2020**

|  | 2010–2019 | 2020–2026 |
|---|---|---|
| Average stock exposure | 92.2% | 71.9% |
| Days with exposure of 95% or more | 69.3% | 24.4% |
| Days with exposure below 70% | 11.2% | 45.3% |
| Volatility of the F3 stock book, annualised (estimated) | 15.1% | 27.2% |
| Volatility of SPY, annualised | 14.7% | 20.1% |
| Volatility of F3 as run, annualised | 12.9% | 16.1% |
| Years in which the book's volatility was above 15% | 5 of 10 | 7 of 7 |
| Technology and communication services, share of the stock book | 56.2% | 70.5% |
| Seven large technology stocks, share of the stock book | 40.3% | 52.9% |
| Years F3 above SPY | 5 of 10 | 6 of 7 |

*Source: as Table 10; monthly target holdings of the same backtests. Volatility = standard deviation of daily returns × √252.*

![Figure 5. The volatility cap in 2020.](../final_report_f3/figures/cap_covid.png)

**Figure 5. The volatility cap in 2020.** (a) Value of SPY and F3, 2 January 2020 = 100. (b) Volatility of the F3 stock book over the past 21 trading days, annualised, estimated from the daily returns of the backtest; the dashed line is the 15% target. (c) Stock exposure of F3 at the close. Dotted vertical lines mark SPY's closing high on 19 February and its closing low on 23 March. The figure uses the continuous backtest that starts on 2 January 2020, not the stand-alone course window of Section 3.1.

*Source: QuantConnect native backtest (project 40439778, run 5 December 2026). The rule itself looks at the past 21 days of the book held on the day (Section 2.4), so panel (b) approximates what the rule saw.*

### A.5 Concentration and risk measures (Section 5.3)

The figure tracks the concentration of the seven large technology stocks before and after the volatility cap.

![Figure 6. Weight of the seven large technology stocks, 2010–2026.](../final_report_f3/figures/concentration.png)

**Figure 6. Weight of the seven large technology stocks, 2010–2026.** (a) Share of the stock book at each monthly rebalance. (b) Share of the account, after the volatility cap. The dashed vertical line separates the two backtests.

*Source: as Table 11; SPY weights from the engine's monthly record.*
