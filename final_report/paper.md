# Dollar Volume, Quality and Two Layers of Exposure Control

## A long-only U.S. large-cap strategy (F2)

**Math 585 Final Project Research Report**

Team 5: Advait Bhaskar Pandit, Ethan Cheng, Haici Song, Zhengyue Guo

Duke University

December 7, 2026

---

## Executive summary

> **Key takeaways**
>
> - **What F2 is.** A long-only strategy in the most heavily traded S&P 500 stocks. Each month it holds 15 names picked by a composite of dollar volume, gross profitability and low accruals. A 15% volatility cap decides how much to hold, and a credit-spread switch halves the exposure while the Baa credit spread is above its own one-year average.
> - **Scorecard.** On the course's six assessment windows F2 returns more than SPY in four: the in-sample period and the three windows the course labels out-of-sample. In the two stress windows its return is lower than SPY's and its drawdown is much smaller. It passes 10 of the 16 guideline items (F1 passes 9, SPY 10) and both stress tests.
> - **Where the evidence is strongest.** The volatility cap. Without it the stock basket lost 86.1% peak to trough between 2000 and 2026; with it the loss was 51.3%, and over the full period the difference in Sharpe ratio is statistically distinguishable.
> - **What F2 adds to F1.** An insurance layer that holds half as much while credit spreads are elevated. Over 2000–2026 the maximum drawdown is 36.9% against 51.3%, and all of that gap comes from one episode, 2000–2002; the cost is about 1.1 percentage points of annual return. Since 2015 the drawdown is 4.0 points smaller (18.8% against 22.8%) at a cost of 2.5 points a year. In the 2022 window (OOS B) the loss is 5.9% against 12.1%.
> - **What we do not claim.** The Sharpe advantage over SPY is not statistically distinguishable, the excess return comes from a small number of mega-cap stocks, and the insurance layer buys smaller drawdowns, not higher risk-adjusted return. We chose the credit-spread switch after seeing results for 2015 onward, so no window in this report is an out-of-sample test of it.

Table 1 summarises the rules and Table 2 gives the scorecard.

**Table 1. Strategy at a glance**

| Item | F2 |
|---|---|
| Universe | S&P 500 constituents, point in time; one share class per issuer |
| Candidate pool | 50 stocks with the highest 63-day average dollar volume |
| Selection signal | Composite score = 0.50 × dollar volume + 0.25 × gross profitability + 0.25 × low accruals (percentile ranks within the pool) |
| Holdings | 15 stocks; a holding is kept while it ranks in the top 30 |
| Weights | Proportional to dollar volume, 20% cap per stock |
| Rebalancing | Monthly: signal at month-end, trade at the next day's close |
| Risk layer 1 | Volatility cap: exposure = min(1, 15% ÷ 21-day realised volatility of the basket); the rest is held in BIL |
| Risk layer 2 | Credit-spread switch: when the Baa minus 10-year Treasury spread is above its own one-year average, every weight is multiplied by 0.5 |
| Leverage, shorting | None |
| Costs in backtests | 10 basis points per side on every trade, including BIL |
| Versions | F1 = selection + volatility cap. F2 = F1 + credit-spread switch |

*Source: the strategy rules as implemented in the delivered code (Appendix A; QuantConnect project `R8 F2 Final`).*

**Table 2. Scorecard on the six course windows** (period return / Sharpe ratio / maximum drawdown; each window is a separate backtest starting with $10 million; same parameters in every window)

| Strategy | In-sample 2015–2019 | OOS A, first half 2024 | OOS B, Apr–Sep 2022 | OOS C, May–Oct 2026 | Covid stress, Feb–Jul 2020 | Liberation Day stress, first half 2025 | Guidelines met (of 16) | Stress tests passed |
|---|---|---|---|---|---|---|---|---|
| SPY | +72.9% / 0.83 / 19.3% | +15.5% / 2.29 / 5.4% | −20.2% / −1.72 / 21.1% | +5.7% / 0.66 / 4.5% | +2.5% / 0.32 / 33.7% | +6.0% / 0.43 / 18.8% | 10 | 2 of 2 |
| F1 | +118.0% / 1.09 / 19.0% | +23.8% / 2.37 / 9.3% | −12.1% / −1.72 / 13.0% | +10.6% / 1.05 / 7.9% | +6.5% / 0.71 / 15.6% | +3.8% / 0.28 / 13.2% | 9 | 2 of 2 |
| **F2** | **+104.3% / 1.23 / 14.1%** | **+23.8% / 2.37 / 9.3%** | **−5.9% / −1.73 / 6.3%** | **+10.6% / 1.05 / 7.9%** | **+1.5% / 0.24 / 12.2%** | **−0.2% / −0.26 / 11.0%** | **10** | **2 of 2** |

*Source: QuantConnect backtests, authors' calculations (`tables/T1_scorecard_course_windows.md`). Sharpe ratios are computed on daily returns in excess of BIL. Guideline items: maximum drawdown below 10%, drawdown duration below four months, Sharpe ratio at least 0.6 and daily P&L volatility below 1%, in each of the four non-stress windows.*

Three things stand out in the scorecard.

- **F2 and F1 differ only when the switch is on.** The switch was off throughout OOS A and OOS C, so the two versions are identical there. It was on for all of OOS B, where F2 lost 5.9% against 12.1% for F1 and 20.2% for SPY.
- **The protection has a price.** In the in-sample period F2 earned 15.4% a year against 16.9% for F1, with a maximum drawdown of 14.1% against 19.0%. In the Liberation Day window F2 ended slightly negative (−0.2%) while F1 gained 3.8%: the switch turned on at the start of April 2025 and stocks rose over the following months. The Covid window shows the same pattern: F2 gained 1.5% against 2.5% for SPY, with a maximum drawdown of 12.2% against 33.7%. We regard this as the normal cost of holding insurance and did not change any rule because of it.
- **No version meets every guideline, and neither does SPY.** F2 misses six of the 16 items: maximum drawdown and drawdown duration in the in-sample period, daily volatility in OOS A and OOS C (1.04% and 1.07% against a limit of 1%), and drawdown duration and Sharpe ratio in OOS B, a window in which the market fell throughout.

Figure 1 puts the six windows in a longer context. It plots F2, F1 and SPY from 2000 to October 2026, with the periods when the credit-spread switch was on shaded.

![Figure 1. Equity and drawdown of F2, F1 and SPY, 2000–2026](figures/F1_equity_drawdown.png)

**Figure 1. Equity and drawdown of F2, F1 and SPY, 2000–2026.** (a) Equity on a log scale, start of 2000 = 1. (b) Drawdown from the running peak. Shaded bands mark the days on which the credit-spread switch was on (43% of trading days). Four backtests, each started with $10 million, are joined end to end.

*Source: QuantConnect backtests, authors' calculations (`figures/F1_equity_drawdown.png`).*

The rest of the report explains how we arrived at these rules (Section 1), states them exactly (Section 2), reports the results in full (Section 3), gives the economic reasoning for the stock selection (Section 4) and for the risk management (Section 5), and then covers implementation, parameter choices, what we tried and dropped, and the limits of our evidence (Sections 6 to 9).

---

## 1. The idea and how the research unfolded

*The strategy grew in three steps: follow the dollar volume, screen for quality, and control the exposure. This section tells that story in order, because each step answers a weakness we found in the previous one.*

### 1.1 The starting point: follow the dollar volume

Our first observation was simple. In the U.S. large-cap market, a small group of very heavily traded companies accounts for a large share of both index performance and investor attention. Bessembinder (2018) documents the long-run version of this fact: most of the net wealth created by U.S. stocks since 1926 comes from a small fraction of listed companies. If leadership is this concentrated, a portfolio that always holds the current leaders should participate in most of the market's gains.

Dollar volume, the 63-day average of price times shares traded, is a direct way to find those leaders. It combines size, turnover and attention in one number, it is available every day without revision, and the stocks it selects are the cheapest in the market to trade. Our first version therefore held the 15 S&P 500 stocks with the highest dollar volume, weighted by dollar volume. We call it V4.1.

V4.1 earned high returns after 2015 and we were able to explain why. It also had two weaknesses, and the rest of the project is our answer to them.

### 1.2 First finding: dollar volume needs a quality screen

Dollar volume tells us that a stock is in play. It does not tell us why. A stock can be heavily traded because the business is strong, or because it is the subject of a story that later fades. Within the 50 most traded stocks, the relation between dollar volume rank and next-month returns was positive after 2015 and negative before (Section 4.4). On its own it is an exposure to "leaders keep leading", not a source of return in every regime.

We therefore looked for signals that describe the business itself. We screened 18 factors from the literature inside the top-50 pool with rules written before the test. Two passed: gross profitability (gross profit over total assets; Novy-Marx, 2013) and low accruals (the share of earnings backed by cash; Sloan, 1996). Combining them with dollar volume in one composite score gave version **F1**. The screen removes heavily traded stocks with thin margins or cash-poor earnings and replaces them with heavily traded stocks whose businesses look sounder.

### 1.3 Second finding: the exposure has to be controlled

The second weakness is risk. A basket of 15 market leaders is far more volatile than the index, and when leadership reverses it falls much harder. Held at full weight, the F1 basket lost 86.1% from 2000 to 2002. No selection rule we tested removes that risk, because it comes from holding leaders in the first place.

We address it in two layers, both of which act only on *how much* is held and never on *which* stocks.

- **A volatility cap.** When the basket's recent volatility is above 15% a year, the position is scaled down in proportion and the remainder is parked in short-term Treasury bills (BIL). This layer is part of F1.
- **A credit-spread switch.** The volatility cap reacts to turbulence that has already started. In a long bear market such as 2000–2002 it still left F1 with a drawdown of about one half. We therefore added a slow macro signal on top: when the Baa corporate bond spread over Treasuries is above its own one-year average, all weights are halved. F1 with this switch is version **F2**, the subject of this report.

In calendar order the volatility cap came before the quality screen and the credit-spread switch came last. We present selection first and risk control second because that is the order in which the strategy is easiest to understand.

### 1.4 How we think about F2: a leader portfolio with insurance

We do not present the credit-spread switch as a forecast of market declines. We present it as insurance. It has a premium, the return given up in the many months when credit spreads are elevated and stocks rise anyway, and it has a payout, the losses avoided in the few episodes when elevated spreads coincide with a long decline. Section 5.2 works out both from the backtests. Our reason for buying it is the one that motivates most insurance: the next ten years may look like 2015–2026, but they may also look like 2000–2009, and a strategy built on market leaders should be able to survive the second case.

Table 3 summarises the four stages of the work.

**Table 3. The research path**

| Stage | Question | What we did | What we kept |
|---|---|---|---|
| 1 | Where are the returns? | Held the most heavily traded large caps (V4.1) | Dollar volume as the main line |
| 2 | How do we survive volatility? | Tested volatility caps, stop-losses, drawdown rules, trend filters | 15% volatility cap |
| 3 | Which leaders are the sound ones? | Screened 18 literature factors; compared five ways of combining them | Gross profitability and low accruals in one composite score (F1) |
| 4 | What about a long bear market? | Tested individual-stock trend lines, market trend filters, three macro switches | Credit-spread switch with half exposure (F2) |

*Source: authors' project records.*

A large part of the work in Stages 2 and 4 produced rules that we tested and did not adopt. Section 8 lists them. We report them because they explain why F2 is as simple as it is.

---

## 2. Strategy rules

*Every decision in F2 is taken by a fixed rule on a fixed day. This section states the rules exactly, layer by layer, with the entry, exit and re-entry conditions and one real example for each.*

### 2.1 Data and timing conventions

- **Platform and data.** All backtests are run on QuantConnect with its U.S. equity prices, point-in-time S&P 500 constituents and Morningstar fundamentals. The credit spread is the FRED series BAA10Y, taken from QuantConnect's FRED data set.
- **Universe.** S&P 500 constituents on each date. When a company has two share classes in the index, only the more heavily traded one is kept. QuantConnect's constituent history starts in August 2009; for 2000 to July 2009 we use a proxy universe, the 500 U.S. stocks with the highest dollar volume that have fundamental data and a price above $5.
- **Signal day and trade day.** Signals use data up to the close of the last trading day of the month. Orders are submitted at 10:00 a.m. on the first trading day of the next month and filled at that day's close.
- **Fundamentals.** Accounting items come from the most recent annual report and are used only after its filing date.
- **Cash and costs.** Starting capital is $10 million. Uninvested money is held in BIL, with 1% kept as cash. Every trade, including trades in BIL, is charged 10 basis points of traded value. No leverage and no short positions.

### 2.2 Layer 1: monthly stock selection

Each month the engine performs five steps.

1. **Candidate pool.** Rank the universe by 63-day average dollar volume and keep the top 50.
2. **Scores.** Inside the pool, convert three variables to percentile ranks between 0 and 1: dollar volume; gross profitability (gross profit ÷ total assets); and low accruals, where accruals = (net income − operating cash flow) ÷ average total assets and a lower value ranks higher. A missing value is given 0.5.
3. **Composite score.** Score = 0.50 × dollar volume + 0.25 × gross profitability + 0.25 × low accruals.
4. **Holdings.** Keep every current holding whose composite rank is 30 or better. Fill the empty slots, up to 15 names, with the highest-ranked stocks not yet held.
5. **Weights.** Weight the 15 names in proportion to dollar volume. No stock may exceed 20%; any excess is redistributed pro rata to the others.

Table 4 states when a stock enters, leaves and returns, with one real example.

**Table 4. Selection layer: entry, exit and re-entry**

| Action | Condition | Decided | Traded | Example |
|---|---|---|---|---|
| Entry | A slot is free and the stock is the highest-ranked name not yet held | First trading day of the month, on prior month-end data | Same day's close | AMD bought on 2017-06-01 (composite rank 6, weight 3.8%) |
| Exit | Composite rank falls below 30, or the stock leaves the top-50 pool or the index | Same | Same | AMD sold on 2018-02-01 (rank 34) |
| Re-entry | Same as entry. No waiting period and no extra condition | Same | Same | AMD bought again on 2018-11-01 (rank 8, weight 8.2%) |
| Reweighting | Weights recomputed from current dollar volume, 20% cap | Same | Same | Every month, even when the names do not change |

*Source: monthly holdings rebuilt on QuantConnect from the F1 rules (measurement job, project 40066411, 27 November 2026).*

The list of names changes slowly. From 2015 to 2019 there were 17 entries and 17 exits in five years; from 2020 to October 2026 there were 28 of each. Thirteen of the 45 entries were stocks returning after an earlier exit. Of the 45 exits, 32 were stocks whose rank fell below 30 and 13 were stocks that left the pool. Most of the turnover comes from the monthly reweighting and from the volatility cap, not from changes in the list.

There is no stop-loss on individual stocks. Section 5.6 explains why; the 20% cap is what limits single-name risk.

### 2.3 Layer 2: the volatility cap

The cap looks at the basket, the 15 stocks at their target weights, and asks how volatile it has been over the last 21 trading days.

> Target exposure = min(1, 15% ÷ annualised 21-day volatility of the basket)

A basket running at 15% volatility or less is held in full. At 30% volatility half is held; at 60%, a quarter. The same formula scales the position back up as volatility falls. Table 5 gives the conditions, with the 2020 episode as the example.

**Table 5. Volatility cap: when exposure is reduced and restored**

