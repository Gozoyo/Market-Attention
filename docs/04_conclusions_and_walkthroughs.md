# Conclusions and Walkthroughs

## Conclusions First

**No strategy meets all three of these at once: low turnover, beating SPY after costs, and an acceptable drawdown.**

| | Low turnover | Beats SPY after costs | Acceptable drawdown | Where it falls short |
|---|---|---|---|---|
| Sector 10-month moving average (ETF) | Yes: annual trading 3–4 times, median holding 125 days | Since 2005 yes (Sharpe 0.75 vs 0.64 at 25bp); since 2015 no | Yes: max drawdown 15–18% | Low return: annualized 7.3% since 2015, SPY 13.7%; and it trades only sector ETFs, with no stock selection |
| 52-week high (6 overlapping batches) | Yes: 2.5 times, median holding 252 days | Close: since 2005 Sharpe 0.63 vs 0.64; since 2015 0.70 vs 0.82 | No: max drawdown 49% | Holds about 310 stocks on average, essentially close to "an index with the laggards removed" |
| Residual momentum + conditional buffer (Round 2) | Medium: 5.1–5.3 times, median holding 82 days | No: since 2005 Sharpe 0.60 vs 0.64; since 2015 0.73 vs 0.82 | No: max drawdown 53% | Stock selection is indeed better than 12-1 momentum, but there is no portfolio-level risk control |

The course guidelines require max drawdown < 10% and Sharpe ≥ 1 in all windows. None of the 22 public configurations or 8 buffer versions reaches this. Long-only individual-stock momentum portfolios all fell around 35% during COVID. Stock-selection rules alone cannot solve this. A risk switch must be added at the portfolio level.

**Three directions worth continuing, in priority order:**
1. Use "residual momentum + conditional buffer" for stock selection. This one passed the test criteria written in advance.
2. Use the "sector 10-month moving average" as a portfolio-level risk switch. It is the only rule that still beats SPY over the long run after costs, and its drawdown is only one third of SPY's.
3. Use "52-week high + overlapping holdings" as the low-turnover comparison baseline. It pushes turnover down to 2.5 times, and its long-run Sharpe is level with SPY's.

Combine 1 and 2: hold only stocks whose sector is still above its 10-month moving average, and keep the rest in cash or short-term bonds. This is the most natural test for the next round. See "Next Steps" at the end of this page. **It has not been run yet and cannot be treated as a conclusion.**

---

## Walkthrough 1: Residual Momentum + Conditional Buffer

**Rules.**
- At each month-end, run a Fama-French three-factor regression over the past 36 months. For each constituent, sum the residual returns from month t−12 to t−2 and divide by the standard deviation of the residuals. This gives "how strong the stock itself is after removing market, size and value effects".
- Buy the top 50 stocks by rank, equal weight.
- A stock already held stays as long as its rank is still in the top 100 **and** its close is above its own 200-day moving average. Otherwise it is sold at the next day's close.

**A trade that was kept: PulteGroup (PHM), 2023–2024.**
- **Why it was bought.** On 2023-03-31 its residual momentum ranked 20th. The homebuilder's rise was not driven by the broad market, and the price was 29% above the 200-day moving average. It was bought at the close on 2023-04-03 at 57.39.
- **Why it stayed.** At the end of April its rank fell to 65th, and at the end of May to 83rd. The baseline rule had already sold on 2023-05-01 (+11.5%). The conditional buffer version saw the rank still in the top 100 and the price still 42% and 32% above the 200-day moving average, so it kept the stock. The rank then recovered: 46th in June, 3rd in August, 4th in February 2024.
- **When it was sold.** On 2024-06-28 its rank fell to 106th, out of the top 100, and it was sold at the close on 2024-07-01 at 104.36. Over the 15-month holding it rose 81.8%, while SPY rose 35.1% over the same period. In the 14 months after the baseline sold, PHM rose another 63%.

