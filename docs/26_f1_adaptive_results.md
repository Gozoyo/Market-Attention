# F1 adaptive research results

Project: F1 Loss Mitigation (QuantConnect project 39419064)

The feedback-loop plan completed 84 new cloud backtests: 12 opening tests, 24 first-round cut tests, 24 trend-signal tests, and 24 final checks. Tests ran with up to eight concurrent jobs. Two API timeouts were reconciled by retrieving their already-created backtests; no duplicate submissions were made.

The strongest result was the 50-session trend signal with a 10% volatility cap (`M2T_VC10_C50`). It passed 13 of 16 non-cash risk checks and all four checks in out-of-sample A and C, plus both stress windows. It still failed the in-sample window and out-of-sample B, so it passed 4 of 6 complete windows. Caps of 6.5% and 7.5% tied this score; 8.5% was worse.

The main remaining bottleneck is out-of-sample B: the strategy's Sharpe ratio remains negative there even when drawdown is acceptable. The adaptive changes improved the total check count versus the earlier baseline, but did not produce an all-window pass. No further variant was started after the planned 84 tests were complete.

Results and run IDs are recorded in `/Users/Ethan/Documents/ChatGPT/Algorithmic Trading/research/f1-cap-yield-adaptive/validator_reports.json` and the per-run folders beneath that directory.
