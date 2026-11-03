# Round 4 results: most-traded large caps + per-stock trend switch + volatility cap

The protocol is in [09](09_round4_protocol.md), written before any training-period grid was run. All parameters were selected using only the 2015–2019 training period. After the freeze, each window was run once only.

Run locally (32 cores). Results are in:
- `results_round4/`
- Tables are in `results_round4/tables/`
- Figures are in `figures/fig8`–`fig10`

All figures are at 10 bp one-way unless stated otherwise. All Sharpe ratios are net of the T-bill rate.

## Conclusions first

| 2015-01 to 2026-10 (continuous) | CAGR | Sharpe | Max drawdown | Longest underwater | Order days per year |
|---|---:|---:|---:|---:|---:|
| **Round 4 frozen version** | **15.6%** | **0.89** | **18.7%** | 19.5 months | 33 |
| Round 3 Version B (corrected) | 23.8% | 1.02 | 26.3% | 17.8 months | 12 |
| QQQ | 18.9% | 0.81 | 35.1% | 23.5 months | — |
| SPY | 13.9% | 0.72 | 33.7% | 23.2 months | — |

1. **By the protocol's criteria, it "met the target".** On the continuous path, annualized return and Sharpe are both above SPY's, and max drawdown is only a little over half of SPY's.
2. **Risk control is clearly better than in Round 3, but returns are lower.**
   - Of the 6 course windows, 4 have max drawdown < 10% (3 for Round 3 Version B). During COVID the drawdown was 16.3%, against 26.3% for Version B.
   - Annualized return is 8 percentage points below Version B, and also below QQQ.
3. **Windows B (2021) and C (2026) underperform SPY**, and C's Sharpe is only 0.72.
4. **The per-stock switch added no value.** What actually provided protection was the volatility cap. The switch was required in advance, and the protocol only chose among switch types. Looking back at the training-period controls, the no-switch version was better all along (pairwise win rate 90%), and out-of-sample too. The frozen version is reported as it is, per the protocol. The post-freeze revision removed the switch. See Section 9.
5. **Statistically, we cannot yet confirm it is better than SPY.** Over the full period, alpha against SPY is 5.7%/year, t = 1.86. Against QQQ it is 3.4%/year, t = 1.40.

## 1. What the training period selected, and why

**The frozen version (every item was selected from training-period data):**

1. **Stock selection.** At each month-end, rank S&P 500 constituents by average dollar volume over the past 63 trading days, counting only one share class per company, and hold the top **15**. A stock already held is replaced only after dropping out of the top **30**.
2. **Weights.** Proportional to dollar volume, at most 20% per stock.
3. **Per-stock switch.** A stock is switched off when its past-12-month return falls below **−5%**, and switched back on only when it is back above **+5%**. Checked every two weeks.
4. **Switched-off positions.** Their weight goes to the stocks still on, each scaled up to at most 1.5 times its original weight. The rest goes into T-bills.
5. **Risk cap.** Each day, compute the portfolio's realized volatility over the past 21 days. Above **15%**, cut exposure proportionally (for example, at a realized 20%, hold only 75%). Orders are placed only when the position changes by more than 10 percentage points. No leverage.

**Evidence for each dimension.** Among the 13,440 eligible configurations:
- "Average Sharpe" is the training-period average across all configurations with that option.
- "Pairwise win rate" is the share of pairs in which the selected option has the higher Sharpe, when only this dimension changes and the other 6 dimensions are identical.
- For the figure, see [fig9](../figures/fig9_round4_why_each_choice.png).

| Dimension | Selected | Average Sharpe (first half / second half) | Main rivals and pairwise win rate | Theoretical basis |
|---|---|---|---|---|
| Weights | By dollar volume | 0.83 (0.84 / 0.82) | Beats equal weight 100%, square root 97%, inverse volatility 100% | Money is concentrated in the most active large companies (Bessembinder 2018; Autor et al. 2020) |
| Number of holdings | 15 | 0.75 (0.79 / 0.72) | Beats 20 stocks 79%, 25 and 30 stocks about 90% | Same as above: the more concentrated, the closer to the few leaders |
| Per-stock switch | 12-month ±5% hysteresis band | 0.79 (0.75 / 0.83) | Beats 12-month > 0 70%, 6-month 79%, 13612W 99%, 3-month 97% | Time-series momentum is strongest at 12 months (Moskowitz, Ooi & Pedersen 2012; Antonacci 2014); the hysteresis band reduces flipping back and forth around 0 |
| Check frequency | Every two weeks | 0.72 (0.74 / 0.70) | Beats monthly 73% | Can buy back faster after a sharp fall |
| Volatility cap | 15%, no drawdown limit | 0.74 (0.74 / 0.75) | Beats 20% 69%, 12% 65%, all versions with a drawdown limit 84–94% | Moreira & Muir (2017); drawdown limits often sell at lows |
| Where switched-off positions go | Split among stocks still on | 0.71 (0.70 / 0.71) | Beats holding SPY 72%, roughly tied with holding cash (52%) | — |
| Rank buffer | Replaced only after dropping out of the top 2n | 0.69 (0.68 / 0.71) | Tied with no buffer (53%) | Novy-Marx & Velikov (2016) |

