"""Run a no-trades probe/export of synchronized SPXW quotes."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

from run_matrix import STRATEGY, call, read, save


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("project", type=int)
    parser.add_argument("start")
    parser.add_argument("end")
    parser.add_argument("--attempt", choices=["v2", "v3"])
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    label = f"{args.start}_{args.end}" + (f"_{args.attempt}" if args.attempt else "")
    folder = workspace / "research/f1-loss-mitigation/runs/SURFACE" / label
    state = folder / "run.json"
    result = folder / "result.json"
    if not state.exists() or (folder / "capacity_wait.json").exists():
        call(workspace, "scripts/qc_backtest.py", "run", args.project, STRATEGY / "surface_scout.py",
             "--extra-source", STRATEGY / "option_surface.py", "--name",
             f"F1 mitigation SPXW coverage {label}", "--run-dir", folder,
             "--parameters", json.dumps(dict(start=args.start,end=args.end)), "--backtest-timeout", 3600)
    btid = read(state).get("backtestId")
    if not btid:
        raise SystemExit(f"Reconcile cloud state before retrying: {state}")
    if not result.exists():
        call(workspace, "scripts/qc_backtest.py", "wait", args.project, btid, "--output", result, "--backtest-timeout", 3600)
    b = read(result)["backtest"]
    if b.get("error") or not b.get("completed"):
        raise SystemExit(f"Surface probe not complete; inspect {result}")
    response = folder / "f1_options_full.json"
    if not response.exists() or not read(response).get("chart"):
        start = datetime.fromisoformat(args.start).replace(tzinfo=timezone.utc)-timedelta(days=2)
        end = datetime.fromisoformat(args.end).replace(tzinfo=timezone.utc)+timedelta(days=3)
        request = folder / "options_chart_request.json"
        save(request, dict(projectId=args.project, backtestId=btid, name="F1 Options",
                           count=5000, start=int(start.timestamp()), end=int(end.timestamp())))
        call(workspace, "qc_connect.py", "call", "backtests/chart/read", "--payload", request,
             "--output", response)


if __name__ == "__main__":
    main()
