"""Round 4 tables, charts and the traced trades (docs/10_round4_results.md).

Usage: python -B analyze_round4.py RESULTS_ROUND4 DATA_DIR FF3_CSV FIG_DIR"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Market, run  # noqa: E402
from metrics import perf, window  # noqa: E402
from review_round3 import ols_nw  # noqa: E402
from rotation4 import Rotation4  # noqa: E402
from universe import tbill_daily  # noqa: E402

F, B, SPY, QQQ = "R4_frozen", "B_MegaCap10_fixed", "BH_SPY", "BH_QQQ"
WIN = ["IS_2015_2019", "OOS_A_2024H1", "OOS_B_2021", "OOS_C_2026", "stress_covid", "stress_liberation"]
PERIODS = {"IS_2015_2019": ("2015-01-01", "2020-01-01"), "2020_2022": ("2020-01-01", "2023-01-01"),
           "2023_2024": ("2023-01-01", "2025-01-01"), "2025_2026": ("2025-01-01", None), "all_2015_2026": ("2015-01-01", None)}
DIM_NAME = {"n": "Number of holdings", "weight": "Weighting", "buffer": "Rank buffer", "switch": "Per-stock switch", "recheck": "Switch check frequency",
          "dest": "Where switched-off weight goes", "risk": "Risk layer"}
LEVEL_NAME = {"ew": "Equal", "sqrtdv": "Sqrt dollar volume", "dv": "Dollar volume", "ivol": "Inverse vol", "0": "None", "1": "Out of top 2n",
            "M": "Monthly", "2W": "Every 2 weeks", "cash": "Cash", "redistribute": "To live names", "spy": "SPY",
            "('tsmom', 63, 'zero')": "3m > 0", "('tsmom', 126, 'zero')": "6m > 0", "('tsmom', 252, 'zero')": "12m > 0",
            "('tsmom', 126, 'tbill')": "6m > T-bill", "('tsmom', 252, 'tbill')": "12m > T-bill", "('13612w',)": "13612W",
            "('vote',)": "1/3/12m vote", "('sma10m',)": "10m MA", "('hyst', 126, 0.05)": "6m ±5% band",
            "('hyst', 252, 0.05)": "12m ±5% band", "(0.2, False)": "Vol 20%", "(0.15, False)": "Vol 15%",
            "(0.12, False)": "Vol 12%", "(None, True)": "DD limit", "(0.2, True)": "Vol 20% + DD",
            "(0.15, True)": "Vol 15% + DD", "(0.12, True)": "Vol 12% + DD"}


class Traced(Rotation4):
    """Rotation4 that records the list, trailing 12-month return and switch state at each check."""
    def prepare(self, mkt):
        super().prepare(mkt)
        self.log = []

    def _switch(self, t):
        m = super()._switch(t)
        r = self._ret(t, 252, self.lst)
        for i, j in enumerate(self.lst):
            self.log.append((self.mkt.dates[t], self.mkt.tickers[j], i + 1, r[i], m[i], self.b[i]))
        return m


def main(res, data, ff, figs):
    res, figs = Path(res), Path(figs)
    out = res / "tables"
    out.mkdir(exist_ok=True)
    R = pd.read_csv(res / "runs.csv")
    sel = json.loads((res / "selection.json").read_text())
    val = json.loads((res / "validation_IS.json").read_text())

    # 1. Course windows with the course guidelines, 10 bp
    rows = []
    for w in WIN:
        x = R[(R.strategy == F) & (R.window == w)].set_index("cost_bps")
        s = R[(R.strategy == SPY) & (R.window == w) & (R.cost_bps == 10)].iloc[0]
        q = R[(R.strategy == QQQ) & (R.window == w) & (R.cost_bps == 10)].iloc[0]
        b = R[(R.strategy == B) & (R.window == w) & (R.cost_bps == 10)].iloc[0]
        r = x.loc[10]
        rows.append({"window": w, "return_0bp": x.loc[0].total_return, "return_10bp": r.total_return, "return_25bp": x.loc[25].total_return,
                     "spy": s.total_return, "qqq": q.total_return, "roundB": b.total_return, "beats_spy": r.total_return > s.total_return,
                     "sharpe": r.sharpe_excess, "sharpe_ge_1": r.sharpe_excess >= 1, "max_dd": r.max_dd, "dd_lt_10": r.max_dd < 0.10,
                     "underwater_months": r.underwater_months, "uw_lt_4": r.underwater_months < 4, "daily_vol": r.daily_vol,
                     "var95": r.var95_daily, "hit_monthly": r.hit_ratio_monthly, "spy_dd": s.max_dd, "roundB_dd": b.max_dd})
    pd.DataFrame(rows).to_csv(out / "course_windows_vs_guidelines.csv", index=False, float_format="%.4f")
    cols = ["total_return", "cagr", "sharpe_excess", "max_dd", "underwater_months", "daily_vol", "var95_daily",
            "hit_ratio_monthly", "avg_exposure", "trade_days_per_year", "annual_traded_x_nav", "hold_days_median"]
    R[R.window == "continuous_2015"].set_index(["strategy", "cost_bps"])[cols].to_csv(out / "continuous_2015.csv", float_format="%.4f")
    R[R.window == "appendix_2000_2014"].set_index("strategy")[cols].to_csv(out / "appendix_2000_2014.csv", float_format="%.4f")
    for col in ("total_return", "sharpe_excess", "max_dd", "underwater_months"):
        R[(R.cost_bps == 10) & R.window.isin(WIN)].pivot_table(index="strategy", columns="window", values=col)[WIN].to_csv(
            out / f"course_{col}_all.csv", float_format="%.4f")

    # 2. Alpha vs SPY / QQQ by period
    m = Market(data)
    rfa = pd.Series(tbill_daily(m, ff), index=m.dates)
    rets = pd.read_csv(res / "daily_net_returns.csv.gz", index_col=0, parse_dates=True)
    C = pd.DataFrame({k: rets[f"{k}@10bp@continuous_2015"] for k in (F, B, SPY, QQQ)}).dropna().iloc[1:]
    rows = []
    for pn, (a, b_) in PERIODS.items():
        w = window(C, a, b_)
        f = rfa.reindex(w.index).to_numpy()
        for s in (F, B):
            row = {"period": pn, "strategy": s, "cagr": perf(w[s])["cagr"], "max_dd": perf(w[s])["max_dd"]}
            ex = w[s].to_numpy() - f
            row["sharpe_excess"] = ex.mean() / ex.std(ddof=1) * np.sqrt(252)
            for bn in (SPY, QQQ):
                coef, t = ols_nw(ex, w[bn].to_numpy() - f)
                row[f"alpha_{bn[3:].lower()}"], row[f"t_{bn[3:].lower()}"], row[f"beta_{bn[3:].lower()}"] = coef[0] * 252, t[0], coef[1]
            rows.append(row)
    pd.DataFrame(rows).to_csv(out / "alpha_by_period.csv", index=False, float_format="%.4f")
    yr = pd.DataFrame({s: (1 + C[s]).groupby(C.index.year).prod() - 1 for s in C})
    yr.to_csv(out / "calendar_years_10bp.csv", float_format="%.4f")

    # 3. Traced decisions on the continuous path (for the trade story)
    chosen = sel["chosen"]
    tr = Traced("trace", tbill_daily(m, ff), n=chosen["n"], weight=chosen["weight"], buffer=chosen["n"] if chosen["buffer"] else 0,
                switch=tuple(chosen["switch"]), recheck=chosen["recheck"], dest=chosen["dest"], vt=chosen["risk"][0], dd=chosen["risk"][1])
    rr = run(tr, m, "2015-01-02", cost_bps=10, cash_rate=tbill_daily(m, ff))
    assert np.allclose(rr.daily.ret.to_numpy()[1:], rets[f"{F}@10bp@continuous_2015"].dropna().to_numpy()[1:])
    log = pd.DataFrame(tr.log, columns=["date", "ticker", "dv_rank", "ret_252d", "switch_on", "base_weight"])
    log.to_csv(out / "R4_decision_log.csv.gz", index=False, float_format="%.5f")
    expo = rr.daily.exposure
    expo.to_csv(out / "R4_daily_exposure.csv.gz", float_format="%.4f")

    # 4. Charts
    from make_charts import plt, BLUE, ORANGE, AQUA, VIOLET, INK, INK2
    lab = {F: "Round 4 frozen version", B: "Round 3 B (corrected)", QQQ: "QQQ", SPY: "SPY"}
    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    ends = []
    for s, c, ls in ((F, BLUE, "-"), (B, ORANGE, "-"), (QQQ, VIOLET, "--"), (SPY, AQUA, "--")):
        nav = (1 + C[s]).cumprod()
        ax.plot(nav.index, nav.values, color=c, linestyle=ls, linewidth=1.5, label=lab[s])
        ends.append([np.log(nav.iloc[-1]), f"{lab[s]} {nav.iloc[-1]:.1f}x", nav.index[-1]])
    ends.sort()
    for k in range(1, len(ends)):
        ends[k][0] = max(ends[k][0], ends[k - 1][0] + 0.09)
    for y, text, x in ends:
        ax.annotate(text, (x, np.exp(y)), xytext=(4, 0), textcoords="offset points", fontsize=8, color=INK2, va="center")
    ax.axvline(pd.Timestamp("2020-01-01"), color=INK2, linewidth=0.8, linestyle=":")
    ax.text(pd.Timestamp("2020-02-01"), 0.97, "Training ends; run once only after this", transform=ax.get_xaxis_transform(), fontsize=8, color=INK2, va="top")
    ax.set_yscale("log")
    ax.set_ylabel("NAV (log scale, after 10 bp one-way)")
    ax.set_title("Round 4: parameters chosen on 2015–2019 only, run unchanged from 2020", loc="left", color=INK, fontsize=11)
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    ax.margins(x=0.16)
    fig.tight_layout()
    fig.savefig(figs / "fig8_round4_2015.png", dpi=160)
    plt.close(fig)

    me = pd.read_csv(res / "main_effects_IS.csv")
    win = {d: str(sel["chosen"][d]) if d not in ("switch", "risk") else str(tuple(sel["chosen"][d])) for d in DIM_NAME}
    win["risk"] = str(tuple(sel["chosen"]["risk"]))
    fig, axes = plt.subplots(2, 4, figsize=(12, 6.2))
    for ax, d in zip(axes.flat, DIM_NAME):
        x = me[me.dim == d].reset_index(drop=True)
        names = [LEVEL_NAME.get(str(v), str(v)) for v in x.level]
        y = np.arange(len(x))
        chosen_lv = win[d] if d != "buffer" else str(int(sel["chosen"]["buffer"]))
        colors = [BLUE if str(v) == chosen_lv else "#9aa3ae" for v in x.level]
        lo_h = np.minimum(x.mean_sharpe_h1, x.mean_sharpe_h2)
        hi_h = np.maximum(x.mean_sharpe_h1, x.mean_sharpe_h2)
        ax.hlines(y, lo_h, hi_h, color="#d5d9df", linewidth=4, zorder=1)
        ax.scatter(x.mean_sharpe_h1, y, marker="|", color=INK2, s=60, zorder=2, label="First half")
        ax.scatter(x.mean_sharpe_h2, y, marker="x", color=INK2, s=18, zorder=2, label="Second half")
        ax.scatter(x.mean_sharpe, y, color=colors, s=70, zorder=3, edgecolor="white", linewidth=1.5)
        ax.set_yticks(y)
        ax.set_yticklabels(names, fontsize=7.5)
        lo = min(x.mean_sharpe.min(), x.mean_sharpe_h1.min(), x.mean_sharpe_h2.min())
        hi = max(x.mean_sharpe.max(), x.mean_sharpe_h1.max(), x.mean_sharpe_h2.max())
        ax.set_xlim(lo - 0.05, hi + 0.05)
        ax.set_ylim(len(x) - 0.4, -0.6)
        ax.set_title(DIM_NAME[d], loc="left", fontsize=9.5, color=INK)
        ax.tick_params(axis="x", labelsize=7)
    axes.flat[-1].axis("off")
    axes.flat[0].legend(frameon=False, fontsize=7, loc="lower right")
    fig.suptitle("Training period (2015–2019): mean Sharpe of each option, all else equal. Blue dot: chosen. Tick and cross: first and second half", x=0.01, ha="left", fontsize=11, color=INK)
    fig.tight_layout()
    fig.savefig(figs / "fig9_round4_why_each_choice.png", dpi=160)
    plt.close(fig)

    A = pd.DataFrame({k: rets[f"{k}@10bp@appendix_2000_2014"] for k in (F, B, SPY, QQQ) if f"{k}@10bp@appendix_2000_2014" in rets}).dropna(how="all")
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    for s, c, ls in ((F, BLUE, "-"), (B, ORANGE, "-"), (QQQ, VIOLET, "--"), (SPY, AQUA, "--")):
        if s in A:
            nav = (1 + A[s].fillna(0)).cumprod()
            ax.plot(nav.index, nav.values, color=c, linestyle=ls, linewidth=1.4, label=f"{lab[s]} {nav.iloc[-1]:.2f}x")
    ax.set_yscale("log")
    ax.set_ylabel("NAV (log scale)")
    ax.set_title("The same parameters on 2000–2014 (not used for selection)", loc="left", color=INK, fontsize=11)
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    fig.tight_layout()
    fig.savefig(figs / "fig10_round4_2000_2014.png", dpi=160)
    plt.close(fig)

    pd.set_option("display.width", 220)
    print(pd.read_csv(out / "course_windows_vs_guidelines.csv").round(3).to_string())
    print(pd.read_csv(out / "alpha_by_period.csv").round(3).to_string())
    print(yr.round(3).to_string())
    print("validation:", json.dumps({k: val[k] for k in ("halves", "cscv", "effective_n", "spa_vs_spy", "chosen_vs_spy_IS")}, default=float)[:1500])


if __name__ == "__main__":
    main(*sys.argv[1:5])
