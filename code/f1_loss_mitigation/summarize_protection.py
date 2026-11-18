"""Summarize the faster-protection comparison against the saved F1 baseline."""
import argparse
import csv
import json
from datetime import datetime, timezone
from math import sqrt
from pathlib import Path


WINDOWS = ("is", "oos_a", "oos_b", "oos_c", "stress_covid", "stress_liberation")
BASELINE = "B0"
CANDIDATES = ("DD3", "DD5", "DD5_REC90_2", "EW94", "EW85", "PUT12", "PUT24",
              "B4_DD3", "B4_DD5_REC90_2")
REQUIREMENTS = {
    "max_dd": ("max drawdown", "<10%", lambda x: x < 0.10),
    "longest_underwater_months": ("drawdown duration", "<4 months", lambda x: x < 4.0),
    "sharpe": ("Sharpe", ">=0.60", lambda x: x >= 0.60),
    "daily_vol": ("daily volatility", "<1%", lambda x: x < 0.01),
}


def read_json(path):
    return json.loads(path.read_text())


def log_lines(path):
    payload = read_json(path)
    return payload.get("logs", payload) if isinstance(payload, dict) else payload


def tagged_json(path, tag):
    for line in log_lines(path):
        if not isinstance(line, str) or f"{tag} " not in line:
            continue
        try:
            return json.loads(line.split(f"{tag} ", 1)[1])
        except json.JSONDecodeError:
            # QuantConnect truncates individual runtime log lines at 8 KB.
            # DD runs previously embedded thousands of reference rows in this
            # summary log. Preserve its valid prefix and ignore that oversized field.
            raw = line.split(f"{tag} ", 1)[1]
            marker = '"protection_reference_path":'
            if marker in raw:
                return json.loads(raw.split(marker, 1)[0] + marker + "null}")
            return {}
    return None


def daily_metrics(folder):
    path = folder / "daily_metrics_log.json"
    if not path.exists():
        return {}
    rows = {}
    for line in log_lines(path):
        if not isinstance(line, str) or "R6_DAILY " not in line:
            continue
        for day, nav, daily_return, bil_return in json.loads(line.split("R6_DAILY ", 1)[1]):
            rows[day] = (float(nav), float(daily_return), float(bil_return))
    if not rows:
        return {}
    days = sorted(rows)
    ordered = [rows[d] for d in days]
    nav = [10_000_000.0] + [row[0] for row in ordered]
    returns = [row[1] for row in ordered]
    bil = [row[2] for row in ordered]
    wealth = [10_000_000.0]
    peak = 10_000_000.0
    max_dd = 0.0
    current_start = None
    episodes = []
    for day, value in zip(days, nav[1:]):
        peak = max(peak, value)
        drawdown = 1.0 - value / peak
        max_dd = max(max_dd, drawdown)
        if drawdown > 1e-12:
            current_start = current_start or datetime.fromisoformat(day).date()
        elif current_start is not None:
            duration = (datetime.fromisoformat(day).date()-current_start).days
            episodes.append((duration, False))
            current_start = None
    end_censored = current_start is not None
    if current_start is not None:
        episodes.append(((datetime.fromisoformat(days[-1]).date()-current_start).days, True))
    longest_days = max((d for d, _ in episodes), default=0)
    longest_censored = any(d == longest_days and censored for d, censored in episodes) and longest_days > 0
    excess = [r - rf for r, rf in zip(returns, bil)]
    mean_excess = sum(excess) / len(excess)
    avg_excess_sq = sum((x - mean_excess) ** 2 for x in excess) / (len(excess) - 1) if len(excess) > 1 else 0.0
    mean_return = sum(returns) / len(returns)
    daily_var = sum((x - mean_return) ** 2 for x in returns) / (len(returns) - 1) if len(returns) > 1 else 0.0
    return {
        "max_dd": max_dd,
        "longest_underwater_months": longest_days / 30.4375,
        "underwater_censored": longest_censored,
        "end_drawdown_censored": end_censored,
        "underwater_duration_days": longest_days,
        "sharpe": mean_excess / sqrt(avg_excess_sq) * sqrt(252) if avg_excess_sq > 0 else 0.0,
        "daily_vol": sqrt(daily_var),
        "cagr": (nav[-1] / nav[0]) ** (252.0 / len(returns)) - 1.0,
        "avg_gross_exposure": None,
        "days": len(returns),
    }


