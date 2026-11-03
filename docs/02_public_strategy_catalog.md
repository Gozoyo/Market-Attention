# Public Strategy Catalog and Replication Approach

The full search record is in a local working folder (not in this repository). It includes the candidates, the reasons for non-selection and the version checks. This page lists only the configurations actually run in this round.

## Common Conditions

- **Stock universe**: S&P 500 constituents on the signal day, including companies that later delisted, with at least 252 days of prices.
- **Data**: [Johnbrick123/sp500-data](https://github.com/Johnbrick123/sp500-data) release `data`, version of 2026-10-31. The SHA-256 of the raw files is recorded in `results/snapshot.json`. Prices are adjusted for splits and dividends. Delisted stocks are kept up to their last price.
- **Timing**: The signal uses data through the close of day t. The trade fills at the close of day t+1, which corresponds to a market-on-close order placed the next day in QuantConnect.
- **Delisting**: After the last price, the position is liquidated at that price. SIVB and SBNY use the over-the-counter trade prices recorded by the publisher, a fall of about 99.6%.
- **Costs**: Three levels, 0, 10 and 25bp, charged per side on traded value. This is only a cost assumption. There is no market-impact model.
- **Cash and Sharpe**: Cash earns 0, and Sharpe does not subtract a risk-free rate. This is slightly conservative for strategies that hold cash.
- **Benchmarks**: SPY buy and hold, and RSP equal-weight buy and hold (from 2003).

## Three Replication Labels

- **Original code**: Run the program published by the author or platform directly. None of this round's 22 local or Vast configurations fall into this class. The code that could be found was either toy-scale (for example, the residual momentum in the QC strategy library has only about 10 stocks and is long-short), had known bugs (for example, the backtrader version of Clenow), or had a licence that does not allow copying (AGPL and posts with no licence).
- **Public rules**: Written from scratch in the common engine, following the rules in the paper or book.
- **Approximate**: The universe, the execution method or one parameter differs from the original. The difference is written in the "Changes" column.

## Individual-Stock Strategies (13 independent models, 3 parameter variants)

| Config name | Source | Rule (short form) | Replication | Changes | Does the original authors' sample cover post-2015? |
|---|---|---|---|---|---|
| JT_MOM12_1_top50_M | Jegadeesh & Titman (1993) JF 48(1) | At month-end, rank by the past 12-month return, skipping the most recent 1 month. Buy the top 50 (about 10%), equal weight, reset every month | Public rules | None | No |
| ↳ JT_MOM12_1_top50_Q | Same as above | Same as above, rebalanced only at quarter-end | Parameter variant | — | No |
| ↳ NMV_Buffer_buy50_hold100_M | [Novy-Marx & Velikov (2016) RFS 29(1)](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf) | Bought only on entering the top 10%, sold only after dropping out of the top 20%, equal weight, monthly | Public rules (a JT variant) | Original is long-short and value-weighted | No (ends 2013) |
| NM_MOM12_7_top50_M | Novy-Marx (2012) JFE 103(3) | Rank by the return from month 12 to month 7, top 50, equal weight | Public rules | None | No |
| GH_52wHigh_top30pct_K6 | [George & Hwang (2004) JF 59(5)](https://www.bauer.uh.edu/tgeorge/papers/gh4-paper.pdf) | Rank by close / 52-week highest close. Each month buy the top 30% (150 stocks) as one batch. Each batch is held for 6 months, with 6 overlapping batches | Public rules | None | No (1963–2001) |
| BHM_ResidMom_top50_M | [Blitz, Huij & Martens (2011) JEF 18(3)](https://repub.eur.nl/pub/22252) | 36-month FF3 regression. Take the sum of residuals from t−12 to t−2 divided by their standard deviation. Top 50, equal weight | Public rules | Factors are used only through the previous month, treated as a publication lag; original is long-short | No (ends 2009) |
| GV_QuantMom_FIP_top25_Qs | Gray & Vogel (2016); [Da, Gurun & Warachka (2014) RFS](https://www3.nd.edu/~zda/Frog.pdf) | At the end of February, May, August and November, take the top 10% (50 stocks) by 12-1 momentum, then keep the half with the smoothest path (lowest information discreteness), 25 stocks, equal weight | Approximate | Original selects 100 from 1000 large caps, then keeps 50 | No (ends 2014) |
| Clenow_SOTM | Clenow (2015) *Stocks on the Move*; [QC forum port](https://www.quantconnect.com/forum/discussion/16578/) | Weekly: rank by 90-day log-regression annualized slope × R² and take the top 20%, requiring the stock to be above its 100-day moving average with no gap over 15% within 90 days. New positions open only when SPY is above its 200-day moving average. Position size is 0.1% of NAV divided by ATR, recomputed every other week | Public rules | ATR computed from closing prices (delisted stocks lack highs and lows) | No (book data ends 2014) |
| BSC_VolTarget_MOM12_1_top50_M | Barroso & Santa-Clara (2015) JFE 116(1) | Invested share of the JT portfolio = min(1, 12% ÷ this basket's realized volatility over the past 126 days), the rest held in cash | Approximate | Original scales long-short WML; here long-only | No |
| Faber_SPYfilter_MOM12_1_top50_M | Faber (2007) 10-month moving average + JT | Hold the JT portfolio only when SPY is above its 10-month moving average, otherwise all cash | Combination of two public rules | — | No |
| CGH_State36_MOM6_K6 | Cooper, Gutierrez & Hameed (2004) JF 59(3); [QC strategy library #37](https://github.com/QuantConnect/Tutorials) @4a34189 | When SPY's past 36-month return is ≥ 0, each month add a batch of the top 50 by 6-1 momentum, held for 6 months, overlapping; otherwise all cash | Approximate | Long only; cash in the out-of-market state | No (1929–1995) |
| AKS_MAD21_200_top50_M | Avramov, Kaplanski & Subrahmanyam (2021) | Rank by 21-day moving average ÷ 200-day moving average, top 50, equal weight | Public rules | None | Partly (1977–2015; a later draft includes 2018) |
| MG_SectorLeaders_3x10_M | Moskowitz & Grinblatt (1999) JF 54(4) + within-sector momentum | Of the 9–11 SPDR sectors, take the top 3 by the average of 3-, 6- and 12-month returns. Within each sector take the 10 strongest by 12-1 momentum, 30 stocks in total, equal weight | Approximate | The data have no sector labels: each stock is assigned to the sector ETF most correlated with its excess return over the past 252 days, using only data available at the time | No |
| WC_Breakout_ATH_10ATR42 | [Wilcox & Crittenden (2005)](https://www.cis.upenn.edu/~mkearns/finread/trend.pdf); ATR period taken from Zarattini, Pagani & Wilcox (2025) | Daily: buy when the close makes an all-time high (data start in 1996) and a slot is free. Sell when the price falls 10 × ATR(42) from the highest price during the holding period, and also sell on leaving the index. 30 equal-sized positions | Approximate | The original's position-sizing method is not public, and the 2025 version uses a volatility target; this version fills at the next day's close rather than the open | 2005 version no; 2025 version yes |
| GKX_Ridge_top50_M | Gu, Kelly & Xiu (2020) RFS 33(5) | Rank 10 price features cross-sectionally, then fit a ridge regression to predict next month's return rank. Retrain every January on all prior data. Take the top 50, equal weight | Approximate | Price features only; no training for the first 60 months, falling back to 12-1 momentum during that time | Yes (the paper's sample runs to 2016) |
| ↳ GKX_GBRT_top50_M | Same as above | Same features, with the model changed to gradient-boosted trees | Parameter variant | — | Yes |

## Sector and Asset ETFs (listed as a separate group, 4 configurations)

| Config name | Source | Rule | Changes |
|---|---|---|---|
| Faber_SectorRS_top3_M | Faber (2010) SSRN 1585517 | Rank the 9 SPDR sectors by the average of 1-, 3-, 6-, 9- and 12-month returns and hold the top 3 | Original uses 10 Fama-French industries |
| Faber_SectorTrend_SMA10_M | Faber (2007) 10-month moving average applied to sectors | Hold 1/9 in each sector above its 10-month moving average; otherwise this 1/9 buys SHY | Combination of two public rules |
| Antonacci_GEM_M | Antonacci (2014) *Dual Momentum Investing* p.101 | If SPY's 12-month return is above T-bills, hold the stronger of SPY and EFA; otherwise hold AGG | EFA replaces ACWX (longer history); the dataset has no BIL, so SHY (1–3 year Treasuries) replaces the T-bill benchmark throughout |
| Keller_VAA_G4_M | Keller & Keuning (2017) SSRN 3002624 | Judged by 13612W momentum: if SPY, EFA, EEM and AGG are all positive, hold the strongest; otherwise hold the strongest of LQD, IEF and SHY | None |

## Upstream Strategies Not Replicated

The upstream strategy classes that ship with sp500-data (MOM10/15/20, GoldenCross, Top20_6M_stop, LowVol50, RSI2) were not rerun. The following were added separately: residual momentum, 52-week high, FIP, Clenow, volatility management, market state, moving-average distance, strong stocks in strong sectors, all-time-high breakout, machine learning, and GEM and VAA.
