# Dollar Volume, Quality and Sector Balance

## A long-only U.S. large-cap strategy with risk-based sizing

**Math 585 Final Project Research Report**

Team 5: Advait Bhaskar Pandit, Ethan Cheng, Haici Song, Zhengyue Guo

Duke University

December 9, 2026

## Executive summary

Our strategy selects 15 stocks from five sectors of the S&P 500. Our premise is that companies that attract sustained investor attention may continue to lead the market. Each month we measure that attention by the average dollar value of shares traded each day over the past quarter. Heavy trading can accompany a selloff as easily as a rally, so we also look at how profitably each company uses its assets and how much of its earnings comes through as operating cash flow. We call this strategy F5.

We reserve places across five sectors and rank companies against their sector peers. Think of a profitable healthcare company in a month dominated by technology trading. In a single market-wide ranking, the company could miss the portfolio even if it stood out among healthcare firms. A healthcare slot gives it a chance to qualify on its own merits, while the most heavily traded sectors can still earn more places.

Getting the mix of companies right still leaves two decisions about money. If several holdings tend to fall together, giving each a large weight makes the portfolio sensitive to the same shock. F5 blends weights based on trading activity with weights based on volatility and correlation. A broad selloff can move even a diversified stock portfolio, so each day we use the higher of measured and forecast portfolio volatility to decide how much to keep in stocks and how much to hold in Treasury bills.

In the 2010–2019 design period, F5 earned 13.44% annually, close to the 13.46% earned by SPY, our S&P 500 benchmark. Its largest peak-to-trough loss was 13.6%, versus 19.3% for SPY. The later rally showed what that protection could cost. From 2020 through December 3, 2026, F5 beat SPY but trailed the same stock selections with dollar-volume weights and the original volatility cap by 4.76 percentage points a year as the largest holdings continued to lead. We had seen post-2020 returns when choosing the sectors, and the COVID selloff informed the final volatility rule. Those comparisons show how the strategy behaved in markets that shaped its design. When the course later disclosed a nine-month test window, we ran the final code once. F5 gained 22.3% versus 13.8% for SPY. The dates were withheld, although the months fell within the longer reference period. A separate paper account using the pooled selection and a credit-spread rule lost 0.56% through noon on 9 December (Section 7.4).

## 1. Why apply the selection rule within sectors?

Our strategy gives each of the five sectors a place in the portfolio because market leadership can be narrow and difficult to identify in advance. Bessembinder (2018) finds that a small fraction of listed U.S. companies accounted for most of the net wealth created by U.S. stocks since 1926. That finding motivated our search for leaders. Dollar volume tells us which companies investors are trading heavily today, while comparisons within each sector give a company outside the busiest industry a chance to qualify.

We screened 18 factors from the literature under rules specified before the test. Two passed. Gross profitability measures gross profit relative to assets (Novy-Marx, 2013). Low accruals favor companies whose operating cash flow supports reported earnings (Sloan, 1996). In F5, trading activity gets half the selection score because attention is the starting point. The two accounting measures share the other half because they answer different questions about the business attracting that attention.

To see why the ranking pool matters, take the 50 most heavily traded S&P 500 stocks, rank them together on those three criteria, and hold 15 weighted by dollar volume. In the 2010–2019 backtest, seven large technology stocks accounted for 51.7% of that stock portfolio on average. Healthcare received 2.8%, consumer defensive received 2.0%, and utilities never entered. A quality screen could change which companies won, yet a sector with few companies in the pool had little chance of representation.

F5 gives technology, communication services, healthcare, consumer defensive and utilities at least one place each. Trading activity determines how the remaining places are distributed. This preserves room for market leaders while letting a utility compete against other utilities. To measure what the slots contribute, we compare ranking within sectors with ranking all candidates in a single pool. The tables call these comparisons “Sector slots” and “Single pool.” Both weight positions by dollar volume and cap exposure using trailing volatility. Comparing F5 with the sector portfolio holds the selected stocks fixed while changing the weights and the cap.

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
3. **Candidate pool.** In each sector the candidates are its most traded stocks: the number of slots × 10 ÷ 3, rounded up. This gives the quality score roughly three candidates to choose from per place.
4. **Selection.** Inside the pool, convert three variables to percentile ranks between 0 and 1: dollar volume; gross profitability (gross profit ÷ total assets); and low accruals, where accruals = (net income − operating cash flow) ÷ average total assets and a lower value ranks higher. A missing value is given 0.5. The composite score is 0.50 × dollar volume + 0.25 × gross profitability + 0.25 × low accruals. A stock held last month is kept while its score ranks within twice the sector's slots. Empty slots go to the highest-ranked stocks not yet held.
5. **Sizing.** Start with attention weights, which split each sector’s budget among its selected names by dollar volume with a 20% single-stock limit. Use the previous 252 daily returns to group the 15 names by correlation. Hierarchical risk parity (HRP) recursively divides those groups, assigning less to the side with greater variance (López de Prado, 2016). For each name take the square root of its attention weight times its HRP weight, normalize across the portfolio and reapply the 20% limit. The final sector weights can differ from the budgets that determined the slots.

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

*Source: month record of the sector-portfolio backtest on QuantConnect (project 40439778, run 5 December 2026).*

**From a share of trading to a number of names.** Technology accounted for 21.1% of trading in the S&P 500. Dividing by the 53.3% traded in the five eligible sectors gave it a 39.5% budget. That budget bought 5.93 of the 15 slots before rounding. First take the whole-number quotas and give each represented sector at least one name. In the order shown in Table 1, that gives 5, 2, 3, 1 and 1, leaving three slots. The largest remaining fractions belong to technology, communication services and consumer defensive. Each gets one additional name. Healthcare keeps its three, while utilities keeps its minimum of one. If the minimum ever puts the total above 15, the rule takes a slot back from the sector furthest above quota that can give one up and still keep a name.

The slots divide research opportunities and the budgets set the initial division of money. Communication services and healthcare each held three companies, although healthcare received more capital. The same distinction matters for a small sector. One utilities slot kept NextEra in the portfolio, while the sector’s 6.6% budget determined its weight under dollar-volume sizing. The other companies in the index still mattered to the calculation of market trading shares, even though only the five eligible sectors could receive capital.

**From a candidate to a position.** Six technology slots gave the quality screen 20 candidates. Applying the pool-to-holdings ratio separately left a one-slot sector with four candidates. Choosing only as many candidates as slots would give the quality score no influence. Opening every slot to the whole sector would weaken the original focus on the stocks investors trade most heavily. The composite score decides *which* stocks are held; dollar volume determines the starting weight before F5 blends in the estimate of risk. Apple ranked seventh of the 20 on the composite score and first in the whole index on dollar volume, so it was held and received the largest attention weight, 16.8% of the dollar-volume-weighted stock book. Qualcomm ranked third on the composite score and 36th in the index on dollar volume, and received a 1.8% attention weight. Apple’s rank of seventh would have missed the six places in a fresh portfolio. As an existing holding it could stay within the top twelve. All six incumbents met that condition, so no technology stock changed hands that month. The extra room matters when ranks near the cutoff swap places over small differences in the inputs. Selling and buying back the same company at a later rebalance would charge the account on both trades (Novy-Marx and Velikov, 2016).

In December 2019, a market-wide ranking put 54.0% of stock capital in technology and 3.2% in healthcare, all in Johnson & Johnson. Keeping dollar-volume sizing but reserving sector places raised healthcare to 23.1% and brought in UnitedHealth and Merck. It also gave NextEra a utilities place. Nine of the 15 holdings overlapped, and both accounts were essentially fully invested. The change in healthcare exposure came from who qualified.

**From the same names to different weights.** In F5, Apple went from a 16.8% attention weight to 7.4%, while Qualcomm went from 1.8% to 2.9%. The one utilities slot still belonged to NextEra, but its weight rose from 6.6% to 11.1%. The final weights across technology, communication services, healthcare, consumer defensive and utilities were 23.7%, 13.9%, 31.5%, 19.9% and 11.1%, respectively, before the daily cap. A sector can keep all its slots and receive less capital if several of its names carry the same risk.

### 2.4 The volatility cap

The cap asks how much the stocks we hold today would have moved together over the previous 21 trading days at their target weights. It combines their daily returns first, then measures the annualised volatility of those portfolio returns. Two sectors whose prices tend to move in different directions can therefore support more equity exposure than holdings that fall together. Measuring volatility on the stock book also matters after a large sale. A partly invested account can look quiet simply because much of its money is already in bills.

The second input is a heterogeneous autoregressive (HAR) volatility forecast (Corsi, 2009). Using the current stock weights, the model relates volatility over the following 21 sessions to volatility over the preceding 5, 21 and 63 sessions. A week responds to a fresh shock, a month reflects whether it has persisted, and a quarter gives a longer reference. The fit uses up to a year of daily stock returns and only training observations whose full forward window has already elapsed. We used these calendar horizons and the one-year history without fitting their lengths to the course windows. If a forecast is unavailable, the rule uses measured volatility.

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

