"""Paired tests of five pre-specified combinations on monthly stock observations."""

import itertools
import math
import random
import statistics as st
from collections import defaultdict

from analyze import MIN_MONTHS, REGIMES, market_regime, ranks, spearman, tail_weights, weighted


# Each family ranks exactly the same stocks for every variant.
# A string indicates a single factor. A tuple gates on its first factor and then
# equally weights the ranks of the remaining factors within that gate.
RULES = {
    "earnings_beta": {
        "combo": ("ep", "lowbeta"), "earnings": "ep", "beta": "lowbeta",
    },
    "profit_accruals": {
        "combo": ("profitability", "low_accruals"),
        "profit": "profitability", "accruals": "low_accruals",
    },
    "earnings_beta_growth": {
        "combo": ("ep", "lowbeta", "ag"), "pair": ("ep", "lowbeta"),
        "earnings": "ep", "beta": "lowbeta", "growth": "ag",
    },
    "volatility_earnings_accruals": {
        "combo": ("lowvol", "ep", "low_accruals"), "pair": ("lowvol", "ep"),
        "volatility": "lowvol", "earnings": "ep", "accruals": "low_accruals",
    },
}
VALUE = {
    "combo": ("bm", "shy", "rev21"),
    "pair": ("bm", "shy"),
    "book_to_market": ("bm",),
}
PRIMARY_BASELINES = {
    "earnings_beta": "earnings", "profit_accruals": "profit",
    "earnings_beta_growth": "pair", "volatility_earnings_accruals": "pair",
    "value_payout_reversal": "book_to_market",
}
METRICS = ("hit", "gap", "loss")
MOVING_AVERAGE_DAYS = (20, 50, 100, 200)


def clean(value):
    return value is not None and math.isfinite(value)


def gated_weights(factors, rule, top=False):
    def orient(value):
        return -value if top else value

    primary = {sid: orient(value) for sid, value in factors[rule[0]].items()}
    gate = {sid: weight for sid, weight in tail_weights(primary, .20).items() if weight}
    confirms = [ranks({sid: orient(factors[key][sid]) for sid in gate}) for key in rule[1:]]
    scores = {sid: st.mean(values[sid] for values in confirms) for sid in gate}
    mass = len(primary) * .10
    selected = {}
    for _, same in itertools.groupby(sorted(scores, key=scores.get), key=scores.get):
        ids = list(same)
        group_mass = sum(gate[sid] for sid in ids)
        fraction = min(1.0, max(0.0, mass / group_mass))
        selected.update({sid: gate[sid] * fraction for sid in ids})
        mass -= group_mass * fraction
    return selected


def averaged_rank(factors, keys):
    columns = [ranks(factors[key]) for key in keys]
    return {sid: st.mean(column[sid] for column in columns) for sid in columns[0]}


def downside(weak, strong, outcomes, losers, losses):
    middle = {sid: max(0.0, 1 - weak.get(sid, 0) - strong.get(sid, 0)) for sid in outcomes}
    low, mid = weighted(outcomes, weak), weighted(outcomes, middle)
    return {
        "hit": weighted(losers, weak),
        "gap": low - mid if low is not None and mid is not None else None,
        "loss": weighted(losses, weak),
    }


def paired_stats(a, b, dates_in_regime, draws):
    paired = {i: (a[i], b[i]) for i in dates_in_regime if a[i] is not None and b[i] is not None}
    result = dict(months=len(paired), combo=None, baseline=None, delta=None, lower95=None, upper95=None)
    if not paired:
        return result
    av, bv = zip(*paired.values())
    changes = {i: x-y for i, (x, y) in paired.items()}
    result.update(combo=st.mean(av), baseline=st.mean(bv), delta=st.mean(changes.values()))
    if len(paired) >= 2 and len(a) > 6:
        samples = []
        for draw in draws:
            sample = [changes[i] for i in draw if i in changes]
            if sample:
                samples.append(sum(sample)/len(sample))
        if len(samples) > 1:
            bounds = st.quantiles(samples, n=40, method="inclusive")
            result.update(lower95=bounds[0], upper95=bounds[-1])
    return result


