# F3 at three levels of trading cost, 2010–2019

<!-- table: main -->
| Version | Cost per side | Annualised return | Sharpe | Max drawdown | Change in annualised return (pp) | Fees paid in ten years (USD million) | Fees per year (% of equity) | Stock trades per year (× equity) | Final account value (USD million) |
|---|---|---|---|---|---|---|---|---|---|
| F3 | 10 bp (base case) | 14.37% | 1.07 | 17.05% | — | 0.79 | 0.39% | 2.61× | 38.21 |
| F3 | 20 bp | 13.92% | 1.04 | 17.20% | −0.45 | 1.54 | 0.79% | 2.61× | 36.74 |
| F3 | 30 bp | 13.47% | 1.01 | 17.36% | −0.90 | 2.25 | 1.18% | 2.61× | 35.33 |
| F1 | 10 bp | 14.06% | 0.96 | 18.89% | — | 0.93 | 0.49% | 2.80× | 37.19 |
| SPY | none | 13.46% | 0.90 | 19.35% | — | — | — | — | — |

**What is traded at 10 bp: F3 and F1**

<!-- table: traded -->
| Version | Stocks (USD million) | BIL (USD million) | All orders (USD million) | Fees paid (USD million) | Average stock exposure |
|---|---|---|---|---|---|
| F3 | 523 | 264 | 788 | 0.79 | 92.2% |
| F1 | 532 | 398 | 930 | 0.93 | 85.4% |

**The two halves of the period (annualised return / Sharpe ratio / maximum drawdown)**

<!-- table: halves -->
| Version | 2010–2014 | 2015–2019 |
|---|---|---|
| F3, 10 bp | 15.17% / 1.17 / 11.44% | 13.57% / 0.98 / 17.05% |
| F3, 20 bp | 14.75% / 1.14 / 11.45% | 13.10% / 0.95 / 17.20% |
| F3, 30 bp | 14.32% / 1.11 / 11.66% | 12.63% / 0.91 / 17.36% |
| F1, 10 bp | 12.11% / 0.87 / 16.38% | 16.04% / 1.04 / 18.89% |

Notes.

- One continuous backtest per row, 2010-01-04 to 2019-12-31, USD 10 million. Everything except the cost per trade is unchanged. The cost is charged on the traded value of every order, orders in BIL included.
- Returns and drawdowns are printed with two decimals here, because 10 bp of cost moves the annualised return by less than half a point.
- Change in annualised return: against the 10 bp case, in percentage points. Fees per year: total fees ÷ average account equity ÷ years. Stock trades per year: value of all stock orders, buys and sells together, ÷ average account equity ÷ years (BIL orders not counted).
- SPY is held without any cost.
- Panel `traded`: value traded over the ten years, USD million. BIL is traded when money moves between stocks and Treasury bills.
- For Section 7.2 (capacity was not measured for F3): in the 204 monthly books of the two continuous F3 backtests, utilities holds 1 name in every month and consumer defensive between 1 and 3. The Round 8 capacity figures quoted there are those of F1 (`tables/round8_carried/T14_capacity.md`).
- Source: QuantConnect native backtests, project `R9 Sector` (40439778), run 2026-12-05, LEAN 2.5.0.0.18312; labels `S3n15g` (F3, 10 bp), `F3c20`, `F3c30`, `F1c4`; `round9/tables/f3_c_costs.csv`.
