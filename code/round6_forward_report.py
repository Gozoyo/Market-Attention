"""Round 6, 2020 onward: tables and chart from the QC forward-test backtests (project 39344361).

Inputs
  results_round6/forward_backtests.txt
      run ; backtest id ; cagr vol sharpe max_dd daily_vol underwater_months days ; total return ;
      calendar-year returns 2020..2026 (or '-') ; spy cagr sharpe max_dd ; qqq cagr sharpe max_dd
      ('=' in run names is written as ':')
  results_round6/forward_monthly.json   {series name: {"YYYY-MM": monthly return}}
Outputs
  results_round6/forward.json, figures/fig15_round6_2020_2026.png, tables printed as Markdown
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[1]
RES = REPO / "results_round6"
YEARS = list(range(2020, 2027))


def weights(run):
    form, w, rest = run.split("|")
    if form == "V41":
        return {"dv": 1.0}
    out = {}
    for item in w.split(","):
        k, v = item.split(":")
        out[k] = float(v)
    s = sum(out.values())
    return {k: v / s for k, v in out.items()}


def parse():
    rows = []
    for line in (RES / "forward_backtests.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        run, bt, st, tot, yrs, spy, qqq = [p.strip() for p in line.split(" ; ")]
        c, v, s, m, dvol, uw, days = [float(x) for x in st.split()]
        w = weights(run)
        q = w.get("gpa", 0) + w.get("accr", 0)
        rows.append(dict(
            run=run, backtest=bt, window=run.split("@")[1], dv=round(w.get("dv", 0), 6),
            g=None if q == 0 else round(w.get("gpa", 0) / q, 6),
            cagr=c, vol=v, sharpe=s, max_dd=m, daily_vol=dvol, underwater_months=uw, days=int(days),
            total=float(tot),
            years=None if yrs == "-" else dict(zip(YEARS, [None if y == "na" else float(y) for y in yrs.split()])),
            spy=dict(zip(("cagr", "sharpe", "max_dd"), map(float, spy.split()[1:]))),
            qqq=dict(zip(("cagr", "sharpe", "max_dd"), map(float, qqq.split()[1:]))),
        ))
    return rows


rows = parse()
(RES / "forward.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
fwd = [r for r in rows if r["window"] == "fwd"]


def pct(x):
    return f"{x * 100:.1f}%"


def label(dv):
    for frac, name in ((0, "0"), (1 / 6, "1/6"), (1 / 3, "1/3"), (1 / 2, "1/2"), (2 / 3, "2/3"), (5 / 6, "5/6"), (1, "1")):
        if abs(dv - frac) < 1e-4:
            return name
    return f"{dv:.3f}"


print("## 2020-01 to 2026-10 Sharpe grid (rows: dollar-volume share; columns: gpa only / equal / accr only)")
for dv in sorted({r["dv"] for r in fwd}):
    cells = []
    for g in (1.0, 0.5, 0.0):
        hit = [r for r in fwd if r["dv"] == dv and (r["g"] == g or dv == 1.0)]
        cells.append(f'{hit[0]["sharpe"]:.3f}' if hit else "")
    print(label(dv), " | ".join(cells))
print()
print("## 2020-01 to 2026-10, every run")
for r in sorted(fwd, key=lambda r: (-r["dv"], -(r["g"] if r["g"] is not None else 2))):
    print(label(r["dv"]), r["g"], pct(r["cagr"]), f'{r["sharpe"]:.3f}', pct(r["max_dd"]), pct(r["daily_vol"]),
          " ".join(pct(y) for y in r["years"].values() if y is not None))
b = fwd[0]
print("SPY", b["spy"], "QQQ", b["qqq"])
print()
print("## Short windows")
for r in rows:
    if r["window"] not in ("fwd",):
        print(r["window"], r["run"].split("@")[0][:40], pct(r["total"]), pct(r["cagr"]), f'{r["sharpe"]:.3f}', pct(r["max_dd"]),
              pct(r["daily_vol"]), f'{r["underwater_months"]:.1f}m', "SPY", r["spy"], "QQQ", r["qqq"])

# ---------- chart ----------
monthly = json.loads((RES / "forward_monthly.json").read_text(encoding="utf-8"))
plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
SURFACE, INK, INK2, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8984", "#e4e3df"
LINES = [  # fixed categorical order
    ("F1", "F1 (dollar volume 1/2)", "#2a78d6", 2.6),
    ("4.1", "Version 4.1", "#eb6834", 2.0),
    ("Q0", "Quality only (no dollar volume)", "#1baf7a", 2.0),
    ("QQQ", "QQQ", "#eda100", 1.6),
    ("SPY", "SPY", "#8a8984", 1.6),
]
fig, axes = plt.subplots(2, 1, figsize=(8.6, 10.6), facecolor=SURFACE,
                         gridspec_kw=dict(height_ratios=[1.25, 1], hspace=0.45))
ax = axes[0]
ax.set_facecolor(SURFACE)
for key, name, color, lw in LINES:
    if key not in monthly:
        continue
    ms = sorted(monthly[key])
    x, y, v = [], [], 1.0
    for k in ms:
        v *= 1 + monthly[key][k]
        yy, mm = map(int, k.split("-"))
        x.append(yy + (mm - 0.5) / 12)
        y.append(v)
    ax.plot([2020] + x, [1.0] + y, color=color, lw=lw, label=name, zorder=3 if key == "F1" else 2)
    ax.annotate(f"{name} {y[-1]:.2f}", (x[-1], y[-1]), xytext=(6, 0), textcoords="offset points",
                color=INK2, fontsize=8.5, va="center")
ax.set_xlim(2020, 2028.3)
ax.set_xticks(range(2020, 2027))
ax.set_title("2020-01 to 2026-10: growth of $1", loc="left", color=INK, fontsize=12, fontweight="bold", pad=10)
ax.set_ylabel("Value of $1", color=INK2, fontsize=9.5)

ax = axes[1]
ax.set_facecolor(SURFACE)
base = [r for r in fwd if r["dv"] == 1.0][0]["sharpe"]
ax.axhline(base, color=MUTED, lw=1, ls=(0, (4, 3)))
ax.text(1.0, base, f" Version 4.1 {base:.3f}", color=INK2, fontsize=8.5, va="center", ha="left",
        transform=ax.get_yaxis_transform())
for g, name, color in ((1.0, "Gross profitability only", "#2a78d6"), (0.5, "Half gross profitability, half low accruals", "#eb6834"), (0.0, "Low accruals only", "#1baf7a")):
    inner = sorted([r for r in fwd if r["g"] == g and r["dv"] < 1.0], key=lambda r: r["dv"])
    if not inner:
        continue
    pts = inner + [r for r in fwd if r["dv"] == 1.0] if len(inner) > 1 else inner
    ax.plot([p["dv"] for p in pts], [p["sharpe"] for p in pts], color=color, lw=2 if len(pts) > 1 else 0,
            marker="o", ms=7 if len(pts) > 1 else 9, mec=SURFACE, mew=2, label=name)
    if len(pts) == 1:
        ax.annotate(name, (pts[0]["dv"], pts[0]["sharpe"]), xytext=(-9, 0), textcoords="offset points",
                    color=INK2, fontsize=8.5, va="center", ha="right")
grid = json.loads((RES / "weight_grid.json").read_text(encoding="utf-8"))
is_eq = sorted([r for r in grid if r["window"] == "IS" and (r["g"] == 0.5 or r["dv"] == 1.0)], key=lambda r: r["dv"])
ax.plot([r["dv"] for r in is_eq], [r["sharpe"] for r in is_eq], color=MUTED, lw=1.4, ls=(0, (3, 2)), marker="o", ms=5,
        mec=SURFACE, mew=1.5, label="For comparison: training period 2015–19 (half and half)")
ax.set_xticks([0, 1 / 6, 1 / 3, 1 / 2, 2 / 3, 5 / 6, 1])
ax.set_xticklabels(["0\n(no dollar volume)", "1/6", "1/3", "1/2\n(F1)", "2/3", "5/6", "1\n(= Version 4.1)"])
ax.set_xlim(-0.2, 1.04)
ax.set_title("Sharpe by dollar-volume share: 2020-01 to 2026-10 vs the training period", loc="left", color=INK, fontsize=12, fontweight="bold", pad=52)
ax.set_ylabel("Sharpe", color=INK2, fontsize=9.5)
ax.legend(frameon=False, fontsize=9, labelcolor=INK2, loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2,
          borderaxespad=0.3, handlelength=2.2, columnspacing=1.6)
for a in axes:
    for s in ("top", "right"):
        a.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        a.spines[s].set_color(GRID)
    a.grid(axis="y", color=GRID, lw=0.8)
    a.tick_params(colors=INK2, labelsize=9, length=0)
fig.text(0.07, 0.015, "Data: QuantConnect backtests (project 39344361), each starting at the beginning of 2020. "
         "This period was run only after F1 was frozen on 2026-11-13 and is not used to change parameters."
         "\nSharpe uses returns in excess of BIL; SPY and QQQ are buy-and-hold with no trading costs.",
         color=MUTED, fontsize=8.5, ha="left")
out = REPO / "figures" / "fig15_round6_2020_2026.png"
fig.savefig(out, dpi=150, bbox_inches="tight", facecolor=SURFACE)
print(out)

# ---------- 2015-01 to 2026-10, continuous ----------
allm = json.loads((RES / "all_monthly.json").read_text(encoding="utf-8"))
ends = []
fig, ax = plt.subplots(figsize=(8.6, 5.4), facecolor=SURFACE)
ax.set_facecolor(SURFACE)
for key, name, color, lw in [("F1", "F1", "#2a78d6", 2.6), ("4.1", "Version 4.1", "#eb6834", 2.0),
                             ("QQQ", "QQQ", "#eda100", 1.6), ("SPY", "SPY", "#8a8984", 1.6)]:
    ms = sorted(allm[key])
    x, y, v = [2015.0], [1.0], 1.0
    for k in ms:
        v *= 1 + allm[key][k]
        yy, mm = map(int, k.split("-"))
        x.append(yy + mm / 12)
        y.append(v)
    ax.plot(x, y, color=color, lw=lw, zorder=3 if key == "F1" else 2)
    ends.append([y[-1], f"{name} {y[-1]:.2f}", x[-1]])
ends.sort(key=lambda e: -e[0])
for i in range(1, len(ends)):  # keep end labels apart on the log scale
    ends[i].append(min(ends[i][0], ends[i - 1][-1] / 1.09) if len(ends[i - 1]) == 4 else min(ends[i][0], ends[i - 1][0] / 1.09))
ends[0].append(ends[0][0])
for e in ends:
    ax.annotate(e[1], (e[2], e[0]), xytext=(e[2] + 0.12, e[3]), textcoords="data", color=INK2, fontsize=8.5, va="center")
ax.set_yscale("log")
ax.minorticks_off()
ax.set_yticks([1, 2, 3, 4, 6, 8])
ax.set_yticklabels(["1", "2", "3", "4", "6", "8"])
ax.axvspan(2015, 2020, color="#f0efec", zorder=0)
ax.text(2015.1, 7.6, "Training period", color=MUTED, fontsize=9, va="top")
ax.text(2020.1, 7.6, "Seen only after the freeze", color=MUTED, fontsize=9, va="top")
ax.set_xlim(2015, 2028.2)
ax.set_xticks(range(2015, 2027))
ax.set_xticklabels([str(y) for y in range(2015, 2027)], fontsize=8.5)
ax.set_title("2015-01 to 2026-10: growth of $1 (log scale, one continuous backtest)", loc="left", color=INK, fontsize=12,
             fontweight="bold", pad=10)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
for s in ("left", "bottom"):
    ax.spines[s].set_color(GRID)
ax.grid(axis="y", color=GRID, lw=0.8)
ax.tick_params(colors=INK2, labelsize=9, length=0)
fig.text(0.07, -0.02, "Data: QuantConnect backtest (project 39344361) from the start of 2015 to 2026-10. SPY and QQQ are buy-and-hold with no trading costs.",
         color=MUTED, fontsize=8.5, ha="left")
out = REPO / "figures" / "fig16_round6_2015_2026.png"
fig.savefig(out, dpi=150, bbox_inches="tight", facecolor=SURFACE)
print(out)
