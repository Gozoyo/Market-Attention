#!/usr/bin/env python3
"""Analyze paginated R6_DAILY logs and Round 6 factor-panel observations."""

import csv
import glob
import html
import json
import math
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parent
RUNS = ROOT / "runs"
OUT = ROOT / "results"
PERIODS = (7, 14, 28, 50)
LAGS = (1, 5, 21)


def daily_records(folder):
    rows = {}
    for filename in sorted(glob.glob(str(Path(folder) / "daily_logs_*.json"))):
        payload = json.loads(Path(filename).read_text())
        for line in payload.get("logs", []):
            if " R6_DAILY " not in line:
                continue
            row = json.loads(line.split(" R6_DAILY ", 1)[1])
            rows[row["date"]] = row
    return [rows[key] for key in sorted(rows)]


def series_from(rows):
    dates, navs, spy_prices = [], [], []
    holdings_rsi, spy_rsi, weights, stock_prices = [], [], [], []
    for row in rows:
        if not row.get("spy"):
            continue
        dates.append(row["date"])
        navs.append(float(row["nav"]))
        spy_prices.append(float(row["spy"]["close"]))
        spy_rsi.append(row["spy"]["rsi"])
        invested = row.get("holdings", [])
        total_weight = sum(max(0.0, float(item["weight"])) for item in invested)
        weights.append(total_weight)
        holdings_rsi.append({
            str(period): sum(float(item["weight"]) * float(item["rsi"][str(period)])
                             for item in invested if item.get("rsi", {}).get(str(period)) is not None)
            / total_weight if total_weight else None
            for period in PERIODS
        })
        stock_prices.append({item["symbol"]: float(item["close"]) for item in invested})
    navs = np.asarray(navs, dtype=float)
    spy_prices = np.asarray(spy_prices, dtype=float)
    return dict(dates=dates, nav=navs, spy_price=spy_prices,
                f1_return=navs[1:] / navs[:-1] - 1.0,
                spy_return=spy_prices[1:] / spy_prices[:-1] - 1.0,
                holdings_rsi=holdings_rsi, spy_rsi=spy_rsi,
                weights=weights, stock_prices=stock_prices)


def hac_mean(values, lag=3):
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    n = len(values)
    if n < 2:
        return float(np.mean(values)) if n else None, None
    residual = values - values.mean()
    meat = float(residual @ residual)
    for shift in range(1, min(lag, n - 1) + 1):
        meat += 2 * (1 - shift / (lag + 1)) * float(residual[shift:] @ residual[:-shift])
    se = math.sqrt(max(meat, 0.0)) / n
    return float(values.mean()), float(1.96 * se)


def hac_masked_mean(values, mask, lag=3):
    values = np.asarray(values, dtype=float)
    mask = np.asarray(mask, dtype=bool) & np.isfinite(values)
    n = int(mask.sum())
    if n < 2:
        return (float(values[mask].mean()), None) if n else (None, None)
    mean = float(values[mask].mean())
    residual = np.where(mask, values - mean, 0.0)
    meat = float(residual @ residual)
    for shift in range(1, min(lag, len(values) - 1) + 1):
        meat += 2 * (1 - shift / (lag + 1)) * float(residual[shift:] @ residual[:-shift])
    return mean, 1.96 * math.sqrt(max(meat, 0.0)) / n


def block_bootstrap_group(values, mask, iterations=500, block=21):
    values = np.asarray(values, dtype=float)
    mask = np.asarray(mask, dtype=bool) & np.isfinite(values)
    if mask.sum() < 2:
        return None
    rng = np.random.default_rng(1407)
    blocks_needed = math.ceil(len(values) / block)
    estimates = []
    for _ in range(iterations):
        starts = rng.integers(0, len(values), size=blocks_needed)
        indices = np.concatenate([((start + np.arange(block)) % len(values)) for start in starts])[:len(values)]
        selected = values[indices][mask[indices]]
        if len(selected):
            estimates.append(float(selected.mean()))
    return [float(np.quantile(estimates, .025)), float(np.quantile(estimates, .975))] if estimates else None


