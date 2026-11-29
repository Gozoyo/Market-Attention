#!/usr/bin/env python3
"""Create exploratory SVG charts linking F1 returns, SPY, and factor evidence."""

import csv
import html
import json
import math
import re
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "results" / "factor_relationships"
COLORS = {"dv": "#2864dc", "gpa": "#ed8b22", "accr": "#16877a", "F1 composite": "#6938b5"}


def monthly_returns(summary, portfolio="diagnostic"):
    wealth = summary["wealth_f1"] if portfolio == "diagnostic" else summary["wealth_spy"]
    result = {}
    for i in range(1, len(summary["dates"])):
        month = summary["dates"][i][:7]
        result.setdefault(month, 1.0)
        result[month] *= wealth[i] / wealth[i - 1]
    return {month: value - 1 for month, value in result.items()}


def hac_ci(values, lag=3):
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    if len(values) < 2:
        return float(values.mean()) if len(values) else None, None
    residual = values - values.mean()
    meat = float(residual @ residual)
    for k in range(1, min(lag, len(values) - 1) + 1):
        meat += 2 * (1 - k / (lag + 1)) * float(residual[k:] @ residual[:-k])
    margin = 1.96 * math.sqrt(max(meat, 0)) / len(values)
    return float(values.mean()), margin


def corr(x, y):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if len(x) < 3 or np.std(x) == 0 or np.std(y) == 0:
        return None
    return float(np.corrcoef(x, y)[0, 1])


def average_percentiles(values):
    """Average rank percentile; match the factor scorer's neutral 0.5 for missing."""
    good=[(i,float(v)) for i,v in enumerate(values) if v is not None]
    result=[.5]*len(values)
    if not good:return result
    order=sorted(good,key=lambda item:item[1])
    n=len(order); j=0
    while j<n:
        k=j+1
        while k<n and order[k][1]==order[j][1]: k+=1
        rank=((j+1)+k)/2
        for q in range(j,k): result[order[q][0]]=rank/n
        j=k
    return result


def spearman(x,y):
    ok=[i for i,(a,b) in enumerate(zip(x,y)) if a is not None and b is not None]
    return corr(average_percentiles([x[i] for i in ok]),average_percentiles([y[i] for i in ok]))


def svg_text(x, y, value, size=12, anchor="start", color="#222", weight="normal"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="Arial,sans-serif" '
            f'font-size="{size}" text-anchor="{anchor}" fill="{color}" '
            f'font-weight="{weight}">{html.escape(str(value))}</text>')


def frame(title, subtitle, width=960, height=520):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
            '<rect width="100%" height="100%" fill="#ffffff"/>',
            svg_text(54, 34, title, 22, weight="bold"),
            svg_text(54, 57, subtitle, 12, color="#555")]


def axis_grid(parts, left, top, plot_w, plot_h, xlo, xhi, ylo, yhi, xfmt, yfmt, xticks=5, yticks=5):
    for i in range(yticks + 1):
        y = top + plot_h * i / yticks
        value = yhi - (yhi - ylo) * i / yticks
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left+plot_w}" y2="{y:.1f}" stroke="#e5e7eb"/>')
        parts.append(svg_text(left - 9, y + 4, yfmt(value), 11, "end", "#555"))
    for i in range(xticks + 1):
        x = left + plot_w * i / xticks
        value = xlo + (xhi - xlo) * i / xticks
        parts.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{top+plot_h}" stroke="#f1f2f4"/>')
        parts.append(svg_text(x, top + plot_h + 19, xfmt(value), 11, "middle", "#555"))
    if xlo < 0 < xhi:
        x = left + plot_w * (0 - xlo) / (xhi - xlo)
        parts.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{top+plot_h}" stroke="#777" stroke-dasharray="4 4"/>')
    if ylo < 0 < yhi:
        y = top + plot_h * (yhi - 0) / (yhi - ylo)
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left+plot_w}" y2="{y:.1f}" stroke="#777" stroke-dasharray="4 4"/>')
    return lambda x: left + plot_w * (x - xlo) / (xhi - xlo), lambda y: top + plot_h * (yhi - y) / (yhi - ylo)


