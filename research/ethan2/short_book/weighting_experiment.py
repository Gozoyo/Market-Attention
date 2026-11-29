"""Run and tabulate the fixed QuantConnect short-weighting experiment."""

import argparse
import csv
import json
import statistics
import subprocess
import sys
from datetime import date
from pathlib import Path


VARIANTS = {
    "sma_equal_30": ("sma", "equal", 30),
    "sma_equal_20": ("sma", "equal", 20),
    "sma_equal_45": ("sma", "equal", 45),
    "sma_cap_30": ("sma", "cap", 30),
    "sma_rank_30": ("sma", "rank", 30),
    "sma_strength_30": ("sma", "strength", 30),
    "sma_rank_cap_30": ("sma", "rank_cap", 30),
    "profit_equal_30": ("profit", "equal", 30),
    "sma_inv_vol_30": ("sma", "inv_vol", 30),
    "sma_strength_inv_vol_30": ("sma", "strength_inv_vol", 30),
}
PROJECT = "39649459"
ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
DESTINATION = ROOT / "runs" / "weighting"


def qc(skill, command, *args):
    subprocess.run([sys.executable, str(skill / "scripts" / "qc_backtest.py"), command, *map(str, args)],
                   check=True, cwd=REPO)


def get_records(path, tag):
    return [json.loads(line.split(f"{tag} ", 1)[1])
            for line in json.loads(path.read_text())["logs"] if f"{tag} " in line]


def validate(folder, expected_months, count):
    run = json.loads((folder / "run.json").read_text())
    trial = json.loads((folder / "result.json").read_text())["backtest"]
    if not trial["completed"] or trial.get("error") or trial.get("runtimeError"):
        raise ValueError(f"Backtest did not finish cleanly: {run['backtestId']}")
    audit, = get_records(folder / "summary_logs.json", "SHORT_AUDIT")
    picks = get_records(folder / "selection_logs.json", "SHORT_SELECT")
    windows = get_records(folder / "summary_logs.json", "SHORT_WINDOW")
    assert len(picks) == audit["selection_months"] == expected_months
    assert len({row["signal"] for row in picks}) == expected_months
    assert audit["short_fills"] > 0 and audit["cover_fills"] > 0
    assert all(row["max_target"] <= 1 / 30 + 1e-10 and row["target_gross"] <= .60 + 1e-10 for row in picks)
    assert all(0 <= row["chosen"] <= count and row["chosen"] <= row["gate"] <= row["ranked"] for row in picks)
    return run, trial, audit, picks, windows


def export():
    summary = []
    for variant, (selection, weighting, count) in VARIANTS.items():
        folder = DESTINATION / variant
        if not (folder / "summary_logs.json").exists():
            continue
        run, trial, audit, picks, windows = validate(folder, 106, count)
        for window in windows:
            benchmark_return = window["bil"]
            years = (date.fromisoformat(window["last"]) - date.fromisoformat(window["first"])).days / 365.25
            elapsed = max(years, 1 / 252)
            summary.append(dict(
                variant=variant, selection=selection, weighting=weighting, target_names=count,
                backtest_id=run["backtestId"], **window,
                annualized=(1 + window["return"]) ** (1 / elapsed) - 1 if years >= 1 else None,
                relative_to_bil=(1 + window["return"]) / (1 + benchmark_return) - 1,
                target_effective_names=statistics.mean(row["effective_names"] for row in picks),
                average_slots_selected=statistics.mean(row["chosen"] for row in picks),
                invalid_orders=audit.get("invalid_orders", 0), short_fills=audit["short_fills"],
                missing_name_vol=audit.get("missing_name_vol"),
                fees=trial["statistics"]["Total Fees"], qc_sharpe=trial["statistics"]["Sharpe Ratio"],
            ))
    if summary:
        with (DESTINATION / "comparison.csv").open("w", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=list(summary[0]))
            writer.writeheader()
            writer.writerows(summary)
    return summary


def collect(skill, folder):
    backtest = json.loads((folder / "run.json").read_text())["backtestId"]
    qc(skill, "logs", PROJECT, backtest, "--query", "SHORT_", "--output", folder / "summary_logs.json")
    qc(skill, "logs", PROJECT, backtest, "--query", "SHORT_SELECT", "--output", folder / "selection_logs.json")


def run_variants(skill, variants):
    for variant in variants:
        selection, weighting, count = VARIANTS[variant]
        folder = DESTINATION / variant
        if not (folder / "result.json").exists():
            if (folder / "run.json").exists():
                raise ValueError(f"Inspect prior submission or compile before retrying {variant}")
            parameters = dict(selection=selection, weighting=weighting, names=str(count))
            print(f"Starting {variant}", flush=True)
            qc(skill, "run", PROJECT, ROOT / "main.py", "--extra-source", ROOT / "short_weights.py",
               "--extra-source", REPO / "qc" / "round6" / "factor_lib.py",
               "--name", f"Short weights | {variant} | 2018-2026", "--parameters", json.dumps(parameters),
               "--run-dir", folder, "--poll-interval", 25, "--backtest-timeout", 3600)
        collect(skill, folder)
        validate(folder, 106, count)
        export()
        print(f"Verified {variant}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("skill", type=Path)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--variants", nargs="+", choices=VARIANTS, default=list(VARIANTS))
    args = parser.parse_args()
    if args.pilot:
        folder = ROOT / "runs" / "weighting_pilot"
        collect(args.skill, folder)
        _, _, audit, picks, windows = validate(folder, 6, 30)
        print(json.dumps(dict(audit=audit, first=picks[0], last=picks[-1], windows=windows)))
    else:
        run_variants(args.skill, args.variants)
