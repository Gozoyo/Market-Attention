"""Round 9 stage C, amendment 5 (2026-12-08): sector shares from the SPDR sector ETFs (Round 9 stage C protocol).

A port of the teammate's frozen Elastic Net sector model: English repo, branch research/sector-ml-gbdt-hrp-20261208,
research/sector_ml_gbdt_hrp_20261208/model.py and policy.py (read 2026-12-08). Features, eligibility, label, training
rows, the year-forward choice of alpha, the fit and the rank budget follow that code line by line; nothing is tuned.
What differs is only how it is driven: one fit per call (`fit_quarter`, the body of his quarterly loop) and scoring of
one signal date (`score`), so the engine can run it at 10:00 on a month's first session with data up to the previous
close. Pure functions: numpy / pandas / scikit-learn, no platform calls, so they can be tested locally.
"""
import hashlib
import warnings

import numpy as np
import pandas as pd
import sklearn
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import ElasticNet
from sklearn.preprocessing import StandardScaler

FEATURES = (
    "mom63_excess", "mom126_excess", "price_sma200", "vol21_vol63",
    "drawdown63", "dv_change", "mom63_x_dv_change",
)
ALPHAS = (0.0001, 0.001, 0.01)
L1_RATIO = 0.5
TRAIN_START = pd.Timestamp("2010-01-01")
CV_FIRST_YEAR = 2013
# Addendum to amendment 5 (2026-12-08): the teammate's PREDICT_START. A rebalance before it has no model yet (the
# year-forward validation needs two completed years from 2013), and his arms fall back to a momentum rank budget.
PREDICT_START = pd.Timestamp("2015-01-01")
DATA_START = (2009, 1, 1)                              # 2009 only warms the features up
MIN_SECTORS = 5
# Sector ETF -> Morningstar sector code (the codes r9c/sector.py uses).
ETF_SECTOR = {"XLB": 101, "XLY": 102, "XLF": 103, "XLRE": 104, "XLP": 205, "XLV": 206, "XLU": 207, "XLC": 308,
              "XLE": 309, "XLI": 310, "XLK": 311}


def _matrix(frame, name, strictly_positive):
    if not isinstance(frame, pd.DataFrame) or frame.empty:
        raise ValueError(f"{name} must be a nonempty DataFrame")
    if not isinstance(frame.index, pd.DatetimeIndex):
        raise ValueError(f"{name} requires a DatetimeIndex of trading-session dates")
    ix = frame.index
    if ix.tz is not None or not ix.equals(ix.normalize()):
        raise ValueError(f"{name} dates must be timezone-naive session dates at midnight")
    if ix.hasnans or ix.has_duplicates or not ix.is_monotonic_increasing:
        raise ValueError(f"{name} dates must be finite, sorted and unique")
    if frame.columns.has_duplicates or not all(isinstance(c, str) for c in frame.columns):
        raise ValueError(f"{name} requires unique string ticker columns")
    out = frame.astype(float).copy()
    a = out.to_numpy()
    if np.isinf(a).any() or ((a <= 0) if strictly_positive else (a < 0)).any():
        raise ValueError(f"{name} contains infinite or invalid negative/zero values")
    return out


def build_features(close_df, dollar_volume_df, benchmark="SPY"):
    """The daily panel, MultiIndex (signal_date, ticker). Same definitions as the teammate's build_features:

    label = (ETF[t+22]/ETF[t+1]-1) - (SPY[t+22]/SPY[t+1]-1); eligible = at least 252 observed closes so far and all
    seven features finite; vol uses the sample standard deviation; drawdown63 = price / trailing 63-session high - 1;
    a month-end row is the last supplied benchmark session before a new month (the last supplied row never is one).
    Nothing is filled forward. Rows after the last supplied session do not exist, so labels that are not known yet are NaN.
    """
    close = _matrix(close_df, "close_df", strictly_positive=True)
    dv = _matrix(dollar_volume_df, "dollar_volume_df", strictly_positive=False)
    if not close.index.equals(dv.index):
        raise ValueError("close and dollar-volume session indexes must match exactly")
    if benchmark not in close.columns or close[benchmark].isna().any():
        raise ValueError("benchmark must have a valid close on every supplied session")
    tickers = sorted(set(close.columns) - {benchmark})
    if not tickers or not set(tickers).issubset(dv.columns):
        raise ValueError("every candidate ETF requires separate raw dollar volume")
    dates = close.index
    session = pd.Series(dates, index=dates)
    label_start, label_end = session.shift(-1), session.shift(-22)
    month = pd.Series(dates.to_period("M"), index=dates)
    month_end = month.ne(month.shift(-1)) & session.shift(-1).notna()
    spy = close[benchmark]
    spy63, spy126 = spy / spy.shift(63) - 1, spy / spy.shift(126) - 1
    spy_label = spy.shift(-22) / spy.shift(-1) - 1
    frames = []
    for ticker in tickers:
        p = close[ticker]
        ret = p.pct_change(fill_method=None)
        f = pd.DataFrame(index=dates)
        f["mom63_excess"] = p / p.shift(63) - 1 - spy63
        f["mom126_excess"] = p / p.shift(126) - 1 - spy126
        f["price_sma200"] = p / p.rolling(200, min_periods=200).mean() - 1
        f["vol21_vol63"] = (ret.rolling(21, min_periods=21).std(ddof=1)
                            / ret.rolling(63, min_periods=63).std(ddof=1))
        f["drawdown63"] = p / p.rolling(63, min_periods=63).max() - 1
        ratio = dv[ticker].rolling(21, min_periods=21).mean() / dv[ticker].rolling(63, min_periods=63).mean()
        with np.errstate(divide="ignore", invalid="ignore"):
            f["dv_change"] = np.log(ratio)
        f["mom63_x_dv_change"] = f["mom63_excess"] * f["dv_change"]
        f[list(FEATURES)] = f[list(FEATURES)].replace([np.inf, -np.inf], np.nan)
        f["history_count"] = p.notna().cumsum().astype(int)
        f["eligible"] = (f["history_count"] >= 252) & f[list(FEATURES)].notna().all(axis=1)
        f["feature_end"] = dates
        f["is_month_end"] = month_end
        f["label_start"] = label_start
        f["label_end"] = label_end
        f["y_excess21"] = p.shift(-22) / p.shift(-1) - 1 - spy_label
        f["label_matured"] = f["y_excess21"].notna() & label_end.notna()
        f["ticker"] = ticker
        frames.append(f.rename_axis("signal_date").reset_index())
    return pd.concat(frames, ignore_index=True).set_index(["signal_date", "ticker"]).sort_index()