def market_scatter(summary, label, filename):
    f1 = monthly_returns(summary)
    spy = monthly_returns(summary, "spy")
    matched = [(spy[m], f1[m]) for m in sorted(f1.keys() & spy.keys())]
    x = np.array([p[0] for p in matched]); y = np.array([p[1] for p in matched])
    beta, alpha = np.polyfit(x, y, 1)
    r = corr(x, y)
    xlo = min(-.12, float(x.min()) - .03); xhi = max(.12, float(x.max()) + .03)
    ylo = min(-.14, float(y.min()) - .04); yhi = max(.14, float(y.max()) + .04)
    left, top, pw, ph = 82, 105, 820, 330
    p = frame(f"Monthly returns: diagnostic portfolio vs SPY ({label})",
              f"Matched months: n={len(matched)}  |  fitted slope={beta:.2f}  |  correlation={r:.2f}  |  red line is a fitted trend", height=520)
    sx, sy = axis_grid(p, left, top, pw, ph, xlo, xhi, ylo, yhi,
                       lambda v: f"{v:.0%}", lambda v: f"{v:.0%}")
    for xx, yy in matched:
        c = "#258a63" if xx >= 0 else "#c85555"
        p.append(f'<circle cx="{sx(xx):.1f}" cy="{sy(yy):.1f}" r="4" fill="{c}" fill-opacity=".72"/>')
    p.append(f'<line x1="{sx(xlo):.1f}" y1="{sy(alpha+beta*xlo):.1f}" x2="{sx(xhi):.1f}" y2="{sy(alpha+beta*xhi):.1f}" stroke="#6938b5" stroke-width="3"/>')
    p += [svg_text(left + pw/2, 490, "SPY monthly return", 13, "middle"),
          f'<text x="20" y="{top+ph/2}" transform="rotate(-90 20 {top+ph/2})" font-family="Arial" font-size="13" text-anchor="middle">Portfolio monthly return</text>',
          svg_text(105, 83, "SPY-up months", 11, color="#258a63"),
          svg_text(223, 83, "SPY-down months", 11, color="#c85555"),
          svg_text(367, 83, "Fitted line", 11, color="#6938b5"), '</svg>']
    (OUT / filename).write_text("\n".join(p))
    return dict(n=len(matched), beta=float(beta), alpha=float(alpha), correlation=r)


def parse_panel():
    rows = []
    path = ROOT / "results_round6_2/panel_IS_qc39374479_371bfea6.jsonl"
    for line in path.read_text().splitlines():
        obj = json.loads(line.split("R62P ", 1)[1])
        raw_factors = {k: [None if x == "x" else int(x)/100 for x in obj[k].split(",")]
                       for k in ("d", "g", "a")}
        factors = {k: average_percentiles(vals) for k,vals in raw_factors.items()}
        rets = [None if x == "x" else int(x)/100000 for x in obj["r"].split(",")]
        composite = [.5*factors["d"][i] + .25*factors["g"][i] + .25*factors["a"][i]
                     for i in range(len(rets))]
        rows.append(dict(month=obj["m"], factors=factors, returns=rets, composite=composite,
                         ics=[float(v) for v in obj["ic"]]))
    return rows


def next_month(month):
    year, m = map(int, month.split("-"))
    m += 1
    if m == 13:
        return f"{year+1:04d}-01"
    return f"{year:04d}-{m:02d}"


