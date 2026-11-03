"""Version 4.1 tables and chart from the QuantConnect backtests (docs/12_version_4_1_drop_the_switch.md).

Inputs, both written from the QC backtest results:
  qc_runs.csv           one row per backtest: the algorithm's own statistics and QC's statistics
  qc_monthly_cont.csv   month-end equity of the 2015-2026 runs, read from QC's equity and benchmark charts

Usage: python -B qc41_report.py RESULTS_ROUND4_1 FIG_DIR"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_charts import plt, BLUE, AQUA, INK, INK2, ORANGE  # noqa: E402

WIN = ["IS", "A", "B", "C", "covid", "liberation", "cont"]
WIN_NAME = {"IS": "Training 2015–2019", "A": "A 2024H1", "B": "B 2021", "C": "C 2026", "covid": "Covid", "liberation": "Liberation Day",
          "cont": "2015–2026 continuous"}


def main():
    res, figs = Path(sys.argv[1]), Path(sys.argv[2])
    r = pd.read_csv(res / "qc_runs.csv")
    r[["cfg", "win"]] = r.run.str.split("@", expand=True)
    cols = ["total_return", "cagr", "sharpe", "max_dd", "underwater_months", "daily_vol", "avg_exposure",
            "trade_days_per_year", "annual_traded_x_nav"]
    rows = []
    for w in WIN:
        for c in ("off_b2", "frozen", "off_b1"):
            x = r[(r.cfg == c) & (r.win == w)]
            if len(x):
                rows.append({"window": w, "config": c, **x.iloc[0][cols].to_dict(),
                             "spy_total_return": x.iloc[0].spy_total_return, "spy_sharpe": x.iloc[0].spy_sharpe,
                             "spy_max_dd": x.iloc[0].spy_max_dd})
    t = pd.DataFrame(rows)
    t.to_csv(res / "windows_v41_vs_frozen.csv", index=False, float_format="%.4f")

    m = pd.read_csv(res / "qc_monthly_cont.csv", index_col=0)
    m.index = pd.PeriodIndex(m.index, freq="M").to_timestamp("M")
    nav = (1 + m).cumprod()
    yr = (1 + m).groupby(m.index.year).prod() - 1
    yr["v41_minus_frozen"] = yr.v41 - yr.frozen
    yr.to_csv(res / "calendar_years_cont.csv", float_format="%.4f")

    fig, (ax, bx) = plt.subplots(2, 1, figsize=(8.6, 6.0), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
    lab = {"v41": "Version 4.1 (no switch)", "frozen": "Round 4 frozen version (with switch)", "spy": "SPY"}
    for s, c, ls in (("v41", BLUE, "-"), ("frozen", ORANGE, "-"), ("spy", AQUA, "--")):
        ax.plot(nav.index, nav[s], color=c, linestyle=ls, linewidth=1.5, label=f"{lab[s]} {nav[s].iloc[-1]:.1f}x")
        dd = 1 - nav[s] / np.maximum.accumulate(np.maximum(nav[s], 1.0))
        bx.plot(dd.index, -dd, color=c, linestyle=ls, linewidth=1.2)
    for a in (ax, bx):
        a.axvline(pd.Timestamp("2020-01-01"), color=INK2, linewidth=0.8, linestyle=":")
    ax.text(pd.Timestamp("2020-02-01"), 0.97, "Training ends; run once only after this", transform=ax.get_xaxis_transform(), fontsize=8,
            color=INK2, va="top")
    ax.set_yscale("log")
    ax.set_yticks([1, 2, 3, 4, 6])
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_minor_formatter(plt.NullFormatter())
    ax.set_ylabel("NAV (log scale, month-end)")
    ax.set_title("Version 4.1, QuantConnect backtest (2015-01 to 2026-10, 10 bp per side)", loc="left", color=INK, fontsize=11)
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    bx.set_ylabel("Drawdown (month-end)")
    bx.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    fig.tight_layout()
    fig.savefig(figs / "fig11_v41_qc_2015.png", dpi=160)
    plt.close(fig)
    print(t.round(3).to_string(index=False))
    print(yr.round(3).to_string())


if __name__ == "__main__":
    main()