| Action | Condition | Decided | Traded | Example (2020; stock exposure at the close, before → after the action) |
|---|---|---|---|---|
| Reduce | Target exposure is more than 0.10 below the exposure last set | Every trading day at 10:00, on data to the prior close | Same day's close; all holdings scaled by the same factor, proceeds to BIL | Jan 29: 102.4% → 87.5%. Feb 24 and 25: 86.3% → 56.0% in two steps. Mar 5: 47.1% → 34.8%. Mar 13: 30.8% → 25.5% |
| Restore | Target exposure is more than 0.10 above the exposure last set | Same | Same | Apr 17: 17.4% → 26.1%. May 11 and 22: 34.3% → 56.6% in two steps |
| Monthly reset | First trading day of the month: exposure is set to the current target whatever the gap | First trading day, 10:00 | Same day's close, in the same batch as the monthly rebalance | Mar 2: 55.1% → 46.9%. Apr 1: 25.3% → 15.0%, the low of the episode. Jun 1: 56.6% → 64.9% |

*Source: daily closing stock exposure recorded by the F1 backtest on QuantConnect (project 39995030, backtest `85cf4675`, run 27 November 2026); `tables/T16_volcap_2020_episode.md`.*

In 2020 it took about two months to go from full exposure to the low and about two months to return to above 80%. The lowest exposure was on April 1, after the market bottom of March 23. The cap is a slow instrument by design, and Section 5.1 shows what that costs and what it saves.

### 2.4 Layer 3: the credit-spread switch

Once a month the switch compares the latest Baa credit spread with its own average over the past year. If the spread is above that average, every stock weight is halved for the following month. Table 6 gives the conditions, with 2022 as the example.

**Table 6. Credit-spread switch: on, off and on again**

| Action | Condition | Decided | Effective | Example (2022, equity exposure at the close: F1 / F2) |
|---|---|---|---|---|
| Switch on (halve) | Latest BAA10Y value is above its average over the previous 365 days | Last trading day of the month, using only observations dated before that day | First trading day of the next month, in the same batch as the monthly rebalance | Feb 28, off: 34.1% / 34.1%. Mar 1, on: 30.3% / 15.1% |
| While on | Re-checked at every month-end; nothing happens within the month | Same | — | Nov 30: 36.1% / 18.2% |
| Switch off (restore) | Latest value is at or below the one-year average | Same | First trading day of the next month, restored in one step | Dec 1: 29.7% / 29.7% |
| On again | Same as switch on. No waiting period | Same | Same | — |

*Source: daily exposure records of the F1 and F2 backtests on QuantConnect (project 39995030, run 27 November 2026).*

Over 2000–2026 the switch turned on 22 times and was on for 43% of all trading days.

### 2.5 How the three layers combine

The target weight of a stock is the product of three numbers.

> Target weight = monthly weight × volatility scale × switch factor

The monthly weight comes from Layer 1 and sums to 100% across the 15 names. The volatility scale is between 0 and 1. The switch factor is 0.5 when the switch is on and 1 otherwise.

The two risk layers do not interfere with each other. The volatility cap measures the volatility of the basket of stocks at target weights, not the volatility of the account, so halving the position does not make the cap "see" a calmer portfolio and add the position back. In the backtests, on days when the switch was on, F2's equity exposure was 0.501 times F1's on average (5th to 95th percentile: 0.490 to 0.511).


---

## 3. Results

*F2 beats SPY on return in most course windows and on drawdown in most periods of a 27-year history. Its Sharpe ratio is higher than SPY's in every long period after 2015, but the gap is not large enough to be statistically distinguishable.*

### 3.1 The six course windows

Table 7 gives the full scorecard behind Table 2, and Figure 2 shows returns and drawdowns side by side. Each window is a separate backtest that starts on the window's first day with $10 million and the same parameters. The course labels three of the windows out-of-sample. We report all six as reference scores. The parameters were chosen on the in-sample window; none was set on the other five, but those are not clean tests either (Sections 7.1 and 9).

**Table 7. Course windows in detail**

| Window | Strategy | Period return | Excess vs SPY (pp) | Sharpe | Max drawdown | Drawdown duration (months) | Daily volatility | Guidelines met (of 4) |
|---|---|---|---|---|---|---|---|---|
| In-sample 2015–2019 | SPY | +72.9% | — | 0.83 | 19.3% | 8.9 | 0.85% | 2 |
| | F1 | +118.0% | +45.1 | 1.09 | 19.0% | 14.0 | 0.92% | 2 |
| | F2 | +104.3% | +31.5 | 1.23 | 14.1% | 14.5 | 0.73% | 2 |
| OOS A, first half 2024 | SPY | +15.5% | — | 2.29 | 5.4% | 1.5 | 0.67% | 4 |
| | F1 | +23.8% | +8.3 | 2.37 | 9.3% | 2.6 | 1.04% | 3 |
| | F2 | +23.8% | +8.3 | 2.37 | 9.3% | 2.6 | 1.04% | 3 |
| OOS B, Apr–Sep 2022 | SPY | −20.2% | — | −1.72 | 21.1% | 5.9 | 1.58% | 0 |
| | F1 | −12.1% | +8.1 | −1.72 | 13.0% | 5.9 | 0.95% | 1 |
| | F2 | −5.9% | +14.3 | −1.73 | 6.3% | 5.9 | 0.47% | 2 |
| OOS C, May–Oct 2026 | SPY | +5.7% | — | 0.66 | 4.5% | 2.0 | 0.77% | 4 |
| | F1 | +10.6% | +5.0 | 1.05 | 7.9% | 2.4 | 1.07% | 3 |
| | F2 | +10.6% | +5.0 | 1.05 | 7.9% | 2.4 | 1.07% | 3 |
| Covid stress, Feb–Jul 2020 | SPY | +2.5% | — | 0.32 | 33.7% | 5.4 | 2.80% | stress: passed |
| | F1 | +6.5% | +4.0 | 0.71 | 15.6% | 5.4 | 1.24% | stress: passed |
| | F2 | +1.5% | −1.1 | 0.24 | 12.2% | 5.4 | 0.84% | stress: passed |
| Liberation Day stress, first half 2025 | SPY | +6.0% | — | 0.43 | 18.8% | 4.1 | 1.61% | stress: passed |
| | F1 | +3.8% | −2.2 | 0.28 | 13.2% | 4.2 | 1.10% | stress: passed |
| | F2 | −0.2% | −6.2 | −0.26 | 11.0% | 4.4 | 0.87% | stress: passed |

*Source: QuantConnect backtests, authors' calculations (`tables/T1_scorecard_course_windows.md`). The four guidelines apply to the in-sample and the three out-of-sample windows; the stress windows are judged on the period return only (above −15%).*

![Figure 2. SPY, F1 and F2 on the six course windows](figures/F2_course_windows.png)

**Figure 2. SPY, F1 and F2 on the six course windows.** (a) Period return in the in-sample window. (b) Period return in the three out-of-sample and the two stress windows; the dashed line is the stress guideline (return above −15%). (c) Maximum drawdown in all six windows; the dashed line is the 10% guideline, which applies to the in-sample and out-of-sample windows. Open bars SPY, black F1, blue F2.

*Source: QuantConnect backtests, authors' calculations (`figures/F2_course_windows.png`).*

**In-sample, 2015–2019.** F2 returned 104.3% (15.4% a year) against 72.9% for SPY, with a Sharpe ratio of 1.23 against 0.83 and a maximum drawdown of 14.1% against 19.3%. F1 returned more (118.0%) with a deeper drawdown (19.0%). Both versions miss the 10% drawdown guideline and the four-month duration guideline in this window; so does SPY.

**OOS A (first half of 2024) and OOS C (May to October 2026).** The switch was off in both windows, so F2 equals F1. The strategy returned 23.8% and 10.6%, ahead of SPY by 8.3 and 5.0 percentage points. The one guideline it misses in each window is daily volatility, at 1.04% and 1.07% against a limit of 1%.

**OOS B (April to September 2022).** This is the bear-market window. SPY lost 20.2%. F1 lost 12.1% with a maximum drawdown of 13.0%. F2, with the switch on throughout, lost 5.9% with a maximum drawdown of 6.3%. The extra guideline item F2 passes relative to F1 is the 10% drawdown limit in this window. Two things should be kept in mind about this window. The switch was on every day, so F2 here is identical to F1 held at 50% (Section 5.3 makes that comparison over longer periods). And the window is not an out-of-sample test of the switch, which we chose after seeing results for 2015 onward (Section 9).

**Stress tests.** In the Covid window (February to July 2020) F1 gained 6.5% with a maximum drawdown of 15.6%, and F2 gained 1.5% with a maximum drawdown of 12.2%. SPY gained 2.5% and its drawdown was 33.7%. In the Liberation Day window (first half of 2025) F1 gained 3.8% and F2 lost 0.2%; SPY gained 6.0%. All of these are far above the −15% threshold. The two windows show the same pattern. F2's drawdown is much smaller than the index's (12.2% against 33.7%, and 11.0% against 18.8%), and its return over the six months is lower, because in both cases the switch was on and the exposure was still halved while the market rebounded. In 2020 the switch took effect on March 2 and stayed on until November.

### 3.2 The long history, 2000–2026

The course windows cover 2015 onward. To see how the rules behave in a different market regime we also ran them from 2000. Table 8 reports four consecutive periods and their combinations.

**Table 8. Long-history results** (annualised return / Sharpe ratio / maximum drawdown)

| Period | SPY | F1 | F2 |
|---|---|---|---|
| 2000–2009 | −1.0% / 0.04 / 55.2% | 0.3% / 0.06 / 51.3% | 2.0% / 0.19 / 36.9% |
| Aug 2009–2014 | 16.9% / 1.06 / 18.7% | 12.6% / 0.89 / 16.4% | 8.7% / 0.72 / 15.1% |
| 2015–2019 | 11.6% / 0.83 / 19.3% | 16.9% / 1.09 / 19.0% | 15.4% / 1.23 / 14.1% |
| 2020–Oct 2026 | 14.9% / 0.66 / 33.7% | 19.0% / 0.97 / 22.8% | 15.8% / 0.92 / 18.8% |
| **2000–2014 combined** | 4.2% / 0.29 / 55.2% | 3.6% / 0.29 / 51.3% | 3.5% / 0.32 / 36.9% |
| **2015–2026 combined** | 13.5% / 0.70 / 33.7% | 18.1% / 1.02 / 22.8% | 15.6% / 1.03 / 18.8% |
| **Full period** | 8.2% / 0.46 / 55.2% | 9.8% / 0.62 / 51.3% | 8.7% / 0.64 / 36.9% |

*Source: QuantConnect backtests, authors' calculations (`tables/T2_long_history.md`). Each of the four periods is a separate backtest; combined rows chain the daily returns. SPY is buy-and-hold without costs.*

Figure 1 in the Executive summary plots the three equity curves and their drawdowns.

Three readings of Table 8.

1. **Two regimes.** From 2000 to 2014 nothing here beats the index on return: SPY 4.2% a year, F1 3.6%, F2 3.5%. The stocks the strategy buys were at the centre of the 2000–2002 collapse, and from August 2009 to 2014 the strategy trailed a strongly rising index (12.6% a year against 16.9%). From 2015 onward the picture reverses: F1 18.1% and F2 15.6% against 13.5% for SPY.
2. **Drawdowns are smaller in every period.** F2's maximum drawdown is below SPY's in all four periods and below F1's in all four. Over the full period it is 36.9%, against 51.3% for F1 and 55.2% for SPY.
3. **The Sharpe ratio is higher than SPY's overall, by a margin we cannot call significant.** Over the full period F1's Sharpe ratio is 0.62 and SPY's is 0.46. The difference is 0.16 with a 95% confidence interval of −0.09 to +0.41. F2's is 0.64; its difference from SPY is +0.19 with an interval of −0.11 to +0.47, and its difference from F1 is +0.03 with an interval of −0.09 to +0.14. Twenty-seven years of daily data are not enough to separate differences of this size from noise, and we say so plainly.

### 3.3 Year by year

F1 beat SPY in 12 of the 27 calendar years and F2 also in 12. The excess return is concentrated: the five best years for F1 relative to SPY (2007, 2023, 2017, 2024 and 2008) add up to more than the total excess over all 27 years. A strategy of this kind earns its keep in a minority of years and roughly matches or trails the index in the others. The monthly figures say the same: F2 has a positive return in 58.1% of months, against 63.4% for SPY, and beats SPY in 46.6% of months (Table 16). Section 5.6 shows that the same concentration holds across stocks.

---

## 4. Why the stock selection should work

*Dollar volume gives the portfolio its exposure to market leaders. The two quality measures decide which leaders to hold. The literature supports each piece, and our own data support them to a measured degree: the quality signals are small and consistent in sign, and dollar volume pays in rising markets and costs in falling ones.*

### 4.1 Dollar volume: where capital and attention go

**The argument.** High dollar volume marks the stocks that institutions can trade in size and that investors are watching. Two strands of research explain why that might matter for returns. First, attention drives demand: individual investors are net buyers of stocks that catch their attention (Barber and Odean, 2008), and stocks with unusually high trading volume tend to rise over the following month, which the authors attribute to increased visibility (Gervais, Kaniel and Mingelgrin, 2001). Second, stock-market wealth creation is concentrated in a small number of very large companies (Bessembinder, 2018), so a portfolio of current leaders owns the names that have driven the index.

**The counter-argument.** These two studies are about abnormal volume and attention events. Our measure is the level of dollar volume, which mostly identifies large and liquid companies. The classical liquidity literature says such stocks should earn less on average: investors demand a premium for holding illiquid stocks (Amihud, 2002), expected returns fall with trading volume (Brennan, Chordia and Subrahmanyam, 1998), and high-volume stocks behave like glamour stocks with lower subsequent returns (Lee and Swaminathan, 2000).

**What we take from this.** Theory does not promise that dollar volume earns a premium on average, and we do not claim one. What it describes is an exposure. A portfolio ranked on dollar volume is long "the current leaders keep leading". It should do best when leadership is persistent and narrow, and worst when leadership reverses. Section 4.4 shows that this is what the data look like.

### 4.2 Quality: which leaders are sound

**Gross profitability.** Novy-Marx (2013) shows that firms with high gross profit relative to assets earn higher subsequent returns, with predictive power comparable to that of book-to-market. Gross profit is used because it sits at the top of the income statement and is the least affected by depreciation, one-off items and other accounting choices. Profitability later became one of the factors in the five-factor model of Fama and French (2015).

**Low accruals.** Sloan (1996) shows that the cash component of earnings is more persistent than the accrual component, and that prices behave as if investors do not fully distinguish the two. Firms whose earnings are mostly accruals subsequently underperform.

**The two together.** One measure asks how much the business earns on its assets; the other asks whether those earnings arrive as cash. A company with high gross profit supported mainly by receivables scores well on the first and badly on the second. Asness, Frazzini and Pedersen (2019) group both under "quality" and report that high-quality stocks earn higher risk-adjusted returns and hold up better in market downturns.

**Two explanations are possible, and we do not need to choose.** The quality premium may be compensation for risk, or it may reflect investors underestimating how persistent profitability is. In both cases the practical use is the same: inside a pool of heavily traded stocks, prefer the ones with real and cash-backed profits.

**How large an effect to expect.** Small. Published anomalies lose more than half of their return after publication (McLean and Pontiff, 2016), and most fail to replicate once the influence of micro-caps is removed (Hou, Xue and Zhang, 2020). We select among the 50 largest and most liquid stocks in the market, where mispricing should be smallest. We therefore treat quality as a screen, not as the main source of return.

### 4.3 Why one composite score

There are two ways to combine signals in a long-only portfolio: build one score and select on it, or build a separate portfolio for each signal and mix them. The literature favours the first, because it avoids stocks that rank well on one signal and badly on another (Bender and Wang, 2016; Fitzgibbons, Friedman, Pomorski and Serban, 2017). Before running any backtest we wrote down five construction methods and compared them in the in-sample period. Integrated selection, which is F1, had the highest Sharpe ratio at 1.09; the other four ranged from 0.94 to 1.07 (figures from our Round 6 report). The lead over the runner-up is small and within the noise we measure in Section 7, so we read this as "integration is at least as good as the alternatives", in line with the literature, and not as proof that it is best.

