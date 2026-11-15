"""Run the adaptive F1 cap/signal queue with bounded parallelism."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from subprocess import CalledProcessError
import sys

from run_matrix import PERIODS, execute, read, save


OPENING = {
    "M2_VC7": "7% cap with the existing 20-session, 80th-percentile M2 rule",
    "M2_VC10": "10% cap with the existing 20-session, 80th-percentile M2 rule",
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("workspace", type=Path)
    p.add_argument("project", type=int)
    p.add_argument("--jobs", type=int, default=8)
    p.add_argument("--record", type=Path)
    p.add_argument("--features", type=Path)
    p.add_argument("--candidate", nargs="+", default=list(OPENING))
    p.add_argument("--phase", default="opening")
    args = p.parse_args()
    if not 1 <= args.jobs <= 8:
        p.error("Choose between one and eight simultaneous jobs")
    args.workspace = args.workspace.resolve()
    args.record = (args.record or args.workspace / "research/f1-cap-yield-adaptive").resolve()
    args.features = (args.features or args.workspace / "research/f1-loss-mitigation/data/feature_payload.py").resolve()
    args.record.mkdir(parents=True, exist_ok=True)
    args.collect_only = False
    args.selection_replay = False
    plan_path = args.record / f"{args.phase}_queue.json"
    plan = read(plan_path) if plan_path.exists() else {
        "phase": args.phase,
        "projectId": args.project,
        "features": str(args.features),
        "jobs": args.jobs,
        "candidates": {k: OPENING.get(k, "user-selected adaptive candidate") for k in args.candidate},
        "tasks": {},
    }
    tasks = [(candidate, period) for candidate in args.candidate for period in PERIODS]
    futures = {}
    failures = []
    with ThreadPoolExecutor(max_workers=args.jobs) as workers:
        for candidate, period in tasks:
            state = args.record / "runs" / candidate / period / "result.json"
            if state.exists():
                plan["tasks"][f"{candidate}/{period}"] = {"status": "already complete; reused"}
                continue
            futures[workers.submit(execute, args, candidate, period)] = (candidate, period)
        save(plan_path, plan)
        for future in as_completed(futures):
            candidate, period = futures[future]
            key = f"{candidate}/{period}"
            try:
                future.result()
            except (SystemExit, CalledProcessError) as exc:
                failures.append(key)
                plan["tasks"][key] = {"status": "needs review", "error": str(exc)}
                print(f"{key}: {exc}", file=sys.stderr, flush=True)
            else:
                plan["tasks"][key] = {"status": "completed"}
            save(plan_path, plan)
    if failures:
        raise SystemExit("Opening tests needing review: " + ", ".join(sorted(failures)))


if __name__ == "__main__":
    main()