The shared selection rule changes names slowly. The 2010–2019 backtest using sector slots and dollar-volume weights recorded 68 entries and 68 exits in ten years, and in 66 of the 119 month-to-month changes no name changed at all. In 2020–2026 there were 42 entries and 42 exits, with no change in 46 of 83 months. About half of the entries, 32 and 19, were stocks that had been held before and had left. The sector portfolio changes names more often than the pooled portfolio did (24 entries in 2010–2019), because a stock now competes inside its own sector's pool, which held between 4 and 37 stocks, and not inside one pool of 50.

### 2.6 Limits of the F5 trading rules

F5 holds long positions without leverage. The single-name cap limits a company’s target weight and the volatility cap sizes the whole portfolio. Neither rule imposes a stop-loss on an individual stock. Section 6 tests two other ways of reducing market exposure, a credit-spread switch and a short hedge. Both remained outside F5.

## 3. Results

*Table 3 compares F5 with SPY on the course windows. Tables 4 and 5 use continuous runs to test the effects of sector selection and position sizing. Both long periods were visible during research.*

### 3.1 Course windows and the blind test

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
| Blind · Mar 6–Dec 6, 2023 | +22.3% / +13.8% | +8.5 | +30.2% / +18.4% | +11.8 | 1.88 | 7.6% |

Table 3 uses the daily returns of each standalone F5 backtest. OOS denotes the course’s out-of-sample windows. The excess columns subtract SPY from F5, using unrounded returns. We annualize using 252 sessions. The course targets maximum drawdown below 10%, duration below four months, Sharpe of at least 0.6 and daily volatility below 1%. Duration counts consecutive sessions below a prior account high, using 21 sessions per month. Across training and the three designated OOS windows, F5 met 11 of the original 16 checks, compared with nine for the sector portfolio. F5 met the Sharpe and volatility guidelines in training, all four in A and C, and only the volatility guideline in B. Both stress-window returns cleared the separate −15% floor.

**Blind test, March 6–December 6, 2023.** The course released the dates on December 9, 2026. We ran the final F5 code once from cash with the same settings (QuantConnect project 40738046). Over 192 trading sessions F5 gained 8.5 percentage points more than SPY. It met all four risk guidelines: maximum drawdown of 7.6%, drawdown duration of 3.6 months, Sharpe of 1.88 against Treasury bills, and daily volatility of 0.74%. SPY’s corresponding figures were 10.0%, 4.0 months, 1.02 and 0.79%.

The cap initially kept about 63% in stocks, but F5 averaged 95.6% equity exposure over the window. The better drawdown therefore came with substantial participation in the market. In October F5 gained 0.7% while SPY lost 2.2%. F5 regained its July high on November 14, ahead of SPY on November 30, although it captured less of the November rally (+6.8% versus +9.1%). The withheld dates test the frozen rules and a fresh start. The team had already seen 2023 in the continuous reference run, which limits what this result establishes about performance in unfamiliar markets.

The two stress windows show the cost of protecting capital in a fall and holding too little during a recovery. F5 finished behind SPY in both. The second out-of-sample window, April–September 2022, poses a different question. Here F5 beat SPY by 7.3 percentage points over the period while losing 13.0% of the account. The relative gain came during a substantial absolute loss.

**Why F5 lost money in OOS B.** Heavy trading still sent eight of the 15 April slots to technology. Risk weighting brought its 52.3% starting budget down to 38.7% of the stock book. In the April-to-May rebalance interval, technology took 5.5 percentage points off the stock book and communication services another 2.8. All five sectors detracted. These contributions precede the exposure cap and fees. F5 averaged 46.6% in equities across the window. The cap responded to the size of recent moves, so a sequence of down days could still accumulate a loss. It also left less capital for the July rebound, when F5 gained 3.0% against 9.2% for SPY. Daily volatility stayed within the 1% target, even as the account spent 5.9 months below its prior high. Figure 3a shows the daily return and exposure paths.

Starting from cash also matters. F5 returned −1.9% over the standalone COVID course window and +0.6% over the same dates inside the continuous 2020–2026 run. For the sector portfolio those results were +1.9% and +5.3%. A fresh account has no incumbents and must wait for a usable constituent list. A continuing account can retain stocks that a fresh selection would pass over. The course scorecard consistently uses fresh starts.

### 3.2 The design period, 2010–2019

F5 earned 13.44% annually in the design decade, close to SPY’s 13.46%, with a maximum drawdown of 13.6% versus 19.3%. To see what the sizing decisions contributed, keep the same stock selections, weight them by dollar volume, and use only trailing volatility to set equity exposure. That comparison earned 14.37% a year but drew down 17.1%. Figure 1 shows when the portfolios diverged.

**Table 4. Design period, 2010–2019: F5, SPY and the two selection comparisons** (annualised return / Sharpe ratio / maximum drawdown)

| Strategy | 2010–2019 | 2010–2014 | 2015–2019 | Annualised volatility | Drawdown duration (months) | Average stock exposure |
|---|---|---|---|---|---|---|
| F5 | 13.4% / 1.12 / 13.6% | 14.7% / 1.25 / 11.0% | 12.2% / 0.99 / 13.6% | 11.5% | 8.2 | 93.3% |
| Sector slots | 14.4% / 1.07 / 17.1% | 15.2% / 1.17 / 11.4% | 13.6% / 0.98 / 17.1% | 12.9% | 13.5 | 92.2% |
| Single pool | 14.1% / 0.96 / 18.9% | 12.1% / 0.87 / 16.4% | 16.0% / 1.04 / 18.9% | 14.4% | 14.0 | 85.4% |
| SPY | 13.5% / 0.90 / 19.3% | 15.4% / 0.98 / 18.7% | 11.6% / 0.82 / 19.3% | 14.7% | 9.1 | 100% |
| Sharpe, Sector slots minus Single pool | +0.12 [−0.13, +0.38] | +0.30 [−0.04, +0.64] | −0.06 [−0.45, +0.32] |  |  |  |
| Sharpe, Sector slots minus SPY | +0.17 [−0.15, +0.48] | +0.19 [−0.29, +0.65] | +0.16 [−0.28, +0.57] |  |  |  |
| Sharpe, Single pool minus SPY | +0.05 [−0.26, +0.36] | −0.11 [−0.57, +0.33] | +0.22 [−0.21, +0.66] |  |  |  |

*Source: continuous QuantConnect runs starting January 4, 2010 with $10 million. F5 is from final project 40728674. The sector portfolio, the pooled portfolio and SPY are from the December 5 baseline comparison, project 40439778. Subperiods are slices of these runs.*

- **Reserving sector slots reduced concentration.** With dollar-volume weights and the same trailing-volatility rule, the sector portfolio held 92.2% in stocks on average, against 85.4% for the single pool. Yet its annualized volatility was lower, 12.9% against 14.4%. Spreading positions across sectors reduced the need to move into bills.
- **The return trade-off depended on who led the market.** Reserving sector slots raised annual return from 12.1% to 15.2% in 2010–2014. In 2015–2019 it lowered return from 16.0% to 13.6% as a few large technology companies led and the single pool allocated more to them (Section 5.3).
- **The holdings changed more clearly than the Sharpe ratio.** Reserving slots raised the observed Sharpe by 0.12, with a 95% interval from −0.13 to +0.38. The sector portfolio’s difference versus SPY was +0.17, with an interval from −0.15 to +0.48. Both intervals include zero (Section 8.2).

![Figure 1. Growth and drawdown of F5, SPY and the two selection comparisons.](figures/f5_equity_drawdown.png)

**Figure 1. Equity and drawdown of F5, SPY and the two selection comparisons.** The upper panels show the growth of USD 1 on a log scale in the design period and in 2020–2026. The lower panels show the drawdown from the running peak. Each period is a separate continuous backtest that starts flat.

*Source: daily closing values and daily returns of the continuous backtests identified in Tables 4 and 5.*

### 3.3 The years since 2020

We specified eight ways to allocate sector slots and capital using 2010–2019, then tested them from January 2, 2020 to December 3, 2026. We chose the five-sector rule after seeing both periods. Those later years show how the rule behaved when technology led, but our knowledge of that leadership limits what the result says about future returns.

**Table 5. Reference period, 2 January 2020 to 3 December 2026**

| Strategy | Period return | Annualised return | Sharpe | Max drawdown | Drawdown duration (months) | Worst day | Daily volatility | Average stock exposure |
|---|---|---|---|---|---|---|---|---|
| F5 | +173.5% | 15.7% | 0.93 | 19.5% | 17.0 | −4.4% (2020-06-11) | 0.86% | 79.9% |
| Sector slots | +261.3% | 20.4% | 1.07 | 20.2% | 16.5 | −4.4% (2020-06-11) | 1.01% | 71.9% |
| Single pool | +212.1% | 17.9% | 0.91 | 22.9% | 18.0 | −4.4% (2020-06-11) | 1.05% | 57.0% |
| SPY | +152.6% | 14.4% | 0.63 | 33.7% | 23.2 | −10.9% (2020-03-16) | 1.27% | 100% |

