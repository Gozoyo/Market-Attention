# QuantConnect workflow

Set `SKILL_ROOT` to the directory containing this skill and run commands from the
workspace root. All scripts use only Python's standard library.

## Authentication modes

For a local Codex session, run `qc_common.py setup` once from the intended
workspace root. This creates `.qc-credentials.json`; keep it and
`.qc-projects-cache.json` out of Git.

For Codex Cloud, store this skill in the repository at
`.agents/skills/quantconnect-research/`. Configure these two Cloud environment
variables with the raw QuantConnect credentials:

- `QC_USER_ID`: the numeric QuantConnect user ID
- `QC_API_TOKEN`: the QuantConnect API token

Do not use an HTTP/network-secret placeholder for `QC_API_TOKEN`: the script needs
the raw token inside the environment to compute QuantConnect's timestamped SHA-256
authentication digest. Never echo either value. Allow outbound HTTPS to
`www.quantconnect.com`, publish or republish the Cloud environment, and start a new
task so the updated environment and repository skill are loaded.

Environment variables take precedence over the local credential file. The project
cache remains workspace-local and is created automatically when project discovery
runs.

```bash
python3 "$SKILL_ROOT/scripts/qc_common.py" check
python3 "$SKILL_ROOT/scripts/qc_projects.py" list --editable
python3 "$SKILL_ROOT/scripts/qc_projects.py" inspect PROJECT_ID
python3 "$SKILL_ROOT/scripts/qc_projects.py" backup PROJECT_ID research/TOPIC/project-backup
python3 "$SKILL_ROOT/scripts/qc_projects.py" create "USER-CONFIRMED NAME"
python3 "$SKILL_ROOT/scripts/qc_backtest.py" run PROJECT_ID research/TOPIC/main.py \
  --name "BACKTEST NAME" --run-dir research/TOPIC/runs/BASELINE
python3 "$SKILL_ROOT/scripts/qc_backtest.py" status PROJECT_ID BACKTEST_ID
python3 "$SKILL_ROOT/scripts/qc_backtest.py" logs PROJECT_ID BACKTEST_ID
```

The project catalog is cached for 24 hours. Project creation updates it immediately.
Use `list --refresh` only when the user requests current state or observed access
conflicts with cached permissions.

`qc_backtest.py run` verifies write access and exact uploaded content, then compiles,
submits one backtest, polls it, and writes `run.json`, `compile.json`,
`submission.json`, and `result.json`. It stops before backtesting on permission,
upload, or compile failures. A timeout never automatically retries a mutation.

For an existing project, back it up before upload. Build strategy source locally
under `research/<topic>/`. Use `--extra-source PATH` for additional files. Save
each experimental variant to a separate run directory.

The default QuantConnect organization is DUKE_MA585
(`e3a15592dbe2edf951f72e5646f79de2`). Override project creation with
`--organization-id` when the user confirms another organization.

The project page is `https://www.quantconnect.com/project/PROJECT_ID`. Provide the
backtest name and ID. QuantConnect only supplies a shareable backtest URL after the
result is deliberately made public; changing visibility requires explicit consent.

