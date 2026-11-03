# Round 3 review and Round 4 upgrade plan

Written on 2026-11-02. It answers four questions:
1. What exactly was tried in the training period, and how A, B and C were chosen.
2. Where the idea for B came from, and which theory and code it drew on.
3. Why the 50-day moving-average exit gets whipsawed.
4. Whether B still works in 2025–2026.

The Round 4 upgrade plan comes last.

All new numbers on this page come from the already-frozen Round 3 results and price data. No parameters were tuned. The script is `code/review_round3.py`, and its output is in `results_review/`.

---

## 1. Training-period overfitting: what was tried, and how A, B and C were chosen

### The conclusion first

- **More was tried than I wrote earlier.** Round 3 ran a total of **44 different configurations** on the 2015–2019 training period, not the "about 25" written in 07. In addition, 3 rough calculations also looked at 2020–2026.
- **A, B and C were picked while looking at the results table.** I had not written a selection rule in advance at the time.
- **One sentence in 06 is wrong.** 06 says "A has the highest training-period Sharpe", but holding only the top 8 gives a Sharpe of 1.19, above A's 1.16.
- **The main version was changed only after seeing out-of-sample results.** The protocol originally set A as the main version. Treating B as the main conclusion was decided only after seeing the out-of-sample results.
- **It does not hold up statistically yet.** By multiple-testing standards, "B is better than SPY and QQQ" cannot yet be established. See the end of this section.

### Timeline (all on 2026-11-01)

| Step | What was done | Years seen |
|---|---|---|
| 1 | About 30 configurations in Rounds 1 and 2. Conclusion: after 2015, diversified equal-weight portfolios cannot beat cap-weighted SPY, and the gap comes from a few mega-caps | All of 1998–2026 |
| 2 | Design requirement: put the mega-caps into the strategy | — |
| 3 | 3 rough calculations: top 10 by dollar volume at equal weight, top 20 at equal weight, top 20 with a positive 6-month return. No costs were counted and no protocol was written | **Both 2015–2019 and 2020–2026 were seen** |
| 4 | Wrote protocol 06: v1 with multi-layer filters, a grid of 16 parameter sets | Training period |
| 5 | v1 failed; ran diagnostics: 27 variants | Training period |
| 6 | Registered A, B and C while looking at the diagnostics table (revision 1 in 06) | Training period |
| 7 | Ran the course windows, the continuous path and the 2000–2014 appendix once each | All |

The hindsight has two sources:
- **Step 1** told me that "mega-caps have led since 2015".
- **Step 3** showed me that, in 2020–2026, a "6-month momentum filter" could cut drawdown from 52% to 32%.

**B's switch came straight from step 3**, so the course's out-of-sample windows are not clean for B.

### The 27 diagnostic variants (training period, 10 bp one-way, Sharpe not net of the risk-free rate)

Benchmarks: SPY 12.0% / 0.91 / 19.3%, QQQ 17.1% / 1.01 / 22.8% (annualized return / Sharpe / max drawdown).

**Batch 1: start with the simplest versions**

| Variant | CAGR | Sharpe | Max drawdown |
|---|---:|---:|---:|
| Top 10 by dollar volume, equal weight, monthly rebalance (= A) | 24.4% | 1.16 | 33.3% |
| Top 20 by dollar volume, equal weight, monthly rebalance | 18.4% | 1.05 | 25.6% |
| v1 without the sector ranking | 10.6% | 0.74 | 20.0% |

**Batch 2 (v2): drop the 50-day moving-average exit, and instead pick 10 stocks from the top 20 by momentum**

v2 baseline rules:
- **Buy**: each month, from the top 20 by dollar volume, buy the 10 stocks with the strongest positive 6-month momentum (skipping the most recent 1 month).
- **Sell**: within the top 30 by dollar volume, sell only after the momentum rank drops out of the top 15.
- **Market switch**: when SPY falls below its 200-day moving average, cut to half exposure.

