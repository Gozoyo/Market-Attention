"""Build results_round6/weight_grid.json from results_round6/weight_grid_backtests.txt plus the earlier round-6 runs.

weight_grid_backtests.txt lines: <run with ':' for '='> ; <backtest id in 8-char groups> ; cagr vol sharpe mdd
"""
import json
from pathlib import Path

RES = Path(__file__).resolve().parents[1] / "results_round6"
OUT = RES


def parse_weights(text):
    w = {}
    for item in filter(None, text.split(",")):
        k, v = item.split(":")
        w[k] = float(v)
    total = sum(w.values())
    return {k: v / total for k, v in w.items()}


def row(run, cagr, vol, sharpe, mdd, source):
    form, weights, opts_window = run.split("|")
    opts, window = opts_window.split("@")
    if opts != "p50_k15_b30_cap20":
        return None
    w = parse_weights(weights)
    dv = w.get("dv", 0.0)
    quality = w.get("gpa", 0.0) + w.get("accr", 0.0)
    g = w.get("gpa", 0.0) / quality if quality > 0 else None
    return dict(run=run, window=window, dv=round(dv, 6), g=None if g is None else round(g, 6),
                weights={k: round(v, 4) for k, v in w.items()},
                cagr=float(cagr), vol=float(vol), sharpe=float(sharpe), mdd=float(mdd), source=source)


rows = []
for line in (OUT / "weight_grid_backtests.txt").read_text(encoding="utf-8").splitlines():
    if not line.strip() or line.startswith("#"):
        continue
    run, bt, stats = [p.strip() for p in line.split(" ; ")]
    r = row(run, *stats.split()[:4], source="39074713 " + bt)
    if r:
        rows.append(r)
seen = {(r["window"], r["dv"], r["g"]) for r in rows}
for line in (RES / "backtests.txt").read_text(encoding="utf-8").splitlines():
    if line.startswith("#") or ";;" not in line:
        continue
    head, stats = line.split(";;")[:2]
    run = head.split(" ; ")[0].strip()
    if not run.startswith("F1|") or "insfmom" in run:
        continue
    r = row(run, *stats.split()[:4], source="backtests.txt")
    if r and (r["window"], r["dv"], r["g"]) not in seen:
        rows.append(r)
        seen.add((r["window"], r["dv"], r["g"]))
# Version 4.1 = F1 with dv only (identical on QC in-sample); 2009-14 and 2000-09 from round-6 exploration.
for window, stats in {"pre": "0.1220 0.1456 0.8662 0.2013", "S": "-0.0218 0.1537 -0.0968 0.5270"}.items():
    if (window, 1.0, None) not in seen:
        r = row("F1|dv:1|p50_k15_b30_cap20@" + window, *stats.split(), source="round-6 exploration p50_dv_k15_dv_vc15")
        rows.append(r)
rows.sort(key=lambda r: ({"IS": 0, "pre": 1, "S": 2}[r["window"]], -r["dv"], -(r["g"] if r["g"] is not None else 2)))
(OUT / "weight_grid.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
for r in rows:
    print(f'{r["window"]:>3} dv {r["dv"]:.3f} g {r["g"] if r["g"] is not None else "-":>5}  '
          f'{r["cagr"]*100:5.1f}% {r["sharpe"]:6.3f} {r["mdd"]*100:5.1f}%  {r["source"][:20]}')
