# Round 5 report: equity sleeve, risk tools, trend sleeve and total-volatility target

This page is the full Round 5 report. The protocol is in [16](16_round5_execution_protocol.md); the rules for every component were written before it ran.

**Data basis:**
- All numbers come from QuantConnect backtests on QC data.
- Selection uses only the 2015–2019 training period; the two periods 2009-08 to 2014-12 and 2000–2009 can only veto.
- After the final version was frozen, 2020-01 to 2026-10 was run once only. The results of Version 4.1 and earlier rounds on this period had already been seen; see section 9.

**Interactive chart:** [figures/round5_vol_target.html](../figures/round5_vol_target.html). Drag the total-volatility target σ\* and switch the leverage cap L to see how return and drawdown change across the three periods. You can also switch to the "Add futures trend sleeve" comparison group.

## Conclusions first

1. **Equity sleeve: neither residual momentum nor Black–Litterman improved on Version 4.1.**
   - The five alternatives have a training-period Sharpe of 0.76–0.87; Version 4.1 has 1.02.
   - All three view strengths are worse than no views. One possible reason: the market, size and value factors that residual momentum strips out are exactly where the returns of large-cap growth stocks came from in these years.
2. **Among the tools for cutting risk, selling stocks is the best value.**
   - Shorting ES futures hedges only the market part, and the drawdown is actually larger (22.7% against 19.7%).
   - Buying SPY put spreads has the lowest cost per point of drawdown reduced, but only brings the drawdown from 31.9% down to 28.7%.
3. **Trend sleeve: none of the six candidates passed the retention criteria written in advance, so the final version does not include one.**
   - The candidates are 4 ETF versions and 2 futures versions, covering long-only and long-short.
   - 2015–2019 was a bad period for trend following: the futures versions lost money and the long-only ETF versions returned 3–5% a year.
   - It really is good insurance in a long bear market: with it, the portfolio's 2000–2009 drawdown falls from 49% to 17%. The cost is that the training-period annualized return falls from 16% to 5%.
4. **The total-volatility target was built as a continuous function of σ\* (8%–20%, four leverage caps).**
   - At 1.2–1.4x leverage the training-period annualized return reaches 18–21%, but drawdowns in all three periods are close to or beyond SPY's.
   - No leveraged combination robustly meets the rule. So the rule falls back to **σ\* = 18.5%, L = 1.0**: no leverage, and only a small extra exposure cut when Version 4.1's realized volatility exceeds 18.5%.
5. **The final version passed the QC check, and the test period was run once only after the freeze:**
   - In the continuous 2009–2019 backtest, the training period shows 16.1% annualized, Sharpe 1.11 and max drawdown 17.4%; SPY shows 11.6%, 0.83 and 19.4%.
   - 2020-01 to 2026-10: 18.0% annualized, Sharpe 0.95 and max drawdown 23.4%; SPY shows 14.9%, 0.66 and 33.7%. This is almost the same as Version 4.1 (18.4%, 0.94, 23.2%).
6. **The long-bear risk remains.** Version 4.1 drew down 51% in the 2000–2002 tech-bubble collapse, deeper than SPY over the same period. None of this round's risk-layer changes can stop it; the trend sleeve, which can, was not selected because it was too weak in the training period. This is the most important trade-off of the round, and section 8 has suggestions.

## 0. What was done

| Component | QC project | Code | Backtests |
|---|---|---|---:|
| Equity sleeve (E0–E5) and risk tools (H0–H3) | 38861790 | `qc/round5/equity_sleeve.py` | 17 |
| Futures trend sleeve (T5, T6) | 38861788 | `qc/round5/futures_trend.py` | 2 |
| ETF trend sleeve version 2 (T1–T4, 2000–2019) | 38861789 | `qc/round5/trend_sleeve_v2.py` | 4 |
| Cash return (BIL buy and hold) | 38862001 | `qc/round5/cash_series.py` | 1 |
| Final version | 38862989 | `qc/round5/final.py` | 8 |

- The continuous curves of the portfolio layer are built from the daily NAVs of each sleeve's QC backtests: `code/round5_portfolio.py`. The interactive chart is a JavaScript version of the same rules. The two implementations agree on the same data, and the differences come from rounding daily returns to 1 basis point.
- Daily NAVs were taken from QC's equity curves and are stored in `results_round5/daily/`. The backtest summaries are in `results_round5/round5b_sleeves_qc.csv` and the QC backtest IDs are in `results_round5/qc_backtests_round5b.json`.
- A few backtests were voided by code errors (handling of rename events, futures contracts not added to the securities list, mismatched symbols in continuous-contract history). All were rerun after the fixes, and the table above counts valid backtests only.

