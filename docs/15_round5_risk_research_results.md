# Round 5 risk-control research results

The protocol is in [14](14_round5_risk_research_protocol.md). Each stage's rules were written before the run. Only data through 2019 is used: selection looks at the 2015–2019 training period, and 2000–2014 is used only to veto. Data from 2020 onward was not looked at at all.

The local grid explores, and QuantConnect confirms. Below, every number marked "QC" comes from a QC backtest.

## The conclusion first

1. **Hard stop-losses, take-profits, downside volatility and leverage all failed to consistently beat Version 4.1's 15% total-volatility cap.** Across the 1,620 configurations in three stages, the pairwise rules written in advance still ended up selecting Version 4.1 itself.
2. **The volatility cap is symmetric across up and down moves.** It sells early in sharp rallies, cuts exposure early in sharp drops too, and cannot stop slow declines. But the ways of "making it asymmetric" either brought no improvement in the training period or ran into trouble in a long bear market.
3. **The risk of a single stock blowing up is smaller than expected, and a stop-loss cannot save it either.**
   - Reason one: The affected stocks average only 2–4% of the portfolio.
   - Reason two: After a sharp drop the average outcome is a small rebound, so a stop-loss sells at the low.
   - Reason three: A stop-loss simply cannot stop a gap. What really limits single-stock risk is the single-stock cap.
4. **The improvement most worth making is not in the risk-control layer but in the portfolio layer:** add a long-only trend-following sleeve.
   - 2009-09 to 2019-12 (QC): Version 4.1 alone has a Sharpe of 0.92. With the trend sleeve allocated by risk it is 1.23, and month-end max drawdown falls from 17.4% to 12.7%.
   - The cost is about 2 percentage points less annualized return.
5. **A cautionary lesson:** "Cut exposure only in extreme volatility" is the best in the training period (QC training-period Sharpe 1.12, vs 1.02 for Version 4.1), but its drawdown in 2000–2014 reaches 80%. Without the stress-period veto, it would be selected.

## 1. What the data says about a few intuitions

Code is in `code/diag_round5.py`, and results are in `results_round5/diagnostics/`. Every 21 trading days form a segment, and segments are sorted into four types by SPY's direction and by high or low volatility:

| Segment type | 2015–2019: SPY / Version 4.1 / no cap | 2000–2014: SPY / Version 4.1 / no cap |
|---|---|---|
| Sharp rally | +3.2% / +3.3% / +4.4% | +4.7% / +2.8% / +6.9% |
| Slow rise | +2.3% / +3.3% / +3.7% | +2.9% / +2.8% / +3.2% |
| Sharp drop | −2.6% / −2.9% / −3.1% | −5.3% / −3.6% / −7.9% |
| Slow decline | −0.7% / 0.0% / 0.0% | −1.9% / −2.7% / −3.1% |

- **Sold too early in sharp rallies:** In 2000–2014, sharp-rally segments captured on average only 59% of SPY's gain.
- **Cutting exposure works in sharp drops:** In 2000–2014, sharp-drop segments lost on average only 69% of SPY's fall.
- **Slow declines cannot be stopped:** It basically had no effect in either period.

**Single stocks (2015–2019 / 2000–2014):**
- A held stock fell 10% or more in a single day 1.8 / 18.6 times per year.
- The average hit to the portfolio was −0.6% / −0.3%, and the largest single-day hit was −1.6% (META 2018-07-26) / −2.0% (AAPL 2013-01-24).
- The largest monthly single-stock drags: INTC fell 44% in September 2000, dragging the portfolio down by 4.6%; AAPL fell 32% in January 2008, dragging it down by 4.5%.

**Do stop-losses help: event study** (`code/event_study_round5.py`). Among the top 30 stocks by dollar volume, look at returns after the trigger relative to the peer group:

| Trigger | Next 21 days (2000–2014) | Next 21 days (2015–2019) | Next 63 days (2015–2019) |
|---|---:|---:|---:|
| Single-day fall of 8% or more | +1.1% (t=1.9) | +1.2% | +4.5% (t=2.9) |
| 20% pullback from the 126-day high | +0.2% | −0.1% | +1.9% |
| Gain of 30% or more within 63 days (take-profit) | −0.6% | −1.0% | +0.6% |

