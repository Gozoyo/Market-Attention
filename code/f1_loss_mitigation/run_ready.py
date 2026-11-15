"""Keep the existing QuantConnect nodes busy with research jobs whose inputs are ready."""
import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from copy import copy
from pathlib import Path
from subprocess import CalledProcessError

from launch_stage import STAGES
from run_matrix import PERIODS, call, execute, read, save

CORRELATION = {"C1", "X4", "X5"}
OPTION_SIGNALS = {"O2", "O3", "X6_SKEW", "X6_PROB"}
PROBES = [
    ("2012-01-03", "2012-01-13"),
    ("2014-01-02", "2014-01-14"),
    ("2016-01-04", "2016-01-14"),
    ("2019-01-02", "2019-01-14"),
    ("2022-01-03", "2022-01-13"),
    ("2024-01-02", "2024-01-12"),
]
SCOUT = ("C1_HISTORY", "c1_scout")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("project", type=int)
    parser.add_argument("--jobs", type=int, default=6)
    args = parser.parse_args()
    if not 1 <= args.jobs <= 8:
        parser.error("Choose between one and eight simultaneous jobs")
    args.workspace = args.workspace.resolve()
    args.record = args.workspace / "research/f1-loss-mitigation"
    args.collect_only = args.selection_replay = False
    data = args.record / "data"
    features = data / "feature_payload.py"
    plan_file = args.record / "stage_ready.json"
    plan = {}
    scripts = Path(__file__).resolve().parent
    forecasts = STAGES["early"] + STAGES["correlation"] + STAGES["option"] + STAGES["combo"]
    ordinary = forecasts + STAGES["hedge"]
    pending = {(n,p) for n in ordinary for p in PERIODS}
    pending.add(SCOUT)
    pending.update(("SURFACE", f"{s}_{e}_v3") for s,e in PROBES)
    # A prior queue may have started an export before more coverage probes were
    # added. Count that known ID now so it still occupies one local slot.
    pending.update(("SURFACE", path.parent.name) for path in
                   (args.record / "runs/SURFACE").glob("*_v3/run.json")
                   if not path.with_name("result.json").exists())
    done, failed, skipped = set(), set(), set()
    retries = {}
    expanded_surface = None
    surface_payload = correlation_payload = None
    scored = False

    def cli(script, *parameters):
        call(args.workspace, str(scripts / script), *parameters)

    def folder(key):
        return args.record / "runs" / key[0] / key[1]

    def entry(key, status, **details):
        plan["/".join(key)] = dict(status=status, **details)
        save(plan_file, plan)

    def omitted(key, why, **details):
        pending.discard(key)
        skipped.add(key)
        entry(key, why, **details)

    def exported(key):
        chart = folder(key) / "f1_options_full.json"
        if not chart.exists():
            return {}
        return read(chart).get("chart", {}).get("series", {})

    def cloud_job(key, source, multiplier):
        name, period = key
        if name == "SURFACE":
            start, end, attempt = period.split("_")
            cli("run_surface.py", args.workspace, args.project, start, end, "--attempt", attempt)
        else:
            config = copy(args)
            config.features = source
            execute(config, name, period, multiplier)

    def build_payload(output, input_type, chart_paths):
        output.parent.mkdir(parents=True, exist_ok=True)
        if not output.exists():
            raw = output.parent / "observations.json"
            cli("chart_to_features.py", *chart_paths, raw, "--type", input_type)
            cli("prepare_features.py", data, output, "--" + input_type, raw)
        return output

    # Finish or reconcile the benchmarks before using their saved exposures.
    cli("launch_stage.py", args.workspace, args.project, "bench", "--jobs", args.jobs)
    with ThreadPoolExecutor(max_workers=args.jobs) as workers:
        active = {}
        while pending or active:
            terminal = done | failed | skipped
            if SCOUT in done and correlation_payload is None:
                correlation_payload = build_payload(
                    data / "with_c1" / "feature_payload.py", "c1",
                    [folder(SCOUT) / "f1_correlation_full.json"],
                )
            probe_keys = {("SURFACE", f"{s}_{e}_v3") for s,e in PROBES}
            if expanded_surface is None and probe_keys <= terminal:
                starts = [int(k[1][:4]) for k in probe_keys & done if
                          any(exported(k).get(s, {}).get("values") for s in ("O2","O3"))]
                expanded_surface = {
                    ("SURFACE", f"{y}-01-01_{y}-12-31_v3" if y != 2026
                     else "2026-01-01_2026-11-01_v3")
                    for y in range(min(starts), 2027)
                } if starts else set()
                pending.update(expanded_surface)
            if expanded_surface and expanded_surface <= terminal and surface_payload is None:
                charts = [folder(k) / "f1_options_full.json" for k in sorted(expanded_surface & done)
                          if any(exported(k).get(s, {}).get("values") for s in ("O2","O3"))]
                if charts:
                    surface_payload = build_payload(data / "with_surface" / "feature_payload.py",
                                                    "surface", charts)
            if not scored:
                cli("score_matrix.py", args.record)
                scored = True
            matches = read(args.record / "b4_training_matches.json")
            audits = read(args.record / "validator_reports.json")
            b4 = {(f"B4_{name}",p) for name in matches for p in PERIODS}
            pending.update(b4 - terminal - set(active.values()))

            ready = []
            ranks = {name:i for i,name in enumerate(ordinary)}
            # Resume known submitted IDs first, then prioritize early signals and
            # inputs that unlock more jobs. A queued/running cloud job holds a slot.
            def key_order(key):
                state = folder(key) / "run.json"
                known = state.exists() and bool(read(state).get("backtestId"))
                return (not known, ranks.get(key[0], -1 if key[0] in ("C1_HISTORY","SURFACE") else 100),
                        list(PERIODS).index(key[1]) if key[1] in PERIODS else 0, key)

            for key in sorted(pending, key=key_order):
                name, period = key
                source, multiplier = features, None
                if name not in ("SURFACE","C1_HISTORY"):
                    if name in CORRELATION:
                        if correlation_payload is None:
                            if SCOUT in failed:
                                omitted(key, "unavailable", reason="Stock correlation history failed")
                            continue
                        source = correlation_payload
                    if name in OPTION_SIGNALS:
                        if surface_payload is None:
                            if expanded_surface is not None and expanded_surface <= terminal:
                                omitted(key, "unavailable", reason="No verified option-price history")
                            continue
                        source = surface_payload
                    if name.startswith("B4_"):
                        multiplier = matches[name.removeprefix("B4_")]
                    signal = name.removeprefix("H95_") if name.startswith("H95_") else name
                    coverage = read(source.with_suffix(".json"))["availability_by_variant"]
                    gap = coverage.get(signal, {}).get(period)
                    if gap and gap["upper_bound"] < .8 * gap["sessions"]:
                        omitted(key, "unavailable", **gap)
                        continue
                    if name.startswith("H95_"):
                        trigger = (signal, period)
                        if trigger not in terminal:
                            continue
                        ref = next((p for p in audits.get(signal, {}).get("periods", [])
                                    if p["id"] == period), {})
                        if ref.get("research", {}).get("coverage_counts", {}).get("triggered", 0) < 5:
                            omitted(key, "cash trigger was unverified or rare")
                            continue
                ready.append((key, source, multiplier))
            for key, source, multiplier in ready[:args.jobs - len(active)]:
                pending.remove(key)
                active[workers.submit(cloud_job, key, source, multiplier)] = key

            if not active:
                if not pending:
                    break
                raise SystemExit(f"Unresolved dependencies: {sorted(pending)}")
            finished, _ = wait(active, return_when=FIRST_COMPLETED)
            for future in finished:
                key = active.pop(future)
                try:
                    future.result()
                except (SystemExit, CalledProcessError) as exc:
                    if (folder(key) / "capacity_wait.json").exists():
                        pending.add(key)
                        entry(key, "waiting for node")
                    elif ((folder(key) / "run.json").exists()
                          and read(folder(key) / "run.json").get("backtestId")
                          and not (folder(key) / "result.json").exists()
                          and retries.get(key, 0) < 3):
                        # A cloud ID already exists. Resume the read-only wait.
                        retries[key] = retries.get(key, 0) + 1
                        pending.add(key)
                        entry(key, "waiting for cloud result")
                    else:
                        failed.add(key)
                        entry(key, "inspect run ledger", error=str(exc))
                        print(f"{'/'.join(key)} failed: {exc}", flush=True)
                else:
                    done.add(key)
                    entry(key, "completed; score separately")
            scored = False
    cli("score_matrix.py", args.record)
    cli("save_snapshot.py", args.record)
    if failed:
        raise SystemExit(f"Tests needing attention: {sorted(failed)}")


if __name__ == "__main__":
    main()
