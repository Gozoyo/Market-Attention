# Round 10: how the sector money is split — four groups side by side, one of them using our teammate's Elastic Net sector scores (numbers only)

This round is an exploration: the Elastic Net scores our teammate built on sector ETFs are fitted onto F3's stock-selection engine, to see what the numbers are when the sector money is split another way. **The main version has not changed**: it is still F3 without the switch; F3's rules, `round9/f3/`, `final_report_f3/` and the delivered code were not changed by a single character; nothing was adopted in this round. This file only sets out numbers: no recommendation, no "pass / fail", no "works / does not work".

The rules are in Amendment 5 of the Round 9 stage C protocol (written before the code was changed and before any backtest was submitted; English copy in `code/protocol.md`), and what was actually done is in Record 12 of the same file. The four backtests were run in one batch on QuantConnect on 2026-12-08.

## The numbers first

- **Annual return / Sharpe / maximum drawdown of the four groups** (2015-01-02 to 2019-12-31, each run on its own from cash):
  - Group 1 (F3, five sectors, by dollar volume): 13.25% / 0.959 / 17.1%, period return +86.08%
  - Group 2 (eleven sectors, by dollar volume): 13.86% / 0.994 / 16.6%, period return +91.18%
  - Group 3 (sectors with an eligible ETF, equal weight): 12.05% / 0.953 / 13.1%, period return +76.44%
  - Group 4 (the same sectors, Elastic Net rank weights): 11.02% / 0.867 / 13.3%, period return +68.53%
  - SPY over the same days: 11.58% / 0.817 / 19.3%, period return +72.83%
- **Group 4 minus Group 3**: annual return -1.02 percentage points, Sharpe -0.086, maximum drawdown +0.2 percentage points, period return -7.91 percentage points.
- **Group 3 minus Group 2**: annual return -1.81 percentage points, Sharpe -0.041, maximum drawdown -3.5 percentage points, period return -14.73 percentage points.
- **Group 2 minus Group 1**: annual return +0.61 percentage points, Sharpe +0.035, maximum drawdown -0.4 percentage points, period return +5.09 percentage points.
  - These three differences are computed from unrounded figures and can differ by 0.01 from subtracting the lines above.
- **Model**: of the 20 quarterly fits, 12 have all seven coefficients at zero (the same prediction for every sector, so equal weight for that quarter). Of the 60 rebalance months, 36 have the same prediction for every sector; in those months the sector shares and slots of Group 4 are the same as Group 3's; they differ in the other 24 months. The holdings of the two groups are identical in 25 months.
- **Rank IC** (rank correlation between the predictions and the realised excess returns over the next 21 trading days): defined in 24 months, mean -0.030, median -0.097, above zero in 10 months.
- **Addendum (evening of 12-08): the same four groups on 2010–2019 continuous and on the two stress windows** (Section 10 onwards). In 2010–2014 Group 4 uses a momentum rank; there is no machine-learning prediction in those five years. From 2015 it is Elastic Net.
  - **2010–2014 (the first five years of the ten-year continuous backtest)**, annual return / Sharpe / maximum drawdown: Group 1 15.17% / 1.168 / 11.4%; Group 2 13.41% / 0.974 / 16.2%; Group 3 11.94% / 0.908 / 15.3%; Group 4 (momentum rank) 12.16% / 0.914 / 15.0%; SPY 15.36% / 0.980 / 18.7%.
  - **2015–2019 (the last five years of the same backtest, not the standalone run above)**, annual return / Sharpe / maximum drawdown: Group 1 13.57% / 0.979 / 17.1%; Group 2 13.77% / 0.987 / 16.6%; Group 3 11.89% / 0.941 / 13.2%; Group 4 10.97% / 0.863 / 13.3%; SPY 11.58% / 0.817 / 19.3%.
  - **Ten years (2010-01-04 to 2019-12-31)**, annual return / Sharpe / maximum drawdown: Group 1 14.37% / 1.073 / 17.1%; Group 2 13.59% / 0.980 / 16.6%; Group 3 11.92% / 0.921 / 15.3%; Group 4 11.57% / 0.888 / 15.0%; SPY 13.46% / 0.902 / 19.3%.
  - **Group 4 minus Group 3** (annual return / Sharpe): 2010–2014 +0.22 percentage points / +0.006 (in these five years this is momentum rank minus equal weight); 2015–2019 -0.92 percentage points / -0.078; ten years -0.35 percentage points / -0.033.
  - **Covid stress window (2020-02-03 to 2020-07-31, run on its own from cash)**, period return / Sharpe / maximum drawdown: Group 1 +1.90% / 0.262 / 15.0%; Group 2 -4.84% / -0.445 / 19.5%; Group 3 -5.69% / -0.568 / 19.4%; Group 4 -5.69% / -0.568 / 19.4%; SPY +2.53% / 0.322 / 33.7%. In this window the model gives every sector the same prediction in every month, so Group 4 is Group 3.
  - **Liberation Day stress window (2025-01-02 to 2025-07-01, run on its own from cash)**, period return / Sharpe / maximum drawdown: Group 1 +2.66% / 0.153 / 13.0%; Group 2 +2.43% / 0.127 / 13.8%; Group 3 +3.59% / 0.261 / 15.5%; Group 4 +3.59% / 0.261 / 15.5%; SPY +6.02% / 0.428 / 18.8%. In this window the model gives every sector the same prediction in every month, so Group 4 is Group 3.

## 1. What the four groups are

The four groups use exactly the same stock-selection engine, F3's: 15 names; each sector's candidate pool = ⌈slots × 10 ÷ 3⌉ names (by 63-day average daily dollar volume); composite score 0.5 dollar volume + 0.25 gross profit ÷ total assets (ROA for financials) + 0.25 low accruals; a name held last month stays if it ranks within 2 × the slots; inside a sector the money is split by dollar volume; no stock above 20% of the stock book; exposure is cut when the portfolio's 21-day volatility is above 15%; idle money sits in BIL; decisions are made at 10:00 on the first trading day of the month with the data of the previous close, and filled at that day's close; 10 basis points a side; USD 10 million; no credit-spread switch. **The four groups differ only in "which sectors are held and how the sector money is split".**

| Group | Label | Which sectors | How the sector money is split |
|---|---|---|---|
| Group 1 (F3) | `M1` | Five: Technology, Communication Services, Consumer Defensive, Healthcare, Utilities | By each sector's share of the 63-day dollar volume of its eligible stocks |
| Group 2 | `M2` | Eleven | As above |
| Group 3 | `M3` | Those of the eleven whose sector ETF is eligible that month | Equal weight |
| Group 4 | `M4` | Same as Group 3 | Rank weights from the Elastic Net predictions |

Period: 2015-01-02 to 2019-12-31 (the in-sample window of the course); one backtest per group, each starting from USD 10 million in cash; 1,258 trading days, 60 monthly rebalances.

**Which sectors Groups 3 and 4 hold each month.** The model is computed on the 11 SPDR sector ETFs. An ETF is eligible when it has a full 252 closes and all seven features can be computed; a sector whose ETF is not eligible is not held that month. Real Estate (XLRE, listed 2015-10) and Communication Services (XLC, listed 2018-06) come in part-way:

| Rebalance days from | to | Eligible ETFs (= sectors held) | Missing |
|---|---|---|---|
| 2015-01-02 | 2016-10-03 | 9 | XLC, XLRE |
| 2016-11-01 | 2019-06-03 | 10 | XLC |
| 2019-07-01 | 2019-12-02 | 11 | — |

- Group 2 is not subject to this limit and holds all eleven sectors from start to end. So **Group 3 and Group 2 differ in two things at once**: equal weight against share of dollar volume, and the set of sectors (in the first two stretches of the table above Group 3 is one or two sectors short). Groups 4 and 3 have the same set of sectors in every month and differ only in the model.
- How the slots are handed out at equal weight: 15 slots and the same weight for every sector, using F3's existing largest-remainder method; when remainders tie, the sector with the smaller code goes first. In months with nine sectors, six sectors get 2 names each and three get 1 each; the money is still 1 ÷ 9 per sector, so in a sector with only 1 name that name is 11.1% of the stock book. The average number of names per sector is in Table 3b.

**Where the sector weights of Group 4 come from.** They follow `model.py` in our teammate's branch, with no tuning:

