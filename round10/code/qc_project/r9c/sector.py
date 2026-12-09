"""Round 9 stage C: sector-diversified book for F1 (Round 9 stage C protocol, sections 2 and 3).

Pure functions: numpy / pandas and the engine's own factor_lib only, no platform calls, so they can be tested
locally with made-up data. Symbols are any hashable objects (QC Symbol on the platform, strings in the tests).
"""
import math

import numpy as np

from factor_lib import _number, _ratio, _records, _stamp, rank_scores

SECTORS = [101, 102, 103, 104, 205, 206, 207, 308, 309, 310, 311]
FIN = 103
# The six versions, fixed before any run (protocol section 3). alloc: sector share by dollar volume ("dv") or by
# SPY constituent weight ("spy"); within: split inside a sector by dollar volume, composite score or equally.
VERSIONS = {
    "S2": dict(sectors=SECTORS, alloc="dv", within="dv", n=20),
    "S1": dict(sectors=SECTORS, alloc="spy", within="dv", n=20),
    "S3": dict(sectors=[311, 308, 205, 206, 207], alloc="dv", within="dv", n=20),
    "S2w": dict(sectors=SECTORS, alloc="dv", within="score", n=20),
    "S2e": dict(sectors=SECTORS, alloc="dv", within="eq", n=20),
    "S2n15": dict(sectors=SECTORS, alloc="dv", within="dv", n=15),
    "S3n15": dict(sectors=[311, 308, 205, 206, 207], alloc="dv", within="dv", n=15),
    # Amendment 2 (2026-12-05), exploration round. within "mix": inside a sector, 0.5 x share of dollar volume
    # (amount) + 0.25 x share of GP/A pool rank + 0.25 x share of low-accruals pool rank; "qual": the two quality ranks
    # only, half each. floor=0: no "at least one name per sector"; a sector with no slot is not held that month.
    "S2h": dict(sectors=SECTORS, alloc="dv", within="mix", n=20),
    "S2q": dict(sectors=SECTORS, alloc="dv", within="qual", n=20),
    "S2n15x": dict(sectors=SECTORS, alloc="dv", within="dv", n=15, floor=0),
    # Amendment 3 (2026-12-05): the S2h split inside a sector on the other three cells of the grid
    # (sectors x number of names); everything else as in S2n15, S3 and S3n15.
    "S2n15h": dict(sectors=SECTORS, alloc="dv", within="mix", n=15),
    "S3h": dict(sectors=[311, 308, 205, 206, 207], alloc="dv", within="mix", n=20),
    "S3n15h": dict(sectors=[311, 308, 205, 206, 207], alloc="dv", within="mix", n=15),
    # Amendment 5 (2026-12-08), exploration only: S2n15 with the sector shares given from outside (cfg["ext"], set by
    # the engine each month from r9c/sector_ml.py). "eq": equal over the sectors whose ETF is eligible; "en": the
    # Elastic Net rank budget over the same sectors. A sector with share 0 gets no slot and is not held.
    "S2n15eq": dict(sectors=SECTORS, alloc="eq", within="dv", n=15),
    "S2n15en": dict(sectors=SECTORS, alloc="en", within="dv", n=15),
}


def sector_code(value):
    """Morningstar sector code as an int if it is one of the 11 sectors, else 0 (= no label)."""
    try:
        code = int(value)
    except (TypeError, ValueError, OverflowError):
        return 0
    return code if code in SECTORS else 0


def pool_size(slots):
    """ceil(slots * 10 / 3): F1's 50-for-15 ratio."""
    return (10 * slots + 2) // 3


def allot(p, n_total, avail, floor=1):
    """Largest-remainder slots with at least `floor` per sector (protocol 2.4; floor=0 is amendment 2's S2n15x).

    p: {sector: share}, shares sum to 1. avail: {sector: number of selectable names}. Returns {sector: slots}.
    """
    secs = sorted(p)
    q = {s: n_total * p[s] for s in secs}
    n = {s: min(avail[s], max(floor, int(math.floor(q[s] + 1e-9)))) for s in secs}
    while sum(n.values()) > n_total:
        cands = [s for s in secs if n[s] >= 2]
        if not cands:
            break
        s = min(cands, key=lambda s: (q[s] - n[s], p[s], -s))      # most over-allotted; then smaller p, larger code
        n[s] -= 1
    while sum(n.values()) < n_total:
        cands = [s for s in secs if n[s] < avail[s]]
        if not cands:
            break
        s = max(cands, key=lambda s: (q[s] - n[s], p[s], -s))      # largest remainder; then larger p, smaller code
        n[s] += 1
    return n


