# Replication Results and Comparison (Round 1: 22 configurations × 3 cost levels)

The official results were run on Vast.ai: the data were downloaded again, all engine checks passed, and the logs are in `vast_logs/main_run/`. A local rerun matches the Vast results day by day: the daily return differences for 20 configurations are 0. The only two exceptions are Faber sector rotation and GEM, whose rules I changed to follow the original text after a local trial run. SPY's annualized return of 13.69%, Sharpe of 0.822 and max drawdown of 33.70% since 2015 match a separately written backtest code digit for digit, which shows that the data and return definitions are consistent.

**Definitions.** Costs are an assumed per-side charge on traded value. Sharpe uses daily returns with a risk-free rate of 0. Every time window is cut from the same continuous equity curve. The ETF group is not fully tradable until 2004–2005, so long-run comparisons use 2005 onward.

## One-Line Conclusions

- **By Sharpe, no configuration beats SPY since 2015**, with or without costs. The closest are residual momentum (0.80 with no costs, 0.76 at 10bp) and the Faber sector relative strength ETF strategy (0.79, 0.76). SPY is 0.82.
- **Over the longer span since 2005, only the "sector moving average" still beats SPY at 25bp** (Sharpe 0.75 vs 0.64, max drawdown 18% vs 55%), but its annualized return is lower (8.0% vs 10.9% at 10bp).
- **Among individual-stock strategies, the 52-week high has the lowest turnover and the best long-run risk-adjusted result**: full-period Sharpe 0.64, SPY 0.56; total buying and selling per year is only 2.5 times NAV; median holding is 252 trading days. However, it trails SPY after 2015.

## Table 1: 2015-01 to 2026-10-29, 10 bp one-way

"Share replaced" means the value fully sold on each rebalance day ÷ NAV. Trades that only reset equal weights are not counted. "Median holding" is in trading days.

| Configuration | Annualized | Sharpe | Max drawdown | Longest underwater (days) | Annual trading ÷ NAV | Order days per year | Share replaced per rebalance | Median holding |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SPY buy and hold | 13.7% | 0.82 | 33.7% | 488 | — | — | — | — |
| RSP equal-weight buy and hold | 10.8% | 0.66 | 39.0% | 517 | — | — | — | — |
| JT 12-1 monthly (baseline) | 13.2% | 0.67 | 35.9% | 421 | 7.6 | 13.7 | 26% | 42 |
| JT 12-1 quarterly | 13.0% | 0.65 | 37.2% | 527 | 4.1 | 5.9 | 32% | 64 |
| Rank buffer (buy 50, keep 100) | 11.5% | 0.60 | 37.4% | 505 | 4.2 | 13.9 | 13% | 107 |
| Novy-Marx 12-7 | 10.6% | 0.58 | 37.3% | 382 | 10.8 | 13.6 | 38% | 39 |
| 52-week high (top 30%, 6 overlapping batches) | 10.5% | 0.70 | 36.4% | 528 | **2.5** | 19.1 | **1%** | **252** |
| Residual momentum | 13.8% | 0.76 | 39.2% | 343 | 8.4 | 13.3 | 30% | 41 |
| FIP quarterly (Gray & Vogel) | 10.2% | 0.54 | 36.7% | 575 | 4.9 | 4.4 | 53% | 64 |
| Clenow Stocks on the Move | 5.1% | 0.37 | 36.6% | 773 | 11.5 | 41.4 | 10% | 43 |
| Volatility-managed momentum | 6.5% | 0.52 | 29.0% | 853 | 5.4 | 13.7 | 18% | 42 |
| SPY 10-month moving average filter + JT | 4.6% | 0.34 | 32.1% | 801 | 7.7 | 12.5 | 30% | 42 |
| Market state + 6-1 momentum (6 overlapping batches) | 14.0% | 0.74 | 36.4% | 548 | 3.8 | 16.6 | 4% | 147 |
| Moving-average distance MA21/MA200 | 10.8% | 0.59 | 36.6% | 671 | 8.5 | 13.8 | 28% | 43 |
| Strong stocks in strong sectors | 9.1% | 0.53 | 34.8% | 482 | 11.3 | 13.0 | 42% | 23 |
| All-time-high breakout + 10x ATR stop | 8.3% | 0.53 | 31.2% | 746 | 5.2 | 65.3 | 4% | 67 |
| ML ridge regression (GKX price features) | 6.8% | 0.45 | 38.0% | 682 | 15.6 | 13.4 | 58% | 22 |
| ML gradient-boosted trees | 8.5% | 0.52 | 39.5% | 550 | 18.6 | 12.5 | 74% | 22 |
| ETF: Faber sector relative strength top 3 | 12.4% | 0.76 | 31.1% | 473 | 6.1 | 12.0 | 24% | 42 |
| ETF: sector 10-month moving average | 7.3% | 0.78 | **15.0%** | 633 | 4.0 | 12.0 | 10% | 125 |
| ETF: Antonacci GEM | 5.0% | 0.39 | 38.7% | 699 | 4.2 | 3.5 | 61% | 63 |
| ETF: Keller VAA-G4 | 3.0% | 0.31 | 19.7% | 1128 | 15.1 | 9.5 | 80% | 22 |

