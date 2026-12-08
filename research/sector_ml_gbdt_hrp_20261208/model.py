"""Frozen sector-ETF Elastic Net research model; no trading or file/network I/O.

Inputs use explicit, timezone-naive US trading-session dates, total-return close
ratios, and a separately supplied RAW close * RAW volume dollar-volume matrix.
Rows after a model's as-of date cannot enter its fitting or scaling. No forward
fill, ticker fixed effects, target scaling, random splits or return-based tuning.

Public API: build_features(...) -> panel; walkforward_predictions(panel) ->
(daily_scores, list_of_training_metadata). Both frames have the MultiIndex
(signal_date, ticker). Scores formed after t's close are for t+1 close execution.

Library semantics: https://scikit-learn.org/stable/modules/generated/
sklearn.linear_model.ElasticNet.html and
https://scikit-learn.org/stable/common_pitfalls.html#data-leakage
"""
from __future__ import annotations

import hashlib
import warnings
from typing import Any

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
PREDICT_START = pd.Timestamp("2015-01-01")
PREDICT_END = pd.Timestamp("2019-12-31")
CV_FIRST_YEAR = 2013
SCORE_COLUMNS = (
    "score", "model_id", "model_asof", "data_end", "model_train_end",
    "train_label_end",
)


def _matrix(frame: pd.DataFrame, name: str, *, strictly_positive: bool) -> pd.DataFrame:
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


