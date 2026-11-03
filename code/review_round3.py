"""Round-3 review (docs/08_round3_review_and_upgrade_plan.md). Four questions, all answered from the frozen round-3 runs
plus the price panel; nothing here is tuned.

1. Is B still working in 2025-2026? Sub-period alpha vs SPY and QQQ (Newey-West t), a dummy test for
   an alpha change, rolling 12-month alpha.
2. Is the mega-cap premium itself fading? Next-month return of the top-10-by-dollar-volume basket vs
   SPY and vs the equal-weight S&P 500, by year, and which names drove 2025-2026.
3. How accurate is the 126-day switch? Next-month return of switched-off names, by year.
4. Why did the v1 50-day exit whipsaw, and how much did the training-period search cost?
   Re-buy prices after v1 exits; deflated Sharpe ratio over the trial ledger.

Usage: python -B review_round3.py RESULTS_ROUND3_DIR DATA_DIR FF3_CSV OUT_DIR FIG_DIR"""
import sys
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Market  # noqa: E402
from megamomentum import dollar_volume_63  # noqa: E402
from metrics import perf, window  # noqa: E402
from strategies import Panel, load_ff3  # noqa: E402

A, B, SPY, QQQ = "A_MegaCap10_EW_M", "B_MegaCap10_Mom126_M", "BH_SPY", "BH_QQQ"
V1 = "MEGA_pool50_k10_L126_2W"
PERIODS = {"IS_2015_2019": ("2015-01-01", "2020-01-01"), "2020_2022": ("2020-01-01", "2023-01-01"),
           "2023_2024": ("2023-01-01", "2025-01-01"), "2025_2026": ("2025-01-01", None),
           "all_2015_2026": ("2015-01-01", None)}
N01 = NormalDist()

# Every configuration run on the 2015-2019 training period in round 3 (Sharpe at 10bp, rf = 0).
# The 16 grid rows come from grid_training.csv; the rest were printed by throwaway scripts on
# 2026-11-01 and are copied here from the research log. "dup" rows repeat an earlier config.
EXPLORATION = [
    ("pre", "Rough calc top 10 equal weight (no costs; also viewed 2020-2026)", 1.16, "dup"),
    ("pre", "Rough calc top 20 equal weight (no costs; also viewed 2020-2026)", 1.07, "dup"),
    ("pre", "Rough calc top 20 and only if 6-month return>0 (no costs; also viewed 2020-2026)", 0.92, ""),
    ("diag", "Top 10 by dollar volume equal weight monthly (=A)", 1.16, ""),
    ("diag", "Top 20 by dollar volume equal weight monthly", 1.05, ""),
    ("diag", "v1 without sector ranking", 0.74, ""),
    ("v2", "v2 base: top-20 pool; buy 10 by momentum; hold buffer 15/30; monthly; SPY switch", 0.80, ""),
    ("v2", "v2 without SPY switch", 0.94, ""),
    ("v2", "v2 buys without requiring momentum>0", 0.79, ""),
    ("v2", "v2 plus sector survival filter", 0.80, ""),
    ("v2", "v2 holdings not reset to equal weight", 0.80, ""),
    ("v2", "v2 two-week check", 0.76, ""),
    ("v2", "v2 12-month momentum", 0.81, ""),
    ("v2", "v2 12-month momentum skipping 1 month; no SPY switch", 0.93, ""),
    ("v2", "v2 pool 30", 0.72, ""),
    ("v2", "v2 pool 30; hold pool 45", 0.67, ""),
    ("v2", "v2 buy 8; hold buffer 12", 0.89, ""),
    ("v2", "v2 pool 15; buy 8; buffer 12/25", 0.94, ""),
    ("topdv", "Top 10 (=A; duplicate)", 1.16, "dup"),
    ("topdv", "Top 10 with hold buffer to top 15", 1.06, ""),
    ("topdv", "Top 8", 1.19, ""),
    ("topdv", "Top 15", 1.04, ""),
    ("topdv", "Top 15 with hold buffer to top 22", 1.03, ""),
    ("topdv", "Top 10 + per-stock 252-day return>0 switch", 0.95, ""),
    ("topdv", "Top 10 + per-stock 126-day return>0 switch (=B)", 1.05, ""),
    ("topdv", "Top 10 + per-stock 200-day MA switch", 0.91, ""),
    ("topdv", "Top 10 + per-stock 200-day MA switch + buffer 15", 0.89, ""),
    ("topdv", "Top 10 + SPY 200-day half-position switch", 1.04, ""),
    ("topdv", "Top 10 + sector 10-month MA switch (=C)", 1.07, ""),
    ("topdv", "Top 10 weighted by sqrt dollar volume", 1.16, ""),
    ("topdv", "Top 10 two-week check; buffer 15", 1.06, ""),
]