*Source: the same projects as Table 4. Each portfolio begins on January 2, 2020 and runs for 1,740 trading days.*

F5 earned 15.69% a year, 1.33 percentage points above SPY. With the same stock selections, dollar-volume weights and a cap based on trailing volatility, annual return was 20.45%. F5 actually held more stock on average (79.9% versus 71.9%). Giving less weight to the most heavily traded leaders left less capital exposed to their rally. F5 gave up 4.76 points of annual return for a 0.7-point reduction in maximum drawdown.

The market-wide pool provides a separate comparison. Holding the stock-weighting and cap rules fixed, reserving sector slots raised annual return from 17.9% to 20.4% and reduced maximum drawdown from 22.9% to 20.2%. The observed Sharpe improvement of 0.16 had a 95% interval from −0.17 to +0.48.

### 3.4 Year by year

The annual returns in Appendix A show why the choice of stock weights mattered. In 2023 and 2024, F5 gained 33.6% and 36.4%. The same sector selections with dollar-volume weights and the trailing cap gained 49.3% and 40.6%, while SPY gained 26.2% and 24.9%. F5 participated in both rallies, but smaller positions in the technology leaders limited its gains.

In the two falling calendar years, F5 lost 4.1% in 2018 and 15.4% in 2022. SPY lost 4.6% and 18.2%. The controls softened both losses while leaving the account exposed to a sustained equity decline.

## 4. Why it should work

*Dollar volume selects the candidates, allocates sector slots and supplies the starting stock weights. The accounting ranks determine which firms qualify. F5 also estimates how much extra risk a stock brings alongside the other holdings.*

### 4.1 Dollar volume does three jobs

Dollar volume is price times shares traded, which is market value times turnover. A ranking by dollar volume is therefore a ranking by size, tilted towards the stocks and sectors whose shares are trading fastest. It is observed every day, it is never revised, and it needs no forecast.

- **It defines the candidates.** In every sector the candidates are the most heavily traded stocks. They can be bought and sold at the close in size and at low cost, and they are the stocks investors are watching: individual investors are net buyers of stocks that catch their attention (Barber and Odean, 2008), and stocks with unusually high volume tend to rise over the following month (Gervais, Kaniel and Mingelgrin, 2001).
- **It sizes the sectors.** A sector's budget is its share of dollar volume, so sectors with a larger share of trading receive a larger initial budget and generally more stock slots. Trades measure activity on both sides of the market. Turnover is higher for many months after high returns (Statman, Thorley and Vorkink, 2006; Griffin, Nardari and Stulz, 2007), so the budget leans towards the sectors that have been rising. It is a slow form of trend following that needs no prediction. Order flow between sectors also carries information that prices have not fully reflected (Beber, Brandt and Kavajecz, 2011).
- **It sets the attention weight of each stock.** Inside a sector the more heavily traded of the selected stocks receives a larger attention weight before F5 blends it with HRP, up to the 20% cap. Among high-turnover stocks, last month's return tends to continue, most of all among the largest and most liquid stocks (Medhat and Schmeling, 2022).

**First limit: dollar volume does not tell a good company from a bad one.** Trading volume amplifies mispricing in both directions (Han, Huang, Huang and Zhou, 2022), and liquid, heavily traded stocks earn lower returns on average (Amihud, 2002; Brennan, Chordia and Subrahmanyam, 1998; Lee and Swaminathan, 2000). We do not claim that dollar volume earns a premium by itself. It gives the book its exposure to the current leaders, and a second signal has to say which of them are sound (Section 4.2).

**Second limit: dollar volume does not protect the book in a fall.** It is a 63-day average, so it lags, and a stock that is being sold heavily trades more, not less. During the Nvidia fall of November 2026 its share of the dollar-volume-weighted stock book went up from 15.0% to 19.0% between the 2 November and 1 December rebalances. The same holds for a whole sector. In our reference run on 2000–2009 the rule gave technology 76.9% of the sector budget in 2000, and the sector portfolio lost more than SPY when the bubble burst (Section 6.1). Protection has to come from the size of the position, which is the volatility cap's job.

Figure 2 shows where the budget has gone since 2010; Table 17 in Appendix A gives the numbers.

![Figure 2. The initial sector budget, February 2010 to December 2026.](figures/sector_budgets.png)

**Figure 2. The initial sector budget, February 2010 to December 2026.** Each sector's share of the five sectors' 63-day dollar volume on the monthly signal day. The bold line is the share of the three defensive sectors together.

*Source: monthly sector dollar-volume shares recorded by the QuantConnect backtests of 5 December 2026 (project 40439778). Sector labels are today's Morningstar classification applied to all history.*

The budget follows a long trend. Technology and communication services together traded 26.5% of all S&P 500 dollar volume in 2010 and 51.3% in 2026. Inside the sector portfolio, the three defensive sectors received 41% of the money in 2010–2013, 48% in 2014–2017, 38% in 2018–2021 and 28% in 2022–2026. The strategy went where the trading went, which is what the rule is meant to do.

We checked whether the budget moved toward defensive sectors during a market decline. Across 200 month-end observations, the correlation between SPY’s 63-day return and the change in the defensive share over the same period was +0.02. After the 21 month-ends when SPY had lost more than 5%, the defensive share rose by an average of 0.53 percentage points over the next three months. A shift that small, occurring after the decline, offers little protection.

### 4.2 Quality: which of the heavily traded stocks are sound

Novy-Marx (2013) shows that firms with high gross profit relative to assets earn higher subsequent returns, and profitability later became a factor in the five-factor model of Fama and French (2015). Sloan (1996) shows that the cash part of earnings is more persistent than the accrual part, and that firms whose earnings are mostly accruals subsequently underperform. One measure asks how much the business earns on its assets; the other asks whether those earnings arrive as cash. Asness, Frazzini and Pedersen (2019) group both under "quality". The two measures can disagree. A company may report high gross profit per dollar of assets while extending credit to customers and waiting longer to collect cash. Profitability would favour it. A large gap between net income and operating cash flow would temper its accruals rank. Ranking both within a sector also gives a utility a chance to earn a place against businesses with a similar asset base.

The effect to expect is small. Published anomalies lose more than half of their return after publication (McLean and Pontiff, 2016), most fail to replicate once micro-caps are removed (Hou, Xue and Zhang, 2020), and we select among the largest and most liquid stocks, where mispricing should be smallest. We use quality as a screen, not as the main source of return. Table 6 reports the information coefficient of each signal: the rank correlation, each month, between the signal and next month's return across the pool. The 50/25/25 split gives trading activity half the influence, and divides the other half between how profitably a company uses its assets and whether its earnings arrive in cash. The precise split is our judgment. Equal shares for the two accounting measures avoid declaring in advance that one kind of quality is twice as informative as the other. The factor literature motivates the measures. The team chose their weights. In the 2010–2019 test of the pooled portfolio’s pooled universe, equal thirds gave a Sharpe of 0.98 against 0.96 for 50/25/25. The 95% interval for the difference ran from −0.06 to +0.11. A set of weights calculated from the same decade’s signal correlations looked better on those years, but that exercise uses the same returns to set the weights and to judge them.

**Table 6. Average monthly information coefficient in the top-50 pool, 2010–2019** (t-statistic in brackets)

| Signal | 2010–2019 (120 months) | 2010–2014 (60 months) | 2015–2019 (60 months) |
|---|---|---|---|
| Dollar volume | +0.005 (+0.24) | −0.030 (−1.19) | +0.040 (+1.58) |
| Gross profitability | +0.025 (+1.35) | +0.002 (+0.08) | +0.047 (+2.24) |
| Low accruals | +0.035 (+2.18) | +0.030 (+1.32) | +0.040 (+1.74) |
| Composite score 0.50 / 0.25 / 0.25 | +0.021 | −0.011 | +0.053 |

*Source: read-only measurement job on QuantConnect for the market-wide pool, 120 months (project 40431537, 3 December 2026).*

The two quality signals have a small positive coefficient over the ten years, +0.025 and +0.035. Dollar volume has none on average (+0.005): it was negative in 2010–2014 and positive in 2015–2019. Dollar volume is an exposure whose reward depends on the period, and quality adds a small and steadier tilt. The coefficients were measured in the single pool and were not re-estimated inside F5’s sector pools.

The team also tested replacing the five sectors with groups inferred from stock correlations. Those versions earned design-period Sharpe ratios of 0.76–0.84 against 1.07 for the sector portfolio. A model that learned to rank the next month’s returns reached 0.92 and needed 24 monthly observations before it began making selections. A six-month backtest started from cash could therefore finish without exercising that model. We kept the business and trading measures for selection and used correlations where their economic meaning is clearer, to measure the risk of holding several stocks together.

