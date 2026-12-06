# final_report_f3 (Round 9, the report on F3)

The research report of the Math 585 final project in its Round 9 form: *Dollar Volume, Quality and Sector Balance — A long-only U.S. large-cap strategy (F3)*. F3 is the main version of the strategy since Round 9. The Round 8 report, which was written around the earlier version F2, is kept unchanged in `english/round8_en/final_report/`.

| File | What it is |
|---|---|
| `paper.pdf` | The report as a PDF: 50 pages, of which 26 are the body (Executive summary to Conclusion) |
| `paper.docx` | The same report as a Word file. The table of contents is a Word field; Word fills it in when the file is opened |
| `paper.md` | The Markdown source of the report: 47 numbered tables, 7 figures, 35 references, 5 appendices |
| `references.md` | The reference list, written from `paper.md` |
| `tables/` | The 28 source tables, each as `.md` and `.csv`, with the working `.csv` files behind them. Every table in the report names its source file in the line below it. `backtests_used` and `backtests_more` list the QuantConnect backtest behind every table (Appendix D of the report). `round8_carried/` holds the Round 8 tables that the report still quotes |
| `figures/` | The 7 figures as PNG and PDF, with SVG versions in `svg/`, the plotted data in `source_data/` and the checks of each figure in `qa/`. `figures/README.md` says where each figure sits in the report |

## What the numbers are

All results are QuantConnect backtests with USD 10 million of starting capital and 10 basis points per side on every trade. Where a figure is an estimate and not a backtest result, the report says so at that place: the "fully invested" series of Section 5.2 and Appendix C.6, which is backed out of the daily returns of a backtest, and the 38 market-level exposure rules listed in Appendix C.10, which were simulated locally in an earlier round.

The report covers three periods. The rules were set on 2010–2019. The years from 2 January 2020 to 3 December 2026 were run afterwards with nothing changed and are shown as a reference. The decade 2000–2009 is a second reference, run on a different universe, and was not used to choose a version.

## Status of this copy

This copy was made on 2026-12-05. Three things are not in the report yet.

- The results of the paper-trading week. Section 7.5 gives the set-up and the first trading day (4 December 2026); the week ends on 11 December.
- The blind out-of-sample window of the course.
- The capacity of F3, which has not been measured (Sections 7.2 and 10).

The date on the title page is provisional.

## Notes

A few source notes inside `tables/` point to working documents with Chinese file names (for example `round9/第九轮A_十年重估报告.md`). Those documents are the Chinese research log and are kept in the Chinese repository, together with the drafts, the scripts that build the tables and figures, and the reports of the checks. The F3 code and data for the team are in `english/round9_en/round9/f3/`.