def factor_spreads(panel, spy_monthly):
    names = [("d", "Dollar volume"), ("g", "Gross profitability"),
             ("a", "Low accruals"), ("composite", "F1 weighted score")]
    collected = {key: {"all": [], "up": [], "down": []} for key, _ in names}
    for row in panel:
        target = next_month(row["month"])
        spyret = spy_monthly.get(target)
        for key, _ in names:
            rank = row["composite"] if key == "composite" else row["factors"][key]
            eligible = [i for i, score in enumerate(rank) if score is not None and row["returns"][i] is not None]
            selected = sorted(eligible, key=lambda i: rank[i], reverse=True)[:15]
            other = [i for i in eligible if i not in set(selected)]
            if not selected or not other:
                continue
            spread = float(np.mean([row["returns"][i] for i in selected]) - np.mean([row["returns"][i] for i in other]))
            collected[key]["all"].append(spread)
            if spyret is not None and spyret > 0:
                collected[key]["up"].append(spread)
            elif spyret is not None and spyret < 0:
                collected[key]["down"].append(spread)
    return names, collected


def grouped_spread_chart(names, groups, filename):
    cats = [name for _, name in names]
    keys = [key for key, _ in names]
    categories = ["All months", "SPY up", "SPY down"]
    values = {key: [] for key in categories}
    for factor in keys:
        for group in ("all", "up", "down"):
            mean, margin = hac_ci(groups[factor][group])
            values[{"all":"All months", "up":"SPY up", "down":"SPY down"}[group]].append((mean, margin, len(groups[factor][group])))
    left, top, pw, ph = 105, 105, 790, 330
    span = [x[0] for g in values.values() for x in g if x[0] is not None]
    lows = [m-c for g in values.values() for m,c,n in g if m is not None for c in [c or 0]]
    highs = [m+c for g in values.values() for m,c,n in g if m is not None for c in [c or 0]]
    lo, hi = min(lows), max(highs)
    pad=max((hi-lo)*.17,.003); lo-=pad; hi+=pad
    p=frame("Forward stock returns by factor-based selection", "Each point is a month: top 15 names by that rank minus the other eligible names; error bars use Newey-West intervals.",height=530)
    sx,sy=axis_grid(p,left,top,pw,ph,-.5,3.5,lo,hi,lambda v:"",lambda v:f"{v:.0%}",xticks=4)
    group_colors=["#374151","#258a63","#c85555"]
    dx=[-.19,0,.19]
    for i,(key,name) in enumerate(names):
        p.append(svg_text(sx(i), top+ph+25, name, 11,"middle",COLORS.get({"d":"dv","g":"gpa","a":"accr"}.get(key,key),COLORS['F1 composite']),"bold"))
        for gi,group in enumerate(categories):
            mean,margin,n=values[group][i]
            if mean is None: continue
            x=sx(i)+dx[gi]*pw/4
            low=mean-(margin or 0); high=mean+(margin or 0)
            p.append(f'<line x1="{x:.1f}" y1="{sy(low):.1f}" x2="{x:.1f}" y2="{sy(high):.1f}" stroke="{group_colors[gi]}" stroke-width="2"/>')
            p.append(f'<line x1="{x-4:.1f}" y1="{sy(low):.1f}" x2="{x+4:.1f}" y2="{sy(low):.1f}" stroke="{group_colors[gi]}"/>')
            p.append(f'<line x1="{x-4:.1f}" y1="{sy(high):.1f}" x2="{x+4:.1f}" y2="{sy(high):.1f}" stroke="{group_colors[gi]}"/>')
            p.append(f'<circle cx="{x:.1f}" cy="{sy(mean):.1f}" r="5" fill="{group_colors[gi]}"/>')
            p.append(svg_text(x, top-9-gi*13, f"n={n}", 9,"middle",group_colors[gi]))
    for i,g in enumerate(categories):
        x=110+i*150
        p.append(f'<circle cx="{x}" cy="486" r="5" fill="{group_colors[i]}"/>')
        p.append(svg_text(x+10,490,g,11))
    p += [svg_text(24,top+ph/2,"Top-15 minus remaining one-month return",12,"middle"),'</svg>']
    (OUT/filename).write_text("\n".join(p))
    return values


