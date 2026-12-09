# Round 14 protocol: one story, two axes, four states

> Written 2026-12-09, after Round 13 and before any Round 14 backtest. Base version: F5 (Round 13). QuantConnect project `R14 Regime`. Team priorities for this round, in order: (1) a clear narrative with a reason for every rule, (2) in-sample results (course in-sample window 2015-01-01 to 2019-12-31), (3) out-of-sample results, which may be somewhat lower.

## 1. The story

The whole strategy asks one question: **is the crowd's attention backed by fundamentals?**

- **Attention axis (prices, daily).** Is the crowd calm or panicking? *Panic* = SPY below its 200-day average **and** SPY's 21-day volatility above 15% (unchanged since Round 11; 200 days ≈ the market's long trend, 15% ≈ its long-run volatility).
- **Support axis (fundamentals, monthly).** Is the crowd's support intact or breaking? *Support breaking* = **more than half** of the crowd (the 100 most traded stocks) report lower trailing-12-month net income than a year earlier. Trailing-12-month net income = the sum of the last four reported quarters, compared with the sum of the four quarters before; only quarters already filed at the signal time count. At least 30 crowd names must have eight usable quarters; otherwise the previous month's state is kept. Half is the natural line: it is the point at which an "earnings recession" is the majority experience of the stocks the crowd is trading.

| | Support intact | Support breaking |
|---|---|---|
| **Calm** | **Follow the crowd.** F3's dollar-volume weights. | **The crowd is still there, the ground is moving.** F5's √(dollar volume × HRP) weights: lean toward names that diversify. |
| **Panic** | **A scare, not a bust.** Keep the long book, no hedge: a panic without an earnings decline has usually been a V-shaped correction (2011, 2015, 2018, 2020's first weeks). | **A bust.** Keep the long book and short the crowd names with the weakest fundamental support (Round 11's junk basket: 10 most traded names outside financials and real estate with the lowest within-sector rank of gross profitability and low accruals), sized to offset the long book's market beta. |

Every version below keeps F5's cautious volatility cap (min(1, 15% / max(HAR forecast, last-21-day volatility))) unless stated.

**Why these choices (written before the runs):**
- Sizing depends on the support axis only (monthly, like the book): what we hold is a fundamental decision.
- The hedge depends on both axes (daily): Round 11 showed that hedging every panic loses in V-shaped corrections (2010–19) and wins in busts (2001–02, 2008); Round 12 showed that waiting longer does not separate them. The support axis is the only information in this strategy that can tell a scare from a bust *for a reason*: busts come with falling earnings.
- Known risk: earnings are reported with a lag of one to three months, so the support axis is late at the start of a bust (2008 earnings fell from late 2007; 2001's from early 2001). This is accepted; it is the honest price of using fundamentals.

## 2. Versions

| Label | Rules | Question |
|---|---|---|
| F3 | reference (existing runs) | |
| F5 | reference (existing runs, Round 13) | |
| **G1** | four states as above | the full design |
| G2 | G1 with F3's volatility cap (`cap=on`) | does the HAR part help inside the regime design? |
| G3 | G1 but F3 weights in every state (only the hedge switches) | does the sizing switch help? |
| G4 | G1 but the bust hedge shorts SPY × beta instead of the junk basket | does shorting *unsupported* names matter, or is any hedge enough? |
| G5 | F5 weights always + junk hedge in **every** panic (no support axis) | does the support axis matter? |

## 3. Runs

Every version on: the course in-sample window (2015-01-01 to 2019-12-31), 2010–2019, 2000–2009 (top 500 by dollar volume, as in Rounds 11–13), 2020-01-01 to 2026-12-03, and the five course out-of-sample/stress windows (OOS A 2024 H1, OOS B 2022-04 to 2022-10, OOS C 2026-05 to 2026-11, Covid 2020-02 to 2020-08, Liberation Day 2025 H1), each from cash. One short trial run first to check the code paths and the indicator; its returns are not used.

## 4. Choice (fixed now)

1. **Eligible:** a version whose 2000–2009 maximum drawdown is not larger than F3's (48.5%) and whose 2010–2019 Sharpe ratio is at least F3's minus 0.10 (≥ 0.973).
2. **Pick:** the eligible G version with the highest Sharpe ratio in the course in-sample window; within 0.03, the lower in-sample maximum drawdown.
3. **Adopt** the pick as the Round 14 strategy (F6) if its in-sample Sharpe is at least F5's minus 0.05 (≥ 0.921), the team's "not much worse" rule; otherwise F5 stays and Round 14 is reported as a tested extension.
4. Out-of-sample windows and 2020–2026 are reported for every version and do not change the choice.

Also reported, for the narrative: the share of days in each of the four states per period, the dates when the support axis switched, and the bootstrap Sharpe difference (pick − F3, pick − F5) on each long period.

## Amendment 1 (written after the trial run, before any screening run)

**Trial T14** (G1 rules, top-500 universe, 2007-06-01 to 2009-06-30; QuantConnect id in `attempts.md`) ran without errors or rejected orders, and the indicator was computed for 90–96 crowd names every month. It also showed the lag that Section 1 warned about, more strongly than expected: the share of the crowd with falling trailing-12-month net income was 26–39% from June 2007 to April 2009 and first passed one half in **May 2009**, after the market's low. With the registered rule, the bust hedge could not have been on in 2008.

**Added version G1q** (G1 with `sup=q`): the support measure compares the **latest filed quarter's** net income with the same quarter one year earlier (five consecutive filed quarters needed), instead of trailing twelve months. Reason: a trailing-12-month sum still contains three older quarters, so it turns about two quarters after the newest quarter does; "the latest report is worse than a year ago" is also the plainer way to say "support is breaking". Same threshold (one half), same minimum (30 names), no other change.

Because this version was added after seeing the indicator in 2007–09, its 2000–2009 result is not a clean test; this is stated wherever it is reported. G2–G4 keep the registered trailing-12-month measure, so they remain clean comparisons with G1. G1q is eligible under Section 4 like the others.

**Run order:** all versions on the in-sample window, 2010–2019, 2000–2009 and 2020–2026 first; then the course out-of-sample windows for the picked version, G1 and G1q.
