# Data of Round 10

Everything here comes from the QuantConnect backtests of this round (project `R9 Sector`, run on 2026-12-08). The files hold the strategies' own daily returns, stock exposure and target holdings, and the scores and weights the sector model gave. There are no market prices in them, and no daily returns of SPY or BIL.

Labels: `M1` = Group 1 (F3: five sectors by dollar volume), `M2` = Group 2 (eleven sectors by dollar volume), `M3` = Group 3 (the sectors whose ETF is eligible, equal weight), `M4` = Group 4 (the same sectors, rank weights from the model; a momentum rank before 2015).

Windows: `IS` = 2015-01-02 to 2019-12-31, each group run on its own from USD 10 million in cash; `T10` = 2010-01-04 to 2019-12-31, one continuous backtest per group; `covid` = 2020-02-03 to 2020-07-31 and `lday` = 2025-01-02 to 2025-07-01, the two stress windows, each run on its own from cash.

## Files

| File | Rows | What it is |
|---|---|---|
| `daily_M_IS.csv` | 1,258 | Daily returns and stock exposure of the four groups, window `IS` |
| `daily_M_T10.csv` | 2,516 | The same, window `T10` |
| `daily_M_covid.csv` | 126 | The same, window `covid` |
| `daily_M_lday.csv` | 123 | The same, window `lday` |
| `holdings_M_IS.csv` | 3,600 | Target holdings of every monthly rebalance of the four groups (60 months × 15 names × 4), window `IS` |
| `holdings_M_T10.csv` | 7,200 | The same, window `T10` (120 months) |
| `holdings_M_covid.csv` | 360 | The same, window `covid` (6 months) |
| `holdings_M_lday.csv` | 420 | The same, window `lday` (7 months) |
| `ml_M4_monthly.csv` | 584 | Group 4, window `IS`: the model's prediction and the sector weight of every eligible ETF in every month |
| `ml_M4_monthly_T10.csv` | 1,124 | Group 4, window `T10`: the score (momentum before 2015, the model from 2015) and the sector weight of every eligible ETF in every month |
| `ml_M4_monthly_covid.csv` | 66 | The same, window `covid` |
| `ml_M4_monthly_lday.csv` | 77 | The same, window `lday` |
| `a5_page_meta.json` | — | Amendment 5: the list of its 6 backtests and the checks made on the page |
| `a5b_page_meta.json` | — | Addendum: the list of its 14 backtests and the checks made on the page |

The tables of model fits (alpha, validation errors, training rows, coefficients) are in `../tables/r9c_ml_model_fits.csv` and `../tables/r9c_ml2_model_fits.csv`; the monthly sector shares of each group are the `sector_share` column of the holdings files, and their averages are in `../tables/r9c_ml_sector_weights.csv` and `../tables/r9c_ml2_sector_weights.csv`.

## Columns

**Daily files** (`daily_M_<window>.csv`)

- `date`: trading day (New York).
- `r_M1` … `r_M4`: the group's portfolio value at that day's close ÷ its value at the previous close − 1, after costs (10 basis points a side on every trade, BIL included), 8 decimals. On the first day the previous value is the starting USD 10 million.
- `stock_exposure_M1` … `stock_exposure_M4`: value of the stock positions ÷ portfolio value at that day's close; the rest is in BIL and a small cash reserve. Shares are sized at 10:00 from the previous close and filled at the day's close, so the figure can read slightly above 1. In the `covid` window the book is built on the second trading day (2020-02-04), so the first row is 0.

**Holdings files** (`holdings_M_<window>.csv`)

- `label`: `M1` to `M4`.
- `rebalance_date`: the day the orders are filled (at the close); normally the first trading day of the month.
- `signal_date`: the close whose data the decision uses (the last close before the rebalance day).
- `ticker`: the stock, under the name the backtest recorded.
- `sector_code`: Morningstar sector code (101 Basic Materials, 102 Consumer Cyclical, 103 Financial Services, 104 Real Estate, 205 Consumer Defensive, 206 Healthcare, 207 Utilities, 308 Communication Services, 309 Energy, 310 Industrials, 311 Technology). The code is the platform's label of today, applied to all history.
- `sector` (window `IS` only): the name of that sector.
- `target_weight_of_stock_part` (window `IS`) / `target_weight_of_stock_book` (the other windows): the stock's target share of the stock book; the two names mean the same thing. The weights of one group on one rebalance day add up to 1. To get the share of the whole portfolio, multiply by the stock exposure.
- `sector_share`: the target share of the stock book given to the stock's sector that month.
- `sector_slots`: the number of names that sector holds that month.

**Model files of Group 4**

`ml_M4_monthly.csv` (window `IS`):

- `rebalance_date`, `signal_date`: as above.
- `model_fit_date`: the day of the quarterly fit used for this month.
- `etf`, `sector_code`, `sector`: the sector ETF and the sector it stands for. Only the ETFs eligible that month are listed.
- `predicted_excess_return_21d`: the model's prediction of the ETF's return over the next 21 trading days minus SPY's.
- `sector_weight`: the sector's weight, from the rank of the prediction: 2 × (rank − 1) ÷ (n × (n − 1)); 1 ÷ n for every sector when all predictions are the same.
- `constant_prediction`: 1 when the model gives every sector the same prediction that month.

`ml_M4_monthly_T10.csv`, `ml_M4_monthly_covid.csv`, `ml_M4_monthly_lday.csv`:

- `window`, `rebalance_date`, `signal_date`, `etf`, `sector_code`: as above.
- `score_kind`: `momentum` (rebalance days before 2015-01-01: the ETF's return over 126 trading days minus SPY's) or `elastic_net` (the model's prediction).
- `score_6dp`: the score, to 6 decimals.
- `sector_weight`: the sector's weight, by the same rank formula.

**Page records** (`a5_page_meta.json`, `a5b_page_meta.json`)

- `t`: when the record was packed (UTC).
- `att`: one entry per backtest of the batch: project id, compile id, name, backtest id, creation and submission time (UTC), status, label, window, parameters, LEAN version, run time in seconds, and the number of this account's backtest nodes that were running just before the submission.
- `chk`, `trial`, `cmpIS`, `wins`: the results of the checks made on the page: number of orders, order-by-order comparison of fill prices between pairs of backtests (`common`, `different`), orders in sector ETFs, the monthly self-check of sector weights and slots, the comparison with the 12-05 backtests of the same rules, the monthly list fingerprints. The analysis scripts read these to write the "Checks" sections of the report.
