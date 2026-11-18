"""Build a compact 2022 selloff timeline from saved candidate runs."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def read(path):
    return json.loads(path.read_text())


def logs(path):
    payload = read(path)
    return payload.get("logs", payload) if isinstance(payload, dict) else payload


def chart_points(path, series):
    if not path.exists():
        return []
    values = read(path).get("chart", {}).get("series", {}).get(series, {}).get("values", [])
    result = []
    for point in values:
        date = datetime.fromtimestamp(point[0], timezone.utc).date().isoformat()
        if "2022-04-01" <= date < "2022-10-01":
            result.append((date, float(point[-1])))
    return result


def hedge_rows(path):
    if not path.exists():
        return []
    result = []
    for line in logs(path):
        if isinstance(line, str) and "R6_HEDGE " in line:
            raw = line.split("R6_HEDGE ", 1)[1]
            try:
                chunk = json.loads(raw)
            except json.JSONDecodeError:
                end = raw.rfind("},")
                if end < 0:
                    continue
                try:
                    chunk = json.loads(raw[:end+1] + "]")
                except json.JSONDecodeError:
                    continue
            result.extend(chunk)
    return [r for r in result if "2022-04-01" <= r.get("market_date", "") < "2022-10-01"]


def fmt_pct(value):
    return "—" if value is None else f"{100*value:.2f}%"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    metrics = read(args.record/"results/first-stage/candidate_metrics.json")
    candidates = ("DD3", "DD5", "DD5_REC90_2", "EW94", "EW85", "PUT12", "PUT24")
    lines = ["# 2022 selloff timeline", "",
             "The window is April 1–October 1, 2022. Drawdown signals use the independently simulated original-F1 reference portfolio. Stock exposure is the candidate's long allocation as a fraction of NAV. Option delta is signed dollar delta divided by NAV; the short-window option backtests predated daily delta logging, so their delta path comes from the continuous PUT runs.", "",
             "| Candidate | First protection action | Reference loss at action | Stock exposure after action | First restore/re-entry | Min–max stock exposure | Option delta/NAV in 2022 | Hedge cost details |", "|---|---|---:|---:|---|---:|---:|---|"]
    for candidate in candidates:
        run = metrics.get(f"{candidate}/oos_b", {})
        folder = args.record/"runs"/candidate/"oos_b"
        long_points = chart_points(folder/"f1_exposure_full.json", "Long")
        first_action = run.get("first_defensive_date")
        reference_dd = run.get("first_defensive_reference_dd")
        exposure = run.get("first_defensive_long_exposure")
        restore = run.get("first_restore_date")
        action = first_action or "—"
        if candidate.startswith("EW") and not first_action:
            targets = chart_points(folder/"f1_exposure_full.json", "Target")
            if targets:
                initial = targets[0][1]
                cut = next(((d, v) for d, v in targets if v <= 0.9*initial), None)
                action = f"first 10% target trim {cut[0]}" if cut else "no 10% target trim"
        delta_text, cost_text = "—", "—"
        if candidate in ("PUT12", "PUT24"):
            delta_path = args.record/"runs"/candidate/"all"/"hedge_delta_log.json"
            deltas = [r for r in hedge_rows(delta_path) if r.get("option_delta_nav") is not None]
            if deltas:
                values = [r["option_delta_nav"] for r in deltas]
                first_delta = next((r["market_date"] for r in deltas if abs(r["option_delta_nav"]) > 1e-8), None)
                delta_text = f"{fmt_pct(min(values))} to {fmt_pct(max(values))}; first nonzero {first_delta or '—'}"
            stats_path = folder/"stats_log.json"
            if stats_path.exists():
                stat = next((json.loads(line.split("R6_STATS ", 1)[1]) for line in logs(stats_path)
                             if isinstance(line, str) and "R6_STATS " in line), {})
                opt = stat.get("option_diagnostics", {})
                cost_text = (f"premium {fmt_pct((opt.get('actual_gross_long_premium') or 0)/10_000_000)} NAV; "
                             f"fees ${opt.get('contract_fees',0):,.0f}; exits ${opt.get('net_exit_proceeds',0):,.0f}")
        exposure_range = (f"{fmt_pct(min(v for _,v in long_points))}–{fmt_pct(max(v for _,v in long_points))}"
                          if long_points else "—")
        lines.append(f"| {candidate} | {action} | {fmt_pct(reference_dd)} | {fmt_pct(exposure)} | {restore or '—'} | {exposure_range} | {delta_text} | {cost_text} |")
    lines += ["", "DD3 triggered on April 12 at a 3.91% reference drawdown; DD5 and DD5_REC90_2 triggered on April 25 at 5.39%. DD3 and the original DD5 rule did not restore before the window ended. DD5_REC90_2 restored on August 5 under its 90%-of-trigger, two-session recovery rule.", "",
              "The continuous PUT12/PUT24 delta path and option costs are filled in from their completed runs. Missing delta rows mean that result has not yet been collected; they are not zero exposure.", ""]
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output/"2022_timeline.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