def market_regression(f1, spy):
    x = np.column_stack((np.ones(len(spy)), spy))
    coefficients = np.linalg.lstsq(x, f1, rcond=None)[0]
    residual = f1 - x @ coefficients
    bread = np.linalg.inv(x.T @ x)
    meat = np.zeros((2, 2))
    for i in range(len(f1)):
        z = x[i] * residual[i]
        meat += np.outer(z, z)
    for lag in range(1, min(21, len(f1) - 1) + 1):
        weight = 1 - lag / 22
        for i in range(lag, len(f1)):
            z0 = x[i] * residual[i]
            z1 = x[i - lag] * residual[i - lag]
            meat += weight * (np.outer(z0, z1) + np.outer(z1, z0))
    covariance = bread @ meat @ bread
    r2 = 1 - float(residual @ residual) / float(((f1 - f1.mean()) ** 2).sum())
    return dict(alpha_daily=float(coefficients[0]), alpha_annual=float(coefficients[0] * 252),
                alpha_ci_annual=[float((coefficients[0] - 1.96 * math.sqrt(covariance[0, 0])) * 252),
                                 float((coefficients[0] + 1.96 * math.sqrt(covariance[0, 0])) * 252)],
                beta=float(coefficients[1]),
                beta_ci=[float(coefficients[1] - 1.96 * math.sqrt(covariance[1, 1])),
                         float(coefficients[1] + 1.96 * math.sqrt(covariance[1, 1]))],
                r_squared=float(r2),
                annual_f1_mean=float(f1.mean() * 252),
                annual_spy_mean=float(spy.mean() * 252),
                annual_market_component=float(coefficients[1] * spy.mean() * 252))


def monthly_returns(data):
    result = {}
    for date, f1, spy in zip(data["dates"][1:], data["f1_return"], data["spy_return"]):
        month = date[:7]
        previous = result.setdefault(month, [1.0, 1.0])
        previous[0] *= 1 + float(f1)
        previous[1] *= 1 + float(spy)
    return {month: (values[0] - 1, values[1] - 1) for month, values in result.items()}


def baseline_monthly_check(months):
    baseline_file = "forward_monthly.json" if min(months) >= "2020-01" else "all_monthly.json"
    baseline = json.loads((ROOT.parent.parent / "results_round6" / baseline_file).read_text())["F1"]
    matched = [(month, values[0], baseline[month]) for month, values in months.items()
               if month in baseline]
    differences = [abs(local - saved) for _, local, saved in matched]
    largest = max(matched, key=lambda row: abs(row[1] - row[2])) if matched else None
    return dict(reference=baseline_file, months_compared=len(matched),
                max_absolute_monthly_difference=max(differences) if differences else None,
                mean_absolute_monthly_difference=float(np.mean(differences)) if differences else None,
                largest_difference_month=largest[0] if largest else None,
                largest_difference_local=largest[1] if largest else None,
                largest_difference_reference=largest[2] if largest else None)


def capture_stats(months):
    out = {}
    f1_all = np.asarray([x[0] for x in months.values()])
    spy_all = np.asarray([x[1] for x in months.values()])
    for name, mask in (("up", spy_all > 0), ("down", spy_all < 0)):
        f1s, spys = f1_all[mask], spy_all[mask]
        mean_f1, se_f1 = hac_masked_mean(f1_all, mask)
        mean_spy, se_spy = hac_masked_mean(spy_all, mask)
        g_f1 = float(np.prod(1 + f1s) ** (1 / len(f1s)) - 1) if len(f1s) else None
        g_spy = float(np.prod(1 + spys) ** (1 / len(spys)) - 1) if len(spys) else None
        out[name] = dict(months=len(f1s), f1_mean=mean_f1,
                         f1_ci=[mean_f1 - se_f1, mean_f1 + se_f1] if se_f1 is not None else None,
                         spy_mean=mean_spy,
                         spy_ci=[mean_spy - se_spy, mean_spy + se_spy] if se_spy is not None else None,
                         f1_compounded_monthly=g_f1,
                         spy_compounded_monthly=g_spy,
                         f1_cumulative=float(np.prod(1 + f1s) - 1) if len(f1s) else None,
                         spy_cumulative=float(np.prod(1 + spys) - 1) if len(spys) else None,
                         capture=100 * (np.prod(1 + f1s) - 1) / (np.prod(1 + spys) - 1)
                         if len(f1s) and len(spys) and np.prod(1 + spys) != 1 else None)
    return out


