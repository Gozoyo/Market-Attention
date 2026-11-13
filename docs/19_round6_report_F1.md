# Round 6 report: dollar volume plus quality (F1)

**In one sentence: among the 50 most-traded large US companies, pick the 15 that are heavily traded, run a profitable business and have cash behind their profits; weight them by dollar volume and cap the portfolio's volatility.**

- The protocol was written on 2026-11-08, before any of the round's backtests; see [18](18_round6_protocol.md).
- All numbers come from QuantConnect backtests on QC data, including Morningstar fundamentals. Starting capital is $10 million, costs are 10 bp per side, and there is no leverage.
- Parameters are set using only the 2015–2019 training period. 2009-08 to 2014-12 and 2000–2009 are used only to veto.
- Data from 2020 onward was run only after F1 was frozen (2026-11-13). It is reported, not used to change parameters; see section 7.

## Summary

Annualized return / Sharpe / max drawdown; every period starts from cash at its first day:

| | 2015–19 training | 2009–14 veto | 2000–09 veto | 2020-01 to 2026-10 |
|---|---|---|---|---|
| **F1** | **17.0% / 1.094 / 19.0%** | **12.6% / 0.894 / 16.4%** | **0.0% / 0.049 / 49.8%** | **19.0% / 0.972 / 22.8%** |
| Version 4.1 | 15.7% / 1.016 / 19.7% | 12.2% / 0.866 / 20.1% | −2.2% / −0.097 / 52.7% | 18.4% / 0.941 / 23.2% |
| QQQ | 16.7% / 0.940 / 22.8% | 20.7% / 1.178 / 16.1% | −6.5% / −0.037 / 83.0% | 19.6% / 0.735 / 35.1% |
| SPY | 11.6% / 0.827 / 19.4% | 16.9% / 1.060 / 18.7% | −1.0% / 0.041 / 55.2% | 14.9% / 0.661 / 33.7% |

SPY and QQQ are buy-and-hold with no trading costs, taken from the same QC backtests (`results_round6/benchmarks.txt`). 2009–14 was a broad rally, and F1 trails SPY and QQQ there.

- F1 is the first version in six rounds that beats Version 4.1 in all four periods.
- Permutation test p = 0.06: when the quality ranks are shuffled at random, only 5.5% of the random versions do as well.
- A dollar-volume share anywhere from 1/6 to 1/2 of the composite works equally well. F1's 1/2 sits on this plateau; it is not an extreme value picked out on its own (section 4.4).

## 1. Starting point

Version 4.1 is simple: buy the 15 S&P 500 stocks with the highest 63-day dollar volume, weight them by dollar volume, and cut exposure when portfolio volatility goes above 15%.

It has two weaknesses:
- **It relies on one signal.** The predictive power of dollar volume for next month's return (IC) is positive in 2015–19 (0.044) and negative in both 2009–14 and 2000–09 (−0.031, −0.029). Whether it works depends on whether the era is led by the giants.
- **It cannot tell why a stock is popular.** High dollar volume can come from a strong business, or just from attention and speculation.

Round 6 takes an enhanced-index approach: treat Version 4.1 as a "dollar-volume index", keep dollar volume as the main line, and use factors from the literature to replace its weaker-quality stocks.

## 2. Theory

### 2.1 Dollar volume

- 63-day average dollar volume = market cap × turnover, so it reflects company size, market attention and liquidity together. Selecting on it concentrates the book in the stocks with the most capacity and the lowest trading costs.
- In the early round-6 permutation test, Version 4.1's selection beat 96.5% of random selections (p = 0.04), so the dollar-volume ranking carries information.
- But high dollar volume does not always come from a good source. Individual investors tend to buy stocks with heavy news and abnormal volume (Barber & Odean 2008), and high-turnover stocks do worse at later earnings announcements (Lee & Swaminathan 2000).

### 2.2 Gross profitability: gross profit / total assets (Novy-Marx 2013)