## Table 2: Longer Periods, 10 bp one-way

| Configuration | From 2005: annualized / Sharpe / drawdown | From 1998: annualized / Sharpe / drawdown |
|---|---|---|
| SPY | 10.9% / 0.64 / 55% | 9.3% / 0.56 / 55% |
| JT 12-1 monthly | 9.5% / 0.51 / 59% | 11.0% / 0.55 / 59% |
| 52-week high K6 | 9.8% / **0.63** / 49% | 9.9% / **0.64** / 49% |
| Residual momentum | 10.5% / 0.58 / 54% | 9.6% / 0.55 / 54% |
| Market state + 6-1 | 9.4% / 0.55 / 56% | 8.3% / 0.51 / 56% |
| All-time-high breakout | 7.0% / 0.49 / 34% | 7.9% / 0.52 / 41% |
| SPY moving-average filter + JT | 7.4% / 0.49 / 32% | 9.9% / 0.60 / 32% |
| ETF: sector 10-month moving average | 8.0% / **0.80** / **18%** | Can only run from 2000 |
| ETF: Faber sector relative strength | 10.4% / 0.64 / 45% | Same as above |
| ETF: VAA-G4 | 8.5% / 0.66 / 21% | Can only run from 2004 |

JT's annualized return from 1998 is above SPY's, mainly because of the 1998–1999 tech bubble: in those two years JT rose 40% and 57%, and SPY rose 29% and 20%. JT also fell somewhat less in 2000–2002. After 2005, momentum's edge over SPY disappears.

## Costs: Which Strategies Lose Their Edge Once Costs Are Counted

The full table is in `results/tables/cost_sensitivity.csv`. The table below shows the change since 2005, from 0bp to 25 bp per side:

| Configuration | 0bp annualized / Sharpe | 25bp annualized / Sharpe | Lost to costs per year |
|---|---|---|---:|
| ML gradient-boosted trees | 10.6% / 0.57 | 5.7% / 0.36 | 4.9 pts |
| ML ridge regression | 7.7% / 0.50 | 3.8% / 0.30 | 3.9 |
| Keller VAA-G4 | 10.1% / **0.76** | 6.2% / 0.50 | 3.9 |
| Clenow | 8.0% / 0.52 | 4.7% / 0.35 | 3.3 |
| Strong stocks in strong sectors | 8.7% / 0.50 | 5.7% / 0.37 | 3.0 |
| Novy-Marx 12-7 | 10.6% / 0.54 | 7.7% / 0.43 | 2.9 |
| Residual momentum | 11.4% / 0.63 | 9.0% / 0.52 | 2.4 |
| JT 12-1 monthly | 10.4% / 0.54 | 8.3% / 0.46 | 2.1 |
| 52-week high K6 | 10.0% / 0.64 | 9.4% / 0.61 | **0.7** |
| Sector 10-month moving average | 8.4% / 0.84 | 7.5% / **0.75** | **1.0** |

