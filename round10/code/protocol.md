# Round 10 protocol: Amendment 5 of the Round 9 stage C protocol, its addendum, and Records 12 and 13

> English copy. The original is the Chinese protocol of Round 9 stage C, kept in the working folder. This file carries the four parts of it that govern this round, in the original order and with the original section and item numbers: Amendment 5, Record 12, the Addendum to Amendment 5, and Record 13 with its correction. The two amendments were written before the code was changed and before any backtest of their batch was submitted; the two records were written afterwards and say what was actually done. All times are US Eastern.

**Paths.** The text below names files as they are in the working folder. In this package they are here:

| Working folder | This package |
|---|---|
| the report (a Chinese file) | `report.md` |
| `tables/r9c_ml_*`, `tables/r9c_ml2_*` | `tables/`, same names |
| `data/r9_c/daily_M_<window>.csv.gz`, `holdings_M_<window>.csv.gz` | `data/daily_M_<window>.csv`, `data/holdings_M_<window>.csv` (plain CSV; the daily files without the SPY and BIL columns) |
| `data/r9_c/ml_M4_monthly*.csv`, `a5_page_meta.json`, `a5b_page_meta.json` | `data/`, same names |
| `data/r9_c/bundle_M.json`, `bundle_M2.json`, `bundle_W_win.json` | not in the package (raw bundles brought back from the page) |
| `code/qc_R9_C/` | `code/qc_project/` |
| `code/r9_c/make_main.py`, `code/qc_R9_A/main.py` | `code/generator/make_main.py`, `code/generator/base_engine_R9_A.py` |
| `code/r9_c/test_sector_ml.py` | `code/tests/test_sector_ml.py` |
| `code/r9_c/test_sector.py`, `test_f3_main.py`, `attempts_add_a5.py`, `attempts_add_a5b.py` | not in the package |
| `code/r9_c/qc_page_c.js`, `qc_page_c9.js`, `qc_page_c10.js` | `code/page/` |
| `code/r9_c/analyze_m.py`, `analyze_m2.py`, `report_m*.py`, `report_m*_template.md` | `code/analysis/` |
| `attempts_C.csv` | `code/attempts.md` (English summary of the rows of this round) |

**File hashes.** The hashes quoted in the records are those of the files as they were uploaded to the platform, with Chinese comments. The copies in this package have English comments, so their hashes differ; the code is the same (see `code/README.md`).

