# The full story (presentation version): from idea to results

This page is written in presentation order. Each section maps to one or two slides. All numbers come from [10](10_round4_results.md), and the rules come from [09](09_round4_protocol.md).

> **Post-freeze revision (details in [10, Section 9](10_round4_results.md)):** Looking only at 2015–2019, the per-stock switch already added no value, and it has been removed from the eligibility conditions. Reselection under the original rules gives "top 15 by dollar volume, weighted by dollar volume, no buffer, volatility cap 20%": 21.6% annualized over 2015–2026, but max drawdown 31.7%. This page still presents the Round 4 frozen version. The main version was later set as the Round 5 final version. See [17](17_round5_report.md).

**One-sentence version:** We hold the 15 most-traded large caps in the S&P 500, weighted by dollar volume. Each stock has a switch based on its 12-month trend. The portfolio as a whole is risk-controlled by a 15% volatility cap. All parameters were selected using only the 2015–2019 training period, and from 2020 onward it ran as it was, without changing a single number.

---

## 1. The problem: why "careful stock picking" has not beaten the index since 2015

- We first replicated 22 public momentum, trend and multi-factor strategies (rules from academic papers and books), all on the S&P 500 constituents of the time and all with the same costs.
- **Result: since 2015, none has had a Sharpe above SPY's.**
- The reason is consistent: they all hold tens to hundreds of stocks at equal weight, so they naturally underweight the few large companies leading the market. SPY is weighted by market cap, so it does capture that part.

**Talking point:** This is not a question of stock-picking skill. It is a question of market structure. Money is more and more concentrated in a few companies.

## 2. The core idea: follow the money and buy the most-traded large caps

- **Dollar volume = price × volume**. It reflects how much money moves in and out of the stock each day. Those with the highest dollar volume are basically the largest, most liquid companies with the most institutional participation.
- **Why we did not just use market cap.** The local data has no market cap, and dollar volume also reflects how much attention money is paying.
- **Theoretical basis:**
  - Bessembinder (2018): all long-term net wealth creation in US stocks comes from the best-performing 4% of companies.
  - Autor et al. (2020): the market share and profit margins of "superstar firms" keep rising.
  - Gabaix & Koijen (2021): the stock market is "inelastic". Each extra $1 invested raises total market value by about $5. Passive money buys by market cap, which keeps pushing up the largest companies.
- **Counter-evidence, raise it proactively:** Lee & Swaminathan (2000) found that, in general, high-volume stocks actually have lower long-term returns. So our argument is not "high volume always makes money", but "under a market structure where money is concentrated, the most active large companies lead". This structure can change, so risk control is essential (Section 4).
- **Training-period evidence:** In 2015–2019, dollar-volume weighting beat equal weight in every pairwise comparison (100%). The best of the 43 Round 3 configurations still significantly beat SPY after correcting for data mining (SPA test p = 0.04).

## 3. Momentum: give each stock a trend switch

- **Time-series momentum** (Moskowitz, Ooi & Pedersen 2012): an asset's own rise or fall over the past 12 months predicts its next rise or fall. Antonacci (2014) calls this "absolute momentum", and 12 months works best.
- **Our rule:** If a stock is down more than 5% over the past 12 months, switch it off. Switch it back on only when it is up above 5% again. Check every two weeks.
- **Why add a ±5% band:** A lesson from Round 3. With a 50-day moving-average exit, 47% of positions were sold within a month. Of the 103 cases bought back within 3 months of a sale, 91% were bought back at a higher price. Moving-average rules have an inherent trade-off between "fast reaction" and "few false signals" (Zakamulin 2017). With a band, the switch does not flip back and forth around 0.
- **An honest finding:** Once the portfolio risk-control layer was added, the per-stock switch added no further value.
  - In the training-period pairwise comparison, the version with the switch won only 10%. From 2020 onward it also contributed negatively.
  - It stayed in the strategy because we had required in advance that there "must be a per-stock switch", and the protocol only picked among switch types.
  - This could be seen in the training period. The next version can remove it on that basis, but this must be stated as a revision.

## 4. Risk control: the part the course rubric asks for by name

- **Volatility cap of 15%:** Each day, look at the portfolio's realized volatility over the past 21 days. Above 15%, cut exposure proportionally. No leverage.
  - Basis: the "volatility-managed portfolios" of Moreira & Muir (2017), and the risk management of momentum strategies in Barroso & Santa-Clara (2015).
  - It is equivalent to a VaR cap: daily VaR95 of about 1.6%.
