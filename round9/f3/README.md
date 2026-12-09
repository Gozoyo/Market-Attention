# F3 hand-over package (for the team)

> 2026-12-05. F3 is the main version fixed in Round 9. This folder holds what a teammate needs to pick it up: the rules, the code, the data and the headline results.
> Every number comes from a QuantConnect backtest. The files hold the strategy's own values and holdings only; there are no market prices in them.

## 1. What F3 is

Each month the strategy holds 15 S&P 500 stocks from five sectors, puts the money where the dollar volume is, and uses a volatility cap to set the overall exposure.

| Step | Rule |
|---|---|
| Universe | S&P 500 members at the time, with a full year of daily prices, one share class per company |
| Sectors | Five Morningstar sectors only: technology, communication services, consumer defensive, healthcare, utilities |
| Sector money | A sector's share = its share of the five sectors' 63-day dollar volume |
| Slots | 15 names in total, split by those shares (largest-remainder method), at least 1 per sector |
| Candidate pool | In each sector, the ⌈slots × 10 ÷ 3⌉ most traded stocks |
| Selection | Rank inside the pool on a composite: dollar volume 0.5 + gross profitability (gross profit ÷ total assets) 0.25 + low accruals 0.25 |
| Retention | A stock already held stays while it ranks inside 2 × the sector's slots |
| Weights inside a sector | Proportional to dollar volume, no stock above 20% of the stock book |
| Overall exposure | Checked daily: stock exposure = min(1, 15% ÷ annualised volatility of the last 21 days), changed only when the move is larger than 0.10; the rest sits in BIL |
| Trading | Rebalance on the first trading day of the month; decide at 10:00 from data up to the previous close, fill at that day's close; 10 basis points per side; 10 million dollars |

F3 has no credit-spread switch. Compared with F1, only the "which stocks and how much of each" layer changed (F1 picks 15 from the 50 most traded stocks, with no sector rule).

## 2. Headline results

**Continuous backtests** (annual return / Sharpe / maximum drawdown)

| Period | F3 | F1 | SPY |
|---|---|---|---|
| 2010–2019 (the period the rules were set on) | 14.4% / 1.07 / 17.1% | 14.1% / 0.96 / 18.9% | 13.5% / 0.90 / 19.3% |
| 2020-01-02 to 2026-12-03 (reference only) | 20.4% / 1.07 / 20.2% | 17.9% / 0.91 / 22.9% | 14.4% / 0.63 / 33.7% |
| 2000–2009 (reference only) | 0.8% / 0.10 / 48.5% | 0.2% / 0.06 / 51.3% | −1.0% / 0.04 / 55.2% |

For 2000–2009 the platform has no S&P 500 constituent list, so the universe in that run is the 500 most traded stocks of each day; BIL was listed on 2007-05-30, and before that date money outside stocks is cash without interest. That decade cannot be chained with the results from 2010 on.

**The six course windows, each run on its own from cash** (period return / Sharpe / maximum drawdown)

| Window | F3 | F1 | SPY |
|---|---|---|---|
| In-sample, 2015-01-02 to 2019-12-31 | +86.1% / 0.96 / 17.1% | +118.9% / 1.09 / 18.8% | +72.8% / 0.82 / 19.3% |
| OOS A, 2024-01-02 to 2024-07-01 | +40.2% / 3.95 / 6.7% | +23.8% / 2.37 / 9.3% | +15.5% / 2.29 / 5.4% |
| OOS B, 2022-04-01 to 2022-09-30 | −14.3% / −1.99 / 14.7% | −12.1% / −1.72 / 13.0% | −20.2% / −1.72 / 21.1% |
| OOS C, 2026-05-01 to 2026-10-30 | +14.4% / 1.44 / 6.9% | +10.6% / 1.05 / 7.9% | +5.7% / 0.66 / 4.5% |
| Covid stress, 2020-02-03 to 2020-07-31 | +1.9% / 0.26 / 15.0% | +6.5% / 0.71 / 15.6% | +2.5% / 0.32 / 33.7% |
| Liberation Day stress, 2025-01-02 to 2025-07-01 | +2.7% / 0.15 / 13.0% | +3.8% / 0.28 / 13.2% | +6.0% / 0.43 / 18.8% |

