# Dollar Volume, Quality and Sector Balance

## A long-only U.S. large-cap strategy (F3)

**Math 585 Final Project Research Report**

Team 5: Advait Bhaskar Pandit, Ethan Cheng, Haici Song, Zhengyue Guo

Duke University

December 7, 2026

---

## Executive summary

> **Key takeaways**
>
> - **What F3 is.** A long-only strategy in the most heavily traded S&P 500 stocks of five sectors: technology, communication services, healthcare, consumer defensive and utilities. Each sector receives money in proportion to its dollar volume. The book holds 15 names, picked inside each sector by a composite of dollar volume, gross profitability and low accruals, and sized by dollar volume. A 15% volatility cap decides how much is held, and the rest waits in Treasury bills.
> - **Scorecard.** On the course's six windows F3 meets 9 of the 16 guideline items and passes both stress tests, whether a window is started on its own or cut from the continuous backtest. SPY meets 10 and our earlier version F1 meets 9. F3 is ahead of SPY in the in-sample window and in the two rising out-of-sample windows, and it loses 14.3% or 14.7% against 20.2% in the falling one. In the two stress windows its maximum drawdown is between 13.0% and 15.0%, against 18.8% and 33.7% for SPY.
> - **The two long periods.** In the design period, 2010–2019, F3 earned 14.4% a year with a Sharpe ratio of 1.07 and a maximum drawdown of 17.1%, against 13.5%, 0.90 and 19.3% for SPY. From 2 January 2020 to 3 December 2026, a period run afterwards with nothing changed and shown as a reference, it earned 20.4% a year with 1.07 and 20.2%, against 14.4%, 0.63 and 33.7%.
> - **What the sector step changed.** Our professor asked us to spread the holdings across sectors. Compared with F1, the seven large technology stocks fell from 51.7% of the stock book to 40.3% in 2010–2019 and from 75.6% to 52.9% in 2020–2026, and the three defensive sectors rose from 4.9% of the book to 43.8% in 2010–2019. The book became less volatile, 12.9% a year against 14.4%, so the cap let it hold more stock: 92.2% on average against 85.4%.
> - **Where F3 is strong and where it is ordinary.** The cap makes F3 a strategy for a steadily rising market. In the nine years of 2010–2026 in which SPY rose with volatility below 15%, F3 earned 28.1% a year on average against 22.9% for SPY. In the six years in which SPY rose with higher volatility it earned 12.1% against 10.6%, because the cap held the position at 78.0% on average. In the two falling years it lost 11.3% a year on average, about the same as SPY (11.4%).
> - **What we do not claim.** The Sharpe-ratio differences between F3, F1 and SPY are inside the statistical noise in both periods. The years since 2020 are a reference and not an untouched test, because we chose F3 with both periods on the table. The book is still concentrated, with about half of it in five stocks. In an earlier decade run as a reference, 2000–2009, F3 fell more than SPY when the technology bubble burst (41.4% against 32.9%), because the sector budget had followed the trading into technology. The credit-spread switch of our earlier version F2 is not part of F3; Section 6 discusses it.

Table 1 summarises the rules and Table 2 gives the scorecard.

**Table 1. F3 at a glance**

| Item | F3 |
|---|---|
| Universe | S&P 500 constituents of the day; one share class per company |
| Sectors held | Technology, communication services, healthcare, consumer defensive and utilities (Morningstar sectors) |
| Sector budget | The sector's share of the five sectors' 63-day average dollar volume |
| Names | 15 in total, split between the sectors in proportion to their budgets; at least one per sector |
| Candidate pool | In each sector, its most traded stocks: slots × 10 ÷ 3, rounded up |
| Selection signal | Composite score = 0.50 × dollar volume + 0.25 × gross profitability + 0.25 × low accruals (percentile ranks within the pool); a holding is kept while it ranks within twice the sector's slots |
| Weights | Within a sector proportional to dollar volume; 20% cap per stock |
| Rebalancing | Monthly: signal at month-end, trade at the close of the next trading day |
| Risk control | Volatility cap: stock exposure = min(1, 15% ÷ annualised 21-day volatility of the book), checked every day; the rest is held in BIL |
| Leverage, shorting | None |
| Costs in backtests | 10 basis points per side on every trade, including BIL |
| Earlier versions | F1 = no sector step: one pool of the 50 most traded stocks, 15 names. F2 = F1 + credit-spread switch (Section 6) |

*Source: the strategy rules (Section 2 and Appendix A); delivered code in QuantConnect project `R9 F3 Final`.*

**Table 2. Scorecard of F3 on the six course windows, in both ways of running a window** (period return / Sharpe ratio / maximum drawdown)

| Strategy | In-sample<br>2015-01-01 to 2020-01-01 | OOS A<br>2024-01-01 to 2024-07-01 | OOS B<br>2022-04-01 to 2022-10-01 | OOS C<br>2026-05-01 to 2026-11-01 | Covid stress<br>2020-02-01 to 2020-08-01 | Liberation Day stress<br>2025-01-01 to 2025-07-01 | Guidelines met (of 16) | of which in the three OOS windows (of 12) | Stress tests passed |
|---|---|---|---|---|---|---|---|---|---|
| SPY | +72.8% / 0.82 / 19.3% | +15.5% / 2.29 / 5.4% | −20.2% / −1.72 / 21.1% | +5.7% / 0.66 / 4.5% | +2.5% / 0.32 / 33.7% | +6.0% / 0.43 / 18.8% | 10 | 8 | 2 of 2 |
| F3, separate start | +86.1% / 0.96 / 17.1% | +40.2% / 3.95 / 6.7% | −14.3% / −1.99 / 14.7% | +14.4% / 1.44 / 6.9% | +1.9% / 0.26 / 15.0% | +2.7% / 0.15 / 13.0% | 9 | 7 | 2 of 2 |
| F3, cut from long run | +88.8% / 0.98 / 17.1% | +38.1% / 3.73 / 7.0% | −14.7% / −2.05 / 15.3% | +12.4% / 1.23 / 6.4% | +5.3% / 0.61 / 14.9% | +2.5% / 0.13 / 13.9% | 9 | 7 | 2 of 2 |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026); `tables/scorecard_summary.md`. The rows are those of Tables 7 and 8 in Section 3.1, which also give F1. Separate start: one backtest per window with USD 10 million in cash on the first day, as the course runs a window. Cut from long run: the same trading days taken from the continuous backtests. Guidelines: maximum drawdown below 10%, drawdown duration below 4 months, Sharpe ratio of at least 0.6 and daily volatility below 1%, in the in-sample and the three out-of-sample windows; period return above −15% in the two stress windows.*

No version meets every guideline, and neither does SPY. F3 misses seven of the 16 items: maximum drawdown and drawdown duration in the in-sample window, daily volatility in the two rising windows, and drawdown, duration and Sharpe ratio in OOS B, a window in which the market fell throughout. The two ways of running a window tell the same story; for F3 they differ by between −3.43 and +2.09 percentage points of period return.

The rest of the report explains how we arrived at these rules (Section 1), states them exactly (Section 2), reports the results (Section 3), gives the reasoning behind the selection and the sector step (Section 4) and the risk management (Section 5), discusses the credit-spread switch (Section 6), and then covers implementation and paper trading, parameters, what we tried and dropped, and the limits of our evidence (Sections 7 to 10).

---

## 1. The idea and how the research unfolded

*The strategy grew in four steps: follow the dollar volume, screen for quality, cap the volatility, and spread the book over five sectors. Each step answers a weakness we found in the one before. The fourth step is new in this round and gives the version we call F3.*

### 1.1 The starting point: follow the dollar volume

Our first observation was simple. In the U.S. large-cap market a small group of very heavily traded companies accounts for a large share of index performance and of investor attention. Bessembinder (2018) documents the long-run version of this fact: most of the net wealth created by U.S. stocks since 1926 comes from a small fraction of listed companies. If leadership is this concentrated, a portfolio that holds the current leaders should take part in most of the market's gains.

Dollar volume, the 63-day average of price times shares traded, is a direct way to find those leaders. It combines size, turnover and attention in one number, it is available every day without revision, and the stocks it selects are the cheapest in the market to trade. Our first version held the 15 S&P 500 stocks with the highest dollar volume and weighted them by dollar volume. Our view has not changed since: the opportunities are where the dollar volume is, in a falling market as well, provided the size of the position is kept under control.

### 1.2 First finding: dollar volume needs a quality screen

Dollar volume says that a stock is in play. It does not say why. A stock can be heavily traded because the business is strong, or because it is the subject of a story that later fades. We therefore looked for signals that describe the business itself, and screened 18 factors from the literature with rules written before the test. Two passed: gross profitability (gross profit over total assets; Novy-Marx, 2013) and low accruals (the share of earnings backed by cash; Sloan, 1996). A composite score puts half of its weight on dollar volume and one quarter on each of the two. The version built on it is **F1**: the 50 most traded stocks are the candidates, 15 are held, and the money is split by dollar volume.

### 1.3 Second finding: the size of the position has to be controlled

A book of 15 market leaders is more volatile than the index and falls harder when leadership reverses. No selection rule we tested removes that risk, because it comes from holding leaders in the first place. We therefore control how much is held. When the book's recent volatility is above 15% a year, the stock position is scaled down in proportion and the rest waits in short-term Treasury bills. On 2010–2019 the F1 book held without this cap had a maximum drawdown of 29.6%; with the cap it was 18.9% (Section 8.2).

### 1.4 Third finding: the book has to be spread over sectors

F1 chooses from one list of 50 stocks, so nothing stops it from filling the book from one corner of the market. That is what happened. The seven large technology stocks made up 51.7% of the F1 stock book on average in 2010–2019 and 75.6% in 2020–2026. Healthcare received 2.8% and consumer defensive 2.0% in the first period, and F1 never held a utility. Our professor's comment on 3 December was to spread the holdings across sectors and to apply the same strategy inside each sector.

**F3** does this. It holds five sectors: two that have led the market (technology and communication services) and three defensive, dividend-paying ones (healthcare, consumer defensive and utilities). Each sector receives money in proportion to its dollar volume, and the F1 selection runs inside each sector. Dollar volume therefore does three jobs in F3: it defines the candidates, it sizes the sectors and it sizes the stocks (Section 4.1). The volatility cap is unchanged.

Table 3 summarises the steps.

**Table 3. The research path**

| Step | Question | What we did | What we kept |
|---|---|---|---|
| 1 | Where are the returns? | Held the most heavily traded large caps | Dollar volume as the main line |
| 2 | Which leaders are sound? | Screened 18 literature factors inside the pool | Gross profitability and low accruals in one composite score |
| 3 | How do we survive volatility? | Tested volatility caps, stop-losses, drawdown rules and trend filters | The 15% volatility cap (F1) |
| 4 | What about a long bear market? | Tested trend lines and three macro switches | A credit-spread switch (F2); kept as a discussion in Section 6 |
| 5 | How do we spread the book across sectors? | Compared eight combinations of sector set, number of names and sizing rule | Five sectors, sector money by dollar volume, 15 names (F3) |

*Source: authors' project records.*

Step 4 produced an earlier version, F2, which halves the position when credit spreads are elevated. F3 does not use that switch. Section 6 discusses it and reports what it does on top of F3. Most of the rules we tested in Steps 3 to 5 were not adopted; Section 9 discusses them and Appendix C lists them.

---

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

Tables 4 and 5 show the book that F3 built on the first trading day of December 2019, from the signals of 29 November.

**Table 4. From sector dollar volume to slots, December 2019**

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

**Table 5. The whole book in December 2019: F3 and F1** (share of the stock book, %)

| Sector | F3 | F1 |
|---|---|---|
| Technology | 39.5%: Apple 16.8, Microsoft 8.7, AMD 5.0, Nvidia 4.7, Micron 2.6, Qualcomm 1.8 | 54.0%: Apple 20.0, Microsoft 10.4, AMD 6.0, Nvidia 5.6, Intel 3.2, Micron 3.1, Cisco 3.0, Adobe 2.6 |
| Communication services | 18.8%: Facebook 7.3, Netflix 6.9, Alphabet 4.6 | 13.9%: Facebook 8.5, Alphabet 5.4 |
| Healthcare | 23.1%: UnitedHealth 9.0, Johnson & Johnson 8.4, Merck 5.7 | 3.2%: Johnson & Johnson 3.2 |
| Consumer defensive | 12.1%: Procter & Gamble 6.8, Walmart 5.3 | 2.0%: Walmart 2.0 |
| Utilities | 6.6%: NextEra Energy 6.6 | — |
| Other sectors | not held | 27.0%: Amazon 17.3, Bank of America 5.3, JPMorgan Chase 4.4 |

*Source: month records of the F3 and F1 backtests on QuantConnect (project 40439778, run 5 December 2026); `tables/example_2019_12.md`.*

The same month shows what the sector step changes. F1 put 54.0% of its book in technology, 3.2% in one healthcare stock, and 27.0% in Amazon and two banks, three stocks from sectors that F3 does not hold. F3 put 39.5% in technology and 41.7% in the three defensive sectors. Nine of the 15 names are in both books; the six that only F3 holds are UnitedHealth, Netflix, Procter & Gamble, NextEra Energy, Merck and Qualcomm. After the volatility cap, the stock exposure at that day's close was 100.0% for F3 and 99.9% for F1.

### 2.4 The volatility cap

The cap looks at the book, the 15 stocks at their target weights, and asks how volatile it has been over the last 21 trading days.

> Stock exposure = min(1, 15% ÷ annualised 21-day volatility of the book)

A book running at 15% volatility or less is held in full. At 30% volatility half is held; at 60%, a quarter. The same formula scales the position back up as volatility falls. The calculation is repeated every day at 10:00. To avoid trading on noise, the exposure is changed only when the new figure differs from the exposure in force by more than 0.10, or on the monthly rebalance day. All holdings are scaled by the same factor and the proceeds go to BIL.

### 2.5 Entry, exit and re-entry

Names change only on the first trading day of a month. Between those days only the overall exposure moves. Table 6 gives the conditions with real examples.

**Table 6. Entry, exit, re-entry and scaling in F3**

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

---

## 3. Results

*F3 is reported on the six course windows, on two long periods and year by year. The design period, 2010–2019, is the one on which the sector step was built. The years from 2020 were run afterwards with nothing changed, and we show them as a reference.*

### 3.1 The six course windows, run in two ways

The course scores a strategy on six fixed windows: an in-sample window, three windows it labels out of sample, and two stress windows. We ran every window in two ways.

- **Separate start.** One backtest per window. The account starts with USD 10 million in cash on the first day of the window and buys its first book at that day's close. This is how the course runs a window.
- **Cut from the continuous backtest.** The same trading days taken out of the long backtests of Sections 3.2 and 3.3. The strategy enters the window already holding last month's book.

The rules, the data, the costs and the parameters are the same in both. Only the starting state differs. Table 7 is the scorecard in the course's way, and Table 8 shows what a strategy that was already running did on the same days. The in-sample window lies inside the design period; the other five lie in the years from 2020, which we show as a reference.

**Table 7. Scorecard on the six course windows, each window started on its own** (period return / Sharpe ratio / maximum drawdown)

| Strategy | In-sample<br>2015-01-01 to 2020-01-01 | OOS A<br>2024-01-01 to 2024-07-01 | OOS B<br>2022-04-01 to 2022-10-01 | OOS C<br>2026-05-01 to 2026-11-01 | Covid stress<br>2020-02-01 to 2020-08-01 | Liberation Day stress<br>2025-01-01 to 2025-07-01 | Guidelines met (of 16) | of which in the three OOS windows (of 12) | Stress tests passed |
|---|---|---|---|---|---|---|---|---|---|
| SPY | +72.8% / 0.82 / 19.3% | +15.5% / 2.29 / 5.4% | −20.2% / −1.72 / 21.1% | +5.7% / 0.66 / 4.5% | +2.5% / 0.32 / 33.7% | +6.0% / 0.43 / 18.8% | 10 | 8 | 2 of 2 |
| F1 | +118.9% / 1.09 / 18.8% | +23.8% / 2.37 / 9.3% | −12.1% / −1.72 / 13.0% | +10.6% / 1.05 / 7.9% | +6.5% / 0.71 / 15.6% | +3.8% / 0.28 / 13.2% | 9 | 7 | 2 of 2 |
| F3 | +86.1% / 0.96 / 17.1% | +40.2% / 3.95 / 6.7% | −14.3% / −1.99 / 14.7% | +14.4% / 1.44 / 6.9% | +1.9% / 0.26 / 15.0% | +2.7% / 0.15 / 13.0% | 9 | 7 | 2 of 2 |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026), one backtest per window and version; `tables/course_windows.md`. Guidelines: maximum drawdown below 10%, drawdown duration below 4 months, Sharpe ratio of at least 0.6 and daily volatility below 1%, in the in-sample and the three out-of-sample windows; period return above −15% in the two stress windows. They are guidelines, not hard limits. Our Round 8 report gave +118.0% for F1 in the in-sample window where this batch gives +118.9%, because the platform's data changed between the two runs.*

**Table 8. The same trading days cut from the continuous backtests** (period return / Sharpe ratio / maximum drawdown)