def build_features(
    close_df: pd.DataFrame, dollar_volume_df: pd.DataFrame, benchmark: str = "SPY"
) -> pd.DataFrame:
    """Build a causal daily panel, with future labels explicitly separate.

    label = (ETF[t+22]/ETF[t+1]-1) - (SPY[t+22]/SPY[t+1]-1),
    i.e. 21 close-to-close intervals starting at the next session's close.
    Missing/IPO prices are never filled. Eligibility requires >=252 observed
    positive closes and all seven finite features. vol uses sample std (ddof=1).
    drawdown63 means current price / trailing 63-session high - 1, not window MDD.

    Month-end is the last supplied benchmark session before a new month. The
    unconfirmed final month is not sampled; it cannot have mature labels anyway.
    label_matured describes only this input snapshot. Fitting separately enforces
    label_end < model_asof; the flag alone never grants training eligibility.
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
    panel = pd.concat(frames, ignore_index=True).set_index(["signal_date", "ticker"]).sort_index()
    panel.attrs.update(benchmark=benchmark, price_input="total-return ratio close",
                       dv_input="separate RAW close times RAW volume",
                       label_definition="excess simple return: t+1 close to t+22 close",
                       feature_names=list(FEATURES))
    return panel


def _iso(value: pd.Timestamp) -> str:
    return pd.Timestamp(value).strftime("%Y-%m-%d")


def _fit(x: np.ndarray, y: np.ndarray, alpha: float) -> ElasticNet:
    model = ElasticNet(alpha=alpha, l1_ratio=L1_RATIO, fit_intercept=True,
                       max_iter=100_000, tol=1e-9, selection="cyclic")
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        model.fit(x, y)
    return model


def _validate_panel(panel: pd.DataFrame) -> pd.DataFrame:
    required = set(FEATURES) | {"eligible", "is_month_end", "label_start", "label_end",
                              "feature_end", "y_excess21", "history_count"}
    if not isinstance(panel.index, pd.MultiIndex) or panel.index.names != ["signal_date", "ticker"]:
        raise ValueError("panel requires unique MultiIndex(signal_date, ticker)")
    if panel.index.has_duplicates or not required.issubset(panel.columns):
        raise ValueError("panel index is duplicated or required columns are missing")
    p = panel.sort_index().copy()
    dates = p.index.get_level_values("signal_date")
    if not isinstance(dates, pd.DatetimeIndex) or dates.tz is not None or not dates.equals(dates.normalize()):
        raise ValueError("panel uses ambiguous/non-session dates")
    if not pd.to_datetime(p["feature_end"]).equals(pd.Series(dates, index=p.index, name="feature_end")):
        raise ValueError("feature_end must equal each signal_date")
    eligible = p["eligible"].astype(bool)
    if (p.loc[eligible, "history_count"] < 252).any() or not np.isfinite(p.loc[eligible, FEATURES].to_numpy(float)).all():
        raise ValueError("eligible rows violate minimum history or finite-feature rules")
    valid = p["y_excess21"].notna()
    if not np.isfinite(p.loc[valid, "y_excess21"].to_numpy(float)).all():
        raise ValueError("non-finite labels")
    if (p.loc[valid, "label_start"].to_numpy() <= dates[valid].to_numpy()).any():
        raise ValueError("labels must start strictly after the signal")
    if (p.loc[valid, "label_end"] <= p.loc[valid, "label_start"]).any():
        raise ValueError("label_end must follow label_start")
    return p


def walkforward_predictions(panel: pd.DataFrame) -> tuple[pd.DataFrame, list[dict[str, Any]]]:
    """Quarterly expanding fits; daily 2015–2019 inference; fixed alpha grid.

    Each quarter starts at its first supplied benchmark session. Fits use monthly
    signals >=2010, with label_end STRICTLY BEFORE the current signal date.
    CV uses years 2013..asof.year-1 only. Within each year, validation consists of
    all then-mature eligible monthly rows; all ETFs on a date stay in one fold.
    Every fold's training label_end is strictly before its first validation
    signal date. MSE aggregates squared errors over observations across folds,
    not equal-weighted yearly means. Exact ties choose the larger alpha.
    """
    p = _validate_panel(panel)
    dates = p.index.get_level_values("signal_date")
    calendar = dates.unique().sort_values()
    prediction_calendar = calendar[(calendar >= PREDICT_START) & (calendar <= PREDICT_END)]
    if len(prediction_calendar) == 0:
        empty = pd.DataFrame(columns=SCORE_COLUMNS, index=pd.MultiIndex.from_arrays([[], []], names=p.index.names))
        return empty, []
    firsts = pd.Series(prediction_calendar, index=prediction_calendar).groupby(prediction_calendar.to_period("Q")).min()
    metadata, outputs = [], []
    for period, asof in firsts.items():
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
            folds.append(dict(validation_year=year, train_rows=len(train), validation_rows=len(val),
                              train_signal_end=_iso(train.index.get_level_values(0).max()),
                              train_label_end=_iso(train["label_end"].max()),
                              validation_signal_start=_iso(val_start),
                              validation_signal_end=_iso(val.index.get_level_values(0).max()),
                              validation_label_end=_iso(val["label_end"].max()),
                              validation_dates=[_iso(d) for d in val.index.get_level_values(0).unique()],
                              scaler_mean=scaler.mean_.tolist(), scaler_scale=scaler.scale_.tolist(),
                              mse_by_alpha=fold_mse))
        if len(folds) < 2:
            raise ValueError(f"{_iso(asof)} requires at least two completed-year CV folds starting 2013")
        mse = {a: sse[a] / validation_n for a in ALPHAS}
        alpha = min(ALPHAS, key=lambda a: (mse[a], -a))
        scaler = StandardScaler().fit(candidates.loc[:, FEATURES].to_numpy(float))
        fit = _fit(scaler.transform(candidates.loc[:, FEATURES].to_numpy(float)),
                   candidates["y_excess21"].to_numpy(float), alpha)
        model_id = f"EN_{period}_{_iso(asof)}"
        raw_coef = fit.coef_ / scaler.scale_
        raw_intercept = float(fit.intercept_ - np.dot(raw_coef, scaler.mean_))
        train_end, label_end = train_dates.max(), candidates["label_end"].max()
        training_hash = hashlib.sha256(candidates.loc[:, [*FEATURES, "y_excess21", "label_end"]].to_csv().encode()).hexdigest()
        metadata.append(dict(model_id=model_id, model_asof=_iso(asof), data_end=_iso(asof),
                             model_train_end=_iso(train_end), label_end=_iso(label_end),
                             train_signal_start=_iso(train_dates.min()), train_rows=len(candidates),
                             train_signal_dates=[_iso(d) for d in train_dates.unique()],
                             training_rows_sha256=training_hash, feature_names=list(FEATURES),
                             alpha=alpha, alpha_grid=list(ALPHAS), l1_ratio=L1_RATIO,
                             cv_mse_by_alpha={str(a): mse[a] for a in ALPHAS}, cv_folds=folds,
                             coefficient_scaled=dict(zip(FEATURES, map(float, fit.coef_))),
                             coefficient_raw=dict(zip(FEATURES, map(float, raw_coef))),
                             intercept_scaled=float(fit.intercept_), intercept_raw=raw_intercept,
                             scaler_mean=scaler.mean_.tolist(), scaler_scale=scaler.scale_.tolist(),
                             iterations=int(fit.n_iter_), dual_gap=float(fit.dual_gap_),
                             libraries=dict(numpy=np.__version__, pandas=pd.__version__, sklearn=sklearn.__version__),
                             semantics="data_end=model fit asof; model_train_end=latest training signal; label_end=latest matured training outcome"))
        use = p.loc[(dates.to_period("Q") == period) & (dates >= asof)
                    & (dates <= PREDICT_END) & p["eligible"].astype(bool)]
        if not use.empty:
            out = pd.DataFrame(index=use.index)
            out["score"] = fit.predict(scaler.transform(use.loc[:, FEATURES].to_numpy(float)))
            out["model_id"], out["model_asof"] = model_id, asof
            out["data_end"] = use.index.get_level_values("signal_date")
            out["model_train_end"], out["train_label_end"] = train_end, label_end
            outputs.append(out)
    scores = pd.concat(outputs).sort_index() if outputs else pd.DataFrame(columns=SCORE_COLUMNS)
    return scores, metadata
