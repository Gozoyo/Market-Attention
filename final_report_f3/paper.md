# Dollar Volume, Quality and Sector Balance

## A long-only U.S. large-cap strategy (F3)

**Math 585 Final Project Research Report**

Team 5: Advait Bhaskar Pandit, Ethan Cheng, Haici Song, Zhengyue Guo

Duke University

December 7, 2026

## Executive summary

> **Key takeaways**

> - **What F3 is.** A long-only strategy in the most heavily traded S&P 500 stocks of five sectors: technology, communication services, healthcare, consumer defensive and utilities. Each sector receives money in proportion to its dollar volume. The book holds 15 names, picked inside each sector by a composite of dollar volume, gross profitability and low accruals, and sized by dollar volume. A 15% volatility cap decides how much is held, and the rest waits in Treasury bills.
> - **Scorecard.** On the course's six windows F3 meets 9 of the 16 guideline items and passes both stress tests, whether a window is started on its own or cut from the continuous backtest. SPY meets 10 and our earlier version F1 meets 9. F3 is ahead of SPY in the in-sample window and in the two rising out-of-sample windows, and it loses 14.3% or 14.7% against 20.2% in the falling one. In the two stress windows its maximum drawdown is between 13.0% and 15.0%, against 18.8% and 33.7% for SPY.
> - **The two long periods.** In the design period, 2010–2019, F3 earned 14.4% a year with a Sharpe ratio of 1.07 and a maximum drawdown of 17.1%, against 13.5%, 0.90 and 19.3% for SPY. From 2 January 2020 to 3 December 2026, a period run afterwards with nothing changed and shown as a reference, it earned 20.4% a year with 1.07 and 20.2%, against 14.4%, 0.63 and 33.7%.
> - **What the sector step changed.** Our professor asked us to spread the holdings across sectors. Compared with F1, the seven large technology stocks fell from 51.7% of the stock book to 40.3% in 2010–2019 and from 75.6% to 52.9% in 2020–2026, and the three defensive sectors rose from 4.9% of the book to 43.8% in 2010–2019. The book became less volatile, 12.9% a year against 14.4%, so the cap let it hold more stock: 92.2% on average against 85.4%.
> - **Where F3 is strong and where it is ordinary.** The cap makes F3 a strategy for a steadily rising market. In the nine years of 2010–2026 in which SPY rose with volatility below 15%, F3 earned 28.1% a year on average against 22.9% for SPY. In the six years in which SPY rose with higher volatility it earned 12.1% against 10.6%, because the cap held the position at 78.0% on average. In the two falling years it lost 11.3% a year on average, about the same as SPY (11.4%).
> - **What we do not claim.** The Sharpe-ratio differences between F3, F1 and SPY are inside the statistical noise in both periods. The years since 2020 are a reference and not an untouched test, because we chose F3 with both periods on the table. The book is still concentrated, with about half of it in five stocks. In an earlier decade run as a reference, 2000–2009, F3 fell more than SPY when the technology bubble burst (41.4% against 32.9%), because the sector budget had followed the trading into technology. The credit-spread switch of our earlier version F2 is not part of F3; Section 6 discusses it.

## 1. Why apply the selection rule within sectors?

Our first observation was simple. In the U.S. large-cap market a small group of very heavily traded companies accounts for a large share of index performance and of investor attention. Bessembinder (2018) documents the long-run version of this fact: most of the net wealth created by U.S. stocks since 1926 comes from a small fraction of listed companies. If leadership is this concentrated, a portfolio that holds the current leaders should take part in most of the market's gains.

Dollar volume says that a stock is in play. It does not say why. A stock can be heavily traded because the business is strong, or because it is the subject of a story that later fades. We therefore looked for signals that describe the business itself, and screened 18 factors from the literature with rules written before the test. Two passed: gross profitability (gross profit over total assets; Novy-Marx, 2013) and low accruals (the share of earnings backed by cash; Sloan, 1996). A composite score puts half of its weight on dollar volume and one quarter on each of the two. The version built on it is **F1**: the 50 most traded stocks are the candidates, 15 are held, and the money is split by dollar volume.

F1 chooses from one list of 50 stocks, so nothing stops it from filling the book from one corner of the market. That is what happened. The seven large technology stocks made up 51.7% of the F1 stock book on average in 2010–2019 and 75.6% in 2020–2026. Healthcare received 2.8% and consumer defensive 2.0% in the first period, and F1 never held a utility. Our professor's comment on 3 December was to spread the holdings across sectors and to apply the same strategy inside each sector.

**F3** does this. It holds five sectors: two that have led the market (technology and communication services) and three defensive, dividend-paying ones (healthcare, consumer defensive and utilities). Each sector receives money in proportion to its dollar volume, and the F1 selection runs inside each sector. Dollar volume therefore does three jobs in F3: it defines the candidates, it sizes the sectors and it sizes the stocks (Section 4.1). The volatility cap is unchanged.

## 2. Strategy rules

*Every decision in F3 is taken by a fixed rule on a fixed day. This section states the rules, works through one real month, and gives the entry, exit and re-entry conditions with examples from the backtest.*

### 2.1 Data and timing conventions

- **Platform and data.** All backtests run on QuantConnect with its U.S. equity prices, its dated S&P 500 constituent lists, and Morningstar fundamentals and sector codes.
- **Universe.** The S&P 500 constituents of the day that have a full year of daily closes. When a company has two share classes in the index, only the more heavily traded one can be held.
- **Signal day and trade day.** Signals use data up to the close of the last trading day of the month. Orders are decided at 10:00 a.m. on the first trading day of the next month and filled at that day's close.
- **Fundamentals.** Accounting items come from the most recent annual report and are used only after its filing date.
- **Cash and costs.** Starting capital is USD 10 million. Money that is not in stocks is held in BIL, a Treasury-bill fund, with 1% kept as cash. Every trade, including trades in BIL, pays 10 basis points of traded value. There is no leverage and there are no short positions.

### 2.2 The monthly book in five steps

1. **Sector budget.** Take five Morningstar sectors: technology, communication services, healthcare, consumer defensive and utilities. Add up the 63-day average dollar volume of every eligible stock in each sector. A sector's budget is its share of the five sectors' total.
2. **Slots.** Split 15 names between the sectors in proportion to their budgets, rounding by the largest-remainder method. Every sector gets at least one name.
3. **Candidate pool.** In each sector the candidates are its most traded stocks: the number of slots × 10 ÷ 3, rounded up. This is the 50-for-15 ratio of F1.
4. **Selection.** Inside the pool, convert three variables to percentile ranks between 0 and 1: dollar volume; gross profitability (gross profit ÷ total assets); and low accruals, where accruals = (net income − operating cash flow) ÷ average total assets and a lower value ranks higher. A missing value is given 0.5. The composite score is 0.50 × dollar volume + 0.25 × gross profitability + 0.25 × low accruals. A stock held last month is kept while its score ranks within twice the sector's slots. Empty slots go to the highest-ranked stocks not yet held.
5. **Sizing.** Inside a sector the budget is split in proportion to dollar volume. No stock may exceed 20% of the stock book. The excess goes to the other holdings of the same sector, and whatever cannot be placed stays in Treasury bills.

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

*Source: month record of the F3 backtest on QuantConnect (project 40439778, run 5 December 2026); `tables/example_2019_12.md`.*