| Strategy | In-sample<br>2015-01-01 to 2020-01-01 | OOS A<br>2024-01-01 to 2024-07-01 | OOS B<br>2022-04-01 to 2022-10-01 | OOS C<br>2026-05-01 to 2026-11-01 | Covid stress<br>2020-02-01 to 2020-08-01 | Liberation Day stress<br>2025-01-01 to 2025-07-01 | Guidelines met (of 16) | of which in the three OOS windows (of 12) | Stress tests passed |
|---|---|---|---|---|---|---|---|---|---|
| SPY | +72.8% / 0.82 / 19.3% | +15.5% / 2.29 / 5.4% | −20.2% / −1.72 / 21.1% | +5.7% / 0.66 / 4.5% | +2.5% / 0.32 / 33.7% | +6.0% / 0.43 / 18.8% | 10 | 8 | 2 of 2 |
| F1 | +110.2% / 1.04 / 18.9% | +21.8% / 2.14 / 9.3% | −12.1% / −1.72 / 12.9% | +8.9% / 0.87 / 7.6% | +10.3% / 1.06 / 14.8% | −2.3% / −0.45 / 14.1% | 9 | 7 | 2 of 2 |
| F3 | +88.8% / 0.98 / 17.1% | +38.1% / 3.73 / 7.0% | −14.7% / −2.05 / 15.3% | +12.4% / 1.23 / 6.4% | +5.3% / 0.61 / 14.9% | +2.5% / 0.13 / 13.9% | 9 | 7 | 2 of 2 |

*Source: the continuous backtests of F1 and F3 (2010–2019 for the in-sample window, 2 January 2020 to 3 December 2026 for the other five), same project and run date; `tables/course_windows.md`. SPY is the same in both tables.*

- **Guidelines.** F3 meets 9 of the 16 guideline items in both ways, the same as F1; SPY meets 10. All three pass both stress tests. F3 misses the drawdown and duration items in the in-sample window (17.1% and 13.5 months), as F1 and SPY do; daily volatility in the two rising windows, OOS A and OOS C (1.03% and 1.07% when started separately); and the drawdown, duration and Sharpe items in OOS B, a falling market in which SPY misses all four. Appendix C gives the detail by window.
- **Rising windows.** In OOS A, the first half of 2024, F3 returned 40.2% or 38.1%, F1 23.8% or 21.8%, and SPY 15.5%. In OOS C, May to October 2026, F3 returned 14.4% or 12.4%, F1 10.6% or 8.9%, and SPY 5.7%. In the in-sample window F3 returned 86.1% or 88.8%, against 72.8% for SPY and 118.9% or 110.2% for F1. The lead of F3 over F1 in the design period comes from 2010–2014, which the course window does not cover (Section 3.2).
- **Falling and stress windows.** In OOS B, April to September 2022, SPY lost 20.2%; F3 lost 14.3% or 14.7% and F1 12.1%. In the Covid window F3 gained 1.9% or 5.3% with a maximum drawdown of 15.0% or 14.9%, against 33.7% for SPY. In the Liberation Day window it gained 2.7% or 2.5% with a drawdown of 13.0% or 13.9%, against 18.8%. All of these are far above the −15% line.

**Why the two ways differ.** For F3 the two ways differ by between −3.43 and +2.09 percentage points of period return. Two things cause it (Appendix C). The first is the day of the first book. A separate start is in cash until the close of its first day, while the continuous run already holds a book. In the Covid window the platform had no constituent list on 3 February 2020, so the separate start built its book one trading day late, and those two days account for 3.29 of the 3.43 points. The second is the keep rule, which gives the book a memory. A separate start buys the top-ranked names. The continuous run still holds names it bought earlier that now rank outside the sector's slots but inside the keep range. A different book has a different volatility, so the cap sets a different exposure.

**F3's two runs converge; F1's do not.** In the in-sample window the two F3 books differ in four slots in the first month, one in each of four sectors. The name the continuous run was keeping fell out of its sector's keep range after 1, 2, 8 and 14 months, and from the rebalance of 1 March 2016 the two books are identical in names and in weights. F1 also starts with four different slots, and one of them is still different at the end of 2019. F3's keep range is twice a sector's slots, which in the narrowest sector reaches only to rank 4; F1's is the top 30 of its 50 candidates. That fits the pattern, but we have not verified that the width of the keep range is the only cause. The engine did not record F1's score ranks, so the F1 part is inferred from the rule.

Neither way is the correct one. A separate start answers what the strategy would have done if it had been switched on at the start of the window, and the cut answers what a running strategy did in those months. Together they show that a six-month score moves by several points with the starting state.

### 3.2 The design period, 2010–2019

On the ten years used for the design, F3 earned 14.4% a year with a Sharpe ratio of 1.07 and a maximum drawdown of 17.1% (Table 9, Figure 1). F1 earned 14.1% with 0.96 and 18.9%, and SPY 13.5% with 0.90 and 19.3%.

**Table 9. Design period, 2010–2019: F3, F1 and SPY** (annualised return / Sharpe ratio / maximum drawdown)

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
- **The differences are not statistically distinguishable.** The Sharpe ratio of F3 is 0.12 above F1's, with a 95% interval of −0.13 to +0.38, and 0.17 above SPY's, with an interval of −0.15 to +0.48 (Section 8.3). Both intervals include zero. What the sector step changes for certain is the book itself, and Sections 4 and 5 measure that.

![Figure 1. Equity and drawdown of F3, F1 and SPY.](figures/equity_drawdown.png)

**Figure 1. Equity and drawdown of F3, F1 and SPY.** (a, b) Growth of USD 1 on a log scale in the design period and in 2020–2026. (c, d) Drawdown from the running peak. Each period is a separate continuous backtest that starts flat.

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026); `figures/source_data/equity_drawdown.csv`.*

### 3.3 The years since 2020

The eight candidate versions of the sector step (Section 4.4) were defined on 2010–2019 and then run from 2 January 2020 to 3 December 2026 with nothing changed. The team chose F3 among them on 5 December with both periods on the table. The seven years are therefore a reference. They are not an untouched test.

**Table 10. Reference period, 2 January 2020 to 3 December 2026**

| Strategy | Period return | Annualised return | Sharpe | Max drawdown | Drawdown duration (months) | Worst day | Daily volatility | Average stock exposure |
|---|---|---|---|---|---|---|---|---|
| F3 | +261.3% | 20.4% | 1.07 | 20.2% | 16.5 | −4.4% (2020-06-11) | 1.01% | 71.9% |
| F1 | +212.1% | 17.9% | 0.91 | 22.9% | 18.0 | −4.4% (2020-06-11) | 1.05% | 57.0% |
| SPY | +152.6% | 14.4% | 0.63 | 33.7% | 23.2 | −10.9% (2020-03-16) | 1.27% | 100% |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026), one continuous backtest per version, 1,740 trading days; `tables/perf_2020_2026.md`.*

F3 earned 20.4% a year with a Sharpe ratio of 1.07 and a maximum drawdown of 20.2% (Table 10). F1 earned 17.9% with 0.91 and 22.9%, and SPY 14.4% with 0.63 and 33.7%. The volatility cap was far more active than before: the average stock exposure of F3 was 71.9%, against 92.2% in the design period, and that of F1 was 57.0%. The Sharpe differences point the same way as in the design period and are again inside the noise: +0.16 against F1 (95% interval −0.17 to +0.48) and +0.44 against SPY (−0.07 to +0.89).

### 3.4 Year by year

Appendix C gives the 17 calendar years. F3 was ahead of SPY in 5 of the 10 design years and in 6 of the 7 years since, and ahead of F1 in 3 of 10 and 6 of 7. The largest leads over SPY came in 2023 and 2024 (+49.3% and +40.6%, against +26.2% and +24.9%), two years of the large technology stocks in which F1 did almost exactly as well. F3 lost money in two years, the same two as SPY: 2018 (−5.6%, SPY −4.6%) and 2022 (−16.9%, SPY −18.2%). It is a long-only stock strategy, and in a year when the market falls it falls too.

---

## 4. Why it should work

*Dollar volume is the one number that runs through the whole strategy. It does three jobs: it defines the candidates, it sizes the sectors and it sizes the stocks. It has two limits, and each limit is answered by another rule: the quality screen decides which heavily traded stocks to hold, and the volatility cap decides how much to hold.*

### 4.1 Dollar volume does three jobs

Dollar volume is price times shares traded, which is market value times turnover. A ranking by dollar volume is therefore a ranking by size, tilted towards the stocks and sectors whose shares are trading fastest. It is observed every day, it is never revised, and it needs no forecast.

- **It defines the candidates.** In every sector the candidates are the most heavily traded stocks. They can be bought and sold at the close in size and at low cost, and they are the stocks investors are watching: individual investors are net buyers of stocks that catch their attention (Barber and Odean, 2008), and stocks with unusually high volume tend to rise over the following month (Gervais, Kaniel and Mingelgrin, 2001).
- **It sizes the sectors.** A sector's budget is its share of dollar volume, so the money goes where the market is committing capital now. Turnover is higher for many months after high returns (Statman, Thorley and Vorkink, 2006; Griffin, Nardari and Stulz, 2007), so the budget leans towards the sectors that have been rising. It is a slow form of trend following that needs no prediction. Order flow between sectors also carries information that prices have not fully reflected (Beber, Brandt and Kavajecz, 2011).
- **It sizes the stocks.** Inside a sector the more heavily traded of the selected stocks receives more money, up to the 20% cap. Among high-turnover stocks, last month's return tends to continue, most of all among the largest and most liquid stocks (Medhat and Schmeling, 2022).

**First limit: dollar volume does not tell a good company from a bad one.** Trading volume amplifies mispricing in both directions (Han, Huang, Huang and Zhou, 2022), and liquid, heavily traded stocks earn lower returns on average (Amihud, 2002; Brennan, Chordia and Subrahmanyam, 1998; Lee and Swaminathan, 2000). We do not claim that dollar volume earns a premium by itself. It gives the book its exposure to the current leaders, and a second signal has to say which of them are sound (Section 4.2).

**Second limit: dollar volume does not protect the book in a fall.** It is a 63-day average, so it lags, and a stock that is being sold heavily trades more, not less. During the Nvidia fall of November 2026 its share of the F3 stock book went up from 15.0% to 19.0% between two rebalances (Section 5.1). The same holds for a whole sector. In our reference run on 2000–2009 the rule gave technology 76.9% of the sector budget in 2000, and F3 lost more than SPY when the bubble burst (Section 6.4). Protection has to come from the size of the position, which is the volatility cap's job.

Figure 2 shows where the budget has gone since 2010; Table 29 in Appendix C gives the numbers.

![Figure 2. The F3 sector budget, February 2010 to December 2026.](figures/sector_budget.png)

**Figure 2. The F3 sector budget, February 2010 to December 2026.** Each sector's share of the five sectors' 63-day dollar volume on the monthly signal day. The bold line is the share of the three defensive sectors together.

*Source: monthly sector dollar-volume shares recorded by the QuantConnect backtests of 5 December 2026 (project 40439778); `figures/source_data/sector_budget.csv`. Sector labels are today's Morningstar classification applied to all history.*

The budget follows a long trend. Technology and communication services together traded 26.5% of all S&P 500 dollar volume in 2010 and 51.3% in 2026. Inside F3, the three defensive sectors received 41% of the money in 2010–2013, 48% in 2014–2017, 38% in 2018–2021 and 28% in 2022–2026. The strategy went where the trading went, which is what the rule is meant to do.

We also checked whether the budget moves towards the defensive sectors when the market falls. It does, slightly and late: after a 63-day SPY return below −5% the defensive share rose by 0.53 points on average over the next three months, and within the same quarter there is no relation (`tables/dollar_volume_sector_shares.md`). A shift of about one point, arriving after the fall, is not protection. We do not present dollar-volume sizing as a defensive mechanism.

### 4.2 Quality: which of the heavily traded stocks are sound

Novy-Marx (2013) shows that firms with high gross profit relative to assets earn higher subsequent returns, and profitability later became a factor in the five-factor model of Fama and French (2015). Sloan (1996) shows that the cash part of earnings is more persistent than the accrual part, and that firms whose earnings are mostly accruals subsequently underperform. One measure asks how much the business earns on its assets; the other asks whether those earnings arrive as cash. Asness, Frazzini and Pedersen (2019) group both under "quality".

The effect to expect is small. Published anomalies lose more than half of their return after publication (McLean and Pontiff, 2016), most fail to replicate once micro-caps are removed (Hou, Xue and Zhang, 2020), and we select among the largest and most liquid stocks, where mispricing should be smallest. We use quality as a screen, not as the main source of return. Table 11 reports the information coefficient of each signal: the rank correlation, each month, between the signal and next month's return across the pool.

**Table 11. Average monthly information coefficient in the top-50 pool, 2010–2019** (t-statistic in brackets)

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

The defensive group is taken from a published classification. The decision to hold these five sectors and no others is ours: no published model prescribes this set, and we do not claim one does. Sector-neutral construction should not be expected to raise the Sharpe ratio of a long-only portfolio (Ehsani, Harvey and Li, 2023), and holding a few chosen industries is not a flaw in itself (Kacperczyk, Sialm and Zheng, 2005). Table 12 shows what the choice changes against F1 and against the index.

**Table 12. Sector weights of SPY, F1 and F3** (share of the stock book at the monthly rebalance, averages)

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

### 4.4 What the sector step changes: eight combinations

The sector step has three choices: which sectors (five or all eleven), how many names (15 or 20), and how the money is split inside a sector (by dollar volume, or by the three indicators of the composite score). We ran all eight combinations on 2010–2019 before choosing. In every one the money between sectors follows dollar volume. Table 13 gives the results, and a figure in Appendix C plots them.

**Table 13. Eight combinations of sectors, number of names and sizing** (annualised return / Sharpe ratio / maximum drawdown; concentration as a share of the stock book, average over months)

| Sectors | Names | Sizing within the sector | Version | 2010–2019: return / Sharpe / max drawdown | Seven large technology stocks | Largest position | 2020–2026: return / Sharpe / max drawdown | Seven large technology stocks, 2020–2026 |
|---|---|---|---|---|---|---|---|---|
| Five | 15 | Dollar volume | F3 | 14.4% / 1.07 / 17.1% | 40.3% | 17.9% | 20.4% / 1.07 / 20.2% | 52.9% |
| Five | 15 | Three indicators |  | 13.5% / 1.02 / 16.7% | 33.6% | 13.2% | 18.9% / 1.00 / 20.7% | 43.1% |
| Five | 20 | Dollar volume |  | 14.1% / 1.06 / 16.2% | 37.9% | 17.2% | 17.6% / 0.90 / 24.7% | 49.1% |
| Five | 20 | Three indicators |  | 12.7% / 0.97 / 15.6% | 28.8% | 11.5% | 16.1% / 0.84 / 24.1% | 37.7% |
| Eleven | 15 | Dollar volume |  | 13.6% / 0.98 / 16.6% | 36.8% | 13.8% | 11.6% / 0.59 / 25.3% | 53.2% |
| Eleven | 15 | Three indicators |  | 13.3% / 0.97 / 16.6% | 34.1% | 11.2% | 11.6% / 0.60 / 25.1% | 48.8% |
| Eleven | 20 | Dollar volume |  | 12.2% / 0.90 / 16.6% | 33.0% | 12.6% | 13.3% / 0.69 / 21.4% | 49.0% |
| Eleven | 20 | Three indicators |  | 11.8% / 0.88 / 16.3% | 29.0% | 8.8% | 13.4% / 0.71 / 20.8% | 40.5% |
| None (top-50 pool) | 15 | Dollar volume | F1 | 14.1% / 0.96 / 18.9% | 51.7% | 19.3% | 17.9% / 0.91 / 22.9% | 75.6% |
| — | about 500 | — | SPY | 13.5% / 0.90 / 19.3% | 10.3% | — | 14.4% / 0.63 / 33.7% | 27.6% |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026), one continuous backtest per version and period; `tables/grid.md`. The two versions of a pair that differ only in sizing hold the same stocks every month. Seven large technology stocks: Apple, Microsoft, Nvidia, Alphabet, Meta, Amazon and Tesla.*

- **Which sectors matters most.** With 15 names sized by dollar volume, holding five sectors instead of eleven added 0.78 points of annual return and 0.09 of Sharpe ratio in 2010–2019, and 8.82 points and 0.47 in 2020–2026. The second Sharpe difference has a 95% interval of +0.17 to +0.76. It is the only one of the 24 intervals in Table 21 that excludes zero, and it comes from the reference period. The eleven-sector versions end close to the index in sector weights and earned less than SPY in 2020–2026.
- **15 or 20 names matters little.** With five sectors and dollar-volume sizing, 15 names earned 0.28 points more than 20 in 2010–2019 and 2.89 points more in 2020–2026. Neither Sharpe difference is distinguishable from zero. We keep 15, the number the strategy has had since its first version.
- **The sizing rule trades concentration against return.** Sizing by the three indicators holds the same stocks and spreads the money more evenly. With five sectors and 15 names it lowered the weight of the seven large technology stocks by 6.8 points in 2010–2019 and by 9.8 points in 2020–2026, and it lowered the annual return by 0.86 and 1.55 points. The Sharpe differences, −0.05 and −0.07, are not distinguishable from zero. Section 8.4 returns to this choice.

### 4.5 How different F3 is from the index

A strategy that selects inside every sector and weights the sectors like the market would be close to an index fund with extra costs. F3 is far from the index by every measure (Table 30, Appendix C). Its sector gap, half the sum of the absolute differences between its sector weights and SPY's, is 47.8% in 2010–2019 and 39.7% in 2020–2026, about five and four times that of the eleven-sector version (9.4% and 10.3%). Its beta to SPY is 0.75 and 0.62, and its tracking error is 7.6% and 12.5% a year. F3 is as far from the index as F1 was, in a different direction: F1's distance came from a few very large stocks, and F3's comes from holding five sectors and none of the other six.

