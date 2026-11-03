# Round 5 risk-control research: protocol

This page was written before any Round 5 grid run. The subject of the research is Version 4.1's risk-control layer. It answers four questions:
1. Should hard stop-losses or take-profits be added for single stocks?
2. Can the volatility cap tell up from down: more lenient on the way up, stricter on the way down?
3. "Get greedier when making money": in low volatility or an uptrend, can the position exceed 100%?
4. In a slow decline, the volatility cap cannot stop the losses. Should the risk target be lowered according to the market trend?

## Data discipline

- **Use only data through 2019.** Selection looks only at the 2015–2019 training period. 2000–2014 is a stress test, which can only veto and cannot be used to pick parameters. Data from 2020 onward is not looked at at all in this round of research.
- **The local engine explores, QuantConnect confirms.** The grid runs locally, with rules that match the QC version. The chosen option runs alongside Version 4.1 on QC over the training period, to confirm that the conclusion also holds on QC data. All final reported numbers come from QC.
- **Use only literature whose samples end by 2019.** Replicate what can be replicated, and check whether nearby parameters also hold.

## Diagnostics available before the research (Version 4.1, data through 2019 only)

Code is in `code/diag_round5.py` and `code/event_study_round5.py`. Results are in `results_round5/diagnostics/`.
- **The volatility cap is symmetric across up and down moves.**
  - In 2015–2019, each sharp-rally segment earns 1.1% less, and each sharp-drop segment loses only 0.2% less.
  - In 2000–2014, each sharp-drop segment loses 4.2% less, and each sharp-rally segment earns 4.2% less.
  - In slow-decline segments it basically fails to stop losses in both periods.
- **The impact of a single-stock crash on the portfolio is limited.** The affected stock averages only 2–4% of the portfolio, and the largest single-day hit is −1.6% (2015–2019) and −2.0% (2000–2014). The largest monthly hit is INTC in September 2000, which dragged the portfolio down by 4.6%.
- **After a sharp drop, the average outcome is a small rebound, not a further fall.** Among the top 30 stocks by dollar volume, after a single-day fall of 8% or more, a stock beats its peer group by 1.1–1.2% on average over the next 21 days. After a 10–30% pullback from a high, there is no significant further decline. So a stop-loss can only help in the tail, and its average effect is expected to be negative.

## Grid (the base is Version 4.1: top 15 by dollar volume, dollar-volume weighted, sold only after dropping out of the top 30, no per-stock switch)

| Dimension | Values |
|---|---|
| Risk-control method | None; total-volatility cap; downside-volatility cap; trend-switched total-volatility cap; trend-switched downside-volatility cap |
| Risk target | Total and downside volatility: 12%, 15%, 20%; trend-switched: up 20% / down 12%, up 25% / down 15% |
| Volatility window | 21 days, 63 days (trend-switched uses 21 days only) |
| Max position | 100%, 125%, 150% (the part above 100% is borrowed at the T-bill rate + 1%) |
| Per-stock stop-loss | None; trailing stop (10%, 15%, 20%, 25%, 30% below the highest price since purchase); fixed stop (10%, 15%, 20%, 25% below the purchase price) |
| Per-stock take-profit | None; cut half when the price is 30% or 50% above the purchase price |

Definitions:
- **Downside volatility:** Uses only the negative values among the portfolio's daily returns, σ_down = √(2 · mean(min(r, 0)²)) × √252. The factor √2 makes it comparable to total volatility under a symmetric distribution, so a 15% target means the same thing.
- **Trend switching:** When SPY's close is above its 200-day moving average, use the "up target"; otherwise use the "down target".
- **After a stop-loss triggers:** The position in that stock moves to cash and is not bought back before the next monthly rebalance date. If the stock is still on the list at the start of the month, it is bought back as normal.
- **Take-profit:** Each stock can be trimmed at most once per holding period, and the trimmed part goes to cash.

In total, 49 risk-control settings × 10 stop-loss settings × 3 take-profit settings = 1,470 configurations, each run once in the training period and once in the stress period.

## Selection rules (written in advance)

