# Table 15. Do recent price moves or the trend-line state predict returns? In-sample period, 2015–2019

| Measure | Value | Test |
|---|---|---|
| Probability that a pool stock rises tomorrow, all stock-days (62,834) | 52.0% |  |
| Same, after a day on which it rose (32,682) | 50.8% | difference −1.3 pp, t = −3.2 |
| Return over the next 20 days relative to the pool average: up-trend state minus down-trend state | −0.09 pp | t = −0.4 |
| Standard deviation of the next-20-day return: up-trend / down-trend state | 6.6% / 7.7% | t = 3.3 |

Notes.

- Sample: every stock in the monthly top-50 dollar-volume pool (291 stocks over the period), daily data, 2015–2019. The measurement was specified before it was run and places no orders.
- Trend-line state: up, sideways or down, from the fast and slow moving-average lines used by the trend-line system we tested and dropped.
- Source: QuantConnect measurement job, project 39938649, backtest `2aee555a` (2026-11-24). Full results: `round7/7.5A_动量体检.md` and `round7/tables/r7_5a_tables.md`.
