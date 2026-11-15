"""Capture a compact version-controlled snapshot of completed results and data gaps."""
import argparse
from pathlib import Path
import shutil

from run_matrix import REPO, read


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("--audit", type=Path)
    args = parser.parse_args()
    target = REPO / "results_f1_loss_mitigation"
    for path in ("ledger.json","validator_reports.json","validator_default_chart_reports.json","b4_training_matches.json"):
        shutil.copyfile(args.record / path, target / path)
    surface_audit = args.record / "data/with_surface/feature_payload.json"
    audit = args.audit or (surface_audit if surface_audit.exists() else args.record / "data/feature_payload.json")
    shutil.copyfile(audit, target / "feature_audit.json")
    outcomes = args.record / "stage_ready.json"
    if outcomes.exists():
        shutil.copyfile(outcomes, target / "test_outcomes.json")
    reports = read(target / "validator_reports.json")
    ledger = read(target / "ledger.json")
    data = read(target / "feature_audit.json")
    complete = [row for row in ledger if row["status"] == "complete"]
    lines = [
        "# Completed results and current gaps", "",
        f"{len(complete)} course backtests are scored in this snapshot.",
        "Scores use the full-resolution equity chart and the course validator formulas. "
        "The default chart response is also retained.", "",
        "| Candidate | Window | QC net profit | Validator return | Max drawdown | Months underwater | QC Sharpe | Daily volatility | Average stock exposure | QC Backtest ID |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for name, report in reports.items():
        for p in report["periods"]:
            m = p.get("metrics")
            if not m:
                continue
            exposure = p.get("research", {}).get("actual_stock_exposure")
            ext = f"{exposure:.2%}" if exposure is not None else "n/a"
            net = p["qc_statistics"].get("Net Profit", "n/a")
            lines.append(f"| {name} | {p['id']} | {net} | {m['total_return']:.2%} | {m['max_drawdown']:.2%} | "
                         f"{m['longest_drawdown_months']:.2f} | {m['sharpe_ratio']:.3f} | "
                         f"{m['daily_volatility']:.2%} | {ext} | `{p['backtest_id']}` |")
    lines += ["", "Per-rule scores, other trading diagnostics and any warnings: [validator report](validator_reports.json).",
              "Names and IDs: [run ledger](ledger.json). Skips and execution status: [test outcomes](test_outcomes.json).", "",
              "## Point-in-time data", "",
              "Days with a valid threshold / equity sessions. For C1, see the realized coverage in the validator report.", "",
              "| Signal | IS | A | B | C | COVID | Liberation Day |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for name, windows in data["coverage"].items():
        lines.append("| " + " | ".join([name]+[f"{p['available']}/{p['sessions']}" for p in windows.values()])+" |")
    lines += ["", "Window B is diagnostic. These dates and counts describe the signal calculation; "
              "they do not establish position changes or trading performance.", "",
              "| Rule | Trigger sessions | First eligible trim | First confirmed clear afterward |",
              "|---|---:|---|---|"]
    for name in ("M1","M2","M3","M4","M5","O1","O2","O3","C2","X1","X3"):
        if name not in data["offline_timing"]:
            continue
        t = data["offline_timing"][name]["oos_b"]
        lines.append(f"| {name} | {t['triggered']} | {t['first_trim'] or '—'} | {t['first_restore'] or '—'} |")
    (target / "snapshot.md").write_text("\n".join(lines)+"\n")


if __name__ == "__main__":
    main()
