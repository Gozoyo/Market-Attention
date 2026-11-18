# Adaptive Recovery Follow-up

After DD3/DD5 reduced drawdown in the 2022 window but left the 2015–2019 portfolio underwater longer, two faster re-entry rules were tested in-sample. Both kept the 5% entry trigger and 50% stock cut. `DD5_REC75_3` restores when reference drawdown is below 75% of the trigger for three sessions; `DD5_REC90_2` uses 90% for two sessions.

| Candidate | Max drawdown | Underwater duration | Custom Sharpe | Daily volatility | Net return | Fees | First trigger | Drawdown at trigger | Long exposure | First restore |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| B0 | 19.02% | 14.0 mo | 1.094 | 0.76% | 118.65% | $388,833 | — | — | — | — |
| DD5 | 13.96% | 23.0 mo† | 0.914 | 0.74% | 71.73% | $437,599 | 2015-08-21 | 6.11% | 46.66% | 2015-10-30 |
| DD5_REC75_3 | 14.75% | 17.6 mo | 0.902 | 0.76% | 72.28% | $509,220 | 2015-08-21 | 6.11% | 46.66% | 2015-10-28 |
| DD5_REC90_2 | 12.80% | 17.0 mo | 0.989 | 0.77% | 82.33% | $513,369 | 2015-08-21 | 6.11% | 46.66% | 2015-10-26 |

Underwater duration is measured in calendar days divided by 30.4375; † indicates that the longest underwater episode is censored by the window end.

`DD5_REC90_2` was advanced to the other five windows because it had lower drawdown and shorter underwater duration than both the original DD5 rule and `DD5_REC75_3` in the training window. It still fails the 10% drawdown and four-month duration targets in training; the out-of-sample results determine whether this quicker recovery generalizes.
