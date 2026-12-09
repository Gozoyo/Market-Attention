# Round 8 (the hand-in version)

Set on 29 November 2026. Round 8 is the version we hand in: the strategy **F2**, the final research report and the delivered code. No new improvement was attempted in this round. The rules and parameters of F1 and F2 were not changed, apart from one fix to how a backtest starts (see below).

## The strategy in two sentences

- **F1**: each month, from the 50 most-traded S&P 500 stocks, pick 15 by a composite rank of dollar volume (0.50), gross profitability (0.25) and low accruals (0.25); a holding is kept while it stays in the top 30. Weights follow dollar volume with a 20% cap per stock. When the 21-day annualised volatility of these 15 stocks is above 15%, the position is scaled down in proportion and the rest is held in a Treasury-bill ETF (BIL).
- **F2** = F1 + a credit-spread switch: at each month-end, if Moody's Baa corporate yield minus the 10-year Treasury yield (FRED `BAA10Y`) is above its own average over the previous year, every stock weight is multiplied by 0.5 for the following month.

## Where things are

| Location | Content |
|---|---|
| [Archived report folder](https://github.com/nrsdjjd-spec/math-585-final-en/tree/61db7c5c1d7a8c5eb98c92da741758dc103df3fd/final_report) | The final research report |
| [Tables](https://github.com/nrsdjjd-spec/math-585-final-en/tree/61db7c5c1d7a8c5eb98c92da741758dc103df3fd/final_report/tables) and [figures](https://github.com/nrsdjjd-spec/math-585-final-en/tree/61db7c5c1d7a8c5eb98c92da741758dc103df3fd/final_report/figures) | Tables of the report (T1–T16, with CSVs and source lines) and figures (F1–F8) |
| [Archived presentation](https://github.com/nrsdjjd-spec/math-585-final-en/blob/61db7c5c1d7a8c5eb98c92da741758dc103df3fd/final_presentation/Math585_Final_Presentation.pptx) | The final presentation file (23 slides) |
| `round8/code/main.py` | The delivered code, identical to the QuantConnect project `R8 F2 Final` (id 40169823); notes in `round8/code/README.md` |

The day-by-day research log of Rounds 7 and 8 (protocols, every attempt including the ones that failed, the research ledger, the independent overfitting audit, the acceptance record of this round) is written in Chinese and kept in the Chinese repository. Sections 7 to 9 of the report summarise it in English.

## Results (all QuantConnect backtests)

The six course windows. Each window is a separate backtest that starts on the window's first day with $10 million (period return / Sharpe / max drawdown):

| | In-sample 2015–2019 | OOS A | OOS B | OOS C | Covid stress | Liberation Day stress | Guideline items met (of 16) |
|---|---|---|---|---|---|---|---|
| SPY | +72.9% / 0.83 / 19.3% | +15.5% / 2.29 / 5.4% | −20.2% / −1.72 / 21.1% | +5.7% / 0.66 / 4.5% | +2.5% / 0.32 / 33.7% | +6.0% / 0.43 / 18.8% | 10 |
| F1 | +118.0% / 1.09 / 19.0% | +23.8% / 2.37 / 9.3% | −12.1% / −1.72 / 13.0% | +10.6% / 1.05 / 7.9% | +6.5% / 0.71 / 15.6% | +3.8% / 0.28 / 13.2% | 9 |
| F2 | +104.3% / 1.23 / 14.1% | +23.8% / 2.37 / 9.3% | −5.9% / −1.73 / 6.3% | +10.6% / 1.05 / 7.9% | +1.5% / 0.24 / 12.2% | −0.2% / −0.26 / 11.0% | 10 |

All three pass both stress tests (period return above −15%).

Long history (annualised return / Sharpe / max drawdown): from 2000 to October 2026, SPY 8.2% / 0.46 / 55.2%, F1 9.8% / 0.62 / 51.3%, F2 8.7% / 0.64 / 36.9%; from 2015 to October 2026, SPY 13.5% / 0.70 / 33.7%, F1 18.1% / 1.02 / 22.8%, F2 15.6% / 1.03 / 18.8%.

How to read these numbers, following the independent audit:

- The switch is a layer of insurance. It buys smaller drawdowns and it costs return: over the full period the maximum drawdown goes from 51.3% to 36.9% and the annual return from 9.8% to 8.7%; since 2015 it costs 2.5 points a year for 4.0 points less drawdown.
- The 50% reduction and the one-year window were written down before the backtests. The choice of the credit spread among three candidate indicators was made after seeing results for 2015 onward, so no period in the data is an out-of-sample test of the switch.
- Since 2015, F1 held at a constant 80% has about the same drawdown as F2 (18.4% against 18.8%). What F2 adds beyond simply holding less comes from 2000–2002.
- Over the full period only the effect of the volatility cap is statistically distinguishable (Sharpe difference +0.20, 95% interval +0.04 to +0.36). For F1 against SPY and for F2 against F1 the intervals include zero.

## Reproducing

1. Open the QuantConnect project `R8 F2 Final` (40169823). Its code is `round8/code/main.py`.
2. Change only the four project parameters, not the code: `start`, `end`, `switch` (`on` = F2, `off` = F1) and `universe` (`sp500`; use `top500` before August 2009). The dates of the six course windows and of the four long periods are in `round8/code/README.md`.
3. Every table of the report has a source line. The backtest id, run date and LEAN version behind each table are in Appendix D of the report and in [the archived backtest catalog](https://github.com/nrsdjjd-spec/math-585-final-en/blob/61db7c5c1d7a8c5eb98c92da741758dc103df3fd/final_report/tables/native_runs_used.csv).
4. Fundamental data on QuantConnect are revised over time. A backtest repeated a few days later can differ by one holding in a few months, which is why every result is recorded with its backtest id and run date.

The delivery project was checked against the research engine: F1 and F2 on nine periods each, 18 backtests. The platform's 27 summary statistics, the equity on every calendar day and every order are identical.

## What changed since Round 7

- **Name.** F2 means "F1 + the credit-spread switch with halving" and nothing else.
- **Start of a backtest.** When a backtest begins on a day for which the constituent list is not yet available, the earlier engine did not build the book in that month. It now builds the book on the first trading day the list is available, using the signal from the last close of the previous month. Only the Covid window is affected (first position on 4 February 2020); every other window is unchanged day by day. The Covid-window figures from before the fix (F1 +11.0% with a 7.3% drawdown, F2 +5.4% with 3.6%) are superseded.
- **Numbers in the report.** Everything on the main line was re-run as QuantConnect backtests (94 backtests in the night of 29 November 2026). The one exception is the 38 market-level exposure rules in Section 8.2 of the report, which are local simulations and are labelled as such.

## Checks on the numbers of the report

- Every table that can be recomputed from daily equity, exposure and switch records was recomputed independently of the report's source tables and compared cell by cell (Tables 2, 7, 8, 12, 13, 14, 16, 20, 21, 23 and Appendix C: 931 cells, no difference in the final version).
- Every number in the report was looked up in the source tables; a number inside a table was looked up only in that table's own source file.
- The wording was checked sentence by sentence, twice, by a separate overfitting audit.

## Not done yet

- Paper trading (waiting for the start date from the professor).
- The blind out-of-sample window (not announced yet).