- Seven features (all from daily bars of the sector ETF and of SPY only): the 63-day and the 126-day return in excess of SPY, price relative to the 200-day average, 21-day volatility ÷ 63-day volatility, the drawdown from the 63-day high, the change of the 21-day average dollar volume relative to the 63-day average, and the product of the first and the sixth.
- The target: the ETF's return over the next 21 trading days minus SPY's return over the same days.
- Training sample: the rows of the last trading day of every month since 2010, only those whose target period has ended before the fit date. The model is refitted on the first trading day of every quarter, 20 times from 2015 to 2019.
- The Elastic Net penalty alpha is chosen from 0.0001, 0.001 and 0.01 by walk-forward validation by year.
- Weights: the predictions of the sectors eligible that month are ranked from low to high, and weight = 2 × (rank − 1) ÷ (n × (n − 1)). The last sector gets 0 and the first gets 2 ÷ n (22.2% with nine sectors). **If the model gives every sector the same prediction (which is what happens when all coefficients are shrunk to zero), all sectors tie and each gets 1 ÷ n; in such a month Group 4 and Group 3 are exactly the same.**

## 2. The four groups side by side

| Group | Which sectors, how the money is split | Period return | Annual return | Sharpe | Max drawdown | Average stock exposure | Annual turnover | Fees (USD) | Fees / starting capital |
|---|---|---|---|---|---|---|---|---|---|
| Group 1 (F3) | five sectors, by share of dollar volume | +86.08% | 13.25% | 0.959 | 17.1% | 90.8% | 1.39× | 272,114 | 2.72% |
| Group 2 | eleven sectors, by share of dollar volume | +91.18% | 13.86% | 0.994 | 16.6% | 90.4% | 1.53× | 314,714 | 3.15% |
| Group 3 | sectors with an eligible ETF, equal weight | +76.44% | 12.05% | 0.953 | 13.1% | 93.3% | 1.40× | 260,266 | 2.60% |
| Group 4 | same sectors as Group 3, Elastic Net rank weights | +68.53% | 11.02% | 0.867 | 13.3% | 93.3% | 2.75× | 430,669 | 4.31% |
| SPY (reference) | buy and hold | +72.83% | 11.58% | 0.817 | 19.3% | 100% | — | — | — |

- Period return = final value ÷ 10 million − 1. Annual return on 252 trading days a year. Sharpe = daily return minus BIL's return of the day, mean ÷ standard deviation × √252. Maximum drawdown on daily closing values.
- Average stock exposure: the mean of stock value ÷ portfolio value at each day's close (the rest is in BIL).
- Annual turnover: (stock purchases + stock sales) ÷ 2 ÷ average portfolio value ÷ years, without the trades in BIL. Fees include the trades in BIL (10 basis points a side).
- SPY is buy and hold over the same trading days (dividend-adjusted, no costs).
- Annual turnover is 2.75× for Group 4 and 1.40× for Group 3; the one-way turnover of the monthly target holdings averages 19.4% against 7.6%; fees are USD 430,669 against USD 260,266, a difference of USD 170,403 (1.70% of the starting capital).

## 3. Year by year

| Year | Group 1 (F3) | Group 2 | Group 3 | Group 4 | SPY | Group 4 − Group 3 | Group 3 − Group 2 | Group 2 − Group 1 |
|---|---|---|---|---|---|---|---|---|
| 2015 | +2.5% | +6.7% | +4.3% | +4.3% | +1.3% | +0.0 pts | -2.4 pts | +4.1 pts |
| 2016 | +8.2% | +9.5% | +9.8% | +9.8% | +12.0% | +0.0 pts | +0.3 pts | +1.3 pts |
| 2017 | +32.8% | +36.6% | +30.5% | +28.7% | +21.7% | -1.8 pts | -6.1 pts | +3.8 pts |
| 2018 | -5.6% | -1.4% | +2.1% | +0.1% | -4.6% | -2.0 pts | +3.5 pts | +4.2 pts |
| 2019 | +33.7% | +21.5% | +15.7% | +14.3% | +31.2% | -1.4 pts | -5.8 pts | -12.2 pts |

- The last three columns are the differences between two groups' returns of the same year, in percentage points.
- In 2015 and 2016 Group 4 and Group 3 are the same day by day (the model gives the same prediction for every sector in every month); the first trading day on which the two groups differ is 2017-01-03. Period returns in three stretches (Group 3 / Group 4): 2015–2016 +14.50% / +14.50%; 2017–2018 +33.22% / +28.77%; 2019 +15.67% / +14.31%. In 2019 the model again gives the same prediction for every sector in every month, and the sector shares and slots of the two groups are the same in every month, but from January to November the holdings differ by one real-estate stock (CCI in Group 3, SPG in Group 4, each 3% to 5% of the stock book); in December the holdings are identical. Where that one stock comes from: in December 2018 Group 4 had only 1 slot in real estate and kept AMT only; in January 2019 it was back to 2 slots and the new name selected on the composite score was SPG; Group 3 had held CCI all along and kept it under F3's retention rule (a name held last month stays if it ranks within 2 × the slots).

Average stock exposure by year (below 100% when the volatility cap is at work):

| Year | Group 1 (F3) | Group 2 | Group 3 | Group 4 |
|---|---|---|---|---|
| 2015 | 91.5% | 89.9% | 91.2% | 91.2% |
| 2016 | 95.2% | 90.3% | 93.3% | 93.3% |
| 2017 | 100.0% | 100.0% | 100.0% | 100.1% |
| 2018 | 80.1% | 82.1% | 88.1% | 88.1% |
| 2019 | 87.0% | 89.5% | 94.1% | 93.9% |

- The 100.1% in the table is not a typo: the share counts of the orders are computed at 10:00 from the previous close, and after the fills at the close the value of the stocks can be slightly above the portfolio value. All four groups have such days; the highest single day is between 100.1% and 100.6%.

## 4. Average sector shares of the groups

The mean of the 60 monthly target sector shares, as shares of the stock book (not of the portfolio value):

| Sector | Group 1 (F3) | Group 2 | Group 3 | Group 4 | Months held by Groups 3 / 4 (of 60) |
|---|---|---|---|---|---|
| Technology | 34.6% | 17.7% | 10.3% | 8.5% | 60 / 55 |
| Communication Services | 20.0% | 10.2% | 0.9% | 0.9% | 6 / 6 |
| Consumer Defensive | 13.8% | 7.0% | 10.3% | 11.9% | 60 / 60 |
| Healthcare | 25.9% | 13.1% | 10.3% | 10.1% | 60 / 58 |
| Utilities | 5.7% | 2.9% | 10.3% | 9.7% | 60 / 56 |
| Financial Services | not held | 12.9% | 10.3% | 9.9% | 60 / 55 |
| Consumer Cyclical | not held | 13.6% | 10.3% | 10.0% | 60 / 58 |
| Industrials | not held | 10.3% | 10.3% | 10.0% | 60 / 59 |
| Energy | not held | 7.0% | 10.3% | 11.7% | 60 / 58 |
| Basic Materials | not held | 2.7% | 10.3% | 10.5% | 60 / 60 |
| Real Estate | not held | 2.6% | 6.2% | 6.6% | 38 / 35 |

- Months in which Groups 3 and 4 do not hold a sector count as 0 in the mean.
- The two numbers in the last column are Group 3 / Group 4. The months Group 4 is short of are those in which the sector's prediction ranks last and its weight is 0. In the 24 months with a non-constant prediction (2017-01-03 to 2018-12-03) 10 sectors are eligible in every month: the first in rank gets 20.0%, each rank below gets 2.2 percentage points less and the last gets 0, so 9 sectors are actually held each month. Largest share of the stock book held in one stock in any month: Group 1 20.0%, Group 2 14.5%, Group 3 11.1%, Group 4 16.3%.

Average number of names per sector:

| Sector | Group 1 (F3) | Group 2 | Group 3 | Group 4 |
|---|---|---|---|---|
| Technology | 5.1 | 2.4 | 1.0 | 0.9 |
| Communication Services | 3.1 | 1.1 | 0.1 | 0.1 |
| Consumer Defensive | 2.1 | 1.0 | 1.9 | 2.0 |
| Healthcare | 3.7 | 1.8 | 1.4 | 1.5 |
| Utilities | 1.0 | 1.0 | 1.4 | 1.4 |
| Financial Services | — | 1.8 | 2.0 | 1.7 |
| Consumer Cyclical | — | 2.0 | 2.0 | 1.8 |
| Industrials | — | 1.0 | 1.0 | 1.1 |
| Energy | — | 1.0 | 1.0 | 1.4 |
| Basic Materials | — | 1.0 | 2.0 | 1.8 |
| Real Estate | — | 1.0 | 1.3 | 1.1 |

## 5. The model of Group 4

### 5.1 The twenty fits

