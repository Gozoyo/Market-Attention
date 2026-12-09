# Round 11 report: follow the crowd when it is calm, hedge the crowd when it panics

> Exploration round, 2026-12-09. The rules were fixed in `protocol.md` before the screening runs, and the phase-3 list in its Amendment 1 before any phase-3 run. All backtests are on QuantConnect (project `R11 Crowd`, id 40704907); run ids are in `attempts.md`. F3 itself is not changed. The narrative and the reason for every parameter are in `narrative.md`.

## 1. Questions

1. **Track A (ML for diversified selection).** F3 diversifies by five fixed Morningstar sectors. Can a learned structure (correlation themes, risk-based budgets, HRP sizing, a walk-forward ranking model) diversify better?
2. **Track B (long-short).** Long-only F3 is exposed in bear markets. Does shorting help: the market or sector ETFs in panic, or the crowd names that have attention but no fundamental support?

## 2. Screening, 2010–2019 (continuous, from cash, S&P 500 universe)

| Run | Change from F3 | Annual return % | Sharpe | Max drawdown % | Avg long % | Avg short % |
|---|---|---|---|---|---|---|
| A0 | none: F3 | 14.37 | 1.073 | 17.1 | 92.2 | 0 |
| A0nc | F3 without the volatility cap | 15.81 | 1.021 | 25.7 | 100 | 0 |
| A1 | HRP sizing of the 15 names | 13.49 | **1.162** | **11.4** | 96.5 | 0 |
| A2 | 6 correlation themes, risk-parity budgets | 9.90 | 0.762 | 19.7 | 90.8 | 0 |
| A3 | 6 correlation themes, dollar-volume budgets | 10.25 | 0.770 | 17.0 | 89.9 | 0 |
| A4 | themes, budgets √(attention × risk) | 10.28 | 0.843 | 17.4 | 94.4 | 0 |
| A5 | walk-forward ridge ranking (8 rank features) | 12.08 | 0.922 | 18.4 | 92.0 | 0 |
| B1 | short SPY × beta in panic | 10.22 | 0.834 | 20.4 | 96.3 | 10.5 |
| B2 | short sector ETFs × beta in panic | 10.15 | 0.838 | 18.7 | 96.3 | 11.4 |
| B3 | always short the "junk" crowd basket, 30% | 11.70 | 1.063 | 15.7 | 97.7 | 29.3 |
| B4 | junk basket as the panic hedge | 10.98 | 0.872 | 17.4 | 95.8 | 9.0 |
| B5 | B1 with the volatility cap off | 10.33 | 0.796 | 25.0 | 100 | 10.6 |
| SPY | | 13.46 | 0.902 | 19.3 | | |

A0 reproduces the F3 report exactly, so the new engine is F3 when every option is at its default.

**What screening says**

- **Learning the structure did not beat the sectors** (A2–A4). The six themes are sensible (financials, energy, materials, healthcare, technology, industrials), but budgeting across them chose worse names than budgeting across F3's sectors. This is the same lesson as Round 10: there is little to learn about *returns* from these features (A5, the ridge ranking model, is also below F3).
- **Learning the risk helped** (A1). HRP keeps F3's names and only changes their sizes. It moves most of the money into the low-correlation, defensive picks (at the end of 2019, 68% sat in WMT, PG, JNJ, NEE and MRK, with the technology picks at 1–4% each). It gives up return in strong technology years (2017: 22% vs 33%) and wins in down years (2018: +0.6% vs −5.6%).
- **Panic hedges lost** (B1, B2, B4, B5). Every panic of 2010–2019 (2010, 2011, 2015–16, 2018) was a V-shaped correction, and the hedge was short into the rebound. Panic days were 12.6% of the decade; the hedge cost money in 2010, 2015, 2016, 2018 and 2019. This is the "momentum crash" pattern of Daniel & Moskowitz (2016): in a panic, the danger is the rebound as much as the fall.
- **Shorting unsupported attention all the time** (B3) cost 2.7 points of return a year but kept the Sharpe ratio (1.063 vs 1.073) and lowered the drawdown.

**Selection (protocol rule):** Track A → A1. Track B → no variant beat F3's Sharpe; the fallback (lowest drawdown within 0.05 Sharpe of F3) gives B3. F4 = A1 + B3.

## 3. Out-of-sample test

### 3.1 Long periods

