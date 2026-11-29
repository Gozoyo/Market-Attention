# Table 3. Building the strategy layer by layer

**Panel A. Annualised return / Sharpe ratio / maximum drawdown.**

| Version | 2000-01 to 2009-12 | 2009-08 to 2014-12 | 2015-01 to 2019-12 | 2020-01 to 2026-10 | 2000–2014 (linked) | 2015–2026 (linked) | Full period 2000–2026 (linked) |
|---|---|---|---|---|---|---|---|
| V4.1: dollar volume only (top 15 by dollar volume, dollar-volume weights, 20% name cap, 15% volatility cap) | −2.2% / −0.10 / 52.7% | 12.2% / 0.87 / 20.1% | 15.5% / 0.99 / 19.6% | 18.4% / 0.94 / 23.2% | 2.3% / 0.21 / 52.7% | 17.2% / 0.96 / 23.2% | 8.6% / 0.55 / 52.7% |
| F1 without the volatility cap (dollar volume + quality, always fully invested) | −9.7% / −0.12 / 86.1% | 15.3% / 0.84 / 21.5% | 22.7% / 1.13 / 29.4% | 30.4% / 0.88 / 49.2% | −2.6% / 0.06 / 86.1% | 27.1% / 0.92 / 49.2% | 9.5% / 0.42 / 86.1% |
| F1: dollar volume + quality, with the 15% volatility cap | 0.3% / 0.06 / 51.3% | 12.6% / 0.89 / 16.4% | 16.9% / 1.09 / 19.0% | 19.0% / 0.97 / 22.8% | 3.6% / 0.29 / 51.3% | 18.1% / 1.02 / 22.8% | 9.8% / 0.62 / 51.3% |
| F2: F1 + credit-spread switch (halve exposure while on) | 2.0% / 0.19 / 36.9% | 8.7% / 0.72 / 15.1% | 15.4% / 1.23 / 14.1% | 15.8% / 0.92 / 18.8% | 3.5% / 0.32 / 36.9% | 15.6% / 1.03 / 18.8% | 8.7% / 0.64 / 36.9% |
| SPY (reference) | −1.0% / 0.04 / 55.2% | 16.9% / 1.06 / 18.7% | 11.6% / 0.83 / 19.3% | 14.9% / 0.66 / 33.7% | 4.2% / 0.29 / 55.2% | 13.5% / 0.70 / 33.7% | 8.2% / 0.46 / 55.2% |

**Panel B. What each layer changes: annualised return (percentage points) / Sharpe ratio / maximum drawdown (percentage points).** A negative drawdown change means a smaller drawdown.

| Layer added | 2000-01 to 2009-12 | 2009-08 to 2014-12 | 2015-01 to 2019-12 | 2020-01 to 2026-10 | 2000–2014 (linked) | 2015–2026 (linked) | Full period 2000–2026 (linked) |
|---|---|---|---|---|---|---|---|
| Add quality to the score (F1 minus V4.1) | +2.5 / +0.16 / −1.4 | +0.3 / +0.03 / −3.7 | +1.4 / +0.10 / −0.6 | +0.7 / +0.03 / −0.3 | +1.3 / +0.08 / −1.4 | +1.0 / +0.06 / −0.3 | +1.2 / +0.07 / −1.4 |
| Add the 15% volatility cap (F1 minus F1 without cap) | +10.0 / +0.19 / −34.7 | −2.7 / +0.05 / −5.2 | −5.8 / −0.03 / −10.4 | −11.3 / +0.09 / −26.3 | +6.2 / +0.23 / −34.7 | −8.9 / +0.09 / −26.3 | +0.3 / +0.20 / −34.7 |
| Add the credit-spread switch (F2 minus F1) | +1.7 / +0.12 / −14.4 | −3.9 / −0.17 / −1.3 | −1.5 / +0.13 / −4.9 | −3.3 / −0.05 / −4.0 | −0.1 / +0.03 / −14.4 | −2.5 / +0.01 / −4.0 | −1.1 / +0.03 / −14.4 |

Notes.

- Two chains share F1. Selection: V4.1 (dollar volume only) → F1 (quality added); both carry the 15% volatility cap. Risk control: F1 without the cap → F1 (cap added) → F2 (credit-spread switch added).
- Periods and linking as in Table 2: four separate backtests with a fresh USD 10 million start; linked columns join their daily returns.
- Definitions. All figures are computed from the daily closing equity of the backtests. Period return = total return over the window; annualised return = (1 + period return)^(252 / trading days) − 1; Sharpe = annualised mean over standard deviation of daily returns in excess of the daily return of BIL (SPDR 1–3 Month T-Bill ETF; zero before its first trading day, 2007-05-30); maximum drawdown is measured from the running peak of daily equity, the starting value included; drawdown duration = longest run of consecutive trading days below the previous peak, divided by 21; daily volatility = standard deviation of daily returns.
- Differences in Panel B are point estimates from one backtest per version; they are not tested for statistical significance in this table.
- Source: QuantConnect native backtests. F1 and F2: project 39995030. V4.1 and F1 without the cap: project 39984824 (run 2026-11-25, LEAN 2.5.0.0.18286); the daily returns of these two were stored rounded to one basis point. F1 (backtest label `F1c`): 2000–09 `5ef5b941`, 2009–14 `06e06762`, 2015–19 `06ed3576`, 2020–26 `85cf4675`. F2 (backtest label `CR12H`): 2000–09 `f20bab1c`, 2009–14 `af47ddc1`, 2015–19 `cfb02c4f`, 2020–26 `cfba6d18`. V4.1 (backtest label `V41`): 2000–09 `f82ca26e`, 2009–14 `073ad547`, 2015–19 `bf171554`, 2020–26 `304b39a6`. F1 without the cap (backtest label `F1N`): 2000–09 `751554b9`, 2009–14 `5cde1438`, 2015–19 `121d2e96`, 2020–26 `f482020b`.