def factor_ic_chart(panel, filename):
    names=[("dv","Dollar volume"),("gpa","Gross profitability"),("accr","Low accruals")]
    series={key:[r["ics"][i] for r in panel] for i,(key,_) in enumerate(names)}
    means={key:hac_ci(vals) for key,vals in series.items()}
    # Composite IC is computed month by month from the actual F1-weighted ranks.
    comp=[]
    for row in panel:
        ok=[i for i,v in enumerate(row["composite"]) if v is not None and row["returns"][i] is not None]
        comp.append(spearman([row["composite"][i] for i in ok],[row["returns"][i] for i in ok]))
    names.append(("F1 composite","F1 weighted score")); series["F1 composite"]=comp; means["F1 composite"]=hac_ci(comp)
    x=[i for i in range(len(panel))]
    width,height=1040,540; left,top,pw,ph=80,100,900,330
    allv=[v for vs in series.values() for v in vs if v is not None]
    low=min(-.35,min(allv)); high=max(.35,max(allv))
    p=frame("Factor scores vs next-month stock returns", "Monthly cross-sectional information coefficient (IC): correlation between each score and eligible stocks’ following-month returns; 2015–2019 sample.",width,height)
    sx,sy=axis_grid(p,left,top,pw,ph,0,len(panel)-1,low,high,lambda v:"",lambda v:f"{v:.2f}",xticks=6)
    step=max(1,len(panel)//6)
    for i in range(0,len(panel),step):
        p.append(svg_text(sx(i),top+ph+20,panel[i]["month"],10,"middle","#555"))
    for key,name in names:
        vals=series[key]
        coords=" ".join(f"{sx(i):.1f},{sy(v):.1f}" for i,v in enumerate(vals) if v is not None)
        p.append(f'<polyline fill="none" stroke="{COLORS[key]}" stroke-width="1.7" points="{coords}"/>')
        for i,v in enumerate(vals):
            if v is not None: p.append(f'<circle cx="{sx(i):.1f}" cy="{sy(v):.1f}" r="2.4" fill="{COLORS[key]}"/>')
    for i,(key,name) in enumerate(names):
        x=90+i*225
        p.append(f'<line x1="{x}" y1="490" x2="{x+22}" y2="490" stroke="{COLORS[key]}" stroke-width="3"/>')
        mean,margin=means[key]
        p.append(svg_text(x+29,494,f"{name}: mean {mean:.3f} (95% {mean-margin:.3f} to {mean+margin:.3f})",11))
    p += [svg_text(23,top+ph/2,"Monthly IC",12,"middle"),'</svg>']
    (OUT/filename).write_text("\n".join(p))
    return {key:{"mean":mean,"ci":[mean-margin,mean+margin],"months":len(series[key])} for key,(mean,margin) in means.items()}


def weights_from_run(run):
    weights={"dv":0.0,"gpa":0.0,"accr":0.0}
    match=re.search(r"F1\|(.*?)\|p50_k15_b30_cap20",run)
    if not match:return None
    text=match.group(1)
    for part in text.split(","):
        if not part:continue
        key,value=part.split(":") if ":" in part else part.split("=")
        key={"g":"gpa","a":"accr"}.get(key,key)
        if key in weights: weights[key]=float(value)
    total=sum(weights.values())
    return {k:v/total for k,v in weights.items()} if total else None


def weight_rows():
    is_rows=[r for r in json.loads((ROOT/"results_round6/weight_grid.json").read_text()) if r.get("window")=="IS"]
    fwd_rows=[r for r in json.loads((ROOT/"results_round6/forward.json").read_text()) if r.get("window")=="fwd" and r.get("run","").startswith("F1|")]
    result={"Training":[],"Forward":[]}
    for r in is_rows:
        w=r.get("weights")
        if not w:continue
        result["Training"].append({"w":{"dv":w.get("dv",0),"gpa":w.get("gpa",0),"accr":w.get("accr",0)},"sharpe":float(r["sharpe"]),"cagr":float(r["cagr"]),"run":r["run"]})
    for r in fwd_rows:
        w=weights_from_run(r["run"])
        if w:result["Forward"].append({"w":w,"sharpe":float(r["sharpe"]),"cagr":float(r["cagr"]),"run":r["run"]})
    return result


def weight_simplex(rows, filename):
    width,height=1120,560
    panels=[("Training",rows["Training"],.827), ("Forward",rows["Forward"],.661)]
    p=frame("Tested factor-weight mixes and Sharpe ratio", "Same 50-name pool / 15 holdings / 30-name buffer / 20% cap; dots are archived runs, not a continuous weight optimization.",width,height)
    f1={"dv":.5,"gpa":.25,"accr":.25}
    best={k:max((r for r in v),key=lambda r:r["sharpe"]) for k,v,_ in panels}
    for idx,(title,data,spy_sharpe) in enumerate(panels):
        ox=85+idx*540; oy=112; side=420; h=side*math.sqrt(3)/2
        a=(ox,oy+h); b=(ox+side,oy+h); c=(ox+side/2,oy)
        p.append(svg_text(ox+side/2,76,f"{title} (SPY Sharpe ≈ {spy_sharpe:.2f})",16,"middle",weight="bold"))
        p.append(f'<polygon points="{a[0]},{a[1]} {b[0]},{b[1]} {c[0]},{c[1]}" fill="#fafafa" stroke="#555" stroke-width="1.5"/>')
        for tick in (.25,.5,.75):
            y=oy+h*tick
            p.append(f'<line x1="{ox+side*tick/2:.1f}" y1="{y:.1f}" x2="{ox+side*(1-tick/2):.1f}" y2="{y:.1f}" stroke="#ddd"/>')
        p.append(svg_text(a[0],oy+h+22,"100% dollar volume",11,"start"))
        p.append(svg_text(b[0],oy+h+22,"100% gross profitability",11,"end"))
        p.append(svg_text(c[0],oy-10,"100% low accruals",11,"middle"))
        for row in data:
            w=row["w"]; x=ox+side*(w["gpa"]+.5*w["accr"]); y=oy+h*(1-w["accr"])
            norm=(row["sharpe"]-.65)/(.55)
            norm=max(0,min(1,norm)); color=f"#{int(220-150*norm):02x}{int(85+105*norm):02x}{int(80+60*norm):02x}"
            p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{color}" fill-opacity=".82" stroke="#333" stroke-width=".6"><title>{html.escape(row["run"])}; Sharpe {row["sharpe"]:.3f}; CAGR {row["cagr"]:.1%}</title></circle>')
            if all(abs(w[k]-f1[k])<.006 for k in w):
                p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="none" stroke="#111" stroke-width="2.5"/>')
                p.append(svg_text(x+12,y-11,"F1 50/25/25",10,weight="bold"))
        br=best[title]; w=br["w"]; bx=ox+side*(w["gpa"]+.5*w["accr"]); by=oy+h*(1-w["accr"])
        p.append(f'<path d="M {bx-7} {by-7} L {bx+7} {by+7} M {bx-7} {by+7} L {bx+7} {by-7}" stroke="#a21caf" stroke-width="2.5"/>')
        p.append(svg_text(ox+8,oy+h+48,f"Best tested Sharpe {br['sharpe']:.3f}; CAGR {br['cagr']:.1%}",11,color="#7e22ce"))
    p += [svg_text(88,525,"Each run’s weights sum to 100%; color runs from lower to higher Sharpe. Circle outline marks the F1 50/25/25 mix.",11,color="#444"),'</svg>']
    (OUT/filename).write_text("\n".join(p))
    return {k:{"n":len(v),"best_sharpe":max(r["sharpe"] for r in v),
                "best_run":max(v,key=lambda r:r["sharpe"])["run"],
                "f1_sharpe":next(r["sharpe"] for r in v if all(abs(r["w"][f]-f1[f])<.006 for f in f1))}
            for k,v,_ in panels}


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    summary=json.loads((Path(__file__).resolve().parent/"results/summary.json").read_text())
    market={**monthly_returns(summary["full_prefix"],"spy"),**monthly_returns(summary["forward"],"spy")}
    panel=parse_panel()
    scatter={"2015–2022 diagnostic log sample":market_scatter(summary["full_prefix"],"2015–2022","market_scatter_2015_2022.svg"),
             "2020–2026 diagnostic run":market_scatter(summary["forward"],"2020–2026","market_scatter_2020_2026.svg")}
    names,spreads=factor_spreads(panel,market)
    spread_values=grouped_spread_chart(names,spreads,"factor_selection_by_market.svg")
    ic=factor_ic_chart(panel,"factor_ic_over_time.svg")
    weights=weight_simplex(weight_rows(),"weight_mix_sharpe.svg")
    result={"market_scatter":scatter,"factor_ic":ic,"selection_spreads":{
      key:{group:{"mean":float(np.mean(vals)) if vals else None,"n":len(vals),"months":vals}
           for group,vals in groups.items()} for key,groups in spreads.items()},
      "weight_mix":weights}
    (OUT/"metrics.json").write_text(json.dumps(result,indent=2)+"\n")
    report=["# Visual checks on SPY and F1 factor weights","",
      "These are exploratory pictures, not a causal attribution. The daily diagnostic portfolio runs were not verified against the original F1 daily trades and holdings. Their figures are therefore labeled diagnostic-run measurements.","",
      "## 1. Did the portfolio mostly move with SPY?","",
      "Each dot is a calendar month. The fitted slope is the monthly beta: it describes co-movement, not a causal effect. Green dots are SPY-up months and red dots are SPY-down months.",""]
    for f in ("market_scatter_2015_2022.svg","market_scatter_2020_2026.svg"):
      report += [f"![{f}](factor_relationships/{f})",""]
    report += ["## 2. Did higher factor scores pick stocks with stronger next-month returns?","",
      "For each signal month, compare an equal-weighted top 15 by one factor (or the F1 50/25/25 composite score) with the other eligible names in the 50-stock panel. The right panel conditions on whether SPY rose or fell during the stock-return month. Error bars use Newey–West intervals over months. This is a ranking test; it does not reproduce F1’s buffered, volatility-scaled, weighted holdings.","",
      f"Across all 58 months, the composite-score top 15 beat the remaining eligible pool by {np.mean(spreads['composite']['all']):.2%} per month. The margin was {np.mean(spreads['composite']['up']):.2%} across {len(spreads['composite']['up'])} SPY-up months and {np.mean(spreads['composite']['down']):.2%} across {len(spreads['composite']['down'])} SPY-down months. The conditional split is suggestive only; it is a small sample and uses the saved training panel.","",
      "![Top-15 factor ranking spread by SPY regime](factor_relationships/factor_selection_by_market.svg)","",
      "The IC line chart shows how the factor score’s month-by-month correlation with later stock returns changed. A few positive months do not mean the factor works consistently.","",
      "![Factor information coefficients](factor_relationships/factor_ic_over_time.svg)","",
      "## 3. Did the factor weights matter in other backtests?","",
      "These archived sensitivity runs keep the portfolio construction settings fixed while changing factor weights. The training and forward panels show Sharpe ratios for tested weight combinations; outlined circles mark F1’s 50/25/25 mix. They are discrete backtests, not a smooth response surface, and the best dot should not be treated as a new recommended weight.","",
      "![Tested factor-weight mixes and Sharpe](factor_relationships/weight_mix_sharpe.svg)","",
      "## How to read these together","",
      "The SPY scatter shows how much of the diagnostic portfolio’s monthly movement lined up with the benchmark. The factor panels ask a separate question: did the F1 score rankings sort stocks with stronger subsequent returns, and did performance change when prior backtests used different factor blends? Agreement across these pictures can suggest where to investigate next. It cannot establish that a factor caused the observed portfolio edge, especially because the diagnostic run did not pass the daily holdings/trades reproduction check and stock rankings are not the same as actual positions.",""]
    (OUT/"README.md").write_text("\n".join(report))
    print(json.dumps({"market_scatter":scatter,"factor_ic":ic,"weight_mix":weights,
                      "composite_spreads":{g:{"mean":float(np.mean(v)) if v else None,"n":len(v)} for g,v in spreads['composite'].items()}},indent=2))


if __name__ == "__main__":
    main()
