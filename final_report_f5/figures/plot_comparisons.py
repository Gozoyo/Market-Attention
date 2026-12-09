"""Extend the original sector-study exhibits with F5 on the same trading dates."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter

FIGURES = Path(__file__).resolve().parent
ROOT = FIGURES.parents[1]
BASE = FIGURES.parent / "templates/sector_study/figures/source_data"
DATA = ROOT / "final_f5/data"
STYLES = {"SPY": ("#535b62", "--"), "F1": ("#a9a29b", ":"), "F3": ("#bd6c27", "-."), "F5": ("#13597b", "-")}


def finish(fig, name):
    fig.savefig(FIGURES / name, dpi=320, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def equity_drawdown():
    history = pd.read_csv(BASE / "equity_drawdown.csv", parse_dates=["date"])
    fig, axes = plt.subplots(2, 2, figsize=(8.6, 4.8), sharex="col",
                             gridspec_kw={"height_ratios": [2, 1]}, layout="constrained")
    for col, (period, suffix) in enumerate([("2010–2019", "L10"), ("2020–2026", "L20")]):
        original = history.loc[history.period == period]
        growth = original.pivot(index="date", columns="series", values="growth_of_1")
        dd = original.pivot(index="date", columns="series", values="drawdown_pct")
        f5 = pd.read_csv(DATA / f"daily_F5_{suffix}.csv", index_col=0, parse_dates=True)
        if not growth.index.equals(f5.index):
            raise ValueError(f"Trading dates differ in {period}")
        growth["F5"] = (1 + f5.r).cumprod()
        dd["F5"] = 100 * (growth.F5 / growth.F5.cummax() - 1)
        top, bottom = axes[:, col]
        for name, (color, style) in STYLES.items():
            top.plot(growth.index, growth[name], style, color=color, lw=1.4, label=name)
            bottom.plot(dd.index, dd[name], style, color=color, lw=1)
        top.set_title(period, loc="left", fontweight="bold")
        top.set_yscale("log")
        top.set_yticks([1, 2, 3, 4], labels=["1", "2", "3", "4"])
        top.yaxis.set_minor_formatter(plt.NullFormatter())
        bottom.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
        bottom.xaxis.set_major_locator(mdates.YearLocator(2))
        bottom.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    axes[0, 0].set_ylabel("Value of $1 (log scale)")
    axes[1, 0].set_ylabel("Drawdown")
    axes[0, 0].legend(ncol=2, fontsize=8, frameon=False)
    finish(fig, "f5_equity_drawdown.png")


def annual():
    base = pd.read_csv(BASE / "yearly.csv", index_col="year")
    f5 = pd.read_csv(DATA / "yearly.csv", index_col="year").F5
    base["f5_return_pct"] = 100 * f5.loc[base.index]
    fig, ax = plt.subplots(figsize=(9, 3.4), layout="constrained")
    colors = ["#67717a", "#b6b1ab", "#bd6c27", "#13597b"]
    for i, (name, color) in enumerate(zip(STYLES, colors)):
        ax.bar(base.index + (i - 1.5) * .20, base[name.lower() + "_return_pct"],
               width=.19, color=color, label=name)
    ax.axhline(0, color="#444444", lw=.7)
    ax.set_xticks(base.index, [str(x) for x in base.index], rotation=45)
    ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.set_ylabel("Calendar-year return")
    ax.legend(ncol=4, frameon=False, loc="upper left")
    finish(fig, "f5_yearly.png")


def selloffs():
    history = pd.read_csv(BASE / "equity_drawdown.csv", parse_dates=["date"])
    growth = history.loc[history.period == "2020–2026"].pivot(
        index="date", columns="series", values="growth_of_1")
    f5 = pd.read_csv(DATA / "daily_F5_L20.csv", index_col=0, parse_dates=True)
    f3 = pd.read_csv(ROOT / "round9/f3/data/f3_daily_2020_20261203.csv",
                     index_col="date", parse_dates=True)
    if not (growth.index.equals(f5.index) and growth.index.equals(f3.index)):
        raise ValueError("Selloff comparisons require matching trading dates")
    growth["F5"] = (1 + f5.r).cumprod()
    exposure = pd.DataFrame({"F5": f5.el, "F3": f3.stock_exposure})
    episodes = [("COVID crash and recovery", "2020-02-18", "2020-06-30", [2, 3, 4, 5, 6]),
                ("2022 decline", "2021-12-31", "2022-12-30", [1, 4, 7, 10])]
    fig, axes = plt.subplots(2, 2, figsize=(8, 4.4), sharex="col", sharey="row",
                             layout="constrained")
    for col, (title, start, end, months) in enumerate(episodes):
        top, bottom = axes[:, col]
        returns = growth.loc[start:end] / growth.loc[start] - 1
        for name in ("F5", "F3", "SPY"):
            color, style = STYLES[name]
            top.plot(returns.index, returns[name], style, color=color, lw=1.5, label=name)
            if name in exposure:
                invested = exposure.loc[start:end, name]
                bottom.plot(invested.index, invested, style, color=color, lw=1.35)
        top.set_title(title, loc="left", fontweight="bold")
        top.axhline(0, color="#535b62", lw=.6)
        bottom.set_ylim(0, 1.06)
        bottom.set_yticks([0, .25, .5, .75, 1])
        for ax in (top, bottom):
            ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
            ax.set_xlim(returns.index[0], returns.index[-1])
            if col == 0:
                ax.axvspan(pd.Timestamp("2020-02-19"), pd.Timestamp("2020-03-23"),
                           color="#dbe3e8", alpha=.55, zorder=0)
        bottom.xaxis.set_major_locator(mdates.MonthLocator(bymonth=months))
        bottom.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    axes[0, 0].legend(loc="lower right", frameon=False, ncol=3, fontsize=8)
    axes[0, 0].set_ylabel("Cumulative return")
    axes[1, 0].set_ylabel("Share in stocks")
    finish(fig, "f5_two_selloffs.png")


if __name__ == "__main__":
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "axes.axisbelow": True, "grid.alpha": .22,
                         "font.size": 9})
    equity_drawdown()
    annual()
    selloffs()
