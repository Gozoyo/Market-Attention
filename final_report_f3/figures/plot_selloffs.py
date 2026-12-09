"""Rebuild the two selloffs in section 5.1 from the archived continuous backtests."""

import csv
from datetime import date
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

FIGURES = Path(__file__).resolve().parent
DATA = FIGURES / "source_data"
EPISODES = [
    ("COVID crash and recovery", "2020-02-18", "2020-06-30", [2, 3, 4, 5, 6]),
    ("2022 decline", "2021-12-31", "2022-12-30", [1, 4, 7, 10]),
]


def read_series():
    with (DATA / "equity_drawdown.csv").open() as stream:
        growth = {(r["date"], r["series"]): float(r["growth_of_1"]) for r in csv.DictReader(stream)
                  if r["period"] == "2020–2026" and r["series"] in ("SPY", "F3")}
    daily = FIGURES.parents[1] / "round9/f3/data/f3_daily_2020_20261203.csv"
    with daily.open() as stream:
        exposure = {r["date"]: float(r["stock_exposure"]) for r in csv.DictReader(stream)}
    return growth, exposure


def main():
    growth, exposure = read_series()
    fig, axes = plt.subplots(2, 2, sharex="col", sharey="row", figsize=(7.15, 4.25))
    fig.subplots_adjust(left=.105, right=.98, bottom=.10, top=.85, hspace=.16, wspace=.12)
    for col, (label, start, end, tick_months) in enumerate(EPISODES):
        top, bottom = axes[:, col]
        days = sorted(d for d in exposure if start <= d <= end)
        dates = [date.fromisoformat(d) for d in days]
        for name, color, style in [("F3", "#185678", "-"), ("SPY", "#555555", "--")]:
            base = growth[start, name]
            returns = [growth[d, name] / base - 1 for d in days]
            top.plot(dates, returns, color=color, ls=style, lw=1.55, label=name)
        bottom.plot(dates, [exposure[d] for d in days], color="#185678", lw=1.4)
        top.set_title(label, fontsize=11, loc="left", fontweight="bold")
        top.axhline(0, color="#888888", lw=.6)
        bottom.set_ylim(0, 1.05)
        bottom.set_yticks([0, .25, .5, .75, 1])
        top.set_ylim(-.37, .07)
        top.set_yticks([-.3, -.2, -.1, 0])
        bottom.xaxis.set_major_locator(mdates.MonthLocator(bymonth=tick_months))
        bottom.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
        for ax in [top, bottom]:
            ax.set_xlim(dates[0], dates[-1])
            ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
            ax.grid(axis="y", color="#dbdfe1", lw=.55)
            ax.spines[["top", "right"]].set_visible(False)
            ax.tick_params(labelsize=8)
            if col == 0:
                ax.axvspan(date(2020, 2, 19), date(2020, 3, 23), color="#dbe3e8", alpha=.55, zorder=0)
    axes[0, 0].set_ylabel("Cumulative return", fontsize=9)
    axes[1, 0].set_ylabel("F3 in stocks", fontsize=9)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="upper center", ncol=2,
               frameon=False, fontsize=9, bbox_to_anchor=(.52, 1.01))
    fig.savefig(FIGURES / "two_selloffs.png", dpi=400, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
