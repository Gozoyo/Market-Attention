# How different from SPY: F3, F1 and the eleven-sector version

<!-- table: main -->
| Version | Period | Daily correlation with SPY | Beta | Tracking error | Sector gap | Stock gap | Annualised return minus SPY (pp) | Calendar years above SPY |
|---|---|---|---|---|---|---|---|---|
| F3 | 2010–2019 | 0.86 | 0.75 | 7.6% | 47.8% | 82.0% | +0.9 | 5 of 10 |
| F1 | 2010–2019 | 0.86 | 0.84 | 7.8% | 42.7% | 79.0% | +0.6 | 6 of 10 |
| Eleven sectors, 15 names | 2010–2019 | 0.90 | 0.82 | 6.5% | 9.4% | 81.8% | +0.1 | 5 of 10 |
| F3 | 2020–2026 | 0.78 | 0.62 | 12.5% | 39.7% | 72.0% | +6.1 | 6 of 7 |
| F1 | 2020–2026 | 0.75 | 0.62 | 13.5% | 45.6% | 66.4% | +3.6 | 4 of 7 |
| Eleven sectors, 15 names | 2020–2026 | 0.79 | 0.63 | 12.3% | 10.3% | 71.3% | −2.7 | 2 of 7 |

Notes.

- Sector gap = 0.5 × Σ |sector weight in the version − sector weight in SPY|, each month, averaged; stock gap = the same sum over all constituents. 0 = identical to the index, 100% = no overlap. Weights are shares of the stock book at the monthly rebalance.
- Beta and correlation: daily returns against SPY. Tracking error = annualised standard deviation of the daily return difference.
- Eleven sectors, 15 names = backtest label `S2n15` (same selection and sizing rules as F3, all eleven sectors).
- Source: 2010–2019 QuantConnect native backtests, project `R9 Sector` (40439778), run 2026-12-05 (noon batch), LEAN 2.5.0.0.18312, 2010-01-04 to 2019-12-31, one continuous backtest per version, USD 10 million, 10 bp per side. 2020–2026 QuantConnect native backtests, project `R9 Sector` (40439778), run 2026-12-05 (afternoon batch), LEAN 2.5.0.0.18312, 2020-01-02 to 2026-12-03, one continuous backtest per version, USD 10 million, 10 bp per side. `round9/tables/c_g_spy_like.csv`, `c_g_spy_gap.csv`, `c_f_holdings_summary.csv`.