def ols_nw(y, X, lags=5):
    """OLS with an intercept and Newey-West (Bartlett) standard errors. Returns (coef, t)."""
    X = np.column_stack([np.ones(len(y)), X])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    u = X * (y - X @ b)[:, None]
    S = u.T @ u
    for lag in range(1, lags + 1):
        G = u[lag:].T @ u[:-lag]
        S += (1 - lag / (lags + 1)) * (G + G.T)
    Q = np.linalg.inv(X.T @ X)
    return b, b / np.sqrt(np.diag(Q @ S @ Q))


def daily_rf(ff, idx):
    rf = load_ff3(ff)["RF"] / 100
    per = idx.to_period("M")
    days = pd.Series(1, index=idx).groupby(per).transform("count")
    monthly = pd.Series(rf.reindex(per).to_numpy(), index=idx).ffill()   # last FF month carried forward
    return monthly / days


def period_table(R, rf):
    rows = []
    for pname, (a, b) in PERIODS.items():
        w = window(R, a, b).dropna()
        f = rf.reindex(w.index)
        for s in (A, B, QQQ, SPY):
            p = perf(w[s])
            ex = (w[s] - f).to_numpy()
            row = {"period": pname, "strategy": s, "cagr": p["cagr"], "sharpe_excess": ex.mean() / ex.std(ddof=1) * np.sqrt(252),
                   "max_dd": p["max_dd"]}
            for bn in (SPY, QQQ):
                if s == bn:
                    continue
                coef, t = ols_nw(ex, (w[bn] - f).to_numpy())
                active = w[s] - w[bn]
                mo = (1 + w[[s, bn]]).resample("ME").prod() - 1
                tag = bn[3:].lower()
                row |= {f"alpha_{tag}": coef[0] * 252, f"t_alpha_{tag}": t[0], f"beta_{tag}": coef[1],
                        f"ir_{tag}": active.mean() / active.std(ddof=1) * np.sqrt(252),
                        f"te_{tag}": active.std(ddof=1) * np.sqrt(252),
                        f"month_hit_{tag}": (mo[s] > mo[bn]).mean()}
            rows.append(row)
    return pd.DataFrame(rows)


def break_tests(R, rf):
    """Daily excess return on benchmark excess return, with a dummy that shifts alpha and beta after
    the break date. The dummy's coefficient is the change in alpha; its t-stat says whether that
    change is distinguishable from noise."""
    w = window(R, "2015-01-01", None).dropna()
    f = rf.reindex(w.index)
    rows = []
    for s in (A, B):
        for bn in (SPY, QQQ):
            for brk in ("2020-01-01", "2023-01-01", "2025-01-01"):
                y = (w[s] - f).to_numpy()
                x = (w[bn] - f).to_numpy()
                d = (w.index >= pd.Timestamp(brk)).astype(float)
                coef, t = ols_nw(y, np.column_stack([x, d, d * x]))
                rows.append({"strategy": s, "benchmark": bn, "break": brk, "alpha_before": coef[0] * 252,
                             "alpha_after": (coef[0] + coef[2]) * 252, "alpha_change": coef[2] * 252,
                             "t_change": t[2], "beta_before": coef[1], "beta_after": coef[1] + coef[3]})
    return pd.DataFrame(rows)


def rolling_alpha(R, rf, n=252):
    w = window(R, "2015-01-01", None).dropna()
    f = rf.reindex(w.index)
    out = {}
    for s in (A, B):
        for bn in (SPY, QQQ):
            y, x = w[s] - f, w[bn] - f
            beta = y.rolling(n).cov(x) / x.rolling(n).var()
            out[f"{s}|{bn}"] = (y.rolling(n).mean() - beta * x.rolling(n).mean()) * 252
    return pd.DataFrame(out)


