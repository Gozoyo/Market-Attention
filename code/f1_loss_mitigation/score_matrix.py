"""Score completed runs using the repository's actual course validator."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
VALIDATOR = REPO / ".agents/skills/qc-guideline-check"
sys.path.insert(0, str(VALIDATOR / "scripts"))
import qc_check as validator

from run_matrix import read, save, PERIODS


def tagged(obj, tag):
    if isinstance(obj, dict):
        for item in obj.values():
            yield from tagged(item, tag)
    if isinstance(obj, list):
        for item in obj:
            yield from tagged(item, tag)
    if isinstance(obj, str) and tag in obj:
        for line in obj.splitlines():
            if tag in line:
                try:
                    yield json.JSONDecoder().raw_decode(line.split(tag, 1)[1].lstrip())[0]
                except ValueError:
                    continue


def get_diag(path):
    return next(tagged(read(path), "R6_STATS "), {}) if path.exists() else {}


def normalized(folder, run):
    b = read(folder / "result.json")["backtest"]
    params = dict(run["parameters"])
    if "run" in params:
        params["run"] = params["run"].split("@", 1)[0]
    code_hash = hashlib.sha256(json.dumps([run["fileSha256"], params], sort_keys=True).encode()).hexdigest()
    base = dict(backtest_id=run["backtestId"], code_hash=code_hash)
    if b.get("error") or not (b.get("completed") and b.get("statistics") and b.get("progress", 0) >= 1):
        return dict(base, error=b.get("error") or "Backtest incomplete")
    chart_path = folder / "strategy_equity_full.json"
    if not chart_path.exists() or not (chart := read(chart_path).get("chart")):
        return dict(base, error="Validator equity chart pending")
    try:
        points = validator.equity_points_from_chart(chart)
    except validator.QCError as exc:
        return dict(base, error=str(exc))
    closes = validator.daily_closes(points)
    reported_end = validator.parse_statistic(b["statistics"].get("End Equity"))
    if reported_end is not None and abs(closes[-1][1]-reported_end) > .02:
        return dict(base, error="Full equity chart misses the final mark; fetch the unresampled series")
    return dict(base, statistics=b["statistics"], equity=points)



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    ledger, variants, diagnostics = [], defaultdict(dict), defaultdict(dict)
    for path in sorted((args.record / "runs").glob("*/*/run.json")):
        candidate, period = path.parts[-3:-1]
        run = read(path)
        folder = path.parent
        row = {k:v for k,v in run.items() if k not in ("source", "projectName")}
        row.update(candidate=candidate, period=period)
        path = folder / "result.json"
        row["status"] = "submitted" if run.get("backtestId") else "pre-submission"
        if path.exists():
            record = normalized(folder, run)
            if period in PERIODS:
                variants[candidate][period] = record
            row["status"] = ("complete" if not record.get("error") else
                             "metrics pending" if record["error"] == "Validator equity chart pending"
                             else record["error"])
            if candidate in ("C1_HISTORY", "SURFACE"):
                probe = read(path)["backtest"]
                row["status"] = probe.get("error") or ("data probe completed" if probe.get("completed") else "data probe pending")
            diag = get_diag(folder / "stats_log.json")
            if diag:
                counts = diag.get("decision_counts", {})
                exposures = diag.get("avg_exposure", {})
                long_exposure = exposures.get("long")
                if long_exposure is None and exposures.get("net") is not None and exposures.get("gross") is not None:
                    long_exposure = (exposures["net"] + exposures["gross"]) / 2
                diagnostics[candidate][period] = {
                    "actual_stock_exposure": long_exposure,
                    "actual_net_exposure": exposures.get("net"),
                    "actual_gross_exposure": diag.get("avg_exposure", {}).get("gross"),
                    "annual_one_way_stock_turnover": diag["annual_one_way_turnover"],
                    "reported_fees": diag["fees"],
                    "order_failures": diag.get("order_failures"),
                    "borrow_cost": diag.get("borrow_cost"),
                    "financing_cost": diag.get("financing_cost"),
                    "option_diagnostics": diag.get("option_diagnostics"),
                    "option_end_mark": diag.get("option_end_mark"),
                    "coverage_counts": counts,
                    "execution_actions": (list(tagged(read(folder / "actions_log.json"), "F1_ACTION "))
                                          if (folder / "actions_log.json").exists() else []),
                    "no_equity_decisions": max(0, diag["days"]-sum(counts.values())) if counts else None,
                }
        ledger.append(row)
    config = read(VALIDATOR / "assets/guidelines.json")
    reports = {name: validator.evaluate(config, results) for name, results in variants.items()}
    for name, report in reports.items():
        for period in report["periods"]:
            p = period["id"]
            if p in diagnostics[name]:
                diag = diagnostics[name][p]
                period["research"] = diag
                counts = diag["coverage_counts"]
                if counts.get("missing", 0) or diag["no_equity_decisions"]:
                    period["warnings"].append("Signal coverage incomplete; this is a neutral-fallback run.")
                if diag["order_failures"]:
                    period["warnings"].append("LEAN rejected orders; reconcile fills before interpreting differences.")
            if p == "oos_b":
                period["warnings"].append("The observed 2022 selloff motivated these rules; diagnostic only.")
    baseline = {p["id"]: p for p in reports.get("B0", {}).get("periods", [])}
    for name, report in reports.items():
        if name == "B0":
            continue
        for p in report["periods"]:
            b = baseline.get(p["id"], {})
            bm, pm = b.get("metrics"), p.get("metrics")
            if bm and pm:
                p["versus_B0"] = dict(
                    return_difference=pm["total_return"] - bm["total_return"],
                    drawdown_difference=pm["max_drawdown"] - bm["max_drawdown"],
                    underwater_months_difference=pm["longest_drawdown_months"] - bm["longest_drawdown_months"],
                    upside_retained=(pm["total_return"]/bm["total_return"]
                                     if p["id"] in ("oos_a","oos_c","stress_covid") and bm["total_return"] > 0 else None))
            match = next((v for v in reports.get(f"B4_{name}", {}).get("periods", [])
                          if v["id"] == p["id"] and v.get("metrics") and v.get("research")), None)
            if match and pm and p.get("research"):
                p["versus_B4"] = dict(
                    return_difference=pm["total_return"] - match["metrics"]["total_return"],
                    drawdown_difference=pm["max_drawdown"] - match["metrics"]["max_drawdown"],
                    exposure_difference=(p["research"]["actual_stock_exposure"] -
                                         match["research"]["actual_stock_exposure"]))
    save(args.record / "ledger.json", ledger)
    save(args.record / "validator_reports.json", reports)
    default_requests = {}
    for name, values in variants.items():
        default_requests[name] = {}
        for period, value in values.items():
            path = args.record / "runs" / name / period / "strategy_equity_validator.json"
            if path.exists() and read(path).get("chart") and not value.get("error"):
                default_requests[name][period] = dict(
                    value, equity=validator.equity_points_from_chart(read(path)["chart"]))
            else:
                default_requests[name][period] = value
    save(args.record / "validator_default_chart_reports.json",
         {name: validator.evaluate(config, results) for name, results in default_requests.items()})


    base = diagnostics["B0"].get("is", {}).get("actual_stock_exposure")
    training_matches = {}
    if base:
        for name, values in diagnostics.items():
            target = values.get("is", {})
            decision = target.get("coverage_counts", {})
            if decision and not decision.get("missing") and not target["no_equity_decisions"] and not name.startswith(("B0","B4","B5","H")):
                training_matches[name] = min(1, max(0, target["actual_stock_exposure"] / base))
    save(args.record / "b4_training_matches.json", training_matches)


if __name__ == "__main__":
    main()