The weights of the composite, one half on dollar volume and one quarter on each quality measure, were fixed before the backtests: dollar volume keeps half because it is the main line of the strategy, and the admitted factors share the other half equally.

### 4.4 What our data show

We measure predictive power with the information coefficient (IC): each month, the rank correlation between a signal and next month's return across the 50 stocks in the pool. Table 9 reports the average IC by period.

**Table 9. Average monthly information coefficient within the top-50 pool**

| Signal | 2000–2009 | Aug 2009–2014 | 2015–2019 | 2020–Oct 2026 | All 311 months | t-statistic (all) | All months excluding 2015–2019 | t-statistic |
|---|---|---|---|---|---|---|---|---|
| Dollar volume | −0.029 | −0.031 | 0.044 | 0.021 | −0.002 | −0.18 | −0.013 | −1.04 |
| Gross profitability | 0.022 | 0.004 | 0.044 | 0.023 | 0.023 | 1.90 | 0.018 | 1.30 |
| Low accruals | 0.014 | 0.036 | 0.038 | 0.012 | 0.021 | 1.99 | 0.017 | 1.51 |
| Composite score | −0.014 | −0.009 | 0.055 | 0.024 | 0.009 | 0.92 | −0.001 | −0.08 |

*Source: monthly factor panels generated by QuantConnect jobs that record data and place no orders (projects 39374479 and 39529860, November 2026), authors' calculations (`tables/T10_information_coefficients.md`).*

- **Quality: small, positive in all four periods.** Both quality signals have a positive average IC in every period. Over all 311 months the t-statistics are just under 2. The in-sample period, where the two factors were chosen, contributes the highest values; outside it the averages are still positive but the t-statistics are 1.3 and 1.5. We describe the quality signals as consistent in direction and not yet statistically established.
- **Dollar volume: zero on average, strongly regime-dependent.** Its IC is negative before 2015, positive after, and −0.002 overall.

The regime dependence becomes clear when months are split by whether the pool as a whole rose or fell (Table 10). This split uses information that is only known afterwards, so it describes the signals and cannot be traded.

**Table 10. Average IC in months when the pool rose and when it fell** (311 months)

| Signal | Months when the pool rose (188) | Months when the pool fell (123) |
|---|---|---|
| Dollar volume | +0.049 | −0.080 |
| Gross profitability | −0.028 | +0.100 |
| Low accruals | +0.026 | +0.013 |
| Composite score | +0.035 | −0.030 |

*Source: monthly factor panels generated by QuantConnect jobs that record data and place no orders (projects 39374479 and 39529860, November 2026), authors' calculations (`tables/T10_information_coefficients.md`).*

![Figure 3. The three signals play different roles](figures/F7_signal_roles.png)

**Figure 3. The three signals play different roles.** (a) Average monthly information coefficient by period. (b) Average information coefficient in months when the pool rose and in months when it fell. Error bars are one standard error of the monthly mean.

*Source: as Tables 9 and 10 (`figures/F7_signal_roles.png`).*

The three signals play three different roles (Figure 3). Dollar volume is the offensive leg: it selects the stocks that rise most in rising months and fall most in falling months. Gross profitability is the defensive leg, with the opposite pattern. Low accruals is close to neutral. The cross-sectional correlations between dollar volume rank and the two quality ranks are 0.05 and 0.04, so the signals carry different information.

We also asked whether these roles can be timed. They cannot, at least not with a simple trend rule: when months are split by whether SPY was above or below its 10-month average at the time, a split that is known in advance, none of the IC differences is statistically meaningful (the smallest p-value is 0.40). This is why the composite weights are fixed and why protection against falling markets is handled by the exposure rules of Section 5 and not by shifting weight between signals.

**Do the quality signals add return in the backtests?** Two checks point that way; neither is conclusive.

- Against V4.1, the version that selects on dollar volume alone, F1 has a higher Sharpe ratio in all four periods. The full-period difference is +0.07 with a 95% interval of −0.01 to +0.15; in 2000–2009 it is +0.16 with an interval of +0.02 to +0.32.
- In a permutation test over the in-sample period (Round 6 report) we shuffled the quality ranks at random among stocks of similar dollar volume and re-ran the backtest 199 times. F1's Sharpe ratio was higher than 94.5% of the shuffled versions (p = 0.06).

### 4.5 What risk the selection takes, and who is on the other side

A portfolio of 15 current leaders takes three risks that the index does not. It is concentrated: the three largest positions hold 40% to 50% of the stock book (Section 5.6). It has a high market beta: held at full weight, the basket's beta to SPY is between 1.1 and 1.5. And it is exposed to a reversal of leadership, which is what happened in 2000–2002.

On the other side of these positions are, first, investors who hold the broad index and are by construction underweight the leaders relative to us, and second, holders of less liquid stocks, who according to the liquidity literature collect a premium that we give up. In exchange we get capacity and low trading costs (Section 6). Any return to the selection layer is therefore best understood as payment for bearing concentration and reversal risk in the most liquid part of the market, with a mild tilt toward the sounder businesses within it.

That is also why the selection layer alone is not a strategy we would hold. The next section is about the two rules that make it holdable.


---

## 5. Risk management

*F2 manages risk through how much it holds, not through which stocks it holds. The volatility cap is the layer with the strongest evidence. The credit-spread switch is insurance: it has a measurable premium and a measurable payout, and we report both.*

F2 has three risk controls, each acting at a different level.

| Level | Control | What it limits |
|---|---|---|
| Single stock | 20% weight cap | The damage one company can do |
| Portfolio | 15% volatility cap | Losses when the whole basket becomes turbulent |
| Market | Credit-spread switch, half exposure | Losses in a long decline that builds slowly |

### 5.1 The volatility cap carries most of the risk reduction

**Why it should work.** Volatility is persistent and returns are not. A turbulent month is usually followed by another turbulent month (Engle, 1982), and unexpected rises in volatility coincide with falling prices (French, Schwert and Stambaugh, 1987), yet expected returns do not rise in proportion. Holding less when volatility is high and more when it is low can therefore raise return per unit of risk (Moreira and Muir, 2017). For portfolios prone to crashes, scaling by volatility removes a large part of the crash risk (Barroso and Santa-Clara, 2015), and for equities in particular, volatility targeting reduces the likelihood of extreme losses (Harvey et al., 2018).

