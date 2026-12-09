# Follow the Market's Attention

## Dollar-volume selection with two learned risk models: a long-only U.S. large-cap strategy (F5)

Math 585 Final Project · Duke University · December 2026

Zhengyue Guo · Haici Song · Ethan Cheng · Advait Bhaskar Pandit

---

## Executive summary

**The idea in one sentence.** *The market's attention tells us where the opportunities are; fundamentals tell us which of them to trust; two machine-learned risk models tell us how much of each to hold and how much to hold in total.*

Attention is measured by dollar volume, the money that actually changes hands in a stock. Each month the strategy gives each of five sectors a budget in proportion to the money traded in it. It buys the 15 most traded stocks that also pass two accounting checks: high gross profitability and low accruals. Two learned risk models then do the rest:

- **Hierarchical Risk Parity (HRP)** decides how much of each name to hold.
- **A heterogeneous autoregressive (HAR) volatility forecast** decides how much of the whole book to hold.

The rest of the money sits in Treasury bills. There is no leverage and no short position.

**Why it should work, in one line per rule.**
- Attention is where price discovery and liquidity are (Barber and Odean 2008; Gervais, Kaniel and Mingelgrin 2001).
- Attention alone is not enough: crowded names without profits reverse (Lee and Swaminathan 2000), while profitable, cash-backed earnings persist (Novy-Marx 2013; Sloan 1996).
- Names that move together are one risk, not several (López de Prado 2016).
- Volatility clusters and can be forecast, while returns cannot, so cutting exposure when forecast risk is high raises the Sharpe ratio (Corsi 2009; Moreira and Muir 2017).

**Results in the in-sample period** (2010–2019, the in-sample period granted to our team; USD 10 million start, 10 bp per side on every trade):

| | F5 | F3 (previous version) | SPY |
|---|---|---|---|
| Annual return | 13.4% | 14.4% | 13.5% |
| Sharpe ratio (excess over T-bills) | **1.12** | 1.07 | 0.90 |
| Maximum drawdown | **13.6%** | 17.1% | 19.3% |
| Longest drawdown (peak to recovery) | **8.3 months** | 13.6 months | 9.2 months |
| Daily volatility | **0.72%** | 0.81% | 0.93% |
| Daily 95% value-at-risk (historical) | **1.2%** | 1.3% | 1.5% |
| Hit ratio, days / months | 56.6% / 65.0% | 56.2% / 61.7% | 55.3% / 69.2% |
| Beta to SPY / annual alpha | 0.69 / **+3.7%** | 0.75 / +3.9% | 1.00 / 0 |
| Positive calendar years | 9 of 10 | 9 of 10 | 9 of 10 |
| 12-month windows with Sharpe ≥ 0.6 | **80%** | 71% | 68% |

F5 earns the market's return with about three quarters of its risk. Its worst loss is 13.6%, against 19.3% for the index. Its longest time under water is about eight months.

**What changed from F3, and why.** F5 keeps F3's selection unchanged and changes only sizing. Both changes are machine-learning models of *risk*, not of return, because risk is the part of the future that can be predicted. Over 2010–2019 F5 lowered the maximum drawdown from 17.1% to 13.6% and the longest drawdown from 13.6 to 8.3 months, and raised the Sharpe ratio from 1.07 to 1.12. It did this in all three long periods we have: in 2000–2009 the maximum drawdown fell from 48.5% to 39.9%, and in 2020–2026 from 20.2% to 19.5%. The price is return in crowd-led rallies, about one point a year in-sample. We accept it because it is the price the design announces.

**Our answers to the professor's questions** (Section 7):
- **Sectors.** The strategy runs inside five sectors, with budgets set by the crowd.
- **When to come back.** There is an explicit re-entry rule: exposure returns only when both the forecast and the measured volatility come down, in steps.
- **Indicators.** Each one has a mathematical, a market and a risk justification.
- **Bad periods.** Every in-sample drawdown is traced to its cause.
- **Consistency over surprise.** 9 of 10 positive years, 80% of rolling years above the 0.6 Sharpe guideline, and lower drawdowns in every long period.