---

## 5. Risk management

*F3 follows the dollar volume into whatever the market is trading, so its risk is controlled by the size of the position and not by the choice of stocks. The volatility cap is the main control. This section shows what it did in three falls, in which kind of market it helps and in which it costs, and how concentrated the book is.*

### 5.1 The volatility cap in three falls

Volatility clusters, so recent volatility says something about volatility in the coming days (Engle, 1982; French, Schwert and Stambaugh, 1987), and scaling a position by its recent volatility is a standard way to use this (Barroso and Santa-Clara, 2015; Moreira and Muir, 2017; Harvey et al., 2018). Later studies find that the gain in Sharpe ratio is not reliable out of sample (Cederburg, O'Doherty, Wang and Yan, 2020; Liu, Tang and Zhou, 2019). We do not use the cap to raise the Sharpe ratio. We use it to bound the risk of a concentrated book. Table 14 and Figure 3 show three episodes from the years since 2020.

**Table 14. Three falls: what the volatility cap did**

| Episode | SPY: return / max drawdown | F1: return / max drawdown | F3: return / max drawdown | F3 worst day | F3 average stock exposure | F3 stock exposure: first day → lowest (date) → last day |
|---|---|---|---|---|---|---|
| Covid crash (2020-02-19 to 2020-03-23, 24 trading days) | −33.4% / 33.7% | −13.2% / 14.8% | −14.3% / 14.9% | −3.7% | 48.9% | 98.7% → 24.0% (2020-03-20) → 24.0% |
| Calendar year 2022 (2022-01-03 to 2022-12-30, 251 trading days) | −18.2% / 24.5% | −19.4% / 22.3% | −16.9% / 19.8% | −3.2% | 48.9% | 61.8% → 31.9% (2022-05-24) → 49.6% |
| Nvidia fall (2026-11-02 to 2026-12-03, 23 trading days) | −2.19% / 10.04% | −4.82% / 8.09% | −3.99% / 7.62% | −3.7% | 31.4% | 43.6% → 20.8% (2026-12-02) → 20.9% |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026), cut from the continuous 2020–2026 backtests; `tables/risk_cases.md`. Stock exposure = value of the stock holdings ÷ account equity at the close.*

![Figure 3. Three falls: returns and stock exposure.](figures/risk_cases.png)

**Figure 3. Three falls: returns and stock exposure.** (a–c) Return of SPY, F1 and F3 since the start of the episode. (d–f) Stock exposure of F1 and F3 at the close. Shaded bands mark the episode where the panel shows a longer window.

*Source: as Table 14; `figures/source_data/risk_cases.csv`.*

- **The Covid crash, February and March 2020.** SPY lost 33.4% in 24 trading days; F3 lost 14.3% and F1 13.2%. F3 entered the episode with 98.7% in stocks and was at 24.0% by 20 March. The same episode shows the cost, because the cap is slow in both directions. The lowest exposure of the year, 15.2%, came on 1 April, after the market had turned, and from the close of 23 March to the close of 30 June SPY gained 38.9% and F3 8.8%.
- **The bear market of 2022.** SPY lost 18.2% over the year; F3 lost 16.9% with an average stock exposure of 48.9%, and F1 lost 19.4%. This is the case the cap handles least well. The decline was slow and its volatility moderate, so about half of the position stayed in place, and the stocks F3 held fell by more than the index.
- **The Nvidia fall, November 2026.** Nvidia's share price fell 26.3% between the closes of 30 October and 3 December, while SPY lost 2.2%. Dollar-volume sizing raised Nvidia from 15.0% to 19.0% of the stock book, because a stock that is being sold trades heavily. The cap lowered the exposure from 43.6% to 20.9%, so Nvidia went from 6.5% of the account to 4.0%. Over the 23 trading days F3 lost 3.99% and F1 4.82%, against 2.19% for SPY: a 15-stock book feels the fall of one large holding more than the index does.

The three cases say the same thing. The book stays where the trading is, in a falling market as well, and what keeps the loss bounded is the size of the position.

### 5.2 Calm and volatile markets: where F3 is strong and where it is ordinary

The cap also decides in which kind of rising market F3 does well. Table 15 groups the 17 calendar years by what the market did. Next to F3 it shows an estimate of what F3's own stock book earned before the cap, that is, the same book held at 100% all year. The estimate is backed out of the daily returns of the backtest and the stock exposure at the previous close. It is not a separate backtest, and every figure that rests on it is marked "estimated".

**Table 15. The volatility cap in calm and volatile years** (calendar years 2010–2026; simple averages over the years of each group)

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

The cap has worked much harder since 2020. F3 was fully invested, with an exposure of 95% or more, on 69.3% of trading days in 2010–2019 and on 24.4% in 2020–2026. The market was more volatile in the second period, and the book more so: its estimated volatility went from 15.1% to 27.2%, as technology and communication services grew from 56.2% of the book to 70.5%. This is not underperformance against the index: F3 finished ahead of SPY in six of the seven years since 2020. What the cap gives up is part of the rise of F3's own book. In 2023 the book rose by an estimated 66.3% and F3 by 49.3%. Appendix C gives the tables behind this paragraph, the calendar years, and a figure of the cap at work in 2020.

In short, F3 should be expected to do best in a market that rises without much volatility, to trail its own book in a volatile rally, and to lose less than its own book in a fall.

### 5.3 Concentration

F3 is a concentrated book by design. Table 16 measures the concentration against F1.

**Table 16. Concentration of the stock book: F3 against F1** (shares of the stock book at the monthly rebalance, averages over months)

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

The standard risk measures point the same way (Table 35, Appendix C). In both periods F3 has the lowest daily volatility of the three (0.81% and 1.01%, against 0.93% and 1.27% for SPY) and a beta to SPY well below one. Its worst day was −4.3% and −4.4%, against −6.4% and −10.9% for SPY. One measure is not in its favour: in the design period its longest drawdown lasted 13.5 months, against 9.1 for SPY, because the cap that limits the depth of a drawdown also slows the recovery.

---

## 6. Discussion: the credit-spread switch on top of F3

*An earlier version of the strategy, F2, added one market-level rule to F1: hold half of the stock position while credit spreads are elevated. The switch is not part of F3. This section is a discussion. It reports what the same rule does on top of F3 in the two periods of this report and in an earlier decade, what it costs, and where we stand on it.*

### 6.1 The rule, and why it is outside the main version

On the last trading day of each month the switch compares the latest Baa credit spread with its own average over the previous 365 days. The spread is the yield on Baa-rated corporate bonds minus the 10-year Treasury yield (FRED series BAA10Y). If it is above its average, the switch is on for the coming month: every stock weight is multiplied by 0.5 and the money released goes to BIL. The rule and its settings are those of F2, unchanged. F3 with the switch holds the same stocks as F3; only the size of the stock position differs.

The switch is outside the main version because it was set on earlier data. It was designed on F1 in an earlier round, and the credit spread was chosen among three candidate indicators after we had seen results for 2015 onward. No period in this report is therefore a clean test of it. We have not dropped it. We think the rule is still effective, above all in a bear phase, where it lowers the drawdown substantially. The rest of this section gives the numbers behind that view, the cost included.

### 6.2 Two long periods

**Table 17. F3 with and without the credit-spread switch, two long periods**

| Period | Version | Annualised return | Sharpe | Max drawdown | Drawdown duration (months) | Daily volatility | Average stock exposure | Switch on |
|---|---|---|---|---|---|---|---|---|
| 2010–2019 | F3 | 14.4% | 1.07 | 17.1% | 13.5 | 0.81% | 92.2% | — |
|  | F3 + switch | 11.6% | 1.05 | 12.1% | 13.8 | 0.67% | 74.8% | 48 of 120 months; 40% of trading days |
|  | Difference | −2.8 pp | −0.02 [−0.21, +0.17] | −4.9 pp | +0.3 | −0.15 pp | −17.4 pp |  |
|  | SPY | 13.5% | 0.90 | 19.3% | 9.1 | 0.93% | 100% | — |
| 2020–2026 | F3 | 20.4% | 1.07 | 20.2% | 16.5 | 1.01% | 71.9% | — |
|  | F3 + switch | 17.1% | 1.03 | 15.7% | 15.2 | 0.85% | 59.3% | 33 of 84 months; 40% of trading days |
|  | Difference | −3.4 pp | −0.04 [−0.24, +0.16] | −4.5 pp | −1.2 | −0.16 pp | −12.7 pp |  |
|  | SPY | 14.4% | 0.63 | 33.7% | 23.2 | 1.27% | 100% | — |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026), one continuous backtest per version and period; `tables/switch_on_f3.md`. 2020–2026 ends on 3 December 2026 and is a reference period. The Sharpe difference carries a 95% interval from the bootstrap of Section 8.3; the other differences are in percentage points (duration in months) and are computed before rounding.*

Table 17 puts the two versions side by side.

- **The drawdown is smaller.** The maximum drawdown falls from 17.1% to 12.1% in 2010–2019 and from 20.2% to 15.7% in 2020–2026, by 4.9 and 4.5 points.
- **The return is lower.** F3 earned 14.4% a year in the design period and 11.6% with the switch; since 2020, 20.4% and 17.1%. The cost is 2.8 and 3.4 points a year. In the design period F3 with the switch is below SPY on return, 11.6% against 13.5%.
- **Less is held.** The switch was on in 48 of the 120 months of the design period and in 33 of the 84 months since, 40% of the trading days in both. The average stock exposure falls from 92.2% to 74.8% and from 71.9% to 59.3%.
- **The Sharpe ratio does not rise.** It is 1.05 against 1.07 in the design period and 1.03 against 1.07 since 2020. The differences, −0.02 and −0.04, have 95% intervals of −0.21 to +0.17 and −0.24 to +0.16. On this measure the two versions cannot be told apart.

### 6.3 Where the switch helps and what it costs

**The course windows.** On the six course windows, each started on its own, the switch changes one guideline item (Table 36, Appendix C). In OOS B, the bear market of 2022, it was on in all six months. The loss falls from 14.3% to 7.1% and the maximum drawdown from 14.7% to 7.3%, which is inside the 10% guideline, so F3 with the switch meets 10 of the 16 items against 9. OOS A and OOS C are unchanged, because the switch was never on. Both stress windows end lower with the switch and both have a smaller drawdown: −1.2% against +1.9% with a drawdown of 12.0% against 15.0% in the Covid window, and −0.8% against +2.7% with 10.7% against 13.0% in the Liberation Day window. In both, the switch came on after the fall had begun, on 2 March 2020 and on 1 April 2025, and stayed on to the end of the window, through the rebound.

**The two deepest drawdowns.** F3's maximum drawdown comes in a falling market in both periods: from 30 August to 24 December 2018, and from 27 December 2021 to 12 October 2022. The switch was on for 68% and 78% of those days. Over the same dates F3 with the switch lost 12.1% against 17.1%, and 14.1% against 20.2% (Table 37, Appendix C).

**All the days with the switch on.** Taken together, the days with the switch on were days on which F3 gained. Compounded over the 1,002 such days of 2010–2019, F3 returned 66.3% and F3 with the switch 30.5%; over the 701 days since 2020 the figures are 58.1% and 30.2%. The switch halves the position on every one of those days, in the rises as well as in the falls. Of the 17 calendar years it added return in two, 2018 (2.8 points) and 2022 (3.2 points), the two years in which F3 lost money. In three years it was never on, and in the other twelve the return was lower, most of all in 2025 (12.5 points).

### 6.4 An earlier decade: 2000–2009

The two periods above contain no long bear market. The decade before the design period contains two, so we ran F3, F1 and both with the switch on 2000–2009 with the rules unchanged (Table 18). The decade is a reference, and no version was chosen on it. Before 2010 the platform has no S&P 500 constituent list, so the universe is the 500 most traded stocks of each day, as in the long-history run of our Round 8 report. These results cannot be chained with those of 2010 onward.

**Table 18. 2000–2009: F3, F1 and SPY, with and without the credit-spread switch**

| Version | Total return | Annualised return | Sharpe | Max drawdown | Average stock exposure | 1 Mar 2000 to 31 Oct 2002 | 1 Oct 2007 to 31 Mar 2009 |
|---|---|---|---|---|---|---|---|
| SPY | −9.6% | −1.01% | 0.04 | 55.2% | 100% | −32.9% | −46.0% |
| F1 | +2.5% | 0.25% | 0.06 | 51.3% | 65.0% | −44.3% | −15.3% |
| F1 + switch (F2) | +21.5% | 1.97% | 0.19 | 36.9% | 53.9% | −30.5% | −6.3% |
| F3 | +8.8% | 0.85% | 0.10 | 48.5% | 70.8% | −41.4% | −19.1% |
| F3 + switch | +30.5% | 2.70% | 0.25 | 34.7% | 57.9% | −28.3% | −8.3% |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026), one continuous backtest per version, 2,515 trading days; `tables/early_decade.md`. Universe: the 500 most traded stocks of each day, not the S&P 500 constituents. Annualised returns are printed with two decimals in this table. BIL was listed on 30 May 2007; before that date money outside stocks is held as cash without interest.*

- **A lost decade for every version.** SPY lost 1.01% a year. F3 earned 0.85% a year with a maximum drawdown of 48.5%, and F1 0.25% with 51.3%.
- **When the technology bubble burst, F3 fell more than the index.** From 1 March 2000 to 31 October 2002 SPY lost 32.9% and F3 lost 41.4%, although the volatility cap held its average stock exposure at 40% in 2000 and 38% in 2001. The reason is the sector budget. Technology had 76.9% of the five sectors' dollar volume in 2000 and 70.1% in 2001, and it received 11 of the 15 names in 2000 (Appendix C). A budget that follows the trading follows a bubble, on the way up and on the way down. F1, which has no sector step, lost 44.3%.
- **In the decline of 2007–2009 the cap did its job.** From 1 October 2007 to 31 March 2009 SPY lost 46.0% and F3 lost 19.1%.
- **This is the decade in which the switch paid.** With the switch F3 earned 2.70% a year, and its maximum drawdown was 34.7%. In the two declines it lost 28.3% and 8.3%. The switch was on in 57 of the 120 months. Taken together, the days with the switch on were losing days for F3 (−27.0%, and −12.2% with the switch). In the two later periods they were gaining days. The switch added return in five of the ten years, most in 2008 (11.7 points) and 2000 (10.1 points), and cost return in four, most in 2007 (12.6 points).

### 6.5 Where we stand

The switch is a rule that holds less while credit spreads are elevated. In the two periods since 2010 it took 4.5 to 4.9 points off the maximum drawdown and 2.8 to 3.4 points a year off the return, and the Sharpe ratio did not change by an amount we can distinguish from zero. In 2000–2009, a decade with two long bear markets, it raised the return and lowered the maximum drawdown from 48.5% to 34.7%. The record fits a rule that pays in a long bear market and costs in the years between. We do not present it as an ability to time the market, and the earlier decade is not a clean test either: our Round 8 report already showed the switch on F1 over 2000–2009, so its behaviour there was known before we put it on F3.

F3 without the switch is the strategy of this report. The switch is an exploration that we keep on the record. It was set on earlier data, and we believe it remains effective, especially in a bear phase, where it lowers the drawdown substantially.

---

## 7. Implementation

*F3 trades once a month in the most heavily traded stocks of five sectors and changes the size of the position on a minority of days. This section gives the sensitivity to trading costs, what we can say about capacity, the controls against look-ahead in the data, the code and its check against the research engine, and the paper-trading account.*

### 7.1 Trading costs

Every result in this report includes a cost of 10 basis points of traded value on each side of each trade, trades in BIL included. Table 19 repeats the F3 backtest of the design period with the cost doubled and tripled.

**Table 19. F3 at 10, 20 and 30 basis points per side, 2010–2019**

| Version | Cost per side | Annualised return | Sharpe | Max drawdown | Change in annualised return (pp) | Fees paid in ten years (USD million) | Fees per year (% of equity) | Stock trades per year (× equity) | Final account value (USD million) |
|---|---|---|---|---|---|---|---|---|---|
| F3 | 10 bp (base case) | 14.37% | 1.07 | 17.05% | — | 0.79 | 0.39% | 2.61× | 38.21 |
| F3 | 20 bp | 13.92% | 1.04 | 17.20% | −0.45 | 1.54 | 0.79% | 2.61× | 36.74 |
| F3 | 30 bp | 13.47% | 1.01 | 17.36% | −0.90 | 2.25 | 1.18% | 2.61× | 35.33 |
| F1 | 10 bp | 14.06% | 0.96 | 18.89% | — | 0.93 | 0.49% | 2.80× | 37.19 |
| SPY | none | 13.46% | 0.90 | 19.35% | — | — | — | — | — |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026), one continuous backtest per row from 4 January 2010 with USD 10 million; `tables/costs.md`. Returns and drawdowns are printed with two decimals in this table. Fees per year = total fees ÷ average account equity ÷ years. Stock trades per year = value of all stock orders, buys and sells together, ÷ average account equity ÷ years. SPY is held without cost.*

- **Each additional 10 basis points per side costs 0.45 points of annual return.** The return is 14.37% at 10 basis points, 13.92% at 20 and 13.47% at 30.
- **At 30 basis points, three times our assumption, F3 returns what SPY returns free of cost**: 13.47% against 13.46%. Its Sharpe ratio is still higher, 1.01 against 0.90, and its maximum drawdown lower, 17.36% against 19.35%.
- **Fees are a small part of the return.** At 10 basis points F3 paid USD 0.79 million in fees over the ten years, 0.39% of equity a year, on stock orders of 2.61 times the account's equity a year. F1 paid USD 0.93 million at the same rate. The two traded about the same value of stock; F1 moved more money between stocks and BIL, because the cap cut its position more often.