| Fit date | Chosen alpha | Validation error of the three alphas (×10⁻⁴) | Validation years | Training rows (months) | Training sample up to | All coefficients zero | Non-zero coefficients |
|---|---|---|---|---|---|---|---|
| 2015-01-02 | 0.01 | 4.9895 / 4.9331 / 4.8116 | 2 | 531 (59) | 2014-11-28 | yes | — |
| 2015-04-01 | 0.01 | 4.9411 / 4.8906 / 4.7746 | 2 | 558 (62) | 2015-02-27 | yes | — |
| 2015-07-01 | 0.01 | 4.9411 / 4.8906 / 4.7746 | 2 | 585 (65) | 2015-05-29 | yes | — |
| 2015-10-01 | 0.01 | 4.9411 / 4.8906 / 4.7746 | 2 | 603 (67) | 2015-07-31 | yes | — |
| 2016-01-04 | 0.01 | 5.9693 / 5.9056 / 5.8658 | 3 | 639 (71) | 2015-11-30 | yes | — |
| 2016-04-01 | 0.01 | 6.5637 / 6.4700 / 6.4057 | 3 | 666 (74) | 2016-02-29 | yes | — |
| 2016-07-01 | 0.01 | 6.5637 / 6.4700 / 6.4057 | 3 | 693 (77) | 2016-05-31 | yes | — |
| 2016-10-03 | 0.01 | 6.5637 / 6.4700 / 6.4057 | 3 | 711 (79) | 2016-07-29 | yes | — |
| 2017-01-03 | 0.001 | 7.8651 / 7.7911 / 7.7959 | 4 | 739 (82) | 2016-10-31 | no | mom126_excess -0.00132; price_sma200 -0.00045; drawdown63 -0.00012; mom63_x_dv_change +0.00244 |
| 2017-04-03 | 0.001 | 7.7282 / 7.6591 / 7.6654 | 4 | 779 (86) | 2017-02-28 | no | mom126_excess -0.00145; price_sma200 -0.00067; vol21_vol63 +0.00014; mom63_x_dv_change +0.00212 |
| 2017-07-03 | 0.001 | 7.7282 / 7.6591 / 7.6654 | 4 | 809 (89) | 2017-05-31 | no | mom126_excess -0.00130; price_sma200 -0.00065; vol21_vol63 +0.00003; mom63_x_dv_change +0.00227 |
| 2017-10-02 | 0.001 | 7.7282 / 7.6591 / 7.6654 | 4 | 829 (91) | 2017-07-31 | no | mom126_excess -0.00090; price_sma200 -0.00070; vol21_vol63 +0.00006; drawdown63 -0.00002; mom63_x_dv_change +0.00218 |
| 2018-01-02 | 0.001 | 7.3254 / 7.2701 / 7.2877 | 5 | 859 (94) | 2017-10-31 | no | mom126_excess -0.00109; price_sma200 -0.00071; vol21_vol63 +0.00008; drawdown63 -0.00008; mom63_x_dv_change +0.00222 |
| 2018-04-02 | 0.001 | 7.6703 / 7.6097 / 7.6189 | 5 | 889 (97) | 2018-01-31 | no | mom126_excess -0.00052; price_sma200 -0.00097; drawdown63 -0.00013; mom63_x_dv_change +0.00212 |
| 2018-07-02 | 0.001 | 7.6703 / 7.6097 / 7.6189 | 5 | 919 (100) | 2018-04-30 | no | mom126_excess -0.00096; price_sma200 -0.00012; vol21_vol63 +0.00003; drawdown63 -0.00085; mom63_x_dv_change +0.00119 |
| 2018-10-01 | 0.001 | 7.6703 / 7.6097 / 7.6189 | 5 | 949 (103) | 2018-07-31 | no | mom126_excess -0.00115; price_sma200 -0.00012; drawdown63 -0.00081; mom63_x_dv_change +0.00101 |
| 2019-01-02 | 0.01 | 8.1703 / 8.1255 / 8.1121 | 6 | 979 (106) | 2018-10-31 | yes | — |
| 2019-04-01 | 0.01 | 8.0714 / 8.0233 / 8.0153 | 6 | 1009 (109) | 2019-01-31 | yes | — |
| 2019-07-01 | 0.01 | 8.0714 / 8.0233 / 8.0153 | 6 | 1039 (112) | 2019-04-30 | yes | — |
| 2019-10-01 | 0.01 | 8.0714 / 8.0233 / 8.0153 | 6 | 1071 (115) | 2019-07-31 | yes | — |

- The validation error is the mean squared error of each of the three alphas over the validation years; the smallest is chosen, and the larger alpha is taken only when the errors are exactly equal.
- "All coefficients zero": the coefficients of all seven features are shrunk to zero by the penalty, the model gives every sector the same number (the intercept), and the sector weights of the three months of that quarter are equal weights.
- In 12 of the 20 fits the largest alpha (0.01) is chosen, and in these 12 fits all seven coefficients are zero (the 8 fits from 2015-01-02 to 2016-10-03 and the 4 from 2019-01-02 to 2019-10-01); the other 8 fits (2017-01-03 to 2018-10-01) choose 0.001 and have 4 to 5 non-zero coefficients. In those 8 fits the sign of each coefficient is the same every time: the 126-day excess return (non-zero in 8 fits) and price relative to the 200-day average (8 fits) are negative, the drawdown from the 63-day high (6 fits) is negative, 63-day excess return × change in dollar volume (8 fits) is positive, and 21-day ÷ 63-day volatility (5 fits) is positive; the coefficients of the 63-day excess return and of the change in dollar volume on their own are zero in all 8 fits. The coefficients refer to standardised features and their size is between 0.00002 and 0.0025 (the target is the 21-day excess return).

### 5.2 Months with the same prediction for every sector, and rank IC

| Year | Rebalance months | Months with the same prediction for every sector | Teammate's published table (same / months) | Months with a defined rank IC | Mean IC | Months with IC > 0 |
|---|---|---|---|---|---|---|
| 2015 | 12 | 12 | 12 / 12 | 0 | — | — |
| 2016 | 12 | 12 | 12 / 12 | 0 | — | — |
| 2017 | 12 | 0 | 0 / 12 | 12 | +0.034 | 6 |
| 2018 | 12 | 0 | 0 / 12 | 12 | -0.095 | 4 |
| 2019 | 12 | 12 | 11 / 11 | 0 | — | — |
| Total | 60 | 36 | 35 / 59 | 24 | -0.030 | 10 |

- In a month with "the same prediction for every sector", the sector weights of Group 4 = equal weight = Group 3.
- Rank IC = the rank correlation between the sectors' predictions of the month and their realised excess returns over the next 21 trading days. It cannot be computed in months with the same prediction for every sector; the last month (2019-12) is not counted either, because its 21 days had not ended when the backtest stopped.
- The column "Teammate's published table" is from `results/prediction_monthly_aggregates.csv` in his branch (59 months). His signal day is the close of the first trading day of the month; here it is the last close of the previous month, one trading day earlier; the training samples and fit dates are the same.
- The 24 months in which it is defined: mean -0.030, median -0.097, standard deviation 0.420, lowest -0.758, highest +0.794, above zero in 10 months and below zero in 14. Each month is a rank correlation across 10 sectors. The monthly figures are in `tables/r9c_ml_monthly_M4.csv`.

### 5.3 In the months with a non-constant prediction, where the model puts the money

| Sector | ETF | Months eligible | Average model weight | Equal weight would be | Months ranked first | Months ranked last (weight 0) |
|---|---|---|---|---|---|---|
| Technology | XLK | 24 | 5.6% | 10.0% | 0 | 5 |
| Consumer Defensive | XLP | 24 | 14.1% | 10.0% | 7 | 0 |
| Healthcare | XLV | 24 | 9.4% | 10.0% | 1 | 2 |
| Utilities | XLU | 24 | 8.4% | 10.0% | 0 | 4 |
| Financial Services | XLF | 24 | 9.1% | 10.0% | 2 | 5 |
| Consumer Cyclical | XLY | 24 | 9.3% | 10.0% | 1 | 2 |
| Industrials | XLI | 24 | 9.2% | 10.0% | 1 | 1 |
| Energy | XLE | 24 | 13.4% | 10.0% | 10 | 2 |
| Basic Materials | XLB | 24 | 10.6% | 10.0% | 0 | 0 |
| Real Estate | XLRE | 24 | 11.0% | 10.0% | 2 | 3 |

- In each of these 24 months there are 10 sectors, and equal weight would be 10.0% each. Communication Services (XLC) was not yet eligible and is not in the table. The sectors ranked first (20%) most often are Energy, in 10 months, and Consumer Defensive, in 7 months; Technology is never ranked first and is ranked last in 5 months.

