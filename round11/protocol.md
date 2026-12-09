# Round 11 protocol: "Follow the crowd when it is calm, hedge the crowd when it panics"

> Written 2026-12-09, before any Round 11 backtest was submitted. Exploration round; F3 stays the main version until the team decides otherwise.
> Numbers already seen when this was written: everything in `final_report_f3/` (F3, F1, the 8 sector combinations, the credit-spread switch, 2000–2009 reference run) and Round 10 (ElasticNet sector scores). Nothing of the variants below.

## 0. The narrative this round tests

**One indicator runs through the strategy: market attention, measured by dollar volume.** Dollar volume tells us where the crowd's money and eyes are. The literature gives three facts about the crowd that together make a strategy:

1. **In calm, rising markets, following attention pays.** Price momentum is stronger among high-volume stocks and in up markets (Hou, Peng & Xiong 2009); high abnormal volume is followed by higher returns (Gervais, Kaniel & Mingelgrin 2001); attention-driven buying is real price pressure (Barber & Odean 2008; Da, Engelberg & Gao 2011).
2. **Attention without fundamentals reverses.** High-volume stocks behave like glamour stocks and their momentum reverses fastest (Lee & Swaminathan 2000); attention-induced price pressure reverses (Da, Engelberg & Gao 2011); the overpriced short leg of anomalies is where mispricing concentrates, because shorting is hard (Stambaugh, Yu & Yuan 2012). Gross profitability (Novy-Marx 2013) and cash-backed earnings (Sloan 1996) are our "fundamental support" test.
3. **When the crowd panics, crowd-following crashes.** Momentum profits depend on the market state (Cooper, Gutierrez & Hameed 2004) and crash in "panic states" — after market declines, when volatility is high (Daniel & Moskowitz 2016).

**History before technology was the crowd.** Each era had its crowd: railroads, radio (1929), the 1960s conglomerates (growth manufactured by acquisitions and flexible accounting — fell ~86% on average in 1969–70), the Nifty Fifty (1972–74, quality franchises bought at any price), energy (1980), the internet (2000), banks and housing (2007). Two regularities repeat: (a) the crowd concentrates in one theme and a book that follows the crowd concentrates with it; (b) the names whose attention was backed by real profits survived the bust (Siegel 1998: Nifty Fifty consumer and pharma franchises kept compounding; conglomerates with accounting-driven earnings did not). Technology today is the current crowd, not a law of nature. So the strategy should **find the crowd from the data each month, require fundamental support, keep any one theme from dominating the book, and hedge the crowd when it panics** — rather than hard-wiring five sectors chosen in 2026.

This turns into two experimental tracks, run separately and then combined.

## 1. Track A — machine learning for diversified selection ("which crowd, how much of each")

The problem: F3's five sectors are chosen with hindsight, its sector budget follows the crowd into bubbles (2000: 77% technology), and half the book sits in five stocks. Round 10 showed that ML predicting *sector returns* finds no signal (12 of 20 ElasticNet fits shrank to zero). This track uses ML for what it is good at in finance: **finding structure in risk** (unsupervised clustering, hierarchical risk parity), plus one supervised ranking model inside the pools.

