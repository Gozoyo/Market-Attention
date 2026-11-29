# Table 1. Scorecard on the six course windows: SPY, F1 and F2

**Panel A. Summary: period return / Sharpe ratio / maximum drawdown.**

| Strategy | In-sample<br>2015-01-01 to 2020-01-01 | OOS A<br>2024-01-01 to 2024-07-01 | OOS B<br>2022-04-01 to 2022-10-01 | OOS C<br>2026-05-01 to 2026-11-01 | Covid stress<br>2020-02-01 to 2020-08-01 | Liberation Day stress<br>2025-01-01 to 2025-07-01 | Guidelines met (of 16) | Stress tests passed |
|---|---|---|---|---|---|---|---|---|
| SPY | +72.9% / 0.83 / 19.3% | +15.5% / 2.29 / 5.4% | −20.2% / −1.72 / 21.1% | +5.7% / 0.66 / 4.5% | +2.5% / 0.32 / 33.7% | +6.0% / 0.43 / 18.8% | 10 | 2 of 2 |
| F1 | +118.0% / 1.09 / 19.0% | +23.8% / 2.37 / 9.3% | −12.1% / −1.72 / 13.0% | +10.6% / 1.05 / 7.9% | +6.5% / 0.71 / 15.6% | +3.8% / 0.28 / 13.2% | 9 | 2 of 2 |
| F2 | +104.3% / 1.23 / 14.1% | +23.8% / 2.37 / 9.3% | −5.9% / −1.73 / 6.3% | +10.6% / 1.05 / 7.9% | +1.5% / 0.24 / 12.2% | −0.2% / −0.26 / 11.0% | 10 | 2 of 2 |

**Panel B. Detail by window.** The four guidelines apply to the in-sample and the three out-of-sample windows; the stress windows are judged on the period return only.

| Window | Strategy | Period return | Annualised return | Sharpe | Max drawdown | Drawdown duration (months) | Daily volatility | Excess return vs SPY | Max DD < 10% | Duration < 4 months | Sharpe ≥ 0.6 | Daily vol < 1% | Return > −15% (stress) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| In-sample | SPY | +72.9% | +11.6% | 0.83 | 19.3% | 8.9 | 0.85% | — | no | no | yes | yes | — |
| In-sample | F1 | +118.0% | +16.9% | 1.09 | 19.0% | 14.0 | 0.92% | +45.1 pp | no | no | yes | yes | — |
| In-sample | F2 | +104.3% | +15.4% | 1.23 | 14.1% | 14.5 | 0.73% | +31.5 pp | no | no | yes | yes | — |
| OOS A | SPY | +15.5% | +33.6% | 2.29 | 5.4% | 1.5 | 0.67% | — | yes | yes | yes | yes | — |
| OOS A | F1 | +23.8% | +53.8% | 2.37 | 9.3% | 2.6 | 1.04% | +8.3 pp | yes | yes | yes | no | — |
| OOS A | F2 | +23.8% | +53.8% | 2.37 | 9.3% | 2.6 | 1.04% | +8.3 pp | yes | yes | yes | no | — |
| OOS B | SPY | −20.2% | −36.4% | −1.72 | 21.1% | 5.9 | 1.58% | — | no | no | no | no | — |
| OOS B | F1 | −12.1% | −22.8% | −1.72 | 13.0% | 5.9 | 0.95% | +8.1 pp | no | no | no | yes | — |
| OOS B | F2 | −5.9% | −11.5% | −1.73 | 6.3% | 5.9 | 0.47% | +14.3 pp | yes | no | no | yes | — |
| OOS C | SPY | +5.7% | +11.6% | 0.66 | 4.5% | 2.0 | 0.77% | — | yes | yes | yes | yes | — |
| OOS C | F1 | +10.6% | +22.2% | 1.05 | 7.9% | 2.4 | 1.07% | +5.0 pp | yes | yes | yes | no | — |
| OOS C | F2 | +10.6% | +22.2% | 1.05 | 7.9% | 2.4 | 1.07% | +5.0 pp | yes | yes | yes | no | — |
| Covid stress | SPY | +2.5% | +5.1% | 0.32 | 33.7% | 5.4 | 2.80% | — | — | — | — | — | yes |
| Covid stress | F1 | +6.5% | +13.4% | 0.71 | 15.6% | 5.4 | 1.24% | +4.0 pp | — | — | — | — | yes |
| Covid stress | F2 | +1.5% | +3.0% | 0.24 | 12.2% | 5.4 | 0.84% | −1.1 pp | — | — | — | — | yes |
| Liberation Day stress | SPY | +6.0% | +12.7% | 0.43 | 18.8% | 4.1 | 1.61% | — | — | — | — | — | yes |
| Liberation Day stress | F1 | +3.8% | +7.9% | 0.28 | 13.2% | 4.2 | 1.10% | −2.2 pp | — | — | — | — | yes |
| Liberation Day stress | F2 | −0.2% | −0.4% | −0.26 | 11.0% | 4.4 | 0.87% | −6.2 pp | — | — | — | — | yes |

