"""Round 4 data helpers: share-class groups and the daily T-bill rate earned by cash."""
import numpy as np
import pandas as pd

# Two share classes of one issuer that were S&P 500 members at the same time. Only one of each
# group may hold a slot; the class with the larger 63-day dollar volume is kept.
SHARE_CLASSES = [("GOOG", "GOOGL"), ("FOX", "FOXA"), ("FOX-201903", "FOXA-201903"), ("NWS", "NWSA"),
                 ("UA", "UAA"), ("CMCSA", "CMCSK-201512")]


def share_class_group(mkt):
    """Column -> group id (-1 when the column has no sibling class)."""
    g = np.full(mkt.N, -1)
    for k, pair in enumerate(SHARE_CLASSES):
        for tk in pair:
            if tk in mkt.tickers:
                g[mkt.idx(tk)] = k
    return g


def dedupe(order, group):
    """Keep the first column of each share-class group in a ranked list of columns."""
    seen, out = set(), []
    for j in order:
        k = group[j]
        if k >= 0:
            if k in seen:
                continue
            seen.add(k)
        out.append(j)
    return np.array(out, dtype=int)


def tbill_daily(mkt, ff_monthly_csv):
    """Simple daily T-bill return on each trading day of the panel.

    Ken French's monthly RF (1-month T-bill; ICE BofA 1-month index from 2024-06) is spread
    geometrically over the month's trading days, so the days compound to the published month.
    The daily factor file is not used because it rounds RF to 0.01% per day (a 10-16% error at
    2019-2024 rates). Months after the last published month carry the last rate forward."""
    from strategies import load_ff3
    rf = load_ff3(ff_monthly_csv)["RF"] / 100
    per = mkt.dates.to_period("M")
    days = pd.Series(1, index=mkt.dates).groupby(per).transform("count").to_numpy()
    m = pd.Series(rf.reindex(per).to_numpy(), index=mkt.dates).ffill().fillna(0.0).to_numpy()
    return (1 + m) ** (1 / days) - 1
