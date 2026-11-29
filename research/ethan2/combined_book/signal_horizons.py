"""Compare a fixed set of monthly SPY indicators with identical sleeve returns."""
import argparse
import csv
from datetime import date
import json
from statistics import mean

from compare import OUT, START, WINDOWS, measure, simulate, summarize_months, trailing_spy_return


SIGNALS = {
    "3-month return": lambda spy, i: spy[i] / spy[i - 63] - 1,
    "6-month return": lambda spy, i: spy[i] / spy[i - 126] - 1,
    "12-month return": trailing_spy_return,
    "200-day moving average": lambda spy, i: spy[i] / mean(spy[i - 199:i + 1]) - 1,
    "Fixed 50/50": trailing_spy_return,
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--long-target", type=int, choices=(7, 15), default=15)
    args = parser.parse_args()
    source_dir = OUT / f"long{args.long_target}_short7"
    with (source_dir / "sleeve_marks.csv").open() as file:
        marks = {
            date.fromisoformat(row["date"]): {key: float(value) for key, value in row.items()
                                             if key != "date" and value}
            for row in csv.DictReader(file)
        }
    days = sorted(marks)
    day_index = {day: index for index, day in enumerate(days)}
    spy = [marks[day]["spy"] for day in days]
    sessions = [(day, marks[day]) for day in days if day >= START]
    first_index = day_index[sessions[0][0]]
    assert len(sessions) == 2220 and first_index > 252
    prior = days[first_index - 1]
    windows = dict(WINDOWS, **{"2018–2022": ("2018-01-02", "2022-12-30"),
                              "2023–2026": ("2023-01-03", "2026-10-30")})
    saved = json.loads((source_dir / "comparison.json").read_text())
    results = {}
    for name, signal in SIGNALS.items():
        rows, rebalances = simulate(sessions, spy, day_index, prior, "short",
                                   name != "Fixed 50/50", market_signal=signal)
        stats = {window: measure(rows, marks, endpoints) for window, endpoints in windows.items()}
        if name in ("12-month return", "Fixed 50/50"):
            key = "Dynamic / no stop" if name == "12-month return" else "50/50 / no stop"
            assert rebalances == saved[key]["rebalance_events"]
            assert all(stats[window] == saved[key]["windows"][window] for window in WINDOWS)
        monthly = [event for event in rebalances if event["monthly"]]
        assert len(monthly) == 106
        assert all(day_index[date.fromisoformat(event["signal"])] ==
                   day_index[date.fromisoformat(event["date"])] - 1 for event in monthly)
        switches = sum(a["f1"] != b["f1"] for a, b in zip(monthly, monthly[1:]))
        results[name] = dict(windows=stats, allocation_switches=switches,
                             months_favoring_short=sum(event["short"] > .5 for event in monthly),
                             market_months=summarize_months(rows, marks, prior), monthly_allocations=monthly)
        full = stats["full"]
        print(name, *(round(100 * full[k], 2) for k in ("cagr", "max_drawdown")),
              round(full["sharpe_vs_bil"], 3), switches,
              *(round(stats[k]["sharpe_vs_bil"], 3) for k in ("2018–2022", "2023–2026")))
    output_name = "signal_horizons.json" if args.long_target == 15 else "signal_horizons_long7_short7.json"
    (OUT / output_name).write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
