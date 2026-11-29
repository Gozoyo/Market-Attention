# Did the F1 strategy benefit from the market, or from its stock picks?

**Read this first: the reproduction check did not pass, so results below are diagnostic-run measurements and are not verified F1 results.** The QuantConnect project uses frozen F1 source with measurement-only logging; the logged holdings and RSI values do not affect trading decisions. The saved reference runs do not include daily holdings and trades for direct comparison.
For additional exploratory plots linking monthly returns, SPY, and factor weights, see [Visual checks on SPY and F1 factor weights](factor_relationships/README.md).

## 2015–2022 daily-log sample

The logged period is 2015-01-02 to 2022-10-19, with 1,963 matched daily returns. The diagnostic portfolio returned 184.1%; SPY returned 106.8%.

The diagnostic portfolio’s beta was 0.65 (95% interval 0.48 to 0.81). In everyday terms, a 1% daily SPY move lined up with about a 0.65% portfolio move, on average. The regression intercept was 7.4% annualized (95% interval 0.6% to 14.3%). SPY explained 60.6% of day-to-day variation in the diagnostic portfolio’s returns. This is a raw-return regression intercept; it does not subtract a risk-free rate.

Using average daily returns, the diagnostic portfolio annualized to 14.6%. The portion associated with SPY exposure was 7.1%; the remaining regression intercept was 7.4%.

SPY rose in 64 months and fell in 30. The diagnostic portfolio averaged 3.09% in up months and -2.81% in down months. Compounding only the months in each group gives 579.0% for up months and -58.2% for down months; SPY gives 658.0% and -72.7%. Upside capture was 88% and downside capture was 80%.

The 95% intervals for the diagnostic portfolio’s average monthly return were 2.41% to 3.76% in SPY-up months and -3.93% to -1.69% in SPY-down months.

![F1 versus SPY growth](full_prefix/wealth.svg)

![Up and down market returns](full_prefix/market_regimes.svg)

![Autocorrelation](full_prefix/autocorrelation.svg)

Autocorrelation estimates are 1-day lag: diagnostic portfolio -0.041 (95% interval -0.095 to 0.023; n=1962), SPY -0.142 (95% interval -0.257 to 0.003; n=1962), held-stock average -0.059 (95% interval -0.096 to -0.026; 30 stocks, 29384 pairs); 5-day lag: diagnostic portfolio -0.018 (95% interval -0.060 to 0.025; n=1958), SPY 0.045 (95% interval -0.052 to 0.108; n=1958), held-stock average -0.014 (95% interval -0.039 to 0.007; 30 stocks, 29232 pairs); 21-day lag: diagnostic portfolio 0.008 (95% interval -0.049 to 0.043; n=1942), SPY 0.056 (95% interval -0.051 to 0.041; n=1942), held-stock average -0.008 (95% interval -0.034 to 0.017; 29 stocks, 28631 pairs). The plotted stock average has a stock-level bootstrap interval in `summary.json`.

![RSI comparisons](full_prefix/rsi_lookbacks.svg)

Average RSI by lookback: 7-day RSI holdings 54.3 vs SPY 56.6; 14-day RSI holdings 54.0 vs SPY 55.8; 28-day RSI holdings 53.8 vs SPY 55.3; 50-day RSI holdings 53.8 vs SPY 55.3.

![Forward returns by RSI](full_prefix/rsi_forward.svg)

By the diagnostic portfolio’s weight-averaged 14-day RSI range, its next 21-session returns were RSI <30: diagnostic portfolio 5.69% (95% interval 5.39% to 6.29%) vs SPY 6.55% (95% interval 3.12% to 13.42%; n=3); RSI 30–40: diagnostic portfolio 1.02% (95% interval 0.03% to 2.23%) vs SPY 1.42% (95% interval -0.72% to 3.77%; n=102); RSI 40–60: diagnostic portfolio 1.42% (95% interval 0.60% to 2.15%) vs SPY 1.21% (95% interval 0.33% to 1.95%; n=1336); RSI 60–70: diagnostic portfolio 0.89% (95% interval -0.40% to 1.88%) vs SPY -0.01% (95% interval -1.43% to 1.10%; n=481); RSI 70+: diagnostic portfolio -0.79% (95% interval -4.20% to 1.95%) vs SPY -0.36% (95% interval -2.93% to 1.45%; n=21).

## 2020–2026 forward sample

The logged period is 2020-01-02 to 2026-10-30, with 1,716 matched daily returns. The diagnostic portfolio returned 228.2%; SPY returned 155.8%.

The diagnostic portfolio’s beta was 0.61 (95% interval 0.46 to 0.77). In everyday terms, a 1% daily SPY move lined up with about a 0.61% portfolio move, on average. The regression intercept was 9.1% annualized (95% interval 0.3% to 18.0%). SPY explained 55.0% of day-to-day variation in the diagnostic portfolio’s returns. This is a raw-return regression intercept; it does not subtract a risk-free rate.

Using average daily returns, the diagnostic portfolio annualized to 18.8%. The portion associated with SPY exposure was 9.7%; the remaining regression intercept was 9.1%.

