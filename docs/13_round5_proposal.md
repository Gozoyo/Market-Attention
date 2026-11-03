# Round 5 optimization proposal (revised version)

This page is the plan as it stood before execution. For the execution results, see [17](17_round5_report.md).

This version was changed after discussion, and a round of research was done first:
- The risk-control research protocol is in [14](14_round5_risk_research_protocol.md), and the results are in [15](15_round5_risk_research_results.md).
- The research uses only data through 2019, and QuantConnect backtest numbers are the ones that count.

Compared with the previous version, there are four changes:
- Pairs trading is set aside for now;
- Stop-losses, take-profits and volatility rules that treat up and down moves differently have all been tested; see Section 2 for the conclusions;
- Step 0 of the "futures trend sleeve" has been completed on QC;
- The total-volatility target is no longer pushed down to 7% in advance. It is now "beat SPY, with drawdown no greater than SPY's"; see Section 4.4.

## 0. The conclusion first

- **The risk-control layer keeps Version 4.1's 15% total-volatility cap, with no stop-loss and no take-profit.**
  - In the study of 1,620 configurations, no change was consistently better in the 2015–2019 training period while also causing no problems in 2000–2014.
  - Single-stock risk is controlled by the single-stock cap and by diversification. A stop-loss cannot stop a gap, and on average it also sells at the low.
- **The gains come mainly from the portfolio layer, not the risk-control layer.** Add a long-only trend-following sleeve and allocate capital by risk.
  - 2009-09 to 2019-12 (QC): Sharpe rises from 0.92 to 1.23, month-end max drawdown falls from 17.4% to 12.7%, and annualized return falls from 13.6% to 11.8%.
  - To beat SPY on return as well, moderate leverage is needed (see Section 6).
- **The equity sleeve's signal can still be improved:** add residual momentum within the dollar-volume universe and set weights with Black–Litterman; see Section 3.1. This part has not started yet.
- **All reported numbers come from QC.** The local engine is used only for broad exploration, and any chosen option is always rechecked on QC.

## 1. Research rules (new in this version)

1. **Use only data through 2019 to make decisions.**
   - Selection looks at the 2015–2019 training period;
   - 2000–2014 serves as the stress period, which can only veto and cannot be used to pick parameters;
   - From 2020 onward, run once only after the freeze.
2. **Use only literature whose samples end by 2019.** Papers with an unclear sample, or with a sample that includes 2020 or later, serve only as reference, not as a basis.
3. **Do not fully trust the numbers in papers. Replicate what can be replicated.** For example, downside-volatility management: it holds in the full sample but not in 2000–2019 (document 15, Section 2).
4. **Check robustness:** The neighbours of a chosen parameter must also behave normally, and it cannot be an isolated spike. Use combinatorially symmetric cross-validation (CSCV) to compute the probability of backtest overfitting. All trials count toward the deflated Sharpe ratio (DSR).
5. **The stress-period veto must stay.** "Cut exposure only in extreme volatility" is the best in the training period, but its drawdown in 2000–2014 is 80%. Without the veto it would be chosen.
6. **Run stress tests on QC:** QC's S&P constituent data starts in 2009-08. For earlier years, switch to "the 500 US stocks with the highest dollar volume" as the universe; that QC data starts in 1998.
7. **Compute:** 32 local cores are enough for a grid of this size (1,620 configurations, 3,240 backtests in under 3 minutes). Larger grids (for example, Black–Litterman with monthly covariance estimates) can run on rented Vast.ai cloud servers. After the run, retrieve the results, check them, and only then release the instance.

## 2. Risk-control research conclusions (details in document 15)