| Period | Version | Annual return % | Sharpe | Max drawdown % | Period return % |
|---|---|---|---|---|---|
| 2000–2009 (top 500 by dollar volume) | F3 (A0) | 0.85 | 0.102 | 48.5 | 8.8 |
| | A1 (HRP) | 0.43 | 0.068 | 40.1 | 4.4 |
| | B3 (junk short) | −1.69 | −0.086 | 49.9 | −15.7 |
| | F4 (A1 + B3) | −0.43 | −0.010 | **24.7** | −4.2 |
| 2010–2019 | F3 | 14.37 | 1.073 | 17.1 | 282.1 |
| | A1 | 13.49 | 1.162 | 11.4 | 253.7 |
| | B3 | 11.70 | 1.063 | 15.7 | 201.7 |
| | F4 | 10.01 | 1.130 | 12.6 | 159.1 |
| 2020-01-01 to 2026-12-03 | F3 | **20.45** | 1.069 | 20.2 | 261.3 |
| | A1 | 12.92 | 0.748 | 21.6 | 131.4 |
| | B3 | 20.32 | **1.111** | **19.6** | 258.7 |
| | F4 | 9.86 | 0.587 | 16.8 | 91.4 |

### 3.2 Course windows (each run from cash)

| Window | F3 | A1 | B3 | F4 |
|---|---|---|---|---|
| In-sample 2015–2019, period return % / Sharpe | 86.1 / 0.959 | 81.9 / 1.063 | 67.5 / 0.909 | 55.1 / 0.932 |
| OOS A, 2024 H1 | 40.2 / 3.946 | 25.2 / 3.483 | **42.9 / 4.450** | 22.6 / 3.633 |
| OOS B, 2022-04 to 2022-10 | **−14.3** / −1.991 | −17.5 / −2.323 | −14.5 / −2.053 | −16.2 / −2.289 |
| OOS C, 2026-05 to 2026-11 | 14.4 / 1.439 | 15.9 / 1.876 | **16.1** / 1.686 | 11.8 / 1.331 |
| Covid, 2020-02 to 2020-08 | 1.9 / 0.262 | −2.0 / −0.155 | **6.0 / 0.719** | 5.0 / 0.612 |
| Liberation Day, 2025 H1 | **2.7** / 0.153 | −4.2 / −0.719 | −2.0 / −0.421 | −9.1 / −1.403 |

### 3.3 Is any difference real? (Sharpe ratio difference vs F3, paired circular block bootstrap, 21-day blocks, 2,000 draws, 95% interval)

| Comparison | Period | Difference | 95% interval |
|---|---|---|---|
| A1 − F3 | 2010–2019 | +0.089 | −0.241 to +0.357 |
| B3 − F3 | 2010–2019 | −0.010 | −0.188 to +0.230 |
| F4 − F3 | 2010–2019 | +0.057 | −0.447 to +0.581 |
| A1 − F3 | 2020–2026 | −0.320 | −0.753 to +0.046 |
| B3 − F3 | 2020–2026 | +0.042 | −0.238 to +0.359 |
| F4 − F3 | 2020–2026 | −0.482 | −1.190 to +0.244 |
| B3 − F3 | 2000–2009 | −0.187 | −0.424 to +0.029 |
| F4 − F3 | 2000–2009 | −0.111 | −0.688 to +0.537 |

No difference is distinguishable from zero.

### 3.4 Panic hedges in long bear markets (descriptive, not used for any choice)

The panic hedges were rejected on 2010–2019, a decade with only V-shaped corrections. Because the question was specifically about bear markets, B1 (short SPY × beta in panic) and B4 (short the junk crowd basket in panic) were also run on the two other long periods.

| Period | Version | Annual return % | Sharpe | Max drawdown % | Panic days % |
|---|---|---|---|---|---|
| 2000–2009 | F3 | 0.85 | 0.102 | 48.5 | |
| | B1 SPY hedge in panic | 0.82 | 0.098 | 51.0 | 36.5 |
| | **B4 junk hedge in panic** | **3.97** | **0.310** | **32.3** | 36.5 |
| 2010–2019 | F3 | 14.37 | 1.073 | 17.1 | |
| | B1 | 10.22 | 0.834 | 20.4 | 12.6 |
| | B4 | 10.98 | 0.872 | 17.4 | 12.6 |
| 2020–2026 | F3 | 20.45 | 1.069 | 20.2 | |
| | B1 | 19.19 | 1.038 | 20.4 | 18.6 |
| | B4 | 19.34 | 1.031 | 22.1 | 18.6 |

Calendar years where the panic state mattered (%, from cash at the start of the period):

| Year | SPY | F3 | B1 SPY hedge | B4 junk hedge |
|---|---|---|---|---|
| 2000 | −9.0 | −21.7 | −29.8 | −24.0 |
| 2001 | −12.0 | −14.3 | −14.6 | **−4.0** |
| 2002 | −22.0 | −15.8 | −11.2 | **−1.9** |
| 2007 | 5.4 | 26.8 | 17.0 | 17.2 |
| 2008 | −36.8 | −22.8 | −11.5 | **+4.5** |
| 2020 | 18.3 | 17.5 | 17.2 | **32.7** |
| 2022 | −18.2 | −16.9 | −18.5 | −19.4 |

