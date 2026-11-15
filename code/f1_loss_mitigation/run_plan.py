"""Run the staged plan after any existing benchmark driver has finished."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
from time import monotonic, sleep

from launch_stage import STAGES
from run_matrix import PERIODS, call, read


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("workspace", type=Path)
    p.add_argument("project", type=int)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--wait-existing-bench", action="store_true",
                   help="Wait for a separately started B0–B3 driver; do not submit duplicate jobs")
    args = p.parse_args()
    if args.jobs < 1:
        p.error("--jobs must be positive")
    ws = args.workspace.resolve()
    root = ws / "research/f1-loss-mitigation"
    script_dir = Path(__file__).resolve().parent
    bench_paths = [root / "runs" / b / period / "result.json" for b in STAGES["bench"] for period in PERIODS]
    data = root / "data"
    features = data / "feature_payload.py"
    c1 = data / "c1_prehistory.json"
    surf = data / "spxw_surface_features.json"
    prepared = data / "with_c1" / "feature_payload.py"
    full = data / "with_options" / "feature_payload.py"

    def cli(script, *params):
        call(ws, str(script_dir / script), *params)

    def stage(name, payload=features, jobs=args.jobs):
        cli("launch_stage.py", ws, args.project, name, "--features", payload, "--jobs", jobs)

    def surface(window):
        start, end = window
        cli("run_surface.py", ws, args.project, start, end)
        return start, root / f"runs/SURFACE/{start}_{end}/f1_options_full.json"

    def surface_batch(windows, jobs=args.jobs):
        with ThreadPoolExecutor(max_workers=jobs) as workers:
            return list(workers.map(surface, windows))

    if args.wait_existing_bench:
        started = monotonic()
        while not all(x.exists() for x in bench_paths):
            if monotonic() - started >= 4*3600:
                raise SystemExit("Benchmark driver did not finish in four hours; inspect its ledger/log.")
            sleep(15)
    stage("bench")
    probes = (("2012-01-03","2012-01-13"), ("2024-01-02","2024-01-12"))
    if args.jobs >= 4:
        # The already verified macro/VIX inputs are independent of both
        # data checks. Keep the combined workload within the shared limit.
        with ThreadPoolExecutor(max_workers=3) as workers:
            history = workers.submit(stage, "prehistory")
            snapshots = workers.submit(surface_batch, probes, 2)
            early = workers.submit(stage, "early", features, args.jobs - 3)
            early.result()
            history.result()
            probe_results = snapshots.result()
    else:
        stage("early")
        stage("prehistory")
        probe_results = surface_batch(probes)
    c1_chart = root / "runs/C1_HISTORY/c1_scout/f1_correlation_full.json"
    cli("chart_to_features.py", c1_chart, c1, "--type", "c1")
    if not prepared.exists():
        prepared.parent.mkdir(parents=True, exist_ok=True)
        cli("prepare_features.py", data, prepared, "--c1", c1)
    stage("correlation", prepared)

    actual_charts = []
    for start, response in probe_results:
        chart = read(response).get("chart")
        if chart and any(s.get("values") for k,s in chart.get("series", {}).items() if k in ("O2","O3")):
            actual_charts.append(start)
    if actual_charts:
        # Export the full calendar in nonoverlapping yearly jobs, separate from the probes.
        all_paths = []
        windows = [(f"{year}-01-01", f"{year}-12-31" if year < 2026 else "2026-11-01")
                   for year in range(int(min(actual_charts)[:4]), 2027)]
        for _, response in surface_batch(windows):
            if response.exists() and read(response).get("chart"):
                all_paths.append(response)
        if all_paths:
            cli("chart_to_features.py", *all_paths, surf, "--type", "surface")
            if not full.exists():
                full.parent.mkdir(parents=True, exist_ok=True)
                cli("prepare_features.py", data, full, "--c1", c1, "--surface", surf)
    else:
        print("SPXW probes did not yield usable fitted surfaces.", file=sys.stderr, flush=True)
    payload = full if full.exists() else prepared
    stage("option", payload)
    stage("combo", payload)
    stage("hedge", payload)
    stage("b4", payload)
    cli("score_matrix.py", root)
    cli("save_snapshot.py", root, "--audit", payload.with_suffix(".json"))


if __name__ == "__main__":
    main()