Technology traded 21.1% of all S&P 500 dollar volume. Rescaled to the five sectors, this gives a budget of 39.5% and 5.93 of the 15 names, which rounds to six. Healthcare and communication services show how the rounding works. Fifteen times the budget is 3.46 for healthcare and 2.82 for communication services; the first is rounded down and the second, which has the larger remainder, is rounded up, so each ends with three names. Utilities receives 6.6% of the money and the one name every sector is entitled to.

Inside technology the pool was the 20 most traded stocks and six were held. The composite score decides *which* stocks are held; dollar volume decides *how much* of each. Apple ranked seventh of the 20 on the composite score and first in the whole index on dollar volume, so it was held and received the largest weight, 16.8% of the stock book. Qualcomm ranked third on the composite score and 36th in the index on dollar volume, and received 1.8%. All six had been held the month before and were still inside the top twelve, so no technology stock was replaced that month.

The same December rebalance shows what a sector slot bought us. F1 placed 54.0% of its stock portfolio in technology and only 3.2% in healthcare, all in Johnson & Johnson. F3 placed 39.5% in technology and 23.1% in healthcare, spread across UnitedHealth, Johnson & Johnson and Merck. Utilities earned a slot for NextEra even though F1 held no utility. Nine of the fifteen names overlapped. Both accounts were essentially fully invested at the close, so this comparison isolates a change in what we held rather than a shift into Treasury bills.

The [complete holdings and stock ranks](tables/example_2019_12.md) record every position in the two portfolios.

### 2.4 The volatility cap

The cap looks at the book, the 15 stocks at their target weights, and asks how volatile it has been over the last 21 trading days.

> Stock exposure = min(1, 15% ÷ annualised 21-day volatility of the book)

A book running at 15% volatility or less is held in full. At 30% volatility half is held; at 60%, a quarter. The same formula scales the position back up as volatility falls. The calculation is repeated every day at 10:00. To avoid trading on noise, the exposure is changed only when the new figure differs from the exposure in force by more than 0.10, or on the monthly rebalance day. All holdings are scaled by the same factor and the proceeds go to BIL.

### 2.5 Entry, exit and re-entry

Names change only on the first trading day of a month. Between those days only the overall exposure moves. Table 2 gives the conditions with real examples.

**Table 2. Entry, exit, re-entry and scaling in F3**

| Action | Condition | Decided | Traded | Example from the backtest |
|---|---|---|---|---|
| Entry | The stock is among the names selected in its sector (Section 2.2, step 4) | First trading day of the month, on prior month-end data | Same day's close | Micron bought on 2015-09-01, weight 2.3% |
| Exit | The holding's score rank falls outside twice the sector's slots, or the stock leaves the sector's pool or the index | Same | Same | Micron sold on 2016-01-04 |
| Re-entry | Same as entry. No waiting period and no extra condition | Same | Same | Micron bought again on 2018-03-01, weight 4.4% |
| Reduce | The cap's exposure is more than 0.10 below the exposure in force | Every trading day at 10:00, on data to the prior close | Same day's close; all holdings scaled by the same factor | 2020-02-24 and 2020-02-25: 98.7% → 68.4% in two steps. 2020-03-05: 50.1% → 36.4% |
| Restore | The cap's exposure is more than 0.10 above the exposure in force | Same | Same | 2020-04-20: 17.4% → 26.2%. 2020-05-07: 35.9% → 47.7%. 2020-05-21: 48.7% → 61.3% |
| Monthly reset | First trading day of the month: exposure is set to the cap's current figure whatever the gap | First trading day, 10:00 | Same day's close, with the monthly rebalance | 2020-04-01: 26.6% → 15.2%, the lowest of 2020. 2020-06-01: 61.7% → 74.7% |

*Source: monthly target holdings and daily closing stock exposure of the F3 backtests on QuantConnect (project 40439778, run 5 December 2026); `tables/rules_examples.md`. Exposure figures are the stock exposure at the close of the day before → at the close of the day.*

The list of names changes slowly. In 2010–2019 there were 68 entries and 68 exits in ten years, and in 66 of the 119 month-to-month changes no name changed at all. In 2020–2026 there were 42 entries and 42 exits, with no change in 46 of 83 months. About half of the entries, 32 and 19, were stocks that had been held before and had left. F3 changes names more often than F1 did (24 entries in 2010–2019), because a stock now competes inside its own sector's pool, which held between 4 and 37 stocks, and not inside one pool of 50.

### 2.6 What F3 does not do

F3 has no stop-loss on individual stocks, no short positions, no leverage and no market-timing rule. The 20% cap limits the weight of a single name and the volatility cap limits the size of the whole position. The credit-spread switch of the earlier version F2 is not part of F3 (Section 6).

## 3. Results

*F3 is reported on the six course windows, on two long periods and year by year. The design period, 2010–2019, is the one on which the sector step was built. The years from 2020 were run afterwards with nothing changed, and we show them as a reference.*

### 3.1 The six course windows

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

In the rising 2024 window F3 captured the advance in the large companies it held. In the falling 2022 window the account lost money even as its relative return exceeded SPY’s. The cap reacts to daily variability, so it can leave considerable exposure in a market where small losses accumulate. The same rules and starting capital were used in all six runs.

Each short window captures a particular market episode. For example, a continuing portfolio earned 5.3% in the COVID stress window, versus 1.9% for a fresh start. The fresh account started in cash, and the first usable S&P 500 membership list arrived one trading day into the window. The retention rule also lets a continuing account keep stocks a fresh account would pass over. This explains why a start date matters even with identical code. [Starting-state comparison](tables/two_ways.md)

### 3.2 The design period, 2010–2019

On the ten years used for the design, F3 earned 14.4% a year with a Sharpe ratio of 1.07 and a maximum drawdown of 17.1% (Table 4, Figure 1). F1 earned 14.1% with 0.96 and 18.9%, and SPY 13.5% with 0.90 and 19.3%.

**Table 4. Design period, 2010–2019: F3, F1 and SPY** (annualised return / Sharpe ratio / maximum drawdown)

| Strategy | 2010–2019 | 2010–2014 | 2015–2019 | Annualised volatility | Drawdown duration (months) | Average stock exposure |
|---|---|---|---|---|---|---|
| F3 | 14.4% / 1.07 / 17.1% | 15.2% / 1.17 / 11.4% | 13.6% / 0.98 / 17.1% | 12.9% | 13.5 | 92.2% |
| F1 | 14.1% / 0.96 / 18.9% | 12.1% / 0.87 / 16.4% | 16.0% / 1.04 / 18.9% | 14.4% | 14.0 | 85.4% |
| SPY | 13.5% / 0.90 / 19.3% | 15.4% / 0.98 / 18.7% | 11.6% / 0.82 / 19.3% | 14.7% | 9.1 | 100% |
| Sharpe, F3 minus F1 | +0.12 [−0.13, +0.38] | +0.30 [−0.04, +0.64] | −0.06 [−0.45, +0.32] |  |  |  |
| Sharpe, F3 minus SPY | +0.17 [−0.15, +0.48] | +0.19 [−0.29, +0.65] | +0.16 [−0.28, +0.57] |  |  |  |
| Sharpe, F1 minus SPY | +0.05 [−0.26, +0.36] | −0.11 [−0.57, +0.33] | +0.22 [−0.21, +0.66] |  |  |  |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026), one continuous backtest per version from 4 January 2010 with USD 10 million; `tables/perf_2010_2019.md`.*