**A trade sold in time: IPG Photonics (IPGP), 2018.**
- Bought on 2018-04-02 for its rank of 15th. At the end of May its rank fell to 88th, but the price was still 9% above the 200-day moving average, so it stayed.
- At the end of June it ranked 75th, inside the buffer zone, but the price had fallen 3.5% below the 200-day moving average. The conditional buffer sold on 2018-07-02 at 222.56.
- The plain buffer looks only at rank, held one month longer, and did not sell until 2018-08-01. In that month IPGP fell 25.6% and SPY rose 3.3%.

**Where it beats the 12-1 momentum baseline.** 10 bp one-way:

| | From 2005: annualized / Sharpe / drawdown | From 2015: annualized / Sharpe / drawdown | Annual trading ÷ NAV | Median holding |
|---|---|---|---|---|
| JT 12-1 baseline | 9.5% / 0.51 / 59% | 13.2% / 0.67 / 36% | 7.7 | 42 days |
| Residual momentum, no buffer | 10.5% / 0.58 / 54% | 13.8% / 0.76 / 39% | 8.5 | 41 days |
| **Residual momentum + conditional buffer** | **10.7% / 0.60 / 53%** | 13.1% / 0.73 / 39% | **5.3** | **82 days** |
| SPY | 10.9% / 0.64 / 55% | 13.7% / 0.82 / 34% | — | — |

- **Residual momentum itself.** It picks only strength that is "unrelated to the market, size and value". Portfolio beta is about 1.0, and JT's is 1.05. In 2000–2002 it fell only 26%, while JT fell 44%.
- **Conditional buffer.** It trades about 40% less per year. At 25 bp per side, its annualized return since 2005 is 9.8%, and the no-buffer version's is 9.0%. Since 2015, it is 0.7 percentage points lower at 10bp and only 0.1 percentage points lower at 25bp.

**When it fails.**
- It has no protection when the whole market crashes: it fell 49% in the 2008 episode, and max drawdown during COVID was 39%.
- It lags in markets driven by a few mega-caps: +6.6% in the first half of 2024, SPY +15.2%.
- 2022 was −14.7%, better than SPY's −24%, but still a loss.

**Differences from the original.** The original by Blitz, Huij and Martens is a long-short portfolio. Here only the top 50 are held long. Factor data are treated with a one-month publication lag.

## Walkthrough 2: Sector 10-Month Moving Average (ETF)

**Rules.** At each month-end, check the 9 SPDR sector ETFs one by one. If the close is above the mean of its own month-end closes over the past 10 months, hold 1/9 of capital in that sector. Otherwise this 1/9 buys SHY (1–3 year Treasuries).

**One trade: financials, XLF, 2007–2009.**
- **Why it was sold.** On 2007-07-31 XLF closed at 18.38, below its 10-month mean of 19.98. At the close on 2007-08-01 this 1/9 was switched to SHY.
- **What happened next.** On 2009-06-30 XLF closed at 7.17, slightly above the mean of 7.15, back above the moving average, and it was bought back on 2009-07-01. Over these 23 months XLF fell 61.6%, SPY fell 33.9% and SHY rose 11.0%.
- **Why it stayed out all that time.** At every month-end XLF was below the moving average, and the rule looks only at this one condition.

**Compared with the sector momentum baseline.** Faber's sector relative strength holds the 3 strongest sectors by return each month. Its return is higher (annualized 10.4% since 2005), but its drawdown is 45%. The moving-average version gives up picking the strongest sectors and gets a drawdown of 18% in exchange. It is also the only configuration whose long-run Sharpe is still above SPY's at 25 bp per side.

**When it fails.**
- **V-shaped rebounds.** From 2020-02 to 07 it earned only 0.6%, SPY 2.6%. After selling in March and April, it has to wait for the moving average to turn before buying back.
- **Quick recovery after a one-off shock.** During the "Liberation Day" period of April–May 2025 it was −0.4%, SPY +5.4%.
- **Long bull markets led by a few sectors.** Since 2015 only 74% of capital has been in stocks on average, with an annualized return of 7.3%. Holding SPY at the same exposure gives 10.3%.

**It is not an individual-stock strategy.** Used directly as the final project, it falls short on both originality and stock selection. It is better suited as a portfolio risk switch.

## Walkthrough 3: 52-Week High + 6 Overlapping Batches (Low-Turnover Comparison)

