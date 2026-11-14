#!/usr/bin/env python3
"""Upload code, compile, run, and retrieve a QuantConnect backtest."""

import argparse
import hashlib
import json
from pathlib import Path
import time

from qc_common import api_read, api_request, sanitize
from qc_projects import find_project


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(sanitize(value), indent=2) + "\n")


def wait_for_compile(project_id, compile_id, interval, timeout):
    deadline = time.monotonic() + timeout
    while True:
        result = api_read(
            "compile/read", {"projectId": project_id, "compileId": compile_id}
        )
        state = result.get("state")
        if state in ("BuildSuccess", "BuildError"):
            return result
        if time.monotonic() >= deadline:
            raise SystemExit(
                f"Compile {compile_id} is still {state}; inspect before retrying."
            )
        time.sleep(interval)


def wait_for_backtest(project_id, backtest_id, interval, timeout):
    deadline = time.monotonic() + timeout
    while True:
        result = api_read(
            "backtests/read",
            {"projectId": project_id, "backtestId": backtest_id},
        )
        backtest = result.get("backtest", {})
        complete = (
            backtest.get("completed")
            and backtest.get("statistics")
            and backtest.get("progress", 0) >= 1
        )
        if backtest.get("error") or complete:
            return result
        if time.monotonic() >= deadline:
            raise SystemExit(
                f"Backtest {backtest_id} is still running; inspect before retrying."
            )
        time.sleep(interval)


def verify_writable(project_id):
    find_project(project_id)
    projects = api_read("projects/read", {"projectId": project_id}).get(
        "projects", []
    )
    project = next(
        (item for item in projects if item["projectId"] == project_id), None
    )
    if project is None:
        raise SystemExit(f"Project {project_id} is not accessible.")
    if project.get("owner"):
        return project
    access = api_read("projects/collaboration/read", {"projectId": project_id})
    if access.get("userPermissions") != "write":
        raise SystemExit(f"Project {project_id} is read-only for this account.")
    return project


def run(args):
    project = verify_writable(args.project_id)
    source = args.source.resolve().read_text()
    files = {args.remote_name: source}
    for path in args.extra_source:
        if path.name in files:
            raise SystemExit(f"Duplicate source name: {path.name}")
        files[path.name] = path.read_text()
    parameters = json.loads(args.parameters)
    if not isinstance(parameters, dict):
        raise SystemExit("--parameters must be a JSON object")
    run_dir = args.run_dir.resolve()
    run_dir.mkdir(parents=True, exist_ok=True)
    state = {
        "projectId": args.project_id,
        "projectName": project.get("name"),
        "source": str(args.source.resolve()),
        "sourceSha256": hashlib.sha256(source.encode()).hexdigest(),
        "fileSha256": {
            name: hashlib.sha256(content.encode()).hexdigest()
            for name, content in files.items()
        },
        "parameters": parameters,
        "backtestName": args.name,
    }
    (run_dir / "source.py").write_text(source)
    for name, content in files.items():
        if name != args.remote_name:
            (run_dir / name).write_text(content)
    save_json(run_dir / "run.json", state)

    if args.extra_source:
        existing = {
            item["name"]: item.get("content")
            for item in api_read(
                "files/read", {"projectId": args.project_id}
            ).get("files", [])
        }
    else:
        existing = {args.remote_name: None}
    for name, content in files.items():
        if existing.get(name) == content:
            continue
        api_request(
            "files/update" if name in existing else "files/create",
            {
                "projectId": args.project_id,
                "name": name,
                "content": content,
                "codeSourceId": "Codex global skill",
            },
        )
    uploaded = {
        item["name"]: item.get("content")
        for item in api_read(
            "files/read", {"projectId": args.project_id}
        ).get("files", [])
    }
    if any(uploaded.get(name) != content for name, content in files.items()):
        raise SystemExit(
            "Uploaded source differs from local source; stopped before compile."
        )

    compilation = api_request("compile/create", {"projectId": args.project_id})
    state["compileId"] = compilation["compileId"]
    save_json(run_dir / "run.json", state)
    compilation = wait_for_compile(
        args.project_id, state["compileId"], args.poll_interval,
        args.compile_timeout,
    )
    save_json(run_dir / "compile.json", compilation)
    if compilation.get("state") != "BuildSuccess":
        raise SystemExit(
            "Compilation failed; see compile.json. No backtest was submitted."
        )

    submission = api_request(
        "backtests/create",
        {
            "projectId": args.project_id,
            "compileId": state["compileId"],
            "backtestName": args.name,
            "parameters": parameters,
        },
    )
    state["backtestId"] = submission["backtest"]["backtestId"]
    save_json(run_dir / "run.json", state)
    save_json(run_dir / "submission.json", submission)
    result = wait_for_backtest(
        args.project_id, state["backtestId"], args.poll_interval,
        args.backtest_timeout,
    )
    save_json(run_dir / "result.json", result)
    backtest = result.get("backtest", {})
    print(
        json.dumps(
            {
                "projectId": args.project_id,
                "projectUrl": (
                    f"https://www.quantconnect.com/project/{args.project_id}"
                ),
                "backtestId": state["backtestId"],
                "backtestName": args.name,
                "completed": backtest.get("completed"),
                "error": backtest.get("error"),
                "statistics": backtest.get("statistics", {}),
                "resultPath": str(run_dir / "result.json"),
            },
            indent=2,
        )
    )
    if backtest.get("error"):
        raise SystemExit(1)