## 6. Overlap of the holdings of Group 4 and Group 3

The target holdings of each month are compared pair by pair: names in common (of 15); weight overlap = for the stocks held by both, the smaller of the two weights, summed (100% = the two books are identical); sector-weight overlap is the same, computed by sector.

| Months | Count | Names in common (of 15, mean) | Fewest | Weight overlap (mean) | Lowest | Sector-weight overlap (mean) | Months with identical holdings |
|---|---|---|---|---|---|---|---|
| Months with the same prediction for every sector | 36 | 14.7 | 14 | 98.8% | 95.5% | 100.0% | 25 |
| Other months | 24 | 9.9 | 8 | 60.0% | 48.6% | 72.2% | 0 |
| All 60 months | 60 | 12.8 | 8 | 83.2% | 48.6% | 88.9% | 25 |

- The 25 months with identical holdings are the 24 months from 2015-01 to 2016-12 and 2019-12. The 11 months with the same prediction for every sector but not fully identical holdings are 2019-01 to 2019-11; the difference is the one real-estate stock described in Section 3.

The four groups pair by pair (mean of the 60 months):

| Pair | Names in common (mean) | Weight overlap (mean) | Sector-weight overlap (mean) |
|---|---|---|---|
| Group 1 and Group 2 | 6.8 | 47.2% | 50.9% |
| Group 1 and Group 3 | 5.2 | 34.9% | 37.6% |
| Group 1 and Group 4 | 4.8 | 31.5% | 35.6% |
| Group 2 and Group 3 | 10.6 | 61.9% | 73.4% |
| Group 2 and Group 4 | 9.7 | 57.5% | 67.6% |
| Group 3 and Group 4 | 12.8 | 83.2% | 88.9% |

Correlation of daily returns:

| Correlation of daily returns | Group 1 (F3) | Group 2 | Group 3 | Group 4 | SPY |
|---|---|---|---|---|---|
| Group 1 (F3) | 1.000 | 0.915 | 0.846 | 0.822 | 0.872 |
| Group 2 | 0.915 | 1.000 | 0.931 | 0.905 | 0.910 |
| Group 3 | 0.846 | 0.931 | 1.000 | 0.974 | 0.910 |
| Group 4 | 0.822 | 0.905 | 0.974 | 1.000 | 0.896 |
| SPY | 0.872 | 0.910 | 0.910 | 0.896 | 1.000 |

## 7. Checks

Section 5 of protocol Amendment 5 set out seven checks in advance; the results one by one:

