# Round 10 (exploration): our teammate's Elastic Net sector scores on F3's stock engine — four groups side by side

> Run on 2026-12-08. Numbers only: no recommendation and no "pass / fail". **The main version of the project is still F3, and nothing was adopted in this round.**

## What this is

On branch `research/sector-ml-gbdt-hrp-20261208` of this repository our teammate compares ways of weighting the SPDR sector ETFs, among them an Elastic Net model that scores the sectors every month. This round takes that model as it is, lets its scores set the **sector weights**, and hands those weights to F3's stock-selection engine, which then buys individual stocks as F3 does. Three other groups are run next to it so that the numbers can be read against something.

F3's rules and its delivered engine are not repeated here. They are on the repository's `round9` branch: `round9/f3/README.md` (rules and headline results), `round9/f3/code/main.py` (the single-file engine) and `final_report_f3/` (the report). This branch is cut from `round9`.

## The four groups

| Group | Label | Which sectors | How the sector money is split |
|---|---|---|---|
| Group 1 (F3) | `M1` | Five: Technology, Communication Services, Consumer Defensive, Healthcare, Utilities | By each sector's share of 63-day dollar volume |
| Group 2 | `M2` | All eleven | As above |
| Group 3 | `M3` | Those of the eleven whose sector ETF is eligible that month | Equal weight |
| Group 4 | `M4` | Same as Group 3 | Rank weights from the model's scores: 2 × (rank − 1) ÷ (n × (n − 1)) |

Everything else is F3's and is the same in all four groups: 15 names, the same candidate pools, composite score and retention rule, money inside a sector split by dollar volume, no stock above 20% of the stock book, the 15% volatility cap, idle money in BIL, monthly rebalance decided at 10:00 on the first trading day and filled at that day's close, 10 basis points a side, USD 10 million, no credit-spread switch. An ETF is eligible when it has 252 closes and its seven features can be computed, so Real Estate joins Groups 3 and 4 in 2016-11 and Communication Services in 2019-07.

## Results

Period return / annual return / Sharpe / maximum drawdown are after costs. SPY is buy and hold over the same days, as a reference. Annual turnover is one-sided, stocks only.

**2015-01-02 to 2019-12-31, each group run on its own from cash** (the in-sample window of the course)

| Group | Period return | Annual return | Sharpe | Maximum drawdown | Average stock exposure | Annual turnover | Fees (USD) |
|---|---|---|---|---|---|---|---|
| Group 1 (F3) | +86.08% | 13.25% | 0.959 | 17.1% | 90.8% | 1.39× | 272,114 |
| Group 2 | +91.18% | 13.86% | 0.994 | 16.6% | 90.4% | 1.53× | 314,714 |
| Group 3 | +76.44% | 12.05% | 0.953 | 13.1% | 93.3% | 1.40× | 260,266 |
| Group 4 | +68.53% | 11.02% | 0.867 | 13.3% | 93.3% | 2.75× | 430,669 |
| SPY (reference) | +72.83% | 11.58% | 0.817 | 19.3% | 100% | — | — |

**2010-01-04 to 2019-12-31, one continuous backtest per group, read in three stretches**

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

**The two stress windows, each run on its own from cash (reference only)**

| Window | Group | Period return | Sharpe | Maximum drawdown | Average stock exposure | Annual turnover | Fees (USD) |
|---|---|---|---|---|---|---|---|
| Covid (2020-02-03 to 2020-07-31) | Group 1 (F3) | +1.90% | 0.262 | 15.0% | 54.4% | 3.46× | 53,079 |
| Covid (2020-02-03 to 2020-07-31) | Group 2 | -4.84% | -0.445 | 19.5% | 48.6% | 3.64× | 51,715 |
| Covid (2020-02-03 to 2020-07-31) | Group 3 | -5.69% | -0.568 | 19.4% | 48.5% | 3.37× | 47,673 |
| Covid (2020-02-03 to 2020-07-31) | Group 4 | -5.69% | -0.568 | 19.4% | 48.5% | 3.37× | 47,673 |
| Covid (2020-02-03 to 2020-07-31) | SPY (reference) | +2.53% | 0.322 | 33.7% | 100% | — | — |
| Liberation Day (2025-01-02 to 2025-07-01) | Group 1 (F3) | +2.66% | 0.153 | 13.0% | 58.7% | 2.55× | 42,040 |
| Liberation Day (2025-01-02 to 2025-07-01) | Group 2 | +2.43% | 0.127 | 13.8% | 63.1% | 2.80× | 44,752 |
| Liberation Day (2025-01-02 to 2025-07-01) | Group 3 | +3.59% | 0.261 | 15.5% | 76.8% | 2.65× | 40,167 |
| Liberation Day (2025-01-02 to 2025-07-01) | Group 4 | +3.59% | 0.261 | 15.5% | 76.8% | 2.65× | 40,167 |
| Liberation Day (2025-01-02 to 2025-07-01) | SPY (reference) | +6.02% | 0.428 | 18.8% | 100% | — | — |