def monthly_book(m):
    """Rebuild A/B's monthly top-10 lists from the panel and attach each name's return over the
    holding month (fill at the close after the signal, held to the close after the next signal)."""
    pn = Panel.of(m)
    dv = dollar_volume_63(pn)
    P, T = pn.P, m.T
    me = np.flatnonzero(m.month_end)
    me = me[(m.dates[me] >= pd.Timestamp("2014-12-31")) & (me < T - 1)]
    rows, mkt_rows = [], []
    for i, t in enumerate(me):
        f1 = t + 1
        f2 = me[i + 1] + 1 if i + 1 < len(me) else T - 1
        el = pn.eligible(t, 252)
        top = np.argsort(-np.where(el, dv[t], -np.inf), kind="stable")[:10]
        with np.errstate(invalid="ignore", divide="ignore"):
            fwd = P[f2] / P[f1] - 1
            mom = P[t, top] / P[t - 126, top] - 1
        univ = fwd[el & np.isfinite(fwd)]
        mkt_rows.append({"signal": m.dates[t], "start": m.dates[f1], "end": m.dates[f2], "spy": fwd[pn.spy],
                         "ew_sp500": univ.mean(), "top10": np.nanmean(fwd[top])})
        for rank, j in enumerate(top):
            rows.append({"signal": m.dates[t], "start": m.dates[f1], "rank": rank + 1, "ticker": m.tickers[j],
                         "mom126": mom[rank], "on": bool(mom[rank] > 0), "fwd": fwd[j], "spy": fwd[pn.spy]})
    return pd.DataFrame(rows), pd.DataFrame(mkt_rows)


def premium_by_year(mk, book):
    mk = mk.assign(year=mk.start.dt.year, vs_spy=mk.top10 - mk.spy, vs_ew=mk.top10 - mk.ew_sp500)
    book = book.assign(year=book.start.dt.year, beat=book.fwd > book.spy)
    g = mk.groupby("year")
    out = pd.DataFrame({
        "months": g.size(),
        "top10_minus_spy_mean": g.vs_spy.mean(),
        "top10_minus_spy_t": g.vs_spy.mean() / (g.vs_spy.std(ddof=1) / np.sqrt(g.size())),
        "months_top10_beat_spy": g.vs_spy.apply(lambda x: (x > 0).mean()),
        "top10_minus_ew_mean": g.vs_ew.mean(),
        "name_hit_vs_spy": book.groupby("year").beat.mean(),
    })
    return out


def switch_by_year(book, rf):
    rfm = rf.groupby(rf.index.to_period("M")).sum()
    b = book.assign(year=book.start.dt.year,
                    rf_m=book.start.dt.to_period("M").map(rfm).astype(float))
    off = b[~b.on]
    g = off.groupby("year")
    out = pd.DataFrame({
        "name_months": b.groupby("year").size(),
        "off_name_months": g.size(),
        "off_right_share": g[["fwd", "rf_m"]].apply(lambda x: (x.fwd < x.rf_m).mean()),
        "off_fwd_mean": g.fwd.mean(),
        "on_fwd_mean": b[b.on].groupby("year").fwd.mean(),
        "switch_contrib_sum": -g.fwd.sum() / 10,          # cash earns 0 in the engine, as in B
    }).fillna({"off_name_months": 0})
    return out


def attribution(book, years=(2025, 2026)):
    b = book.assign(year=book.start.dt.year)
    rows = []
    for y in years:
        x = b[b.year == y]
        a_c = x.groupby("ticker").fwd.sum() / 10
        b_c = x[x.on].groupby("ticker").fwd.sum() / 10
        months_on = x.groupby("ticker").on.sum()
        months_in = x.groupby("ticker").size()
        df = pd.DataFrame({"year": y, "months_in_top10": months_in, "months_on": months_on,
                           "contrib_A": a_c, "contrib_B": b_c}).fillna(0).sort_values("contrib_A", ascending=False)
        rows.append(df.reset_index())
    return pd.concat(rows, ignore_index=True)