def plan(cfg, ranked, sec, dv_sector, spy_sector, prev_p=None):
    """Sector shares, slots and candidate pools for one month (protocol 2.3 to 2.5, before any fundamentals).

    ranked: eligible names by dollar volume, share classes already deduplicated. sec: {symbol: sector code}.
    dv_sector / spy_sector: {sector: summed dollar volume / summed SPY weight} of labelled names.
    prev_p: last month's shares, used only when alloc is "spy" and this month's list carries no weights.
    """
    names = {s: [x for x in ranked if sec.get(x, 0) == s] for s in cfg["sectors"]}
    included = [s for s in cfg["sectors"] if names[s]]
    src = cfg["alloc"]
    if src in ("eq", "en"):
        # Amendment 5: shares from outside. Sectors with no eligible name or with share 0 drop out below, exactly as
        # a sector with no dollar volume does; the rest is rescaled to 100%.
        if cfg.get("ext") is None:
            raise ValueError("this version needs the sector shares in cfg[\"ext\"]")
        base = {s: float(cfg["ext"].get(s, 0.0) or 0.0) for s in included}
    elif src == "spy":
        base = {s: float(spy_sector.get(s, 0.0) or 0.0) for s in included}
        if sum(base.values()) <= 0:
            if prev_p:
                base, src = {s: float(prev_p.get(s, 0.0)) for s in included}, "spy_prev"
            else:
                base, src = {s: float(dv_sector.get(s, 0.0) or 0.0) for s in included}, "spy_dv"
    else:
        base = {s: float(dv_sector.get(s, 0.0) or 0.0) for s in included}
    included = [s for s in included if base[s] > 0]
    total = sum(base[s] for s in included)
    if not included or total <= 0:
        return None
    p = {s: base[s] / total for s in included}
    avail = {s: len(names[s]) for s in included}
    if cfg.get("floor", 1):
        slots = allot(p, cfg["n"], avail)
    else:
        # Amendment 2: no minimum. Sectors left without a slot are dropped and the shares rescaled to 100%.
        full = allot(p, cfg["n"], avail, 0)
        included = [s for s in included if full[s] > 0]
        total = sum(p[s] for s in included)
        p_all, p = p, {s: p[s] / total for s in included}
        slots = {s: full[s] for s in included}
        avail = {s: avail[s] for s in included}
        pools = {s: names[s][:pool_size(slots[s])] for s in included}
        return dict(p=p, slots=slots, pools=pools, avail=avail, src=src, p_all=p_all, slots_all=full)
    pools = {s: names[s][:pool_size(slots[s])] for s in included}
    return dict(p=p, slots=slots, pools=pools, avail=avail, src=src)


def union_pool(plan_, ranked):
    """All candidate pools together, in overall dollar-volume order."""
    keep = set(x for pool in plan_["pools"].values() for x in pool)
    return [x for x in ranked if x in keep]


def roa(entry, signal_time):
    """Trailing-twelve-month net income / total assets from the same statement record compute_factors uses for GP/A
    (the latest record visible on the signal date). NaN when either number is missing or assets <= 0."""
    records = _records(entry or {}, _stamp(signal_time))
    if not records:
        return np.nan
    current = records[-1]
    return _ratio(_number(current.get("net_income_ttm")), _number(current.get("assets")))


def capped(raw, cap=0.20):
    """The engine's proportional cap / redistribution (copied verbatim); an infeasible remainder stays cash."""
    w = np.asarray(raw, dtype=float).copy()
    if not len(w) or not np.isfinite(w).all() or (w < 0).any() or w.sum() <= 0:
        return np.zeros(len(w))
    w /= w.sum()
    for _ in range(50):
        over = w > cap + 1e-12
        if not over.any():
            break
        excess = (w[over] - cap).sum()
        w[over] = cap
        free = ~over & (w < cap)
        if not free.any():
            break
        w[free] += excess * w[free] / w[free].sum()
    return w


def buffered(ranked, old, k, buffer):
    """The engine's holdings buffer (copied verbatim): keep old names ranked inside `buffer`, then fill from the top."""
    rank = {s: i for i, s in enumerate(ranked)}
    keep = sorted([s for s in old if rank.get(s, 10**9) < buffer], key=rank.get)[:k]
    fill = [s for s in ranked if s not in keep][:k - len(keep)]
    return sorted(keep + fill, key=rank.get)