Notes.

- Each window is a separate QuantConnect backtest that starts with USD 10 million on the first day of the window; the same parameters are used in all six windows. Trading days: In-sample 2015-01-02 to 2019-12-31 (1258 days); OOS A 2024-01-02 to 2024-07-01 (125 days); OOS B 2022-04-01 to 2022-09-30 (126 days); OOS C 2026-05-01 to 2026-10-30 (127 days); Covid stress 2020-02-03 to 2020-07-31 (126 days); Liberation Day stress 2025-01-02 to 2025-07-01 (123 days).
- Course guidelines (not hard limits): maximum drawdown < 10%, drawdown duration < 4 months, Sharpe ≥ 0.6 and daily P&L volatility < 1% in the in-sample and OOS A / B / C windows (4 × 4 = 16 items); period return > −15% in the two stress windows.
- Definitions. All figures are computed from the daily closing equity of the backtests. Period return = total return over the window; annualised return = (1 + period return)^(252 / trading days) − 1; Sharpe = annualised mean over standard deviation of daily returns in excess of the daily return of BIL (SPDR 1–3 Month T-Bill ETF; zero before its first trading day, 2007-05-30); maximum drawdown is measured from the running peak of daily equity, the starting value included; drawdown duration = longest run of consecutive trading days below the previous peak, divided by 21; daily volatility = standard deviation of daily returns.
- Excess return vs SPY = difference in period return, in percentage points.
- F2 is identical to F1 in OOS A and OOS C because the credit-spread switch was off on every day of those windows; it was on throughout OOS B.
- SPY = buy-and-hold of the SPDR S&P 500 ETF from QuantConnect daily adjusted closes over the same trading days; it is a benchmark series, not a backtest.
- First book: In-sample 2015-01-02; OOS A 2024-01-02; OOS B 2022-04-01; OOS C 2026-05-01; Covid stress 2020-02-04; Liberation Day stress 2025-01-02. In the Covid window the book is built on the second trading day: the S&P 500 constituent list dated 2020-02-03 becomes usable on the next trading day, so the engine builds on 2020-02-04 from the signal of the 2020-01-31 close. F2 holds the same book as F1 until the switch takes effect on 2020-03-02.
- Source: QuantConnect native backtests, project 39995030, run on 2026-11-29 (LEAN 2.5.0.0.18290) with the engine that builds the first book as soon as a constituent list is available; backtest ids, first 8 characters. F1 (backtest label `F1x`): 2015–19 `d860a133`, OOS A `38214469`, OOS B `00aa62e2`, OOS C `45d54cae`, Covid `a091bf7e`, Liberation Day `37866cad`. F2 (backtest label `F2x`): 2015–19 `70e22c91`, OOS A `cf06f9aa`, OOS B `b2beff06`, OOS C `b698db94`, Covid `571dc1ca`, Liberation Day `4d4a4ef0`. In the five windows other than Covid these runs are identical, day by day, to the earlier runs of 2026-11-27 / 28 at the stored precision (daily returns to 0.001%).