**What we are not using, and why** (Section 10). The opposite of our strategy is to sell short attention that has no fundamental support. We tested it three ways:
- **Always on (B3).**
- **In every panic (B4).**
- **Only when panic meets falling earnings (Round 14's regime switch, G2).**

Perhaps it works well in a bear market: B4 earned +4.5% in 2008 when F3 lost 22.8%, and G2 earned +3.2% in 2002 when F3 lost 15.8%. We are not using it because our data period is dominated by V-shaped recoveries, in which a short leg pays for insurance that is never claimed. With one bust caught and one missed, we are not sure how to judge it yet. It is the future route.

**Out-of-sample and stress windows** (Section 8). F5 does not meet every guideline in the six-month course windows. Its drawdowns in the 2022 bear market, Covid and Liberation Day were 13–15% against SPY's 19–34%. The two stress windows ended at −1.9% and −1.5%, well inside the −15% limit. We report these results as they are and explain them rather than tune to them.

---

## 1. The story: one question asked four times

The professor asked us for consistency, not surprise, and for an explanation behind every rule. F5 is built as one question about the market's attention, asked four times. Each answer is one rule, and each rule has a reason that does not depend on a backtest.

| Question | Answer in F5 | Measured by | Rule |
|---|---|---|---|
| **Where is the attention?** | where the money trades | 63-day average dollar volume | sector budgets and candidate pools follow dollar volume |
| **Is the attention justified?** | only if the business earns, in cash | gross profitability, low accruals | a composite rank (0.50 attention, 0.25 + 0.25 fundamentals) |
| **How much of each opportunity?** | as much as the crowd *and* diversification allow | HRP, a learned correlation tree | weight = √(attention weight × HRP weight), at most 20% |
| **How much in total?** | as much as forecast risk allows | HAR volatility forecast | exposure = min(1, 15% / max(forecast, last month's volatility)) |

The fourth answer also gives the rule for *coming back*. Exposure falls as soon as *either* the forecast or the measured volatility rises. It returns only when *both* have fallen, and only in steps of more than ten points. The strategy steps back quickly and returns deliberately.

Why "attention" and not "technology"? F5 has held a lot of technology since 2010 because that is where the money has traded. Attention is not tied to any sector. Around 1900 the crowd was in railroads, in the 1960s in conglomerates, in 1972 in the Nifty Fifty, in 2000 in internet stocks and in 2007 in banks and energy. In every one of those episodes the crowd's names that survived the bust were the ones whose profits were real and paid in cash (Siegel 1998 on the Nifty Fifty; Novy-Marx 2013 on gross profitability). The rule finds the crowd from the data each month, checks its fundamentals, and stops any one name from owning the book. Technology is today's crowd, not a constant of the strategy.

---

## 2. Theoretical foundation

### 2.1 Attention: why dollar volume

*Mathematics.* Dollar volume is price × shares traded, averaged over 63 trading days (one earnings quarter). It is the measure of trading activity that can be compared across stocks of different prices and share counts, and it enters the standard liquidity measures directly (Amihud 2002 divides return by it).

*Market.* Attention is scarce. Investors buy what catches their attention (Barber and Odean 2008), and stocks with unusually high volume earn higher returns over the following weeks (Gervais, Kaniel and Mingelgrin 2001). Investor attention measured directly, through search volume, is followed by price pressure (Da, Engelberg and Gao 2011). Dollar volume also identifies the stocks whose prices carry the most information: institutional flows go there first, and sector order flow predicts the economy (Beber, Brandt and Kavajecz 2011).

*Risk.* The most traded stocks are the cheapest to trade and the easiest to leave. A strategy that holds them can be sold in a day at a 10 bp cost (Section 12), which is itself a risk control.

### 2.2 Fundamental support: why gross profitability and low accruals

Attention alone is not enough. High-volume stocks behave like glamour stocks, and their momentum reverses fastest (Lee and Swaminathan 2000). Of the crowd's names, we want those whose attention is earned:

- **Gross profitability** (gross profit / total assets) is the cleanest accounting measure of a firm's economic profit. It predicts returns as strongly as book-to-market (Novy-Marx 2013), and it is part of the quality factor (Asness, Frazzini and Pedersen 2019).
- **Low accruals** (earnings backed by cash rather than by accounting estimates) predict that earnings will persist. High-accrual earnings disappoint and their prices fall (Sloan 1996).

The composite gives attention half of the weight and the two checks a quarter each. The idea stays an attention strategy, and the fundamentals act as a filter, not as the driver.

### 2.3 Sectors: why the crowd sets the budgets

The professor's first question in Round 9 was whether to run the strategy inside sectors. F3 and F5 do. Five Morningstar sectors (technology, communication services, consumer defensive, healthcare, utilities) each run the same selection on their own candidates. Each gets a share of the 15 names in proportion to its share of the five sectors' dollar volume.

- *Why sectors at all:* the stocks inside a sector share demand, costs and regulation, so a ranking inside a sector compares like with like (Ehsani, Harvey and Li 2023 discuss when sector-neutral ranking helps). The sector step also stops one theme from taking every slot.
- *Why these five:* they hold most of the large-cap trading outside financials, energy and industrials. Their profits are the least tied to the credit and commodity cycle, and gross profitability is meaningful for all of them (for banks it is not defined).
- *Why the crowd sets the budget:* the budget moves when the money moves. In 2010–2019 technology's share averaged 39% and ranged from 27% to 53%; in 2020–2026 it averaged 54% and reached 72% (Figure 7).

### 2.4 How much of each name: Hierarchical Risk Parity

*Mathematics.* For the 15 chosen names, take the last 252 daily returns, the correlation matrix ρ and the distance d = √((1 − ρ)/2).

1. Single-linkage clustering builds a tree in which names that move together sit on the same branch.
2. The names are ordered along the tree.
3. The list is cut in two again and again. At each cut, each half receives money in inverse proportion to its variance (with inverse-variance weights inside the half).

The result is a set of weights that treats a group of co-moving names as one risk (López de Prado 2016). Unlike mean-variance optimisation, HRP never inverts the covariance matrix, so it is stable when the matrix is estimated from a short history.

*Market.* Inside F3's book, the chip makers move together, and so do the megacap platforms and the drug makers. Dollar-volume weights alone put two or three times more money in the group the crowd is excited about. HRP sees that the group is one bet.

*Why the geometric mean.* HRP alone moved most of the money into the quietest names. At the end of 2019 it put 68% in WMT, PG, JNJ, NEE and MRK and 1–4% in each technology name. That made the strategy a defensive one: its 2020–2026 Sharpe was 0.75 against F3's 1.07 (Round 11, version A1). F5 uses √(dollar-volume weight × HRP weight), normalised, with a 20% cap. A name needs both the crowd's attention and diversification value to be large. When the two agree nothing changes; when they disagree the weight is halfway between them on a log scale. The rule adds no parameter.

*Evidence that it diversifies.* Each month the final code records the effective number of independent bets of the book: the squared diversification ratio, (Σ wᵢσᵢ / σ_portfolio)² (Choueifaty and Coignard 2008). It equals 1 for one stock and *n* for *n* uncorrelated stocks of equal risk. Section 10.1 reports it for F3's and F5's weights.

### 2.5 How much in total: the HAR volatility forecast and the volatility cap

*Market.* Volatility clusters: calm follows calm and storms follow storms (Engle 1982). Average returns do not rise with volatility over short horizons (French, Schwert and Stambaugh 1987). So a portfolio that holds less when volatility is high and more when it is low earns about the same return with less risk. This is the volatility-managed portfolio of Moreira and Muir (2017), and Harvey et al. (2018) show that the main benefit of volatility targeting is to cut the left tail.

*F3's version.* Stock exposure = min(1, 15% / σ₂₁), where σ₂₁ is the book's realised volatility over the last 21 days. The target, 15%, is the long-run volatility of the U.S. market, so the cap acts only when the book is riskier than an ordinary market.

*F5's addition: learn how this book's volatility evolves.* Every day F5 takes the current book's weights, computes the book's daily returns over the last 252 days, and fits by least squares:

log σ(next 21 days) = b₀ + b₁ log σ₅ + b₂ log σ₂₁ + b₃ log σ₆₃.

This is the HAR model of Corsi (2009). The three horizons are a week, a month and a quarter, the horizons on which traders, funds and quarterly reports act. Only days whose next 21 days are over enter the fit, so nothing from the future is used. The forecast is exp(fitted value + ½ residual variance), the log-normal bias correction.

The exposure is min(1, 15% / max(forecast, σ₂₁)), changed only when it moves by more than 0.10 or at a monthly rebalance.

*Why the maximum.* The model learns that volatility mean-reverts. After a calm spell its forecast is above the last month's volatility, so F5 starts holding less before a quiet market turns: the learned part adds caution early. After a spike its forecast is below the last month's volatility. Used alone (our version F5a), it kept the book invested at the start of the Covid crash and lost 26.8% from peak to trough, against F3's 15.0%. Taking the maximum means the model can raise the alarm earlier but can never silence the alarm F3 already has. We added this rule after seeing F5a's Covid result. It was chosen for its logic, without searching over alternatives, and both versions are reported (Section 4.3).

*Risk reading.* The cap is a value-at-risk limit. With 15% annual volatility, the daily standard deviation is 15% / √252 ≈ 0.95%, and the normal 95% one-day VaR is 1.645 × 0.95% ≈ 1.55% of equity. Capping forecast volatility at 15% therefore caps the book's forecast one-day 95% VaR at about 1.55% of equity. In 2010–2019 the realised historical VaR was 1.2% (Section 6).

---

## 3. Strategy rules

### 3.1 Data and timing

- **Universe.** S&P 500 members (QuantConnect's SPY constituents) with a full year of daily prices, one share class per company.
- **Signals.** Every decision is taken at 10:00 New York time from data up to the previous close. Fundamentals are QuantConnect's Morningstar point-in-time data, and only figures already filed at the signal date are used.
- **Orders and costs.** Orders are market-on-close. Every order, the T-bill ETF included, pays 10 basis points of traded value.
- **Capital and cash.** Starting capital is USD 10 million. Money not in stocks is held in BIL (1–3 month T-bills), less a 1% cash buffer.

### 3.2 The monthly book (first trading day of each month)

1. **Sector budgets.** Each of the five sectors gets its share of the five sectors' total 63-day average dollar volume.
2. **Slots.** The 15 names are split between the sectors in proportion to those shares (largest remainder, at least one per sector).
3. **Candidates.** In each sector, the ⌈slots × 10/3⌉ most traded stocks, so each slot has about three candidates.
4. **Ranking.** Composite = 0.50 × rank of dollar volume + 0.25 × rank of gross profitability + 0.25 × rank of low accruals, within the sector.
5. **Keep rule.** A holding stays while it ranks in the top 2 × slots of its sector. Otherwise the best-ranked names fill the slots.
6. **Weights (ML 1).** Attention weight = dollar-volume weight inside the sector × the sector's budget. Risk weight = HRP weight of the 15 names from 252 days of returns. Final weight = √(attention × risk), normalised, with no name above 20%.

### 3.3 Daily risk control

7. **Exposure (ML 2).** Every day: exposure = min(1, 15% / max(HAR forecast, σ₂₁)), where both are computed on the current book's weights.
8. **Band.** Trade only if the wanted exposure differs from the one in force by more than 0.10, or on a monthly rebalance day.

### 3.4 Entry, exit, re-entry and scaling

| Event | Rule | Why |
|---|---|---|
| **Entry** of a stock | first trading day of a month, when it is among the selected names of its sector | attention and fundamentals both point to it |
| **Exit** of a stock | first trading day of a month, when it drops out of the top 2 × slots of its sector or out of the candidate pool | the crowd has moved on or the fundamentals have weakened; the buffer stops selling on rank noise |
| **Re-entry** of a stock | the same rule as entry | no memory, no special case |
| **Scaling down** | any day, when either volatility estimate pushes the wanted exposure more than 0.10 below the current one | risk has risen; act at once |
| **Scaling back up** (*when to come back*) | any day, when *both* estimates have fallen enough that the wanted exposure is more than 0.10 above the current one | come back only when the measured *and* the forecast risk agree that the storm is over |

### 3.5 Parameters and the reason for each

| Parameter | Value | Reason (not "it backtested well") | Neighbours tested |
|---|---|---|---|
| Dollar-volume window | 63 days | one earnings quarter: attention resets with each report | inherited |
| Sectors | 5 Morningstar sectors | where gross profitability is meaningful and profits are least tied to credit and commodity cycles | 8 combinations, Round 9 |
| Names | 15 | enough for 4–6 groups of 2–4 names; 10 names makes one group one stock, 30 makes the book the index | 10 and 20 (Round 9) |
| Candidates per slot | 10/3 | about three candidates per slot | 30 / 75 / 100 pool, flat (Round 9) |
| Composite | 0.50 / 0.25 / 0.25 | attention leads; the two checks of "earns on its assets" and "earns in cash" get equal say | Round 9 table |
| Keep rule | top 2 × slots | sell only on a real change, not on rank noise | inherited |
| Name cap | 20% | no stock can do more than a fifth of the damage | inherited |
| Risk history (HRP and HAR) | 252 days | one year: every season and one full earnings cycle | none (no search) |
| HAR horizons | 5, 21, 63 days | a week, a month, a quarter (Corsi 2009) | none (standard form) |
| Volatility target | 15% | the market's long-run volatility; the cap acts only when the book is riskier than an ordinary market | 10–20% (Round 9) |
| Trade band | 0.10 | a 10-point move costs about 2 bp at 10 bp a side; smaller moves are noise | inherited |

F5 adds no tuned parameter to F3. The 252-day history and the HAR horizons are the standard choices of the two methods and were not searched.

---

## 4. From F3 to F5: what changed and why

### 4.1 The research path

| Round | Version | What it added | What we learned |
|---|---|---|---|
| 1–8 | F1, F2 | dollar volume + quality + volatility cap | attention needs a quality screen and a size limit |
| 9 | **F3** | the five-sector structure, budgets set by dollar volume | the professor's suggestion to run inside sectors cut concentration without losing return |
| 10 | — | credit-spread switch, ElasticNet sector model | the switch helped in 2008 only; the ElasticNet learned nothing (zero coefficients in 12 of 20 fits) |
| 11 | A1–A5, B1–B5, F4 | ML track (HRP, themes, ridge ranking) and long-short track (SPY, ETF and junk hedges) | learning *returns* failed; learning *risk* helped; short legs help in busts and lose in V-shaped corrections |
| 12 | M1, H1 | √(DV × HRP) weights; HAR forecast cap | each passes the team's rule (logic first, results not much worse) |
| 13 | **F5** | M1 + H1, with the cautious maximum | lower drawdowns in all three long periods |
| 14 | G1–G5 | regime switch: attention × fundamental support | correct in 2002, late in 2008, idle in 2010–19: future route (Section 10) |

The team's rule since Round 12 has been to adopt a change if its logic is clear and its results are not much worse. A higher in-sample number is not enough.

### 4.2 Machine learning: risk, not return

Every attempt to *learn returns* failed:
- **Themes instead of sectors (A2–A4).** Clustering the 100 most traded stocks into themes gave a 2010–19 Sharpe of 0.76–0.84 against F3's 1.07.
- **Walk-forward ridge ranking (A5).** Learning which of eight features predict next month's return ranks gave 0.92.
- **ElasticNet sector model (Round 10).** It learned nothing.

Both attempts to *learn risk* passed. The reason is economic: monthly cross-sections of 40 names carry little signal about next month's winners, while the volatility and co-movement of a book are persistent and well measured from daily data. F5 uses machine learning where the data can support it.

### 4.3 Each change on its own (2010–2019 Sharpe / maximum drawdown)

| Version | Weights | Cap | 2010–19 | 2000–09 | 2020–26 |
|---|---|---|---|---|---|
| F3 | dollar volume | σ₂₁ | 1.073 / 17.1% | 0.102 / 48.5% | 1.069 / 20.2% |
| M1 | √(DV × HRP) | σ₂₁ | 1.130 / 13.7% | 0.057 / 45.8% | 0.922 / 20.8% |
| H1 | dollar volume | HAR forecast | 1.001 / 19.3% | 0.145 / 45.6% | 0.974 / 25.7% |
| F5a | √(DV × HRP) | HAR forecast | 1.100 / 16.1% | 0.036 / 45.6% | 0.818 / 26.8% |
| **F5** | √(DV × HRP) | **max(HAR, σ₂₁)** | **1.122 / 13.6%** | **0.112 / 39.9%** | **0.934 / 19.5%** |

- **M1** carries most of the in-sample gain: diversification inside the book.
- **H1 alone is worse.** The forecast is slow at the start of a crash.
- **F5a's Covid loss (26.8%)** led to the maximum rule. It is the only change made after seeing a result, it has no parameter, and it was run on all nine periods once.
- **F5 has the lowest drawdown of every version in every period.**

### 4.4 Is the improvement real?

| Comparison | Period | Sharpe difference | 95% interval |
|---|---|---|---|
| F5 − F3 | 2010–2019 | +0.049 | −0.120 to +0.217 |
| F5 − F3 | 2015–2019 | +0.011 | −0.227 to +0.263 |
| F5 − F3 | 2000–2009 | +0.010 | −0.148 to +0.168 |
| F5 − F3 | 2020–2026 | −0.135 | −0.385 to +0.132 |

*Paired circular block bootstrap of daily excess returns, 21-day blocks, 2,000 draws (Politis and Romano 1994; Ledoit and Wolf 2008).*

No Sharpe difference is distinguishable from zero. We do not claim that F5 has a higher Sharpe ratio than F3. We claim three things:
1. It has the same return engine.
2. Its risk is lower by a margin visible in every long period.
3. Each change has a reason that holds without the backtest.

This is the kind of improvement the professor asked for: consistency rather than surprise.

---

## 5. In-sample results, 2010–2019

The course in-sample window is 2015–2019. Our team was granted 2010–2019 as its in-sample period: the rules of F3 were set on it, and F5's two changes were judged on it. Both are reported. The rest of this section uses 2010–2019 unless it says otherwise.

![Figure 1. Growth of USD 10 million and drawdowns, 2010–2019. Grey bands: the four market sell-offs of the decade.](../final_f5/figures/equity_is.png)

### 5.1 The scorecard

| Measure | F5 | F3 | SPY |
|---|---|---|---|
| Total return | 252.2% | 282.1% | 252.8% |
| Annual return (CAGR) | 13.4% | 14.4% | 13.5% |
| Excess annual return over SPY | 0.0 pts | +0.9 pts | — |
| Excess annual return over T-bills | 13.0 pts | 14.0 pts | 13.0 pts |
| Annual volatility | **11.5%** | 12.9% | 14.7% |
| Sharpe ratio | **1.12** | 1.07 | 0.90 |
| Sortino ratio | **1.60** | 1.52 | 1.27 |
| Calmar ratio (CAGR / max drawdown) | **0.99** | 0.84 | 0.70 |
| Maximum drawdown | **13.6%** | 17.1% | 19.3% |
| Longest drawdown, peak to recovery | **8.3 months** | 13.6 months | 9.2 months |
| Daily volatility | **0.72%** | 0.81% | 0.93% |
| Daily VaR 95% / CVaR 95% (historical) | **1.16% / 1.70%** | 1.31% / 1.90% | 1.54% / 2.31% |
| Worst day | **−4.1%** | −4.3% | −6.4% |
| Hit ratio, days | 56.6% | 56.2% | 55.3% |
| Hit ratio, months | 65.0% | 61.7% | 69.2% |
| Beta to SPY | 0.69 | 0.75 | 1.00 |
| Annual alpha (CAPM, vs SPY) | +3.7% | +3.9% | — |
| Average stock exposure | 93% | 92% | 100% |
| Trading costs over ten years | USD 0.83 million | USD 0.79 million | — |

Course in-sample window, 2015–2019: F5 Sharpe 0.97, maximum drawdown 13.6%, return 75.3%. F3: 0.96, 17.1%, 86.1%. SPY: 0.82, 19.3%, 72.8%.

*Reading.* F5 does not try to beat the index's return. It earns the index's return with three quarters of its volatility, two thirds of its worst loss and a beta of 0.69. The 3.7% annual alpha is the return that the market exposure does not explain. It comes from holding the crowd's profitable leaders rather than the whole market.

### 5.2 Every drawdown and its cause

The professor asked us to reason from the bad periods. These are the five deepest drawdowns of F5 in 2010–2019, with the same events for F3 and SPY.

| # | Peak → trough → recovery | F5 depth / length | F3 depth / length | SPY | What happened | What F5 did |
|---|---|---|---|---|---|---|
| 1 | 30 Aug 2018 → 24 Dec 2018 → 26 Apr 2019 | 13.6% / 7.9 mo | 17.1% / 13.6 mo | 19.4% | Fed tightening and the US–China trade war; the crowd's technology leaders fell hardest | cut exposure from 17 Oct (low 45% on 27 Dec), back above 90% on 6 Feb 2019 |
| 2 | 20 Jul 2015 → 25 Aug 2015 → 29 Mar 2016 | 12.9% / 8.3 mo | 14.1% / 11.6 mo | 12.9% | China's devaluation, then the oil collapse and the January 2016 sell-off | cut from 25 Aug (low 55%), back on 8 Oct; cut again Dec–Feb (low 69%) |
| 3 | 15 Apr 2010 → 2 Jul 2010 → 24 Sep 2010 | 11.0% / 5.3 mo | 10.5% | 15.7% | the Flash Crash and the euro debt crisis | cut from 11 May (low 62%), back on 7 Jul |
| 4 | 22 Jul 2011 → 8 Aug 2011 → 10 Jan 2012 | 11.0% / 5.7 mo | 11.3% / 5.8 mo | 18.7% | the US downgrade and the euro crisis | cut from 9 Aug (low 42%), back on 29 Dec 2011 |
| 5 | 26 Jan 2018 → 24 Apr 2018 → 29 Aug 2018 | 10.5% / 7.1 mo | 10.9% / 5.9 mo | 10.1% | the volatility shock of February 2018, then the Facebook data scandal and tariffs, which hit the crowd's names | cut from 6 Feb (low 36%), back on 30 May |

*Three patterns.*
1. **Every deep drawdown is a market-wide sell-off.** None is a stock-specific accident, because the name cap and the HRP weights stop one stock from doing much damage. In F3, one of the five deepest drawdowns (11.4%, September 2012 to April 2013) was the fall of Apple, which then held the maximum 20% of the book. F5's HRP weighting held 9.4% of Apple, and its loss in that episode was 9.5%, outside its five deepest.
2. **The cap acts in every sell-off and the recovery is shorter.** F5 cut exposure within days of each shock and came back once both risk estimates agreed. Its longest drawdown (8.3 months) is five months shorter than F3's (13.6 months), because F5 entered the 2018 fall with less exposure and recovered by April 2019 instead of October 2019.
3. **The worst losses are in the crowd's own sell-offs** (2018 twice). This is the cost of following attention, and the reason for the risk layers.

### 5.3 Year by year

![Figure 2. Calendar-year returns, 2010–2019.](../final_f5/figures/yearly_is.png)

| Year | F5 | F3 | SPY | | Year | F5 | F3 | SPY |
|---|---|---|---|---|---|---|---|---|
| 2010 | 8.0 | 9.9 | 15.1 | | 2015 | 2.4 | 4.0 | 1.3 |
| 2011 | 8.2 | 7.9 | 1.9 | | 2016 | 10.9 | 8.3 | 12.0 |
| 2012 | 12.7 | 13.2 | 16.1 | | 2017 | 26.1 | 32.8 | 21.7 |
| 2013 | 24.9 | 24.5 | 32.2 | | 2018 | −4.1 | −5.6 | −4.6 |
| 2014 | 20.4 | 21.1 | 13.5 | | 2019 | 29.5 | 33.7 | 31.2 |

F5 lost money in one year of ten (2018, −4.1%). It beat SPY in 2011, 2014, 2015, 2017 and 2018 and lagged it in strong broad rallies (2010, 2013).

### 5.4 Consistency

![Figure 3. Rolling 12-month Sharpe ratio. The shaded band is the granted in-sample period.](../final_f5/figures/rolling_sharpe.png)

Over the rolling 12-month windows that end in 2011–2019:

| | F5 | F3 | SPY |
|---|---|---|---|
| Share of windows with Sharpe ≥ 0.6 (course guideline) | **79.8%** | 71.1% | 67.9% |
| Share of windows with Sharpe > 0 | **96.6%** | 92.2% | 96.1% |
| Worst 12-month Sharpe | −0.80 | −0.85 | −0.73 |
| Positive months | 65.0% | 61.7% | 69.2% |

The goal the professor set is consistency, not surprise. F5 meets the 0.6 Sharpe guideline in four 12-month windows out of five, more often than F3 or the index.

---

## 6. Risk management

### 6.1 Seven layers, each tied to a risk

| Risk | Layer | Limit | How it is measured |
|---|---|---|---|
| One stock | name cap | 20% of the book | weight at each rebalance |
| One group of co-moving stocks | HRP weights | a group shares one risk budget | 252-day correlation tree |
| One sector | sector budgets | the sector's share of dollar volume; at least one name in each | 63-day dollar volume |
| The whole book's volatility (**VaR limit**) | HAR cap | forecast annual volatility ≤ 15%, i.e. forecast 95% one-day VaR ≤ about 1.55% of equity | daily, book's own returns |
| Fast crashes | max(forecast, σ₂₁) | the learned forecast can only add caution | daily |
| Leverage and shorts | none | stock exposure ≤ 100%, no short positions | — |
| Liquidity | trade only the most traded stocks | each order is a small share of the day's volume | 63-day dollar volume |

### 6.2 Value-at-risk and daily volatility

The volatility cap is our daily-loss and VaR control. It limits *forecast* risk before the loss happens, instead of reacting after it.

| | F5 2010–19 | F5 2000–09 | F5 2020–26 | Course guideline |
|---|---|---|---|---|
| Daily volatility | 0.72% | 0.82% | 0.86% | < 1% |
| Daily VaR 95% (historical) | 1.16% | 1.34% | 1.31% | — |
| Daily CVaR 95% | 1.70% | 1.79% | 1.99% | — |
| Worst day | −4.1% | −3.6% | −4.4% | — |

Daily volatility stays below the 1% guideline in all three long periods, including the 2000–2002 and 2008 bear markets and the 2020 crash.

### 6.3 Why no stop-loss

The guidelines mention stop-losses and drawdown limits. We use a volatility-based exposure rule instead, for three reasons.
- **Stop-losses help only when returns trend after losses** (Kaminski and Lo 2014). After the sharp falls of a crowd-driven market, prices more often rebound (2010, 2011, 2015, 2018, 2020). A stop sells at the bottom and needs a second rule to come back.
- **The volatility cap is a stop-loss on risk instead of on price.** It reduces exposure as soon as risk rises, often before the loss is large. It has a built-in way back: when risk falls, exposure returns.
- **A drawdown limit adds a parameter** (how deep, and when to come back), and the backtest would be the only way to set it. We prefer rules whose reason comes first.

### 6.4 When to come back: the Covid crash

![Figure 4. Covid, February–July 2020: returns, the two volatility estimates, and the exposure the rule chose.](../final_f5/figures/covid_reentry.png)

| Date | Event | F5 exposure | Why |
|---|---|---|---|
| 19–21 Feb 2020 | market peak | 100% | both estimates below 15% |
| 28 Feb | first cut | 65% | σ₂₁ rises to 23% |
| 4–20 Mar | crash | 48% → 20% | σ₂₁ rises to 84%; the HAR forecast is *lower* (about 9–13%), and the maximum rule keeps the measured alarm |
| 23 Mar | market low: F5 −11.5%, SPY −30.3% | 21% | |
| 1 Apr | lowest exposure | 16% | σ₂₁ still 90% |
| Apr–May | stepwise return | 27% → 52% → 75% | σ₂₁ falls from 61% to 19% |
| 3 Jun | back above 90% | 95% | both estimates near or below 15% |

The rule did what it promises. It halved the market's fall (−11.5% against −30.3%) and came back in steps over ten weeks. The cost is also visible: from the 23 March low to the end of July F5 gained 10.9% while SPY gained 47.1%, and the window ended at −1.9% against SPY's +2.5%. In a V-shaped recovery any rule that waits for evidence returns late. We accept this, because the alternative, coming back on a guess, is not a rule.

The table also shows why the maximum matters. In March the HAR model, fitted on a calm year, forecast that volatility would mean-revert quickly, and it was too low. F5a, which used the forecast alone, lost 26.8% in this window. With the maximum, the learned model can only make F5 more careful than F3, never less.

---

## 7. Our answers to the professor's questions

| Question | Our answer | Where |
|---|---|---|
| **"Instead of the whole market, look at different sectors."** | F5 runs the same selection inside five sectors, each with a budget set by its share of the money traded. No sector can be dropped by the crowd: each keeps at least one name. Each sector's contribution to the book's return is recorded every month by the final code. | Sections 2.3, 10.3; Figure 6 |
| **"When to come back?"** | An explicit, symmetric rule. A stock re-enters when it again ranks among its sector's leaders. The book scales back up only when both the measured and the forecast volatility have fallen, in steps of more than ten points. Covid: low exposure 16% on 1 April 2020, back above 90% on 3 June. Every 2010–19 sell-off: back within two weeks to five months. | Sections 3.4, 5.2, 6.4 |
| **"Justify the indicators: math, market, risks. Not OK to say it works in the backtest."** | Each of the four indicators (dollar volume, the two fundamental checks, HRP, HAR) has a mathematical definition, a market mechanism from the literature and a risk role. F5 adds no tuned parameter. | Sections 2, 3.5 |
| **"Reason from bad behaving periods. In-sample should behave well."** | Each of the five in-sample drawdowns is traced to a market-wide event, with what the rule did and when it came back. In-sample: Sharpe 1.12, maximum drawdown 13.6%, nine positive years of ten. | Section 5.2 |
| **"Explain the reasons behind. You can use the backtest data but you need an explanation."** | Each improvement is explained before its result. The cost (less return in crowd-led rallies) is predicted by the design and observed. The one post-hoc change (the maximum rule) is disclosed with its reason. | Sections 4, 6.4 |
| **"The goal is consistency, not surprise."** | Lower drawdown than F3 in every long period; 80% of rolling years above the 0.6 Sharpe guideline; one losing year in ten. We do not claim a significantly higher Sharpe ratio. | Sections 4.4, 5.4 |

---

## 8. Out-of-sample and stress windows

### 8.1 The course windows (each run from cash with the same parameters)

| Window | F5 return | SPY return | F5 Sharpe | F5 max DD | SPY max DD | F5 daily vol | Guidelines met by F5 |
|---|---|---|---|---|---|---|---|
| In-sample 2015–2019 | +75.3% | +72.8% | 0.97 | 13.6% | 19.3% | 0.71% | Sharpe ✓, daily vol ✓; MDD ✗, duration ✗ (8.3 mo) |
| OOS A, 2024 H1 | +30.4% | +15.5% | 3.73 | 4.5% | 5.4% | 0.83% | all four ✓ |
| OOS B, Apr–Sep 2022 | −13.0% | −20.2% | −2.15 | 13.3% | 21.1% | 0.82% | daily vol ✓; others ✗ |
| OOS C, May–Oct 2026 | +13.6% | +5.7% | 1.75 | 7.2% | 4.5% | 0.81% | all four ✓ |
| Stress: Covid, Feb–Jul 2020 | −1.9% | +2.5% | −0.14 | 14.4% | 33.7% | 1.17% | return > −15% ✓ |
| Stress: Liberation Day, 2025 H1 | −1.5% | +6.0% | −0.38 | 14.6% | 18.8% | 1.01% | return > −15% ✓ |

*Guidelines: maximum drawdown < 10%, drawdown duration < 4 months, Sharpe ≥ 0.6, daily volatility < 1%, stress-period return > −15%. The professor described them as guides, not hard limits.*

### 8.2 Reading the windows honestly

- **F5 beat SPY in the three out-of-sample windows** (A +14.9 points, B +7.2 points, C +7.9 points) and had a smaller drawdown than SPY in both stress windows and in OOS B. It meets every guideline in A and C.
- **OOS B (2022) is a real loss.** It was a rate-driven bear market in which the crowd's technology leaders fell most. The cap cut exposure to 47% on average, which is why F5 lost 13.0% against SPY's 20.2%. A long-only strategy cannot make money in a six-month bear market. Making money there would require the short leg discussed in Section 10.
- **The two stress windows end near zero for the same reason as Covid in Section 6.4:** the rule steps out in the fall and steps back in after the rebound has begun. Both are well inside the −15% stress limit. F5's drawdown was 14.4% against SPY's 33.7% in Covid and 14.6% against 18.8% in 2025.
- **A 10% drawdown limit is not met in-sample either.** F5's 13.6% in-sample drawdown came from the Q4-2018 fall, when SPY lost 19.4%. Meeting 10% in every window would require holding about half the stock exposure, which would also halve the return. We chose not to target the guideline at the cost of the strategy's purpose. As agreed with the professor, the in-sample period is where the strategy is judged, and out-of-sample results are reported, not tuned.

### 8.3 Why the two ways of starting matter

Each course window starts from cash. F5's first book is bought on the first trading day and its volatility cap has no history of the book yet. A strategy that is already running enters the same dates holding a book sized for the risk it has seen. The table cuts the same dates out of the long runs (2010–2019 and 2020–2026):

| Window | From cash: return / Sharpe / MDD | Inside the long run: return / Sharpe / MDD |
|---|---|---|
| In-sample 2015–2019 | +75.3% / 0.97 / 13.6% | +77.8% / 0.99 / 13.6% |
| OOS A, 2024 H1 | +30.4% / 3.73 / 4.5% | +29.7% / 3.90 / 4.2% |
| OOS B, Apr–Sep 2022 | −13.0% / −2.15 / 13.3% | −13.2% / −2.17 / 13.8% |
| OOS C, May–Oct 2026 | +13.6% / 1.75 / 7.2% | +10.1% / 1.29 / 6.4% |
| Covid, Feb–Jul 2020 | −1.9% / −0.14 / 14.4% | +0.6% / 0.12 / 14.4% |
| Liberation Day, 2025 H1 | −1.5% / −0.38 / 14.6% | +0.1% / −0.16 / 15.5% |

The two ways of starting agree to within a few points. Inside the long run both stress windows end slightly positive.

---

## 9. A longer horizon and other market regimes

The guidelines offer a bonus for showing how a strategy behaves over a longer horizon or in a different regime. We ran F5, unchanged, on two other periods. Neither was used to choose a version.

| | 2000–2009 (top 500 by dollar volume) | 2020-01 to 2026-12 (S&P 500) |
|---|---|---|
| Regime | two bear markets: dot-com and the global financial crisis | Covid crash and rebound, 2022 rate shock, AI-led rally |
| F5 annual return / SPY | +1.1% / −1.0% | +15.7% / +14.4% |
| F5 Sharpe / F3 / SPY | 0.11 / 0.10 / 0.04 | 0.93 / 1.07 / 0.63 |
| F5 max drawdown / F3 / SPY | **39.9%** / 48.5% / 55.2% | **19.5%** / 20.2% / 33.7% |
| F5 daily volatility / SPY | 0.82% / 1.37% | 0.86% / 1.27% |
| F5 average stock exposure | 74% | 80% |

*Before 2010 index membership is not available in QuantConnect, so the 2000–2009 run uses the 500 most traded U.S. stocks with fundamentals and a price above USD 5. The sectors, ranking and risk rules are unchanged.*

![Figure 5. 2000–2009: F5, F3, the panic junk hedge (B4), the regime switch (G2) and SPY.](../final_f5/figures/equity_bear.png)

*Reading.*
- **2000–2009 is the regime in which a long-only attention strategy is most exposed.** The crowd itself was the bubble. F5 still lost less than the index and less than F3, because the fundamental checks kept it away from profitless internet names and because the cap held about three quarters of the book on average. But a long-only book cannot make money in a decade in which the market loses money twice.
- **2020–2026 is a crowd-led rally.** A few large technology names drove the index, and F3 followed them more closely. F5 gave up about five points a year against F3 for a lower drawdown, which is the trade its design announces. F5 still beat SPY's return and Sharpe ratio by a wide margin.
- **The drawdown reduction holds in every regime.** F5's maximum drawdown is lower than F3's in all three long periods. This is the most consistent result we have, and it is the result the two risk models were built to deliver.