def score_pool(raw, pool, weights):
    """Composite score inside one pool: percentile ranks within the pool (missing = 0.5), weighted as in F1."""
    scores = rank_scores(raw, pool)
    total = sum(weights.values())
    full = sum(scores[f] * (w / total) for f, w in weights.items())
    order = sorted(pool, key=lambda s: -float(full[s]))            # stable: ties keep dollar-volume order
    return full, order


def blend(kind, picks, dv, scores, weights):
    """Amendment 2: shares inside one sector as a weighted sum of each holding's share of a column's total.
    The dv column is the dollar volume itself (amount, not rank); every other column is the percentile rank inside
    the sector's pool that the selection used (missing = 0.5). kind "mix": the composite weights as they are
    (0.5 / 0.25 / 0.25); "qual": the non-dv weights only, rescaled (0.5 / 0.5). A column whose total is zero is split
    equally. Returns (shares summing to 1, {symbol: [dv share, gpa rank, accr rank]} for the monthly record)."""
    k = len(picks)
    use = {f: float(w) for f, w in weights.items() if w > 0 and (kind == "mix" or f != "dv")}
    total = sum(use.values())
    out = np.zeros(k)
    for f, w in use.items():
        col = np.array([float(dv[x]) if f == "dv" else float(scores[f][x]) for x in picks], dtype=float)
        tot = col.sum()
        part = col / tot if np.isfinite(col).all() and (col >= 0).all() and tot > 0 else np.full(k, 1.0 / k)
        out += (w / total) * part
    amount = np.array([float(dv[x]) for x in picks], dtype=float)
    parts = {x: [float(amount[i] / amount.sum()), float(scores["gpa"][x]), float(scores["accr"][x])]
             for i, x in enumerate(picks)}
    return [float(v) for v in out], parts


def select(cfg, plan_, raw, weights, dv, old, cap=0.20):
    """Pick names sector by sector and set target weights (protocol 2.5 and 2.7).

    raw: oriented raw factors indexed by symbol (dv, gpa, accr columns at least). weights: composite weights.
    dv: dollar volume by symbol. old: last month's holdings. Returns (book, detail, leftover): book = {symbol: weight
    as a share of the stock portion}; leftover = share that could not be placed under the single-name cap.
    """
    book, detail, leftover = {}, {}, 0.0
    for s in sorted(plan_["p"]):
        pool, k, share = plan_["pools"][s], plan_["slots"][s], plan_["p"][s]
        full, order = score_pool(raw, pool, weights)
        picks = buffered(order, old, k, 2 * k)
        if cfg["within"] == "dv":
            base = [float(dv[x]) for x in picks]
        elif cfg["within"] == "score":
            base = [float(full[x]) for x in picks]
        elif cfg["within"] in ("mix", "qual"):
            base, parts = blend(cfg["within"], picks, dv, rank_scores(raw, pool), weights)
        else:
            base = [1.0] * len(picks)
        inside = capped(base, min(1.0, cap / share))
        for x, v in zip(picks, inside):
            book[x] = float(share * v)
        leftover += float(share * (1.0 - inside.sum()))
        detail[s] = dict(order=order, picks=picks, full=full)
        if cfg["within"] in ("mix", "qual"):
            detail[s]["parts"] = parts
    return book, detail, leftover


def fin_compare(plan_, raw, gpa_original, weights, old):
    """Financial sector only: this month's picks under ROA (raw as given) against the picks the original GP/A column
    would have produced with the same pool, slots and previous holdings (protocol 2.6). None if no financial pool."""
    if FIN not in plan_["pools"]:
        return None
    pool, k = plan_["pools"][FIN], plan_["slots"][FIN]
    _, order = score_pool(raw, pool, weights)
    alt = raw.copy()
    alt.loc[pool, "gpa"] = gpa_original.reindex(pool).to_numpy()
    _, order_alt = score_pool(alt, pool, weights)
    return dict(pool=pool, k=k,
                picks=buffered(order, old, k, 2 * k), picks_alt=buffered(order_alt, old, k, 2 * k),
                top=order[:k], top_alt=order_alt[:k],
                n_roa=int(np.isfinite(raw["gpa"].reindex(pool).to_numpy(dtype=float)).sum()),
                n_gpa=int(np.isfinite(gpa_original.reindex(pool).to_numpy(dtype=float)).sum()),
                n_accr=int(np.isfinite(raw["accr"].reindex(pool).to_numpy(dtype=float)).sum()))
