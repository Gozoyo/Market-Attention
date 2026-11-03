# Round 3 Protocol: Mega-Cap Momentum + Sector Strength

Written on 2026-11-01, before running any Round 3 backtest. Confirmed requirements:
- Stock changes can be faster, but no frequent trading.
- The problem of "losing out by not buying the mega-caps" must be solved.
- Avoid leverage as far as possible.
- The training period is strictly the 2015-01-01 to 2020-01-01 given in the latest course version (2026-11-01), extended back one year only for indicator warm-up.
- Drawdown may be somewhat larger than before.

## Rules

Computed after the close on each check day t, with fills at the close of day t+1, the same as the engine of the first two rounds.

1. **Universe.** S&P 500 constituents on that day, required to have a price that day and at least 252 trading days since listing. Rank by average dollar volume (close × volume) over the past 63 trading days and take the top `pool_n`.
2. **Sectors.** Use the 9 original SPDR sector ETFs (XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY).
   - Sector score = the average of the 3-month return and the 6-month return.
   - "Buyable": score in the top 5, and close above the mean of the latest 10 month-end closes.
   - "Alive": close above the 10-month mean.
   - Each stock is assigned to the sector ETF with the highest correlation with its excess return (minus SPY) over the past 252 days, using only data available at the time, the same as Round 1.
3. **Momentum score.** P[t−5] / P[t−L] − 1, that is, skipping the most recent week.
4. **Buying.** A candidate must meet all of these: in the universe, its sector is "buyable", and its close is above the 50-day and 200-day moving averages. Rank by momentum and fill up to `k` stocks.
5. **Continuing to hold.** A stock already held stays if it meets all of the following. Otherwise it is sold:
   - still a constituent;
   - dollar-volume rank within the top 2 × `pool_n`;
   - momentum rank within the universe in the top 2 × `k` (with no filters applied);
   - close above the 50-day moving average;
   - its sector is "alive".
6. **Position sizing.**
   - Target weight of a newly bought stock = risk factor ÷ `k`. Existing holdings are not adjusted, letting winners grow naturally.
   - A single stock above 15% is trimmed back to 15%.
   - Risk factor: 1 when SPY's close is not below its 200-day moving average, otherwise 0.5. At the check when the risk factor changes, all holdings are reset to risk factor ÷ `k`.
7. **Cash.** Uninvested cash earns the return of BIL (the 1–3 month T-bill ETF) each day, with no trading cost, approximating a broker's cash management product.
8. **No leverage.** 1.2x leverage is only approximated in the report from daily returns, with a financing cost of BIL + 0.5%, for reference only.

## The 4 Parameters Tuned Only in the Training Period

| Parameter | Values |
|---|---|
| Universe `pool_n` | 30, 50 |
| Number of stocks `k` | 10, 15 |
| Momentum period `L` | 63, 126 trading days |
| Check frequency | Every two weeks (skipping one weekend), monthly |

There are 16 combinations in total. Each starts on 2015-01-02 with $10 million, at 10 bp one-way, and ends on 2019-12-31. Indicators look back only at data from 2014 onward.

**Selection rule (applied mechanically, without looking at any results outside the training period).**
- Each combination's "robustness score" = the average of its own training-period Sharpe and the Sharpes of its 4 neighbours that change only one parameter.
- Select the combination with the highest robustness score. When scores differ by less than 0.02, select the one with fewer order days per year.

## Run Once Only After the Freeze

- **Each of the course windows, each started from scratch with $10 million.** These are IS 2015-01-01 to 2020-01-01, A 2024-01-01 to 07-01, B 2021-03-01 to 10-01, C 2026-05-01 to the last data day 10-29, COVID 2020-02-01 to 08-01, and Liberation Day 2025-04-01 to 06-01. Costs of 0, 10 and 25bp.
- **Continuous path.** Run from 2015-01-02 to 2026-10-29 to see overall return, drawdown and turnover.
- **Control groups.**
  - SPY, QQQ, RSP;
  - the simple version of "top 10 by dollar volume, equal weight, rebalanced monthly";
  - Round 1's JT 12-1 momentum.
