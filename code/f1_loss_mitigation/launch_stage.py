"""Run a named coverage-checked stage, with a bounded number of simultaneous QuantConnect backtests."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from subprocess import CalledProcessError
from pathlib import Path
import sys

from run_matrix import PERIODS, call, execute, read, save

STAGES = {
    "bench": ["B0","B1","B2","B3"],
    "early": ["M1","M2","M3","M4","M5","O1","C2"],
    "correlation": ["C1"],
    "option": ["O2","O3"],
    "combo": ["X1","X2_DOLLAR","X2_GAS","X2_ALL","X3","X4","X5","X6_SKEW","X6_PROB","TREND50","X7"],
    "hedge": ["B5_VOL","B5","H95","HD95","H95_X1","H95_O1","H95_X3"],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("project", type=int)
    parser.add_argument("stage", choices=[*STAGES, "prehistory", "b4"])
    parser.add_argument("--features", type=Path, help="Frozen feature_payload.py for this stage")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--period", nargs="+", choices=PERIODS, default=list(PERIODS))
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    args.workspace = args.workspace.resolve()
    args.record = args.workspace / "research/f1-loss-mitigation"
    args.features = (args.features or args.record / "data/feature_payload.py").resolve()
    args.collect_only = False
    args.selection_replay = False
    sys.path.insert(0, str(args.features.parent))
    plan_path = args.record / f"stage_{args.stage}.json"
    plan = read(plan_path) if plan_path.exists() else {}
    if args.stage == "prehistory":
        execute(args, "C1_HISTORY", "c1_scout")
        return
    if args.stage != "bench":
        coverage = read(args.features.with_suffix(".json"))
    matches = read(args.record / "b4_training_matches.json") if args.stage == "b4" else {}
    candidates = [f"B4_{key}" for key in matches] if args.stage == "b4" else STAGES[args.stage]
    tasks = []
    for name in candidates:
        for period in args.period:
            if args.stage not in ("bench","b4"):
                signal = name.removeprefix("H95_") if name.startswith("H95_") else name
                gaps = coverage["availability_by_variant"].get(signal, {}).get(period)
                if gaps and gaps["upper_bound"] / gaps["sessions"] < .8:
                    plan[f"{name}/{period}"] = dict(status="unavailable", **gaps)
                    save(plan_path, plan)
                    continue
                if name in ("C1","X4","X5"):
                    from feature_payload import DATA
                    if not DATA["c1"]:
                        plan[f"{name}/{period}"] = dict(status="C1 prehistory pending")
                        save(plan_path, plan)
                        continue
                if name.startswith("H95_"):
                    # Require the corresponding cash trigger to have been measured
                    # in LEAN; five daily triggers is a minimum, not evidence of power.
                    audit = read(args.record / "validator_reports.json")
                    reference = next((p for p in audit.get(signal, {}).get("periods", [])
                                      if p["id"] == period), {})
                    if reference.get("research", {}).get("coverage_counts", {}).get("triggered", 0) < 5:
                        plan[f"{name}/{period}"] = dict(status="cash trigger was unverified or rare")
                        save(plan_path, plan)
                        continue
            tasks.append((name, period, matches.get(name.removeprefix("B4_"))))
    failures = []
    with ThreadPoolExecutor(max_workers=args.jobs) as workers:
        futures = {workers.submit(execute, args, *task): task[:2] for task in tasks}
        for future in as_completed(futures):
            name, period = futures[future]
            try:
                future.result()
            except (SystemExit, CalledProcessError) as exc:
                failures.append(f"{name}/{period}")
                plan[f"{name}/{period}"] = dict(status="inspect run ledger", error=str(exc))
                print(f"{name}/{period}: {exc}", file=sys.stderr, flush=True)
            else:
                plan[f"{name}/{period}"] = dict(status="completed; score separately")
            save(plan_path, plan)
    call(args.workspace, str(Path(__file__).with_name("score_matrix.py")), args.record)
    if failures:
        raise SystemExit(f"Inspect {plan_path}: {', '.join(failures)}")


if __name__ == "__main__":
    main()