After a sharp drop the average outcome is a rebound, not a further fall, so on average a stop-loss sells at the low. There is no consistent evidence for take-profits either. This matches the conclusions of Kaminski & Lo (2014) and Lo & Remorov (2017): a stop-loss helps only when returns are persistent, and individual stocks have shown negative autocorrelation in recent decades.

## 2. Literature: only samples ending by 2019, plus our own replication

Details and sources of the survey are in `results_round5/literature/`.

- **Stop-losses:** The consensus is that they reduce risk and do not add return.
  - Stops that are too tight lose mainly to trading costs and rebounds (Lo & Remorov 2017, sample 1964–2014).
  - With a trend filter, stop-losses add no extra value (Clare et al. 2013).
- **Take-profits and adding to positions:** No peer-reviewed supporting evidence was found.
- **Downside-volatility management:** The sample of Wang & Yan (2021) may include 2020 or later, so it is excluded under the rules.
- **Total-volatility management is unstable in real-time tests:** Cederburg et al. (2020) found that only 53 of 103 strategies improved Sharpe, and only 8 of those were significant.

**Our replication** (`code/replicate_vol_management.py`, Ken French daily market factor, 1927–2019):

| Daily, 21-day window, no leverage | Unmanaged | Total-volatility managed | Downside-volatility managed | t-value of downside − total |
|---|---:|---:|---:|---:|
| 1927–1962 | 0.45 | 0.60 | 0.65 | 2.1 |
| 1963–1999 | 0.52 | 0.54 | 0.60 | 3.4 |
| 2000–2019 | 0.34 | 0.39 | 0.37 | −0.6 |
| Full sample | 0.44 | 0.53 | 0.57 | 3.0 |

"Downside volatility is better" holds in the full sample but not in the last 20 years, and stretching the window to 3–6 months also makes the difference vanish. So it cannot be copied as is.

## 3. Grid: three stages, 1,620 configurations

Code is in `code/rotation5.py`, `code/round5_grid.py`, `code/analyze_round5.py` and `code/analyze_round5b.py`, and results are in `results_round5/`. The base is always Version 4.1.

| Mechanism (pairs with all else equal) | Training-period win rate | Training-period Sharpe change | 2000–2014 Sharpe change | Verdict |
|---|---:|---:|---:|---|
| Downside volatility instead of total volatility | 48% | −0.005 | +0.006 | Not adopted |
| Trend-switched target (daily 200-day moving average) | 44–61% | −0.001 to +0.006 | +0.03 to +0.04 | Not strong enough in the training period |
| Trend-switched target (month-end 10-month moving average) | 0% | −0.07 to −0.19 | +0.01 to +0.06 | Not adopted |
| Trailing stop 10–30% | 0–45% | −0.05 to +0.006 | −0.10 to +0.03 | Not adopted |
| Fixed stop 10–25% | 4–50% | −0.02 to −0.002 | All negative | Not adopted |
| Take-profit: halve after a 30% / 50% gain | 8% / 2% | −0.14 / −0.09 | −0.07 / −0.04 | Clearly harmful |
| Max position 125% / 150% | 15% / 20% | −0.03 / −0.06 | +0.02 / +0.04 | Not adopted |
| 63-day window instead of 21-day | 33% | −0.031 | −0.002 | Not adopted |
| Cut exposure only in extreme volatility (252-day quantile) | 78–100% | +0.03 to +0.14 | **−0.09 to −0.19** | Vetoed |
| Cut exposure only when volatility exceeds 25% | 100% | +0.027 | −0.016 | Mechanism passes, drawdown constraint not met |
| Trading threshold 5% (Version 4.1: 10%) | 92% | +0.014 | +0.001 | Gain below 0.02 |
| Single-stock cap 15% (Version 4.1: 20%) | 90% | +0.010 | −0.021 | Vetoed |
| With a 15% total-volatility cap vs without | 90% | +0.035 | +0.076 | Adopted (this is Version 4.1) |

