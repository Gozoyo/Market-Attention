"""Build the point-in-time S&P 500 + ETF daily panel used by every strategy.

Source: https://github.com/Johnbrick123/sp500-data release tag "data" (public, refreshed nightly).
Downloads are verified by SHA-256 and recorded in data/snapshot.json, so a later
rebuild against a changed release is detectable.

Usage: python build_snapshot.py [--raw DIR] [--out DIR] [--start 1996-01-01]
"""
import argparse
import hashlib
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import requests

BASE = "https://github.com/Johnbrick123/sp500-data/releases/download/data"
FILES = ["prices.parquet", "membership_intervals.parquet", "no_trade_days.csv",
         "exit_gaps.csv", "recycled_tickers.csv", "renames.csv", "verification_report.txt"]
# ETFs for benchmarks, sector-strength features and the separate ETF-rotation group.
ETFS = ["SPY", "RSP", "QQQ", "IWM", "MDY", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV",
        "XLY", "XLRE", "XLC", "EFA", "EEM", "VNQ", "TLT", "IEF", "SHY", "BIL", "LQD", "HYG", "GLD",
        "DBC", "AGG", "VEA", "VWO", "BND"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fetch(raw: Path):
    raw.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        path = raw / name
        if path.exists():
            continue
        with requests.get(f"{BASE}/{name}", stream=True, timeout=120) as r:
            r.raise_for_status()
            tmp = path.with_suffix(path.suffix + ".part")
            with tmp.open("wb") as f:
                for block in r.iter_content(1 << 20):
                    f.write(block)
        tmp.replace(path)
    return {name: sha256(raw / name) for name in FILES}


def build(raw: Path, out: Path, start: str):
    hashes = fetch(raw)
    con = duckdb.connect()
    iv = con.read_parquet(str(raw / "membership_intervals.parquet")).df()
    iv = iv[iv["end"].isna() | (iv["end"] >= start)]
    recycled = set(pd.read_csv(raw / "recycled_tickers.csv").ticker)
    stocks = sorted(set(iv.ticker) - set(ETFS))
    tickers = sorted(set(stocks) | set(ETFS))
    con.register("sym", pd.DataFrame({"ticker": tickers}))
    bars = con.sql(f"""
        SELECT p.date, p.ticker, p.open, p.high, p.low, p.close, p.adj_close, p.volume
        FROM read_parquet('{(raw / 'prices.parquet').as_posix()}') p JOIN sym USING(ticker)
        WHERE p.date >= DATE '{start}'
    """).df()
    cal = pd.DatetimeIndex(sorted(bars.loc[bars.ticker == "SPY", "date"].unique()))
    bars = bars[bars.date.isin(cal)]
    factor = bars.adj_close / bars.close
    fields = {
        "open": bars.open * factor, "high": bars.high * factor, "low": bars.low * factor,
        "close": bars.adj_close, "dollar_volume": bars.close * bars.volume,
    }
    idx_t = cal.get_indexer(bars.date)
    cols = pd.Index(tickers)
    idx_j = cols.get_indexer(bars.ticker)
    arrays = {}
    for k, v in fields.items():
        a = np.full((len(cal), len(cols)), np.nan, dtype=np.float32)
        a[idx_t, idx_j] = v.to_numpy(dtype=np.float32)
        arrays[k] = a
    close = arrays["close"]
    # Only the close defines tradability: CRSP-sourced rows of later-delisted names carry no
    # open/high/low, so requiring an open would quietly drop the losers (survivorship bias).
    tradable = np.isfinite(close) & (close > 0)
    ntd = pd.read_csv(raw / "no_trade_days.csv", parse_dates=["date"])
    ntd = ntd[ntd.date.isin(cal) & ntd.ticker.isin(cols)]
    tradable[cal.get_indexer(ntd.date), cols.get_indexer(ntd.ticker)] = False
    member = np.zeros(close.shape, dtype=bool)
    for row in iv.itertuples():
        if row.ticker not in cols or row.ticker in recycled:
            continue
        a = cal.searchsorted(row.start)
        b = cal.searchsorted(row.end) if pd.notna(row.end) else len(cal)
        member[a:b, cols.get_loc(row.ticker)] = True
    is_etf = cols.isin(ETFS)
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "panel.npz", dates=cal.strftime("%Y-%m-%d").to_numpy(), tickers=cols.to_numpy(),
                        is_etf=is_etf, member=member, tradable=tradable, **arrays)
    exit_gaps = pd.read_csv(raw / "exit_gaps.csv")
    exit_gaps[exit_gaps.ticker.isin(cols)].to_csv(out / "exit_gaps.csv", index=False)
    cov = (member & tradable).sum(1) / np.maximum(member.sum(1), 1)
    meta = {
        "source": BASE, "sha256": hashes, "start": str(cal[0].date()), "end": str(cal[-1].date()),
        "shape": list(close.shape), "stocks": len(stocks), "etfs": [e for e in ETFS if e in cols],
        "tradable_member_coverage": {"min": float(cov[cov > 0].min()), "median": float(np.median(cov))},
        "price_basis": "open/high/low scaled by adj_close/close; close = adj_close (splits+dividends)",
        "panel_sha256": sha256(out / "panel.npz"),
    }
    (out / "snapshot.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    here = Path(__file__).resolve().parent.parent
    ap.add_argument("--raw", type=Path, default=here / "data" / "raw")
    ap.add_argument("--out", type=Path, default=here / "data")
    ap.add_argument("--start", default="1996-01-01")
    a = ap.parse_args()
    build(a.raw, a.out, a.start)