Trading costs mainly damage high-turnover strategies in small stocks, and low-turnover strategies in large stocks keep most of their return (Novy-Marx and Velikov, 2016). Our keep rule follows the buy-and-hold spread those authors propose for reducing turnover.

### 7.2 Capacity

We have not measured the capacity of F3. In our Round 8 report we measured it for F1: on a USD 10 million account the largest monthly rebalancing order was 0.096% of the stock's dollar volume on the day in 2015–2019 and 0.051% in 2020–October 2026, so that, scaled up in proportion, the largest order would reach 1% of a day's dollar volume at an account of about USD 104 million and USD 195 million. That estimate does not model market impact, and it should not be carried over to F3 without a new measurement. F3 trades the same kind of stock, but it also holds one name in utilities every month and one to three in consumer defensive, the two sectors with the least dollar volume of the five (Table 29).

### 7.3 Data integrity and look-ahead control

- **Prices and timing.** Signals use data to the previous close. Orders are decided at 10:00 a.m. and fill at the same day's close. Nothing is traded on the bar that produced the signal.
- **Fundamentals and universe.** Accounting items come from the most recent annual report and enter the score only after its filing date. S&P 500 membership is taken from the platform's dated constituent lists. If the list is not available on the first day of a backtest, the book is built on the first day it is; this affects one course window (Section 3.1).
- **Sector labels.** The Morningstar sector codes on the platform are today's classification applied to all history. A company that changed sector is placed in its present sector in every year. We cannot remove this from the data we have, and Section 10 returns to it.
- **Credit spread (Section 6 only).** BAA10Y is published daily with a one-day delay, and a decision uses only observations dated before the decision day. We checked all 380 monthly decisions in the nine backtests with the switch of Sections 6.2 and 6.3: in every one the latest observation was one to four days old.
- **Reproducibility.** The platform revises its price and fundamental data. Every F3 result in this report comes from backtests run on 5 December 2026, versions that are compared were run in the same batch, and Appendix D lists the backtest identifiers.

### 7.4 Code

F3 is delivered as one QuantConnect project, `R9 F3 Final` (project 40528275), with a single file, `main.py`, of about 630 lines. It contains only what F3 needs. Two project parameters, `start` and `end`, set the dates, so no code is edited between backtests. All numbers of the strategy sit in one block of named constants at the top of the file (Appendix B), and the functions follow the order of Section 2: `build_book` builds the monthly book, `quality_factors` reads the two accounting measures from reports already filed, `volatility_cap` returns the stock exposure, and `place_orders` trades at the close and charges the fee. Each run logs one line per monthly book and a summary of return, Sharpe ratio, drawdown, exposure and fees.

The backtests behind this report were run with our research engine (project `R9 Sector`, 40439778), which also holds the versions we did not adopt. We therefore ran the delivered code on the two long periods and on the six course windows and compared each run with the engine's (Appendix D). All 8,856 orders are the same, order by order: symbol, time, quantity and fill price. The account value is the same at every point the two equity charts share, and the daily statistics the code logs are the same, fees to the cent. Two things differ, and neither changes a result. Eighteen orders stand at a different place in the order list; they are orders of equal size placed at the same moment, and they fill at the same close. And in the 2010–2019 run the platform's own Sharpe ratio shows 0.85 for the delivered code and 0.851 for the engine, because the platform sampled the equity curve at 17 more points in one run than in the other.

### 7.5 Paper trading

The course asks for at least one week of paper trading. Our account was deployed on QuantConnect paper trading on 3 December 2026, two days before F3 was chosen, so it runs the earlier version F2 (F1 with the credit-spread switch), and the team decided to leave it on F2 for the week (project `R8 F2 Paper`, 40430674; USD 10 million of virtual money). The week ends at the close of 11 December. This section records the account up to 5 December.

On 4 December at 10:00 the strategy built its book from the signals of 30 November. The switch was off, and the volatility cap set the stock exposure at 19.10%. The 15 names and their weights were the same as in a calculation we had made before the deployment. The strategy submitted 16 market-on-close orders, 15 stocks and BIL, and all 16 filled in full at the close. Fees were USD 9,894.65, which is 10 basis points of the USD 9,894,652.05 traded. At the end of the day the account held 19.01% in stocks, 80.03% in BIL and 0.96% in cash.

The first day also showed one difference from a backtest. The paper broker filled the closing orders at the price of the one-minute bar ending at 15:59, the last bar it had when the clock reached 16:00. A backtest fills at the official close. Against the bar ending at 16:00 the fills were 0.05% higher, weighted by position, so paper results and backtest results will differ by small amounts of this kind.

---

## 8. Parameters and overfitting control

*Every parameter has a recorded origin, and most were inherited from F1 unchanged. The sector step added four choices, which were written down before they were run. The differences between the versions we compared are, with one exception, inside the statistical noise, and we say so. F3 is a design choice. It is not the winner of a test.*

### 8.1 Where each parameter comes from

Table 20 groups the parameters of F3 by how they were set. Appendix B lists them one by one, with the value and the name each has in the code.

**Table 20. Origin of the parameters, by how they were set**

| How it was set | Parameters |
|---|---|
| Fixed in the first protocol, before any backtest | Universe of S&P 500 constituents; 63-day dollar-volume window; composite weights 0.50 / 0.25 / 0.25; 20% cap per name; 21-day volatility window; 0.10 threshold between rebalances; monthly rebalancing |
| Passed a screen written in advance | Gross profitability and low accruals, the two of 18 literature factors that passed |
| Inherited from F1, where they were set on in-sample data in early rounds | 15 names (chosen from 15, 20, 25 and 30); a pool of 50 candidates for 15 names; the keep range of twice the holdings; sizing by dollar volume; the 15% volatility target |
| Written in the Round 9 protocol before the backtests | Sector budget by dollar volume; slots by largest remainder, at least one per sector; a sector's pool = slots × 10 ÷ 3 |
| Chosen by the team in Round 9 with results on the table | Five sectors and not all eleven; 15 names and not 20 in the sector versions (Sections 3.3 and 4.4) |

*Source: authors' project protocols; Appendix B.*

### 8.2 Neighbouring values

Our professor asked for the story behind three numbers in particular: the weights 0.50 / 0.25 / 0.25, the 15 names and the pool of 50. We re-ran each on the full ten years 2010–2019, moving one setting at a time on the F1 structure, where these parameters were born (Table 41, Appendix C). F3 uses the same weights, the same cap and the same number of names.

- **Score weights.** Moving weight from dollar volume to quality, or sharing it equally, changes the Sharpe ratio by 0.02 or less. Two settings are higher: quality only (1.06) and the weights implied by the ten-year information coefficients (1.07, against 0.96 for the setting in use). Neither is distinguishable from the setting in use, and the second is fitted on the same ten years it is tested on. We keep 0.50 / 0.25 / 0.25: dollar volume is the main line of the strategy, and the data give no reason strong enough to change a weight that was fixed in advance.
- **Number of names.** Ten names had a higher Sharpe ratio than 15 (1.07 against 0.96, difference +0.11 with an interval of −0.02 to +0.24) and 20 names about the same (0.97). We stay with 15. Ten names would make a concentrated book more concentrated.
- **Candidate pool.** Pools of 30, 75 and 100 give Sharpe ratios of 0.98, 0.94 and 0.97 against 0.96 for 50. The result does not depend on this number.
- **Volatility target.** From a 10% target to a 20% target the Sharpe ratio stays between 0.88 and 0.98, while the maximum drawdown goes from 13.8% to 21.9%; with no cap it is 29.6%. The target does not select a better strategy. It sets how much risk is taken, and 15% is our choice.

For the sector step the neighbouring values are the other seven combinations of Table 13.

### 8.3 How we tried to avoid fooling ourselves

1. **Rules before runs.** For each round we wrote a protocol listing the candidates and what would be reported, and only then submitted backtests. Changes were appended as dated amendments that state what had already been seen.
2. **One design period.** The sector step was designed on 2010–2019, the period our professor allowed for training. The eight combinations were run on 2020–2026 only after they had been defined, and nothing was changed afterwards. We chose among them with both periods on the table, which is why we call 2020–2026 a reference.
3. **Every attempt logged.** Each version and period has a row in an attempts file with its backtest identifier, including the runs that failed (Appendix D).
4. **Same data for every comparison.** The platform revised some price and fundamental data during the project, so versions that are compared with each other were run in one batch on one day.
5. **Differences reported with intervals.** Sharpe-ratio differences carry 95% intervals from a paired circular block bootstrap of daily returns with 21-day blocks and 5,000 draws (Künsch, 1989; Politis and Romano, 1994; Ledoit and Wolf, 2008). Sharpe ratios are estimated with considerable error (Lo, 2002), and trying many versions raises the bar for any single one (White, 2000; Harvey, Liu and Zhu, 2016; Bailey, Borwein, López de Prado and Zhu, 2016).

**Table 21. Sharpe-ratio differences with 95% intervals**

| Comparison | 2010–2019 | 2010–2014 | 2015–2019 | 2020–2026 (reference) |
|---|---|---|---|---|
| F3 minus F1 | +0.12 [−0.13, +0.38] | +0.30 [−0.04, +0.64] | −0.06 [−0.45, +0.32] | +0.16 [−0.17, +0.48] |
| F3 minus SPY | +0.17 [−0.15, +0.48] | +0.19 [−0.29, +0.65] | +0.16 [−0.28, +0.57] | +0.44 [−0.07, +0.89] |
| F1 minus SPY | +0.05 [−0.26, +0.36] | −0.11 [−0.57, +0.33] | +0.22 [−0.21, +0.66] | +0.28 [−0.31, +0.79] |
| Five sectors minus eleven sectors (15 names, dollar-volume sizing) | +0.09 [−0.17, +0.35] | +0.19 [−0.15, +0.53] | −0.01 [−0.41, +0.38] | +0.47 [+0.17, +0.76] |
| 15 names minus 20 names (five sectors, dollar-volume sizing) | +0.01 [−0.09, +0.11] | −0.02 [−0.14, +0.08] | +0.05 [−0.10, +0.22] | +0.17 [−0.04, +0.37] |
| Three-indicator sizing minus dollar-volume sizing (five sectors, 15 names) | −0.05 [−0.14, +0.03] | −0.07 [−0.21, +0.06] | −0.03 [−0.13, +0.07] | −0.07 [−0.19, +0.04] |

*Source: daily returns of the QuantConnect backtests of 5 December 2026 (project 40439778); `tables/sharpe_differences.md`. An interval that includes zero means the two versions cannot be told apart.*

Of the 24 intervals in Table 21, one excludes zero: five sectors against eleven in 2020–2026. Every other comparison, including F3 against F1 and F3 against SPY in the design period, is inside the noise. We therefore make no claim that F3 has a higher Sharpe ratio than F1. The claims we do make are about the book: which sectors it holds, how concentrated it is, and how it behaved in the falls of Section 5.

### 8.4 Our professor's comments on Round 9, point by point

- **Spread the holdings across sectors, with the same strategy in each sector.** This is F3. The selection of F1 runs unchanged inside each of five sectors, and the sector step is the only change from F1 (Sections 2.2 and 4.3).
- **Size the positions by all three indicators.** We ran this on the same stocks. With five sectors and 15 names it lowered the weight of the seven large technology stocks by 6.8 points and the annual return by 0.86 points in 2010–2019; the Sharpe difference is −0.05 with an interval of −0.14 to +0.03, not distinguishable from zero (Table 13). The main version still sizes by dollar volume. That is the original idea of the strategy and what gives it its character: the money goes where the trading is, and the volatility cap controls the size of the position.
- **Use 2010–2019 as the training period.** Done: it is the design period of this report (Section 3.2).
- **Tell the story of the parameters.** Sections 8.1 and 8.2 and Appendix B.
- **No short positions.** F3 is long-only: stocks and Treasury bills.

---

## 9. What we tried and did not adopt

*Most of what we tested is not in F3. Appendix C lists every family of rules with its result and the reason it was left out (Table 42), and the attempt logs hold every run. Three groups matter for reading F3.*

**Rules that try to step aside in a decline.** Trend lines on individual stocks, trend-line protection, two labour-market switches and 38 market-level exposure rules were all tested on F1 before the sector step. They have one profile in common: they lower the drawdown, and they do it by holding less. The trend-line versions gave up a large part of the return. The two labour-market switches ended within 0.04 of F1's Sharpe ratio over the full period, and none of the 38 exposure rules was distinguishably higher than F2. The one rule of this family that we kept at the time was the credit-spread switch, which Section 6 discusses.

**Versions that move towards the index.** Holding all eleven sectors, or weighting the sectors as the index does, produced books whose sector weights were close to SPY's and whose returns were close to SPY's or below. With eleven sectors and 15 names, 7.8 of the 11 sectors held a single stock on average in 2010–2019, so "the same strategy in every sector" had little to choose from. The team rejected these versions for a reason that is not statistical: a strategy that looks like the index does not need to exist.

**Versions close to F3.** Twenty names instead of 15, and three-indicator sizing instead of dollar volume, are near neighbours of F3 and cannot be told apart from it on 2010–2019. The weights re-estimated on ten years of information coefficients had a higher Sharpe ratio than the weights in use; they are fitted on the period they are tested on, and they would have made quality, not dollar volume, the main line of the strategy.

---

## 10. Limitations

*The evidence in this report has limits. We list them here, the heaviest first.*

1. **Little is statistically established.** Of the 24 Sharpe-ratio intervals in Table 21, one excludes zero, and it comes from the reference period. F3 cannot be told apart from F1 or from SPY on the Sharpe ratio in either period. Ten years of daily returns, or seven, do not separate ratios this close.
2. **The years since 2020 are not an untouched test.** The eight combinations were defined before they were run on 2020–2026, and nothing was changed afterwards. But the team chose F3 among them with both periods on the table (Section 3.3). The rules F3 inherits from F1 had also been examined on those years in an earlier round.
3. **The choice of sectors is ours.** No published model prescribes these five sectors (Section 4.3). Technology and communication services led the market in the years the backtests cover, and we knew that when we chose them.
4. **A budget that follows the trading follows a bubble.** In our reference run on 2000–2009 technology received 76.9% of the sector budget in 2000, and F3 lost 41.4% from March 2000 to October 2002 against 32.9% for SPY, with the volatility cap in place (Section 6.4). The years 2010–2026 contain one crash and two losing years, and no bear market as long as that one. If the sectors F3 concentrates in lead a long decline, F3 should be expected to fall more than the index.
5. **Sector labels are today's.** The platform applies today's Morningstar classification to all history (Section 7.3). A company that changed sector appears in its present sector in every year, so the budgets and pools of earlier years are not exactly what an investor would have seen at the time. We have not measured the size of this effect.
6. **F3 is still a concentrated book.** About half of it is in five stocks, and since 2020 more than half has been in one sector (Section 5.3). The largest leads over SPY came in 2023 and 2024, two years of the large technology stocks.
7. **A slow decline is the case the cap handles least well.** In 2022 F3 lost 16.9% with about half of the position in place (Section 5.1). After a crash the cap is also slow to rebuild the position, and F3 gives up much of a sharp rebound.
8. **The quality signals were measured in the F1 pool.** The information coefficients of Section 4.2 come from one pool of 50 stocks. Inside the sector pools of F3, which held between 4 and 37 stocks, they were not measured again.
9. **Some figures are estimates, and the data are revised.** The "fully invested" series of Section 5.2 is backed out of the daily returns of the backtest, and every figure that rests on it is marked. The platform changed some price and fundamental data during the project: F1's return in the in-sample window was 118.0% in our Round 8 report and is 118.9% in this batch. A later rerun need not reproduce our figures exactly.
10. **The cost model is simple.** It is a flat 10 basis points per side, with no market-impact model and no simulation of the closing auction. The capacity of F3 has not been measured (Section 7.2).
11. **Six-month windows are short.** Each course window holds at most one market episode, and its score moves by several points with the starting state (Section 3.1).
12. **The credit-spread switch has no clean test.** It was set on earlier data, and no period in this report tests it out of sample (Section 6).

---

## 11. Conclusion

We started from one observation, that capital and attention in the U.S. market concentrate in a small group of heavily traded leaders, and built the strategy in four steps. Dollar volume finds the leaders. Two accounting measures of quality decide which of them to hold. A volatility cap decides how much to hold. The fourth step, taken in this round on our professor's advice, spreads the book over five sectors and lets dollar volume decide how much each sector receives.

The result is F3. In the design period, 2010–2019, it earned 14.4% a year with a Sharpe ratio of 1.07 and a maximum drawdown of 17.1%, against 13.5%, 0.90 and 19.3% for SPY. In the years since 2020, which we show as a reference, it earned 20.4% a year with a maximum drawdown of 20.2%, against 14.4% and 33.7%. On the six course windows it meets 9 of the 16 guideline items and passes both stress tests, in both ways of running a window.

The parts of this result do not rest on equally strong evidence.