- Directly picking the configuration with the highest training-period Sharpe gives a probability of backtest overfitting of 61%, computed with combinatorially symmetric cross-validation (CSCV) (16 segments). So selection must follow the pairwise rules and cannot just take the top one.
- Version 4.1's neighbours (target 12% or 20%, several stop-losses) all have training-period Sharpe within ±0.03. This shows it sits on a plateau and is not an isolated spike.
- "Cut exposure only when volatility exceeds 25%" is the closest candidate. Its training-period annualized return of 18.6%, Sharpe of 1.08 and drawdown of 18.2% are all better than Version 4.1. But its 2000–2014 drawdown is 47.6%, above the 44.8% constraint set in advance.

## 4. QC confirmation

### Training period (2015–2019, QC project 38855133)

| Option | Total return | CAGR | Sharpe | Max drawdown | Longest underwater | Days with trades per year |
|---|---:|---:|---:|---:|---:|---:|
| Version 4.1 | 107.4% | 15.7% | 1.016 | 19.7% | 14.8 months | 24 |
| Downside volatility 15% | 105.9% | 15.6% | 1.017 | 18.6% | 9.9 months | 25 |
| Trend-switched (up 15 / down 12) | 100.5% | 15.0% | 0.997 | 17.7% | 14.9 months | 26 |
| Trend-switched (up 20 / down 12) | 108.9% | 15.9% | 0.981 | 21.0% | 15.4 months | 22 |
| Trailing stop 15% | 100.0% | 14.9% | 0.996 | 18.8% | 15.4 months | 37 |
| Cut exposure only when volatility exceeds 25% | 120.2% | 17.1% | 1.015 | 18.6% | 10.4 months | 17 |
| Same, trading threshold 5% | 121.5% | 17.3% | 1.024 | 18.3% | 9.9 months | 20 |
| Cut exposure only in extreme volatility (80% quantile) | 137.6% | 18.9% | 1.117 | 19.9% | 9.2 months | 20 |
| SPY | 72.9% | 11.6% | 0.827 | 19.4% | — | — |

- Version 4.1 run on the new code matches the Version 4.1 project exactly: total return 107.38%, 1,881 orders.
- The Sharpe advantages seen locally mostly disappear on QC. Only the "extreme-volatility exposure cut" is still clearly better, and it is exactly the one that collapses in the stress period.

### Stress period

QC's SPY constituent data only starts in August 2009, so the original universe cannot test 2000–2002 and 2008 on QC. 2009-08 to 2014-12:
- Version 4.1: Sharpe 0.68, drawdown 20.1%;
- "Cut exposure only above 25%": 0.69, 18.6%;
- "Extreme-volatility exposure cut": 0.75, 20.7%.

This period has no long bear market. To run a long-bear-market test on QC data, the universe is switched to "the 500 US stocks with the highest dollar volume" (QC data starts in 1998), running 2000-01 to 2009-12: Version 4.1, no cap, downside volatility, two trend-switching versions, cut exposure only above 25%, extreme-volatility exposure cut, trailing stop, plus one Version 4.1 run on the full-market universe over 2015–2019 to check whether the two universes agree.

**Results (added later).** All 9 backtests have finished. Their IDs are recorded in `results_round5/qc_backtests_round5.json`, and the monthly returns are in `results_round5/qc_stress_2000_2009_monthly.csv`.

First, check the two universes. Version 4.1 on the full-market universe over 2015–2019 has an annualized return of 15.2%, Sharpe of 0.97 and drawdown of 18.4%. The SPY-constituent version has 15.7%, 1.02 and 19.7%. The two are close, so the full-market universe can stand in for the stress test.

2000-01 to 2009-12 (QC, top 500 by dollar volume in the full market):

