"""Static figures for the write-up. Usage: python -B make_charts.py RESULTS_DIR INNOVATION_DIR OUT_DIR"""
import sys
from pathlib import Path

import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

# Palette, light mode.
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
VIOLET, MAGENTA = "#6250d6", "#e87ba4"
INK, INK2, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#8a8984", "#e6e5e0", "#fcfcfb"
plt.rcParams.update({
    "font.family": ["DejaVu Sans"], "axes.unicode_minus": False,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "axes.edgecolor": GRID,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
    "font.size": 10,
})

SHORT = {
    "JT_MOM12_1_top50_M": "JT 12-1", "JT_MOM12_1_top50_Q": "JT quarterly", "NM_MOM12_7_top50_M": "Novy-Marx 12-7",
    "GH_52wHigh_top30pct_K6": "52-week high K6", "BHM_ResidMom_top50_M": "Residual mom.", "GV_QuantMom_FIP_top25_Qs": "FIP quarterly",
    "Clenow_SOTM": "Clenow", "BSC_VolTarget_MOM12_1_top50_M": "Vol-managed", "Faber_SPYfilter_MOM12_1_top50_M": "SPY MA filter",
    "CGH_State36_MOM6_K6": "Market state 6-1", "AKS_MAD21_200_top50_M": "MA distance", "NMV_Buffer_MOM12_1_buy50_hold100_M": "Rank buffer",
    "MG_SectorLeaders_3x10_M": "Sector leaders", "WC_Breakout_ATH_10ATR42": "ATH breakout", "GKX_Ridge_top50_M": "ML ridge",
    "GKX_GBRT_top50_M": "ML GBRT", "Faber_SectorRS_top3_M": "Sector RS ETF", "Antonacci_GEM_M": "GEM",
    "Keller_VAA_G4_M": "VAA", "Faber_SectorTrend_SMA10_M": "Sector MA ETF", "BH_SPY": "SPY", "BH_RSP": "RSP",
}

# Label offsets (points) for crowded neighbours in the scatter plots.
NUDGE = {"Faber_SectorRS_top3_M": (5, 3), "BHM_ResidMom_top50_M": (5, 5), "GV_QuantMom_FIP_top25_Qs": (-50, 6),
         "WC_Breakout_ATH_10ATR42": (5, 6), "BSC_VolTarget_MOM12_1_top50_M": (5, -10),
         "NMV_Buffer_MOM12_1_buy50_hold100_M": (5, -10), "JT_MOM12_1_top50_Q": (5, 4)}

NUDGE_BY_PERIOD = {"since_2005": {"JT_MOM12_1_top50_Q": (-48, -11), "BSC_VolTarget_MOM12_1_top50_M": (6, -11),
                                  "GV_QuantMom_FIP_top25_Qs": (6, -11), "NMV_Buffer_MOM12_1_buy50_hold100_M": (-58, 2),
                                  "WC_Breakout_ATH_10ATR42": (-10, 7), "Faber_SectorRS_top3_M": (-62, -12)}}