def whipsaw(fills, m, start="2015-01-01", end="2020-01-01"):
    """For every exit (kind close), find the next entry (kind open) of the same name and compare prices."""
    f = fills[(fills.date >= start) & (fills.date < end)].sort_values("date")
    P = m.close_ffill
    pos = {d: i for i, d in enumerate(m.dates)}
    rows = []
    for tk, g in f.groupby("ticker"):
        g = g.reset_index(drop=True)
        j = m.idx(tk)
        for i, r in g.iterrows():
            if r.kind != "close":
                continue
            nxt = g[(g.index > i) & (g.kind == "open")]
            if nxt.empty:
                continue
            o = nxt.iloc[0]
            ts, to = pos[r.date], pos[o.date]
            rows.append({"ticker": tk, "exit": r.date, "reentry": o.date, "days_out": to - ts,
                         "reentry_vs_exit": P[to, j] / P[ts, j] - 1})
    return pd.DataFrame(rows)


def spell_lengths(fills, m, start="2015-01-01", end="2020-01-01"):
    f = fills[(fills.date >= start) & (fills.date < end)].sort_values("date")
    pos = {d: i for i, d in enumerate(m.dates)}
    out = []
    for tk, g in f.groupby("ticker"):
        t_open = None
        for r in g.itertuples():
            if r.kind == "open":
                t_open = pos[r.date]
            elif r.kind == "close" and t_open is not None:
                out.append(pos[r.date] - t_open)
                t_open = None
    return np.array(out)


def deflated_sharpe(ret, trial_sharpes_ann, n_trials):
    """Bailey & Lopez de Prado (2014). Sharpe ratios in daily units inside the formula."""
    r = ret.to_numpy()
    sr = r.mean() / r.std(ddof=1)
    T = len(r)
    g3 = pd.Series(r).skew()
    g4 = pd.Series(r).kurt() + 3
    v = np.var(np.asarray(trial_sharpes_ann) / np.sqrt(252), ddof=1)
    gamma = 0.5772156649
    sr0 = np.sqrt(v) * ((1 - gamma) * N01.inv_cdf(1 - 1 / n_trials) + gamma * N01.inv_cdf(1 - 1 / (n_trials * np.e)))
    den = np.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2)
    return {"sharpe_ann": sr * np.sqrt(252), "n_trials": n_trials, "sr0_ann": sr0 * np.sqrt(252),
            "psr_vs_0": N01.cdf(sr * np.sqrt(T - 1) / den), "dsr": N01.cdf((sr - sr0) * np.sqrt(T - 1) / den),
            "skew": g3, "kurt": g4, "days": T}


def chart(roll, fig_dir):
    from make_charts import plt, BLUE, ORANGE, INK, INK2
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for ax, bn, title in zip(axes, (SPY, QQQ), ("vs SPY", "vs QQQ")):
        for s, c, lab in ((B, BLUE, "B mega-cap + switch"), (A, ORANGE, "A mega-cap rotation")):
            x = roll[f"{s}|{bn}"].dropna()
            ax.plot(x.index, x.values * 100, color=c, linewidth=1.4, label=lab)
        ax.axhline(0, color=INK2, linewidth=0.8)
        ax.axvline(pd.Timestamp("2020-01-01"), color=INK2, linewidth=0.8, linestyle=":")
        ax.axvline(pd.Timestamp("2025-01-01"), color=INK2, linewidth=0.8, linestyle=":")
        ax.text(pd.Timestamp("2020-02-01"), 0.97, "Training ends", transform=ax.get_xaxis_transform(), fontsize=8, color=INK2, va="top")
        ax.text(pd.Timestamp("2025-02-01"), 0.97, "From 2025", transform=ax.get_xaxis_transform(), fontsize=8, color=INK2, va="top")
        ax.set_title(title, loc="left", color=INK, fontsize=10)
    axes[0].set_ylabel("Annualized alpha over the past 12 months (%)")
    axes[0].legend(frameon=False, loc="lower left", fontsize=8)
    fig.suptitle("Rolling 12-month alpha (10 bp one-way, regression on returns net of the T-bill rate)", x=0.01, ha="left", color=INK, fontsize=11)
    fig.tight_layout()
    fig.savefig(Path(fig_dir) / "fig7_rolling_alpha.png", dpi=160)
    plt.close(fig)