- **What the sector step changed in the book is measured.** F3 holds less in the seven largest technology stocks than F1 did, it holds three defensive sectors that F1 hardly held, and its book is less volatile. It is as far from the index as F1 was.
- **What the volatility cap does is clear.** It bounds the drawdown, and it gives up part of a volatile rally. F3 is strongest in a market that rises steadily.
- **A higher Sharpe ratio is not established.** The differences between F3, F1 and SPY are inside the statistical noise.
- **Following the trading has a price in a bubble.** In 2000–2002 the sector budget went to technology and F3 fell more than the index.
- **The credit-spread switch stays outside the main version.** It lowers the drawdown by holding less. It raised the return only in 2000–2009, and no period in this report is a clean test of it.

F3 is the strategy we set out to build. It goes where the trading is, in a falling market as well, and it controls the size of its position. With more time, the next steps would be a sector classification as it stood at each date, a measurement of the capacity of F3, and a measurement of the quality signals inside the sector pools.

---

## Team roles

| Member | Main contributions |
|---|---|
| Haici Song | Strategy conception and design (dollar-volume idea, quality screen, risk-control layers); QuantConnect implementation and backtesting; robustness and overfitting research; report lead |
| Zhengyue Guo | Verification of results and data checks; report and presentation preparation |
| Ethan Cheng | Review of the risk-management design; presentation support |
| Advait Bhaskar Pandit | Literature collection and formatting support |

## Statement on the use of AI tools

We used AI assistants (large language models) in three parts of this project: to discuss ideas for the strategy design, to help write and debug the backtest code, and to assist with the final round of improvement tests and with drafting. The research direction, the key design choices and the final decisions were made by the team. Code, results and text produced with AI assistance were reviewed by team members before use.

---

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

---

## Appendix A. Full rule specification

**A.1 The monthly book (first trading day of each month, 10:00 a.m., data to the prior close)**

1. Universe: the S&P 500 constituents of the day that have a full year (252) of daily closes. Where a company has two share classes in the index, the class with the higher dollar volume is kept.
2. Dollar volume: the average of close × volume over the last 63 trading days.
3. Sectors: technology, communication services, healthcare, consumer defensive and utilities, by Morningstar sector code. Stocks of the other six sectors cannot be held.
4. Sector budget: the dollar volume of all eligible stocks of the sector, both share classes of a company included, divided by the total of the five sectors.
5. Slots: a sector's quota is 15 × its budget. It first receives the whole part of its quota, and at least one name. If this gives more than 15 names, names are taken back from the sectors furthest above their quota, never below one name. Names still missing go to the sectors with the largest remainders.
6. Pool: the sector's most traded stocks, slots × 10 ÷ 3 of them, rounded up.
7. Ranks within the pool, each a percentile between 0 and 1: dollar volume; gross profit ÷ total assets; minus accruals, where accruals = (net income − operating cash flow) ÷ average total assets. Annual report data, used after the filing date. A missing value is given 0.5.
8. Composite = 0.50 × dollar volume rank + 0.25 × gross profitability rank + 0.25 × low-accruals rank. Ties keep the dollar-volume order.
9. A current holding is kept while its composite rank is within twice the sector's slots. The remaining slots go to the highest-ranked stocks not held.
10. Weights: within a sector proportional to dollar volume and scaled to the sector budget. No stock may exceed 20% of the stock book; the excess is spread over the sector's other holdings in proportion to their weights, and what cannot be placed stays in BIL.

**A.2 The volatility cap (every trading day, 10:00 a.m.)**

1. Compute the daily returns of the current book at its target weights over the last 21 trading days and annualise their standard deviation with √252.
2. Target exposure = min(1, 0.15 ÷ volatility).
3. On the first trading day of the month the exposure is set to the target. On other days it is changed only if the target differs from the exposure in force by more than 0.10.
4. All stock weights are scaled by the exposure. The remainder is held in BIL, less a cash buffer of 1% of the account.

**A.3 Execution and costs**

Orders are market-on-close on the decision day, sells before buys. Every fill is charged 10 basis points of traded value. There is no leverage and there are no short positions. Starting capital is USD 10 million. If the constituent list is not available on the first day of a backtest, the first book is built on the first trading day on which it is, from the same month-end signal.

**A.4 The credit-spread switch (Section 6 only; not part of F3)**

1. On the last trading day of each month, take the most recent BAA10Y observation dated before that day and the mean of all observations in the 365 days before it.
2. If the latest value is above the mean, the switch is on for the next month; otherwise it is off.
3. From the first trading day of the next month every stock weight is multiplied by 0.5 if the switch is on. The change is traded with the monthly rebalance, and the money released goes to BIL.

## Appendix B. Parameters

Table 22 gives the origin of each parameter, the detail behind Table 20. Table 23 gives the values as they appear in the delivered code (`main.py`, QuantConnect project `R9 F3 Final`).

**Table 22. Origin of the parameters, one by one**

| Parameter | Value | How it was set |
|---|---|---|
| Universe | S&P 500 constituents of the day | Fixed in the first protocol, before any backtest |
| Dollar-volume window | 63 trading days | Fixed in the first protocol (about one quarter); never tuned |
| Quality measures | Gross profitability, low accruals | The two of 18 literature factors that passed a screen written in advance |
| Composite weights | 0.50 / 0.25 / 0.25 | Fixed in the protocol: dollar volume keeps half, the two admitted factors share the rest. Re-examined in Round 9 (Section 8.2) |
| Number of names | 15 | The F1 value, chosen in an early round from 15, 20, 25 and 30 on in-sample data. The sector versions were first run with 20 names; the 15-name versions were added by a dated amendment after those results had been seen (Section 4.4) |
| Sectors held | Five | Round 9. Defined before the backtests as one of two candidates (five or all eleven); chosen by the team on 5 December (Sections 3.3 and 4.3) |
| Sector budget | Share of the five sectors' dollar volume | Round 9 protocol, before the backtests. Index sector weights were the alternative (Section 9) |
| Slots per sector | Largest remainder, at least one | Round 9 protocol, before the backtests |
| Candidate pool | Slots × 10 ÷ 3, rounded up | The 50-for-15 ratio of F1, applied sector by sector; not tuned |
| Buffer | Keep while within twice the sector's slots | The F1 rule (sell below twice the number of holdings), following Novy-Marx and Velikov (2016) |
| Sizing inside a sector | Proportional to dollar volume | The original rule of the strategy; compared in an earlier round with equal, square-root and inverse-volatility weights on in-sample data. Three-indicator sizing was run on the same stocks in Round 9 (Section 8.4) |
| Name cap | 20% of the stock book | Rule "3 ÷ number of names" written in the protocol |
| Volatility target | 15% a year | Early grid; since then kept as a statement of risk preference (Section 8.2) |
| Volatility window | 21 trading days | Fixed in the protocol |
| Threshold between rebalances | 0.10 | Fixed in the protocol |
| Rebalancing | Monthly; signal at month-end, trade on the next trading day | Fixed in the protocol |
| Trading cost | 10 bp per side | Used throughout; Section 7 reports higher costs |

*Source: authors' project protocols.*

**Table 23. Parameters of F3 and their names in the code**

| # | Parameter | Value | Name in `main.py` |
|---|---|---|---|
| 1 | Universe | S&P 500 constituents of the day with 252 daily closes; one share class per company | `MIN_PRICE_BARS`, `SAME_COMPANY` |
| 2 | Sectors held | Morningstar codes 311 (technology), 308 (communication services), 205 (consumer defensive), 206 (healthcare) and 207 (utilities) | `SECTORS` |
| 3 | Dollar-volume window | 63 trading days | `DOLLAR_VOLUME_DAYS` |
| 4 | Number of names | 15 | `HOLDINGS` |
| 5 | Minimum per sector | 1 | `MIN_PER_SECTOR` |
| 6 | Candidate pool | Slots × 10 ÷ 3, rounded up | `pool_size` |
| 7 | Quality measures | Gross profit ÷ total assets; low accruals (annual reports) | `quality_factors` |
| 8 | Composite weights | 0.50 / 0.25 / 0.25 | `SCORE_WEIGHTS` |
| 9 | Keep rule | Keep a holding while it ranks within 2 × the sector's slots | `KEEP_MULTIPLE` |
| 10 | Weighting | Proportional to dollar volume within the sector | `capped_weights` |
| 11 | Name cap | 0.20 of the stock book | `MAX_WEIGHT` |
| 12 | Volatility target | 0.15 annualised | `VOL_TARGET` |
| 13 | Volatility window | 21 daily returns | `VOL_DAYS` |
| 14 | Threshold between rebalances | 0.10 of exposure | `REBALANCE_BAND` |
| 15 | Invested share | 0.99 of the account in stocks and BIL; the rest is cash | `INVESTED` |
| 16 | Trading cost | 0.001 of traded value on every fill | `FEE_RATE` |
| 17 | Starting capital | USD 10 million | `START_CASH` |
| 18 | Rebalancing | Monthly; decided at 10:00 a.m. on the first trading day, filled at that day's close | `trade_at_10am` |

*Source: the block of named constants at the top of `main.py` (QuantConnect project `R9 F3 Final`, 40528275).*

## Appendix C. Additional tables and figures

*This appendix holds the tables and figures that the sections of the report refer to. The order follows the report.*

### C.1 Calendar years (Section 3.4)

Table 24 and Figure 4 give the 17 calendar years.

**Table 24. Calendar-year returns of SPY, F1 and F3, 2010–2026**

| Year | SPY | F1 | F3 | F3 minus SPY (pp) | F3 minus F1 (pp) | F3 max drawdown in the year | F3 average stock exposure |
|---|---|---|---|---|---|---|---|
| 2010 | +15.1% | +11.4% | +9.9% | −5.2 | −1.5 | 10.5% | 90% |
| 2011 | +1.9% | −6.2% | +7.9% | +6.0 | +14.1 | 11.2% | 85% |
| 2012 | +16.1% | +21.2% | +13.2% | −2.9 | −8.0 | 11.4% | 98% |
| 2013 | +32.2% | +25.9% | +24.5% | −7.7 | −1.4 | 5.9% | 100% |
| 2014 | +13.5% | +11.0% | +21.1% | +7.7 | +10.2 | 5.9% | 96% |
| 2015 | +1.3% | +7.9% | +4.0% | +2.7 | −3.9 | 14.1% | 91% |
| 2016 | +12.0% | +13.1% | +8.3% | −3.7 | −4.9 | 5.7% | 95% |
| 2017 | +21.7% | +33.9% | +32.8% | +11.1 | −1.1 | 3.0% | 100% |
| 2018 | −4.6% | −2.0% | −5.6% | −1.0 | −3.5 | 17.1% | 80% |
| 2019 | +31.2% | +31.3% | +33.7% | +2.5 | +2.5 | 8.4% | 87% |
| 2020 | +18.3% | +20.1% | +17.5% | −0.8 | −2.6 | 14.9% | 64% |
| 2021 | +28.7% | +28.1% | +29.6% | +0.8 | +1.5 | 8.6% | 89% |
| 2022 | −18.2% | −19.4% | −16.9% | +1.3 | +2.5 | 19.8% | 49% |
| 2023 | +26.2% | +48.6% | +49.3% | +23.1 | +0.7 | 8.3% | 81% |
| 2024 | +24.9% | +40.1% | +40.6% | +15.7 | +0.6 | 10.1% | 81% |
| 2025 | +17.7% | +18.5% | +20.6% | +2.9 | +2.1 | 13.9% | 78% |
| 2026 (to 3 Dec) | +9.2% | +2.0% | +12.8% | +3.5 | +10.7 | 13.5% | 59% |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026), calendar years cut from the two continuous backtests; `tables/yearly_returns.md`. Each backtest starts flat with USD 10 million, so 2010 and 2020 are start-up years. Maximum drawdown in the year is measured from the running peak within the year, the value at the start of the year included.*

![Figure 4. Calendar-year returns of SPY, F1 and F3, 2010–2026.](figures/yearly.png)

**Figure 4. Calendar-year returns of SPY, F1 and F3, 2010–2026.** Years are cut from the two continuous backtests; 2026 ends on 3 December.

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026); `tables/yearly_returns.md`.*

### C.2 The course windows in detail (Section 3.1)

Table 25 lists every measure and every guideline item behind the two scorecards.

**Table 25. The six course windows in detail, both ways of running a window**

| Window | Version and run | Period return | Sharpe | Max drawdown | Drawdown duration (months) | Daily volatility | Average stock exposure | Guideline items missed |
|---|---|---|---|---|---|---|---|---|
| In-sample | SPY | +72.8% | 0.82 | 19.3% | 8.9 | 0.85% | — | drawdown, duration |
| In-sample | F1, separate start | +118.9% | 1.09 | 18.8% | 14.0 | 0.92% | 85.2% | drawdown, duration |
| In-sample | F1, cut | +110.2% | 1.04 | 18.9% | 14.0 | 0.91% | 85.4% | drawdown, duration |
| In-sample | F3, separate start | +86.1% | 0.96 | 17.1% | 13.5 | 0.81% | 90.8% | drawdown, duration |
| In-sample | F3, cut | +88.8% | 0.98 | 17.1% | 13.5 | 0.82% | 90.7% | drawdown, duration |
| OOS A | SPY | +15.5% | 2.29 | 5.4% | 1.5 | 0.67% | — | none |
| OOS A | F1, separate start | +23.8% | 2.37 | 9.3% | 2.6 | 1.04% | 67.8% | daily volatility |
| OOS A | F1, cut | +21.8% | 2.14 | 9.3% | 2.6 | 1.06% | 68.6% | daily volatility |
| OOS A | F3, separate start | +40.2% | 3.95 | 6.7% | 1.6 | 1.03% | 83.0% | daily volatility |
| OOS A | F3, cut | +38.1% | 3.73 | 7.0% | 1.7 | 1.04% | 84.5% | daily volatility |
| OOS B | SPY | −20.2% | −1.72 | 21.1% | 5.9 | 1.58% | — | drawdown, duration, Sharpe, daily volatility |
| OOS B | F1, separate start | −12.1% | −1.72 | 13.0% | 5.9 | 0.95% | 35.4% | drawdown, duration, Sharpe |
| OOS B | F1, cut | −12.1% | −1.72 | 12.9% | 5.9 | 0.94% | 34.8% | drawdown, duration, Sharpe |
| OOS B | F3, separate start | −14.3% | −1.99 | 14.7% | 5.9 | 0.97% | 44.8% | drawdown, duration, Sharpe |
| OOS B | F3, cut | −14.7% | −2.05 | 15.3% | 5.9 | 0.97% | 48.2% | drawdown, duration, Sharpe |
| OOS C | SPY | +5.7% | 0.66 | 4.5% | 2.0 | 0.77% | — | none |
| OOS C | F1, separate start | +10.6% | 1.05 | 7.9% | 2.4 | 1.07% | 48.3% | daily volatility |
| OOS C | F1, cut | +8.9% | 0.87 | 7.6% | 2.5 | 1.06% | 47.5% | daily volatility |
| OOS C | F3, separate start | +14.4% | 1.44 | 6.9% | 2.5 | 1.07% | 53.3% | daily volatility |
| OOS C | F3, cut | +12.4% | 1.23 | 6.4% | 2.5 | 1.08% | 53.5% | daily volatility |
| Covid stress | SPY | +2.5% | 0.32 | 33.7% | 5.4 | 2.80% | — | stress test passed |
| Covid stress | F1, separate start | +6.5% | 0.71 | 15.6% | 5.4 | 1.24% | 48.5% | stress test passed |
| Covid stress | F1, cut | +10.3% | 1.06 | 14.8% | 4.7 | 1.25% | 49.0% | stress test passed |
| Covid stress | F3, separate start | +1.9% | 0.26 | 15.0% | 5.4 | 1.19% | 54.4% | stress test passed |
| Covid stress | F3, cut | +5.3% | 0.61 | 14.9% | 5.4 | 1.20% | 54.8% | stress test passed |
| Liberation Day stress | SPY | +6.0% | 0.43 | 18.8% | 4.1 | 1.61% | — | stress test passed |
| Liberation Day stress | F1, separate start | +3.8% | 0.28 | 13.2% | 4.2 | 1.10% | 52.1% | stress test passed |
| Liberation Day stress | F1, cut | −2.3% | −0.45 | 14.1% | 5.7 | 1.06% | 42.9% | stress test passed |
| Liberation Day stress | F3, separate start | +2.7% | 0.15 | 13.0% | 5.1 | 1.12% | 58.7% | stress test passed |
| Liberation Day stress | F3, cut | +2.5% | 0.13 | 13.9% | 4.3 | 1.06% | 64.3% | stress test passed |

*Source: as Tables 7 and 8; `tables/course_windows.md`. Guidelines: maximum drawdown below 10%, drawdown duration below 4 months, Sharpe ratio of at least 0.6 and daily volatility below 1%. The last column names the guideline items a row misses; in the two stress windows the test is a period return above −15%. SPY is the same in both ways.*

### C.3 Why the two ways of running a window differ (Section 3.1)

Across the twelve cases, six windows and two versions, the two ways differ by between −3.77 and +8.68 percentage points of period return; for F3 the range is −3.43 to +2.09. Table 26 splits each difference into the day of the first book and the days after it, Table 27 shows how far apart the two books are, and Table 28 names the stocks in which they differ in the first month.

**Table 26. Where the difference in return arises** (each cell: separate start / cut / difference in percentage points)