### 4.3 Why these five sectors

F5 draws from five of the eleven Morningstar sectors: the two where trading and market leadership have concentrated, balanced by the three that are defensive and pay dividends.

- **Offence: technology and communication services.** These two sectors hold five of the seven large technology companies and a growing share of all trading.
- **Defence: healthcare, consumer defensive and utilities.** These three are exactly Morningstar's Defensive super sector, which Morningstar describes as the industries with betas below 1 (Morningstar, 2019). They are also the higher-yielding part of the five. On 2 December 2026 the index dividend yields of the State Street sector funds were 2.86% for utilities, 2.42% for consumer staples and 1.45% for health care, against 1.15% for SPY and 0.63% for technology.

Morningstar supplies the defensive group. We chose to pair it with technology and communication services. The accounting screen gives a further reason to draw a boundary. Loans are earning assets for a bank, and a rise in oil prices can lift gross profitability across energy producers. In either case, a high gross-profit-to-assets rank can have a different economic meaning than it does for a software company. These considerations leave several reasonable sector lists. We compared the five-sector and eleven-sector versions with post-2020 results already visible. Sector-neutral construction should not be expected to raise the Sharpe ratio of a long-only portfolio (Ehsani, Harvey and Li, 2023), and holding a few chosen industries is not a flaw in itself (Kacperczyk, Sialm and Zheng, 2005). Table 7 shows what the choice changes against the pooled portfolio and against the index.

**Table 7. Sector weights of SPY, the pooled and sector portfolios** (share of the stock book at the monthly rebalance, averages)

| Sector | Morningstar super sector | Share of S&P 500 dollar volume, 2010–2019 | SPY weight, 2010–2019 | Single pool, 2010–2019 | Sector slots, 2010–2019 | Single pool, 2020–2026 | Sector slots, 2020–2026 |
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

The pooled portfolio and the sector portfolio hold almost the same amount of technology and communication services: 58.7% against 56.2% of the book in 2010–2019. The difference is in the rest. The pooled portfolio put 36.4% of its book into sectors outside the five, mostly into a few very large stocks such as Amazon (9.7% on average) and Bank of America (7.6%), and held 4.9% in the three defensive sectors. The sector portfolio holds 43.8% there.

F5 uses the sector budgets to allocate places before adjusting individual stock weights. Across the design-period rebalances, technology’s final stock weight averaged 29.7% and healthcare’s 26.2%, against 39.0% and 24.1% under dollar-volume weighting. In the post-2020 period F5 averaged 39.8% in technology and 25.1% in healthcare. Technology remained the largest use of capital despite the reduction. Across the recorded 2010–2019 holding intervals, it contributed roughly 54 percentage points of arithmetic stock-book return. Consumer defensive and utilities together contributed about 36 points. These contributions use opening weights and exclude the cap, bills, fees and compounding.

### 4.4 How much room should stock selection have?

When we spread 15 holdings across all eleven sectors, an average of 7.8 sectors contained only one holding in 2010–2019. With fifteen places across five sectors, a busy sector can hold several companies and a smaller defensive sector still gets a place. Adding five more holdings gives a marginal candidate room to enter and reduces the consequence of any single pick. Earlier five-sector tests gave similar design-period Sharpe ratios for 15 and 20 holdings. We kept 15 as a choice about how much each selection should matter. The cost is a deliberate exposure to those five industries. A rally led by banks or energy can pass the portfolio by.

Table 8 holds the number of stocks and the sizing rule fixed so we can compare the two sector universes. Over 2010–2019 the five-sector portfolio earned 14.37% annually against 13.59% for eleven sectors, with Sharpe ratios of 1.07 and 0.98. Table 16 gives a 95% interval of −0.17 to +0.35 for the Sharpe difference. The return difference was larger after 2020, when technology led, but we had seen those years when we chose the five sectors. Our reason for the restriction is the room it gives stock selection and defensive businesses. These runs show the cost or benefit that accompanied that choice in two particular markets.

**Table 8. What changes when the same fifteen slots are spread across more sectors?**

| Period | Sector universe | Seven large technology stocks (% of stock book) | Annual return | Annual excess over SPY (pp) |
|---|---|---:|---:|---:|
| 2010–2019 | Five | 40.3% | 14.37% | +0.91 |
| 2010–2019 | Eleven | 36.8% | 13.59% | +0.13 |
| 2020–2026 | Five | 52.9% | 20.45% | +6.08 |
| 2020–2026 | Eleven | 53.2% | 11.63% | −2.74 |

The reference-period rows show why counting large technology stocks gives an incomplete picture of concentration. The two portfolios averaged almost the same weight in those seven companies, yet their annual returns differed by 8.82 percentage points. With fifteen slots, the sector rule also determines who can compete for the *rest* of the book. Table 18 shows where the eleven-sector alternative departed from SPY in the design period. Its sector gap was just 9.4%, alongside an 81.8% gap at the level of individual stocks. It resembled SPY in its industry mix while still carrying substantial company-specific risk. These are averages across months, so they do not identify which holdings earned the return difference.

Expanding from 15 names to 20 spreads the stock-specific risk further, while giving each selected company less influence. Their design-period Sharpe ratios were 1.07 and 1.06 respectively. We kept 15 for a concentrated portfolio with room for several sectors. The distinction between selecting and sizing also has a measurable consequence. Giving the quality ranks a second role in position sizing left every monthly stock list unchanged, but reduced the seven large technology stocks’ combined weight from 40.3% to 33.6% in the design decade. Annual return fell by 0.86 points. We kept quality at the selection stage so that a stock’s trading activity could still determine how much of its sector budget it received once admitted.

### 4.5 How different the portfolios are from the index

A strategy that selects inside every sector and weights the sectors like the market would be close to an index fund with extra costs. The sector portfolio is far from the index by every measure (Table 18, Appendix A). Its sector gap, half the sum of the absolute differences between its sector weights and SPY's, is 47.8% in 2010–2019 and 39.7% in 2020–2026, about five and four times that of the eleven-sector version (9.4% and 10.3%). Its beta to SPY is 0.75 and 0.62, and its tracking error is 7.6% and 12.5% a year. The sector portfolio is as far from the index as the pooled portfolio was, in a different direction: the pooled portfolio's distance came from a few very large stocks, and the sector portfolio's comes from holding five sectors and none of the other six.

F5’s beta to SPY was 0.69 in the design period and 0.57 in the later reference run. Its annualized tracking error, the standard deviation of daily returns relative to SPY scaled to a year, was 7.0% and 11.6%. Risk weighting reduced the size of common bets and still left a portfolio with material exposure to a different mix of companies than SPY.

## 5. Risk management

*The sector experiments show where concentration originates. F5 acts on it in two places, reducing weights on stocks with similar returns and reducing total equity when portfolio risk rises. The comparisons below separate the construction of the book from the exposure held through a selloff.*

### 5.1 The volatility cap in a crash and a slow decline