def _iso(value):
    return pd.Timestamp(value).strftime("%Y-%m-%d")


def _fit(x, y, alpha):
    model = ElasticNet(alpha=alpha, l1_ratio=L1_RATIO, fit_intercept=True,
                       max_iter=100_000, tol=1e-9, selection="cyclic")
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        model.fit(x, y)
    return model


def quarter_asof(sessions, day):
    """The fit date of the quarter `day` belongs to: the quarter's first trading session. `sessions` are the sessions
    already over (all before `day`); if none of them falls in day's quarter, `day` itself opens the quarter."""
    day = pd.Timestamp(day).normalize()
    past = pd.DatetimeIndex(sessions)
    same = past[(past.to_period("Q") == day.to_period("Q")) & (past < day)]
    return same.min() if len(same) else day


def fit_quarter(panel, asof):
    """One quarterly fit, exactly the body of the teammate's walk-forward loop for the fit date `asof`.

    Training rows: month-end signals from 2010 on, before asof, eligible, label known, label_end STRICTLY before asof.
    Alpha: year-forward validation over the years 2013 .. asof.year-1; a year's validation rows are that year's training
    rows, its fitting rows have signal date and label_end before the year's first validation signal; squared errors
    are pooled over all validation rows; an exact tie takes the larger alpha. Fewer than two folds is an error.
    Returns dict(asof, scaler, model, meta); meta holds numbers only (no prices, features or labels).
    """
    asof = pd.Timestamp(asof).normalize()
    p = panel
    dates = p.index.get_level_values("signal_date")
    candidates = p.loc[(dates >= TRAIN_START) & (dates < asof)
                       & p["is_month_end"].astype(bool) & p["eligible"].astype(bool)
                       & p["y_excess21"].notna() & (p["label_end"] < asof)]
    if candidates.empty:
        raise ValueError(f"no mature monthly training data before {_iso(asof)}")
    train_dates = candidates.index.get_level_values("signal_date")
    sse = {alpha: 0.0 for alpha in ALPHAS}
    validation_n = 0
    folds = []
    for year in range(CV_FIRST_YEAR, asof.year):
        val = candidates.loc[train_dates.year == year]
        if val.empty:
            continue
        val_start = val.index.get_level_values("signal_date").min()
        train = candidates.loc[(train_dates < val_start) & (candidates["label_end"] < val_start)]
        if train.empty:
            raise ValueError(f"CV year {year} has no purged training data")
        scaler = StandardScaler().fit(train.loc[:, FEATURES].to_numpy(float))
        x_train = scaler.transform(train.loc[:, FEATURES].to_numpy(float))
        x_val = scaler.transform(val.loc[:, FEATURES].to_numpy(float))
        y_train, y_val = train["y_excess21"].to_numpy(float), val["y_excess21"].to_numpy(float)
        fold_mse = {}
        for alpha in ALPHAS:
            err = _fit(x_train, y_train, alpha).predict(x_val) - y_val
            error_sum = float(err @ err)
            sse[alpha] += error_sum
            fold_mse[str(alpha)] = error_sum / len(val)
        validation_n += len(val)
        folds.append(dict(year=year, train_rows=len(train), validation_rows=len(val),
                          train_label_end=_iso(train["label_end"].max()), validation_start=_iso(val_start),
                          mse=fold_mse))
    if len(folds) < 2:
        raise ValueError(f"{_iso(asof)} requires at least two completed-year CV folds starting 2013")
    mse = {a: sse[a] / validation_n for a in ALPHAS}
    alpha = min(ALPHAS, key=lambda a: (mse[a], -a))
    scaler = StandardScaler().fit(candidates.loc[:, FEATURES].to_numpy(float))
    fit = _fit(scaler.transform(candidates.loc[:, FEATURES].to_numpy(float)),
               candidates["y_excess21"].to_numpy(float), alpha)
    rows_hash = hashlib.sha256(
        candidates.loc[:, [*FEATURES, "y_excess21", "label_end"]].to_csv().encode()).hexdigest()
    counts = candidates.groupby(level="ticker").size()
    meta = dict(asof=_iso(asof), alpha=alpha, cv_mse={str(a): mse[a] for a in ALPHAS}, folds=folds,
                validation_rows=validation_n, train_rows=len(candidates),
                train_dates=int(train_dates.nunique()), train_first=_iso(train_dates.min()),
                train_last=_iso(train_dates.max()), label_end=_iso(candidates["label_end"].max()),
                rows_by_ticker={str(k): int(v) for k, v in counts.items()},
                coef=[float(v) for v in fit.coef_], intercept=float(fit.intercept_),
                all_zero=bool(np.all(fit.coef_ == 0.0)), iterations=int(fit.n_iter_),
                dual_gap=float(fit.dual_gap_), rows_sha256=rows_hash,
                libraries=dict(numpy=np.__version__, pandas=pd.__version__, sklearn=sklearn.__version__))
    return dict(asof=asof, scaler=scaler, model=fit, meta=meta)