def autocorr(values, lag):
    values = np.asarray(values, dtype=float)
    if len(values) <= lag + 2:
        return None
    first, second = values[:-lag], values[lag:]
    if first.std() == 0 or second.std() == 0:
        return None
    return float(np.corrcoef(first, second)[0, 1])


def block_bootstrap_autocorr(values, lag, iterations=500, block=21):
    values = np.asarray(values, dtype=float)
    if len(values) < max(60, lag + block):
        return None
    rng = np.random.default_rng(585)
    draws = []
    blocks_needed = math.ceil(len(values) / block)
    for _ in range(iterations):
        starts = rng.integers(0, len(values), size=blocks_needed)
        sample = np.concatenate([values[(start + np.arange(block)) % len(values)] for start in starts])[:len(values)]
        estimate = autocorr(sample, lag)
        if estimate is not None:
            draws.append(estimate)
    return [float(np.quantile(draws, .025)), float(np.quantile(draws, .975))] if draws else None


def stock_autocorrelation(data):
    dates = data["dates"]
    price_maps = data["stock_prices"]
    all_dates = {date: i for i, date in enumerate(dates)}
    return_by_symbol = {}
    for i in range(1, len(dates)):
        if dates[i] not in all_dates or dates[i - 1] not in all_dates:
            continue
        previous = price_maps[i - 1]
        current = price_maps[i]
        for symbol in previous.keys() & current.keys():
            ret = current[symbol] / previous[symbol] - 1
            return_by_symbol.setdefault(symbol, {})[i] = ret
    output = {}
    for lag in LAGS:
        per_stock, pair_count = [], 0
        for returns in return_by_symbol.values():
            indices = sorted(returns)
            pairs = [(returns[i - lag], returns[i]) for i in indices
                     if i - lag in returns]
            if len(pairs) >= 10:
                pair_values = np.asarray(pairs, dtype=float)
                corr = float(np.corrcoef(pair_values[:, 0], pair_values[:, 1])[0, 1])
                if corr is not None:
                    per_stock.append(corr)
                    pair_count += len(pairs)
        fisher = np.arctanh(np.clip(per_stock, -.999999, .999999))
        rng = np.random.default_rng(585 + lag)
        stock_boot = [float(np.tanh(rng.choice(fisher, len(fisher), replace=True).mean()))
                      for _ in range(500)] if len(fisher) else []
        output[str(lag)] = dict(stock_mean=float(np.mean(per_stock)) if per_stock else None,
                                stock_ci=[float(np.quantile(stock_boot, .025)), float(np.quantile(stock_boot, .975))] if stock_boot else None,
                                stocks=len(per_stock), pairs=pair_count,
                                f1_portfolio=autocorr(data["f1_return"], lag),
                                f1_ci=block_bootstrap_autocorr(data["f1_return"], lag),
                                spy=autocorr(data["spy_return"], lag),
                                spy_ci=block_bootstrap_autocorr(data["spy_return"], lag))
    return output


def rsi_forward(data, period=14, horizon=21):
    dates = data["dates"]
    f1_returns = data["f1_return"]
    spy_returns = data["spy_return"]
    holdings = data["holdings_rsi"]
    bins = [(0, 30, "<30"), (30, 40, "30–40"), (40, 60, "40–60"),
            (60, 70, "60–70"), (70, 101, "70+")]
    labels_by_date, f1_forward_all, spy_forward_all = [], [], []
    for i, rsi in enumerate(holdings[:-horizon]):
        value = rsi.get(str(period))
        label = next((name for low, high, name in bins if value is not None and low <= value < high), None)
        end = i + horizon
        f1_forward = float(np.prod(1 + f1_returns[i:end])) - 1
        spy_forward = float(np.prod(1 + spy_returns[i:end])) - 1
        labels_by_date.append(label)
        f1_forward_all.append(f1_forward)
        spy_forward_all.append(spy_forward)
    observations = {}
    for _, _, label in bins:
        mask = np.asarray([x == label for x in labels_by_date])
        f1_values = np.asarray(f1_forward_all)
        spy_values = np.asarray(spy_forward_all)
        f1_mean, f1_margin = hac_masked_mean(f1_values, mask, lag=horizon)
        spy_mean, spy_margin = hac_masked_mean(spy_values, mask, lag=horizon)
        observations[label] = dict(n=int(mask.sum()), f1_mean=f1_mean,
                                   f1_ci=block_bootstrap_group(f1_values, mask),
                                   spy_mean=spy_mean,
                                   spy_ci=block_bootstrap_group(spy_values, mask))
    return observations


