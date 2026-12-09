
---

## 10. Discussion: what the long book cannot do, and the future route

### 10.1 PCA: in a panic, the crowd moves as one

PCA is not a trading rule in F5. It is the diagnostic that explains the limits of a long-only book. Each month the final code takes the 63-day daily returns of the 100 most traded stocks, computes their correlation matrix and records the share of total variance explained by the first principal component (PC1). PC1 is in effect the market factor. A high PC1 share means the crowd's stocks are moving together, and diversification inside the crowd has disappeared. Kritzman, Li, Page and Rigobon (2011) use the same quantity, which they call the absorption ratio, as a measure of systemic risk.

| Period | PC1 share, calm months | PC1 share, panic months | Panic months |
|---|---|---|---|
| 2010-2019 | 35% | 54% | 12 of 120 |
| 2020-2026 | 29% | 42% | 12 of 84 |
| All months | 32% | 48% | 24 of 204 |

*Panic = SPY below its 200-day average and SPY's 21-day volatility above 15% at the start of the month.*

![Figure 6. Top: PC1 share of the 100 most traded stocks' correlation. Bottom: effective number of independent bets of the book with F5's and F3's weights.](../final_f5/figures/pca_bets.png)

Three conclusions follow.

1. **Diversification inside the long book fails exactly when it is needed.** In panic months the market factor explains about 48% of the crowd's co-movement, against 32% in calm months. No choice among the crowd's long positions avoids that factor. This is why F5's main defence in a panic is the cap, which shrinks the whole book, rather than a change of names.
2. **HRP still adds diversification in normal times.** With F5's weights the book carries 3.0 effective independent bets on average, against 2.5 with F3's attention-only weights, out of 15 names. The largest single weight falls from 18% to 14% on average.
3. **Why Round 11 removed PC1.** When we clustered the 100 most traded stocks into themes (versions A2–A4), we first removed PC1. Otherwise the clustering found only "the market" and a few outliers. The themes that remained were real (technology, healthcare and staples, financials, energy, utilities) but did not improve on the sectors, so the sectors stayed.

PCA points to the next step: in a true bear market the protection has to come from something whose return is *opposite* to PC1, that is, from a short position.

### 10.2 The opposite side: short attention without support

F5 is long the crowd's attention when fundamentals support it. The opposite position is short the crowd's attention when fundamentals do *not* support it. This is the "junk" basket: the 10 most traded names outside financials and real estate with the weakest within-sector rank of gross profitability and low accruals. The literature says this is where mispricing is largest, because shorting is costly (Stambaugh, Yu and Yuan 2012). Crowd-following strategies also crash in panic states after market declines (Daniel and Moskowitz 2016). Three ways of using it were tested, each with 0.5% a year of borrowing cost:

| Version | Short leg on when | 2010–19 Sharpe / MDD | 2000–09 Sharpe / MDD | 2020–26 Sharpe / MDD | 2002 / 2008 return |
|---|---|---|---|---|---|
| **F5** (main) | never | **1.122 / 13.6%** | 0.112 / 39.9% | 0.934 / 19.5% | −14.8% / −19.5% |
| F3 | never | 1.073 / 17.1% | 0.102 / 48.5% | 1.069 / 20.2% | −15.8% / −22.8% |
| B3 (Round 11) | always, 30% of the book | 1.063 / 15.7% | −0.086 / 49.9% | 1.111 / 19.6% | −14.2% / −23.2% |
| B4 (Round 11) | in every panic, sized to the book's beta | 0.872 / 17.4% | **0.310 / 32.2%** | 1.031 / 22.1% | **−1.9% / +4.5%** |
| G2 (Round 14) | panic **and** more than half of the crowd reporting lower earnings | 1.077 / 16.6% | 0.145 / 42.0% | 1.055 / 20.5% | **+3.2%** / −22.8% |

*Reading.*
- **B4 is the bear-market strategy.** In 2008 it earned +4.5% while F3 lost 22.8% and SPY lost 36.8%. Over 2000–2009 it had the best Sharpe ratio and the smallest drawdown of all versions. But in 2010–2019 every panic was a V-shaped correction (2010, 2011, 2015–16, 2018). Each time the hedge went on near the low and lost as the market rebounded, and B4's in-sample Sharpe fell to 0.87.
- **B3 pays insurance all the time.** The junk names rose with the market for most of the decade, so an always-on short cost return (11.7% a year against F3's 14.4%) for a small reduction of risk. In 2000–2002 the junk names were the crowd's darlings and the short leg lost too.
- **G2 asks the economic question, whether this panic is a bust.** It shorts only when the panic comes with falling earnings across the crowd. In 2001–02 the earnings signal turned in November 2001 and G2 earned +3.2% in 2002. In 2008 the earnings were filed too late: the share of the crowd with falling trailing earnings stayed between 26% and 39% until May 2009, after the market's low, and the hedge never acted. From 2010 to 2019 it was on for a single day (28 June 2016, after the Brexit vote; 1 of 2,516 sessions). Its in-sample result is therefore almost exactly F3's: correct, but untested.

**Perhaps this works well in a bear market, but we are not using it.** Our data period is dominated by V-shaped recoveries: 2010, 2011, 2015–16, 2018, 2020, 2022–23 and 2025. In those, a short leg pays for insurance that is never claimed. With one bust caught (2002) and one missed (2008), we are not sure how to judge it. Twenty-seven years of data with two busts in them cannot validate a rule designed for an event that happens about once a decade. The registered Round 14 protocol would have adopted G2 on its in-sample Sharpe (0.976 against F5's 0.971), but the difference comes from a part that acted on only one in-sample day. We kept F5, the version whose every rule acted and can be judged in-sample.

**The future route.** The weak point of every version is timing: price signals (B4) cannot tell a scare from a bust, and filed earnings (G2) arrive too late. The natural next test is a faster fundamental signal: analyst earnings revisions, which lead filed earnings by one to two quarters, or credit spreads, which Round 10 found helpful in 2008. Each would be registered and judged on whether it separates 2002 and 2008 from 2011, 2015, 2018 and 2020.

### 10.3 The sectors' contributions

The professor's first question was about sectors. The final code records, every month, each sector's budget and its contribution to the stock book's return: the weight of each name at the start of the month × its price return over the month, summed by sector.

| Sector (2010–2019, in-sample) | Average budget | Sum of monthly contributions | Contribution per point of budget |
|---|---|---|---|
| Technology | 39% | +54 points | 1.39 |
| Healthcare | 24% | +32 points | 1.31 |
| Communication Services | 17% | +22 points | 1.29 |
| Consumer Defensive | 14% | +24 points | 1.70 |
| Utilities | 6% | +12 points | 2.21 |
| Total | 100% | +144 points | |

*The contributions are those of the stock book before the volatility cap and costs. They add up to the book's arithmetic return, not to the strategy's compounded return.*

![Figure 7. Each sector's share of the five sectors' 63-day dollar volume, monthly.](../final_f5/figures/sector_budget.png)

Every sector contributed positively. Technology has the largest budget because the crowd trades it most, and it contributed the most. The budget follows the money: technology's share of the budget ranged from 27% to 72% across the months of our runs. The sector structure does what the professor asked: it runs the same idea inside each sector, and it limits how far one sector can take over the book.
