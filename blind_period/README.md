# Blind out-of-sample test: F5, 6 March – 6 December 2023

The blind out-of-sample period was released on 9 December 2026 at 15:00: **March 6, 2023 – December 6, 2023**. We ran the final F5 code on it once, unchanged.

| Item | Value |
|---|---|
| Code | `main.py`, the final F5 file, unchanged (SHA-256 prefix cc1b52da12dbe39b) |
| QuantConnect | project "F5" (id 40738046), backtest c551d8ebf256043c580588905a2f220c, LEAN 18319 |
| Parameters | start = 2023-03-06, end = 2023-12-06, universe = sp500 (no other parameter exists) |
| Start | from cash, USD 10 million; 10 bp of traded value per order |

## Results

| | F5 | SPY |
|---|---|---|
| Total return | **+22.3%** | +13.8% |
| Annualised return | 30.2% | 18.4% |
| Sharpe ratio (excess over T-bills) | **1.88** | 1.02 |
| Sortino ratio | 2.96 | 1.52 |
| Maximum drawdown | **7.6%** | 10.0% |
| Longest drawdown (peak to recovery) | 3.6 months | 4.0 months |
| Daily volatility | 0.74% | 0.79% |
| Daily 95% value-at-risk (historical) | 1.11% | 1.36% |
| Worst day | −1.66% | −1.84% |
| Beta to SPY | 0.79 | 1.00 |
| Average stock exposure | 95.6% | 100% |
| Fees | USD 31,238 (200 orders) | — |

Statistics are computed from the daily series in `f5_blind_daily.csv` (Sharpe and Sortino against the daily return of BIL, annualised with √252). The platform's own report shows a net profit of 22.301%, a drawdown of 7.6% and a Sharpe ratio of 1.585 (it uses its own risk-free rate).

**Course guidelines**

| Guideline | F5 | Met |
|---|---|---|
| Maximum drawdown < 10% | 7.6% | yes |
| Drawdown duration < 4 months | 3.6 months (peak 28 Jul, trough 27 Oct, recovered 14 Nov 2023) | yes |
| Sharpe ratio ≥ 0.6 | 1.88 | yes |
| Daily volatility < 1% | 0.74% | yes |

**Month by month**

| Month | F5 | SPY |
|---|---|---|
| Mar 2023 (from the 6th) | +3.5% | +1.7% |
| Apr | +3.2% | +1.6% |
| May | +5.2% | +0.5% |
| Jun | +5.3% | +6.5% |
| Jul | +3.0% | +3.3% |
| Aug | −2.0% | −1.6% |
| Sep | −4.3% | −4.7% |
| Oct | +0.7% | −2.2% |
| Nov | +6.8% | +9.1% |
| Dec (to the 6th) | −0.5% | −0.4% |

## What happened

- **March.** The book was built on the first day. The volatility cap held stocks at about 63% of the account through March 2023 (the month of the regional-bank failures), then raised it to 75% on 28 March and 79% in early April. Over the whole period stocks averaged 95.6% of the account.
- **March to July.** F5 gained in every month. Technology and communication had about two thirds of the sector budget; HRP gave large weights to Walmart, Johnson & Johnson and UnitedHealth (14–17% each in March).
- **August to October.** The one drawdown, 7.6%, from 28 July to 27 October, while SPY fell 10.0%. F5 lost less than SPY in September and gained in October when SPY fell.
- **November.** Both recovered; F5 passed its July high on 14 November, SPY on 30 November.
- **Diversification.** The effective number of independent bets of the book (squared diversification ratio) was 2.2–3.2 with F5's weights, against 1.8–2.4 with dollar-volume weights alone (`f5_blind_monthly_holdings.csv` has both weights for every month).

Ticker note: QuantConnect shows Meta as `FB` in this period.

## Files

| File | What it is |
|---|---|
| `main.py` | The F5 code that was run |
| `f5_blind_daily.csv` | Each day: strategy return, T-bill return, SPY return, stock exposure, 21-day volatility, HAR forecast, volatility used by the cap |
| `f5_blind_statistics.csv` | The statistics above, F5 and SPY |
| `f5_blind_monthly.csv` | Monthly returns, F5 and SPY |
| `f5_blind_monthly_holdings.csv` | The 10 monthly books: names, sectors, F5 weights and dollar-volume weights |
| `f5_blind_payload.json` | Everything the backtest wrote out (daily series, monthly records, summary), decoded from its log |