def panel_selection(path):
    results = []
    for line in Path(path).read_text().splitlines():
        if not line.strip():
            continue
        row = json.loads(line.split("R62P ", 1)[1])
        def percentile_ranks(encoded):
            raw = [None if x == "x" else int(x) / 100 for x in encoded.split(",")]
            valid = sorted((value, i) for i, value in enumerate(raw) if value is not None)
            scores = [.5] * len(raw)
            j = 0
            while j < len(valid):
                k = j + 1
                while k < len(valid) and valid[k][0] == valid[j][0]:
                    k += 1
                rank = ((j + 1) + k) / (2 * len(valid))
                for q in range(j, k):
                    scores[valid[q][1]] = rank
                j = k
            return scores
        factors = [percentile_ranks(row[key]) for key in ("d", "g", "a")]
        returns = [None if x == "x" else int(x) / 100000 for x in row["r"].split(",")]
        scores = [.5 * factors[0][i] + .25 * factors[1][i] + .25 * factors[2][i]
                  for i in range(len(returns))]
        eligible = [i for i, score in enumerate(scores) if returns[i] is not None]
        selected = sorted(eligible, key=lambda i: scores[i], reverse=True)[:15]
        other = [i for i in eligible if i not in set(selected)]
        if selected and other:
            results.append((row["m"], np.mean([returns[i] for i in selected]),
                            np.mean([returns[i] for i in other])))
    differences = np.asarray([a - b for _, a, b in results])
    mean, margin = hac_mean(differences)
    return dict(months=len(results), selected_mean=float(np.mean([a for _, a, _ in results])),
                other_mean=float(np.mean([b for _, _, b in results])),
                difference=mean, ci=[mean - margin, mean + margin] if margin is not None else None,
                hit_rate=float(np.mean(differences > 0)) if len(differences) else None,
                method="top 15 composite factor scores vs remaining eligible pool; equal weighted; 2015–2019 panel",
                series=[dict(month=m, selected=float(a), other=float(b)) for m, a, b in results])


