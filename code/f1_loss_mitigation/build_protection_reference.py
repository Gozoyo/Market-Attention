"""Build a dated reference equity map from completed original-F1 backtests."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--candidate", default="B0_METRIC",
                        help="Completed original-F1 instrumentation run (default: B0_METRIC)")
    parser.add_argument("--period", nargs="+", default=["all"])
    args = parser.parse_args()
    ny = ZoneInfo("America/New_York")
    daily = {}
    provenance = {}
    for period in args.period:
        folder = args.record / "runs" / args.candidate / period
        daily_path = folder / "daily_metrics_log.json"
        result_path = folder / "result.json"
        if not daily_path.exists() or not result_path.exists():
            raise SystemExit(f"Missing completed baseline daily metrics/result for {period}: {folder}")
        backtest = json.loads(result_path.read_text()).get("backtest", {})
        if not backtest.get("completed") or backtest.get("error"):
            raise SystemExit(f"Baseline is not complete for {period}: {backtest.get('backtestId')}")
        logs_payload = json.loads(daily_path.read_text())
        logs = logs_payload.get("logs", logs_payload) if isinstance(logs_payload, dict) else logs_payload
        rows = {}
        for line in logs:
            if isinstance(line, dict):
                line = line.get("message", "")
            if not isinstance(line, str) or "R6_DAILY " not in line:
                continue
            payload = line.split("R6_DAILY ", 1)[1]
            for day, nav, _, _ in json.loads(payload):
                rows[day] = float(nav)
        if not rows:
            raise SystemExit(f"Baseline daily metrics have no R6_DAILY rows for {period}")
        daily.update(rows)
        provenance[period] = {"backtest_id": backtest.get("backtestId"),
                              "source_hash": json.loads((folder / "run.json").read_text()).get("sourceSha256"),
                              "days": len(rows)}
    body = "# Generated from independently completed original-F1 reference backtests.\n"
    body += "REFERENCE_EQUITY = " + repr(dict(sorted(daily.items()))) + "\n"
    body += "REFERENCE_PROVENANCE = " + repr(provenance) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(body)
    print(json.dumps({"output": str(args.output), "days": len(daily), "provenance": provenance}, indent=2))


if __name__ == "__main__":
    main()