| Question | Research conclusion |
|---|---|
| Use a hard stop-loss? | No. Prices rebound on average after a sharp drop (after a single-day fall of 8% or more, the stock beats its peer group by 1.1–1.2% on average over the next 21 days); a stop-loss does not improve Sharpe in either the training period or the stress period, and drawdown differs by only ±1 pt; on QC, a 15% trailing stop lowers Sharpe from 1.016 to 0.996 |
| Use a take-profit? | No. Halving a position after a 30% gain lowers training-period Sharpe by 0.14 |
| What if a single stock has a big problem? | The largest single-day hit is −1.6% in 2015–2019 and −2.0% in 2000–2014. What limits it is the single-stock cap; lowering the cap from 20% to 15% raises training-period Sharpe by only 0.01, and Sharpe actually falls in the stress period |
| Use different volatility for up and down moves? | Downside volatility nearly ties in the QC training period (1.017 vs 1.016) and is worse in the stress period; the literature replication also shows it does not hold in the last 20 years |
| More lenient on the way up, stricter on the way down? | Switching the target by market trend wins almost every comparison in the stress period, but training-period Sharpe is slightly lower; "cut exposure only when volatility exceeds 25%" has a higher return (17.1% vs 15.7%) and a smaller drawdown in the QC training period, but its stress-period drawdown exceeds the constraint |
| Get greedier when making money (add leverage)? | With a max position of 125% / 150%, training-period Sharpe falls by 0.03 / 0.06 and drawdown increases |

**How to read this:** The 15% total-volatility cap sits on a plateau, and the changes around it all perform about the same. There are two reasons:
- The training period has only two declines, in 2015–16 and late 2018, so any risk-control rule is decided by those two alone;
- The volatility cap already cuts exposure at the right time, so adding another layer of rules is mostly duplication.

So Round 5 no longer looks for gains in the risk-control layer.

## 3. Plan

| Layer | What to do | Related course content | Status |
|---|---|---|---|
| Equity sleeve | Dollar-volume universe + residual momentum, Black–Litterman weights; risk control keeps the 15% total-volatility cap | Momentum trading, portfolio models | To do |
| Trend sleeve | Time-series momentum on futures (or ETFs), default rules from the literature | Futures, momentum trading | Step 0 completed |
| Risk-control tool comparison | Same equity sleeve; compare selling stocks, shorting index futures, and buying SPY put spreads | Futures hedging, options | To do |
| Portfolio layer | Allocate the two sleeves by risk; set the total-volatility target by the rule in Section 4.4 | Portfolio models | To do |

Pairs trading: not for now.

### 3.1 Equity sleeve: residual momentum + Black–Litterman

- **Universe:** Top 50 by dollar volume.
- **Signal:** Residual momentum (Blitz, Huij & Martens 2011, sample 1930–2009): regress on three factors over the past 36 months, take the sum of the residuals from month t−12 to t−2, and divide by the residual standard deviation.
- **Weights:** Black–Litterman (Black & Litterman 1992).
  - The prior is the dollar-volume weights;
  - The view is k × the standard score of residual momentum;
  - Covariance uses the Ledoit–Wolf (2004) shrinkage estimator;
  - Long-only, single-stock cap of 20%, with a turnover penalty (Gârleanu & Pedersen 2013).
- **Parameters:** δ = 2.5 and τ = 0.05 use the literature defaults. Only k is chosen in the training period, from 3 values.
- **Control:** Version 4.1. Adding views must beat "weight by dollar volume", or they are not used.
- **Data:** The three factors are built on QC (market, size, value), or taken from Ken French's data through 2019.

### 3.2 Trend sleeve

**Step 0 results** (QC, document 15, Section 5):

| 2007-06 to 2019-12 | CAGR | Sharpe | Max drawdown | 2008 |
|---|---:|---:|---:|---:|
| ETF, 1/3/12-month blend, long-only | 7.3% | 0.72 | 19.1% | +2.8% |
| ETF, 12-month signal, long-short | 4.0% | 0.32 | 34.0% | +38.1% |
| SPY | 8.3% | 0.55 | 47.5% | about −37% |

- The long-only version is steady in normal times, with a correlation of about 0.37 to Version 4.1, so it is a good source of diversification.
- The long-short version makes a lot in 2008 and is a drag in normal times. Shorting with ETFs is expensive, and the signal is also slow.

**Next step:** Build the long-short version on QC with real futures.
- **Instruments:** ES, NQ, ZN, ZB, GC, CL, 6E, 6J.
- **Rules:** 12-month signal, and the 1/3/12-month blend; each instrument is sized by 60-day volatility (40%); monthly rebalancing.
- Shorting futures is cheap, rolls are handled automatically, and notional exposure comes naturally.
- **Retention criteria written in advance:**
  - Correlation with the equity sleeve ≤ 0.5;
  - After adding it, training-period portfolio Sharpe does not fall;
  - In the months when the equity sleeve loses the most, its average return is positive.
