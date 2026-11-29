"""Run and compare the fixed F1 position-weighting experiments."""

import argparse
import csv
import json
import math
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
RUNS = ROOT / "runs"
PROJECT = "39649459"
F1 = "F1|dv=0.5,gpa=0.25,accr=0.25|p50_k15_b30_cap20"
VARIANTS = ("dv", "equal", "inv21", "inv63", "dv_inv21")
METRICS = ("cagr", "sharpe", "max_dd", "vol", "longest_underwater_months", "worst_day", "days")


def call(skill, command, *args):
    subprocess.run([sys.executable, str(skill / "scripts/qc_backtest.py"), command, *map(str, args)],
                   check=True, cwd=REPO)


def records(path, tag):
    prefix = tag + " "
    return [json.loads(line.split(prefix, 1)[1]) for line in json.loads(path.read_text())["logs"]
            if prefix in line]


def collect(skill, directory):
    run = json.loads((directory / "run.json").read_text())
    for tag in ("R6_STATS", "R6_MONTHLY", "F1_VOL_WINDOW", "R6_SELECTION"):
        call(skill, "logs", PROJECT, run["backtestId"], "--query", tag, "--output", directory / f"{tag}.json")


def validate(directory, count):
    run = json.loads((directory / "run.json").read_text())
    result = json.loads((directory / "result.json").read_text())["backtest"]
    if not result["completed"] or result.get("error") or result.get("runtimeError"):
        raise ValueError(f"Backtest failed: {run['backtestId']}")
    stats, = records(directory / "R6_STATS.json", "R6_STATS")
    months, = records(directory / "R6_MONTHLY.json", "R6_MONTHLY")
    windows = records(directory / "F1_VOL_WINDOW.json", "F1_VOL_WINDOW")
    selections = records(directory / "R6_SELECTION.json", "R6_SELECTION")
    assert stats["position_weighting"] == run["parameters"]["position_weighting"]
    target = float(run["parameters"].get("vol_target_pct", 15)) / 100
    assert stats.get("vol_target", .15) == target
    assert int(result["statistics"]["Total Orders"]) > 0
    assert stats["rebuilds"] == len(selections) == len(months) == count
    assert selections[0]["execution_date"][:7] == min(months)
    assert selections[-1]["execution_date"][:7] == max(months)
    assert all(row["signal_date"] < row["execution_date"] and row["held"] == 15 for row in selections)
    assert all(max(name["weight"] for name in row["names"]) <= .20 + 1e-6
               and abs(sum(name["weight"] for name in row["names"]) - 1) < 1e-5 for row in selections)
    return run, stats, months, windows, selections


def write_csv(folder, name, rows):
    with (folder / name).open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(dict.fromkeys(key for row in rows for key in row)))
        writer.writeheader()
        writer.writerows(rows)


def paired_interval(values):
    rng = random.Random(585)
    samples = []
    count = len(values)
    for _ in range(4000):
        starts = [rng.randrange(count) for _ in range(math.ceil(count / 6))]
        sample = [values[(start + offset) % count] for start in starts for offset in range(6)]
        samples.append(statistics.mean(sample[:count]))
    bounds = statistics.quantiles(samples, n=40, method="inclusive")
    return statistics.mean(values), bounds[0], bounds[-1]


def selection_ids(selections):
    return {(row["execution_date"], row["signal_date"]): tuple(name["security_id"] for name in row["names"])
            for row in selections}