def scatter(main, out, period, fname, title):
    d = main[main.period == period].copy()
    fig, ax = plt.subplots(figsize=(8.6, 5.4))
    groups = [("Stocks", BLUE, lambda s: not s.startswith(("Faber_Sector", "Antonacci", "Keller", "BH_"))),
              ("ETF rotation", ORANGE, lambda s: s.startswith(("Faber_Sector", "Antonacci", "Keller"))),
              ("Benchmarks", AQUA, lambda s: s.startswith("BH_"))]
    for lab, col, f in groups:
        x = d[d.strategy.map(f)]
        ax.scatter(x.traded_x_nav_yr, x.sharpe, s=46, color=col, edgecolor=SURFACE, linewidth=2, label=lab, zorder=3)
        for r in x.itertuples():
            dx, dy = {**NUDGE, **NUDGE_BY_PERIOD.get(period, {})}.get(r.strategy, (5, 3))
            ax.annotate(SHORT.get(r.strategy, r.strategy), (r.traded_x_nav_yr, r.sharpe), xytext=(dx, dy),
                        textcoords="offset points", fontsize=8, color=INK2)
    spy = d[d.strategy == "BH_SPY"].sharpe.iloc[0]
    ax.axhline(spy, color=MUTED, linewidth=1, linestyle="--", zorder=1)
    ax.text(ax.get_xlim()[1], spy, " SPY", va="center", ha="left", fontsize=8, color=MUTED)
    ax.set_xlabel("Annual traded value ÷ NAV (x, buys plus sells)")
    ax.set_ylabel("Sharpe (daily returns, zero risk-free rate)")
    ax.set_title(title, loc="left", color=INK, fontsize=11)
    ax.legend(frameon=False, loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(out / fname, dpi=160)
    plt.close(fig)


def equity(rets, out, names, start, fname, title):
    fig, ax = plt.subplots(figsize=(8.6, 5.0))
    cols = [BLUE, ORANGE, AQUA, VIOLET, MAGENTA]
    ends = []
    for i, n in enumerate(names):
        r = rets[f"{n}@10bp"].loc[start:].fillna(0)
        nav = (1 + r).cumprod()
        ax.plot(nav.index, nav.values, color=cols[i % len(cols)], linewidth=1.5,
                linestyle="-" if n != "BH_SPY" else "--", label=SHORT.get(n, n))
        ends.append([np.log(nav.iloc[-1]), f"{SHORT.get(n, n)} {nav.iloc[-1]:.1f}x", nav.index[-1]])
    # Spread end labels so they never overlap (minimum gap in log units).
    ends.sort()
    for k in range(1, len(ends)):
        ends[k][0] = max(ends[k][0], ends[k - 1][0] + 0.09)
    for y, text, x in ends:
        ax.annotate(text, (x, np.exp(y)), xytext=(4, 0), textcoords="offset points", fontsize=8,
                    color=INK2, va="center")
    ax.set_yscale("log")
    ax.set_ylabel("NAV (log scale, after 10 bp one-way)")
    ax.set_title(title, loc="left", color=INK, fontsize=11)
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    ax.margins(x=0.12)
    fig.tight_layout()
    fig.savefig(out / fname, dpi=160)
    plt.close(fig)


def buffer_bars(inn, out):
    m = pd.read_csv(inn / "tables" / "main_10bp.csv")
    order = ["v1_base_top50", "v2_buffer100", "v3_condbuffer100_ma200", "v4_ma200filter_top50"]
    labels = ["Baseline\ntop 50", "Buffer\ntop 100", "Cond. buffer\n+ 200d MA", "MA filter\nonly"]
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.8))
    metrics = [("traded_x_nav_yr", "Annual traded value ÷ NAV (x)", "{:.1f}"), ("cagr", "Annualized return (after 10 bp)", "{:.1%}"),
               ("sharpe", "Sharpe", "{:.2f}")]
    for ax, (col, lab, fmt) in zip(axes, metrics):
        for k, (sig, color) in enumerate((("MOM", BLUE), ("RES", ORANGE))):
            d = m[(m.period == "full_1998")].set_index("strategy")
            vals = [d.loc[f"{sig}_{o}", col] for o in order]
            x = np.arange(4) + (k - 0.5) * 0.38
            ax.bar(x, vals, width=0.36, color=color, edgecolor=SURFACE, linewidth=2,
                   label="12-1 momentum" if sig == "MOM" else "Residual momentum")
            for xi, v in zip(x, vals):
                ax.text(xi, v, fmt.format(v), ha="center", va="bottom", fontsize=7, color=INK2)
        ax.set_xticks(np.arange(4))
        ax.set_xticklabels(labels, fontsize=7.5)
        ax.set_title(lab, loc="left", fontsize=10, color=INK)
        ax.grid(axis="x", visible=False)
    axes[1].yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, frameon=False, fontsize=8, loc="upper right", ncol=2)
    fig.suptitle("Rank-buffer experiment, 1998 to 2026-10, 10 bp one-way", x=0.01, ha="left", fontsize=11, color=INK)
    fig.tight_layout()
    fig.savefig(out / "fig4_buffer_experiment.png", dpi=160)
    plt.close(fig)


def main(res, inn, out):
    res, inn, out = Path(res), Path(inn), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    main_t = pd.read_csv(res / "tables" / "main_10bp.csv")
    rets = pd.read_csv(res / "daily_net_returns.csv.gz", index_col=0, parse_dates=True)
    scatter(main_t, out, "since_2015", "fig1_turnover_vs_sharpe_2015.png",
            "Turnover and Sharpe: 2015-01 to 2026-10, 10 bp one-way")
    scatter(main_t, out, "since_2005", "fig2_turnover_vs_sharpe_2005.png",
            "Turnover and Sharpe: 2005-01 to 2026-10, 10 bp one-way (all ETFs tradable from 2005)")
    equity(rets, out, ["GH_52wHigh_top30pct_K6", "BHM_ResidMom_top50_M", "Faber_SectorTrend_SMA10_M",
                       "JT_MOM12_1_top50_M", "BH_SPY"], "2005-01-01", "fig3_equity_2005.png",
                "NAV of the walkthrough strategies and the baseline, from 2005-01")
    if (inn / "tables" / "main_10bp.csv").exists():
        buffer_bars(inn, out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
