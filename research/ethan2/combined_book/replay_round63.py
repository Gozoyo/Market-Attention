"""Replace the original F1 marks with the published Round 6.3 vc7 variant."""
import csv
from datetime import date
import json
import sys

from compare import OUT, START, compare
from load_marks import fetch, load_run


def main():
    sys.path.insert(0, sys.argv[1])
    from qc_common import api_read

    output = OUT / "round63_vc7"
    run, result = load_run(output)
    if run["parameters"]["run"] != "F1|dv=0.5,gpa=0.25,accr=0.25|p50_k15_b30_cap20_vc7@all":
        raise ValueError("Expected the published 7% cap configuration")
    with (OUT / "sleeve_marks.csv").open() as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames
        prior_marks = list(reader)

    matched = {date.fromisoformat(row["date"]) for row in prior_marks if row["f1"]}
    assert len(matched) == 2221 and len({d for d in matched if d >= START}) == 2220
    series = fetch(api_read, run, "Strategy Equity", "Equity", matched, midnight_closes=True,
                   last_equity=float(result["statistics"]["End Equity"]))
    marks_path = output / "sleeve_marks.csv"
    with marks_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for row in prior_marks:
            day = date.fromisoformat(row["date"])
            if day in series:
                row["f1"] = series[day]
            writer.writerow(row)

    constituents = json.loads((OUT / "constituents.json").read_text())
    constituents["f1"] = dict(project_id=run["projectId"], backtest_id=run["backtestId"],
                              name=result["name"], parameters=run["parameters"])
    (output / "constituents.json").write_text(json.dumps(constituents, indent=2) + "\n")
    updated = compare(marks_path, output)
    original = json.loads((OUT / "comparison.json").read_text())
    metrics = ("cagr", "max_drawdown", "volatility", "sharpe_vs_bil", "total_return")
    delta = {}
    for label, entry in updated.items():
        if label == "BIL":
            continue
        old_windows = original[label]["windows"]
        delta[label] = {
            period: {key: values[key] - old_windows[period][key] for key in metrics}
            for period, values in entry["windows"].items()
        }
    (output / "delta_vs_15pct.json").write_text(json.dumps(delta, indent=2) + "\n")


if __name__ == "__main__":
    main()
