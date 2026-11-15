# Window B and cross-market indicators

## What happened in Window B

From April through September 2022, Round 6 F1 lost **12.1%**, compared with **20.2%** for SPY and **26.0%** for QQQ in the same QuantConnect window. Version 4.1, which selects stocks by dollar volume alone, lost **12.4%**. F1's profitability and low-accrual scores offered little protection against the broad decline.

The period combined high inflation, rapid rate increases, and pressure on global growth. Russia's war in Ukraine and cuts to Russian gas supplies drove up European energy prices. China's COVID lockdowns strained supply chains and slowed growth. U.S. inflation reached 9.1% in June, and the Fed raised its policy rate by 0.75 percentage points at each of its June, July, and September meetings. [IMF outlook](https://www.imf.org/en/Publications/WEO/Issues/2022/10/11/world-economic-outlook-october-2022) · [BIS review](https://www.bis.org/publications/qr-202209/markets-swing-perceptions-policy-outlook) · [BLS inflation release](https://www.bls.gov/opub/ted/2022/consumer-prices-up-9-1-percent-over-the-year-ended-june-2022-largest-increase-in-40-years.htm) · [Fed policy record](https://www.federalreserve.gov/publications/2022-ar-record-of-policy-actions-of-the-board-of-governors.htm)

## What to measure

| Indicator | What it means for F1 |
|---|---|
| **Treasury yields** | The 2-year yield reflects expectations for near-term rates. The 10-year real yield measures a longer-term borrowing rate after accounting for expected inflation. When real yields rise, investors can earn more from government bonds and may pay less for companies whose profits lie further in the future. |
| **Corporate credit spreads** | The Baa spread is the extra yield investors demand from Baa-rated companies above a 10-year Treasury. A widening spread signals greater concern about corporate debt and increases the cost of borrowing relative to government rates. |
| **Broad U.S. dollar** | A stronger dollar can reduce the reported dollar value of overseas sales for U.S. multinationals. It can also accompany tighter global financing conditions. |
| **European natural gas** | A price spike raises costs for European households and businesses. For F1, it is primarily a measure of the global energy shock. Any effect on individual holdings depends on their business exposure. |

## Comparison across the course windows

| Window | F1 period return | 10Y real yield | 2Y Treasury yield | Baa spread | Broad dollar | EU natural gas |
|---|---:|---:|---:|---:|---:|---:|
| In-sample · Jan 2015–Dec 2019 | +118.7% | −26 bp | +92 bp | −53 bp | +11.4% | −55.3% |
| A · Jan–Jun 2024 | +23.8% | +34 bp | +38 bp | −7 bp | +4.1% | +13.4% |
| **B · Apr–Sep 2022** | **−12.1%** | **+209 bp** | **+178 bp** | **+43 bp** | **+10.4%** | **+72.5%** |
| C · May–Oct 2026 | +10.7% | +69 bp | +68 bp | −16 bp | +2.8% | +57.8%* |
| COVID stress · Feb–Jul 2020 | +11.0% | −91 bp | −125 bp | +50 bp | +0.9% | −45.2% |
| Liberation Day stress · Jan–Jun 2025 | +3.8% | −28 bp | −53 bp | +30 bp | −7.8% | −16.7% |

Changes use the first and last available observations within each course window. One hundred basis points (bp) equal one percentage point. Gas uses monthly averages. *The gas series retrieved for C ends in September 2026, so its change covers May–September.* F1 returns use 15 holdings and the original 15% volatility cap. [Real yield](https://fred.stlouisfed.org/series/DFII10) · [2-year yield](https://fred.stlouisfed.org/series/DGS2) · [Baa spread](https://fred.stlouisfed.org/series/BAA10Y) · [Broad dollar](https://fred.stlouisfed.org/series/DTWEXBGS) · [EU gas](https://fred.stlouisfed.org/series/PNGASEUUSDM) · [F1 results](22_round63_attempt.md#2-f1-as-it-is)

**Why B stood out.** Both Treasury yields rose sharply at the same time as lenders demanded a larger premium to hold corporate debt. The dollar strengthened and gas prices climbed. In A and C, yields rose while credit spreads narrowed. During COVID, the Baa spread briefly reached 4.31% in March and eased to 2.60% by July, while both Treasury yields finished substantially lower. In the Liberation Day window, credit spreads widened, while yields and the dollar fell. This pattern supports the interpretation that B exposed F1 to sustained, broad tightening. The window totals alone cannot quantify how much each force contributed to F1's loss. [Daily Baa spread](https://fred.stlouisfed.org/data/BAA10Y) · [Daily real yield](https://fred.stlouisfed.org/data/DFII10)

## Follow-up comparison

**Research question.** Can a rule that uses rates, credit, the dollar, or energy prices directly reduce F1's losses and time underwater while preserving more upside than an equity-price filter or a lower volatility cap?

- **Hold stock selection fixed.** Start with the 15-stock F1 and compare rules that change only equity exposure. Use the original F1, F1 with a 7% volatility cap, and F1 with a 200-day SPY filter as baselines. The existing conditional SPY short can serve as a hedge comparison.
- **Test the signals individually.** Compare changes in real yields, short-term yields, credit spreads, the broad dollar, and European gas. Then test whether a joint rates-and-credit rule improves on either signal by itself. Use observations available at the time of each decision, including the release lag of monthly gas data, and trade after the signal is observable.
- **Keep the rules consistent across periods.** Use the same signal definitions, parameters, trading costs, and execution conventions in every window. Window B motivated the idea, so use it to diagnose behavior and evaluate generalization on additional held-out periods. Report period return, maximum drawdown, drawdown duration, Sharpe, and daily PnL volatility. Include exposure and turnover to show how each rule achieved its results.

The existing trade-off is a useful benchmark. In B, lowering the volatility cap from 15% to 7% reduced the loss from **12.1% to 5.6%**, while drawdown duration stayed near **5.9 months**. Adding a conditional 50% SPY short to the 7% cap returned **+2.6%** in B, with **4.0%** max drawdown and **3.4 months** underwater. Its in-sample Sharpe fell to **0.52** and drawdown reached **13.6%**. These are saved backtests. The proposed macro rules remain hypotheses. [Round 6.3 risk variants](22_round63_attempt.md) · [QuantConnect run ledger](../results_round6_3/backtests.md)