## 1. Equity sleeve: residual momentum and Black–Litterman brought no improvement

The protocol is in 16, section 1. All six configurations were run on QC for the training period (2015–2019) and for 2009-08 to 2014-12.

| Code | Approach | Training annualized | Training Sharpe | Training drawdown | 2009–14 Sharpe | 2009–14 drawdown |
|---|---|---:|---:|---:|---:|---:|
| E0 | Version 4.1: top 15 by dollar volume | 15.7% | **1.016** | 19.7% | 0.866 | 20.1% |
| E1 | Top 50 by dollar volume, weighted by dollar volume | 12.1% | 0.872 | 16.9% | **0.936** | 18.0% |
| E2 | Black–Litterman, k = 0.5 | 11.0% | 0.791 | 14.7% | 0.765 | 17.5% |
| E3 | Black–Litterman, k = 1 | 11.3% | 0.801 | 14.2% | 0.739 | 18.1% |
| E4 | Black–Litterman, k = 2 | 10.6% | 0.757 | 14.2% | 0.690 | 17.6% |
| E5 | Top 15 by residual momentum among the top 50 | 11.0% | 0.774 | 16.4% | 0.721 | 16.7% |
| SPY | | 11.6% | 0.827 | 19.4% | 1.060 | 18.7% |

- **Under the rule, E0 is kept.** The best alternative in the training period is E1 (0.872), which is 0.14 below E0, far from the "0.05 higher" threshold.
- **Widening the universe to 50 names makes the training period worse and 2009–2014 better.** A possible reason is that 2015–2019 returns were concentrated in a few of the largest tech stocks, and a 15-stock portfolio captures more of them. 2009–2014 was less concentrated, so some diversification was steadier.
- **Adding residual-momentum views made every result worse.** On top of E1, the training-period Sharpe falls for all three k values (0.87 → 0.76–0.80). 2009–2014 shows the same, and in that period a larger k is worse. One possible reason: residual momentum ranks stocks after stripping out the market, size and value factors, while large-cap growth stocks were themselves the winners in these years, so what is stripped out is the source of return. This point was not tested separately here.
- **Black–Litterman itself works properly.** At k = 0 it returns the prior weights (1% active weight in an offline test); active weight is about 36% at k = 0.5 and about 69% at k = 2. The problem is not the optimizer but that the views have no predictive power.
- This does not contradict the literature: the sample in Blitz et al. (2011) is the whole market over 1930–2009, and the advantage of residual momentum comes mainly from reducing the risk of momentum crashes. Among the 50 largest stocks in a 5-year bull market, this advantage does not show.

## 2. Risk tools: selling stocks is the best value

The protocol is in 16, section 2. The four approaches use the same selection and weights as Version 4.1, and all trigger when the equity portfolio's 21-day volatility exceeds 15%; only the tool used to cut risk differs. Training period (QC, 2015–2019):

| Code | Risk-cutting tool | Annualized | Annualized vol | Sharpe | Max drawdown | Annualized return given up per point of drawdown reduced |
|---|---|---:|---:|---:|---:|---:|
| H0 | None (no cap) | 20.7% | 19.4% | 1.030 | 31.9% | — |
| H1 | Selling stocks (Version 4.1) | 15.7% | 14.7% | 1.016 | **19.7%** | 0.41 pts |
| H2 | Shorting ES futures | 15.7% | 15.8% | 0.941 | 22.7% | 0.54 pts |
| H3 | Buying SPY put spreads (90% / 80%) | 19.9% | 18.6% | 1.031 | 28.7% | 0.25 pts |