def write_svg(path, title, series, y_label, colors, x_labels=None, intervals=None):
    width, height = 920, 420
    left, right, top, bottom = 70, 20, 45, 55
    all_values = [v for _, values in series for v in values if v is not None and np.isfinite(v)]
    if intervals:
        all_values += [v for group in intervals for interval in group if interval
                       for v in interval if v is not None and np.isfinite(v)]
    low, high = min(all_values), max(all_values)
    span = max(high - low, 1e-9)
    low -= span * .08
    high += span * .08
    plot_w, plot_h = width - left - right, height - top - bottom
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             f'<text x="{left}" y="28" font-size="19" font-family="Arial">{html.escape(title)}</text>']
    for tick in range(5):
        y = top + tick * plot_h / 4
        value = high - tick * (high - low) / 4
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" stroke="#ddd"/>')
        parts.append(f'<text x="{left-8}" y="{y+4:.1f}" text-anchor="end" font-size="11" font-family="Arial">{value:.2f}</text>')
    if x_labels:
        for i, label in enumerate(x_labels):
            if not label:
                continue
            x = left + i * plot_w / max(len(x_labels) - 1, 1)
            parts.append(f'<text x="{x:.1f}" y="{height-bottom+20}" text-anchor="middle" font-size="11" font-family="Arial">{html.escape(str(label))}</text>')
    for index, (label, values) in enumerate(series):
        coords = []
        for i, value in enumerate(values):
            if value is None:
                continue
            x = left + i * plot_w / max(len(values) - 1, 1)
            y = top + (high - value) * plot_h / (high - low)
            coords.append(f'{x:.1f},{y:.1f}')
        parts.append(f'<polyline fill="none" stroke="{colors[index % len(colors)]}" stroke-width="2" points="{" ".join(coords)}"/>')
        if intervals and index < len(intervals):
            for i, interval in enumerate(intervals[index]):
                if interval is None or values[i] is None:
                    continue
                x = left + i * plot_w / max(len(values) - 1, 1)
                y1 = top + (high - interval[0]) * plot_h / (high - low)
                y2 = top + (high - interval[1]) * plot_h / (high - low)
                parts.append(f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" stroke="{colors[index % len(colors)]}" stroke-width="2"/>')
                parts.append(f'<line x1="{x-4:.1f}" y1="{y1:.1f}" x2="{x+4:.1f}" y2="{y1:.1f}" stroke="{colors[index % len(colors)]}"/>')
                parts.append(f'<line x1="{x-4:.1f}" y1="{y2:.1f}" x2="{x+4:.1f}" y2="{y2:.1f}" stroke="{colors[index % len(colors)]}"/>')
        lx = left + 160 * index
        parts.append(f'<line x1="{lx}" y1="{height-20}" x2="{lx+22}" y2="{height-20}" stroke="{colors[index % len(colors)]}" stroke-width="3"/>')
        parts.append(f'<text x="{lx+28}" y="{height-16}" font-size="12" font-family="Arial">{html.escape(label)}</text>')
    parts.append(f'<text x="16" y="{height/2}" transform="rotate(-90 16 {height/2})" font-size="12" font-family="Arial">{y_label}</text>')
    parts.append('</svg>')
    Path(path).write_text("\n".join(parts))


def summarize(data):
    f1, spy = data["f1_return"], data["spy_return"]
    regression = market_regression(f1, spy)
    months = monthly_returns(data)
    wealth_f1 = np.concatenate(([1.0], np.cumprod(1 + f1)))
    wealth_spy = np.concatenate(([1.0], np.cumprod(1 + spy)))
    rsi_avgs = {}
    for period in PERIODS:
        h = [row[str(period)] for row in data["holdings_rsi"] if row[str(period)] is not None]
        s = [row[str(period)] for row in data["spy_rsi"] if row[str(period)] is not None]
        rsi_avgs[str(period)] = dict(holdings_mean=float(np.mean(h)), spy_mean=float(np.mean(s)), n=len(h))
    return dict(start=data["dates"][0], end=data["dates"][-1], daily_observations=len(f1),
                months=len(months), f1_total=float(wealth_f1[-1] - 1), spy_total=float(wealth_spy[-1] - 1),
                baseline_monthly_check=baseline_monthly_check(months),
                regression=regression, up_down=capture_stats(months), autocorrelation=stock_autocorrelation(data),
                rsi_means=rsi_avgs, rsi14_forward=rsi_forward(data, 14, 21),
                rsi_series=dict(holdings=[row["14"] for row in data["holdings_rsi"]],
                                spy=[row["14"] for row in data["spy_rsi"]]),
                dates=data["dates"], wealth_f1=wealth_f1.tolist(), wealth_spy=wealth_spy.tolist())


def write_figures(summary, selection, folder):
    regimes = summary["up_down"]
    write_svg(folder / "market_regimes.svg", "F1 returns when SPY rose or fell",
              [("F1", [regimes[x]["f1_mean"] for x in ("up", "down")]),
               ("SPY", [regimes[x]["spy_mean"] for x in ("up", "down")])],
              "Average monthly return", ["#2563eb", "#ef4444"], ["SPY up", "SPY down"],
              [[regimes[x]["f1_ci"] for x in ("up", "down")],
               [regimes[x]["spy_ci"] for x in ("up", "down")]])
    auto = summary["autocorrelation"]
    write_svg(folder / "autocorrelation.svg", "Return autocorrelation by lag",
              [("F1 portfolio", [auto[str(x)]["f1_portfolio"] for x in LAGS]),
               ("SPY", [auto[str(x)]["spy"] for x in LAGS]),
               ("Held stocks avg.", [auto[str(x)]["stock_mean"] for x in LAGS])],
              "Correlation", ["#2563eb", "#ef4444", "#16a34a"], [str(x) for x in LAGS],
              [[auto[str(x)]["f1_ci"] for x in LAGS],
               [auto[str(x)]["spy_ci"] for x in LAGS],
               [auto[str(x)]["stock_ci"] for x in LAGS]])
    periods = [str(x) for x in PERIODS]
    write_svg(folder / "rsi_lookbacks.svg", "Average RSI by lookback period",
              [("F1 holdings", [summary["rsi_means"][x]["holdings_mean"] for x in periods]),
               ("SPY", [summary["rsi_means"][x]["spy_mean"] for x in periods])],
              "Average RSI", ["#2563eb", "#ef4444"], [f"{x} days" for x in periods])
    bins = list(summary["rsi14_forward"])
    write_svg(folder / "rsi_forward.svg", "Next 21-session returns by holdings RSI",
              [("F1", [summary["rsi14_forward"][x]["f1_mean"] for x in bins]),
               ("SPY", [summary["rsi14_forward"][x]["spy_mean"] for x in bins])],
              "Average forward return", ["#2563eb", "#ef4444"], bins,
              [[summary["rsi14_forward"][x]["f1_ci"] for x in bins],
               [summary["rsi14_forward"][x]["spy_ci"] for x in bins]])
    months = selection["series"]
    labels = [item["month"] if i % max(1, len(months) // 6) == 0 else ""
              for i, item in enumerate(months)]
    write_svg(folder / "selection.svg", "One-month returns by F1 composite-score rank",
              [("Score top 15", [item["selected"] for item in months]),
               ("Other eligible", [item["other"] for item in months])],
              "Average return", ["#2563eb", "#ef4444"], labels)


def write_report(report_data):
    lines = ["# Did the F1 strategy benefit from the market, or from its stock picks?", "",
             "**Read this first: the reproduction check did not pass, so results below are diagnostic-run measurements and are not verified F1 results.** The QuantConnect project uses frozen F1 source with measurement-only logging; the logged holdings and RSI values do not affect trading decisions. The saved reference runs do not include daily holdings and trades for direct comparison.",
             "For additional exploratory plots linking monthly returns, SPY, and factor weights, see [Visual checks on SPY and F1 factor weights](factor_relationships/README.md).", ""]
    for key, title in (("full_prefix", "2015–2022 daily-log sample"), ("forward", "2020–2026 forward sample")):
        s = report_data[key]
        reg = s["regression"]
        up_ci = s["up_down"]["up"]["f1_ci"]
        down_ci = s["up_down"]["down"]["f1_ci"]
        rsi_means = "; ".join(
            f"{period}-day RSI holdings {s['rsi_means'][period]['holdings_mean']:.1f} vs SPY {s['rsi_means'][period]['spy_mean']:.1f}"
            for period in ("7", "14", "28", "50"))
        acf_text = "; ".join(
            f"{lag}-day lag: diagnostic portfolio {s['autocorrelation'][str(lag)]['f1_portfolio']:.3f} "
            f"(95% interval {s['autocorrelation'][str(lag)]['f1_ci'][0]:.3f} to {s['autocorrelation'][str(lag)]['f1_ci'][1]:.3f}; "
            f"n={s['daily_observations'] - lag}), SPY {s['autocorrelation'][str(lag)]['spy']:.3f} "
            f"(95% interval {s['autocorrelation'][str(lag)]['spy_ci'][0]:.3f} to {s['autocorrelation'][str(lag)]['spy_ci'][1]:.3f}; "
            f"n={s['daily_observations'] - lag}), held-stock average {s['autocorrelation'][str(lag)]['stock_mean']:.3f} "
            f"(95% interval {s['autocorrelation'][str(lag)]['stock_ci'][0]:.3f} to {s['autocorrelation'][str(lag)]['stock_ci'][1]:.3f}; "
            f"{s['autocorrelation'][str(lag)]['stocks']} stocks, {s['autocorrelation'][str(lag)]['pairs']} pairs)"
            for lag in LAGS)
        forward_bins = []
        for band, values in s["rsi14_forward"].items():
            if values["n"] and values["f1_mean"] is not None and values["f1_ci"] is not None:
                ci = values["f1_ci"]
                spy_ci = values["spy_ci"]
                forward_bins.append(f"RSI {band}: diagnostic portfolio {values['f1_mean']:.2%} (95% interval {ci[0]:.2%} to {ci[1]:.2%}) vs SPY {values['spy_mean']:.2%} (95% interval {spy_ci[0]:.2%} to {spy_ci[1]:.2%}; n={values['n']})")
        lines += [f"## {title}", "",
                  f"The logged period is {s['start']} to {s['end']}, with {s['daily_observations']:,} matched daily returns. The diagnostic portfolio returned {s['f1_total']:.1%}; SPY returned {s['spy_total']:.1%}.", "",
                  f"The diagnostic portfolio’s beta was {reg['beta']:.2f} (95% interval {reg['beta_ci'][0]:.2f} to {reg['beta_ci'][1]:.2f}). In everyday terms, a 1% daily SPY move lined up with about a {reg['beta']:.2f}% portfolio move, on average. The regression intercept was {reg['alpha_annual']:.1%} annualized (95% interval {reg['alpha_ci_annual'][0]:.1%} to {reg['alpha_ci_annual'][1]:.1%}). SPY explained {reg['r_squared']:.1%} of day-to-day variation in the diagnostic portfolio’s returns. This is a raw-return regression intercept; it does not subtract a risk-free rate.", "",
                  f"Using average daily returns, the diagnostic portfolio annualized to {reg['annual_f1_mean']:.1%}. The portion associated with SPY exposure was {reg['annual_market_component']:.1%}; the remaining regression intercept was {reg['alpha_annual']:.1%}.", "",
                  f"SPY rose in {s['up_down']['up']['months']} months and fell in {s['up_down']['down']['months']}. The diagnostic portfolio averaged {s['up_down']['up']['f1_mean']:.2%} in up months and {s['up_down']['down']['f1_mean']:.2%} in down months. Compounding only the months in each group gives {s['up_down']['up']['f1_cumulative']:.1%} for up months and {s['up_down']['down']['f1_cumulative']:.1%} for down months; SPY gives {s['up_down']['up']['spy_cumulative']:.1%} and {s['up_down']['down']['spy_cumulative']:.1%}. Upside capture was {s['up_down']['up']['capture']:.0f}% and downside capture was {s['up_down']['down']['capture']:.0f}%.", "",
                  f"The 95% intervals for the diagnostic portfolio’s average monthly return were {up_ci[0]:.2%} to {up_ci[1]:.2%} in SPY-up months and {down_ci[0]:.2%} to {down_ci[1]:.2%} in SPY-down months.", "",
                  f"![F1 versus SPY growth]({key}/wealth.svg)", "",
                  f"![Up and down market returns]({key}/market_regimes.svg)", "",
                  f"![Autocorrelation]({key}/autocorrelation.svg)", "",
                  f"Autocorrelation estimates are {acf_text}. The plotted stock average has a stock-level bootstrap interval in `summary.json`.", "",
                  f"![RSI comparisons]({key}/rsi_lookbacks.svg)", "",
                  f"Average RSI by lookback: {rsi_means}.", "",
                  f"![Forward returns by RSI]({key}/rsi_forward.svg)", ""]
        lines += ["By the diagnostic portfolio’s weight-averaged 14-day RSI range, its next 21-session returns were " + "; ".join(forward_bins) + ".", ""]
    selected = report_data["selection"]
    lines += ["## Did high F1 scores identify stronger stocks?", "",
              f"In the saved 2015–2019 factor panel, the 15 highest composite-score stocks averaged {selected['selected_mean']:.2%} in the following month. The other eligible stocks averaged {selected['other_mean']:.2%}. The difference was {selected['difference']:.2%} per month (95% interval {selected['ci'][0]:.2%} to {selected['ci'][1]:.2%}), and the top-score group did better in {selected['hit_rate']:.0%} of {selected['months']} months.", "",
              "![High-score group versus remaining pool](selection.svg)", "",
              "This equal-weight comparison uses the F1 composite factor scores and the saved cross-sectional returns. It tests stock ranking in the 50-stock candidate pool. It does not reproduce the actual portfolio’s retention buffer, volatility scaling, or changing position weights.", "",
              "## How to read autocorrelation and RSI", "",
              "Autocorrelation checks whether returns moved in a similar or opposite direction at earlier lags. A negative number suggests reversal at that horizon. RSI summarizes recent price gains and losses. The RSI comparison shows the holdings’ portfolio-weighted average beside SPY using 7-, 14-, 28-, and 50-session windows. The next-month chart groups dates by the holdings’ 14-session RSI and compares later portfolio returns with SPY.", "",
              "## Coverage and limits", "",
              "**Reproduction check did not pass.** Daily trades and holdings could not be matched to the original F1 run because its daily holdings/trade records are unavailable. Monthly returns were compared with the saved reference: " + "; ".join(
                  f"{key}: {s['baseline_monthly_check']['months_compared']} months, mean absolute difference {s['baseline_monthly_check']['mean_absolute_monthly_difference']:.3%}, maximum {s['baseline_monthly_check']['max_absolute_monthly_difference']:.2%} in {s['baseline_monthly_check']['largest_difference_month']}"
                  for key, s in (("2015–2022", report_data["full_prefix"]), ("2020–2026", report_data["forward"]))) + ". So the figures below describe the instrumented diagnostic runs, and must not be treated as verified F1 results.", "",
              "QuantConnect capped the full-window run’s daily log output in October 2022. Its complete run-level result is saved, but daily analysis uses the 2015–2022 logs available. The separate forward run covers 2020–2026. Since each run starts from a fresh portfolio, the return curves are shown separately and are not spliced together. The RSI return chart groups dates by the portfolio-weighted RSI and shows subsequent portfolio returns; stock-by-stock RSI forward returns were not available from these holdings-only logs.", "",
              "Regression intervals use 21-day Newey–West errors, and monthly up/down comparisons use 3-month adjustment. Autocorrelation intervals use block resampling. RSI forward-return intervals account for overlapping 21-session horizons. RSI and autocorrelation describe historical patterns; they do not prove a persistent or profitable signal.", ""]
    (OUT / "report.md").write_text("\n".join(lines))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    full = series_from(daily_records(RUNS / "all"))
    forward = series_from(daily_records(RUNS / "fwd"))
    full_summary = summarize(full)
    forward_summary = summarize(forward)
    panel = panel_selection(ROOT.parent.parent / "results_round6_2/panel_IS_qc39374479_371bfea6.jsonl")
    report_data = dict(full_prefix=full_summary, forward=forward_summary, selection=panel)
    (OUT / "summary.json").write_text(json.dumps(report_data, indent=2) + "\n")
    for label, data in (("full_prefix", full_summary), ("forward", forward_summary)):
        folder = OUT / label
        folder.mkdir(exist_ok=True)
        write_svg(folder / "wealth.svg", f"Diagnostic portfolio vs SPY ({data['start']} to {data['end']})",
                  [("Diagnostic", data["wealth_f1"]), ("SPY", data["wealth_spy"])], "Growth of $1", ["#2563eb", "#ef4444"])
        write_figures(data, panel, folder)
    months = panel["series"]
    labels = [item["month"] if i % max(1, len(months) // 6) == 0 else ""
              for i, item in enumerate(months)]
    write_svg(OUT / "selection.svg", "One-month returns by F1 composite-score rank",
              [("Score top 15", [item["selected"] for item in months]),
               ("Other eligible", [item["other"] for item in months])],
              "Average return", ["#2563eb", "#ef4444"], labels)
    write_report(report_data)
    print(json.dumps({"full_prefix": {k: full_summary[k] for k in ("start", "end", "daily_observations", "f1_total", "spy_total", "regression", "up_down", "rsi_means", "rsi14_forward")},
                      "forward": {k: forward_summary[k] for k in ("start", "end", "daily_observations", "f1_total", "spy_total", "regression", "up_down", "rsi_means", "rsi14_forward")},
                      "selection": panel}, indent=2))


if __name__ == "__main__":
    main()