Two direct examples:

- **Machine learning.** Without costs, the boosted trees' annualized return since 2005 (10.6%) is above the JT baseline (10.4%). At 25 bp per side only 5.7% remains, far below JT's 8.3%. The reason is that it replaces 60–74% of the portfolio every month. What improves is only the signal, and turnover eats all of it.
- **VAA-G4.** Without costs its Sharpe is 0.76, above SPY's 0.64. At 25bp only 0.50 remains, because it often switches the whole portfolio between stocks and bonds, and its total buying and selling per year is about 12–15 times NAV.

## Is Low Turnover Worth It: A Direct Answer

**1. Just changing monthly to quarterly does not pay.**
- With JT moved to quarterly, total buying and selling falls from 7.7 times to 4.2 times, and order days fall from 14.7 days to 6.5 days.
- But the annualized return since 1998 falls from 11.0% to 9.7% (10bp), and since 2005 from 9.5% to 8.6%. Only after 2015, at a cost of 25bp, is the quarterly version slightly better (12.3% vs 11.9%).
- Quarterly checks miss changes of leadership between two checks. Each rebalance also replaces 29–32% of the portfolio, even more than the monthly 24–26%.

**2. Even with monthly or quarterly checks, half the portfolio can be replaced at once.**
- Gray & Vogel's quarterly FIP strategy replaces 46–53% on average each time.
- ML boosted trees replace 60–74% each month.
- VAA and GEM switch the whole portfolio, 60–80% at a time.
- Low check frequency does not mean low turnover.

**3. What really lowers turnover without hurting returns much is the holding structure, not the check frequency.**
- The 52-week high and market-state momentum both use overlapping holdings: "add one batch each month, hold each batch for 6 months". Only 1–4% is truly sold out each time, median holding is 147–252 trading days, and total annual buying and selling is 2.5–3.8 times.
- Of these, the 52-week high has the highest long-run Sharpe among individual-stock strategies.
- There are two costs. First, each month it resets equal weights for stocks still on the list, so order days per year are actually 19–21 days. Second, the 6 batches together hold about 310 stocks on average, which amounts to removing the roughly 40% of the S&P 500 furthest from their highs. The portfolio looks more like a "strong large-cap index", with a beta of about 0.85. Part of its low turnover comes from this broad diversification.

**4. The rank buffer (buy the top 50, sold only after dropping out of the top 100) halves turnover, but returns fall too.**
- Total buying and selling falls from 7.7 times to 4.2 times, and median holding rises from 42 days to 107 days.
- But at 10bp the full-period annualized return falls from 11.0% to 10.6%, and since 2015 from 13.2% to 11.5%.
- At 25bp, the two tie since 2005 (8.26% vs 8.29%), and since 1998 the buffer version is actually slightly higher (9.9% vs 9.7%). But since 2015 it is still 1.1 percentage points lower.

This is exactly the question Round 2 tests. See [05](05_innovation_experiment_protocol.md) and [04](04_conclusions_and_walkthroughs.md).

## Strategies That Cut Drawdown by Staying Out of the Market: Compared With "SPY at the Same Exposure"

SPY and JT are scaled down to each strategy's average exposure and compared, to see whether the lower drawdown comes from timing or only from holding less. The table shows figures at 10bp since 2005:

| Configuration | Average exposure | Strategy: annualized / Sharpe / drawdown | SPY at same exposure | JT at same exposure |
|---|---:|---|---|---|
| Volatility-managed momentum | 64% | 5.9% / 0.49 / 30% | 7.3% / 0.64 / 39% | 6.7% / 0.51 / 42% |
| SPY moving-average filter + JT | 81% | 7.4% / 0.49 / 32% | 9.0% / 0.64 / 47% | 8.1% / 0.51 / 51% |
| Clenow | 84% | 6.8% / 0.46 / 37% | 9.3% / 0.64 / 48% | 8.3% / 0.51 / 52% |
| All-time-high breakout | 92% | 7.0% / 0.49 / 34% | 10.1% / 0.64 / 52% | 8.9% / 0.51 / 56% |
| Market state + 6-1 | 88% | 9.4% / 0.55 / 56% | 9.7% / 0.64 / 50% | 8.7% / 0.51 / 54% |

