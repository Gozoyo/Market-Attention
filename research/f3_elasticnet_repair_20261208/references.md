# Evidence and scope

- [QC US ETF Constituents](https://www.quantconnect.com/docs/v2/writing-algorithms/datasets/quantconnect/us-etf-constituents): historical membership, coverage and possible publication delay. The current experiment uses ETF membership as a sector proxy, not reconstructed historical Morningstar taxonomy.
- [QC US Fundamental Data](https://www.quantconnect.com/docs/v2/writing-algorithms/datasets/morningstar/us-fundamental-data) and [Morningstar migration](https://www.quantconnect.com/docs/v2/writing-algorithms/universes/equity/morningstar-migration): as-reported statement semantics and the current rebuilt feed. Vendor filing dates and snapshots are checked, but this is not independent archival proof of historical availability.
- [Novy-Marx, The Other Side of Value](https://mysimon.rochester.edu/novy-marx/research/OSoV.pdf): gross profitability motivation and scope. The study's industrial GP/assets construction should not be treated as automatically appropriate for banks.
- [Asness, Frazzini and Pedersen, Quality minus junk](https://doi.org/10.1007/s11142-018-9470-2): profitability includes return-on-assets measures. The exact .50DV+.50ROA financial/real-estate score here is a predeclared engineering choice; the article does not establish those weights as optimal.
- [Zou and Hastie, Regularization and variable selection via the elastic net](https://doi.org/10.1111/j.1467-9868.2005.00503.x): penalized linear estimation motivation. No claim that generic method theory establishes profitable sector forecasts.
- [LEAN add_security interface](https://www.lean.io/docs/v2/lean-engine/class-reference/py/QuantConnect/Interfaces/IAlgorithm/): accepts a Symbol object; preserve the stable SID rather than recreating a security from its latest ticker.
- [QC Precomputed ML Predictions](https://www.quantconnect.com/docs/v2/writing-algorithms/importing-data/streaming-data/precomputed-ml-predictions): native algorithms can consume causally produced predictions. Here the input SHA and model training cutoffs are checked before execution.

The inherited Elastic Net source SHA256 is `b079ada31ae9adca2bc7d4b01586f979927ae905dc62f0e90529f32dffbf5273`, identical to the previous ETF A/B/C/D study. The original frozen parent input SHA is recorded in protocol.md.

These sources support data contracts and economic choices, not an empirical conclusion that the repaired stock strategy or ML allocation outperforms. That conclusion must come from the accepted native comparisons.
