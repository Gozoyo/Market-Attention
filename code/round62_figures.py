"""Round 6.2 figures A and B, drawn from the outputs of round62_weights.py.

Figure A: bootstrap cloud of IC weights on the weight triangle, plus the
          distribution of the dollar-volume weight.
Figure B: shrinkage path (weights against lambda) above the time-ordered
          cross-validation score.

Usage: python round62_figures.py <results_dir> <figures_dir>
           [--lang zh|en] [--stem-a NAME] [--stem-b NAME]
"""
import argparse
import json
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

try:        # optional layout check; the figures draw the same without it
    sys.path.insert(0, str(Path.home() / ".claude/skills/nature-figure/scripts"))
    from audit_panel_alignment import require_matplotlib_panel_alignment  # noqa: E402
except ImportError:
    require_matplotlib_panel_alignment = None

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial Unicode MS", "Arial", "Helvetica", "DejaVu Sans"],
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
    "font.size": 8,
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.linewidth": 0.8,
    "axes.unicode_minus": False,
    "legend.frameon": False,
})

INK, MUTED, GRID = "#1f2328", "#6b7280", "#d9dde3"
BLUE, GREEN, PURPLE, ORANGE = "#2a78d6", "#178f66", "#7b57c9", "#e2601f"
COLOR = dict(dv=BLUE, gpa=GREEN, accr=PURPLE)
CLOUD = LinearSegmentedColormap.from_list("cloud", ["#e8f0fb", "#9cc0ee", "#3f86dc", "#174a8c"])
MM = 1 / 25.4
H = np.sqrt(3) / 2

TEXT = {
    "zh": dict(
        factor=dict(dv="成交额", gpa="毛利率", accr="低应计"),
        grid="成交额 {:.2f}", top="只看成交额（4.1 版）", left="只看毛利率", right="只看低应计",
        v41="4.1 版", equal="三等分", estimate="IC 加权估计",
        mark="{label}（{w}）{extra}", farther="，{share} 的重抽比它离估计更远", under="不到 1%",
        cbar="每格重抽次数", title_a="重抽 {n:,} 次，每次重估一组 IC 加权权重",
        est="估计 {:.2f}", band="68% 区间 {:.2f}–{:.2f}", ge_half="≥ 0.50 的重抽\n占 {:.0f}%",
        x_hist="成交额权重", y_hist="重抽次数", title_b="成交额权重的分布（虚线为 1/3）",
        zero="最左边的高柱：{:.0f}% 的重抽里成交额的平均 IC 不大于 0，\n权重被截为 0（图 a 里落在底边上）。",
        y_path="综合分里的权重", data_end="← 只信数据", prior_end="只信事先定的 1/2、1/4、1/4 →",
        threshold="最高分\n减一个标准误", grey="灰带：±1 标准误",
        fixed_equal="固定三等分", fixed_v41="固定 4.1 版",
        y_cv="没见过的月份里的 IC\n（{} 个检验月的均值）", x_cv="λ：往事先判断方向拉的力度",
        head="橙色虚线和实心点：规则选中的 λ = {:.3g}；空心圆：得分最高的 λ = {:.3g}"),
    "en": dict(
        factor=dict(dv="Dollar volume", gpa="Gross profit.", accr="Low accruals"),
        grid="DV {:.2f}", top="Dollar volume only (v4.1)", left="Gross profitability only", right="Low accruals only",
        v41="v4.1", equal="Equal weights", estimate="IC-weighted estimate",
        mark="{label} ({w}){extra}", farther=": {share} of resamples lie farther from the estimate", under="under 1%",
        cbar="Resamples per cell", title_a="{n:,} resamples, IC weights re-estimated each time",
        est="Estimate {:.2f}", band="68% interval {:.2f}–{:.2f}", ge_half="{:.0f}% of resamples\nat 0.50 or above",
        x_hist="Dollar-volume weight", y_hist="Resamples", title_b="Dollar-volume weight (dashed line: 1/3)",
        zero="Tall bar at the left: in {:.0f}% of resamples the mean\nIC of dollar volume is not above 0, so its\nweight is cut to 0 (bottom edge in a).",
        y_path="Weight in the composite score", data_end="← data only", prior_end="pre-set 1/2, 1/4, 1/4 only →",
        threshold="best score\nminus one SE", grey="grey band: ±1 SE",
        fixed_equal="equal weights", fixed_v41="v4.1 only",
        y_cv="IC in unseen months\n(mean of {} test months)", x_cv="λ: strength of the pull toward the pre-set weights",
        head="Orange dashed line and dot: λ chosen by the rule = {:.3g}; open circle: best-scoring λ = {:.3g}"),
}


