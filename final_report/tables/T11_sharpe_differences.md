# Table 11. Sharpe ratio differences with 95% confidence intervals

| Comparison | 2000–2009 | Aug 2009–2014 | 2015–2019 | 2020–Oct 2026 | Full period |
|---|---|---|---|---|---|
| F1 minus F1 without the volatility cap | +0.19 [−0.10, +0.47] | +0.05 [−0.14, +0.25] | −0.03 [−0.28, +0.25] | +0.09 [−0.17, +0.33] | +0.20 [+0.04, +0.36] |
| F1 minus V4.1 (dollar volume only) | +0.16 [+0.02, +0.32] | +0.03 [−0.11, +0.17] | +0.10 [−0.05, +0.25] | +0.03 [−0.13, +0.20] | +0.07 [−0.01, +0.15] |
| F1 minus SPY | +0.03 [−0.38, +0.42] | −0.17 [−0.59, +0.25] | +0.27 [−0.18, +0.71] | +0.31 [−0.28, +0.82] | +0.16 [−0.09, +0.41] |
| F1 minus SPY with the same 15% volatility cap | +0.03 [−0.32, +0.37] | −0.22 [−0.60, +0.16] | +0.32 [−0.11, +0.73] | +0.33 [−0.15, +0.78] | +0.12 [−0.09, +0.33] |
| F1 minus 50 equally weighted pool stocks with the same cap | +0.00 [−0.26, +0.25] | −0.10 [−0.47, +0.26] | +0.35 [−0.03, +0.74] | +0.31 [−0.16, +0.76] | +0.13 [−0.07, +0.31] |
| F2 minus F1 | +0.12 | −0.17 | +0.13 | −0.05 | +0.03 [−0.09, +0.14] |
| F2 minus SPY | +0.14 [−0.30, +0.59] | −0.34 [−0.76, +0.10] | +0.40 [−0.17, +1.00] | +0.26 [−0.41, +0.87] | +0.19 [−0.11, +0.47] |

Notes.

- Each cell: difference in Sharpe ratio [95% interval]. Interval from a paired circular block bootstrap of daily excess returns (block length 21 trading days, 5,000 draws, percentile interval). An interval that includes zero means the two versions cannot be told apart.
- F2 minus SPY: computed by `final_report/_work/make_tables_T10plus.py` from the daily returns of the F2 backtests (label `CR12H`, project 39995030) and SPY over the same days, with the bootstrap function used for the rows above (`round7/code/r7_6/runs.py`, `sharpe_diff_ci`; seed 20261125).
- F2 minus F1: point estimates by period and the full-period interval as reported in the credit-spread study (`round7/recession_switch/衰退开关_报告.md`, section 14), which uses the same bootstrap; single-period intervals for this row all include zero and are not repeated here.
- Permutation test of the quality signals (Round 6 report): quality ranks shuffled at random within groups of 10 stocks of similar dollar volume, 199 repetitions, in-sample period; F1's Sharpe ratio was above 94.5% of the shuffled versions (p ≈ 0.06).
- Source: daily returns of QuantConnect native backtests. F1, V4.1, F1 without the cap, SPY with the cap and the equal-weighted portfolio: project 39984824, run 2026-11-25, 10 bp per side. F2: project 39995030. The F1 run in project 39984824 differs from the F1 of Table 2 in the third decimal because the platform revised some fundamental data between the two run dates.
