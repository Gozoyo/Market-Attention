# Round 12 protocol: making the two Round 11 findings usable

> Written 2026-12-09 during Round 11 phase 3, before any Round 12 backtest. QuantConnect project `R12 Crowd`. Engine: `round12/code/main.py` = the Round 11 engine plus four options whose defaults leave the Round 11 behaviour unchanged (diff in `round12/r12_vs_r11.diff`).

## What Round 11 had shown when this was written (2010–2019, annual return / Sharpe / max drawdown)

- F3 = 14.37% / 1.073 / 17.1%. **HRP sizing (A1) = 13.49% / 1.162 / 11.4%**: risk-based sizing of the names that attention picks is the one ML step that helped; it does so by moving most of the money into the defensive picks (≈ 68% in five names at the end of 2019).
- Unsupervised themes across all sectors (A2–A4) and the supervised ranking model (A5, 12.08% / 0.922) were worse than F3 — consistent with Round 10: there is little to learn about *returns*; there is something to learn about *risk*.
- **Panic hedges lost in 2010–2019** (B1 0.834, B2 0.838, B4 0.872): every panic episode of the decade (2010, 2011, 2015–16, 2018) was a V-shaped correction and the hedge was short into the rebound — exactly the "momentum crash in panic states" of Daniel & Moskowitz (2016): the danger in a panic is the rebound, not only the fall.
- The always-on short of attention-without-support (B3, 30%) cost return but kept the Sharpe ratio (11.70% / 1.063 / 15.7%).
- Phase-3 results (2000–2009, 2020–2026, course windows) were not yet known.

## The four options

| Option | Narrative question | Rule |
|---|---|---|
| `size=mix` | Can we keep "attention sizes the book" and still get HRP's risk control? | weight ∝ √(dollar-volume weight × HRP weight), 20% cap |
| `cap=har` | ML for risk: forecast the book's volatility instead of assuming the last 21 days persist | Each day, on the book's own past 252 days: least-squares fit of log realised vol of the next 21 days on log rv5, rv21, rv63 (HAR form, Corsi 2009), only on days whose target has ended; the forecast replaces the 21-day estimate in the cap |
| `pd=10` | Hedge only a *persistent* panic (a bear market), not a V-shaped scare | panic only after the raw condition has held 10 consecutive sessions (two trading weeks) |
| `hedge=junk2` | Lean against unsupported attention harder when the crowd panics | junk short 30% of the stock book in calm, 60% in panic |

## Runs

**Screening, 2010–2019 continuous** (8 runs): M1 `size=mix`; H1 `cap=har`; H2 `size=hrp;cap=har`; P1 `hedge=spy;pd=10`; P2 `hedge=junkp;pd=10`; J2 `hedge=junk2`; C1 `size=mix;hedge=junk`; C2 `size=hrp;hedge=junk2`.

**Extension** (fixed now, run for all 8): 2000-01-01 to 2009-12-31 (`uni=top500`) and 2020-01-01 to 2026-12-03.

**Choice of a candidate main version (rule fixed now):** among F3, Round 11's A1 and F4, and the 8 runs above, the candidate is the version with the highest *average* Sharpe ratio over the three long periods (2000–09, 2010–19, 2020–26), provided its maximum drawdown is below F3's in at least two of the three periods. It is then run on the six course windows. Ties within 0.03 go to the lower average maximum drawdown. Results of the course windows do not change the choice.

## Not done

No other parameter values; no change to F3's files. The team decides whether anything replaces F3.
