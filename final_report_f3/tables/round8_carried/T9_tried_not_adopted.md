# Table 9. Versions tried and not adopted

**Panel A. Versions run as native backtests.**

| Version | What it changes | Full period: annualised return | Sharpe | Max drawdown | 2015–2026: annualised return | Sharpe | Max drawdown | Full-period Sharpe minus F1 | minus F2 | Basis |
|---|---|---|---|---|---|---|---|---|---|---|
| F1 | Reference: dollar volume + quality, 15% volatility cap | 9.8% | 0.62 | 51.3% | 18.1% | 1.02 | 22.8% | — | −0.03 | native |
| F2 | Reference: F1 + credit-spread switch with halving | 8.7% | 0.64 | 36.9% | 15.6% | 1.03 | 18.8% | +0.03 | — | native |
| TTM fundamentals | Quality measured on the trailing four quarters instead of the latest annual report | 9.3% | 0.59 | 51.1% | 17.3% | 0.98 | 23.3% | −0.03 | −0.05 | native |
| Quality only | Dollar volume removed from the composite score (it still defines the 50-stock pool) | 10.3% | 0.66 | 45.1% | 16.7% | 0.95 | 21.5% | +0.05 | +0.02 | native |
| Sector cap 40% | At most 40% of the names (6 of 15) from one sector | 9.7% | 0.62 | 50.4% | 17.9% | 1.01 | 23.5% | 0.00 | −0.02 | native |
| F1 with trend-line protection (V2-2M) | Total exposure capped at 50% when SPY is in a confirmed downtrend, and any holding in a confirmed downtrend is sold until the next monthly rebalance | 6.4% | 0.55 | 23.9% | 10.7% | 0.78 | 17.3% | −0.06 | −0.09 | native |
| Stock-level trend-line portfolio (v1.5) | Each candidate is bought and sold on its own trend line (rulebook v1.5) | 3.5% | 0.30 | 38.0% | 8.3% | 0.67 | 17.9% | −0.32 | −0.34 | native |
| Unemployment switch + trend exit | Unemployment switch (rate above its 12-month average); while on, holdings in a confirmed downtrend are sold | 9.6% | 0.66 | 40.1% | 15.7% | 0.92 | 22.8% | +0.04 | +0.01 | native |
| Sahm-rule switch + trend exit | Sahm-rule switch (real-time Sahm indicator ≥ 0.50); while on, holdings in a confirmed downtrend are sold | 9.7% | 0.64 | 44.4% | 16.8% | 0.96 | 22.8% | +0.02 | 0.00 | native |
| Quality only + halving | Quality-only selection, plus the credit-spread switch with halving | 8.9% | 0.68 | 32.5% | 14.0% | 0.95 | 16.8% | +0.06 | +0.03 | native |
| Switch to quality while on (SQ) | The credit-spread switch changes the score instead of the exposure: quality only while on | 10.3% | 0.65 | 48.1% | 18.6% | 1.05 | 24.8% | +0.03 | +0.01 | native |
| SQ + halving (SQH) | Quality-only score while the switch is on, plus halving | 9.1% | 0.68 | 35.1% | 16.1% | 1.07 | 20.6% | +0.06 | +0.03 | native |
| 7.5% volatility cap while on | While the switch is on, the volatility cap is lowered from 15% to 7.5% instead of halving | 8.6% | 0.63 | 35.5% | 15.2% | 1.00 | 18.9% | +0.02 | −0.01 | native |

**Panel B. Dynamic-exposure rules: simulated locally, not native backtests.** Lowest to highest value across the rules in each row.