- **The strongest evidence is for "weighting by dollar volume"**: it beats equal weight in every pair. This supports the initial judgement: in 2015–2019, the most-traded stocks did have an edge.
- **The weakest evidence is for the buffer and for where the positions go**: these are basically ties. Which one is picked has little effect on the results.

**The frozen version in the training period.** In the course training window (started from scratch):
- Cumulative +113.4%, Sharpe 1.04, max drawdown 18.7%.
- SPY: +76.0%, 0.84, 19.3%. QQQ: +119.5%, 0.95, 22.8%.
- It ranks in the top 0.3% of the 13,440 eligible configurations (not first).

## 2. Validation within the training period (no data from 2020 onward)

| Test | Result | How to read it |
|---|---|---|
| Select separately in each half | Number of holdings, weights, check frequency and volatility cap come out the same in both halves; switch, buffer and position destination differ | The first four choices are stable; the last three involve some luck |
| Rank correlation between the halves | 0.41 | Moderate. Configurations that are good in the first half are mostly not bad in the second half |
| Frozen version's rank in each half | Top 6% in the first half, top 1% in the second half | Does not rely on one segment only |
| Probability of backtest overfitting (CSCV, 16 segments, 12,870 splits) | Picking the single best: **55%**; main-effects selection: **28%** | Picking the top configuration directly has a better-than-even chance of falling below the median in the other half; main-effects selection is clearly more stable |
| Deflated Sharpe ratio (DSR) | 0.80 on 13,440 configurations; 0.98 on the effective number of independent trials (about 2) | Configurations are highly correlated; truly independent "bets" are few |
| SPA test (does the best configuration significantly beat SPY) | p = 0.52 | Configurations with risk control do not significantly beat SPY in the training period. For the 43 Round 3 configurations without risk control, p = 0.04 |
| Frozen version vs SPY | Excess 3.8%/year, t = 0.98 | Not significant even within the training period |
| Rebalance-date luck (rebalancing 0/5/10/15 days before month-end) | Sharpe 1.00–1.11, annualized 15.6–17.5% | Some luck, but the magnitude is small |
| Parameter neighbourhood (25 neighbours changing one dimension only) | Sharpe 0.75–1.05, mostly 0.9–1.05 | On a plateau, not an isolated peak; only changing the weights or switching to 13612W is clearly worse |

## 3. Run once only after the freeze

### Course windows (each started from scratch, $10 million, 10 bp), against the course guidelines

| Window | Return | SPY | QQQ | Round 3 Version B | Sharpe | Max drawdown | Longest underwater | Daily vol |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Training period 2015–19 | +113.4% ✓ | +76.0% | +119.5% | +118.7% | 1.04 ✓ | 18.7% ✗ | 14.3 mo ✗ | 0.9% ✓ |
| A 2024 H1 | +20.7% ✓ | +16.7% | +20.5% | +34.8% | 2.13 ✓ | 8.5% ✓ | 3.1 mo ✓ | 1.0% ✓ |
| B 2021-03 to 10 | +9.0% ✗ | +12.0% | +12.7% | +13.9% | 1.08 ✓ | 8.0% ✓ | 2.3 mo ✓ | 0.9% ✓ |
| C 2026-05 to 10 | +7.1% ✗ | +7.6% | +6.4% | +15.5% | 0.72 ✗ | 7.5% ✓ | 2.6 mo ✓ | 1.0% ✓ |
| COVID 2020-02 to 08 | +6.9% ✓ | +0.2% | +17.2% | +21.0% | 0.75 ✗ | 16.3% ✗ | 4.7 mo ✗ | 1.2% ✓ |
| Liberation Day 2025-04 to 06 | +5.0% ✓ | +4.3% | +8.9% | +12.1% | 1.61 ✓ | 4.4% ✓ | 0.8 mo ✓ | 1.0% ✓ |

