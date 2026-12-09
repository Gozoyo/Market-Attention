# Round 14: a regime switch on two axes, attention and fundamental support (tested extension, future route)

> 2026-12-09. Registered design: `protocol.md`, written before any Round 14 backtest, plus Amendment 1, written after the trial run. QuantConnect project `R14 Regime` (id 40725242); engine `code/main.py` (SHA-256 prefix 325ebd45d5ffb4c9) = the F5 engine plus the options `regime`, `rhedge`, `rsize` and `sup`. Run ids are in `results/runs.json` and the daily series are in `../final_f5/data/raw/r14_*.json`.
>
> **Team decision after this round:** the main strategy stays **F5** ("follow the market's attention: dollar-volume selection, HRP sizing, HAR volatility cap"). The protocol's rule would have adopted G2, but G2's in-sample advantage over F5 (+0.005 Sharpe) comes from a part that acted on only one day of the in-sample window (Section 3). The regime switch is reported as the strategy's **bear-market extension and future route**, together with Round 11's B3 and B4 short legs.

## 1. The idea

F5 asks one question: *where is the market's attention?* Round 14 adds a second question: **is that attention backed by fundamentals?**

| | Support intact | Support breaking |
|---|---|---|
| **Calm** (SPY above its 200-day average, or SPY's 21-day volatility at or below 15%) | follow the crowd: F3's dollar-volume weights | lean toward diversifiers: F5's √(dollar volume × HRP) weights |
| **Panic** (SPY below its 200-day average **and** 21-day volatility above 15%) | a scare: keep the long book, no hedge | a bust: keep the long book, short the 10 crowd names with the weakest fundamentals, sized to the long book's beta |

*Support breaking* means that more than half of the 100 most traded stocks report lower trailing-12-month net income than a year earlier (only quarters already filed count; at least 30 names are needed).

## 2. Results

Sharpe / maximum drawdown % / annual return %. The course in-sample window is 2015–2019; the team's granted in-sample window is 2010–2019.

| Version | Rule | 2015–19 | 2010–19 | 2000–09 (top 500) | 2020–26 |
|---|---|---|---|---|---|
| F3 | reference | 0.959 / 17.1 / 13.2 | 1.073 / 17.1 / 14.4 | 0.102 / 48.5 / 0.8 | 1.069 / 20.2 / 20.4 |
| **F5** | **main line** | **0.971 / 13.6 / 11.9** | **1.122 / 13.6 / 13.4** | **0.112 / 39.9 / 1.1** | **0.934 / 19.5 / 15.7** |
| G1 | four states, F5 cap | 0.900 / 15.8 / 11.9 | 1.042 / 15.8 / 13.4 | 0.214 / 35.1 / 2.5 | 1.039 / 19.0 / 17.9 |
| G1q | G1, latest quarter instead of TTM (Amendment 1) | 0.808 / 15.8 / 10.5 | 1.015 / 15.8 / 12.9 | 0.049 / 38.1 / 0.2 | 1.026 / 19.0 / 17.7 |
| G2 | G1 with F3's cap | 0.976 / 16.6 / 13.4 | 1.077 / 16.6 / 14.3 | 0.145 / 42.0 / 1.5 | 1.055 / 20.5 / 19.9 |
| G3 | only the hedge switches (F3 weights always) | 0.875 / 15.8 / 11.6 | 1.038 / 15.8 / 13.4 | 0.255 / 35.1 / 3.0 | 1.065 / 19.0 / 18.5 |
| G4 | bust hedge = SPY instead of junk | 0.899 / 15.8 / 11.9 | 1.041 / 15.8 / 13.4 | 0.139 / 40.8 / 1.4 | 1.028 / 19.0 / 17.7 |
| G5 | F5 + junk hedge in every panic (no support axis) | 0.811 / 14.7 / 9.5 | 0.919 / 14.7 / 10.1 | 0.265 / 24.2 / 3.1 | 0.827 / 20.6 / 13.7 |
| SPY | benchmark | 0.817 / 19.3 / 11.6 | 0.902 / 19.3 / 13.5 | 0.042 / 55.2 / −1.0 | 0.632 / 33.7 / 14.4 |

G2 in the course windows (return %, Sharpe, MDD %): OOS A 40.2, 3.95, 6.7; OOS B −14.2, −2.01, 14.6; OOS C 14.4, 1.44, 6.9; Covid +0.5, 0.11, 15.2; Liberation Day +3.1, 0.21, 12.6. These are almost the same as F3's, because the hedge was never on in these windows.

**Applying the registered rule (protocol Section 4).**
1. Eligible (2000–09 MDD ≤ 48.5% and 2010–19 Sharpe ≥ 0.973): G1, G1q, G2, G3 and G4. G5 fails (2010–19 Sharpe 0.919).
2. Highest 2015–19 Sharpe: **G2, 0.976**.
3. G2 ≥ 0.921, so the rule says "adopt". Paired block bootstrap, G2 − F5: 2010–19 −0.045 (95% interval −0.21 to +0.13); 2000–09 +0.03 (−0.25 to +0.34); 2020–26 +0.12 (−0.13 to +0.37). None of these differences is distinguishable from zero.

## 3. What the states did, and why F5 stays the main line

| Period | Months with support breaking | Days in panic | Days hedged (panic and breaking) |
|---|---|---|---|
| 2000–2009 | 18 of 120: Nov 2001 to Aug 2002, May to Dec 2009 | 36.5% | 7.1% |
| 2010–2019 | 6 of 120: Jan to Apr 2010, May to Jun 2016 | 12.6% | **0.0%** |
| 2020–2026 | 16 of 84: Jun 2020 to May 2021, Mar to Jul 2023 | 18.6% | 0.2% |

- **The in-sample window cannot judge the idea.** From 2010 to 2019 the bust hedge was on for a single day (28 June 2016, after the Brexit vote; 1 of 2,516 sessions). The 2011, 2015–16 and 2018 sell-offs were *panics with intact support*, which are exactly the V-shaped corrections the design says not to hedge. G2's in-sample result is therefore F3's result with a different label: the regime switch is *correct* in-sample, because it stays out of the way, but it is *untested*.
- **It worked once, for the reason it was built for.** In 2001–02 the crowd's earnings fell, the support axis turned in November 2001, and G2 returned **+3.2% in 2002** against F3's −15.8% and SPY's −22.0%.
- **It was late once, for a reason we knew in advance.** In 2008 earnings are filed one to three months late and a trailing-12-month sum turns about two quarters after the newest quarter. The share of the crowd with falling TTM income stayed at 26–39% until **May 2009**, after the market's low, so the hedge never acted in 2008. The quarterly measure (G1q, Amendment 1) did not fix this and was worse overall.
- **One bust and one miss are not a sample.** The data period 2010–2026 is dominated by V-shaped recoveries (2011, 2015–16, 2018, 2020, 2022–23, 2025). A rule that only helps in a slow, earnings-led bear market cannot be validated on it, and we cannot yet say how to judge it. We therefore keep it out of the main strategy and present it as the future route (Section 4).

## 4. The future route: the opposite of the main strategy

F5 is long the crowd's attention when fundamentals support it. The opposite position is **short attention without support**: the most traded names with the weakest gross profitability and accruals. Three ways to use it have been tested:

| Version | When the short is on | 2010–19 | 2000–09 | Reading |
|---|---|---|---|---|
| B3 (Round 11) | always, 30% of the book | Sharpe 1.063, MDD 15.7% | −0.086, 49.9% | costs return in bull markets; worse in 2000–02, when the junk names were the crowd's darlings |
| B4 (Round 11) | in every panic, beta-sized | 0.872, 17.4% | 0.310, 32.2% | 2008: +4.5% vs F3 −22.8%; loses in every V-shaped correction |
| G2 (Round 14) | panic **and** support breaking | 1.077, 16.6% | 0.145, 42.0% | right in 2002, too late in 2008, idle in 2010–19 |

**Perhaps this works well in a bear market.** We are not using it because the data period is dominated by V-shaped recoveries, in which a short leg pays for insurance that is never claimed, and because with one bust and one miss we are not yet sure how to judge it. A faster, still fundamental support signal (for example analyst earnings revisions, which lead filed earnings) is the natural next step.