**Labels.** `M1` to `M4` are Groups 1 to 4. `F3` is the main version of the project (its rules and delivered engine are on the repository's `round9` branch, under `round9/f3/`). "The main session" is the working session that coordinates the project.


## Amendment 5 (2026-12-08 16:45): how the sector money is split — four groups side by side, one of them using our teammate's Elastic Net sector scores. Exploration; the main version is not changed. Written before the code was changed and before any new backtest was submitted

**Origin.** A task passed on by the main session on 12-08. In the English repository, on branch `research/sector-ml-gbdt-hrp-20261208` (PR 3), our teammate compared Elastic Net, equal weight, GBDT, HRP and inverse variance on 9 to 11 SPDR sector ETFs, and wants to attach Elastic Net as a module to the stock portfolio: all 11 sectors are held and the model sets the sector weights. The request as it was given on 12-08: "Run this backtest the way you suggested earlier, as a try — just one more round; do not touch my main version, I only want to see how it does." This round only looks at the outcome: the main version is still F3 (`S3n15`, without the switch); F3's rules, `round9/f3/`, `final_report_f3/` and the delivered code are not touched; no new version is adopted, and nothing is called "pass / fail".

**Numbers already seen before this amendment was written.** F3 on the in-sample window run on its own (12-05, `ea2998f4`): +86.08% / Sharpe 0.959 / maximum drawdown 17.1%. The numbers of 11 sectors with 15 names (`S2n15`) in the continuous 2010–2019 backtest (the exploration round of 12-05). The numbers in our teammate's report: ETF portfolio 2015–2019, Elastic Net annual return 9.0% / Sharpe 0.75, equal weight 8.2% / 0.68; in the monthly table he published (`results/prediction_monthly_aggregates.csv`) Elastic Net gives the same prediction to every sector in 35 of 59 months — every month of 2015, 2016 and 2019, and no month of 2017 and 2018; the eligible ETFs are 9 until 2016-10, 10 from 2016-11, 11 from 2019-07. Not seen: Group 2 run on its own from 2015, and any number of Groups 3 and 4.

### 1. The four groups (fixed, none added, none removed)

The stock-selection engine of all four groups is F3's: 15 names; each sector's candidate pool = ⌈slots × 10 ÷ 3⌉ names (by 63-day average daily dollar volume, from the highest down); composite score 0.5 dollar volume + 0.25 gross profit ÷ total assets (ROA instead for financials) + 0.25 low accruals, ranked inside the pool; a name held last month is kept if it ranks within 2 × the slots; inside a sector the money is split by dollar volume; no stock above 20% of the stock book; exposure is cut in proportion when the portfolio's 21-day volatility is above 15%, and changed only when the move is larger than 0.10; idle money sits in BIL; decisions at 10:00 on the first trading day of each month with the data of the previous close, filled at that day's close; 10 basis points a side; USD 10 million; no credit-spread switch. The four groups differ only in "which sectors are held and how the sector money is split".

| Group | Label | Sector option (`sec`) | Which sectors | How the sector money is split |
|---|---|---|---|---|
| 1 (F3) | `M1` | `S3n15` | Five: Technology, Communication Services, Consumer Defensive, Healthcare, Utilities | By each sector's share of the 63-day dollar volume of its eligible stocks |
| 2 | `M2` | `S2n15` | Eleven | As above |
| 3 | `M3` | `S2n15eq` (new) | Those of the eleven whose ETF is eligible that month | Equal weight |
| 4 | `M4` | `S2n15en` (new) | Same as Group 3 | Rank weights from the Elastic Net predictions |

Period: window `IS`, 2015-01-01 to 2019-12-31 (first trading day 2015-01-02), run on its own from cash; this is the in-sample window of the course. The four groups are run once each in one batch, 4 runs in all; Group 1 was run once on 12-05 (`F3w`@`IS`, `ea2998f4`), and it is rerun in this batch so that the four groups use the platform data of the same day (the sector labels changed between 12-03 and 12-05). Two trial runs: `M3ck`, `M4ck`, window `ckm` (2015-01-01 to 2015-04-15, a new window, the opening stretch of the main window). Nothing outside this list: nothing after 2020, none of the course's five out-of-sample / stress windows, no parameter grid, no fifth group.

### 2. Groups 3 and 4: set of sectors, sector weights, slots

- **ETFs and sectors** (Morningstar sector codes): XLB 101, XLY 102, XLF 103, XLRE 104, XLP 205, XLV 206, XLU 207, XLC 308, XLE 309, XLI 310, XLK 311. Benchmark SPY.
- **Which sectors take part**: only the sectors whose ETF is eligible that month (definition in Section 3). A sector that is not eligible has weight 0 that month and none of its stocks are bought. Groups 3 and 4 use the same set of sectors, so the two differ only in the model. By the table our teammate published, this means Real Estate (XLRE) comes in only around 2016-11 and Communication Services (XLC) only around 2019-07; Group 2 is not subject to this limit and holds all eleven sectors from start to end. So "Group 3 against Group 2" differs in two things at once (equal weight against share of dollar volume; the set of sectors), and the report lists the number of sectors taking part each month.
- **Weights of Group 3**: 1 ÷ n for each eligible sector.
- **Weights of Group 4**: the predictions of the eligible ETFs are ranked (from low to high, ties get the average rank), weight = 2 × (rank − 1) ÷ (n × (n − 1)), and the last one gets 0; when all tie each gets 1 ÷ n, the same as Group 3. With fewer than 5 eligible, an error is raised and the run stops (this is how our teammate's `rank_budget` is written).
- **Slots**: a sector with weight 0 gets 0 slots; a sector with weight above 0 gets at least 1 name; the 15 slots are handed out by the largest-remainder method (the engine's existing `allot`, the same function F3 uses). The sector money follows the weights, not the rounded slots: a sector with 1 slot and a weight of 2.8% means that stock is 2.8%.
- **Two existing rules of the engine apply as they are**: if a sector with weight above 0 has no eligible stock that month (a sector label and 252 days of prices), the sector is not held that month and the other sectors' weights are scaled up to 100% in proportion; when the money is split inside a sector the 20% cap per stock stays, and what cannot be placed is kept as cash (in BIL).

### 3. The model of Group 4 (following our teammate's `model.py`, no tuning)

What was read is `model.py`, `policy.py`, `main.py` and `protocol.md` on the branch (read-only, in Chrome, on 12-08). What is followed:

- **Data**: daily bars of the 11 ETFs and SPY, taken inside the backtest through the platform's history interface, from 2009-01-01 to the close before the decision day. Prices are adjusted closes; dollar volume = unadjusted close × unadjusted volume, taken in a separate request. No gaps are filled and nothing is filled back before a listing.
- **Seven features** (p is the adjusted close, dv the dollar volume): `mom63_excess` = p ÷ p[−63] − 1 minus the same for SPY; `mom126_excess` likewise over 126 days; `price_sma200` = p ÷ 200-day average − 1; `vol21_vol63` = standard deviation of returns over 21 days ÷ over 63 days (sample standard deviation); `drawdown63` = p ÷ 63-day high − 1; `dv_change` = ln(21-day average of dv ÷ 63-day average); `mom63_x_dv_change` = the first × the sixth.
- **Eligible**: the ETF has at least 252 closes in the data obtained, and all seven features can be computed.
- **Target**: (ETF[t+22] ÷ ETF[t+1] − 1) − (SPY[t+22] ÷ SPY[t+1] − 1), where t is the signal day and the indices are trading days.
- **Training sample**: the rows of the last trading day of every month from 2010-01-01 that are eligible, whose target can be computed, and whose target end day is strictly before the fit date.
- **Fit**: refitted on the first trading day of every quarter (expanding window), 20 fits from the first quarter of 2015 to the fourth quarter of 2019. The features are standardised first (`StandardScaler`, fitted on the training rows only), then `ElasticNet(alpha, l1_ratio=0.5, fit_intercept=True, max_iter=100000, tol=1e-9, selection='cyclic')`; an error is raised if it does not converge.
- **alpha**: chosen from 0.0001, 0.001 and 0.01 by walk-forward validation by year: the validation years run from 2013 to the year before the fit date; for each year the validation rows are that year's rows of the training sample, and the training rows are the samples whose signal day and target end day are both before the first validation signal day of that year, standardised separately; the squared errors of the three alphas are averaged over all validation rows pooled, the smallest is taken, and on an exact tie the larger alpha. Fewer than two folds raise an error.
- **Prediction**: with the model fitted in the quarter, the ETFs eligible that month are scored.

Where this differs from our teammate (stated in advance):

1. **Timing follows F3** (set by the main session). His monthly signal is the close of the first trading day of the month, filled at the close of the second trading day; here the features are those of the last close of the previous month, the decision is at 10:00 on the first trading day of the month, and the fill is at that day's close, one trading day earlier. The training samples of the 20 fits are the same as his (the training sample takes only month-end rows whose target has ended before the fit date); the feature day used for scoring is one day earlier than his, so the monthly predictions are not his numbers. In the first month of each quarter the model is fitted first at 10:00 and then scores the features of the previous close.
2. **What is bought differs**: he buys ETFs; here the sector weights are handed to F3's stock-selection engine, which buys stocks.
3. **Data date**: he uses the snapshot of platform data he froze on 12-08; here it is the data the platform serves on the day the backtest runs.
4. In his protocol 2010–2014 uses a momentum fallback and the run is continuous from 2010; here the run starts on 2015-01-02 and has a model from the first day (the fit of the first quarter of 2015 uses only samples that ended before 2015-01-02).

**If there is a conflict with the engine**: it is settled in the way closest to F3, written into the record, and then run; nothing is changed after results have been seen. The settings of the model (features, target, the three alpha values, l1_ratio, fit frequency, weight formula) stay whatever the results are; if either error appears (the fit does not converge; fewer than 5 eligible ETFs), the work stops and reports, and the settings are not changed to get around it.

### 4. Changes to the engine (additions only)

- `r9c/sector.py`: two rows added to the version table, `S2n15eq` and `S2n15en` (`alloc` is `eq` / `en`, the rest as `S2n15`); `plan` gets one optional argument, "sector weights given from outside", used only by these two new versions. Not a line of the thirteen existing versions is changed; the local test requires the `sector.py` before the change (`126dc658…`) and the one after it to give the same results item by item for the existing versions.
- New file `r9c/sector_ml.py`: features, target, eligibility, training sample, walk-forward choice of alpha by year, fit, rank weights. Pure functions using only numpy, pandas and scikit-learn, testable locally.
- `main.py` (through entries added to `make_main.py`): the new window `ckm`; only the `eq` / `en` versions subscribe to daily bars of the 11 sector ETFs (for history only, they are not traded); in these two versions the monthly step that sets the sector weights uses the weights above; the monthly record gets one more item (eligible ETFs, predictions, weights, which fit is used); the result payload gets one more field (alpha, coefficients, training rows and validation errors of the 20 fits; the monthly rank IC computed at the end of the backtest). Every line the other versions run through is unchanged; the local test requires that with these entries taken out the file is character for character the engine of the addendum to Amendment 4 (`cf41ec80…`).
- The rank IC is computed at the end of the backtest: for each month, the rank correlation between the predictions of the eligible ETFs and the targets they later realised (ties get the average rank); it is undefined in months where all predictions are the same; months whose target had not ended before the end of the backtest (the last month) are not counted. Only the IC is brought back, not prices and not targets.

### 5. Checks (written in advance)

1. All local tests pass (the 16 existing ones + the new ones).
2. Both trial runs finish without an error; the sector weights in the monthly records can be recomputed from the recorded predictions with the formula of Section 2; the slots add up to 15, a sector with weight 0 has no slot, one with weight above 0 has at least 1; the sector weights of the holdings plus the part kept as cash equal 100%; in `M3ck` every eligible sector has weight 1 ÷ n.
3. Whether the batch is on one set of data: in the four main backtests the size of the list, the number eligible, each sector's share of dollar volume and each sector's number of names must be the same every month; the fill prices of the same security at the same time for the same order type are compared order by order on the security id and must be the same.
4. The existing versions were not changed: `M1` against `F3w`@`IS` of 12-05, on monthly holdings, daily returns and fill prices. The same means neither the engine nor the data changed; if they differ, write exactly where (the engine is character for character unchanged for the existing versions, so a difference can only come from the platform data); the four groups still use the numbers of this batch and the old run is not rerun.
5. The model: list the alpha, whether all coefficients are zero, and the training rows of the 20 fits; list by year the months with the same prediction for every sector, next to the table our teammate published (every month of 2015, 2016, 2019; no month of 2017, 2018; the months with 9 / 10 / 11 eligible ETFs). A mismatch is not a reason to stop (the data date differs, the feature day is one day earlier); it is written as it is.
6. In the months where all predictions are the same, the sector weights and slots of `M4` must be those of `M3`; before the first month in which the predictions are not all the same, the holdings of the two groups must be the same month by month.
7. Backtest ids, LEAN version and run dates are all recorded. Nodes: no more than 3 at a time on the account and no more than 2 of my own, counted before every submission. Work only in `R9 Sector` (40439778); `R9 F3 Final` (40528275), `R8 F2 Paper` (40430674) and `R8 F2 Final` (40169823) are not touched.

### 6. Output (numbers only)

The report, the tables in `tables/` (`r9c_ml_*`), the data in `data/r9_c/`:

- The four groups side by side (with SPY over the same period as a reference): period return (final value ÷ 10 million − 1), annual return (252 trading days a year), Sharpe (daily return minus BIL, times √252), maximum drawdown (on daily closing values), average stock exposure, annual turnover (one-sided stock traded value ÷ average portfolio value ÷ years), fees.
- Returns by year (2015 to 2019), the four groups and SPY; Group 4 minus Group 3 for each year.
- The average sector weights of each group (the mean of the 60 monthly target sector weights; for Groups 3 and 4 also the number of months each sector takes part and the number of sectors taking part each month).
- Group 4: the number of months with the same prediction for every sector (= equal weight), by year; the monthly rank IC (months in which it is defined, mean, months above 0); for each of the 20 fits the alpha chosen, whether all coefficients are zero, the training rows.
- Overlap of the holdings of Group 4 and Group 3: names in common each month, weight overlap (the smaller of the two weights, summed), sector-weight overlap; the months with the same prediction for every sector and the other months listed separately.
- No "works / does not work", no recommendation, no "pass / fail".

### 7. What is not done

No change to the main version or to any file of F3; nothing after 2020 and none of the course's five out-of-sample / stress windows; no tuning of the model's parameters, no added features, no other weight formula; no export of raw prices (features, targets and prices stay on the platform; what is brought back is predictions, weights, coefficients, IC and the backtests' own records); no upload to GitHub, and our teammate's repository is not touched; no work in other QC projects. When it is done, Record 12 is appended to this protocol.


## Record 12 (2026-12-08 17:22): what was actually done under Amendment 5

**What was run.** 6 backtests, all in `R9 Sector` (40439778), on the same compile (`08891940a3be…`, compiled at 16:54:43), LEAN 2.5.0.0.18319; all finished, none failed and none was voided. The 2 trial runs and 4 main runs of the list were all run, and nothing outside the list was added. The three files uploaded to the project: `main.py` `ac75026d197b…`, `r9c/sector.py` `b228848e76fd…`, `r9c/sector_ml.py` `cd37978d788a…` (read back and compared after the upload).

| Item | Label@window | Sector option | QC backtest | Submitted | Run time |
|---|---|---|---|---|---|
| Trial | `M3ck`@`ckm` | `S2n15eq` | `420a544e` | 16:54:48 | 46 s |
| Trial | `M4ck`@`ckm` | `S2n15en` | `ea9c429e` | 16:55:01 | 56 s |
| Group 1 (F3) | `M1`@`IS` | `S3n15` | `18f9fabc` | 16:57:00 | 6.9 min |
| Group 2 | `M2`@`IS` | `S2n15` | `d0314aa4` | 16:57:12 | 7.3 min |
| Group 3 | `M3`@`IS` | `S2n15eq` | `1f5e19d6` | 17:04:43 | 8.9 min |
| Group 4 | `M4`@`IS` | `S2n15en` | `ef6b05e2` | 17:04:56 | 9.7 min |

Nodes: counted before every submission; at most 2 of this account's were running at a time; `M1` and `M2` ran first, and the next one was submitted only when one had finished. `R9 F3 Final`, `R8 F2 Paper` and `R8 F2 Final` were not touched.

**The numbers of the four groups** (2015-01-02 to 2019-12-31, each run on its own; numbers only, nothing adopted):

| Group | Period return | Annual return | Sharpe | Maximum drawdown | Average stock exposure | Annual turnover | Fees (USD) | Final value (USD) |
|---|---|---|---|---|---|---|---|---|
| Group 1 (F3) | +86.08% | 13.25% | 0.959 | 17.1% | 90.8% | 1.39× | 272,114 | 18,608,282.42 |
| Group 2 | +91.18% | 13.86% | 0.994 | 16.6% | 90.4% | 1.53× | 314,714 | 19,117,513.36 |
| Group 3 | +76.44% | 12.05% | 0.953 | 13.1% | 93.3% | 1.40× | 260,266 | 17,644,072.86 |
| Group 4 | +68.53% | 11.02% | 0.867 | 13.3% | 93.3% | 2.75× | 430,669 | 16,853,444.15 |
| SPY | +72.83% | 11.58% | 0.817 | 19.3% | 100% | — | — | — |

The model: in 12 of the 20 fits all seven coefficients are zero (the alpha chosen is 0.01 in each of them); the other 8 (the years 2017 and 2018) chose 0.001; in 36 of the 60 rebalance months the predictions are all the same (every month of 2015, 2016 and 2019); the rank IC is defined in 24 months, mean -0.030, above 0 in 10 months. Neither of the two errors ("the fit does not converge", "fewer than 5 eligible ETFs") appeared.

**Results of the seven checks of Section 5.**

1. All local tests pass: `test_sector.py` 19 cases, `test_sector_ml.py` 6 cases, `test_f3_main.py`.
2. Both trial runs finished without an error; the self-check of the monthly records found 0 problems; in `M3ck` all four months have nine sectors at 1 ÷ 9 each; in `M4ck` both fits have all coefficients zero, and its daily returns and monthly holdings are the same as `M3ck`'s item by item.
3. In the four main backtests the monthly list fingerprint differs in 0 months; the fills common to each of the six pairs of backtests were compared order by order, and the fill price differs in 0 orders (common orders: 614, 416, 390, 885, 835, 1239); 0 cases of one ticker at one time mapping to two security ids.
4. `M1` against `F3w`@`IS` of 12-05 (`ea2998f4`): the JSON of the daily returns, the monthly records and the daily returns of BIL and SPY is the same item by item, the final value is 18,608,282.42 in both; all 1573 fill prices are the same (two rows of the order table have swapped places: two orders of 2018-08-01 at the same time and of the same quantity; after sorting the tables are identical). The result payloads differ in only two places: the label name I gave, and the diagnostic figure "average market-cap rank of the holdings", 32.564539 against 32.566871 (market cap does not enter the rules). So the engine has not changed for the existing versions, and the platform data F3 uses in this window did not change from 12-05 to 12-08; the LEAN version went from 2.5.0.0.18312 to 2.5.0.0.18319.
5. The table of the model is in Section 5 of the report. The months with the same prediction for every sector agree year by year with the table our teammate published (every month of 2015, 2016, 2019; no month of 2017, 2018); the eligible ETFs, 9 up to the rebalance of 2016-10, 10 from 2016-11, 11 from 2019-07, also agree with his.
6. In the 36 months with the same prediction for every sector, the sector weights and slots of `M4` are all the same as those of `M3`; the first rebalance day with predictions that are not all the same is 2017-01-03, and before it the two groups' holdings are the same month by month and their daily returns the same day by day. The self-check of the monthly records of `M3` and `M4`, 60 months each, found 0 problems; in no month is a sector left out, and in no month is there a part that could not be placed and was kept as cash.
7. Backtest ids, LEAN version and submission times are recorded in `attempts_C.csv` (rows 99 to 104). Orders in sector ETFs in the order tables of Groups 3 and 4: 0.

**Where it differs from what Amendment 5 says, and what was settled along the way** (all except item 8 happened before any main result was seen):

1. **How nodes are counted.** The page function used for submitting at first counted "all running backtest nodes of the organisation", and blocked itself at the first trial submission: the organisation's 10 backtest nodes are shared by several people, and 3 were taken by others at that moment. It was changed to count only this account's (the node's user name begins with the account's name, recognised the same way as in the earlier scripts); the limits did not change (no more than 3 on this account, no more than 2 of my own). The change was made before any submission.
2. **`rank_budget` raises one more error that Amendment 5 did not mention.** Besides "fewer than 5 raises an error", our teammate's function also raises an error when the largest weight exceeds 25% (with no ties, that is fewer than 8 eligible). It was copied as it is. In this round the eligible ETFs were never fewer than 9, and it was not triggered.
3. **How `sector.py` was changed.** Amendment 5 says "`plan` gets one optional argument"; what was done is that the sector weights given from outside are put in the version's configuration (`cfg["ext"]`); the argument list of `plan` did not change, and neither did the line in `main.py` that calls `plan`. A branch for `eq` / `en` was added in `plan` before the former `if src == "spy"`, which itself became an `elif`. The results of the thirteen existing versions are the same item by item (local test).
4. **Number of local tests.** `test_sector.py` went from 16 to 19 cases (3 new); in 3 old cases the hard-coded "number of versions in the version table" was changed accordingly (13 → 15, or the two new versions are skipped); what they test did not change.
5. **The bundle brought back.** Amendment 5 does not fix a format. A packing function with the same content as before was written first (`bundle5`, v = 7); it would have needed five or six chunks for the four groups and was not used; while the main backtests were running a compact `bundle6` (v = 8) was written instead: `M1` carries no daily data (the page first checked item by item that it is identical to `F3w`@`IS` of 12-05; locally the copy in `bundle_W_win.json` is used, and the bundle records the hash), what `M4` shares with `M3` is not carried twice, and holdings carry only ticker, sector and weight (the two columns dollar-volume rank and rank inside the sector are not carried). The daily data of the two trial runs were not brought back; the results of their checks were. `bundle6` was installed on the page only after it had been written into the file (file hash `d6499f00bd6b…`).
6. **Three functions on the page** (the self-check of the monthly records `chk5`, the queue `pump5`, `auto5`) were first typed directly on the page during the trial runs and afterwards added unchanged to `qc_page_c9.js`.
7. **Definition of annual turnover.** Amendment 5 says "one-sided stock traded value ÷ average portfolio value ÷ years"; the report uses the item the engine itself records: (stock purchases + stock sales) ÷ 2 ÷ average portfolio value ÷ years, without BIL.
8. **Tables in the report beyond the list** (not listed in Section 6 of Amendment 5; all are descriptions computed from the same batch of data brought back, with no new backtest): average stock exposure by year, average number of names per sector, the average weight the model gives each sector in the months with predictions that are not all the same, the pairwise overlap of the four groups, the correlations of daily returns, the period returns of Groups 3 and 4 in three stretches (2015–2016, 2017–2018, 2019), and where the one stock that differs between the two groups in 2019 comes from. These were added after the results had been seen.
9. **Group 3 against Group 2 differs in two things** (already stated in Section 2 of Amendment 5); "eleven sectors at equal weight from start to end" was not run in this round.

**Not done.** Anything after 2020, the course's five out-of-sample / stress windows, any parameter grid or fifth group; the main version, `round9/f3/` and `final_report_f3/` were not changed; nothing was uploaded to GitHub and our teammate's repository was not touched; no prices were exported.

**Files.** The report; the tables `tables/r9c_ml_*`; the data `data/r9_c/bundle_M.json` (SHA-256 of the JSON text `13bb46c4b08c…`), `a5_page_meta.json`, `daily_M_IS.csv.gz`, `holdings_M_IS.csv.gz`, `ml_M4_monthly.csv`; the code `code/qc_R9_C/r9c/sector_ml.py`, `sector.py`, `main.py`, and in `code/r9_c/` the files `make_main.py`, `test_sector.py`, `test_sector_ml.py`, `qc_page_c9.js`, `analyze_m.py`, `report_m_notes.py`, `report_m.py`, `report_m_template.md`, `attempts_add_a5.py`.

## Addendum to Amendment 5 (2026-12-08 17:50): the same four groups, with 2010–2019 continuous and the two stress windows added. Exploration; the main version is not changed. Written before the code was changed and before any backtest of this batch was submitted

**Origin.** Passed on by the main session on 12-08. The main session had checked the results of Amendment 5; the request after they had been read, as it was given: "Why was 2010 to 2014 not run? Run all of it, and run the stress windows for me to see as well." The four groups do not change (`M1` F3, `M2` eleven sectors by dollar volume, `M3` the sectors whose ETF is eligible at equal weight, `M4` the same sectors with rank weights from the model); the stock-selection engine, timing, costs, slots and weight formula are all those of Amendment 5; this addendum only adds periods, and states where the sector weights of Group 4 come from in those periods. The main version is still F3, nothing is adopted, and only numbers are set out.

**Numbers already seen before this addendum was written.** The four groups of Amendment 5 (2015-01-02 to 2019-12-31, each run on its own): `M1` 13.25% / 0.959 / 17.1%, `M2` 13.86% / 0.994 / 16.6%, `M3` 12.05% / 0.953 / 13.1%, `M4` 11.02% / 0.867 / 13.3%; in 12 of the model's 20 fits all coefficients are zero, and in 36 of 60 months the predictions are all the same. The numbers of `S3n15` and `S2n15` in the continuous 2010–2019 backtests of the exploration round of 12-05, and the numbers of F3 run on its own in the two stress windows (Amendment 4). The numbers of the ETF portfolio for 2010–2019 in our teammate's report. Not seen: any number of Groups 3 and 4 in these periods; Group 2 run on its own in the two stress windows; any number of the momentum rank in 2010–2014.

### 1. The list (fixed, none added, none removed)

| Window | Period | Start | The four groups, once each |
|---|---|---|---|
| `T10` | 2010-01-01 to 2019-12-31 (first trading day 2010-01-04) | Ten years continuous, one backtest | `M1`, `M2`, `M3`, `M4` |
| `covid` | 2020-02-01 to 2020-08-01 (2020-02-03 to 2020-07-31) | On its own from cash | As above |
| `lday` | 2025-01-01 to 2025-07-01 (2025-01-02 to 2025-07-01) | On its own from cash | As above |

12 main backtests, one batch, one compile. All three windows already exist in the engine (`T10` is the ten-year window of Round 9 stage A; `covid` and `lday` are the course's two stress windows, with the same dates as in the F3 report). Two trial runs: `M3ck`, `M4ck`, window `ck` (2010-01-01 to 2010-12-31, the existing trial window), to look first at the eligibility of the ETFs at the start of 2010 and at the new path of the momentum fallback. The stress windows are only six or seven months long and get no separate trial run.

`M1` and `M2` were each run once on `T10` on 12-05 (`S3n15g` `4065d25a`, `S2n15g` `882474b7`), and `M1` was run in the two stress windows on 12-05 (`F3w`@`covid` `1e4697e9`, `F3w`@`lday` `452edbeb`); they are rerun in this batch so that the four groups use the platform data of the same day. Nothing outside the list: the three out-of-sample windows are not run, no group is added, nothing is tuned.

In the report the decade is shown in three stretches: 2010–2014, 2015–2019 and the ten years, all cut out of the same continuous backtest (the 2015–2019 stretch is not the standalone backtest of Amendment 5: its starting holdings, the retention rule and the state of the volatility cap all carry on from the first five years; where both are shown, it is stated which is which). The two stress windows are for reference only.

### 2. Where the sector weights of Group 4 come from in each period

- **Rebalance day before 2015-01-01 (the first 60 months of `T10`, and the trial runs): a momentum rank, not Elastic Net.** Our teammate's model has enough training and validation data only from 2015 (validation years start in 2013, and at least two folds are needed); in his experiment these five years use a "momentum fallback": in `main.py`, days without a model prediction go through `rank_budget(row['momentum'])`, that is, the same rank-weight formula applied to a momentum score; his `protocol.md` says "2010–2014 … uses the original 126-session momentum fallback". The `momentum` score itself is a frozen input of his previous study (QC project 40672265, `ml-abcd-v1/input.json`), and the code that computes it is not on this branch (on 12-08 `main.py`, `policy.py`, `qc_prepare.py`, `challengers.py`, `base_analysis.py`, `audit/verify_inputs.py`, `README.md` and `REPRODUCTION.md` were gone through read-only in Chrome; all of them only refer to it and none computes it). **So what follows is my reading**: score = the ETF's return on adjusted closes over 126 trading days minus SPY's return over the same days (this is `mom126_excess`, one of the model's seven features; on a given day the same number is subtracted from every ETF, so the ranking is the same as that of the "126-trading-day return" itself); the signal day follows F3 (the last close of the previous month); eligibility is as for the model (at least 252 closes, all seven features computable); weight = 2 × (rank − 1) ÷ (n × (n − 1)), ranked from low to high, ties get the average rank. Details that cannot be read (whether he skips the most recent month, whether it is the same kind of adjusted price) are settled by the most literal reading, and no other variant is tried. The report says it plainly: Group 4 in 2010–2014 is a momentum rank, and in these five years "Group 4 minus Group 3" measures a momentum rank against equal weight, not machine learning against equal weight.
- **Rebalance day from 2015-01-01 to 2019-12-31: Elastic Net, word for word as in Amendment 5.** The training sample depends only on dates (month-end rows from 2010 whose target ended before the fit date), not on the day the backtest starts, so the 20 fits of the continuous run should be on the same samples as the 20 of Amendment 5.
- **From 2020 (the two stress windows): the model goes on being fitted every quarter under the same rules.** Expanding window, training sample from 2010, validation years from 2013 to the last full year before the fit date, the same three values of alpha. The window is run on its own, but the model uses all history up to the fit date (data are taken from 2009-01-01); it is not trained from the start of the window. Three fits in the `covid` window: the first quarter of 2020 (fit date 2020-01-02, before the start of the window, training sample only what ended before that day), the second quarter (2020-04-01), the third quarter (2020-07-01); three in the `lday` window: 2025-01-02, 2025-04-01, 2025-07-01. By then XLRE and XLC both have a full 252 closes, so Groups 3 and 4 should have 11 sectors.
- **Group 3**: the rule is unchanged, equal weight across the sectors whose ETF is eligible that month.

### 3. Whether the ETFs are eligible at the start of 2010

ETF data are taken from 2009-01-01, and 2009 is used only to warm up the features. 2009 has 252 trading days, and the signal day of the rebalance of 2010-01-04 is 2009-12-31: if the 9 old ETFs have no missing day in 2009 on the platform, that day is exactly the 252nd close and all 9 are eligible; with one day missing it would be a month later. The month from which 9 are actually eligible is taken from the monthly records of the trial runs and the main backtests and is listed in the report. What is to be done is fixed in advance:

- A sector that is not eligible does not take part that month (the rule of Amendment 5).
- **A month with 0 eligible ETFs**: Groups 3 and 4 hold no stocks that month and everything goes into BIL (the engine's same rule for idle money, target 99%); the next month is rebalanced as usual. That month has no sector-weight record, and an event is recorded.
- With 1 to 4 eligible: as in Amendment 5, an error is raised and the work stops and reports (our teammate's `rank_budget` raises an error with fewer than 5 sectors); the settings are not changed to get around it.

### 4. Changes to the engine (additions only)

- `r9c/sector_ml.py`: the constant `PREDICT_START` is added (2015-01-01, the constant of the same name in our teammate's `model.py`), and the function `momentum_scores` (the `mom126_excess` of the eligible ETFs). The existing functions are not changed by a character.
- `main.py` (two entries added to `make_main.py`): in the step that sets the sector weights, Group 4 uses the momentum score when the rebalance day is before `PREDICT_START` (the monthly record has `mom=1` and no fit date); with 0 eligible ETFs it returns empty sector weights, and the rebalance step clears the stock targets and puts everything into BIL. When the rebalance day is in 2015 or later and the eligible ETFs are not 0, every statement run is the same as in Amendment 5. The local test requires: with these two entries taken out, the file is character for character the engine of Amendment 5 (`ac75026d…`); with the seven entries of Amendment 5 taken out as well, it is character for character the engine of the addendum to Amendment 4 (`cf41ec80…`).
- Rank IC: the same code as in Amendment 5; in the momentum months it is the rank correlation between the momentum scores and the excess returns actually realised over the following 21 trading days; the report shows 2010–2014 (momentum) and 2015 onwards (the model) separately.

### 5. Checks (written in advance)

1. All local tests pass (the existing ones + the new ones).
2. Both trial runs finish without an error; the number of eligible ETFs in every month of 2010 is listed; in `M4ck` every month is a momentum rank; the sector weights in the monthly records can be recomputed from the recorded scores with the formula; the slots add up to 15, and a sector with weight 0 has no slot; in `M3ck` every eligible sector has 1 ÷ n.
3. Whether the batch is on one set of data: within each window the monthly list fingerprints of the four backtests must be the same; fill prices are compared order by order on "security id, order time, order type" and must be the same.
4. The existing versions were not changed: `M1`@`T10` against `S3n15g`@`T10` of 12-05, `M2`@`T10` against `S2n15g`@`T10`, `M1`@`covid` and `M1`@`lday` against `F3w` of 12-05, on daily returns, monthly holdings and fill prices. The same means neither the engine nor the data changed; if they differ, write exactly where; the four groups still use the numbers of this batch and the old runs are not rerun.
5. The model: for the 20 fits of `M4`@`T10` in 2015–2019, the hash of the training rows, alpha and coefficients next to those of `M4`@`IS` of Amendment 5; the predictions of these 60 months next to each other as well. By the rules they should be the same; if they are not, it is written as it is. For the 6 fits of the stress windows: alpha, whether all coefficients are zero, training rows, number of validation folds.
6. In the months where all predictions are the same, the sector weights and slots of `M4` must be those of `M3` (in the continuous run the two groups' earlier holdings already differ, so the holdings are no longer required to be the same month by month).
7. Backtest ids, LEAN version and run dates are all recorded. Nodes: no more than 3 at a time on the account and no more than 2 of my own, counted before every submission. Work only in `R9 Sector` (40439778); `R9 F3 Final` (40528275), `R8 F2 Paper` (40430674) and `R8 F2 Final` (40169823) are not touched.

If the model raises an error (no convergence, 1 to 4 eligible ETFs, fewer than two validation folds), the work stops and reports, and the settings are not changed. If it is a fault of the newly added code itself (nothing to do with the rules), it is fixed, written into the record, that run is voided, and the same label is run again.

### 6. Output (numbers only)

New sections are added after the existing ones of the report, whose content is not changed; "The numbers first" at the top gets the four groups in the new periods.

- The decade: three stretches, 2010–2014, 2015–2019 and the ten years, annual return / Sharpe / maximum drawdown and period return of the four groups and SPY; returns by year; average stock exposure, turnover and fees of each stretch.
- The two stress windows: period return / Sharpe / maximum drawdown of the four groups and SPY, average stock exposure, turnover, fees.
- Group 4: the number of months in which the model gives the same prediction (by year); rank IC, 2010–2014 (momentum rank) and 2015–2019 (the model) shown separately, the stress windows separately again; the alpha of each fit and whether all its coefficients are zero.
- The number of eligible ETFs each month, and the month from which there are 9.
- No "works / does not work", no recommendation, no "pass / fail".

### 7. What is not done

As in Section 7 of Amendment 5; in addition, the three out-of-sample windows are not run. When it is done, Record 13 is appended to this protocol.

## Record 13 (2026-12-08 18:41): what was actually done under the Addendum to Amendment 5

**What was run.** 14 backtests, all in `R9 Sector` (40439778), on the same compile (`ffdad45709bb…`), LEAN 2.5.0.0.18319; all finished, none failed and none was voided, the model raised no error (no failure to converge, no month with 1 to 4 eligible ETFs, no validation with fewer than two folds), and there was no month in which no ETF was eligible. The 2 trial runs and 12 main runs of the list were all run, and nothing outside the list was added. The two files uploaded to the project: `main.py` `ebe9fa6992a7…`, `r9c/sector_ml.py` `98dc7f64d6b4…` (read back after the upload, identical character for character); `r9c/sector.py` was not changed (`b228848e76fd…`).

| Item | Label@window | Sector option | QC backtest | Submitted | Run time | This account's nodes running before the submission |
|---|---|---|---|---|---|---|
| Trial | `M3ck`@`ck` | `S2n15eq` | `3de1effc` | 17:51:11 | 1.8 min | 0 |
| Trial | `M4ck`@`ck` | `S2n15en` | `dd536824` | 17:51:28 | 2.0 min | 1 |
| Group 4 | `M4`@`covid` | `S2n15en` | `62f9d8ee` | 17:54:07 | 1.4 min | 0 |
| Group 3 | `M3`@`covid` | `S2n15eq` | `104f2b61` | 17:54:21 | 1.1 min | 1 |
| Group 4 | `M4`@`lday` | `S2n15en` | `565d6528` | 17:55:56 | 1.3 min | 0 |
| Group 3 | `M3`@`lday` | `S2n15eq` | `1fadefbe` | 17:56:12 | 1.5 min | 1 |
| Group 1 (F3) | `M1`@`covid` | `S3n15` | `f9e9c24b` | 17:57:56 | 1.2 min | 1 |
| Group 2 | `M2`@`covid` | `S2n15` | `d45b1eaf` | 17:58:12 | 1.2 min | 1 |
| Group 1 (F3) | `M1`@`lday` | `S3n15` | `4dc60b2d` | 17:59:55 | 1.2 min | 0 |
| Group 2 | `M2`@`lday` | `S2n15` | `4efae35e` | 18:00:10 | 1.5 min | 1 |
| Group 4 | `M4`@`T10` | `S2n15en` | `53db8bd5` | 18:01:58 | 7.5 min | 0 |
| Group 3 | `M3`@`T10` | `S2n15eq` | `4ea25b4f` | 18:02:11 | 13.8 min | 1 |
| Group 2 | `M2`@`T10` | `S2n15` | `d628e8b4` | 18:09:56 | 15.6 min | 1 |
| Group 1 (F3) | `M1`@`T10` | `S3n15` | `9ac15381` | 18:16:36 | 16.5 min | 1 |

Nodes: counted before every submission; at most 2 of this account's were running at a time, all in `R9 Sector`; the queue was submitted by a 40-second timer on the page, which released the next one only when fewer than 2 of this account's were running. `R9 F3 Final`, `R8 F2 Paper`, `R8 F2 Final`, `PT price check` and `R9 Ten Year` were not touched.

**The numbers of the four groups** (numbers only, nothing adopted). Ten years continuous, the three stretches all cut out of the same backtest:

| Period | Group | Period return | Annual return | Sharpe | Maximum drawdown | Average stock exposure | Annual turnover | Fees (USD) |
|---|---|---|---|---|---|---|---|---|
| 2010–2014 | Group 1 (F3) | +102.44% | 15.17% | 1.168 | 11.4% | 93.8% | 1.26× | 240,594 |
| 2010–2014 | Group 2 | +87.39% | 13.41% | 0.974 | 16.2% | 87.8% | 1.50× | 303,983 |
| 2010–2014 | Group 3 | +75.64% | 11.94% | 0.908 | 15.3% | 90.8% | 1.30× | 250,947 |
| 2010–2014 | Group 4 | +77.37% | 12.16% | 0.914 | 15.0% | 91.0% | 2.98× | 483,535 |
| 2010–2014 | SPY (reference) | +104.10% | 15.36% | 0.980 | 18.7% | 100% | — | — |
| 2015–2019 | Group 1 (F3) | +88.76% | 13.57% | 0.979 | 17.1% | 90.7% | 1.33× | 546,917 |
| 2015–2019 | Group 2 | +90.42% | 13.77% | 0.987 | 16.6% | 90.3% | 1.49× | 576,826 |
| 2015–2019 | Group 3 | +75.19% | 11.89% | 0.941 | 13.2% | 93.3% | 1.34× | 438,808 |
| 2015–2019 | Group 4 | +68.14% | 10.97% | 0.863 | 13.3% | 93.3% | 2.74× | 761,487 |
| 2015–2019 | SPY (reference) | +72.83% | 11.58% | 0.817 | 19.3% | 100% | — | — |
| Ten years | Group 1 (F3) | +282.12% | 14.37% | 1.073 | 17.1% | 92.2% | 1.31× | 787,510 |
| Ten years | Group 2 | +256.82% | 13.59% | 0.980 | 16.6% | 89.1% | 1.49× | 880,809 |
| Ten years | Group 3 | +207.70% | 11.92% | 0.921 | 15.3% | 92.0% | 1.33× | 689,755 |
| Ten years | Group 4 | +198.23% | 11.57% | 0.888 | 15.0% | 92.2% | 2.83× | 1,245,022 |
| Ten years | SPY (reference) | +252.75% | 13.46% | 0.902 | 19.3% | 100% | — | — |

The two stress windows, each run on its own:

| Window | Group | Period return | Sharpe | Maximum drawdown | Average stock exposure | Annual turnover | Fees (USD) | Build day |
|---|---|---|---|---|---|---|---|---|
| Covid stress | Group 1 (F3) | +1.90% | 0.262 | 15.0% | 54.4% | 3.46× | 53,079 | 2020-02-04 (late build) |
| Covid stress | Group 2 | -4.84% | -0.445 | 19.5% | 48.6% | 3.64× | 51,715 | 2020-02-04 (late build) |
| Covid stress | Group 3 | -5.69% | -0.568 | 19.4% | 48.5% | 3.37× | 47,673 | 2020-02-04 (late build) |
| Covid stress | Group 4 | -5.69% | -0.568 | 19.4% | 48.5% | 3.37× | 47,673 | 2020-02-04 (late build) |
| Covid stress | SPY (reference) | +2.53% | 0.322 | 33.7% | 100% | — | — | — |
| Liberation Day stress | Group 1 (F3) | +2.66% | 0.153 | 13.0% | 58.7% | 2.55× | 42,040 | 2025-01-02 |
| Liberation Day stress | Group 2 | +2.43% | 0.127 | 13.8% | 63.1% | 2.80× | 44,752 | 2025-01-02 |
| Liberation Day stress | Group 3 | +3.59% | 0.261 | 15.5% | 76.8% | 2.65× | 40,167 | 2025-01-02 |
| Liberation Day stress | Group 4 | +3.59% | 0.261 | 15.5% | 76.8% | 2.65× | 40,167 | 2025-01-02 |
| Liberation Day stress | SPY (reference) | +6.02% | 0.428 | 18.8% | 100% | — | — | — |

The sector weights of Group 4: the first 60 months of the ten-year backtest (2010-01 to 2014-12) are a momentum rank, the last 60 months are Elastic Net; the eligible ETFs are 9 from the first rebalance (2010-01-04, signal day 2009-12-31), 10 from 2016-11, 11 from 2019-07; 11 in the two stress windows. Months in which all scores are the same: 36 in the ten-year backtest (every month of 2015, 2016 and 2019), all 6 months of the Covid window, all 7 months of the Liberation Day window — the 6 fits used in the two stress windows all chose alpha 0.01 and have all seven coefficients zero, so in these two windows the holdings, daily returns and final values of Group 4 and Group 3 are exactly the same. Rank IC: the momentum rank (2010–2014) is defined in 60 months, mean -0.028, above 0 in 28 months; Elastic Net (2015–2019 of the continuous run) is defined in 24 months, mean -0.030, above 0 in 10 months (the same month by month as in the standalone run); in the stress windows it cannot be computed in any month.

**Results of the seven checks of Section 5.**

1. All local tests pass: `test_sector.py` 20 cases, `test_sector_ml.py` 9 cases, `test_f3_main.py`. With the two entries added this time taken out, `main.py` is character for character the engine of Amendment 5; with the seven entries of Amendment 5 taken out as well, it is character for character the engine of the addendum to Amendment 4.
2. Both trial runs finished without an error. The eligible ETFs are 9 in all 12 months of 2010; `M4ck` is a momentum rank in all 12 months, with 0 fits; the self-check of the monthly records (the sector weights can be recomputed from the recorded scores with the formula, the slots add up to 15, a sector with weight 0 has no slot, every eligible sector of `M3ck` has 1 ÷ n) found 0 problems for both `M3ck` and `M4ck`; the list fingerprints of the two trial runs differ in 0 months, of the 261 fills they have in common the price differs in 0, and there are 0 orders in sector ETFs.
3. Months in which the list fingerprints of the four backtests of a window differ: `T10` 0, `covid` 0, `lday` 0. The fills common to each of the six pairs of backtests were compared order by order, and the fill price differs in 0 orders (common orders: `T10` 1,180, 855, 847, 1,791, 1,713, 2,165; `covid` 91, 57, 57, 203, 203, 309; `lday` 105, 62, 62, 128, 128, 223); 0 cases of one ticker at one time mapping to two security ids.
4. `M1`@`T10` against `S3n15g` of 12-05 (`4065d25a`), `M2`@`T10` against `S2n15g` (`882474b7`), `M1`@`covid` against `F3w` (`1e4697e9`), `M1`@`lday` against `F3w` (`452edbeb`): dates, daily returns, the daily returns of BIL and SPY, daily stock exposure and the monthly records are all the same, and the final values are the same (38,212,266.04; 35,682,071.78; 10,190,072.22; 10,265,600.04); fill prices are the same order by order (3,119, 3,453, 292 and 220 orders). That is, the existing part of the engine and the platform data of these four windows did not change from 12-05 to 12-08.
5. The 20 fits of `M4`@`T10` in 2015–2019 against `M4`@`IS` of Amendment 5: the hash of the training rows is the same in all 20, alpha and coefficients are the same in all 20; among the 60 months, eligible ETFs, predictions, sector weights and slots differ in 0 months (the sector weights and slots of Group 3 also differ in 0 months). Months in which the target holdings differ between the two ways of running: Group 1 14 (up to 2016-02), Group 2 6 (up to 2015-06), Group 3 7 (up to 2015-07), Group 4 1 (2015-01); after that the target holdings are the same every month. The 6 fits of the stress windows: `covid`, fit dates 2020-01-02, 04-01, 07-01, training rows 1104, 1148, 1181, 7 validation years; `lday`, fit dates 2025-01-02, 04-01, 07-01, training rows 1764, 1797, 1830, 12 validation years; all 6 chose 0.01 and have all coefficients zero.
6. In the months in which all scores are the same (36 in the decade, 6 in the Covid window, 7 in the Liberation Day window), the sector weights and slots of `M4` are all the same as those of `M3`. In the ten-year backtest the target holdings of the two groups are also fully identical in 18 of these 36 months (5 in 2015, 12 in 2016, 1 in 2019); in the other months 1 of the 15 names differs (the two groups came into these months holding different stocks, and "names held last month are kept first" makes each keep different ones); this item, as written in advance, does not require the holdings to be the same month by month. The self-check of the monthly records of `M3` and `M4`, 266 months in the three windows together, found 0 problems, and in no month is a sector left out.
7. Backtest ids, LEAN version and submission times are recorded in `attempts_C.csv` (numbers 105 to 118). Orders in sector ETFs in the order tables of Groups 3 and 4: 0.

**Where it differs from what the "Addendum to Amendment 5" says, and what was settled along the way.**

1. **The time in the title of the addendum.** The title says 17:50, an estimate made when writing began; the file was actually written at 17:46:37. The order of events: the addendum to the protocol 17:46:37 → `sector_ml.py` and `make_main.py` changed and `main.py` regenerated 17:46:59 to 17:47:34 → the page script `qc_page_c10.js` 17:50:17 → upload and compile 17:50:50 → first submission (trial run) 17:51:07. That the addendum was written before the code was changed and before the submissions does not change.
2. **Order of submission.** The addendum does not fix an order. What was actually queued: the two stress windows first (in each window `M4`, `M3`, then `M1`, `M2`), the decade afterwards (`M4`, `M3`, `M2`, `M1`). The results of Groups 3 and 4 in the stress windows were seen while the ten-year backtests were still running; no setting was changed after seeing them, and the four ten-year runs had been put in the queue before they were seen.
3. **The bundle brought back.** The addendum does not fix a format. A newly written `bundle7` (v = 9) was used: `M1` carries no daily data and no monthly records in any of the three windows (the page first compared it item by item with the 12-05 backtest of the same rules, identical; locally the copy brought back on 12-05 is used, and the backtest id and hash are checked when it is read); the monthly holdings of `M2`@`T10` use the local copy of `S2n15g`; the 20 fits of `M4`@`T10` are the same as in Amendment 5, the bundle records only that, and the table uses the 20 fits in `bundle_M.json`. It was read back in three chunks, and the SHA-256 of the JSON text, `032c712c2233…`, matches. The daily data of the two trial runs were not brought back; the results of their checks were.
4. **Turnover and fees by stretch.** The engine records only the cumulative totals of the whole backtest. To split them into 2010–2014, 2015–2019 and the single years, the cumulative fees and cumulative traded value at 10:00 on the first rebalance day of each year are subtracted from one another; annual turnover = (stock purchases + stock sales) of the stretch ÷ 2 ÷ the average portfolio value of the stretch ÷ years. The numbers for the ten years agree with what the engine itself records.
5. **Tables in the report beyond the list** (not listed in Section 6 of the addendum; all are descriptions computed from the same batch of data brought back, with no new backtest): the tables of one group minus another, average stock exposure and turnover by year, 2015–2019 cut out of the continuous run next to the standalone run of Amendment 5, the month-by-month comparison of the target holdings of the two ways of running, average sector weights by stretch, the overlap of the holdings of Group 4 and Group 3, the difference between the two groups' returns on the first trading day of the year.
6. **Two page operations used for waiting timed out or lost their connection** (around 18:12 and around 18:14; both were only waiting and reading progress, with no submission). Progress was read again afterwards: the queue timer was running as usual, and the backtest list had exactly the 14 runs of this batch, with no duplicate submission.
7. **After the ten-year backtests of `M3` and `M4` had finished, their monthly records and check results were looked at first**, while the ten-year backtests of `M2` and `M1` were still running; nothing was changed because of it.

**Not done.** The three out-of-sample windows, any new group, any parameter grid; the main version, `round9/f3/` and `final_report_f3/` were not changed; nothing was uploaded to GitHub and our teammate's repository was not touched; no prices were exported; no backtest was deleted.

**Files.** The report (Sections 10 to 16 and the lines added to "The numbers first"; Sections 1 to 9 are character for character as they were when Amendment 5 was finished); the tables `tables/r9c_ml2_*`; the data `data/r9_c/bundle_M2.json`, `a5b_page_meta.json`, `daily_M_T10.csv.gz`, `daily_M_covid.csv.gz`, `daily_M_lday.csv.gz`, `holdings_M_<window>.csv.gz`, `ml_M4_monthly_<window>.csv`; the code `code/qc_R9_C/r9c/sector_ml.py`, `code/qc_R9_C/main.py`, `code/r9_c/make_main.py`, `qc_page_c10.js` (`f8f988d54559…`), `analyze_m2.py`, `report_m2.py`, `report_m2_notes.py`, `report_m2_template.md`, `attempts_add_a5b.py`; the attempt log `attempts_C.csv`.

### Correction to Record 13 (2026-12-08 18:41; the text above is not changed, the correction is written here)

1. The sentence on the order of submission in item 2 of "Where it differs from what the addendum says" is not accurate. The accurate order is that of the submission times in the table at the top of Record 13: Groups 4 and 3 of the two stress windows first (`M4`@`covid`, `M3`@`covid`, `M4`@`lday`, `M3`@`lday`), then Groups 1 and 2 of the two stress windows (`M1`@`covid`, `M2`@`covid`, `M1`@`lday`, `M2`@`lday`), and the decade last (`M4`, `M3`, `M2`, `M1`). The 12 runs were put in the queue in one go, before any main backtest had produced a result.
2. The last sentence of check 4 says more than was shown. What was compared is this: these four backtests and the 12-05 backtests of the same rules are the same item by item in dates, daily returns, monthly records and fill prices. What can be said is that the existing part of the engine has not changed and that the platform data used by these four backtests have not changed; whether other data on the platform changed was not compared here.