✓ / ✗ are against the course guidelines: return above SPY, Sharpe ≥ 1, max drawdown < 10%, drawdown duration < 4 months, daily volatility < 3%. With costs from 0 to 25 bp, returns in each window differ by no more than 1 percentage point.

- Daily volatility meets the guideline in all 6 windows. The other 4 items each meet it in 4 windows.
- **Drawdown control is much better than in Round 3 Version B**: 7.5% vs 17.1% in Window C, and 16.3% vs 26.3% in COVID.
- **The cost is lagging in rallies**: returns in Windows A, B and C are all clearly below Version B's.

### Continuous path and robustness

| | CAGR | Sharpe | Max drawdown |
|---|---:|---:|---:|
| Frozen version, 10 bp | 15.6% | 0.89 | 18.7% |
| 0 bp / 25 bp / 50 bp | 16.1% / 14.9% / 13.8% | 0.92 / 0.86 / 0.79 | 18.6–19.3% |
| Filled one day later | 15.6% | 0.89 | 18.8% |
| Changed to 10 stocks (control) | 15.3% | 0.87 | 18.7% |

- **Results are not sensitive to costs or fill timing.** Orders go out on 33 days a year, and annual traded value is about 3.9 times NAV.
- **Average equity exposure is only 66%**; the rest is in T-bills. This is the main reason returns are below Version B's.

### By calendar year

| | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 YTD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Round 4 | 12.5% | 8.7% | 37.1% | 0.1% | 27.1% | 22.4% | 23.8% | **−13.2%** | 24.4% | 22.5% | 17.7% | 9.9% |
| Round 3 Version B | 13.1% | 6.4% | 38.9% | 8.3% | 20.8% | 48.6% | 28.7% | −14.9% | 57.3% | 45.2% | 23.5% | 23.3% |
| SPY | 3.1% | 12.0% | 21.7% | −4.6% | 31.2% | 18.4% | 28.7% | −18.2% | 26.2% | 24.9% | 17.7% | 13.7% |

The years that beat SPY are mainly down or choppy years (2015, 2018, 2022). In big bull-market years (2019, 2021, 2023, 2024) it cannot keep up.

### Alpha against SPY and QQQ (regressions of daily excess returns, Newey-West t-statistics)

| Phase | CAGR | Sharpe | Alpha vs SPY (t) | beta | Alpha vs QQQ (t) |
|---|---:|---:|---:|---:|---:|
| 2015–2019 training period | 16.4% | 1.04 | 5.3% (1.39) | 0.89 | 2.9% (0.95) |
| 2020–2022 | 9.6% | 0.61 | 5.2% (0.83) | 0.46 | 4.4% (0.87) |
| 2023–2024 | 23.6% | 1.17 | 1.8% (0.26) | 0.83 | −2.7% (−0.51) |
| 2025-01 to 2026-10 | 15.2% | 0.72 | 1.7% (0.22) | 0.73 | 0.7% (0.12) |
| Full period | 15.6% | 0.89 | 5.7% (1.86) | 0.64 | 3.4% (1.40) |

Beta is only 0.64, and most of the excess return comes from taking less market risk. From 2023 onward, there is almost no alpha against QQQ.

## 4. Post-hoc breakdown: what each part did

For explanation only. Parameters are not changed as a result. Continuous path, 10 bp:

| Version | CAGR | Sharpe | Max drawdown |
|---|---:|---:|---:|
| Frozen version | 15.6% | 0.89 | 18.7% |
| Without the per-stock switch | 18.6% | **1.03** | 22.8% |
| Without the risk-control layer (volatility cap) | 20.3% | 0.75 | **39.1%** |
| Without both (only "top 15 by dollar volume, weighted by dollar volume" remains) | 25.9% | 0.90 | 48.8% |
| Switched-off positions moved to cash instead | 14.9% | 0.89 | 17.8% |

