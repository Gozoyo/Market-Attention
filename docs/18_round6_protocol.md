# Round 6 protocol: multi-factor enhancement with dollar volume as the main line

Written on 2026-11-08, before any of the round's formal backtests. The conclusions of the early round-6 exploration are the starting point:

- Version 4.1's selection carries information: in a permutation test it beat 96.5% of random selections (p = 0.04).
- Under the same 15% risk control, it earns about 3 points a year more than QQQ.
- Momentum, portfolio optimization and ETF rotation add nothing among the very largest stocks.
- Gross profitability and a factor-momentum switch showed promise, but neither passed every rule.
- Which stocks happen to fill the open slots alone moves the five-year Sharpe by 0.05–0.06 at random, so differences within 0.1 must be judged with a permutation test.

## 1. Idea

Treat Version 4.1 as a "dollar-volume index": selected by dollar volume, weighted by dollar volume, with a 15% volatility cap. Round 6 adds other factors on top of this index to adjust which stocks are held and how much of each. Dollar volume always stays the main factor; the other factors only enhance it and do not start a new strategy.

## 2. Data discipline (unchanged)

- All numbers come from QC backtests on QC data, including Morningstar fundamentals, computed from the data available at the time.
- Choices look only at the 2015–2019 training period. 2009-08 to 2014-12 and 2000–2009 (top 500 by dollar volume across the whole market) are used only to veto.
- Nothing after 2020 is run in this round.
- Every backtest is logged; literature is used only if its sample ends before 2019.

## 3. Factor library (definitions take the literature's defaults, no tuning)

| Class | Factor | Source |
|---|---|---|
| Main line | 63-day average dollar volume | Version 4.1 |
| Size | Market cap | Fama & French (1992) |
| Profitability | Gross profit / total assets | Novy-Marx (2013) |
| Profitability | Operating profit / book equity | Fama & French (2015) |
| Earnings quality | Low accruals | Sloan (1996) |
| Safety | Low leverage, low earnings volatility | Asness, Frazzini & Pedersen (2019) |
| Investment | Low asset growth | Cooper, Gulen & Schill (2008) |
| Value | Book-to-market, earnings yield, free-cash-flow yield | Fama & French (1992); Lakonishok, Shleifer & Vishny (1994) |
| Momentum | 12-1 month return | Jegadeesh & Titman (1993) |
| Low risk | 252-day volatility, beta | Ang et al. (2006); Frazzini & Pedersen (2014) |
| Shareholder yield | Dividends plus net buybacks | Boudoukh et al. (2007) |
| Earnings momentum | Standardized unexpected earnings | Bernard & Thomas (1989) |
| Control | 21-day reversal | Jegadeesh (1990) |

The final list follows the literature review and QC data coverage. Factors with insufficient coverage are not admitted, and the reason is recorded.

## 4. Stage A: factor diagnostics (IC) decide which factors are admitted

- At each month end, among the top 50 stocks by dollar volume, compute each factor's cross-sectional rank and its rank correlation (IC) with next month's return.
- Next month's return is used only for evaluation and plays no part in that month's trading.
- Run once for each of the three periods: training, 2009–14 and 2000–09.

**Admission rule (training period only):**
- Mean IC > 0, with t ≥ 1.5 (Newey–West);
- Mean IC of the same sign in the first and second halves of the training period.

**Veto:** a factor is not admitted if its mean IC in 2009–14 or 2000–09 is < 0 with t ≤ −1.5.

**Recorded but not admitted:** a factor that fails in the training period but has a clearly positive IC in 2000–09 (value, for example) is recorded as a "long-bear insurance candidate" and does not enter stage B's choices.

## 5. Stage B: composite score and construction forms

**Composite score:** the dollar-volume rank takes half, and the admitted factors split the other half equally; each factor is first turned into a rank score within the pool. These weights are fixed in advance and not tuned.

**Five construction forms, fixed in advance:**

| Code | Method | Source |
|---|---|---|
| F1 integrated selection | Within the top 50 by dollar volume, select 15 by composite score, buffer 30, weight by dollar volume, 20% cap per stock | Bender & Wang (2016); Fitzgibbons et al. (2017) |
| F2 tilted weights | Selection as in Version 4.1; weight = dollar volume × S(z), where z is the composite without dollar volume; S(z) = 1 + z for z ≥ 0 and 1/(1 − z) for z < 0; 20% cap per stock | MSCI factor-tilt index method |
| F3 broad tilt | Hold all of the top 30 by dollar volume, weight = dollar volume × S(z), 10% cap per stock | As above |
| F4 portfolio mix | Half Version 4.1, half a pure factor portfolio (15 of the top 50 by the admitted factors, equal weight) | Ghayur, Heaney & Platt (2018) |
| F5 tracking-error optimization | Benchmark: top 30 by dollar volume, dollar-volume weighted; expected excess = 0.05 × volatility × z; tracking error ≤ 4%; long only, ≤ 20% per stock; Ledoit–Wolf covariance | Grinold & Kahn (2000) |

Every form keeps Version 4.1's 15% volatility cap on top, with no leverage.

## 6. Stage C: robustness and veto (only for the top two of stage B)

1. **Permutation test:** each month, shuffle the composite score at random within bands of 10 by dollar volume, 199 times, and see where the real result ranks.
2. **Neighbours:** dollar-volume share 1/3 and 2/3; pool of 30 and 50; holding 10 and 20.
3. **First and second halves** compared separately.
4. **Veto periods:** 2009–14 and 2000–09.

## 7. Stage D: long-bear insurance layer

- Factor-momentum switch: when the concentrated book's excess return over the past 12 months is negative, switch to the equal-weight top 50.
- Treat it as a risk preference with acceptance conditions fixed in advance: a training-Sharpe cost ≤ 0.05, and a 2000–09 max drawdown at least 5 points lower.

## 8. Final adoption rules (all must hold to replace Version 4.1)

1. Training Sharpe ≥ Version 4.1 + 0.05 (≥ 1.066);
2. Permutation test p ≤ 0.10 on Sharpe or max drawdown;
3. 2009–14: Sharpe ≥ Version 4.1 in the same period − 0.10 (≥ 0.766), max drawdown ≤ Version 4.1 + 5 points; 2000–09: max drawdown ≤ 57.7%;
4. At least two-thirds of the neighbours with Sharpe ≥ Version 4.1 + 0.02.

If these do not all hold, keep Version 4.1 and report the results as they are. In addition, check the training and veto periods against the course's 2026-11 evaluation guidelines (daily volatility < 1%, Sharpe ≥ 0.6, drawdown < 10%, and so on).