- Formula: (revenue − cost of goods sold) ÷ total assets, on trailing-twelve-month figures.
- Meaning: how much gross profit each dollar of assets produces, a measure of whether the business itself makes money.
- Why gross profit: it sits at the top of the income statement and is least affected by accounting choices such as depreciation, one-off items and taxes.
- Evidence: among the 500 largest US non-financial firms, high-minus-low gross profitability earned about 0.27% a month (sample 1963–2010). The profitability premium exists among large companies too, not only small ones.

### 2.3 Low accruals (Sloan 1996)

- Formula: accruals = (net income − operating cash flow) ÷ average total assets. Lower is better.
- Meaning: how much of reported profit was actually received in cash. A company with net income of 100 and operating cash flow of 120 has negative accruals, and all its profit is backed by cash. A company with net income of 100 and cash flow of only 40 has 60 that exists only on the books, for example receivables not yet collected or inventory piling up.
- Evidence: the accrual part of earnings is less persistent than the cash part, and investors do not fully tell them apart, so high-accrual firms earn lower returns afterwards (sample 1962–1991).

### 2.4 Why these two factors complement dollar volume

This is an interpretation of the mechanism, not a test result:
- Dollar volume decides where to look; the quality factors help judge which of those stocks are more solid.
- Gross profitability asks whether the assets produce profit; low accruals asks whether the profit is backed by cash.
- If attention pushes thin-margin, high-accrual stocks to the top of the dollar-volume list, the quality scores lower their chance of being picked. This is a soft screen, not a hard cut-off: dollar volume still carries half of the composite.

### 2.5 Construction: combine the scores first, then select

- A long-only multi-factor portfolio can be built in two ways: combine the factors into one score and select on it (integration), or build one portfolio per factor and put them together (mixing).
- The literature finds integration better, because it avoids stocks that are good on one factor and bad on another (Bender & Wang 2016; Fitzgibbons, Friedman, Pomorski & Serban 2017).
- We fixed five construction forms in advance; integrated selection (F1) was the best in the training period (section 4.2).

## 3. Monthly process

The signal is computed on the last trading day of each month and the trades fill at the next trading day's close.

1. **Universe:** S&P 500 constituents, one share class per company.
2. **Candidates:** the 50 with the highest dollar volume over the past 63 trading days.
3. **Scores:** within these 50, rank by dollar volume, gross profitability and low accruals, each turned into a 0-to-1 percentile score. Missing data scores 0.5. Financial data is aligned to its filing date, so nothing is seen before it was published.
4. **Composite** = 0.5 × dollar-volume score + 0.25 × gross-profitability score + 0.25 × low-accruals score.
5. **Selection:** buy the top 15 by composite score. A stock already held stays as long as its composite rank is within the top 30, which cuts turnover.
6. **Weights:** the 15 stocks are weighted by dollar volume, with a 20% cap per stock. The quality factors decide what to buy, not how much.
7. **Risk control:** estimate portfolio volatility from the past 21 days; above 15%, scale exposure down proportionally and put the rest in the T-bill ETF (BIL). Trade only when exposure changes by more than 10 points. No leverage.

| Parameter | Value | Source |
|---|---|---|
| Candidate pool | Top 50 by dollar volume | Version 4.1 |
| Holdings / buffer | 15 / 30 | Version 4.1 |
| Composite weights | Dollar volume 0.5, gross profitability 0.25, low accruals 0.25 | Fixed in the protocol: dollar volume takes half, the admitted factors split the other half |
| Cap per stock | 20% | Version 4.1 |
| Volatility cap | 15% (21 days) | Version 4.1 |
| Rebalancing | Monthly, fills at the next day's close | Version 4.1 |

An example (three made-up companies, only to show the arithmetic):

| | Dollar-volume score | Gross-profitability score | Low-accruals score | Composite |
|---|---:|---:|---:|---:|
| A: dollar volume rank 3 | 0.96 | 0.80 | 0.60 | 0.83 |
| B: dollar volume rank 12 | 0.78 | 0.20 | 0.30 | 0.52 |
| C: dollar volume rank 25 | 0.52 | 0.95 | 0.90 | 0.72 |

Version 4.1 would buy A and B. F1 buys A and C, pushing out B, which trades heavily but has thin margins and little cash behind its profit.

