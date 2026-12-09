"""Figures for the F5 report and slides (PNG at 200 dpi, plus PDF). Reads final_f5/data/*.csv and raw/*.json."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from metrics import RAW, DATA, load, file_for, STRATS

HERE = os.path.dirname(os.path.abspath(__file__))
# DECK=1 draws the slide versions: plain names instead of version codes, no chart titles (the slide title
# carries the message), larger type; written to final_presentation_f5/figures.
DECK = os.environ.get("DECK") == "1"
OUT = os.path.join(HERE, "..", "..", "final_presentation_f5", "figures") if DECK else os.path.join(HERE, "..", "figures")
N = ({"F5": "Our strategy", "F3": "Baseline", "B4": "Panic hedge", "G2": "Bust hedge", "SPY": "S&P 500"} if DECK
     else {"F5": "F5", "F3": "F3", "B4": "B4", "G2": "G2", "SPY": "SPY"})
os.makedirs(OUT, exist_ok=True)

# Validated categorical order (dataviz reference palette); SPY is the recessive gray benchmark.
C = {"F5": "#257de0", "F3": "#f47230", "B4": "#00b894", "G2": "#6a4ce2", "SPY": "#8c8c8c"}
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#bbbbbb",
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
                     "axes.spines.right": False, "legend.frameon": False, "lines.linewidth": 1.6})
if DECK:
    plt.rcParams.update({"font.size": 11})

PANICS = [("2010-05-06", "2010-07-02", "Flash crash /\nEuro debt"), ("2011-08-01", "2011-10-03", "US downgrade"),
          ("2015-08-17", "2016-02-11", "China deval.\n/ oil"), ("2018-10-01", "2018-12-24", "Fed tightening")]


def save(fig, name):
    spread_labels(fig)
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=200, bbox_inches="tight")
    fig.savefig(os.path.join(OUT, name + ".pdf"), bbox_inches="tight")
    plt.close(fig)


def title(ax, text, sub=None):
    if DECK:
        return
    ax.set_title(text, loc="left", fontsize=11, color=INK, fontweight="bold", pad=30 if sub else 6)
    if sub:
        ax.text(0, 1.065, sub, transform=ax.transAxes, fontsize=8.5, color=INK2)


PENDING = {}


def label_end(ax, x, y, text, color, dy=0):
    """Queue an end-of-line label; spread_labels() places them without overlap."""
    ax.plot([x], [y], "o", ms=4, color=color)
    PENDING.setdefault(ax, []).append((x, y, text))


def spread_labels(fig, gap_pt=11):
    fig.canvas.draw()
    for ax, items in PENDING.items():
        pts = []
        for x, y, t in items:
            px = ax.transData.transform((mdates.date2num(x) if not isinstance(x, (int, float)) else x, y))
            pts.append([px[1] * 72 / fig.dpi, x, y, t])
        pts.sort(key=lambda z: z[0])
        placed = []
        for z in pts:
            target = z[0] if not placed else max(z[0], placed[-1] + gap_pt)
            placed.append(target)
            ax.annotate(z[3], (z[1], z[2]), xytext=(6, target - z[0]), textcoords="offset points", fontsize=8.5,
                        color=INK, va="center", fontweight="bold")
    PENDING.clear()


def equity(suffix, names, fname, head, sub, shade=True):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 5.4), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
    spy_done = False
    for lab in names:
        df, _ = load(file_for(STRATS[lab_full(lab)], suffix))
        eq = (1 + df["r"]).cumprod() * 10
        a1.plot(eq.index, eq, color=C[lab], label=N[lab], lw=1.8 if lab == "F5" else 1.3)
        dd = -(1 - eq / eq.cummax()) * 100
        a2.plot(dd.index, dd, color=C[lab], lw=1.2 if lab == "F5" else 0.9)
        label_end(a1, eq.index[-1], eq.iloc[-1], "%s %.1fM" % (N[lab], eq.iloc[-1]), C[lab])
        if not spy_done:
            s = (1 + df["spy"]).cumprod() * 10
            a1.plot(s.index, s, color=C["SPY"], lw=1.0, label=N["SPY"])
            a2.plot(s.index, -(1 - s / s.cummax()) * 100, color=C["SPY"], lw=0.8)
            label_end(a1, s.index[-1], s.iloc[-1], "%s %.1fM" % (N["SPY"], s.iloc[-1]), C["SPY"])
            spy_done = True
    if shade:
        for a, b, t in PANICS:
            for ax in (a1, a2):
                ax.axvspan(pd.Timestamp(a), pd.Timestamp(b), color="#f2f2f2", zorder=0)
            a1.text(pd.Timestamp(a), 0.02, t, fontsize=6.5, color=INK2, va="bottom",
                    transform=a1.get_xaxis_transform())
    a1.set_ylabel("USD million (start 10)")
    a2.set_ylabel("drawdown %")
    if not DECK:                          # on slides the end labels name the lines
        a1.legend(loc="upper left", ncol=5, bbox_to_anchor=(0, 1))
    title(a1, head, sub)
    a2.xaxis.set_major_locator(mdates.YearLocator(1 if suffix != "L00" else 2))
    a2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    a1.set_xlim(right=a1.get_xlim()[1] + (650 if DECK else 200))
    end, start = mdates.date2num(df.index[-1]) + 40, mdates.date2num(df.index[0]) - 40
    a2.set_xticks([t for t in a2.get_xticks() if start <= t <= end])   # no year ticks past the data
    save(fig, fname)


def lab_full(lab):
    return {"F5": "F5", "F3": "F3", "B4": "F3 + panic junk hedge (B4)", "G2": "G2 regime switch"}[lab]


def yearly():
    y = pd.read_csv(os.path.join(DATA, "yearly.csv"), index_col=0)
    y = y.loc[2010:2019, ["F5", "F3", "SPY"]] * 100
    fig, ax = plt.subplots(figsize=(8, 3.4))
    x = np.arange(len(y))
    w = 0.26
    for i, k in enumerate(["F5", "F3", "SPY"]):
        ax.bar(x + (i - 1) * w, y[k], w - 0.03, color=C[k], label=N[k])
    for i, v in enumerate(y["F5"]):
        ax.text(i - w, v + (1 if v >= 0 else -1), "%.0f" % v, ha="center", va="bottom" if v >= 0 else "top",
                fontsize=7, color=INK)
    ax.axhline(0, color="#999999", lw=0.8)
    ax.set_xticks(x, y.index)
    ax.set_ylabel("calendar-year return %")
    ax.legend(loc="upper left", ncol=3)
    title(ax, "F5 is positive in 9 of 10 in-sample years",
          "2010-2019 calendar-year returns; F5 labelled. Worst year: 2018, -4.1% (F3 -5.6%, SPY -4.6%)")
    save(fig, "yearly_is")


def rolling():
    r = pd.read_csv(os.path.join(DATA, "rolling_sharpe.csv"), index_col=0, parse_dates=True)
    r = r.reindex(pd.bdate_range(r.index[0], r.index[-1]))          # gaps between runs break the lines
    fig, ax = plt.subplots(figsize=(8, 3.2))
    for k in ["SPY", "F3", "F5"]:
        ax.plot(r.index, r[k], color=C[k], lw=1.6 if k == "F5" else 1.0, label=N[k])
    ax.axhline(0.6, color=INK2, lw=0.8, ls="--")
    ax.text(1.0, 0.6, " guideline 0.6", fontsize=7.5, color=INK2, va="center",
            transform=ax.get_yaxis_transform())
    ax.axvspan(pd.Timestamp("2010-01-01"), pd.Timestamp("2019-12-31"), color="#eef5fd", zorder=0)
    ax.text(pd.Timestamp("2014-06-01"), ax.get_ylim()[1] * 0.92, "granted in-sample 2010-2019", fontsize=8,
            color=INK2, ha="center")
    ax.legend(loc="lower right", ncol=3)
    ax.set_ylabel("12-month Sharpe")
    title(ax, "Consistency: rolling 12-month Sharpe ratio, 2001-2026",
          "Each long run starts from cash, so each line restarts in 2001, 2011 and 2021")
    save(fig, "rolling_sharpe")


def final_payload(label):
    p = os.path.join(RAW, "final_%s.json" % label)
    return json.load(open(p)) if os.path.exists(p) else None


def covid():
    p = final_payload("CV")
    if p is None:
        return
    d = pd.to_datetime(p["dates"])
    el = pd.Series(p["el"], index=d)
    v21 = pd.Series(p["v21"], index=d, dtype=float) * 100
    vf = pd.Series(p["vf"], index=d, dtype=float) * 100
    eq = (1 + pd.Series(p["r"], index=d)).cumprod()
    spy = (1 + pd.Series(p["spy"], index=d)).cumprod()
    fig, (a1, a2, a3) = plt.subplots(3, 1, figsize=(8, 6.4), sharex=True)
    a1.plot(d, (eq - 1) * 100, color=C["F5"], label=N["F5"])
    a1.plot(d, (spy - 1) * 100, color=C["SPY"], lw=1.0, label=N["SPY"])
    label_end(a1, d[-1], (eq.iloc[-1] - 1) * 100, "%s %.1f%%" % (N["F5"], (eq.iloc[-1] - 1) * 100), C["F5"])
    label_end(a1, d[-1], (spy.iloc[-1] - 1) * 100, "%s %.1f%%" % (N["SPY"], (spy.iloc[-1] - 1) * 100), C["SPY"])
    a1.set_ylabel("cumulative %")
    if not DECK:
        a1.legend(loc="lower left", ncol=2)
    a1.set_xlim(right=a1.get_xlim()[1] + (35 if DECK else 0))
    a2.plot(d, v21, color=C["F3"], lw=1.2, label="measured: last 21 days" if DECK else "last 21 days (F3's input)")
    a2.plot(d, vf, color=C["F5"], lw=1.2, label="forecast: next 21 days" if DECK else "HAR forecast of next 21 days")
    a2.axhline(15, color=INK2, ls="--", lw=0.8)
    a2.text(d[2], 17, "15% target", fontsize=7.5, color=INK2)
    a2.set_ylabel("book volatility %")
    a2.legend(loc="upper right", bbox_to_anchor=(1, 1.3) if DECK else (1, 1.02), ncol=2 if DECK else 1)
    a3.step(d, el * 100, where="post", color=C["F5"])
    a3.fill_between(d, el * 100, step="post", color=C["F5"], alpha=0.12)
    a3.set_ylabel("stock exposure %")
    a3.set_ylim(0, 105)
    el = el.iloc[2:]                      # the window starts from cash: skip the first two days
    low = el.idxmin()
    a3.annotate("low %.0f%% on %s" % (el.min() * 100, low.date()), (low, el.min() * 100), xytext=(8, -14),
                textcoords="offset points", fontsize=8, color=INK)
    back = el[low:][el[low:] >= 0.9]
    a2.annotate("forecast too low,\nmeasured risk high:\nwe use the higher one" if DECK else
                "forecast falls while\nmeasured vol spikes:\nthe max() keeps F3's alarm", (pd.Timestamp("2020-03-20"), 9),
                xytext=(pd.Timestamp("2020-06-12"), 44), textcoords="data", fontsize=7.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    if len(back):
        a3.annotate("back above 90%% on %s" % back.index[0].date(), (back.index[0], 90), xytext=(-150, -28),
                    textcoords="offset points", fontsize=8, color=INK,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    title(a1, "When to come back: the Covid crash, Feb-Jul 2020",
          "Exposure = min(1, 15% / max(forecast, last 21 days)); it rises only when both estimates fall")
    a3.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    a3.set_xticks([t for t in a3.get_xticks() if t <= mdates.date2num(d[-1]) + 5])
    save(fig, "covid_reentry")


def books_frame():
    rows = []
    for lab in ("L00", "L10", "L20"):
        p = final_payload(lab)
        if p is None:
            continue
        for b in p["books"]:
            rows.append(dict(d=pd.Timestamp(b["d"]), pc1=b["pc1"], f3=b["bets_f3"], f5=b["bets_f5"],
                             **{"s_" + k: v[0] for k, v in b["sectors"].items()}))
    return pd.DataFrame(rows).set_index("d").sort_index() if rows else None


def pca_and_bets(b):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 5.4), sharex=True)
    a1.plot(b.index, b["pc1"] * 100, color=C["G2"], lw=1.2)
    for a, z, t in [("2000-03-01", "2002-10-01", "dot-com bust"), ("2007-10-01", "2009-03-01", "GFC"),
                    ("2011-08-01", "2011-10-31", "2011"), ("2020-02-15", "2020-04-30", "Covid"),
                    ("2022-01-01", "2022-10-31", "2022"), ("2025-03-01", "2025-04-30", "2025")]:
        a1.axvspan(pd.Timestamp(a), pd.Timestamp(z), color="#f2f2f2", zorder=0)
        a1.text(pd.Timestamp(a), 3, t, fontsize=6.5, color=INK2)
    a1.set_ylabel("market factor share %" if DECK else "PC1 share %")
    a1.set_ylim(0, max(80, b["pc1"].max() * 105))
    title(a1, "PCA: in a panic, the crowd moves as one",
          "Share of the 100 most traded stocks' 63-day correlation explained by the first principal component")
    a2.plot(b.index, b["f5"], color=C["F5"], label="our weights" if DECK else "F5 weights")
    a2.plot(b.index, b["f3"], color=C["F3"], lw=1.0, label="baseline weights (by trading volume)" if DECK else "F3 weights (attention only)")
    a2.set_ylabel("independent bets" if DECK else "effective bets")
    a2.legend(loc="upper left", ncol=2, bbox_to_anchor=(0, 1.22) if DECK else None)
    if not DECK:
      a2.text(1.0, 1.02, ("average %.1f vs %.1f independent bets (out of 15 stocks)" if DECK else "F5 mean %.2f vs F3 %.2f (out of 15 names)") % (b["f5"].mean(), b["f3"].mean()),
            transform=a2.transAxes, ha="right", fontsize=8, color=INK2)
    a2.xaxis.set_major_locator(mdates.YearLocator(2))
    a2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    save(fig, "pca_bets")


SECTOR_COLORS = {"Technology": "#257de0", "Healthcare": "#f47230", "Communication Services": "#00b894",
                 "Consumer Defensive": "#f2a600", "Utilities": "#ee7fac"}


def sectors(b):
    cols = [c for c in b.columns if c.startswith("s_")]
    s = b[cols].fillna(0) * 100
    s.columns = [c[2:] for c in cols]
    order = [k for k in SECTOR_COLORS if k in s.columns]
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.stackplot(s.index, *[s[k] for k in order], colors=[SECTOR_COLORS[k] for k in order], labels=order,
                 edgecolor="white", linewidth=0.4)
    ax.set_ylim(0, 100)
    ax.set_ylabel("sector budget %")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=5, fontsize=8)
    title(ax, "The crowd sets the sector budgets", "Each sector's share of the five sectors' 63-day dollar volume, monthly")
    save(fig, "sector_budget")


def _raw(name):
    p = json.load(open(os.path.join(RAW, name + ".json")))
    return pd.DataFrame({"r": p["r"], "spy": p["spy"], "es": p["es"]}, index=pd.to_datetime(p["dates"]))


def hedge_v():
    """S&P 500 with the days each short design was on, and what the panic hedge added over the long-only baseline."""
    fig, axes = plt.subplots(2, 2, figsize=(11, 5.2), sharex="col", gridspec_kw={"height_ratios": [2, 1]})
    for j, (per, b4n, g2n, f3n, head) in enumerate([
            ("2000-2009", "r11_B4_L00", "r14_G2_L00", "daily_F3_L00.csv", "2000-2009: long declines"),
            ("2010-2019", "r11_B4", "r14_G2_L10", "daily_F3_L10.csv", "2010-2019: V-shaped sell-offs")]):
        b4, g2 = _raw(b4n), _raw(g2n)
        f3 = pd.read_csv(os.path.join(DATA, f3n), index_col=0, parse_dates=True)["r"].reindex(b4.index).fillna(0)
        spx = (1 + b4["spy"]).cumprod() * 100
        a1, a2 = axes[0, j], axes[1, j]
        a1.plot(spx.index, spx, color=C["SPY"], lw=1.3)
        top = spx.max() * 1.08
        a1.fill_between(spx.index, 0, top, where=b4["es"].abs() > 1e-6, color=C["B4"], alpha=0.25, lw=0, step="mid",
                        label=N["B4"] + " on (%d days)" % int((b4["es"].abs() > 1e-6).sum()))
        on = g2["es"].abs() > 1e-6
        a1.fill_between(spx.index, 0, top * 0.06, where=on, color=C["G2"], alpha=0.9, lw=0, step="mid",
                        label=N["G2"] + " on (%d day%s)" % (int(on.sum()), "" if on.sum() == 1 else "s"))
        a1.set_ylim(spx.min() * 0.85 if j else 0, top)
        if j == 0:
            a1.set_ylim(0, top)
        a1.set_ylabel(N["SPY"] + " (start 100)")
        a1.set_title(head, loc="left", fontsize=12 if DECK else 10, color=INK, fontweight="bold")
        a1.legend(loc="upper left", fontsize=9)
        add = ((1 + b4["r"]).cumprod() / (1 + f3).cumprod() - 1) * 100
        a2.fill_between(add.index, 0, add, where=add >= 0, color=C["B4"], alpha=0.5, lw=0)
        a2.fill_between(add.index, 0, add, where=add < 0, color=C["F3"], alpha=0.5, lw=0)
        a2.plot(add.index, add, color=INK2, lw=0.8)
        a2.axhline(0, color=INK2, lw=0.6)
        a2.set_ylabel("hedge added, %" if DECK else "B4 minus F3, %")
        a2.text(add.index[-1], add.iloc[-1], " %+.0f%%" % add.iloc[-1], fontsize=10, fontweight="bold", va="center",
                color=C["B4"] if add.iloc[-1] >= 0 else C["F3"])
        a2.xaxis.set_major_locator(mdates.YearLocator(2))
        a2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.tight_layout()
    save(fig, "hedge_v")


if __name__ == "__main__":
    equity("L10", ["F5", "F3"], "equity_is", "In-sample 2010-2019: same return as SPY, much less risk",
           "Growth of USD 10M; F5 Sharpe 1.12 vs F3 1.07 vs SPY 0.90; max drawdown 13.6% vs 17.1% vs 19.3%")
    equity("L00", ["F5", "F3", "B4", "G2"], "equity_bear",
           "2000-2009: where a short leg helps", "Top-500 universe; B4 = F3 + panic junk hedge, G2 = regime switch",
           shade=False)
    equity("L20", ["F5", "F3"], "equity_2020s", "2020-2026: the crowd-led rally",
           "F5 trades return for lower drawdown when a few crowd names lead", shade=False)
    yearly()
    rolling()
    covid()
    hedge_v()
    b = books_frame()
    if b is not None and len(b) > 50:
        pca_and_bets(b)
        sectors(b)
    print(sorted(os.listdir(OUT)))
