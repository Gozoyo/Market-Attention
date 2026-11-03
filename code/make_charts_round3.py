"""Round 3 figures. Usage: python -B make_charts_round3.py RESULTS_ROUND3_DIR OUT_DIR DATA_DIR

Buy-and-hold benchmarks for the 2000-2014 appendix are rebuilt from the panel (round3.py only
keeps appendix daily returns for the rotation strategies)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_charts import plt, BLUE, ORANGE, AQUA, VIOLET, INK, INK2  # noqa: E402  (shared style)

LABEL = {"B_MegaCap10_Mom126_M": "B mega-cap + switch", "A_MegaCap10_EW_M": "A mega-cap rotation",
         "BH_QQQ": "QQQ", "BH_SPY": "SPY", "BH_RSP": "RSP equal weight (listed 2003-05)"}


def curves(rets, names, suffix, fname, title, out, log=True):
    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    cols = [BLUE, ORANGE, VIOLET, AQUA]
    ends = []
    for c, n in zip(cols, names):
        r = rets[f"{n}@10bp@{suffix}"].dropna()
        nav = (1 + r).cumprod()
        dashed = n.startswith("BH_")
        ax.plot(nav.index, nav.values, color=c, linewidth=1.5, linestyle="--" if dashed else "-", label=LABEL[n])
        ends.append([np.log(nav.iloc[-1]), f"{LABEL[n]} {nav.iloc[-1]:.1f}x", nav.index[-1]])
    ends.sort()
    for k in range(1, len(ends)):
        ends[k][0] = max(ends[k][0], ends[k - 1][0] + 0.09)
    for y, text, x in ends:
        ax.annotate(text, (x, np.exp(y)), xytext=(4, 0), textcoords="offset points", fontsize=8, color=INK2, va="center")
    if log:
        ax.set_yscale("log")
    ax.set_ylabel("NAV (log scale, after 10 bp one-way)")
    ax.set_title(title, loc="left", color=INK, fontsize=11)
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    ax.margins(x=0.14)
    fig.tight_layout()
    fig.savefig(out / fname, dpi=160)
    plt.close(fig)


def main(res, out, data):
    res, out = Path(res), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rets = pd.read_csv(res / "daily_net_returns.csv.gz", index_col=0, parse_dates=True)
    from engine import Market
    m = Market(data)
    for tk in ("SPY", "RSP"):
        col = f"BH_{tk}@10bp@appendix_2000_2014"
        if col not in rets:
            px = pd.Series(m.close_ffill[:, m.idx(tk)], index=m.dates).loc["2000-01-03":"2014-12-31"]
            r = px.pct_change(fill_method=None).fillna(0)
            rets[col] = r.reindex(rets.index)
    curves(rets, ["B_MegaCap10_Mom126_M", "A_MegaCap10_EW_M", "BH_QQQ", "BH_SPY"], "continuous_2015",
           "fig5_round3_2015.png", "Round 3: mega-cap rotation, 2015-01 to 2026-10 (parameters from 2015–2019 only)", out)
    curves(rets, ["B_MegaCap10_Mom126_M", "A_MegaCap10_EW_M", "BH_SPY", "BH_RSP"], "appendix_2000_2014",
           "fig6_round3_2000_2014.png", "The same rules on 2000–2014: mega-cap rotation fails for years after the tech bust", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