def summarize(folder):
    summary, paired, returns = [], [], []
    baseline = None
    for variant in VARIANTS:
        directory = folder / variant
        if not (directory / "R6_SELECTION.json").exists():
            continue
        run, stats, months, windows, selections = validate(directory, 142)
        names = selection_ids(selections)
        if variant == "dv":
            baseline = (months, names)
            if folder != RUNS:
                original = records(RUNS / "dv/R6_SELECTION.json", "R6_SELECTION")
                assert names == selection_ids(original)
        else:
            assert baseline is not None and months.keys() == baseline[0].keys() and names == baseline[1]
            differences = {month: value - baseline[0][month] for month, value in months.items()}
            for period, compare in (("full", list(differences)),
                                    ("2015–2019", [m for m in differences if m < "2020-01"]),
                                    ("2020–2026", [m for m in differences if m >= "2020-01"])):
                mean, low, high = paired_interval([differences[m] for m in compare])
                paired.append(dict(variant=variant, period=period, months=len(compare), mean_delta=mean,
                                   lower95=low, upper95=high))
        returns.extend(dict(variant=variant, month=key, net_return=value) for key, value in months.items())
        full = {key: stats[key] for key in METRICS}
        full.update(
            window="full", total_return=math.prod(1 + value for value in months.values()) - 1,
            avg_gross=stats["avg_exposure"]["gross"], fee_dollars=stats["fees"],
            annual_one_way_turnover=stats["annual_one_way_turnover"], order_failures=stats["order_failures"],
            avg_effective_names=stats["avg_effective_names"], missing_weight_vol=stats["missing_weight_vol"],
            formation_cache_hits=stats["formation_cache_hits"], risk_data_gaps=stats["risk_data_gaps"])
        summary.extend(dict(variant=variant, backtest_id=run["backtestId"], volatility_target=stats.get("vol_target", .15),
                            **row) for row in (full, *windows))
    if summary:
        write_csv(folder, "comparison.csv", summary)
        write_csv(folder, "monthly.csv", returns)
    if paired:
        write_csv(folder, "paired_intervals.csv", paired)


def resume_submitted(skill, directory):
    state = directory / "run.json"
    run = json.loads(state.read_text()) if state.exists() else {}
    backtest_id = run.get("backtestId")
    if not backtest_id:
        raise ValueError(f"No saved backtest ID in {directory}; inspect before submitting again")
    output = directory / "status.json"
    deadline = time.monotonic() + 5400
    while time.monotonic() < deadline:
        try:
            call(skill, "status", PROJECT, backtest_id, "--output", output)
        except subprocess.CalledProcessError:
            time.sleep(30)
            continue
        status = json.loads(output.read_text())["backtest"]
        if status.get("error"):
            raise ValueError(f"Backtest failed: {backtest_id}: {status['error']}")
        if status["completed"] and status.get("statistics") and status.get("progress", 0) >= 1:
            output.replace(directory / "result.json")
            return
        time.sleep(30)
    raise TimeoutError(f"Backtest still pending: {backtest_id}")


def run_variants(skill, variants, target):
    folder = RUNS if target == 15 else RUNS / f"target{target:02d}"
    for variant in variants:
        directory = folder / variant
        if not (directory / "result.json").exists():
            if not (directory / "run.json").exists():
                parameters = json.dumps(dict(run=F1 + "@all", position_weighting=variant, cache_formation="yes",
                                             vol_target_pct=str(target)))
                print(f"Starting {variant}", flush=True)
                try:
                    call(skill, "run", PROJECT, ROOT / "main.py", "--extra-source", REPO / "qc/round6/factor_lib.py",
                         "--name", f"F1 position weights | {variant} | {target}% target | 2015-2026",
                         "--parameters", parameters,
                         "--run-dir", directory, "--poll-interval", 30, "--backtest-timeout", 5400)
                except subprocess.CalledProcessError:
                    if (directory / "result.json").exists():
                        raise
            if not (directory / "result.json").exists():
                resume_submitted(skill, directory)
        collect(skill, directory)
        summarize(folder)
        print(f"Verified {variant}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("skill", type=Path)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--variants", nargs="+", choices=VARIANTS, default=VARIANTS)
    parser.add_argument("--target", type=int, default=15, help="Portfolio volatility target in percent")
    args = parser.parse_args()
    if not 1 <= args.target <= 100:
        parser.error("--target must be between 1 and 100 percent")
    if args.pilot and args.target != 15:
        parser.error("--pilot validates the archived 15% pilot")
    if args.pilot:
        if not (RUNS / "pilot/result.json").exists():
            resume_submitted(args.skill, RUNS / "pilot")
        collect(args.skill, RUNS / "pilot")
        _, stats, _, _, selections = validate(RUNS / "pilot", 6)
        print(json.dumps(dict(rebuilds=stats["rebuilds"], missing_weight_vol=stats["missing_weight_vol"],
                              gross=stats["avg_exposure"]["gross"],
                              effective_names=stats["avg_effective_names"], first=selections[0])))
    else:
        run_variants(args.skill, args.variants, args.target)