- **The volatility cap is the main protection.** Without it, max drawdown rises from 18.7% to 39.1%.
- **The per-stock switch contributed negatively from 2020 onward.** Without it, Sharpe actually rises from 0.89 to 1.03. This matches the Round 3 finding: a slow per-stock switch first avoids the fall, but buys back too late.
- **In fact, the training period already showed that the switch added no value.** Under the protocol, "no-switch" configurations were not eligible (the design required a switch, worked out in detail), and they were run only as controls. Looking back at these controls:
  - Given a risk-control layer, the average training-period Sharpe is 0.87 for no-switch configurations and 0.69 for configurations with a switch.
  - In the 224 pairs that change only "switch or no switch", the selected 12-month hysteresis band wins only 10%.
  - The frozen version itself without the switch gives 16.6% / 1.05 / 19.2% in the training period. With the switch it gives 16.1% / 1.02 / 19.1%. The drawdown is almost the same.
  - In other words, on the question of "switch or no switch", the training-period data itself leans toward no switch. The protocol picked the best among switch types, but never asked whether the switch should exist. This could be seen in the training period, without out-of-sample data.
- **With only the stock-selection layer left**, annualized return is 25.9% but drawdown is 48.8%. This shows that the universe itself has strong returns, and that risk control trades return for lower drawdown.

## 5. Appendix: the same parameters in 2000–2014

| 2000-01 to 2014-12 | CAGR | Sharpe | Max drawdown |
|---|---:|---:|---:|
| Round 4 frozen version | 2.8% | 0.14 | 41.9% |
| Round 3 Version B | 1.6% | 0.06 | 49.4% |
| SPY | 4.5% | 0.23 | 55.2% |
| QQQ | 1.6% | 0.14 | 83.0% |

See [fig10](../figures/fig10_round4_2000_2014.png).

- Drawdown is 13 percentage points smaller than SPY's, but the return is still below SPY's.
- "Buying the most-traded large caps" was not a profitable direction in 2000–2014, and risk control could only reduce losses. As with the Round 3 conclusion, this is a failure case the report must cover.

## 6. One trade: NVDA, October 2018 to November 2019

1. **August–September 2018: held.**
   - NVDA ranked 5–6 by dollar volume, was up 52–66% over the past 12 months, and the switch was on.
   - Dollar-volume weighting gave it about 6–7%.
2. **October 2018: the risk-control layer moved first.**
   - The market fell sharply, the portfolio's 21-day volatility rose quickly, and equity exposure dropped from 98% to 40% by the end of October.
   - NVDA was reduced along with it, in 4 steps (10-11, 10-17, 10-26, 11-01). This step looks only at portfolio volatility, not at individual stocks.
3. **2018-11-23 (two-week check date): the switch turned off.**
   - After the plunge on earnings, NVDA's past-12-month return became −32.4%, below −5%.
   - The remaining position was sold at the close on 11-26, at an adjusted price of $3.78.
   - Its weight went to AMZN, AAPL, MSFT and others still on. But the risk-control layer was holding total exposure at 30–40% at the time, so most of it was actually in T-bills.
4. **The following year.**
   - NVDA fell another 17% by 2018-12-24, and the switch avoided this stretch.
   - But the switch waited until the 12-month return was back above +5%, and turned on again only on 2019-11-22. The stock was bought back on 11-25, at a price 45% above the sale price. SPY rose 19.5% over the same period.

**This trade shows the trade-off in these rules:** they avoided the deepest part of the fall, but bought back late. The same thing happened again in 2022:
- Sold in 2022-06;
- It then fell another 32%;
- When it was bought back in 2023-04, the price was 63% above the sale price.

This is exactly where the Section 4 point that "the switch contributed negatively from 2020 onward" comes from.

The check-by-check record is in `results_round4/tables/R4_decision_log.csv.gz`. Each check has the dollar-volume rank, 12-month return, switch state and base weight.

## 7. QuantConnect cross-check

The code is in [qc/round4/main.py](../qc/round4/main.py), and has been added to the QC project (ID 38764130). Differences from the local engine:
- Constituents come from QC's SPY constituent data;
- Cash sits in BIL, and trading costs are charged on it;
- Order quantities are computed from the previous day's close.

**QC backtest of the training period, 2015-01-01 to 2020-01-01** ("Measured Yellow Chimpanzee", LEAN 2.5.0.0.18217, took 140 seconds):

| | QC | Local engine |
|---|---:|---:|
| Cumulative return | +107.3% | +113.4% |
| CAGR | 15.7% | 16.4% |
| Max drawdown | 19.2% | 18.7% |
| Annualized volatility | 12.3% | about 13% |
| Fees | $477,000 | — |

