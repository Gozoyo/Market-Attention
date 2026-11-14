---
name: quantconnect-research
description: Implement, compile, backtest, and analyze quantitative trading ideas through the QuantConnect REST API. Use for QuantConnect projects, strategy research, cloud backtests, project permissions, and backtest results. Do not use for conceptual finance questions that need no empirical test.
---

# QuantConnect research

Run commands from the user's intended workspace root. Read
[the workflow reference](references/workflow.md) before a project mutation or
backtest. Invoke the deterministic scripts with absolute paths resolved from this
skill directory; do not copy them into the workspace or rewrite their API logic.

Before adding or changing QuantConnect code, confirm the target project. If the
user already identified one project unambiguously in the current conversation,
restate it and proceed. Otherwise, run `scripts/qc_projects.py list --editable`
and ask the user to choose an existing project or approve a new one. Confirm the
exact name of a new project; impose no prefix or naming convention.

The scripts resolve the workspace from the current directory or `QC_WORKSPACE`.
In local sessions, credentials belong in workspace `.qc-credentials.json`; if it
is absent, ensure it and `.qc-projects-cache.json` are ignored by Git and have the
user run `scripts/qc_common.py setup` interactively. In Codex Cloud, use the raw
`QC_USER_ID` and `QC_API_TOKEN` environment variables and never create a credential
file. Environment variables take precedence when both sources exist. Never display,
prompt-copy, commit, package, or log credentials.

For Cloud tasks, this skill must be present in the repository at
`.agents/skills/quantconnect-research/`, and the environment must permit HTTPS to
`www.quantconnect.com`. A personal skill installed only on the user's computer is
not available in Codex Cloud. Read the workflow reference's Cloud setup section
when diagnosing discovery, authentication, or network access.

For existing projects, verify write permission and save a local backup before
editing. Never modify unrelated or read-only projects. The user's backtesting
request authorizes routine uploads, compilation, backtests, fixes, and result reads
inside the confirmed project. It does not authorize resource purchases, paid
optimizations, live deployment, deletion, public sharing, stopping other users'
jobs, or taking another collaborator's edit lock.

Run ordinary experiments sequentially. Use realistic dates, benchmarks, fees,
slippage, warmup, and point-in-time data. Avoid lookahead and survivorship bias.
Use out-of-sample evaluation when it materially improves the answer and record all
tested variants.

Continue through compile and runtime fixes until a completed result answers the
question. Treat timeouts as pending and inspect state before retrying a mutation.
Keep source and run artifacts under `research/<topic>/`. Report observed statistics,
limitations, the project link, backtest name, backtest ID, and local result path.
Do not synthesize a private backtest URL.

