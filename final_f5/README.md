# F5 final: data, code and supporting materials

**Strategy.** Follow the Market's Attention (F5): long dollar-volume selection in five sectors with two fundamental checks, weights from Hierarchical Risk Parity (HRP), and total exposure from a HAR volatility forecast. Long-only, US large caps, T-bills for idle money. In-sample period granted to the team: 2010–2019.

## Deliverables

| Deliverable | Where |
|---|---|
| a. Presentation (22 slides, team roles on slide 2) | `../final_presentation_f5/Math585_F5_Final_Presentation.pptx` (and `.pdf`) |
| b. Standalone research report | [PDF](../final_report_f5/submission.pdf) · [Word](../final_report_f5/submission.docx) · [Source](../final_report_f5/submission.md) |
| c. Data and supporting materials | this folder |
| d. Final QuantConnect project | "Math585 F5 Final (Attention DV, HRP, HAR)", project id 40728674 |

## This folder

| Path | What it is |
|---|---|
| `code/main.py` | The final QuantConnect algorithm (class `F5Final`). Runs 2010–2019, S&P 500, USD 10M with no parameters; `start`, `end`, `universe` (`sp500` or `top500`) select other periods. |
| `analysis/metrics.py` | Computes every statistic in the report from the raw daily series: `data/metrics.csv`, `yearly.csv`, `drawdowns.csv`, `rolling_sharpe.csv`, `bootstrap.csv`, `daily_*.csv`. |
| `analysis/diagnostics.py` | PCA (PC1 share of the 100 most traded stocks), effective number of bets, sector budgets and contributions from the final runs' monthly books: `data/monthly_diagnostics.csv`, `sector_contribution.csv`, `diagnostics_summary.json`. |
| `analysis/charts.py` | Draws the report figures into `figures/` (PNG and PDF), including stock exposure in the 2022 course window. |
| `data/raw/*.json` | One file per QuantConnect backtest: dates, daily strategy return, T-bill return, SPY return, stock exposure, volatility estimates; `final_*` files also hold the monthly books. `_meta` names the backtest id. Prefixes: `final_` = final code (project 40728674), `r11_` = Round 11 engine (F3, A1–A5, B1–B5), `r13_` = Round 13 (F5a, F5b), `r14_` = Round 14 regime switches (project 40725242). |
| `data/metrics.csv` | Every version × every window: return, Sharpe, Sortino, max drawdown, drawdown length, daily vol, VaR/CVaR, beta, alpha, hit ratios. |

Window suffixes: `L10` 2010–2019 (in-sample), `L00` 2000–2009 (top-500 universe), `L20` 2020–2026, `IS` course in-sample 2015–2019, `OA` / `OB` / `OC` course out-of-sample windows (2024 H1, Apr–Sep 2022, May–Oct 2026), `CV` Covid Feb–Jul 2020, `LD` Liberation Day 2025 H1.

## Reproduce

```
cd analysis
python metrics.py        # statistics
python diagnostics.py    # PCA, effective bets, sectors
python charts.py         # figures
cd ../../final_report_f5
python assemble.py       # paper_full.md, Section 10 and appendices filled from the data
python figures/plot_comparisons.py  # F5 overlays on the three original exhibits (pandas and Matplotlib)
python build_submission.py         # submission.docx and PDF from the 24-page Word template (python-docx, pypdf, soffice)
node build_docx.js       # extended research edition, paper.docx
cd ../final_presentation_f5
node build_deck.js <path to apply_theme.js>   # the deck (needs pptxgenjs)
```

## Verification

The final `main.py` was checked day by day against the research engine's F5 runs: the daily return and the daily exposure are identical (largest difference 0) in the Covid, OOS A, OOS B, OOS C and Liberation Day windows and in the 2010–2019 and 2020–2026 runs.
