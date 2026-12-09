
## 10. Addendum (evening of 12-08): the same four groups on 2010–2019 continuous and on the two stress windows

Sections 1 to 9 above are the four groups run on their own on 2015–2019, and their content is unchanged. The two things asked for after a first reading are here: the four groups run continuously over 2010–2019 (read in three stretches: 2010–2014, 2015–2019, the ten years), and run once more on their own in each of the two stress windows. The rules are in the "Addendum to Amendment 5" of the Round 9 stage C protocol (written before the code was changed and before any backtest was submitted; English copy in `code/protocol.md`), and what was actually done is in Record 13. The 12 main backtests were run on {{run_date2}} in one batch on one compile. **The main version has not changed, nothing was adopted, and this part too only sets out numbers.**

### 10.1 What was run

| Window | Period | How it starts | Rebalance months |
|---|---|---|---|
| `T10` | 2010-01-04 to 2019-12-31 ({{days_T10}} trading days) | One backtest running through the ten years | 120 |
| `covid` | 2020-02-03 to 2020-07-31 ({{days_covid}} trading days) | On its own from USD 10 million in cash | {{months_covid}} |
| `lday` | 2025-01-02 to 2025-07-01 ({{days_lday}} trading days) | On its own from USD 10 million in cash | {{months_lday}} |

The stock-selection engine, timing, costs, slots and weight formula of the four groups are exactly as above (Section 1). **The sector weights of Group 4 come from different sources in different periods, and the numbers have to be read separately:**

- **2010–2014 (the first 60 months of the ten-year backtest): a momentum rank, not Elastic Net.** Our teammate's model has enough training and validation data only from 2015 (validation years start in 2013 and at least two are needed), so there is no machine-learning prediction in these five years. In his experiment these five years use a "momentum fallback": the same rank-weight formula applied to a momentum score. Here the same is done: score = the sector ETF's return over the past 126 trading days minus SPY's return over the same days; the scores are ranked from low to high, and weight = 2 × (rank − 1) ÷ (n × (n − 1)). **So in these five years "Group 4 minus Group 3" measures a momentum rank against equal weight, not machine learning against equal weight.**
  - The exact way the momentum score is computed cannot be read in his branch (his code only refers to scores frozen in an earlier study, and the protocol says "126-trading-day momentum"); the reading above is the most literal one, set here: adjusted closes, today against 126 trading days ago, without skipping the most recent month.
- **2015–2019: Elastic Net, the same model as in Sections 1 to 9.** The training sample depends only on dates, not on the day the backtest starts, so the 20 fits of the continuous run and the 20 of the standalone run {{fits_same}}.
- **From 2020 (the two stress windows): the model goes on being refitted every quarter under the same rules.** The training sample accumulates from 2010 up to the fit date, the validation years run from 2013 to the last full year, and alpha is still one of the same three values. Although the window starts on its own, the model uses all history up to the fit date; it is not trained from the start of the window.
- Group 3 is unchanged: equal weight across the sectors whose ETF is eligible that month.

### 10.2 How many ETFs are eligible each month

{{T11}}

- {{n_t11}}

## 11. Ten years continuous (2010-01-04 to 2019-12-31)

### 11.1 In three stretches

{{T7}}

- All three stretches are cut out of the same ten-year backtest. The 2015–2019 stretch starts from the holdings and portfolio value of the first five years, not from cash; maximum drawdown is computed on the stretch's own values, its starting point included.
- Annual turnover = (stock purchases + stock sales) in the stretch ÷ 2 ÷ the stretch's average portfolio value ÷ years; fees include the trades in BIL. Fees and traded value are assigned to the stretches by the cumulative totals on the morning of each year's first rebalance day.
- {{n_t7}}

Differences between groups (computed from unrounded figures):

{{T7d}}

- {{n_t7d}}

### 11.2 Year by year

{{T8}}

- The last column says what the sector weights of Group 4 come from in that year.
- {{n_t8}}

Average stock exposure and annual turnover by year:

{{T8b}}

### 11.3 2015–2019: cut out of the continuous run, next to the standalone run above

{{T9}}

- The rules of the two ways of running are the same; the only difference is the starting point at the beginning of 2015: the standalone run builds its positions from cash; the continuous run carries on from the holdings of the end of 2014 (the rule "names held last month are kept first" and the state of the volatility cap at that time both carry on from before).
- {{n_t9}}

## 12. The two stress windows (each run on its own, reference only)

{{T10}}

- An annual return has no meaning in a window of only half a year, so the period return is shown. Sharpe uses the daily returns of the half year. Annual turnover is the trading of the half year scaled to a year, including the initial build.
- {{n_t10}}