def baseline_chart_metrics(folder):
    path = folder / "strategy_equity_validator.json"
    if not path.exists():
        return {}
    chart = read_json(path).get("chart", {})
    values = chart.get("series", {}).get("Equity", {}).get("values", [])
    by_day = {}
    for point in values:
        day = datetime.fromtimestamp(point[0], timezone.utc).date().isoformat()
        by_day[day] = float(point[-1])
    days = sorted(by_day)
    nav = [10_000_000.0] + [by_day[day] for day in days]
    peak, max_dd = 10_000_000.0, 0.0
    current_start = None
    episodes = []
    for day, value in zip(days, nav[1:]):
        peak = max(peak, value)
        drawdown = 1.0-value/peak
        max_dd = max(max_dd, drawdown)
        current_date = datetime.fromisoformat(day).date()
        if drawdown > 1e-12:
            current_start = current_start or current_date
        elif current_start is not None:
            episodes.append(((current_date-current_start).days, False))
            current_start = None
    end_censored = current_start is not None
    if current_start is not None:
        episodes.append(((datetime.fromisoformat(days[-1]).date()-current_start).days, True))
    longest_days = max((d for d, _ in episodes), default=0)
    longest_censored = any(d == longest_days and censored for d, censored in episodes) and longest_days > 0
    returns = [nav[i]/nav[i-1]-1 for i in range(1, len(nav))]
    mean = sum(returns)/len(returns) if returns else 0.0
    variance = sum((x-mean)**2 for x in returns)/(len(returns)-1) if len(returns)>1 else 0.0
    return {"max_dd": max_dd, "longest_underwater_months": longest_days/30.4375,
            "underwater_duration_days": longest_days,
            "underwater_censored": longest_censored,
            "end_drawdown_censored": end_censored,
            "daily_vol": sqrt(variance),
            "cagr": (nav[-1]/nav[0])**(252/len(returns))-1 if returns else None}


def percent_stat(value):
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value) / 100 if abs(value) > 1 else float(value)
    return float(str(value).replace("%", "")) / 100


def load_run(folder, candidate, window):
    meta = read_json(folder / "run.json")
    stats = tagged_json(folder / "stats_log.json", "R6_STATS")
    daily = daily_metrics(folder)
    if not daily:
        daily = baseline_chart_metrics(folder)
    result = read_json(folder / "result.json").get("backtest", {})
    if not stats and not daily:
        raise SystemExit(f"Missing usable metrics for {candidate}/{window}: {folder}")
    qc_stats = result.get("statistics", {})
    action = restore = None
    actions_file = folder / "actions_log.json"
    if actions_file.exists():
        entries = []
        for line in log_lines(actions_file):
            if not isinstance(line, str) or "F1_ACTION " not in line:
                continue
            event = json.loads(line.split("F1_ACTION ", 1)[1])
            entries.append(event)
        if entries:
            action = next((event for event in entries if event.get("defensive")), None)
            if action:
                restore = next((event for event in entries
                                if not event.get("defensive") and event.get("date", "") > action.get("date", "")), None)
    net_profit = percent_stat(qc_stats.get("Net Profit"))
    record = {
        "candidate": candidate,
        "window": window,
        "backtest_id": meta.get("backtestId"),
        "backtest_name": meta.get("backtestName"),
        "max_dd": daily.get("max_dd", stats.get("max_dd")),
        "longest_underwater_months": daily.get("longest_underwater_months", stats.get("longest_underwater_months")),
        "underwater_duration_days": daily.get("underwater_duration_days"),
        "underwater_censored": daily.get("underwater_censored"),
        "end_drawdown_censored": daily.get("end_drawdown_censored"),
        "sharpe": daily.get("sharpe", stats.get("sharpe")),
        "daily_vol": daily.get("daily_vol", stats.get("daily_vol")),
        "cagr": daily.get("cagr", stats.get("cagr")),
        "net_profit": net_profit,
        "qc_sharpe": float(qc_stats["Sharpe Ratio"]) if qc_stats.get("Sharpe Ratio") is not None else None,
        "avg_gross_exposure": (stats.get("avg_exposure") or {}).get("gross", daily.get("avg_gross_exposure")),
        "annual_traded_x_nav": stats.get("annual_traded_x_nav"),
        "fees": stats.get("fees"),
        "option_diagnostics": stats.get("option_diagnostics"),
        "option_end_mark": stats.get("option_end_mark"),
        "net_option_hedge_pnl": (
            -(stats.get("option_diagnostics") or {}).get("net_option_fill_debit", 0.0)
            + (stats.get("option_end_mark") or 0.0)
            - (stats.get("option_diagnostics") or {}).get("contract_fees", 0.0)
            if stats.get("option_diagnostics") is not None else None),
        "candidate_params": meta.get("parameters", {}),
        "first_defensive_date": action.get("date") if action else None,
        "first_defensive_reference_dd": action.get("reference_drawdown") if action else None,
        "first_defensive_long_exposure": action.get("actual_long") if action else None,
        "first_restore_date": restore.get("date") if restore else None,
        "raw_stats": stats,
    }
    return record


