# 2022 selloff timeline

The window is April 1–October 1, 2022. Drawdown signals use the independently simulated original-F1 reference portfolio. Stock exposure is the candidate's long allocation as a fraction of NAV. Option delta is signed dollar delta divided by NAV; the short-window option backtests predated daily delta logging, so their delta path comes from the continuous PUT runs.

| Candidate | First protection action | Reference loss at action | Stock exposure after action | First restore/re-entry | Min–max stock exposure | Option delta/NAV in 2022 | Hedge cost details |
|---|---|---:|---:|---|---:|---:|---|
| DD3 | 2022-04-12 | 3.91% | 17.84% | — | 11.04%–36.42% | — | — |
| DD5 | 2022-04-25 | 5.39% | 18.02% | — | 11.04%–36.42% | — | — |
| DD5_REC90_2 | 2022-04-25 | 5.39% | 18.02% | 2022-08-05 | 11.04%–40.38% | — | — |
| EW94 | first 10% target trim 2022-05-03 | — | — | — | 24.97%–44.90% | — | — |
| EW85 | first 10% target trim 2022-04-28 | — | — | — | 25.00%–55.94% | — | — |
| PUT12 | — | — | — | — | 22.38%–46.95% | -6.01% to -0.87%; first nonzero 2022-04-01 | premium 0.44% NAV; fees $42; exits $39,947 |
| PUT24 | — | — | — | — | 22.25%–46.99% | -12.07% to -1.74%; first nonzero 2022-04-01 | premium 0.91% NAV; fees $86; exits $80,265 |

DD3 triggered on April 12 at a 3.91% reference drawdown; DD5 and DD5_REC90_2 triggered on April 25 at 5.39%. DD3 and the original DD5 rule did not restore before the window ended. DD5_REC90_2 restored on August 5 under its 90%-of-trigger, two-session recovery rule.

The continuous PUT12/PUT24 delta path and option costs are filled in from their completed runs. Missing delta rows mean that result has not yet been collected; they are not zero exposure.