- **F3 is the less volatile book.** Its annualised volatility was 12.9%, against 14.4% for F1 and 14.7% for SPY, although it held more stock: the average stock exposure was 92.2% for F3 and 85.4% for F1. A book spread over five sectors moves less than a book concentrated in one, so the volatility cap had to cut it less often.
- **The two halves differ.** F3 was well ahead of F1 in 2010–2014 (15.2% a year against 12.1%) and behind it in 2015–2019 (13.6% against 16.0%), the years in which a few very large technology stocks led the market and F1 held more of them (Section 5.3).
- **The differences are not statistically distinguishable.** The Sharpe ratio of F3 is 0.12 above F1's, with a 95% interval of −0.13 to +0.38, and 0.17 above SPY's, with an interval of −0.15 to +0.48 (Section 8.2). Both intervals include zero. What the sector step changes for certain is the book itself, and Sections 4 and 5 measure that.

![Figure 1. Equity and drawdown of F3, F1 and SPY.](figures/equity_drawdown.png)

**Figure 1. Equity and drawdown of F3, F1 and SPY.** (a, b) Growth of USD 1 on a log scale in the design period and in 2020–2026. (c, d) Drawdown from the running peak. Each period is a separate continuous backtest that starts flat.

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026); `figures/source_data/equity_drawdown.csv`.*

### 3.3 The years since 2020

The eight candidate versions of the sector step were defined on 2010–2019 and then run from 2 January 2020 to 3 December 2026 with nothing changed. The team chose F3 among them on 5 December with both periods on the table. The seven years are therefore a reference. They are not an untouched test.

**Table 5. Reference period, 2 January 2020 to 3 December 2026**

| Strategy | Period return | Annualised return | Sharpe | Max drawdown | Drawdown duration (months) | Worst day | Daily volatility | Average stock exposure |
|---|---|---|---|---|---|---|---|---|
| F3 | +261.3% | 20.4% | 1.07 | 20.2% | 16.5 | −4.4% (2020-06-11) | 1.01% | 71.9% |
| F1 | +212.1% | 17.9% | 0.91 | 22.9% | 18.0 | −4.4% (2020-06-11) | 1.05% | 57.0% |
| SPY | +152.6% | 14.4% | 0.63 | 33.7% | 23.2 | −10.9% (2020-03-16) | 1.27% | 100% |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026), one continuous backtest per version, 1,740 trading days; `tables/perf_2020_2026.md`.*

F3 earned 20.4% a year with a Sharpe ratio of 1.07 and a maximum drawdown of 20.2% (Table 5). F1 earned 17.9% with 0.91 and 22.9%, and SPY 14.4% with 0.63 and 33.7%. The volatility cap was far more active than before: the average stock exposure of F3 was 71.9%, against 92.2% in the design period, and that of F1 was 57.0%. The Sharpe differences point the same way as in the design period and are again inside the noise: +0.16 against F1 (95% interval −0.17 to +0.48) and +0.44 against SPY (−0.07 to +0.89).

### 3.4 Year by year

The yearly-return figure in Appendix A covers the two continuous runs. F3 was ahead of SPY in 5 of the 10 design years and in 6 of the 7 years since, and ahead of F1 in 3 of 10 and 6 of 7. The largest leads over SPY came in 2023 and 2024 (+49.3% and +40.6%, against +26.2% and +24.9%), two years of the large technology stocks in which F1 did almost exactly as well. F3 lost money in two years, the same two as SPY: 2018 (−5.6%, SPY −4.6%) and 2022 (−16.9%, SPY −18.2%). It is a long-only stock strategy, and in a year when the market falls it falls too.

## 4. Why it should work

*Dollar volume is the one number that runs through the whole strategy. It does three jobs: it defines the candidates, it sizes the sectors and it sizes the stocks. It has two limits, and each limit is answered by another rule: the quality screen decides which heavily traded stocks to hold, and the volatility cap decides how much to hold.*

### 4.1 Dollar volume does three jobs

Dollar volume is price times shares traded, which is market value times turnover. A ranking by dollar volume is therefore a ranking by size, tilted towards the stocks and sectors whose shares are trading fastest. It is observed every day, it is never revised, and it needs no forecast.

- **It defines the candidates.** In every sector the candidates are the most heavily traded stocks. They can be bought and sold at the close in size and at low cost, and they are the stocks investors are watching: individual investors are net buyers of stocks that catch their attention (Barber and Odean, 2008), and stocks with unusually high volume tend to rise over the following month (Gervais, Kaniel and Mingelgrin, 2001).
- **It sizes the sectors.** A sector's budget is its share of dollar volume, so the money goes where the market is committing capital now. Turnover is higher for many months after high returns (Statman, Thorley and Vorkink, 2006; Griffin, Nardari and Stulz, 2007), so the budget leans towards the sectors that have been rising. It is a slow form of trend following that needs no prediction. Order flow between sectors also carries information that prices have not fully reflected (Beber, Brandt and Kavajecz, 2011).
- **It sizes the stocks.** Inside a sector the more heavily traded of the selected stocks receives more money, up to the 20% cap. Among high-turnover stocks, last month's return tends to continue, most of all among the largest and most liquid stocks (Medhat and Schmeling, 2022).

**First limit: dollar volume does not tell a good company from a bad one.** Trading volume amplifies mispricing in both directions (Han, Huang, Huang and Zhou, 2022), and liquid, heavily traded stocks earn lower returns on average (Amihud, 2002; Brennan, Chordia and Subrahmanyam, 1998; Lee and Swaminathan, 2000). We do not claim that dollar volume earns a premium by itself. It gives the book its exposure to the current leaders, and a second signal has to say which of them are sound (Section 4.2).

**Second limit: dollar volume does not protect the book in a fall.** It is a 63-day average, so it lags, and a stock that is being sold heavily trades more, not less. During the Nvidia fall of November 2026 its share of the F3 stock book went up from 15.0% to 19.0% between two rebalances (see the [position record](tables/risk_cases.md)). The same holds for a whole sector. In our reference run on 2000–2009 the rule gave technology 76.9% of the sector budget in 2000, and F3 lost more than SPY when the bubble burst (Section 6.1). Protection has to come from the size of the position, which is the volatility cap's job.

Figure 2 shows where the budget has gone since 2010; Table 16 in Appendix A gives the numbers.

![Figure 2. The F3 sector budget, February 2010 to December 2026.](figures/sector_budget.png)

**Figure 2. The F3 sector budget, February 2010 to December 2026.** Each sector's share of the five sectors' 63-day dollar volume on the monthly signal day. The bold line is the share of the three defensive sectors together.

*Source: monthly sector dollar-volume shares recorded by the QuantConnect backtests of 5 December 2026 (project 40439778); `figures/source_data/sector_budget.csv`. Sector labels are today's Morningstar classification applied to all history.*

The budget follows a long trend. Technology and communication services together traded 26.5% of all S&P 500 dollar volume in 2010 and 51.3% in 2026. Inside F3, the three defensive sectors received 41% of the money in 2010–2013, 48% in 2014–2017, 38% in 2018–2021 and 28% in 2022–2026. The strategy went where the trading went, which is what the rule is meant to do.

