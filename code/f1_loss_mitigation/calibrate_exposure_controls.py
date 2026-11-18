"""Calibrate constant-exposure controls using training-window average stock exposure."""
import argparse
import json
from pathlib import Path


def stats_line(path):
    payload = json.loads(path.read_text())
    for line in payload.get("logs", []):
        if "R6_STATS " not in line:
            continue
        raw = line.split("R6_STATS ", 1)[1]
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            marker = '"protection_reference_path":'
            if marker in raw:
                return json.loads(raw.split(marker, 1)[0] + marker + "null}")
    raise SystemExit(f"No usable R6_STATS row in {path}")


def mean_long_chart(path):
    chart = json.loads(path.read_text())["chart"]
    values = chart["series"]["Long"]["values"]
    if not values:
        raise SystemExit(f"No exposure observations in {path}")
    closes = [float(value[-1]) for value in values]
    return sum(closes)/len(closes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("record", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    base_folder = args.workspace / "research/f1-loss-mitigation/runs/B0/is"
    base = stats_line(base_folder/"stats_log.json")["avg_exposure"]["gross"]
    matches, detail = {}, {}
    for candidate in ("DD3", "DD5_REC90_2"):
        folder = args.record / "runs" / candidate / "is"
        exposure = mean_long_chart(folder/"f1_exposure_full.json")
        multiplier = exposure/base
        matches[candidate] = round(multiplier, 8)
        detail[candidate] = {"training_mean_stock_exposure": exposure,
                             "baseline_training_mean_stock_exposure": base,
                             "constant_multiplier": matches[candidate],
                             "source_backtest_id": json.loads((folder/"run.json").read_text()).get("backtestId")}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(matches, indent=2)+"\n")
    args.output.with_name("constant_exposure_calibration.json").write_text(json.dumps(detail, indent=2)+"\n")
    print(json.dumps(detail, indent=2))


if __name__ == "__main__":
    main()