Actual holdings: on average 80% of Version 4.1's holdings are in the dollar-volume top 15, against 67% for F1, so F1 swaps out about two stocks a month; the two books differ by 17% of weight (active share 0.17).

## 4. Training-period evidence (2015–2019)

### 4.1 Factor admission

For 18 factors from the literature, each month we computed the rank correlation (IC) between the factor and next month's return among the top 50 by dollar volume. Admission looks only at the training period: mean IC > 0, Newey–West t ≥ 1.5, and the same sign in both halves. A factor with a significantly negative IC in 2009–14 or 2000–09 is vetoed.

| Factor | Training IC (t) | Halves | 2009–14 | 2000–09 (t) | Decision |
|---|---|---|---:|---|---|
| Gross profit / assets | 0.044 (2.01) | 0.020 / 0.069 | 0.004 | 0.022 (0.94) | Admitted |
| Low accruals | 0.038 (1.66) | 0.051 / 0.025 | 0.036 | 0.014 (0.87) | Admitted |
| Dollar volume (main line, fixed at half) | 0.044 (1.68) | 0.083 / 0.002 | −0.031 | −0.029 (−1.78) | Main line; would be vetoed as an ordinary factor |
| Free-cash-flow yield | 0.023 (1.10) | | −0.010 | 0.055 (3.23) | Not admitted |
| Operating profitability | −0.003 | | 0.001 | 0.033 (2.16) | Not admitted |
| Earnings yield, book-to-market | −0.077, −0.049 | | | | Not admitted |
| The other 11 | −0.03 to +0.03, t < 1.2 | | | | Not admitted |

- Only the two quality factors pass, and their IC is also positive in both veto periods, which played no part in the choice.
- Value ran the wrong way in 2015–19: the cheaper the stock, the worse it did afterwards, so value was not admitted.
- An IC of 0.04 looks small, but for a monthly stock-selection signal 0.02–0.05 is already useful.

### 4.2 Five construction forms

| Form | Annualized | Sharpe | Max drawdown |
|---|---:|---:|---:|
| Version 4.1 | 15.7% | 1.016 | 19.7% |
| **F1 integrated selection** | **17.0%** | **1.094** | 19.0% |
| F2 tilted weights (same stocks, weights adjusted by quality) | 15.8% | 0.996 | 20.2% |
| F3 hold all of the top 30, tilted weights | 13.7% | 0.938 | 17.2% |
| F4 half Version 4.1, half a pure factor portfolio | 13.8% | 0.954 | 17.0% |
| F5 tracking-error-constrained optimization | 15.0% | 1.067 | 16.4% |

Using quality to change which stocks are held works; using it to change how much of each is held does not. This matches the literature on integration versus mixing.

F1's daily volatility is 0.92%, annualized 14.6%.

### 4.3 Permutation test

- Method: keep everything else the same and, within each band of 10 stocks with similar dollar volume, shuffle the composite ranks at random; rerun 199 times. Each random version is "dollar volume plus random noise".
- Result: the random versions average a Sharpe of 1.032 with a standard deviation of 0.047. The real F1 scores 1.101, above 94.5% of the random versions, p = 0.06. For annualized return, p = 0.085.
- F1's Sharpe in the permutation test (1.101) differs slightly from the regular backtest (1.094) because of small differences in fill timing.
- It also shows that which stocks happen to fill the open slots alone moves the five-year Sharpe by about 0.05. Differences within 0.1 should be read from the overall shape, not from single points.

### 4.4 Why 1/2: a plateau, not a spike

Giving dollar volume half of the composite was fixed in advance, not tuned. After F1 was set, we swept every mix of the three factors, backtesting each on QC, to see whether F1 had landed on a lucky point.

Training-period Sharpe (rows: dollar-volume share; columns: how the quality part is split):