- The two differ by about 0.7 percentage points a year, and by 0.5 percentage points in drawdown. The replication can be considered successful.
- The Sharpe shown on the QC page is 0.79. It is computed with QC's own risk-free rate model and definition, and cannot be compared directly with this document's "daily return minus T-bills" Sharpe of 1.04.
- There are 1,790 orders, more than the local "order days", because each risk-control adjustment places small orders on all 15 stocks at once.

## 8. Known issues

1. **The design space is not fully clean.**
   - The choice of grid dimensions drew on problems seen in Round 3: the switch recovering too slowly and the large COVID drawdown. And Round 3 had seen 2020–2026.
   - The values within each dimension and the final selection used only training-period data, but "what to consider" itself carries hindsight.
2. **The number of holdings is 15, not the roughly 20 originally envisaged.**
   - In the training period, 15 stocks beat 20 stocks in 79% of pairs.
   - But for the frozen version itself, Sharpe is 1.020 with 20 stocks and 1.022 with 15, almost the same. Per the protocol, 15 was taken.
3. **The per-stock switch added no value, in the training period or out-of-sample.** See Section 4. It was included as a hard requirement of the protocol. If the next version removes it, the basis can be the training-period pairwise comparison alone (win rate 10%), without relying on results from 2020 onward. But we have already seen the out-of-sample data, so this change must be stated as a "revision" and cannot be treated as the original choice. The revision is in Section 9.
4. **Main-effects selection ignores interactions between dimensions.** Take check frequency: on average, every two weeks is better (win rate 73%), but for the frozen version's combination, switching to monthly checks gives a training-period Sharpe of 1.05, slightly above 1.02.
5. **Statistical significance is insufficient.** Over the full period t = 1.86, far below 3.
6. **Returns are below Round 3 Version B's.** If you care more about returns, Version B is more aggressive. If you care more about drawdown and methodological cleanness, Round 4 is better. For the trade-off between the two, see 11.

## 9. Revision: dropping the per-stock switch (after the freeze)

The code is in `code/switch_check.py` and `code/revise_round4.py`. Results are in `results_round4/switch_check/` and `results_round4/revision/`.

### Why it was dropped

Section 4 already showed that the switch added no value in the training period. Here it is checked again using only 2015–2019.

1. **Same configuration, changing only the switch** (training-period grid):

| 2015–2019 | CAGR | Sharpe | Max drawdown | Annual volatility | Order days per year |
|---|---:|---:|---:|---:|---:|
| With switch (frozen version) | 16.1% | 1.02 | 19.1% | 14.7% | 32 |
| No switch | 16.6% | 1.05 | 19.2% | 14.7% | 24 |

   The switch did not lower volatility or drawdown. It only reduced return and added trades.

2. **Each of the 10 switch types paired against "no switch"**: other dimensions identical, holdings ≥ 15, with a risk-control layer, 1,344 pairs per type.
   - The share beating "no switch" on Sharpe is at most 18% (12-month ±5% band) and at least 0.1% (13612W).
   - On average, return is 1.8–5.5 percentage points a year lower. The average drawdown difference is within ±1.1 percentage points.

3. **Supplementary check: 2000–2014.** The switch was designed for long bear markets, and the training period has none. 2000–2014 has two (the dot-com bubble, 2008), and this data also played no part in any selection. The result is still that the switch does not pay:

| 2000–2014 (10 bp one-way) | CAGR | Max drawdown |
|---|---:|---:|
| Frozen version (with switch, volatility cap 15%) | 2.8% | 41.9% |
| Switch removed only | 3.7% | 44.8% |
| Switch removed, cap changed to 12% | 3.3% | 38.3% |
| With switch, no risk-control layer | 0.4% | 62.6% |
| Neither | −1.1% | 82.3% |
| SPY | 4.5% | 55.2% |

   - **The switch and the volatility cap do the same job.** Used alone, the switch can cut drawdown from 82% to 63%. With the volatility cap in place, it cuts only 2.9 percentage points more: in a fall, volatility rises first, and the cap has already cut exposure.
   - **For a lower drawdown, lowering the cap is better value than adding a switch.** "No switch + 12%" beats the frozen version on both annualized return and drawdown.
   - **The switch's cost comes in rebound years.** It helped in down years: +6 percentage points combined in 2000–2002, +9 in 2011. But it lost a lot in the first year after a bear market: −10 in 2003, −14 in 2009. The reason is that a stock is bought back only when its 12-month return is above +5% again, so after a rebound from the bottom it has to wait several months. This matches the "momentum crashes" finding of Daniel & Moskowitz (2016): the largest losses of momentum strategies occur when the market rebounds sharply after a bear market. The post-freeze year 2023 (−28) shows the same pattern.