Volatility clusters, so recent volatility says something about volatility in the coming days (Engle, 1982; French, Schwert and Stambaugh, 1987), and scaling a position by its recent volatility is a standard way to use this (Barroso and Santa-Clara, 2015; Moreira and Muir, 2017; Harvey et al., 2018). Later studies find that the gain in Sharpe ratio is not reliable out of sample (Cederburg, O'Doherty, Wang and Yan, 2020; Liu, Tang and Zhou, 2019). We do not use the cap to raise the Sharpe ratio. We use it to bound the risk of a concentrated book.

F5 lost 14.4% through the COVID selloff and 15.4% over calendar 2022. The sector comparison averaged exactly 48.9% in equities in both episodes. Holding that average constant helps explain why the timing of exposure mattered.

**Table 9. Equity exposure and losses in the continuous backtests with F5 sizing and dollar-volume sizing**

| Continuous-run episode | Strategy return | SPY return | Average equity exposure | Starting exposure | Lowest exposure |
|---|---:|---:|---:|---:|---:|
| F5 · Feb 19–Mar 23, 2020 | −14.4% | −33.4% | 54.0% | 100.0% | 19.6% |
| Sector slots · Feb 19–Mar 23, 2020 | −14.3% | −33.4% | 48.9% | 98.7% | 24.0% |
| F5 · calendar 2022 | −15.4% | −18.2% | 59.0% | 77.5% | 45.9% |
| Sector slots · calendar 2022 | −16.9% | −18.2% | 48.9% | 61.8% | 31.9% |

The COVID row covers the February 19–March 23 selloff within the longer course stress window. Exposure is the share of account equity held in stocks at the close.

![Figure 3. Portfolio returns and stock exposure through the COVID crash and the 2022 decline.](figures/f5_two_selloffs.png)

**Figure 3. Portfolio returns and stock exposure through the COVID crash and the 2022 decline.** The top panels follow F5, the sector portfolio and SPY from the close before each episode. The bottom panels show the share invested in stocks for each strategy. The shaded band marks the COVID selloff in Table 9. Extending the left panels through June shows how long each strategy took to reinvest after prices turned. Both columns use the same vertical scales.

*Source: daily returns and closing stock exposures from the continuous backtests with F5 sizing and dollar-volume sizing in Table 5, with SPY on the same dates.*

- **The Covid crash, February and March 2020.** SPY lost 33.4% in 24 trading days; the sector portfolio lost 14.3% and the pooled portfolio 13.2%. The sector portfolio entered the episode with 98.7% in stocks and was at 24.0% by 20 March. The same episode shows the cost, because the cap is slow in both directions. The lowest exposure of the year, 15.2%, came on 1 April, after the market had turned, and from the close of 23 March to the close of 30 June SPY gained 38.9% and the sector portfolio 8.8%.
- **The bear market of 2022.** SPY lost 18.2% over the year; the sector portfolio lost 16.9% with an average stock exposure of 48.9%, and the pooled portfolio lost 19.4%. This is the case the cap handles least well. The cap still reacted to swings, but there was no single break like March 2020. For example, the sector portfolio had an average of 53.4% in stocks during September 2022. It lost 6.0% that month as SPY lost 9.2%. In October SPY rose 8.1%, but the sector portfolio gained only 2.7% with roughly the same average exposure. A succession of such months can leave the account underwater for a long time. The rule responds to the size of recent daily moves and has no signal for the direction of the next one.

**Why F5 kept measured volatility as a safeguard.** In the separate COVID course run, a version using only the HAR forecast suffered a 26.8% drawdown. On March 20, measured volatility in the final portfolio was 83% while HAR forecast only 9%. Using the higher figure held F5 near 20% in stocks. By April 1 the stock position was 16%, and it returned to about 95% on June 3. From the March 23 close to the end of July F5 gained 10.9% against 47.1% for SPY. The rule improved crash protection and made the team wait through the early recovery. The team added the safeguard after observing the forecast-only COVID loss.

![F5 and SPY in the second out-of-sample window](../final_f5/figures/oos_b_exposure.png)

**Figure 3a. F5 through the April–September 2022 course window.** Cumulative returns and the fraction of account equity in stocks come from the standalone F5 backtest. The July recovery and renewed September losses occurred with the same risk rule in force.

### 5.2 How the portfolios behaved in calm and volatile markets

How much did moving into bills cost in a rally? Table 10 compares the sector portfolio under its trailing-volatility cap with an estimate of the same holdings at full exposure. We infer the fully invested return from the daily account return and the prior close’s stock exposure. The estimate isolates the effect of moving money between stocks and bills.

**Table 10. The volatility cap in calm and volatile years** (calendar years 2010–2026; simple averages over the years of each group)

| Kind of year | Years | Average stock exposure | Sector slots, average yearly return | Same book, always fully invested (estimated) | Capped minus full exposure (pp) | SPY | Sector slots minus SPY (pp) | Years above SPY |
|---|---|---|---|---|---|---|---|---|
| SPY rose, SPY volatility below 15% | 9: 2012, 2013, 2014, 2016, 2017, 2019, 2021, 2023, 2024 | 92.0% | +28.1% | +33.7% | −5.6 | +22.9% | +5.2 | 6 of 9 |
| SPY rose, SPY volatility 15% or more | 6: 2010, 2011, 2015, 2020, 2025, 2026 | 78.0% | +12.1% | +18.1% | −6.0 | +10.6% | +1.5 | 4 of 6 |
| SPY fell | 2: 2018, 2022 | 64.5% | −11.3% | −19.7% | +8.5 | −11.4% | +0.1 | 1 of 2 |

*Source: daily returns and daily stock exposure of the dollar-volume-weighted sector backtests on QuantConnect (project 40439778, run 5 December 2026). A year is calm when the annualised volatility of SPY's daily returns in that year is below 15%, the target of the cap. Estimated daily return of the stock book = (the sector portfolio return − (1 − stock exposure at the previous close) × BIL return) ÷ stock exposure at the previous close.*

- **Calm rallies.** In the nine rising years when SPY volatility stayed below 15%, the comparison portfolio averaged 92.0% in equities and returned 28.1% a year, against 22.9% for SPY.
- **Volatile rallies.** In the six rising years with SPY volatility of at least 15%, average exposure fell to 78.0%. The account gained 12.1% a year against an estimated 18.1% at full exposure.
- **Falling markets.** Across the two falling years, the cap held average exposure to 64.5% and reduced the average loss from an estimated 19.7% fully invested to 11.3%. SPY lost 11.4% on average.

The sector comparison quantifies the cost of waiting for volatility to fall. In the design period the cap reduced annual return from an estimated 15.5% at full exposure to 14.4%, while reducing maximum drawdown from an estimated 25.9% to 17.1%. In the later period the gap in annual return grew to about six percentage points (Table 19).

The cap has worked much harder since 2020. The sector portfolio was fully invested, with an exposure of 95% or more, on 69.3% of trading days in 2010–2019 and on 24.4% in 2020–2026. The market was more volatile in the second period, and the book more so: its estimated volatility went from 15.1% to 27.2%, as technology and communication services grew from 56.2% of the book to 70.5%. This is not underperformance against the index: the sector portfolio finished ahead of SPY in six of the seven years since 2020. What the cap gives up is part of the rise of the sector portfolio's own book. In 2023 the book rose by an estimated 66.3% and the sector portfolio by 49.3%. Appendix A.4 gives the estimates and shows the measured volatility, exposure and account value through the 2020 recovery.

Applying the same calendar-year grouping to F5 gives average returns of +24.3%, +9.4%, −9.8% in calm rising, volatile rising and falling years, respectively. The sample contains only two falling years. These are arithmetic averages across the years in each group, including partial 2026, and the grouping uses volatility known at year end. It describes the outcome after the fact.

### 5.3 Concentration

F5 reserves sector slots because ranking every company in one pool can leave little room for defensive holdings. Table 11 isolates that choice by keeping dollar-volume weighting in both portfolios. The comparison after the table tests how much more diversification F5 gains by changing the weights.

**Table 11. Concentration of the stock book: the sector portfolio against the pooled portfolio** (shares of the stock book at the monthly rebalance, averages over months)

| Measure | Sector slots, 2010–2019 | Single pool, 2010–2019 | Sector slots, 2020–2026 | Single pool, 2020–2026 |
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

- **The seven large technology stocks.** They made up 40.3% of the dollar-volume-weighted stock book in 2010–2019 and 52.9% in 2020–2026, against 51.7% and 75.6% for the pooled portfolio and 10.3% and 27.6% for SPY. The sector portfolio cannot hold Amazon or Tesla, which Morningstar classifies as consumer cyclical. As a share of the account, after the cap, the seven stocks were 37.2% and 37.5%.
- **Single names.** The largest position averaged 17.9% and 18.4% of the stock book. A position stood at the 20% cap in 62 of 120 months and in 42 of 84, against 84 of 120 and 76 of 84 for the pooled portfolio.
- **Breadth.** The effective number of stocks is 11.2 and 10.1, against 10.5 and 8.6 for the pooled portfolio, and the five largest positions hold 53.0% and 59.4% of the book.

Reserving sector places reduced the weight of the seven large technology stocks and raised allocations to defensive companies. Yet five positions still accounted for about half of stock capital under dollar-volume sizing. That remaining concentration motivated the second part of F5’s monthly decision: how much capital to give companies whose returns move together.

**How much diversification did F5 add?** On the same 204 monthly selections, the average largest stock weight fell from 18.1% with attention weights to 13.6% with the blend. The estimated number of independent bets, the squared ratio of weighted individual-stock volatility to the volatility of the portfolio, rose from 2.47 to 2.96. Table 11’s effective stock count measures concentration of dollars. The independent-bet measure also counts shared price movement. In the 24 months classified as panics, the largest common return component explained 48% of the variation across the 100 most-traded stocks, against 32% in calm months. The diagnostic uses a price below SPY’s 200-day average and annualized 21-day volatility above 15% at the monthly observation. It helps explain why F5 still needs a control on the whole book.

**Table 12. Continuous backtests against the S&P 500 ETF (SPY)**

| Period | Portfolio | Annual return | Sharpe | Max drawdown | Daily volatility | 1-day 95% VaR |
|---|---|---:|---:|---:|---:|---:|
| 2010–2019 | F5 | 13.44% | 1.12 | 13.6% | 0.72% | 1.16% |
| 2010–2019 | Sector slots | 14.37% | 1.07 | 17.1% | 0.81% | 1.31% |
| 2010–2019 | SPY | 13.46% | 0.90 | 19.3% | 0.93% | 1.54% |
| 2020–2026 | F5 | 15.69% | 0.93 | 19.5% | 0.86% | 1.31% |
| 2020–2026 | Sector slots | 20.45% | 1.07 | 20.2% | 1.01% | 1.60% |
| 2020–2026 | SPY | 14.36% | 0.63 | 33.7% | 1.27% | 1.77% |

Annual returns compound daily account values on a 252-session basis. Sharpe uses daily returns in excess of the Treasury-bill ETF BIL. Historical value at risk (VaR) is the daily loss exceeded on 5% of sessions. Table 12 uses the same daily returns as the design-period and reference-period backtests in Tables 4 and 5. The reference period runs from January 2, 2020 to December 3, 2026.

In the design period, F5 lost more than 1.16% on roughly one trading day in twenty. The corresponding threshold was 1.31% with the same sector selections weighted by dollar volume and 1.54% for SPY. After 2020, the three thresholds rose to 1.31%, 1.60% and 1.77%. These are historical frequencies. For example, the sector comparison’s worst day in the later period was a 4.4% loss.

On the worst 5% of design-period days, F5 lost 1.70% on average, against 1.90% with dollar-volume weights and the trailing cap, and 2.31% for SPY. F5 averaged 93.3% in stocks, slightly more than the sector comparison’s 92.2%. Holding extra cash therefore cannot explain its smaller daily losses.

Recovery time measures a different risk. F5’s longest design-period drawdown lasted 8.2 months, against 13.5 months with dollar-volume weights and the trailing cap, and 9.1 months for SPY (Table 4). After selling stocks, the account earns the rebound on fewer shares. Someone withdrawing money before the account recovers experiences that delay even if the initial loss was relatively shallow.

## 6. Credit spreads and the earlier bear market

**Would a credit-spread switch help?** When corporate borrowing becomes expensive relative to Treasuries, equity prices can remain under pressure. We tested halving the following month’s stock exposure when the Baa corporate yield less the 10-year Treasury yield exceeded its one-year average at month end. On the sector portfolio, the switch reduced the late-2018 loss from 17.1% to 12.1%. But spreads stayed elevated for eight months of 2019. The switched portfolio gained 27.0% that year versus 33.7% without the switch. Selling during credit stress helped on the way down and delayed reinvestment on the way up. F5 therefore uses volatility to manage exposure. The credit-spread tests are retrospective.

### 6.1 Two prolonged declines and the tested hedges

The 2000–2009 decade contains two prolonged bear markets, the dot-com decline and the global financial crisis. We ran the sector portfolio, the pooled portfolio and both versions with the credit-spread switch over that decade with their rules unchanged. The team used this decade as a historical reference when it tested the original the five-sector rule. Before 2010 the platform has no S&P 500 constituent list, so the universe is the 500 most traded stocks each day among those priced above $5 with fundamental data. The different stock universe limits comparison with the post-2010 backtests.

**Table 13. The longer-horizon comparison before the credit-spread overlay**

| Portfolio | Annual return, 2000–09 | Sharpe | Max drawdown | Dot-com decline | 2007–09 decline |
|---|---:|---:|---:|---:|---:|
| F5 | 1.06% | 0.11 | 39.9% | −31.8% | −20.1% |
| Sector slots | 0.85% | 0.10 | 48.5% | −41.4% | −19.1% |
| Single pool | 0.25% | 0.06 | 51.3% | −44.3% | −15.3% |
| SPY | −1.01% | 0.04 | 55.2% | −32.9% | −46.0% |

Table 13 uses the 2,515 trading days in the 2000–2009 QuantConnect run. The last two columns are period returns from March 2000 through October 2002 and October 2007 through March 2009.

- **When the technology bubble burst, the sector portfolio fell more than the index.** From 1 March 2000 to 31 October 2002 SPY lost 32.9% and the sector portfolio lost 41.4%, although the volatility cap held its average stock exposure at 40% in 2000 and 38% in 2001. The reason is the sector budget. Technology had 76.9% of the five sectors' dollar volume in 2000 and 70.1% in 2001, and it received 11 of the 15 names in 2000. A budget that follows the trading follows a bubble, on the way up and on the way down. The pooled portfolio, which has no sector step, lost 44.3%.

- **The 2007–2009 decline tested a different exposure.** The sector portfolio had no direct allocation to financial services, and technology’s share of the five-sector budget averaged 49.4% in 2008, well below its share during the dot-com bubble. From October 2007 through March 2009 the sector portfolio held an average of 56.6% of the account in stocks and lost 19.1% as SPY lost 46.0%. Both the choice of industries and the money in bills affected the outcome. The comparison with SPY cannot tell us how much protection came from each.

What the two declines reveal is that the size of the cash reserve alone tells us little about the size of the loss. The sector portfolio carried *less* stock through the dot-com decline, 41.1% on average, than it did through the financial crisis, yet it lost more than twice as much. In the first episode the market sold off the industry to which the sector portfolio had assigned most of its slots. That is the vulnerability a longer test exposes.

F5 lost 31.8% through the same dot-com months, while SPY lost 32.9%. Giving smaller weights to correlated leaders reduced the damage compared with the sector portfolio’s 41.4% loss, yet a third of the account was still at risk in a prolonged technology reversal. In October 2007–March 2009 the ordering changed. F5 lost 20.1% against the sector portfolio’s 19.1%. F5’s smaller decade-wide drawdown did not translate into a smaller loss during every decline.

In reconstructing the earlier universe, 27 to 30 of the 500 stocks per year lacked a sector label and could not enter the sector portfolio. Before BIL’s listing in May 2007, residual cash earned no interest and Sharpe used a zero cash rate. These conventions apply to the historical comparison. The team later examined these years when assessing the F5 sizing and hedge alternatives.

**Could a short hedge distinguish a panic from a bust?** We tested shorting ten heavily traded companies with weak profitability and accruals ranks. A weak business can become overpriced, but its shares can rally sharply when a rush to sell reverses. The always-on hedge maintained a 30% short against the long book. A price trigger opened the short when SPY was below its 200-day average and 21-day annualized volatility exceeded 15%. The earnings-confirmed hedge also required a majority of the 100 most-traded names to have reported lower trailing earnings than a year earlier. The earnings-confirmed hedge varied sizing with earnings support and used the trailing-volatility cap, so its return reflects the entire variant. The short-basket tests assumed a 0.5% annual borrowing cost.

**Table 13a. Hedge timing in two bear markets and the design decade**

| Portfolio | When short exposure is allowed | 2002 return | 2008 return | 2010–2019 Sharpe |
|---|---|---:|---:|---:|
| F5 | Long only | −14.8% | −19.5% | 1.12 |
| Sector slots | Long only | −15.8% | −22.8% | 1.07 |
| Always on | Always, at 30% of the long book | −14.2% | −23.2% | 1.06 |
| Price trigger | During price panics, sized to offset market exposure | −1.9% | +4.5% | 0.87 |
| Price and earnings | During price panics with broadly falling reported earnings | +3.2% | −22.8% | 1.08 |

*Source: QuantConnect historical comparison runs, projects R11 and R14, and F5 research backtests. The two return columns are calendar years, unlike the multi-year declines in Table 13.*

The price-triggered hedge gained 4.5% in 2008 against the sector portfolio’s 22.8% loss, but its Sharpe fell to 0.87 across 2010–2019 as hedges remained on during recoveries. The earnings-confirmed hedge caught the earnings decline in 2002, earning 3.2%. The earnings signal failed to trigger in 2008 and crossed its threshold in May 2009, after the market low. The registered screen favored the earnings-confirmed hedge by 0.005 Sharpe over F5 in 2015–2019. Its daily records show a short on only one of 2,516 sessions in the full design decade, June 28, 2016, and none in the five standalone out-of-sample and stress windows. Those runs gave the team little evidence on the proposed hedge. We retained F5.

## 7. Implementation

### 7.1 Trading costs

**How much return survives trading costs?** At 10 basis points per side, F5 paid $832,001 in simulated fees on $10 million of starting capital and trailed SPY by 0.02 percentage points a year in the design decade. Holding the same names can still require trades as their risk weights change.

To test sensitivity to higher fees, we have a separate run with dollar-volume weights and the trailing cap. It paid $787,510 at the base fee. Raising the charge from 10 to 30 basis points per side reduced annual return from 14.37% to 13.47%, against 13.46% for SPY (Table 14). That illustrates how quickly costs can consume a small benchmark advantage. The higher-fee run used the comparison portfolio. The backtests use flat fees and do not model closing-auction market impact.

**Table 14. How execution costs affect the benchmark advantage, 2010–2019**

| Portfolio | Cost per side | Annual return | Excess over SPY (pp) | Sharpe | Max drawdown |
|---|---:|---:|---:|---:|---:|
| Sector slots | 10 bp | 14.37% | +0.91 | 1.07 | 17.05% |
| Sector slots | 20 bp | 13.92% | +0.46 | 1.04 | 17.20% |
| Sector slots | 30 bp | 13.47% | +0.01 | 1.01 | 17.36% |
| SPY | Buy and hold | 13.46% | — | 0.90 | 19.35% |

In the 10-basis-point sector comparison, stock purchases and sales together amounted to 2.61 times account equity per year. That is why charging an extra 10 basis points on each trade can cost considerably more than 10 basis points of annual portfolio return. The account also traded BIL each time it transferred money between stocks and bills. Of about $788 million traded during the design decade, $264 million was in BIL. A month in which the stock list barely changes can still generate several rounds of trades as exposure moves. At the highest charge, the drawdown advantage persisted even as excess return nearly disappeared. SPY is measured without trading costs.

### 7.2 Data integrity and look-ahead control

- **Prices and timing.** Signals use data to the previous close. Orders are decided at 10:00 a.m. and fill at the same day's close. Nothing is traded on the bar that produced the signal.
- **Fundamentals and universe.** Accounting items come from the most recent annual report and enter the score only after its filing date. S&P 500 membership is taken from the platform's dated constituent lists. If the list is not available on the first day of a backtest, the book is built on the first day it is; this affects one course window (Section 3.1).
- **Sector labels.** The Morningstar sector codes on the platform are today's classification applied to all history. A company that changed sector is placed in its present sector in every year. We cannot remove this from the data we have, and the effect on the historical weights is uncertain.

- **Reproducibility.** The platform revises its price and fundamental data. We ran the dollar-volume-weighted sector backtests on 5 December 2026 and compared strategy versions within the same batch. The effect was visible in the pooled portfolio’s in-sample period return. It was 118.0% in the earlier report and 118.9% in the common batch used here. Running the comparison on the same data helps distinguish a change in strategy from a revision to its inputs.

### 7.3 Code

The submitted F5 algorithm is QuantConnect project 40728674. Across seven backtests covering 4,883 run-days, its trading dates, daily account returns and stock exposure matched the research engine at the precision of the exports. The 2000–2009 historical comparison and the separate 2015–2019 training run used the research engine.

### 7.4 Paper trading of the shared execution rules

We deployed the single-pool portfolio with a credit-spread switch on 3 December 2026, before F5 was selected. The QuantConnect paper account (project 40430674) started with USD 10 million in virtual capital. By noon ET on 9 December it held USD 9,943,701.24, a loss of 0.56% over three full trading sessions and the following morning.

On 4 December, the credit-spread switch was off. Elevated stock volatility limited the initial equity allocation to 19.1%. All 16 market-on-close orders filled, covering 15 stocks and the Treasury-bill fund BIL. Fees were USD 9,894.65, or 10 basis points per side. The account closed with 19.0% in stocks, 80.0% in BIL and 1.0% in cash.

The value of that exposure limit was clearest on 7 December. The stock holdings fell 3.6%, led by sharp declines in SanDisk and Tesla. With only about one dollar in five exposed to stocks, the account lost 0.67% that day. It lost another 0.01% on 8 December and recovered 0.27% by noon the next day. No further trades were triggered, and the log recorded no errors or rejected orders.

A backtest of the deployed code selected the same names and target weights and filled all 16 orders. At 16:00 ET on 8 December, the paper account stood at USD 9,918,491.61, about USD 5,451 (0.05%) below the backtest. The paper account sized orders at 10:00 prices and bought more shares after prices fell overnight. The backtest sized them using the prior close. The paper broker also filled orders at the minute bar ending at 15:59, which cost about USD 950 on the stock purchases relative to the official close.

This short record tests the order timing and cost model shared with F5. All F5 returns in this report come from backtests. The full-week paper comparison with SPY was still pending at the noon cutoff. Section 3.1 reports the separate F5 backtest released later that day.

## 8. Parameters and overfitting control

### 8.1 Origins of the parameters

**Table 15. Origin of the parameters, by how they were set**

| How it was set | Parameters |
|---|---|
| Fixed in the first protocol, before any backtest | Universe of S&P 500 constituents; 63-day dollar-volume window; composite weights 0.50 / 0.25 / 0.25; 20% cap per name; 21-day volatility window; 0.10 threshold between rebalances; monthly rebalancing |
| Passed a screen written in advance | Gross profitability and low accruals, the two of 18 literature factors that passed |
| Set on in-sample data using a single market-wide pool | 15 names (chosen from 15, 20, 25 and 30); a pool of 50 candidates for 15 names; the keep range of twice the holdings; sizing by dollar volume; the 15% volatility target |
| Written in the Round 9 protocol before the backtests | Sector budget by dollar volume; slots by largest remainder, at least one per sector; a sector's pool = slots × 10 ÷ 3 |
| Chosen by the team in Round 9 with results on the table | Five sectors and not all eleven; 15 names and not 20 in the sector versions (Sections 3.3 and 4.4) |

The two lookbacks serve different decisions. We give trading activity roughly a quarter (63 trading days) to establish which companies draw sustained attention. A single earnings announcement can dominate a few days of trading. It should carry less weight in a decision about who belongs in next month’s portfolio. Exposure needs to react more quickly when stocks begin to move together, so the volatility estimate looks back about one month (21 trading days). A large shock enters the calculation immediately and stays in it as the market first recovers, as Figure 3 shows.

The 20% ceiling is three times the weight of one equally sized holding in a 15-stock book. It allows leaders to matter while limiting how much one company can cost the book. The 10-percentage-point trading band deals with a different problem. Moving ten cents of each account dollar from stocks to bills trades about twenty cents across the sale and purchase together, costing roughly two basis points at the assumed fee. A small change in estimated risk would otherwise require resizing every name and trading the bill fund. Waiting saves those fees, but it also leaves the portfolio carrying its previous exposure when estimated risk has changed. The original protocol set the band at ten percentage points. The fee calculation explains why we allow some drift and leaves the precise width a judgment call. On the scheduled monthly rebalance we reset exposure even for a small difference, because we are already trading the book.

We treated 15% annual volatility as an ordinary equity-market risk budget. At a measured or forecast volatility of 20%, a 10% target would put half the account in stocks, our 15% target would put three quarters in stocks, and a 20% target would keep the account fully invested. The lower target offers more protection if the decline continues and leaves less capital in the recovery if prices turn. In the single-pool test, raising the target from 10% to 20% moved maximum drawdown from 13.8% to 21.9%. The choice affects what an investor has to sit through, even when nearby settings produce similar Sharpe ratios. These tests used the older pooled portfolio.

**Sizing the same names in different ways.** The geometric mean gives attention and HRP equal proportional influence. Doubling either input changes the unnormalized weight by the same factor. This was a team judgment that a large position should have both sustained trading interest and diversification value. Pure HRP concentrated about 68% in five defensive names at the end of 2019. It earned a 1.16 design-period Sharpe but just 0.75 in 2020–2026, against the sector portfolio’s 1.07. Blending preserved a meaningful stake in the leaders while limiting exposure to groups that moved together.

**Table 15a. Tests isolating the two F5 sizing decisions, 2010–2019**

| Position sizing | Portfolio risk rule | Annual return | Sharpe | Max drawdown |
|---|---|---:|---:|---:|
| Dollar volume | Last 21 days | 14.37% | 1.07 | 17.1% |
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
4. **Same data for every comparison.** The platform revised some price and fundamental data during the project, so we ran both comparison portfolios together on one day. For F5, we checked the final implementation against the research engine day by day (Section 7.3).
5. **Differences reported with intervals.** Sharpe-ratio differences carry 95% intervals from a paired circular block bootstrap of daily returns with 21-day blocks and 5,000 draws (Künsch, 1989; Politis and Romano, 1994; Ledoit and Wolf, 2008). Sharpe ratios are estimated with considerable error (Lo, 2002), and trying many versions raises the bar for any single one (White, 2000; Harvey, Liu and Zhu, 2016; Bailey, Borwein, López de Prado and Zhu, 2016).

**Table 16. Sharpe-ratio differences with 95% intervals**

| Comparison | 2010–2019 | 2010–2014 | 2015–2019 | 2020–2026 (reference) |
|---|---|---|---|---|
| Sector slots minus Single pool | +0.12 [−0.13, +0.38] | +0.30 [−0.04, +0.64] | −0.06 [−0.45, +0.32] | +0.16 [−0.17, +0.48] |
| Sector slots minus SPY | +0.17 [−0.15, +0.48] | +0.19 [−0.29, +0.65] | +0.16 [−0.28, +0.57] | +0.44 [−0.07, +0.89] |
| Single pool minus SPY | +0.05 [−0.26, +0.36] | −0.11 [−0.57, +0.33] | +0.22 [−0.21, +0.66] | +0.28 [−0.31, +0.79] |
| Five sectors minus eleven sectors (15 names, dollar-volume sizing) | +0.09 [−0.17, +0.35] | +0.19 [−0.15, +0.53] | −0.01 [−0.41, +0.38] | +0.47 [+0.17, +0.76] |
| 15 names minus 20 names (five sectors, dollar-volume sizing) | +0.01 [−0.09, +0.11] | −0.02 [−0.14, +0.08] | +0.05 [−0.10, +0.22] | +0.17 [−0.04, +0.37] |
| Three-indicator sizing minus dollar-volume sizing (five sectors, 15 names) | −0.05 [−0.14, +0.03] | −0.07 [−0.21, +0.06] | −0.03 [−0.13, +0.07] | −0.07 [−0.19, +0.04] |

*Source: daily returns of the QuantConnect backtests of 5 December 2026 (project 40439778). An interval that includes zero means the two versions cannot be told apart.*

Of the 24 intervals in Table 16, one excludes zero: five sectors against eleven in 2020–2026. Every other comparison, including sector slots versus a single pool and sector slots versus SPY in the design period, is inside the noise. We therefore make no claim that the sector portfolio has a higher Sharpe ratio than the pooled portfolio. The claims we do make are about the book: which sectors it holds, how concentrated it is, and how it behaved in the falls of Section 5.

For F5 we repeated the paired comparison with 21-session blocks and 2,000 draws. The design-period Sharpe difference versus the sector portfolio was +0.049 (95% interval −0.120 to +0.217). In 2020–2026 it was −0.135 (−0.385 to +0.132). Against SPY the corresponding estimates were +0.22 (−0.09 to +0.48) and +0.30 (−0.16 to +0.72). Each interval includes zero. The observed reduction in concentration and drawdown is a firmer basis for the choice than a claim of superior risk-adjusted returns.

## 9. Conclusion

F5 reserves sector slots to give companies outside the busiest part of the market a place, then sizes the holdings according to trading activity and risk. In December 2019, weighting the same six technology stocks by dollar volume alone allocated 39.5% of the stock portfolio to them. F5 allocated 23.7%. In the design decade F5 earned roughly the benchmark return with a shallower worst loss. From 2020 it still beat SPY, but reduced exposure to the leading stocks cost nearly five points of annual return relative to the dollar-volume-weighted sector portfolio.

A volatility rule can soften a sudden crash and miss the rebound, or leave enough stock exposure to lose money through a quieter decline. The OOS B course window showed the latter. The hedge experiments exposed another limit: waiting for earnings can miss a fast crisis, while acting on prices alone can sell short into a recovery. We chose a long-only strategy whose two sizing decisions can be observed every month. The frozen rules subsequently beat SPY over the withheld nine-month window and met all four risk thresholds. That window overlapped history used in research. For a test on future market data, we would freeze the sector list, stock count, weight blend, volatility rule and trading band before observing new returns. We would then ask whether F5 still reduces concentration relative to the sector portfolio, how much it gives up when market leaders keep rising, and how quickly it restores exposure after a selloff. Those comparisons would test the reasons we chose the rules even in a period when neither strategy beats SPY.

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

![Figure 4. Calendar-year returns of F5, SPY and the two selection comparisons.](figures/f5_yearly.png)

**Figure 4. Calendar-year returns of F5, SPY and the two selection comparisons, 2010–2026.** Years are cut from the two continuous backtests; 2026 ends on 3 December.

*Source: annual returns compounded from the continuous QuantConnect backtests in Tables 4 and 5.*

### A.2 Dollar volume by sector (Section 4.1)

Table 17 gives the numbers behind Figure 2.

**Table 17. Dollar-volume shares of the five sectors and the split of the initial sector budget**

| Period | Technology | Communication services | Healthcare | Consumer defensive | Utilities | Five sectors together | Sector budget: technology + communication | Sector budget: three defensive sectors |
|---|---|---|---|---|---|---|---|---|
| 2010–2013 | 22.1% | 6.3% | 10.4% | 6.9% | 2.7% | 48.3% | 59% | 41% |
| 2014–2017 | 16.3% | 9.8% | 13.6% | 7.2% | 2.9% | 49.8% | 52% | 48% |
| 2018–2021 | 22.3% | 10.5% | 11.4% | 5.8% | 2.6% | 52.7% | 62% | 38% |
| 2022–2026 | 33.3% | 8.8% | 9.0% | 4.7% | 2.2% | 57.9% | 72% | 28% |
| 2026 only | 42.2% | 9.1% | 7.4% | 3.8% | 2.1% | 64.6% | 79% | 21% |

*Source: monthly sector dollar-volume shares recorded by the QuantConnect backtests of 5 December 2026 (project 40439778), averages of the monthly values. Sector labels are today's Morningstar classification applied to all history.*

### A.3 Distance from the index

**Table 18. Distance from SPY: the sector portfolio, the pooled portfolio and the eleven-sector version**

| Version | Period | Daily correlation with SPY | Beta | Tracking error | Sector gap | Stock gap | Annualised return minus SPY (pp) | Calendar years above SPY |
|---|---|---|---|---|---|---|---|---|
| Sector slots | 2010–2019 | 0.86 | 0.75 | 7.6% | 47.8% | 82.0% | +0.9 | 5 of 10 |
| Single pool | 2010–2019 | 0.86 | 0.84 | 7.8% | 42.7% | 79.0% | +0.6 | 6 of 10 |
| Eleven sectors, 15 names | 2010–2019 | 0.90 | 0.82 | 6.5% | 9.4% | 81.8% | +0.1 | 5 of 10 |
| Sector slots | 2020–2026 | 0.78 | 0.62 | 12.5% | 39.7% | 72.0% | +6.1 | 6 of 7 |
| Single pool | 2020–2026 | 0.75 | 0.62 | 13.5% | 45.6% | 66.4% | +3.6 | 4 of 7 |
| Eleven sectors, 15 names | 2020–2026 | 0.79 | 0.63 | 12.3% | 10.3% | 71.3% | −2.7 | 2 of 7 |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026). Sector gap = half the sum of absolute differences between the version's sector weights and SPY's; stock gap = the same over all constituents; 0 means identical to the index and 100% means no overlap.*

