"""Do stops stop losses for the most-traded large caps? Event study, data through 2019 only.

Universe each day: the 30 S&P 500 members with the highest 63-day average dollar volume (one per issuer).
Events for a stock in that universe:
  gap  k : a one-day return of -k or worse (k = 8%, 10%, 15%)
  trail k: the close falls k below its highest close of the last 126 days, first day of crossing (k = 10% ... 30%)
  rise k : the close is k above its close 63 days earlier, first day of crossing (take-profit check, k = 20% ... 50%)
Forward returns start at the next close (the earliest a stop could fill) and are measured over 5, 21 and 63
days, minus the equal-weight average of the same universe over the same days. A negative mean means selling
at the event would have helped (continuation); a positive mean means it would have hurt (reversal).

Usage: python -B event_study_round5.py DATA_DIR OUT_DIR"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Market  # noqa: E402
from megamomentum import dollar_volume_63  # noqa: E402
from strategies import Panel  # noqa: E402
from universe import dedupe, share_class_group  # noqa: E402

PERIODS = {"2000_2014": ("2000-01-03", "2014-12-31"), "2015_2019": ("2015-01-02", "2019-12-31")}
H = (5, 21, 63)
TOP = 30


def main():
    data, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    m = Market(data)
    pn = Panel.of(m)
    dollar_volume_63(pn)
    group = share_class_group(m)
    P = m.close_ffill
    t_end = m.date_index("2019-12-31")
    R1 = np.full_like(P, np.nan)
    R1[1:] = P[1:] / P[:-1] - 1
    hi126 = pd.DataFrame(P).rolling(126, min_periods=126).max().to_numpy()
    rows = []
    for pname, (s0, s1) in PERIODS.items():
        t0, t1 = m.date_index(s0), m.date_index(s1)
        prev_in = {}
        state = {}
        for t in range(t0, t1 + 1):
            el = pn.eligible(t, 252)
            dv = np.where(el, pn.dv63[t], -np.inf)
            order = np.argsort(-dv, kind="stable")
            order = order[np.isfinite(dv[order])]
            uni = np.array(dedupe(order[:TOP + 10], group)[:TOP])
            for j in uni:
                st = state.setdefault(j, {"trail": set(), "rise": set()})
                ev = []
                r = R1[t, j]
                for k in (0.08, 0.10, 0.15):
                    if np.isfinite(r) and r <= -k:
                        ev.append(f"gap {k:.0%}")
                dd = 1 - P[t, j] / hi126[t, j] if np.isfinite(hi126[t, j]) else np.nan
                for k in (0.10, 0.15, 0.20, 0.25, 0.30):
                    if np.isfinite(dd) and dd >= k and k not in st["trail"]:
                        ev.append(f"trail {k:.0%}")
                        st["trail"].add(k)
                    elif np.isfinite(dd) and dd < k / 2:
                        st["trail"].discard(k)            # re-arm once the stock has recovered half way
                up = P[t, j] / P[t - 63, j] - 1
                for k in (0.20, 0.30, 0.50):
                    if np.isfinite(up) and up >= k and k not in st["rise"]:
                        ev.append(f"rise {k:.0%}")
                        st["rise"].add(k)
                    elif np.isfinite(up) and up < k / 2:
                        st["rise"].discard(k)
                for e in ev:
                    rec = {"period": pname, "date": m.dates[t], "ticker": m.tickers[j], "event": e}
                    for h in H:
                        a, b = t + 1, t + 1 + h
                        if b > t_end:                     # never read past 2019
                            rec[f"ex{h}"] = np.nan
                            continue
                        rs = P[b, j] / P[a, j] - 1
                        ru = np.nanmean(P[b, uni] / P[a, uni] - 1)
                        rec[f"ex{h}"] = rs - ru
                    rows.append(rec)
    ev = pd.DataFrame(rows)
    ev.to_csv(out / "events.csv.gz", index=False, float_format="%.5f")
    g = ev.groupby(["period", "event"])
    tab = pd.DataFrame({"n": g.size()})
    for h in H:
        x = g[f"ex{h}"]
        tab[f"mean{h}"] = x.mean()
        tab[f"t{h}"] = x.mean() / (x.std() / np.sqrt(x.count()))
        tab[f"neg_share{h}"] = g[f"ex{h}"].apply(lambda s: (s < 0).mean())
    tab = tab.reset_index()
    tab.to_csv(out / "event_summary.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 220)
    print(tab.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
