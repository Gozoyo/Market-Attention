"""Archive exact dated selections from B0 for an optional faster replay."""
import argparse
from pathlib import Path

from run_matrix import PERIODS, call, read, save
from score_matrix import tagged


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    args = parser.parse_args()
    root = args.workspace.resolve()
    record = root / "research/f1-loss-mitigation"
    bookings = {}
    for period,name in PERIODS.items():
        folder = record / "runs" / "B0" / period
        if not (folder / "result.json").exists():
            continue
        b = read(folder / "result.json")["backtest"]
        if not b["completed"] or b.get("error"):
            continue
        run = read(folder / "run.json")
        storage = folder / "selection_log.json"
        if not storage.exists():
            call(root, "scripts/qc_backtest.py", "logs", run["projectId"], run["backtestId"],
                 "--query", "R6_SELECTION", "--output", storage)
        rows = list(tagged(read(storage), "R6_SELECTION "))
        if rows:
            by_date = {row["execution_date"]: row for row in rows}
            if len(by_date) != len(rows) or any(len(r["names"]) != 15 for r in rows):
                raise ValueError(f"Bad selection rows in {storage}")
            bookings[name] = dict(backtest_id=run["backtestId"], rows=by_date)
    save(record / "data/b0_selections.json", bookings)


if __name__ == "__main__":
    main()