| Window | Version | First book of the separate start | Whole window: separate start / cut / difference (pp) | To the close of that day: separate start / cut / difference (pp) | After that day: separate start / cut / difference (pp) |
|---|---|---|---|---|---|
| In-sample | F1 | 2015-01-02 | +118.86% / +110.18% / +8.68 | −0.10% / +0.06% / −0.15 | +119.08% / +110.06% / +9.02 |
| In-sample | F3 | 2015-01-02 | +86.08% / +88.76% / −2.68 | −0.10% / +0.08% / −0.17 | +86.27% / +88.62% / −2.35 |
| OOS A | F1 | 2024-01-02 | +23.80% / +21.82% / +1.98 | −0.10% / −1.64% / +1.54 | +23.92% / +23.85% / +0.07 |
| OOS A | F3 | 2024-01-02 | +40.21% / +38.12% / +2.09 | −0.10% / −1.31% / +1.21 | +40.35% / +39.95% / +0.40 |
| OOS B | F1 | 2022-04-01 | −12.14% / −12.06% / −0.08 | −0.10% / −0.04% / −0.06 | −12.05% / −12.03% / −0.03 |
| OOS B | F3 | 2022-04-01 | −14.30% / −14.65% / +0.36 | −0.10% / −0.02% / −0.08 | −14.21% / −14.64% / +0.43 |
| OOS C | F1 | 2026-05-01 | +10.64% / +8.86% / +1.79 | −0.10% / +0.72% / −0.82 | +10.75% / +8.08% / +2.68 |
| OOS C | F3 | 2026-05-01 | +14.37% / +12.44% / +1.92 | −0.10% / +0.82% / −0.92 | +14.48% / +11.53% / +2.95 |
| Covid stress | F1 | 2020-02-04 | +6.49% / +10.26% / −3.77 | −0.10% / +2.93% / −3.03 | +6.60% / +7.12% / −0.53 |
| Covid stress | F3 | 2020-02-04 | +1.90% / +5.33% / −3.43 | −0.10% / +3.19% / −3.29 | +2.00% / +2.07% / −0.07 |
| Liberation Day stress | F1 | 2025-01-02 | +3.80% / −2.29% / +6.09 | −0.10% / −0.43% / +0.33 | +3.90% / −1.87% / +5.77 |
| Liberation Day stress | F3 | 2025-01-02 | +2.66% / +2.46% / +0.19 | −0.10% / +0.47% / −0.57 | +2.76% / +1.98% / +0.77 |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026); `tables/two_ways.md`. The first book of a separate start fills at the close of the day shown; the two legs compound to the whole window. Differences are computed before rounding.*

**Table 27. How far apart the two books are**

| Window | Version | Monthly rebalances | With the same 15 names | Names in common, average of 15 | Same names and weights from | Exposure factor set on the first day: separate start | cut | Average stock exposure: separate start | cut | Average gap in the exposure factor at rebalances (pp) |
|---|---|---|---|---|---|---|---|---|---|---|
| In-sample | F1 | 60 | 0 | 13.7 | — | 86.6% | 84.6% | 85.2% | 85.4% | 1.0 |
| In-sample | F3 | 60 | 46 | 14.6 | 2016-03-01 | 96.0% | 89.4% | 90.8% | 90.7% | 0.2 |
| OOS A | F1 | 7 | 0 | 13.1 | — | 84.7% | 85.4% | 67.8% | 68.6% | 0.8 |
| OOS A | F3 | 7 | 0 | 12.4 | — | 100.0% | 100.0% | 83.0% | 84.5% | 1.8 |
| OOS B | F1 | 6 | 0 | 13.0 | — | 35.8% | 34.3% | 35.4% | 34.8% | 0.7 |
| OOS B | F3 | 6 | 0 | 12.7 | — | 39.3% | 46.6% | 44.8% | 48.2% | 3.8 |
| OOS C | F1 | 6 | 0 | 13.0 | — | 58.4% | 60.1% | 48.3% | 47.5% | 0.6 |
| OOS C | F3 | 6 | 0 | 11.8 | — | 64.5% | 68.7% | 53.3% | 53.5% | 2.0 |
| Covid stress | F1 | 6 | 0 | 13.7 | — | 96.8% | 85.7% | 48.5% | 49.0% | 2.1 |
| Covid stress | F3 | 6 | 6 | 15.0 | 2020-03-02 | 100.0% | 98.6% | 54.4% | 54.8% | 0.2 |
| Liberation Day stress | F1 | 7 | 0 | 10.7 | — | 66.8% | 53.9% | 52.1% | 42.9% | 10.5 |
| Liberation Day stress | F3 | 7 | 0 | 11.6 | — | 76.4% | 94.1% | 58.7% | 64.3% | 6.7 |

*Source: as Table 26; monthly target holdings and daily stock exposure of the same backtests. The exposure factor is the figure the volatility cap sets at 10:00 (Section 2.4).*

**Table 28. Names that differ in the first month of each window**

| Window | Version | Names that differ | Only in the continuous run (rank / slots) | of which it held the month before | Only in the separate start (rank / slots) | of which the continuous run held the month before |
|---|---|---|---|---|---|---|
| In-sample | F1 | 4 | C, IBM, JPM, VZ | 4 of 4 | CMCSA, CVX, GILD, HAL | 0 of 4 |
| In-sample | F3 | 4 | CRM (9 / 5), GILD (5 / 4), KO (3 / 2), VZ (4 / 3) | 4 of 4 | ACT (4 / 4), CMCSA (3 / 3), MU (5 / 5), PM (2 / 2) | 0 of 4 |
| OOS A | F1 | 2 | CSCO, V | 2 of 2 | COST, QCOM | 0 of 2 |
| OOS A | F3 | 4 | JNJ (4 / 3), MU (14 / 8), NOW (10 / 8), WMT (2 / 1) | 4 of 4 | COST (1 / 1), MRK (2 / 3), PANW (6 / 8), QCOM (4 / 8) | 0 of 4 |
| OOS B | F1 | 2 | BAC, HD | 2 of 2 | CVX, XOM | 0 of 2 |
| OOS B | F3 | 3 | INTC (9 / 8), JNJ (4 / 2), WMT (2 / 1) | 3 of 3 | COST (1 / 1), MRNA (1 / 2), NOW (4 / 8) | 0 of 3 |
| OOS C | F1 | 2 | AVGO, V | 2 of 2 | CRM, NOW | 0 of 2 |
| OOS C | F3 | 4 | ADBE (15 / 9), AVGO (13 / 9), JNJ (4 / 2), UNH (3 / 2) | 4 of 4 | ABBV (2 / 2), AMD (9 / 9), LLY (1 / 2), QCOM (7 / 9) | 0 of 4 |
| Covid stress | F1 | 2 | ADBE, JNJ | 2 of 2 | BA, BKNG | 0 of 2 |
| Covid stress | F3 | 0 | — | — | — | — |
| Liberation Day stress | F1 | 5 | AMD, CRWD, QCOM, TSLA, V | 5 of 5 | CRM, HD, LLY, MU, PLTR | 0 of 5 |
| Liberation Day stress | F3 | 4 | NEE (2 / 1), QCOM (10 / 9), UBER (11 / 9), WMT (2 / 1) | 4 of 4 | AVGO (5 / 9), COST (1 / 1), CRM (7 / 9), VST (1 / 1) | 0 of 4 |

*Source: monthly target holdings of the backtests of Tables 7 and 8; `tables/two_ways.md`. For F3 the brackets give the stock's rank by composite score in its sector pool and the sector's number of slots that month: a stock is bought within the slots and kept within twice the slots. The engine does not record the rank for F1. Meta Platforms appears as FB in the backtest that starts in 2020 and as META in windows that start after June 2022; the two are counted as one company.*

- **The day of the first book.** A separate start is in cash until the close of its first day, and its return that day is the cost of buying the book, −0.10%. The continuous run holds last month's book that day and takes whatever the market did. In the Covid window the separate start built its book on 4 February 2020, one trading day late, and over those two days the continuous run gained 3.19%. In OOS A the continuous book fell 1.31% on 2 January 2024 while the separate start was not yet invested, and 1.21 of the 2.09 points come from that day.
- **The book that follows.** Each name that only the continuous run holds in the first month was already in its book the month before, and none of the names that only the separate start holds was. In the five short windows the two books share 10.7 to 13.7 of the 15 names on average. After the first day F3 returned 14.48% against 11.53% in OOS C.
- **Convergence.** In the in-sample window the two F3 books are identical from the rebalance of 1 March 2016. Up to that day the separate start returned 1.46% and the continuous run 2.92%; after it the two returns are the same. In none of the 60 in-sample rebalances do the two F1 books hold the same 15 names; they share 13.7 on average.

### C.4 Dollar volume by sector (Section 4.1)

Table 29 gives the numbers behind Figure 2.

**Table 29. Dollar-volume shares of the five sectors and the split of the F3 sector budget**

| Period | Technology | Communication services | Healthcare | Consumer defensive | Utilities | Five sectors together | F3 budget: technology + communication | F3 budget: three defensive sectors |
|---|---|---|---|---|---|---|---|---|
| 2010–2013 | 22.1% | 6.3% | 10.4% | 6.9% | 2.7% | 48.3% | 59% | 41% |
| 2014–2017 | 16.3% | 9.8% | 13.6% | 7.2% | 2.9% | 49.8% | 52% | 48% |
| 2018–2021 | 22.3% | 10.5% | 11.4% | 5.8% | 2.6% | 52.7% | 62% | 38% |
| 2022–2026 | 33.3% | 8.8% | 9.0% | 4.7% | 2.2% | 57.9% | 72% | 28% |
| 2026 only | 42.2% | 9.1% | 7.4% | 3.8% | 2.1% | 64.6% | 79% | 21% |

*Source: monthly sector dollar-volume shares recorded by the QuantConnect backtests of 5 December 2026 (project 40439778), averages of the monthly values; `tables/dollar_volume_sector_shares.md`. Sector labels are today's Morningstar classification applied to all history.*

### C.5 The eight combinations and the distance from the index (Sections 4.4 and 4.5)

Figure 5 plots the eight combinations of Table 13, and Table 30 measures how far F3, F1 and the eleven-sector version are from SPY.

![Figure 5. Return against the weight of the seven large technology stocks.](figures/grid.png)

**Figure 5. Annualised return against the weight of the seven large technology stocks.** (a) 2010–2019. (b) 2020–2026. Filled markers hold five sectors and open markers eleven; circles hold 15 names and squares 20. An arrow joins a version sized by dollar volume to the same stocks sized by the three indicators.

*Source: as Table 13; `figures/source_data/grid.csv`.*

**Table 30. Distance from SPY: F3, F1 and the eleven-sector version**

| Version | Period | Daily correlation with SPY | Beta | Tracking error | Sector gap | Stock gap | Annualised return minus SPY (pp) | Calendar years above SPY |
|---|---|---|---|---|---|---|---|---|
| F3 | 2010–2019 | 0.86 | 0.75 | 7.6% | 47.8% | 82.0% | +0.9 | 5 of 10 |
| F1 | 2010–2019 | 0.86 | 0.84 | 7.8% | 42.7% | 79.0% | +0.6 | 6 of 10 |
| Eleven sectors, 15 names | 2010–2019 | 0.90 | 0.82 | 6.5% | 9.4% | 81.8% | +0.1 | 5 of 10 |
| F3 | 2020–2026 | 0.78 | 0.62 | 12.5% | 39.7% | 72.0% | +6.1 | 6 of 7 |
| F1 | 2020–2026 | 0.75 | 0.62 | 13.5% | 45.6% | 66.4% | +3.6 | 4 of 7 |
| Eleven sectors, 15 names | 2020–2026 | 0.79 | 0.63 | 12.3% | 10.3% | 71.3% | −2.7 | 2 of 7 |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026); `tables/versus_index.md`. Sector gap = half the sum of absolute differences between the version's sector weights and SPY's; stock gap = the same over all constituents; 0 means identical to the index and 100% means no overlap.*

### C.6 The volatility cap (Section 5.2)

Table 31 compares F3 as run with its own book held in full, Table 32 shows why the cap has worked harder since 2020, and Tables 33 and 34 give the calendar years and group the rising years by the volatility of the F3 book itself. Figure 6 shows the cap at work in 2020.

**Table 31. F3 as run, the same book always fully invested (estimated), and SPY**

| Period | Series | Annualised return | Sharpe | Maximum drawdown | Annualised volatility |
|---|---|---|---|---|---|
| 2010–2019 | F3 as run | 14.4% | 1.07 | 17.1% | 12.9% |
| 2010–2019 | Same book, always fully invested (estimated) | 15.5% | 1.00 | 25.9% | 15.1% |
| 2010–2019 | SPY | 13.5% | 0.90 | 19.3% | 14.7% |
| 2020–2026 | F3 as run | 20.4% | 1.07 | 20.2% | 16.1% |
| 2020–2026 | Same book, always fully invested (estimated) | 26.4% | 0.90 | 35.7% | 27.2% |
| 2020–2026 | SPY | 14.4% | 0.63 | 33.7% | 20.1% |

*Source: as Table 15; `tables/cap_effect.md`. The fully invested series holds the estimated stock-book return at 100% every day; turnover and fees are left as in the backtest. Sharpe over the BIL return.*

**Table 32. Why the cap has worked harder since 2020**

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

*Source: as Table 15; monthly target holdings of the same backtests; `tables/cap_effect.md`. Volatility = standard deviation of daily returns × √252.*

**Table 33. The volatility cap, year by year**

| Year | Average stock exposure | Days with exposure of 95% or more | F3 | Same book, always fully invested (estimated) | F3 minus fully invested (pp) | SPY | F3 minus SPY (pp) | Book volatility (estimated) | SPY volatility | Technology and communication, share of book |
|---|---|---|---|---|---|---|---|---|---|---|
| 2010 | 89.8% | 56% | +9.9% | +9.0% | +1.0 | +15.1% | −5.2 | 16.0% | 18.0% | 57.7% |
| 2011 | 85.5% | 59% | +7.9% | +10.3% | −2.4 | +1.9% | +6.0 | 18.4% | 23.0% | 59.7% |
| 2012 | 97.6% | 77% | +13.2% | +13.5% | −0.3 | +16.1% | −2.9 | 12.8% | 13.0% | 60.1% |
| 2013 | 100.0% | 100% | +24.5% | +24.8% | −0.3 | +32.2% | −7.7 | 10.6% | 11.2% | 57.2% |
| 2014 | 96.1% | 73% | +21.1% | +24.0% | −2.9 | +13.5% | +7.7 | 13.2% | 11.3% | 54.7% |
| 2015 | 90.8% | 60% | +4.0% | +6.0% | −2.0 | +1.3% | +2.7 | 17.1% | 15.4% | 52.5% |
| 2016 | 95.3% | 78% | +8.3% | +8.7% | −0.5 | +12.0% | −3.7 | 12.7% | 13.1% | 49.5% |
| 2017 | 100.0% | 100% | +32.8% | +32.8% | 0.0 | +21.7% | +11.1 | 8.6% | 6.7% | 52.6% |
| 2018 | 80.1% | 44% | −5.6% | −9.7% | +4.1 | −4.6% | −1.0 | 21.2% | 17.0% | 60.0% |
| 2019 | 87.0% | 47% | +33.7% | +44.5% | −10.8 | +31.2% | +2.5 | 16.2% | 12.5% | 58.2% |
| 2020 | 64.3% | 19% | +17.5% | +35.0% | −17.5 | +18.3% | −0.8 | 36.7% | 33.4% | 64.9% |
| 2021 | 89.3% | 54% | +29.6% | +35.7% | −6.2 | +28.7% | +0.8 | 17.0% | 13.0% | 66.6% |
| 2022 | 48.9% | 0% | −16.9% | −29.8% | +12.8 | −18.2% | +1.3 | 32.2% | 24.2% | 69.2% |
| 2023 | 81.3% | 21% | +49.3% | +66.3% | −17.0 | +26.2% | +23.1 | 18.6% | 13.1% | 68.4% |
| 2024 | 81.1% | 33% | +40.6% | +53.1% | −12.5 | +24.9% | +15.7 | 20.4% | 12.6% | 73.5% |
| 2025 | 78.4% | 34% | +20.6% | +27.7% | −7.1 | +17.7% | +2.9 | 24.7% | 19.5% | 71.3% |
| 2026 | 59.4% | 10% | +12.8% | +20.7% | −8.0 | +9.2% | +3.5 | 34.0% | 15.4% | 79.2% |

*Source: as Table 15; `tables/cap_effect.md`. The "fully invested" column and the book volatility are estimated from the daily returns of the backtest and the stock exposure at the previous close; they are not a separate backtest. 2026 ends on 3 December.*

**Table 34. Rising years grouped by the volatility of the F3 stock book (estimated)**

| Kind of year | Years | Average stock exposure | F3, average yearly return | Same book, always fully invested (estimated) | F3 minus fully invested (pp) | SPY | F3 minus SPY (pp) | Years F3 above SPY |
|---|---|---|---|---|---|---|---|---|
| SPY rose, book volatility below 15% | 5: 2012, 2013, 2014, 2016, 2017 | 97.8% | +20.0% | +20.8% | −0.8 | +19.1% | +0.9 | 2 of 5 |
| SPY rose, book volatility 15% to 25% | 8: 2010, 2011, 2015, 2019, 2021, 2023, 2024, 2025 | 85.4% | +24.5% | +31.6% | −7.1 | +18.4% | +6.1 | 7 of 8 |
| SPY rose, book volatility 25% or more | 2: 2020, 2026 | 61.8% | +15.1% | +27.9% | −12.7 | +13.8% | +1.3 | 1 of 2 |

*Source: as Table 15; `tables/cap_by_market_state.md`. Simple averages over the years of each group. The groups hold two to eight years each; the table describes what happened and is not a statistical test.*