- **Data:** QC futures data starts around 2009, so stress tests before 2009 can only use the ETF version.

### 3.3 Risk-control tool comparison

The research shows that "cutting exposure when volatility rises" is itself right. The remaining question is which tool cuts exposure most cheaply.

- **Three approaches, same trigger (portfolio 21-day volatility above 15%):**
  1. **Selling stocks:** What Version 4.1 does now.
  2. **Shorting index futures:** Leave the stocks alone and sell ES by the formula in Hull's textbook, N = h · β · V / (F × 50). The benefit is that stock selection does not change and trading costs are low.
  3. **Buying SPY put spreads:** 3-month expiry, with strikes at about 90% and 80% of the current price.
- **Evaluation criterion:** For 2015–2019, how much annualized return is given up for each 1 percentage point cut in max drawdown.
- **Expectation:** Israelov (2019) argues that protective puts are usually expensive. The test here is how expensive.

### 3.4 Portfolio layer

- **Allocation:** Equal risk contribution from the two sleeves (Maillard, Roncalli & Teïletche 2010), with hierarchical risk parity (López de Prado 2016) as a comparison.
- **Rebalancing:** Once a month, trading only when a sleeve deviates from its target by more than 20%.
- **Total-volatility target (Section 4.4).**

## 4. Core trade-off: return, drawdown and leverage

### 4.1 Why a single equity strategy struggles to meet both

Using only numbers through 2019 (QC):
- Version 4.1 training-period max drawdown ÷ annualized volatility = 19.7% ÷ 14.7% ≈ 1.3;
- In a long bear market this ratio gets much larger: on the local engine, 2000–2014 gives 44.8% ÷ 15.0% ≈ 3.
- So the course's "drawdown < 10%" requirement would need annualized volatility of 3–4% in a long bear market, and the return would then be far below SPY. A single equity strategy can only trade off return against drawdown.

### 4.2 What diversification can do

When the two sleeves are combined in the optimal ratio, the Sharpe satisfies

$$
S_p^2 = \frac{S_1^2 + S_2^2 - 2\rho S_1 S_2}{1 - \rho^2}
$$

- Plugging in the values measured on QC for 2009–2019, S₁ = 0.92, S₂ = 0.72, ρ = 0.37, gives S_p ≈ 1.0.
- The portfolio actually built with inverse-volatility weights reaches 1.23, higher than the formula, because the Sharpe of both sleeves changes over time.
- Either number is higher than the equity sleeve alone.

### 4.3 Why leverage is still needed

- The portfolio's volatility is lower than the equity sleeve's: with each sleeve taking half the risk, annualized volatility is about 9–10%.
- The portfolio's annualized return of 11.8% is below Version 4.1's 13.6%. To beat SPY's return, the portfolio needs leverage of 1.2–1.4x.
- With futures as the trend sleeve, leverage is natural: futures only use margin, and notional exposure can exceed capital. With ETFs, financing is needed.

### 4.4 How the total-volatility target is set (written in advance, not in the grid)

Total volatility has no cap. The goal is to beat SPY and broadly meet the course requirements. This gives one rule:
- In the training period (2015–2019, QC), take the lowest total-volatility target that makes the portfolio's annualized return **higher than SPY's** while its max drawdown is **no greater than SPY's**;
- There are only four candidates: 10%, 12%, 15%, 18%;
- Drawdown in the 2000–2009 stress period (QC full-market universe) must not exceed SPY's either.

The risk level set this way has a clear reason. It is not picked by Sharpe.

## 5. Staged plan

| Stage | What to do | Data and tools | Condition to continue |
|---|---|---|---|
| 0 | ETF trend sleeve + its correlation and portfolio effect with Version 4.1 | QC | **Completed:** correlation 0.37, portfolio Sharpe improved |
| 0b | Risk-control layer research: stop-loss, take-profit, downside volatility, trend switching, leverage | Local + QC | **Completed:** keep the 15% total-volatility cap |
| 1 | Write the formal Round 5 protocol | — | — |
| 2 | Equity sleeve: residual momentum + Black–Litterman, ≤ 24 configurations | Local exploration, QC confirmation | Training-period Sharpe above Version 4.1, probability of backtest overfitting < 0.3, stress period no worse |
| 3 | Futures trend sleeve, literature rules, no tuning | QC | Meets the three retention criteria in Section 3.2 |
| 4 | Risk-control tool comparison | QC (futures and options data) | Produce a table of the cost of each 1 pt of drawdown cut |
| 5 | Portfolio layer, total-volatility target set by Section 4.4; after the freeze, each period is run once only | QC | — |
| 6 | The final version on QC and paper trading | QC | — |

