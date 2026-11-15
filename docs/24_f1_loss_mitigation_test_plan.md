# F1 loss mitigation backtest plan

## Research question

Can cross-market signals, option prices, or a better-sized hedge reduce the depth and duration of F1's losses while preserving more upside than a lower volatility cap or an equity trend filter? Window B motivated the work. It is an evaluation of how the rules respond to the 2022 selloff, with generalization evaluated on additional periods.

Keep the existing 15-stock F1 selection, weights, rebalance rules, and execution conventions fixed. Start each course run with $10 million and use the same equity costs as the saved runs (10 bp per side). For exposure tests, keep the original 15% volatility cap, multiply its equity target by the overlay's exposure multiplier, and park the balance in BIL. For hedge tests, account for every leg, including financing, borrow, commissions, bid–ask costs, and option settlements as applicable.

## Why test these three ideas?

1. **Volatility term structure (O1, X3).** Option prices show how much near-term risk investors are pricing relative to the next three months. Rising real yields and widening credit spreads may help distinguish sustained tightening, as in Window B, from a shorter scare. Test both signals independently and together to see whether either improves when F1 cuts and restores exposure.
2. **Co-movement within F1 (C1, X4, X5).** When F1's stocks start moving together, its 15 positions provide less diversification even if individual stock volatility stays steady. Test whether that change adds an earlier warning than the existing portfolio volatility cap. Compare the holdings-based signal with market-wide implied correlation and with the macro rule.
3. **Closer-to-the-money, staggered puts (Section 4).** At expiry, the original 90%/80% spread adds protection only across the slice of the index decline between 10% and 20%. Puts struck around 95% can start paying at expiry after a smaller decline. Staggering expiries spreads the risk of relying on one roll date. The extra premium and the mismatch between F1's stocks and the hedge index can reduce the benefit. Compare after costs with the original spread and with a direct equity cut.

## 1. Reproduce the benchmarks

| ID | Benchmark | What it controls for |
|---|---|---|
| B0 | Original 15-stock F1, 15% volatility cap | Current strategy |
| B1 | F1 with a 7% volatility cap | Lower risk through realized volatility alone |
| B2 | F1 with the original cap and the SPY 200-day moving-average filter | Price-based timing |
| B3 | F1 with a 7% cap and a 50% SPY short below the 200-day average | Existing directional hedge |
| B4 | F1 with a constant equity multiplier | Match an overlay's average exposure using training data to test whether timing adds value |
| B5 | Round 5's three-month SPY 90%/80% put spread applied to F1 | Existing option payoff tested on the same F1 holdings as the new hedges |

Reconcile B0–B3 with the saved engine when using equivalent dates and rules. B5 is a proposed rerun on F1. Round 5's saved spread used Version 4.1 as its equity sleeve. [Round 5 report](17_round5_report.md) · [Round 6.3 report](22_round63_attempt.md)

## 2. Test each signal independently

| ID | Signal | Direction that counts as stress |
|---|---|---|
| M1 | Change in 10-year U.S. real yield | Rising real yields |
| M2 | Change in 2-year Treasury yield | Rising short-term yields |
| M3 | Change in Moody's Baa spread over 10-year Treasuries | Widening credit spreads |
| M4 | Change in the broad U.S. dollar index | Dollar appreciation |
| M5 | Change in the European natural gas price | Rising gas prices |
| O1 | VIX divided by VIX3M | Near-term implied volatility high relative to three-month volatility |
| O2 | 30-day downside skew, measured as 25-delta put IV minus at-the-money IV at matched maturity | Downside protection becomes more expensive in volatility terms |
| O3 | 30-day risk-neutral probability of finishing at least 10% below the forward | Higher market price of severe downside, expressed as an implied probability |
| C1 | Weighted realized correlation within current F1 holdings | More of the holdings' movement occurs together |
| C2 | Broad-market implied correlation at a consistent tenor | Option prices imply more co-movement across stocks |

**Common first pass.** Use 20-trading-day changes for daily rates, spreads, and dollar data, and the latest available month-over-month change for gas. Use the levels of the volatility ratio, skew, downside probability, and correlation measures. Estimate F1 realized correlation from trailing 21 trading days, weighting each pair by its portfolio weights and stock volatilities. Use the exact weighted portfolio variance decomposition, including the individual-stock variance terms.

For each signal, start with a threshold at the 80th percentile of its trailing history. Use up to three years of prior observations, with at least one year of available history. Apply the same action to every test. Cut the capped equity allocation by half when the signal exceeds its threshold and restore it when the signal falls back below. Trade at the next trading day's close after all inputs are observable. Keep these as initial specifications and freeze them before evaluation. If equal thresholds produce materially different average exposure, report the training-matched B4 comparison alongside them.

