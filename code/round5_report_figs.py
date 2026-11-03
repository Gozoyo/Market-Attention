"""Round 5 report charts (docs/17_round5_report.md).

fig12: the total-volatility target as a function of sigma*, from results_round5/r5_eqonly_grid.csv
fig13: final version against version 4.1 and SPY, 2015-01 to 2026-10, month-end QC equity

Usage: python -B round5_report_figs.py RESULTS_ROUND5 RESULTS_ROUND4_1 FIG_DIR"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_charts import plt, BLUE, AQUA, INK, INK2, MUTED, ORANGE  # noqa: E402

RAMP = {1.0: "#86b6ef", 1.2: "#3987e5", 1.3: "#1c5cab", 1.4: "#0d366b"}


def fig_target(res, figs):
    g = pd.read_csv(res / "r5_eqonly_grid.csv")
    spy = json.loads((res / "r5_eqonly_spy.json").read_text())
    fig, (ax, bx, cx) = plt.subplots(1, 3, figsize=(11.0, 3.9))
    x = g[g.period == "IS"]
    for lev, c in RAMP.items():
        d = x[x.lev == lev]
        ax.plot(d.target, d.cagr, color=c, linewidth=1.6, label=f"L = {lev:.1f}")
    ax.axhline(spy["IS"]["cagr"], color=MUTED, linewidth=1)
    ax.axhline(spy["IS"]["cagr"] + 0.02, color=INK2, linewidth=0.8)
    ax.text(0.152, spy["IS"]["cagr"] + 0.0215, "Rule line: SPY + 2 pts", fontsize=8, color=INK2)
    ax.text(0.195, spy["IS"]["cagr"] - 0.008, "SPY", fontsize=8, color=INK2)
    ax.set_title("Training-period CAGR (2015–2019)", loc="left", color=INK, fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    for axis, per, name, c in ((bx, "IS", "Training", BLUE), (bx, "pre", "2009–2014", ORANGE), (cx, "S", "2000–2009", AQUA)):
        y = g[g.period == per]
        for lev, ls in ((1.0, "-"), (1.4, "--")):
            d = y[y.lev == lev]
            axis.plot(d.target, d.mdd, color=c, linewidth=1.6, linestyle=ls, label=f"{name}, L = {lev:.1f}")
        axis.axhline(spy[per]["mdd"], color=c, linewidth=0.8)
    bx.set_title("Max drawdown (thin lines: SPY)", loc="left", color=INK, fontsize=10)
    cx.set_title("Long-bear max drawdown (thin line: SPY)", loc="left", color=INK, fontsize=10)
    bx.legend(frameon=False, fontsize=8, loc="lower right")
    cx.legend(frameon=False, fontsize=8, loc="lower right")
    for a in (ax, bx, cx):
        a.set_xlabel("Total-volatility target σ*")
        a.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
        a.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    fig.tight_layout()
    fig.savefig(figs / "fig12_round5_vol_target.png", dpi=160)
    plt.close(fig)


def fig_final(res, r41, figs):
    m = pd.read_csv(res / "qc_final_monthly.csv", index_col=0)
    v = pd.read_csv(r41 / "qc_monthly_cont.csv", index_col=0)
    m["v41"] = v.v41.reindex(m.index)
    m.index = pd.PeriodIndex(m.index, freq="M").to_timestamp("M")
    nav = (1 + m).cumprod()
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(8.6, 6.0), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
    lab = {"final": "Round 5 final version", "v41": "Version 4.1", "spy": "SPY"}
    for s, c, ls in (("final", BLUE, "-"), ("v41", ORANGE, "-"), ("spy", AQUA, "--")):
        ax.plot(nav.index, nav[s], color=c, linestyle=ls, linewidth=1.5, label=f"{lab[s]} {nav[s].iloc[-1]:.1f}x")
        dd = 1 - nav[s] / np.maximum.accumulate(np.maximum(nav[s], 1.0))
        bx.plot(dd.index, -dd, color=c, linestyle=ls, linewidth=1.2)
    for a in (ax, bx):
        a.axvline(pd.Timestamp("2020-01-01"), color=INK2, linewidth=0.8, linestyle=":")
    ax.text(pd.Timestamp("2020-02-01"), 0.97, "Training ends; run once only after this", transform=ax.get_xaxis_transform(), fontsize=8, color=INK2, va="top")
    ax.set_yscale("log")
    ax.set_yticks([1, 2, 3, 4, 6])
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda t, _: f"{t:g}"))
    ax.yaxis.set_minor_formatter(plt.NullFormatter())
    ax.set_ylabel("NAV (log scale, month-end)")
    ax.set_title("Round 5 final version, QuantConnect backtest (2015-01 to 2026-10, 10 bp per side)", loc="left", color=INK, fontsize=11)
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    bx.set_ylabel("Drawdown (month-end)")
    bx.yaxis.set_major_formatter(plt.FuncFormatter(lambda t, _: f"{t:.0%}"))
    fig.tight_layout()
    fig.savefig(figs / "fig13_round5_final_2015.png", dpi=160)
    plt.close(fig)
    yr = (1 + m).groupby(m.index.year).prod() - 1
    yr.to_csv(res / "final_calendar_years.csv", float_format="%.4f")
    print(yr.round(3).to_string())


def main():
    res, r41, figs = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    fig_target(res, figs)
    fig_final(res, r41, figs)


if __name__ == "__main__":
    main()