## 6. Decisions needed

1. **Whether positions can be leveraged.** Without leverage, portfolio Sharpe is higher and drawdown is smaller, but annualized return is very likely below SPY. Only leverage of 1.2–1.4x can also beat it on return.
2. **Whether the trend sleeve uses futures or ETFs.**
   - **Futures:** Can short, low cost, natural leverage, but QC data only goes back to 2009, and paper trading may need extra data permissions;
   - **ETFs:** Long-only, simple, data from 2007.
3. **Whether "cut exposure only when volatility exceeds 25%" should be a risk-preference option.** It has a higher return and a smaller drawdown in the QC training period, at the cost of less protection in a long bear market. The recommendation is not to use it, unless return in bull markets matters more.

## 7. Expectations and risks

- **Most likely outcome:**
  - Portfolio Sharpe of 1.0–1.2, with drawdown clearly smaller than SPY's;
  - Whether it beats SPY on return depends on item 1 of Section 6.
- **Trend sleeve risk:** Its performance in 2015–2019 was ordinary, and with only a 20% allocation Sharpe is basically unchanged. Its role is mainly in long bear markets like 2008 and 2022. The retention criteria must be fixed in advance and cannot be changed after looking at out-of-sample results.
- **The equity sleeve improvement may come to nothing.** If residual momentum and Black–Litterman do not beat "weight by dollar volume", they are not used. The strategy must not be made worse just to use course content.

## References

This lists only the literature used as a basis, with samples ending by 2019.

- Blitz, D., Huij, J., & Martens, M. (2011). Residual momentum. *Journal of Empirical Finance*.
- Black, F., & Litterman, R. (1992). Global portfolio optimization. *Financial Analysts Journal*.
- Bongaerts, D., Kang, X., & van Dijk, M. (2020). Conditional volatility targeting. *Financial Analysts Journal* (sample 1972-01 to 2019-03).
- Cederburg, S., O'Doherty, M., Wang, F., & Yan, X. (2020). On the performance of volatility-managed portfolios. *Journal of Financial Economics* (accepted March 2019).
- Clare, A., Seaton, J., Smith, P., & Thomas, S. (2013). Breaking into the blackbox: Trend following, stop losses and the frequency of trading. *Journal of Asset Management*.
- Daniel, K., & Moskowitz, T. (2016). Momentum crashes. *Journal of Financial Economics*.
- Gârleanu, N., & Pedersen, L. (2013). Dynamic trading with predictable returns and transaction costs. *Journal of Finance*.
- Hull, J. *Options, Futures, and Other Derivatives* (futures hedge ratios, options).
- Hurst, B., Ooi, Y. H., & Pedersen, L. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management*.
- Israelov, R. (2019). Pathetic protection: The elusive benefits of protective puts. *Journal of Alternative Investments*.
- Jagannathan, R., & Ma, T. (2003). Risk reduction in large portfolios: Why imposing the wrong constraints helps. *Journal of Finance*.
- Kaminski, K., & Lo, A. (2014). When do stop-loss rules stop losses? *Journal of Financial Markets*.
- Ledoit, O., & Wolf, M. (2004). Honey, I shrunk the sample covariance matrix. *Journal of Portfolio Management*.
- Lo, A., & Remorov, A. (2017). Stop-loss strategies with serial correlation, regime switching, and transaction costs. *Journal of Financial Markets*.
- López de Prado, M. (2016). Building diversified portfolios that outperform out of sample. *Journal of Portfolio Management*.
- Maillard, S., Roncalli, T., & Teïletche, J. (2010). The properties of equally weighted risk contribution portfolios. *Journal of Portfolio Management*.
- Moreira, A., & Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance*.
- Moskowitz, T., Ooi, Y. H., & Pedersen, L. (2012). Time series momentum. *Journal of Financial Economics*.
