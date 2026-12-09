# Round 10: how the sector money is split — four groups side by side, one of them using our teammate's Elastic Net sector scores (numbers only)

This round is an exploration: the Elastic Net scores our teammate built on sector ETFs are fitted onto F3's stock-selection engine, to see what the numbers are when the sector money is split another way. **The main version has not changed**: it is still F3 without the switch; F3's rules, `round9/f3/`, `final_report_f3/` and the delivered code were not changed by a single character; nothing was adopted in this round. This file only sets out numbers: no recommendation, no "pass / fail", no "works / does not work".

The rules are in Amendment 5 of the Round 9 stage C protocol (written before the code was changed and before any backtest was submitted; English copy in `code/protocol.md`), and what was actually done is in Record 12 of the same file. The four backtests were run in one batch on QuantConnect on {{run_date}}.

## The numbers first

{{HEAD}}

## 1. What the four groups are

The four groups use exactly the same stock-selection engine, F3's: 15 names; each sector's candidate pool = ⌈slots × 10 ÷ 3⌉ names (by 63-day average daily dollar volume); composite score 0.5 dollar volume + 0.25 gross profit ÷ total assets (ROA for financials) + 0.25 low accruals; a name held last month stays if it ranks within 2 × the slots; inside a sector the money is split by dollar volume; no stock above 20% of the stock book; exposure is cut when the portfolio's 21-day volatility is above 15%; idle money sits in BIL; decisions are made at 10:00 on the first trading day of the month with the data of the previous close, and filled at that day's close; 10 basis points a side; USD 10 million; no credit-spread switch. **The four groups differ only in "which sectors are held and how the sector money is split".**

| Group | Label | Which sectors | How the sector money is split |
|---|---|---|---|
| Group 1 (F3) | `M1` | Five: Technology, Communication Services, Consumer Defensive, Healthcare, Utilities | By each sector's share of the 63-day dollar volume of its eligible stocks |
| Group 2 | `M2` | Eleven | As above |
| Group 3 | `M3` | Those of the eleven whose sector ETF is eligible that month | Equal weight |
| Group 4 | `M4` | Same as Group 3 | Rank weights from the Elastic Net predictions |

Period: 2015-01-02 to 2019-12-31 (the in-sample window of the course); one backtest per group, each starting from USD 10 million in cash; {{days}} trading days, 60 monthly rebalances.

**Which sectors Groups 3 and 4 hold each month.** The model is computed on the 11 SPDR sector ETFs. An ETF is eligible when it has a full 252 closes and all seven features can be computed; a sector whose ETF is not eligible is not held that month. Real Estate (XLRE, listed 2015-10) and Communication Services (XLC, listed 2018-06) come in part-way:

{{T3n}}

- Group 2 is not subject to this limit and holds all eleven sectors from start to end. So **Group 3 and Group 2 differ in two things at once**: equal weight against share of dollar volume, and the set of sectors (in the first two stretches of the table above Group 3 is one or two sectors short). Groups 4 and 3 have the same set of sectors in every month and differ only in the model.
- How the slots are handed out at equal weight: 15 slots and the same weight for every sector, using F3's existing largest-remainder method; when remainders tie, the sector with the smaller code goes first. In months with nine sectors, six sectors get 2 names each and three get 1 each; the money is still 1 ÷ 9 per sector, so in a sector with only 1 name that name is 11.1% of the stock book. The average number of names per sector is in Table 3b.

**Where the sector weights of Group 4 come from.** They follow `model.py` in our teammate's branch, with no tuning:

- Seven features (all from daily bars of the sector ETF and of SPY only): the 63-day and the 126-day return in excess of SPY, price relative to the 200-day average, 21-day volatility ÷ 63-day volatility, the drawdown from the 63-day high, the change of the 21-day average dollar volume relative to the 63-day average, and the product of the first and the sixth.
- The target: the ETF's return over the next 21 trading days minus SPY's return over the same days.
- Training sample: the rows of the last trading day of every month since 2010, only those whose target period has ended before the fit date. The model is refitted on the first trading day of every quarter, 20 times from 2015 to 2019.
- The Elastic Net penalty alpha is chosen from 0.0001, 0.001 and 0.01 by walk-forward validation by year.
- Weights: the predictions of the sectors eligible that month are ranked from low to high, and weight = 2 × (rank − 1) ÷ (n × (n − 1)). The last sector gets 0 and the first gets 2 ÷ n (22.2% with nine sectors). **If the model gives every sector the same prediction (which is what happens when all coefficients are shrunk to zero), all sectors tie and each gets 1 ÷ n; in such a month Group 4 and Group 3 are exactly the same.**

## 2. The four groups side by side

{{T1}}

- Period return = final value ÷ 10 million − 1. Annual return on 252 trading days a year. Sharpe = daily return minus BIL's return of the day, mean ÷ standard deviation × √252. Maximum drawdown on daily closing values.
- Average stock exposure: the mean of stock value ÷ portfolio value at each day's close (the rest is in BIL).
- Annual turnover: (stock purchases + stock sales) ÷ 2 ÷ average portfolio value ÷ years, without the trades in BIL. Fees include the trades in BIL (10 basis points a side).
- SPY is buy and hold over the same trading days (dividend-adjusted, no costs).
- {{t1_note}}