We also checked whether the budget moves towards the defensive sectors when the market falls. It does, slightly and late: after a 63-day SPY return below −5% the defensive share rose by 0.53 points on average over the next three months, and within the same quarter there is no relation (`tables/dollar_volume_sector_shares.md`). A shift of about one point, arriving after the fall, is not protection. We do not present dollar-volume sizing as a defensive mechanism.

### 4.2 Quality: which of the heavily traded stocks are sound

Novy-Marx (2013) shows that firms with high gross profit relative to assets earn higher subsequent returns, and profitability later became a factor in the five-factor model of Fama and French (2015). Sloan (1996) shows that the cash part of earnings is more persistent than the accrual part, and that firms whose earnings are mostly accruals subsequently underperform. One measure asks how much the business earns on its assets; the other asks whether those earnings arrive as cash. Asness, Frazzini and Pedersen (2019) group both under "quality".

The effect to expect is small. Published anomalies lose more than half of their return after publication (McLean and Pontiff, 2016), most fail to replicate once micro-caps are removed (Hou, Xue and Zhang, 2020), and we select among the largest and most liquid stocks, where mispricing should be smallest. We use quality as a screen, not as the main source of return. Table 6 reports the information coefficient of each signal: the rank correlation, each month, between the signal and next month's return across the pool. The 50/25/25 split gives trading activity half the influence, and divides the other half between how profitably a company uses its assets and whether its earnings arrive in cash. The precise split is our judgment. Nearby splits produced similar design-period Sharpe ratios in the original pooled universe. [Weight sensitivity](tables/f1_structure_neighbours.md)

**Table 6. Average monthly information coefficient in the top-50 pool, 2010–2019** (t-statistic in brackets)

| Signal | 2010–2019 (120 months) | 2010–2014 (60 months) | 2015–2019 (60 months) |
|---|---|---|---|
| Dollar volume | +0.005 (+0.24) | −0.030 (−1.19) | +0.040 (+1.58) |
| Gross profitability | +0.025 (+1.35) | +0.002 (+0.08) | +0.047 (+2.24) |
| Low accruals | +0.035 (+2.18) | +0.030 (+1.32) | +0.040 (+1.74) |
| Composite score 0.50 / 0.25 / 0.25 | +0.021 | −0.011 | +0.053 |

*Source: read-only measurement job on QuantConnect for the F1 pool, 120 months (project 40431537, 3 December 2026); `tables/information_coefficients.md`.*

The two quality signals have a small positive coefficient over the ten years, +0.025 and +0.035. Dollar volume has none on average (+0.005): it was negative in 2010–2014 and positive in 2015–2019. Dollar volume is an exposure whose reward depends on the period, and quality adds a small and steadier tilt. The coefficients were measured in the single pool of F1 and not again inside the sector pools of F3.

### 4.3 Why these five sectors

F3 holds five of the eleven Morningstar sectors: the two where trading and market leadership have concentrated, balanced by the three that are defensive and pay dividends.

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

*Source: monthly target holdings of the QuantConnect backtests of 5 December 2026 (project 40439778); dollar-volume shares and SPY weights from the engine's monthly record of 3 December 2026; `tables/sector_weights.md`.*

F1 and F3 hold almost the same amount of technology and communication services: 58.7% against 56.2% of the book in 2010–2019. The difference is in the rest. F1 put 36.4% of its book into sectors outside the five, mostly into a few very large stocks such as Amazon (9.7% on average) and Bank of America (7.6%), and held 4.9% in the three defensive sectors. F3 holds 43.8% there.

### 4.4 How much room should stock selection have?

When we spread 15 holdings across all eleven sectors, an average of 7.8 sectors contained only one holding in 2010–2019. Restricting the universe to five sectors leaves room to choose among companies within each sector and still gives defensive businesses representation. The cost is a deliberate exposure to those five industries. A rally led by banks or energy can pass the portfolio by.

Holding the number of stocks and the sizing rule fixed gives a direct comparison. Over 2010–2019 the five-sector portfolio earned 14.37% annually against 13.59% for eleven sectors, with Sharpe ratios of 1.07 and 0.98. The 95% interval for the Sharpe difference was −0.17 to +0.35. The return difference was larger after 2020, when technology led, but we had seen those years when we chose the five sectors. Our reason for the restriction is the room it gives stock selection and defensive businesses. These runs show the cost or benefit that accompanied that choice in two particular markets. [Five- and eleven-sector results](tables/grid.md)

Expanding from 15 names to 20 spreads the stock-specific risk further, while giving each selected company less influence. Their design-period Sharpe ratios were 1.07 and 1.06 respectively. We kept 15 for a concentrated portfolio with room for several sectors. When we sized the same names by all three indicators, the seven large technology stocks took less of the book, but annual return fell by 0.86 points in the design decade. We retained dollar-volume sizing to participate in heavily traded leaders. [Design comparisons](tables/grid.md)

### 4.5 How different F3 is from the index

A strategy that selects inside every sector and weights the sectors like the market would be close to an index fund with extra costs. F3 is far from the index by every measure (Table 17, Appendix A). Its sector gap, half the sum of the absolute differences between its sector weights and SPY's, is 47.8% in 2010–2019 and 39.7% in 2020–2026, about five and four times that of the eleven-sector version (9.4% and 10.3%). Its beta to SPY is 0.75 and 0.62, and its tracking error is 7.6% and 12.5% a year. F3 is as far from the index as F1 was, in a different direction: F1's distance came from a few very large stocks, and F3's comes from holding five sectors and none of the other six.

## 5. Risk management

*F3 follows the dollar volume into whatever the market is trading, so its risk is controlled by the size of the position and not by the choice of stocks. The volatility cap is the main control. This section shows what it did in two contrasting declines, in which kind of market it helps and in which it costs, and how concentrated the book is.*

### 5.1 The volatility cap in a crash and a slow decline