- **Why no drawdown stop:** We tested "halve the position when NAV falls 8% from its high". In the training period, versions with a drawdown limit lost to versions without one in 84–94% of pairs, because they often sold at lows. So it was not adopted. This is data rejecting a risk-control rule that looks reasonable.
- **What it does (post-hoc breakdown):** Without the volatility cap, the 2015–2026 max drawdown rises from 18.7% to 39.1%. This is the most important layer in the whole strategy.

## 5. Method: how parameters were selected using only the training period

1. **Write the protocol first, then run the results.** The grid, selection rule and test methods are all written in [09](09_round4_protocol.md), earlier than any training-period grid.
2. **Large-scale backtesting:** All combinations of 8 dimensions, 19,520 configurations in total, all run only on 2015–2019.
3. **Eligibility conditions set in advance:** holdings ≥ 15, with a per-stock switch, with a risk-control layer: 13,440 in total.
4. **Main-effects selection, not the top configuration.** For each dimension, ask "with everything else the same, which option is better on average", then combine the winners of each dimension.
   - **Why:** With combinatorially symmetric cross-validation (CSCV) inside the training period, picking the top configuration directly has a 55% probability of falling below the median in the other half of the data. For main-effects selection it is only 28%.
5. **Data from 2020 onward played no part in any selection**, and was run once only, after the parameters were frozen.

Figure: [fig9](../figures/fig9_round4_why_each_choice.png), each option's average Sharpe in the training period, and in the first and second halves.

## 6. Why each parameter was chosen (all from the training period)

| Parameter | Choice | Training-period basis | Theoretical basis |
|---|---|---|---|
| Universe | Top 15 by dollar volume | 15 stocks beat 20 in 79% of pairs, and beat 25 and 30 in about 90% | The more concentrated, the closer to the leading companies |
| Weights | By dollar volume, 20% cap per stock | Beats equal weight 100%, square root 97% | Concentration of money |
| Rank buffer | Sold only after dropping out of the top 30 | Tied with no buffer; chosen to trade less | Novy-Marx & Velikov (2016) |
| Per-stock switch | 12-month ±5% band | Best of the 10 switch types, beats 13612W 99%, 3-month 97% | Time-series momentum is strongest at 12 months |
| Check frequency | Every two weeks | Beats monthly 73% | Buys back faster after a fall |
| Switched-off positions | Split among stocks still on, each at most 1.5 times | Beats holding SPY 72%, tied with holding cash | — |
| Risk-control layer | Volatility cap 15%, no drawdown stop | Beats 20% 69%, 12% 65%, drawdown stops 84–94% | Moreira & Muir (2017) |

## 7. Self-checks within the training period

- **First and second halves:** Selecting separately in each half gives the same number of holdings, weights, check frequency and volatility cap. The frozen version ranks in the top 6% in the first half and the top 1% in the second half.
- **Parameter neighbourhood:** Of the 25 neighbours changing one dimension only, most have a Sharpe of 0.9–1.05. This shows it sits on a plateau, not an isolated peak.
- **Rebalance-date luck:** Rebalancing 5, 10 or 15 trading days before month-end instead gives a Sharpe between 1.00 and 1.11.
- **Limitation, raise it proactively:** After accounting for all 13,440 trials, "beating SPY in the training period" is not significant (SPA p = 0.52; t = 0.98 for the frozen version itself). The training period is only 5 years, so it is hard to prove anything statistically.

## 8. Results after the freeze

**Continuous path, 2015-01 to 2026-10 (10 bp one-way):**

| | CAGR | Sharpe | Max drawdown |
|---|---:|---:|---:|
| This strategy | 15.6% | 0.89 | 18.7% |
| SPY | 13.9% | 0.72 | 33.7% |
| QQQ | 18.9% | 0.81 | 35.1% |

Figure: [fig8](../figures/fig8_round4_2015.png).

**Course windows:**
- Daily volatility is < 3% in all of them.
- Max drawdown < 10%: A, B, C, Liberation Day.
- Sharpe ≥ 1: training period, A, B, Liberation Day.
- During COVID, drawdown was 16.3%, against 33.7% for SPY.
- Returns in Windows B and C are slightly below SPY's.