| Option | CAGR | Annualized volatility | Sharpe | Max drawdown | 2000-04 to 2002-09 | 2007-11 to 2009-02 |
|---|---:|---:|---:|---:|---:|---:|
| Version 4.1 (15% cap) | −2.2% | 15.4% | −0.28 | 52.7% | −51.0% | −30.0% |
| No cap | −13.3% | 37.8% | −0.36 | 88.6% | −85.8% | −62.2% |
| Downside volatility 15% | −2.3% | 15.8% | −0.26 | 52.8% | −50.3% | −31.6% |
| Trend-switched (up 15 / down 12) | −1.5% | 14.0% | −0.26 | 47.2% | −45.1% | −27.8% |
| Trend-switched (up 20 / down 12) | −1.9% | 15.5% | −0.25 | 51.0% | −48.5% | −31.6% |
| Trailing stop 15% | −2.8% | 14.6% | −0.33 | 50.0% | −47.0% | −37.1% |
| Cut exposure only when volatility exceeds 25% | −3.1% | 16.9% | −0.30 | 53.9% | −52.3% | −39.8% |
| Cut exposure only in extreme volatility (80% quantile) | −9.8% | 28.7% | −0.37 | 82.7% | −81.1% | −47.7% |
| SPY | −0.9% | 21.8% | −0.14 | 55.2% | −44.1% | −50.8% |

Conventions:
- Annualized return, volatility and max drawdown come from daily NAV;
- Sharpe is computed from monthly returns and Ken French's risk-free rate;
- Before BIL listed in May 2007, idle cash in QC earned no interest, so returns of options that hold cash are slightly understated (within about 1 percentage point per year).

**The most important findings in this section:**
- **Version 4.1's drawdown in the 2000–2002 tech-bubble burst was 51%, deeper than SPY's 44% over the same period.** The reason is that the stocks with the highest dollar volume in 2000 were almost all tech and telecom stocks, which fell far more than the broad market. The 15% volatility cap pressed the loss from 86% down to 51%, but it could not stop it.
- The risk-control layer changes differ by only a few percentage points in this period:
  - Even the best, "trend switching", has 47%;
  - The "extreme-volatility exposure cut" collapses just as in the local results (83%), so the veto stands;
  - "Cut exposure only above 25%" is worse (54%).
- This supports the direction of Round 5: **long-bear-market risk has to be reduced by diversification at the portfolio layer. The equity sleeve's risk-control layer alone is not enough.**

## 5. Trend sleeve: Step 0 test (QC project 38855259)

Code is in `qc/round5/trend_sleeve.py`. 11 ETFs (SPY, EFA, EEM, IWM, TLT, IEF, LQD, HYG, GLD, VNQ, DBC), with all rules copied from literature defaults and no tuning: each month, direction is set by the sign of the excess return, and each instrument is sized by 60-day volatility (the 40% of Moskowitz, Ooi & Pedersen 2012).

| 2007-06 to 2019-12 (QC) | CAGR | Sharpe | Max drawdown | 2008 |
|---|---:|---:|---:|---:|
| 12-month signal, long-short | 4.0% | 0.32 | 34.0% | +38.1% |
| 12-month signal, long-only | 7.8% | 0.67 | 18.6% | +6.0% |
| 1/3/12-month blend, long-short | 4.7% | 0.41 | 16.9% | +29.7% |
| 1/3/12-month blend, long-only | 7.3% | 0.72 | 19.1% | +2.8% |
| SPY | 8.3% | 0.55 | 47.5% | about −37% |

Combined with Version 4.1 (monthly, `code/combo_round5.py`):

| 2009-09 to 2019-12 (QC) | Correlation with Version 4.1 | Sharpe | CAGR | Month-end max drawdown |
|---|---:|---:|---:|---:|
| Version 4.1 alone | — | 0.92 | 13.6% | 17.4% |
| Version 4.1 80% + 1/3/12-month long-only 20% | 0.37 | 0.99 | 12.7% | 15.5% |
| Version 4.1 50% + same as above 50% | 0.37 | 1.08 | 11.3% | 12.7% |
| Inverse-volatility weights (Version 4.1 about 39%) | 0.37 | 1.23 | 11.8% | 12.7% |
| Version 4.1 + long-short version, inverse-volatility weights | 0.14 | 0.97 | 8.5% | 12.9% |

- The long-only trend sleeve is a real source of diversification. But its effect is concentrated in 2009–2014. In 2015–2019 trend following went poorly, and with only a 20% allocation Sharpe is about flat (0.98 vs 0.97).
- The long-short version has large returns only in crises like 2008, and it is a drag in normal times.
- For the portfolio's return to also exceed SPY's, moderate leverage is needed. With futures, leverage is natural; with ETFs, margin is needed.