Volatility clusters, so recent volatility says something about volatility in the coming days (Engle, 1982; French, Schwert and Stambaugh, 1987), and scaling a position by its recent volatility is a standard way to use this (Barroso and Santa-Clara, 2015; Moreira and Muir, 2017; Harvey et al., 2018). Later studies find that the gain in Sharpe ratio is not reliable out of sample (Cederburg, O'Doherty, Wang and Yan, 2020; Liu, Tang and Zhou, 2019). We do not use the cap to raise the Sharpe ratio. We use it to bound the risk of a concentrated book.

The COVID crash and the slower decline of 2022 show how two portfolios with almost identical average stock exposure can experience very different losses relative to SPY. [Returns and exposure by episode](tables/risk_cases.md)

**Table 8. F3 exposure and losses during the two declines**

| Continuous-run episode | F3 return | SPY return | F3 average equity exposure | Starting exposure | Lowest exposure |
|---|---:|---:|---:|---:|---:|
| Feb 19–Mar 23, 2020 | −14.3% | −33.4% | 48.9% | 98.7% | 24.0% |
| Calendar 2022 | −16.9% | −18.2% | 48.9% | 61.8% | 31.9% |

The COVID row covers the peak-to-trough decline within the longer course stress window. Exposure is the share of account equity held in stocks at the close. [Episode data](tables/risk_cases.md)

- **The Covid crash, February and March 2020.** SPY lost 33.4% in 24 trading days; F3 lost 14.3% and F1 13.2%. F3 entered the episode with 98.7% in stocks and was at 24.0% by 20 March. The same episode shows the cost, because the cap is slow in both directions. The lowest exposure of the year, 15.2%, came on 1 April, after the market had turned, and from the close of 23 March to the close of 30 June SPY gained 38.9% and F3 8.8%.
- **The bear market of 2022.** SPY lost 18.2% over the year; F3 lost 16.9% with an average stock exposure of 48.9%, and F1 lost 19.4%. This is the case the cap handles least well. The decline was slow and its volatility moderate, so about half of the position stayed in place, and the stocks F3 held fell by more than the index.

### 5.2 Calm and volatile markets: where F3 is strong and where it is ordinary

The cap also decides in which kind of rising market F3 does well. Table 9 groups the 17 calendar years by what the market did. Next to F3 it shows an estimate of what F3's own stock book earned before the cap, that is, the same book held at 100% all year. The estimate is backed out of the daily returns of the backtest and the stock exposure at the previous close. It is not a separate backtest, and every figure that rests on it is marked "estimated".

**Table 9. The volatility cap in calm and volatile years** (calendar years 2010–2026; simple averages over the years of each group)

| Kind of year | Years | Average stock exposure | F3, average yearly return | Same book, always fully invested (estimated) | F3 minus fully invested (pp) | SPY | F3 minus SPY (pp) | Years F3 above SPY |
|---|---|---|---|---|---|---|---|---|
| SPY rose, SPY volatility below 15% | 9: 2012, 2013, 2014, 2016, 2017, 2019, 2021, 2023, 2024 | 92.0% | +28.1% | +33.7% | −5.6 | +22.9% | +5.2 | 6 of 9 |
| SPY rose, SPY volatility 15% or more | 6: 2010, 2011, 2015, 2020, 2025, 2026 | 78.0% | +12.1% | +18.1% | −6.0 | +10.6% | +1.5 | 4 of 6 |
| SPY fell | 2: 2018, 2022 | 64.5% | −11.3% | −19.7% | +8.5 | −11.4% | +0.1 | 1 of 2 |

*Source: daily returns and daily stock exposure of the F3 backtests on QuantConnect (project 40439778, run 5 December 2026); `tables/cap_by_market_state.md`. A year is calm when the annualised volatility of SPY's daily returns in that year is below 15%, the target of the cap. Estimated daily return of the stock book = (F3 return − (1 − stock exposure at the previous close) × BIL return) ÷ stock exposure at the previous close.*

- **A steadily rising market is where F3 is strongest.** In the nine years in which SPY rose with volatility below 15%, the average stock exposure was 92.0%. F3 earned 28.1% a year on average against 22.9% for SPY and was ahead in six of the nine years.
- **A volatile rising market is not its strength.** In the six years in which SPY rose with volatility of 15% or more, the cap held the average exposure at 78.0%. The book rose by an estimated 18.1% a year and F3 collected 12.1%, against 10.6% for SPY.
- **In a falling market the cap works for F3.** In the two falling years the average exposure was 64.5%. The book lost an estimated 19.7% a year and F3 lost 11.3%, about the same as SPY (11.4%).

We regard this profile as correct. High volatility is high risk, and holding less when risk is high is what the rule is for. The price is that F3 does not collect a volatile rally in full. Over the whole design period the cap gave up about one point of return a year (14.4% against an estimated 15.5% for the book held in full) and held the maximum drawdown at 17.1% where the book alone would have lost an estimated 25.9%. Since 2020 it has given up about six points a year (20.4% against 26.4%), with a drawdown of 20.2% against an estimated 35.7%.

The cap has worked much harder since 2020. F3 was fully invested, with an exposure of 95% or more, on 69.3% of trading days in 2010–2019 and on 24.4% in 2020–2026. The market was more volatile in the second period, and the book more so: its estimated volatility went from 15.1% to 27.2%, as technology and communication services grew from 56.2% of the book to 70.5%. This is not underperformance against the index: F3 finished ahead of SPY in six of the seven years since 2020. What the cap gives up is part of the rise of F3's own book. In 2023 the book rose by an estimated 66.3% and F3 by 49.3%. Appendix A gives the tables behind this paragraph, a figure of the cap at work in 2020.

In short, F3 should be expected to do best in a market that rises without much volatility, to trail its own book in a volatile rally, and to lose less than its own book in a fall.

### 5.3 Concentration

F3 is a concentrated book by design. Table 10 measures the concentration against F1.

**Table 10. Concentration of the stock book: F3 against F1** (shares of the stock book at the monthly rebalance, averages over months)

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

*Source: monthly target holdings and daily stock exposure of the QuantConnect backtests of 5 December 2026 (project 40439778); `tables/concentration.md`. Seven large technology stocks: Apple, Microsoft, Nvidia, Alphabet, Meta, Amazon and Tesla. Effective number of stocks = 1 ÷ the sum of squared weights.*

- **The seven large technology stocks.** They made up 40.3% of the F3 stock book in 2010–2019 and 52.9% in 2020–2026, against 51.7% and 75.6% for F1 and 10.3% and 27.6% for SPY. F3 cannot hold Amazon or Tesla, which Morningstar classifies as consumer cyclical. As a share of the account, after the cap, the seven stocks were 37.2% and 37.5%.
- **Single names.** The largest position averaged 17.9% and 18.4% of the stock book. A position stood at the 20% cap in 62 of 120 months and in 42 of 84, against 84 of 120 and 76 of 84 for F1.
- **Breadth.** The effective number of stocks is 11.2 and 10.1, against 10.5 and 8.6 for F1, and the five largest positions hold 53.0% and 59.4% of the book.

The sector step reduced the concentration it was meant to reduce: less in the seven largest stocks, and money in three defensive sectors that F1 hardly held. It did not make F3 a diversified portfolio. About half of the book is in five stocks, and since 2020 more than half has been in one sector. That concentration is the source of the return and of the risk, and it is the reason the position is sized by the volatility cap.

**Table 11. Continuous backtests against the S&P 500 ETF (SPY)**

| Period | Portfolio | Annual return | Sharpe | Max drawdown | Daily volatility | 1-day 95% VaR |
|---|---|---:|---:|---:|---:|---:|
| 2010–2019 | F3 | 14.37% | 1.07 | 17.1% | 0.81% | 1.31% |
| 2010–2019 | SPY | 13.46% | 0.90 | 19.3% | 0.93% | 1.54% |
| 2020–2026 | F3 | 20.45% | 1.07 | 20.2% | 1.01% | 1.60% |
| 2020–2026 | SPY | 14.36% | 0.63 | 33.7% | 1.27% | 1.77% |

Annual returns compound daily account values on a 252-session basis. Sharpe uses daily returns in excess of the Treasury-bill ETF BIL. Historical value at risk (VaR) is the daily loss exceeded on 5% of sessions. The reference period runs from January 2, 2020 to December 3, 2026. [Design period](tables/perf_2010_2019.md) · [Reference period](tables/perf_2020_2026.md) · [Risk measures](tables/risk_measures.md)

In both periods F3 has the lowest daily volatility of the three (0.81% and 1.01%, against 0.93% and 1.27% for SPY) and a beta to SPY well below one. Its worst day was −4.3% and −4.4%, against −6.4% and −10.9% for SPY. One measure is not in its favour: in the design period its longest drawdown lasted 13.5 months, against 9.1 for SPY, because the cap that limits the depth of a drawdown also slows the recovery.

## 6. Credit spreads and the earlier bear market

**Why F2 used credit spreads.** When corporate borrowing becomes expensive relative to Treasuries, riskier assets can remain under pressure. F2 halved stock exposure for the next month when the Baa corporate yield less the 10-year Treasury yield exceeded its own one-year average at month end. Spreads can stay elevated into a recovery, making re-entry costly. Applied to F3 over 2010–2019, the switch reduced maximum drawdown from 17.1% to 12.1% and annual return from 14.4% to 11.6%. The team had already examined this rule on historical data when it chose F3’s simpler volatility control. [Switch results](tables/switch_on_f3.md)

### 6.1 F3 through two prolonged declines

The two periods above contain no long bear market. The decade before the design period contains two, so we ran F3, F1 and both with the switch on 2000–2009 with the rules unchanged. The decade is a reference, and no version was chosen on it. Before 2010 the platform has no S&P 500 constituent list, so the universe is the 500 most traded stocks of each day, as in the long-history run of our Round 8 report. The different stock universe limits comparison with the post-2010 backtests.

**Table 12. The longer-horizon comparison before the credit-spread overlay**

| Portfolio | Annual return, 2000–09 | Sharpe | Max drawdown | Dot-com decline | 2007–09 decline |
|---|---:|---:|---:|---:|---:|
| F3 | 0.85% | 0.10 | 48.5% | −41.4% | −19.1% |
| F1 | 0.25% | 0.06 | 51.3% | −44.3% | −15.3% |
| SPY | −1.01% | 0.04 | 55.2% | −32.9% | −46.0% |

The last two columns are period returns from March 2000 through October 2002 and October 2007 through March 2009. [Early-decade results](tables/early_decade.md)

- **When the technology bubble burst, F3 fell more than the index.** From 1 March 2000 to 31 October 2002 SPY lost 32.9% and F3 lost 41.4%, although the volatility cap held its average stock exposure at 40% in 2000 and 38% in 2001. The reason is the sector budget. Technology had 76.9% of the five sectors' dollar volume in 2000 and 70.1% in 2001, and it received 11 of the 15 names in 2000. A budget that follows the trading follows a bubble, on the way up and on the way down. F1, which has no sector step, lost 44.3%.

- **In the decline of 2007–2009 the cap did its job.** From 1 October 2007 to 31 March 2009 SPY lost 46.0% and F3 lost 19.1%.

Before BIL was listed in May 2007, residual cash earned no interest. [Early-decade backtests](tables/early_decade.md)

## 7. Implementation

### 7.1 Trading costs

**How much return survives trading costs?** F3 charges 10 basis points per side on every trade, including BIL. At that rate it earned 14.37% annualized during 2010–2019. At 30 basis points the return fell to 13.47%, against 13.46% for buy-and-hold SPY. That nearly eliminated the design-period benchmark advantage. The large-cap universe and retention rule help control turnover, but the backtest uses a flat fee and does not measure F3’s capacity or model closing-auction market impact. [Cost sensitivity](tables/costs.md)

**Table 13. How execution costs affect the benchmark advantage, 2010–2019**

| Portfolio | Cost per side | Annual return | Excess over SPY (pp) | Sharpe | Max drawdown |
|---|---:|---:|---:|---:|---:|
| F3 | 10 bp | 14.37% | +0.91 | 1.07 | 17.05% |
| F3 | 20 bp | 13.92% | +0.46 | 1.04 | 17.20% |
| F3 | 30 bp | 13.47% | +0.01 | 1.01 | 17.36% |
| SPY | Buy and hold | 13.46% | — | 0.90 | 19.35% |

In the base run, stock purchases and sales together amounted to 2.61 times account equity per year. That is why charging an extra 10 basis points on each trade can cost considerably more than 10 basis points of annual portfolio return. At the highest charge, the drawdown advantage persisted even as excess return nearly disappeared. SPY is measured without trading costs. [Fees and turnover](tables/costs.md)

### 7.2 Data integrity and look-ahead control

- **Prices and timing.** Signals use data to the previous close. Orders are decided at 10:00 a.m. and fill at the same day's close. Nothing is traded on the bar that produced the signal.
- **Fundamentals and universe.** Accounting items come from the most recent annual report and enter the score only after its filing date. S&P 500 membership is taken from the platform's dated constituent lists. If the list is not available on the first day of a backtest, the book is built on the first day it is; this affects one course window (Section 3.1).
- **Sector labels.** The Morningstar sector codes on the platform are today's classification applied to all history. A company that changed sector is placed in its present sector in every year. We cannot remove this from the data we have, and the effect on the historical weights is uncertain.

- **Reproducibility.** The platform revises its price and fundamental data. Every F3 result in this report comes from backtests run on 5 December 2026, versions that are compared were run in the same batch, and the repository lists the backtest identifiers.

### 7.3 Code

F3 is delivered as one QuantConnect project, `R9 F3 Final` (project 40528275), with a single file, `main.py`, of about 630 lines. It contains only what F3 needs. Two project parameters, `start` and `end`, set the dates, so no code is edited between backtests. All numbers of the strategy sit in one block of named constants at the top of the file, and the functions follow the order of Section 2: `build_book` builds the monthly book, `quality_factors` reads the two accounting measures from reports already filed, `volatility_cap` returns the stock exposure, and `place_orders` trades at the close and charges the fee. Each run logs one line per monthly book and a summary of return, Sharpe ratio, drawdown, exposure and fees.

Across two continuous backtests and all six course windows, the delivered code reproduced the research engine’s 8,856 orders by symbol, time, quantity, and fill price. [Delivered code](../round9/f3/code/main.py) · [Backtest catalog](tables/backtests_used.md) · [Additional run records](tables/backtests_more.md)

### 7.4 Live paper trading with F2

The course asks for at least one week of paper trading. Our account was deployed on QuantConnect paper trading on 3 December 2026, two days before F3 was chosen, so it runs the earlier version F2 (F1 with the credit-spread switch), and the team decided to leave it on F2 for the week (project `R8 F2 Paper`, 40430674; USD 10 million of virtual money). The week ends at the close of 11 December. This section records the account up to 5 December.

On 4 December at 10:00 the strategy built its book from the signals of 30 November. The switch was off, and the volatility cap set the stock exposure at 19.10%. The 15 names and their weights were the same as in a calculation we had made before the deployment. The strategy submitted 16 market-on-close orders, 15 stocks and BIL, and all 16 filled in full at the close. Fees were USD 9,894.65, which is 10 basis points of the USD 9,894,652.05 traded. At the end of the day the account held 19.01% in stocks, 80.03% in BIL and 0.96% in cash.

The first day also showed one difference from a backtest. The paper broker filled the closing orders at the price of the one-minute bar ending at 15:59, the last bar it had when the clock reached 16:00. A backtest fills at the official close. Against the bar ending at 16:00 the fills were 0.05% higher, weighted by position, so paper results and backtest results will differ by small amounts of this kind.

The available account record covers the first trading day. The full-week F2 benchmark comparison and the blind course window remain outstanding.

## 8. Parameters and overfitting control

### 8.1 Origins of the parameters

**Table 14. Origin of the parameters, by how they were set**

| How it was set | Parameters |
|---|---|
| Fixed in the first protocol, before any backtest | Universe of S&P 500 constituents; 63-day dollar-volume window; composite weights 0.50 / 0.25 / 0.25; 20% cap per name; 21-day volatility window; 0.10 threshold between rebalances; monthly rebalancing |
| Passed a screen written in advance | Gross profitability and low accruals, the two of 18 literature factors that passed |
| Inherited from F1, where they were set on in-sample data in early rounds | 15 names (chosen from 15, 20, 25 and 30); a pool of 50 candidates for 15 names; the keep range of twice the holdings; sizing by dollar volume; the 15% volatility target |
| Written in the Round 9 protocol before the backtests | Sector budget by dollar volume; slots by largest remainder, at least one per sector; a sector's pool = slots × 10 ÷ 3 |
| Chosen by the team in Round 9 with results on the table | Five sectors and not all eleven; 15 names and not 20 in the sector versions (Sections 3.3 and 4.4) |

The 63-day window measures sustained trading activity over roughly a quarter. A 21-day volatility window responds to more recent moves. The 20% stock ceiling limits any holding to three times an equal share, while the 10-percentage-point exposure band limits small trades. The 15% annual volatility target expresses our risk tolerance. Raising the target increased drawdown in the sensitivity runs. [Parameter definitions](../round9/f3/code/README.md) · [Sensitivity results](tables/f1_structure_neighbours.md)

### 8.2 How we tried to avoid fooling ourselves

1. **Rules before runs.** For each round we wrote a protocol listing the candidates and what would be reported, and only then submitted backtests. Changes were appended as dated amendments that state what had already been seen.
2. **One design period.** The sector step was designed on 2010–2019, the period our professor allowed for training. The eight combinations were run on 2020–2026 only after they had been defined, and nothing was changed afterwards. We chose among them with both periods on the table, which is why we call 2020–2026 a reference.
3. **Every attempt logged.** Each version and period has a row in an attempts file with its backtest identifier, including the runs that failed ([run catalog](tables/backtests_more.md)).
4. **Same data for every comparison.** The platform revised some price and fundamental data during the project, so versions that are compared with each other were run in one batch on one day.
5. **Differences reported with intervals.** Sharpe-ratio differences carry 95% intervals from a paired circular block bootstrap of daily returns with 21-day blocks and 5,000 draws (Künsch, 1989; Politis and Romano, 1994; Ledoit and Wolf, 2008). Sharpe ratios are estimated with considerable error (Lo, 2002), and trying many versions raises the bar for any single one (White, 2000; Harvey, Liu and Zhu, 2016; Bailey, Borwein, López de Prado and Zhu, 2016).

**Table 15. Sharpe-ratio differences with 95% intervals**

| Comparison | 2010–2019 | 2010–2014 | 2015–2019 | 2020–2026 (reference) |
|---|---|---|---|---|
| F3 minus F1 | +0.12 [−0.13, +0.38] | +0.30 [−0.04, +0.64] | −0.06 [−0.45, +0.32] | +0.16 [−0.17, +0.48] |
| F3 minus SPY | +0.17 [−0.15, +0.48] | +0.19 [−0.29, +0.65] | +0.16 [−0.28, +0.57] | +0.44 [−0.07, +0.89] |
| F1 minus SPY | +0.05 [−0.26, +0.36] | −0.11 [−0.57, +0.33] | +0.22 [−0.21, +0.66] | +0.28 [−0.31, +0.79] |
| Five sectors minus eleven sectors (15 names, dollar-volume sizing) | +0.09 [−0.17, +0.35] | +0.19 [−0.15, +0.53] | −0.01 [−0.41, +0.38] | +0.47 [+0.17, +0.76] |
| 15 names minus 20 names (five sectors, dollar-volume sizing) | +0.01 [−0.09, +0.11] | −0.02 [−0.14, +0.08] | +0.05 [−0.10, +0.22] | +0.17 [−0.04, +0.37] |
| Three-indicator sizing minus dollar-volume sizing (five sectors, 15 names) | −0.05 [−0.14, +0.03] | −0.07 [−0.21, +0.06] | −0.03 [−0.13, +0.07] | −0.07 [−0.19, +0.04] |

*Source: daily returns of the QuantConnect backtests of 5 December 2026 (project 40439778); `tables/sharpe_differences.md`. An interval that includes zero means the two versions cannot be told apart.*

Of the 24 intervals in Table 15, one excludes zero: five sectors against eleven in 2020–2026. Every other comparison, including F3 against F1 and F3 against SPY in the design period, is inside the noise. We therefore make no claim that F3 has a higher Sharpe ratio than F1. The claims we do make are about the book: which sectors it holds, how concentrated it is, and how it behaved in the falls of Section 5.

## 9. Conclusion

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

- Amihud, Y. (2002). Illiquidity and stock returns: cross-section and time-series effects. *Journal of Financial Markets*, 5(1), 31–56. https://doi.org/10.1016/S1386-4181(01)00024-6
- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2019). Quality minus junk. *Review of Accounting Studies*, 24(1), 34–112. https://doi.org/10.1007/s11142-018-9470-2
- Bailey, D., Borwein, J., López de Prado, M., & Zhu, Q. J. (2016). The probability of backtest overfitting. *The Journal of Computational Finance*. https://doi.org/10.21314/JCF.2016.322
- Barber, B. M., & Odean, T. (2008). All that glitters: the effect of attention and news on the buying behavior of individual and institutional investors. *Review of Financial Studies*, 21(2), 785–818. https://doi.org/10.1093/rfs/hhm079
- Barroso, P., & Santa-Clara, P. (2015). Momentum has its moments. *Journal of Financial Economics*, 116(1), 111–120. https://doi.org/10.1016/j.jfineco.2014.11.010
- Beber, A., Brandt, M. W., & Kavajecz, K. A. (2011). What does equity sector orderflow tell us about the economy? *Review of Financial Studies*, 24(11), 3688–3730. https://doi.org/10.1093/rfs/hhr067
- Bessembinder, H. (2018). Do stocks outperform Treasury bills? *Journal of Financial Economics*, 129(3), 440–457. https://doi.org/10.1016/j.jfineco.2018.06.004
- Brennan, M. J., Chordia, T., & Subrahmanyam, A. (1998). Alternative factor specifications, security characteristics, and the cross-section of expected stock returns. *Journal of Financial Economics*, 49(3), 345–373. https://doi.org/10.1016/S0304-405X(98)00028-2
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). On the performance of volatility-managed portfolios. *Journal of Financial Economics*, 138(1), 95–117. https://doi.org/10.1016/j.jfineco.2020.04.015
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