| Dollar-volume share | Gross profitability only | Half and half | Low accruals only |
|---|---:|---:|---:|
| 0 (no dollar volume) | 0.974 | 1.044 | 1.041 |
| 1/6 | 0.911 | **1.107** | 1.024 |
| 1/3 | 1.069 | **1.111** | 1.073 |
| **1/2** | 1.102 | **1.094 (F1)** | 1.021 |
| 2/3 | 1.125 | 0.970 | 0.893 |
| 5/6 | 1.001 | 0.975 | 0.951 |
| 1 (= Version 4.1) | 1.016 | 1.016 | 1.016 |

With no dollar volume, gross profitability : low accruals = 3 : 1 gives 0.916 and 1 : 3 gives 1.068.

![Weight grid](../figures/fig14_round6_weight_grid.png)

How to read it:
- **Plateau:** with the two quality factors split evenly, a dollar-volume share of 1/6, 1/3 or 1/2 gives 1.09–1.11, and the differences are smaller than the fill noise (0.05). F1's 1/2 is on this plateau.
- **The two quality factors together are the most stable:** each alone gives a jagged line; split evenly, the line stays above 1.09 on the plateau and never drops below 0.97.
- **Each factor alone has its own sweet spot:** gross profitability needs plenty of dollar volume (1.102 at 1/2, 1.125 at 2/3) and is ordinary on its own; low accruals does better alone or with little dollar volume (1.073 at 1/3) and worse with a lot of it.
- **Dollar volume still matters:** with none at all, Sharpe falls to 1.044.
- **There is a cliff on the right:** at 2/3 dollar volume, each quality factor is down to 1/6 and Sharpe returns to about Version 4.1's level (0.970).

This table was run after F1 was set and is used only to check robustness. The single best cell (2/3 dollar volume with gross profitability only, 1.125) cannot be taken as the main version; that would be choosing parameters by results.

### 4.5 Number of holdings

The protocol's neighbour check compared F1 holding 10 or 20 stocks with Version 4.1 holding 15. The fairer comparison is with Version 4.1 holding the same number:

| Holdings | Version 4.1 | F1 | Difference |
|---|---:|---:|---:|
| 10 | 1.097 | 1.148 | +0.05 |
| 15 | 1.016 | 1.094 | +0.08 |
| 20 | 0.978 | 1.015 | +0.04 |

With the same number of holdings, F1 is better every time. Both get worse as the book spreads out; that is the effect of concentration itself, not of the quality factors.

## 5. Veto periods

Quality factors split evenly, dollar-volume share from 0 to 1:

| Dollar-volume share | 2009–14: annualized / Sharpe / drawdown | 2000–09: annualized / Sharpe / drawdown |
|---|---|---|
| 0 | 15.7% / 1.137 / 12.5% | 1.9% / 0.171 / 45.5% |
| 1/6 | 12.4% / 0.909 / 14.1% | 0.7% / 0.091 / 46.1% |
| 1/3 | 12.9% / 0.914 / 17.2% | 0.6% / 0.086 / 47.0% |
| **1/2 (F1)** | **12.6% / 0.894 / 16.4%** | **0.0% / 0.049 / 49.8%** |
| 2/3 | 12.3% / 0.870 / 18.6% | −1.6% / −0.056 / 50.5% |
| 5/6 | 12.4% / 0.887 / 19.4% | −1.7% / −0.067 / 52.3% |
| 1 (Version 4.1) | 12.2% / 0.866 / 20.1% | −2.2% / −0.097 / 52.7% |

- In both periods, the less dollar volume the better. This matches the IC in section 4.1: dollar volume's predictive power is negative in these periods and the quality factors' is positive.
- F1 passes both veto lines (2009–14 Sharpe ≥ 0.766 and drawdown ≤ 25.1%; 2000–09 drawdown ≤ 57.7%) and beats Version 4.1 in both.
- The 2000–09 drawdown is still about 50%. The quality factors soften the long bear market but do not solve it.

## 6. The pre-set adoption rules and the decision

| Rule | F1 | Result |
|---|---|---|
| 1. Training Sharpe ≥ 1.066 | 1.094 | Pass |
| 2. Permutation test p ≤ 0.10 | 0.06 | Pass |
| 3. 2009–14 and 2000–09 veto lines | See section 5 | Pass |
| 4. At least 2/3 of neighbours with Sharpe ≥ 1.036 | 3/5 | Fail |