![Figure 6. The volatility cap in 2020.](figures/cap_covid.png)

**Figure 6. The volatility cap in 2020.** (a) Value of SPY and F3, 2 January 2020 = 100. (b) Volatility of the F3 stock book over the past 21 trading days, annualised, estimated from the daily returns of the backtest; the dashed line is the 15% target. (c) Stock exposure of F3 at the close. Dotted vertical lines mark SPY's closing high on 19 February and its closing low on 23 March. The figure uses the continuous backtest that starts on 2 January 2020, not the stand-alone course window of Section 3.1.

*Source: QuantConnect native backtest (project 40439778, run 5 December 2026); `tables/cap_effect.md`; `figures/source_data/cap_covid.csv`. The rule itself looks at the past 21 days of the book held on the day (Section 2.4), so panel (b) approximates what the rule saw.*

### C.7 Concentration and risk measures (Section 5.3)

Figure 7 follows the weight of the seven large technology stocks month by month, and Table 35 gives the standard risk measures.

![Figure 7. Weight of the seven large technology stocks, 2010–2026.](figures/concentration.png)

**Figure 7. Weight of the seven large technology stocks, 2010–2026.** (a) Share of the stock book at each monthly rebalance. (b) Share of the account, after the volatility cap. The dashed vertical line separates the two backtests.

*Source: as Table 16; SPY weights from the engine's monthly record; `figures/source_data/concentration.csv`.*

**Table 35. Risk measures: SPY, F1 and F3**

| Measure | SPY, 2010–2019 | F1, 2010–2019 | F3, 2010–2019 | SPY, 2020–2026 | F1, 2020–2026 | F3, 2020–2026 |
|---|---|---|---|---|---|---|
| Daily volatility | 0.93% | 0.91% | 0.81% | 1.27% | 1.05% | 1.01% |
| Annualised volatility | 14.7% | 14.4% | 12.9% | 20.1% | 16.7% | 16.1% |
| 1-day VaR 95% | 1.54% | 1.52% | 1.31% | 1.77% | 1.69% | 1.60% |
| 1-day VaR 99% | 2.74% | 2.45% | 2.20% | 3.61% | 2.93% | 2.73% |
| Worst day | −6.4% (2011-08-08) | −4.6% (2018-10-10) | −4.3% (2018-02-05) | −10.9% (2020-03-16) | −4.4% (2020-06-11) | −4.4% (2020-06-11) |
| Worst month | −8.8% (2018-12) | −9.4% (2019-05) | −7.3% (2015-08) | −12.5% (2020-03) | −6.3% (2022-12) | −6.5% (2022-04) |
| Daily hit ratio | 55.3% | 55.6% | 56.2% | 54.5% | 55.5% | 55.0% |
| Monthly hit ratio | 69.2% | 62.5% | 61.7% | 63.1% | 59.5% | 63.1% |
| Months above SPY | — | 48.3% | 50.0% | — | 51.2% | 51.2% |
| Max drawdown | 19.3% | 18.9% | 17.1% | 33.7% | 22.9% | 20.2% |
| Drawdown duration (months) | 9.1 | 14.0 | 13.5 | 23.2 | 18.0 | 16.5 |
| Beta to SPY | 1.00 | 0.84 | 0.75 | 1.00 | 0.62 | 0.62 |

*Source: daily returns of the QuantConnect backtests of 5 December 2026 (project 40439778); `tables/risk_measures.md`. One-day value at risk is historical: the loss exceeded on 5% (1%) of trading days.*

### C.8 The credit-spread switch (Section 6)

Tables 36, 37 and 38 give the course windows, the days with the switch on and off, and the calendar years, with and without the switch (Section 6.3). Tables 39 and 40 do the same for the reference decade 2000–2009 (Section 6.4).

**Table 36. The six course windows with and without the switch, each window started on its own** (period return / Sharpe ratio / maximum drawdown)

| Window | F3 | F3 + switch | Average stock exposure, F3 → F3 + switch | Switch on (months) | Guideline items met, F3 → F3 + switch |
|---|---|---|---|---|---|
| In-sample | +86.1% / 0.96 / 17.1% | +79.4% / 1.13 / 12.1% | 90.8% → 71.0% | 28 of 60 | 2 of 4 → 2 of 4 |
| OOS A | +40.2% / 3.95 / 6.7% | +40.2% / 3.95 / 6.7% | 83.0% → 83.0% | 0 of 7 | 3 of 4 → 3 of 4 |
| OOS B | −14.3% / −1.99 / 14.7% | −7.1% / −2.02 / 7.3% | 44.8% → 22.3% | 6 of 6 | 1 of 4 → 2 of 4 |
| OOS C | +14.4% / 1.44 / 6.9% | +14.4% / 1.44 / 6.9% | 53.3% → 53.3% | 0 of 6 | 3 of 4 → 3 of 4 |
| Covid stress | +1.9% / 0.26 / 15.0% | −1.2% / −0.18 / 12.0% | 54.4% → 33.9% | 5 of 6 | stress test: passed → passed |
| Liberation Day stress | +2.7% / 0.15 / 13.0% | −0.8% / −0.34 / 10.7% | 58.7% → 44.1% | 4 of 7 | stress test: passed → passed |

*Source: QuantConnect native backtests (project 40439778, run 5 December 2026), one backtest per window and version; `tables/switch_on_f3.md`. The F3 column is the F3 row of Table 7. Guideline items as in Section 3.1.*

**Table 37. Returns with the switch on and off, and in F3's two deepest drawdowns**

| Days counted | Trading days | Share with the switch on | F3 | F3 + switch | SPY |
|---|---|---|---|---|---|
| 2010–2019, days with the switch on | 1,002 | 100% | +66.3% | +30.5% | +82.9% |
| 2010–2019, days with the switch off | 1,514 | 0% | +129.8% | +128.9% | +92.8% |
| 2020–2026, days with the switch on | 701 | 100% | +58.1% | +30.2% | +54.7% |
| 2020–2026, days with the switch off | 1,039 | 0% | +128.5% | +127.8% | +63.3% |
| 2010–2019, F3's deepest drawdown: 2018-08-30 to 2018-12-24 | 79 | 68% | −17.1% | −12.1% | −18.4% |
| 2020–2026, F3's deepest drawdown: 2021-12-27 to 2022-10-12 | 200 | 78% | −20.2% | −14.1% | −24.4% |

*Source: daily returns of the same backtests; `tables/switch_on_f3.md`. A day counts as on when the switch was on at the previous close, so that the day's return was earned with half the position. Returns are compounded over the days of a group, which are not consecutive. A drawdown runs from the close of F3's high to the close of its low. These figures are computed from the daily returns and are not separate backtests.*

**Table 38. F3 with and without the credit-spread switch, calendar years**

| Year | SPY | F3 | F3 + switch | Difference (pp) | Average stock exposure: F3 | F3 + switch | Switch on (months) | Trading days with the switch on |
|---|---|---|---|---|---|---|---|---|
| 2010 | +15.1% | +9.9% | +0.6% | −9.3 | 90% | 66% | 6 of 12 | 51% |
| 2011 | +1.9% | +7.9% | +5.4% | −2.4 | 85% | 74% | 4 of 12 | 33% |
| 2012 | +16.1% | +13.2% | +3.5% | −9.7 | 98% | 65% | 8 of 12 | 68% |
| 2013 | +32.2% | +24.5% | +24.5% | 0.0 | 100% | 100% | 0 of 12 | 0% |
| 2014 | +13.5% | +21.1% | +20.9% | −0.2 | 96% | 88% | 2 of 12 | 16% |
| 2015 | +1.3% | +4.0% | +2.1% | −1.8 | 91% | 45% | 12 of 12 | 100% |
| 2016 | +12.0% | +8.3% | +8.0% | −0.3 | 95% | 81% | 4 of 12 | 33% |
| 2017 | +21.7% | +32.8% | +32.8% | 0.0 | 100% | 100% | 0 of 12 | 0% |
| 2018 | −4.6% | −5.6% | −2.8% | +2.8 | 80% | 68% | 4 of 12 | 32% |
| 2019 | +31.2% | +33.7% | +27.0% | −6.8 | 87% | 60% | 8 of 12 | 66% |
| 2020 | +18.3% | +17.5% | +12.6% | −4.9 | 64% | 46% | 8 of 12 | 68% |
| 2021 | +28.7% | +29.6% | +29.6% | 0.0 | 89% | 89% | 0 of 12 | 0% |
| 2022 | −18.2% | −16.9% | −13.7% | +3.2 | 49% | 31% | 9 of 12 | 76% |
| 2023 | +26.2% | +49.3% | +44.8% | −4.5 | 81% | 75% | 2 of 12 | 16% |
| 2024 | +24.9% | +40.6% | +38.0% | −2.6 | 81% | 72% | 3 of 12 | 26% |
| 2025 | +17.7% | +20.6% | +8.2% | −12.5 | 78% | 51% | 8 of 12 | 68% |
| 2026 (to 3 Dec) | +9.2% | +12.8% | +9.0% | −3.8 | 59% | 49% | 3 of 12 | 27% |

*Source: as Table 17; `tables/switch_on_f3.md`. Difference = F3 with the switch minus F3, in percentage points, computed before rounding.*

**Table 39. 2000–2009 year by year, and the technology share of the F3 sector budget**

| Year | SPY | F1 | F3 | F3 + switch | Switch − no switch (pp) | Switch on | Average stock exposure, F3 | Technology share of the F3 sector budget | Technology slots (of 15) |
|---|---|---|---|---|---|---|---|---|---|
| 2000 | −9.0% | −25.1% | −21.7% | −11.6% | +10.1 | 9 of 12 | 40% | 76.9% | 11.0 |
| 2001 | −12.0% | −17.8% | −14.3% | −8.1% | +6.2 | 10 of 12 | 38% | 70.1% | 10.1 |
| 2002 | −22.0% | −14.2% | −15.8% | −14.2% | +1.6 | 8 of 12 | 46% | 57.4% | 8.3 |
| 2003 | +28.1% | +28.0% | +27.5% | +27.1% | −0.4 | 1 of 12 | 74% | 52.1% | 7.8 |
| 2004 | +11.0% | −4.9% | −2.5% | −2.5% | 0.0 | 0 of 12 | 95% | 53.9% | 8.0 |
| 2005 | +4.7% | +3.6% | +6.4% | +3.7% | −2.7 | 3 of 12 | 98% | 49.1% | 7.3 |
| 2006 | +15.7% | +14.3% | +14.0% | +14.3% | +0.3 | 2 of 12 | 96% | 46.9% | 6.9 |
| 2007 | +5.4% | +29.6% | +26.8% | +14.2% | −12.6 | 7 of 12 | 86% | 47.3% | 7.1 |
| 2008 | −36.8% | −22.7% | −22.8% | −11.2% | +11.7 | 12 of 12 | 54% | 49.4% | 7.2 |
| 2009 | +26.2% | +34.2% | +30.6% | +25.7% | −4.9 | 5 of 12 | 79% | 43.1% | 6.5 |

*Source: as Table 18; `tables/early_decade.md`. Universe: the 500 most traded stocks of each day. Technology slots are the average over the months of the year.*

**Table 40. 2000–2009: returns compounded over the days with the switch on and with it off**

| Days counted | Trading days | F3 | F3 + switch | SPY |
|---|---|---|---|---|
| 2000–2009, days with the switch on | 1,189 | −27.0% | −12.2% | −46.9% |
| 2000–2009, days with the switch off | 1,326 | +49.0% | +48.6% | +70.0% |

*Source: daily returns of the backtests of Table 18; `tables/early_decade.md`. A day counts as on when the switch was on at the previous close. The days of a group are not consecutive; these figures are computed from the daily returns and are not separate backtests.*

### C.9 Neighbouring values on the F1 structure (Section 8.2)

Table 41 moves one setting at a time.

**Table 41. One setting moved at a time on the F1 structure, 2010–2019**

| Parameter | Setting | Annualised return | Sharpe | Max drawdown | Sharpe minus the setting used [95% interval] |
|---|---|---|---|---|---|
| Score weights (dollar volume / gross profitability / low accruals) | 0.50 / 0.25 / 0.25 (used) | 14.1% | 0.96 | 18.9% | — |
| Score weights (dollar volume / gross profitability / low accruals) | 0.35 / 0.35 / 0.30 | 14.4% | 0.98 | 18.9% | +0.02 [−0.06, +0.11] |
| Score weights (dollar volume / gross profitability / low accruals) | Equal thirds | 14.4% | 0.98 | 19.5% | +0.02 [−0.06, +0.11] |
| Score weights (dollar volume / gross profitability / low accruals) | 0.072 / 0.385 / 0.543 (implied by 2010–2019 information coefficients) | 15.7% | 1.07 | 17.5% | +0.12 [−0.07, +0.29] |
| Score weights (dollar volume / gross profitability / low accruals) | Dollar volume only | 14.0% | 0.97 | 19.0% | +0.01 [−0.09, +0.11] |
| Score weights (dollar volume / gross profitability / low accruals) | Quality only (0 / 0.5 / 0.5) | 15.5% | 1.06 | 18.6% | +0.11 [−0.10, +0.30] |
| Volatility cap | 10% | 10.0% | 0.88 | 13.8% | −0.08 [−0.19, +0.03] |
| Volatility cap | 12.5% | 12.3% | 0.93 | 16.7% | −0.03 [−0.10, +0.03] |
| Volatility cap | 15% (used) | 14.1% | 0.96 | 18.9% | — |
| Volatility cap | 17.5% | 15.4% | 0.98 | 20.1% | +0.02 [−0.02, +0.07] |
| Volatility cap | 20% | 16.0% | 0.97 | 21.9% | +0.01 [−0.06, +0.09] |
| Volatility cap | No cap | 17.4% | 0.92 | 29.6% | −0.04 [−0.20, +0.12] |
| Number of names (pool 50) | 10 | 16.2% | 1.07 | 18.8% | +0.11 [−0.02, +0.24] |
| Number of names (pool 50) | 15 (used) | 14.1% | 0.96 | 18.9% | — |
| Number of names (pool 50) | 20 | 13.9% | 0.97 | 18.6% | +0.01 [−0.09, +0.11] |
| Candidate pool (15 names) | 30 | 14.4% | 0.98 | 19.0% | +0.02 [−0.05, +0.09] |
| Candidate pool (15 names) | 50 (used) | 14.1% | 0.96 | 18.9% | — |
| Candidate pool (15 names) | 75 | 13.6% | 0.94 | 19.5% | −0.02 [−0.10, +0.07] |
| Candidate pool (15 names) | 100 | 14.3% | 0.97 | 19.4% | +0.01 [−0.08, +0.10] |

*Source: QuantConnect native backtests, Round 9 part A (project 40431304, 3 December 2026); `tables/f1_structure_neighbours.md`. Sharpe differences against the setting in use, with 95% intervals from the paired block bootstrap.*

### C.10 Rules and versions tried and not adopted (Section 9)

Table 42 lists every family of rules we tested and left out, with its result and the reason.

**Table 42. Rules and versions tried and not adopted** (annualised return / Sharpe ratio / maximum drawdown)

| What was tried | Rule | Tested on | Return / Sharpe / max drawdown | Reference on the same period | Why it was not adopted |
|---|---|---|---|---|---|
| Long-short trend lines on individual stocks | Each candidate is bought and sold on its own trend line | 2000–Oct 2026, on F1 | 3.5% / 0.30 / 38.0% | F1: 9.8% / 0.62 / 51.3% | Lowest return and Sharpe of the versions tested; no sign in this pool that the lines predict the next month |
| Trend-line protection on F1 | Exposure capped at 50% when SPY is in a confirmed downtrend; holdings in a downtrend are sold | 2000–Oct 2026, on F1 | 6.4% / 0.55 / 23.9% | F1: 9.8% / 0.62 / 51.3% | Smaller drawdown, which came from holding less; return and Sharpe below F1 |
| Unemployment switch | Reduce when the unemployment rate is above its 12-month average | 2000–Oct 2026, on F1 | 9.6% / 0.66 / 40.1% | F1: 9.8% / 0.62 / 51.3% | Higher Sharpe than F1 over the full period, lower after 2015 |
| Sahm-rule switch | Reduce when the real-time Sahm indicator is at or above 0.50 | 2000–Oct 2026, on F1 | 9.7% / 0.64 / 44.4% | F1: 9.8% / 0.62 / 51.3% | Same pattern: close to F1 over the full period, lower Sharpe after 2015 |
| Dynamic-exposure rules (38) | Market-level rules that vary exposure with the credit spread, the SPY trend line or other market signals; simulated locally, not backtests | 2000–Oct 2026, on F1 | 5.8% to 10.2% / 0.50 to 0.68 / 24.9% to 45.6% | F2: 8.7% / 0.64 / 36.9% | None distinguishably higher than F2 in either period |
| Eleven sectors, 15 names | All eleven sectors instead of five | 2010–2019 | 13.6% / 0.98 / 16.6% | F3: 14.4% / 1.07 / 17.1% | Most sectors get a single stock; return and Sharpe below F3 in both periods |
| Eleven sectors, 20 names | All eleven sectors, 20 names | 2010–2019 | 12.2% / 0.90 / 16.6% | F3: 14.4% / 1.07 / 17.1% | Sector weights close to the index; return below SPY in both periods |
| Sector weights from the index | Eleven sectors, 20 names; sector money = SPY sector weights | 2010–2019 | 12.5% / 0.94 / 15.0% | F3: 14.4% / 1.07 / 17.1% | Rejected by the team: too close to holding the index |
| Five sectors, 20 names | 20 names instead of 15 | 2010–2019 | 14.1% / 1.06 / 16.2% | F3: 14.4% / 1.07 / 17.1% | Similar on 2010–2019, lower afterwards; 15 names keeps the book of the original design |
| Three-indicator sizing | Money within a sector split by all three indicators, same stocks | 2010–2019 | 13.5% / 1.02 / 16.7% | F3: 14.4% / 1.07 / 17.1% | Lower concentration and lower return; the team keeps dollar-volume sizing, the original idea of the strategy (Section 8.4) |
| Other sizing rules within the sector (3) | Eleven sectors, 20 names; by composite score, equal weights, or quality ranks only | 2010–2019 | 11.5% to 11.7% / 0.85 to 0.87 / 16.0% to 16.5% | F3: 14.4% / 1.07 / 17.1% | Return below SPY in both periods |
| Score weights re-estimated on 2010–2019 | F1 structure; weights 0.072 / 0.385 / 0.543 implied by ten-year information coefficients | 2010–2019 | 15.7% / 1.07 / 17.5% | F1: 14.1% / 0.96 / 18.9% | Not distinguishable from the weights in use, and fitted on the same ten years it is tested on |

