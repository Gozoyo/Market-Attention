"""Count negative returns in the bottom decile from archived monthly counts."""

import gzip
import json
import statistics

from AlgorithmImports import QCAlgorithm, Resolution


def summarize(months, family):
    counts = []
    for month in months:
        row = month["families"][family]
        observed = row["observed"]
        if not observed or row["peer_loss"] is None:
            raise ValueError(f"Missing observed returns in {month['month']}")
        negatives = round(observed * row["peer_loss"])
        if abs(negatives - observed * row["peer_loss"]) > 1e-7:
            raise ValueError(f"Archived fraction does not reconcile in {month['month']}")
        counts.append((month["month"], observed, negatives))
    return dict(
        months=len(counts),
        entirely_negative_months=sum(10 * negatives >= observed for _, observed, negatives in counts),
        bottom_decile_negative_share=(
            sum(min(observed, 10 * negatives) for _, observed, negatives in counts)
            / sum(observed for _, observed, _ in counts)),
        mean_monthly_negative_share=statistics.mean(
            min(1, 10 * negatives / observed) for _, observed, negatives in counts),
        exceptions=[dict(signal_month=month, observed=observed, negatives=negatives)
                    for month, observed, negatives in counts if 10 * negatives < observed],
    )


class BottomDecileAudit(QCAlgorithm):
    def initialize(self):
        self.set_start_date(2015, 1, 2)
        self.set_end_date(2015, 1, 5)
        self.add_equity("SPY", Resolution.DAILY)

    def on_end_of_algorithm(self):
        source_run = self.get_parameter("source_run")
        key = f"{self.project_id}/us_stock_factors/{source_run}/combinations.json.gz"
        if not self.object_store.contains_key(key):
            raise ValueError("The combination-study archive was not found")
        archived = json.loads(gzip.decompress(bytes(self.object_store.read_bytes(key))))
        months = archived["monthly"]
        if len(months) != 141:
            raise ValueError(f"Expected 141 months, got {len(months)}")
        for family in sorted(months[0]["families"]):
            for regime in ("all", "up", "down"):
                subset = [m for m in months if regime == "all" or m["regime"] == regime]
                result = dict(family=family, regime=regime, **summarize(subset, family))
                self.log("BOTTOM_DECILE " + json.dumps(result, separators=(",", ":")))