**The counter-evidence.** The Sharpe ratio improvement is not robust. In a broad sample, volatility-managed portfolios do not systematically outperform their unmanaged counterparts once the strategy is implemented in real time (Cederburg, O'Doherty, Wang and Yan, 2020), and the original results rely partly on information not available to an investor at the time (Liu, Tang and Zhou, 2019). We therefore treat the cap as risk control. We do not count on it as a source of return, and we did not choose the 15% level by Sharpe ratio (Section 7.1).

**What it did in our backtests.** Table 11 isolates each layer by comparing versions that differ in one rule only.

**Table 11. What each layer changes** (change in annualised return, percentage points / change in Sharpe ratio / change in maximum drawdown, percentage points; a negative drawdown change means a smaller drawdown)

| Layer added | 2000–2009 | Aug 2009–2014 | 2015–2019 | 2020–Oct 2026 | Full period |
|---|---|---|---|---|---|
| Quality in the score (F1 vs V4.1) | +2.5 / +0.16 / −1.4 | +0.3 / +0.03 / −3.7 | +1.4 / +0.10 / −0.6 | +0.7 / +0.03 / −0.3 | +1.2 / +0.07 / −1.4 |
| 15% volatility cap (F1 vs F1 without the cap) | +10.0 / +0.19 / −34.7 | −2.7 / +0.05 / −5.2 | −5.8 / −0.03 / −10.4 | −11.3 / +0.09 / −26.3 | +0.3 / +0.20 / −34.7 |
| Credit-spread switch (F2 vs F1) | +1.7 / +0.12 / −14.4 | −3.9 / −0.17 / −1.3 | −1.5 / +0.13 / −4.9 | −3.3 / −0.05 / −4.0 | −1.1 / +0.03 / −14.4 |

*Source: QuantConnect backtests, authors' calculations (`tables/T3_layers.md`). Point estimates from one backtest per version.*

![Figure 4. What each risk layer does to drawdown](figures/F3_layers_drawdown.png)

**Figure 4. What each risk layer does to drawdown.** (a) Drawdown of F1 without the volatility cap, F1 and F2 over 2000–2026. (b) Maximum drawdown in the four backtest periods and over the full period for V4.1 (dollar volume only), F1 without the cap, F1 and F2; numbers above the bars are the full-period values.

*Source: QuantConnect backtests, authors' calculations (`figures/F3_layers_drawdown.png`).*

- **The cap reduces the maximum drawdown in all four periods**, by 5 to 35 percentage points. Over the full period the uncapped basket has a maximum drawdown of 86.1% and a Sharpe ratio of 0.42; with the cap these are 51.3% and 0.62.
- **Of the comparisons in Table 22, this is the only one whose full-period confidence interval excludes zero.** The full-period Sharpe difference is +0.20 with a 95% confidence interval of +0.04 to +0.36. Within single periods the intervals all include zero, and in the in-sample period the capped version has the slightly lower Sharpe ratio. What the cap delivers reliably is smaller drawdowns.
- **It costs return in bull markets.** From 2020 to October 2026 the uncapped basket earned 30.4% a year and F1 earned 19.0%. An investor who could tolerate a 49% drawdown in that period would have done better without the cap. We could not.
- **Part of F1's advantage over SPY is the cap itself.** SPY with the same 15% cap has a full-period Sharpe ratio of 0.50, against 0.46 for SPY held outright and 0.62 for F1.

**Two known weaknesses.** The cap uses the last 21 days of volatility, so it reacts late when a calm market turns, and it rebuilds the position slowly after a sharp fall. In 2020 the lowest exposure, 15%, was reached on April 1, nine days after the market low of March 23; in the 63 trading days after that low the uncapped basket gained 47.5% and F1 gained 12.4%. We accept this. Daniel and Moskowitz (2016) document the same pattern for momentum portfolios: the sharpest rebounds come directly after the deepest falls, when a risk-managed portfolio is at its smallest.

### 5.2 The credit-spread switch is insurance against a slow bear market

**What the spread measures.** BAA10Y is the yield on Baa-rated corporate bonds, the lowest investment-grade tier, minus the 10-year Treasury yield. It is the extra interest investors demand for lending to sound but not top-quality companies. It contains expected default losses, a premium for bearing default risk, and the premium investors pay for the safety and liquidity of Treasuries (Collin-Dufresne, Goldstein and Martin, 2001; Krishnamurthy and Vissing-Jorgensen, 2012). In plain terms, a widening spread means credit is tightening: lenders are less willing to fund companies, or more eager to hold Treasuries. From 2000 to October 2026 the spread averaged 2.44 percentage points, with a low of 1.36 in November 2024 and a high of 6.16 in December 2008 (Figure 7 in Section 5.4).

**Why credit spreads are a reasonable thing to watch.** Three findings from the literature.

1. *Credit spreads lead the real economy.* Rises in corporate bond spreads are followed by weaker economic activity over the next several quarters (Gilchrist and Zakrajšek, 2012), spreads improve real-time forecasts of activity (Faust, Gilchrist, Wright and Zakrajšek, 2013), and financial variables in general lead recessions (Estrella and Mishkin, 1998). Bond prices carry information about corporate investment that equity prices do not (Philippon, 2009).
2. *A rise from low levels marks a turn in the credit cycle.* Periods of buoyant credit-market sentiment are followed about two years later by wider spreads and slower growth (López-Salido, Stein and Zakrajšek, 2017).
3. *The spread is a measure of systematic risk* that is priced in the cross-section of assets (Chen, Roll and Ross, 1986).

**The tension we have to state.** The classical finding is that a *high* spread predicts *higher* subsequent stock returns, because investors demand more compensation in bad times (Keim and Stambaugh, 1986; Fama and French, 1989), and such predictors are unstable out of sample (Welch and Goyal, 2008; Stock and Watson, 2003). So the literature does not say "when spreads are high, stocks will fall", and neither do we. What elevated spreads do mark is a riskier environment: on days when our switch was on, SPY's annualised volatility was 24.0%, against 14.1% on other days. For F1 itself the two kinds of days are equally volatile (15.6% against 15.2%), because the volatility cap has already reduced the position. The switch asks for less exposure in that environment. In most such periods nothing bad happens and the reduction costs return. In a few, the decline is long and deep, and the reduction is worth a great deal. That is the payoff profile of insurance.

**Why this form of rule.** "Above its own one-year average" is a trend-style rule. It compares the spread with its own recent history and needs no absolute threshold, in the same spirit as the 10-month moving-average rule of Faber (2007). The one-year window, the month-end decision and the 50% reduction were written down before any backtest of the switch and were not tuned afterwards (Section 7.1). The choice of indicator was not fixed in advance. Our protocol named three candidate switches and its decision rule selected the one based on the unemployment rate, which did not hold up after 2015. We turned to the credit spread after seeing results for 2015 onward, so no period in our data is a test of this switch (Section 9).

**The policy in numbers.** Table 12 puts the premium and the cover side by side.

**Table 12. The insurance ledger: F2 against F1**

| | 2000–2014 | 2015–Oct 2026 | Full period |
|---|---|---|---|
| Annualised return: F1 → F2 | 3.6% → 3.5% | 18.1% → 15.6% | 9.8% → 8.7% |
| **Premium (percentage points a year)** | 0.1 | 2.5 | 1.1 |
| Maximum drawdown: F1 → F2 | 51.3% → 36.9% | 22.8% → 18.8% | 51.3% → 36.9% |
| **Cover (percentage points of drawdown)** | 14.4 | 4.0 | 14.4 |
| Sharpe ratio: F1 → F2 | 0.29 → 0.32 | 1.02 → 1.03 | 0.62 → 0.64 |

*Source: QuantConnect backtests, authors' calculations (`tables/T2_long_history.md`).*

Year by year the ledger looks like this (Table 13). In the five worst years for the market, F2 lost less than F1 in every one, by 34.7 percentage points in total. In the five years when the switch cost the most, credit spreads were elevated and stocks rose anyway; F2 gave up 56.2 points in total. Over the remaining 17 years the differences sum to −25.2 points.

**Table 13. The years when the insurance paid, and the years when it cost the most**

| Year | SPY | F1 | F2 | F2 minus F1 (pp) | Max drawdown in year: F1 / F2 | Switch on (share of days) |
|---|---|---|---|---|---|---|
| *Bear-market years* | | | | | | |
| 2000 | −9.0% | −25.1% | −14.9% | +10.2 | 27.1% / 16.9% | 75% |
| 2001 | −12.0% | −17.8% | −10.2% | +7.6 | 28.8% / 16.5% | 83% |
| 2002 | −22.0% | −14.2% | −13.1% | +1.1 | 22.5% / 18.5% | 67% |
| 2008 | −36.8% | −22.5% | −10.8% | +11.7 | 24.7% / 12.2% | 100% |
| 2022 | −18.2% | −19.4% | −15.2% | +4.2 | 22.3% / 18.3% | 76% |
| *Years with the largest cost* | | | | | | |
| 2007 | +5.4% | +29.6% | +15.3% | −14.3 | 9.0% / 8.0% | 59% |
| 2010 | +15.1% | +14.1% | +5.0% | −9.0 | 14.4% / 13.9% | 51% |
| 2012 | +16.1% | +21.2% | +10.1% | −11.0 | 13.5% / 10.7% | 68% |
| 2019 | +31.2% | +30.7% | +23.3% | −7.4 | 12.3% / 7.4% | 66% |
| 2025 | +17.7% | +18.5% | +4.0% | −14.4 | 14.1% / 12.2% | 68% |

*Source: QuantConnect backtests, authors' calculations (`tables/T4_bear_years.md`). Bear-market years are the five calendar years with the lowest SPY return. All 27 years are in Appendix C.*

![Figure 5. Calendar-year returns: what the switch paid and what it cost](figures/F4_bear_years.png)

**Figure 5. Calendar-year returns: what the switch paid and what it cost.** (a) The five calendar years with the lowest SPY return. (b) The five years in which F2 trailed F1 by most. Numbers above the bars give F2 minus F1 in percentage points. (c) F2 minus F1 in each of the 27 calendar years (2026 to October 30).

*Source: QuantConnect backtests, authors' calculations (`figures/F4_bear_years.png`).*

Panel (c) of Figure 5 shows the shape of the trade. F2 was ahead of F1 by more than 0.1 percentage points in 8 years, behind by more than 0.1 in 14, and level in 5. The gains come in a few bad years. The costs are spread over more years and are not all small: the two largest, −14.3 points in 2007 and −14.4 in 2025, exceed the largest gain (+11.7 in 2008).

### 5.3 Is it insurance, or simply holding less?

A fair question about any rule that reduces exposure is whether its benefit comes from *when* it reduces or only from holding less on average. Over the full period F2 holds 58% of the account in stocks on an average day, against 70% for F1. The natural comparison is F1 held at a constant fraction: every weight multiplied by a fixed number on every day, with no signal at all. We ran three such versions as full backtests. F1 held at 80% has almost the same average exposure as F2 (56%). Table 14 puts the three next to F1 and F2, and Figure 6 plots return against maximum drawdown.

**Table 14. F2 against F1 held at a constant fraction**

| Version | Average share in stocks, full period | Full period 2000–Oct 2026: annualised return / Sharpe / max drawdown | 2015–Oct 2026: annualised return / Sharpe / max drawdown | Covid window: return / max drawdown | Liberation Day window: return / max drawdown | Guideline items met (of 16) |
|---|---|---|---|---|---|---|
| F1 | 70% | 9.8% / 0.62 / 51.3% | 18.1% / 1.02 / 22.8% | +6.5% / 15.6% | +3.8% / 13.2% | 9 |
| **F2** | **58%** | **8.7% / 0.64 / 36.9%** | **15.6% / 1.03 / 18.8%** | **+1.5% / 12.2%** | **−0.2% / 11.0%** | **10** |
| F1 held at 80% | 56% | 8.2% / 0.62 / 43.5% | 14.9% / 1.02 / 18.4% | +5.3% / 12.6% | +3.5% / 10.5% | 11 |
| F1 held at 70% | 49% | 7.3% / 0.62 / 39.2% | 13.3% / 1.02 / 16.1% | +4.7% / 11.1% | +3.3% / 9.2% | 12 |
| F1 held at 50% | 35% | 5.6% / 0.61 / 29.7% | 10.0% / 1.02 / 11.3% | +3.4% / 8.0% | +2.9% / 6.5% | 13 |
| SPY | 100% | 8.2% / 0.46 / 55.2% | 13.5% / 0.70 / 33.7% | +2.5% / 33.7% | +6.0% / 18.8% | 10 |

*Source: QuantConnect backtests run 29 November 2026 (project 39995030), authors' calculations (`tables/T5_insurance_premium_and_cover.md`). Average share in stocks = mean over trading days of the share of the account held in stocks at the close. Guideline items as in Table 2.*

![Figure 6. Annualised return against maximum drawdown: F2 among the alternatives](figures/F5_return_vs_drawdown.png)

**Figure 6. Annualised return against maximum drawdown: F2 among the alternatives.** **a**, Full period, 2000 to October 2026. **b**, 2015 to October 2026. Filled markers are QuantConnect backtests. The squares on the solid line are F1 held at 80%, 70% and 50%, and the dashed line continues towards holding Treasury bills only. The markers named in the key are the versions that change an exposure setting (Tables 21 and 23). Small grey dots are 18 other versions: ten from Table 23 and eight parameter neighbours from Tables 20 and 21. Open grey circles are the 38 market-level exposure rules of Section 8.2, which were simulated locally and were not run as backtests. A point above and to the left of the line earned more than a constant fraction of F1 with the same maximum drawdown.

*Source: QuantConnect backtests, authors' calculations; open circles from local simulation (`figures/F5_return_vs_drawdown.png`, `tables/T9_local_dynamic_exposure.csv`).*

Three facts come out of Table 14 and Figure 6, and they do not all point the same way.

- **Over the full period F2 ended ahead of a constant reduction of similar size.** F1 held at 80% earns 8.2% a year with a maximum drawdown of 43.5%. F2, with about the same average exposure, earns 8.7% with a maximum drawdown of 36.9%. The constant fraction whose drawdown comes closest to F2's is 70% (39.2%), and it earns 7.3% a year. In panel a of Figure 6, F2 lies well above the constant-fraction line.
- **All of that difference arises before 2015.** Every version in Table 14 other than SPY has its largest drawdown between March 2000 and October 2002. From 2000 to 2014 F2 returns 3.5% a year with a maximum drawdown of 36.9%, against 3.1% and 43.5% for F1 held at 80%. From 2015 to October 2026 the two are almost the same: 15.6% a year, a Sharpe ratio of 1.03 and a maximum drawdown of 18.8% for F2, against 14.9%, 1.02 and 18.4%. In panel b of Figure 6, F2 lies close to the line.
- **In the course windows a constant fraction scores better.** Holding 80%, 70% or 50% of F1 at all times passes 11, 12 and 13 of the 16 guideline items, against 10 for F2. In the two stress windows the constant fractions also keep more of the return for a similar drawdown: in the Covid window F1 at 80% returns 5.3% with a maximum drawdown of 12.6%, against 1.5% and 12.2% for F2; in the Liberation Day window it returns 3.5% with a drawdown of 10.5%, against −0.2% and 11.0%.

Our reading is that the insurance pays out most in a long bear market, and that in the shorter episodes of recent years it has done about as much for drawdown as simply holding less, at a higher cost when the market rebounded. One long bear market is thin evidence, and we do not present the switch as a proven timing signal. We keep it because the event it insures against, a multi-year fall in the stocks this strategy owns, is the largest risk the strategy has. An investor judged mainly on six-month windows could reasonably choose a constant lower exposure, and Table 14 gives the numbers for that choice.

### 5.4 When the switch is on

Figure 7 shows the spread, its one-year average and the periods when the switch was on.

![Figure 7. The credit-spread switch, 2000–2026](figures/F6_switch_timeline.png)

**Figure 7. The credit-spread switch, 2000–2026.** Moody's Baa corporate yield minus the 10-year Treasury yield (daily) and its average over the preceding 365 days. Shaded bands mark the days the switch was on. Black bars mark NBER recessions.

*Source: FRED series BAA10Y as delivered by QuantConnect; switch state from the F2 backtests; NBER business-cycle dates (`figures/F6_switch_timeline.png`).*

**How the switch lines up with recessions.** We did not use recession dates in the rule; Table 15 uses the NBER dates only as a ruler.

**Table 15. The switch and the three NBER recessions since 2000**

| Recession (peak to trough) | SPY peak before it | Switch effective | Relative to the SPY peak | Switch on during recession months |
|---|---|---|---|---|
| Mar 2001 – Nov 2001 | 2000-03-24 | 2000-04-03 | 6 trading days later | 78% of days |
| Dec 2007 – Jun 2009 | 2007-10-09 | 2007-08-01 | 48 trading days earlier | 94% of days |
| Feb 2020 – Apr 2020 | 2020-02-19 | 2020-03-02 | 8 trading days later | 69% of days |

*Source: switch dates from the F2 backtests (project 39995030); NBER business-cycle dates; authors' calculations (`tables/T12_switch_statistics.md`, Panel C).*

The switch was on for 87% of the trading days that fall in recession months. The reverse does not hold: of all the days it was on, only 20% were in a recession. It turned on 22 times in 27 years, and SPY fell during 5 of those episodes and rose during 17. This is why we call it a gauge of a riskier environment and not a recession detector. 2022 illustrates the kind of episode it is meant for: there was no recession, SPY fell 18.2%, and the switch was on from March 1 to December 1.

**How the two exposure layers overlap.** On 86% of the days when the switch was on, the volatility cap was already holding F1 below full exposure (less than 95% in stocks at the close). Across all days with the switch on, F1 held 58% in stocks on average and F2 held 29%. The days on which the switch acts alone, with spreads elevated and the basket still calm, are 5.9% of all trading days. F2's average stock exposure over the four periods was 53.9%, 72.7%, 67.1% and 47.2%, against 65.0%, 84.3%, 85.2% and 57.3% for F1.

*Source for the counts and exposure figures in this subsection: daily records of the F1 and F2 backtests on QuantConnect (project 39995030), authors' calculations (`tables/T12_switch_statistics.md`).*

### 5.5 Risk measures

Table 16 reports the standard risk measures over three horizons.

**Table 16. Risk measures: SPY, F1 and F2**

| Period | Strategy | Daily volatility | Annualised volatility | 1-day VaR 95% | 1-day VaR 99% | Worst day | Monthly hit ratio | Months beating SPY | Max drawdown | Drawdown duration (months) |
|---|---|---|---|---|---|---|---|---|---|---|
| In-sample 2015–2019 | SPY | 0.85% | 13.4% | 1.41% | 2.54% | −4.2% | 73.3% | — | 19.3% | 8.9 |
| | F1 | 0.92% | 14.6% | 1.58% | 2.73% | −4.6% | 63.3% | 56.7% | 19.0% | 14.0 |
| | F2 | 0.73% | 11.6% | 1.01% | 2.25% | −4.6% | 63.3% | 53.3% | 14.1% | 14.5 |
| 2015–Oct 2026 | SPY | 1.10% | 17.5% | 1.64% | 3.07% | −10.9% | 67.6% | — | 33.7% | 23.2 |
| | F1 | 0.99% | 15.7% | 1.64% | 2.75% | −4.6% | 61.3% | 54.2% | 22.8% | 18.0 |
| | F2 | 0.82% | 13.0% | 1.28% | 2.40% | −4.6% | 61.3% | 52.8% | 18.8% | 17.7 |
| Full period 2000–Oct 2026 | SPY | 1.19% | 19.0% | 1.81% | 3.38% | −10.9% | 63.4% | — | 55.2% | 78.9 |
| | F1 | 0.97% | 15.4% | 1.61% | 2.54% | −4.6% | 58.1% | 49.4% | 51.3% | 90.9 |
| | F2 | 0.79% | 12.6% | 1.27% | 2.23% | −4.6% | 58.1% | 46.6% | 36.9% | 86.9 |

*Source: QuantConnect backtests, authors' calculations (`tables/T6_risk_metrics.md`). VaR is the historical-simulation value, shown as a positive loss. Monthly hit ratio is the share of calendar months with a positive return.*

- **Volatility.** Over the full period F2's daily volatility is 0.79%, two thirds of SPY's 1.19%, and its annualised volatility of 12.6% sits below the 15% cap, as it should.
- **Tail risk.** F2's 1-day 99% VaR is 2.23%, against 3.38% for SPY. Its worst single day in 27 years is −4.6%; SPY's is −10.9%.
- **Hit ratio.** The strategy has fewer positive months than SPY (58.1% against 63.4%) and beats SPY in about half of all months. It wins by the size of its good months, not by their number, which is consistent with the concentrated excess return described in Section 3.3.
- **Drawdown duration.** This is the weakest measure. F1 needed 90.9 months to recover from the 2000–2002 drawdown and F2 86.9; SPY needed 78.9. Smaller exposure makes a drawdown shallower and also slows the climb out of it.

### 5.6 Concentration risk

**How concentrated the book is.** Table 17 shows the stock basket by period.

**Table 17. Concentration of the stock basket**

| Period | Largest position | Top three positions | Effective number of stocks | Average stock exposure (F1) |
|---|---|---|---|---|
| 2000–2014 | 17.9% | 40% | 11.1 | 72% |
| 2015–2019 | 18.7% | 44% | 10.2 | 85% |
| 2020–Oct 2026 | 19.8% | 50% | 8.5 | 57% |

*Source: monthly holdings rebuilt on QuantConnect from the F1 rules (measurement jobs, projects 39983386 and 40066411, 25 and 27 November 2026), authors' calculations (`tables/T13_concentration.md`). Weights are within the basket, which sums to 100%; effective number = 1 ÷ sum of squared weights.*

From 2020 to October 2026 the seven largest technology companies (NVDA, MSFT, AAPL, TSLA, AMZN, META, GOOGL) made up 76% of the basket on average. Because the volatility cap held only 57% in stocks on average, they made up 44% of the account, against 27% of SPY over the same period. Figure 8 shows the path by year. This is a consequence of the design. The pool is the 50 most traded stocks and weights follow dollar volume, so money flows to the largest and most active names.

![Figure 8. Concentration of the stock basket, 2015–2026](figures/F8_concentration.png)

**Figure 8. Concentration of the stock basket, 2015–2026.** (a) The seven largest technology stocks as a share of the F1 stock basket, of the F1 account after the volatility cap, and of SPY (from 2020). (b) Weight of the largest and of the three largest positions in the basket; dashed lines mark the 20% name cap and the 60% it implies for three positions.

*Source: as Table 17 (`figures/F8_concentration.png`).*

**How much the excess return depends on them.** In 2020–2026 these seven stocks produced 78% of the total contribution of all holdings. F1 beat SPY in 12 of 27 calendar years; if each year's single largest contributor is removed from F1, the number falls to 6. The same removal is not applied to SPY, so this measures how much the excess depends on a few names, not whether there is an excess. The strategy's excess return is a bet on a small number of leaders, and we state it as such.

**The historical reference case.** The drawdown that defines the strategy's worst case ran from March 27, 2000 to October 9, 2002, when 81% to 92% of the basket was in technology stocks. Over those dates the uncapped basket lost 86.1%, F1 lost 51.3%, SPY lost 47.2% and F2 lost 36.9%. F1 did not regain its previous high until October 2007.

**A scenario for today's book.** Suppose the three largest positions fall 30% in a month while everything else is unchanged. The loss to the account is 30% × the top-three weight × the stock exposure at the time. Applied to every month from 2020 to October 2026, the loss to F1 averages 8.4% and is at most 16.1%; for F2 it averages 7.0% with the same maximum. The 20% name cap bounds this scenario: three positions cannot exceed 60% of the basket, so the basket cannot lose more than 18%. This is static arithmetic on the recorded holdings, and it leaves out both the likely fall in the other holdings and the response of the volatility cap.

**Mitigations we tested.** We ran four ways of diversifying inside the basket as full backtests: a 15% and a 10% name cap, a 40% sector cap, 20 holdings in place of 15 (Round 6 report), and 50 equally weighted stocks. None reduced the maximum drawdown by more than a point, except the equal-weighted 50-stock portfolio, which reduced it by 6 points and gave up 2.5 points of annual return. For the name caps we can see the reason, and it is mechanical. A more diversified basket is less volatile, so the volatility cap allows a larger position, and the account ends up with similar risk. With a 10% name cap, average stock exposure after 2020 rose from 57% to 63%.

So our answer to concentration risk is exposure, not diversification. The limit of that answer should be stated too. The exposure rules respond to turbulence in the basket and to credit conditions. If a few leaders fall sharply in an otherwise calm market, neither rule has time to react, and the only protection is the 20% cap. The scenario above is our estimate of that case.

**Why there is no stop-loss.** Stop-loss rules help when returns show continuation after a loss and hurt when they show reversal (Kaminski and Lo, 2014). In the pool we trade, short-horizon returns lean toward reversal (Section 8.3), and the stop-loss and take-profit rules we tested in the in-sample period did not beat having none (Round 5 report; run on our own research engine, not as QuantConnect backtests).

---

## 6. Implementation

*The strategy trades the 50 most liquid U.S. stocks once a month, so trading costs are small relative to its return and capacity is large relative to a student portfolio. This section gives the cost sensitivity, a capacity estimate, and the controls against look-ahead in data and code.*

### 6.1 Trading costs

Every result in this report already includes a cost of 10 basis points of traded value on each side of each trade, including trades in BIL. Table 18 repeats the F1 backtest with the cost doubled and tripled.

**Table 18. Sensitivity of F1 to trading costs**

| Period | Cost per side | Annualised return | Sharpe | Max drawdown | Change in return (pp) | Annual one-way turnover | Fees per year (% of equity) |
|---|---|---|---|---|---|---|---|
| 2015–2019 | 10 bp (default) | 16.9% | 1.09 | 19.0% | — | 1.49× | 0.53% |
| | 20 bp | 16.3% | 1.06 | 19.1% | −0.61 | 1.49× | 1.06% |
| | 30 bp | 15.7% | 1.02 | 19.3% | −1.22 | 1.49× | 1.59% |
| 2020–Oct 2026 | 10 bp (default) | 19.0% | 0.97 | 22.8% | — | 1.52× | 0.56% |
| | 20 bp | 18.4% | 0.94 | 23.0% | −0.65 | 1.52× | 1.13% |
| | 30 bp | 17.7% | 0.90 | 23.2% | −1.32 | 1.52× | 1.69% |

*Source: QuantConnect backtests, authors' calculations (`tables/T7_costs.md`).*

- **Each additional 10 basis points per side costs 0.61 to 0.67 percentage points of annual return**, and the relationship is linear.
- **At 30 basis points, three times our assumption, F1 still returns more than SPY held free of cost**: 15.7% against 11.6% in 2015–2019 and 17.7% against 14.9% in 2020–2026.
- **Turnover is about 1.5 times a year, one way.** The list of names changes by only three or four stocks a year. Most trading comes from the monthly reweighting and from the volatility cap moving money between stocks and BIL, and each of those moves is charged on both legs.
- **The switch adds almost no cost.** It changes state on a day when the portfolio is rebalanced anyway, and while it is on the positions being rebalanced are half the size. Total fees for F2 over the four periods were $236,000, $293,000, $397,000 and $673,000 on a $10 million start, against $229,000, $348,000, $389,000 and $724,000 for F1.

The literature gives the same picture: trading costs mainly damage high-turnover strategies in small stocks, and low-turnover strategies in large stocks keep most of their return (Novy-Marx and Velikov, 2016). Our buffer rule, hold until the rank falls below twice the number of holdings, follows the buy-and-hold spread those authors propose for reducing turnover.

### 6.2 Capacity

On a $10 million account, the median monthly rebalancing order is between 0.0004% and 0.002% of that stock's dollar volume on the day, depending on the period, and the largest single order in each period is between 0.05% and 0.20%. Scaling up in proportion, the largest order would reach 1% of a day's dollar volume at an account size of roughly $50 million in the 2000s and roughly $200 million in 2020–2026. This is a proportional estimate. It does not model market impact, the orders are market-on-close and the closing auction is only part of the day's volume, and mid-month orders from the volatility cap are not included.

*Source: monthly holdings and daily volumes from a QuantConnect measurement job (project 40066411, 27 November 2026), authors' calculations (`tables/T14_capacity.md`).*

### 6.3 Data integrity and look-ahead control

- **Prices and timing.** Signals use data to the previous close. Orders are placed at 10:00 a.m. and fill at the same day's close. Nothing is traded on the bar that produced the signal.
- **Fundamentals.** Accounting items are taken from the most recent annual report and enter the score only after the filing date recorded by the data provider. We tested trailing-twelve-month figures as an alternative and found no distinguishable difference (Section 8.1).
- **Credit spread.** BAA10Y is published daily with a one-day delay. The decision made on the last trading day of a month uses only observations dated before that day.
- **Universe.** S&P 500 membership is taken point in time. Before August 2009 the platform has no constituent history and we use the 500 most traded U.S. stocks as a proxy. In the one period where both are available, the proxy and the true constituent list give similar results (Round 5 report).
- **Cash.** Idle money earns the return of BIL. BIL was first listed in May 2007; before that date idle money earns nothing in the backtests, which slightly understates returns in 2000–2007.
- **Start of a backtest.** If a backtest begins on a day for which the constituent list is not yet available, the book cannot be built that morning. The algorithm tries again on each following trading day and builds the book on the first day the list is available, using the signal from the last close of the previous month. This affects one course window: in the Covid window the first book is built on February 4, 2020, the second trading day. Once a book exists the rule plays no further part.
- **Reproducibility.** Fundamental data on the platform are revised over time, and a backtest repeated a few days later can differ by one holding in a few months. We therefore record the backtest identifier, run date and engine version of every result in the final round. Appendix D lists them; for two earlier backtests the run date and engine version were not recorded.

### 6.4 Code

The strategy is delivered as one QuantConnect project, `R8 F2 Final` (project 40169823), with a single file, `main.py`, of about 630 lines. It contains only what F2 needs. The engine we used for research carried many experimental options and is not part of the delivery. The delivery project was checked against the research engine for F1 and for F2 on nine periods each, the six course windows and the four long periods, with the in-sample period common to both sets. In all 18 backtests the platform's 27 summary statistics, the equity on every calendar day and every order (stock, time, quantity, fill price and fee) are identical.

Four project parameters select what is run, so no code is edited between backtests: `start` and `end` set the dates, `switch` selects F2 (`on`) or F1 (`off`), and `universe` selects the S&P 500 constituents or the proxy universe used before August 2009.

All numbers of the strategy sit in one block of about twenty named constants at the top of the file, in four groups: selection, volatility cap, credit-spread switch and trading. The functions follow the same order.

- `select_stocks` builds the 50-stock pool, computes the three ranks and the composite score, and applies the buffer. Helper functions keep one share class per company and read accounting items only from reports already filed on the signal date.
- `set_weights` sets weights in proportion to dollar volume, with the 20% cap.
- `volatility_cap` estimates the basket's volatility from its last 21 daily returns and returns the target exposure.
- `update_switch` runs on the first trading day of the month. It takes the last trading day of the previous month as the decision day, uses only spread observations dated before that day, and sets the switch for the month.
- `place_orders` moves the portfolio to book weight × volatility scale × switch multiplier with market-on-close orders, sells first, and holds the remainder in BIL. A fee model charges 10 basis points on every fill.

Each run writes three kinds of log lines: one line per monthly book (signal date, switch state, the 15 names and their weights), one line per change of the switch, and a summary at the end with return, Sharpe ratio, drawdown, average exposure and fees, next to the same statistics for SPY. The rule tables in Section 2 and the exposure statistics in Section 5 are read from daily records of this kind.

### 6.5 Why the results could carry over to live trading

Five features of the design work in favour of the backtest being a fair guide to live trading.

- **Liquidity.** The strategy trades only the 50 most heavily traded U.S. stocks and a Treasury-bill ETF. Orders are a very small fraction of daily volume (Section 6.2).
- **Low frequency.** Stock selection changes once a month, and the exposure rules trade on a minority of days. Nothing depends on intraday timing: signals use the previous close and orders fill at the next close.
- **Costs are in the results.** Every number includes 10 basis points per side, and at three times that F1's return is still above SPY's in both periods after 2015 (Section 6.1; the cost test was run for F1).
- **Information available at the time.** From August 2009 the constituents are point in time (before that the universe is a proxy), accounting data are used after the filing date recorded by the data provider, and the credit spread is used with a one-day lag (Section 6.3). For statements before 2013 the provider does not always have the actual filing date and assigns a nominal one, so results for 2000–2012 carry some risk that an annual report was used before it was public (Section 9).
- **Parameters fixed before the tests that use them, with two exceptions.** F1's parameters were frozen before the 2020–2026 period was run for F1, and the switch's window, decision day and 50% reduction were written down before its first backtest. The exceptions are the 15% volatility target, which we kept after seeing 2022, and the choice of the credit spread among three candidate indicators, which we made after seeing results for 2015 onward (Sections 7.1 and 9).

Three things could make live results differ. Closing-auction fills may be worse than the closing price for a larger account. Fundamental data arrive with revisions that the backtest cannot fully reproduce. And the strategy's return has come from a concentrated position in a few leaders (Section 5.6), which no amount of careful implementation changes.


---

## 7. Parameters and overfitting control

*Every parameter has a recorded origin. Most of the ones we could test sit on flat ground, not on a peak; two do not, the number of holdings and one side of the composite weights, and Section 7.2 says so. We tested many more versions than we kept, logged all of them, and report which claims survive a statistical test and which do not.*

### 7.1 Where each parameter comes from

F2 has 18 parameters. Table 19 groups them by how they were set. Appendix B gives the full list.

**Table 19. Origin of the parameters**

| Parameter | Value | How it was set |
|---|---|---|
| Universe | S&P 500, point in time | Fixed in the first protocol, before any backtest |
| Dollar-volume window | 63 trading days | Fixed in the first protocol (about one quarter); never tuned |
| Candidate pool | 50 stocks | Round number written in the Round 6 protocol before backtests |
| Quality measures | Gross profitability, low accruals | The two of 18 literature factors that passed a screen written in advance |
| Composite weights | 0.50 / 0.25 / 0.25 | Fixed in the protocol: dollar volume keeps half, admitted factors share the rest |
| Number of holdings | 15 | Chosen from a grid of 15 / 20 / 25 / 30 on in-sample data |
| Buffer | Sell below rank 30 | Twice the number of holdings, following Novy-Marx and Velikov (2016) |
| Weighting | Proportional to dollar volume | Chosen against equal, square-root and inverse-volatility weights on in-sample data |
| Name cap | 20% | Rule "3 ÷ number of holdings" written in the protocol |
| Volatility target | 15% | Early in-sample grid; later kept as a risk preference (see below) |
| Volatility window | 21 trading days | Fixed in the protocol |
| Mid-month threshold | 0.10 | Fixed in the protocol |
| Rebalancing | Monthly, signal at month-end, trade next day | Fixed in the protocol |
| Trading cost | 10 bp per side | Used throughout; 20 and 30 bp tested (Table 18) |
| Switch indicator | BAA10Y | One of three candidates named in the protocol; chosen after results (Section 9) |
| Switch window | One year | Round number written in the protocol before backtests |
| Switch decision day | Last trading day of the month | Written in the protocol, marked "not to be tuned" |
| Reduction while on | 50% | Written in the protocol before backtests; never tuned |

*Source: authors' project protocols.*

The 14 parameters of F1 were frozen on November 13, 2026, before the 2020–2026 period was run for F1, and none has been changed since. One exception should be recorded. The volatility target was first chosen from an in-sample grid. When we later let the selection rule choose again by in-sample Sharpe ratio, it picked 20%, and that version suffered a much larger loss in 2022. From then on we treated the cap as a statement of risk preference, stopped comparing targets by Sharpe ratio, and stayed at 15%. That decision used information from after the in-sample period.

### 7.2 Neighbouring values

A parameter chosen by luck usually sits on a peak: move it one step and the result falls. We re-ran F1 with one parameter moved one step in each direction and everything else unchanged. These runs were measurements only; no parameter was changed as a result. Table 20 reports them.

**Table 20. F1 with one parameter moved one step** (annualised return / Sharpe ratio / maximum drawdown)

| Version | 2000–2014 | 2015–Oct 2026 | Full period |
|---|---|---|---|
| **F1 (pool 50, buffer 30, window 63 days)** | 3.6% / 0.29 / 51.3% | 18.1% / 1.02 / 22.8% | 9.8% / 0.62 / 51.3% |
| Pool of 40 | 3.3% / 0.27 / 50.3% | 17.5% / 0.99 / 24.3% | 9.3% / 0.60 / 50.3% |
| Pool of 75 | 4.1% / 0.32 / 47.7% | 16.9% / 0.96 / 23.3% | 9.6% / 0.61 / 47.7% |
| Buffer at rank 20 | 2.5% / 0.22 / 50.6% | 17.0% / 0.96 / 24.1% | 8.7% / 0.55 / 50.6% |
| Buffer at rank 45 | 2.7% / 0.23 / 50.1% | 18.5% / 1.05 / 22.8% | 9.4% / 0.60 / 50.1% |
| Dollar-volume window 42 days | 3.5% / 0.28 / 49.8% | 17.7% / 1.00 / 23.7% | 9.5% / 0.61 / 49.8% |
| Dollar-volume window 126 days | 3.9% / 0.31 / 50.0% | 17.4% / 0.98 / 22.8% | 9.7% / 0.61 / 50.0% |

*Source: QuantConnect backtests run 27 November 2026 (project 39995030), authors' calculations (`tables/T8_parameter_neighbours.md`, Panel A). Four backtests per version, chained as in Table 8.*

- **Five of the six neighbours land close to F1; the tighter buffer is lower.** Across six neighbours, four periods and three combined periods there are 42 comparisons. In 41 the 95% confidence interval of the Sharpe difference includes zero. The one exception is the tighter buffer in 2000–2009, which is distinguishably worse. Over the full period its Sharpe ratio is 0.55 against 0.62.
- **No neighbour is distinguishably better.** There is no reason in these data to move any of the three parameters.
- **An honest caveat.** Over the full period F1 has the highest Sharpe ratio of the seven (0.62 against 0.55 to 0.61). The margins are inside the noise, so this may be a fortunate choice or it may be chance. The table cannot tell the two apart.

Table 21 does the same for the parameters of the two risk layers. The volatility target and the mid-month threshold are compared with F1; the fraction kept while the switch is on and the averaging window of the spread are compared with F2. "Switch average" is the window over which the spread is averaged before the comparison (one year in F2).

**Table 21. Risk-layer parameters moved one step** (annualised return / Sharpe ratio / maximum drawdown)

| Version | 2000–2014 | 2015–Oct 2026 | Full period | Full-period Sharpe minus reference [95% interval] |
|---|---|---|---|---|
| **F1 (volatility target 15%, mid-month threshold 0.10)** | 3.6% / 0.29 / 51.3% | 18.1% / 1.02 / 22.8% | 9.8% / 0.62 / 51.3% | reference |
| Volatility target 12.5% | 3.6% / 0.31 / 43.6% | 15.9% / 1.01 / 19.4% | 8.9% / 0.63 / 43.6% | +0.01 [−0.03, +0.04] |
| Volatility target 20% | 3.5% / 0.26 / 61.0% | 21.8% / 1.02 / 29.6% | 11.2% / 0.61 / 61.0% | −0.01 [−0.06, +0.04] |
| Mid-month threshold 0.05 | 3.9% / 0.31 / 48.2% | 18.2% / 1.03 / 23.4% | 10.0% / 0.63 / 48.2% | +0.01 [−0.01, +0.04] |
| Mid-month threshold 0.20 | 3.6% / 0.29 / 47.8% | 18.8% / 1.04 / 20.9% | 10.0% / 0.63 / 47.8% | +0.01 [−0.03, +0.05] |
| **F2 (keep 50% while on, one-year average)** | 3.5% / 0.32 / 36.9% | 15.6% / 1.03 / 18.8% | 8.7% / 0.64 / 36.9% | reference |
| Keep 75% while the switch is on | 3.6% / 0.31 / 44.5% | 16.9% / 1.04 / 20.8% | 9.3% / 0.64 / 44.5% | −0.01 [−0.07, +0.06] |
| Keep 25% while the switch is on | 3.3% / 0.32 / 28.7% | 14.3% / 0.99 / 16.9% | 8.0% / 0.63 / 28.7% | −0.02 [−0.09, +0.06] |
| Switch average: 6 months | 2.9% / 0.27 / 39.2% | 15.0% / 0.99 / 17.5% | 8.1% / 0.60 / 39.2% | −0.04 [−0.13, +0.05] |
| Switch average: 24 months | 4.9% / 0.43 / 31.7% | 14.2% / 0.96 / 17.5% | 8.9% / 0.67 / 31.7% | +0.02 [−0.07, +0.11] |

*Source: QuantConnect backtests run 29 November 2026 (project 39995030), authors' calculations (`tables/T8_parameter_neighbours.md`). Four backtests per version, chained as in Table 8. The first four neighbours are compared with F1 and the last four with F2. Intervals from a paired circular block bootstrap of daily excess returns (21-day blocks, 5,000 draws).*

- **Over the full period none of the eight neighbours can be told apart from its reference.** Every 95% interval of the full-period Sharpe difference includes zero. The full-period Sharpe ratios run from 0.61 to 0.63 around F1's 0.62, and from 0.60 to 0.67 around F2's 0.64. Across the eight neighbours, the four periods and the three combined periods there are 56 comparisons, and the interval excludes zero in one: the 6-month average in 2015–2019, which is distinguishably worse than F2 (Sharpe difference −0.26, interval −0.52 to −0.06).
- **The volatility target and the fraction kept are risk dials.** A lower target or a smaller fraction gives less return and less drawdown, and a higher one gives more of both: the full-period maximum drawdown is 43.6% at a 12.5% target and 61.0% at 20%, and 44.5% when the switch keeps 75% against 28.7% when it keeps 25%. The Sharpe ratio hardly moves along either dial. These parameters set how much risk the account takes; the table gives no reason to prefer one setting on risk-adjusted return.
- **Every switch setting we ran had a smaller drawdown than F1, and every one held less.** All four switch neighbours have a smaller maximum drawdown than F1 over the full period (28.7% to 44.5% against 51.3%) and since 2015 (16.9% to 20.8% against 22.8%). They also hold less on average: 52% to 64% of the account in stocks over the full period, against 70% for F1.
- **Some neighbours have better point estimates, and we say so.** Both mid-month thresholds next to ours return 10.0% a year over the full period with a slightly smaller drawdown than F1. The 24-month average has a higher full-period return, Sharpe ratio and a lower drawdown than F2's one-year average (8.9% / 0.67 / 31.7% against 8.7% / 0.64 / 36.9%); since 2015 it is behind (14.2% / 0.96 against 15.6% / 1.03). None of these differences is distinguishable from zero, and we changed nothing.

Two parameters behave differently and we say so (both results are from our Round 6 report). The composite weights are flat on one side and steep on the other: in the in-sample period the result barely moves when dollar volume takes between one sixth and one half of the score, and falls when it takes two thirds. The number of holdings is not flat: 10 holdings had a higher in-sample Sharpe ratio than 15 (1.15 against 1.09) with a lower effective number of stocks (7.7 against 10.2). Our first protocol had set a floor of 15 holdings, and we stayed with 15.

### 7.3 How we tried to avoid fooling ourselves

1. **Rules before runs.** For each round we wrote a protocol listing the candidates, the decision rule and the wording of the possible conclusions, recorded its hash, and only then submitted backtests. Changes were appended as dated amendments that state what had already been seen.
2. **Parameters chosen on 2015–2019 only.** The period before 2015 was used to veto and to build intuition, and the period after 2019 was used to report. The exceptions are the volatility target (Section 7.1) and the credit-spread switch (Section 9).
3. **Every attempt logged.** Each version and period has a row in an attempts file with its backtest identifier, including the ones that failed.
4. **Fixed criteria.** From the middle of the final round every candidate was scored by the same five written criteria, computed by the same function.
5. **Plateaus, not peaks.** We never adopted the top-ranked configuration of a grid. Selecting dimension by dimension and looking for flat regions is the practical response to the high probability of backtest overfitting that a best-of-grid choice carries (Bailey, Borwein, López de Prado and Zhu, 2016; White, 2000; Hansen, 2005).
6. **An independent check.** A separate overfitting audit, run apart from the strategy work, examined each claim in five phases and returned one of three verdicts: holds, doubtful, or overfitted. Table 22 includes its verdicts on the switch, the doubtful ones as well as the one that holds.
7. **Differences must pass a statistical test.** Sharpe ratio differences are reported with 95% confidence intervals from a paired circular block bootstrap with 21-day blocks and 5,000 draws, a member of the family of block-bootstrap methods (Künsch, 1989; Politis and Romano, 1994; Ledoit and Wolf, 2008). When many versions were tried at once we looked at the best of the group as a whole (White, 2000; Romano and Wolf, 2005) and kept in mind that Sharpe ratios themselves are estimated with considerable error (Lo, 2002) and that multiple testing raises the bar for significance (Harvey, Liu and Zhu, 2016; Bailey and López de Prado, 2014).

**How many versions.** Before the final round we ran a grid of 19,520 configurations for the basic design and 1,620 for risk rules on our own research engine, and screened 18 factors (counts from the reports of Rounds 4 to 6). In the final round we tested more than 200 further versions on top of F1. One rule from all of that work was added to the strategy: the credit-spread switch.

### 7.4 Which claims survive

**Table 22. Claims and tests** (full period 2000–October 2026 unless stated)

| Claim | Sharpe difference [95% interval] | Reading |
|---|---|---|
| The volatility cap improves F1 | +0.20 [+0.04, +0.36] | Distinguishable. Drawdown smaller in all four periods |
| Quality improves on dollar volume alone (F1 vs V4.1) | +0.07 [−0.01, +0.15] | Same sign in all four periods; not distinguishable. Permutation test p = 0.06 in-sample |
| F1 beats SPY | +0.16 [−0.09, +0.41] | Not distinguishable |
| F1 beats SPY with the same volatility cap | +0.12 [−0.09, +0.33] | Not distinguishable |
| F1 beats 50 equally weighted stocks with the same cap | +0.13 [−0.07, +0.31] | Not distinguishable |
| The switch reduces drawdown (F2 vs F1) | — | Holds: smaller in all four periods (by 14.4, 1.3, 4.9 and 4.0 points) |
| The switch changes the Sharpe ratio (F2 vs F1) | +0.03 [−0.09, +0.14] | Not distinguishable; higher in two periods, lower in two |
| The switch's smaller drawdown is more than the effect of holding less | — | Doubtful: ahead of a constant fraction with the same average exposure on drawdown and Sharpe ratio together in two of four periods; since 2015 the two have the same drawdown (18.8% and 18.4%) |
| The timing of the switch carries information | — | Doubtful: against randomly shifted timings its Sharpe ratio ranks at the 85th to 88th percentile (95th required), and near the 60th once the choice among three switches is counted |
| The credit spread is the right indicator among the three we named | — | Doubtful: on 2000–2014 data our written rule selects a different switch; the choice used results from 2015 onward |

*Source: daily returns of QuantConnect backtests (projects 39984824 and 39995030, 25 to 27 November 2026); paired circular block bootstrap, authors' calculations (`tables/T11_sharpe_differences.md`). The rows marked Holds and Doubtful are verdicts of the overfitting audit described in Section 7.3.*

The table is short on confirmed claims, and we think that is the right outcome for 27 years of daily data on a concentrated portfolio. What we can say with confidence is that the volatility cap reduces drawdowns, and that F2's drawdowns were smaller than F1's in every period. Whether the switch does more than holding less is not established. The quality screen points the right way in every period, and that is not statistically established either. That F2 or F1 is better than the index in risk-adjusted terms is an estimate, not an established result.

---

## 8. What we tried and did not adopt

*Most of our ideas did not survive testing. Rules that try to recognise a falling market looked useful before 2015 and became a drag afterwards. We list them because they explain why F2 has so few rules.*

### 8.1 The list

Table 23 lists the versions that were run as full backtests on QuantConnect over all four periods, with F1 and F2 for reference.

**Table 23. Versions tested and not adopted** (annualised return / Sharpe ratio / maximum drawdown)

| Version | What it changes | Full period 2000–Oct 2026 | 2015–Oct 2026 |
|---|---|---|---|
| *F1 (reference)* | Dollar volume + quality, 15% volatility cap | 9.8% / 0.62 / 51.3% | 18.1% / 1.02 / 22.8% |
| *F2 (reference)* | F1 + credit-spread switch with halving | 8.7% / 0.64 / 36.9% | 15.6% / 1.03 / 18.8% |
| 40% sector cap | At most 6 of the 15 names from one sector | 9.7% / 0.62 / 50.4% | 17.9% / 1.01 / 23.5% |
| Trailing-twelve-month fundamentals | Quality measured on the last four quarters, not the latest annual report | 9.3% / 0.59 / 51.1% | 17.3% / 0.98 / 23.3% |
| Quality only | Dollar volume defines the pool but has no weight in the score | 10.3% / 0.66 / 45.1% | 16.7% / 0.95 / 21.5% |
| Quality only + halving | Quality-only selection with the credit-spread switch | 8.9% / 0.68 / 32.5% | 14.0% / 0.95 / 16.8% |
| Switch to quality while on | The switch changes the score, not the exposure | 10.3% / 0.65 / 48.1% | 18.6% / 1.05 / 24.8% |
| Switch to quality while on + halving | Both the score and the exposure change | 9.1% / 0.68 / 35.1% | 16.1% / 1.07 / 20.6% |
| 7.5% volatility target while on | While the switch is on the volatility target is lowered from 15% to 7.5%; the weights are not halved | 8.6% / 0.63 / 35.5% | 15.2% / 1.00 / 18.9% |
| Unemployment switch + trend exit | On when the unemployment rate is above its 12-month average; while on, holdings in a confirmed down-trend are sold | 9.6% / 0.66 / 40.1% | 15.7% / 0.92 / 22.8% |
| Sahm-rule switch + trend exit | Same, with the real-time Sahm indicator as the switch | 9.7% / 0.64 / 44.4% | 16.8% / 0.96 / 22.8% |
| F1 with trend-line protection | Exposure capped at 50% when SPY is in a confirmed down-trend; holdings in a down-trend are sold | 6.4% / 0.55 / 23.9% | 10.7% / 0.78 / 17.3% |
| Stock-level trend-line portfolio | Each stock is bought and sold on its own trend line | 3.5% / 0.30 / 38.0% | 8.3% / 0.67 / 17.9% |

*Source: QuantConnect backtests, authors' calculations (`tables/T9_tried_not_adopted.md`, Panel A). Four backtests per version, chained as in Table 8.*

Four readings of Table 23.

- **Nothing is distinguishably better than F2.** Five versions have a higher full-period Sharpe ratio than F2, by 0.01 to 0.03. Differences of this size are far inside the confidence intervals of Table 22; for the largest of them, switching to quality while on with halving, the interval against F2 is −0.04 to +0.11. Each of these versions also adds a choice that was made after seeing results.
- **Lowering the volatility target while the switch is on is the same trade as halving.** It gives 8.6% a year, a Sharpe ratio of 0.63 and a maximum drawdown of 35.5%, against 8.7%, 0.64 and 36.9% for F2. It is another way of holding less while the switch is on, and halving is the simpler rule to state.
- **Versions that lean on quality alone lose ground after 2015.** Quality-only selection has the highest full-period return in the table and a lower Sharpe ratio than F1 since 2015 (0.95 against 1.02). Dollar volume is what connects the strategy to the leaders of the last decade.
- **Trend lines reduce drawdown at a high price.** F1 with trend-line protection has the smallest full-period drawdown in the table, 23.9%, and earns 6.4% a year against 8.7% for F2.

Diversification rules inside the basket (tighter name caps, more holdings) are covered in Section 5.6.

### 8.2 Market-level exposure rules, simulated locally

After settling on the credit-spread switch we asked whether a more elaborate exposure rule would do better. We specified 38 rules that vary the exposure with the size of the credit spread, the trend of SPY, the distance from a recent high, a count of several warning signals, or a rolling estimate of the best fraction to hold.

These 38 rules were **not** run as QuantConnect backtests. They were simulated on our own computer by applying each rule's daily exposure multiplier to the daily returns of the native F1 backtest. The method is close to exact for rules of this type: applied to the halving rule itself, it gives 8.7% / 0.643 / 37.0% over the full period, against 8.7% / 0.644 / 36.9% for the native F2 backtest. Twelve further versions were later run both ways (the constant fractions of Section 5.3, the neighbours of Table 21 and the 7.5% volatility target of Table 23). Over every period, the simulated figure differed from the QuantConnect figure by at most 0.34 percentage points in return, 0.035 in Sharpe ratio and 0.68 percentage points in maximum drawdown. Table 24 summarises the results, and Figure 6 plots these rules next to the native versions with a different marker.

**Table 24. Market-level exposure rules simulated locally (not QuantConnect backtests): range across rules**

| Rules | Full period: annualised return | Sharpe | Max drawdown | Sharpe minus F2 | Distinguishable from F2 | 2015–Oct 2026: Sharpe minus F2 | Distinguishable from F2 |
|---|---|---|---|---|---|---|---|
| Exposure-multiplier rules (29) | 6.7% to 9.9% | 0.50 to 0.67 | 27.2% to 45.6% | −0.15 to +0.03 | 0 higher, 2 lower | −0.17 to 0.00 | 0 higher, 2 lower |
| Volatility-target rules (9) | 5.8% to 10.2% | 0.59 to 0.68 | 24.9% to 44.5% | −0.06 to +0.03 | 0 higher, 0 lower | −0.18 to −0.01 | 0 higher, 1 lower |
| All 38 rules | 5.8% to 10.2% | 0.50 to 0.68 | 24.9% to 45.6% | −0.15 to +0.03 | 0 higher, 2 lower | −0.18 to 0.00 | 0 higher, 3 lower |

*Source: local simulation on the daily returns of the native F1 backtest, authors' calculations (`tables/T9_tried_not_adopted.md`, Panel B). "Distinguishable" counts the rules whose 95% interval for the Sharpe difference against native F2 excludes zero.*

No rule is distinguishably better than F2, over the full period or since 2015. Nine have a higher full-period point estimate, by at most 0.03, and since 2015 only one does. The rules that estimate the fraction to hold from past data followed the last crisis most closely. We kept the simplest one.

### 8.3 The trend-line system on individual stocks

Before the credit-spread switch we spent several weeks on a different idea. We wanted to predict whether each stock was in an up-trend or a down-trend, using a fast and a slow moving average of its price, and to hold a stock only while its trend was up. The system produced sensible-looking charts and, in backtests, smaller drawdowns.

It did not produce better returns, and when we measured the premise directly it did not hold. Whether a stock rose over the past few days tells us very little about whether it will rise next:

- In 2015–2019, across the stocks in our monthly top-50 pool, the probability that a stock rises tomorrow is 52.0%. After a day on which it rose, the probability is 50.8%. The difference is small and its sign is the opposite of what a trend rule needs.
- Stocks classified as "up-trend" by the two lines did not outperform stocks classified as "down-trend" over the following 20 days. Relative to the pool average the difference was −0.09 percentage points, with a t-statistic of −0.4.

*Source: QuantConnect measurement job specified before it was run (project 39938649, 24 November 2026), authors' calculations (`tables/T15_trend_line_check.md`).*

The lines describe the past accurately, since a stock in the up state has risen over the previous two to three months, but in this pool we found no sign that this horizon predicts the next month. The drawdown reduction we had seen came from holding less, which the volatility cap already does more simply. We stopped work on trend lines for individual stocks.

### 8.4 What the failures have in common

Rules that try to recognise a decline and step aside (trend lines on stocks, trend lines as a protection layer, the unemployment and Sahm-rule switches) share a profile. They help in 2000–2014, a period with two long bear markets, and they cost return in 2015–2026, when most declines were short (late 2018, early 2020) and the longest, in 2022, lasted about a year. The unemployment switch is the clearest case: its full-period Sharpe ratio is above F1's (0.66 against 0.62) and its Sharpe ratio since 2015 is below (0.92 against 1.02). A rule chosen on the first period did not hold up in the second. The credit-spread switch is not exempt from this problem: of the three macro switches it is the one whose results after 2015 looked acceptable, and we chose it after seeing them (Section 9). That is why we present it as insurance whose past cost we report and not as a signal, and why Section 5.3 compares it with simply holding less.

---

## 9. Limitations

1. **Little is statistically established.** Of the claims in Table 22, only the effect of the volatility cap is distinguishable from noise over the full period. The Sharpe ratio differences between F1 and SPY, and between F2 and F1, have confidence intervals that include zero.
2. **The excess return depends on a few stocks and a few years.** Concentration is far above the index (Section 5.6), and five of 27 years account for more than all of F1's cumulative excess over SPY.
3. **A long bear market is reduced, not solved.** In 2000–2009 the maximum drawdown is 51.3% for F1 and 36.9% for F2, and F2 took more than seven years to recover.
4. **The credit-spread switch was chosen after seeing results.** Our written procedure selected a different rule, a switch based on the unemployment rate, using 2000–2014 data. That rule did not hold up after 2015. We then turned to the credit-spread switch, having seen its results for 2015 onward. Its settings (one year, month-end, 50%) were fixed before any backtest and never tuned, but no period in our data is a clean test of it. Its record should be read as a description of how such a rule would have behaved, not as evidence that it will repeat.
5. **The period after 2019 is not fully out of sample for F1 either.** The dollar-volume version had been examined on that period in an earlier round. Only the quality factors and the composite weights met those data for the first time.
6. **The data before August 2009 are a proxy.** There is no constituent history for that period, so the universe is the 500 most traded stocks, and idle cash earns nothing before May 2007.
7. **Fundamental data are revised.** Repeating a backtest on a later date can change a holding in a few months, and yearly figures can move by one to two points (F1's 2008 return was −24.7% in a mid-November run and −22.5% in the runs used here). Before 2013 some filing dates in the data are nominal (period end plus 45 days). In a check of 40 statements against SEC filings, 36 carried the same date, two were later in our data and two were earlier, by 22 and 39 days.
8. **The cost model is simple.** A flat 10 basis points per side, no market-impact model, and no simulation of the closing auction.
9. **Six-month windows are short.** Each course window contains at most one market episode, and in two of the four non-stress windows (OOS A and OOS C) the switch never turned on, so those windows cannot tell F2 from F1.
10. **The concentration scenario is arithmetic, not a stress backtest.**

---

## 10. Conclusion

We started from one observation, that capital and attention in the U.S. market concentrate in a small group of heavily traded leaders, and built a strategy in three steps. Dollar volume finds the leaders. Two accounting measures of quality decide which of them to hold. Two exposure rules, a volatility cap and a credit-spread switch, decide how much to hold.

On the course's six windows the resulting strategy, F2, returns more than SPY in four of six, passes 10 of the 16 guideline items and passes both stress tests. Over 2000–2026 it earns 8.7% a year with a maximum drawdown of 36.9%, against 8.2% and 55.2% for SPY; since 2015 it earns 15.6% a year with a maximum drawdown of 18.8%, against 13.5% and 33.7%.

The three steps do not rest on equally strong evidence. The volatility cap is the part we can defend statistically. The quality screen is supported by theory and by an effect in our data that is small, has the same sign in every period and is not statistically established. The credit-spread switch is insurance that we chose to buy: it has cost about 1.1 percentage points of return a year over the full period and 2.5 points a year since 2015, it has reduced the loss in every bear-market year in the sample, and the largest part of its drawdown protection comes from one episode, 2000–2002. We chose it after seeing results for 2015 onward, so its record describes the past and is not an out-of-sample test.

If we had more time, the most valuable next step would not be another rule. It would be more history for the rules we have, in other markets and in periods before 2000, because the question this report leaves open is not whether F2 is well specified but whether 27 years are enough to judge it.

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
- Bailey, D. H., & López de Prado, M. (2014). The deflated Sharpe ratio: correcting for selection bias, backtest overfitting, and non-normality. *The Journal of Portfolio Management*, 40(5), 94–107. https://doi.org/10.3905/jpm.2014.40.5.094
- Bailey, D., Borwein, J., López de Prado, M., & Zhu, Q. J. (2016). The probability of backtest overfitting. *The Journal of Computational Finance*. https://doi.org/10.21314/JCF.2016.322
- Barber, B. M., & Odean, T. (2008). All that glitters: the effect of attention and news on the buying behavior of individual and institutional investors. *Review of Financial Studies*, 21(2), 785–818. https://doi.org/10.1093/rfs/hhm079
- Barroso, P., & Santa-Clara, P. (2015). Momentum has its moments. *Journal of Financial Economics*, 116(1), 111–120. https://doi.org/10.1016/j.jfineco.2014.11.010
- Bender, J., & Wang, T. (2016). Can the whole be more than the sum of the parts? Bottom-up versus top-down multifactor portfolio construction. *The Journal of Portfolio Management*, 42(5), 39–50. https://doi.org/10.3905/jpm.2016.42.5.039
- Bessembinder, H. (2018). Do stocks outperform Treasury bills? *Journal of Financial Economics*, 129(3), 440–457. https://doi.org/10.1016/j.jfineco.2018.06.004
- Brennan, M. J., Chordia, T., & Subrahmanyam, A. (1998). Alternative factor specifications, security characteristics, and the cross-section of expected stock returns. *Journal of Financial Economics*, 49(3), 345–373. https://doi.org/10.1016/S0304-405X(98)00028-2
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). On the performance of volatility-managed portfolios. *Journal of Financial Economics*, 138(1), 95–117. https://doi.org/10.1016/j.jfineco.2020.04.015
- Chen, N.-F., Roll, R., & Ross, S. A. (1986). Economic forces and the stock market. *The Journal of Business*, 59(3), 383–403. https://doi.org/10.1086/296344
- Collin-Dufresne, P., Goldstein, R. S., & Martin, J. S. (2001). The determinants of credit spread changes. *The Journal of Finance*, 56(6), 2177–2207. https://doi.org/10.1111/0022-1082.00402
- Daniel, K., & Moskowitz, T. J. (2016). Momentum crashes. *Journal of Financial Economics*, 122(2), 221–247. https://doi.org/10.1016/j.jfineco.2015.12.002
- Engle, R. F. (1982). Autoregressive conditional heteroscedasticity with estimates of the variance of United Kingdom inflation. *Econometrica*, 50(4), 987–1007. https://doi.org/10.2307/1912773
- Estrella, A., & Mishkin, F. S. (1998). Predicting U.S. recessions: financial variables as leading indicators. *Review of Economics and Statistics*, 80(1), 45–61. https://doi.org/10.1162/003465398557320
- Faber, M. T. (2007). A quantitative approach to tactical asset allocation. *The Journal of Wealth Management*, 9(4), 69–79. https://doi.org/10.3905/jwm.2007.674809
- Fama, E. F., & French, K. R. (1989). Business conditions and expected returns on stocks and bonds. *Journal of Financial Economics*, 25(1), 23–49. https://doi.org/10.1016/0304-405X(89)90095-0
- Fama, E. F., & French, K. R. (2015). A five-factor asset pricing model. *Journal of Financial Economics*, 116(1), 1–22. https://doi.org/10.1016/j.jfineco.2014.10.010
- Faust, J., Gilchrist, S., Wright, J. H., & Zakrajšek, E. (2013). Credit spreads as predictors of real-time economic activity: a Bayesian model-averaging approach. *Review of Economics and Statistics*, 95(5), 1501–1519. https://doi.org/10.1162/REST_a_00376
- Fitzgibbons, S., Friedman, J., Pomorski, L., & Serban, L. (2017). Long-only style investing: don't just mix, integrate. *The Journal of Investing*, 26(4), 153–164. https://doi.org/10.3905/joi.2017.26.4.153
- French, K. R., Schwert, G. W., & Stambaugh, R. F. (1987). Expected stock returns and volatility. *Journal of Financial Economics*, 19(1), 3–29. https://doi.org/10.1016/0304-405X(87)90026-2
- Gervais, S., Kaniel, R., & Mingelgrin, D. H. (2001). The high-volume return premium. *The Journal of Finance*, 56(3), 877–919. https://doi.org/10.1111/0022-1082.00349
- Gilchrist, S., & Zakrajšek, E. (2012). Credit spreads and business cycle fluctuations. *American Economic Review*, 102(4), 1692–1720. https://doi.org/10.1257/aer.102.4.1692
- Hansen, P. R. (2005). A test for superior predictive ability. *Journal of Business & Economic Statistics*, 23(4), 365–380. https://doi.org/10.1198/073500105000000063
- Harvey, C. R., Liu, Y., & Zhu, H. (2016). … and the cross-section of expected returns. *Review of Financial Studies*, 29(1), 5–68. https://doi.org/10.1093/rfs/hhv059
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & Van Hemert, O. (2018). The impact of volatility targeting. *The Journal of Portfolio Management*, 45(1), 14–33. https://doi.org/10.3905/jpm.2018.45.1.014
- Hou, K., Xue, C., & Zhang, L. (2020). Replicating anomalies. *The Review of Financial Studies*, 33(5), 2019–2133. https://doi.org/10.1093/rfs/hhy131
- Kaminski, K. M., & Lo, A. W. (2014). When do stop-loss rules stop losses? *Journal of Financial Markets*, 18, 234–254. https://doi.org/10.1016/j.finmar.2013.07.001
- Keim, D. B., & Stambaugh, R. F. (1986). Predicting returns in the stock and bond markets. *Journal of Financial Economics*, 17(2), 357–390. https://doi.org/10.1016/0304-405X(86)90070-X
- Krishnamurthy, A., & Vissing-Jorgensen, A. (2012). The aggregate demand for Treasury debt. *Journal of Political Economy*, 120(2), 233–267. https://doi.org/10.1086/666526
- Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *The Annals of Statistics*, 17(3), 1217–1241. https://doi.org/10.1214/aos/1176347265
- Ledoit, O., & Wolf, M. (2008). Robust performance hypothesis testing with the Sharpe ratio. *Journal of Empirical Finance*, 15(5), 850–859. https://doi.org/10.1016/j.jempfin.2008.03.002
- Lee, C. M. C., & Swaminathan, B. (2000). Price momentum and trading volume. *The Journal of Finance*, 55(5), 2017–2069. https://doi.org/10.1111/0022-1082.00280
- Liu, F., Tang, X., & Zhou, G. (2019). Volatility-managed portfolio: does it really work? *The Journal of Portfolio Management*, 46(1), 38–51. https://doi.org/10.3905/jpm.2019.1.107
- Lo, A. W. (2002). The statistics of Sharpe ratios. *Financial Analysts Journal*, 58(4), 36–52. https://doi.org/10.2469/faj.v58.n4.2453
- López-Salido, D., Stein, J. C., & Zakrajšek, E. (2017). Credit-market sentiment and the business cycle. *The Quarterly Journal of Economics*, 132(3), 1373–1426. https://doi.org/10.1093/qje/qjx014
- McLean, R. D., & Pontiff, J. (2016). Does academic research destroy stock return predictability? *The Journal of Finance*, 71(1), 5–32. https://doi.org/10.1111/jofi.12365
- Moreira, A., & Muir, T. (2017). Volatility-managed portfolios. *The Journal of Finance*, 72(4), 1611–1644. https://doi.org/10.1111/jofi.12513
- Novy-Marx, R. (2013). The other side of value: the gross profitability premium. *Journal of Financial Economics*, 108(1), 1–28. https://doi.org/10.1016/j.jfineco.2013.01.003
- Novy-Marx, R., & Velikov, M. (2016). A taxonomy of anomalies and their trading costs. *Review of Financial Studies*, 29(1), 104–147. https://doi.org/10.1093/rfs/hhv063
- Philippon, T. (2009). The bond market's q. *Quarterly Journal of Economics*, 124(3), 1011–1056. https://doi.org/10.1162/qjec.2009.124.3.1011
- Politis, D. N., & Romano, J. P. (1994). The stationary bootstrap. *Journal of the American Statistical Association*, 89(428), 1303–1313. https://doi.org/10.1080/01621459.1994.10476870
- Romano, J. P., & Wolf, M. (2005). Stepwise multiple testing as formalized data snooping. *Econometrica*, 73(4), 1237–1282. https://doi.org/10.1111/j.1468-0262.2005.00615.x
- Sloan, R. G. (1996). Do stock prices fully reflect information in accruals and cash flows about future earnings? *The Accounting Review*, 71(3), 289–315. https://doi.org/10.2308/tar-9608042309
- Stock, J. H., & Watson, M. W. (2003). Forecasting output and inflation: the role of asset prices. *Journal of Economic Literature*, 41(3), 788–829. https://doi.org/10.1257/jel.41.3.788
- Welch, I., & Goyal, A. (2008). A comprehensive look at the empirical performance of equity premium prediction. *Review of Financial Studies*, 21(4), 1455–1508. https://doi.org/10.1093/rfs/hhm014
- White, H. (2000). A reality check for data snooping. *Econometrica*, 68(5), 1097–1126. https://doi.org/10.1111/1468-0262.00152

---

## Appendix A. Full rule specification

**A.1 Monthly selection (first trading day of each month, 10:00 a.m., data to the prior close)**

1. Universe: S&P 500 constituents; for dual-class issuers keep the class with the higher dollar volume. (Before August 2009: the 500 U.S. stocks with the highest 63-day dollar volume, price above $5, fundamentals available.)
2. Pool: top 50 by 63-day average dollar volume.
3. Ranks within the pool, each scaled to [0, 1]: dollar volume; gross profit ÷ total assets; minus accruals, where accruals = (net income − operating cash flow) ÷ average total assets. Annual report data, used after the filing date. Missing value = 0.5.
4. Composite = 0.50 × dollar volume rank + 0.25 × gross profitability rank + 0.25 × low-accruals rank.
5. Keep current holdings with composite rank ≤ 30. Fill to 15 names with the highest-ranked stocks not held.
6. Weights proportional to dollar volume; cap 20%, excess redistributed pro rata.

**A.2 Volatility cap (every trading day, 10:00 a.m.)**

1. Compute the daily returns of the current basket at its monthly weights over the last 21 trading days; annualise the standard deviation with √252.
2. Target exposure = min(1, 0.15 ÷ volatility).
3. On the first trading day of the month, set exposure to the target. On other days, change exposure only if the target differs from the exposure last set by more than 0.10.
4. Scale all stock weights by the exposure; hold the remainder in BIL, less 1% cash.

**A.3 Credit-spread switch (last trading day of each month)**

1. Take the most recent BAA10Y observation dated before the decision day and the mean of all observations in the 365 days before it.
2. If the latest value is above the mean, the switch is on for the next month; otherwise it is off.
3. From the first trading day of the next month, multiply every stock weight by 0.5 if the switch is on and by 1 if it is off. The change is traded with the monthly rebalance.

**A.4 Execution and costs**

Orders are market-on-close on the decision day. Every fill is charged 10 basis points of traded value. No leverage, no short positions. Starting capital $10 million.

## Appendix B. Parameter list

| # | Parameter | Value |
|---|---|---|
| 1 | Universe | S&P 500, point in time (proxy before August 2009) |
| 2 | Dollar-volume window | 63 trading days |
| 3 | Candidate pool | 50 stocks |
| 4 | Quality measures | Gross profit ÷ total assets; low accruals (annual reports) |
| 5 | Composite weights | 0.50 / 0.25 / 0.25 |
| 6 | Number of holdings | 15 |
| 7 | Buffer | Sell below composite rank 30 |
| 8 | Weighting | Proportional to dollar volume |
| 9 | Name cap | 20% |
| 10 | Volatility target | 15% annualised |
| 11 | Volatility window | 21 trading days |
| 12 | Mid-month threshold | 0.10 of exposure |
| 13 | Rebalancing | Monthly; signal at month-end, trade at the next day's close |
| 14 | Trading cost | 10 basis points per side |
| 15 | Switch indicator | BAA10Y (Moody's Baa yield minus 10-year Treasury yield) |
| 16 | Switch window | Mean over the previous 365 days |
| 17 | Switch decision | Last trading day of the month; effective the next trading day |
| 18 | Reduction while on | Weights × 0.5 |

## Appendix C. Calendar-year returns, 2000–2026

| Year | SPY | F1 | F2 | F2 minus F1 (pp) | Max drawdown in year: SPY / F1 / F2 | Switch on (share of days) |
|---|---|---|---|---|---|---|
| 2000 | −9.0% | −25.1% | −14.9% | +10.2 | 16.7% / 27.1% / 16.9% | 75% |
| 2001 | −12.0% | −17.8% | −10.2% | +7.6 | 29.0% / 28.8% / 16.5% | 83% |
| 2002 | −22.0% | −14.2% | −13.1% | +1.1 | 33.0% / 22.5% / 18.5% | 67% |
| 2003 | +28.1% | +28.0% | +28.7% | +0.6 | 13.8% / 7.5% / 5.0% | 8% |
| 2004 | +11.0% | −4.9% | −4.9% | +0.0 | 7.5% / 17.9% / 17.9% | 0% |
| 2005 | +4.7% | +3.6% | +0.8% | −2.8 | 6.9% / 10.8% / 10.8% | 25% |
| 2006 | +15.7% | +14.3% | +14.2% | −0.1 | 7.5% / 15.3% / 11.9% | 16% |
| 2007 | +5.4% | +29.6% | +15.3% | −14.3 | 10.0% / 9.0% / 8.0% | 59% |
| 2008 | −36.8% | −22.5% | −10.8% | +11.7 | 47.3% / 24.7% / 12.2% | 100% |
| 2009 | +26.2% | +22.8% | +15.9% | −6.9 | 27.1% / 7.6% / 7.0% | 40% |
| 2010 | +15.1% | +14.1% | +5.0% | −9.0 | 15.7% / 14.4% / 13.9% | 51% |
| 2011 | +1.9% | −6.2% | −6.9% | −0.6 | 18.7% / 16.4% / 14.8% | 33% |
| 2012 | +16.1% | +21.2% | +10.1% | −11.0 | 9.7% / 13.5% / 10.7% | 68% |
| 2013 | +32.2% | +25.9% | +25.9% | +0.0 | 5.6% / 6.5% / 6.5% | 0% |
| 2014 | +13.5% | +11.0% | +10.6% | −0.4 | 7.3% / 7.2% / 7.2% | 16% |
| 2015 | +1.3% | +9.2% | +4.7% | −4.5 | 11.9% / 13.6% / 6.9% | 100% |
| 2016 | +12.0% | +12.2% | +12.7% | +0.5 | 10.2% / 7.9% / 6.7% | 33% |
| 2017 | +21.7% | +38.8% | +38.8% | −0.0 | 2.6% / 3.9% / 3.9% | 0% |
| 2018 | −4.6% | −1.9% | +1.2% | +3.1 | 19.3% / 19.0% / 14.1% | 32% |
| 2019 | +31.2% | +30.7% | +23.3% | −7.4 | 6.6% / 12.3% / 7.4% | 66% |
| 2020 | +18.3% | +20.1% | +14.7% | −5.4 | 33.7% / 14.8% / 11.7% | 68% |
| 2021 | +28.7% | +28.1% | +28.1% | −0.0 | 5.1% / 9.8% / 9.8% | 0% |
| 2022 | −18.2% | −19.4% | −15.2% | +4.2 | 24.5% / 22.3% / 18.3% | 76% |
| 2023 | +26.2% | +48.6% | +45.3% | −3.3 | 10.0% / 10.0% / 10.0% | 16% |
| 2024 | +24.9% | +40.1% | +36.3% | −3.7 | 8.4% / 10.8% / 9.7% | 26% |
| 2025 | +17.7% | +18.5% | +4.0% | −14.4 | 18.8% / 14.1% / 12.2% | 68% |
| 2026 | +11.7% | +7.2% | +5.6% | −1.6 | 8.9% / 11.8% / 8.2% | 30% |

*Source: QuantConnect backtests, authors' calculations (`tables/T4_bear_years.csv`). 2026 runs to October 30. 2009 joins two backtests on August 3.*

## Appendix D. Backtests behind the tables

| Label | QuantConnect project | Backtests (window: first 8 characters of the id) | LEAN version | Run date | Source table file |
|---|---|---|---|---|---|
| F1x | 39995030 | IS `d860a133`; oosA `38214469`; oosB `00aa62e2`; oosC `45d54cae`; covid `a091bf7e`; lday `37866cad` | 2.5.0.0.18290 | 2026-11-29 | T1, T5 |
| F2x | 39995030 | IS `70e22c91`; oosA `cf06f9aa`; oosB `b2beff06`; oosC `b698db94`; covid `571dc1ca`; lday `4d4a4ef0` | 2.5.0.0.18290 | 2026-11-29 | T1, T5 |
| CR12H | 39995030 | S `f20bab1c`; pre `af47ddc1`; IS `cfb02c4f`; fwd `cfba6d18` | 2.5.0.0.18286, 2.5.0.0.18288 | 2026-11-25 to 2026-11-27 | T2, T3, T4, T5, T6, T8, T9 |
| F1c | 39995030 | S `5ef5b941`; pre `06e06762`; IS `06ed3576`; fwd `85cf4675` | 2.5.0.0.18288 | 2026-11-27 | T2, T3, T4, T5, T6, T8, T9 |
| F1N | 39984824 | S `751554b9`; pre `5cde1438`; IS `121d2e96`; fwd `f482020b` | 2.5.0.0.18286 | 2026-11-25 | T3 |
| V41 | 39984824 | S `f82ca26e`; pre `073ad547`; IS `bf171554`; fwd `304b39a6` | 2.5.0.0.18286 | 2026-11-25 | T3 |
| FX50 | 39995030 | S `199df9c7`; pre `5b31ce42`; IS `da7ed360`; fwd `3748b44b`; oosA `5d631efb`; oosB `9c83e396`; oosC `30d5d0d3`; covid `72eb1369`; lday `a1753ff4` | 2.5.0.0.18290 | 2026-11-29 | T5 |
| FX70 | 39995030 | S `30105596`; pre `f05b7682`; IS `31d718c8`; fwd `ee3c28cd`; oosA `46b22fdc`; oosB `6fbc89b2`; oosC `206ab311`; covid `bc612db5`; lday `9d1c415b` | 2.5.0.0.18290 | 2026-11-29 | T5 |
| FX80 | 39995030 | S `8ee0e15c`; pre `cbf5c609`; IS `03925d70`; fwd `8123669f`; oosA `78c487af`; oosB `c62937c5`; oosC `dba32665`; covid `1b7640a0`; lday `c5e9ed0f` | 2.5.0.0.18290 | 2026-11-29 | T5 |
| B8 | 40066274 | IS `577cae75`; fwd `a213460e` | 2.5.0.0.18288 | 2026-11-27 | T7, T8 |
| TC20 | 40066274 | IS `3be1909a`; fwd `aa866d65` | 2.5.0.0.18288 | 2026-11-27 | T7 |
| TC30 | 40066274 | IS `0a470e1e`; fwd `32a0eaae` | 2.5.0.0.18288 | 2026-11-27 | T7 |
| BD05 | 39995030 | S `83351755`; pre `46511205`; IS `377e11df`; fwd `a34e8566` | 2.5.0.0.18290 | 2026-11-29 | T8 |
| BD20 | 39995030 | S `58195e9c`; pre `65a0972e`; IS `4424e0f4`; fwd `c51a5ca9` | 2.5.0.0.18290 | 2026-11-29 | T8 |
| CP10 | 40066274 | IS `679a76f6`; fwd `c0fd0937` | 2.5.0.0.18288 | 2026-11-27 | T8 |
| CP15 | 40066274 | IS `6e659ad2`; fwd `e0ee9c74` | 2.5.0.0.18288 | 2026-11-27 | T8 |
| CR24 | 39995030 | S `fa43eba4`; pre `b347b0a3`; IS `0b09762f`; fwd `fe55d5f6` | 2.5.0.0.18290 | 2026-11-29 | T8 |
| CR6 | 39995030 | S `8ec359cc`; pre `c8f060f7`; IS `9fff837f`; fwd `2ddbddb7` | 2.5.0.0.18290 | 2026-11-29 | T8 |
| K25 | 39995030 | S `50504271`; pre `8ea1046d`; IS `25e0a0bd`; fwd `b14fccd3` | 2.5.0.0.18290 | 2026-11-29 | T8 |
| K75 | 39995030 | S `9601d90f`; pre `f790e78e`; IS `6c20604e`; fwd `6c73a604` | 2.5.0.0.18290 | 2026-11-29 | T8 |
| NB20 | 39995030 | S `435b0cb5`; pre `bc02bd70`; IS `13af17c0`; fwd `837b59a2` | 2.5.0.0.18288 | 2026-11-27 | T8 |
| NB45 | 39995030 | S `d7f4189c`; pre `2c233d63`; IS `19420243`; fwd `6d5af38f` | 2.5.0.0.18288 | 2026-11-27 | T8 |
| ND126 | 39995030 | S `cd55bbbe`; pre `c561c76b`; IS `047986f8`; fwd `15d672d1` | 2.5.0.0.18288 | 2026-11-27 | T8 |
| ND42 | 39995030 | S `e66759ff`; pre `c85bf550`; IS `7483e099`; fwd `b5e0c9a7` | 2.5.0.0.18288 | 2026-11-27 | T8 |
| NP40 | 39995030 | S `87cf4fc8`; pre `309905c6`; IS `64229580`; fwd `7f23f3db` | 2.5.0.0.18288 | 2026-11-27 | T8 |
| NP75 | 39995030 | S `7d2c6455`; pre `9cc66220`; IS `0f5d6b0c`; fwd `c9e28429` | 2.5.0.0.18288 | 2026-11-27 | T8 |
| VT125 | 39995030 | S `f1cc58ee`; pre `69f11ba7`; IS `7b979080`; fwd `cf335aed` | 2.5.0.0.18290 | 2026-11-29 | T8 |
| VT20 | 39995030 | S `d9f82153`; pre `91699303`; IS `229bb48f`; fwd `b9980e6a` | 2.5.0.0.18290 | 2026-11-29 | T8 |
| B40 | 39984824 | S `92ab9dee`; pre `44e2d98f`; IS `40db846f`; fwd `87493212` | 2.5.0.0.18286 | 2026-11-25 | T9 |
| CR12V | 39995030 | S `c0fc10d2`; pre `998f86cc`; IS `31043d6d`; fwd `24fc7a09` | 2.5.0.0.18288, 2.5.0.0.18290 | 2026-11-27 to 2026-11-29 | T9 |
| P4-I17half (fill A) | 39549449 | S `60aecd68`; pre `2aee3bff`; IS `a26e5505`; fwd `b86bc395` | — | — | T9 |
| QA | 39995030 | S `6b2afe5f`; pre `05088613`; IS `dcabe4e5`; fwd `30e6f420` | 2.5.0.0.18288 | 2026-11-27 | T9 |
| QAH | 39995030 | S `13f7a39f`; pre `0d77049a`; IS `43908d3c`; fwd `67c15ac8` | 2.5.0.0.18288 | 2026-11-27 | T9 |
| SAHML | 39995030 | S `69fa7624`; pre `2461f41c`; IS `f415c2d1`; fwd `8b4d8ec8` | 2.5.0.0.18286, 2.5.0.0.18288 | 2026-11-25 to 2026-11-26 | T9 |
| SQ | 39995030 | S `a83a33d0`; pre `aa257a0e`; IS `e817249a`; fwd `aeb95fed` | 2.5.0.0.18288 | 2026-11-27 | T9 |
| SQH | 39995030 | S `b78e4237`; pre `55c83f4e`; IS `418d77db`; fwd `132ef6a0` | 2.5.0.0.18288 | 2026-11-27 | T9 |
| TTM | 39994735 | S `94167750`; pre `44bb982a`; IS `a3a26b53`; fwd `4119373b` | 2.5.0.0.18286 | 2026-11-25 | T9 |
| U12L | 39995030 | S `712ea32e`; pre `37bf7e06`; IS `26b8edcc`; fwd `eece22d3` | 2.5.0.0.18286 | 2026-11-25 | T9 |
| V2-2M (fill A) | 39944083 | S `cc252eb9`; pre `7b4171a6`; IS `35f5d871`; fwd `41f9126c` | — | — | T9 |

*Source: `tables/native_runs_used.csv`. Labels: F1c = F1 and CR12H = F2 on the long periods; F1x and F2x = F1 and F2 on the six course windows; FX80, FX70, FX50 = F1 held at 80%, 70% and 50%; V41 = V4.1; F1N = F1 without the volatility cap; B8, TC20, TC30 = F1 at 10, 20 and 30 basis points; B40 = 40% sector cap; TTM = trailing-twelve-month fundamentals; QA = quality only; QAH = quality only + halving; SQ, SQH = switch to quality while on, without and with halving; U12L, SAHML = unemployment and Sahm-rule switches with trend exit; V2-2M = F1 with trend-line protection; P4-I17half = stock-level trend-line portfolio; CR12V = 7.5% volatility target while the switch is on. Parameter neighbours: NP40, NP75 = pool of 40 and 75; NB20, NB45 = buffer at rank 20 and 45; ND42, ND126 = dollar-volume window of 42 and 126 days; CP15, CP10 = name cap of 15% and 10%; VT125, VT20 = volatility target of 12.5% and 20%; BD05, BD20 = mid-month threshold of 0.05 and 0.20; K75, K25 = 75% and 25% kept while the switch is on; CR6, CR24 = 6-month and 24-month average for the switch. Windows: S = 2000–2009; pre = August 2009–2014; IS = 2015–2019; fwd = 2020–October 2026; oosA, oosB, oosC, covid, lday = course windows. A dash means the field is not recorded in the file.*

## Appendix E. Definitions

- **Period return**: total return over the window, from daily closing equity.
- **Annualised return**: (1 + period return)^(252 ÷ trading days) − 1.
- **Sharpe ratio**: annualised mean divided by annualised standard deviation of daily returns in excess of the daily return of BIL (zero before BIL's first trading day, May 30, 2007).
- **Maximum drawdown**: largest decline from a running peak of daily equity, the starting value included.
- **Drawdown duration**: longest run of consecutive trading days below a previous peak, divided by 21, in months.
- **Daily volatility**: standard deviation of daily returns.
- **1-day VaR**: the loss exceeded on 5% (or 1%) of trading days in the period, from the empirical distribution.
- **Hit ratio**: share of months with a positive return.
- **Information coefficient (IC)**: cross-sectional rank correlation between a signal and the next month's return.
- **SPY**: buy-and-hold of the SPDR S&P 500 ETF on adjusted closes over the same trading days, without costs.