The course's four lines (drawdown < 10%, drawdown shorter than 4 months, Sharpe ≥ 0.6, daily volatility < 1%) over the three out-of-sample windows make 12 cells: F3 passes 7, F1 passes 7, SPY passes 8. In both stress windows all three stay above −15%.

The same window cut out of a continuous backtest gives different numbers (three reasons: the build day, the retention rule, the exposure scale). The two ways will be set side by side in the paper (Section 3.1).

**Costs** (2010–2019): at 10 / 20 / 30 basis points per side the annual return is 14.4% / 13.9% / 13.5% and the Sharpe ratio 1.07 / 1.04 / 1.01.

**The credit-spread switch on top of F3** (discussion only, the main version has no switch; stock exposure is halved while the spread is above its one-year average):

| Period | F3 | F3 + switch |
|---|---|---|
| 2010–2019 | 14.4% / 1.07 / 17.1% | 11.6% / 1.05 / 12.1% |
| 2020-01-02 to 2026-12-03 | 20.4% / 1.07 / 20.2% | 17.1% / 1.03 / 15.7% |
| 2000–2009 | 0.8% / 0.10 / 48.5% | 2.7% / 0.25 / 34.7% |

## 3. Things in the data you should know

1. **Over the decade, F3's edge over F1 comes from 2010–2014** (15.2% a year against 12.1%). In 2015–2019 F1 is ahead (13.6% against 16.0%), so F1 beats F3 in the course's in-sample window.
2. **The volatility cap acts differently in different markets.** Average stock exposure was 92% in 2010–2019 and 72% from 2020 on. In a slow bull market the strategy is almost fully invested; in volatile up-years the cap lowers exposure and gives up part of the gain; in down-years it cuts the loss (in 2022 F3's stock book lost about 30%, F3 itself lost 17%). The record (in Chinese) is in the Chinese repository, `round9/`.
3. **Holdings are concentrated in technology and communication services.** Their share of the stock book averaged 56% in 2010–2019 and 70% from 2020 on. In 2000 technology alone took 77% of the sector money, and through the dot-com bust (2000-03 to 2002-10) F3 lost 41.4% against 32.9% for SPY.
4. **Dollar volume is not protection in a decline.** After a decline the defensive sectors' share of dollar volume rises by about 1 point only, and with a lag. What works in a decline is the volatility cap. The record (in Chinese) is in the Chinese repository, `round9/`.
5. **Sector labels are today's classification** applied to all of history, not the classification at the time (the platform offers only this).
6. **Paper trading runs the previous version, F2** (deployed 12-03, one full week ends at the close of 12-11). It was not switched to F3.

## 4. What is in this folder

| Path | Content |
|---|---|
| [code/main.py](code/main.py) | All of F3 in one file; identical to the QuantConnect project `Final Presentation/R9 F3 Final` (40528275) |
| [code/README.md](code/README.md) | How to run it, parameters, dates of the six course windows, code structure, five things to know |
| [data/](data/) | Daily value, daily stock exposure and monthly target holdings for the two continuous backtests and the six course windows (6 CSV files), described in [data/README.md](data/README.md) |

**Running it**: open the project in QuantConnect and press Backtest; the default is 2010-01-01 to 2019-12-31. To change the period, change the project parameters `start` and `end` only. The delivered code was checked order by order against the research engine: in 8 backtests the orders, the portfolio values and the daily statistics are the same.

**Using the data**: `data/f3_daily_*.csv` has `nav` (value at the close), `daily_return` and `stock_exposure`; in `data/f3_monthly_holdings_*.csv`, `target_weight` is the share of the stock book, so multiply by that day's `stock_exposure` to get the share of the whole portfolio. These files are enough for risk work (drawdown, volatility, concentration, sector shares); no market prices are needed.

## 5. Not finished yet

- The [archived F3 report](https://github.com/nrsdjjd-spec/math-585-final-en/blob/61db7c5c1d7a8c5eb98c92da741758dc103df3fd/final_report_f3/paper.pdf) presents the Round 9 results.
- The final slide deck is still the Round 8 (F2) version; it has to move to F3 and gain one slide on the volatility cap.
- Capacity has not been measured for F3.
