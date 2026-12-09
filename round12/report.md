# Round 12 report: four follow-ups to Round 11

> Exploration round, 2026-12-09. The rules were fixed in `protocol.md` before any Round 12 run. QuantConnect project `R12 Crowd` (id 40706836); run ids in `attempts.md`. The engine is Round 11's with four options added (`r12_vs_r11.diff`).

## 1. Questions (from Round 11's findings)

| Option | Question |
|---|---|
| `size=mix` (M1) | HRP sizing won in 2010–19 and lost badly in 2020–26. Does a half-way weight, √(dollar-volume weight × HRP weight), keep the risk benefit without giving up the crowd? |
| `cap=har` (H1, H2) | ML for risk: can a forecast of the book's volatility (HAR regression fitted walk-forward on the book's own past year) replace the "last 21 days persist" assumption of the volatility cap? |
| `pd=10` (P1, P2) | The panic hedge paid in long bear markets and lost in V-shaped corrections. Does waiting for the panic to last 10 sessions keep the first and avoid the second? |
| `hedge=junk2` (J2, C2) | Short the unsupported crowd at 30% in calm and 60% in panic. |
| C1 | `size=mix` + always-on junk short (30%) |

## 2. Results on the three long periods (annual return % / Sharpe / max drawdown %)

| Run | Change | 2000–2009 (top 500) | 2010–2019 | 2020–2026 | Avg Sharpe | DD below F3 in |
|---|---|---|---|---|---|---|
| F3 | reference | 0.85 / 0.102 / 48.5 | 14.37 / 1.073 / 17.1 | 20.45 / 1.069 / 20.2 | 0.748 | — |
| A1 (R11) | HRP sizing | 0.43 / 0.068 / 40.1 | 13.49 / 1.162 / 11.4 | 12.92 / 0.748 / 21.6 | 0.659 | 2 of 3 |
| F4 (R11) | HRP + junk short 30% | -0.43 / -0.010 / 24.7 | 10.01 / 1.130 / 12.6 | 9.86 / 0.587 / 16.8 | 0.569 | 3 of 3 |
| B4 (R11) | junk short in panic | 3.97 / 0.310 / 32.3 | 10.98 / 0.872 / 17.4 | 19.34 / 1.031 / 22.1 | 0.738 | 1 of 3 |
| M1 | √(DV × HRP) weights | 0.24 / 0.057 / 45.8 | 13.83 / 1.130 / 13.7 | 16.43 / 0.922 / 20.8 | 0.703 | 2 of 3 |
| H1 | HAR volatility cap | 1.50 / 0.145 / 45.6 | 14.13 / 1.001 / 19.3 | 21.09 / 0.974 / 25.7 | 0.707 | 1 of 3 |
| H2 | HRP + HAR cap | -0.26 / 0.027 / 41.5 | 13.92 / 1.151 / 13.3 | 14.29 / 0.691 / 26.8 | 0.623 | 2 of 3 |
| P1 | SPY hedge, panic ≥ 10 days | 1.85 / 0.169 / 51.4 | 10.71 / 0.839 / 18.7 | 17.72 / 0.932 / 23.7 | 0.647 | 0 of 3 |
| P2 | junk hedge, panic ≥ 10 days | 3.71 / 0.290 / 43.8 | 11.82 / 0.902 / 16.6 | 14.93 / 0.773 / 28.2 | 0.655 | 2 of 3 |
| J2 | junk short 30% calm / 60% panic | -1.00 / -0.038 / 43.4 | 9.81 / 0.929 / 15.8 | 19.44 / 1.070 / 21.3 | 0.654 | 2 of 3 |
| C1 | M1 + junk short 30% | -1.84 / -0.118 / 40.7 | 10.51 / 1.111 / 11.8 | 14.17 / 0.857 / 18.3 | 0.617 | 3 of 3 |
| C2 | HRP + J2 | -0.41 / -0.008 / 29.7 | 8.03 / 0.939 / 12.4 | 8.55 / 0.503 / 19.4 | 0.478 | 3 of 3 |

## 3. Findings

1. **Waiting for a persistent panic makes the hedge worse, not better.** With a 10-session delay the junk hedge (P2) missed the Covid crash and then shorted the rebound (2020: +5.0%, against +32.7% with no delay and +17.5% for F3); 2022 got worse (−25.6% against −16.9%); 2008 fell from +4.5% to −0.8%. In a crash most of the fall comes in the first two weeks, so a confirmation rule moves the hedge from the fall into the rebound. The panic signal's problem is not that it is too quick; it is that a price-based state cannot know the shape of the next month.
2. **HAR volatility forecasting did not improve the cap.** The forecast mean-reverts toward the book's one-year level, so the cap de-risks less after a quiet spell turns violent: H1 had higher drawdowns in 2010–19 (19.3% vs 17.1%) and 2020–26 (25.7% vs 20.2%). Return is about F3's; the Sharpe ratio is lower in 2010–19 and 2020–26 and higher in 2000–09. The simple 21-day estimate is the more conservative risk tool for this book.
3. **The half-way weight (M1) sits between F3 and HRP**, as designed: Sharpe 1.13 in 2010–19 (F3 1.07, HRP 1.16), 0.92 in 2020–26 (F3 1.07, HRP 0.75), and no help in 2000–09 (0.06 vs 0.10). It reduces HRP's style cost but does not remove it.
4. **A standing junk short that doubles in panic (J2) matches F3 after 2020 (Sharpe 1.07) but costs in 2010–19 (0.93) and fails in 2000–09 (−0.04)**, where Round 11's panic-only short B4 earned 0.31. In 2000–09 the expensive part is the short in calm periods: the 2003–07 recovery lifted the unsupported names most.

## 4. Choice of a candidate (protocol rule: highest average Sharpe over the three periods, drawdown below F3's in at least two of them)

Eligible versions (drawdown below F3's in at least two periods): F4, M1, P2, J2, C1, C2, A1, H2. Their average Sharpe ratios (0.48–0.70) are all below F3's 0.748, and the two closest ineligible ones (B4 0.738 and H1 0.707, each below F3's drawdown in only one period) are also below it. **The candidate is F3 itself**; its course-window results are those already reported in `round11/report.md` (Section 3.2), so no further runs were needed.

## 5. What Rounds 11–12 together say

- **F3's design survives two rounds of attempts to improve it.** Twenty-two alternative versions (14 in Round 11, 8 in Round 12) were tested over 2000–2026; none is better than F3 in a way the data can show, and most are clearly worse after 2020.
- **ML for return prediction fails (Rounds 10, 11); ML for risk helps only in one regime** (HRP in 2010–19), because what it learns is a defensive tilt.
- **The narrative is strongest in its hedge half, in long bear markets.** Shorting the crowd names that have attention without fundamental support while the crowd panics (Round 11, B4) turned 2008 from −22.8% into +4.5%. It costs money in V-shaped corrections, and no rule tried here (10-day confirmation, larger short) separates the two kinds of panic in advance.
- **Recommendation for the team:** keep F3 as the final strategy; present B4 as the tested "hedge the crowd in panic" extension with its trade-off (2000–09 drawdown 48.5% → 32.3%, 2010–19 Sharpe 1.07 → 0.87), and present the failed ML and hedging attempts as evidence that F3's rules were not chosen by searching.

## 6. Limitations

As in Round 11 (`round11/report.md`, Section 5). In addition: the HAR fit uses the current book's weights applied to past returns, i.e. the risk of today's portfolio, not of the past portfolios; this is the intended quantity for a forward-looking cap.
