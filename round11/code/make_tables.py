"""Round 11: turn the statistics collected from the QuantConnect page (results/*.json) into Markdown and CSV tables.

results/runs.json     list of {label, id, v, start, end, status}
results/stats.json    {label: {period_name: {cagr, sharpe, mdd, vol, ret, el, es, panic, spy:[cagr,sharpe,mdd]}}}
results/years.json    {label: {year: [strategy %, spy %]}}
results/boot.json     {"A|B|period": {diff, lo, hi, n}}
"""
import csv
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RES = os.path.join(ROOT, "results")
TAB = os.path.join(ROOT, "tables")


def load(name, default=None):
    path = os.path.join(RES, name)
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def write(name, headers, rows, title):
    os.makedirs(TAB, exist_ok=True)
    with open(os.path.join(TAB, name + ".csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)
    with open(os.path.join(TAB, name + ".md"), "w", encoding="utf-8") as f:
        f.write("# " + title + "\n\n" + md_table(headers, rows) + "\n")


def main():
    stats = load("stats.json", {})
    names = load("names.json", {})
    for period in sorted({p for s in stats.values() for p in s}):
        rows = []
        for label, per in stats.items():
            if period not in per or "err" in per[period]:
                continue
            s = per[period]
            rows.append([label, names.get(label, ""), s["cagr"], s["sharpe"], s["mdd"], s["vol"], s["ret"],
                         s["el"], s["es"], s.get("panic", ""), "%s / %s / %s" % tuple(s["spy"])])
        if rows:
            write("perf_" + period, ["Label", "Version", "Annual return %", "Sharpe", "Max drawdown %", "Volatility %",
                                     "Period return %", "Avg long %", "Avg short %", "Panic days %",
                                     "SPY: annual % / Sharpe / max DD %"], rows, "Performance, " + period)
    years = load("years.json", {})
    if years:
        labels = list(years)
        all_years = sorted({y for v in years.values() for y in v})
        rows = [[y] + [years[l].get(y, ["", ""])[0] for l in labels] + [years[labels[0]].get(y, ["", ""])[1]]
                for y in all_years]
        write("yearly", ["Year"] + labels + ["SPY"], rows, "Calendar-year returns (%)")
    boot = load("boot.json", {})
    if boot:
        rows = [[k.split("|")[0], k.split("|")[1], k.split("|")[2], v["diff"], v["lo"], v["hi"], v["n"]] for k, v in boot.items()]
        write("sharpe_differences", ["A", "B", "Period", "Sharpe A - B", "95% low", "95% high", "Days"], rows,
              "Sharpe-ratio differences, paired circular block bootstrap (21-day blocks, 2,000 draws)")
    print("tables written to", TAB)


if __name__ == "__main__":
    sys.exit(main())