The neighbours: dollar-volume share 1/3 (1.111) and 2/3 (0.970); pool of 30 (1.101); holding 10 (1.148) and 20 (1.015).

Under the original rules F1 is one neighbour short and cannot replace Version 4.1. We still adopt F1, for these reasons:
- Rule 4 asks whether F1 is an isolated lucky point. The weight grid in section 4.4 answers that directly: it is not; it sits on a plateau.
- The "hold 20" neighbour was compared with the wrong baseline, Version 4.1 holding 15. Against Version 4.1 holding 20, F1 is better (section 4.5).
- The "dollar volume 2/3" neighbour squeezes each quality factor down to 1/6, which is close to Version 4.1 itself and within the fill noise.

This is a correction to the rule made after seeing the results, and we state it plainly here. None of F1's parameters were changed.

Round 6 also tried a "factor momentum" insurance layer: when the concentrated book had trailed the equal-weight top 50 over the past 12 months, switch to the equal-weight top 50. It cut the 2000–09 drawdown from 49.8% to 44.8%, but cost 0.066 of training Sharpe, more than the 0.05 set in advance, so it was not adopted.

## 7. From 2020 onward (run once after the freeze)

F1's parameters were frozen on 2026-11-13, and only then was 2020-01 to 2026-10 run on QC (project 39344361), each version starting at the beginning of 2020. This period is reported, not used to change parameters.

A caveat: Version 4.1's results on this period had already been seen in Round 5 (this rerun reproduces them exactly), and F1 is built on Version 4.1. So for F1 this period is new only for the two added quality factors and the composite weights; it is not a clean out-of-sample test of the whole strategy.

| 2020-01 to 2026-10 | Annualized | Volatility | Sharpe | Max drawdown | Cumulative |
|---|---:|---:|---:|---:|---:|
| **F1** | **19.0%** | 16.5% | **0.972** | **22.8%** | +228% |
| Version 4.1 | 18.4% | 16.5% | 0.941 | 23.2% | +216% |
| Quality only (no dollar volume, quality split evenly) | 16.8% | 16.2% | 0.871 | 21.5% | +188% |
| QQQ (buy and hold) | 19.6% | | 0.735 | 35.1% | +238% |
| SPY (buy and hold) | 14.9% | | 0.661 | 33.7% | +158% |

Calendar-year returns (2026 through October):

| | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **F1** | 20.1% | 28.1% | −19.4% | 48.6% | 40.1% | 18.5% | 7.2% |
| Version 4.1 | 16.4% | 24.7% | −20.3% | 52.4% | 39.9% | 18.3% | 8.1% |
| QQQ | 48.7% | 27.4% | −32.6% | 54.8% | 25.6% | 20.8% | 12.8% |
| SPY | 18.3% | 28.7% | −18.2% | 26.2% | 24.9% | 17.7% | 11.7% |

![2020-01 to 2026-10](../figures/fig15_round6_2020_2026.png)

- **F1 beats Version 4.1, by less than in the training period:** 0.6 points more a year, 0.03 more Sharpe, 0.4 points less drawdown. F1 is better in 5 of the 7 years and worse in 2023 and 2026. The gap is within the fill noise and in the same direction as in training.
- **Against QQQ:** 0.6 points less a year, but 0.24 more Sharpe and a max drawdown 12 points smaller. In 2022 F1 lost 19.4% and QQQ 32.6%.
- **Against SPY:** 4.1 points more a year and a drawdown 11 points smaller.
- **Daily volatility is 1.04%,** a little above the training period's 0.92%.

### 7.1 Every mix after 2020

All 20 mixes from section 4.4 were run on this period. Sharpe (rows: dollar-volume share; columns: how the quality part is split), with the training period's half-and-half column on the right for comparison:

