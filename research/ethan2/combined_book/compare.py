"""Compare fixed and trend-driven allocations of realized strategy sleeves."""
import csv
from datetime import date
import json
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

OUT = Path(__file__).with_name("runs")
INITIAL_NAV = 1_000_000
START = date(2018, 1, 2)
ANNUAL_VOL = .15
SCALE_BAND = .10
TRANSFER_COSTS = (.001, .0015, .001)
WINDOWS = {
    "full": ("2018-01-02", "2026-10-30"),
    "2018–2019": ("2018-01-02", "2019-12-31"),
    "2020–2026": ("2020-01-02", "2026-10-30"),
    "2020 crash": ("2020-02-20", "2020-03-23"),
    "2020 rebound": ("2020-03-24", "2020-12-31"),
    "2022": ("2022-01-03", "2022-12-30"),
}


def costs_and_rebalance(values, fractions):
    nav = sum(values)
    net = nav
    for _ in range(8):
        cost = sum(rate * abs(net * weight - value)
                   for rate, weight, value in zip(TRANSFER_COSTS, fractions, values))
        net = nav - cost
    return [net * weight for weight in fractions], nav - net


def trailing_spy_return(spy, index):
    return spy[index] / spy[index - 252] - 1


def simulate(sessions, spy, offsets, start_prior, short_column, dynamic,
             market_signal=trailing_spy_return, initial_nav=INITIAL_NAV):
    values = [0., 0., initial_nav]
    previous = None
    scale, f1_budget = 1., .5
    rows, history, events = [], [], []
    for day, item in sessions:
        prior_day = previous[0] if previous is not None else None
        month_start = prior_day is None or (day.year, day.month) != (prior_day.year, prior_day.month)
        if previous is not None:
            old = previous[1]
            columns = ("f1", short_column, "bil")
            daily = tuple(item[key] / old[key] - 1 for key in columns)
            values = [value * (1 + ret) for value, ret in zip(values, daily)]
        else:
            daily = (0., 0., 0.)
        signal_i = offsets[day] - 1
        prior_market_trend = market_signal(spy, signal_i)
        if month_start:
            f1_budget = (.75 if prior_market_trend > 0 else .25 if prior_market_trend < 0 else .50) if dynamic else .50
        if len(history) >= 21:
            risk_returns = [f1_budget * a + (1 - f1_budget) * b for a, b, _ in history[-21:]]
            unscaled_vol = stdev(risk_returns) * sqrt(252)
            proposed = min(1., ANNUAL_VOL / unscaled_vol) if unscaled_vol > 0 else 1.
        else:
            proposed = 1.
        resize = abs(proposed - scale) > SCALE_BAND
        fee = 0.
        if month_start or resize:
            scale = proposed
            fractions = (f1_budget * scale, (1 - f1_budget) * scale, 1 - scale)
            values, fee = costs_and_rebalance(values, fractions)
            events.append(dict(date=str(day), signal=str(prior_day or start_prior), market_return=prior_market_trend,
                               monthly=month_start,
                               f1=f1_budget, short=1 - f1_budget, scale=scale, cost=fee))
        nav = sum(values)
        rows.append(dict(date=day, nav=nav, f1=values[0] / nav, short=values[1] / nav,
                         scale=scale, fee=fee))
        if previous is not None:
            history.append(daily)
        previous = day, item
    return rows, events


