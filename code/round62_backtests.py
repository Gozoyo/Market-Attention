"""Round 6.2 tables and the holdings figure, from the QuantConnect backtests.

Input : <results_dir>/backtests.json, one record per backtest (statistics read
        from the R6_STATS log line; effective number of holdings from the
        monthly R6B_HOLD lines, as the mean over months of 1 / sum(w^2) of the
        target weights rescaled to sum to 1).
Output: <results_dir>/tables_<lang>.md and <figures_dir>/<stem>.{png,pdf,svg}.

Usage: python round62_backtests.py <results_dir> <figures_dir> [--lang zh|en] [--stem NAME]
"""
import argparse
import json
import re
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

try:        # optional layout check; the figure draws the same without it
    sys.path.insert(0, str(Path.home() / ".claude/skills/nature-figure/scripts"))
    from audit_panel_alignment import require_matplotlib_panel_alignment  # noqa: E402
except ImportError:
    require_matplotlib_panel_alignment = None

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial Unicode MS", "Arial", "Helvetica", "DejaVu Sans"],
    "svg.fonttype": "none", "pdf.fonttype": 42, "font.size": 8,
    "axes.spines.right": False, "axes.spines.top": False, "axes.linewidth": 0.8,
    "axes.unicode_minus": False, "legend.frameon": False,
})
INK, MUTED, GRID = "#1f2328", "#6b7280", "#d9dde3"
PERIOD_COLOR = {"IS": INK, "pre": "#178f66", "S": "#7b57c9"}
ORANGE = "#e2601f"
MM = 1 / 25.4
PERIODS = ["IS", "pre", "S", "fwd"]
F1 = (0.5, 0.25, 0.25)
# Version 4.1 outside the training period: Round 6 report (19), not rerun here.
V41_REPORT = {"pre": (0.122, 0.866, 0.201), "S": (-0.022, -0.097, 0.527)}

TEXT = {
    "zh": dict(
        period={"IS": "2015–19 训练期", "pre": "2009-08 至 2014-12", "S": "2000–09", "fwd": "2020-01 至 2026-10"},
        short={"IS": "训练期 2015–19", "pre": "2009–14", "S": "2000–09"},
        cell="{:.1f}% / {:.3f} / {:.1f}%", head_w="| 权重（成交额 / 毛利率 / 低应计） | {} |",
        rows_w=[("ic", "IC 加权 0.350 / 0.346 / 0.304"), ("l21", "得分最高的 λ = 21.5：0.494 / 0.254 / 0.252"),
                ("f1", "F1：0.5 / 0.25 / 0.25"), ("eq", "三等分（第六轮已跑）"), ("v41", "4.1 版：只看成交额（第六轮已跑）")],
        head_h="| 持股数 / 缓冲 | 年化 | Sharpe | 最大回撤 | 年化波动 | 年换手（单边） | 有效持股数 | 最大单只权重 |",
        row_h="| {k} / {b}{mark} | {cagr:.1f}% | {sharpe:.3f} | {mdd:.1f}% | {vol:.1f}% | {to:.2f} 倍 | {eff:.1f} | {maxw:.1f}% |",
        main="（主版本）", x="持股数（括号里是训练期的有效持股数）", y_a="Sharpe 的差", y_b="最大回撤的差（百分点）",
        title_a="Sharpe：和同一时期持 15 只相比", title_b="最大回撤：和持 15 只相比，负数是回撤更小",
        line="门槛 +0.05", tick="{k} 只\n({eff:.1f})",
        head_id="| 参数 run | QC 项目 | 回测编号 | 来源 |", new="本轮", old="第六轮"),
    "en": dict(
        period={"IS": "2015–19 training", "pre": "2009-08 to 2014-12", "S": "2000–09", "fwd": "2020-01 to 2026-10"},
        short={"IS": "training 2015–19", "pre": "2009–14", "S": "2000–09"},
        cell="{:.1f}% / {:.3f} / {:.1f}%", head_w="| Weights (dollar volume / gross profitability / low accruals) | {} |",
        rows_w=[("ic", "IC weights 0.350 / 0.346 / 0.304"), ("l21", "Best-scoring λ = 21.5: 0.494 / 0.254 / 0.252"),
                ("f1", "F1: 0.5 / 0.25 / 0.25"), ("eq", "Equal weights (run in Round 6)"), ("v41", "Version 4.1: dollar volume only (run in Round 6)")],
        head_h="| Holdings / buffer | CAGR | Sharpe | Max drawdown | Volatility | One-way turnover per year | Effective holdings | Largest weight |",
        row_h="| {k} / {b}{mark} | {cagr:.1f}% | {sharpe:.3f} | {mdd:.1f}% | {vol:.1f}% | {to:.2f}x | {eff:.1f} | {maxw:.1f}% |",
        main=" (main version)", x="Holdings (effective holdings in training in brackets)", y_a="Sharpe difference",
        y_b="Max-drawdown difference (points)",
        title_a="Sharpe relative to 15 holdings, same period", title_b="Max drawdown relative to 15; negative is smaller",
        line="threshold +0.05", tick="{k}\n({eff:.1f})",
        head_id="| `run` parameter | QC project | Backtest ID | Run in |", new="this round", old="Round 6"),
}


