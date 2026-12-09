"""Round 10 (Round 9 stage C, addendum to protocol amendment 5): the same four groups (M1 = F3, M2 = eleven sectors by dollar
volume, M3 = the sectors whose ETF is eligible at equal weight, M4 = the same sectors with rank weights from the model; on
rebalance days before 2015 M4 uses a momentum rank) on 2010-2019 continuous (window T10) and on the two stress windows
(covid, lday, each run on its own from cash). Numbers only.

Input:  bundle_M2.json (v = 9; the compact bundle packed by bundle7 in qc_page_c10.js, no prices).
        Local copies of the 12-05 backtests: where M1 is identical item by item to the 12-05 run of the same rules, the bundle
        carries its statistics only, and daily returns, exposure and monthly records come from the local copy
        (T10: S3n15g in bundle_W_T10.json; covid, lday: F3w in bundle_W_win.json); where the monthly records of M2@T10 are
        the same, its holdings come from S2n15g in bundle_T10g_6.json.
        tables/r9c_ml_summary.json and bundle_M.json: the four standalone runs of amendment 5 (for the side-by-side tables).
        Bundles are read from the folder named by the environment variable R10_BUNDLES; they are not part of this package.
Output: tables/r9c_ml2_*.csv, r9c_ml2_tables.md, r9c_ml2_blocks.json, r9c_ml2_summary.json; data/a5b_page_meta.json;
        data/daily_M_<window>.csv, holdings_M_<window>.csv, ml_M4_monthly_<window>.csv.
Definitions as in analyze_m.py: period return = end / start - 1; annualised on 252 trading days a year; Sharpe = daily return
        minus BIL's return of the day, mean / standard deviation * sqrt(252); maximum drawdown on daily closing values, the
        starting point of the stretch included. The stretches of the decade (2010-2014, 2015-2019) are cut out of the same
        continuous backtest. Turnover = (stock purchases + stock sales) / 2 / the stretch's average portfolio value / years;
        fees and traded value are split between years by the cumulative totals at 10:00 on each year's first rebalance day.
Usage: python analyze_m2.py
"""
import csv
import json
from datetime import datetime, timedelta

import numpy as np

import analyze_m as A
from analyze_m import DATA, ETF, GROUPS, ORDER, SECT, SRC, START_CASH, TAB, data_csv, f3, md, metrics, overlap, pct, rank_weights, spct

PRE = "r9c_ml2_"
WINS = [("T10", "2010–2019 continuous"), ("covid", "Covid stress (2020-02-03 to 2020-07-31)"), ("lday", "Liberation Day stress (2025-01-02 to 2025-07-01)")]
SEGS = [("2010–2014", "2010-01-01", "2014-12-31"), ("2015–2019", "2015-01-01", "2019-12-31"), ("Ten years", "2010-01-01", "2019-12-31")]
OLD = {"T10": ("bundle_W_T10.json", "T10"), "covid": ("bundle_W_win.json", "covid"), "lday": ("bundle_W_win.json", "lday")}
LABS = [g[0] for g in GROUPS]
NAME = {g[0]: g[1] for g in GROUPS}


def dp(x, n=2):
    """A difference of two figures, in percentage points; no sign when it rounds to zero."""
    return "%.*f pts" % (n, 0) if round(x * 100, n) == 0 else "%+.*f pts" % (n, x * 100)


def ds(x):
    return "0.000" if round(x, 3) == 0 else "%+.3f" % x


def et(iso):
    """The submission time recorded on the page (UTC) as US Eastern time (UTC-5 in December)."""
    return datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S") - timedelta(hours=5)