def tri(w):
    """(dv, gpa, accr) -> plane. Top: dv only. Bottom left: gpa. Bottom right: accr."""
    w = np.atleast_2d(w)
    return w[:, 2] + 0.5 * w[:, 0], H * w[:, 0]


def fmt(w):
    return " / ".join(f"{v:.2f}" for v in w)


def save(fig, stem, **alignment):
    # The alignment gate applies to comparable panels only (figure B's stacked pair).
    if alignment and require_matplotlib_panel_alignment is not None:
        require_matplotlib_panel_alignment(fig, json_out=f"{stem}.alignment.json", tolerance_pt=1.5,
                                           gutter_tolerance_pt=1.5, strict=True, **alignment)
    fig.savefig(f"{stem}.pdf")
    fig.savefig(f"{stem}.svg")
    fig.savefig(f"{stem}.png", dpi=300)
    plt.close(fig)


def figure_a(res, draws, stem, t):
    boot = res["bootstrap"]["block3"]["ic"]
    center = np.array(res["weights"]["ic"])
    ok = np.isfinite(draws).all(axis=1)
    draws = draws[ok]
    fig = plt.figure(figsize=(180 * MM, 108 * MM))
    ax = fig.add_axes([0.03, 0.235, 0.50, 0.685])
    hx = fig.add_axes([0.63, 0.30, 0.34, 0.50])

    # --- triangle ---
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-0.10, 1.10)
    ax.set_ylim(-0.11, H + 0.09)
    for level in (0.25, 0.5, 0.75):
        for a, b in (((level, 1 - level, 0), (level, 0, 1 - level)),
                     ((1 - level, level, 0), (0, level, 1 - level)),
                     ((1 - level, 0, level), (0, 1 - level, level))):
            (x0, x1), (y0, y1) = tri(np.array([a, b]))
            ax.plot([x0, x1], [y0, y1], color="#aab3c0", lw=0.4, alpha=0.7, zorder=3)
    x, y = tri(draws)
    hb = ax.hexbin(x, y, gridsize=42, extent=(0, 1, 0, H), cmap=CLOUD, mincnt=1, linewidths=0, rasterized=True, zorder=2)
    hb.set_clip_path(mpl.patches.Polygon([[0, 0], [1, 0], [0.5, H]], transform=ax.transData))
    ax.plot([0, 1, 0.5, 0], [0, 0, H, 0], color=INK, lw=0.9, zorder=3)
    for level in (0.25, 0.5, 0.75):
        gx, gy = tri(np.array([level, 1 - level, 0]))
        ax.text(gx[0] - 0.02, gy[0], t["grid"].format(level), ha="right", va="center", fontsize=6.5, color=MUTED)
    ax.text(0.5, H + 0.035, t["top"], ha="center", va="bottom", fontsize=8, color=INK)
    ax.text(0.0, -0.035, t["left"], ha="center", va="top", fontsize=8, color=INK)
    ax.text(1.0, -0.035, t["right"], ha="center", va="top", fontsize=8, color=INK)

    pos = boot["position"]
    # The estimate sits almost on top of equal weights, so equal weights get a
    # larger open ring and the estimate a smaller solid dot inside it.
    marks = [("v41", np.array([1.0, 0, 0]), "^", INK, INK, t["v41"], 44),
             ("equal", np.full(3, 1 / 3), "o", "none", INK, t["equal"], 95),
             ("F1", np.array([0.5, 0.25, 0.25]), "D", ORANGE, "white", "F1", 44),
             (None, center, "o", INK, "white", t["estimate"], 26)]
    handles = []
    for key, w, marker, face, edge, label, size in marks:
        px, py = tri(w)
        handle = ax.scatter(px, py, s=size, marker=marker, facecolor=face, edgecolor=edge, linewidth=0.9, zorder=6, clip_on=False)
        if key is None:
            extra = ""
        else:
            share = pos[key]["share_farther"]
            extra = t["farther"].format(share=t["under"] if share < 0.01 else f"{share * 100:.0f}%")
        handles.append((handle, t["mark"].format(label=label, w=fmt(w), extra=extra)))
    fig.legend([h for h, _ in handles][::-1], [s for _, s in handles][::-1], loc="lower left",
               bbox_to_anchor=(0.06, 0.012), fontsize=7, handletextpad=0.3, labelspacing=0.45, borderaxespad=0)
    cax = fig.add_axes([0.445, 0.60, 0.012, 0.24])
    cbar = fig.colorbar(hb, cax=cax)
    cbar.outline.set_visible(False)
    cbar.ax.tick_params(labelsize=6, length=2)
    cbar.set_label(t["cbar"], fontsize=6.5)
    fig.text(0.03, 0.975, "a", fontsize=10, fontweight="bold", fontfamily="Arial", va="top")
    fig.text(0.055, 0.972, t["title_a"].format(n=len(draws)), fontsize=8.5, va="top", color=INK)

    # --- marginal distribution of the dollar-volume weight ---
    lo, hi = boot["p68"]["dv"]
    hx.hist(draws[:, 0], bins=np.linspace(0, 1, 41), color="#9cc0ee", edgecolor="white", linewidth=0.4, zorder=2)
    top = hx.get_ylim()[1]
    hx.axvspan(lo, hi, ymax=1.0 / 1.40, color=BLUE, alpha=0.13, lw=0, zorder=1)
    hx.set_ylim(0, top * 1.40)
    reach = 1.04 / 1.40                                # reference lines stop just above the bars
    hx.axvline(center[0], ymax=reach, color=INK, lw=1.1, zorder=3)
    hx.axvline(0.5, ymax=reach, color=ORANGE, lw=1.3, zorder=3)
    hx.axvline(1 / 3, ymax=reach, color=MUTED, lw=0.9, ls=(0, (3, 2)), zorder=3)
    left_of_f1 = center[0] <= 0.5
    hx.text(center[0] + (-0.012 if left_of_f1 else 0.012), top * 1.07, t["est"].format(center[0]),
            ha="right" if left_of_f1 else "left", va="bottom", fontsize=7, color=INK)
    hx.text(0.5 + (0.012 if left_of_f1 else -0.012), top * 1.07, "F1 0.50",
            ha="left" if left_of_f1 else "right", va="bottom", fontsize=7, color=ORANGE)
    hx.plot([lo, lo, hi, hi], [top * 1.22, top * 1.25, top * 1.25, top * 1.22], color=BLUE, lw=0.9, zorder=3)
    hx.text((lo + hi) / 2, top * 1.28, t["band"].format(lo, hi), ha="center", va="bottom", fontsize=7, color=BLUE)
    hx.text(0.99, top * 0.80, t["ge_half"].format(boot["share_dv_ge_half"] * 100), ha="right", va="top", fontsize=7, color=MUTED)
    hx.set_xlim(0, 1)
    hx.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    hx.set_xlabel(t["x_hist"])
    hx.set_ylabel(t["y_hist"])
    hx.tick_params(length=2.5, labelsize=7)
    fig.text(0.585, 0.975, "b", fontsize=10, fontweight="bold", fontfamily="Arial", va="top")
    fig.text(0.61, 0.972, t["title_b"], fontsize=8.5, va="top", color=INK)
    zero = boot["share_factor_zero"]["dv"]
    fig.text(0.63, 0.115, t["zero"].format(zero * 100), fontsize=7, color=MUTED, va="top", linespacing=1.4)
    save(fig, stem)      # a triangle and a histogram share no axis, so there is nothing to align