**Robustness:**
- Raising costs from 10 bp to 50 bp lowers annualized return from 15.6% to 13.8%.
- Filling one day later does not change the result.
- An independent implementation on QuantConnect gives 15.7% annualized in the training period (local: 16.4%) and max drawdown of 19.2% (local: 18.7%).

## 9. One trade: NVDA 2018

1. In August–September 2018, NVDA ranked 5–6 by dollar volume, was up 50–66% over 12 months, and was held at about 7%.
2. In October the market fell sharply and **the risk-control layer moved first**: portfolio exposure dropped from 98% to 40%, and NVDA was reduced in 4 steps.
3. On 11-23, after the plunge on earnings, the 12-month return had become −32%, **the switch turned off**, and the remaining position was sold on 11-26.
4. It then fell another 17%, and this stretch was avoided. But it was bought back only in 2019-11, when the return was back above +5%, at a price 45% above the sale price.

**Talking point:** The risk-control layer handles fast position cuts, and the switch handles the exit when a stock weakens over the long term. This trade also shows the cost of a slow switch: buying back late. This is exactly why Section 3 says it added no value.

## 10. When it fails

- **2000–2014:** The same parameters give only 2.8% annualized, below SPY's 4.5%, but a drawdown of 41.9%, smaller than SPY's 55%. Back then the "most active large companies" were tech stocks at the top of the bubble, and concentration of money brought falls.
- **It cannot keep up in one-way bull markets:** 2019, 2021, 2023 and 2024 all lost to SPY, because on average it holds only 66% in stocks.
- **Alpha cannot yet be confirmed statistically:** The full-period t-statistic against SPY is 1.86, while the academic standard after extensive testing is 3 (Harvey, Liu & Zhu 2016).

## 11. Why it may still work in live trading (the part the rubric requires)

- **The return source is structural, not a fitted pattern.** The share of passive investing and the concentration of money in large companies are ongoing trends (Gabaix & Koijen), not an accident specific to 2015–2019.
- **Risk control does not depend on prediction.** The volatility cap is a mechanical rule: when the market turns turbulent, it cuts exposure, with no need to judge direction. It works both in the training period and out-of-sample. From 2020 onward, drawdown is only half of SPY's.
- **Low execution cost, large capacity.** It buys only the most-traded large caps, and QuantConnect estimates strategy capacity at about $970 million. It rebalances on about 33 days a year. With costs raised to 50 bp or fills one day later, results are basically unchanged.
- **Simple rules, few parameters, all with defaults from the literature.** The 12-month trend, 2x buffer and monthly check are all default settings from published research, not odd numbers mined from the data.

## 12. Trade-offs against the previous version

| | Round 3 Version B | Round 4 (this strategy) |
|---|---|---|
| Rules | Top 10 by dollar volume, equal weight, to cash if the 6-month return ≤ 0 | See above |
| 2015–2026 | 23.8% / Sharpe 1.02 / drawdown 26.3% | 15.6% / 0.89 / 18.7% |
| Course windows with drawdown < 10% | 3 | 4 |
| Method | "Buy the mega-caps" had seen the market after 2020, and Versions A/B/C were picked while looking at the training-period table | Protocol first, training period only, main-effects selection |

- **Version B is more aggressive, but carries more hindsight.**
- **Round 4 has lower returns, but every parameter can be explained with training-period data, and the risk control fits the rubric.**

---

## Appendix: one sentence per slide (usable directly as slide titles)

1. Diversified stock picking has not beaten the index since 2015: money is concentrated in a few companies.
2. Follow the money: hold the 15 most-traded large caps, weighted by dollar volume.
3. Give each stock a switch based on its 12-month trend, with a ±5% band to prevent flipping back and forth.
4. The 15% volatility cap is the most important risk control. We tested a drawdown stop: it sells at lows, so we do not use it.
5. 19,520 configurations, only 2015–2019, main-effects selection, not the top configuration.
6. Every parameter has training-period evidence and a basis in the literature.
7. Checks within the training period: the two halves agree, the parameters sit on a plateau, and rebalance-date luck is small.
8. After the freeze: 15.6% annualized and 18.7% drawdown, against 13.9% and 33.7% for SPY. An independent replication on QuantConnect agrees.
9. One trade: NVDA 2018. Risk control cut the position first, then the switch exited.
10. Failure cases: 2000–2014 and one-way bull markets. Statistical significance is not yet sufficient.
11. Why it may work in live trading: structural concentration of money + mechanical risk control + low cost.
