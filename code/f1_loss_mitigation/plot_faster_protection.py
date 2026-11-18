"""Create dependency-free SVG equity and drawdown panels from saved run data."""
import argparse
import html
import json
from datetime import datetime, timezone
from pathlib import Path


WINDOWS = (
    ("is", "Training: 2015–2019"),
    ("oos_b", "2022 selloff/rebound"),
    ("oos_a", "2024 out-of-sample"),
    ("oos_c", "2026 out-of-sample"),
    ("stress_covid", "COVID stress"),
    ("stress_liberation", "2025 stress"),
)
SERIES = ("B0", "DD3", "DD5", "DD5_REC90_2", "EW94", "EW85", "PUT12", "PUT24",
          "B4_DD3", "B4_DD5_REC90_2")
COLORS = {
    "B0": "#111827", "DD3": "#2563eb", "DD5": "#dc2626",
    "DD5_REC90_2": "#7c3aed", "EW94": "#059669", "EW85": "#65a30d",
    "PUT12": "#ea580c", "PUT24": "#0891b2",
    "B4_DD3": "#be123c", "B4_DD5_REC90_2": "#a16207",
}


def json_file(path):
    return json.loads(path.read_text())


def read_daily_log(folder):
    payload = json_file(folder / "daily_metrics_log.json")
    logs = payload.get("logs", payload) if isinstance(payload, dict) else payload
    rows = {}
    for line in logs:
        if isinstance(line, str) and "R6_DAILY " in line:
            for day, nav, daily_return, _ in json.loads(line.split("R6_DAILY ", 1)[1]):
                rows[day] = (float(nav), float(daily_return))
    return [(day, *rows[day]) for day in sorted(rows)]


def read_baseline_chart(folder):
    chart = json_file(folder / "strategy_equity_validator.json")["chart"]
    values = chart["series"]["Equity"]["values"]
    rows = {}
    for row in values:
        timestamp, close = row[0], row[-1]
        day = datetime.fromtimestamp(timestamp, timezone.utc).date().isoformat()
        rows[day] = float(close)
    output = []
    previous = 10_000_000.0
    for day, nav in sorted(rows.items()):
        output.append((day, nav, nav/previous-1.0))
        previous = nav
    return output


def load_series(workspace, record, candidate, window):
    if candidate == "B0":
        path = workspace / "research/f1-loss-mitigation/runs/B0" / window
        daily = read_baseline_chart(path)
    else:
        path = record / "runs" / candidate / window
        daily = read_daily_log(path)
    navs = [10_000_000.0] + [row[1] for row in daily]
    returns = [row[2] for row in daily]
    peak = 10_000_000.0
    dd = []
    for nav in navs[1:]:
        peak = max(peak, nav)
        dd.append(1.0-nav/peak)
    return daily, [nav/10_000_000.0-1.0 for nav in navs[1:]], dd


def svg_panel(title, metric, panel_items, x, y, width, height):
    left, right, top, bottom = x+56, x+width-12, y+34, y+height-46
    all_values = [v for _, values, _ in panel_items for v in values if v is not None]
    if not all_values:
        return f'<text x="{x+10}" y="{y+25}">{html.escape(title)}: no data</text>'
    low, high = min(all_values), max(all_values)
    if metric == "dd":
        low = min(0.0, low)
        high = max(0.0, high)
    if high-low < 1e-6:
        high, low = high+0.01, low-0.01
    pad = (high-low)*0.06
    low, high = low-pad, high+pad
    out = [f'<text x="{x+8}" y="{y+21}" class="panel-title">{html.escape(title)}</text>']
    for j in range(5):
        val = low + (high-low)*j/4
        py = bottom - (val-low)/(high-low)*(bottom-top)
        out.append(f'<line x1="{left}" y1="{py:.1f}" x2="{right}" y2="{py:.1f}" class="grid"/>')
        out.append(f'<text x="{left-8}" y="{py+4:.1f}" text-anchor="end" class="tick">{val*100:.0f}%</text>')
    out.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" class="axis"/>')
    out.append(f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" class="axis"/>')
    for label, values, color in panel_items:
        if not values:
            continue
        coords = []
        n = max(1, len(values)-1)
        for i, val in enumerate(values):
            px = left + (right-left)*i/n
            py = bottom - (val-low)/(high-low)*(bottom-top)
            coords.append(f'{px:.1f},{py:.1f}')
        out.append(f'<polyline fill="none" stroke="{color}" stroke-width="1.7" points="{" ".join(coords)}"/>')
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("record", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    all_data = {}
    for window, _ in WINDOWS:
        for candidate in SERIES:
            all_data[(candidate, window)] = load_series(args.workspace, args.record, candidate, window)

    for metric, title, filename in (("equity", "Portfolio return since each window started", "equity_comparison.svg"),
                                    ("dd", "Drawdown from each portfolio's running high-water mark", "drawdown_comparison.svg")):
        width, height = 1320, 820
        pieces = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
                  '<style>text{font-family:Arial,sans-serif;fill:#111827}.title{font-size:23px;font-weight:700}.panel-title{font-size:15px;font-weight:700}.tick{font-size:11px;fill:#4b5563}.grid{stroke:#d1d5db;stroke-width:1}.axis{stroke:#374151;stroke-width:1}</style>',
                  f'<text x="28" y="34" class="title">{html.escape(title)}</text>']
        for i, (candidate, color) in enumerate((c, COLORS[c]) for c in SERIES):
            lx = 28 + (i % 4)*320
            ly = 62 + (i // 4)*23
            pieces.append(f'<line x1="{lx}" y1="{ly-4}" x2="{lx+25}" y2="{ly-4}" stroke="{color}" stroke-width="3"/>')
            pieces.append(f'<text x="{lx+33}" y="{ly}" class="tick">{html.escape(candidate)}</text>')
        for index, (window, label) in enumerate(WINDOWS):
            col, row = index % 3, index // 3
            x, y = 18+col*438, 106+row*345
            panel_items = []
            date_range = None
            for candidate in SERIES:
                daily, equity, dd = all_data[(candidate, window)]
                values = equity if metric == "equity" else [-v for v in dd]
                panel_items.append((candidate, values, COLORS[candidate]))
                if candidate == "B0" and daily:
                    date_range = f'{daily[0][0]} to {daily[-1][0]}'
            panel_title = label + (f" ({date_range})" if date_range else "")
            pieces.append(svg_panel(panel_title, metric, panel_items, x, y, 420, 320))
        pieces.append('<text x="28" y="800" class="tick">Each short run starts with $10 million. Daily candidate equity comes from R6_DAILY; baseline equity comes from the saved original F1 chart.</text>')
        pieces.append('</svg>')
        (args.output/filename).write_text("\n".join(pieces)+"\n")


if __name__ == "__main__":
    main()