**Rules.** At each month-end, rank constituents by "close ÷ highest close of the past 52 weeks" and take the top 30% (about 150 stocks) as one batch. Each batch is held for 6 months. The portfolio is the average of the latest 6 batches. A stock is fully sold only after it misses the new batch for 6 months in a row.

**One trade: Microsoft (MSFT), 2015–2022.**
- **Why it was bought.** On 2015-04-30 MSFT closed at 98.9% of its 52-week high, ranked 19th, and entered the May batch. It was bought on 2015-05-01.
- **Why it was held for 7 years.** In 2015, 2016 and 2020–2021 it dropped out of the top 30% for several months, for example ranking around 300th in April–May 2021. But each time it returned to a new batch within 6 months, so it was always already in a new batch before the old batch expired.
- **Why it was sold.** 2021-11-30 was its last entry into the top 30% (58th). After that the price fell steadily from the high of 329.86 on 2021-11-19, and from December 2021 to May 2022 it was off the list for 6 months in a row. After the last batch expired, it was sold on 2022-06-01 at 263.09, 20% below the high.
- **Result of the whole trade.** Held for 1,784 trading days, it rose 534%, while SPY rose 121% over the same period.

**Compared with the 12-1 momentum baseline.**
- Turnover is only one third of the baseline's (2.5 times vs 7.7 times).
- Long-run Sharpe is higher: 0.63 vs 0.51 since 2005, and 0.64 vs 0.55 since 1998.
- Costs barely affect it: from 0 to 25bp, it loses only 0.7 percentage points per year.

**When it fails.**
- Annualized return since 2015 is 10.5%, below JT's 13.2% and SPY's 13.7%. It holds about 310 stocks at equal weight and cannot keep up with concentrated rallies in a few mega-caps: +9.0% in the first half of 2024, SPY +15.2%.
- It falls with the market in crashes just the same: −49% in the 2008 episode, and a max drawdown of 36% during COVID.
- A large part of its low turnover comes from broad diversification, not from a better signal.

---

## Is Low Turnover Really Worth It

- **The part that is worth it.** Ways to lower turnover, from best to worst in effect:
  1. **Overlapping holdings** (52-week high, market-state momentum): turnover of 2.5–3.8 times, only 1–4% of positions sold out each time, the smallest cost impact.
  2. **Conditional buffer**: turnover about 40% below the baseline, with an even higher long-run return at 25bp.
  3. **Plain rank buffer**: turnover halved, but long-run return slightly lower at 10bp, and 1.7 percentage points lower since 2015.
- **The part that is not worth it.**
  - Just changing monthly to quarterly: turnover falls, but a quarterly rebalance replaces about 30% of the portfolio at once and also misses changes of leadership between two checks. Long-run return is lower.
  - Gray & Vogel's quarterly FIP replaces about half the portfolio each time.
  - Low-frequency checks do not mean low turnover. What matters is how much each rebalance actually replaces.
- **A key fact.** Of the stocks the baseline sells each month, 48% beat the stocks newly bought on the same day over the next 63 trading days, and the average difference is only −0.26%. In other words, monthly momentum's sell decisions are close to a coin flip. Selling a bit less loses almost no information but saves real costs. This is also why the buffer works.

## Round 2 Experiment Results (Against the Preset Criteria on Page 05)

10 bp one-way, "conditional buffer" vs "plain buffer":

| Signal | Period | Plain buffer: annualized / Sharpe | Conditional buffer: annualized / Sharpe | Meets criteria |
|---|---|---|---|---|
| 12-1 momentum | From 1998 | 10.6% / 0.535 | 10.9% / 0.551 | Yes |
| 12-1 momentum | From 2015 | 11.5% / 0.600 | 12.4% / 0.638 | Yes |
| Residual momentum | From 1998 | 9.2% / 0.533 | 10.0% / 0.574 | Yes |
| Residual momentum | From 2015 | 12.4% / 0.695 | 13.1% / 0.731 | Yes |

