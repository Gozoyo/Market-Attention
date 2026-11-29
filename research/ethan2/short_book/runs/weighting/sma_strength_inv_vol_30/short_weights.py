"""Rank short candidates and allocate a fixed gross budget subject to per-name caps."""

import math
import statistics


VOL_WEIGHTINGS = ("inv_vol", "strength_inv_vol")
WEIGHTINGS = ("equal", "cap", "rank", "strength", "rank_cap", *VOL_WEIGHTINGS)
COUNTS = (20, 30, 45)
GROSS = .60
NAME_CAP = 1 / 30


def context_ranking(candidates, prices, selection):
    matched = [row for row in candidates if str(row.symbol.id) in prices]
    weak = sorted(matched, key=lambda row: (prices[str(row.symbol.id)][0], str(row.symbol.id)))
    weak = weak[:len(weak) // 3]
    gate = sorted(weak, key=lambda row: (row.profitability, str(row.symbol.id)))
    gate = gate[:math.ceil(len(gate) / 5)]
    if selection == "sma":
        score = {row.symbol: prices[str(row.symbol.id)][1] for row in gate}
        gate.sort(key=lambda row: (score[row.symbol], str(row.symbol.id)))
    else:
        score = {row.symbol: row.profitability for row in gate}
    return gate, score, len(matched)


def target_weights(selection, scores, weighting, volatility=None):
    variables = list(selection)
    if not variables:
        return {}
    raw = strengths(variables, scores, weighting)
    if weighting in VOL_WEIGHTINGS:
        raw = inverse_volatility(raw, volatility or {})
    return capped_weights(raw, GROSS, NAME_CAP)


def strengths(variables, scores, weighting):
    use_strength = weighting in ("strength", "strength_inv_vol")
    if use_strength and len(scores) >= 2:
        center = statistics.median(scores.values())
        q25, _, q75 = statistics.quantiles(scores.values(), method="inclusive")
        spread = max(q75 - q25, 1e-10)
    else:
        center, spread = 0.0, 1.0
    output = {}
    for index, candidate in enumerate(variables):
        weight = 1.0
        if weighting in ("rank", "rank_cap"):
            weight *= 2.0 - index / max(len(variables) - 1, 1)
        if weighting in ("cap", "rank_cap"):
            weight *= math.sqrt(candidate.market_cap)
        if use_strength:
            weight *= 1.0 + min(2.0, max(0.0, (center - scores[candidate.symbol]) / spread))
        output[candidate.symbol] = weight
    return output


def inverse_volatility(raw, volatility):
    valid = {symbol: value for symbol, value in volatility.items()
             if symbol in raw and math.isfinite(value) and value > 0}
    if not valid:
        return raw
    fallback = statistics.median(valid.values())
    return {symbol: weight / valid.get(symbol, fallback) for symbol, weight in raw.items()}


def capped_weights(raw, budget, cap):
    """Redistribute unused weight until each name is within the cap."""
    free = dict(raw)
    allocated = {}
    budget = min(budget, cap * len(raw))
    while free and budget > 0:
        denominator = sum(free.values())
        shares = {symbol: budget * weight / denominator for symbol, weight in free.items()}
        capped = {symbol for symbol, share in shares.items() if share > cap}
        if not capped:
            allocated.update(shares)
            break
        for symbol in capped:
            allocated[symbol] = cap
            budget -= cap
            del free[symbol]
    return allocated
