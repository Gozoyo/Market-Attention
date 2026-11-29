"""Replay the original combined-book rules with the saved inverse-volatility shorts."""
import argparse
import csv
from datetime import date, datetime, timedelta
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

from compare import OUT, START, WINDOWS, measure, simulate, summarize_months
from load_marks import fetch, load_run
from signal_horizons import SIGNALS

WEIGHTING = OUT.parents[1] / "short_book" / "runs" / "weighting"
TARGETS = {
    "inverse_15": WEIGHTING / "sma_inv_vol_30",
    "inverse_7": OUT / "inverse_short7",
    "sma_equal_15": WEIGHTING / "sma_equal_30",
}
EASTERN = ZoneInfo("America/New_York")


def equity_series(api_read, folder, sessions, prior):
    run, result = load_run(folder)
    final = float(result["statistics"]["End Equity"])
    chart = folder / "equity_chart.json"
    if chart.exists():
        points = json.loads(chart.read_text())["chart"]["series"]["Equity"]["values"]
        equity = {}
        for point in points:
            stamp = datetime.fromtimestamp(point[0], EASTERN)
            if stamp.hour == stamp.minute == stamp.second == 0:
                day = stamp.date() - timedelta(days=1)
                if day in sessions:
                    equity[day] = point[-1]
        assert abs(points[-1][-1] - final) < .02
        equity[max(sessions)] = points[-1][-1]
        assert set(equity) == sessions
    else:
        equity = fetch(api_read, run, "Strategy Equity", "Equity", sessions,
                       midnight_closes=True, last_equity=final)
    equity[prior] = float(result["statistics"]["Start Equity"])
    path = folder / "summary_logs.json"
    if path.exists():
        lines = json.loads(path.read_text())["logs"]
        for line in lines:
            if "SHORT_WINDOW " in line:
                window = json.loads(line.split("SHORT_WINDOW ", 1)[1])
                start = max(d for d in equity if str(d) < window["first"])
                end = date.fromisoformat(window["last"])
                # Midnight chart marks and the next morning's strategy marks can
                # differ by a small borrow-cost accrual.
                assert abs(equity[end] / equity[start] - 1 - window["return"]) < .0005
    return equity, dict(name=result["name"], backtest_id=run["backtestId"],
                        project_id=run["projectId"], parameters=run["parameters"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_scripts", type=Path)
    parser.add_argument("--saved-only", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, str(args.skill_scripts))
    from qc_common import api_read

    long_books = {}
    for long_cap, location in ((15, OUT), (7, OUT / "round63_vc7")):
        with (location / "sleeve_marks.csv").open() as file:
            long_books[long_cap] = {
                date.fromisoformat(r["date"]): {k: float(v) for k, v in r.items() if k != "date" and v}
                for r in csv.DictReader(file)
            }
    days = sorted(long_books[15])
    assert days == sorted(long_books[7])
    sessions = {day for day in days if day >= START}
    prior = max(day for day in days if day < START)
    assert len(sessions) == 2220
    offsets = {day: i for i, day in enumerate(days)}
    spy = [long_books[15][day]["spy"] for day in days]
    result = {}
    for variant, folder in TARGETS.items():
        if args.saved_only and variant == "inverse_7":
            continue
        equity, metadata = equity_series(api_read, folder, sessions, prior)
        section = result[variant] = {"source": metadata, "allocations": {}}
        for cap, marks in long_books.items():
            book = {day: {**row, "short": equity[day]} if day in equity else row
                    for day, row in marks.items()}
            series = [(day, book[day]) for day in sorted(sessions)]
            for name, signal in SIGNALS.items():
                rows, events = simulate(series, spy, offsets, prior, "short", name != "Fixed 50/50",
                                        market_signal=signal)
                monthly = [event for event in events if event["monthly"]]
                assert len(monthly) == 106
                assert all(offsets[date.fromisoformat(e["signal"])] ==
                           offsets[date.fromisoformat(e["date"])] - 1 for e in monthly)
                stats = {k: measure(rows, book, bounds) for k, bounds in WINDOWS.items()}
                section["allocations"][f"long{cap} / {name}"] = {
                    "windows": stats,
                    "market_months": summarize_months(rows, book, prior),
                    "allocation_switches": sum(a["f1"] != b["f1"] for a, b in zip(monthly, monthly[1:])),
                }
                if name in ("12-month return", "Fixed 50/50"):
                    full = stats["full"]
                    print(variant, cap, name, *(round(full[k] * 100, 2) for k in ("cagr", "max_drawdown")),
                          round(full["sharpe_vs_bil"], 3))
    if not args.saved_only:
        (OUT / "inverse_short_comparison.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