def write_csv(name, head, rows):
    with open(TAB / (PRE + name), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(head)
        w.writerows(rows)


def decode_month(m, els, kind):
    x = dict(d=m["d"], sig=m["sig"], left=m["left"], p={s: v / 1e6 for s, v in m["p"].items()}, k=m["k"], hold=m.get("hold"))
    ml = m.get("ml")
    if ml is None:
        x["ml"] = None
        return x
    el = els[ml["e"]]
    n = len(el)
    if kind == "eq":
        rec = dict(kind="eq", sc=None, w=[1.0 / n] * n, mom=0, fit=None, const=0)
    elif ml["c"]:
        rec = dict(kind="en", sc=[ml["s"] / 1e6] * n, w=[1.0 / n] * n, mom=ml.get("m", 0), fit=ml.get("fit"), const=1)
    else:
        rec = dict(kind="en", sc=[v / 1e6 for v in ml["s"]], w=[2.0 * q / (n * (n - 1.0)) for q in ml["q"]], mom=ml.get("m", 0),
                   fit=ml.get("fit"), const=0)
    rec.update(el=el, sig=m["sig"])
    x["ml"] = rec
    return x


def load():
    raw = json.loads((SRC / "bundle_M2.json").read_text())
    assert raw["v"] == 9
    els = [e.split(" ") if e else [] for e in raw["els"]]
    a5 = json.loads((SRC / "bundle_M.json").read_text())
    wins = {}
    for win, _ in WINS:
        W = raw["wins"][win]
        file, grp = OLD[win]
        old = json.loads((SRC / file).read_text())["groups"][grp]
        m1 = W["old"]["M1"]
        m1_same = all(m1["same"].values())
        if "shared" in W:
            dates, rf, spy = W["shared"]["dates"], W["shared"]["rf"], W["shared"]["spy"]
        else:
            assert m1["same"]["dates"] and m1["same"]["rf"] and m1["same"]["spy"]
            dates, rf, spy = old["dates"], old["rf"], old["spy"]
        assert len(dates) == W["n"] and dates[0] == W["first"] and dates[-1] == W["last"], win
        runs = {}
        for lab in LABS:
            o = W["runs"][lab]
            run = dict(id=o["id"], sha=o["sha"], sec=o["sec"], secErrors=o["secErrors"], nav=o["nav"], traded=o["traded"], boot=o["boot"],
                       events=o["events"], stats=o["stats"], sqY=o.get("sqY"), ml=o.get("ml"), nmonths=o["months"], source="bundle")
            if "r" not in o:                                  # M1: identical item by item to the 12-05 run of the same rules, use the local copy
                assert lab == "M1" and m1_same
                src = old["runs"][m1["label"]]
                assert src["sha"] == m1["sha"] and src["bt"] == m1["id"], (win, "local copy of the old run is another payload")
                run.update(r=list(src["r"]), gross=list(src["gross"]), source="local " + m1["label"],
                           months=[dict(d=m["d"], sig=m["sig"], left=m["left"], p=m["p"], k=m["k"], hold=[h[:3] for h in m["hold"]], ml=None)
                                   for m in src["months"]])
            else:
                kind = (o.get("ml") or {}).get("kind")
                months = [decode_month(m, els, kind) for m in o["ms"]]
                if o.get("monthsSameAs"):                     # M2@T10: monthly records equal those of S2n15g of 12-05, holdings from the local copy
                    g6 = json.loads((SRC / "bundle_T10g_6.json").read_text())["runs"][o["monthsSameAs"]]
                    assert g6["sha"] == W["old"][lab]["sha"] and len(g6["months"]) == len(months)
                    for x, q in zip(months, g6["months"]):
                        assert x["d"] == q["d"]
                        x["hold"] = [h[:3] for h in q["hold"]]
                    run["source"] = "bundle + local holdings of " + o["monthsSameAs"]
                run.update(r=[x / 1e8 for x in o["r"]], gross=[float(x) / 1e4 for x in np.cumsum(o["gd"])], months=months)
            assert len(run["r"]) == W["n"] and len(run["gross"]) == W["n"] and len(run["months"]) == o["months"], (win, lab)
            assert all(m["hold"] for m in run["months"]), (win, lab)
            runs[lab] = run
        m4 = runs["M4"]["ml"]
        if m4 and m4["models"] == "same as M4@IS":
            assert raw["cmpIS"]["M4"]["fitsSame"]
            m4["models"] = a5["runs"]["M4"]["ml"]["models"]
            m4["models_source"] = "bundle_M.json (identical to M4@IS)"
        wins[win] = dict(dates=dates, rf=np.array(rf, float), spy=np.array(spy, float), runs=runs, meta=W)
    return raw, wins


def seg_mask(dates, a, b):
    return np.array([a <= d <= b for d in dates])


def cum_at(sqY, year):
    """Cumulative totals at 10:00 on the first rebalance day of each year (fees, stock traded value, traded value including BIL)
    = the totals up to the end of the previous year."""
    for row in sqY:
        if row[0][:4] == str(year):
            return np.array(row[1:4], float)
    return None


def flows(run, dates, a, b):
    """Fees and stock traded value over a stretch (differences of the start-of-year totals). a, b: first and last year of the stretch."""
    sq = run["sqY"]
    first_year = int(dates[0][:4])
    start = np.zeros(3) if a == first_year else cum_at(sq, a)
    end = cum_at(sq, b + 1)
    if end is None:
        assert sq[-1][0] == "end"
        end = np.array(sq[-1][1:4], float)
    return end - start


def ic_stats(rows):
    v = [x[3] for x in rows if x[3] is not None]
    if not v:
        return dict(months=0, undefined=len(rows))
    a = np.array(v)
    return dict(months=len(v), undefined=len(rows) - len(v), mean=float(a.mean()), median=float(np.median(a)),
                std=float(a.std(ddof=1)) if len(v) > 1 else None, positive=int((a > 0).sum()))


def month_checks2(run):
    """Self-check of the monthly records: the same set as analyze_m.month_checks, plus "momentum before 2015, a fit date after"."""
    bad, dropped = [], []
    for m in run["months"]:
        ml = m["ml"]
        n = len(ml["el"])
        pos = {str(ETF[t]): x for t, x in zip(ml["el"], ml["w"]) if x > 0}
        tot = sum(pos.get(s, 0.0) for s in m["p"])
        for s, v in m["p"].items():
            if not pos.get(s, 0) > 0 or abs(v - pos[s] / tot) > 2e-6:
                bad.append((m["d"], "p", s))
        if set(pos) != set(m["p"]):
            dropped.append((m["d"], sorted(set(pos) - set(m["p"]))))
        if sum(m["k"].values()) != 15 or min(m["k"].values()) < 1 or set(m["k"]) != set(m["p"]):
            bad.append((m["d"], "k"))
        hs, cnt = {}, {}
        for h in m["hold"]:
            hs[str(h[1])] = hs.get(str(h[1]), 0.0) + h[2] / 1e6
            cnt[str(h[1])] = cnt.get(str(h[1]), 0) + 1
        if cnt != dict(m["k"]):
            bad.append((m["d"], "cnt"))
        if m["left"] == 0 and any(abs(hs.get(s, 0.0) - v) > 2e-5 for s, v in m["p"].items()):
            bad.append((m["d"], "hold"))
        if abs(sum(h[2] for h in m["hold"]) / 1e6 + m["left"] - 1) > 3e-5 or max(h[2] for h in m["hold"]) > 200001:
            bad.append((m["d"], "sum/cap"))
        if ml["kind"] == "en":
            early = m["d"] < "2015-01-01"
            if early != bool(ml["mom"]) or early == bool(ml["fit"]):
                bad.append((m["d"], "kind"))
            if not ml["const"]:
                order = sorted(range(n), key=lambda i: ml["w"][i])
                if any(ml["sc"][order[i]] > ml["sc"][order[i + 1]] + 1e-6 for i in range(n - 1)):
                    bad.append((m["d"], "rank"))
            elif any(abs(w - 1.0 / n) > 1e-12 for w in ml["w"]):
                bad.append((m["d"], "const"))
        elif any(abs(w - 1.0 / n) > 1e-12 for w in ml["w"]):
            bad.append((m["d"], "eq"))
    return bad, dropped


def main():
    raw, wins = load()
    a5 = json.loads((TAB / "r9c_ml_summary.json").read_text())
    meta = raw["meta"]
    (DATA / "a5b_page_meta.json").write_text(json.dumps(dict(
        t=raw["t"], att=meta["att"], chk=meta["chk"], trial=meta["trial"], cmpIS=raw["cmpIS"],
        wins={w: dict(n=W["meta"]["n"], first=W["meta"]["first"], last=W["meta"]["last"], old=W["meta"]["old"], fpMonths=W["meta"]["fpMonths"],
                      fpDiff=W["meta"]["fpDiff"], fpMissing=W["meta"]["fpMissing"]) for w, W in wins.items()}), ensure_ascii=False, indent=1))
    blocks, summary, checks = {}, dict(windows={}), {}

    # ---- every backtest: recompute locally and check against the statistics the engine records itself ----
    stat = {}
    for win, _ in WINS:
        W = wins[win]
        dates, rf, spy = W["dates"], W["rf"], W["spy"]
        years_n = len(dates) / 252
        for lab in LABS:
            run = W["runs"][lab]
            r = np.array(run["r"])
            st = run["stats"]
            m = metrics(r, rf)
            for a, b in ((m["cagr"], st["cagr"]), (m["sharpe"], st["sharpe"]), (m["max_dd"], st["max_dd"])):
                assert abs(a - b) < 2e-6, (win, lab, a, b)
            assert abs((1 + m["total"]) * START_CASH - run["nav"]) < 50, (win, lab)
            assert run["secErrors"] == 0 and st["order_failures"] == 0 and st["risk_data_gaps"] == 0, (win, lab)
            nav = START_CASH * np.cumprod(1 + r)
            avg_nav = float(np.concatenate([[START_CASH], nav]).mean())
            end = np.array(run["sqY"][-1][1:4], float)
            assert abs(end[0] - st["fees"]) < 0.02 and abs(end[1] - run["traded"]) < 1.0, (win, lab, end, st["fees"], run["traded"])
            assert abs(end[1] / avg_nav / years_n / 2 - st["annual_one_way_turnover"]) < 2e-6, (win, lab)
            m.update(total=run["nav"] / START_CASH - 1, exposure=float(np.mean(run["gross"])), turnover=st["annual_one_way_turnover"],
                     fees=st["fees"], nav=run["nav"], rebuild_failures=st["rebuild_failures"], boot=run["boot"], events=run["events"],
                     months=run["nmonths"], id=run["id"], sha=run["sha"], source=run["source"])
            assert abs(m["exposure"] - st["avg_exposure"]["net"]) < 6e-5, (win, lab, m["exposure"], st["avg_exposure"])
            stat[(win, lab)] = m
        ms = metrics(spy, rf)
        assert all(abs(ms[k] - W["runs"]["M1"]["stats"]["spy"][k]) < 2e-6 for k in ("cagr", "sharpe", "max_dd")), win
        stat[(win, "SPY")] = ms

    # ---- Table 7: ten years continuous, in three stretches ----
    W = wins["T10"]
    dates, rf, spy = W["dates"], W["rf"], W["spy"]
    assert dates[0] == "2010-01-04" and dates[-1] == "2019-12-31" and len(dates) == 2516
    seg = {}
    for name, a, b in SEGS:
        mk = seg_mask(dates, a, b)
        ya, yb = int(a[:4]), int(b[:4])
        for lab in LABS:
            run = W["runs"][lab]
            r = np.array(run["r"])
            m = metrics(r[mk], rf[mk])
            nav = START_CASH * np.cumprod(1 + r)
            fl = flows(run, dates, ya, yb)
            m.update(exposure=float(np.array(run["gross"])[mk].mean()), fees=float(fl[0]), traded=float(fl[1]),
                     turnover=float(fl[1] / 2 / nav[mk].mean() / (mk.sum() / 252)), nav_start=float(START_CASH if mk[0] else nav[np.argmax(mk) - 1]),
                     nav_end=float(nav[np.where(mk)[0][-1]]))
            seg[(name, lab)] = m
        seg[(name, "SPY")] = metrics(spy[mk], rf[mk])
    for lab in LABS:                                         # the stretches add up to the whole
        assert abs(seg[("2010–2014", lab)]["fees"] + seg[("2015–2019", lab)]["fees"] - seg[("Ten years", lab)]["fees"]) < 0.05
        assert abs((1 + seg[("2010–2014", lab)]["total"]) * (1 + seg[("2015–2019", lab)]["total"]) - 1 - seg[("Ten years", lab)]["total"]) < 1e-9
        assert abs(seg[("Ten years", lab)]["cagr"] - stat[("T10", lab)]["cagr"]) < 1e-12
    head = ["Period", "Group", "Period return", "Annual return", "Sharpe", "Max drawdown", "Average stock exposure", "Annual turnover", "Fees (USD)"]
    rows = []
    for name, a, b in SEGS:
        for lab in LABS:
            m = seg[(name, lab)]
            rows.append([name, NAME[lab], spct(m["total"]), pct(m["cagr"]), f3(m["sharpe"]), pct(m["max_dd"], 1), pct(m["exposure"], 1),
                         "%.2f×" % m["turnover"], "{:,.0f}".format(m["fees"])])
        m = seg[(name, "SPY")]
        rows.append([name, "SPY (reference)", spct(m["total"]), pct(m["cagr"]), f3(m["sharpe"]), pct(m["max_dd"], 1), "100%", "—", "—"])
    blocks["T7"] = md(head, rows)
    write_csv("summary.csv", ["window", "segment", "label", "group", "days", "total_return", "cagr", "sharpe", "max_dd", "vol", "avg_stock_exposure",
                              "annual_one_way_turnover", "fees_usd", "qc_backtest", "payload_sha256", "data_source"],
              [["T10", name, lab, NAME.get(lab, "SPY"), seg[(name, lab)]["days"], seg[(name, lab)]["total"], seg[(name, lab)]["cagr"],
                seg[(name, lab)]["sharpe"], seg[(name, lab)]["max_dd"], seg[(name, lab)]["vol"], seg[(name, lab)].get("exposure", 1.0),
                seg[(name, lab)].get("turnover", ""), seg[(name, lab)].get("fees", ""), stat[("T10", lab)].get("id", ""),
                stat[("T10", lab)].get("sha", ""), stat[("T10", lab)].get("source", "")] for name, _, _ in SEGS for lab in LABS + ["SPY"]]
              + [[win, "whole window", lab, NAME.get(lab, "SPY"), stat[(win, lab)]["days"], stat[(win, lab)]["total"], stat[(win, lab)]["cagr"],
                  stat[(win, lab)]["sharpe"], stat[(win, lab)]["max_dd"], stat[(win, lab)]["vol"], stat[(win, lab)].get("exposure", 1.0),
                  stat[(win, lab)].get("turnover", ""), stat[(win, lab)].get("fees", ""), stat[(win, lab)].get("id", ""),
                  stat[(win, lab)].get("sha", ""), stat[(win, lab)].get("source", "")] for win in ("covid", "lday") for lab in LABS + ["SPY"]])

    # differences: Group 4 minus Group 3, Group 3 minus Group 2, Group 2 minus Group 1, for the three stretches
    head = ["Period", "Difference", "Annual return", "Sharpe", "Max drawdown", "Period return"]
    rows = []
    for name, _, _ in SEGS:
        for a, b in (("M4", "M3"), ("M3", "M2"), ("M2", "M1")):
            x, y = seg[(name, a)], seg[(name, b)]
            rows.append([name, "%s − %s" % (NAME[a].replace(" (F3)", ""), NAME[b].replace(" (F3)", "")), dp(x["cagr"] - y["cagr"]),
                         ds(x["sharpe"] - y["sharpe"]), dp(x["max_dd"] - y["max_dd"], 1), dp(x["total"] - y["total"])])
    blocks["T7d"] = md(head, rows)

    # ---- Table 8: by year ----
    years = [str(y) for y in range(2010, 2020)]
    yr = {lab: A.year_returns(dates, W["runs"][lab]["r"]) for lab in LABS}
    yr["SPY"] = A.year_returns(dates, spy)
    head = ["Year"] + [NAME[lab] for lab in LABS] + ["SPY", "Group 4 − Group 3", "Group 3 − Group 2", "Group 2 − Group 1", "Group 4 sector weights from"]
    rows = [[y] + [spct(yr[lab][y], 1) for lab in LABS] + [spct(yr["SPY"][y], 1), dp(yr["M4"][y] - yr["M3"][y], 1), dp(yr["M3"][y] - yr["M2"][y], 1),
                                                           dp(yr["M2"][y] - yr["M1"][y], 1), "momentum rank" if y < "2015" else "Elastic Net"] for y in years]
    blocks["T8"] = md(head, rows)
    # average stock exposure, turnover and fees by year
    yflow = {}
    for lab in LABS:
        run = W["runs"][lab]
        nav = START_CASH * np.cumprod(1 + np.array(run["r"]))
        for y in years:
            mk = seg_mask(dates, y + "-01-01", y + "-12-31")
            fl = flows(run, dates, int(y), int(y))
            yflow[(lab, y)] = dict(exposure=float(np.array(run["gross"])[mk].mean()), fees=float(fl[0]),
                                   turnover=float(fl[1] / 2 / nav[mk].mean() / (mk.sum() / 252)))
    head = ["Year"] + ["%s exposure" % NAME[lab].replace(" (F3)", "") for lab in LABS] + ["%s turnover" % NAME[lab].replace(" (F3)", "") for lab in LABS]
    blocks["T8b"] = md(head, [[y] + [pct(yflow[(lab, y)]["exposure"], 1) for lab in LABS] + ["%.2f×" % yflow[(lab, y)]["turnover"] for lab in LABS]
                              for y in years])
    write_csv("yearly.csv", ["year"] + LABS + ["SPY"] + ["exposure_" + lab for lab in LABS] + ["one_way_turnover_" + lab for lab in LABS]
              + ["fees_" + lab for lab in LABS],
              [[y] + [yr[lab][y] for lab in LABS] + [yr["SPY"][y]] + [yflow[(lab, y)]["exposure"] for lab in LABS]
               + [yflow[(lab, y)]["turnover"] for lab in LABS] + [yflow[(lab, y)]["fees"] for lab in LABS] for y in years])

    # ---- Table 9: 2015–2019, cut out of the continuous run against the standalone runs of amendment 5 ----
    head = ["Group", "Cut out of the continuous run: annual return / Sharpe / max drawdown", "Period return",
            "Run on its own (amendment 5): annual return / Sharpe / max drawdown", "Period return", "Difference in annual return"]
    rows = []
    for lab in LABS:
        x, y = seg[("2015–2019", lab)], a5["stats"][lab]
        rows.append([NAME[lab], "%s / %s / %s" % (pct(x["cagr"]), f3(x["sharpe"]), pct(x["max_dd"], 1)), spct(x["total"]),
                     "%s / %s / %s" % (pct(y["cagr"]), f3(y["sharpe"]), pct(y["max_dd"], 1)), spct(y["total"]), dp(x["cagr"] - y["cagr"])])
    blocks["T9"] = md(head, rows)

    # ---- Table 10: the two stress windows ----
    head = ["Window", "Group", "Period return", "Sharpe", "Max drawdown", "Average stock exposure", "Annual turnover", "Fees (USD)", "Build day"]
    rows = []
    for win, title in WINS[1:]:
        for lab in LABS:
            m = stat[(win, lab)]
            rows.append([title.split(" (")[0], NAME[lab], spct(m["total"]), f3(m["sharpe"]), pct(m["max_dd"], 1), pct(m["exposure"], 1),
                         "%.2f×" % m["turnover"], "{:,.0f}".format(m["fees"]), m["boot"]["built"] + (" (late build)" if m["boot"]["late"] else "")])
        m = stat[(win, "SPY")]
        rows.append([title.split(" (")[0], "SPY (reference)", spct(m["total"]), f3(m["sharpe"]), pct(m["max_dd"], 1), "100%", "—", "—", "—"])
    blocks["T10"] = md(head, rows)
    head = ["Window", "Difference", "Period return", "Sharpe", "Max drawdown"]
    rows = []
    for win, title in WINS[1:]:
        for a, b in (("M4", "M3"), ("M3", "M2"), ("M2", "M1")):
            x, y = stat[(win, a)], stat[(win, b)]
            rows.append([title.split(" (")[0], "%s − %s" % (NAME[a].replace(" (F3)", ""), NAME[b].replace(" (F3)", "")), dp(x["total"] - y["total"]),
                         ds(x["sharpe"] - y["sharpe"]), dp(x["max_dd"] - y["max_dd"], 1)])
    blocks["T10d"] = md(head, rows)

    # ---- number of eligible ETFs ----
    head = ["Window", "Rebalance months", "Months", "Eligible ETFs", "Count"]
    rows, elig = [], {}
    for win, title in WINS:
        segs = []
        for m in wins[win]["runs"]["M3"]["months"]:
            el = m["ml"]["el"]
            if segs and segs[-1]["el"] == el:
                segs[-1]["last"] = m["d"]
                segs[-1]["n"] += 1
            else:
                segs.append(dict(first=m["d"], last=m["d"], n=1, el=el))
        for m3, m4 in zip(wins[win]["runs"]["M3"]["months"], wins[win]["runs"]["M4"]["months"]):
            assert m3["d"] == m4["d"] and m3["ml"]["el"] == m4["ml"]["el"], (win, m3["d"])
        elig[win] = [dict(first=s["first"], last=s["last"], months=s["n"], etfs=len(s["el"]), list=s["el"]) for s in segs]
        prev = None
        for s in segs:
            what = ", ".join(s["el"]) if prev is None else "adds " + ", ".join(t for t in s["el"] if t not in prev)
            rows.append([win, s["first"][:7] + " to " + s["last"][:7], s["n"], what, len(s["el"])])
            prev = s["el"]
    blocks["T11"] = md(head, rows)

    # ---- Group 4: monthly records, months with the same score for every sector, IC ----
    mrows, mlrows, ic_all = [], [], {}
    for win, _ in WINS:
        r3, r4 = wins[win]["runs"]["M3"], wins[win]["runs"]["M4"]
        ic = {x[0]: x for x in r4["ml"]["ic"]}
        assert r4["ml"]["err"] is None, r4["ml"]["err"]
        ic_all[win] = r4["ml"]["ic"]
        for m3, m in zip(r3["months"], r4["months"]):
            ml = m["ml"]
            n = len(ml["el"])
            c, wo, so = overlap(m, m3)
            x = ic.get(m["d"])
            order = sorted(range(n), key=lambda i: (ml["w"][i], ml["sc"][i]))
            mrows.append([win, m["d"], ml["sig"], "momentum" if ml["mom"] else "elastic_net", ml["fit"] or "", n, ml["const"],
                          "" if x is None or x[3] is None else x[3], "" if x is None else x[2],
                          "" if ml["const"] else ml["el"][order[-1]], "" if ml["const"] else ml["el"][order[0]], len(m["p"]), c, round(wo, 6), round(so, 6)])
            for t, s, w in zip(ml["el"], ml["sc"], ml["w"]):
                mlrows.append([win, m["d"], ml["sig"], "momentum" if ml["mom"] else "elastic_net", t, ETF[t], "%.6f" % s, "%.6f" % w])
    write_csv("monthly_M4.csv", ["window", "rebalance_date", "signal_date", "score_kind", "fit_date", "eligible_etfs", "all_scores_equal", "rank_ic",
                                 "labels_matured", "top_etf", "bottom_etf", "sectors_held", "names_shared_with_M3", "weight_overlap_with_M3",
                                 "sector_overlap_with_M3"], mrows)
    for win, _ in WINS:
        with open(DATA / ("ml_M4_monthly_%s.csv" % win), "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["window", "rebalance_date", "signal_date", "score_kind", "etf", "sector_code", "score_6dp", "sector_weight"])
            w.writerows([x for x in mlrows if x[0] == win])

    # months with the same score for every sector, by year (T10); by window for the stress windows
    head = ["Period", "What the score is", "Rebalance months", "Same score for every sector (= equal weight)", "Not all the same",
            "All the same in the standalone run of amendment 5"]
    rows, const_year = [], {}
    a5c = a5["checks"]["constant_by_year_vs_teammate"]
    for y in years:
        ms_ = [m for m in wins["T10"]["runs"]["M4"]["months"] if m["d"][:4] == y]
        c = sum(m["ml"]["const"] for m in ms_)
        const_year[y] = [c, len(ms_)]
        rows.append([y, "momentum rank" if y < "2015" else "Elastic Net", len(ms_), c, len(ms_) - c, "—" if y < "2015" else "%d / %d" % tuple(a5c[y][:2])])
    for win, title in WINS[1:]:
        ms_ = wins[win]["runs"]["M4"]["months"]
        c = sum(m["ml"]["const"] for m in ms_)
        const_year[win] = [c, len(ms_)]
        rows.append([title.split(" (")[0], "Elastic Net", len(ms_), c, len(ms_) - c, "—"])
    blocks["T12"] = md(head, rows)

    # rank IC
    icg = {"2010–2014 (momentum rank)": [x for x in ic_all["T10"] if x[0] < "2015-01-01"],
           "2015–2019 (Elastic Net, continuous run)": [x for x in ic_all["T10"] if x[0] >= "2015-01-01"],
           "Covid stress (Elastic Net)": ic_all["covid"], "Liberation Day stress (Elastic Net)": ic_all["lday"]}
    head = ["Period", "Rebalance months", "Months with a defined IC", "Mean", "Median", "Standard deviation", "Months > 0"]
    rows, ics = [], {}
    for k, v in icg.items():
        s = ic_stats(v)
        ics[k] = s
        rows.append([k, len(v), s["months"]] + (["%+.3f" % s["mean"], "%+.3f" % s["median"], "—" if s["std"] is None else "%.3f" % s["std"], s["positive"]]
                                                if s["months"] else ["—"] * 4))
    ic5 = json.loads((SRC / "bundle_M.json").read_text())["runs"]["M4"]["ml"]["ic"]
    a5ic = ic_stats(ic5)
    assert a5ic["months"] == a5["ic"]["months"] and abs(a5ic["mean"] - a5["ic"]["mean"]) < 1e-12 and a5ic["positive"] == a5["ic"]["positive"]
    checks["ic_2015_2019_same_as_standalone"] = [x[:4] for x in icg["2015–2019 (Elastic Net, continuous run)"]] == [x[:4] for x in ic5]
    rows.append(["2015–2019 (Elastic Net, standalone runs of amendment 5)", 60, a5ic["months"], "%+.3f" % a5ic["mean"], "%+.3f" % a5ic["median"],
                 "%.3f" % a5ic["std"], a5ic["positive"]])
    blocks["T13"] = md(head, rows)

    # fits: the 6 of the stress windows; the 20 of T10 (one sentence only when they equal those of amendment 5)
    head = ["Window", "Fit date", "Chosen alpha", "All coefficients zero", "Non-zero coefficients", "Training rows", "Training months",
            "Validation years", "Training sample up to"]
    rows, fitrows = [], []
    for win, _ in WINS:
        for x in wins[win]["runs"]["M4"]["ml"]["models"]:
            nz = [(f, c) for f, c in zip(A.FEATURES, x["coef"]) if c != 0]
            fitrows.append([win, x["asof"], x["alpha"], int(x["all_zero"]), x["train_rows"], x["train_dates"], x["folds"], x["train_first"], x["train_last"],
                            x["label_end"], x["intercept"]] + list(x["coef"]) + [x["cv_mse"][k] for k in ("0.0001", "0.001", "0.01")] + [x["rows_sha"]])
            if win != "T10":
                rows.append([win, x["asof"], x["alpha"], "yes" if x["all_zero"] else "no", ", ".join("%s %+.4f" % (f, c) for f, c in nz) or "—",
                             x["train_rows"], x["train_dates"], x["folds"], x["train_last"]])
    blocks["T14"] = md(head, rows)
    write_csv("model_fits.csv", ["window", "fit_date", "alpha", "all_coefficients_zero", "train_rows", "train_months", "cv_folds", "train_first",
                                 "train_last", "label_end", "intercept"] + ["coef_" + f for f in A.FEATURES]
              + ["cv_mse_0.0001", "cv_mse_0.001", "cv_mse_0.01", "train_rows_sha256_16"], fitrows)

    # ---- average sector shares: the decade in two halves; the stress windows ----
    def avg_p(months):
        out = {s: 0.0 for s in ORDER}
        for m in months:
            for s, v in m["p"].items():
                out[int(s)] += v / len(months)
        return out
    secw, srows = {}, []
    parts = [("T10", "2010–2014", lambda d: d < "2015-01-01"), ("T10", "2015–2019", lambda d: d >= "2015-01-01"),
             ("covid", "Covid", lambda d: True), ("lday", "Liberation Day", lambda d: True)]
    for win, name, keep in parts:
        for lab in LABS:
            ms_ = [m for m in wins[win]["runs"][lab]["months"] if keep(m["d"])]
            secw[(name, lab)] = avg_p(ms_)
            srows += [[win, name, lab, s, SECT[s], secw[(name, lab)][s], sum(1 for m in ms_ if str(s) in m["p"]), len(ms_),
                       float(np.mean([m["k"].get(str(s), 0) for m in ms_]))] for s in ORDER]
    write_csv("sector_weights.csv", ["window", "segment", "label", "sector_code", "sector", "avg_target_share_of_stock_book", "months_held", "months",
                                     "avg_slots"], srows)
    for key, names in (("T15", ["2010–2014", "2015–2019"]), ("T15s", ["Covid", "Liberation Day"])):
        head = ["Sector"] + ["%s %s" % (n, NAME[lab].replace(" (F3)", "").replace("Group ", "G")) for n in names for lab in LABS]
        blocks[key] = md(head, [[SECT[s]] + [pct(secw[(n, lab)][s], 1) if secw[(n, lab)][s] > 0 else "—" for n in names for lab in LABS] for s in ORDER])

    # ---- overlap of the holdings of Group 4 and Group 3, by stretch ----
    head = ["Period", "Months", "Names in common (of 15, mean)", "Weight overlap (mean)", "Sector-weight overlap (mean)", "Months with identical holdings"]
    rows, ov = [], {}
    for win, name, keep in parts:
        pairs = [(a, b) for a, b in zip(wins[win]["runs"]["M4"]["months"], wins[win]["runs"]["M3"]["months"]) if keep(a["d"])]
        o = [overlap(a, b) for a, b in pairs]
        same = sum(1 for a, b in pairs if a["hold"] == b["hold"])
        ov[name] = dict(months=len(o), common=float(np.mean([x[0] for x in o])), weight=float(np.mean([x[1] for x in o])),
                        sector=float(np.mean([x[2] for x in o])), identical=same)
        rows.append([name, len(o), "%.1f" % ov[name]["common"], pct(ov[name]["weight"], 1), pct(ov[name]["sector"], 1), same])
    blocks["T16"] = md(head, rows)

    # ---- checks ----
    for win, _ in WINS:
        for lab in ("M3", "M4"):
            bad, dropped = month_checks2(wins[win]["runs"][lab])
            checks["month_checks_%s_%s" % (lab, win)] = dict(bad=len(bad), first_bad=bad[:5], dropped=dropped[:5], months=len(wins[win]["runs"][lab]["months"]))
        # months with the same score for every sector: M4's sector shares and slots must equal M3's
        cm = [(a, b) for a, b in zip(wins[win]["runs"]["M4"]["months"], wins[win]["runs"]["M3"]["months"]) if a["ml"]["const"]]
        checks["const_months_same_as_M3_" + win] = dict(months=len(cm), same=all(a["p"] == b["p"] and a["k"] == b["k"] for a, b in cm))
    cb = {}
    for a, b in zip(wins["T10"]["runs"]["M4"]["months"], wins["T10"]["runs"]["M3"]["months"]):
        if a["ml"]["const"]:
            y = cb.setdefault(a["d"][:4], dict(months=0, identical=0, min_common=15, first_identical=None))
            common = len({h[0] for h in a["hold"]} & {h[0] for h in b["hold"]})
            y["months"] += 1
            y["identical"] += int(a["hold"] == b["hold"])
            y["min_common"] = min(y["min_common"], common)
            if a["hold"] == b["hold"] and y["first_identical"] is None:
                y["first_identical"] = a["d"]
    checks["const_months_books_T10"] = cb
    checks["a5_standalone_m4_vs_m3"] = a5["checks"]["m4_vs_m3"]
    # 2015–2019 of the continuous run against the standalone runs of amendment 5: target holdings month by month (two local data
    # sets compared directly; the number of months must agree with what the page found)
    _, _, runs5 = A.load()
    bd = {}
    for lab in LABS:
        new = [m for m in wins["T10"]["runs"][lab]["months"] if m["d"] >= "2015-01-01"]
        old5 = runs5[lab]["months"]
        assert [m["d"] for m in new] == [m["d"] for m in old5]
        bd[lab] = [[n["d"], len({h[0] for h in n["hold"]} & {h[0] for h in o["hold"]})] for n, o in zip(new, old5)
                   if [list(h[:3]) for h in n["hold"]] != [list(h[:3]) for h in o["hold"]]]
    assert len(bd["M3"]) == raw["cmpIS"]["M3"]["bookDiff"] and len(bd["M4"]) == raw["cmpIS"]["M4"]["bookDiff"], bd
    checks["books_T10_vs_standalone_2015_2019"] = bd
    mom = [m for m in wins["T10"]["runs"]["M4"]["months"] if m["ml"]["mom"]]
    checks["momentum_months"] = dict(n=len(mom), first=mom[0]["d"], last=mom[-1]["d"], constant=sum(m["ml"]["const"] for m in mom))
    checks["first_rebalance"] = {win: [wins[win]["runs"]["M3"]["months"][0]["d"], wins[win]["runs"]["M3"]["months"][0]["sig"]] for win, _ in WINS}

    # ---- list of backtests ----
    att = {(a["label"], a["win"]): a for a in meta["att"]}
    head = ["Label", "Window", "Sector option", "Backtest id", "Payload hash", "LEAN", "Submitted (US Eastern)", "Minutes", "Final value"]
    rows = []
    for win in ["ck"] + [w for w, _ in WINS]:
        for lab in (["M3ck", "M4ck"] if win == "ck" else LABS):
            a = att[(lab, win)]
            st_ = stat.get((win, lab), {})
            rows.append(["`%s`" % lab, "`%s`" % win, "`%s`" % a["params"]["sec"], "`%s…`" % a["id"][:8], "`%s…`" % st_["sha"][:8] if st_ else "—", a["lean"],
                         et(a["submitted"]).strftime("%m-%d %H:%M"), "%.1f" % (a["seconds"] / 60) if a.get("seconds") else "", "{:,.2f}".format(st_["nav"]) if st_ else "(trial)"])
    blocks["RUNS2"] = md(head, rows)

    # ---- daily data, holdings (the SPY and BIL daily return columns of the working files are not written here) ----
    for win, _ in WINS:
        Wn = wins[win]
        data_csv(DATA / ("daily_M_%s.csv" % win), ["date"] + ["r_" + lab for lab in LABS] + ["stock_exposure_" + lab for lab in LABS],
                 [[d] + ["%.8f" % Wn["runs"][lab]["r"][i] for lab in LABS]
                  + ["%.4f" % Wn["runs"][lab]["gross"][i] for lab in LABS] for i, d in enumerate(Wn["dates"])])
        data_csv(DATA / ("holdings_M_%s.csv" % win), ["label", "rebalance_date", "signal_date", "ticker", "sector_code", "target_weight_of_stock_book",
                                                   "sector_share", "sector_slots"],
                 [[lab, m["d"], m["sig"], h[0], h[1], "%.6f" % (h[2] / 1e6), "%.6f" % m["p"][str(h[1])], m["k"][str(h[1])]]
                  for lab in LABS for m in Wn["runs"][lab]["months"] for h in m["hold"]])

    summary.update(
        stats={"%s|%s" % k: {x: v[x] for x in ("days", "total", "cagr", "sharpe", "max_dd", "vol") if x in v} | {x: v[x] for x in ("exposure", "turnover", "fees", "nav", "rebuild_failures", "boot", "events", "months", "id", "source") if x in v}
               for k, v in stat.items()},
        segments={"%s|%s" % k: {x: v[x] for x in ("days", "total", "cagr", "sharpe", "max_dd", "vol", "exposure", "turnover", "fees") if x in v} for k, v in seg.items()},
        years={lab: yr[lab] for lab in yr}, a5_standalone={lab: {k: a5["stats"][lab][k] for k in ("total", "cagr", "sharpe", "max_dd")} for lab in LABS},
        eligible=elig, constant=const_year, ic=ics, overlap=ov, checks=checks, cmpIS=raw["cmpIS"],
        fits={win: [dict(asof=x["asof"], alpha=x["alpha"], all_zero=x["all_zero"], train_rows=x["train_rows"], folds=x["folds"]) for x in wins[win]["runs"]["M4"]["ml"]["models"]]
              for win, _ in WINS},
        fits_T10_source=wins["T10"]["runs"]["M4"]["ml"].get("models_source", "bundle_M2.json"),
        libraries=wins["covid"]["runs"]["M4"]["ml"]["models"][0]["libraries"],
        old={win: wins[win]["meta"]["old"] for win, _ in WINS},
        fp={win: [wins[win]["meta"]["fpMonths"], wins[win]["meta"]["fpDiff"], wins[win]["meta"]["fpMissing"]] for win, _ in WINS})
    (TAB / (PRE + "blocks.json")).write_text(json.dumps(blocks, ensure_ascii=False, indent=1))
    (TAB / (PRE + "summary.json")).write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    (TAB / (PRE + "tables.md")).write_text("\n\n".join("### %s\n\n%s" % (k, v) for k, v in blocks.items()) + "\n", encoding="utf-8")
    print("ok;", {k: "%s %.2f%% / %.3f / %.1f%%" % (k, v["cagr"] * 100, v["sharpe"], v["max_dd"] * 100) for k, v in stat.items() if k[1] != "SPY"})
    print("checks", json.dumps(checks, ensure_ascii=False)[:1500])


if __name__ == "__main__":
    main()