class CombinationStudy:
    def __init__(self, moving_average_days=()):
        self.monthly = []
        self.histories = defaultdict(list)
        if moving_average_days:
            self.families = {
                f"profit_sma{days}": {"combo": ("profitability", f"sma{days}"), "profit": "profitability"}
                for days in moving_average_days
            }
            self.primary_baselines = dict.fromkeys(self.families, "profit")
        else:
            self.families = {**RULES, "value_payout_reversal": VALUE}
            self.primary_baselines = PRIMARY_BASELINES

    def observe(self, month, market, rows):
        regime = market_regime(market)
        data = {}
        for family, variants in self.families.items():
            fields = set(key for rule in variants.values()
                         for key in ((rule,) if isinstance(rule, str) else rule))
            matched = [row for row in rows if all(clean(row[key]) for key in fields)]
            factors = {key: {r["stock_id"]: r[key] for r in matched} for key in fields}
            outcomes = {r["stock_id"]: r["forward_return"] for r in matched if clean(r["forward_return"])}
            stats, value_ranks = {}, {}
            if len(matched) >= 10 and len(outcomes) >= 10:
                losers = tail_weights(outcomes, .1)
                losses = {sid: float(value < 0) for sid, value in outcomes.items()}
                for name, rule in variants.items():
                    if family == "value_payout_reversal" or isinstance(rule, str):
                        scores = averaged_rank(factors, rule) if isinstance(rule, tuple) else factors[rule]
                        weak = tail_weights(scores, .1)
                        strong = tail_weights({sid: -score for sid, score in scores.items()}, .1)
                        if family == "value_payout_reversal":
                            value_ranks[name] = ranks(scores)
                    else:
                        weak, strong = gated_weights(factors, rule), gated_weights(factors, rule, top=True)
                    stats[name] = downside(weak, strong, outcomes, losers, losses)
                if family == "value_payout_reversal":
                    for sid, outcome in outcomes.items():
                        scores = tuple(value_ranks[name][sid] for name in variants)
                        self.histories[sid].append((regime, outcome-market, scores))
            data[family] = {
                "eligible": len(matched), "observed": len(outcomes),
                "peer_loss": st.mean(value < 0 for value in outcomes.values()) if outcomes else None,
                "metrics": {name: stats.get(name, dict.fromkeys(METRICS)) for name in variants},
            }
        self.monthly.append({"month": str(month), "regime": regime, "families": data})

    def results(self):
        rng = random.Random(585)
        count = len(self.monthly)
        draws = []
        for _ in range(1000):
            indices = []
            for _ in range((count+5)//6):
                start = rng.randrange(count)
                indices.extend((start+j) % count for j in range(6))
            draws.append(indices[:count])
        groups = {regime: [i for i, row in enumerate(self.monthly)
                           if regime == "all" or regime == row["regime"]] for regime in REGIMES}
        downside_rows, coverage = [], []
        for family, variants in self.families.items():
            months = [row["families"][family] for row in self.monthly]
            for regime, indices in groups.items():
                coverage.append(dict(family=family, regime=regime, months=len(indices),
                                     eligible=sum(months[i]["eligible"] for i in indices),
                                     observed=sum(months[i]["observed"] for i in indices),
                                     peer_loss=st.mean(months[i]["peer_loss"] for i in indices
                                                       if months[i]["peer_loss"] is not None)
                                     if any(months[i]["peer_loss"] is not None for i in indices) else None))
                for baseline in (name for name in variants if name != "combo"):
                    result = dict(family=family, regime=regime, baseline=baseline,
                                  primary=baseline == self.primary_baselines[family])
                    for metric in METRICS:
                        original = [row["metrics"][baseline][metric] for row in months]
                        combo = [row["metrics"]["combo"][metric] for row in months]
                        result[metric] = paired_stats(combo, original, indices, draws)
                    downside_rows.append(result)
        correlations = self.correlation_results() if "value_payout_reversal" in self.families else []
        return downside_rows, correlations, coverage

    def correlation_results(self):
        rows = []
        for regime in REGIMES:
            correlations = defaultdict(list)
            for entries in self.histories.values():
                matched = [(ret, scores) for market, ret, scores in entries if regime == "all" or regime == market]
                if len(matched) >= min(MIN_MONTHS):
                    values = tuple(spearman([(scores[i], ret) for ret, scores in matched])
                                   for i in range(len(VALUE)))
                    for i, (combo, base) in enumerate(zip(itertools.repeat(values[0]), values[1:]), 1):
                        if combo is not None and base is not None:
                            correlations[i].append((len(matched), combo, base))
            for i, name in enumerate(tuple(VALUE)[1:], 1):
                for threshold in MIN_MONTHS:
                    paired = [(combo, base) for n, combo, base in correlations[i] if n >= threshold]
                    combo, base = zip(*paired) if paired else ((), ())
                    delta = [x-y for x, y in paired]
                    rows.append(dict(family="value_payout_reversal", regime=regime, baseline=name,
                                     minimum_months=threshold, stocks=len(paired),
                                     combo_rho=st.median(combo) if paired else None,
                                     baseline_rho=st.median(base) if paired else None,
                                     median_delta_rho=st.median(delta) if paired else None,
                                     positive_delta=st.mean(x > 0 for x in delta) if paired else None))
        return rows
