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


LABELS = {"F1": "Single pool", "F3": "Sector slots", "SPY": "SPY", "F5": "F5"}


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
            top.plot(growth.index, growth[name], style, color=color, lw=1.4, label=LABELS[name])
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
               width=.19, color=color, label=LABELS[name])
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
            top.plot(returns.index, returns[name], style, color=color, lw=1.5, label=LABELS[name])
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
    axes[0, 0].legend(loc="lower right", frameon=False, ncol=2, fontsize=8)
    axes[0, 0].set_ylabel("Cumulative return")
    axes[1, 0].set_ylabel("Share in stocks")
    finish(fig, "f5_two_selloffs.png")


def sector_budgets():
    df = pd.read_csv(FIGURES / "source_data/sector_budget.csv", parse_dates=["signal_day"])
    sectors = ["utilities", "consumer_defensive", "healthcare", "communication_services", "technology"]
    fig, ax = plt.subplots(figsize=(8, 3), layout="constrained")
    ax.stackplot(df.signal_day, *[df[s + "_pct"] for s in sectors],
                 labels=[s.replace("_", " ").title() for s in sectors],
                 colors=["#b9d7ca", "#93c3b1", "#689f91", "#839fb5", "#416c88"])
    ax.plot(df.signal_day, df.defensive_three_pct, color="#323232", lw=1.5)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Share of sector budget")
    ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.legend(loc="lower center", bbox_to_anchor=(.5, 1), ncol=5, fontsize=8, frameon=False)
    finish(fig, "sector_budgets.png")


def covid_cap():
    df = pd.read_csv(FIGURES / "source_data/cap_covid.csv", parse_dates=["date"])
    fig, axes = plt.subplots(3, 1, figsize=(8, 4.5), sharex=True, layout="constrained")
    for name, col in [("SPY", "spy_value"), ("F3", "f3_value")]:
        color, style = STYLES[name]
        axes[0].plot(df.date, df[col], style, color=color, label=LABELS[name])
    axes[0].legend(frameon=False)
    axes[0].set_ylabel("Portfolio value")
    for ax, col, label in zip(axes[1:], ["book_volatility_21d_estimated_pct", "stock_exposure_pct"],
                              ["Estimated volatility", "Stock exposure"]):
        ax.plot(df.date, df[col], color="#13597b")
        ax.set_ylabel(label)
        ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    axes[1].axhline(15, color="#535b62", ls="--")
    for ax in axes:
        for day in ["2020-02-19", "2020-03-23"]:
            ax.axvline(pd.Timestamp(day), color="#535b62", ls=":", lw=.8)
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    finish(fig, "measured_cap.png")


def concentration():
    df = pd.read_csv(FIGURES / "source_data/concentration.csv", parse_dates=["rebalance_day"])
    fig, axes = plt.subplots(1, 2, figsize=(8, 2.8), sharey=True, layout="constrained")
    for ax, suffix, title in zip(axes, ["stock_book", "account"], ["Share of stock holdings", "Share of account"]):
        for key in ("F1", "F3", "SPY"):
            col = "SPY_pct" if key == "SPY" else f"{key}_{suffix}_pct"
            color, style = STYLES[key]
            ax.plot(df.rebalance_day, df[col], style, color=color, lw=1.2, label=LABELS[key])
        ax.axvline(pd.Timestamp("2020-01-01"), color="#555555", ls="--", lw=.8)
        ax.set_title(title)
        ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
        ax.xaxis.set_major_locator(mdates.YearLocator(4))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    axes[0].legend(frameon=False, fontsize=8)
    finish(fig, "seven_stock_concentration.png")


if __name__ == "__main__":
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "axes.axisbelow": True, "grid.alpha": .22,
                         "font.size": 9})
    equity_drawdown()
    annual()
    selloffs()
    sector_budgets()
    covid_cap()
    concentration()