- **Under the rule, H1 is kept.** H2 has a lower Sharpe. H3's Sharpe is only 0.015 higher (the threshold is 0.03) while its drawdown is 9 points larger.
- **Why shorting ES is worse than selling stocks:** ES hedges only the market part (β), and the risk from concentrated tech holdings remains. The max drawdown of all four approaches falls in 2018-08-30 to 2018-12-24. From 2018-10-01 to 12-24, the uncapped equity portfolio fell 30.4% and SPY fell 18.9%, and shorting ES could not stop the extra part (H2 fell 21.1%).
- **Why the put spread's drawdown is large:** a 90% / 80% spread pays only for the stretch of SPY's fall between 10% and 20%. It has the lowest cost per point of drawdown reduced (0.25 pts annualized), but the total it can reduce is limited: with 38 purchases over 5 years and 3,958 spreads in all, the max drawdown fell only from 31.9% to 28.7%. Pressing the drawdown below 20% with options would need deeper, more expensive protection.
- This agrees with Israelov (2019): protective puts are not costly per unit of protection, but they struggle to provide enough protection.
## 3. Trend sleeve: none of the six candidates passed the retention criteria

The protocol is in 16, section 3. The ETF versions use the stage 0 rules and run from 2000 to 2019. The futures versions use 28 futures and run from 2010-07 to 2019-12 (QC's futures data starts in May 2009, and the signal needs 12 months of history).

| Code | Approach | Training annualized | Training Sharpe | Training drawdown | 2010-07 to 2014-12 Sharpe | 2000–2009 drawdown |
|---|---|---:|---:|---:|---:|---:|
| T1 | ETF, 12-month, long only | 3.6% | 0.33 | 18.6% | 1.19 | 17.2% |
| T2 | ETF, 1-3-12 month, long only | 4.9% | 0.47 | 19.1% | 1.13 | 11.4% |
| T3 | ETF, 12-month, long-short | −2.1% | −0.29 | 21.8% | 1.10 | 32.6% |
| T4 | ETF, 1-3-12 month, long-short | 1.1% | 0.09 | 17.3% | 0.56 | 15.2% |
| T5 | Futures, 12-month, long-short | −2.5% | −0.32 | 20.9% | **1.02** (drawdown 9.4%) | — |
| T6 | Futures, 1-3-12 month, long-short | −4.4% | −0.60 | 26.1% | 0.25 | — |

Retention criteria (against Version 4.1, training period 2015–2019):

| Code | ① Correlation ≤ 0.5 | ② ERC portfolio Sharpe ≥ Version 4.1 alone (1.13) | ③ Positive on average in Version 4.1's worst 12 months | Verdict |
|---|---|---|---|---|
| T1 | 0.38 ✓ | 0.81 ✗ | −0.67% ✗ | Fail |
| T2 | 0.31 ✓ | 0.85 ✗ | −0.30% ✗ | Fail |
| T3 | −0.03 ✓ | 0.51 ✗ | +0.61% ✓ | Fail |
| T4 | 0.10 ✓ | 0.65 ✗ | +0.15% ✓ | Fail |
| T5 | 0.19 ✓ | 0.52 ✗ | −0.37% ✗ | Fail |
| T6 | 0.29 ✓ | 0.26 ✗ | −1.13% ✗ | Fail |

**Under the rule, the final version has no trend sleeve.** The reasons are direct:
- **Trend following was weak in 2015–2019.** The futures versions lost money over these five years, and the long-only ETF versions made only 3–5%. The same rules did much better in 2010-07 to 2014-12 (T5's Sharpe is 1.02), so this looks more like the market environment of these five years than an implementation problem.
- **ERC gives the trend sleeve about 60% of the capital.** The trend sleeve's volatility is only 8–10% against Version 4.1's 15%, so with risk split equally the trend sleeve gets more capital than the equity sleeve. When it is weak, the portfolio is dragged down.
- **It really is very good insurance in stress periods**, and that is the price of not adopting it:
  - the futures version returned 7.7% annualized in 2010-07 to 2014-12 with a drawdown of only 9.4%;
  - the ETF versions returned 5.7–8.9% annualized in 2000–2009, while Version 4.1 and SPY were both negative;
  - the "Add futures trend sleeve (comparison)" option in the interactive chart shows that with it the portfolio's 2000–2009 drawdown falls from 49% to 17%, but the training-period annualized return also falls from 16% to 5%.

**Hierarchical risk parity comparison.** With two sleeves it is simply inverse-variance weighting, which puts more capital in the lower-volatility trend sleeve. This is worse in the training period: Version 4.1 plus the futures sleeve has a Sharpe of 0.32 (ERC 0.52), and plus the long-only ETF sleeve 0.76 (ERC 0.85).

Three more implementation findings:
- **The futures sleeve's trading cost is not small.** Average notional exposure is 2.9x; rolls and monthly rebalancing trade about 30x NAV a year, which at 3 bp one-way is about 1% a year.
- **The long-only ETF sleeve is in fact levered on QC.** Its total exposure cap is 2x NAV, it averages 1.6–1.8x in the training period, and QC charges no interest on borrowed money. The portfolio layer's calculation does charge this interest (at the BIL return); the standalone numbers in the table above do not, so they are slightly overstated.
- **The stage 0 ETF sleeve held nothing in its first year.** The stage 0 code required BIL to have a year of history before computing signals, so there were no positions from 2007-06 to 2008-05. Version 2 uses a zero rate while BIL does not exist, so that year now has positions.

## 4. Portfolio layer: the total-volatility target as a continuous function

The protocol is in 16, section 4. The final version keeps only the equity sleeve, so the portfolio layer is one more total-volatility target on top of Version 4.1:

- scale k = min(L, σ\* ÷ Version 4.1's realized volatility over the past 21 days), traded only when k moves by more than 0.10;
- Version 4.1's own 15% cap stays;
- any cash shortfall is borrowed at the BIL return plus 1%.

σ\* runs from 8% to 20% and L takes 1.0, 1.2, 1.3 and 1.4, for 196 points in all. Each point is built from daily QC NAVs over three periods:
- the continuous Version 4.1 backtest from 2009-08 to 2019-12, for the training period and 2009–2014;
- the 2000–2009 backtest on the full-market universe, for the long bear market.

The interactive chart is at [figures/round5_vol_target.html](../figures/round5_vol_target.html); below is its static version.

![The total-volatility target as a continuous function](../figures/fig12_round5_vol_target.png)

**Result of the rule check: no point robustly meets all four conditions.**

| L | σ\* meeting all four (0.5% steps) | Also passing 1% on each side |
|---|---|---|
| 1.0 | 11.5%, 12.0%, 15.5%, 16.0%, 18.5% | None |
| 1.2 | None | None |
| 1.3 | None | None |
| 1.4 | None | None |

What blocks it is the max drawdown of 2009-08 to 2014-12:
- SPY has only one drawdown in this period, 18.7% in 2011;
- Version 4.1 itself has 20.1%, deeper than SPY;
- for σ\* between 12% and 20%, this period's drawdown jumps around between 18% and 20%, so the passing points are scattered, with no three steps in a row;
- once levered, the drawdown reaches 22–26%, and none pass.

What leverage buys and what it costs (max drawdown for the training period / 2009–2014 / 2000–2009):

| σ\* | L = 1.0 | L = 1.2 | L = 1.4 |
|---|---|---|---|
| 12% | Annualized 14.4%; drawdown 15.0 / 18.5 / 43.3% | 14.8%; 15.3 / 19.5 / 44.9% | 14.8%; 15.7 / 20.2 / 45.8% |
| 15% | 16.2%; 16.3 / 20.5 / 48.7% | 16.9%; 18.9 / 22.2 / 51.4% | 17.6%; 19.3 / 23.9 / 53.0% |
| 18% | 16.4%; 16.8 / 19.5 / 48.5% | 18.4%; 19.3 / 24.0 / 55.6% | 19.3%; 22.1 / 25.8 / 57.8% |
| 20% | 16.6%; 16.9 / 19.7 / 50.6% | 18.7%; 20.4 / 23.4 / 56.7% | 21.1%; 22.8 / 26.5 / 59.8% |
| SPY | 11.6%; 19.4 / 18.7 / 55.2% | | |

- **Leverage can push the training-period annualized return to 18–21%, at the cost of deeper drawdowns in all three periods.** At L = 1.4 and σ\* = 20%, the training-period annualized return is 21.1%, 9.5 points above SPY, but the three drawdowns are 22.8%, 26.5% and 59.8%, all deeper than SPY's. At L = 1.2, 2009–2014 is 3–5 points deeper than SPY, and from σ\* = 18% up the long-bear drawdown also exceeds SPY's.
- **The trend-sleeve comparison group is the exact opposite:** the long-bear drawdown is much smaller, but the training-period return is low and rule 1 is not met.

**Selection by the rule's fallback clause:** take L = 1.0 and, among the σ\* values that meet the drawdown constraints (conditions 2 and 3), the one with the highest training-period annualized return, which is **σ\* = 18.5%**. Recomputing with data spliced from 2009–2014 and 2015–2019 selects the same point.

This point means: no leverage, only a small extra exposure cut when Version 4.1's realized volatility exceeds 18.5%. It is almost the same as Version 4.1, so the rule's conclusion this round is: **no leverage needed**.

## 5. Comparison of shorting tools

This round placed no limit on shorting tools. Five were tried, each used in a different place:

| Tool | Where it is used | Training period (2015–2019) | Role in stress periods | Cost |
|---|---|---|---|---|
| Selling stocks (exposure cut) | Version 4.1's risk layer (H1) | Sharpe 1.02, drawdown 19.7% | 2000–2009 drawdown falls from 89% to 53% | 10 bp one-way |
| Shorting ES index futures | Risk tool (H2) | Sharpe 0.94, drawdown 22.7% | Hedges only market β, not the concentrated-holdings part | 3 bp of notional, uses margin |
| Buying SPY put spreads | Risk tool (H3) | Sharpe 1.03, drawdown 28.7% | Pays only for falls between 10% and 20% | Option bid-ask spread + $0.65 per contract |
| Shorting ETFs | Long-short trend sleeves (T3, T4) | Sharpe −0.29 / 0.09 | 2000–2009 annualized 5.7% / 7.1% | Borrow fee 0.5% a year |
| Long-short futures | Trend sleeves (T5, T6) | Sharpe −0.32 / −0.60 | 2010–2014 Sharpe 1.02 (T5), drawdown 9.4% | About 1% a year (2.9x notional exposure, including rolls) |

- **When shorting is used to cut risk, the more direct the better.** Selling the stocks you hold removes both market and stock-specific risk; shorting the index removes only the market part; buying puts works only within a band of losses.
- **When shorting is used to make money (the trend sleeve's short side), the result depends on the period.** It was very good in 2008 and 2010–2014 and very poor in 2015–2019.
- **Futures are better suited to shorting than ETFs** (lower cost, and they can short commodities and currencies), but their roll cost cannot be ignored and their notional exposure is large. If a trend sleeve is added later, use the futures version; see section 8.

## 6. Final version

**Rules:** Version 4.1 plus a total-volatility target with σ\* = 18.5%, L = 1.0. QC project 38862989, code `qc/round5/final.py`.
- Each day, estimate volatility from Version 4.1's own realized returns over the past 21 days. Above 18.5%, cut exposure proportionally; trade only when k moves by more than 0.10.
- Version 4.1's own 15% cap stays (with volatility estimated from current holdings).
- No leverage, no borrowing.

### QC check (protocol section 5)

Continuous backtest from 2009-08 to 2019-12, running the selected point and the points 2% on each side on QC with the full algorithm:

| σ\* | Source | Training annualized | Training Sharpe | Training drawdown | 2009–14 annualized | 2009–14 drawdown |
|---|---|---:|---:|---:|---:|---:|
| 16.5% | QC | 16.0% | 1.114 | 17.2% | 12.0% | 18.8% |
| 16.5% | Synthetic | 16.1% | 1.108 | 17.2% | 11.0% | 18.9% |
| **18.5%** | **QC** | **16.1%** | **1.111** | **17.4%** | **11.8%** | **18.3%** |
| 18.5% | Synthetic | 16.3% | 1.110 | 17.2% | 11.2% | 18.6% |
| 20.5% | QC | 16.7% | 1.121 | 17.3% | 12.2% | 20.0% |
| Version 4.1 | QC | 17.1% | 1.129 | 18.0% | 12.2% | 20.1% |
| SPY | QC | 11.6% | 0.828 | 19.4% | 16.9% | 18.7% |

- **QC and the synthetic results are close:** the training-period annualized return differs by 0.1 points and the drawdown by no more than 0.2 points.
- **The selected point meets both drawdown constraints on QC** (17.4% ≤ 19.4%, 18.3% ≤ 18.7%).
- **Its two neighbours each exceed in one period:** 16.5% has a 2009–2014 drawdown of 18.8%, and 20.5% has 20.0%. This agrees with the "not robust" finding from the synthetic grid: this point passes thanks to the details of one drawdown in 2011.
- **Training period restarted in 2015** (without the holdings carried from 2009): 15.5% annualized, Sharpe 1.034, drawdown 18.3%. Version 4.1 with the same start has 15.7%, 1.016 and 19.7%.
- **2000–2009 long bear market** (full-market universe): −1.9% annualized and max drawdown 51.9%, within SPY's 55.2%, so the constraint is met. Version 4.1 over the same period has −2.2% and 52.7%; the synthetic estimate was 49.1%. From 2000-04 to 2002-09 it lost 50.2%, and from 2007-11 to 2009-02 it lost 27.9% (SPY: −44.1% and −50.8%). The long-bear problem is not solved; see section 8.

### After the freeze: 2020-01 to 2026-10 (run once only)

Frozen on 2026-11-03; this period was run only after the freeze. Version 4.1 was run from the same start for comparison.

| 2020-01 to 2026-10 (QC, started at the beginning of 2020) | Annualized | Annualized vol | Sharpe | Max drawdown |
|---|---:|---:|---:|---:|
| Final version (σ\* = 18.5%, L = 1.0) | 18.0% | 15.9% | 0.95 | 23.4% |
| Version 4.1 | 18.4% | 16.5% | 0.94 | 23.2% |
| SPY | 14.9% | — | 0.66 | 33.7% |

| Year | Final version | Version 4.1 | SPY |
|---|---:|---:|---:|
| 2020 | 16.7% | 16.4% | 18.3% |
| 2021 | 23.6% | 24.7% | 28.7% |
| 2022 | −20.3% | −20.3% | −18.2% |
| 2023 | 52.1% | 52.4% | 26.2% |
| 2024 | 40.0% | 39.9% | 24.9% |
| 2025 | 16.3% | 18.3% | 17.7% |
| 2026 (to end of October) | 8.5% | 8.1% | 11.7% |

- **The final version and Version 4.1 are almost the same:** annualized return 0.4 points lower, Sharpe 0.005 higher, drawdown 0.2 points larger. This is as expected, because the point the rule picked is "no leverage, plus one more exposure cut that rarely acts".
- **Both beat SPY:** annualized return 3 points higher, max drawdown 10 points smaller.
- **Returns come mainly from 2023–2024,** when the concentrated large-cap tech holdings surged; in 2022 and 2025 neither beat SPY. As in earlier rounds, this strategy's edge depends on large-cap growth stocks continuing to lead.

### 2015-01 to 2026-10 continuous backtest

![Round 5 final version](../figures/fig13_round5_final_2015.png)

| QC, 10 bp per side | Annualized | Sharpe | Max drawdown |
|---|---:|---:|---:|
| Final version | 17.1% | 1.00 | 20.6% |
| Version 4.1 ([12](12_version_4_1_drop_the_switch.md)) | 17.7% | 0.99 | 22.4% |
| SPY | 13.5% | 0.70 | 33.7% |

Course windows (cut from the continuous backtest above, not separately started backtests):

| Window | Final version return | Max drawdown | SPY return | SPY max drawdown |
|---|---:|---:|---:|---:|
| A: 2024-01 to 2024-06 | 17.9% | 8.6% | 15.2% | 5.4% |
| B: 2021-03 to 2021-09 | 9.7% | 7.0% | 13.9% | 5.0% |
| C: 2026-05 to 2026-10 | 6.2% | 8.6% | 5.7% | 4.5% |
| COVID: 2020-02 to 2020-07 | 6.1% | 14.3% | 2.5% | 33.7% |
| Liberation Day: 2025-04 to 2025-05 | 3.0% | 4.4% | 5.4% | 12.1% |

- Max drawdown is within 10% in windows A, B, C and Liberation Day; in the COVID window it is 14.3%, against 33.7% for SPY.
- The extra exposure cut makes the whole-period max drawdown 1.8 points smaller than Version 4.1's, at a cost of 0.6 points of annualized return.

## 7. Number of trials and the deflated Sharpe ratio

| Source | Configurations |
|---|---:|
| Round 4 grid | 19,520 |
| Round 5 risk research | 1,620 |
| This round's equity sleeve / risk tools / trend sleeve | 6 / 4 / 6 |
| This round's portfolio layer (25 σ\* × 4 L) | 100 |

The selected point's training-period daily Sharpe is 0.070 (1.11 annualized), with daily return skewness −0.68 and kurtosis 6.5. The standard deviation of the candidates' training-period Sharpes, computed over this round's 21 candidates, is 0.23 (annualized).

| Number of trials assumed | Deflated Sharpe ratio |
|---|---:|
| Effective independent trials (about 2) | 0.98 |
| 10 | 0.95 |
| The 116 built this round | 0.87 |
| All 1,736 in Round 5 | 0.75 |
| All 21,256 in Rounds 4 and 5 | 0.64 |

- Configurations are highly correlated, and the truly independent "bets" number only two or three: the universe, whether to have a volatility cap, and whether to have a trend sleeve. So the 0.98 based on effective trials is closer to reality.
- Even counting all 21,256 configurations gives 0.64, which shows the training-period Sharpe is not entirely a product of selection. But its gap from a randomly selected result is not large enough to be comfortable.

## 8. Leverage, the trend sleeve and the long bear market: conclusions and next steps

**Leverage (1.2–1.4x).** This round allowed leverage, but under the rule written in advance the final version has none.
- The benefit is clear in the training period: at L = 1.4 and σ\* = 20%, the training-period annualized return is 21.1%.
- The harm is clear in both stress periods: with leverage, the 2009–2014 drawdown is 3–8 points deeper than SPY's, and from σ\* = 18% up the 2000–2009 drawdown is also 0–5 points deeper than SPY's.
- If you care more about return and are willing to bear more of a 2011-style drawdown, you can see the cost clearly in the interactive chart and set a different risk preference, for example L = 1.2, σ\* = 15%:
  - training period 16.9%, drawdown 18.9%;
  - 2009–2014 drawdown 22.2%, SPY 18.7%;
  - 2000–2009 drawdown 51.4%, SPY 55.2%.
- Note that this choice can only be based on data through 2019. The final version's results from 2020 onward have already been seen and cannot be used to choose.

**Futures or ETFs for the trend sleeve.** Both were built and neither passed the retention criteria. If one is added later, futures are recommended:
- they can be shorted, and they do more in stress periods;
- in 2010–2014 the futures version had a Sharpe of 1.02 and a drawdown of only 9.4%.
- What needs changing is cost: rolls and rebalancing take about 1% of NAV a year, and calendar-spread rolls and wider rebalance thresholds can both reduce this.

**Long bear market.** This is the problem this round did not solve. Version 4.1 drew down 51% in 2000–2002, and the risk-layer changes and shorting tools tried this round cannot stop it. There are two workable directions, and both must be written clearly in a new protocol beforehand:
1. **Treat the trend sleeve as insurance, not a source of return.** Instead of ERC, fix a small share (for example 20% of the risk), and change the retention criteria to "drawdown in stress periods clearly smaller, training-period Sharpe falling by no more than a set amount". This amounts to accepting that it costs a premium in bull markets.
2. **Add a market-state filter to the equity sleeve:** cut overall exposure when SPY falls below its long-term moving average. In the Round 5 research, switching targets by trend won almost every comparison in the stress periods (15, section 3), but brought no improvement in the training period.

**Course requirement.** The final version's training-period drawdown is 17.4%, above the course's "drawdown < 10%" requirement. Pressing the training-period drawdown to about 10% with the total-volatility target would need σ\* of about 8%, at which the training-period annualized return is only 10% and it cannot beat SPY. With only the equity sleeve, the two requirements cannot be met together, and the interactive chart shows this trade-off line directly.

## 9. Limitations

- **Data from 2020 onward is not fully unseen.** "Run once only after the freeze" holds only for the exposure cut added in Round 5. The 2020-onward results of Rounds 3 and 4 and of Version 4.1 had been seen before Round 5 was designed, and Version 4.1's removal of the per-stock switch also came after Round 4's results for this period were out. The final version's equity sleeve carries over Version 4.1, so this period can only show that results did not get worse with this exposure cut. It is not a clean out-of-sample test of the whole strategy.
- **2015–2019 is only five years**, with only two declines, in 2015–16 and at the end of 2018. Many comparisons (for example put spreads against selling stocks) are decided by these two alone.
- **A different start gives a different result.** The same Version 4.1 has a training-period Sharpe of 1.13 when run continuously from 2009 to 2019, and 1.02 when restarted at the beginning of 2015. The difference comes only from the holdings at the start, which shows that a Sharpe gap of around 0.1 cannot separate real from noise.
- **Idle cash on QC earns no interest before May 2007,** so the returns of approaches holding cash in the long bear market are slightly understated, by no more than about 1 percentage point a year.
- **Futures costs are charged at 3 bp one-way on notional,** including rolls, which is on the conservative side. For the ETF sleeve's own leverage, the portfolio layer charged the interest, but the standalone ETF sleeve returns did not.
- **The portfolio-layer synthesis uses each sleeve's daily NAV, with daily returns rounded to 1 basis point.** The QC check shows differences from the full algorithm of 0.1–0.6 points.
