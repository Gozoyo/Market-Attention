"""Analyze a monthly US common-stock panel. Run with Python 3.10+."""
import argparse
import csv
import itertools
import math
import random
import statistics as st
from collections import defaultdict
from pathlib import Path

FACTORS = ("dollar_volume", "profitability", "low_accruals")
MIN_MONTHS = (24, 36, 60)
REGIMES = ("all", "up", "down")


def market_regime(market_return):
    if market_return > 0:
        return "up"
    if market_return < 0:
        return "down"
    return None


def number(s):
    if s is None or s == "":
        return None
    value = float(s)
    if not math.isfinite(value):
        raise ValueError(f"Expected a finite number or blank, got {s}")
    return value


def ranks(values):
    """Midranks on (0, 1), with identical values assigned identical ranks."""
    ordered = sorted(values, key=values.get)
    result = {}
    start = 0
    for _, group in itertools.groupby(ordered, key=values.get):
        ids = list(group)
        score = (start + len(ids) / 2) / len(ordered)
        result.update(dict.fromkeys(ids, score))
        start += len(ids)
    return result


def tail_weights(values, fraction):
    """Fractional membership at ties gives each tail exactly its target mass."""
    weights = {}
    slots = len(values) * fraction
    start = 0
    for _, group in itertools.groupby(sorted(values, key=values.get), key=values.get):
        ids = list(group)
        weights.update(dict.fromkeys(ids, max(0., min(1., (slots-start)/len(ids)))))
        start += len(ids)
    return weights


def weighted(values, weights):
    ids = values.keys() & weights.keys()
    denom = sum(weights[i] for i in ids)
    if denom:
        return sum(values[i] * weights[i] for i in ids) / denom


def spearman(pairs):
    x, y = zip(*pairs)
    b = ranks(dict(enumerate(y)))
    # Index by original observation, since rank dictionaries are value-ordered.
    a = ranks(dict(enumerate(x)))
    if len(set(a.values())) > 1 and len(set(b.values())) > 1:
        return st.correlation([a[i] for i in range(len(x))], [b[i] for i in range(len(y))])


def write(path, rows, fields):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fields)
        writer.writeheader()
        writer.writerows(rows)


def monthly_test(factors, returns):
    weak = tail_weights(factors, .1)
    strong = tail_weights({i: -x for i, x in factors.items()}, .1)
    middle = {i: max(0., 1-weak[i]-strong[i]) for i in factors}
    # Outcomes are ranked against all observed peers, including missing-factor names.
    losers = tail_weights(returns, .1)
    low_return = weighted(returns, weak)
    mid_return = weighted(returns, middle)
    return dict(hit=weighted(losers, weak),
                gap=low_return-mid_return if None not in (low_return, mid_return) else None,
                loss=weighted({i: float(r < 0) for i, r in returns.items()}, weak),
                peer_loss=st.mean(r < 0 for r in returns.values()))


