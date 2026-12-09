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

---

## 10. Discussion: what the long book cannot do, and the future route

### 10.1 PCA: in a panic, the crowd moves as one

PCA is not a trading rule in F5. It is the diagnostic that explains the limits of a long-only book. Each month the final code takes the 63-day daily returns of the 100 most traded stocks, computes their correlation matrix and records the share of total variance explained by the first principal component (PC1). PC1 is in effect the market factor. A high PC1 share means the crowd's stocks are moving together, and diversification inside the crowd has disappeared. Kritzman, Li, Page and Rigobon (2011) use the same quantity, which they call the absorption ratio, as a measure of systemic risk.

| Period | PC1 share, calm months | PC1 share, panic months | Panic months |
|---|---|---|---|
| 2010-2019 | 35% | 54% | 12 of 120 |
| 2020-2026 | 29% | 42% | 12 of 84 |
| All months | 32% | 48% | 24 of 204 |

*Panic = SPY below its 200-day average and SPY's 21-day volatility above 15% at the start of the month.*

![Figure 6. Top: PC1 share of the 100 most traded stocks' correlation. Bottom: effective number of independent bets of the book with F5's and F3's weights.](../final_f5/figures/pca_bets.png)

Three conclusions follow.

1. **Diversification inside the long book fails exactly when it is needed.** In panic months the market factor explains about 48% of the crowd's co-movement, against 32% in calm months. No choice among the crowd's long positions avoids that factor. This is why F5's main defence in a panic is the cap, which shrinks the whole book, rather than a change of names.
2. **HRP still adds diversification in normal times.** With F5's weights the book carries 3.0 effective independent bets on average, against 2.5 with F3's attention-only weights, out of 15 names. The largest single weight falls from 18% to 14% on average.
3. **Why Round 11 removed PC1.** When we clustered the 100 most traded stocks into themes (versions A2–A4), we first removed PC1. Otherwise the clustering found only "the market" and a few outliers. The themes that remained were real (technology, healthcare and staples, financials, energy, utilities) but did not improve on the sectors, so the sectors stayed.

PCA points to the next step: in a true bear market the protection has to come from something whose return is *opposite* to PC1, that is, from a short position.

### 10.2 The opposite side: short attention without support

F5 is long the crowd's attention when fundamentals support it. The opposite position is short the crowd's attention when fundamentals do *not* support it. This is the "junk" basket: the 10 most traded names outside financials and real estate with the weakest within-sector rank of gross profitability and low accruals. The literature says this is where mispricing is largest, because shorting is costly (Stambaugh, Yu and Yuan 2012). Crowd-following strategies also crash in panic states after market declines (Daniel and Moskowitz 2016). Three ways of using it were tested, each with 0.5% a year of borrowing cost:

| Version | Short leg on when | 2010–19 Sharpe / MDD | 2000–09 Sharpe / MDD | 2020–26 Sharpe / MDD | 2002 / 2008 return |
|---|---|---|---|---|---|
| **F5** (main) | never | **1.122 / 13.6%** | 0.112 / 39.9% | 0.934 / 19.5% | −14.8% / −19.5% |
| F3 | never | 1.073 / 17.1% | 0.102 / 48.5% | 1.069 / 20.2% | −15.8% / −22.8% |
| B3 (Round 11) | always, 30% of the book | 1.063 / 15.7% | −0.086 / 49.9% | 1.111 / 19.6% | −14.2% / −23.2% |
| B4 (Round 11) | in every panic, sized to the book's beta | 0.872 / 17.4% | **0.310 / 32.2%** | 1.031 / 22.1% | **−1.9% / +4.5%** |
| G2 (Round 14) | panic **and** more than half of the crowd reporting lower earnings | 1.077 / 16.6% | 0.145 / 42.0% | 1.055 / 20.5% | **+3.2%** / −22.8% |

*Reading.*
- **B4 is the bear-market strategy.** In 2008 it earned +4.5% while F3 lost 22.8% and SPY lost 36.8%. Over 2000–2009 it had the best Sharpe ratio and the smallest drawdown of all versions. But in 2010–2019 every panic was a V-shaped correction (2010, 2011, 2015–16, 2018). Each time the hedge went on near the low and lost as the market rebounded, and B4's in-sample Sharpe fell to 0.87.
- **B3 pays insurance all the time.** The junk names rose with the market for most of the decade, so an always-on short cost return (11.7% a year against F3's 14.4%) for a small reduction of risk. In 2000–2002 the junk names were the crowd's darlings and the short leg lost too.
- **G2 asks the economic question, whether this panic is a bust.** It shorts only when the panic comes with falling earnings across the crowd. In 2001–02 the earnings signal turned in November 2001 and G2 earned +3.2% in 2002. In 2008 the earnings were filed too late: the share of the crowd with falling trailing earnings stayed between 26% and 39% until May 2009, after the market's low, and the hedge never acted. From 2010 to 2019 it was on for a single day (28 June 2016, after the Brexit vote; 1 of 2,516 sessions). Its in-sample result is therefore almost exactly F3's: correct, but untested.

**Perhaps this works well in a bear market, but we are not using it.** Our data period is dominated by V-shaped recoveries: 2010, 2011, 2015–16, 2018, 2020, 2022–23 and 2025. In those, a short leg pays for insurance that is never claimed. With one bust caught (2002) and one missed (2008), we are not sure how to judge it. Twenty-seven years of data with two busts in them cannot validate a rule designed for an event that happens about once a decade. The registered Round 14 protocol would have adopted G2 on its in-sample Sharpe (0.976 against F5's 0.971), but the difference comes from a part that acted on only one in-sample day. We kept F5, the version whose every rule acted and can be judged in-sample.

**The future route.** The weak point of every version is timing: price signals (B4) cannot tell a scare from a bust, and filed earnings (G2) arrive too late. The natural next test is a faster fundamental signal: analyst earnings revisions, which lead filed earnings by one to two quarters, or credit spreads, which Round 10 found helpful in 2008. Each would be registered and judged on whether it separates 2002 and 2008 from 2011, 2015, 2018 and 2020.

### 10.3 The sectors' contributions

The professor's first question was about sectors. The final code records, every month, each sector's budget and its contribution to the stock book's return: the weight of each name at the start of the month × its price return over the month, summed by sector.

| Sector (2010–2019, in-sample) | Average budget | Sum of monthly contributions | Contribution per point of budget |
|---|---|---|---|
| Technology | 39% | +54 points | 1.39 |
| Healthcare | 24% | +32 points | 1.31 |
| Communication Services | 17% | +22 points | 1.29 |
| Consumer Defensive | 14% | +24 points | 1.70 |
| Utilities | 6% | +12 points | 2.21 |
| Total | 100% | +144 points | |

*The contributions are those of the stock book before the volatility cap and costs. They add up to the book's arithmetic return, not to the strategy's compounded return.*

![Figure 7. Each sector's share of the five sectors' 63-day dollar volume, monthly.](../final_f5/figures/sector_budget.png)

Every sector contributed positively. Technology has the largest budget because the crowd trades it most, and it contributed the most. The budget follows the money: technology's share of the budget ranged from 27% to 72% across the months of our runs. The sector structure does what the professor asked: it runs the same idea inside each sector, and it limits how far one sector can take over the book.

---

## 11. Why it may work in live trading

We have about two decades of backtests and no long live record. Four arguments do not depend on the backtest.

1. **The mechanisms are structural, not statistical.** Attention concentrates in a few names because attention is scarce, and that will not change. Profitable, cash-backed earnings persist because accounting accruals reverse. Volatility clusters because information arrives in bursts. None of these needs a parameter estimated on 2010–2019 to stay true.
2. **The machine learning is fitted every day on the strategy's own recent data.** HRP and HAR are refitted from the last 252 days each time they are used. They need no training period and carry no coefficient learned in the backtest. In live trading they will adapt to whatever correlations and volatility the next year brings, as they did in every year of the backtest.
3. **Learning risk generalises better than learning returns.** In our own research every model of returns failed out of its sample, and both models of risk passed. This matches the literature: volatility forecasts work across markets and decades (Corsi 2009), while most return anomalies decay after publication (McLean and Pontiff 2016).
4. **It trades only the most liquid U.S. stocks, once a month, at market-on-close.** At USD 10 million each name is a tiny fraction of daily volume, so live fills should match the backtest's closing prices closely. The 10 bp cost per side is conservative for these stocks.

*What could break it.*
- A long bear market led by the crowd's own names, as in 2000–2002. F5 would lose less than the market but would not make money.
- A market in which attention stops paying, for example if dollar volume becomes dominated by passive flows that carry no information about individual firms.
- Rapid V-shaped crashes, in which any rule that waits for evidence re-enters late (Section 6.4).

We report these risks rather than tune them away.

---

## 12. Implementation and code

### 12.1 The QuantConnect project

The final strategy is one Python file, `main.py` (≈ 820 lines), in the QuantConnect project **"Math585 F5 Final (Attention DV, HRP, HAR)"** (project id 40728674). It is organised in layers that match this report:
- parameters, each with its reason;
- ML 1: `hrp_weights`;
- ML 2: `har_forecast`;
- point-in-time fundamentals and sector helpers;
- the algorithm: universe, daily driver, Layer 1 book, Layer 2 cap, orders, report.

Running the file with no parameters runs the in-sample period (2010–2019) with the S&P 500 universe and USD 10 million. The optional parameters `start`, `end` and `universe` select the other periods.

### 12.2 Verification

The final file was written from the delivered F3 file by adding the two ML functions and the reporting diagnostics. It was then checked day by day against the research engine's F5 runs. Every daily return and every daily exposure is identical (largest difference 0) in:
- the Covid window (126 days);
- OOS A (125 days);
- OOS B (126 days);
- OOS C (127 days) and the Liberation Day window (123 days);
- the full 2020–2026 run (1,740 days);
- the full 2010–2019 in-sample run (2,516 days);
- the 2000–2009 run (running at the time of writing; the research run is in Appendix C).

The research engine, with all its options, stays in the repository for reproducibility (`round13/code`, `round14/code`).

### 12.3 Look-ahead control

- **Signals.** Every signal uses data up to the previous close. Orders are placed at 10:00 and filled at the close.
- **Fundamentals.** Fundamental data are used only after their filing date.
- **HAR fit.** The HAR regression uses only days whose 21-day target window has already ended.
- **HRP fit.** HRP uses the 252 days before the rebalance.
- **Universe.** The S&P 500 universe is QuantConnect's point-in-time constituent list, so stocks that later left the index are included while they were members.

### 12.4 Costs

Every order pays 10 bp of traded value, the T-bill ETF included. Total costs over 2010–2019 were USD 0.83 million, about 0.4% of average equity per year. The trade band (0.10) and the keep rule (2 × slots) exist to keep these costs low. F5 trades slightly more than F3 (USD 0.79 million) because HRP weights change when correlations change.

---

## 13. Limitations

- **The Sharpe improvement over F3 is not statistically significant** (Section 4.4). Our claim is about drawdowns and consistency.
- **One post-hoc rule.** The maximum in the cap was added after seeing the Covid result of F5a. It has no parameter and was run once on all periods, but it was not registered in advance.
- **The sector set was chosen with 2020–2026 visible.** In Round 9 the eight combinations of sectors, number of names and sizing were defined on 2010–2019 before being run on 2020–2026, but the team picked F3 among them after seeing both periods. The years since 2020 are therefore not an untouched test of the sector step.
- **2000–2009 uses a different universe** (the 500 most traded stocks), because index membership before 2010 is not available on the platform.
- **The out-of-sample windows do not meet the 10% drawdown and 4-month duration guidelines.** In-sample the maximum drawdown is 13.6%.
- **Short six-month windows started from cash** penalise any strategy whose risk control needs history (Section 8.3).
- **The bear-market extension** (Section 10) rests on one bust caught (2002) and one missed (2008). We cannot validate it on our data.
- **Capacity has not been measured.** At USD 10 million it is not a constraint for these stocks; at several billion it would need a study of market impact.

---

## 14. Conclusion

F5 follows the market's attention.
- **Dollar volume** decides which sectors and which stocks matter.
- **Gross profitability and low accruals** decide which of them to trust.
- **Two learned risk models** decide how much to hold: HRP for each name, HAR for the whole book.

Each rule answers one question, with a reason from markets and the literature that does not rely on the backtest.

In its in-sample period, 2010–2019, F5 earned the market's return with a Sharpe ratio of 1.12 against 0.90, a maximum drawdown of 13.6% against 19.3%, a daily volatility of 0.72% and a daily 95% VaR of 1.2%. It met the 0.6 Sharpe guideline in four 12-month windows out of five and lost money in one year of ten. Its drawdowns were lower than F3's in every long period, including the bear decade of 2000–2009 and the crowd-led rally of 2020–2026. What it gives up, return when a few crowd names lead, is what its design says it will give up.

The opposite side of the idea, selling short the crowd's names that lack fundamental support, may be what turns the strategy into a bear-market strategy. Our data are dominated by V-shaped recoveries, and we cannot yet judge it. It is where we would go next.

---

## Team roles

| Member | Role and responsibility |
|---|---|
| **Zhengyue Guo** | ML method and risk control: the HRP and HAR risk models, the volatility cap and its re-entry rule, the risk statistics and verification of the final code |
| **Haici Song** | Long strategy and testing: the attention and fundamentals selection (F1 to F3), the sector structure, and the long-only backtests |
| **Ethan Cheng** | Short-long and testing: the hedge and short-leg designs (B1–B5, F4), the panic and regime-switch tests (Round 14) and their backtests |
| **Advait Bhaskar Pandit** | Reasoning and test support: the literature behind each indicator, the narrative and parameter reasoning, and support for the test programme |

## Statement on the use of AI tools

We used AI assistants (large language models) to discuss design ideas, to help write and debug the QuantConnect code, to run and summarise the backtest programme, and to help draft this report. The research direction, the design choices and the final decisions were made by the team. All code, results and text produced with AI assistance were reviewed by team members, and every number in this report was recomputed from the backtests' daily series by the scripts in `final_f5/analysis`.

---

## References

- Amihud, Y. (2002). Illiquidity and stock returns: cross-section and time-series effects. *Journal of Financial Markets*, 5(1), 31–56. https://doi.org/10.1016/S1386-4181(01)00024-6
- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2019). Quality minus junk. *Review of Accounting Studies*, 24(1), 34–112. https://doi.org/10.1007/s11142-018-9470-2
- Barber, B. M., & Odean, T. (2008). All that glitters: the effect of attention and news on the buying behavior of individual and institutional investors. *Review of Financial Studies*, 21(2), 785–818. https://doi.org/10.1093/rfs/hhm079
- Beber, A., Brandt, M. W., & Kavajecz, K. A. (2011). What does equity sector orderflow tell us about the economy? *Review of Financial Studies*, 24(11), 3688–3730. https://doi.org/10.1093/rfs/hhr067
- Choueifaty, Y., & Coignard, Y. (2008). Toward maximum diversification. *The Journal of Portfolio Management*, 35(1), 40–51. https://doi.org/10.3905/JPM.2008.35.1.40
- Corsi, F. (2009). A simple approximate long-memory model of realized volatility. *Journal of Financial Econometrics*, 7(2), 174–196. https://doi.org/10.1093/jjfinec/nbp001
- Da, Z., Engelberg, J., & Gao, P. (2011). In search of attention. *The Journal of Finance*, 66(5), 1461–1499. https://doi.org/10.1111/j.1540-6261.2011.01679.x
- Daniel, K., & Moskowitz, T. J. (2016). Momentum crashes. *Journal of Financial Economics*, 122(2), 221–247. https://doi.org/10.1016/j.jfineco.2015.12.002
- Ehsani, S., Harvey, C. R., & Li, F. (2023). Is sector neutrality in factor investing a mistake? *Financial Analysts Journal*, 79(3), 95–117. https://doi.org/10.1080/0015198X.2023.2196931
- Engle, R. F. (1982). Autoregressive conditional heteroscedasticity with estimates of the variance of United Kingdom inflation. *Econometrica*, 50(4), 987–1007. https://doi.org/10.2307/1912773
- Fama, E. F., & French, K. R. (2015). A five-factor asset pricing model. *Journal of Financial Economics*, 116(1), 1–22. https://doi.org/10.1016/j.jfineco.2014.10.010
- French, K. R., Schwert, G. W., & Stambaugh, R. F. (1987). Expected stock returns and volatility. *Journal of Financial Economics*, 19(1), 3–29. https://doi.org/10.1016/0304-405X(87)90026-2
- Gervais, S., Kaniel, R., & Mingelgrin, D. H. (2001). The high-volume return premium. *The Journal of Finance*, 56(3), 877–919. https://doi.org/10.1111/0022-1082.00349
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & Van Hemert, O. (2018). The impact of volatility targeting. *The Journal of Portfolio Management*, 45(1), 14–33. https://doi.org/10.3905/jpm.2018.45.1.014
- Kaminski, K. M., & Lo, A. W. (2014). When do stop-loss rules stop losses? *Journal of Financial Markets*, 18, 234–254. https://doi.org/10.1016/j.finmar.2013.07.001
- Kritzman, M., Li, Y., Page, S., & Rigobon, R. (2011). Principal components as a measure of systemic risk. *The Journal of Portfolio Management*, 37(4), 112–126. https://doi.org/10.3905/jpm.2011.37.4.112
- Ledoit, O., & Wolf, M. (2008). Robust performance hypothesis testing with the Sharpe ratio. *Journal of Empirical Finance*, 15(5), 850–859. https://doi.org/10.1016/j.jempfin.2008.03.002
- Lee, C. M. C., & Swaminathan, B. (2000). Price momentum and trading volume. *The Journal of Finance*, 55(5), 2017–2069. https://doi.org/10.1111/0022-1082.00280
- López de Prado, M. (2016). Building diversified portfolios that outperform out of sample. *The Journal of Portfolio Management*, 42(4), 59–69. https://doi.org/10.3905/jpm.2016.42.4.059
- McLean, R. D., & Pontiff, J. (2016). Does academic research destroy stock return predictability? *The Journal of Finance*, 71(1), 5–32. https://doi.org/10.1111/jofi.12365
- Moreira, A., & Muir, T. (2017). Volatility-managed portfolios. *The Journal of Finance*, 72(4), 1611–1644. https://doi.org/10.1111/jofi.12513
- Morningstar (2019). *Morningstar Global Equity Classification Structure*. Morningstar, Inc., July 2019. https://advisor.morningstar.com/Enterprise/VTC/MorningstarGlobalEquityClassStructure2019v3.pdf
- Novy-Marx, R. (2013). The other side of value: the gross profitability premium. *Journal of Financial Economics*, 108(1), 1–28. https://doi.org/10.1016/j.jfineco.2013.01.003
- Politis, D. N., & Romano, J. P. (1994). The stationary bootstrap. *Journal of the American Statistical Association*, 89(428), 1303–1313. https://doi.org/10.1080/01621459.1994.10476870
- Siegel, J. J. (1998). *Stocks for the Long Run* (2nd ed.). McGraw-Hill.
- Sloan, R. G. (1996). Do stock prices fully reflect information in accruals and cash flows about future earnings? *The Accounting Review*, 71(3), 289–315. https://doi.org/10.2308/tar-9608042309
- Stambaugh, R. F., Yu, J., & Yuan, Y. (2012). The short of it: investor sentiment and anomalies. *Journal of Financial Economics*, 104(2), 288–302. https://doi.org/10.1016/j.jfineco.2011.12.001

---

## Appendix A. Full rule specification

**A.1 The monthly book (first trading day of each month, 10:00 a.m., data up to the prior close)**

1. Universe: the S&P 500 constituents of the day with a full year (252 days) of closes. Where a company has two share classes in the index, the class with the higher dollar volume is kept. For 2000–2009 the 500 stocks with the largest dollar volume are used instead, because index membership is not available before 2010 in our data.
2. Dollar volume: the average of close × volume over the last 63 trading days.
3. Sectors: technology, communication services, healthcare, consumer defensive and utilities (Morningstar sector codes). Stocks of the other six sectors are never held.
4. Sector budget: the dollar volume of all eligible stocks of the sector divided by the total of the five sectors.
5. Slots: each sector's quota is 15 × its budget, at least one name; the remaining slots go to the largest remainders.
6. Pool: the sector's ⌈slots × 10 / 3⌉ most traded stocks.
7. Ranks within the pool, as percentiles: dollar volume; gross profit / total assets; minus accruals, where accruals = (net income − operating cash flow) / average total assets. Annual report data, used only after the filing date; a missing value gets 0.5.
8. Composite = 0.50 × dollar-volume rank + 0.25 × gross-profitability rank + 0.25 × low-accruals rank.
9. Keep rule: a holding stays while its composite rank is within 2 × the sector's slots. The other slots go to the best-ranked names not held.
10. Attention weight: within each sector proportional to dollar volume, scaled to the sector's budget.
11. HRP weight (ML 1): from the 252 daily returns of the 15 names, correlation distance d = √((1 − ρ)/2), single-linkage tree, quasi-diagonal order, recursive bisection with inverse-variance allocation (López de Prado 2016).
12. Final weight: √(attention weight × HRP weight), normalised to 1, no name above 20%; the excess is spread over the other names in proportion to their weights.

**A.2 The volatility cap (every trading day, 10:00 a.m.)**

1. Daily returns of the current book at its target weights: the last 252 days.
2. σ₂₁: their standard deviation over the last 21 days, annualised with √252.
3. HAR forecast (ML 2): least-squares fit of log σ over the next 21 days on log σ over the last 5, 21 and 63 days, on the past 252 days whose 21-day target has already ended (Corsi 2009). The fitted value for today, annualised.
4. Target exposure = min(1, 0.15 / max(HAR forecast, σ₂₁)).
5. On the first trading day of the month the exposure is set to the target. On other days it is changed only if the target differs from the exposure in force by more than 0.10.
6. Money not in stocks is held in BIL (1–3 month Treasury bills). There is no leverage and no short position.

**A.3 Execution and costs**

Decisions are taken at 10:00 a.m. from data up to the previous close; orders are market-on-close. Every trade, BIL included, pays 10 bp of traded value. The account starts with USD 10 million.

---

## Appendix B. Full statistics of every tested version

Returns are annualised over each window (short windows are annualised too, so read them with care). VaR and CVaR are one-day, historical, as a share of equity. A1 = F5's selection with HRP weights only; B3 = F3 with an always-on short of 30% in the junk basket; B4 = F3 with a panic-only, beta-sized junk short; F4 = HRP weights with the junk short; G1, G2 = Round 14 regime switches; G5 = F5 with the B4 hedge.

**IS 2010-2019 (granted)**

| Strategy | Return / yr | Sharpe | Sortino | Max DD | Longest DD (months) | Daily vol | VaR 95% | CVaR 95% | Beta |
|---|---|---|---|---|---|---|---|---|---|
| F5 | 13.4% | 1.12 | 1.60 | 13.6% | 8.3 | 0.72% | 1.16% | 1.70% | 0.69 |
| F3 | 14.4% | 1.07 | 1.52 | 17.1% | 13.6 | 0.81% | 1.31% | 1.91% | 0.75 |
| A1 | 13.5% | 1.16 | 1.66 | 11.4% | 7.6 | 0.70% | 1.08% | 1.63% | 0.66 |
| B3 | 11.7% | 1.06 | 1.53 | 15.7% | 13.4 | 0.66% | 1.08% | 1.51% | 0.53 |
| B4 | 11.0% | 0.87 | 1.23 | 17.4% | 19.8 | 0.78% | 1.27% | 1.83% | 0.56 |
| F4 | 10.0% | 1.13 | 1.65 | 12.6% | 14.8 | 0.53% | 0.85% | 1.18% | 0.38 |
| G2 | 14.3% | 1.08 | 1.53 | 16.6% | 13.6 | 0.81% | 1.31% | 1.89% | 0.75 |
| G1 | 13.4% | 1.04 | 1.47 | 15.8% | 13.8 | 0.78% | 1.27% | 1.85% | 0.72 |
| G5 | 10.1% | 0.92 | 1.29 | 14.7% | 18.9 | 0.67% | 1.08% | 1.59% | 0.50 |
| SPY | 13.5% | 0.90 | 1.27 | 19.3% | 9.2 | 0.93% | 1.54% | 2.31% | 1.00 |

**course IS 2015-2019**

| Strategy | Return / yr | Sharpe | Sortino | Max DD | Longest DD (months) | Daily vol | VaR 95% | CVaR 95% | Beta |
|---|---|---|---|---|---|---|---|---|---|
| F5 | 11.9% | 0.97 | 1.36 | 13.6% | 8.3 | 0.71% | 1.14% | 1.72% | 0.75 |
| F3 | 13.2% | 0.96 | 1.34 | 17.1% | 13.6 | 0.81% | 1.31% | 1.96% | 0.84 |
| A1 | 12.7% | 1.06 | 1.52 | 11.5% | 7.7 | 0.69% | 1.08% | 1.63% | 0.71 |
| B3 | 10.9% | 0.91 | 1.29 | 15.7% | 13.4 | 0.70% | 1.15% | 1.63% | 0.65 |
| F4 | 9.2% | 0.93 | 1.35 | 13.2% | 14.8 | 0.56% | 0.92% | 1.27% | 0.47 |
| G2 | 13.4% | 0.98 | 1.36 | 16.6% | 13.6 | 0.81% | 1.31% | 1.96% | 0.83 |
| G1 | 11.9% | 0.90 | 1.25 | 15.8% | 13.8 | 0.78% | 1.28% | 1.92% | 0.80 |
| G5 | 9.5% | 0.81 | 1.12 | 14.7% | 14.1 | 0.68% | 1.08% | 1.65% | 0.59 |
| SPY | 11.6% | 0.82 | 1.14 | 19.3% | 9.0 | 0.85% | 1.41% | 2.16% | 1.00 |

**2000-2009 (top 500)**

| Strategy | Return / yr | Sharpe | Sortino | Max DD | Longest DD (months) | Daily vol | VaR 95% | CVaR 95% | Beta |
|---|---|---|---|---|---|---|---|---|---|
| F5 | 1.1% | 0.11 | 0.16 | 39.9% | 86.1 | 0.83% | 1.34% | 1.79% | 0.48 |
| F3 | 0.8% | 0.10 | 0.14 | 48.5% | 90.3 | 0.94% | 1.53% | 2.03% | 0.53 |
| A1 | 0.4% | 0.07 | 0.10 | 40.1% | 80.9 | 0.87% | 1.43% | 1.93% | 0.52 |
| B3 | -1.7% | -0.09 | -0.12 | 49.9% | 117.1 | 0.87% | 1.39% | 1.93% | 0.44 |
| B4 | 4.0% | 0.31 | 0.44 | 32.2% | 81.5 | 0.92% | 1.55% | 2.02% | 0.18 |
| F4 | -0.4% | -0.01 | -0.01 | 24.7% | 90.8 | 0.77% | 1.26% | 1.71% | 0.32 |
| G2 | 1.5% | 0.14 | 0.20 | 42.0% | 79.6 | 0.94% | 1.55% | 2.07% | 0.47 |
| G1 | 2.5% | 0.21 | 0.30 | 35.1% | 78.1 | 0.86% | 1.40% | 1.86% | 0.43 |
| G5 | 3.1% | 0.26 | 0.37 | 24.2% | 71.6 | 0.81% | 1.34% | 1.78% | 0.17 |
| SPY | -1.0% | 0.04 | 0.06 | 55.2% | 79.1 | 1.37% | 2.15% | 3.22% | 1.00 |

**2020-2026**

| Strategy | Return / yr | Sharpe | Sortino | Max DD | Longest DD (months) | Daily vol | VaR 95% | CVaR 95% | Beta |
|---|---|---|---|---|---|---|---|---|---|
| F5 | 15.7% | 0.93 | 1.32 | 19.5% | 17.0 | 0.86% | 1.31% | 1.99% | 0.57 |
| F3 | 20.4% | 1.07 | 1.54 | 20.2% | 16.6 | 1.01% | 1.60% | 2.30% | 0.62 |
| A1 | 12.9% | 0.75 | 1.05 | 21.6% | 18.8 | 0.87% | 1.35% | 2.03% | 0.55 |
| B3 | 20.3% | 1.11 | 1.67 | 19.6% | 16.4 | 0.96% | 1.45% | 2.02% | 0.52 |
| B4 | 19.3% | 1.03 | 1.48 | 22.1% | 16.9 | 0.99% | 1.55% | 2.24% | 0.35 |
| F4 | 9.9% | 0.59 | 0.84 | 16.8% | 23.7 | 0.80% | 1.27% | 1.79% | 0.34 |
| G2 | 19.9% | 1.06 | 1.51 | 20.5% | 16.0 | 1.00% | 1.59% | 2.29% | 0.62 |
| G1 | 17.9% | 1.04 | 1.49 | 19.0% | 16.7 | 0.90% | 1.40% | 2.07% | 0.56 |
| G5 | 13.7% | 0.83 | 1.16 | 20.6% | 18.7 | 0.84% | 1.27% | 1.95% | 0.28 |
| SPY | 14.4% | 0.63 | 0.89 | 33.7% | 23.3 | 1.27% | 1.77% | 3.03% | 1.00 |

**OOS A 2024H1**

| Strategy | Return / yr | Sharpe | Sortino | Max DD | Longest DD (months) | Daily vol | VaR 95% | CVaR 95% | Beta |
|---|---|---|---|---|---|---|---|---|---|
| F5 | 70.7% | 3.73 | 6.62 | 4.5% | 1.4 | 0.83% | 1.16% | 1.47% | 1.09 |
| F3 | 97.7% | 3.95 | 7.26 | 6.7% | 1.7 | 1.03% | 1.34% | 1.81% | 1.23 |
| A1 | 57.4% | 3.48 | 5.75 | 3.3% | 1.4 | 0.74% | 1.00% | 1.38% | 0.93 |
| B3 | 105.3% | 4.45 | 8.82 | 3.7% | 1.4 | 0.96% | 1.12% | 1.49% | 0.95 |
| F4 | 50.8% | 3.63 | 6.04 | 2.6% | 1.3 | 0.63% | 0.93% | 1.18% | 0.48 |
| G2 | 97.7% | 3.95 | 7.26 | 6.7% | 1.7 | 1.03% | 1.34% | 1.81% | 1.23 |
| SPY | 33.6% | 2.29 | 3.62 | 5.4% | 1.6 | 0.67% | 1.00% | 1.35% | 1.00 |

**OOS B 2022 Apr-Sep**

| Strategy | Return / yr | Sharpe | Sortino | Max DD | Longest DD (months) | Daily vol | VaR 95% | CVaR 95% | Beta |
|---|---|---|---|---|---|---|---|---|---|
| F5 | -24.2% | -2.15 | -2.62 | 13.3% | 5.9 | 0.82% | 1.40% | 2.03% | 0.50 |
| F3 | -26.5% | -1.99 | -2.52 | 14.7% | 5.9 | 0.97% | 1.69% | 2.28% | 0.58 |
| A1 | -31.9% | -2.32 | -2.77 | 17.9% | 5.9 | 1.04% | 2.25% | 2.69% | 0.60 |
| B3 | -26.9% | -2.05 | -2.59 | 15.1% | 5.9 | 0.96% | 1.55% | 2.24% | 0.54 |
| F4 | -29.8% | -2.29 | -2.72 | 17.8% | 5.8 | 0.97% | 2.07% | 2.47% | 0.50 |
| G2 | -26.3% | -2.01 | -2.53 | 14.6% | 5.9 | 0.96% | 1.59% | 2.22% | 0.57 |
| SPY | -36.4% | -1.72 | -2.18 | 21.1% | 5.9 | 1.58% | 3.28% | 3.73% | 1.00 |

**OOS C 2026 May-Oct**

| Strategy | Return / yr | Sharpe | Sortino | Max DD | Longest DD (months) | Daily vol | VaR 95% | CVaR 95% | Beta |
|---|---|---|---|---|---|---|---|---|---|
| F5 | 28.9% | 1.75 | 2.66 | 7.2% | 3.1 | 0.81% | 1.21% | 1.58% | 0.90 |
| F3 | 30.5% | 1.44 | 2.16 | 6.9% | 2.5 | 1.07% | 1.46% | 2.23% | 1.04 |
| A1 | 34.1% | 1.88 | 2.86 | 9.7% | 2.5 | 0.90% | 1.25% | 1.95% | 0.73 |
| B3 | 34.6% | 1.69 | 2.70 | 6.1% | 3.1 | 1.02% | 1.36% | 1.97% | 0.89 |
| F4 | 24.9% | 1.33 | 1.89 | 10.6% | 3.2 | 0.93% | 1.67% | 2.11% | 0.02 |
| G2 | 30.5% | 1.44 | 2.16 | 6.9% | 2.5 | 1.07% | 1.46% | 2.23% | 1.04 |
| SPY | 11.6% | 0.66 | 0.95 | 4.5% | 2.0 | 0.77% | 1.23% | 1.63% | 1.00 |

**Stress Covid 2020 Feb-Jul**

| Strategy | Return / yr | Sharpe | Sortino | Max DD | Longest DD (months) | Daily vol | VaR 95% | CVaR 95% | Beta |
|---|---|---|---|---|---|---|---|---|---|
| F5 | -3.7% | -0.14 | -0.18 | 14.4% | 5.4 | 1.17% | 2.16% | 3.32% | 0.35 |
| F3 | 3.8% | 0.26 | 0.34 | 15.0% | 5.4 | 1.19% | 2.11% | 3.24% | 0.35 |
| A1 | -4.0% | -0.16 | -0.20 | 14.3% | 5.4 | 1.18% | 2.01% | 3.11% | 0.35 |
| B3 | 12.4% | 0.72 | 1.01 | 10.6% | 4.6 | 1.10% | 1.68% | 2.52% | 0.27 |
| F4 | 10.4% | 0.61 | 0.94 | 7.5% | 2.7 | 1.11% | 1.37% | 2.23% | 0.27 |
| G2 | 1.0% | 0.11 | 0.14 | 15.2% | 5.4 | 1.17% | 2.13% | 3.25% | 0.35 |
| SPY | 5.1% | 0.32 | 0.44 | 33.7% | 5.4 | 2.80% | 4.50% | 6.93% | 1.00 |

**Stress Liberation Day 2025H1**

| Strategy | Return / yr | Sharpe | Sortino | Max DD | Longest DD (months) | Daily vol | VaR 95% | CVaR 95% | Beta |
|---|---|---|---|---|---|---|---|---|---|
| F5 | -3.1% | -0.38 | -0.50 | 14.6% | 4.5 | 1.01% | 1.92% | 2.49% | 0.54 |
| F3 | 5.5% | 0.15 | 0.21 | 13.0% | 5.2 | 1.12% | 1.98% | 2.71% | 0.59 |
| A1 | -8.4% | -0.72 | -0.94 | 15.4% | 4.5 | 1.02% | 1.67% | 2.56% | 0.51 |
| B3 | -4.0% | -0.42 | -0.57 | 13.3% | 5.2 | 1.04% | 1.60% | 2.58% | 0.51 |
| F4 | -17.7% | -1.40 | -1.77 | 15.6% | 4.8 | 1.00% | 1.73% | 2.64% | 0.37 |
| G2 | 6.5% | 0.21 | 0.29 | 12.6% | 5.1 | 1.12% | 1.99% | 2.71% | 0.59 |
| SPY | 12.7% | 0.43 | 0.65 | 18.8% | 4.2 | 1.61% | 1.99% | 3.49% | 1.00 |

---

## Appendix C. QuantConnect runs and files

**Projects.** Final code: "Math585 F5 Final (Attention DV, HRP, HAR)", project 40728674. Research engines: Round 11 (F3, A1–A5, B1–B5), Round 13 (F5a, F5b) and Round 14 (project 40725242, G1–G5). The F3 project of Round 9 (40528275) is unchanged.

**Daily series used in this report** (in `final_f5/data/raw/`, one JSON per run: dates, strategy return, T-bill return, SPY return, stock exposure, volatility estimates and, for the final runs, the monthly books):

| File | Source (project) | Backtest id (first 12 characters) |
|---|---|---|
| `final_CV.json` | Final code, 40728674 | `5c16313d2fcf` |
| `final_L10.json` | Final code, 40728674 | `ff0c7c345f4c` |
| `final_L20.json` | Final code, 40728674 | `695f9da30846` |
| `final_LD.json` | Final code, 40728674 | `38d75adf38db` |
| `final_OA.json` | Final code, 40728674 | `0584c54deed1` |
| `final_OB.json` | Final code, 40728674 | `a4c00d894f64` |
| `final_OC.json` | Final code, 40728674 | `bcfafcd72389` |
| `r11_A0.json` | Round 11 engine | `2ff6606da47a` |
| `r11_A0_CV.json` | Round 11 engine | `df1b2de956f2` |
| `r11_A0_IS.json` | Round 11 engine | `59147dff8dff` |
| `r11_A0_L00.json` | Round 11 engine | `78245038c227` |
| `r11_A0_L20.json` | Round 11 engine | `7ef1816bdfab` |
| `r11_A0_LD.json` | Round 11 engine | `624446800d59` |
| `r11_A0_OA.json` | Round 11 engine | `d1458fce3b04` |
| `r11_A0_OB.json` | Round 11 engine | `7ab7eb651f36` |
| `r11_A0_OC.json` | Round 11 engine | `af0376145e25` |
| `r13_F5b_CV.json` | Round 13 engine | `a187a2200f25` |
| `r13_F5b_IS.json` | Round 13 engine | `72ce4fdbde20` |
| `r13_F5b_L00.json` | Round 13 engine | `9d3cbe892944` |
| `r13_F5b_L10.json` | Round 13 engine | `766db27722cb` |
| `r13_F5b_L20.json` | Round 13 engine | `97c4a27e9c75` |
| `r13_F5b_LD.json` | Round 13 engine | `e815db691d86` |
| `r13_F5b_OA.json` | Round 13 engine | `7de890f1b81f` |
| `r13_F5b_OB.json` | Round 13 engine | `8ebc9a93a10e` |
| `r13_F5b_OC.json` | Round 13 engine | `24ec4c7a43ec` |
| `r14_G2_CV.json` | Round 14, 40725242 | `13daef405d2e` |
| `r14_G2_IS.json` | Round 14, 40725242 | `55208851244e` |
| `r14_G2_L00.json` | Round 14, 40725242 | `fb31ce425847` |
| `r14_G2_L10.json` | Round 14, 40725242 | `ff60f0ba33ed` |
| `r14_G2_L20.json` | Round 14, 40725242 | `fbbdc055f910` |
| `r14_G2_LD.json` | Round 14, 40725242 | `7cf7ae38cc71` |
| `r14_G2_OA.json` | Round 14, 40725242 | `84131cabc9d3` |
| `r14_G2_OB.json` | Round 14, 40725242 | `da5604c92eec` |
| `r14_G2_OC.json` | Round 14, 40725242 | `5a9b74d0254b` |

**Analysis files** (in `final_f5/`): `analysis/metrics.py` computes every statistic in this report from the raw files and writes `data/metrics.csv`, `yearly.csv`, `drawdowns.csv`, `rolling_sharpe.csv` and `bootstrap.csv`; `analysis/diagnostics.py` writes the PCA, effective-bets and sector tables (`monthly_diagnostics.csv`, `sector_contribution.csv`); `analysis/charts.py` draws Figures 1–7. `code/main.py` is the final QuantConnect file.