- **Appendix robustness check.** The performance of the same parameter set in 2000–2014. It is not used for tuning, only to see whether it collapses when mega-caps fall together, as in 2000–2002 and 2008.

## Verdict

Compare with SPY and QQQ, using the course windows (10bp) and the continuous path since 2015.
- If return and Sharpe are both no lower than SPY's, and max drawdown is no more than 1.2 times SPY's, write "target met".
- If return is no lower than SPY's but drawdown is clearly larger, write "stronger but riskier" and give the drawdown figures.
- If neither holds, state directly that the target was not met.

Also state specifically its correlation with QQQ. If it is merely holding the Nasdaq 100 in disguise, write that plainly.

## Known Hindsight Elements

The "buy the mega-caps" direction was proposed after seeing mega-caps lead the market after 2015. The dollar-volume ranking uses only data known at the time, but the choice of topic itself carries hindsight. The report states this plainly.

---

## Revision 1 (written before running any out-of-sample window, with only training-period results seen so far)

**The original design failed in the training period.** The highest robustness score among the 16 combinations went to: universe 50, 10 stocks held, 6-month momentum, checked every two weeks.
- Training period: annualized 11.9%, Sharpe 0.80, max drawdown 19.5%. SPY over the same period: 12.0%, 0.91, 19.3%.
- Reason: exits on the 50-day moving average caused whipsaw stop-outs, median holding was only 29 days, and HD was bought 11 times over the five years.
- Per the protocol, this parameter set is still frozen, the out-of-sample run is still done once, and it is reported as a failed design.

**Diagnostics within the training period (10 bp one-way, cash earning BIL):**
- Holding only the "top 10 by dollar volume", equal weight each month: annualized 24.4%, Sharpe 1.16, drawdown 33.3%.
- Picking stocks by momentum within the mega-caps, or adding a SPY 200-day half-exposure switch, lowers returns in both cases.
- About 25 variants were tried in the training period, all in temporary scripts outside `code/round3.py`. The number tried is stated here as it happened.

**Three new frozen versions** (rules fixed in the training period, out-of-sample run once only):
- **A "mega-cap rotation"**: at each month-end, hold the 10 S&P 500 stocks with the largest 63-day average dollar volume, 10% each, with cash earning BIL.
- **B "mega-cap rotation + per-stock momentum switch"**: same as A, but when a stock's return over the past 126 trading days is ≤ 0, its 10% goes into BIL. Training period: 17.5% / 1.05 / 19.7%.
- **C "mega-cap rotation + sector switch"**: same as A, but when the stock's sector ETF is below its 10-month moving average, that 10% goes into BIL. Training period: 18.5% / 1.07 / 23.0%.

The main plan is A, because its training-period Sharpe is the highest. B and C are pre-registered risk-control versions. All three are reported in full.

**Hindsight that must be disclosed.** Before writing the protocol, in a rough calculation I had already seen the 2020–2026 results of "top 10 / top 20 by dollar volume, equal weight": the top 10 had an annualized return of 30.8% and a drawdown of 52%, and the top 20 with a 6-month momentum filter had an annualized return of 24.6% and a drawdown of 32%. These numbers played no part in parameter selection, but they did influence the judgment about the broad direction of "mega-caps + momentum filter". The course's out-of-sample windows B and C both fall within this period, so they are not fully clean out-of-sample for versions A, B and C.

---

## Errata (added 2026-11-02, after the out-of-sample results came out)

Revision 1 has three inaccuracies. The original text is kept and corrected here. For the full explanation see Section 1 of [08](08_round3_review_and_upgrade_plan.md).

- **"The main plan is A, because its training-period Sharpe is the highest" is wrong.** In the diagnostics, holding only the top 8 had a Sharpe of 1.19, above A's 1.16. Keeping 10 stocks carried over the original protocol's number of holdings. It was a judgment, not a rule written in advance.
- **"About 25 variants were tried in the training period" is wrong.** The actual count is 27 diagnostic variants, plus the 16-combination grid and 1 rough calculation, for 44 different configurations in the training period. Another 3 rough calculations also looked at 2020–2026. The list is in `results_review/trial_ledger_IS.csv`.
- **"Cash earning BIL" did not take effect.** The dataset has no BIL, so cash return was actually 0; see 07.
