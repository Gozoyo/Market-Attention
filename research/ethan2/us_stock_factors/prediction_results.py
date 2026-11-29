"""Validate and export the moving-average subgroup study's aggregate cloud logs."""

import argparse
import csv
import json
from pathlib import Path


def log_rows(path, label):
    separator = f"{label} "
    return [json.loads(line.split(separator, 1)[1]) for line in json.loads(path.read_text())["logs"]
            if separator in line]


def write_csv(path, rows):
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(dict.fromkeys(key for row in rows for key in row)))
        writer.writeheader()
        writer.writerows(rows)


def context_tables(summary, coverage, audit, expected):
    records = {(row["period"], row["regime"], row["group"]): row for row in coverage}
    periods = ("full", "early", "later") if expected > 60 else ("full", "early")
    assert len(summary) == 27 * len(periods)
    assert len(records) == 21 * len(periods)
    all_stocks = records["full", "all", "all_stocks"]
    assert all_stocks["months"] == expected
    assert 0 < all_stocks["observed"] <= all_stocks["eligible"] <= audit["counts"]["eligible"]
    for row in coverage:
        assert row["eligible"] - row["observed"] == sum(row["missing"].values())
        for field in ("eligible", "observed"):
            if row["group"] == "all_stocks":
                for factor in ("momentum_12_1", "weekly_autocorr"):
                    assert row[field] == sum(records[row["period"], row["regime"], f"{factor}:{group}"][field]
                                             for group in ("low", "middle", "high"))
    table = []
    for row in summary:
        for metric in ("hit", "global_hit", "loss", "gap"):
            stats = row[metric]
            table.append(dict(period=row["period"], regime=row["regime"], group=row["group"],
                              metric=metric, **stats))
    coverage = [dict(row, missing_terminal=row["missing"].get("terminal_unknown", 0),
                     missing_endpoint=row["missing"].get("missing_endpoint", 0)) for row in coverage]
    for row in coverage:
        del row["missing"]
    return table, coverage


def main(folder, expected):
    study_log = folder / "study_logs.json"
    combo_log = folder / "combo_logs.json"
    result = json.loads((folder / "result.json").read_text())["backtest"]
    assert result["completed"] and not result.get("error") and not result.get("runtimeError")
    assert result["statistics"]["Total Orders"] == "0"
    assert any(f"STUDY_COMPLETE months={expected}" in line for line in json.loads(study_log.read_text())["logs"])
    audit, = log_rows(study_log, "STUDY_AUDIT_SUMMARY")
    summary = log_rows(combo_log, "COMBO_DOWNSIDE")
    coverage = log_rows(combo_log, "COMBO_COVERAGE")
    summary, coverage = context_tables(summary, coverage, audit, expected)
    write_csv(folder / "paired_results.csv", summary)
    write_csv(folder / "coverage.csv", coverage)
    (folder / "audit_summary.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(f"Validated {expected} signal months, zero orders, {len(summary)} metrics rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("months", type=int)
    args = parser.parse_args()
    main(args.folder, args.months)