### A.4 The volatility cap (Section 5.2)

**Table 19. Sector slots, capped, the same book always fully invested (estimated), and SPY**

| Period | Series | Annualised return | Sharpe | Maximum drawdown | Annualised volatility |
|---|---|---|---|---|---|
| 2010–2019 | Sector slots, capped | 14.4% | 1.07 | 17.1% | 12.9% |
| 2010–2019 | Same book, always fully invested (estimated) | 15.5% | 1.00 | 25.9% | 15.1% |
| 2010–2019 | SPY | 13.5% | 0.90 | 19.3% | 14.7% |
| 2020–2026 | Sector slots, capped | 20.4% | 1.07 | 20.2% | 16.1% |
| 2020–2026 | Same book, always fully invested (estimated) | 26.4% | 0.90 | 35.7% | 27.2% |
| 2020–2026 | SPY | 14.4% | 0.63 | 33.7% | 20.1% |

*Source: as Table 10. The fully invested series holds the estimated stock-book return at 100% every day; turnover and fees are left as in the backtest. Sharpe over the BIL return.*

**Table 20. Why the cap has worked harder since 2020**

|  | 2010–2019 | 2020–2026 |
|---|---|---|
| Average stock exposure | 92.2% | 71.9% |
| Days with exposure of 95% or more | 69.3% | 24.4% |
| Days with exposure below 70% | 11.2% | 45.3% |
| Volatility of the dollar-volume-weighted stock book, annualised (estimated) | 15.1% | 27.2% |
| Volatility of SPY, annualised | 14.7% | 20.1% |
| Volatility of Sector slots, capped, annualised | 12.9% | 16.1% |
| Years in which the book's volatility was above 15% | 5 of 10 | 7 of 7 |
| Technology and communication services, share of the stock book | 56.2% | 70.5% |
| Seven large technology stocks, share of the stock book | 40.3% | 52.9% |
| Years above SPY | 5 of 10 | 6 of 7 |

