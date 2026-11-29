# Visual checks on SPY and F1 factor weights

These are exploratory pictures, not a causal attribution. The daily diagnostic portfolio runs were not verified against the original F1 daily trades and holdings. Their figures are therefore labeled diagnostic-run measurements.

## 1. Did the portfolio mostly move with SPY?

Each dot is a calendar month. The fitted slope is the monthly beta: it describes co-movement, not a causal effect. Green dots are SPY-up months and red dots are SPY-down months.

![market_scatter_2015_2022.svg](factor_relationships/market_scatter_2015_2022.svg)

![market_scatter_2020_2026.svg](factor_relationships/market_scatter_2020_2026.svg)

## 2. Did higher factor scores pick stocks with stronger next-month returns?

For each signal month, compare an equal-weighted top 15 by one factor (or the F1 50/25/25 composite score) with the other eligible names in the 50-stock panel. The right panel conditions on whether SPY rose or fell during the stock-return month. Error bars use Newey–West intervals over months. This is a ranking test; it does not reproduce F1’s buffered, volatility-scaled, weighted holdings.

Across all 58 months, the composite-score top 15 beat the remaining eligible pool by 0.87% per month. The margin was 1.19% across 43 SPY-up months and -0.04% across 15 SPY-down months. The conditional split is suggestive only; it is a small sample and uses the saved training panel.

![Top-15 factor ranking spread by SPY regime](factor_relationships/factor_selection_by_market.svg)

The IC line chart shows how the factor score’s month-by-month correlation with later stock returns changed. A few positive months do not mean the factor works consistently.

![Factor information coefficients](factor_relationships/factor_ic_over_time.svg)

## 3. Did the factor weights matter in other backtests?

These archived sensitivity runs keep the portfolio construction settings fixed while changing factor weights. The training and forward panels show Sharpe ratios for tested weight combinations; outlined circles mark F1’s 50/25/25 mix. They are discrete backtests, not a smooth response surface, and the best dot should not be treated as a new recommended weight.

![Tested factor-weight mixes and Sharpe](factor_relationships/weight_mix_sharpe.svg)

## How to read these together

The SPY scatter shows how much of the diagnostic portfolio’s monthly movement lined up with the benchmark. The factor panels ask a separate question: did the F1 score rankings sort stocks with stronger subsequent returns, and did performance change when prior backtests used different factor blends? Agreement across these pictures can suggest where to investigate next. It cannot establish that a factor caused the observed portfolio edge, especially because the diagnostic run did not pass the daily holdings/trades reproduction check and stock rankings are not the same as actual positions.
