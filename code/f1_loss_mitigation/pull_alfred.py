"""Retrieve and archive ALFRED's first-release-only public downloads."""
import argparse
import csv
import hashlib
import io
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.parse import urlencode
import subprocess
from zipfile import ZipFile

SERIES = {"M1": "DFII10", "M2": "DGS2", "M3": "BAA10Y", "M4": "DTWEXBGS", "M5": "PNGASEUUSDM"}
START, END = "2011-01-01", "2026-11-12"


def get(url, data=None):
    cmd = ["curl", "-fsSL", "--max-time", "35", url]
    if data is not None:
        cmd += ["--data", "@-"]
    return subprocess.run(cmd, input=data, stdout=subprocess.PIPE, check=True).stdout


def pull(item, output):
    label, symbol = item
    url = "https://alfred.stlouisfed.org/series/downloaddata?" + urlencode({"seid": symbol})
    listing = get(url).decode()
    body = listing.split('id="form_selected_vintage_dates"', 1)[1].split("</select>", 1)[0]
    public_vintages = sorted(set(re.findall(r'<option value="(\d{4}-\d\d-\d\d)"', body)))
    vintages = [d for d in public_vintages if START <= d <= END]
    if not vintages:
        raise ValueError(f"{symbol}: no vintage dates")
    obs_end = min(END, re.search(r'id="form_obs_end_date"[^>]+value="([^"]+)"', listing)[1])
    observations = {}
    manifest = []
    for idx in range(0, len(vintages), 350):
        chunk = vintages[idx:idx + 350]
        fields = {
            "units": "lin", "obs_start_date": START, "obs_end_date": obs_end,
            "file_type": "4", "file_format": "csv", "download_data": "",
        }
        post = [(f"form[{k}]", v) for k, v in fields.items()]
        post += [("form[selected_vintage_dates][]", d) for d in chunk]
        path = output / f"{symbol}_{chunk[0]}_{chunk[-1]}.zip"
        content = path.read_bytes() if path.exists() else get(url, urlencode(post).encode())
        if not content.startswith(b"PK"):
            error = re.search(rb'<p class="error">\s*(.*?)\s*</p>', content, re.S)
            raise ValueError(f"{symbol}: ALFRED returned HTML: {error[1].decode() if error else 'unknown error'}")
        with ZipFile(io.BytesIO(content)) as archive:
            table = next(n for n in archive.namelist() if n.endswith(".csv"))
            rows = list(csv.DictReader(io.StringIO(archive.read(table).decode("utf-8-sig"))))
        path.write_bytes(content)
        manifest.append({"archive": path.name, "sha256": hashlib.sha256(content).hexdigest(),
                         "vintages": len(chunk), "rows": len(rows)})
        for row in rows:
            d, release = row["period_start_date"], row["realtime_start_date"]
            value = row[symbol]
            if not value or value == ".":
                continue
            if release not in chunk or date.fromisoformat(release) < date.fromisoformat(d):
                raise ValueError(f"{symbol}: invalid vintage {row}")
            if d in observations and observations[d] != (release, float(value)):
                raise ValueError(f"{symbol}: ambiguous first value {d}")
            observations[d] = (release, float(value))
        print(symbol, chunk[0], chunk[-1], len(rows), flush=True)
    if not observations:
        raise ValueError(f"{symbol}: no numeric first-release observations")
    with (output / f"{label}.csv").open("w") as stream:
        writer = csv.writer(stream)
        writer.writerow(("observation", "available", "value"))
        writer.writerows((d, *observations[d]) for d in sorted(observations))
    (output / f"{label}.json").write_text(json.dumps(
        dict(series=symbol, url=url, archive_start=public_vintages[0],
             observation_start=min(observations), observation_end=max(observations), batches=manifest),
        indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--series", nargs="+", choices=SERIES, default=list(SERIES))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as workers:
        list(workers.map(lambda key: pull((key, SERIES[key]), args.out), args.series))