**This is the clearest support for the narrative in the round.** Shorting the crowd names without fundamental support *while the crowd panics* turned 2008 from −22.8% into +4.5%, 2001–02 from −30% into −6%, and doubled 2020's return; over 2000–2009 it cut the maximum drawdown from 48.5% to 32.3%. A market (SPY) hedge did much less: in a crash the unsupported crowd names fall further than the market. The cost is paid in V-shaped years (2010–2019 Sharpe 0.87 vs 1.07) and the hedge did not help in 2022, a slow, rate-driven decline in which the supported and unsupported names fell together. None of the Sharpe-ratio differences is statistically distinguishable (B4 − F3: +0.21 [−0.34, +0.73] in 2000–09; −0.20 [−0.46, +0.15] in 2010–19; −0.04 [−0.46, +0.56] in 2020–26).

Because this was not the version chosen by the protocol (it was rejected on 2010–2019), it is reported as a finding, not as a selected strategy. Round 12 tests whether waiting for a *persistent* panic keeps the 2001–02/2008 benefit and avoids the V-shaped cost.

### 3.5 Neighbours of F4 (2010–2019)

| Junk short size | Annual return % | Sharpe | Max drawdown % | Avg short % |
|---|---|---|---|---|
| 0 (= A1) | 13.49 | 1.162 | 11.4 | 0 |
| 0.20 | 11.34 | 1.167 | 11.9 | 19.8 |
| 0.30 (F4) | 10.01 | 1.130 | 12.6 | 29.9 |
| 0.50 | 7.28 | 0.897 | 14.1 | 50.1 |

The short leg costs return almost linearly (about 1.2 points a year for every 10% of the stock book) and adds nothing to the Sharpe ratio of HRP sizing; above 30% it hurts. In 2010–2019 the junk basket rose with the market, so the short is a cost paid for crash protection, not a source of return.

## 4. Conclusions

1. **F3 stays.** No Round 11 version beats it in a way the data can distinguish, and the selected combination F4 is clearly worse after 2020.
2. **HRP sizing is a risk tool with a style cost.** It works in a decade where defensive names hold up (2010–2019) and costs a lot when the crowd is right (2020–2026, technology). Its 2010–2019 gain is a defensive tilt, not better diversification of the same bets.
3. **The junk short is the one hedge that survives the test, as a risk tool, not a return tool.** It costs a little return and keeps or slightly raises the Sharpe ratio in both 2010–2019 and 2020–2026, and it helped most in the Covid crash (+6.0% vs +1.9%). It failed in 2000–2009 for two reasons visible in the books. (a) The volatility cap is applied to the *net* hedged book, so the short leg lets the long book grow: average long exposure was 82% in B3 against 71% in F3, which is more long money in 2000–02 (B3 −29.3% in 2000 against F3 −21.7%). (b) The basket was right about the bubble only at its start: in March 2000 it held VIGN, CMGI, BVSN, EBAY and BRCM, but by late 2002 the least "supported" crowd names by gross profitability and accruals were defensive, capital-heavy firms (MO, GD, NOC, CAH, T) that held up in the bear market. The quality ranking measures accounting support, and in a bust the attention moves to exactly those names.
4. **Hedging the crowd in panic works in long bear markets and costs in V-shaped ones** (Section 3.4). Shorting the unsupported crowd names in panic (B4) gave +4.5% in 2008 against F3's −22.8%, but was rejected by the protocol on 2010–2019, where every panic was a quick correction. The panic definition (SPY below its 200-day average with volatility above 15%) cannot tell the two apart at the start. This is where Round 12 starts.
5. **Narrative consequence.** "Follow the crowd when it is calm" is supported: attention picks the names, and the long book works. "Hedge the crowd when it panics" is supported in the form "short the crowd names without fundamental support", and more in long bear markets (2001–02, 2008) than in quick corrections; a plain market hedge is not supported by 2000–2026 data.

## 5. Limitations

- One configuration per idea; the neighbours of F4 are the only robustness runs.
- 2000–2009 uses a different universe (top 500 by dollar volume) because QuantConnect's S&P 500 membership history is not available before 2010.
- Borrow fees are flat (0.5% stocks, 0.25% ETFs); hard-to-borrow names and recalls are not modelled.
- In every hedged version the volatility cap sees the net book, so a short leg also raises gross long exposure. The hedge and the leverage effect are not separated in this round.
- The bootstrap intervals are wide: a ten-year daily series cannot separate Sharpe ratios that differ by less than about 0.3.
- Rejected orders: none in F3, B3 or F4 in any period. The panic-hedge versions have a few on the days the hedge switches on (B1: 16 in 2010–2019, 13 of them BIL purchases; B4: 20, mostly single long orders; B5: 8), which leave a position at its old size until the next rebalance. Their effect on the panic-hedge results is small next to the losses described in Section 2.
