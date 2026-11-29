"""Replay the same allocations with freshly backtested 7% short sleeves."""
import csv
from datetime import date
import json
import sys

from compare import OUT, START, compare
from load_marks import fetch, load_run


def short_marks(api_read, mode, sessions, prior):
    folder = OUT / f"short_vc7_{mode}"
    run, result = load_run(folder)
    if run["parameters"] != {"stops": mode, "vol_target": "0.07"}:
        raise ValueError(f"Unexpected QuantConnect parameters for {mode}")
    marks = fetch(api_read, run, "Strategy Equity", "Equity", sessions)
    expected = float(result["statistics"]["End Equity"])
    if abs(marks[max(sessions)] - expected) >= .02:
        raise ValueError(f"{mode} final chart mark disagrees with reported equity")
    marks[prior] = float(result["statistics"]["Start Equity"])
    source = dict(project_id=run["projectId"], backtest_id=run["backtestId"],
                  name=result["name"], parameters=run["parameters"])
    return marks, source


def replay(long_target, folder, replacements, sources):
    output = OUT / f"long{long_target}_short7"
    output.mkdir(exist_ok=True)
    marks = output / "sleeve_marks.csv"
    with (folder / "sleeve_marks.csv").open() as original, marks.open("w", newline="") as updated:
        reader = csv.DictReader(original)
        writer = csv.DictWriter(updated, fieldnames=reader.fieldnames)
        writer.writeheader()
        for row in reader:
            day = date.fromisoformat(row["date"])
            for label, equity in replacements.items():
                if day in equity:
                    row[label] = equity[day]
            writer.writerow(row)
    constituents = json.loads((folder / "constituents.json").read_text())
    constituents.update(sources)
    (output / "constituents.json").write_text(json.dumps(constituents, indent=2) + "\n")
    print(f"Long target {long_target}%, short target 7%")
    return compare(marks, output)


def main():
    sys.path.insert(0, sys.argv[1])
    from qc_common import api_read

    with (OUT / "sleeve_marks.csv").open() as f:
        trading_days = {date.fromisoformat(r["date"]) for r in csv.DictReader(f) if r["short"]}
    sessions = {d for d in trading_days if d >= START}
    assert len(sessions) == 2220 and len(trading_days) == len(sessions) + 1
    prior = min(trading_days)
    replacements, sources = {}, {}
    for label, mode in (("short", "control"), ("short_stop", "wide")):
        replacements[label], sources[label] = short_marks(api_read, mode, sessions, prior)

    paired = {}
    for long_target, folder in ((15, OUT), (7, OUT / "round63_vc7")):
        paired[f"long{long_target}_short15"] = json.loads((folder / "comparison.json").read_text())
        paired[f"long{long_target}_short7"] = replay(long_target, folder, replacements, sources)
    (OUT / "vol_target_grid.json").write_text(json.dumps(paired, indent=2) + "\n")


if __name__ == "__main__":
    main()