The chart follows the portfolio through individual calendar years. [Yearly returns](tables/yearly_returns.md)

![Figure 3. Calendar-year returns of SPY, F1 and F3, 2010–2026.](figures/yearly.png)

**Figure 3. Calendar-year returns of SPY, F1 and F3, 2010–2026.** Years are cut from the two continuous backtests; 2026 ends on 3 December.

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026); `tables/yearly_returns.md`.*

### A.2 Dollar volume by sector (Section 4.1)

Table 16 gives the numbers behind Figure 2.

**Table 16. Dollar-volume shares of the five sectors and the split of the F3 sector budget**

| Period | Technology | Communication services | Healthcare | Consumer defensive | Utilities | Five sectors together | F3 budget: technology + communication | F3 budget: three defensive sectors |
|---|---|---|---|---|---|---|---|---|
| 2010–2013 | 22.1% | 6.3% | 10.4% | 6.9% | 2.7% | 48.3% | 59% | 41% |
| 2014–2017 | 16.3% | 9.8% | 13.6% | 7.2% | 2.9% | 49.8% | 52% | 48% |
| 2018–2021 | 22.3% | 10.5% | 11.4% | 5.8% | 2.6% | 52.7% | 62% | 38% |
| 2022–2026 | 33.3% | 8.8% | 9.0% | 4.7% | 2.2% | 57.9% | 72% | 28% |
| 2026 only | 42.2% | 9.1% | 7.4% | 3.8% | 2.1% | 64.6% | 79% | 21% |