SPY rose in 52 months and fell in 30. The diagnostic portfolio averaged 3.58% in up months and -1.95% in down months. Compounding only the months in each group gives 502.7% for up months and -45.5% for down months; SPY gives 718.4% and -68.7%. Upside capture was 70% and downside capture was 66%.

The 95% intervals for the diagnostic portfolio’s average monthly return were 2.63% to 4.53% in SPY-up months and -2.99% to -0.91% in SPY-down months.

![F1 versus SPY growth](forward/wealth.svg)

![Up and down market returns](forward/market_regimes.svg)

![Autocorrelation](forward/autocorrelation.svg)

Autocorrelation estimates are 1-day lag: diagnostic portfolio -0.035 (95% interval -0.082 to 0.021; n=1715), SPY -0.149 (95% interval -0.251 to -0.001; n=1715), held-stock average -0.071 (95% interval -0.103 to -0.045; 33 stocks, 25671 pairs); 5-day lag: diagnostic portfolio 0.005 (95% interval -0.051 to 0.054; n=1711), SPY 0.059 (95% interval -0.045 to 0.114; n=1711), held-stock average -0.020 (95% interval -0.047 to 0.004; 33 stocks, 25503 pairs); 21-day lag: diagnostic portfolio 0.013 (95% interval -0.045 to 0.048; n=1695), SPY 0.038 (95% interval -0.049 to 0.053; n=1695), held-stock average -0.029 (95% interval -0.063 to -0.001; 33 stocks, 24836 pairs). The plotted stock average has a stock-level bootstrap interval in `summary.json`.

![RSI comparisons](forward/rsi_lookbacks.svg)

Average RSI by lookback: 7-day RSI holdings 53.8 vs SPY 56.6; 14-day RSI holdings 53.7 vs SPY 56.0; 28-day RSI holdings 53.6 vs SPY 55.6; 50-day RSI holdings 53.6 vs SPY 55.6.

![Forward returns by RSI](forward/rsi_forward.svg)

By the diagnostic portfolio’s weight-averaged 14-day RSI range, its next 21-session returns were RSI 30–40: diagnostic portfolio 1.64% (95% interval 0.08% to 3.75%) vs SPY 2.40% (95% interval -0.25% to 5.10%; n=109); RSI 40–60: diagnostic portfolio 1.60% (95% interval 0.71% to 2.53%) vs SPY 1.49% (95% interval 0.60% to 2.46%; n=1155); RSI 60–70: diagnostic portfolio 1.61% (95% interval 0.28% to 2.80%) vs SPY 0.55% (95% interval -1.27% to 1.84%; n=407); RSI 70+: diagnostic portfolio 2.06% (95% interval -3.41% to 4.47%) vs SPY 1.15% (95% interval -3.02% to 2.95%; n=25).

## Did high F1 scores identify stronger stocks?

In the saved 2015–2019 factor panel, the 15 highest composite-score stocks averaged 1.70% in the following month. The other eligible stocks averaged 0.83%. The difference was 0.87% per month (95% interval 0.29% to 1.46%), and the top-score group did better in 76% of 58 months.

![High-score group versus remaining pool](selection.svg)

This equal-weight comparison uses the F1 composite factor scores and the saved cross-sectional returns. It tests stock ranking in the 50-stock candidate pool. It does not reproduce the actual portfolio’s retention buffer, volatility scaling, or changing position weights.

## How to read autocorrelation and RSI

Autocorrelation checks whether returns moved in a similar or opposite direction at earlier lags. A negative number suggests reversal at that horizon. RSI summarizes recent price gains and losses. The RSI comparison shows the holdings’ portfolio-weighted average beside SPY using 7-, 14-, 28-, and 50-session windows. The next-month chart groups dates by the holdings’ 14-session RSI and compares later portfolio returns with SPY.

## Coverage and limits

**Reproduction check did not pass.** Daily trades and holdings could not be matched to the original F1 run because its daily holdings/trade records are unavailable. Monthly returns were compared with the saved reference: 2015–2022: 94 months, mean absolute difference 0.009%, maximum 0.46% in 2022-10; 2020–2026: 82 months, mean absolute difference 0.004%, maximum 0.10% in 2020-01. So the figures below describe the instrumented diagnostic runs, and must not be treated as verified F1 results.

QuantConnect capped the full-window run’s daily log output in October 2022. Its complete run-level result is saved, but daily analysis uses the 2015–2022 logs available. The separate forward run covers 2020–2026. Since each run starts from a fresh portfolio, the return curves are shown separately and are not spliced together. The RSI return chart groups dates by the portfolio-weighted RSI and shows subsequent portfolio returns; stock-by-stock RSI forward returns were not available from these holdings-only logs.

Regression intervals use 21-day Newey–West errors, and monthly up/down comparisons use 3-month adjustment. Autocorrelation intervals use block resampling. RSI forward-return intervals account for overlapping 21-session horizons. RSI and autocorrelation describe historical patterns; they do not prove a persistent or profitable signal.
