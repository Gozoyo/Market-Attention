# Repaired F3 stock portfolios with frozen Elastic Net sector budgets

This study repairs historical sector assignment and annual financial fields before testing whether the previously frozen Elastic Net sector model improves a tradable stock portfolio. Read the [Chinese result report](report_zh.md), [frozen protocol](protocol.md), and [reproduction instructions](REPRODUCTION.md).

Three native QuantConnect accounts share the same monthly 15-stock selection state and execution rules. DV allocates sector capital by eligible-stock dollar volume; EW allocates equally across eligible sectors; EN uses the unchanged, causally trained Elastic Net ETF-sector scores. EN equals EW before 2015. The primary comparison is therefore 2015–2019; the full 2010–2019 period and every calendar year are retained.

Historical classification is a lagged sector-ETF-membership proxy intersected with contemporaneous SPY membership by stable security ID. It is not a recovered Morningstar historical classification. Financial/real-estate groups use annual ROA instead of industrial gross-profit/accrual measures; missing required data is rejected. Financial periods, filing dates and snapshots are validated without neutral-value imputation. The [technical amendments](audit/technical_amendments.md) disclose a provider-weight/forward-carry issue found and repaired before native performance was inspected.

Execution uses native RAW equity prices and corporate actions, next-session close orders, the inherited volatility control, a 1% cash reserve, 10bp per actual stock/BIL fill, and the same financing convention. [The independent audit](audit_analysis.py) reconciles cash, quantities, splits, dividends, fees, decision timing and all 2,516 sessions. Metrics use daily closing NAV; official QC built-in statistics are archived separately and may use different definitions.

## Results and evidence

The accepted 2015–2019 stock-account comparison favors the non-ML DV budget: net CAGR 12.67%, BIL-excess Sharpe 0.929, maximum drawdown 15.89%. EN yields 9.68%, 0.749, and 15.70%; EW yields 8.90%, 0.700, and 15.70%. EN's small improvement over EW has a paired Sharpe interval spanning zero and raises annual half-turnover from 2.32x to 3.32x. Keep EN as an auditable ML ablation, without claiming proven portfolio improvement. The full evidence and annual breakdown are in the report.

- [Full report](report_zh.md): net return, Sharpe, drawdown, recovery duration, daily volatility, turnover, equity exposure, yearly breakdown and paired uncertainty intervals.
- [Metric table](results/results.csv) and [comparative effects](results/effects.csv).
- [Account audit and aggregate analysis](results/aggregate_analysis.json), [input acceptance](audit/input_receipt.json), [frozen hashes](manifest_frozen.json), and sanitized official [DV](audit/receipt_DV.json), [EW](audit/receipt_EW.json), [EN](audit/receipt_EN.json) receipts.
- [Inherited model diagnostics](inherited_model_diagnostics/README.md): coefficients, regularization and weak prediction evidence remain visible, regardless of portfolio results.
- [QC project](https://www.quantconnect.com/project/40681765): `Math585 F3 repaired Elastic Net 2010-2019`.

![Primary development comparison](results/primary_comparison.png)

## Reproducibility and limits

Run `python -B -m unittest discover -p 'test_*.py'` in this directory. The published `main.py` is authoritative; raw data and generated execution payloads remain inside QC. Exact reproduction requires the frozen parent input and the archived provider vintage, as explained in [REPRODUCTION.md](REPRODUCTION.md). The publication manifest identifies every public artifact by hash.

2010–2019 was viewed in prior research and is development data, not a pristine holdout. None of the five previously discussed evaluation windows was used to tune this experiment. Two-contrast block-bootstrap intervals do not correct all earlier project searches. ETF membership and vendor financial snapshots have source-vintage/publication limitations; field-level timestamp checks cannot independently prove a provider's original knowledge. Aggregate comparison is conditional on the stated cost and financing assumptions. This repository update is research, not a live deployment.