*Source: monthly sector dollar-volume shares recorded by the QuantConnect backtests of 5 December 2026 (project 40439778), averages of the monthly values; `tables/dollar_volume_sector_shares.md`. Sector labels are today's Morningstar classification applied to all history.*

### A.3 Distance from the index

**Table 17. Distance from SPY: F3, F1 and the eleven-sector version**

| Version | Period | Daily correlation with SPY | Beta | Tracking error | Sector gap | Stock gap | Annualised return minus SPY (pp) | Calendar years above SPY |
|---|---|---|---|---|---|---|---|---|
| F3 | 2010–2019 | 0.86 | 0.75 | 7.6% | 47.8% | 82.0% | +0.9 | 5 of 10 |
| F1 | 2010–2019 | 0.86 | 0.84 | 7.8% | 42.7% | 79.0% | +0.6 | 6 of 10 |
| Eleven sectors, 15 names | 2010–2019 | 0.90 | 0.82 | 6.5% | 9.4% | 81.8% | +0.1 | 5 of 10 |
| F3 | 2020–2026 | 0.78 | 0.62 | 12.5% | 39.7% | 72.0% | +6.1 | 6 of 7 |
| F1 | 2020–2026 | 0.75 | 0.62 | 13.5% | 45.6% | 66.4% | +3.6 | 4 of 7 |
| Eleven sectors, 15 names | 2020–2026 | 0.79 | 0.63 | 12.3% | 10.3% | 71.3% | −2.7 | 2 of 7 |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026); `tables/versus_index.md`. Sector gap = half the sum of absolute differences between the version's sector weights and SPY's; stock gap = the same over all constituents; 0 means identical to the index and 100% means no overlap.*

