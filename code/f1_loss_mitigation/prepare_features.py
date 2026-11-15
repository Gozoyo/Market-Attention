"""Build as-of flags and a compact LEAN source module from archived inputs."""
import argparse
import base64
from bisect import insort
import csv
from datetime import date, datetime, timedelta
import hashlib
import json
from pathlib import Path
import sys
import zlib

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "qc/f1_loss_mitigation"))
from signals import Percentile, RULES, evaluate

START, END = date(2011, 1, 1), date(2026, 11, 12)
COR3M_LAUNCH = date(2021, 7, 1)
COVERAGE_WINDOWS = {
    "is": ("2015-01-01", "2020-01-01"), "oos_a": ("2024-01-01", "2024-07-01"),
    "oos_b": ("2022-04-01", "2022-10-01"), "oos_c": ("2026-05-01", "2026-11-01"),
    "stress_covid": ("2020-02-01", "2020-08-01"), "stress_liberation": ("2025-01-01", "2025-07-01"),
}


def cboe(path):
    with path.open() as stream:
        result = {datetime.strptime(r["DATE"], "%m/%d/%Y").date(): float(r["CLOSE"])
                  for r in csv.DictReader(stream) if r["CLOSE"] not in ("", ".")}
    return {d: v for d, v in result.items() if START <= d <= END}


def equity_sessions(path):
    entry = json.loads(path.read_text())["entries"]["Equity-usa-[*]"]
    holidays = {datetime.strptime(d,"%m/%d/%Y").date() for d in entry["holidays"]}
    return [d for offset in range((END-START).days+1)
            if (d := START+timedelta(days=offset)).weekday() < 5 and d not in holidays]


def macro(path, sessions, monthly=False, percentage=False):
    with path.open() as stream:
        events = sorted((date.fromisoformat(r["available"]), date.fromisoformat(r["observation"]),
                         float(r["value"])) for r in csv.DictReader(stream))
    dates, known, signals, prior = [], {}, {}, []
    i = 0
    for day in sessions:
        while i < len(events) and events[i][0] <= day:
            _, obs, value = events[i]
            if obs in known:
                raise ValueError(f"Duplicate first release: {path}, {obs}")
            known[obs] = value
            insort(dates, obs)
            i += 1
        level = None
        if dates:
            latest = dates[-1]
            if monthly:
                if len(dates) >= 2:
                    prev = dates[-2]
                    consecutive = latest.year * 12 + latest.month - prev.year * 12 - prev.month == 1
                    if consecutive and (day-latest).days <= 75 and known[prev] > 0:
                        level = known[latest] / known[prev] - 1
            elif (day-latest).days <= 12:
                level = known[latest]
        if monthly:
            signals[day] = level
        else:
            base = prior[-20] if len(prior) >= 20 else None
            signals[day] = (None if base is None or level is None or (percentage and base <= 0)
                            else level/base - 1 if percentage else level - base)
            prior.append(level)
    return signals


