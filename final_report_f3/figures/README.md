# Figures of the F3 report

The revised F3 report uses `sector_budget`, `equity_drawdown`, `yearly`, `cap_covid`, and `concentration`, plus a two-episode version of the original selloff exhibit. Run `python final_report_f3/figures/plot_selloffs.py` from the repository root with Matplotlib installed to rebuild `two_selloffs.png`. It uses the archived daily portfolio values and closing F3 stock exposure. Both panels show the same return and exposure scales, and the COVID panel extends through June to include the recovery. This directory also preserves the exhibits from the original report.

Seven figures, all drawn by `_work/make_figs_f3.py` (Python / matplotlib) from QuantConnect output that Round 9 brought back and from the tables in `../tables/`. Nothing is simulated. One panel is an estimate and is labelled so: panel (b) of `cap_covid`, the 21-day volatility of the stock book, is backed out of the daily returns of the backtest and the stock exposure at the previous close (the formula is in the notes of `../tables/cap_effect.md`).

Rebuild:

```bash
~/.local/share/nature-skills/venv/bin/python final_report_f3/_work/make_figs_f3.py
```

| File | Location in the original Round 9 report | What it shows | Plotted data |
|---|---|---|---|
| `equity_drawdown` | Section 3.2 | Growth of USD 1 (log scale) and drawdown of SPY, F1 and F3; (a, c) 2010–2019, (b, d) 2020–2026 | `source_data/equity_drawdown.csv` |
| `yearly` | Appendix C.1 (Section 3.4) | Calendar-year returns of SPY, F1 and F3, 2010–2026 | `source_data/yearly.csv` |
| `sector_budget` | Section 4.1 | F3's sector budget by month, five sectors stacked; bold line = the three defensive sectors together | `source_data/sector_budget.csv` |
| `grid` | Appendix C.5 (Section 4.4) | Annualised return against the weight of the seven large technology stocks: eight combinations, F1 and SPY; (a) 2010–2019, (b) 2020–2026 | `source_data/grid.csv` |
| `risk_cases` | Section 5.1 | Covid crash, 2022, Nvidia fall: (a–c) return since the start of the episode, (d–f) stock exposure | `source_data/risk_cases.csv` |
| `cap_covid` | Appendix C.6 (Section 5.2) | The volatility cap in 2020, continuous backtest that starts 2 January 2020 (not the stand-alone course window): (a) value of SPY and F3, (b) estimated 21-day volatility of the F3 stock book against the 15% target, (c) stock exposure of F3 | `source_data/cap_covid.csv` |
| `concentration` | Appendix C.7 (Section 5.3) | Seven large technology stocks: (a) share of the stock book, (b) share of the account | `source_data/concentration.csv` |

Each figure exists as `.png` (600 dpi, used by the Markdown and the Word file), `.pdf` (vector, editable text) and `svg/<name>.svg`. Figure numbers are given by `_work/assemble_paper.py` in the order of the captions; the files keep their names.

## Style

Width 183 mm; Arial, 6.5 to 8 pt; F3 dark solid, F1 blue dashed, SPY grey dotted, so the three lines can be told apart in greyscale (`qa/<name>.gray.png`).

## Checks (5 December 2026)

| Check | Result |
|---|---|
| Values plotted against the tables (20 checks inside `make_figs_f3.py`) | 20 passed |
| Panel alignment at render time, tolerance 1.5 pt (`qa/<name>.alignment.json`; the five multi-panel figures) | passed |
| `validate_figure.py` on the script | 19 passed, 2 warnings, 0 failed. Warnings: no TIFF export (not needed for a Word report); the log-scale guard on the equity panels, where the log axis is intended |
| `audit_pdf_text.py --min-pt 5` on the seven PDFs | passed for all seven |
| `audit_figure_collisions.py` on the seven PDFs (`qa/<name>.collision-audit.json`) | PASS for six; `sector_budget`: REVIEW REQUIRED, one warning |

The one warning: in `sector_budget` the label "Utilities" touches the upper edge of its band, because utilities take only a few per cent of the budget and the band is thinner than the type. Looked at in the final size (`qa/sector_budget.collision-audit.pdf` marks the spot): the label is readable and does not cover a data line. Accepted as it is.

Each figure was also looked at panel by panel at final size after the last layout change. `cap_covid` was added on the evening of 5 December; its first export clipped the last month label at the right edge (caught by the collision audit), and the axis now ends on 30 September.