| ID | Name | Change against F3 (everything else F3) |
|---|---|---|
| A0 | F3 | Baseline, rerun in the same batch |
| A1 | F3 + HRP sizing | The 15 names F3 picks are sized by Hierarchical Risk Parity (López de Prado 2016) on 252-day returns instead of by dollar volume, 20% cap |
| A2 | Crowd clusters, risk budget | Candidates = 100 most traded S&P 500 stocks (all sectors). Hierarchical clustering of their 252-day return correlations (distance √(½(1−ρ)), average linkage) into K = 6 "themes". Theme budget = inverse volatility of the theme's equal-weight basket (risk parity across themes). Slots by largest remainder, ≥1 per theme. In each theme: F3 composite, keep rule, dollar-volume weights, 20% cap |
| A3 | Crowd clusters, attention-tilted risk budget | As A2, theme budget ∝ √(dollar-volume share × inverse-vol share) (attention tilts, risk bounds) |
| A4 | Crowd clusters + HRP | As A3 for selection, the 15 names sized by HRP |
| A5 | Supervised ranking (ML) | F3 sectors and pools; the fixed 0.5/0.25/0.25 composite is replaced by a ridge-regularised linear model refit each month (walk-forward, expanding window, data from the backtest's own past only) on 8 features: dollar-volume rank, attention shock ln(DV21/DV63), 12-1 momentum, 1-month reversal, 63-day volatility, 252-day beta, gross profitability, low accruals; target = next-month return rank inside the pool. Until 24 months of training data exist, the F3 composite is used |

Why K = 6: the 11 GICS sectors collapse into about five or six blocks of co-moving stocks (growth/tech, defensives, financials, energy/materials, industrials/cyclicals, rate-sensitive utilities/REITs). K is not tuned in this round; K = 4 and 8 are run only as neighbours of the finally chosen version.

## 2. Track B — long-short hedge ("hedge the crowd when it panics")

The problem: F3 is long-only; its only protection is the volatility cap, which sells the quality names together with the risk, is slow to rebuild (Covid: SPY +38.9% from 23 March to 30 June 2020, F3 +8.8%), and does little in a slow bear (2022: −16.9%). Round 5 showed that a *permanent* ES short hedges only beta and made drawdowns worse in a tech-specific fall.

**Panic state (fixed in advance):** on each day, from the previous close, panic = SPY below its 200-day average **and** SPY's 21-day annualised volatility above 15% (the long-run average volatility of the market and our volatility target). Intuition: the crowd's long-run trend is broken *and* it is moving faster than normal — the Daniel–Moskowitz state. Calm = not panic.

| ID | Name | Change against F3 |
|---|---|---|
| B1 | Panic beta hedge (SPY) | In panic: short SPY = 63-day beta of the stock book × stock book value. The volatility cap is computed on the hedged book |
| B2 | Panic crowd hedge (sector ETFs) | In panic: short each sector ETF by the stock book's weight in that sector (XLK, XLC [XLK before 2018-06-19], XLV, XLP, XLU, …). Hedges the crowd's theme, not only beta. Cap on the hedged book |
| B3 | Attention-without-support short leg, always on | Short book = the 10 lowest-quality names among the 100 most traded stocks (quality = mean percentile of gross profitability and low accruals), excluding longs, weights by dollar volume (cap 20% of the short book). Short size = 30% of the stock book value. Cap on the long–short book |
| B4 | Same short leg, panic only | As B3, but only in panic, sized at 100% × beta of the long book (relative to the short basket's beta ≈ market) — i.e. the junk basket replaces SPY as the hedge |
| B5 | Panic beta hedge, no cap | As B1 but the volatility cap is switched off: the hedge alone controls the risk (tests whether hedging can replace deleveraging) |

Costs: 10 bp per side on every trade (as F3). Shorts pay a borrow fee charged daily on short market value: 0.50% a year for stocks, 0.25% for ETFs. Gross exposure is bounded below 1.9× (no stock leverage: long stocks ≤ 100% of NAV).

## 3. What is run, in order

1. **Screening, 2010-01-01 to 2019-12-31, one continuous backtest each:** A0–A5, B1–B5 (11 runs). This is the period the professor allows for design.
2. **Selection rule (fixed now):** in each track the version kept is the one with the highest 2010–2019 Sharpe ratio among those whose maximum drawdown is not higher than F3's + 2 points; ties (Sharpe within 0.03) go to the lower maximum drawdown. If no variant beats F3's Sharpe, the track reports that and the combination step uses the variant with the lowest drawdown whose Sharpe is within 0.05 of F3.
3. **The kept A and B, and their combination F4 = A* + B*:** run on 2000-01-01 to 2009-12-31 (universe = 500 most traded stocks, as in the F3 reference run; this is the "before technology became the crowd / after the internet bubble" test), on 2020-01-01 to 2026-12-03 (reference), and on the six course windows each from cash.
4. **Parameter neighbours of F4** (one change at a time, 2010–2019): K = 4 / 8; panic volatility threshold 12% / 20%; trend 100 / 200-day; short size 20% / 50%; hedge ratio 0.5 / 1.0.
5. Statistics: Sharpe differences with paired circular block bootstrap (21-day blocks, 2,000 draws) against F3.

## 4. What is not done

No change to F3's files; no tuning beyond the list above; nothing is called adopted in this file. Every run is logged in `attempts.md` with its QuantConnect id.

## Record 1 (2026-12-09): trial runs and fixes before any screening run

QuantConnect project `R11 Crowd` (40704907). Four trial runs on short windows (2010-01 to 2010-06/09; ML 2010-01 to 2012-04), only to see that every code path runs; their returns are not used. Three faults were found and fixed **before any screening backtest was submitted**:

1. **Clustering collapsed in the 2009–10 crisis.** Average linkage on raw correlations gave one theme of 94 stocks and five singletons: when the market factor dominates, everything is "one crowd". Fix: remove the first principal component (the market) before measuring co-movement, describe each stock by its row of correlation distances, group with Ward linkage. On a synthetic test with a strong common factor and six planted groups of 16, the six groups are recovered exactly. This is the standard way to find sectors from returns, and it matches the narrative: the themes are what is left after the market's common move.
2. **The junk short leg picked banks** (State Street, Wells Fargo, Goldman Sachs, Bank of America, BNY Mellon, JPMorgan): gross profit is not meaningful for banks, so they looked "unsupported". Fix: quality is ranked against peers of the same sector, and financials and real estate are left out of the junk candidates.
3. **T-bill purchases were rejected for margin** while shorts were open (orders are checked against buying power before the sells fill). Fix: with shorts open, the money in BIL is 99% − long − short; short proceeds stay as cash. This understates returns slightly (no interest on short proceeds), on the conservative side. BIL is also given leverage 4 in QuantConnect so that a buy order sent before the sells of the same rebalance fill is not rejected; the target never exceeds 99% − long − short, so no borrowing is actually used. Trial T3 (2010-01 to 2010-06, junk hedge in panic) still had one rejected BIL order; this was accepted as small. Counted after the fact: the always-on junk short (B3, F4, all periods) and F3 have zero rejected orders; the panic-hedge runs have a few, on days the hedge switches on (B1 16 in ten years, 13 of them BIL buys; B4 20, mostly single long orders; B5 8). A rejected order leaves that position at its old size until the next rebalance.

## Amendment 1 (2026-12-09, written after the screening results of A0–A3, A1, B1–B4 were seen, before any phase-3 run)

**Screening results seen** (2010–2019, annual return / Sharpe / max drawdown): A0 = F3 14.37% / 1.073 / 17.1% (identical to the F3 report: the engine reproduces F3); A1 (HRP sizing) 13.49% / 1.162 / 11.4%; A2 9.90% / 0.762 / 19.7%; A3 10.25% / 0.770 / 17.0%; B1 10.22% / 0.834 / 20.4%; B2 10.15% / 0.838 / 18.7%; B3 11.70% / 1.063 / 15.7%; B4 10.98% / 0.872 / 17.4%. A4, A5, B5 not yet finished.

**Selection by the rule of Section 3:** Track A → A1 (highest Sharpe, drawdown below F3's). Track B: no variant beats F3's Sharpe; the fallback (lowest drawdown with Sharpe within 0.05 of F3) gives B3. If A4 or A5 (B5) finish with a higher Sharpe under the same drawdown condition, they replace A1 (B3) by the same rule.

**Phase 3 list (fixed now):** A0 (F3), A1, B3 and F4 = A1 + B3 (`size=hrp;hedge=junk`), each on: 2000-01-01 to 2009-12-31 (`uni=top500`), 2020-01-01 to 2026-12-03, and the six course windows run from cash (IS 2015-01-01–2019-12-31, OOS A 2024-01-01–2024-07-01, OOS B 2022-04-01–2022-10-01, OOS C 2026-05-01–2026-11-01, Covid 2020-02-01–2020-08-01, Liberation Day 2025-01-01–2025-07-01). F4 also on 2010–2019.

**Descriptive only (not used for any choice):** because the user asked specifically about bear markets, the two panic hedges B1 and B4 are also run on 2000–2009 and 2020–2026, to measure whether the panic hedge that lost in the V-shaped corrections of 2010–2019 pays in long bear markets (2000–02, 2008, 2022).

**Neighbours of F4 (2010–2019):** short size 0.20 and 0.50; HRP replaced by "half dollar-volume, half HRP" weights is *not* in the engine and is not run in this round.
