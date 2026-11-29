# Table 16. The volatility cap in the 2020 episode: exposure day by day and the rebound after the low

**Panel A. F1 stock exposure at the close on the days the cap acted, January to June 2020.**

| Date | Action | Previous close | That day's close |
|---|---|---|---|
| 2020-01-29 | Reduce | 102.4% | 87.5% |
| 2020-02-24 | Reduce | 86.3% | 72.0% |
| 2020-02-25 | Reduce | 72.0% | 56.0% |
| 2020-03-02 | Monthly reset | 55.1% | 46.9% |
| 2020-03-05 | Reduce | 47.1% | 34.8% |
| 2020-03-13 | Reduce | 30.8% | 25.5% |
| 2020-04-01 | Monthly reset (lowest exposure of 2020) | 25.3% | 15.0% |
| 2020-04-17 | Restore | 17.4% | 26.1% |
| 2020-05-11 | Restore | 34.3% | 44.5% |
| 2020-05-22 | Restore | 44.9% | 56.6% |
| 2020-06-01 | Monthly reset | 56.6% | 64.9% |
| 2020-06-03 | Restore (first close above 80% after the low) | 65.0% | 83.3% |

**Panel B. Return over the 63 trading days after the low.**

| From | To (close) | F1 without the cap | F1 | SPY | F1 average stock exposure over the 63 days |
|---|---|---|---|---|---|
| SPY low, close of 23 March 2020 | 2020-06-22 | +47.5% | +12.4% | +39.9% | 41% |
| F1 low, close of 12 March 2020 | 2020-06-11 | +38.3% | +9.2% | +21.9% | 37% |

Notes.

- Panel A: stock exposure = value of stock holdings ÷ account equity at the close, as recorded each day by the F1 backtest (stored to 0.1 percentage point). Between actions the exposure drifts with prices; the cap acts when the target is more than 0.10 away from the exposure last set, and on the first trading day of each month.
- Panel B: returns from the close of the start day to the close 63 trading days later. The first row starts at the low of SPY; the second at the low of F1's own equity, which came seven trading days earlier. An earlier internal note (`round7/tables/r7_6_diag_tables.md`, D7) used the second basis with the uncapped basket backed out of F1's returns (37.9% and 9.2%); the figures here are from the backtests themselves.
- Source: QuantConnect native backtests. F1: project 39995030, label `F1c`, 2020–2026 backtest `85cf4675` (run 2026-11-27), daily file `round7/recession_switch/data/daily_fwd.csv.gz`. F1 without the cap: project 39984824, label `F1N`, backtest `f482020b` (run 2026-11-25), daily file `round7/data/r7_6/daily_nav.csv.gz`. SPY: QuantConnect daily adjusted closes over the same days.
