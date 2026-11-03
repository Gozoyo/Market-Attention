"""Build figures/round5_vol_target.html: the interactive total-volatility-target page.

Reads the QuantConnect daily NAVs in results_round5/daily/ and embeds them (daily returns in basis points,
two base-62 characters per day) in code/round5_viz_template.html. The page re-runs the portfolio layer of
code/round5_portfolio.py in the browser for every target and leverage cap.

Usage: python -B build_round5_viz.py RESULTS_ROUND5 OUT_HTML VARIANTS_JSON
VARIANTS_JSON maps a key to {label, eq, tr, eqS, trS, kind, kindS, notes}; eq/tr name files in daily/.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AL = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def enc_returns(nav, scale):
    r = nav.pct_change().iloc[1:].values
    q = np.clip(np.round(r * scale).astype(int) + 1922, 0, 3843)
    return "".join(AL[v // 62] + AL[v % 62] for v in q)


def enc_level(x, top):
    q = np.clip(np.round(np.asarray(x, dtype=float) * 61 / top).astype(int), 0, 61)
    return "".join(AL[v] for v in q)


def main():
    res, out, variants = Path(sys.argv[1]), Path(sys.argv[2]), json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
    daily = res / "daily"
    spy = pd.read_csv(daily / "spy.csv", index_col=0, parse_dates=True)
    cal = spy.index
    gaps = "".join(np.base_repr(int(g), 36).lower() for g in np.diff(cal.values).astype("timedelta64[D]").astype(int))
    series = {"SPY": {"d0": str(cal[0].date()), "s": enc_returns(spy.nav, 1e4)}}
    cash = pd.read_csv(daily / "cash.csv", index_col=0, parse_dates=True).nav.reindex(cal).ffill()
    series["CASH"] = {"d0": str(cal[0].date()), "s": enc_returns(cash, 1e6), "scale": 1e6}
    names = {v[k] for v in variants.values() for k in ("eq", "tr", "eqS", "trS") if v.get(k)}
    for n in sorted(names):
        df = pd.read_csv(daily / f"{n}.csv", index_col=0, parse_dates=True)
        o = {"d0": str(df.index[0].date()), "s": enc_returns(df.nav, 1e4)}
        if "expo" in df:
            top = 1.5 if df.expo.max() <= 1.5 else 4.0
            o["e"], o["et"] = enc_level(df.expo.values, top), top
        if "gross" in df:
            o["g"] = enc_level(df.gross.values, 4.0)
        series[n] = o
    data = {"cal": gaps, "d0": str(cal[0].date()), "series": series, "variants": variants, "notes": [
        "Rule (protocol 16, section 4): training-period annualized return at least 2 percentage points above SPY, max drawdown no worse than SPY in the training period and in both stress periods, and the neighbours 1% on each side pass too.",
        "Scale k = min(L, σ* ÷ 21-day volatility of the unlevered portfolio), traded only when it moves by more than 0.10. Any cash shortfall is borrowed at the BIL return + 1%. Costs are 10 bp one-way for stocks and 3 bp for futures.",
        "These curves are built from each sleeve's daily QC NAV. The selected point is checked on QC with the full portfolio algorithm, and report 17 gives the differences.",
        "Before BIL listed in May 2007, idle cash on QC earns no interest, so returns for 2000–2007 are slightly understated."]}
    html = (Path(__file__).parent / "round5_viz_template.html").read_text(encoding="utf-8")
    html = html.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    out.write_text(html, encoding="utf-8")
    print(out, round(out.stat().st_size / 1024), "KB")


if __name__ == "__main__":
    main()