def check(record, metric):
    if metric == "stress_return":
        value = record["net_profit"]
        return value is not None and value >= -0.15
    value = record.get(metric)
    return value is not None and REQUIREMENTS[metric][2](value)


def baseline_path(record_root, workspace, window):
    return workspace / "research/f1-loss-mitigation/runs/B0" / window


def fmt(value, style):
    if value is None:
        return "—"
    if style == "pct":
        return f"{100*value:.2f}%"
    if style == "pct3":
        return f"{100*value:.3f}%"
    if style == "months":
        return f"{value:.1f} mo"
    if style == "number":
        return f"{value:.3f}"
    if style == "money":
        return f"${value:,.0f}"
    return str(value)


def checked(record, metric, style):
    value = record["net_profit"] if metric == "stress_return" else record.get(metric)
    shown = fmt(value, style)
    if metric == "longest_underwater_months" and record.get("underwater_censored"):
        shown += "†"
    return f"{shown} {'✓' if check(record, metric) else '✗'}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("record", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = {}
    for window in WINDOWS:
        data[(BASELINE, window)] = load_run(baseline_path(args.record, args.workspace, window), BASELINE, window)
        for candidate in CANDIDATES:
            data[(candidate, window)] = load_run(args.record / "runs" / candidate / window, candidate, window)

    rows = []
    for (candidate, window), record in data.items():
        metrics = ("stress_return",) if window.startswith("stress_") else tuple(REQUIREMENTS)
        for metric in metrics:
            threshold = "net return >= -15%" if metric == "stress_return" else f"{REQUIREMENTS[metric][0]} {REQUIREMENTS[metric][1]}"
            value = record["net_profit"] if metric == "stress_return" else record.get(metric)
            rows.append({"candidate": candidate, "window": window, "metric": metric,
                         "requirement": threshold, "value": value,
                         "pass": check(record, metric), "backtest_id": record["backtest_id"]})

    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "validation_values.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    (args.output / "candidate_metrics.json").write_text(json.dumps(
        {f"{candidate}/{window}": record for (candidate, window), record in data.items()},
        indent=2) + "\n")

    summaries = []
    for candidate in (BASELINE, *CANDIDATES):
        count = sum(row["pass"] for row in rows if row["candidate"] == candidate)
        comparisons = []
        for window in WINDOWS:
            metrics = ("stress_return",) if window.startswith("stress_") else tuple(REQUIREMENTS)
            for metric in metrics:
                base = data[(BASELINE, window)]
                current = data[(candidate, window)]
                if not check(base, metric):
                    base_value = base["net_profit"] if metric == "stress_return" else base[metric]
                    current_value = current["net_profit"] if metric == "stress_return" else current[metric]
                    threshold = -0.15 if metric == "stress_return" else (0.10 if metric == "max_dd" else 4.0 if metric == "longest_underwater_months" else 0.60 if metric == "sharpe" else 0.01)
                    # Fraction of the baseline's distance to threshold closed, capped at 100%.
                    denominator = abs(base_value - threshold) if base_value is not None else 0
                    progress = max(0.0, min(1.0, (abs(base_value - threshold) - abs(current_value - threshold)) / denominator)) if denominator and current_value is not None else 0.0
                    comparisons.append((check(current, metric), progress))
        gains = sum(1 for passed, _ in comparisons if passed)
        progress = sum(part for _, part in comparisons)
        new_failures = sum(1 for window in WINDOWS for metric in (("stress_return",) if window.startswith("stress_") else tuple(REQUIREMENTS))
                           if check(data[(BASELINE, window)], metric) and not check(data[(candidate, window)], metric))
        summaries.append({"candidate": candidate, "passed": count, "checks": 18,
                          "gains_on_baseline_failures": gains,
                          "baseline_fail_distance_closed": round(progress, 3),
                          "new_failures_vs_baseline": new_failures})
    (args.output / "candidate_scores.json").write_text(json.dumps(summaries, indent=2) + "\n")

    core_windows = ("is", "oos_a", "oos_b", "oos_c")
    screen_lines = ["# Advancement screen", "",
                    "The plan's provisional screen allows at most a 0.05 Sharpe reduction in each core window, requires at least 20% lower maximum drawdown in two windows including IS, limits any drawdown or duration worsening to 10% across all six windows, and requires both stress returns above −15%. These are research thresholds, not investment guarantees.", "",
                    "| Candidate | Sharpe budget | ≥20% DD reduction in 2 incl. IS | No >10% DD/duration worsening | Stress returns | Advance screen |", "|---|:---:|:---:|:---:|:---:|:---:|"]
    screen_details = ["", "## Window-by-window changes", "",
                      "Sharpe and drawdown changes are relative to B0. Duration change is candidate minus B0 in months; positive means longer underwater.", "",
                      "| Candidate | Window | Δ Sharpe | Max DD reduction | Duration change | Net return |", "|---|---|---:|---:|---:|---:|"]
    for candidate in CANDIDATES:
        sharpe_ok = all(data[(candidate, w)]["sharpe"] - data[(BASELINE, w)]["sharpe"] >= -0.05 for w in core_windows)
        dd_reductions = {
            w: ((data[(BASELINE, w)]["max_dd"] - data[(candidate, w)]["max_dd"])
                / data[(BASELINE, w)]["max_dd"] if data[(BASELINE, w)]["max_dd"] else 0.0)
            for w in WINDOWS if not w.startswith("stress_")
        }
        dd_ok = dd_reductions["is"] >= 0.20 and sum(v >= 0.20 for v in dd_reductions.values()) >= 2
        risk_ok = True
        for w in ("is", "oos_a", "oos_b", "oos_c", "stress_covid", "stress_liberation"):
            base, current = data[(BASELINE, w)], data[(candidate, w)]
            if current["max_dd"] > base["max_dd"] * 1.10:
                risk_ok = False
            if current["longest_underwater_months"] > base["longest_underwater_months"] * 1.10:
                risk_ok = False
        stress_ok = all(data[(candidate, w)]["net_profit"] > -0.15 for w in ("stress_covid", "stress_liberation"))
        passes = sharpe_ok and dd_ok and risk_ok and stress_ok
        fmt_gate = lambda value: "Pass" if value else "Fail"
        control_note = " (control only)" if candidate.startswith("B4_") else ""
        screen_lines.append(f"| {candidate}{control_note} | {fmt_gate(sharpe_ok)} | {fmt_gate(dd_ok)} | {fmt_gate(risk_ok)} | {fmt_gate(stress_ok)} | {fmt_gate(passes)} |")
        for w in WINDOWS:
            base, current = data[(BASELINE, w)], data[(candidate, w)]
            if w.startswith("stress_"):
                ds, dd, duration = "—", "—", "—"
            else:
                ds = f"{current['sharpe'] - base['sharpe']:+.3f}"
                dd = f"{100*dd_reductions[w]:+.1f}%"
                duration = f"{current['longest_underwater_months'] - base['longest_underwater_months']:+.2f} mo"
            screen_details.append(f"| {candidate} | {w} | {ds} | {dd} | {duration} | {fmt(current['net_profit'], 'pct')} |")
    screen_lines += ["", "## Interpretation", "",
                     "`B4_DD3` meets the numeric screen as a constant-exposure control, but it is not a time-varying protection signal: it holds the original F1 target to 71.2% of its original size in every window. This result indicates that simply holding less stock explains a strong part of the risk reduction; compare it with dynamic `DD3` before attributing the improvement to timing.", "",
                     "None of the six frozen signal variants meets every advancement gate. `DD3` and `DD5` materially reduce drawdown in the training and 2022 windows, but their Sharpe costs and longer training drawdowns exceed the provisional budget. `DD5_REC90_2` lowers training drawdown and shortens its training recovery relative to DD5, but it still misses the Sharpe and multiple-window drawdown gates."]
    (args.output / "advancement_screen.md").write_text("\n".join(screen_lines + screen_details) + "\n")

    lines = ["# Faster F1 Protection: First-Stage Results", "",
             "The original F1 baseline's six short-window runs are reused from the earlier saved project results. New candidates were run in project 39419064. Sharpe below is the round-six custom excess-return Sharpe; the QuantConnect Sharpe is retained in `candidate_metrics.json`.", "",
             "## Validation score", "",
             "Four core requirements are scored in each of the four course windows (16 checks); the two stress-window returns add two checks (18 total). The ‘baseline-fail gains’ count only requirements the baseline missed that this candidate passes. ‘New failures’ count requirements the baseline passed that this candidate misses.", "",
             "| Candidate | Passed | Gains on baseline failures | New failures | Fail-distance closed |", "|---|---:|---:|---:|---:|"]
    for item in summaries:
        lines.append(f"| {item['candidate']} | {item['passed']}/{item['checks']} | {item['gains_on_baseline_failures']} | {item['new_failures_vs_baseline']} | {item['baseline_fail_distance_closed']:.3f} |")
    lines += ["", "## Actual validation values", ""]
    lines.append("Underwater duration is measured in calendar days divided by 30.4375. A dagger (†) means the longest underwater episode was still open at the window end. ‘Open at end’ marks any drawdown still in progress on the final day.")
    lines.append("")
    for window in WINDOWS:
        lines += [f"### {window}", "",
                  "| Candidate | Max drawdown | Underwater | Open at end | Sharpe | Daily volatility | CAGR | Net return |", "|---|---:|---:|:---:|---:|---:|---:|---:|"]
        for candidate in (BASELINE, *CANDIDATES):
            r = data[(candidate, window)]
            if window.startswith("stress_"):
                lines.append("| {} | — | — | — | — | — | {} | {} |".format(
                    candidate, fmt(r["cagr"], "pct"), checked(r, "stress_return", "pct")))
            else:
                open_status = "Yes" if r.get("end_drawdown_censored") else "No"
                lines.append("| {} | {} | {} | {} | {} | {} | {} | {} |".format(
                    candidate, checked(r, "max_dd", "pct"),
                    checked(r, "longest_underwater_months", "months"),
                    open_status,
                    checked(r, "sharpe", "number"), checked(r, "daily_vol", "pct3"),
                    fmt(r["cagr"], "pct"), fmt(r["net_profit"], "pct")))
        lines.append("")
    lines += ["## Run IDs and first defensive actions", "",
              "Exact QuantConnect run names, IDs, configuration parameters, and first observed defensive exposures are recorded in `candidate_metrics.json`. Each result can be opened from the project page; the IDs are not shareable result links.", "",
              "Project: https://www.quantconnect.com/project/39419064", ""]
    (args.output / "first_stage_results.md").write_text("\n".join(lines))

    feedback = {
        candidate: load_run(args.record / "runs" / candidate / "is", candidate, "is")
        for candidate in ("DD5_REC75_3",)
    }
    feedback.update({candidate: data[(candidate, "is")] for candidate in ("B0", "DD5", "DD5_REC90_2")})
    (args.output / "adaptive_recovery_training.json").write_text(json.dumps(
        feedback, indent=2) + "\n")
    lines = ["# Adaptive Recovery Follow-up", "",
             "After DD3/DD5 reduced drawdown in the 2022 window but left the 2015–2019 portfolio underwater longer, two faster re-entry rules were tested in-sample. Both kept the 5% entry trigger and 50% stock cut. `DD5_REC75_3` restores when reference drawdown is below 75% of the trigger for three sessions; `DD5_REC90_2` uses 90% for two sessions.", "",
             "| Candidate | Max drawdown | Underwater duration | Custom Sharpe | Daily volatility | Net return | Fees | First trigger | Drawdown at trigger | Long exposure | First restore |", "|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|"]
    for candidate in ("B0", "DD5", "DD5_REC75_3", "DD5_REC90_2"):
        r = feedback[candidate]
        duration = fmt(r["longest_underwater_months"], "months") + ("†" if r.get("underwater_censored") else "")
        lines.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            candidate, fmt(r["max_dd"], "pct"), duration,
            fmt(r["sharpe"], "number"), fmt(r["daily_vol"], "pct"), fmt(r["net_profit"], "pct"),
            fmt(r["fees"], "money"), r["first_defensive_date"] or "—",
            fmt(r["first_defensive_reference_dd"], "pct"),
            fmt(r["first_defensive_long_exposure"], "pct"), r["first_restore_date"] or "—"))
    lines += ["", "Underwater duration is measured in calendar days divided by 30.4375; † indicates that the longest underwater episode is censored by the window end.", "",
              "`DD5_REC90_2` was advanced to the other five windows because it had lower drawdown and shorter underwater duration than both the original DD5 rule and `DD5_REC75_3` in the training window. It still fails the 10% drawdown and four-month duration targets in training; the out-of-sample results determine whether this quicker recovery generalizes.", ""]
    (args.output / "adaptive_recovery.md").write_text("\n".join(lines))

    print(json.dumps(summaries, indent=2))


if __name__ == "__main__":
    main()
