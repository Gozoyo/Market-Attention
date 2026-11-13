"""Weight grid chart: Sharpe / drawdown against the dollar-volume share of the F1 composite.

Input: results_round6/weight_grid.json, a list of {run, window, dv, g, cagr, vol, sharpe, mdd}
  dv = dollar-volume share of the composite, g = gross-profitability share of the quality part
  (g = 1 gross profitability only, 0 low accruals only, 0.5 equal).
Output: figures/fig14_round6_weight_grid.png
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[1]
rows = json.loads((REPO / "results_round6" / "weight_grid.json").read_text(encoding="utf-8"))

plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

SURFACE, INK, INK2, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8984", "#e4e3df"
SERIES = [  # fixed categorical order: slot 1 blue, slot 2 orange, slot 3 aqua
    (1.0, "Gross profitability only", "#2a78d6"),
    (0.5, "Half gross profitability, half low accruals", "#eb6834"),
    (0.0, "Low accruals only", "#1baf7a"),
]
XT = [0, 1 / 6, 1 / 3, 1 / 2, 2 / 3, 5 / 6, 1]
XL = ["0\n(no dollar volume)", "1/6", "1/3", "1/2\n(F1)", "2/3", "5/6", "1\n(= Version 4.1)"]


def pick(window, g):
    pts = {}
    for r in rows:
        if r["window"] != window:
            continue
        if abs(r["dv"] - 1) < 1e-9 or abs(r["g"] - g) < 1e-9:
            pts[round(r["dv"], 4)] = r
    return [pts[k] for k in sorted(pts)]


def panel(ax, window, metric, title, ylabel, ref_label, band=None, pct=False):
    ax.set_facecolor(SURFACE)
    base = [r for r in rows if r["window"] == window and abs(r["dv"] - 1) < 1e-9]
    if base:
        b = base[0][metric] * (100 if pct else 1)
        if band:
            ax.axhspan(b - band, b + band, color="#f0efec", zorder=0)
        ax.axhline(b, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=1)
        ax.text(1.0, b, f" {ref_label} {b:.3f}" if not pct else f" {ref_label} {b:.1f}%", color=INK2,
                fontsize=8.5, va="center", ha="left", transform=ax.get_yaxis_transform())
    for g, label, color in SERIES:
        pts = pick(window, g)
        inner = [p for p in pts if abs(p["dv"] - 1) > 1e-9]
        if not inner:
            continue
        if len(inner) == 1:  # a lone point (single factor, no dollar volume): marker only, no line
            pts = inner
        xs = [p["dv"] for p in pts]
        ys = [p[metric] * (100 if pct else 1) for p in pts]
        ax.plot(xs, ys, color=color, lw=2 if len(pts) > 1 else 0, marker="o", ms=7 if len(pts) > 1 else 9,
                mec=SURFACE, mew=2, zorder=3, label=label)
        if len(pts) == 1:
            ax.annotate(label, (xs[0], ys[0]), xytext=(-9, 0), textcoords="offset points",
                        color=INK2, fontsize=8.5, va="center", ha="right")
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color(GRID)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.tick_params(colors=INK2, labelsize=9, length=0)
    ax.set_xticks(XT)
    ax.set_xticklabels(XL)
    ax.set_xlim(-0.2, 1.04)
    ax.set_title(title, loc="left", color=INK, fontsize=12, fontweight="bold", pad=10)
    ax.set_ylabel(ylabel, color=INK2, fontsize=9.5)
    if pct:
        ax.invert_yaxis()


fig, axes = plt.subplots(3, 1, figsize=(8.6, 13.2), facecolor=SURFACE,
                         gridspec_kw=dict(height_ratios=[1.35, 1, 1], hspace=0.55))
panel(axes[0], "IS", "sharpe", "Training period 2015–2019: Sharpe (used to choose parameters)", "Sharpe", "Version 4.1", band=0.05)
panel(axes[1], "pre", "sharpe", "2009–2014: Sharpe (veto only)", "Sharpe", "Version 4.1")
panel(axes[2], "S", "mdd", "2000–2009: max drawdown (veto only; higher is better)", "Max drawdown (%)", "Version 4.1", pct=True)
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False, fontsize=9.5,
           labelcolor=INK2, bbox_to_anchor=(0.5, 0.965))
fig.suptitle("How much dollar volume in the composite, and which quality factor?", x=0.07, y=0.995, ha="left",
             color=INK, fontsize=14, fontweight="bold")
fig.text(0.07, 0.012, "Horizontal axis: dollar volume's share of the composite; the rest goes to the quality factors. "
         "The 15 stocks are always weighted by dollar volume with a 15% volatility cap, as in Version 4.1."
         "\nGrey band in the training panel: within ±0.05 of Version 4.1, the size of the fill noise."
         "\nData: QuantConnect backtests, pool = top 50 by dollar volume. Only some mixes were run for 2009–14 and 2000–09.",
         color=MUTED, fontsize=8.5, ha="left")
out = REPO / "figures" / "fig14_round6_weight_grid.png"
fig.savefig(out, dpi=150, bbox_inches="tight", facecolor=SURFACE)
print(out)
