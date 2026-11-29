# Table 4. Year by year: bear markets and the years the switch cost return

**Panel A. Bear-market years.**

| Year | SPY return | F1 return | F2 return | F2 minus F1 (pp) | SPY max drawdown in year | F1 max drawdown in year | F2 max drawdown in year | Switch on (share of trading days) |
|---|---|---|---|---|---|---|---|---|
| 2000 | −9.0% | −25.1% | −14.9% | +10.2 | 16.7% | 27.1% | 16.9% | 75% |
| 2001 | −12.0% | −17.8% | −10.2% | +7.6 | 29.0% | 28.8% | 16.5% | 83% |
| 2002 | −22.0% | −14.2% | −13.1% | +1.1 | 33.0% | 22.5% | 18.5% | 67% |
| 2008 | −36.8% | −22.5% | −10.8% | +11.7 | 47.3% | 24.7% | 12.2% | 100% |
| 2022 | −18.2% | −19.4% | −15.2% | +4.2 | 24.5% | 22.3% | 18.3% | 76% |

**Panel B. Years in which the switch cost the most return.**

| Year | SPY return | F1 return | F2 return | F2 minus F1 (pp) | SPY max drawdown in year | F1 max drawdown in year | F2 max drawdown in year | Switch on (share of trading days) |
|---|---|---|---|---|---|---|---|---|
| 2007 | +5.4% | +29.6% | +15.3% | −14.3 | 10.0% | 9.0% | 8.0% | 59% |
| 2010 | +15.1% | +14.1% | +5.0% | −9.0 | 15.7% | 14.4% | 13.9% | 51% |
| 2012 | +16.1% | +21.2% | +10.1% | −11.0 | 9.7% | 13.5% | 10.7% | 68% |
| 2019 | +31.2% | +30.7% | +23.3% | −7.4 | 6.6% | 12.3% | 7.4% | 66% |
| 2025 | +17.7% | +18.5% | +4.0% | −14.4 | 18.8% | 14.1% | 12.2% | 68% |

Sum of the yearly differences F2 minus F1: bear-market years +34.7 pp, cost years −56.2 pp, the other 17 years −25.2 pp.

Notes.

- Calendar-year returns from the linked daily series of Table 2 (four native backtests joined end to end). All 27 years are in the CSV file; 2026 runs to 2026-10-30 and 2009 joins two backtests at 2009-08-03.
- Panel A lists the five calendar years with the lowest SPY return (the sixth lowest is 2018, −4.6%).
- Panel B lists the five calendar years with the most negative F2 minus F1.
- Maximum drawdown in year is measured within the calendar year, starting from the last close of the previous year.
- Switch on = share of the year's trading days on which the credit-spread switch was in force, as recorded by the F2 backtests.
- SPY = buy-and-hold of the SPDR S&P 500 ETF from QuantConnect daily adjusted closes over the same trading days; it is a benchmark series, not a backtest.
- Source: QuantConnect native backtests, project 39995030 (backtest ids, first 8 characters). F1 (backtest label `F1c`): 2000–09 `5ef5b941`, 2009–14 `06e06762`, 2015–19 `06ed3576`, 2020–26 `85cf4675`. F2 (backtest label `CR12H`): 2000–09 `f20bab1c`, 2009–14 `af47ddc1`, 2015–19 `cfb02c4f`, 2020–26 `cfba6d18`.