def parse(run):
    body, period = run.split("@")
    form, weight_text, options = body.split("|")
    raw = dict(item.split("=") for item in weight_text.split(",")) if weight_text else {}
    total = sum(float(v) for v in raw.values()) or 1.0
    weights = tuple(round(float(raw.get(k, 0)) / total, 4) for k in ("dv", "gpa", "accr"))
    k = int(re.search(r"k(\d+)", options).group(1)) if "k" in options and re.search(r"k(\d+)", options) else 15
    b = int(re.search(r"b(\d+)", options).group(1)) if re.search(r"b(\d+)", options) else 30
    return form, weights, k, b, period


def load(results):
    table = {}
    for rec in json.loads((results / "backtests.json").read_text()):
        form, weights, k, b, period = parse(rec["run"])
        rec.update(form=form, weights=weights, k=k, b=b, period=period)
        # Reruns reproduce the Round 6 numbers exactly; keep the Round 6 record when both exist.
        key = (form, weights, k, b, period)
        if key not in table or rec.get("round6"):
            table[key] = rec
    return table


def close(a, b):
    return all(abs(x - y) < 2e-3 for x, y in zip(a, b))


def pick(table, form, weights, k, period):
    for (f, w, kk, _, p), rec in table.items():
        if f == form and kk == k and p == period and (weights is None or close(w, weights)):
            return rec
    return None


