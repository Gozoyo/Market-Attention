"""Round 9 stage C, protocol amendment 5: local tests of r9c/sector_ml.py (synthetic data, the platform is not touched). Usage: python test_sector_ml.py

sector_ml.py is written after the teammate's model.py / policy.py. What is checked here: whether the definitions are right (one row
computed by hand), whether anything from the future is used, whether the training rows are the same batch once "fit once a quarter"
becomes "one function per fit", how alpha is chosen, and how ties are handled.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import ElasticNet
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "qc_project"))
from r9c import sector_ml as M                              # noqa: E402

OLD9 = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]


def make(seed=0, end="2019-12-31", signal=0.0):
    """A random walk of 11 ETFs plus SPY from 2009-01-02; XLRE listed 2015-10-08, XLC listed 2018-06-19.
    When signal > 0, the next stretch of returns is made positively correlated with the excess return of the past 63 days (something for the model to learn)."""
    r = np.random.default_rng(seed)
    days = pd.bdate_range("2009-01-02", end)
    n = len(days)
    mkt = r.normal(0.0003, 0.009, n)
    close, dv = {"SPY": 100 * np.exp(np.cumsum(mkt))}, {"SPY": r.lognormal(20, 0.3, n)}
    for t in sorted(M.ETF_SECTOR):
        own = r.normal(0.0, 0.006, n)
        if signal:
            drift = np.zeros(n)
            c = np.cumsum(own)
            drift[63:] = signal * (c[63:] - c[:-63]) / 63
            own = own + np.roll(drift, 1)
        close[t] = 50 * np.exp(np.cumsum(mkt + own))
        dv[t] = r.lognormal(18, 0.4, n)
    close, dv = pd.DataFrame(close, index=days), pd.DataFrame(dv, index=days)
    for t, first in (("XLRE", "2015-10-08"), ("XLC", "2018-06-19")):
        close.loc[close.index < first, t] = np.nan
        dv.loc[dv.index < first, t] = np.nan
    return close, dv


def test_definitions_by_hand():
    close, dv = make(1)
    panel = M.build_features(close, dv)
    days = close.index
    i = 900
    t = "XLK"
    row = panel.loc[(days[i], t)]
    p, s, v = close[t].to_numpy(), close["SPY"].to_numpy(), dv[t].to_numpy()
    assert np.isclose(row["mom63_excess"], p[i] / p[i - 63] - 1 - (s[i] / s[i - 63] - 1))
    assert np.isclose(row["mom126_excess"], p[i] / p[i - 126] - 1 - (s[i] / s[i - 126] - 1))
    assert np.isclose(row["price_sma200"], p[i] / p[i - 199:i + 1].mean() - 1)
    ret = p[1:] / p[:-1] - 1                                 # ret[k] is the return of day k + 1
    assert np.isclose(row["vol21_vol63"], ret[i - 21:i].std(ddof=1) / ret[i - 63:i].std(ddof=1))
    assert np.isclose(row["drawdown63"], p[i] / p[i - 62:i + 1].max() - 1)
    assert np.isclose(row["dv_change"], np.log(v[i - 20:i + 1].mean() / v[i - 62:i + 1].mean()))
    assert np.isclose(row["mom63_x_dv_change"], row["mom63_excess"] * row["dv_change"])
    assert np.isclose(row["y_excess21"], p[i + 22] / p[i + 1] - 1 - (s[i + 22] / s[i + 1] - 1))
    assert row["label_start"] == days[i + 1] and row["label_end"] == days[i + 22]
    # month end = the next row is in another month; the last row is not a month end
    flags = panel.xs(t, level="ticker")["is_month_end"]
    for k in range(len(days) - 1):
        assert bool(flags.iloc[k]) == (days[k].month != days[k + 1].month)
    assert not bool(flags.iloc[-1])


def test_eligibility_dates():
    close, dv = make(2)
    panel = M.build_features(close, dv)
    days = close.index
    assert M.eligible_at(panel, days[250]) == [] and M.eligible_at(panel, days[251]) == OLD9     # the 252nd close
    first = {}
    for t in ("XLRE", "XLC"):
        col = panel.xs(t, level="ticker")["eligible"]
        first[t] = col.index[col.to_numpy(bool)][0]
        k = int(close[t].notna().cumsum().loc[first[t]])
        assert k == 252
    assert first["XLRE"] > pd.Timestamp("2016-09-01") and first["XLC"] > pd.Timestamp("2019-05-01")
    assert len(M.eligible_at(panel, "2019-12-30")) == 11
    assert M.eligible_at(panel, "2031-01-01") == []


def reference_fit(panel, asof):
    """The same thing written a second time (training rows picked one by one, validation year by year), checked against fit_quarter."""
    asof = pd.Timestamp(asof)
    rows = []
    for (d, t), r in panel.iterrows():
        if d < M.TRAIN_START or d >= asof or not r["is_month_end"] or not r["eligible"]:
            continue
        if not np.isfinite(r["y_excess21"]) or pd.isna(r["label_end"]) or not r["label_end"] < asof:
            continue
        rows.append((d, r["label_end"], [r[f] for f in M.FEATURES], r["y_excess21"]))
    sse, n = {a: 0.0 for a in M.ALPHAS}, 0
    for year in range(2013, asof.year):
        val = [x for x in rows if x[0].year == year]
        if not val:
            continue
        start = min(x[0] for x in val)
        tr = [x for x in rows if x[0] < start and x[1] < start]
        sc = StandardScaler().fit(np.array([x[2] for x in tr]))
        for a in M.ALPHAS:
            m = ElasticNet(alpha=a, l1_ratio=0.5, fit_intercept=True, max_iter=100000, tol=1e-9, selection="cyclic")
            m.fit(sc.transform(np.array([x[2] for x in tr])), np.array([x[3] for x in tr]))
            e = m.predict(sc.transform(np.array([x[2] for x in val]))) - np.array([x[3] for x in val])
            sse[a] += float(e @ e)
        n += len(val)
    mse = {a: sse[a] / n for a in M.ALPHAS}
    best = sorted(M.ALPHAS, key=lambda a: (mse[a], -a))[0]
    sc = StandardScaler().fit(np.array([x[2] for x in rows]))
    m = ElasticNet(alpha=best, l1_ratio=0.5, fit_intercept=True, max_iter=100000, tol=1e-9, selection="cyclic")
    m.fit(sc.transform(np.array([x[2] for x in rows])), np.array([x[3] for x in rows]))
    return len(rows), best, m.coef_, float(m.intercept_), mse


def test_fit_matches_reference_and_is_causal():
    close, dv = make(3, signal=0.6)
    full = M.build_features(close, dv)
    for asof in ("2015-01-02", "2017-04-03", "2019-10-01"):
        asof = pd.Timestamp(asof)
        cut = close.index[close.index < asof]              # what the engine has at 10:00 on the fit date
        part = M.build_features(close.loc[cut], dv.loc[cut])
        a, b = M.fit_quarter(part, asof), M.fit_quarter(full, asof)
        # data cut at the previous close and the full data give the same training rows and the same model: the fit uses nothing from the fit date on
        assert a["meta"]["rows_sha256"] == b["meta"]["rows_sha256"] and a["meta"]["alpha"] == b["meta"]["alpha"]
        assert np.array_equal(a["model"].coef_, b["model"].coef_) and a["meta"]["cv_mse"] == b["meta"]["cv_mse"]
        n, best, coef, icpt, mse = reference_fit(part, asof)
        assert a["meta"]["train_rows"] == n and a["meta"]["alpha"] == best
        assert np.allclose(a["model"].coef_, coef, atol=1e-12) and abs(a["meta"]["intercept"] - icpt) < 1e-12
        assert all(abs(a["meta"]["cv_mse"][str(k)] - mse[k]) < 1e-15 for k in M.ALPHAS)
        assert pd.Timestamp(a["meta"]["label_end"]) < asof and pd.Timestamp(a["meta"]["train_first"]) >= M.TRAIN_START
        assert len(a["meta"]["folds"]) == asof.year - 2013 and a["meta"]["train_first"] == "2010-01-29"
        for f in a["meta"]["folds"]:
            assert pd.Timestamp(f["train_label_end"]) < pd.Timestamp(f["validation_start"])
        # scoring: the features of the previous close (signal day), standardised with the mean and standard deviation of the training rows
        signal = cut[-1]
        sc = M.score(a, part, signal)
        names = M.eligible_at(part, signal)
        x = part.xs(signal, level="signal_date").loc[names, list(M.FEATURES)].to_numpy(float)
        want = a["meta"]["intercept"] + ((x - a["scaler"].mean_) / a["scaler"].scale_) @ a["model"].coef_
        assert list(sc) == names and np.allclose(list(sc.values()), want, atol=1e-14)
        # changing prices on and after the fit date leaves the model unchanged
        bumped = close.copy()
        bumped.loc[bumped.index >= asof] *= 1.07
        c = M.fit_quarter(M.build_features(bumped, dv), asof)
        assert c["meta"]["rows_sha256"] == a["meta"]["rows_sha256"]
    # training rows of the first quarter of 2015: month ends from 2010-01 to 2014-11 (the label of 2014-12 matures only in 2015-02), 59 months × 9 ETFs
    m = M.fit_quarter(full, "2015-01-02")["meta"]
    assert m["train_dates"] == 59 and m["train_rows"] == 59 * 9 and m["train_last"] == "2014-11-28"
    try:
        M.fit_quarter(full, "2014-10-01")                  # only 2013 can be validated: fewer than two folds, an error
        raise AssertionError("two folds required")
    except ValueError:
        pass


def test_alpha_tie_takes_larger_and_constant_scores():
    close, dv = make(4)
    spy = close["SPY"]
    r = np.random.default_rng(44)
    for t in close.columns:                                 # each ETF is almost a fixed multiple of SPY: the labels are left with noise of the order of one in a million,
        if t != "SPY":                                      # all three alphas shrink the coefficients to zero and the validation errors are exactly equal
            close[t] = (spy * 0.5 * np.exp(r.normal(0, 1e-7, len(spy)))).where(close[t].notna())
    panel = M.build_features(close, dv)
    fit = M.fit_quarter(panel, "2016-01-04")
    assert fit["meta"]["alpha"] == 0.01 and fit["meta"]["all_zero"]
    assert len(set(fit["meta"]["cv_mse"].values())) == 1    # an exact tie: the larger alpha is taken
    sc = M.score(fit, panel, close.index[close.index < "2016-01-04"][-1])
    assert M.is_constant(sc) and len(sc) == 9
    w = M.rank_budget(sc)
    assert all(abs(v - 1 / 9) < 1e-15 for v in w.values())
    assert M.rank_ic(sc, {t: float(i) for i, t in enumerate(sc)}) is None


def test_rank_budget_and_ic():
    s = dict(zip(OLD9, [0.3, -0.1, 0.2, 0.0, 0.5, 0.1, 0.4, -0.2, 0.25]))
    w = M.rank_budget(s)
    order = sorted(s, key=s.get)
    assert abs(sum(w.values()) - 1) < 1e-12 and w[order[0]] == 0.0 and abs(w[order[-1]] - 2 * 8 / 72) < 1e-15
    assert all(abs(w[t] - 2 * k / 72) < 1e-15 for k, t in enumerate(order))
    tie = dict(s, XLB=0.5)                                  # two tied for first: each gets the weight of rank 8.5
    wt = M.rank_budget(tie)
    assert abs(wt["XLB"] - 2 * 7.5 / 72) < 1e-15 and abs(wt["XLK"] - wt["XLB"]) < 1e-15
    assert M.sector_shares(w)[311] == w["XLK"] and len(M.sector_shares(w)) == 9
    try:
        M.rank_budget({t: 0.0 for t in OLD9[:4]})
        raise AssertionError("needs five sectors")
    except ValueError:
        pass
    lab = {t: v for t, v in s.items()}
    assert abs(M.rank_ic(s, lab) - 1) < 1e-12 and abs(M.rank_ic(s, {t: -v for t, v in s.items()}) + 1) < 1e-12
    a = pd.Series(s).rank()
    b = pd.Series({t: (i * 7) % 9 for i, t in enumerate(OLD9)}, dtype=float)
    assert abs(M.rank_ic(s, b.to_dict()) - a.corr(b.rank())) < 1e-12
    assert M.rank_ic(s, {"XLB": 1.0}) is None


def test_quarter_asof():
    days = pd.bdate_range("2014-12-01", "2015-06-30")
    days = days[days != pd.Timestamp("2015-01-01")]                                  # New Year's Day, market closed
    assert M.quarter_asof(days[days < "2015-01-02"], "2015-01-02") == pd.Timestamp("2015-01-02")   # the quarter opens that day
    assert M.quarter_asof(days[days < "2015-02-02"], "2015-02-02") == pd.Timestamp("2015-01-02")
    assert M.quarter_asof(days[days < "2015-03-02"], "2015-03-02") == pd.Timestamp("2015-01-02")
    assert M.quarter_asof(days[days < "2015-04-01"], "2015-04-01") == pd.Timestamp("2015-04-01")
    assert M.quarter_asof(days[days < "2015-06-01"], "2015-06-01") == pd.Timestamp("2015-04-01")
    # late build (not built on the first day of the month, built two days later): the decision day still counts as the first trading day of the month, and the fit date does not change
    assert M.quarter_asof(days[days < "2015-04-01"], pd.Timestamp("2015-04-01").date()) == pd.Timestamp("2015-04-01")


# ===== Addendum to amendment 5 (2026-12-08): the momentum fallback before 2015, eligibility at the start of 2010, fits continuing after 2020 =====
def test_momentum_fallback():
    close, dv = make(5)
    panel = M.build_features(close, dv)
    days = close.index
    assert M.PREDICT_START == pd.Timestamp("2015-01-01")
    signal = days[days < "2012-03-01"][-1]
    sc = M.momentum_scores(panel, signal)
    i = days.get_loc(signal)
    assert list(sc) == OLD9
    raw = {t: close[t].iloc[i] / close[t].iloc[i - 126] - 1 for t in OLD9}       # the 126-trading-day return itself
    spy = close["SPY"].iloc[i] / close["SPY"].iloc[i - 126] - 1
    assert all(abs(sc[t] - (raw[t] - spy)) < 1e-12 for t in OLD9)
    # subtracting SPY does not change the ranking: weights from the excess return are the same as weights from the return itself
    assert M.rank_budget(sc) == M.rank_budget(raw)
    w = M.rank_budget(sc)
    order = sorted(sc, key=sc.get)
    assert w[order[0]] == 0.0 and abs(w[order[-1]] - 2 / 9) < 1e-15 and abs(sum(w.values()) - 1) < 1e-12
    assert not M.is_constant(sc)
    assert M.momentum_scores(panel, days[100]) == {}                             # none eligible yet
    # only data up to the signal day are used: a panel cut at the signal day gives the same scores
    part = M.build_features(close.loc[:signal], dv.loc[:signal])
    assert M.momentum_scores(part, signal) == sc
    # no fit is possible before 2015 (fewer than two folds), which is why the fallback is needed
    for asof in ("2010-01-04", "2013-01-02", "2014-12-01"):
        try:
            M.fit_quarter(panel, asof)
            raise AssertionError("no model before 2015")
        except ValueError:
            pass


def test_start_of_2010_eligibility():
    """Data start on the first trading day of 2009: the 252 closes are complete exactly on the 252nd trading day. One day short, and nothing is eligible on that day."""
    close, dv = make(6)
    days = close.index
    panel = M.build_features(close, dv)
    assert M.eligible_at(panel, days[250]) == [] and M.eligible_at(panel, days[251]) == OLD9
    short = M.build_features(close.iloc[1:], dv.iloc[1:])                        # first day missing
    assert M.eligible_at(short, days[251]) == [] and M.eligible_at(short, days[252]) == OLD9
    assert M.momentum_scores(short, days[251]) == {}


def test_fits_after_2019():
    """From 2020 the quarterly fits continue: validation years from 2013 to the last full year, training rows from 2010, labels maturing before the fit date."""
    close, dv = make(7, end="2025-07-01", signal=0.6)
    full = M.build_features(close, dv)
    for asof, folds in (("2020-01-02", 7), ("2020-04-01", 7), ("2025-01-02", 12), ("2025-07-01", 12)):
        asof = pd.Timestamp(asof)
        cut = close.index[close.index < asof]
        part = M.build_features(close.loc[cut], dv.loc[cut])
        a = M.fit_quarter(part, asof)
        n, best, coef, icpt, mse = reference_fit(part, asof)
        m = a["meta"]
        assert len(m["folds"]) == folds and [f["year"] for f in m["folds"]] == list(range(2013, asof.year))
        assert m["train_rows"] == n and m["alpha"] == best and np.allclose(a["model"].coef_, coef, atol=1e-12)
        assert m["train_first"] == "2010-01-29" and pd.Timestamp(m["label_end"]) < asof
        assert m["rows_sha256"] == M.fit_quarter(full, asof)["meta"]["rows_sha256"]
        assert set(m["rows_by_ticker"]) == set(M.ETF_SECTOR)                     # XLRE and XLC are in the training rows too
        signal = cut[-1]
        assert len(M.eligible_at(part, signal)) == 11 and len(M.score(a, part, signal)) == 11
        assert abs(sum(M.rank_budget(M.score(a, part, signal)).values()) - 1) < 1e-12
    # a window started on its own whose first rebalance day falls inside a quarter: the fit date is still the first trading day of that quarter
    days = close.index
    assert M.quarter_asof(days[days < "2020-02-03"], "2020-02-03") == days[days >= "2020-01-01"][0]


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn(); print("ok", name)
