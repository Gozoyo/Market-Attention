# final_report (Round 8, the hand-in version)

The final research report of the Math 585 project: *Dollar Volume, Quality and Two Layers of Exposure Control — a long-only U.S. large-cap strategy (F2)*.

| File | What it is |
|---|---|
| `paper.pdf` | The report as a PDF: 42 pages, of which 32 are the body (Executive summary to Conclusion) |
| `paper.docx` | The same report as a Word file |
| `paper.md` | The Markdown source of the report: 24 numbered tables, 8 figures, 47 references, 5 appendices |
| `references.md` | The reference list, generated from `paper.md` |
| `tables/` | Source tables T1–T16, each as `.md` and `.csv`. Every table in the report names its source file in the line below it. `native_runs_used.csv` lists the QuantConnect backtest behind every table |
| `figures/` | Figures F1–F8 as PNG and PDF, with SVG versions and the plotted data in `svg/` and `source_data/` |

All numbers on the main line are QuantConnect backtests with $10 million starting capital and 10 basis points per side. The one exception is Section 8.2 (38 market-level exposure rules), which is a local simulation and is labelled as such in the report.

A few source notes inside `tables/` point to working documents with Chinese file names (for example `round7/recession_switch/衰退开关_报告.md`). Those documents are the Chinese research log and are kept in the Chinese repository.
