# Worked example: the F3 book of December 2019

**Panel A. From sector dollar volume to slots.**

<!-- table: sectors -->
| Sector | Share of S&P 500 dollar volume | Sector budget | 15 × budget | Slots | Candidate pool (stocks) |
|---|---|---|---|---|---|
| Technology | 21.1% | 39.5% | 5.93 | 6 | 20 |
| Communication services | 10.0% | 18.8% | 2.82 | 3 | 10 |
| Healthcare | 12.3% | 23.1% | 3.46 | 3 | 10 |
| Consumer defensive | 6.4% | 12.1% | 1.81 | 2 | 7 |
| Utilities | 3.5% | 6.6% | 0.98 | 1 | 4 |
| Five sectors together | 53.3% | 100.0% | 15.00 | 15 | 51 |
| Six other sectors | 46.7% | not held | — | — | — |

**Panel B. Inside the technology sector (budget 39.5%, six slots, pool of 20).**

<!-- table: technology -->
| Stock | Composite-score rank in the sector pool | Dollar-volume rank, all constituents | Share of the six stocks' dollar volume | Weight in the stock book |
|---|---|---|---|---|
| Apple | 7 | 1 | 42.4% | 16.8% |
| Microsoft | 2 | 3 | 22.0% | 8.7% |
| AMD | 4 | 6 | 12.6% | 5.0% |
| Nvidia | 8 | 7 | 11.8% | 4.7% |
| Micron | 9 | 20 | 6.6% | 2.6% |
| Qualcomm | 3 | 36 | 4.6% | 1.8% |

**Panel C. The whole book, F3 and F1 in the same month (share of the stock book, %).**

<!-- table: holdings -->
| Sector | F3 | F1 |
|---|---|---|
| Technology | 39.5%: Apple 16.8, Microsoft 8.7, AMD 5.0, Nvidia 4.7, Micron 2.6, Qualcomm 1.8 | 54.0%: Apple 20.0, Microsoft 10.4, AMD 6.0, Nvidia 5.6, Intel 3.2, Micron 3.1, Cisco 3.0, Adobe 2.6 |
| Communication services | 18.8%: Facebook 7.3, Netflix 6.9, Alphabet 4.6 | 13.9%: Facebook 8.5, Alphabet 5.4 |
| Healthcare | 23.1%: UnitedHealth 9.0, Johnson & Johnson 8.4, Merck 5.7 | 3.2%: Johnson & Johnson 3.2 |
| Consumer defensive | 12.1%: Procter & Gamble 6.8, Walmart 5.3 | 2.0%: Walmart 2.0 |
| Utilities | 6.6%: NextEra Energy 6.6 | — |
| Other sectors | not held | 27.0%: Amazon 17.3, Bank of America 5.3, JPMorgan Chase 4.4 |

Notes.

- Signal day 2019-11-29, rebalance at the close of 2019-12-02. Month record of the F3 rules taken unchanged from the backtest log (`round9/data/r9_c/example_months.json`); weights are shares of the stock book, before the volatility cap.
- Dollar-volume share = the sector's share of the 63-day average dollar volume of all S&P 500 constituents with a sector label. Sector budget = the same share after the five sectors are rescaled to 100%. Slots: largest-remainder rounding of 15 × budget, at least one per sector. Pool = ⌈slots × 10 ÷ 3⌉ stocks with the highest dollar volume in the sector.
- Technology panel: "rank in the sector pool" is the rank of the composite score among the 20 pool stocks (1 = best); "dollar-volume rank" is the rank among all S&P 500 constituents. All six were held the month before and were inside the top 12, so no technology stock was replaced that month.
- Stock exposure at the close of 2019-12-02 after the volatility cap: F3 100.0%, F1 99.9% (daily record of the backtests).
- Alphabet is held through one share class (ticker GOOG in the record); Facebook is today's Meta.
- The three defensive sectors together receive 41.7% of the F3 book. 9 of the 15 names are in both books; the 6 held by F3 only are UnitedHealth, Netflix, Procter & Gamble, NextEra Energy, Merck, Qualcomm.
- Source: QuantConnect native backtests, project `R9 Sector` (40439778), run 2026-12-05 (noon batch), LEAN 2.5.0.0.18312, 2010-01-04 to 2019-12-31, one continuous backtest per version, USD 10 million, 10 bp per side. F3 = backtest label `S3n15g` (`4065d25a`), F1 = `F1c4` (`c58dc6bc`). The month record was read from the early-morning run of the same day (`S3n15`, `F1c3`); the names and weights of this month are identical in the two runs (checked by this script).