| Variant | CAGR | Sharpe | Max drawdown |
|---|---:|---:|---:|
| v2 baseline | 13.6% | 0.80 | 23.5% |
| Remove the SPY half-exposure switch | 17.9% | 0.94 | 23.8% |
| Buys do not require positive momentum | 13.6% | 0.79 | 28.6% |
| Add a sector filter (buy only when the sector ETF is above its 10-month moving average) | 13.5% | 0.80 | 22.9% |
| Existing holdings no longer rebalanced back to equal weight | 13.6% | 0.80 | 24.5% |
| Check every two weeks | 12.3% | 0.76 | 23.6% |
| Use 12-month momentum instead | 13.5% | 0.81 | 27.7% |
| 12-month momentum, and remove the SPY switch | 17.6% | 0.93 | 27.8% |
| Universe changed to top 30 | 11.9% | 0.72 | 28.7% |
| Universe top 30, holding pool top 45 | 10.7% | 0.67 | 28.5% |
| Buy 8, sold only after dropping out of the top 12 | 15.8% | 0.89 | 28.1% |
| Universe top 15, buy 8, buffer 12 / 25 | 17.1% | 0.94 | 27.1% |

**Batch 3: hold the top N by dollar volume directly, changing only the number of holdings or adding only one switch**

| Variant | CAGR | Sharpe | Max drawdown |
|---|---:|---:|---:|
| Top 8 | 26.8% | **1.19** | 35.1% |
| Top 10 (= A, repeated from Batch 1) | 24.4% | 1.16 | 33.3% |
| Top 10, weighted by the square root of dollar volume | 24.6% | 1.16 | 33.4% |
| Top 10, sold only after dropping out of the top 15 | 20.4% | 1.06 | 29.4% |
| Top 10, checked every two weeks, sold only after dropping out of the top 15 | 20.7% | 1.06 | 29.5% |
| Top 15 | 19.4% | 1.04 | 29.6% |
| Top 15, sold only after dropping out of the top 22 | 18.7% | 1.03 | 28.0% |
| Switch: the stock's sector ETF falls below its 10-month moving average (= C) | 18.5% | 1.07 | 23.0% |
| Switch: stock's 126-day return ≤ 0 (= B) | 17.5% | 1.05 | 19.7% |
| Switch: half exposure when SPY falls below its 200-day moving average | 19.6% | 1.04 | 32.8% |
| Switch: stock's 252-day return ≤ 0 | 16.4% | 0.95 | 29.2% |
| Switch: stock falls below its 200-day moving average | 14.3% | 0.91 | 18.8% |
| Switch: stock falls below its 200-day moving average, and sold only after dropping out of the top 15 | 13.5% | 0.89 | 15.2% |

The complete list (including the 16-set grid) is in `results_review/trial_ledger_IS.csv`. 16 + 27 + 1 rough calculation (top 20 plus the momentum filter) = 44 different configurations.

### How A, B and C were chosen

- **A: top 10 at equal weight.** I kept the 10 stocks from the original protocol and did not switch to the top 8, which has a higher Sharpe. The reason was that 8 stocks are more concentrated, and 10 was the number written into the protocol in advance. This was a judgment made at the time, not a rule written in advance.
- **B and C: two switch versions.** Among the 6 switches, these two had the highest training-period Sharpe (1.05 and 1.07). I picked them while looking at the table above.
- **B became the main conclusion.** After the out-of-sample runs, by the criteria in 06, only B "met the goal": A's 51% drawdown exceeded 1.2 times SPY's. So the judgment "B is best" used out-of-sample results.

### Quantifying it with formulas: how much of the result was "picked"

| Test | Result | How to read it |
|---|---|---|
| **Deflated Sharpe ratio (DSR)** (Bailey & López de Prado 2014), 44 configurations | B 87%, A 92% | The standard deviation of training-period Sharpe across the 44 configurations is 0.24. Even if their true Sharpes were all 0, the best one picked would have an expected Sharpe of 0.53. After removing this layer of luck, the confidence that B's Sharpe is significantly positive is 87%. Usually 95% or more is required. |
| Same, also counting the 30 configurations from Rounds 1 and 2 | B 85%, A 90% | The more you try, the higher the bar |
| In the training period, B's alpha against SPY and QQQ | vs SPY: 5.6%/year, t = 1.25; vs QQQ: 2.7%/year, t = 0.75, information ratio 0.03 | **Even in the 5 years used to pick parameters, B was not significantly better than QQQ** |
| Full 2015–2026 | vs SPY: 10.7%/year, t = 2.60; vs QQQ: 7.4%/year, t = 2.26 | Harvey, Liu & Zhu (2016) suggest that after a large number of tests, t must exceed about 3 to be credible. B is not there yet |
| Where B beats A | Over 12 years the momentum switch earned about 60 percentage points less in total (simple sum of months), and it helped only in 2018 (+12.5) and 2022 (+34.5) | **B's better Sharpe and drawdown than A rest basically on this one occasion, 2022** |