| Rules | Full period: annualised return | Sharpe | Max drawdown | Sharpe minus F2 | Distinguishable from F2 | 2015–2026: annualised return | Sharpe | Max drawdown | Sharpe minus F2 | Distinguishable from F2 |
|---|---|---|---|---|---|---|---|---|---|---|
| Multiplier rules (29) | 6.7% to 9.9% | 0.50 to 0.67 | 27.2% to 45.6% | −0.15 to +0.03 | 0 higher, 2 lower | 12.9% to 17.8% | 0.86 to 1.04 | 16.8% to 22.8% | −0.17 to 0.00 | 0 higher, 2 lower |
| Volatility-target rules (9) | 5.8% to 10.2% | 0.59 to 0.68 | 24.9% to 44.5% | −0.06 to +0.03 | 0 higher, 0 lower | 10.4% to 17.6% | 0.85 to 1.02 | 10.6% to 22.7% | −0.18 to −0.01 | 0 higher, 1 lower |
| All 38 rules | 5.8% to 10.2% | 0.50 to 0.68 | 24.9% to 45.6% | −0.15 to +0.03 | 0 higher, 2 lower | 10.4% to 17.8% | 0.85 to 1.04 | 10.6% to 22.8% | −0.18 to 0.00 | 0 higher, 3 lower |

Notes.

- Panel A: every row is a set of four QuantConnect native backtests (2000–09, 2009–14, 2015–19, 2020–26) linked as in Table 2; the 2015–2026 columns link the last two. Sharpe differences are point estimates. These versions are compared on the long periods only; no course-window figures are given for them (several were not re-run on the Covid window after the start-up fix).
- Trend line = the long-short line built from fast and slow moving averages; "confirmed downtrend" is its down state. For the two trend-line versions orders are placed at the next open on the previous close's state.
- Panel B: 38 market-level rules that vary exposure with the credit spread, the SPY trend line, other market signals or a rolling fit (36 from the dynamic-exposure study and two later rules, E1 and E2). They were simulated locally by applying exposure multipliers to the native F1 daily returns (rules that act on the volatility target use the basket volatility exported from the F1 backtests); they were not run as QuantConnect backtests. Each row gives the range across its rules; one line per rule is in `T9_local_dynamic_exposure.csv`.
- "Distinguishable from F2" counts the rules whose 95% interval for the Sharpe difference against native F2 excludes zero (paired circular block bootstrap of daily excess returns, 21-day blocks, 5000 draws). No rule is distinguishably higher than F2 in either period; full period: 9 rules have a higher point estimate and 2 are distinguishably lower (O1, O3); 2015–2026: 1 higher point estimate, 3 distinguishably lower (G1, L9, O1).
- Definitions. All figures are computed from the daily closing equity of the backtests. Period return = total return over the window; annualised return = (1 + period return)^(252 / trading days) − 1; Sharpe = annualised mean over standard deviation of daily returns in excess of the daily return of BIL (SPDR 1–3 Month T-Bill ETF; zero before its first trading day, 2007-05-30); maximum drawdown is measured from the running peak of daily equity, the starting value included; drawdown duration = longest run of consecutive trading days below the previous peak, divided by 21; daily volatility = standard deviation of daily returns.
- Source (Panel A): QuantConnect native backtests; backtest ids, first 8 characters, in the order 2000–09, 2009–14, 2015–19, 2020–26. B40 (project 39984824): `92ab9dee`, `44e2d98f`, `40db846f`, `87493212`. CR12H (project 39995030): `f20bab1c`, `af47ddc1`, `cfb02c4f`, `cfba6d18`. CR12V (project 39995030): `c0fc10d2`, `998f86cc`, `31043d6d`, `24fc7a09`. F1c (project 39995030): `5ef5b941`, `06e06762`, `06ed3576`, `85cf4675`. P4-I17half (fill A) (project 39549449): `60aecd68`, `2aee3bff`, `a26e5505`, `b86bc395`. QA (project 39995030): `6b2afe5f`, `05088613`, `dcabe4e5`, `30e6f420`. QAH (project 39995030): `13f7a39f`, `0d77049a`, `43908d3c`, `67c15ac8`. SAHML (project 39995030): `69fa7624`, `2461f41c`, `f415c2d1`, `8b4d8ec8`. SQ (project 39995030): `a83a33d0`, `aa257a0e`, `e817249a`, `aeb95fed`. SQH (project 39995030): `b78e4237`, `55c83f4e`, `418d77db`, `132ef6a0`. TTM (project 39994735): `94167750`, `44bb982a`, `a3a26b53`, `4119373b`. U12L (project 39995030): `712ea32e`, `37bf7e06`, `26b8edcc`, `eece22d3`. V2-2M (fill A) (project 39944083): `cc252eb9`, `7b4171a6`, `35f5d871`, `41f9126c`.
