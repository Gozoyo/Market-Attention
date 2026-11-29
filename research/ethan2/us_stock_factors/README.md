# US stock factor study

Use historical membership for US-domiciled exchange-listed common stocks, including former listings. Use stable share-class identifiers throughout. The study unit is a security. The LEAN cloud runner uses a backtest node to run data queries and analysis. It submits zero orders.

## Source files

All dates are ISO dates. Returns are decimals. Blanks represent missing data.

- **snapshots.csv** has one row per eligible security on each last trading day, including names with no financial statements. Columns are `signal_date,stock_id,available_date,market_cap,assets,assets_period,prior_year_assets,prior_assets_period,gross_profit_ttm,net_income_ttm,ocf_ttm`. Use original point-in-time snapshots as available by the signal close. The date of availability covers *all* supplied inputs, including filing dates. Fiscal periods identify the balance sheets. Do not use subsequently restated values.
- **daily.csv** contains `stock_id,date,close,volume,total_return,terminal`, grouped in ascending string ID order. Use unadjusted positive closing prices and matching share volumes for dollar volume. Daily returns include distributions, splits and actual delisting proceeds. An observed terminal return has terminal=1, with proceeds subsequently held as cash. A terminal event with unknown proceeds needs a blank return. A missing session remains unknown unless the source explicitly reports the holding-period return for it.
- **benchmark.csv** contains `date,total_return` for every trading session of a broad US total-return benchmark. Include at least 63 sessions through the first signal and the *entire* forward month after the final signal. The provider calendar must be complete. Confirm the last session independently before running. Run a pilot with 12 signal months first.
- Alternatively, pass a prepared panel directly to analyze.py with the same columns and definitions that build_panel.py emits.

## Execution

```sh
python3 build_panel.py snapshots.csv daily.csv benchmark.csv panel.csv
python3 analyze.py panel.csv results
```

The panel includes a terminal/missing-return flag. Inspect it by month and market cap before interpreting results. Verify several original filings, a delisting, and a stock split against the provider. Missing outcomes can bias the bottom tail. Report their extent alongside estimates.

### QuantConnect Cloud

The `qc_run.py` entry point uses `qc_extract.py`, `analyze.py`, `round6_study.py`, and the existing `factor_lib.py`. Its `first` and `last` parameters specify inclusive signal months and default to January through December 2015. Each outcome is measured over the following full month against adjusted VTI. The runner logs coverage, return status by size, and all-stock aggregate results. It stores per-stock correlations and detailed coverage and downside tables in the project's Object Store when storage is available.

The coarse universe identifies historical trading membership. Morningstar metadata determines U.S. domicile, common-share type and exchange, and rows without sufficient classification are counted in the audit. The LEAN delisting event identifies an exit. Its last-trade-price field cannot establish terminal proceeds. The cloud extractor leaves such returns blank. The normalized CSV workflow accepts verified terminal returns, including a zero recovery, and records the resulting wealth as cash through month-end.

Set the cloud runner parameter `factor_library` to `round6` to include the entire Round 6 library. The three original signals retain their broad-study definitions. The remaining price factors use the exchange calendar and adjusted closing prices. Beta uses adjusted SPY as in the original Round 6 implementation, and the up/down market classification still uses forward adjusted VTI. The extended run carries point-in-time quarterly history for earnings volatility and asset growth. Standardized unexpected earnings (`sue`) requires 12 quarters of EPS on a verified common share basis. The QuantConnect extraction supplies no such basis evidence and records zero coverage for that factor.

| Column | Round 6 signal |
|---|---|
| `mcap` | Larger market capitalization |
| `op` | Operating profitability |
| `lev` | Lower leverage |
| `evol` | Lower eight-quarter return-on-equity volatility |
| `ag` | Lower asset growth |
| `bm` | Book-to-market |
| `ep` | Earnings yield |
| `fcfp` | Free-cash-flow yield |
| `mom` | 12–1 price momentum |
| `hi52` | Proximity to the 52-week high |
| `lowvol` | Lower 252-session volatility |
| `lowbeta` | Lower 252-session beta |
| `shy` | Shareholder yield |
| `sue` | Standardized unexpected earnings |
| `rev21` | 21-session price reversal |

### Five factor combinations

Set `factor_library` to `combinations` to run the five fixed rules in `combinations.py`. Each rule and its baselines use the same monthly stocks with valid values for all factors in that rule. Missing outcomes stay in the signal ranks and are excluded from outcome statistics. The four gated rules start from the riskiest 20% by their first factor and use within-gate ranks to choose half. The value, payout, and reversal rule uses equal percentile-rank weights across its eligible universe. Fractional weights at ties give each downside test exactly 10% signal breadth. The return gap compares each rule’s weakest 10% with its own middle 80%.

The results include paired monthly differences in downside hit rate, return gap, and loss rate. The intervals resample six-month blocks of the shared calendar. The value, payout, and reversal test also reports paired stock-level Spearman correlations, using the same stock-month observations for the three-factor rule, book-to-market, and the two-factor baseline.

Set `factor_library` to `profit_sma` to test 20-, 50-, 100-, and 200-session moving averages as a second screen within the least profitable 20%. Each trend score is the signal-date adjusted close divided by the average adjusted close through that date, minus one. All four variants and the profitability baseline require the same complete 200-session price history. The outcome stays the following month’s total return.

### Moving-average effects by stock type

Set `factor_library` to `profit_sma_context` and upload `ma_context.py`. Use the same 200-session rule and the same number of predicted losers as in the prior test. Form monthly thirds separately by 12–1 momentum and the one-lag correlation of the last 26 nonoverlapping five-session returns. Both sort keys and the 200-day average use adjusted closes through formation. The comparison reranks the signals within each third. It counts a hit against that third’s realized bottom decile and also reports hits against the entire matched universe’s bottom decile. Each stock can change groups from month to month.

Compare the incremental change from the moving average in January 2015–December 2019 and January 2020–September 2026. The high-minus-low contrast subtracts the moving average’s increment in the low third from its increment in the high third each month. Market regimes use realized next-month VTI direction. These are exploratory comparisons on historical periods, with paired six-month block intervals.

Save the cloud logs filtered by `COMBO_` and `STUDY_` in the run directory as `combo_logs.json` and `study_logs.json`. Run `python3 prediction_results.py RUN_DIR 141` to validate and export the complete study tables. Use 12 for the pilot.

## Interpretation

Per-stock Spearman correlations use the stock’s monthly cross-sectional factor percentile and its forward total return minus the benchmark. A higher score always means higher dollar volume, higher profitability, or lower accruals. The 24-, 36- and 60-month coverage thresholds apply separately within all, up, and down market months. Dollar volume requires all 63 daily observations. Newer stocks may already qualify for the accounting tests.

Downside results equally weight signal months. Hit is the fraction of the weakest factor decile that lands in the bottom return decile among observable peers (10% chance benchmark). Gap is its mean return minus the middle 80% by factor. Loss and peer_loss are absolute-loss rates. Ties receive fractional decile membership. A month requires 10 observed signals and 10 observed returns per group. Ranks use all available signals before matching forward outcomes. Size-group analyses rerank within contemporaneous market-cap thirds. Up and down describe the *forward* market month; zero-return months contribute only to the overall estimate. Percentile intervals use 1,000 six-month circular block-bootstrap samples of the calendar before splitting by market direction.