def eligible_at(panel, signal_date):
    """Tickers eligible on one signal date (>= 252 closes and all seven features), sorted."""
    signal_date = pd.Timestamp(signal_date).normalize()
    if signal_date not in panel.index.get_level_values("signal_date"):
        return []
    rows = panel.xs(signal_date, level="signal_date")
    return sorted(rows.index[rows["eligible"].astype(bool)])


def score(fit, panel, signal_date):
    """{ticker: predicted 21-session excess return} for the tickers eligible on signal_date."""
    names = eligible_at(panel, signal_date)
    if not names:
        return {}
    rows = panel.xs(pd.Timestamp(signal_date).normalize(), level="signal_date").loc[names]
    out = fit["model"].predict(fit["scaler"].transform(rows.loc[:, FEATURES].to_numpy(float)))
    return {t: float(v) for t, v in zip(names, out)}


def rank_budget(scores):
    """The teammate's policy.rank_budget: average ranks (ascending), weight = 2 (rank - 1) / (n (n - 1)); the lowest
    score gets 0; all scores tied gives 1/n each."""
    x = pd.Series(scores, dtype=float).dropna().sort_index()
    if len(x) < MIN_SECTORS:
        raise ValueError("Insufficient eligible sectors")
    ranks = x.rank(method="average")
    w = 2.0 * (ranks - 1.0) / (len(x) * (len(x) - 1.0))
    if w.max() > .25 + 1e-12 or abs(w.sum() - 1) > 1e-10:
        raise ValueError("Sector budget constraint failed")
    return w.to_dict()


def sector_shares(budget):
    """{ticker: weight} -> {Morningstar sector code: weight}."""
    return {ETF_SECTOR[t]: float(w) for t, w in budget.items()}


def is_constant(scores):
    """True when every eligible ETF got the same prediction (the rank budget is then equal weight)."""
    v = list(scores.values())
    return len(v) > 0 and all(x == v[0] for x in v)


def rank_ic(scores, labels):
    """Spearman rank correlation (average ranks) between predictions and realised labels over the tickers that have
    both. None when fewer than three tickers, or when either side is constant."""
    names = [t for t in sorted(scores) if t in labels and labels[t] is not None and np.isfinite(labels[t])]
    if len(names) < 3:
        return None
    a = pd.Series([scores[t] for t in names], dtype=float).rank(method="average").to_numpy()
    b = pd.Series([labels[t] for t in names], dtype=float).rank(method="average").to_numpy()
    if a.std() == 0 or b.std() == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def momentum_scores(panel, signal_date):
    """Addendum to amendment 5: the fallback score before PREDICT_START, {ticker: 126-session return minus SPY's} (the
    model's own mom126_excess feature) for the tickers eligible on signal_date. The teammate's main.py does
    rank_budget(row['momentum']) on days without a model; the momentum numbers themselves come from a frozen input of
    his earlier study and the code that made them is not in his branch, so "126-session momentum" (his protocol's
    words) is read here in the plainest way. Subtracting SPY's return shifts every ticker by the same amount on a
    date, so the ranking equals the ranking of the plain 126-session return."""
    names = eligible_at(panel, signal_date)
    if not names:
        return {}
    rows = panel.xs(pd.Timestamp(signal_date).normalize(), level="signal_date").loc[names]
    return {t: float(v) for t, v in zip(names, rows["mom126_excess"])}