Use point-in-time data availability, especially the publication lag on monthly gas observations. For O2 and O3, use contemporaneous option quotes of the same maturity and infer the forward with put–call parity. Recover O3 from an arbitrage-consistent fit across strikes. Its probability is risk-neutral, so treat it as a market price of downside risk. Verify each series' history and compare each candidate with its benchmarks on the same dates. Label missing windows explicitly. [Macro series and definitions](23_window_b_macro_indicators.md) · [Cboe term structure](https://www.cboe.com/tradable_products/vix/term_structure/) · [Cboe implied correlation](https://www.cboe.com/us/indices/implied/) · [Breeden–Litzenberger](https://www.gsb.stanford.edu/faculty-research/working-papers/prices-state-contingent-claims-implicit-option-prices)

## 3. Combine signals with distinct jobs

Use a short list of combinations and compare each against its constituent tests. An AND rule requires both triggers. For any combination that rarely trades, report the fraction of time triggered and include the exposure-matched benchmark.

| ID | Combination | Question |
|---|---|---|
| X1 | M1 AND M3 | Does requiring both rising real yields and widening credit spreads distinguish sustained tightening from a temporary scare? |
| X2 | Add M4 or M5 to M1 and M3 in separate two-of-three votes, then test a three-of-four vote | Do the dollar and gas improve the rates-and-credit rule? |
| X3 | X1 AND O1 | Does the volatility term structure improve a macro-only trigger? Compare with O1 and X1 separately. |
| X4 | C1 AND C2 | Does the options market add information beyond realized co-movement within F1? |
| X5 | X1 AND C1 | Does tightening matter more when the actual holdings are moving together? |
| X6 | X1 AND O2, then X1 AND O3 | Does skew or the implied downside probability add more than the simpler VIX ratio in X3? |
| X7 | X1 AND the SPY trend filter | Does macro confirmation reduce unnecessary exits or shorts relative to price trend alone? Use the same 50% allocation cut for the timing comparison. |

## 4. Compare option payoffs and conditional hedges

1. **Test the payoff on its own.** Compare B5 with closer-to-the-money index puts rolled on staggered dates. As an initial specification, open one tranche each month using puts near 95% of spot with roughly three months to expiry. Match the two strategies on a fixed gross premium budget and report net premium spend. Size and report hedge exposure using F1's estimated index beta and each option's delta. Compare with reducing the equity allocation to match the hedge's initial portfolio delta.
2. **Add one trigger at a time.** Using the same option structure, compare scheduled protection with protection opened under X1 and under O1. Then test X3 if each trigger has adequate history and enough events. Include each trigger's cash-only version to measure what the hedge adds.
3. **Separate option P&L from the equity result.** Record premiums, settlement or exit proceeds, and realized trading costs. Use delta, gamma, and theta to explain hedge behavior. The chapter's delta-hedged variance P&L is a diagnostic for option economics. A directional protective put retains its downside exposure. Evaluate the wealth path before expiry as well as the final payoff.

## 5. Evaluate and record results

- **Course windows.** Run from cash in each validator window. In-sample is Jan 1, 2015–Jan 1, 2020. A is Jan 1–Jul 1, 2024. B is Apr 1–Oct 1, 2022. C is May 1–Nov 1, 2026. COVID is Feb 1–Aug 1, 2020. Liberation Day is Jan 1–Jul 1, 2025. Apply drawdown, duration, Sharpe, and daily PnL volatility checks to in-sample and A/B/C. Apply the total return floor of greater than −15% separately to each stress window. Record any date or calculation differences when comparing with the saved Round 6 reports.
- **Incremental value.** Report period return, maximum drawdown, time underwater, validator Sharpe, daily volatility, average equity exposure, turnover, and costs. For B, show the first trigger date, the equity or hedge position during the selloff, and when exposure recovered. For A, C, and COVID, show how much of the gains each rule captured. Compare with B4 to see whether an improvement came mainly from carrying less equity.
- **Selection and confirmation.** Fix the parameters and candidate combinations using development data before reading new runs. The existing course windows are already known. Use additional untouched dates or the blind window when available for confirmation. Keep a ledger of every variant tried, data coverage, source and configuration hashes, and QuantConnect IDs. Promote a combination only if it improves on its constituents and the relevant traditional baseline after costs at comparable exposure.

Run in this order: benchmarks, individual macro and realized-correlation signals, individual option signals, combinations, then option payoffs and conditional hedges. The plan proposes experiments for future runs.