Alpha comes from a regression on daily excess returns, and t-values use Newey-West standard errors.

---

## 2. Where the idea came from, and what it drew on

### How it came about, step by step

1. **The Round 1 finding.** Of 22 public strategies, none had a Sharpe above SPY's since 2015. The reason was consistent: holding tens to hundreds of stocks at equal weight naturally underweights the few mega-caps leading the market.
2. **Bring in the mega-caps.** The dataset has no market cap, so I used "average dollar volume over the past 63 days" in place of a market-cap ranking. Mega-caps usually have the highest dollar volume, and this ranking uses only data from that time.
3. **v1: stack public components together.** A mega-cap universe, industry momentum, per-stock momentum ranking, 50/200-day moving averages, the SPY half-exposure switch, a rank buffer. It failed already in the training period.
4. **Diagnostics: the more filters, the worse.** In 2015–2019, every filter layer added reduced returns, and the simplest "just hold the top 10" turned out to be the best.
5. **Add one more switch to control drawdown.** The drawdown of "just hold the top 10" was 33%, which is too large. So 6 switches were tested, and these were chosen:
   - B: if a stock's 6-month return is negative, move it to cash;
   - C: if the stock's sector falls below its 10-month moving average, move it to cash.

### What B's components correspond to

| Component | Corresponding theory or public method | Original text checked in this project? |
|---|---|---|
| Hold the 10 stocks with the highest dollar volume | In essence "buy the largest companies"; dollar volume is only an approximation of market cap | — |
| Move to cash when a stock's 6-month return is ≤ 0 | **Time-series momentum** (Moskowitz, Ooi & Pedersen 2012, JFE): an asset's own past rises and falls can predict its next rises and falls. Antonacci (2014) calls this "absolute momentum"; the original looks at 12 months and compares with the T-bill return | Antonacci's GEM rule was checked in Round 1; MOP 2012 was not checked paper by paper |
| Check once a month | Faber (2007) ten-month moving average: check monthly to reduce noise | Checked in Round 1 |

Components used in v1 and later removed:
- Jegadeesh & Titman (1993): cross-sectional momentum ranking.
- Moskowitz & Grinblatt (1999): industry momentum.
- Clenow (2015): per-stock moving averages and an index switch.
- Novy-Marx & Velikov (2016): rank buffer.

All of these were checked in the Round 1 public strategy catalog. See [02](02_public_strategy_catalog.md).

### Why mega-caps could outperform after 2015: explanations that can be cited

These are not the basis of the design. They are after-the-fact explanations. I did not read the originals of the three papers below in this project, and they must be checked before going into the report:
- **Bessembinder (2018, JFE)**: the wealth created by US stocks over the long run is concentrated in very few stocks.
- **Autor et al. (2020, QJE), "superstar firms"**: the market share and profit margins of a few large companies keep rising.
- **Gabaix & Koijen (2021), "inelastic markets"**: passive money buys by market cap, which pushes capital toward the largest companies.

**The counter-evidence must be stated too.** Lee & Swaminathan (2000, JF) found that high-volume stocks actually have lower long-run returns. So "highest dollar volume" is not in itself an accepted money-making factor.

It works here because in 2015–2024 the top 10 by dollar volume were basically the largest companies. From 2025 on, it began selecting the most heavily traded stocks, such as PLTR, MU and SNDK, and its meaning changed. See section 4.

### Was anyone else's code used?

- **Round 3 used no external code.** The engine and all the strategies were written in-house.
- **The code downloaded in Round 1 was not used.** For example, the QC strategy library and the backtrader version of Clenow, in a local working folder (not in this repository), were not used in Round 3.
- **No past students' designs were consulted either.** A past Group 7's momentum strategy picked stocks by in-sample Sharpe, which is exactly the approach to avoid.

---

## 3. Why the 50-day moving-average exit gets whipsawed