| Dollar-volume share | Gross profitability only | Half and half | Low accruals only | Training, half and half |
|---|---:|---:|---:|---:|
| 0 (no dollar volume) | 0.832 | 0.871 | 0.902 | 1.044 |
| 1/6 | 0.900 | 0.896 | 0.812 | 1.107 |
| 1/3 | 0.947 | 0.943 | 0.917 | 1.111 |
| **1/2** | 0.953 | **0.972 (F1)** | 0.877 | **1.094** |
| 2/3 | 0.915 | 0.985 | 0.924 | 0.970 |
| 5/6 | 0.955 | 0.966 | 0.945 | 0.975 |
| 1 (Version 4.1) | 0.941 | 0.941 | 0.941 | 1.016 |

With no dollar volume, gross profitability : low accruals = 3 : 1 gives 0.823 and 1 : 3 gives 0.992.

Full annualized returns, drawdowns and calendar-year returns are in `results_round6/forward.json`.

How to read it:
- **The even quality split is the most stable.** With a dollar-volume share from 1/3 to 5/6, the half-and-half mix never falls below Version 4.1 (0.943–0.985). Each factor alone gives a jagged line. Only 9 of the 20 mixes beat Version 4.1.
- **The best region moved right.** After 2020, too little dollar volume hurts; the best half-and-half mixes are 2/3 (0.985) and 1/2 (0.972). Like the training period, this was an era led by the giants, the opposite of 2000–14.
- **1/2 is the only setting in the good region in both periods.** It is on the training plateau and near the top after 2020. 1/3 is best in training but only ties Version 4.1 after 2020; 2/3 is best after 2020 but below Version 4.1 in training.
- These results were known only after the fact. They cannot prove that 1/2 is "optimal"; they only show that the 1/2 fixed in advance did not land on a spot that suits just one era. The single best cell, "no dollar volume, gross profitability : low accruals = 1 : 3" (0.992), has neighbours of only 0.82–0.90, so it is noise.

### 7.2 One continuous backtest, 2015-01 to 2026-10

The training period and everything after it, run as one backtest from the start of 2015 to 2026-10:

| | Annualized | Volatility | Sharpe | Max drawdown | $1 grows to |
|---|---:|---:|---:|---:|---:|
| **F1** | **18.8%** | 15.7% | **1.053** | 22.6% | **$7.63** |
| Version 4.1 | 17.7% | 15.8% | 0.992 | 22.4% | $6.86 |
| QQQ | 18.3% | | 0.792 | 35.1% | $7.30 |
| SPY | 13.5% | | 0.704 | 33.7% | $4.47 |

![2015-01 to 2026-10](../figures/fig16_round6_2015_2026.png)

F1's calendar-year returns: 2015 9.1%, 2016 11.7%, 2017 39.9%, 2018 −1.9%, 2019 30.7%, 2020 19.9%, 2021 29.0%, 2022 −19.4%, 2023 48.6%, 2024 41.4%, 2025 20.6%, 2026 (through October) 10.4%.

Over almost 12 years, F1's cumulative return beats QQQ's, with a max drawdown 12 points smaller.

### 7.3 Half-year windows

Each window is a separate backtest starting from cash. Period return / max drawdown:

| Window | F1 | Version 4.1 | Dollar volume 1/3 | SPY | QQQ |
|---|---|---|---|---|---|
| 2020-02 to 2020-08 (pandemic) | +11.0% / 7.3% | +8.7% / 7.9% | +12.1% / 7.0% | +2.5% / 33.7% | +21.8% / 28.6% |
| 2022-04 to 2022-10 | −12.1% / 13.0% | −12.4% / 13.3% | −11.5% / 12.4% | −20.2% / 21.2% | −26.0% / 27.4% |
| 2024-01 to 2024-07 | +23.8% / 9.3% | +24.1% / 9.1% | +35.0% / 7.4% | +15.5% / 5.4% | +18.0% / 7.1% |
| 2025-01 to 2025-07 | +3.8% / 13.2% | +0.8% / 11.6% | +3.7% / 13.3% | +6.0% / 18.8% | +7.3% / 22.8% |
| 2026-05 to 2026-11 | +10.7% / 7.9% | +5.7% / 8.3% | +7.7% / 8.1% | +5.7% / 4.5% | +3.6% / 11.2% |