1. **Local tests**: `test_sector.py` 19 cases, `test_sector_ml.py` 6 cases and `test_f3_main.py` all pass. Two of them cover "the existing versions were not changed": with the seven additions of this round removed, `main.py` is character for character the engine of the addendum to amendment 4; `sector.py` before and after the change gives the same results for the thirteen existing versions.
2. **Trial runs** (2015-01-01 to 2015-04-15, two runs): both completed without errors. Items failing the self-check of the monthly records: `M3ck` 0, `M4ck` 0. Both fits of `M4ck` have all-zero coefficients; its daily returns differ from those of `M3ck` on 0 days and its monthly holdings in 0 months.
3. **Is the batch on one set of data**: months in which the monthly list fingerprint of the four main backtests differs (size of the list, number eligible, each sector's share of dollar volume and number of names; 60 months): 0. Fill prices compared order by order on "security id, order time, order type": M1 and M2: of the 614 common fills, 0 differ; M1 and M3: of the 416 common fills, 0 differ; M1 and M4: of the 390 common fills, 0 differ; M2 and M3: of the 885 common fills, 0 differ; M2 and M4: of the 835 common fills, 0 differ; M3 and M4: of the 1239 common fills, 0 differ. Cases of one ticker at one time mapping to two security ids: 0.
4. **The existing version was not changed**: `M1` against the F3 in-sample run of 12-05 (`F3w`@`IS`, `ea2998f4`): daily returns differ on 0 days (of 1258), monthly holdings in 0 months, list fingerprints in 0 months, final value 18,608,282.42 against 18,608,282.42; 1573 fills against 1573, fill prices differ in 0. Compared row by row, the order table has 2 rows in swapped positions (two orders at the same time with the same quantity changed places); after sorting the two tables are identical.
5. **Model**: alpha, coefficients and training rows of the 20 fits are in Table 5. Months with the same prediction for every sector are set next to the teammate's published figures, year by year, in Table 4: here every month of 2015, 2016, 2019 is such a month and no month of 2017, 2018 is; his published table shows the same pattern year by year (his table ends at 2019-11, so 2019 has 11 months). The months in which the number of eligible ETFs goes from 9 to 10 and from 10 to 11 are in the table of Section 1 and are the same as in his.
6. **Group 4 against Group 3**: in the 36 months with the same prediction for every sector, the sector shares and slots of the two groups are all the same. The first rebalance day with a non-constant prediction is 2017-01-03; before it the holdings of the two groups are the same month by month and their daily returns the same day by day. Self-check of the monthly records of the two groups over 60 months (weights can be recomputed from the predictions, slots add up to 15, at least 1 name per sector, holdings add up to the sector share sector by sector, no stock above 20%): 0 failed items, and no month with a sector left out.
7. **Record of the backtests, and nodes**: ids, LEAN version and submission times of the 6 backtests (2 trial runs, 4 main runs) are in `code/attempts.md`. Nodes were counted before every submission: at most 2 backtests of this account ran at the same time, all in `R9 Sector`. Groups 3 and 4 subscribe to the 11 sector ETFs for their history only; orders in sector ETFs in the order tables: `M3` 0, `M4` 0.

| Group | Label | Sector option | QC backtest | Payload hash (first 12) | Final value (USD) |
|---|---|---|---|---|---|
| Group 1 (F3) | `M1` | `S3n15` | `18f9fabc` | `e456f4c3ba30` | 18,608,282.42 |
| Group 2 | `M2` | `S2n15` | `d0314aa4` | `acc7d9d07552` | 19,117,513.36 |
| Group 3 | `M3` | `S2n15eq` | `1f5e19d6` | `bbe04ad642d1` | 17,644,072.86 |
| Group 4 | `M4` | `S2n15en` | `ef6b05e2` | `1d58ccb30e70` | 16,853,444.15 |

- All four backtests are in project `R9 Sector` (40439778), on the same compile (`08891940a3be…`), LEAN 2.5.0.0.18319, submitted on 2026-12-08, 16:57 to 17:04 US Eastern time. The full result payloads stay in the platform's Object Store; what was brought back is daily returns, stock exposure, monthly target holdings, sector shares, and the model's coefficients and predictions, no prices.
- Libraries on the platform: numpy 1.26.4, pandas 2.3.3, sklearn 1.6.1.

## 8. To know before reading the numbers

1. **This round ran only one window, the in-sample one.** 2020 onwards and the five out-of-sample / stress windows of the course were not run (the task said not to run them).
2. **The difference between Group 4 and Group 3 comes from 24 months only.** In 36 of the 60 months the model gives every sector the same prediction, and in those months the sector weights of Group 4 are equal weights. The daily returns of the two groups are the same day by day up to the end of 2016; in 2017 and 2018 the sector weights differ; in 2019 the sector weights are the same again and a difference of one stock remains.
3. **Group 3 and Group 2 differ in two things** (equal weight against share of dollar volume; the set of sectors). From 2015-01 to 2016-10 Group 3 has no Real Estate and no Communication Services, and from 2016-11 to 2019-06 no Communication Services; Group 2 holds all eleven sectors from start to end. A version with "eleven sectors at equal weight from start to end" was not run separately in this round (it is not among the four groups fixed in advance).
4. **The timing is not the same as our teammate's.** His signal is the close of the first trading day of the month, filled at the close of the second trading day; here, as in F3, the features are those of the last close of the previous month, the decision is made at 10:00 on the first trading day of the month and the fill is at that day's close, one trading day earlier. The training samples and fit dates of the 20 fits are the same. So each month's prediction is not his number and cannot be checked one by one; what can be checked is the pattern: in his table the months with the same prediction for every sector are every month of 2015, 2016 and 2019 (35 of 59 months), and here they are every month of the same three years (36 of 60 months; the extra month is 2019-12, which his table does not have). The number of eligible ETFs goes from 9 to 10 and from 10 to 11 in the same months.
5. **He buys sector ETFs; here individual stocks are bought.** The sector weights are handed to F3's stock-selection engine: each sector picks stocks for its slots and the money inside a sector is split by dollar volume. The figures of the ETF portfolios in his report (Elastic Net: annual return 9.0% / Sharpe 0.75; equal weight: 8.2% / 0.68) are not the same thing as Group 4 and Group 3 here.
6. **At equal weight the slots are handed out in the order of the sector codes.** In months with nine sectors: Basic Materials, Consumer Cyclical, Financial Services, Consumer Defensive, Healthcare and Utilities get 2 names each, and Energy, Industrials and Technology 1 each; in months with ten sectors: Basic Materials, Consumer Cyclical, Financial Services, Real Estate and Consumer Defensive get 2 each and the others 1 each. In months with eleven sectors: Basic Materials, Consumer Cyclical, Financial Services and Real Estate get 2 each and the others 1 each. This is what F3's existing largest-remainder method gives when all weights are equal, not a rule set separately. The money is not affected by the slots: every sector gets 1 ÷ n.
7. **Platform data against 12-05.** Group 1 as rerun in this batch and the F3 in-sample run of 12-05: the daily returns of 1258 days, the holdings of 60 months and the prices of 1573 fills are all identical, and the final value is USD 18,608,282.42 in both. One diagnostic figure differs: the average market-cap rank of the holdings, 32.565 against 32.567 (market cap does not enter F3's rules). The LEAN version of this batch is 2.5.0.0.18319; on 12-05 it was 2.5.0.0.18312.
8. **The model uses the data the platform served on the day of the backtest.** The adjusted prices of the sector ETFs and of SPY are the version of 2026-12-08; if the platform later changes its adjustment factors, a rerun can give predictions that differ in the last digits. Features, labels and prices stay on the platform; what is brought back is the predictions, the weights, the coefficients and the IC.
9. **Run time of the four backtests**: 6.9, 7.3, 8.9, 9.7 minutes (Groups 1 to 4). The two trial runs were submitted on 2026-12-08 at 16:54 and 16:55 US Eastern time.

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

## 10. Addendum (evening of 12-08): the same four groups on 2010–2019 continuous and on the two stress windows

Sections 1 to 9 above are the four groups run on their own on 2015–2019, and their content is unchanged. The two things asked for after a first reading are here: the four groups run continuously over 2010–2019 (read in three stretches: 2010–2014, 2015–2019, the ten years), and run once more on their own in each of the two stress windows. The rules are in the "Addendum to Amendment 5" of the Round 9 stage C protocol (written before the code was changed and before any backtest was submitted; English copy in `code/protocol.md`), and what was actually done is in Record 13. The 12 main backtests were run on 2026-12-08 in one batch on one compile. **The main version has not changed, nothing was adopted, and this part too only sets out numbers.**

### 10.1 What was run

| Window | Period | How it starts | Rebalance months |
|---|---|---|---|
| `T10` | 2010-01-04 to 2019-12-31 (2,516 trading days) | One backtest running through the ten years | 120 |
| `covid` | 2020-02-03 to 2020-07-31 (126 trading days) | On its own from USD 10 million in cash | 6 |
| `lday` | 2025-01-02 to 2025-07-01 (123 trading days) | On its own from USD 10 million in cash | 7 |

The stock-selection engine, timing, costs, slots and weight formula of the four groups are exactly as above (Section 1). **The sector weights of Group 4 come from different sources in different periods, and the numbers have to be read separately:**

- **2010–2014 (the first 60 months of the ten-year backtest): a momentum rank, not Elastic Net.** Our teammate's model has enough training and validation data only from 2015 (validation years start in 2013 and at least two are needed), so there is no machine-learning prediction in these five years. In his experiment these five years use a "momentum fallback": the same rank-weight formula applied to a momentum score. Here the same is done: score = the sector ETF's return over the past 126 trading days minus SPY's return over the same days; the scores are ranked from low to high, and weight = 2 × (rank − 1) ÷ (n × (n − 1)). **So in these five years "Group 4 minus Group 3" measures a momentum rank against equal weight, not machine learning against equal weight.**
  - The exact way the momentum score is computed cannot be read in his branch (his code only refers to scores frozen in an earlier study, and the protocol says "126-trading-day momentum"); the reading above is the most literal one, set here: adjusted closes, today against 126 trading days ago, without skipping the most recent month.
- **2015–2019: Elastic Net, the same model as in Sections 1 to 9.** The training sample depends only on dates, not on the day the backtest starts, so the 20 fits of the continuous run and the 20 of the standalone run use the same training samples, with alpha and coefficients the same fit by fit.
- **From 2020 (the two stress windows): the model goes on being refitted every quarter under the same rules.** The training sample accumulates from 2010 up to the fit date, the validation years run from 2013 to the last full year, and alpha is still one of the same three values. Although the window starts on its own, the model uses all history up to the fit date; it is not trained from the start of the window.
- Group 3 is unchanged: equal weight across the sectors whose ETF is eligible that month.

### 10.2 How many ETFs are eligible each month

| Window | Rebalance months | Months | Eligible ETFs | Count |
|---|---|---|---|---|
| T10 | 2010-01 to 2016-10 | 82 | XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY | 9 |
| T10 | 2016-11 to 2019-06 | 32 | adds XLRE | 10 |
| T10 | 2019-07 to 2019-12 | 6 | adds XLC | 11 |
| covid | 2020-02 to 2020-07 | 6 | XLB, XLC, XLE, XLF, XLI, XLK, XLP, XLRE, XLU, XLV, XLY | 11 |
| lday | 2025-01 to 2025-07 | 7 | XLB, XLC, XLE, XLF, XLI, XLK, XLP, XLRE, XLU, XLV, XLY | 11 |

- In the ten-year backtest the 9 older ETFs are all eligible from the first rebalance (2010-01-04, signal day 2009-12-31), and there is no month in which none is eligible; from the 2016-11 rebalance there are 10 (adding XLRE, Real Estate); from the 2019-07 rebalance there are 11 (adding XLC, Communication Services). In the two stress windows all 11 are eligible in every month, and Groups 3 and 4 hold 11 sectors.

## 11. Ten years continuous (2010-01-04 to 2019-12-31)

### 11.1 In three stretches

| Period | Group | Period return | Annual return | Sharpe | Max drawdown | Average stock exposure | Annual turnover | Fees (USD) |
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

- All three stretches are cut out of the same ten-year backtest. The 2015–2019 stretch starts from the holdings and portfolio value of the first five years, not from cash; maximum drawdown is computed on the stretch's own values, its starting point included.
- Annual turnover = (stock purchases + stock sales) in the stretch ÷ 2 ÷ the stretch's average portfolio value ÷ years; fees include the trades in BIL. Fees and traded value are assigned to the stretches by the cumulative totals on the morning of each year's first rebalance day.

Differences between groups (computed from unrounded figures):

| Period | Difference | Annual return | Sharpe | Max drawdown | Period return |
|---|---|---|---|---|---|
| 2010–2014 | Group 4 − Group 3 | +0.22 pts | +0.006 | -0.3 pts | +1.73 pts |
| 2010–2014 | Group 3 − Group 2 | -1.46 pts | -0.066 | -0.9 pts | -11.75 pts |
| 2010–2014 | Group 2 − Group 1 | -1.77 pts | -0.194 | +4.8 pts | -15.05 pts |
| 2015–2019 | Group 4 − Group 3 | -0.92 pts | -0.078 | +0.2 pts | -7.05 pts |
| 2015–2019 | Group 3 − Group 2 | -1.88 pts | -0.046 | -3.5 pts | -15.23 pts |
| 2015–2019 | Group 2 − Group 1 | +0.20 pts | +0.008 | -0.4 pts | +1.66 pts |
| Ten years | Group 4 − Group 3 | -0.35 pts | -0.033 | -0.3 pts | -9.47 pts |
| Ten years | Group 3 − Group 2 | -1.67 pts | -0.059 | -1.3 pts | -49.12 pts |
| Ten years | Group 2 − Group 1 | -0.78 pts | -0.093 | -0.4 pts | -25.30 pts |

- "Group 4 − Group 3" in 2010–2014 is momentum rank minus equal weight; in 2015–2019 it is Elastic Net minus equal weight, and in 36 of those months the model gives every sector the same prediction, so in those months the sector shares and slots of the two groups are the same (the holdings are not always identical, see 13.5). "Group 3 − Group 2" differs in two things at once: equal weight against share of dollar volume, and the set of sectors (in 2010–2014 Group 3 holds 9 sectors and Group 2 holds 11).

### 11.2 Year by year

| Year | Group 1 (F3) | Group 2 | Group 3 | Group 4 | SPY | Group 4 − Group 3 | Group 3 − Group 2 | Group 2 − Group 1 | Group 4 sector weights from |
|---|---|---|---|---|---|---|---|---|---|
| 2010 | +9.9% | +15.5% | +18.2% | +18.8% | +15.1% | +0.6 pts | +2.6 pts | +5.6 pts | momentum rank |
| 2011 | +7.9% | -3.7% | -3.9% | -2.3% | +1.9% | +1.6 pts | -0.3 pts | -11.5 pts | momentum rank |
| 2012 | +13.2% | +24.0% | +17.7% | +10.7% | +16.1% | -7.0 pts | -6.3 pts | +10.8 pts | momentum rank |
| 2013 | +24.5% | +24.8% | +22.7% | +24.9% | +32.2% | +2.2 pts | -2.1 pts | +0.3 pts | momentum rank |
| 2014 | +21.1% | +8.8% | +7.2% | +10.6% | +13.5% | +3.5 pts | -1.6 pts | -12.3 pts | momentum rank |
| 2015 | +4.0% | +6.2% | +3.5% | +4.0% | +1.3% | +0.5 pts | -2.7 pts | +2.3 pts | Elastic Net |
| 2016 | +8.3% | +9.5% | +9.8% | +9.8% | +12.0% | 0.0 pts | +0.3 pts | +1.2 pts | Elastic Net |
| 2017 | +32.8% | +36.6% | +30.5% | +28.7% | +21.7% | -1.8 pts | -6.1 pts | +3.8 pts | Elastic Net |
| 2018 | -5.6% | -1.4% | +2.1% | +0.1% | -4.6% | -2.0 pts | +3.5 pts | +4.2 pts | Elastic Net |
| 2019 | +33.7% | +21.5% | +15.7% | +14.3% | +31.2% | -1.4 pts | -5.8 pts | -12.2 pts | Elastic Net |

- The last column says what the sector weights of Group 4 come from in that year.
- Group 4 minus Group 3: in the five years 2010–2014 (momentum rank) it is positive in 4 and negative in 1; in the five years 2015–2019 (Elastic Net) it is positive in 1 and negative in 3, and flat in 2016. In 2015, 2016 and 2019 the model gives the same prediction for every sector in every month, and the target sector shares and slots of the two groups are the same; the differences in these three years come from the stock side (the months in which 1 of the 15 names differs, see 13.5) and from the first trading day of the year (the rebalance orders fill only at that day's close, and until the close the holdings are still last month's: on 2015-01-02 Group 4 minus Group 3 is -0.16 percentage points, on 2019-01-02 +0.20 percentage points).

Average stock exposure and annual turnover by year:

| Year | Group 1 exposure | Group 2 exposure | Group 3 exposure | Group 4 exposure | Group 1 turnover | Group 2 turnover | Group 3 turnover | Group 4 turnover |
|---|---|---|---|---|---|---|---|---|
| 2010 | 89.8% | 79.5% | 85.5% | 81.3% | 1.85× | 1.99× | 2.36× | 3.64× |
| 2011 | 85.5% | 73.8% | 76.6% | 82.4% | 1.42× | 1.28× | 1.44× | 2.67× |
| 2012 | 97.6% | 89.7% | 94.1% | 93.6% | 0.87× | 1.97× | 1.26× | 3.52× |
| 2013 | 100.0% | 97.9% | 99.5% | 99.2% | 0.70× | 1.15× | 0.66× | 2.40× |
| 2014 | 96.1% | 98.1% | 98.4% | 98.6% | 1.57× | 1.30× | 1.13× | 2.89× |
| 2015 | 90.8% | 89.8% | 91.0% | 91.0% | 1.72× | 2.03× | 1.31× | 1.65× |
| 2016 | 95.3% | 90.3% | 93.3% | 93.3% | 0.99× | 1.18× | 1.27× | 1.27× |
| 2017 | 100.0% | 100.0% | 100.0% | 100.1% | 0.62× | 0.98× | 1.15× | 3.83× |
| 2018 | 80.1% | 82.1% | 88.2% | 88.1% | 1.82× | 1.51× | 1.44× | 4.71× |
| 2019 | 87.0% | 89.5% | 94.1% | 93.9% | 1.43× | 1.75× | 1.48× | 1.67× |

### 11.3 2015–2019: cut out of the continuous run, next to the standalone run above

| Group | Cut out of the continuous run: annual return / Sharpe / max drawdown | Period return | Run on its own (amendment 5): annual return / Sharpe / max drawdown | Period return | Difference in annual return |
|---|---|---|---|---|---|
| Group 1 (F3) | 13.57% / 0.979 / 17.1% | +88.76% | 13.25% / 0.959 / 17.1% | +86.08% | +0.32 pts |
| Group 2 | 13.77% / 0.987 / 16.6% | +90.42% | 13.86% / 0.994 / 16.6% | +91.18% | -0.09 pts |
| Group 3 | 11.89% / 0.941 / 13.2% | +75.19% | 12.05% / 0.953 / 13.1% | +76.44% | -0.16 pts |
| Group 4 | 10.97% / 0.863 / 13.3% | +68.14% | 11.02% / 0.867 / 13.3% | +68.53% | -0.05 pts |

- The rules of the two ways of running are the same; the only difference is the starting point at the beginning of 2015: the standalone run builds its positions from cash; the continuous run carries on from the holdings of the end of 2014 (the rule "names held last month are kept first" and the state of the volatility cap at that time both carry on from before).
- On the model side the two ways of running do not differ: the training samples, alpha and coefficients of the 20 fits are the same, and the predictions and sector shares of the 60 months are the same month by month. The difference is on the stock side: months, of the 60, in which the target holdings of the two ways of running differ: Group 1 14 months (2015-01 to 2016-02), Group 2 6 months (2015-01 to 2015-06), Group 3 7 months (2015-01 to 2015-07), Group 4 1 month (2015-01); after that the monthly target holdings of each group are the same in both, and the difference in portfolio value is what these months left behind.

## 12. The two stress windows (each run on its own, reference only)

| Window | Group | Period return | Sharpe | Max drawdown | Average stock exposure | Annual turnover | Fees (USD) | Build day |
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

- An annual return has no meaning in a window of only half a year, so the period return is shown. Sharpe uses the daily returns of the half year. Annual turnover is the trading of the half year scaled to a year, including the initial build.
- In the two windows the figures of Group 4 and Group 3 are identical item by item: the 6 fits these two windows use have all-zero coefficients (see 13.3), the model gives every sector the same prediction in every month, the sector weights are equal weights, and the holdings and daily returns of the two groups are exactly the same. In the Covid window all four groups build their positions on 2020-02-04: on 02-03 the platform had not yet served the constituent list, and the engine builds on the first trading day that has a list, with the same month-end signal, as in the F3 report for this window.

Differences between groups:

| Window | Difference | Period return | Sharpe | Max drawdown |
|---|---|---|---|---|
| Covid stress | Group 4 − Group 3 | 0.00 pts | 0.000 | 0.0 pts |
| Covid stress | Group 3 − Group 2 | -0.85 pts | -0.123 | -0.1 pts |
| Covid stress | Group 2 − Group 1 | -6.74 pts | -0.707 | +4.4 pts |
| Liberation Day stress | Group 4 − Group 3 | 0.00 pts | 0.000 | 0.0 pts |
| Liberation Day stress | Group 3 − Group 2 | +1.16 pts | +0.135 | +1.7 pts |
| Liberation Day stress | Group 2 − Group 1 | -0.22 pts | -0.027 | +0.8 pts |

## 13. Group 4: scores, rank IC, fits, sector weights

### 13.1 Months with the same score for every sector

| Period | What the score is | Rebalance months | Same score for every sector (= equal weight) | Not all the same | All the same in the standalone run of amendment 5 |
|---|---|---|---|---|---|
| 2010 | momentum rank | 12 | 0 | 12 | — |
| 2011 | momentum rank | 12 | 0 | 12 | — |
| 2012 | momentum rank | 12 | 0 | 12 | — |
| 2013 | momentum rank | 12 | 0 | 12 | — |
| 2014 | momentum rank | 12 | 0 | 12 | — |
| 2015 | Elastic Net | 12 | 12 | 0 | 12 / 12 |
| 2016 | Elastic Net | 12 | 12 | 0 | 12 / 12 |
| 2017 | Elastic Net | 12 | 0 | 12 | 0 / 12 |
| 2018 | Elastic Net | 12 | 0 | 12 | 0 / 12 |
| 2019 | Elastic Net | 12 | 12 | 0 | 12 / 12 |
| Covid stress | Elastic Net | 6 | 6 | 0 | — |
| Liberation Day stress | Elastic Net | 7 | 7 | 0 | — |

- In the momentum-rank months the score is each ETF's own return, and the scores are never all the same. In a quarter in which all Elastic Net coefficients are shrunk to zero, the model gives every sector the same number, and in those months the sector weights of Group 4 are equal weights, the same as Group 3's.
- In the ten-year backtest the months of 2015–2019 with the same score for every sector number 36, the same year by year as in the standalone run above. The two stress windows have 13 rebalance months in all, and in every one the scores are all the same.

### 13.2 Rank IC

Rank IC = the rank correlation between the ETFs' scores of the month and their realised excess returns (over SPY) in the next 21 trading days. It cannot be computed in months with the same score for every sector; months whose next 21 trading days had not ended when the backtest stopped are not counted either. **The 2010–2014 row is the IC of the momentum rank, not of the model.**

| Period | Rebalance months | Months with a defined IC | Mean | Median | Standard deviation | Months > 0 |
|---|---|---|---|---|---|---|
| 2010–2014 (momentum rank) | 60 | 60 | -0.028 | -0.008 | 0.420 | 28 |
| 2015–2019 (Elastic Net, continuous run) | 60 | 24 | -0.030 | -0.097 | 0.420 | 10 |
| Covid stress (Elastic Net) | 6 | 0 | — | — | — | — |
| Liberation Day stress (Elastic Net) | 7 | 0 | — | — | — | — |
| 2015–2019 (Elastic Net, standalone runs of amendment 5) | 60 | 24 | -0.030 | -0.097 | 0.420 | 10 |

- Of the 60 months of the momentum rank, the IC is defined in 60, with mean -0.028 and 28 months above zero. For Elastic Net in the continuous run it is defined in 24 months, with mean -0.030 and 10 months above zero; the scores of these 60 months are the same as in the standalone run, so the monthly IC is the same too, and the last two rows of the table are the same set of figures. In the two stress windows the scores are all the same in every month, and no month has an IC that can be computed.

### 13.3 The fits of the stress windows

| Window | Fit date | Chosen alpha | All coefficients zero | Non-zero coefficients | Training rows | Training months | Validation years | Training sample up to |
|---|---|---|---|---|---|---|---|---|
| covid | 2020-01-02 | 0.01 | yes | — | 1104 | 118 | 7 | 2019-10-31 |
| covid | 2020-04-01 | 0.01 | yes | — | 1148 | 122 | 7 | 2020-02-28 |
| covid | 2020-07-01 | 0.01 | yes | — | 1181 | 125 | 7 | 2020-05-29 |
| lday | 2025-01-02 | 0.01 | yes | — | 1764 | 178 | 12 | 2024-10-31 |
| lday | 2025-04-01 | 0.01 | yes | — | 1797 | 181 | 12 | 2025-01-31 |
| lday | 2025-07-01 | 0.01 | yes | — | 1830 | 184 | 12 | 2025-04-30 |

- All 6 fits choose 0.01, the largest of the three alphas, and all seven coefficients are shrunk to zero. Validation years: 7 in the Covid window (2013–2019) and 12 in the Liberation Day window (2013–2024).

### 13.4 Average sector shares

The ten-year backtest, in two halves (monthly mean of the target sector shares, as shares of the stock book; G1 to G4 are Groups 1 to 4):

| Sector | 2010–2014 G1 | 2010–2014 G2 | 2010–2014 G3 | 2010–2014 G4 | 2015–2019 G1 | 2015–2019 G2 | 2015–2019 G3 | 2015–2019 G4 |
|---|---|---|---|---|---|---|---|---|
| Technology | 43.4% | 21.1% | 11.1% | 11.2% | 34.6% | 17.7% | 10.3% | 8.5% |
| Communication Services | 14.4% | 7.1% | — | — | 20.0% | 10.2% | 0.9% | 0.9% |
| Consumer Defensive | 14.2% | 6.9% | 11.1% | 10.1% | 13.8% | 7.0% | 10.3% | 11.9% |
| Healthcare | 22.4% | 10.9% | 11.1% | 14.1% | 25.9% | 13.1% | 10.3% | 10.1% |
| Utilities | 5.5% | 2.7% | 11.1% | 9.0% | 5.7% | 2.9% | 10.3% | 9.7% |
| Financial Services | — | 16.1% | 11.1% | 10.1% | — | 12.9% | 10.3% | 9.9% |
| Consumer Cyclical | — | 11.0% | 11.1% | 14.4% | — | 13.6% | 10.3% | 10.0% |
| Industrials | — | 8.9% | 11.1% | 12.5% | — | 10.3% | 10.3% | 10.0% |
| Energy | — | 9.6% | 11.1% | 8.9% | — | 7.0% | 10.3% | 11.7% |
| Basic Materials | — | 3.9% | 11.1% | 9.7% | — | 2.7% | 10.3% | 10.5% |
| Real Estate | — | 1.9% | — | — | — | 2.6% | 6.2% | 6.6% |

The two stress windows:

| Sector | Covid G1 | Covid G2 | Covid G3 | Covid G4 | Liberation Day G1 | Liberation Day G2 | Liberation Day G3 | Liberation Day G4 |
|---|---|---|---|---|---|---|---|---|
| Technology | 43.6% | 23.8% | 9.1% | 9.1% | 55.4% | 31.7% | 9.1% | 9.1% |
| Communication Services | 18.7% | 10.2% | 9.1% | 9.1% | 14.9% | 8.5% | 9.1% | 9.1% |
| Consumer Defensive | 10.8% | 5.9% | 9.1% | 9.1% | 8.7% | 5.0% | 9.1% | 9.1% |
| Healthcare | 21.8% | 11.9% | 9.1% | 9.1% | 16.6% | 9.5% | 9.1% | 9.1% |
| Utilities | 5.2% | 2.8% | 9.1% | 9.1% | 4.4% | 2.5% | 9.1% | 9.1% |
| Financial Services | — | 12.1% | 9.1% | 9.1% | — | 10.1% | 9.1% | 9.1% |
| Consumer Cyclical | — | 13.9% | 9.1% | 9.1% | — | 18.5% | 9.1% | 9.1% |
| Industrials | — | 10.6% | 9.1% | 9.1% | — | 7.3% | 9.1% | 9.1% |
| Energy | — | 4.0% | 9.1% | 9.1% | — | 3.1% | 9.1% | 9.1% |
| Basic Materials | — | 2.2% | 9.1% | 9.1% | — | 1.9% | 9.1% | 9.1% |
| Real Estate | — | 2.7% | 9.1% | 9.1% | — | 1.9% | 9.1% | 9.1% |

- In 2010–2014 Groups 3 and 4 hold 9 sectors, without Real Estate and Communication Services (XLRE was listed only in 2015 and XLC only in 2018); Group 2 holds all eleven sectors from start to end. In 2015–2019 Groups 3 and 4 hold Real Estate from 2016-11 and Communication Services from 2019-07, so the monthly averages in these two rows are low. In the stress windows the columns of Groups 3 and 4 are the same.

### 13.5 Overlap of the holdings of Group 4 and Group 3

| Period | Months | Names in common (of 15, mean) | Weight overlap (mean) | Sector-weight overlap (mean) | Months with identical holdings |
|---|---|---|---|---|---|
| 2010–2014 | 60 | 10.0 | 60.6% | 72.2% | 0 |
| 2015–2019 | 60 | 12.7 | 82.7% | 88.9% | 18 |
| Covid | 6 | 15.0 | 100.0% | 100.0% | 6 |
| Liberation Day | 7 | 15.0 | 100.0% | 100.0% | 7 |

- In the two stress windows the target holdings of the two groups are identical in every month. Months with identical holdings in the ten-year backtest: 0 in 2010–2014 and 18 in 2015–2019. In the 36 months of 2015–2019 in which the model gives the same prediction for every sector, the sector shares and slots of the two groups are the same, but the holdings are identical in only 18 of them (5 in 2015, 12 in 2016, 1 in 2019); in the other 18 months 1 of the 15 names differs: when the engine selects stocks, "names held last month are kept first", and the two groups enter these months with different holdings (at the end of 2014 one group holds the book of equal weight and the other the book of the momentum rank; at the end of 2018 one holds equal weight and the other the model's rank), so 1 of the names each keeps is different. In the standalone run above, of these 36 months the holdings are identical in 25.

## 14. Checks of the addendum

Section 5 of the "Addendum to Amendment 5" of the protocol set out seven checks in advance; the results one by one:

1. **Local tests**: `test_sector.py` 20 cases, `test_sector_ml.py` 9 cases and `test_f3_main.py` all pass. The ones covering "what existed was not changed": with the two additions of this step removed, `main.py` is character for character the engine of amendment 5; with the seven additions of amendment 5 removed as well, it is character for character the engine of the addendum to amendment 4.
2. **Trial runs** (the year 2010, two runs): both completed without errors. In all 12 months of 2010 the number of eligible ETFs is 9; the first rebalance, 2010-01-04, uses signal day 2009-12-31. Of the 12 months of `M4ck`, 12 use the momentum rank and 0 the model; items failing the self-check of the monthly records: `M3ck` 0, `M4ck` 0; the daily returns of the two trial runs differ on 252 days (a momentum rank and equal weight are not the same, so they should differ), the list fingerprints in 0 months, and of the 261 common fills 0 differ in price.
3. **Is the batch on one set of data**: months in which the monthly list fingerprints of the four backtests of a window differ: `T10` 0 (of 120 months), `covid` 0 (of 6 months), `lday` 0 (of 7 months). Fill prices compared order by order on "security id, order time, order type": `T10`: of the 8,551 common fills of the six pairs, 0 differ; `covid`: of the 920 common fills of the six pairs, 0 differ; `lday`: of the 708 common fills of the six pairs, 0 differ. Cases of one ticker at one time mapping to two security ids: 0.
4. **The existing versions were not changed** (against the 12-05 backtests of the same rules): `M1`@`T10` against `S3n15g` (`4065d25a`): daily returns, stock exposure and monthly records all identical; `M2`@`T10` against `S2n15g` (`882474b7`): daily returns, stock exposure and monthly records all identical; `M1`@`covid` against `F3w` (`1e4697e9`): daily returns, stock exposure and monthly records all identical; `M1`@`lday` against `F3w` (`452edbeb`): daily returns, stock exposure and monthly records all identical. Fill prices: `M1`@`covid`: of the 292 common fills, 0 differ; `M1`@`lday`: of the 220 common fills, 0 differ; `M1`@`T10`: of the 3,119 common fills, 0 differ; `M2`@`T10`: of the 3,453 common fills, 0 differ.
5. **Model**: the 20 fits of `M4`@`T10` in 2015–2019 against those of `M4`@`IS` of amendment 5: the hash of the training rows is the same in 20, alpha and coefficients in 20; over these 60 months the eligible ETFs differ in 0 months, the predictions in 0 months, the sector shares in 0 months. The sector shares of Group 3 differ in 0 months. Months in which the target holdings of the two ways of running differ: Group 4 1, Group 3 7, all in 2015 (the continuous run carries on from the holdings of the first five years, and the rule "names held last month are kept first" then selects different stocks; see 11.3). The 6 fits of the stress windows are in 13.3.
6. **Group 4 against Group 3**: in the months with the same score for every sector (36 in the decade, 6 in Covid, 7 in Liberation Day), the sector shares and slots of Group 4 are all the same as Group 3's (in the ten-year run the target holdings are also identical in 18 of these months, see 13.5; in the two stress windows in all of them). Self-check of the monthly records of the six backtests (two groups × three windows), 266 months in all (sector shares agree with the recorded weights, slots add up to 15, at least 1 name per sector, holdings add up to the sector share sector by sector, no stock above 20%, momentum before 2015 and a fit date after): 0 failed items, 0 months with a sector left out.
7. **Record of the backtests, and nodes**: ids, LEAN version and submission times of the 14 backtests (2 trial runs, 12 main runs) are in `code/attempts.md`. Nodes were counted before every submission: at most 2 backtests of this account ran at the same time, all in `R9 Sector`. Groups 3 and 4 subscribe to the 11 sector ETFs for their history only; orders in sector ETFs in the order tables of the six backtests: 0 in all.

| Label | Window | Sector option | Backtest id | Payload hash | LEAN | Submitted (US Eastern) | Minutes | Final value |
|---|---|---|---|---|---|---|---|---|
| `M3ck` | `ck` | `S2n15eq` | `3de1effc…` | — | 2.5.0.0.18319 | 12-08 17:51 | 1.8 | (trial) |
| `M4ck` | `ck` | `S2n15en` | `dd536824…` | — | 2.5.0.0.18319 | 12-08 17:51 | 2.0 | (trial) |
| `M1` | `T10` | `S3n15` | `9ac15381…` | `d166b8fd…` | 2.5.0.0.18319 | 12-08 18:16 | 16.5 | 38,212,266.04 |
| `M2` | `T10` | `S2n15` | `d628e8b4…` | `69b6ddea…` | 2.5.0.0.18319 | 12-08 18:09 | 15.6 | 35,682,071.78 |
| `M3` | `T10` | `S2n15eq` | `4ea25b4f…` | `9ed48ad6…` | 2.5.0.0.18319 | 12-08 18:02 | 13.8 | 30,770,035.71 |
| `M4` | `T10` | `S2n15en` | `53db8bd5…` | `07a593c7…` | 2.5.0.0.18319 | 12-08 18:01 | 7.5 | 29,822,907.35 |
| `M1` | `covid` | `S3n15` | `f9e9c24b…` | `2c8c4474…` | 2.5.0.0.18319 | 12-08 17:57 | 1.2 | 10,190,072.22 |
| `M2` | `covid` | `S2n15` | `d45b1eaf…` | `49b8fb19…` | 2.5.0.0.18319 | 12-08 17:58 | 1.2 | 9,515,604.07 |
| `M3` | `covid` | `S2n15eq` | `104f2b61…` | `aad934f8…` | 2.5.0.0.18319 | 12-08 17:54 | 1.1 | 9,430,658.33 |
| `M4` | `covid` | `S2n15en` | `62f9d8ee…` | `36759db0…` | 2.5.0.0.18319 | 12-08 17:54 | 1.4 | 9,430,658.33 |
| `M1` | `lday` | `S3n15` | `4dc60b2d…` | `1250c6b0…` | 2.5.0.0.18319 | 12-08 17:59 | 1.2 | 10,265,600.04 |
| `M2` | `lday` | `S2n15` | `4efae35e…` | `09e0e1ec…` | 2.5.0.0.18319 | 12-08 18:00 | 1.5 | 10,243,305.22 |
| `M3` | `lday` | `S2n15eq` | `1fadefbe…` | `9884945a…` | 2.5.0.0.18319 | 12-08 17:56 | 1.5 | 10,359,052.40 |
| `M4` | `lday` | `S2n15en` | `565d6528…` | `53d45440…` | 2.5.0.0.18319 | 12-08 17:55 | 1.3 | 10,359,052.40 |

- All 14 backtests are in project `R9 Sector` (40439778), on the same compile (`ffdad45709bb…`), LEAN 2.5.0.0.18319, submitted on 2026-12-08, 17:51 to 18:16 US Eastern time. The full result payloads stay in the platform's Object Store; what was brought back is daily returns, stock exposure, monthly target holdings, sector shares, and the model's coefficients and scores (6 decimals), no prices.

## 15. To know before reading the numbers of this part

1. **In 2010–2014 Group 4 is not machine learning.** In those five years the model cannot be fitted yet, and the sector weights come from a momentum rank (the rank of the 126-trading-day return minus SPY's). The difference between Group 4 and Group 3 in these five years is the difference between a momentum rank and equal weight. The way the momentum score is computed is the reading taken here of the "126-trading-day momentum" in our teammate's protocol; his branch has no code that computes this score.
2. **There are two sets of figures for 2015–2019.** Those of Section 11 are the last five years cut out of the ten-year continuous backtest, starting from the holdings of the first five years; those of Section 2 start on their own from cash. The rules are the same in both, the figures differ because the starting points differ, and 11.3 sets them side by side.
3. **The two stress windows are half a year each, run on their own from cash, and are reference only.** The 6 fits of the model in these two windows have all-zero coefficients, so Group 4 is Group 3; the two identical rows in the tables are not a typo.
4. **What the sector ETFs cover has changed over time.** Before September 2016 real-estate stocks were counted in the financial ETF (XLF), and before September 2018 communication-services stocks were split between the technology ETF (XLK) and the consumer-discretionary ETF (XLY). The rule here is "a sector is held only if it has its own ETF and that ETF is eligible", so Groups 3 and 4 buy no stocks of these two sectors before the real-estate ETF and the communication-services ETF are eligible; the model and the momentum score also look at the ETFs as they were defined at the time.
5. **The sector label of a stock is the platform's label of today**, applied back to 2010 (the same as in F3 and in all earlier sector versions).
6. **This batch uses the platform data of 12-08.** In all three windows Group 1 is identical item by item to the 12-05 backtest of the same rules (daily returns, stock exposure, monthly records); the ten-year backtest of Group 2 is also identical item by item to the one of 12-05.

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
