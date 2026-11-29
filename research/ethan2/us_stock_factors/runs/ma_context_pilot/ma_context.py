"""Fixed tests of whether the 200-day price screen helps different stock types."""

import random
from collections import Counter

from analyze import REGIMES, market_regime, ranks, tail_weights, weighted
from combinations import METRICS, clean, downside, gated_weights, paired_stats


CONTEXTS = ("momentum_12_1", "weekly_autocorr")
GROUPS = ("low", "middle", "high")
SPLIT = "2020-01"
FIELDS = ("profitability", "sma200", *CONTEXTS)
CONTEXT_METRICS = (*METRICS, "global_hit")


def block_draws(count):
    rng = random.Random(585)
    draws = []
    for _ in range(1000):
        indices = []
        for _ in range((count + 5) // 6):
            start = rng.randrange(count)
            indices.extend((start + offset) % count for offset in range(6))
        draws.append(indices[:count])
    return draws


def compare_rules(members, global_losers):
    factors = {key: {row["stock_id"]: row[key] for row in members} for key in FIELDS[:2]}
    outcomes = {row["stock_id"]: row["forward_return"] for row in members if clean(row["forward_return"])}
    result = {
        "eligible": len(members), "observed": len(outcomes),
        "missing": dict(Counter(row["return_status"] for row in members if not clean(row["forward_return"]))),
        "metrics": {label: dict.fromkeys(CONTEXT_METRICS) for label in ("sma", "profit")},
    }
    if len(outcomes) < 10:
        return result
    losers = tail_weights(outcomes, .1)
    losses = {sid: float(value < 0) for sid, value in outcomes.items()}
    for label in result["metrics"]:
        if label == "profit":
            profits = factors["profitability"]
            weak = tail_weights(profits, .1)
            strong = tail_weights({sid: -score for sid, score in profits.items()}, .1)
        else:
            rule = ("profitability", "sma200")
            weak = gated_weights(factors, rule)
            strong = gated_weights(factors, rule, top=True)
        metrics = downside(weak, strong, outcomes, losers, losses)
        metrics["global_hit"] = weighted(global_losers, weak)
        result["metrics"][label] = metrics
    return result


class MovingAverageContexts:
    def __init__(self):
        self.monthly = []

    def observe(self, month, market, rows):
        matched = [row for row in rows if all(clean(row[key]) for key in FIELDS)]
        outcomes = {row["stock_id"]: row["forward_return"] for row in matched if clean(row["forward_return"])}
        global_losers = tail_weights(outcomes, .1)
        data = {"all_stocks": compare_rules(matched, global_losers)}
        for field in CONTEXTS:
            rank = ranks({row["stock_id"]: row[field] for row in matched})
            groups = {group: [] for group in GROUPS}
            for row in matched:
                groups[GROUPS[int(3 * rank[row["stock_id"]])]].append(row)
            for group, members in groups.items():
                data[f"{field}:{group}"] = compare_rules(members, global_losers)
        self.monthly.append(dict(month=str(month), regime=market_regime(market), groups=data))

    def results(self):
        summary, coverage = [], []
        for period in ("full", "early", "later"):
            months = [row for row in self.monthly if period == "full" or
                      (row["month"] < SPLIT) == (period == "early")]
            if not months:
                continue
            draws = block_draws(len(months))
            for regime in REGIMES:
                indices = [i for i, row in enumerate(months) if regime == "all" or row["regime"] == regime]
                for name in months[0]["groups"]:
                    records = [row["groups"][name] for row in months]
                    scope = dict(period=period, regime=regime, group=name)
                    missing = Counter()
                    for i in indices:
                        missing.update(records[i]["missing"])
                    coverage.append(dict(
                        **scope, months=len(indices), eligible=sum(records[i]["eligible"] for i in indices),
                        observed=sum(records[i]["observed"] for i in indices), missing=dict(missing)))
                    row = dict(scope)
                    for metric in CONTEXT_METRICS:
                        combo, base = metric_series(records, metric)
                        row[metric] = paired_stats(combo, base, indices, draws)
                    summary.append(row)
                for field in CONTEXTS:
                    row = dict(period=period, regime=regime, group=f"{field}:high_minus_low")
                    for metric in CONTEXT_METRICS:
                        deltas = []
                        for group in ("high", "low"):
                            records = [entry["groups"][f"{field}:{group}"] for entry in months]
                            combo, base = metric_series(records, metric)
                            deltas.append([a - b if a is not None and b is not None else None
                                           for a, b in zip(combo, base, strict=True)])
                        row[metric] = paired_stats(*deltas, indices, draws)
                    summary.append(row)
        return summary, [], coverage


def metric_series(records, metric):
    return [[record["metrics"][label][metric] for record in records] for label in ("sma", "profit")]