- **None of these individual-stock strategies that rely on timing or stops has a Sharpe above "holding a bit less SPY".** They do lower drawdowns, but returns fall more.
- The volatility-managed version's drawdown (30%) is below that of SPY at the same exposure (39%), but its Sharpe is also lower (0.49 vs 0.64).
- Only the ETF group's "sector 10-month moving average" is a true timing improvement. Since 2005 it has had 75% of capital in sector ETFs on average, with the rest in SHY: annualized 8.0%, Sharpe 0.80, max drawdown 18%. SPY at the same 75% exposure gives 8.4%, 0.64, 44%. Returns are about the same and the drawdown is much smaller. However, since 2015 its annualized return (7.3%) is below that of SPY at the same exposure (10.3%).

## Course Windows (10 bp one-way, cumulative return / max drawdown)

I have already seen all these years, so what follows can only be called a segmented comparison, not an independent out-of-sample test. The course PDF writes the end date of the COVID window as "8/1/202". It is treated as 2020-08-01. Window C data end on 2026-10-29.

| Configuration | IS 2015–19 | B 2021-03–09 | A 2024H1 | C 2026-05–10 | COVID 2020-02–07 | Liberation Day 2025-04–05 |
|---|---|---|---|---|---|---|
| SPY | 72.9% / 19.3% | 13.9% / 5.0% | 15.2% / 5.4% | 7.6% / 4.5% | 2.6% / 33.7% | 5.4% / 12.1% |
| JT 12-1 | 47.6% / 25.6% | 5.5% / 8.8% | 17.2% / 7.8% | 7.1% / 19.4% | 1.8% / 35.9% | 7.4% / 13.2% |
| 52-week high K6 | 68.3% / 16.7% | 11.6% / 5.8% | 9.0% / 5.7% | 5.1% / 5.3% | −2.5% / 36.4% | 2.2% / 11.4% |
| Residual momentum | 43.1% / 23.9% | 9.2% / 6.6% | 6.9% / 6.1% | 11.5% / 13.2% | −4.5% / 39.2% | 2.1% / 12.6% |
| Sector 10-month moving average ETF | 32.9% / **10.2%** | 11.8% / **4.2%** | 7.1% / **4.3%** | 5.5% / **3.2%** | 0.6% / **11.0%** | −0.4% / **4.9%** |
| Faber sector relative strength ETF | 48.4% / 14.6% | 4.0% / 10.6% | 9.0% / 5.4% | 15.2% / 6.3% | 8.0% / 31.1% | −1.9% / 13.1% |

- **No configuration meets the course requirement of "max drawdown < 10% and Sharpe ≥ 1 in all windows".** The closest is the sector 10-month moving average: in four of the six windows the drawdown is below 10%, and IS (10.2%) and COVID (11.0%) slightly exceed it. But its Sharpe is only 0.69 in IS, 0.15 in COVID and −0.16 in Liberation Day.
- Long-only individual-stock momentum portfolios all have drawdowns of around 35% during COVID. Without risk control at the portfolio level, drawdowns cannot get below 10%.

## Files

- `results/summary.csv`, `results/tables/windows_all.csv`: all configurations × costs × time windows.
- `results/tables/main_10bp.csv`: the full version of Tables 1 and 2 on this page, with VaR, Beta and monthly win rate.
- `results/turnover.csv`: turnover measures. The full-period definition starts in 1998, and a separate set since 2015 is also listed.
- `results/fills/`: 66 per-trade fill files.
- `figures/`: scatter plots of turnover against Sharpe, and equity curves.