*Source: as Table 10; monthly target holdings of the same backtests. Volatility = standard deviation of daily returns × √252.*

![Figure 5. The volatility cap in 2020.](figures/measured_cap.png)

**Figure 5. The volatility cap in 2020.** The upper panel tracks SPY and the sector portfolio from a starting value of 100. The middle panel shows volatility of the dollar-volume-weighted stock book over the past 21 trading days, annualised, estimated from the daily returns of the backtest; the dashed line is the 15% target. The lower panel shows stock exposure at the close. Dotted vertical lines mark SPY's closing high on 19 February and its closing low on 23 March. The figure uses the continuous backtest that starts on 2 January 2020, not the stand-alone course window of Section 3.1.

*Source: QuantConnect native backtest (project 40439778, run 5 December 2026). The rule itself looks at the past 21 days of the book held on the day (Section 2.4), so the middle panel approximates what the rule saw.*

### A.5 Concentration and risk measures (Section 5.3)

The figure tracks the concentration of the seven large technology stocks before and after the volatility cap.

![Figure 6. Weight of the seven large technology stocks, 2010–2026.](figures/seven_stock_concentration.png)

**Figure 6. Weight of the seven large technology stocks, 2010–2026.** The left panel shows their share of stock holdings at each monthly rebalance. The right panel shows their share of total account equity after the volatility cap. The dashed vertical line separates the two backtests.

*Source: as Table 11; SPY weights from the engine's monthly record.*
