# Table 14. Capacity: monthly rebalancing orders as a share of the stock's dollar volume on the day

| Period | Orders | Median | 90th percentile | 99th percentile | Largest | Account size at which the largest order is 1% of the day's dollar volume (USD million) | Same for the 99th-percentile order (USD million) |
|---|---|---|---|---|---|---|---|
| 2000–2009 | 1750 | 0.0024% | 0.0119% | 0.089% | 0.197% | 51 | 112 |
| Aug 2009–2014 | 902 | 0.0022% | 0.0081% | 0.050% | 0.104% | 96 | 199 |
| 2015–2019 | 869 | 0.0017% | 0.0068% | 0.066% | 0.096% | 104 | 152 |
| 2020–Oct 2026 | 1069 | 0.0004% | 0.0021% | 0.032% | 0.051% | 195 | 315 |

Notes.

- Order value = |new weight − old weight| × stock exposure on the day × USD 10 million; dollar volume = closing price × volume on the fill day. Stock orders on monthly rebalancing days only; orders in the T-bill ETF and mid-month orders from the volatility cap are not included.
- Proportional scaling. No market-impact model; orders are market-on-close and the closing auction is only part of the day's volume.
- Source: monthly holdings and daily volumes from the QuantConnect measurement job in project 40066411, backtest `f9a88607` (2026-11-27), F1 rules.
