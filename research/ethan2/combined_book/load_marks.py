"""Download completed QuantConnect equity curves and align them by session."""
import csv
from datetime import date, datetime, timedelta
import json
from pathlib import Path
import sys
import time as wall
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
EASTERN = ZoneInfo("America/New_York")


def fetch(api_read, run, chart, series, known_days, midnight_closes=False, last_equity=None):
    start = min(known_days)
    end = max(known_days)
    marks, following_midnight, closing_marks = {}, {}, {}
    for year in range(start.year, end.year + 1):
        first = datetime(year, 1, 1, tzinfo=EASTERN)
        following = datetime(year + 1, 1, 1, tzinfo=EASTERN)
        payload = dict(projectId=run["projectId"], backtestId=run["backtestId"],
                       name=chart, count=4000, start=int(first.timestamp()),
                       end=int(following.timestamp()))
        for _ in range(12):
            result = api_read("backtests/chart/read", payload)
            if result.get("chart"):
                break
            if result.get("status") != "loading":
                raise ValueError(f"Unexpected {chart} response for {year}")
            wall.sleep(3)
        points = result["chart"]["series"][series]["values"]
        for row in sorted(points):
            stamp = datetime.fromtimestamp(row[0], EASTERN)
            day = stamp.date()
            if midnight_closes and stamp.hour == stamp.minute == stamp.second == 0:
                following_midnight[day - timedelta(days=1)] = row[-1]
            if midnight_closes and stamp.hour >= 13:
                closing_marks[day] = row[-1]
            if day in known_days:
                value = row[-1]
                if value <= 0:
                    raise ValueError(f"Nonpositive {series} mark on {day}")
                marks[day] = value
    if midnight_closes:
        marks = {day: value for day, value in following_midnight.items() if day in known_days}
        if last_equity is not None:
            marks[end] = last_equity
        elif end not in marks and end in closing_marks:
            marks[end] = closing_marks[end]
    missing = known_days - marks.keys()
    if missing:
        raise ValueError(f"Missing {series} marks for {run['backtestId']}: {sorted(missing)[:10]}")
    return marks


def load_run(folder):
    state = json.loads((folder / "run.json").read_text())
    result = json.loads((folder / "result.json").read_text())["backtest"]
    if not result["completed"] or result["error"] or state["backtestId"] != result["backtestId"]:
        raise ValueError(f"Invalid constituent backtest in {folder}")
    return state, result


def f1_logs():
    spy = {}
    f1 = {}
    for label in ("fwd", "all"):
        for path in (ROOT / "runs" / label).glob("daily_logs_*.json"):
            for line in json.loads(path.read_text())["logs"]:
                if "R6_DAILY " not in line:
                    continue
                row = json.loads(line.split("R6_DAILY ", 1)[1])
                day = date.fromisoformat(row["date"])
                spy[day] = row["spy"]["close"]
                if label == "all":
                    f1[day] = row["nav"]
    return spy, f1


def main():
    sys.path.insert(0, sys.argv[1])
    from qc_common import api_read

    folders = {
        "f1": ROOT / "runs" / "all",
        "short": ROOT / "short_book" / "runs" / "stop_control",
        "short_stop": ROOT / "short_book" / "runs" / "stop_wide",
    }
    spy, f1_log = f1_logs()
    start, end = date(2018, 1, 2), date(2026, 10, 30)
    sessions = {day for day in spy if start <= day <= end}
    prior = max(day for day in spy if day < start)
    if len(sessions) != 2220:
        raise ValueError(f"Expected 2,220 sessions, found {len(sessions)}")
    data, metadata = {}, {}
    for label, folder in folders.items():
        state, result = load_run(folder)
        expected = float(result["statistics"]["End Equity"])
        marks = fetch(api_read, state, "Strategy Equity", "Equity",
                      sessions | {prior} if label == "f1" else sessions,
                      midnight_closes=label == "f1", last_equity=expected if label == "f1" else None)
        if abs(marks[end] - expected) >= .02:
            raise ValueError(f"Ending chart value disagrees with {label} equity")
        if label == "f1":
            overlap = [d for d in marks if d in f1_log]
            differences = [(d, marks[d], f1_log[d]) for d in sorted(overlap)
                           if abs(marks[d] - f1_log[d]) >= .02]
            if len(overlap) < 1000 or differences:
                raise ValueError(f"F1 close marks disagree on {len(differences)}/{len(overlap)} days: "
                                 f"{differences[:5]}")
        else:
            marks[prior] = float(result["statistics"]["Start Equity"])
            month_marks = json.loads((folder / "market_months.json").read_text())["months"]
            last = prior
            for month in month_marks:
                day = date.fromisoformat(month["close"])
                if abs(marks[day] / marks[last] - 1 - month["short_return"]) >= 1e-8:
                    raise ValueError(f"{label} month-end mark disagrees for {day}")
                last = day
        data[label] = marks
        metadata[label] = dict(project_id=state["projectId"], backtest_id=state["backtestId"],
                               name=result["name"], parameters=state["parameters"])
        print(f"Verified {label}: {len(marks)} marks, end equity ${expected:,.2f}", flush=True)
    state, _ = load_run(folders["short"])
    data["bil"] = fetch(api_read, state, "Benchmark", "Benchmark", sessions,
                        midnight_closes=True, last_equity=None)
    expected_2022 = next(json.loads(line.split("SHORT_WINDOW ", 1)[1])["bil"]
                         for line in json.loads((folders["short"] / "logs.json").read_text())["logs"]
                         if '"window":"2022"' in line)
    if abs(data["bil"][date(2022, 12, 30)] / data["bil"][date(2021, 12, 31)] - 1
           - expected_2022) > 2e-6:
        raise ValueError("Treasury-bill chart disagrees with the short backtest's 2022 benchmark")
    # QC benchmark series starts at the first session. Keep the first day's cash return at zero.
    data["bil"][prior] = data["bil"][start]
    out = HERE / "runs"
    with (out / "sleeve_marks.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "spy", "bil", "f1", "short", "short_stop"])
        for day in sorted(spy):
            if day > end:
                break
            writer.writerow([day, spy[day], *(data[label].get(day) for label in
                                               ("bil", "f1", "short", "short_stop"))])
    (out / "constituents.json").write_text(json.dumps(metadata, indent=2) + "\n")


if __name__ == "__main__":
    main()