def weight_table(table, t):
    sets = {"ic": ("F1", (0.350, 0.346, 0.304)), "l21": ("F1", (0.494, 0.254, 0.252)), "f1": ("F1", F1),
            "eq": ("F1", (1 / 3, 1 / 3, 1 / 3)), "v41": ("V41", None)}
    out = [t["head_w"].format(" | ".join(t["period"][p] for p in PERIODS)), "|---|" + "---|" * len(PERIODS)]
    for key, label in t["rows_w"]:
        cells = []
        for p in PERIODS:
            form, w = sets[key]
            rec = pick(table, form, w, 15, p)
            if rec is None and key == "v41" and p in V41_REPORT:
                cells.append(t["cell"].format(*(100 * V41_REPORT[p][0], V41_REPORT[p][1], 100 * V41_REPORT[p][2])))
            else:
                cells.append("—" if rec is None else t["cell"].format(100 * rec["cagr"], rec["sharpe"], 100 * rec["mdd"]))
        out.append(f"| {label} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def holdings_tables(table, t):
    out = []
    for p in ("IS", "pre", "S"):
        out += ["", f"**{t['period'][p]}**", "", t["head_h"], "|---|---|---|---|---|---|---|---|"]
        for k in (5, 10, 15, 20):
            rec = pick(table, "F1", F1, k, p)
            if rec is None:
                out.append(f"| {k} / {2 * k} | — | — | — | — | — | — | — |")
                continue
            out.append(t["row_h"].format(k=k, b=rec["b"], mark=t["main"] if k == 15 else "", cagr=100 * rec["cagr"],
                                         sharpe=rec["sharpe"], mdd=100 * rec["mdd"], vol=100 * rec["vol"], to=rec["to"],
                                         eff=rec["effN"], maxw=100 * rec["maxw"]))
    return "\n".join(out)


def id_table(results, t):
    """Every backtest behind the tables: run string, QC project, backtest ID, and whether it was run in this round."""
    rows = [t["head_id"], "|---|---|---|---|"]
    for rec in sorted(json.loads((results / "backtests.json").read_text()), key=lambda r: (r["round6"], r["projectId"], r["run"])):
        run = rec["run"].replace("|", "\\|")              # a bare pipe would split the table cell
        rows.append(f"| `{run}` | {rec['projectId']} | `{rec['backtestId']}` | {t['new'] if not rec['round6'] else t['old']} |")
    return "\n".join(rows)


def figure(table, stem, t):
    """Each period's Sharpe and drawdown relative to the same period's 15-holding run (the main version)."""
    ks = [5, 10, 15, 20]
    fig, (a, b) = plt.subplots(1, 2, figsize=(180 * MM, 80 * MM),
                               gridspec_kw=dict(left=0.085, right=0.865, top=0.84, bottom=0.26, wspace=0.66))
    eff = {k: (pick(table, "F1", F1, k, "IS") or {}).get("effN") for k in ks}
    for axis, field, scale in ((a, "sharpe", 1.0), (b, "mdd", 100.0)):
        ends = []
        for p in ("IS", "pre", "S"):
            base = pick(table, "F1", F1, 15, p)
            pts = [(k, pick(table, "F1", F1, k, p)) for k in ks]
            pts = [(k, (r[field] - base[field]) * scale) for k, r in pts if r is not None and base is not None]
            if len(pts) < 2:
                continue
            xs, ys = zip(*pts)
            axis.plot(xs, ys, color=PERIOD_COLOR[p], lw=1.6, marker="o", ms=4.5, mfc=PERIOD_COLOR[p], mec="white", mew=0.9,
                      zorder=3, clip_on=False)
            ends.append((ys[-1], p))
        axis.axhline(0, color=MUTED, lw=0.8, zorder=2)
        low, high = axis.get_ylim()
        pad = 0.08 * (high - low)
        axis.set_ylim(low - pad, high + pad)
        span = axis.get_ylim()[1] - axis.get_ylim()[0]
        last = None
        for y, p in sorted(ends, reverse=True):      # direct labels, pushed apart when two lines end close together
            ypos = y if last is None or last - y > 0.09 * span else last - 0.09 * span
            axis.text(20.8, ypos, t["short"][p], color=PERIOD_COLOR[p], fontsize=7, va="center", ha="left", clip_on=False)
            last = ypos
        axis.set_xlim(4, 20.4)
        axis.set_xticks(ks)
        axis.set_xticklabels([t["tick"].format(k=k, eff=eff[k]) if eff[k] else str(k) for k in ks], fontsize=7)
        axis.tick_params(length=2.5, labelsize=7)
        axis.grid(axis="y", color=GRID, lw=0.5)
        axis.set_axisbelow(True)
    a.axhline(0.05, color=ORANGE, lw=1.0, ls=(0, (4, 2)), zorder=2)
    a.text(20.2, 0.05, t["line"], color=ORANGE, fontsize=6.5, va="bottom", ha="right")
    a.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v:+.2f}".replace("-", "\u2212") if abs(v) > 1e-9 else "0"))
    b.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v:+.0f}".replace("-", "\u2212") if abs(v) > 1e-9 else "0"))
    a.set_ylabel(t["y_a"])
    b.set_ylabel(t["y_b"])
    fig.text(0.5 * (0.085 + 0.865), 0.035, t["x"], ha="center", va="bottom", fontsize=8)
    fig.text(0.012, 0.975, "a", fontsize=10, fontweight="bold", fontfamily="Arial", va="top")
    fig.text(0.035, 0.972, t["title_a"], fontsize=8.5, va="top", color=INK)
    fig.text(0.512, 0.975, "b", fontsize=10, fontweight="bold", fontfamily="Arial", va="top")
    fig.text(0.535, 0.972, t["title_b"], fontsize=8.5, va="top", color=INK)
    if require_matplotlib_panel_alignment is not None:
        require_matplotlib_panel_alignment(fig, json_out=f"{stem}.alignment.json", tolerance_pt=1.5,
                                           gutter_tolerance_pt=1.5, strict=True, axes=[a, b], panel_ids=["a", "b"])
    fig.savefig(f"{stem}.pdf")
    fig.savefig(f"{stem}.svg")
    fig.savefig(f"{stem}.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("results")
    parser.add_argument("figures")
    parser.add_argument("--lang", choices=sorted(TEXT), default="zh")
    parser.add_argument("--stem", default="fig19_round62_holdings")
    args = parser.parse_args()
    results, figures = Path(args.results), Path(args.figures)
    figures.mkdir(parents=True, exist_ok=True)
    runs = load(results)
    text = weight_table(runs, TEXT[args.lang]) + "\n" + holdings_tables(runs, TEXT[args.lang]) + "\n"
    text = text.replace(" -", " \u2212")      # typographic minus in the cells
    text += "\n" + id_table(results, TEXT[args.lang]) + "\n"
    (results / f"tables_{args.lang}.md").write_text(text)
    figure(runs, str(figures / args.stem), TEXT[args.lang])
    print(text)
