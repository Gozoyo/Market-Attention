"""Extract dated prehistory from un-resampled QuantConnect charts."""
import argparse
from pathlib import Path

from score_matrix import validator, read, save


def get_series(chart, name):
    series = chart["series"]
    if isinstance(series, list):
        series = {s["name"]: s for s in series}
    return dict(validator.daily_closes(validator.parse_points(series.get(name, {}).get("values"))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chart", type=Path, nargs="+")
    parser.add_argument("output", type=Path)
    parser.add_argument("--type", choices=["c1", "surface"], required=True)
    args = parser.parse_args()
    names = ["C1"] if args.type == "c1" else ["O2", "O3"]
    values = {name: {} for name in names}
    for path in args.chart:
        chart = read(path)["chart"]
        for name in names:
            for day, value in get_series(chart, name).items():
                key = day.isoformat()
                if key in values[name] and values[name][key] != value:
                    raise ValueError(f"Conflicting points: {name} {key}")
                values[name][key] = value
    for key, mapping in values.items():
        print(key, len(mapping), min(mapping, default=None), max(mapping, default=None))
    if args.type == "c1":
        save(args.output, sorted(values["C1"].items()))
    else:
        days = set().union(*values.values())
        save(args.output, {day: {k: v[day] for k, v in values.items() if day in v}
                           for day in sorted(days)})


if __name__ == "__main__":
    main()