def main(res, data, ff, out, fig_dir):
    res, out = Path(res), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rets = pd.read_csv(res / "daily_net_returns.csv.gz", index_col=0, parse_dates=True)
    R = pd.DataFrame({s: rets[f"{s}@10bp@continuous_2015"] for s in (A, B, QQQ, SPY)}).dropna()
    rf = daily_rf(ff, R.index)

    pt = period_table(R, rf)
    pt.to_csv(out / "period_alpha.csv", index=False, float_format="%.4f")
    bt = break_tests(R, rf)
    bt.to_csv(out / "alpha_break_tests.csv", index=False, float_format="%.4f")
    roll = rolling_alpha(R, rf)
    roll.to_csv(out / "rolling_alpha_252d.csv.gz", float_format="%.5f")
    chart(roll, fig_dir)

    m = Market(data)
    book, mk = monthly_book(m)
    book.to_csv(out / "monthly_top10_book.csv", index=False, float_format="%.5f")
    prem = premium_by_year(mk, book)
    prem.to_csv(out / "megacap_premium_by_year.csv", float_format="%.4f")
    sw = switch_by_year(book, rf)
    sw.to_csv(out / "switch_accuracy_by_year.csv", float_format="%.4f")
    att = attribution(book)
    att.to_csv(out / "attribution_2025_2026.csv", index=False, float_format="%.4f")
    expo = pd.read_csv(res / "daily_exposure.csv.gz", index_col=0, parse_dates=True)[f"{B}@10bp@continuous_2015"]
    expo.loc["2024-07-01":].resample("ME").mean().to_csv(out / "B_monthly_exposure_2024H2_on.csv", float_format="%.3f")

    fv1 = pd.read_csv(res / "fills" / f"{V1}_continuous_2015_10bps.csv.gz", parse_dates=["date"])
    fb = pd.read_csv(res / "fills" / f"{B}_continuous_2015_10bps.csv.gz", parse_dates=["date"])
    ws = []
    for name, f in (("v1_50day_exit", fv1), ("B_mom126_switch", fb)):
        w = whipsaw(f, m)
        sp = spell_lengths(f, m)
        w.to_csv(out / f"reentries_{name}_IS.csv", index=False, float_format="%.4f")
        q = w[w.days_out <= 63]
        ws.append({"design": name, "closed_spells": len(sp), "spell_median_days": np.median(sp),
                   "spells_under_21d": (sp < 21).mean(), "reentries_within_63d": len(q),
                   "reentry_vs_exit_median": q.reentry_vs_exit.median(), "reentry_higher_share": (q.reentry_vs_exit > 0).mean(),
                   "reentry_vs_exit_mean": q.reentry_vs_exit.mean()})
    pd.DataFrame(ws).to_csv(out / "whipsaw_IS.csv", index=False, float_format="%.4f")

    grid = pd.read_csv(res / "grid_training.csv")
    led = pd.concat([pd.DataFrame({"batch": "grid", "config": grid.strategy, "sharpe_IS_10bp": grid.sharpe, "dup": ""}),
                     pd.DataFrame(EXPLORATION, columns=["batch", "config", "sharpe_IS_10bp", "dup"])], ignore_index=True)
    led.to_csv(out / "trial_ledger_IS.csv", index=False, float_format="%.3f")
    uniq = led[led.dup != "dup"].sharpe_IS_10bp
    isr = window(R, "2015-01-01", "2020-01-01")
    ds = []
    for s in (A, B):
        for n in (len(uniq), len(uniq) + 30):        # +30: round 1-2 configs also seen on these years
            ds.append({"strategy": s} | deflated_sharpe(isr[s].iloc[1:], uniq, n))
    pd.DataFrame(ds).to_csv(out / "deflated_sharpe_IS.csv", index=False, float_format="%.4f")

    pd.set_option("display.width", 220)
    print(pt.round(3).to_string())
    print(bt.round(3).to_string())
    print(prem.round(3).to_string())
    print(sw.round(3).to_string())
    print(att.groupby("year").head(8).round(3).to_string())
    print(pd.DataFrame(ws).round(3).to_string())
    print(pd.DataFrame(ds).round(3).to_string())
    print("unique IS trials:", len(uniq), "sharpe sd:", round(uniq.std(), 3))


if __name__ == "__main__":
    main(*sys.argv[1:6])
