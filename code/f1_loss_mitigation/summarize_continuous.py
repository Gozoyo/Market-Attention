"""Summarize continuous runs and PUT24's daily option-delta telemetry."""
import argparse
import html
import json
from pathlib import Path


def lines(path):
    payload = json.loads(path.read_text())
    return payload.get("logs", payload) if isinstance(payload, dict) else payload


def tagged(path, tag):
    for line in lines(path):
        if isinstance(line, str) and f"{tag} " in line:
            raw = line.split(f"{tag} ", 1)[1]
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                marker = '"protection_reference_path":'
                if marker in raw:
                    return json.loads(raw.split(marker, 1)[0] + marker + "null}")
                return {}
    return {}


def hedge_rows(path):
    rows = []
    for line in lines(path):
        if isinstance(line, str) and "R6_HEDGE " in line:
            raw = line.split("R6_HEDGE ", 1)[1]
            try:
                chunk = json.loads(raw)
            except json.JSONDecodeError:
                # QuantConnect clips oversized runtime-log lines. Keep the
                # complete objects from the clipped array and discard only the
                # final partial object.
                end = raw.rfind("},")
                if end < 0:
                    continue
                try:
                    chunk = json.loads(raw[:end+1] + "]")
                except json.JSONDecodeError:
                    continue
            rows.extend(chunk)
    return rows


def money(value):
    return "—" if value is None else f"${value:,.0f}"