### Why it was designed this way at the time

At the time the aim was a shorter holding period, so the idea was to use the 50-day moving average to sell weakening stocks early, in the belief that this would reduce drawdown. Many practical trend rules do this. For example, Clenow requires the price to be above the 100-day moving average.

### What actually happened (training period 2015–2019)

| | v1 (50-day moving-average exit, two-week check) | B (6-month return switch, monthly check) |
|---|---:|---:|
| Completed positions | 275 | 62 |
| Median holding period | 29 trading days | 64 trading days |
| Share sold before reaching 21 days | 47% | 11% |
| Times bought back within 3 months of a sale | 103 | 27 |
| Of those, buyback price above sale price | 91% | 89% |
| Buyback price above sale price (median) | 5.9% | 6.4% |

**Example: HD.** In 2015 alone it was sold and bought back 6 times, staying out for 10–30 trading days each time.

### Why

- **Noise is bigger than signal.** Mega-caps' daily volatility is about 1.5–2%. A normal 5–8% pullback in an uptrend is enough to fall below the 50-day moving average.
- **The rule can only sell after a fall and buy after a rise.** Each break below the average sells near the low of the pullback. By the time the price is back above the average and momentum ranks near the top again, the buyback price is usually higher. Each round trip loses that price gap, plus two trading costs.
- **2015–2019 was exactly a "slow bull market with frequent pullbacks".** In this kind of market, moving-average exits give the most false signals. This is the inherent trade-off in moving-average rules between "fast reaction" and "few false signals".

### But the 50-day moving average is not the biggest problem

Below is a rough breakdown. Each step changes more than one thing, so it only gives a general picture:

| Version | Training-period CAGR / Sharpe |
|---|---|
| v1: 50-day exit, two-week check, picking by momentum, SPY switch | 11.9% / 0.80 |
| Remove the 50-day exit, move to monthly (v2 baseline) | 13.6% / 0.80 |
| Also remove the SPY half-exposure switch | 17.9% / 0.94 |
| Also remove "picking by momentum among the mega-caps", and hold the top 10 directly | 24.4% / 1.16 |

The biggest drags were "picking by momentum among the mega-caps" and the "SPY half-exposure switch".

**A more accurate lesson:** from 2015 to 2019 mega-caps rose steadily, and any rule that took the portfolio away from them lost money. 07 only said "the 50-day moving average only causes whipsaws", which was incomplete and has been corrected.

**B's switch also flips back and forth, just much less.** The training period had 27 quick buybacks. In years other than 2018 and 2022, only about 34% of the stocks turned off by the switch actually underperformed cash the next month. In other words, **this switch is wrong most of the time and wins it back in years of big declines. It is more like an insurance policy.**

---

## 4. Does B still work in 2025–2026?

### Comparison by period (continuous path, 10 bp one-way)

| Period | B CAGR | QQQ | SPY | B Sharpe | QQQ Sharpe | B alpha vs SPY (t) | B alpha vs QQQ (t) | Share of months B beats QQQ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2015–2019 training period | 17.5% | 17.1% | 12.0% | 1.00 | 0.95 | 5.6% (1.25) | 2.7% (0.75) | 47% |
| 2020–2022 | 19.1% | 8.4% | 7.6% | 0.80 | 0.40 | 12.6% (1.40) | 11.7% (1.55) | 67% |
| 2023–2024 | 51.6% | 39.6% | 25.6% | 1.76 | 1.67 | 14.2% (1.38) | 6.3% (0.92) | 75% |
| **2025-01 to 2026-10** | **24.7%** | 20.9% | 17.4% | **0.83** | 0.79 | 7.3% (0.54) | 4.4% (0.45) | **41%** |
| Full 2015–2026 | 24.2% | 18.9% | 13.9% | 1.02 | 0.81 | 10.7% (2.60) | 7.4% (2.26) | 56% |

The Sharpe and alpha here both subtract the T-bill rate, so the Sharpe is slightly lower than in 07. For the rolling 12-month alpha, see [fig7](../figures/fig7_rolling_alpha.png).

### Conclusion: the initial judgment was basically right, but the reasons are not quite the same

1. **On paper B still leads, but only on paper.** Since 2025, B's annualized return is 24.7%, above QQQ's 20.9%. But the Sharpe is only 0.83 vs 0.79, almost the same. By month, only 41% of months beat QQQ.