- **Diagnostic B: the cost of selling late.** For stocks kept by the buffer, the return relative to the baseline portfolio from the first drop out of the top 50 to the actual sale:
  - 12-1 momentum: plain buffer −0.16%, conditional buffer −0.07%.
  - Residual momentum: plain buffer −0.09%, conditional buffer +0.20%.
- **Annual trading value compared with the no-buffer baseline.**
  - 12-1 momentum: 7.7 times down to 4.6 times, 40% less.
  - Residual momentum: 8.5 times down to 5.3 times, 38% less.
- **Control group.** The version that only adds the 200-day moving average without loosening the rank is worse than the baseline (12-1 momentum annualized 9.9% from 1998, baseline 11.0%). This shows the effect comes from the "buffer + condition" combination, not from the moving average itself.

**Conclusion: worth continuing, but the cost must be stated clearly.**
- By the preset criteria, it is better than the plain buffer, and its turnover is about 40% below the baseline.
- Compared with the no-buffer baseline, it is still 0.7–0.8 percentage points lower since 2015 at 10bp. At 25 bp per side it ties the baseline or does better.
- Looking stock by stock, those sold early by the moving-average condition rose 1.5% on average over the next month, the same as SPY, so the sales were not always right. The improvement comes from lower turnover, plus a few stocks whose trends truly reversed (the IPGP kind).
- I had already seen all the years before designing this experiment. This is only a segmented historical test, not out-of-sample proof.

## Course Windows (10 bp one-way)

| | IS 2015–19 | B 2021 | A 2024H1 | C 2026 | COVID | Liberation Day |
|---|---|---|---|---|---|---|
| Residual momentum + conditional buffer | +45.7% | +7.3% | +6.6% | +11.5% | −4.5% | +1.3% |
| Sector 10-month moving average | +32.9% | +11.8% | +7.1% | +5.5% | +0.6% | −0.4% |
| 52-week high K6 | +68.3% | +11.6% | +9.0% | +5.1% | −2.5% | +2.2% |
| SPY | +72.9% | +13.9% | +15.2% | +7.6% | +2.6% | +5.4% |

Across the six windows, the cumulative returns of these three strategies beat SPY in none of them, with the sole exception of residual momentum in window C. Most of the windows the course chose are periods led by the broad market, especially large tech stocks, which are not friendly to diversified momentum portfolios.

## Next Steps (proposal, not run)

**"Conditional-buffer residual momentum in strong sectors":**
- Stock selection uses the rules of Walkthrough 1 unchanged.
- Each stock is assigned to a sector ETF by the method on page 03. When that ETF is below its 10-month moving average, the stock is not bought, any holding is sold, and the capital goes into SHY.
- Preset comparisons: the rules of Walkthrough 1, the rules of Walkthrough 2, and a simple half-and-half mix of the two. Only if the combined version beats the "half-and-half mix" on both drawdown and Sharpe does the combination itself count as having value.

Pushing drawdown down to the course's 10% would also need a hard limit at the portfolio level, for example cutting to half exposure when NAV drawdown exceeds 8%. Rules of this kind trigger very rarely, so the threshold must be fixed before testing. It cannot be tuned on the course windows.

## QuantConnect

- A new project was created in the DUKE_MA585 organization (ID 38764130).
- The ported code is in [qc/main.py](../qc/main.py): 12-1 momentum + rank buffer + 200-day moving-average condition. Parameters are n=50, hold_n=100, trend_keep=200, fees of 10 bp per side, and market-on-close fills on the day after the signal day, matching the timing of the local engine.
- **This code has not yet been run on QC.**
- The residual momentum version needs Fama-French custom data, and is left until the final direction is decided.

## Limitations

- The data come from a public but very new (September 2026) GitHub dataset. The author did extensive cross-checking, but it is not commercial data from CRSP or QC.
- Costs are a fixed assumption charged per side on traded value, with no market-impact or capacity model.
- Cash return is set to 0, which slightly disadvantages strategies that hold cash. The sector moving-average strategy holds SHY and earns some coupon income.
- Using the S&P 500 constituents of the time as the universe excludes small and mid caps. Most original papers use larger universes.
- Fills use the next day's close. Delisted stocks from CRSP lack opening prices, so open fills were not used.