### How it was changed

The protocol changes in one place only: the eligibility condition changes from "must have a switch" to "no switch". The other conditions stay the same (holdings ≥ 15, with a risk-control layer), giving 224 configurations. The grid, selection rule and candidate checks are unchanged, and main-effects selection is redone under the original rules:

| Dimension | Reselected | Frozen version | Training-period basis (pairs within the 224 configurations) |
|---|---|---|---|
| Number of holdings | 15 | 15 | Beats 20 stocks 88% |
| Weights | By dollar volume | By dollar volume | Beats equal weight 100% |
| Rank buffer | No buffer | Sold only after dropping out of the top 30 | Wins 60%, the two halves disagree |
| Risk-control layer | Volatility cap 20% | 15% | Beats 15% 97%, better in both halves |

The revised version `R4_n15_dv_b0_none_M_cash_vt20` has 20.2% / 1.14 / 21.6% in the training period, and ranks first among the 224 configurations. Here main-effects selection and picking the top configuration directly happen to agree.

### Run once only after the freeze

Return / Sharpe / max drawdown, 10 bp one-way, each window started from scratch:

| Window | Frozen version | Revised version | Switch removed only (control) |
|---|---|---|---|
| Training period | 113.4% / 1.04 / 18.7% | 150.4% / 1.14 / 21.6% | 115.1% / 1.05 / 19.2% |
| A 2024H1 | 20.7% / 2.13 / 8.5% | 27.0% / 2.12 / 12.7% | 25.3% / 2.54 / 9.3% |
| B 2021 | 9.0% / 1.08 / 8.0% | 11.3% / 1.13 / 9.8% | 9.1% / 1.09 / 8.0% |
| C 2026 | 7.1% / 0.72 / 7.5% | 12.3% / 1.02 / 10.0% | 8.7% / 0.90 / 7.0% |
| COVID | 6.9% / 0.75 / 16.3% | 4.8% / 0.48 / 20.1% | 3.8% / 0.46 / 16.7% |
| Liberation Day | 5.0% / 1.61 / 4.4% | 5.1% / 1.28 / 6.0% | 4.0% / 1.27 / 4.5% |
| 2015–2026 continuous (annualized) | 15.6% / 0.89 / 18.7% | 21.6% / 1.01 / 31.7% | 18.6% / 1.03 / 22.8% |
| 2000–2014 (annualized) | 2.8% / 0.14 / 41.9% | 3.0% / 0.15 / 58.4% | 3.7% / — / 44.8% |

- The revised version has the highest return: 21.6% annualized over 2015–2026, above QQQ's 18.9%. With costs raised to 50 bp it is still 20.1%, and filling one day later does not change the result.
- **But max drawdown rises to 31.7%, only slightly smaller than SPY's 33.7%.** This drawdown ran from 2021-11 to 2022-12. In 2022 the revised version lost 26.3%, the frozen version 13.2% and SPY 18.2%. In 2000–2014 the drawdown was 58.4%, even larger than SPY's.

### Lesson: the volatility cap is a risk preference and should not be picked by Sharpe

- The selection rule looks only at training-period Sharpe. With the switch removed, the 20% cap has the higher training-period Sharpe, so the rule picked it.
- But the level of the cap mainly decides how much risk is taken. The Sharpe difference between 15% and 20% in the training period comes from the paths of two falls, in 2015–16 and late 2018. Neither was deep, so they do not reveal the cost of a wider cap in a long bear market.
- **A more reasonable approach:** set the cap in advance from a risk budget, for example by working back from the requirement "max drawdown < 10%, daily volatility < 3%". Use the training period only to pick parameters such as stock selection and weights. This goes into the next round's protocol.

### Status at the end of Round 4

- All three sets of results are kept: the frozen version, the revised version and "switch removed only". Which one to use in the end is decided in the next round.
- The code on QC is still the frozen version (with the switch).
- Later decision: the main version is the Round 5 final version. See [17](17_round5_report.md).
