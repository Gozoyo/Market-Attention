"""Score the saved sleeve replays on the course guideline windows."""
import argparse
import csv
from datetime import date, datetime, time, timedelta, timezone
import json
from pathlib import Path
from statistics import mean
import sys

from compare import OUT, START, simulate
from replay_inverse_short import TARGETS, equity_series


def course_marks():
    with (OUT / "long15_short7" / "sleeve_marks.csv").open() as file:
        normal = {date.fromisoformat(row["date"]): {k: float(v) for k, v in row.items() if k != "date" and v}
                  for row in csv.DictReader(file)}
    with (OUT / "long7_short7" / "sleeve_marks.csv").open() as file:
        reduced = {date.fromisoformat(row["date"]): float(row["f1"])
                   for row in csv.DictReader(file) if row["f1"]}
    assert set(reduced) == {d for d in normal if "f1" in normal[d]}
    return normal, reduced


def evaluate_replay(period, score_start, book, days, offsets, spy, dynamic, config, check):
    end = date.fromisoformat(period["end"])
    sessions = [(d, book[d]) for d in days if score_start <= d <= end]
    first, last = sessions[0][0], sessions[-1][0]
    assert (first - score_start).days <= 3 and (end - last).days <= 3
    prior = days[offsets[first] - 1]
    starting_cash = config["starting_cash"]
    rows, events = simulate(sessions, spy, offsets, prior, "short", dynamic,
                            initial_nav=starting_cash)
    stamp = lambda day: int(datetime.combine(day, time.min, tzinfo=timezone.utc).timestamp())
    equity = [(stamp(score_start - timedelta(days=1)), starting_cash)]
    equity.extend((stamp(row["date"]), row["nav"]) for row in rows)
    metrics = check.compute_metrics(equity, trading_days_per_year=config["trading_days_per_year"])

    values = [value for _, value in equity]
    returns = [after / before - 1 for before, after in zip(values, values[1:])]
    bil_daily = [0.] + [b["bil"] / a["bil"] - 1 for (_, a), (_, b) in zip(sessions, sessions[1:])]
    daily_vol = metrics["daily_volatility"]
    metrics["sharpe_ratio"] = (mean(ret - rf for ret, rf in zip(returns, bil_daily, strict=True))
                               * config["trading_days_per_year"] ** .5 / daily_vol if daily_vol else 0.)
    metrics["sharpe_source"] = "Daily excess over BIL on the combined replay"
    metrics["first_session"], metrics["last_session"] = first.isoformat(), last.isoformat()
    assert metrics["start_equity"] == starting_cash and len(returns) == len(sessions)
    assert all(date.fromisoformat(event["signal"]) < date.fromisoformat(event["date"]) for event in events)
    tests = {rule["id"]: check.evaluate_rule(rule, metrics)
             for rule in config["rules"] if period["kind"] in rule["applies_to"]}
    if score_start != date.fromisoformat(period["start"]):
        return {"status": "partial_training_only", "metrics": metrics, "checks": {}}
    return {"status": "replay", "metrics": metrics, "checks": tests}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check_skill", type=Path)
    parser.add_argument("research_skill", type=Path)
    args = parser.parse_args()
    sys.path[:0] = [str(args.check_skill / "scripts"), str(args.research_skill / "scripts")]
    import qc_check
    from qc_common import api_read

    config = json.loads((args.check_skill / "assets" / "guidelines.json").read_text())
    normal, reduced = course_marks()
    days = sorted(normal)
    offsets = {day: i for i, day in enumerate(days)}
    spy = [normal[day]["spy"] for day in days]
    inverse, metadata = equity_series(api_read, TARGETS["inverse_7"],
                                     {d for d in days if START <= d},
                                     max(d for d in days if d < START))
    candidates = {
        "F1.5": ({day: {**marks, "short": inverse[day]} if day in inverse else marks
                for day, marks in normal.items()}, False),
        "Highest-return mix": (normal, True),
        "Lowest-drawdown mix": ({day: {**marks, "f1": reduced[day]} if day in reduced else marks
                                 for day, marks in normal.items()}, False),
    }
    result = {"guidelines": config, "inverse_short_run": metadata, "combined": {}}
    for label, (book, dynamic) in candidates.items():
        result["combined"][label] = {}
        for period in config["periods"]:
            start = max(START, date.fromisoformat(period["start"]))
            s = evaluate_replay(period, start, book, days, offsets, spy, dynamic, config, qc_check)
            result["combined"][label][period["id"]] = s
            m = s["metrics"]
            print(label, period["id"], s["status"], *(round(100*m[k], 2)
                  for k in ("total_return", "max_drawdown", "daily_volatility")),
                  round(m["sharpe_ratio"], 3), round(m["longest_drawdown_months"], 2),
                  [(k, v["result"]) for k, v in s["checks"].items()])
    (OUT / "guideline_windows.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
