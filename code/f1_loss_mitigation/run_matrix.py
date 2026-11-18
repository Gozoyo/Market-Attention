"""Orchestrate the workspace's stable QuantConnect CLI sequentially."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
import hashlib
import json
import subprocess
import sys
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]
STRATEGY = REPO / "qc/f1_loss_mitigation"
PERIODS = {
    "is": "IS", "oos_b": "oosB", "oos_a": "oosA", "oos_c": "oosC",
    "stress_covid": "covid", "stress_liberation": "lday", "all": "all",
}
BENCH = {"B0": "", "B0_METRIC": "", "B1": "_vc7", "B2": "_mf200", "B3": "_vc7_hs50"}
ADAPTIVE = {
    "M2_VC7": ("M2", "_vc7"),
    "M2_VC10": ("M2", "_vc10"),
    "M2_VC7_C25": ("M2", "_vc7", 0.25),
    "M2_VC7_C75": ("M2", "_vc7", 0.75),
    "M2_VC10_C25": ("M2", "_vc10", 0.25),
    "M2_VC10_C75": ("M2", "_vc10", 0.75),
    "M2T_VC7_C50": ("M2_TREND", "_vc7", 0.5),
    "M2T_VC7_C75": ("M2_TREND", "_vc7", 0.75),
    "M2T_VC10_C50": ("M2_TREND", "_vc10", 0.5),
    "M2T_VC10_C75": ("M2_TREND", "_vc10", 0.75),
    "M2T_VC9_C75": ("M2_TREND", "_vc9", 0.75),
    "M2T_VC12_C75": ("M2_TREND", "_vc12", 0.75),
    "M2T_VC10_C65": ("M2_TREND", "_vc10", 0.65),
    "M2T_VC10_C85": ("M2_TREND", "_vc10", 0.85),
}
OVERLAYS = (
    "M1 M2 M3 M4 M5 C1 O1 O2 O3 C2 X1 X2_DOLLAR X2_GAS X2_ALL X3 "
    "X4 X5 X6_SKEW X6_PROB TREND50 X7 B5_VOL B5 H95 HD95 H95_X1 H95_O1 H95_X3 "
    "DD3 DD5 DD5_REC75_3 DD5_REC90_2 EW94 EW85 PUT12 PUT24"
).split()


def read(path):
    return json.loads(path.read_text())


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def call(workspace, script, *args):
    subprocess.run([sys.executable, str(workspace / script), *map(str, args)],
                   cwd=workspace, check=True)


def execute(args, candidate, period, multiplier=None):
    folder = args.record / "runs" / candidate / period
    folder.mkdir(parents=True, exist_ok=True)
    state, result = folder / "run.json", folder / "result.json"
    stem, option, extra = "overlay.py", "", ["signals.py", "hedge_rules.py", "hedge_book.py", "option_surface.py", "protection_rules.py", args.features]
    params = {}
    source_candidate = candidate
    if candidate in ADAPTIVE:
        adaptive = ADAPTIVE[candidate]
        source_candidate, option = adaptive[:2]
        stem, extra = "overlay.py", ["signals.py", "hedge_rules.py", "hedge_book.py", "option_surface.py", "protection_rules.py", args.features]
        if len(adaptive) > 2:
            params["m2_cut"] = str(adaptive[2])
    if candidate in BENCH:
        stem, option, extra = "benchmark.py", BENCH[candidate], []
    elif candidate == "C1_HISTORY":
        params["candidate"] = candidate
    else:
        params["candidate"] = "B4" if multiplier is not None else source_candidate
        if multiplier is not None:
            params["multiplier"] = f"{multiplier:.8f}"
    if candidate.startswith("DD"):
        extra.append("protection_reference.py")
    run_period = {"c1_scout": "c1Scout"}.get(period, PERIODS.get(period))
    if not run_period:
        raise ValueError(period)
    backtest_timeout = args.backtest_timeout or (7200 if period == "all" or candidate == "C1_HISTORY" else 1800)
    if args.selection_replay:
        if candidate in BENCH or candidate == "C1_HISTORY":
            raise SystemExit("Use the original monthly universe for primary benchmarks and correlation prehistory")
        params["selection_replay"] = "true"
    params["run"] = f"F1|dv=0.5,gpa=0.25,accr=0.25|p50_k15_b30_cap20{option}@{run_period}"
    if args.collect_only and not (state.exists() and result.exists()):
        return
    if not state.exists() or (folder / "capacity_wait.json").exists():
        cmd = ["run", args.project, STRATEGY / stem,
               "--extra-source", REPO / "qc/round6/factor_lib.py",
               "--name", f"F1 mitigation {candidate} {run_period}",
               "--run-dir", folder, "--parameters", json.dumps(params),
               "--poll-interval", 8, "--backtest-timeout", backtest_timeout]
        for source in extra:
            cmd += ["--extra-source", STRATEGY / source]
        call(args.workspace, "scripts/qc_backtest.py", *cmd)
    if not result.exists():
        meta = read(state)
        backtest_id = meta.get("backtestId")
        if not backtest_id:
            raise SystemExit(f"Reconcile cloud state before retrying: {state}")
        call(args.workspace, "scripts/qc_backtest.py", "wait", args.project,
             backtest_id, "--output", result, "--backtest-timeout", backtest_timeout)
    meta, observed = read(state), read(result)["backtest"]
    expected = {"main.py": hashlib.sha256((STRATEGY / stem).read_text().encode()).hexdigest()}
    for name in [REPO / "qc/round6/factor_lib.py", *(STRATEGY / s for s in extra)]:
        expected[name.name] = hashlib.sha256(name.read_text().encode()).hexdigest()
    if meta["projectId"] != args.project or meta["parameters"] != params or meta["fileSha256"] != expected:
        raise SystemExit(f"Run does not match current specification: {state}")
    if observed.get("error"):
        raise SystemExit(f"Runtime error, inspect {result}: {observed['error']}")
    if not (observed.get("completed") and observed.get("statistics") and observed.get("progress", 0) >= 1):
        result.unlink()  # preserve IDs in run.json; refresh status on resume
        raise SystemExit(f"Still pending: {meta['backtestId']}")
    periods = {p["id"]: (p["start"], p["end"]) for p in
               read(REPO/".agents/skills/qc-guideline-check/assets/guidelines.json")["periods"]}
    start, end = periods.get(period, ("2011-01-01", "2026-11-01"))
    charts = ["Strategy Equity"]
    if candidate == "C1_HISTORY":
        charts = ["F1 Correlation"]
    elif candidate not in BENCH:
        charts.append("F1 Exposure")
    for chart, original in ([(n, False) for n in charts] +
                            ([("Strategy Equity", True)] if "Strategy Equity" in charts else [])):
        label = "_validator" if original else "_full"
        chart_file = folder / (chart.lower().replace(" ", "_") + label + ".json")
        if not chart_file.exists() or not read(chart_file).get("chart"):
            payload = folder / "chart_request.json"
            before = datetime.fromisoformat(start).replace(tzinfo=timezone.utc) - timedelta(days=2)
            after = datetime.fromisoformat(end).replace(tzinfo=timezone.utc) + timedelta(days=3)
            save(payload, dict(projectId=args.project, backtestId=meta["backtestId"], name=chart,
                               count=((after-before).days + 10 if original else max(5000, (after-before).days + 10)), start=int(before.timestamp()),
                               end=int(after.timestamp())))
            call(args.workspace, "qc_connect.py", "call", "backtests/chart/read",
                 "--payload", payload, "--output", chart_file)
            if not read(chart_file).get("chart"):
                raise SystemExit(f"Chart not ready; resume collection: {chart_file}")
    if not (folder / "stats_log.json").exists():
        call(args.workspace, "scripts/qc_backtest.py", "logs", args.project,
             meta["backtestId"], "--query", "R6_STATS", "--output", folder / "stats_log.json")
    if candidate not in (*BENCH, "C1_HISTORY") and not (folder / "actions_log.json").exists():
        call(args.workspace, "scripts/qc_backtest.py", "logs", args.project,
             meta["backtestId"], "--query", "F1_ACTION", "--output", folder / "actions_log.json")
    if not (folder / "daily_metrics_log.json").exists():
        call(args.workspace, "scripts/qc_backtest.py", "logs", args.project,
             meta["backtestId"], "--query", "R6_DAILY", "--output", folder / "daily_metrics_log.json")
    if candidate in ("PUT12", "PUT24") and not (folder / "hedge_delta_log.json").exists():
        call(args.workspace, "scripts/qc_backtest.py", "logs", args.project,
             meta["backtestId"], "--query", "R6_HEDGE", "--output", folder / "hedge_delta_log.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, help="Algorithmic Trading workspace")
    parser.add_argument("project", type=int)
    parser.add_argument("--record", type=Path)
    parser.add_argument("--candidate", nargs="+", required=True)
    parser.add_argument("--period", nargs="+", choices=[*PERIODS, "c1_scout"], default=list(PERIODS))
    parser.add_argument("--jobs", type=int, default=1, help="Concurrent run waits/submissions (1-8); uploads are serialized by qc_backtest.py")
    parser.add_argument("--backtest-timeout", type=int, help="Override the wait timeout in seconds; continuous runs default to 7200")
    parser.add_argument("--features", type=Path, default=STRATEGY / "feature_payload.py")
    parser.add_argument("--selection-replay", action="store_true", help="Only after replay parity is verified")
    parser.add_argument("--collect-only", action="store_true", help="Fetch result charts for completed runs only")
    parser.add_argument("--matches", type=Path, help="Candidate-to-B4 multiplier JSON")
    args = parser.parse_args()
    if not 1 <= args.jobs <= 8:
        raise SystemExit("--jobs must be between 1 and 8")
    args.workspace = args.workspace.resolve()
    args.record = (args.record or args.workspace / "research/f1-loss-mitigation").resolve()
    matches = read(args.matches) if args.matches else {}
    tasks = []
    for candidate in args.candidate:
        multiplier = 1.0 if candidate == "B4_PARITY" else (matches.get(candidate.removeprefix("B4_")) if candidate.startswith("B4_") else None)
        if multiplier is None and candidate not in [*BENCH, *OVERLAYS, *ADAPTIVE, "C1_HISTORY"]:
            raise SystemExit(f"Unknown candidate or missing match: {candidate}")
        for period in args.period:
            tasks.append((candidate, period, multiplier))
    if args.jobs == 1:
        for candidate, period, multiplier in tasks:
            execute(args, candidate, period, multiplier)
    else:
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            futures = {pool.submit(execute, args, candidate, period, multiplier): (candidate, period)
                       for candidate, period, multiplier in tasks}
            for future in as_completed(futures):
                candidate, period = futures[future]
                future.result()
                print(f"Completed collection: {candidate}/{period}", flush=True)


if __name__ == "__main__":
    main()