1. **Mechanism dimensions** (risk-control method, volatility window, stop-loss, take-profit) use pairwise comparison: with the other dimensions equal, compare training-period Sharpe.
   - To be adopted, an option must have a win rate ≥ 60% in the training-period pairs and an average Sharpe gain ≥ 0.02;
   - Also, in the 2000–2014 pairs, average Sharpe must not fall by more than 0.02 (veto).
   - If it falls short, keep Version 4.1's choice (total-volatility cap, 21-day window, no stop-loss, no take-profit).
2. **Risk level** (risk target, max position) is a risk preference. It is not picked by Sharpe but by constraints set in advance: once the mechanism is chosen, take the combination with the highest training-period annualized return that meets both conditions below:
   - Training-period max drawdown no greater than SPY's over the same period (19.4%);
   - 2000–2014 max drawdown no greater than Version 4.1's over the same period (44.8%).
3. **Robustness checks:**
   - The neighbours of the chosen configuration (each numeric dimension moved one step) must all have training-period Sharpe within 0.1 of the chosen value;
   - Use combinatorially symmetric cross-validation (CSCV) (16 segments) to compute the probability of backtest overfitting;
   - Look at the pairwise win rate separately in the first and second halves.
4. **QC confirmation:** The chosen option and Version 4.1 run over the training period on QC. It goes into the Round 5 plan only if its Sharpe on QC is also no lower than Version 4.1's and its max drawdown meets item 2.

## What is not done

- Do not look at any results from 2020 onward.
- No pairs trading.

## Stage 1 results (summary, details in document 15)

By the rules above, not one new mechanism was adopted. What was selected is Version 4.1 itself (15% total-volatility cap, 21-day window, no leverage, no stop-loss, no take-profit). Directly picking the configuration with the highest training-period Sharpe has a probability of backtest overfitting of 61%.

## Stage 2 (written before the Stage 2 run)

Stage 1 and the literature survey pointed to three directions that were not in the grid:
- **Cut exposure only in extreme volatility:** Conditional volatility management, Bongaerts, Kang & van Dijk (2020), sample 1972-01 to 2019-03. It targets "selling too early in sharp rallies".
- **Switch the risk target by month-end trend:** The 10-month moving average of Faber (2007). Clare et al. (2013) found month-end checks better than daily checks. It targets "slow declines cannot be stopped". In Stage 1, the version that checks the 200-day moving average daily won almost every comparison in 2000–2014 and tied in the training period.
- **A tighter single-stock cap:** Jagannathan & Ma (2003): weight constraints are equivalent to shrinking the covariance. It targets the risk of a single stock gapping.

Stage 2 grid (the base is still Version 4.1, no leverage, no stop-loss, no take-profit):

| Dimension | Values |
|---|---|
| Risk-control method | Version 4.1 (total volatility 15%); cut exposure only in extreme volatility (cut exposure to the 15% target only when 21-day volatility is above the 67%, 80%, 90% quantile of its own past 252 days); trend switching (daily 200-day moving average, month-end 10-month moving average) × down target 10%, 12% × up target 15%, 20%, no cap |
| Trading threshold | Trade only when the position changes by more than 5, 10, 20 pts |
| Single-stock cap | 20% (Version 4.1), 15%, 10% |

In total, 16 × 3 × 3 = 144 configurations. The selection rules are the same as in Stage 1: pairwise win rate ≥ 60%, Sharpe gain ≥ 0.02, and no fall of more than 0.02 in 2000–2014. The risk level is chosen by the same two drawdown constraints. The two stages total 1,614 trials, and the deflated Sharpe ratio (DSR) is computed with this number.

## Stage 3 (written before the Stage 3 run)

In Stage 2, "cut exposure only in extreme volatility" was the best in the training period but collapsed in 2000–2014: max drawdown 80%. The reason is that the quantile looks only at its own past 252 days. In a long bear market, high volatility becomes the norm, so exposure stops being cut. Only two fixes are tested:
- **Fixed threshold:** Cut exposure to the 15% target only when the portfolio's 21-day volatility exceeds 20% or 25%;
- **Longer memory:** The quantile looks at the past 1,260 days (5 years) instead, at the 80% quantile.

Each is paired with trading thresholds of 5% and 10%, with a single-stock cap of 20%, for 6 configurations in total. The rules are the same as before. The three stages total 1,620 trials.
