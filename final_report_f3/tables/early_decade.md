# F3, F1 and SPY on 2000–2009, with and without the credit-spread switch (reference decade before the design period)

**The decade and its two declines**

<!-- table: main -->
| Version | Total return | Annualised return | Sharpe | Max drawdown | Average stock exposure | 1 Mar 2000 to 31 Oct 2002 | 1 Oct 2007 to 31 Mar 2009 |
|---|---|---|---|---|---|---|---|
| SPY | −9.6% | −1.01% | 0.04 | 55.2% | 100% | −32.9% | −46.0% |
| F1 | +2.5% | 0.25% | 0.06 | 51.3% | 65.0% | −44.3% | −15.3% |
| F1 + switch (F2) | +21.5% | 1.97% | 0.19 | 36.9% | 53.9% | −30.5% | −6.3% |
| F3 | +8.8% | 0.85% | 0.10 | 48.5% | 70.8% | −41.4% | −19.1% |
| F3 + switch | +30.5% | 2.70% | 0.25 | 34.7% | 57.9% | −28.3% | −8.3% |

**Returns compounded over the days with the switch on and over the days with it off**

<!-- table: when_on -->
| Days counted | Trading days | F3 | F3 + switch | SPY |
|---|---|---|---|---|
| 2000–2009, days with the switch on | 1,189 | −27.0% | −12.2% | −46.9% |
| 2000–2009, days with the switch off | 1,326 | +49.0% | +48.6% | +70.0% |

**Calendar years, and the technology share of the F3 sector budget**

<!-- table: yearly -->
| Year | SPY | F1 | F3 | F3 + switch | Switch − no switch (pp) | Switch on | Average stock exposure, F3 | Technology share of the F3 sector budget | Technology slots (of 15) |
|---|---|---|---|---|---|---|---|---|---|
| 2000 | −9.0% | −25.1% | −21.7% | −11.6% | +10.1 | 9 of 12 | 40% | 76.9% | 11.0 |
| 2001 | −12.0% | −17.8% | −14.3% | −8.1% | +6.2 | 10 of 12 | 38% | 70.1% | 10.1 |
| 2002 | −22.0% | −14.2% | −15.8% | −14.2% | +1.6 | 8 of 12 | 46% | 57.4% | 8.3 |
| 2003 | +28.1% | +28.0% | +27.5% | +27.1% | −0.4 | 1 of 12 | 74% | 52.1% | 7.8 |
| 2004 | +11.0% | −4.9% | −2.5% | −2.5% | 0.0 | 0 of 12 | 95% | 53.9% | 8.0 |
| 2005 | +4.7% | +3.6% | +6.4% | +3.7% | −2.7 | 3 of 12 | 98% | 49.1% | 7.3 |
| 2006 | +15.7% | +14.3% | +14.0% | +14.3% | +0.3 | 2 of 12 | 96% | 46.9% | 6.9 |
| 2007 | +5.4% | +29.6% | +26.8% | +14.2% | −12.6 | 7 of 12 | 86% | 47.3% | 7.1 |
| 2008 | −36.8% | −22.7% | −22.8% | −11.2% | +11.7 | 12 of 12 | 54% | 49.4% | 7.2 |
| 2009 | +26.2% | +34.2% | +30.6% | +25.7% | −4.9 | 5 of 12 | 79% | 43.1% | 6.5 |

Notes.

- 2000–2009 lies before the design period (2010–2019). It was run on 5 December 2026 with the rules unchanged, as a reference; no version was chosen on it. The decade has 2,515 trading days, from 3 January 2000 to 31 December 2009.
- Universe: before 2010 the platform has no S&P 500 constituent list. In this decade the universe is the 500 most traded stocks of each day (price above USD 5, with fundamental data), the substitute our Round 8 report used for its long-history run. These results cannot be chained with those of 2010 onward. Sector labels are today's Morningstar classification; each year 27 to 30 of the 500 stocks had no label and could not enter any F3 sector.
- BIL was listed on 30 May 2007. Before that date money outside stocks is held as cash without interest, and the Sharpe ratio is computed against a zero rate.
- Annualised returns are printed with two decimals in this table. The two declines run from the close before the first day shown to the close of the last day shown.
- A day counts as on when the switch was on at the previous close. The days of a group are not consecutive; these figures are computed from the daily returns and are not separate backtests. The switch was on in 57 of the 120 months, 47% of trading days.
- F1 and F1 + switch (F2) of this batch are within the range written in advance of the Round 8 run of the same rules (annualised 0.250% against 0.274% for F1).
- Source: QuantConnect native backtests, project `R9 Sector` (40439778), run 2026-12-05, USD 10 million, 10 bp per side; tables H2, H3 and I2 to I5 of `round9/tables/f3_h_tables.md`; backtest ids in `round9/tables/f3_h_continuous.csv` (F3 `d1ba4f09`, F3 + switch `6acc0a93`, F1 `b256512d`, F1 + switch `5ebbc42d`).