def figure_b(res, stem, t):
    cv = res["cv_forward"]
    lam = np.array(cv["lambdas"])
    path = np.array([p["w"] for p in res["path"]])
    zero_x = 0.004                               # where lambda = 0 is drawn on the log axis
    x = np.where(lam > 0, lam, zero_x)
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(120 * MM, 112 * MM), sharex=True,
                                      gridspec_kw=dict(height_ratios=[1.15, 1], hspace=0.16,
                                                       left=0.13, right=0.80, top=0.895, bottom=0.11))
    chosen, best = cv["one_se"]["lam"], cv["best"]["lam"]
    cx, bx = (chosen if chosen > 0 else zero_x), (best if best > 0 else zero_x)

    for k, key in enumerate(("dv", "gpa", "accr")):
        color = COLOR[key]
        top.plot(x[1:], path[1:, k], color=color, lw=1.6, zorder=3)
        top.plot(x[:2], path[:2, k], color=color, lw=1.0, ls=(0, (1.5, 1.5)), zorder=3)
        top.scatter([x[0]], [path[0, k]], s=18, color=color, zorder=4, clip_on=False)
    ends = sorted(((path[-1, k], path[0, k], key) for k, key in enumerate(("dv", "gpa", "accr"))), reverse=True)
    lo, hi = min(path.min(), 0.2), max(path.max(), 0.52)
    top.set_ylim(lo - 0.04, hi + 0.04)
    gap, last_y = 0.17 * (hi - lo + 0.08), None
    for end, start, key in ends:
        ypos = end if last_y is None or last_y - end > gap else last_y - gap
        top.text(125, ypos, f"{t['factor'][key]}\n{start:.2f} → {end:.2f}", color=COLOR[key], fontsize=7,
                 va="center", ha="left", linespacing=1.15)
        last_y = ypos
    top.set_ylabel(t["y_path"])
    top.text(0.0, 1.03, t["data_end"], ha="left", va="bottom", fontsize=7, color=MUTED, transform=top.transAxes)
    top.text(1.0, 1.03, t["prior_end"], ha="right", va="bottom", fontsize=7, color=MUTED, transform=top.transAxes)

    mean, se = np.array(cv["mean"]), np.array(cv["se"])
    bottom.fill_between(x[1:], (mean - se)[1:], (mean + se)[1:], color="#c9ced6", alpha=0.55, lw=0, zorder=1)
    bottom.plot(x[1:], mean[1:], color=INK, lw=1.4, zorder=3)
    bottom.plot(x[:2], mean[:2], color=INK, lw=1.0, ls=(0, (1.5, 1.5)), zorder=3)
    bottom.errorbar([x[0]], [mean[0]], yerr=[se[0]], color=INK, fmt="o", ms=3.5, lw=0.9, capsize=2, zorder=4, clip_on=False)
    threshold = cv["best"]["score"] - se[int(np.argmax(mean))]
    bottom.axhline(threshold, color=MUTED, lw=0.8, ls=(0, (4, 2)), zorder=2)
    bottom.scatter([bx], [cv["best"]["score"]], s=30, facecolor="white", edgecolor=INK, linewidth=1.1, zorder=5, clip_on=False)
    bottom.scatter([cx], [cv["one_se"]["score"]], s=30, color=ORANGE, zorder=6, clip_on=False)
    bottom.text(125, threshold, t["threshold"], fontsize=6.5, color=MUTED, va="center", ha="left", linespacing=1.15)
    bottom.text(125, mean[-1] + se[-1], t["grey"], fontsize=6.5, color=MUTED, va="center", ha="left")
    # Yardsticks added after the curve was seen (not in the protocol): fixed weights, same test months.
    fixed = res.get("post_hoc", {}).get("fixed_weight_score", {})
    for key, label in (("equal", t["fixed_equal"]), ("v41", t["fixed_v41"])):
        if key in fixed:
            level = fixed[key]["mean"]
            bottom.plot([55, 100], [level, level], color=INK, lw=0.9, ls=(0, (1, 1.5)), zorder=4)
            bottom.text(125, level, f"{label} {level:.3f}", fontsize=6.5, color=INK, va="center", ha="left")
    bottom.set_ylabel(t["y_cv"].format(cv["n_test"]))
    bottom.set_xlabel(t["x_cv"])
    for axis in (top, bottom):
        axis.set_xscale("log")
        axis.set_xlim(zero_x * 0.75, 100)
        axis.axvline(cx, color=ORANGE, lw=1.0, ls=(0, (4, 2)), zorder=2)
        axis.tick_params(length=2.5, labelsize=7)
        axis.grid(axis="y", color=GRID, lw=0.5)
        axis.set_axisbelow(True)
    bottom.set_xticks([zero_x, 0.01, 0.1, 1, 10, 100])
    bottom.set_xticklabels(["0", "0.01", "0.1", "1", "10", "100"])
    bottom.xaxis.set_minor_locator(mpl.ticker.NullLocator())
    fig.text(0.015, 0.985, "a", fontsize=10, fontweight="bold", fontfamily="Arial", va="top")
    fig.text(0.015, 0.475, "b", fontsize=10, fontweight="bold", fontfamily="Arial", va="top")
    fig.text(0.13, 0.985, t["head"].format(chosen, best), fontsize=7.5 if len(t["head"]) < 60 else 6.6, va="top", color=INK)
    save(fig, stem, axes=[top, bottom], panel_ids=["a", "b"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("results")
    parser.add_argument("figures")
    parser.add_argument("--lang", choices=sorted(TEXT), default="zh")
    parser.add_argument("--stem-a", default="round62_figA_weight_cloud")
    parser.add_argument("--stem-b", default="round62_figB_shrinkage_cv")
    args = parser.parse_args()
    results, figures = Path(args.results), Path(args.figures)
    figures.mkdir(parents=True, exist_ok=True)
    summary = json.loads((results / "weights.json").read_text())
    cloud = np.load(results / "bootstrap_draws.npz")["ic"]
    figure_a(summary, cloud, str(figures / args.stem_a), TEXT[args.lang])
    figure_b(summary, str(figures / args.stem_b), TEXT[args.lang])
    print("figures written to", figures)