def main(panel, out, factors=FACTORS):
    out.mkdir(parents=True, exist_ok=True)
    histories = defaultdict(list)
    months = defaultdict(dict)
    markets = {}
    with panel.open(newline="") as f:
        for row in csv.DictReader(f):
            month, sid = row["month"], row["stock_id"]
            if not sid or sid in months[month]:
                raise ValueError(f"Missing or duplicate ID in {month}: {sid}")
            market = number(row["market_return"])
            if market is None or markets.setdefault(month, market) != market:
                raise ValueError(f"Invalid benchmark in {month}")
            months[month][sid] = {k: number(row[k]) for k in (*factors, "market_cap", "forward_return")}
    if not months:
        raise ValueError("Empty panel")
    from datetime import date
    dates = sorted(months)
    ordinals = [d.year*12+d.month for d in (date.fromisoformat(m+"-01") for m in dates)]
    if any(b-a!=1 for a,b in zip(ordinals,ordinals[1:])):
        raise ValueError("Missing signal month")
    monthly, stock, coverage = [], [], []
    for month in dates:
        names = months.pop(month)
        regime = market_regime(markets[month])
        caps = ranks({i: r["market_cap"] for i, r in names.items() if (r["market_cap"] or 0)>0})
        groups = {"all": names.keys()}
        for k, label in enumerate(("small", "mid", "large")):
            groups[label] = [i for i, rank in caps.items() if int(3*rank)==k]
        for size, ids in groups.items():
            outcomes = {i:names[i]["forward_return"] for i in ids if names[i]["forward_return"] is not None}
            for factor in factors:
                vals = {i:names[i][factor] for i in ids if names[i][factor] is not None}
                matched = vals.keys() & outcomes.keys()
                key = dict(month=month, size=size, factor=factor)
                coverage.append(dict(**key, eligible=len(ids), with_factor=len(vals),
                                     with_return=len(outcomes), matched=len(matched)))
                if size == "all":
                    scores = ranks(vals)
                    for i in matched:
                        pair = (scores[i], outcomes[i]-markets[month])
                        histories[i, factor, "all"].append(pair)
                        if regime:
                            histories[i, factor, regime].append(pair)
                if len(vals)>=10 and len(outcomes)>=10:
                    monthly.append(dict(**key, market_return=markets[month], **monthly_test(vals, outcomes)))
    for (sid, factor, regime), pairs in sorted(histories.items()):
        stock.append(dict(stock_id=sid, factor=factor, regime=regime, months=len(pairs),
                          rho=spearman(pairs) if len(pairs)>=min(MIN_MONTHS) else None))
    summary = []
    for factor in factors:
        for regime in REGIMES:
            records = [r for r in stock if r["factor"] == factor and r["regime"] == regime]
            for minimum in MIN_MONTHS:
                eligible = [r for r in records if r["months"] >= minimum]
                vals = [r["rho"] for r in eligible if r["rho"] is not None]
                summary.append(dict(factor=factor, regime=regime, minimum_months=minimum,
                                    eligible=len(eligible), defined=len(vals),
                                    median_rho=st.median(vals) if vals else None,
                                    positive_share=st.mean(x>0 for x in vals) if vals else None))
    # Resample calendar blocks jointly, then condition on the observed market direction.
    rng = random.Random(585)
    length = len(dates)
    block = min(6, length)
    draws = []
    for _ in range(1000):
        idx = []
        while len(idx)<length:
            start = rng.randrange(length)
            idx.extend((start+j)%length for j in range(block))
        draws.append(idx[:length])
    downside = []
    by_group = defaultdict(dict)
    for row in monthly:
        by_group[row["size"], row["factor"]][row["month"]] = row
    for size, factor in itertools.product(("all", "large", "mid", "small"), factors):
        rows = by_group[size, factor]
        for regime in REGIMES:
            for metric in ("hit","gap","loss","peer_loss"):
                vals = [rows.get(m,{}).get(metric) if regime=="all" or
                        market_regime(markets[m]) == regime else None for m in dates]
                valid = [v for v in vals if v is not None]
                sims = []
                if len(valid)>=2 and length>block:
                    for draw in draws:
                        sample = [vals[i] for i in draw if vals[i] is not None]
                        if sample:
                            sims.append(sum(sample)/len(sample))
                bounds = st.quantiles(sims,n=40,method="inclusive") if len(sims)>1 else []
                downside.append(dict(size=size,factor=factor,regime=regime,metric=metric,months=len(valid),
                                     mean=st.mean(valid) if valid else None,
                                     lower95=bounds[0] if bounds else None, upper95=bounds[-1] if bounds else None))
    for name,rows,fields in (
        ("coverage",coverage,"month size factor eligible with_factor with_return matched"),
        ("per_stock",stock,"stock_id factor regime months rho"),
        ("correlations",summary,"factor regime minimum_months eligible defined median_rho positive_share"),
        ("monthly",monthly,"month size factor market_return hit gap loss peer_loss"),
        ("downside",downside,"size factor regime metric months mean lower95 upper95")):
        write(out/(name+".csv"),rows,fields.split())


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("panel",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--factors", nargs="+", default=FACTORS)
    args=p.parse_args()
    main(args.panel,args.out,args.factors)
