
---

## 11. Why it may work in live trading

We have about two decades of backtests and no long live record. Four arguments do not depend on the backtest.

1. **The mechanisms are structural, not statistical.** Attention concentrates in a few names because attention is scarce, and that will not change. Profitable, cash-backed earnings persist because accounting accruals reverse. Volatility clusters because information arrives in bursts. None of these needs a parameter estimated on 2010–2019 to stay true.
2. **The machine learning is fitted every day on the strategy's own recent data.** HRP and HAR are refitted from the last 252 days each time they are used. They need no training period and carry no coefficient learned in the backtest. In live trading they will adapt to whatever correlations and volatility the next year brings, as they did in every year of the backtest.
3. **Learning risk generalises better than learning returns.** In our own research every model of returns failed out of its sample, and both models of risk passed. This matches the literature: volatility forecasts work across markets and decades (Corsi 2009), while most return anomalies decay after publication (McLean and Pontiff 2016).
4. **It trades only the most liquid U.S. stocks, once a month, at market-on-close.** At USD 10 million each name is a tiny fraction of daily volume, so live fills should match the backtest's closing prices closely. The 10 bp cost per side is conservative for these stocks.

*What could break it.*
- A long bear market led by the crowd's own names, as in 2000–2002. F5 would lose less than the market but would not make money.
- A market in which attention stops paying, for example if dollar volume becomes dominated by passive flows that carry no information about individual firms.
- Rapid V-shaped crashes, in which any rule that waits for evidence re-enters late (Section 6.4).

We report these risks rather than tune them away.

---

## 12. Implementation and code

### 12.1 The QuantConnect project

The final strategy is one Python file, `main.py` (≈ 820 lines), in the QuantConnect project **"Math585 F5 Final (Attention DV, HRP, HAR)"** (project id 40728674). It is organised in layers that match this report:
- parameters, each with its reason;
- ML 1: `hrp_weights`;
- ML 2: `har_forecast`;
- point-in-time fundamentals and sector helpers;
- the algorithm: universe, daily driver, Layer 1 book, Layer 2 cap, orders, report.

Running the file with no parameters runs the in-sample period (2010–2019) with the S&P 500 universe and USD 10 million. The optional parameters `start`, `end` and `universe` select the other periods.

### 12.2 Verification

The final file was written from the delivered F3 file by adding the two ML functions and the reporting diagnostics. It was then checked day by day against the research engine's F5 runs. Every daily return and every daily exposure is identical (largest difference 0) in:
- the Covid window (126 days);
- OOS A (125 days);
- OOS B (126 days);
- OOS C (127 days) and the Liberation Day window (123 days);
- the full 2020–2026 run (1,740 days);
- the full 2010–2019 in-sample run (2,516 days);
- the 2000–2009 run ({L00_STATUS}).

The research engine, with all its options, stays in the repository for reproducibility (`round13/code`, `round14/code`).

### 12.3 Look-ahead control

- **Signals.** Every signal uses data up to the previous close. Orders are placed at 10:00 and filled at the close.
- **Fundamentals.** Fundamental data are used only after their filing date.
- **HAR fit.** The HAR regression uses only days whose 21-day target window has already ended.
- **HRP fit.** HRP uses the 252 days before the rebalance.
- **Universe.** The S&P 500 universe is QuantConnect's point-in-time constituent list, so stocks that later left the index are included while they were members.

### 12.4 Costs

Every order pays 10 bp of traded value, the T-bill ETF included. Total costs over 2010–2019 were USD 0.83 million, about 0.4% of average equity per year. The trade band (0.10) and the keep rule (2 × slots) exist to keep these costs low. F5 trades slightly more than F3 (USD 0.79 million) because HRP weights change when correlations change.

---

## 13. Limitations

- **The Sharpe improvement over F3 is not statistically significant** (Section 4.4). Our claim is about drawdowns and consistency.
- **One post-hoc rule.** The maximum in the cap was added after seeing the Covid result of F5a. It has no parameter and was run once on all periods, but it was not registered in advance.
- **The sector set was chosen with 2020–2026 visible.** In Round 9 the eight combinations of sectors, number of names and sizing were defined on 2010–2019 before being run on 2020–2026, but the team picked F3 among them after seeing both periods. The years since 2020 are therefore not an untouched test of the sector step.
- **2000–2009 uses a different universe** (the 500 most traded stocks), because index membership before 2010 is not available on the platform.
- **The out-of-sample windows do not meet the 10% drawdown and 4-month duration guidelines.** In-sample the maximum drawdown is 13.6%.
- **Short six-month windows started from cash** penalise any strategy whose risk control needs history (Section 8.3).
- **The bear-market extension** (Section 10) rests on one bust caught (2002) and one missed (2008). We cannot validate it on our data.
- **Capacity has not been measured.** At USD 10 million it is not a constraint for these stocks; at several billion it would need a study of market impact.

---

## 14. Conclusion

F5 follows the market's attention.
- **Dollar volume** decides which sectors and which stocks matter.
- **Gross profitability and low accruals** decide which of them to trust.
- **Two learned risk models** decide how much to hold: HRP for each name, HAR for the whole book.

Each rule answers one question, with a reason from markets and the literature that does not rely on the backtest.

In its in-sample period, 2010–2019, F5 earned the market's return with a Sharpe ratio of 1.12 against 0.90, a maximum drawdown of 13.6% against 19.3%, a daily volatility of 0.72% and a daily 95% VaR of 1.2%. It met the 0.6 Sharpe guideline in four 12-month windows out of five and lost money in one year of ten. Its drawdowns were lower than F3's in every long period, including the bear decade of 2000–2009 and the crowd-led rally of 2020–2026. What it gives up, return when a few crowd names lead, is what its design says it will give up.

The opposite side of the idea, selling short the crowd's names that lack fundamental support, may be what turns the strategy into a bear-market strategy. Our data are dominated by V-shaped recoveries, and we cannot yet judge it. It is where we would go next.

---

## Team roles

| Member | Role and responsibility |
|---|---|
| **Zhengyue Guo** | ML method and risk control: the HRP and HAR risk models, the volatility cap and its re-entry rule, the risk statistics and verification of the final code |
| **Haici Song** | Long strategy and testing: the attention and fundamentals selection (F1 to F3), the sector structure, and the long-only backtests |
| **Ethan Cheng** | Short-long and testing: the hedge and short-leg designs (B1–B5, F4), the panic and regime-switch tests (Round 14) and their backtests |
| **Advait Bhaskar Pandit** | Reasoning and test support: the literature behind each indicator, the narrative and parameter reasoning, and support for the test programme |

## Statement on the use of AI tools

We used AI assistants (large language models) to discuss design ideas, to help write and debug the QuantConnect code, to run and summarise the backtest programme, and to help draft this report. The research direction, the design choices and the final decisions were made by the team. All code, results and text produced with AI assistance were reviewed by team members, and every number in this report was recomputed from the backtests' daily series by the scripts in `final_f5/analysis`.