*Source: Rounds 7 and 8: QuantConnect native backtests of November 2026 on the F1 structure, four periods joined end to end, carried unchanged from our Round 8 report (`tables/tried_earlier_rounds.md`); the dynamic-exposure rules were simulated locally from the F1 daily returns and are not backtests. Round 9: QuantConnect native backtests of 3 and 5 December 2026 (`tables/tried_not_adopted.md`). Each row should be compared with its own reference only.*

## Appendix D. Backtests behind the tables

Every result in this report comes from a QuantConnect backtest that can be opened by its identifier. Table 43 lists the continuous backtests of the two long periods, Table 44 the course-window runs, Table 45 the runs with the credit-spread switch, Table 46 the cost runs, the neighbouring values, the information-coefficient job and the reference decade 2000–2009, and Table 47 the runs of the delivered code (Section 7.4). The log of all Round 9 runs, including failed and cancelled ones, is kept in the project files `round9/attempts_C.csv` and `round9/attempts.csv`. The other Round 9 runs behind Table 42 are in the same log. The rows of that table that come from Rounds 7 and 8 are documented in Appendix D of our Round 8 report.

**Table 43. Continuous backtests, 2010–2019 and 2020–2026** (project `R9 Sector`, 40439778)

| Version | Backtest label | Period | Backtest id (first 8 characters) | Run (US Eastern) | LEAN version |
|---|---|---|---|---|---|
| F3 | `S3n15g` | 2010-01-04 to 2019-12-31 | `4065d25a` | 2026-12-05 12:15 | 2.5.0.0.18312 |
| F1 | `F1c4` | 2010-01-04 to 2019-12-31 | `c58dc6bc` | 2026-12-05 11:25 | 2.5.0.0.18312 |
| Five sectors, 15 names, three-indicator sizing | `S3n15h` | 2010-01-04 to 2019-12-31 | `8978d84d` | 2026-12-05 11:44 | 2.5.0.0.18312 |
| Five sectors, 20 names | `S3g` | 2010-01-04 to 2019-12-31 | `3c97c599` | 2026-12-05 12:30 | 2.5.0.0.18312 |
| Five sectors, 20 names, three-indicator sizing | `S3h` | 2010-01-04 to 2019-12-31 | `694250ed` | 2026-12-05 11:41 | 2.5.0.0.18312 |
| Eleven sectors, 15 names | `S2n15g` | 2010-01-04 to 2019-12-31 | `882474b7` | 2026-12-05 12:20 | 2.5.0.0.18312 |
| Eleven sectors, 15 names, three-indicator sizing | `S2n15h` | 2010-01-04 to 2019-12-31 | `d3fd0875` | 2026-12-05 11:25 | 2.5.0.0.18312 |
| Eleven sectors, 20 names | `S2g` | 2010-01-04 to 2019-12-31 | `61171d77` | 2026-12-05 12:00 | 2.5.0.0.18312 |
| Eleven sectors, 20 names, three-indicator sizing | `S2hr` | 2010-01-04 to 2019-12-31 | `3d4b278d` | 2026-12-05 11:58 | 2.5.0.0.18312 |
| F3 | `S3n15` | 2020-01-02 to 2026-12-03 | `60f33040` | 2026-12-05 13:02 | 2.5.0.0.18312 |
| F1 | `F1` | 2020-01-02 to 2026-12-03 | `5366f93c` | 2026-12-05 12:37 | 2.5.0.0.18312 |
| Five sectors, 15 names, three-indicator sizing | `S3n15h` | 2020-01-02 to 2026-12-03 | `878a1803` | 2026-12-05 13:26 | 2.5.0.0.18312 |
| Five sectors, 20 names | `S3` | 2020-01-02 to 2026-12-03 | `cae7b282` | 2026-12-05 12:52 | 2.5.0.0.18312 |
| Five sectors, 20 names, three-indicator sizing | `S3h` | 2020-01-02 to 2026-12-03 | `9a40c906` | 2026-12-05 13:15 | 2.5.0.0.18312 |
| Eleven sectors, 15 names | `S2n15` | 2020-01-02 to 2026-12-03 | `823c0977` | 2026-12-05 12:50 | 2.5.0.0.18312 |
| Eleven sectors, 15 names, three-indicator sizing | `S2n15h` | 2020-01-02 to 2026-12-03 | `804fdf52` | 2026-12-05 13:10 | 2.5.0.0.18312 |
| Eleven sectors, 20 names | `S2` | 2020-01-02 to 2026-12-03 | `34716fb7` | 2026-12-05 12:38 | 2.5.0.0.18312 |
| Eleven sectors, 20 names, three-indicator sizing | `S2h` | 2020-01-02 to 2026-12-03 | `2370c9ec` | 2026-12-05 13:06 | 2.5.0.0.18312 |
| Eleven sectors, 20 names, composite-score sizing | `S2w` | 2020-01-02 to 2026-12-03 | `10c60044` | 2026-12-05 13:28 | 2.5.0.0.18312 |
| Eleven sectors, 20 names, equal weights within the sector | `S2e` | 2020-01-02 to 2026-12-03 | `06bcac36` | 2026-12-05 13:31 | 2.5.0.0.18312 |
| Eleven sectors, 20 names, quality-rank sizing | `S2q` | 2020-01-02 to 2026-12-03 | `753ad3ac` | 2026-12-05 13:40 | 2.5.0.0.18312 |

*Source: `tables/backtests_used.md`. `S3n15g` and `S3n15` are F3; `F1c4` and `F1` are F1. The 2010–2019 run of F3 is also the 10-basis-point row of Table 19.*

**Table 44. Course-window backtests, each window started on its own** (project `R9 Sector`, 40439778)

| Window | Course dates | Version | Backtest label | Backtest id (first 8 characters) | Run (US Eastern) | LEAN version |
|---|---|---|---|---|---|---|
| In-sample | 2015-01-01 to 2020-01-01 | F3 | `F3w` | `ea2998f4` | 2026-12-05 15:49 | 2.5.0.0.18312 |
| In-sample | 2015-01-01 to 2020-01-01 | F1 | `F1w` | `63b6860d` | 2026-12-05 15:58 | 2.5.0.0.18312 |
| OOS A | 2024-01-01 to 2024-07-01 | F3 | `F3w` | `d32d845e` | 2026-12-05 15:49 | 2.5.0.0.18312 |
| OOS A | 2024-01-01 to 2024-07-01 | F1 | `F1w` | `465473c8` | 2026-12-05 15:51 | 2.5.0.0.18312 |
| OOS B | 2022-04-01 to 2022-10-01 | F3 | `F3w` | `01e9ba0d` | 2026-12-05 15:56 | 2.5.0.0.18312 |
| OOS B | 2022-04-01 to 2022-10-01 | F1 | `F1w` | `3e5b59fa` | 2026-12-05 15:58 | 2.5.0.0.18312 |
| OOS C | 2026-05-01 to 2026-11-01 | F3 | `F3w` | `7e83d906` | 2026-12-05 16:03 | 2.5.0.0.18312 |
| OOS C | 2026-05-01 to 2026-11-01 | F1 | `F1w` | `6ef0838f` | 2026-12-05 16:05 | 2.5.0.0.18312 |
| Covid stress | 2020-02-01 to 2020-08-01 | F3 | `F3w` | `1e4697e9` | 2026-12-05 16:08 | 2.5.0.0.18312 |
| Covid stress | 2020-02-01 to 2020-08-01 | F1 | `F1w` | `cbac1138` | 2026-12-05 16:10 | 2.5.0.0.18312 |
| Liberation Day stress | 2025-01-01 to 2025-07-01 | F3 | `F3w` | `452edbeb` | 2026-12-05 16:11 | 2.5.0.0.18312 |
| Liberation Day stress | 2025-01-01 to 2025-07-01 | F1 | `F1w` | `c947f626` | 2026-12-05 16:14 | 2.5.0.0.18312 |

*Source: `tables/backtests_more.md`.*

**Table 45. Backtests with the credit-spread switch, with the check of every switch decision** (project `R9 Sector`, 40439778, run 5 December 2026)

| Backtest | QuantConnect id | Monthly decisions | Months on | First and last decision in force | Fewest observations in the one-year window | Latest observation: most days before the decision day | Decisions failing a check |
|---|---|---|---|---|---|---|---|
| In-sample | `f11ce8f0` | 60 | 28 | 2015-01-02 to 2019-12-02 | 249 | 4 | 0 |
| OOS A | `b8f95923` | 7 | 0 | 2024-01-02 to 2024-07-01 | 250 | 1 | 0 |
| OOS B | `f7ffe4b3` | 6 | 6 | 2022-04-01 to 2022-09-01 | 249 | 4 | 0 |
| OOS C | `8e614934` | 6 | 0 | 2026-05-01 to 2026-10-01 | 249 | 3 | 0 |
| Covid stress | `3826f472` | 6 | 5 | 2020-02-03 to 2020-07-01 | 250 | 1 | 0 |
| Liberation Day stress | `8771a31a` | 7 | 4 | 2025-01-02 to 2025-07-01 | 249 | 3 | 0 |
| 2010–2019 | `a30b02bc` | 120 | 48 | 2010-01-04 to 2019-12-02 | 249 | 4 | 0 |
| 2020–2026 | `21368f5f` | 84 | 33 | 2020-01-02 to 2026-12-01 | 249 | 4 | 0 |
| 2020–2026 (F1 + switch) | `d799e3fa` | 84 | 33 | 2020-01-02 to 2026-12-01 | 249 | 4 | 0 |

*Source: `tables/switch_on_f3.md`. A decision fails the check when the one-year window holds fewer than 200 observations, when the latest observation is not 1 to 10 days before the decision day, or when no average could be computed.*

**Table 46. Cost runs, neighbouring values on the F1 structure, the information-coefficient job and the reference decade**

| Used for | Version or setting | Backtest label | QuantConnect project | Backtest id (first 8 characters) | Run (US Eastern) | LEAN version |
|---|---|---|---|---|---|---|
| Trading costs (Section 7.1) | F3 at 20 basis points per side | `F3c20` | `R9 Sector` (40439778) | `d92c53d3` | 2026-12-05 16:31 | 2.5.0.0.18312 |
| Trading costs (Section 7.1) | F3 at 30 basis points per side | `F3c30` | `R9 Sector` (40439778) | `e2a79578` | 2026-12-05 16:38 | 2.5.0.0.18312 |
| Neighbouring values (Section 8.2) | F1, the settings in use | `F1` | `R9 Ten Year` (40431304) | `e473b3e5` | 2026-12-03 17:47 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Score weights: 0.35 / 0.35 / 0.30 | `W35` | `R9 Ten Year` (40431304) | `00c6abe5` | 2026-12-03 20:13 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Score weights: Equal thirds | `WEQ` | `R9 Ten Year` (40431304) | `8c350924` | 2026-12-03 20:28 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Score weights: 0.072 / 0.385 / 0.543 | `W10Y` | `R9 Ten Year` (40431304) | `08f31312` | 2026-12-03 20:32 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Score weights: Dollar volume only | `WDV` | `R9 Ten Year` (40431304) | `60035dda` | 2026-12-03 20:43 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Score weights: Quality only (0 / 0.5 / 0.5) | `WQ` | `R9 Ten Year` (40431304) | `0de3f750` | 2026-12-03 20:48 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Volatility cap: 10% | `VC10` | `R9 Ten Year` (40431304) | `058c7165` | 2026-12-03 21:05 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Volatility cap: 12.5% | `VC125` | `R9 Ten Year` (40431304) | `8cbf3863` | 2026-12-03 21:10 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Volatility cap: 17.5% | `VC175` | `R9 Ten Year` (40431304) | `9be90bdc` | 2026-12-03 21:22 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Volatility cap: 20% | `VC20` | `R9 Ten Year` (40431304) | `98233449` | 2026-12-03 21:26 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Volatility cap: No cap | `VCN` | `R9 Ten Year` (40431304) | `000bace6` | 2026-12-03 21:02 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Number of names: 10 | `K10` | `R9 Ten Year` (40431304) | `cabf25ce` | 2026-12-03 21:32 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Number of names: 20 | `K20` | `R9 Ten Year` (40431304) | `bbdc344b` | 2026-12-03 21:39 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Candidate pool: 30 | `P30` | `R9 Ten Year` (40431304) | `8e9253d2` | 2026-12-03 21:50 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Candidate pool: 75 | `P75` | `R9 Ten Year` (40431304) | `cebd2edf` | 2026-12-03 21:59 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Candidate pool: 100 | `P100` | `R9 Ten Year` (40431304) | `75b31d7b` | 2026-12-03 22:07 | 2.5.0.0.18298 |
| Information coefficients (Section 4.2) | Read-only panel of the F1 pool, 120 months; places no orders | `PANEL` | `R9 Panel` (40431537) | `38501a26` | 2026-12-03 20:14 | 2.5.0.0.18307 |
| Reference decade 2000–2009 (Section 6.4) | F3; universe: the 500 most traded stocks of the day | `F3` | `R9 Sector` (40439778) | `d1ba4f09` | 2026-12-05 17:45 | 2.5.0.0.18312 |
| Reference decade 2000–2009 (Section 6.4) | F3 + switch; universe: the 500 most traded stocks of the day | `F3sw` | `R9 Sector` (40439778) | `6acc0a93` | 2026-12-05 18:18 | 2.5.0.0.18312 |
| Reference decade 2000–2009 (Section 6.4) | F1; universe: the 500 most traded stocks of the day | `F1` | `R9 Sector` (40439778) | `b256512d` | 2026-12-05 17:14 | 2.5.0.0.18312 |
| Reference decade 2000–2009 (Section 6.4) | F1 + switch (F2); universe: the 500 most traded stocks of the day | `F1sw` | `R9 Sector` (40439778) | `5ebbc42d` | 2026-12-05 17:48 | 2.5.0.0.18312 |

*Source: `tables/backtests_more.md`. The F1 reference of part A was run again twice on the same evening and was identical day by day; the first run is listed.*

**Table 47. Runs of the delivered code and the engine backtest each was compared with** (project `R9 F3 Final`, 40528275)

| Period or window | Dates | Delivered code, backtest id | Engine, backtest id | Run (US Eastern) | LEAN version |
|---|---|---|---|---|---|
| 2010–2019 | 2010-01-01 to 2019-12-31 | `dfffdd7e` | `4065d25a` | 2026-12-05 16:16 | 2.5.0.0.18312 |
| 2 January 2020 to 3 December 2026 | 2020-01-01 to 2026-12-03 | `c0799854` | `60f33040` | 2026-12-05 16:22 | 2.5.0.0.18312 |
| In-sample | 2015-01-01 to 2019-12-31 | `d06b1144` | `ea2998f4` | 2026-12-05 16:31 | 2.5.0.0.18312 |
| OOS A | 2024-01-01 to 2024-07-01 | `7bea66c9` | `d32d845e` | 2026-12-05 16:17 | 2.5.0.0.18312 |
| OOS B | 2022-04-01 to 2022-10-01 | `4f42407d` | `01e9ba0d` | 2026-12-05 16:20 | 2.5.0.0.18312 |
| OOS C | 2026-05-01 to 2026-11-01 | `30fd8b64` | `7e83d906` | 2026-12-05 16:28 | 2.5.0.0.18312 |
| Covid stress | 2020-02-01 to 2020-08-01 | `89f97010` | `1e4697e9` | 2026-12-05 16:18 | 2.5.0.0.18312 |
| Liberation Day stress | 2025-01-01 to 2025-07-01 | `14575b33` | `452edbeb` | 2026-12-05 16:29 | 2.5.0.0.18312 |

*Source: `tables/backtests_more.md`. In each pair the orders, the account value at every sampled time and the daily statistics are the same (Section 7.4).*

## Appendix E. Definitions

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
- **Design period, reference period, reference decade**: 2010–2019, on which the sector step was designed; 2 January 2020 to 3 December 2026, run afterwards with nothing changed; and 2000–2009, run as a reference on a different universe (Section 6.4).
- **Precision**: every F3 figure is computed from the daily account values of the backtests; F1 and SPY are computed from daily returns stored to five decimals. F3's maximum drawdown in 2010–2019 is 17.051% and prints as 17.1%, the figure the platform itself shows.
