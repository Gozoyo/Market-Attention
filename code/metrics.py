"""Performance, risk and turnover statistics computed from engine.Result records."""
import numpy as np
import pandas as pd

# Course windows (2026-11-01 evaluation sheet) plus longer regimes. End dates are exclusive;
# the data ends 2026-10-29, so window C is truncated there.
WINDOWS = {
    "full_1998": ("1998-01-01", None),
    "since_2005": ("2005-01-01", None),     # first full year in which every ETF strategy can trade
    "since_2015": ("2015-01-01", None),
    "IS_2015_2019": ("2015-01-01", "2020-01-01"),
    "OOS_A_2024H1": ("2024-01-01", "2024-07-01"),
    "OOS_B_2021": ("2021-03-01", "2021-10-01"),
    "OOS_C_2026": ("2026-05-01", None),
    "stress_covid": ("2020-02-01", "2020-08-01"),
    "stress_liberation": ("2025-04-01", "2025-06-01"),
    "dotcom_2000_2002": ("2000-03-24", "2002-10-10"),
    "gfc_2007_2009": ("2007-10-09", "2009-03-10"),
    "bear_2022": ("2022-01-03", "2022-10-13"),
    "post_2009": ("2009-03-10", None),
}


def window(ret, start, end):
    r = ret[ret.index >= pd.Timestamp(start)]
    return r if end is None else r[r.index < pd.Timestamp(end)]


def drawdown_stats(ret):
    nav = np.r_[1.0, (1 + ret).cumprod().to_numpy()]
    peak = np.maximum.accumulate(nav)
    dd = 1 - nav / peak
    under = dd > 1e-12
    longest = run = 0
    for u in under:
        run = run + 1 if u else 0
        longest = max(longest, run)
    return dd.max(), longest


def perf(ret, exposure=None, bench=None):
    n = len(ret)
    if n < 2:
        return {}
    total = (1 + ret).prod() - 1
    years = n / 252
    vol = ret.std(ddof=1) * np.sqrt(252)
    mdd, under = drawdown_stats(ret)
    monthly = (1 + ret).resample("ME").prod() - 1
    out = {
        "total_return": total,
        "cagr": (1 + total) ** (1 / years) - 1 if total > -1 else -1.0,
        "ann_vol": vol,
        "sharpe": ret.mean() / ret.std(ddof=1) * np.sqrt(252) if ret.std() > 0 else np.nan,
        "max_dd": mdd,
        "longest_underwater_days": under,
        "daily_vol": ret.std(ddof=1),
        "var95_daily": -np.quantile(ret, 0.05),
        "worst_day": ret.min(),
        "hit_ratio_monthly": (monthly > 0).mean(),
        "days": n,
    }
    if exposure is not None:
        out["avg_exposure"] = exposure.loc[ret.index].mean()
    if bench is not None:
        b = bench.loc[ret.index]
        cov = np.cov(ret, b)
        out["beta_spy"] = cov[0, 1] / cov[1, 1]
    return out


def turnover(res, start=None, end=None):
    """Trading-activity numbers the user asked for, over [start, end)."""
    d = res.daily
    f = res.fills
    if start is not None:
        d = d[d.index >= pd.Timestamp(start)]
        f = f[f.date >= pd.Timestamp(start)]
    if end is not None:
        d = d[d.index < pd.Timestamp(end)]
        f = f[f.date < pd.Timestamp(end)]
    years = len(d) / 252
    nav_prev = res.daily.nav.shift(1).reindex(d.index).fillna(d.nav.iloc[0])
    traded = (d.buy + d.sell) / nav_prev
    trade_days = d.index[(d.buy + d.sell) > 0]
    # Exclude the initial build-up day, which is not a "rebalance".
    first = res.daily.index[(res.daily.buy > 0)].min()
    reb_days = [x for x in trade_days if x != first]
    # "Replaced" = value of positions closed out that day / NAV (names swapped out);
    # resize trades that only re-equalise weights are reported separately.
    exits = f[f.kind == "close"].groupby("date").value.sum().reindex(reb_days).fillna(0)
    resize = f[f.kind == "resize"].groupby("date").value.sum().reindex(reb_days).fillna(0)
    navp = nav_prev.reindex(reb_days)
    replaced = exits / navp
    resized = resize / navp
    n_exits = f[f.kind == "close"].groupby("date").size().reindex(reb_days).fillna(0)
    held_before = d.n_hold.shift(1).reindex(reb_days)
    out = {
        "trade_days_per_year": len(trade_days) / years if years else np.nan,
        "fills_per_year": len(f) / years if years else np.nan,
        "annual_traded_x_nav": traded.sum() / years if years else np.nan,
        "replaced_value_per_trade_day_median": replaced.median() if len(replaced) else np.nan,
        "replaced_value_per_trade_day_mean": replaced.mean() if len(replaced) else np.nan,
        "replaced_value_per_trade_day_p90": replaced.quantile(0.9) if len(replaced) else np.nan,
        "replaced_names_share_mean": (n_exits / held_before.replace(0, np.nan)).mean() if len(reb_days) else np.nan,
        "resize_value_per_trade_day_mean": resized.mean() if len(resized) else np.nan,
        "avg_holdings": d.n_hold.mean(),
    }
    out.update(holding_periods(res, d.index))
    return out


def holding_periods(res, idx):
    """Median/mean length (trading days) of position spells; open spells end at the window end."""
    f = res.fills[res.fills.kind.isin(["open", "close"])].sort_values("date", kind="stable")
    dates = res.daily.index
    pos = {d: i for i, d in enumerate(dates)}
    lengths, opened = [], {}
    for r in f.itertuples():
        if r.kind == "open":
            opened[r.ticker] = pos[r.date]
        elif r.ticker in opened:
            lengths.append(pos[r.date] - opened.pop(r.ticker))
    completed = np.array(lengths)
    censored = np.array([len(dates) - 1 - s for s in opened.values()])
    allspells = np.r_[completed, censored]
    lo, hi = pos.get(idx[0], 0), pos.get(idx[-1], len(dates) - 1)
    return {
        "hold_days_median": float(np.median(completed)) if len(completed) else np.nan,
        "hold_days_mean": float(completed.mean()) if len(completed) else np.nan,
        "hold_days_p75": float(np.quantile(completed, 0.75)) if len(completed) else np.nan,
        "spells_completed": int(len(completed)),
        "spells_open_at_end": int(len(censored)),
        "hold_days_median_incl_open": float(np.median(allspells)) if len(allspells) else np.nan,
    }


def summarize(res, bench_ret):
    rows = []
    for w, (a, b) in WINDOWS.items():
        r = window(res.daily.ret, a, b)
        if len(r) < 20:
            continue
        row = {"strategy": res.name, "cost_bps": res.cost_bps, "window": w,
               "start": r.index[0].date(), "end": r.index[-1].date()}
        row.update(perf(r, res.daily.exposure, bench_ret))
        rows.append(row)
    return pd.DataFrame(rows)