2. **Return-based formulas cannot tell the two apart.** I used a regression to test "whether alpha changed before and after 2025". B's alpha against QQQ fell from 7.9% to 4.4%, but t = −0.33, which is not significant. The reason is that B's tracking error against QQQ is about 14%/year. With less than two years of data, alpha would have to change by at least about 20 percentage points/year to be statistically distinguishable. **So looking at returns alone can prove neither that it has failed nor that it still works.** It is more useful to look at where the money came from.

3. **The 2025–2026 returns were not earned by the mega-caps.** The following is an approximate breakdown from monthly holdings:
   - **2025:** Of B's roughly 22 percentage points of return for the year, PLTR contributed 9.3 and AMD 4.0. The seven established mega-caps (AAPL, MSFT, NVDA, GOOGL, AMZN, META, AVGO) together contributed only 5.9.
   - **2026 to date:** Of B's roughly 25 percentage points, the three stocks MU, SNDK and AMD contributed 28.0, and the seven established mega-caps together −0.2.
   - **The mega-caps were in fact still rising.** In Version A, which always holds them, the seven mega-caps contributed 19.0 in 2025 and 9.9 in 2026. The problem is that **B's switch always turns them off at the wrong time**.
   - **The stock-picking hit rate is close to a coin flip.** The share of stocks on the list that beat SPY the next month was 52% in both 2025 and 2026, and 59–62% in 2015, 2019 and 2023.

4. **The switch has done more harm than good in these two years.**
   - **2025.** After the tariff crash in April, most mega-caps' 6-month returns turned negative, and average exposure in April was only 30%. In May NVDA rose 23% and META 17%, and neither gain was captured.
   - **2026.** The same thing happened again in April, with exposure at only 34%.
   - The switch cost about 13 and 11 percentage points in 2025 and 2026, respectively.

5. **The meaning of the dollar-volume ranking has changed.**
   - **In 2015–2024**, the top 10 by dollar volume were basically the largest companies.
   - **After 2025**, the most heavily traded stocks began squeezing into the top 10: PLTR, MU, SNDK, AMD, INTC. The strategy quietly changed from "buy the mega-caps" to "chase the hottest stocks".
   - **These stocks are far more volatile.** In June 2026, SNDK returned −37% in a single month. In September, MU returned −15% and SNDK −26%.

**In one sentence:** in 2025–2026, B's risk-adjusted return is about the same as QQQ's. Its lead is concentrated in three or four hot stocks and cannot serve as evidence that "the strategy still works".

---

## 5. Round 4 upgrade plan

### Principles (apply to every item)

- **Write the protocol first, run results afterwards.** Every new configuration is automatically logged in the trial ledger, and the report uses the ledger to compute the deflated Sharpe ratio.
- **Select parameters only in the training period.** Follow rules written in advance, and use only 2015–2019. Each version runs the course windows once only.
- **Limit the number of candidates.** The total number of new candidates does not exceed 12.

### Stage 0: fix known issues (introduce no new choices)

1. **One company takes only one slot.** In 98 of 142 months, GOOG and GOOGL were both in the top 10, which amounts to 20% in Alphabet. Change: for each issuer, keep only the share class with the higher dollar volume. FOX/FOXA, NWS/NWSA and others also go in the mapping table, although they have never been in the top 10.
2. **Cash earns interest like a money market fund.**
   - **Local engine**: accrue interest daily at the 1-month T-bill rate, using the daily risk-free rate from Ken French's website (from June 2024 the source is the ICE BofA 1-month T-bill index). This is equivalent to a government money market fund with no fees deducted.
   - **QC version**: hold BIL or SGOV directly, and charge trading costs.
   - Report the results of both methods.
3. **Rerun the baseline.** Keep the rules of A, B and C unchanged and rerun all windows as the corrected baseline.

### Stage 1: quantify overfitting first (add no new strategies)

