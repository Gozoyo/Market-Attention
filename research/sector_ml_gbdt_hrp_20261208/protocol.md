# Frozen GBDT / HRP sector ETF experiment — 2026-12-08

User authorized QC native backtests and GitHub delivery. This is a new additive experiment. The old five OOS/stress windows are excluded from data requests, fitting and selection. No new performance has been inspected when writing this protocol.

## Design and attribution

Five continuous native accounts, 2010–2019, $10 million initial NAV: B = frozen Elastic Net monthly; EW = monthly equal weight; G = shallow gradient boosted trees monthly; H = capped HRP monthly; IV = capped inverse variance monthly. G−B isolates the nonlinear forecasting replacement; G−EW tests forecasting against an untrained allocation. H−EW and H−B evaluate the deployable risk-allocation policy; H−IV checks whether hierarchical correlation allocation adds to simple individual-variance weighting. These are policy comparisons with endogenous total-exposure feedback, not pure alpha decomposition. No G+H combination is selected in this round.

2009 only warms up features. Monthly learning observations begin 2010. 2010–2014 initializes B/G and uses the original 126-session momentum fallback. Quarterly expanding prediction starts 2015. PRIMARY comparison is the continuous 2015–2019 account segment; report 2010–2019, both halves and every year. Historical development data have already been viewed: forward-generated predictions are not a new untouched OOS.

## Data, shared rules and costs

Reuse the exact frozen QC source snapshot from the preceding study (input SHA256 16553fc77e152f24d3b20a9a2b34ebbb1d9eda127a2cccd4753e381506d2f19d). Universe XLB/XLE/XLF/XLI/XLK/XLP/XLU/XLV/XLY, plus XLRE and XLC after 252 observed closes and complete original features. No fixed five sectors or fixed top-K. SPY benchmark and BIL reserve are not candidate sectors. Preserve missing observations; no pre-IPO fills. Eligibility and the seven original features are identical for all arms.

Price signals and BIL-excess Sharpe use QC ADJUSTED ratios (a dividend adjustment proxy, not exact geometric reinvestment). DV uses separately obtained RAW close × RAW volume. Native execution uses RAW minute prices and corporate actions. XLF's 2016 distribution is retained and checked in the native cash bridge; ETF industry definitions changed historically.

Monthly signal: first session's close, executed next session MOC, submitted 16 minutes before regular close using minute prices for integer sizing. No extra industry event trades. The daily original risk rule remains: trailing 21-return book volatility, sample SD × sqrt(252); scale=min(1, .15/sigma); update on monthly book changes or scale difference > .10. 99% total target assets split between equity and BIL, 1% cash reserve. All ETF/BIL trades cost 10bp absolute filled notional, separate slippage zero. Prior closing cash deficits cost 5% ACT/365. All three costs/financing assumptions match prior study. No empirical execution calibration claimed.

## GBDT frozen design

Reuse model.py's seven features, 21-session excess-return label (t+1 to t+22 close minus SPY), monthly samples, label maturity and annual forward CV. Quarterly fits begin first session of each 2015–2019 quarter. Training labels must end STRICTLY before fit date; every fold purges labels crossing its first validation signal. CV validation years 2013 through prior completed year; no random split. Choose pooled observation MSE, not portfolio performance.

GradientBoostingRegressor: squared_error loss, friedman_mse criterion, learning_rate=.05, max_depth in {1,2}, n_estimators in {50,100}, min_samples_leaf=.10, subsample=1, max_features=None, random_state=58510, no early stopping. Four prespecified choices; exact loss ties choose shallower then fewer trees. No scaling is necessary for trees. The modest depth permits thresholds and pair interactions; minimum leaf fraction limits small-sample memorization. These are complexity controls, not optimality claims. Reuse B's average-rank budget 2*(rank−1)/(n*(n−1)), with tied predictions handled identically. Record all fold losses, fitted dates, feature importances and prediction diagnostics.

## HRP and inverse variance

At each candidate date use the last 126 complete daily adjusted return observations for the same eligible ETFs. Sample covariance; no shrinkage or covariance hyperparameter search. Six months is a predeclared estimation horizon, not selected on returns. Alphabetically sorted tickers make tie handling reproducible. HRP uses correlation distance sqrt((1−rho)/2), SciPy single linkage, tree leaf order, then recursive bisection. Cluster variance uses within-cluster inverse-variance weights; split budget inversely to the two cluster variances. IV uses 1/individual variance on the identical covariance. Both apply a 25% sector cap with proportional redistribution to uncapped names. The tested H is capped HRP, not the unconstrained paper algorithm. Report cap binding and concentration. Positive variances are required; fail rather than impute a degenerate covariance.

HRP is unsupervised hierarchical risk allocation, not a supervised return forecast. It may lower concentration without creating profits in falling equity markets. No short positions or crisis-profit claim is introduced.

## Verification and inference

Verify causal inputs, synthetic boundary cases, native source/input hashes, official completion parameters, full session calendar, rejection-free fills, 10bp costs, portfolio/cash/dividend identities and independent policy replay. Rerun B/EW and compare their old native accounts; disclose any runtime/data difference. Technical fixes are logged; financial rules are not changed after results.

Metrics: net total Return, 252-session CAGR, BIL-excess Sharpe, maximum drawdown, longest peak-to-recovery calendar days with unfinished episodes censored, annualized half-turnover including BIL, equity-only and initial-deployment-excluded turnover, daily volatility, exposure and costs. Period anchors are actual preceding closes, not account resets.

Five prespecified Sharpe contrasts G−B, G−EW, H−EW, H−B, H−IV: paired circular blocks of 21 and 63 sessions, 2,000 draws, seed58510; simultaneous maximum standardized-deviation intervals across these five comparisons. All accounts share dates. Bootstrap does not refit models/trades and cannot remove prior strategy search bias. Yearly results and prediction diagnostics are descriptive; no model grid expansion in response to poor returns.

## Evidence and material passport

Methods: scikit-learn GradientBoostingRegressor documentation; López de Prado (2016), Building Diversified Portfolios that Outperform Out-of-Sample, Journal of Portfolio Management 42(4), 59–69; SciPy linkage documentation; public PyPortfolioOpt HRP implementation for algorithm semantics. None of these sources establish alpha for this ETF sample. Preserve exact source and input hashes and QC backtest IDs. Raw provider prices, features, predictions and native ledgers stay in QC; GitHub receives source, aggregate research results, receipts and replication instructions only. Research is educational and technical credit depends on the professor's assessment.