def status(args):
    result = api_read(
        "backtests/read",
        {"projectId": args.project_id, "backtestId": args.backtest_id},
    )
    output = sanitize(result)
    output["projectUrl"] = (
        f"https://www.quantconnect.com/project/{args.project_id}"
    )
    if args.output:
        save_json(args.output, output)
        backtest = result.get("backtest", {})
        print(
            json.dumps(
                {key: backtest.get(key) for key in
                 ("backtestId", "status", "completed", "error", "statistics")}
            )
        )
    else:
        print(json.dumps(output, indent=2))


def logs(args):
    result = api_read(
        "backtests/read/log",
        {
            "projectId": args.project_id,
            "backtestId": args.backtest_id,
            "query": args.query,
            "start": args.start,
            "end": args.end,
        },
    )
    if args.output:
        save_json(args.output, result)
        print(f"Saved {result.get('length')} log lines to {args.output}")
    else:
        print(json.dumps(sanitize(result), indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    execute = commands.add_parser("run", help="Upload and complete one backtest")
    execute.add_argument("project_id", type=int)
    execute.add_argument("source", type=Path)
    execute.add_argument("--name", required=True)
    execute.add_argument("--run-dir", type=Path, required=True)
    execute.add_argument("--remote-name", default="main.py")
    execute.add_argument("--extra-source", type=Path, action="append", default=[])
    execute.add_argument("--parameters", default="{}")
    execute.add_argument("--poll-interval", type=float, default=5)
    execute.add_argument("--compile-timeout", type=int, default=180)
    execute.add_argument("--backtest-timeout", type=int, default=900)
    execute.set_defaults(func=run)

    check = commands.add_parser("status", help="Read an existing backtest")
    check.add_argument("project_id", type=int)
    check.add_argument("backtest_id")
    check.add_argument("--output", type=Path)
    check.set_defaults(func=status)

    log_reader = commands.add_parser("logs", help="Read backtest runtime logs")
    log_reader.add_argument("project_id", type=int)
    log_reader.add_argument("backtest_id")
    log_reader.add_argument("--start", type=int, default=0)
    log_reader.add_argument("--end", type=int, default=200)
    log_reader.add_argument("--query", default="")
    log_reader.add_argument("--output", type=Path)
    log_reader.set_defaults(func=logs)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