4. **Probability of backtest overfitting** (PBO; Bailey, Borwein, López de Prado & Zhu 2017). Formally rerun the 44 training-period configurations, save the daily returns, then use combinatorially symmetric cross-validation (CSCV) to compute the probability that the best configuration in one half of the data falls below the median in the other half.
5. **SPA test** (Hansen 2005). After accounting for all trials, check whether B's excess return over SPY and QQQ is still significant.
6. **Rebalance-date luck.** Replace the month-end rebalance with trading days 5, 10 and 15 of each month in turn, and see how much the results change. A large change means there is luck in the results. It could also be changed to four staggered rebalance batches of one quarter each, which adds no parameters.
7. **Parameter landscape.** With holdings of 5–20 stocks and momentum lookbacks of 3–12 months, draw a heat map of training-period Sharpe to see whether B sits on a plateau or an isolated peak. This chart is only for viewing, not for picking parameters.

### Stage 2: reduce reliance on "mega-caps always lead"

8. **Select mega-caps by market cap instead of dollar volume.** Do this on QC, because the local data has no market cap. This directly answers whether the returns after 2025 really came from mega-caps or from hot stocks.
9. **"Core + satellite".** Hold half in SPY or QQQ and run the strategy with the other half. When mega-caps stop leading, the core position still follows the market. The ratio is set at 50/50 in advance and is not tuned.
10. **Write a "retirement" rule in advance.** For example: if alpha against QQQ over the past 24 months is negative and the list's hit rate stays below 50% for 12 consecutive months, the strategy is judged to have failed. This rule goes in the report, to answer "when do we admit it no longer works?".

### Stage 3: refine the switch rule (the top concern)

The data show two problems with the switch:
- In normal years it is often wrong. Only about 34% of its calls are right.
- It recovers too slowly after a big fall. This happened in 2016, 2019, May 2025 and April 2026.

Every candidate below must be registered in advance:

11. **Compare with T-bills instead.** Turn off only when the 6-month return is below the T-bill return over the same period. This is how Antonacci's original works, and it adds almost no parameters.
12. **Multi-horizon vote with tiered exposure.** Look at 4 horizons of 1, 3, 6 and 12 months, and hold a share based on how many are positive (0/25/50/75/100%), which avoids an all-or-nothing cut. References: Keller's 13612W, and the multi-horizon trend of Hurst, Ooi & Pedersen.
13. **Hysteresis band.** Turn off only after falling to −5%, and turn on only after returning above 0, which reduces flipping back and forth around 0.
14. **Faster buybacks.** Sales are still checked monthly. Stocks that were turned off are checked every two weeks to see whether they can be bought back. Order days per year would rise from 12 to about 24.
15. **Put switched-off positions in the index.** The switched-off 10% buys SPY, and moves to T-bills only when SPY itself falls below its 10-month moving average. The data show that the switch's value comes mainly from market-wide declines such as 2018 and 2022. This option tests which matters more: avoiding single stocks or avoiding the market.
16. **Volatility control, no leverage.** When the portfolio's volatility over the past 1 month exceeds the target, cut exposure proportionally, with an exposure cap of 100% (Moreira & Muir 2017). This targets a sharp fall within one month, like COVID.

**Selection rule (written into the protocol, before results):**
- Among candidates whose training-period drawdown does not exceed 1.2 times SPY's, choose the one with the highest training-period robustness score. Robustness score = the average of its own Sharpe and the Sharpe of neighbouring parameters.
- Also report the deflated Sharpe ratio.

### Stage 4: testing

17. **Walk-forward test.** From 2020, at the start of each year, use only earlier data to pick one candidate by the same rule, and use it for one year. This tests the "parameter selection method" itself, not the one chosen after the fact. It is the cleanest out-of-sample test possible at present.
18. **Standard tests.** The course windows (each starting from scratch), the continuous path, the 2000–2014 appendix, a one-day fill delay, and two cost levels of 25 bp and 50 bp.
19. **Port to QC and run paper trading.** The course requires at least one week of paper trading. It has not started and should begin as soon as possible.
20. **Write a complete one-page trading rulebook.** It covers order timing and order types, how to handle ranking ties, multiple share classes of one company, delistings, cash and costs. It serves as the definition of the final version.

### Order and cost

- **Stages 0 and 1** involve no new choices and can be done right away. They run locally in a few minutes. The official version is run once on Vast as a check. At $0.10/hour, this costs less than $0.1.
- **Items 8 and 19** need QC.
- **Stage 3** needs a protocol first, and runs only after it is confirmed.