def basic_payload(output, data):
    body = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    packed = base64.b85encode(zlib.compress(body, 9))
    output.write_text("import json, zlib, base64\n\n"
                      f"DATA = json.loads(zlib.decompress(base64.b85decode({packed!r})))\n")
    if output.stat().st_size > 256_000:
        raise ValueError("Feature module exceeds QuantConnect's source limit")
    return hashlib.sha256(body).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--selections", type=Path, help="Optional dated B0 selection cache")
    parser.add_argument("--c1", type=Path, help="Scout observations (JSON list of [session,value])")
    parser.add_argument("--surface", type=Path, help="Validated SPXW O2/O3 daily values (JSON by date)")
    args = parser.parse_args()
    inputs = {}

    def need(path):
        inputs[str(path.relative_to(args.inputs))] = hashlib.sha256(path.read_bytes()).hexdigest()
        return path

    vix = cboe(need(args.inputs / "cboe/VIX.csv"))
    vix3 = cboe(need(args.inputs / "cboe/VIX3M.csv"))
    cor = cboe(need(args.inputs / "cboe/COR3M.csv"))
    sessions = equity_sessions(need(args.inputs / "lean_market_hours.json"))
    raw = {f"M{i}": macro(need(args.inputs / "alfred" / f"M{i}.csv"), sessions, i == 5, i == 4)
           for i in range(1, 6)}
    raw["O1"] = {d: vix[d] / vix3[d] for d in sessions if d in vix and d in vix3 and min(vix[d], vix3[d]) > 0}
    raw["C2"] = {d: cor[d] for d in sessions if d >= COR3M_LAUNCH and d in cor}
    if args.surface:
        inputs[str(args.surface)] = hashlib.sha256(args.surface.read_bytes()).hexdigest()
        surface = json.loads(args.surface.read_text())
        raw.update({k: {date.fromisoformat(d): v.get(k) for d, v in surface.items()} for k in ("O2", "O3")})
    flags = {}
    coverage = {}
    for key, series in raw.items():
        engine = Percentile()
        output = {d: engine.observe(d, series.get(d)) for d in sessions}
        # Flags are labeled by the source/decision session, not the execution session.
        flags[key] = {d.isoformat(): int(x) for d, x in output.items() if x is not None}
        coverage[key] = {}
        for period, (start, end) in COVERAGE_WINDOWS.items():
            before = [prev for prev, execute in zip(sessions[:-1], sessions[1:])
                      if start <= execute.isoformat() <= end]
            hits = [d for d in before if output[d] is not None]
            coverage[key][period] = dict(sessions=len(before), available=len(hits),
                                        first=(hits[0].isoformat() if hits else None),
                                        triggered=sum(output[d] for d in hits))
    # Offline signal schedule is a coverage audit; these dates are not orders.
    availability_by_variant = {}
    timing = {}
    lookup = {p: [d for d in sessions if dates[0] <= d.isoformat() <= dates[1]]
              for p, dates in COVERAGE_WINDOWS.items()}
    prior_by_session = dict(zip(sessions[1:], sessions[:-1]))
    for candidate, (_, constituents) in RULES.items():
        availability_by_variant[candidate], timing[candidate] = {}, {}
        for period, days in lookup.items():
            evidence = []
            for d in days:
                prior = prior_by_session[d].isoformat()
                values = {k: flags.get(k, {}).get(prior) for k in constituents if k not in ("C1", "TREND50")}
                # C1 and the SPY filter are measured in LEAN on the actual basket;
                # this is an upper bound for their combined coverage.
                known = all(v is not None for v in values.values())
                if known:
                    evidence.append((d.isoformat(), evaluate(candidate, values)))
            availability_by_variant[candidate][period] = dict(
                sessions=len(days), upper_bound=len(evidence))
            if "C1" not in constituents and "TREND50" not in constituents:
                first = next((i for i, (_, x) in enumerate(evidence) if x), None)
                timing[candidate][period] = dict(
                    triggered=sum(bool(x) for _, x in evidence),
                    first_trim=evidence[first][0] if first is not None else None,
                    first_restore=(next((d for d, x in evidence[first+1:] if x is False), None)
                                   if first is not None else None))
    c1 = []
    if args.c1:
        c1 = json.loads(args.c1.read_text())
        inputs[str(args.c1)] = hashlib.sha256(args.c1.read_bytes()).hexdigest()
    selections = {}
    if args.selections:
        selections = json.loads(args.selections.read_text())
        inputs[str(args.selections)] = hashlib.sha256(args.selections.read_bytes()).hexdigest()
    sha = basic_payload(args.output, {"flags": flags, "c1": c1, "selections": selections})
    args.output.with_suffix(".json").write_text(json.dumps(
        dict(input_sha256=inputs, payload_sha256=sha, coverage=coverage,
             availability_by_variant=availability_by_variant, offline_timing=timing), indent=2) + "\n")


if __name__ == "__main__":
    main()