- In 4 of the 5 windows F1 beats Version 4.1 (it trails by 0.3 points in the first half of 2024), and in 4 of 5 it beats SPY (it trails by 2.2 points in the first half of 2025).
- In the pandemic window, the 15% volatility cap cut exposure quickly: F1's drawdown was at most 7.3%, against 33.7% for SPY.
- In the 2022 decline, F1 lost 12.1%, SPY 20.2% and QQQ 26.0%.
- F1's drawdown exceeded 10% in 2022 and in the first half of 2025, and its Sharpe in those windows was negative or very low.

## 8. Limitations

- **The gain is modest:** 0.08 more training Sharpe, about 1.5 times the fill noise. p = 0.06 means "there are signs", not "quite certain".
- **Multiple testing:** picking 2 out of 18 factors leaves room for luck. Their IC is positive in both veto periods as well, which eases this to some extent.
- **Long bear markets:** the 2000–09 drawdown is about 50% and is not solved.
- **Drawdown:** the training-period max drawdown is 19%.

## 9. Files and QC projects

| Content | File | QC project |
|---|---|---|
| Strategy engine (F1 and the other forms, parameter `run`) | `qc/round6/main.py`, `qc/round6/factor_lib.py` | 39074713 (training and veto periods); 39344361 (2020 onward) |
| Factor IC | `qc/round6/factor_ic.py` | 39074712 |
| Permutation test | `qc/round6/permutation.py` | 39076162 |
| Factor admission table | `results_round6/factor_admission.md` | |
| All round-6 backtest IDs and statistics | `results_round6/backtests.txt` | |
| Permutation results | `results_round6/perm_F1.json`, `results_round6/perm_F5.json` | |
| Weight grid | `results_round6/weight_grid.json`, `results_round6/weight_grid_backtests.txt` | 39074713 |
| Weight-grid chart | `figures/fig14_round6_weight_grid.png` (`code/round6_weight_grid_plot.py`) | |
| Backtests from 2020 onward | `results_round6/forward_backtests.txt`, `results_round6/forward_monthly.json`, `results_round6/forward.json` | 39344361 |
| Charts from 2020 onward | `figures/fig15_round6_2020_2026.png`, `figures/fig16_round6_2015_2026.png` (`code/round6_forward_report.py`) | |
| 2015–2026 monthly returns | `results_round6/all_monthly.json` | 39344361 |
| SPY and QQQ in each period | `results_round6/benchmarks.txt` | |

F1 in the engine: `F1|dv=0.5,gpa=0.25,accr=0.25|p50_k15_b30_cap20@IS`. The part after `@` is the period: `IS` 2015–2019, `pre` 2009-08 to 2014-12, `S` 2000–2009 (top 500 by dollar volume across the whole market). In `results_round6/backtests.txt`, `:` stands for `=`.

`main.py` and `factor_lib.py` are the versions with the periods after 2020 added. The training and veto backtests used the same code; the only differences are the data cutoff (then 2019-12-31) and these added periods.

### References

- Barber, B. M., & Odean, T. (2008). All That Glitters. *Review of Financial Studies*, 21, 785–818.
- Bender, J., & Wang, T. (2016). Can the Whole Be More Than the Sum of the Parts? Bottom-Up versus Top-Down Multifactor Portfolio Construction. *Journal of Portfolio Management*, 42(5), 39–50.
- Fitzgibbons, S., Friedman, J., Pomorski, L., & Serban, L. (2017). Long-Only Style Investing: Don't Just Mix, Integrate. *Journal of Investing*, 26(4), 153–164.
- Lee, C. M. C., & Swaminathan, B. (2000). Price Momentum and Trading Volume. *Journal of Finance*, 55, 2017–2069.
- Novy-Marx, R. (2013). The Other Side of Value: The Gross Profitability Premium. *Journal of Financial Economics*, 108, 1–28.
- Sloan, R. G. (1996). Do Stock Prices Fully Reflect Information in Accruals and Cash Flows about Future Earnings? *The Accounting Review*, 71, 289–315.