def measure(rows, source, bounds):
    start, end = map(date.fromisoformat, bounds)
    positions = [i for i, r in enumerate(rows) if start <= r["date"] <= end]
    first, last = positions[0], positions[-1]
    base = rows[first - 1]["nav"] if first else INITIAL_NAV
    nav = [base] + [rows[i]["nav"] for i in positions]
    peak, drawdown = base, 0.
    for value in nav:
        peak = max(value, peak)
        drawdown = min(drawdown, value / peak - 1)
    returns = [b / a - 1 for a, b in zip(nav, nav[1:])]
    cash = [source[rows[i]["date"]]["bil"] / source[rows[i - 1]["date"]]["bil"] - 1 if i else 0
            for i in positions]
    excess = [p - c for p, c in zip(returns, cash)]
    days = (rows[last]["date"] - rows[first]["date"]).days + 1
    volatility = stdev(returns) * sqrt(252)
    return dict(total_return=nav[-1] / base - 1, cagr=(nav[-1] / base) ** (365.25 / days) - 1,
                max_drawdown=drawdown, volatility=volatility,
                sharpe_vs_bil=mean(excess) * 252 / volatility if volatility else None,
                avg_f1_allocation=mean(rows[i]["f1"] for i in positions),
                avg_short_allocation=mean(rows[i]["short"] for i in positions),
                extra_transfer_fees=sum(rows[i]["fee"] for i in positions),
                days_scaled=sum(rows[i]["scale"] < 1 for i in positions))


def summarize_months(rows, source, start_prior):
    ends = {}
    for row in rows:
        day = row["date"]
        ends[day.year, day.month] = row
    pairs, previous_nav, previous_spy = [], INITIAL_NAV, source[start_prior]["spy"]
    for row in ends.values():
        closing_spy = source[row["date"]]["spy"]
        pairs.append((row["nav"] / previous_nav - 1, closing_spy / previous_spy - 1))
        previous_nav, previous_spy = row["nav"], closing_spy
    return {
        label: dict(count=len(values), mean=mean(values), positive=mean(x > 0 for x in values))
        for label, values in {
            "all": [p for p, _ in pairs],
            "up": [p for p, market in pairs if market > 0],
            "down": [p for p, market in pairs if market < 0],
        }.items()
    }


def baseline(sessions, series):
    starting_mark = sessions[0][1][series]
    return [dict(date=d, nav=INITIAL_NAV * row[series] / starting_mark, f1=float(series == "f1"),
                 short=0., scale=1., fee=0.) for d, row in sessions]


def compare(marks_path, output):
    with marks_path.open() as f:
        marks = {date.fromisoformat(r["date"]): {k: float(v) for k, v in r.items() if k != "date" and v}
                 for r in csv.DictReader(f)}
    keys = sorted(marks)
    start_prior = max(d for d in keys if d < START)
    sessions = [(d, marks[d]) for d in keys if d >= START]
    assert len(sessions) == 2220 and len(keys) - len(sessions) > 252
    spy = [marks[d]["spy"] for d in keys]
    offsets = {d: i for i, d in enumerate(keys)}
    books = {"F1 only": (baseline(sessions, "f1"), []), "BIL": (baseline(sessions, "bil"), [])}
    for dynamic in (False, True):
        for short_column in ("short", "short_stop"):
            label = ("Dynamic" if dynamic else "50/50") + (" / stop" if short_column == "short_stop" else " / no stop")
            books[label] = simulate(sessions, spy, offsets, start_prior, short_column, dynamic)
    combined = {}
    for label, (rows, events) in books.items():
        combined[label] = dict(windows={name: measure(rows, marks, window) for name, window in WINDOWS.items()},
                               market_months=summarize_months(rows, marks, start_prior), rebalance_events=events)
    (output / "comparison.json").write_text(json.dumps(combined, indent=2) + "\n")
    with (output / "portfolio_equity.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["date", *books])
        for i, (day, _) in enumerate(sessions):
            writer.writerow([day, *(round(rows[i]["nav"], 6) for rows, _ in books.values())])
    for label, result in combined.items():
        p = result["windows"]["full"]
        print(label, *(round(100 * p[k], 2) for k in ("total_return", "cagr", "max_drawdown", "volatility")),
              round(p["sharpe_vs_bil"], 3), p["days_scaled"], round(p["extra_transfer_fees"]))
    return combined


if __name__ == "__main__":
    compare(OUT / "sleeve_marks.csv", OUT)
