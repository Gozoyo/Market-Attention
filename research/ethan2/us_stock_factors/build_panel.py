"""Build a point-in-time monthly panel from three normalized historical CSVs."""
import argparse
import csv
import itertools
import math
from collections import defaultdict
from datetime import date
from pathlib import Path

from analyze import number


def build(snapshots, daily, benchmark, output):
    with benchmark.open(newline="") as f:
        market = {row["date"]:number(row["total_return"]) for row in csv.DictReader(f)}
    sessions = sorted(market)
    if not sessions or any(market[s] is None for s in sessions):
        raise ValueError("Incomplete benchmark calendar")
    by_month = {m:list(group) for m,group in itertools.groupby(sessions,key=lambda s:s[:7])}
    offsets = {s:i for i,s in enumerate(sessions)}
    names = defaultdict(list)
    with snapshots.open(newline="") as f:
        seen = set()
        for row in csv.DictReader(f):
            sid, s = row["stock_id"], row["signal_date"]
            if not sid or (sid,s) in seen or by_month[s[:7]][-1]!=s:
                raise ValueError(f"Invalid month-end snapshot: {sid} {s}")
            seen.add((sid,s))
            if row["available_date"] > s or not row["available_date"]:
                raise ValueError("Snapshot was not available at the signal date")
            names[sid].append(row)
    with daily.open(newline="") as bars, output.open("x",newline="") as dest:
        fields = "month stock_id market_cap dollar_volume profitability low_accruals forward_return market_return return_status".split()
        writer=csv.DictWriter(dest,fields)
        writer.writeheader()

        def emit(sid, history):
            for row in names.pop(sid, []):
                s = row["signal_date"]
                pos = offsets[s]
                if pos+1==len(sessions):
                    raise ValueError("Signal needs a complete following benchmark month")
                following = by_month[sessions[pos+1][:7]]
                window = sessions[max(0,pos-62):pos+1]
                amounts = [history.get(d,{}).get("dv") for d in window]
                dv = sum(amounts)/63 if len(amounts)==63 and None not in amounts else None
                returns = []
                status = "complete"
                for d in following:
                    bar = history.get(d)
                    if bar is None or bar["ret"] is None:
                        status = "missing"
                        break
                    returns.append(bar["ret"])
                    if bar["exit"]:
                        status = "terminal_cash"
                        break
                if status == "missing" and any(history.get(d, {}).get("exit") for d in following):
                    status = "terminal_unknown"
                assets, old, gp, net, ocf = [number(row[k]) for k in (
                    "assets","prior_year_assets","gross_profit_ttm","net_income_ttm","ocf_ttm")]
                valid = assets is not None and assets>0
                accr = None
                if valid and old is not None and old>0 and None not in (net,ocf):
                    if not row["assets_period"] or not row["prior_assets_period"]:
                        raise ValueError("Missing fiscal period for accruals")
                    lag=(date.fromisoformat(row["assets_period"])-date.fromisoformat(row["prior_assets_period"])).days
                    if abs(lag-365)<=35:
                        accr = (ocf-net)/((assets+old)/2)
                writer.writerow(dict(month=s[:7],stock_id=sid,market_cap=row["market_cap"],
                    dollar_volume=dv,profitability=gp/assets if valid and gp is not None else None,
                    low_accruals=accr,forward_return=math.prod(1+r for r in returns)-1
                    if status in ("complete", "terminal_cash") else None,
                    market_return=math.prod(1+market[d] for d in following)-1,return_status=status))

        previous = None
        for sid, group in itertools.groupby(csv.DictReader(bars), key=lambda r:r["stock_id"]):
            if previous is not None and previous>=sid:
                raise ValueError("Daily rows must be sorted by stock_id as a string")
            previous = sid
            history = {}
            for bar in group:
                d = bar["date"]
                if d in history:
                    raise ValueError(f"Duplicate daily row: {sid} {d}")
                price, vol, ret = [number(bar[k]) for k in ("close","volume","total_return")]
                if (ret is not None and ret < -1) or bar["terminal"] not in ("0","1"):
                    raise ValueError(f"Invalid return or terminal flag: {sid} {d}")
                history[d]=dict(dv=price*vol if price and price>0 and vol is not None and vol>=0 else None,
                                ret=ret,exit=bar["terminal"]=="1")
            emit(sid,history)
        for sid in list(names):
            emit(sid,{})


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("snapshots","daily","benchmark","output"):
        p.add_argument(name,type=Path)
    args=p.parse_args()
    build(**vars(args))