## 3. Year by year

{{T2}}

- The last three columns are the differences between two groups' returns of the same year, in percentage points.
- {{t2_note}}

Average stock exposure by year (below 100% when the volatility cap is at work):

{{T2b}}

- {{t2b_note}}

## 4. Average sector shares of the groups

The mean of the 60 monthly target sector shares, as shares of the stock book (not of the portfolio value):

{{T3}}

- Months in which Groups 3 and 4 do not hold a sector count as 0 in the mean.
- {{t3_note}}

Average number of names per sector:

{{T3k}}

## 5. The model of Group 4

### 5.1 The twenty fits

{{T5}}

- The validation error is the mean squared error of each of the three alphas over the validation years; the smallest is chosen, and the larger alpha is taken only when the errors are exactly equal.
- "All coefficients zero": the coefficients of all seven features are shrunk to zero by the penalty, the model gives every sector the same number (the intercept), and the sector weights of the three months of that quarter are equal weights.
- {{t5_note}}

### 5.2 Months with the same prediction for every sector, and rank IC

{{T4}}

- In a month with "the same prediction for every sector", the sector weights of Group 4 = equal weight = Group 3.
- Rank IC = the rank correlation between the sectors' predictions of the month and their realised excess returns over the next 21 trading days. It cannot be computed in months with the same prediction for every sector; the last month (2019-12) is not counted either, because its 21 days had not ended when the backtest stopped.
- The column "Teammate's published table" is from `results/prediction_monthly_aggregates.csv` in his branch (59 months). His signal day is the close of the first trading day of the month; here it is the last close of the previous month, one trading day earlier; the training samples and fit dates are the same.
- {{t4_note}}

### 5.3 In the months with a non-constant prediction, where the model puts the money

{{T5w}}

- {{t5w_note}}

## 6. Overlap of the holdings of Group 4 and Group 3

The target holdings of each month are compared pair by pair: names in common (of 15); weight overlap = for the stocks held by both, the smaller of the two weights, summed (100% = the two books are identical); sector-weight overlap is the same, computed by sector.

{{T6}}

- {{t6_note}}

The four groups pair by pair (mean of the 60 months):

{{T6p}}

Correlation of daily returns:

{{T6c}}

## 7. Checks

Section 5 of protocol Amendment 5 set out seven checks in advance; the results one by one:

{{CHECKS}}

{{RUNS}}

- All four backtests are in project `R9 Sector` (40439778), on the same compile (`{{cid}}`), LEAN {{lean}}, submitted on {{run_date}}, {{run_time}} US Eastern time. The full result payloads stay in the platform's Object Store; what was brought back is daily returns, stock exposure, monthly target holdings, sector shares, and the model's coefficients and predictions, no prices.
- Libraries on the platform: {{libs}}.

## 8. To know before reading the numbers

{{FACTS}}

## 9. Files

| File | Contents |
|---|---|
| `tables/r9c_ml_summary.csv`, `r9c_ml_yearly.csv` | The figures of Tables 1 and 2 |
| `tables/r9c_ml_sector_weights.csv` | Tables 3 and 3b |
| `tables/r9c_ml_model_fits.csv` | The 20 fits: alpha, the three validation errors, training rows, intercept and the seven coefficients |
| `tables/r9c_ml_monthly_M4.csv` | Group 4 month by month: signal day, which fit is used, number of eligible ETFs, whether the prediction is the same for every sector, rank IC, the ETFs with the highest and the lowest prediction, overlap with Group 3 |
| `tables/r9c_ml_overlap_pairs.csv` | Overlap of the four groups pair by pair |
| `tables/r9c_ml_tables.md`, `r9c_ml_blocks.json`, `r9c_ml_summary.json` | The tables and summary figures of this report |
| `bundle_M.json` (working folder only, not in this package) | The raw bundle brought back from the page (the four main backtests and the two trial runs) |
| `data/daily_M_IS.csv` | Daily returns of the four groups (8 decimals) and their stock exposure each day (the working file also carries the daily returns of SPY and BIL; those two columns are not in this package) |
| `data/holdings_M_IS.csv` | Monthly target holdings of the four groups (ticker, sector, weight, sector share, sector slots) |
| `data/ml_M4_monthly.csv` | Group 4: the prediction and the sector weight of every ETF in every month |
| `data/a5_page_meta.json` | The checks made on the page and the list of backtests of this batch |
| `code/qc_project/r9c/sector_ml.py` | The model (features, target, choice of alpha, fit, rank weights), ported from our teammate's `model.py` |
| `code/qc_project/r9c/sector.py`, `code/qc_project/main.py`, `code/generator/make_main.py` | The engine: two sector options added, `S2n15eq` and `S2n15en`; every line the existing versions run through is unchanged |
| `code/tests/test_sector_ml.py` (the working folder also has `test_sector.py`, tied to earlier engines and fixtures, not in this package) | Local tests |
| `code/page/qc_page_c9.js`, `code/analysis/analyze_m.py`, `report_m.py`, `report_m_template.md`, `report_m_notes.json` | The page script used to submit and check, the tables, the report |
| `code/attempts.md` | The 6 backtests of this batch (2 trial runs, 4 main runs) |