### A.4 The volatility cap (Section 5.2)

**Table 18. F3 as run, the same book always fully invested (estimated), and SPY**

| Period | Series | Annualised return | Sharpe | Maximum drawdown | Annualised volatility |
|---|---|---|---|---|---|
| 2010–2019 | F3 as run | 14.4% | 1.07 | 17.1% | 12.9% |
| 2010–2019 | Same book, always fully invested (estimated) | 15.5% | 1.00 | 25.9% | 15.1% |
| 2010–2019 | SPY | 13.5% | 0.90 | 19.3% | 14.7% |
| 2020–2026 | F3 as run | 20.4% | 1.07 | 20.2% | 16.1% |
| 2020–2026 | Same book, always fully invested (estimated) | 26.4% | 0.90 | 35.7% | 27.2% |
| 2020–2026 | SPY | 14.4% | 0.63 | 33.7% | 20.1% |

*Source: as Table 9; `tables/cap_effect.md`. The fully invested series holds the estimated stock-book return at 100% every day; turnover and fees are left as in the backtest. Sharpe over the BIL return.*

**Table 19. Why the cap has worked harder since 2020**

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

*Source: as Table 9; monthly target holdings of the same backtests; `tables/cap_effect.md`. Volatility = standard deviation of daily returns × √252.*

![Figure 4. The volatility cap in 2020.](figures/cap_covid.png)

**Figure 4. The volatility cap in 2020.** (a) Value of SPY and F3, 2 January 2020 = 100. (b) Volatility of the F3 stock book over the past 21 trading days, annualised, estimated from the daily returns of the backtest; the dashed line is the 15% target. (c) Stock exposure of F3 at the close. Dotted vertical lines mark SPY's closing high on 19 February and its closing low on 23 March. The figure uses the continuous backtest that starts on 2 January 2020, not the stand-alone course window of Section 3.1.

*Source: QuantConnect native backtest (project 40439778, run 5 December 2026); `tables/cap_effect.md`; `figures/source_data/cap_covid.csv`. The rule itself looks at the past 21 days of the book held on the day (Section 2.4), so panel (b) approximates what the rule saw.*

### A.5 Concentration and risk measures (Section 5.3)

The figure tracks the concentration of the seven large technology stocks before and after the volatility cap.

![Figure 5. Weight of the seven large technology stocks, 2010–2026.](figures/concentration.png)

**Figure 5. Weight of the seven large technology stocks, 2010–2026.** (a) Share of the stock book at each monthly rebalance. (b) Share of the account, after the volatility cap. The dashed vertical line separates the two backtests.

*Source: as Table 10; SPY weights from the engine's monthly record; `figures/source_data/concentration.csv`.*

## Appendix B. Definitions

- **Period return**: total return over the window, from daily closing equity.
- **Annualised return**: (1 + period return)^(252 ÷ trading days) − 1.
- **Sharpe ratio**: annualised mean divided by annualised standard deviation of daily returns in excess of the daily return of BIL.
- **Maximum drawdown**: largest decline from a running peak of daily equity, the starting value included.
- **Drawdown duration**: longest run of consecutive trading days below a previous peak, divided by 21, in months.
- **Daily volatility**: standard deviation of daily returns. Annualised volatility is the same figure × √252.
- **1-day VaR**: the loss exceeded on 5% (or 1%) of trading days in the period, from the empirical distribution.
- **Hit ratio**: share of days (or months) with a positive return.
- **Stock book**: the 15 stocks at their monthly target weights, before the volatility cap. **Stock exposure**: value of the stock holdings ÷ account equity at the close. The number of shares is set at 10:00 from the previous close and the order fills at the close, so on a day when the book rises the recorded exposure can be slightly above 100% (at most 101.7% in the two F3 backtests). F1 shows the same pattern.
- **Seven large technology stocks**: Apple, Microsoft, Nvidia, Alphabet, Meta, Amazon and Tesla.
- **Effective number of stocks**: 1 ÷ the sum of squared weights in the stock book.
- **Sector gap, stock gap**: half the sum of absolute differences between the weights of a version and those of SPY, by sector and by stock; 0 means identical to the index and 100% means no overlap.
- **Information coefficient (IC)**: cross-sectional rank correlation between a signal and the next month's return.
- **Guideline items**: the course's four guidelines (maximum drawdown below 10%, drawdown duration below four months, Sharpe ratio of at least 0.6, daily volatility below 1%) in the in-sample window and the three out-of-sample windows, 16 items in all.
- **Estimated**: a figure backed out of the daily returns and the daily stock exposure of a backtest (Section 5.2). It is not a separate backtest.
- **SPY**: buy-and-hold of the SPDR S&P 500 ETF on adjusted closes over the same trading days, without costs.
- **Design period, reference period, reference decade**: 2010–2019, on which the sector step was designed; 2 January 2020 to 3 December 2026, run afterwards with nothing changed; and 2000–2009, run as a reference on a different universe (Section 6.1).
- **Precision**: every F3 figure is computed from the daily account values of the backtests; F1 and SPY are computed from daily returns stored to five decimals. F3's maximum drawdown in 2010–2019 is 17.051% and prints as 17.1%, the figure the platform itself shows.
