# Round 13: F5 = F3 + two machine-learning risk models

> 2026-12-09. Team decision after Rounds 11–12: logic and explainability come first; a version that uses machine learning is adopted if its results are not much worse than F3's. F5 adopts the two ML changes that passed this test (Round 12's M1 and H1) and nothing else. QuantConnect project `R13 F5` (id 40722692); the engine `code/main.py` is the Round 12 engine with `size=mix` and `cap=har` as defaults, so running it with no parameter runs F5. F3's files are unchanged.

## 1. What F5 is, in one sentence

**Attention chooses the names; a learned risk model decides how much of each to hold and how much of the whole book to hold.**

| Step | F3 | F5 | Who decides |
|---|---|---|---|
| Sector budgets | 63-day dollar-volume share of 5 sectors | same | the crowd |
| Names | top composite (0.5 dollar volume, 0.25 gross profitability, 0.25 low accruals) per sector, keep rule 2× | same | the crowd, checked by fundamentals |
| **Weight of each name** | dollar-volume weight, 20% cap | **√(dollar-volume weight × HRP weight)**, 20% cap | the crowd **and** a learned correlation tree |
| **Size of the whole book** | min(1, 15% / last 21 days' volatility) | min(1, 15% / **max(forecast of the next 21 days, last 21 days)**) | a learned volatility model, which may only add caution |
| Idle money, trading | BIL, 10:00 decision, market-on-close, 10 bp | same | — |

## 2. The two ML parts, explained

### 2.1 HRP (Hierarchical Risk Parity, López de Prado 2016): who moves together?

1. Take the last 252 trading days of returns of the 15 chosen names.
2. **Learn a tree** (unsupervised clustering): correlation distance d = √((1 − ρ)/2); single-linkage clustering puts names that move together on the same branch (for example the chip makers, or the drug makers).
3. Order the names along the tree, then split the list in two again and again; at each split, give each half money in inverse proportion to its variance.
4. Result: a group of names that move together is treated as *one* risk and shares one budget, instead of each name getting its own.

Why not HRP alone (Round 11's A1)? Alone, it moved most of the money into the quietest names (at the end of 2019, 68% in WMT, PG, JNJ, NEE and MRK, with the technology names at 1–4%), which is a defensive bet, not the crowd strategy: 2010–19 Sharpe 1.16, but 2020–26 0.75 against F3's 1.07.

**F5's weight = √(dollar-volume weight × HRP weight)** (geometric mean, then the 20% cap). Interpretation: a name needs *both* the crowd's attention *and* diversification value to get a large weight. If the crowd and the risk model agree, nothing changes; if they disagree, the weight is halfway on a log scale. It is the same "half attention, half risk" rule the team already uses elsewhere, and it has no new parameter.

### 2.2 HAR volatility forecast (Corsi 2009): how risky will the next month be?

F3's cap assumes that the next 21 days will be as volatile as the last 21. F5 *learns* how volatility of this book actually evolves:

1. Every day, take the current book's weights and compute its daily returns over the past 252 days.
2. For each past day t, measure realised volatility over the last 5, 21 and 63 days (a week, a month, a quarter: the three horizons on which traders, funds and quarterly reports act) and the realised volatility of the 21 days that followed.
3. **Fit by least squares** log(next-21-day vol) = a + b₁·log(rv5) + b₂·log(rv21) + b₃·log(rv63). Only days whose next 21 days are already over are used, so nothing from the future enters.
4. Plug in today's rv5, rv21, rv63 to forecast the next 21 days' volatility.
5. **The cap uses the larger of the forecast and the last 21 days' volatility**: min(1, 15% / max(forecast, rv21)), with F3's 0.10 band.

What the model learns: volatility clusters but mean-reverts. After a calm spell its forecast is *above* the last 21 days, so F5 holds less than F3 going into a quiet market that is about to turn (the learned part adds caution). After a spike its forecast is *below* the last 21 days; used alone (version F5a below), it then kept the book invested at the start of the Covid crash and lost 26.8% peak to trough against F3's 15.0%. Taking the maximum means **the model can raise the alarm earlier but can never silence the alarm F3 already has**. This rule was added after seeing F5a's Covid result (recorded in Section 4); it was chosen for its logic, not by searching over alternatives, and it has no parameter.

## 3. Why only these two (the ML ideas that were not adopted)

| Idea | Round | Result vs F3 (2010–19 Sharpe) | Why not adopted |
|---|---|---|---|
| Correlation themes replace sectors (A2–A4) | 11 | 0.76–0.84 vs 1.07 | about −4 points of return a year; themes are harder to explain than sectors |
| Walk-forward ridge ranking (A5) | 11 | 0.92 vs 1.07 | needs 24 months of its own data before it is used (see 3.1); never active in a six-month window; weakest logic (predicting returns) |
| ElasticNet sector model | 10 | coefficients zero in 12 of 20 fits | nothing learned |
| HRP alone (A1) | 11 | 1.16 vs 1.07, but 0.75 vs 1.07 in 2020–26 | turns the strategy into a defensive one |

### 3.1 Why A5 needs 24 months

A5 learns which of 8 stock features (dollar volume, attention shock, 12-month momentum, 1-month reversal, volatility, beta, gross profitability, accruals) predict next month's return rank **from what the algorithm itself has seen**, to avoid any look-ahead: each month it stores the features of the ~40 pool stocks, and one month later it stores their realised return ranks. So each month adds one cross-section of ~40 examples, and one month is one market mood. Twenty-four months (≈ 1,000 examples, two full years of moods) is the minimum at which a ridge regression with 8 coefficients stops mostly fitting the latest regime; before that, A5 uses F3's fixed composite. Consequences: in a backtest starting in 2010 the model is first used in 2012; in the course's six-month windows, which start from cash, it is never used. This is also why its result is hard to interpret and why it was not adopted.

## 4. Results

**Versions.** F3 = reference. M1 = √(DV × HRP) weights only. H1 = HAR forecast cap only. F5a = M1 + H1 (forecast alone in the cap). **F5 = M1 + H1 with the cautious maximum (the adopted version, `code/main.py` default).**

### 4.1 Long periods (annual return % / Sharpe / max drawdown %)

| Version | 2000–2009 (top 500) | 2010–2019 | 2020-01-01 to 2026-12-03 |
|---|---|---|---|
| F3 | 0.85 / 0.102 / 48.5 | 14.37 / 1.073 / 17.1 | 20.45 / 1.069 / 20.2 |
| M1 | 0.24 / 0.057 / 45.8 | 13.83 / 1.130 / 13.7 | 16.43 / 0.922 / 20.8 |
| H1 | 1.50 / 0.145 / 45.6 | 14.13 / 1.001 / 19.3 | 21.09 / 0.974 / 25.7 |
| F5a | −0.19 / 0.036 / 45.6 | 14.09 / 1.100 / 16.1 | 17.51 / 0.818 / 26.8 |
| **F5** | **1.06 / 0.112 / 39.9** | **13.44 / 1.122 / 13.6** | **15.69 / 0.934 / 19.5** |

Sharpe difference F5 − F3 (paired circular block bootstrap, 21-day blocks, 2,000 draws): 2000–09 +0.010 [−0.139, +0.188]; 2010–19 +0.049 [−0.134, +0.201]; 2020–26 −0.135 [−0.400, +0.111]. Neither is distinguishable from zero.

F5's calendar years, 2010–2026 (%): 2010 8.0, 2011 8.2, 2012 12.7, 2013 24.9, 2014 20.4, 2015 2.4, 2016 10.9, 2017 26.1, 2018 −4.1, 2019 29.5; 2020 11.3, 2021 24.3, 2022 −15.4, 2023 33.6, 2024 36.4, 2025 14.5, 2026 (to 3 Dec) 12.0.

### 4.2 Course windows, each from cash (period return % / Sharpe)

| Window | F3 | M1 | H1 | F5a | **F5** |
|---|---|---|---|---|---|
| In-sample 2015–2019 | 86.1 / 0.959 | 83.8 / 1.025 | 81.3 / 0.874 | 81.5 / 0.957 | **75.3 / 0.971** |
| OOS A, 2024 H1 | 40.2 / 3.946 | 30.7 / 3.749 | 41.5 / 3.830 | 30.8 / 3.674 | **30.4 / 3.731** |
| OOS B, 2022-04 to 2022-10 | −14.3 / −1.991 | −15.0 / −2.060 | −11.7 / −2.130 | −13.2 / −2.129 | **−13.0 / −2.152** |
| OOS C, 2026-05 to 2026-11 | 14.4 / 1.439 | 15.5 / 1.753 | 13.5 / 1.487 | 15.8 / 1.931 | **13.6 / 1.751** |
| Covid, 2020-02 to 2020-08 | 1.9 / 0.262 | −1.1 / −0.052 | 5.6 / 0.455 | 3.3 / 0.354 | **−1.9 / −0.140** |
| Liberation Day, 2025 H1 | 2.7 / 0.153 | −1.9 / −0.411 | 5.3 / 0.405 | −1.0 / −0.136 | **−1.5 / −0.375** |

Max drawdown in the Covid window: F3 15.0%, F5a 26.8%, **F5 14.4%**.

### 4.3 Reading

- **What F5 buys:** lower drawdowns in all three long periods (39.9% vs 48.5% in 2000–09, 13.6% vs 17.1%, 19.5% vs 20.2%), a slightly better return and Sharpe ratio in the 2000–09 bear decade, a slightly higher Sharpe in 2010–19, a higher Sharpe in OOS C, and two ML components that each have a one-sentence reason.
- **What F5 costs:** return when the crowd is strongly right. About 1 point a year in 2010–19 and about 5 points a year in 2020–26 (15.7% vs 20.5%), and 10 points less in the 2024 H1 window (30.4% vs 40.2%), because the HRP half gives less weight to the most traded technology names. In the Covid and Liberation Day windows F5 ends slightly negative where F3 ends slightly positive: the cautious cap cut exposure near the bottom and the book was smaller for the rebound.
- **By the team's rule** (adopt if logic is clear and results are not much worse), F5 qualifies: no difference is statistically distinguishable, drawdowns are lower, and the return cost is concentrated in crowd-led rallies, which the narrative predicts (F5 trades some of the crowd's upside for diversification).

### 4.4 Record of the post-hoc change

F5a (forecast alone in the cap) was run first, on all nine periods. Its Covid drawdown (26.8%) showed that the forecast is slow at the start of a crash. The cautious maximum was then added and run on the same nine periods; no other alternative was tried. Both versions are reported. A final check run of `code/main.py` with no parameters (`F5final@CV`) reproduces the F5 Covid run day by day.

## 5. Files

`code/main.py` (F5 engine, SHA-256 prefix c95fe39748ad7d0c; the parameter `v` can still switch any option, e.g. `v=size=dv;cap=on` gives F3), `attempts.md` (QuantConnect ids), `results/runs.json`.
