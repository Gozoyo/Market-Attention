#!/usr/bin/env python3
"""Inspect, create, and back up QuantConnect projects without ad-hoc API code."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import time

from qc_common import (
    DEFAULT_ORGANIZATION, WORKSPACE, api_read, api_request, sanitize,
)

CACHE = WORKSPACE / ".qc-projects-cache.json"
CACHE_MAX_AGE_SECONDS = 24 * 60 * 60


def read_cache():
    if not CACHE.exists():
        return None
    try:
        cached = json.loads(CACHE.read_text())
    except (json.JSONDecodeError, OSError):
        return None
    return cached if isinstance(cached.get("projects"), list) else None


def write_cache(rows, refreshed_at=None):
    refreshed_at = time.time() if refreshed_at is None else refreshed_at
    payload = {
        "refreshedAt": datetime.fromtimestamp(
            refreshed_at, tz=timezone.utc
        ).isoformat(),
        "refreshedAtEpoch": refreshed_at,
        "maxAgeSeconds": CACHE_MAX_AGE_SECONDS,
        "projects": rows,
    }
    temporary = CACHE.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, indent=2) + "\n")
    temporary.replace(CACHE)


def cache_is_fresh(cached):
    timestamp = cached.get("refreshedAtEpoch")
    return (
        isinstance(timestamp, (int, float))
        and time.time() - timestamp < CACHE_MAX_AGE_SECONDS
    )


def fetch_project_rows():
    projects = api_read("projects/read").get("projects", [])
    rows = []
    for project in projects:
        permission = "write" if project.get("owner") else "read"
        if not project.get("owner"):
            detail = api_read(
                "projects/collaboration/read",
                {"projectId": project["projectId"]},
            )
            permission = detail.get("userPermissions", "read")
        rows.append(
            {
                "projectId": project["projectId"],
                "name": project["name"],
                "organizationId": project.get("organizationId"),
                "language": project.get("language"),
                "owner": bool(project.get("owner")),
                "permission": permission,
                "editable": permission == "write",
            }
        )
    write_cache(rows)
    return rows


def project_rows(force_refresh=False):
    cached = read_cache()
    if not force_refresh and cached and cache_is_fresh(cached):
        return cached["projects"]
    return fetch_project_rows()


def list_projects(args):
    rows = project_rows(force_refresh=args.refresh)
    if args.editable:
        rows = [row for row in rows if row["editable"]]
    if args.json:
        print(json.dumps(rows, indent=2))
        return
    print("ID       Edit  Own   Language  Project")
    for row in rows:
        print(
            f"{row['projectId']:<8} "
            f"{'yes' if row['editable'] else 'no':<5} "
            f"{'yes' if row['owner'] else 'no':<5} "
            f"{(row['language'] or '-'):<8}  {row['name']}"
        )


def find_project(project_id, force_refresh=False):
    for row in project_rows(force_refresh=force_refresh):
        if row["projectId"] == project_id:
            return row
    raise SystemExit(f"Project {project_id} is not accessible to this account.")


def inspect_project(args):
    row = find_project(args.project_id)
    files = api_read("files/read", {"projectId": args.project_id}).get("files", [])
    print(json.dumps({"project": row, "files": sanitize(files)}, indent=2))


def backup_project(args):
    row = find_project(args.project_id)
    files = api_read("files/read", {"projectId": args.project_id}).get("files", [])
    destination = args.destination.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    for item in files:
        target = (destination / item["name"]).resolve()
        if destination not in target.parents:
            raise SystemExit(f"Unsafe project filename: {item['name']}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(item.get("content", ""))
    manifest = {"project": row, "files": [item["name"] for item in files]}
    (destination / "project.json").write_text(
        json.dumps(manifest, indent=2) + "\n"
    )
    print(f"Backed up {len(files)} files to {destination}")


def create_project(args):
    result = api_request(
        "projects/create",
        {
            "name": args.name,
            "language": args.language,
            "organizationId": args.organization_id,
        },
    )
    created = result["projects"][0]
    cached = read_cache()
    rows = cached["projects"] if cached and cache_is_fresh(cached) else []
    rows = [row for row in rows if row["projectId"] != created["projectId"]]
    rows.append(
        {
            "projectId": created["projectId"],
            "name": created["name"],
            "organizationId": created.get("organizationId", args.organization_id),
            "language": created.get("language", args.language),
            "owner": True,
            "permission": "write",
            "editable": True,
        }
    )
    refreshed_at = cached.get("refreshedAtEpoch") if cached else 0
    write_cache(rows, refreshed_at=refreshed_at)
    print(json.dumps(sanitize(result), indent=2))


def cache_info(args):
    cached = read_cache()
    if not cached:
        print(json.dumps({"exists": False, "fresh": False}, indent=2))
        return
    print(
        json.dumps(
            {
                "exists": True,
                "fresh": cache_is_fresh(cached),
                "refreshedAt": cached.get("refreshedAt"),
                "projectCount": len(cached["projects"]),
                "path": str(CACHE),
            },
            indent=2,
        )
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    listing = commands.add_parser("list", help="List projects and permissions")
    listing.add_argument("--editable", action="store_true")
    listing.add_argument("--json", action="store_true")
    listing.add_argument("--refresh", action="store_true")
    listing.set_defaults(func=list_projects)

    info = commands.add_parser("cache-info", help="Show cache age and location")
    info.set_defaults(func=cache_info)

    inspect = commands.add_parser("inspect", help="Show project metadata and files")
    inspect.add_argument("project_id", type=int)
    inspect.set_defaults(func=inspect_project)

    backup = commands.add_parser("backup", help="Download all project files")
    backup.add_argument("project_id", type=int)
    backup.add_argument("destination", type=Path)
    backup.set_defaults(func=backup_project)

    create = commands.add_parser("create", help="Create a user-confirmed project")
    create.add_argument("name")
    create.add_argument("--language", choices=("Py", "C#"), default="Py")
    create.add_argument("--organization-id", default=DEFAULT_ORGANIZATION)
    create.set_defaults(func=create_project)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
