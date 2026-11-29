# Record: the Covid stress window before and after the start-up fix

Not a table of the paper. Kept so that the old and new figures stay side by side (window 2020-02-03 to 2020-07-31, 126 trading days).

| Strategy | Basis | First book | Period return | Sharpe | Max drawdown | Drawdown duration (months) | Daily volatility | Return > −15% | Backtest |
|---|---|---|---|---|---|---|---|---|---|
| SPY | buy and hold | 2020-02-03 | +2.5% | 0.32 | 33.7% | 5.4 | 2.80% | yes | — |
| F1 | fresh start, first book built once constituents are available (used in the paper) | 2020-02-04 | +6.5% | 0.71 | 15.6% | 5.4 | 1.24% | yes | `a091bf7e` |
| F1 | fresh start before the fix (superseded; kept as a record) | 2020-03-02 | +11.0% | 1.30 | 7.3% | 2.5 | 1.05% | yes | `8deee079` |
| F1 | same dates inside the continuous backtest started 2020-01-02 | held throughout | +10.3% | 1.06 | 14.8% | 4.7 | 1.25% | yes | `85cf4675` |
| F2 | fresh start, first book built once constituents are available (used in the paper) | 2020-02-04 | +1.5% | 0.24 | 12.2% | 5.4 | 0.84% | yes | `571dc1ca` |
| F2 | fresh start before the fix (superseded; kept as a record) | 2020-03-02 | +5.4% | 1.24 | 3.6% | 2.5 | 0.53% | yes | `bd4d2a46` |
| F2 | same dates inside the continuous backtest started 2020-01-02 | held throughout | +4.6% | 0.69 | 11.7% | 5.4 | 0.85% | yes | `cfba6d18` |

Notes.

- Before the fix the engine tried to build the book only on the first trading day of a month. On 2020-02-03 no constituent list was usable yet, so the first book was built on 2020-03-02 and the backtest held T-bills through the February sell-off. After the fix the book is built on 2020-02-04.
- The continuous rows restart equity at 1 on 2020-02-03 inside the backtest that began on 2020-01-02; they are shown for comparison only.
- Source: QuantConnect project 39995030; all figures computed from daily closing equity.
