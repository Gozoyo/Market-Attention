"""Round 5 stage 0: does an ETF trend sleeve diversify version 4.1? Monthly returns from the QuantConnect
backtests (results_round5/qc_*_monthly.csv), nothing after 2019.

For each period: stats of 4.1, each sleeve and fixed mixes (rebalanced monthly), the correlation with 4.1, and
an inverse-volatility mix (weights from the trailing 12 months, so they are known in advance).

Usage: python -B combo_round5.py RESULTS_ROUND5 FF3_MONTHLY_CSV"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

MIXES = (1.0, 0.8, 0.7, 0.6, 0.5)


def ff_rf(path):
    df = pd.read_csv(path, skiprows=3, index_col=0)
    df.index = df.index.astype(str).str.strip()
    df = df[pd.to_numeric(df.index, errors="coerce").notna() & (df.index.str.len() == 6)]
    df.index = pd.PeriodIndex([f"{s[:4]}-{s[4:]}" for s in df.index.astype(str)], freq="M").astype(str)
    return df["RF"].astype(float) / 100


def stats(x, rf):
    ex = x - rf.reindex(x.index)
    w = (1 + x).cumprod()
    return {"cagr": w.iloc[-1] ** (12 / len(x)) - 1, "vol": x.std() * np.sqrt(12),
            "sharpe": ex.mean() / ex.std() * np.sqrt(12), "max_dd_monthly": (1 - w / w.cummax()).max()}


def main():
    res = Path(sys.argv[1])
    rf = ff_rf(sys.argv[2])
    sl = pd.read_csv(res / "qc_trend_sleeve_monthly.csv", index_col=0)
    eq = {"2015_2019": pd.read_csv(res / "qc_v41_IS_monthly.csv", index_col=0).v41}
    if (res / "qc_v41_pre_monthly.csv").exists():
        eq["2009_2014"] = pd.read_csv(res / "qc_v41_pre_monthly.csv", index_col=0).v41.iloc[1:]
    rows = []
    for per, e in eq.items():
        for s in sl.columns:
            t = sl[s].reindex(e.index)
            r = {"period": per, "sleeve": s, "corr": e.corr(t)}
            for w in MIXES:
                st = stats(w * e + (1 - w) * t, rf)
                r.update({f"{k}_{int(w * 100)}": v for k, v in st.items()})
            st = stats(t, rf)
            r.update({f"{k}_sleeve": v for k, v in st.items()})
            # inverse-vol mix from trailing 12 months (sleeve history goes back to 2007-06)
            full = pd.concat(list(eq.values())).sort_index()
            full = full[~full.index.duplicated()]
            ve = full.rolling(12).std().shift(1).reindex(e.index)
            vt = sl[s].rolling(12).std().shift(1).reindex(e.index)
            we = (1 / ve) / (1 / ve + 1 / vt)
            mix = (we * e + (1 - we) * t).dropna()
            st = stats(mix, rf)
            r.update({f"{k}_invvol": v for k, v in st.items()})
            r["invvol_equity_weight"] = we.mean()
            rows.append(r)
    out = pd.DataFrame(rows)
    out.to_csv(res / "trend_sleeve_combos.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 250)
    for per in out.period.unique():
        x = out[out.period == per].set_index("sleeve")
        print(f"\n== {per}")
        cols = ["corr", "sharpe_sleeve", "cagr_sleeve", "max_dd_monthly_sleeve"] + [f"sharpe_{int(w * 100)}" for w in MIXES] + \
               ["sharpe_invvol", "invvol_equity_weight"]
        print(x[cols].round(3).to_string())
        cols = [f"cagr_{int(w * 100)}" for w in MIXES] + ["cagr_invvol"] + [f"max_dd_monthly_{int(w * 100)}" for w in MIXES] + ["max_dd_monthly_invvol"]
        print(x[cols].round(3).to_string())


if __name__ == "__main__":
    main()