Differences between groups:

{{T10d}}

## 13. Group 4: scores, rank IC, fits, sector weights

### 13.1 Months with the same score for every sector

{{T12}}

- In the momentum-rank months the score is each ETF's own return, and the scores are never all the same. In a quarter in which all Elastic Net coefficients are shrunk to zero, the model gives every sector the same number, and in those months the sector weights of Group 4 are equal weights, the same as Group 3's.
- {{n_t12}}

### 13.2 Rank IC

Rank IC = the rank correlation between the ETFs' scores of the month and their realised excess returns (over SPY) in the next 21 trading days. It cannot be computed in months with the same score for every sector; months whose next 21 trading days had not ended when the backtest stopped are not counted either. **The 2010–2014 row is the IC of the momentum rank, not of the model.**

{{T13}}

- {{n_t13}}

### 13.3 The fits of the stress windows

{{T14}}

- {{n_t14}}

### 13.4 Average sector shares

The ten-year backtest, in two halves (monthly mean of the target sector shares, as shares of the stock book; G1 to G4 are Groups 1 to 4):

{{T15}}

The two stress windows:

{{T15s}}

- {{n_t15}}

### 13.5 Overlap of the holdings of Group 4 and Group 3

{{T16}}

- {{n_t16}}

## 14. Checks of the addendum

Section 5 of the "Addendum to Amendment 5" of the protocol set out seven checks in advance; the results one by one:

{{CHECKS2}}

{{RUNS2}}

- All 14 backtests are in project `R9 Sector` (40439778), on the same compile (`{{cid2}}`), LEAN {{lean2}}, submitted on {{run_date2}}, {{run_time2}} US Eastern time. The full result payloads stay in the platform's Object Store; what was brought back is daily returns, stock exposure, monthly target holdings, sector shares, and the model's coefficients and scores (6 decimals), no prices.

## 15. To know before reading the numbers of this part

{{FACTS2}}

## 16. Files of the addendum

| File | Contents |
|---|---|
| `tables/r9c_ml2_summary.csv` | The three stretches of the decade and the two stress windows: the figures of the four groups and SPY |
| `tables/r9c_ml2_yearly.csv` | 2010 to 2019 year by year: returns, average stock exposure, turnover, fees |
| `tables/r9c_ml2_sector_weights.csv` | Average sector shares by stretch, the number of months each sector is held, average slots |
| `tables/r9c_ml2_monthly_M4.csv` | Group 4 month by month: signal day, whether the score is momentum or the model, which fit is used, number of eligible ETFs, whether the score is the same for every sector, rank IC, the ETFs with the highest and the lowest score, overlap with Group 3 |
| `tables/r9c_ml2_model_fits.csv` | Every fit: alpha, validation errors, training rows, intercept and the seven coefficients |
| `tables/r9c_ml2_tables.md`, `r9c_ml2_blocks.json`, `r9c_ml2_summary.json` | The tables and summary figures of this part |
| `bundle_M2.json` (working folder only, not in this package) | The raw bundle brought back from the page (the 12 main backtests; what is identical item by item to the 12-05 backtests is not carried again) |
| `data/daily_M_T10.csv`, `daily_M_covid.csv`, `daily_M_lday.csv` | Daily returns of the four groups (8 decimals) and their stock exposure each day (the working files also carry the daily returns of SPY and BIL; those two columns are not in this package) |
| `data/holdings_M_T10.csv`, `holdings_M_covid.csv`, `holdings_M_lday.csv` | Monthly target holdings of the four groups |
| `data/ml_M4_monthly_T10.csv`, `ml_M4_monthly_covid.csv`, `ml_M4_monthly_lday.csv` | Group 4: the score (6 decimals) and the sector weight of every ETF in every month |
| `data/a5b_page_meta.json` | The checks made on the page and the list of backtests of this batch |
| `code/qc_project/r9c/sector_ml.py`, `code/qc_project/main.py`, `code/generator/make_main.py` | The engine: two additions, the momentum fallback and "everything in BIL when no ETF is eligible"; every line run from 2015 on is unchanged |
| `code/tests/test_sector_ml.py` (the working folder also has `test_sector.py`, not in this package) | Local tests (a few cases added to each) |
| `code/page/qc_page_c10.js`, `code/analysis/analyze_m2.py`, `report_m.py`, `report_m2_template.md`, `report_m2_notes.py`, `report_m2_notes.json` | The page script used to submit and check, the tables, the report |
| `code/attempts.md` | The 14 backtests of this batch (2 trial runs, 12 main runs) |