def pct(value):
    return "—" if value is None else f"{100*value:.2f}%"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    results = {}
    for candidate in ("B0_METRIC", "DD5_REC90_2", "EW85", "PUT12", "EW94", "PUT24"):
        folder = args.record / "runs" / candidate / "all"
        run = json.loads((folder/"run.json").read_text())
        backtest = json.loads((folder/"result.json").read_text()).get("backtest", {})
        stats = tagged(folder/"stats_log.json", "R6_STATS")
        if not backtest.get("completed") or backtest.get("error"):
            raise SystemExit(f"Continuous run not complete: {candidate}")
        rec = {"candidate": candidate, "backtest_id": run.get("backtestId"),
               "backtest_name": run.get("backtestName"), "parameters": run.get("parameters"),
               "statistics": stats, "qc_statistics": backtest.get("statistics", {})}
        if candidate in ("PUT12", "PUT24"):
            rows = hedge_rows(folder/"hedge_delta_log.json")
            dated = [r for r in rows if r.get("option_delta_nav") is not None]
            focus = [r for r in dated if "2022-04-01" <= r.get("market_date", "") < "2022-10-01"]
            opt = stats.get("option_diagnostics") or {}
            net_pnl = (-opt.get("net_option_fill_debit", 0.0)
                       + (stats.get("option_end_mark") or 0.0)
                       - opt.get("contract_fees", 0.0))
            rec["option_delta"] = {
                "rows": len(rows), "valid_marks": len(dated), "missing_marks": len(rows)-len(dated),
                "first_market_date": rows[0].get("market_date") if rows else None,
                "last_market_date": rows[-1].get("market_date") if rows else None,
                "minimum_nav_fraction": min((r["option_delta_nav"] for r in dated), default=None),
                "maximum_nav_fraction": max((r["option_delta_nav"] for r in dated), default=None),
                "mean_nav_fraction": sum(r["option_delta_nav"] for r in dated)/len(dated) if dated else None,
                "2022_rows": len(focus),
                "2022_minimum_nav_fraction": min((r["option_delta_nav"] for r in focus), default=None),
                "2022_maximum_absolute_nav_fraction": max((abs(r["option_delta_nav"]) for r in focus), default=None),
                "2022_mean_stock_long_weight": sum(r["stock_long_weight"] for r in focus)/len(focus) if focus else None,
                "premium_paid": opt.get("actual_gross_long_premium"),
                "net_option_fill_debit": opt.get("net_option_fill_debit"),
                "exit_proceeds": opt.get("net_exit_proceeds"),
                "ending_mark": stats.get("option_end_mark"),
                "contract_fees": opt.get("contract_fees"),
                "net_hedge_pnl": net_pnl,
                "raw_rows": rows,
            }
        results[candidate] = rec

    (args.output/"continuous_summary.json").write_text(json.dumps(results, indent=2)+"\n")
    out = ["# Continuous F1 Runs", "",
           "Each run covers January 2015 through October 2026 without resetting the portfolio at the course-window boundaries. The baseline is instrumented original F1; its strategy logic matches B0.", "",
           "| Candidate | CAGR | Max drawdown | Underwater | Custom Sharpe | Daily volatility | Net return | Fees | Backtest ID |", "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for candidate, item in results.items():
        s = item["statistics"]
        q = item["qc_statistics"]
        out.append("| {} | {} | {} | {:.1f} mo | {:.3f} | {} | {} | {} | `{}` |".format(
            candidate, pct(s.get("cagr")), pct(s.get("max_dd")), s.get("longest_underwater_months", 0.0),
            s.get("sharpe", 0.0), pct(s.get("daily_vol")), q.get("Net Profit", "—"), money(s.get("fees")),
            item["backtest_id"]))
    out += ["", "## Protective put delta and costs", "",
            "Option delta is marked SPY dollar exposure divided by portfolio NAV. The estimate uses the latest available option mid and the strategy's transparent Black approximation. Marks are logged at the morning decision time and include both market date and the preceding stock-portfolio session.", "",
            "| Candidate | Valid marks | Full-period delta/NAV min–max | 2022 min delta / max absolute delta | 2022 mean stock exposure | Premium | Exit proceeds | Fees | Net hedge P&L |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for candidate in ("PUT12", "PUT24"):
        option = results[candidate]["option_delta"]
        out.append("| {} | {}/{} | {} to {} | {} to {} | {} | {} | {} | {} | {} |".format(
            candidate, option["valid_marks"], option["rows"],
            pct(option["minimum_nav_fraction"]), pct(option["maximum_nav_fraction"]),
            pct(option["2022_minimum_nav_fraction"]), pct(option["2022_maximum_absolute_nav_fraction"]),
            pct(option["2022_mean_stock_long_weight"]), money(option["premium_paid"]),
            money(option["exit_proceeds"]), money(option["contract_fees"]), money(option["net_hedge_pnl"])))
    out += ["", "Both option variants include daily delta histories in `continuous_summary.json`; separate full-period SVGs are written for each budget.", ""]
    (args.output/"continuous_comparison.md").write_text("\n".join(out))

    for candidate in ("PUT12", "PUT24"):
      option = results[candidate]["option_delta"]
      rows = option["raw_rows"]
      for label, selected in (("full", rows), ("2022", [r for r in rows if "2022-04-01" <= r.get("market_date", "") < "2022-10-01"])):
        rows = [r for r in selected if r.get("option_delta_nav") is not None]
        if not rows:
            continue
        w, h = 1200, 470
        left, right, top, bottom = 80, 1170, 55, 405
        values = [r["option_delta_nav"] for r in rows]
        low, high = min(values), max(values)
        if high-low < .01:
            high, low = high+.005, low-.005
        pad = (high-low)*.08
        low, high = low-pad, high+pad
        pts = []
        for i, value in enumerate(values):
            x = left+(right-left)*i/max(1,len(values)-1)
            y = bottom-(value-low)/(high-low)*(bottom-top)
            pts.append(f"{x:.1f},{y:.1f}")
        mid_y = bottom-(0-low)/(high-low)*(bottom-top)
        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
               '<style>text{font-family:Arial,sans-serif;fill:#111827}.title{font-size:22px;font-weight:700}.tick{font-size:12px;fill:#4b5563}.grid{stroke:#d1d5db}.axis{stroke:#374151}</style>',
               f'<text x="36" y="32" class="title">{candidate} {label} option delta / NAV</text>',
               f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" class="axis"/>',
               f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" class="axis"/>',
               f'<line x1="{left}" y1="{mid_y:.1f}" x2="{right}" y2="{mid_y:.1f}" class="grid"/>',
               f'<polyline fill="none" stroke="#0891b2" stroke-width="1.5" points="{" ".join(pts)}"/>',
               f'<text x="{left-8}" y="{mid_y+4:.1f}" text-anchor="end" class="tick">0%</text>',
               f'<text x="{left}" y="{bottom+24}" class="tick">{html.escape(rows[0]["market_date"])}</text>',
               f'<text x="{right}" y="{bottom+24}" text-anchor="end" class="tick">{html.escape(rows[-1]["market_date"])}</text>',
               '<text x="36" y="450" class="tick">Negative values are long-put downside exposure; daily marks align with the previous session stock portfolio.</text>',
               '</svg>']
        (args.output/f"option_delta_{candidate}_{label}.svg").write_text("\n".join(svg)+"\n")
    print(json.dumps({k: v["backtest_id"] for k,v in results.items()}, indent=2))


if __name__ == "__main__":
    main()