More tables (year by year, differences between groups, sector shares, the model's fits, rank IC, overlap of holdings, the checks) are in [`report.md`](report.md).

## To know before reading the numbers

1. **In 2010–2014 Group 4 is a momentum rank, not Elastic Net.** The model cannot be fitted before 2015 (its validation starts in 2013 and needs two years). In those five years the same rank-weight formula is applied to a momentum score, as our teammate's protocol describes. His branch has no code that computes that score, so the score used here is our reading of one sentence of his protocol ("126-session momentum"): the ETF's return over 126 trading days minus SPY's. "Group 4 minus Group 3" in 2010–2014 therefore measures a momentum rank against equal weight.
2. **In 36 of the 60 months of 2015–2019 the model gives every sector the same prediction.** In 12 of the 20 quarterly fits all seven coefficients are shrunk to zero (every quarter of 2015, 2016 and 2019); in those months the sector weights of Group 4 are equal weights, the same as Group 3's. The two groups' sector weights differ only in the 24 months of 2017 and 2018.
3. **In the two stress windows all coefficients are zero in every fit, so Group 4 is Group 3**: same holdings, same daily returns. The identical rows in the table are not a typo.
4. **Group 3 and Group 2 differ in two things at once**: equal weight against share of dollar volume, and the set of sectors (Group 3 has no Real Estate before 2016-11 and no Communication Services before 2019-07). "Eleven sectors at equal weight from start to end" was not run.
5. **The sector label of a stock is the platform's label of today**, applied to all history, as in F3.
6. **Everything from 2020 on is reference only.** The two stress windows are half a year each; the three out-of-sample windows of the course were not run in this round.
7. **There are two sets of numbers for 2015–2019**: run on its own from cash (first table), and the last five years of the continuous backtest (second table). The rules are the same; the starting point differs.
8. **The timing is F3's, one trading day earlier than our teammate's**, and here stocks are bought where he buys ETFs. The numbers of the ETF portfolios in his report are not the same thing as Groups 3 and 4 here.

## Files

| Path | Contents |
|---|---|
| [`report.md`](report.md) | The full report, Sections 1 to 16 |
| [`tables/`](tables/) | The tables behind the report: `r9c_ml_*` for 2015–2019 run on its own, `r9c_ml2_*` for the continuous decade and the stress windows (CSV, plus the same tables in Markdown and JSON) |
| [`data/`](data/) | Daily returns and stock exposure of the four groups, their monthly target holdings, and the model's monthly scores and sector weights; columns in [`data/README.md`](data/README.md). No market prices |
| [`code/protocol.md`](code/protocol.md) | The rules written before the runs (Amendment 5 of the Round 9 stage C protocol and its addendum) and the records of what was done |
| [`code/attempts.md`](code/attempts.md) | The 20 backtests of this round |
| [`code/qc_project/`](code/qc_project/) | The QuantConnect project that was run; the model is `r9c/sector_ml.py`, ported from our teammate's `model.py` |
| [`code/generator/`](code/generator/), [`code/tests/`](code/tests/), [`code/page/`](code/page/), [`code/analysis/`](code/analysis/) | The script that builds the engine file, the local tests of the model, the page scripts used to submit and check, and the scripts that make the tables and the report; see [`code/README.md`](code/README.md) |

## How to reproduce

Put the files of `code/qc_project/` into a QuantConnect project with the same folders and run one backtest per row of the table below, with the parameters in `code/attempts.md`. Results depend on the data the platform serves on the day of the run. The steps for the engine file, the local tests and the tables are in [`code/README.md`](code/README.md).

## Backtests

All in QuantConnect project `R9 Sector` (40439778), LEAN 2.5.0.0.18319, submitted on 2026-12-08 (US Eastern time). Compile `08891940a3be…` for the first six, `ffdad45709bb…` for the other fourteen.

| Run | Label@window | `sec` | Period given to the engine | QC backtest | Submitted | Minutes |
|---|---|---|---|---|---|---|
| Trial (Group 3 rules) | `M3ck`@`ckm` | `S2n15eq` | 2015-01-01 to 2015-04-15 | `420a544ea182ed4da02b93df656883cc` | 16:54 | 0.8 |
| Trial (Group 4 rules) | `M4ck`@`ckm` | `S2n15en` | 2015-01-01 to 2015-04-15 | `ea9c429e8cad9308cda2759901d665c2` | 16:55 | 0.9 |
| Group 1 (F3) | `M1`@`IS` | `S3n15` | 2015-01-01 to 2019-12-31 | `18f9fabcdc09e600fab7c81d8f7ed748` | 16:57 | 6.9 |
| Group 2 | `M2`@`IS` | `S2n15` | 2015-01-01 to 2019-12-31 | `d0314aa468f481e946c7c8ebc32f8e17` | 16:57 | 7.3 |
| Group 3 | `M3`@`IS` | `S2n15eq` | 2015-01-01 to 2019-12-31 | `1f5e19d6d71760f6906e61ed6de24019` | 17:04 | 8.9 |
| Group 4 | `M4`@`IS` | `S2n15en` | 2015-01-01 to 2019-12-31 | `ef6b05e283df0f4c1f9d7e2ee62b0698` | 17:04 | 9.7 |
| Trial (Group 3 rules) | `M3ck`@`ck` | `S2n15eq` | 2010-01-01 to 2010-12-31 | `3de1effca5d6916784e856c71a3cfc3e` | 17:51 | 1.8 |
| Trial (Group 4 rules) | `M4ck`@`ck` | `S2n15en` | 2010-01-01 to 2010-12-31 | `dd536824ba1b0c81b22172e1b2284a3a` | 17:51 | 2.0 |
| Group 4 | `M4`@`covid` | `S2n15en` | 2020-02-01 to 2020-08-01 | `62f9d8ee4d410d4facc75199b6894cad` | 17:54 | 1.4 |
| Group 3 | `M3`@`covid` | `S2n15eq` | 2020-02-01 to 2020-08-01 | `104f2b616ca5c4972d02a1ff7d0120f9` | 17:54 | 1.1 |
| Group 4 | `M4`@`lday` | `S2n15en` | 2025-01-01 to 2025-07-01 | `565d65283385ce74d3424f4721954b54` | 17:55 | 1.3 |
| Group 3 | `M3`@`lday` | `S2n15eq` | 2025-01-01 to 2025-07-01 | `1fadefbe35f2c7c823bab070cd99a004` | 17:56 | 1.5 |
| Group 1 (F3) | `M1`@`covid` | `S3n15` | 2020-02-01 to 2020-08-01 | `f9e9c24ba4cf53d2827ec35f23dd3cdc` | 17:57 | 1.2 |
| Group 2 | `M2`@`covid` | `S2n15` | 2020-02-01 to 2020-08-01 | `d45b1eaf6c39de1db4caf09486b3bae3` | 17:58 | 1.2 |
| Group 1 (F3) | `M1`@`lday` | `S3n15` | 2025-01-01 to 2025-07-01 | `4dc60b2d6ef21ec69910c686095f47ee` | 17:59 | 1.2 |
| Group 2 | `M2`@`lday` | `S2n15` | 2025-01-01 to 2025-07-01 | `4efae35e564949d22fb6d19db8e95e44` | 18:00 | 1.5 |
| Group 4 | `M4`@`T10` | `S2n15en` | 2010-01-01 to 2019-12-31 | `53db8bd5f363f0d28a98c421a24b122b` | 18:01 | 7.5 |
| Group 3 | `M3`@`T10` | `S2n15eq` | 2010-01-01 to 2019-12-31 | `4ea25b4f9c300d57b72e991afa864709` | 18:02 | 13.8 |
| Group 2 | `M2`@`T10` | `S2n15` | 2010-01-01 to 2019-12-31 | `d628e8b495a0317c6e631fd51d9ce109` | 18:09 | 15.6 |
| Group 1 (F3) | `M1`@`T10` | `S3n15` | 2010-01-01 to 2019-12-31 | `9ac1538183dfbae33804ef80304910ff` | 18:16 | 16.5 |
