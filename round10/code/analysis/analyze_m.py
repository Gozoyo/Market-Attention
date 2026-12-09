"""Round 10 (Round 9 stage C, protocol amendment 5): how the sector money is split, four groups side by side
(M1 = F3, M2 = eleven sectors by dollar volume, M3 = the sectors whose ETF is eligible at equal weight,
M4 = the same sectors with Elastic Net rank weights), in-sample window 2015-01-02 to 2019-12-31, each run on its own
from cash. Numbers only.

Input:  bundle_M.json (v = 8; the compact bundle packed by bundle6 in qc_page_c9.js: the statistics of the four
        backtests; for M2, M3 and M4 the daily returns and stock exposure, the monthly target holdings, the sector
        shares and slots and the model records; what M4 shares with M3 is not carried twice. No prices).
        bundle_W_win.json, the F3 in-sample run of 12-05 (F3w@IS): the page compared it item by item with today's M1
        (dates, daily returns, stock exposure and the JSON of the monthly records are identical), so M1 uses that
        local copy (the bundle records its hash, checked again here).
        Both are read from the folder named by the environment variable R10_BUNDLES (default: <package>/bundles).
        The bundles are not part of this package.
Output: tables/r9c_ml_*.csv, r9c_ml_tables.md, r9c_ml_blocks.json, r9c_ml_summary.json; data/a5_page_meta.json (the
        checks made on the page and the list of backtests, as carried in the bundle); data/daily_M_IS.csv (daily
        returns to 8 decimals, stock exposure to 4), data/holdings_M_IS.csv (monthly target holdings),
        data/ml_M4_monthly.csv (prediction and weight of every ETF in every month).
Definitions: period return = final value / 10 million - 1; annualised on 252 trading days a year; Sharpe = daily
        return minus BIL's return of the day, mean / standard deviation * sqrt(252); maximum drawdown on daily closing
        values, the starting point included. What is computed here is checked item by item against the statistics the
        engine records itself.
Usage: python analyze_m.py
"""
import csv
import json
import os
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                                      # the package folder (round10/)
TAB, DATA = ROOT / "tables", ROOT / "data"
SRC = Path(os.environ.get("R10_BUNDLES", ROOT / "bundles"))  # the page bundles (not part of the package)
PRE = "r9c_ml_"
START_CASH = 10_000_000
GROUPS = [("M1", "Group 1 (F3)", "five sectors, by share of dollar volume"), ("M2", "Group 2", "eleven sectors, by share of dollar volume"),
          ("M3", "Group 3", "sectors with an eligible ETF, equal weight"), ("M4", "Group 4", "same sectors as Group 3, Elastic Net rank weights")]
SECT = {311: "Technology", 103: "Financial Services", 206: "Healthcare", 102: "Consumer Cyclical", 308: "Communication Services", 310: "Industrials",
        205: "Consumer Defensive", 309: "Energy", 207: "Utilities", 104: "Real Estate", 101: "Basic Materials"}
ORDER = [311, 308, 205, 206, 207, 103, 102, 310, 309, 101, 104]          # F3's five sectors first
ETF = {"XLB": 101, "XLY": 102, "XLF": 103, "XLRE": 104, "XLP": 205, "XLV": 206, "XLU": 207, "XLC": 308, "XLE": 309,
       "XLI": 310, "XLK": 311}
FEATURES = ["mom63_excess", "mom126_excess", "price_sma200", "vol21_vol63", "drawdown63", "dv_change", "mom63_x_dv_change"]
# The teammate's published monthly table (results/prediction_monthly_aggregates.csv, read on 12-08): months in which the Elastic Net
# prediction is the same for every sector / months of that year; and the month from which each count of eligible ETFs applies.
MATE_CONST = {2015: (12, 12), 2016: (12, 12), 2017: (0, 12), 2018: (0, 12), 2019: (11, 11)}


def pct(x, n=2):
    return "—" if x is None else "%.*f%%" % (n, x * 100)


def spct(x, n=2):
    return "—" if x is None else "%+.*f%%" % (n, x * 100)


def dp(x, n=2):
    return "—" if x is None else "%+.*f pts" % (n, x * 100)


def f3(x):
    return "—" if x is None else "%.3f" % x


def md(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join(["---"] * len(head)) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def metrics(r, rf):
    r, rf = np.asarray(r, float), np.asarray(rf, float)
    wealth = np.cumprod(1 + r)
    dd = 1 - wealth / np.maximum.accumulate(np.maximum(wealth, 1.0))
    ex = r - rf
    return dict(days=len(r), total=float(wealth[-1] - 1), cagr=float(wealth[-1] ** (252 / len(r)) - 1),
                vol=float(r.std(ddof=1) * np.sqrt(252)), sharpe=float(ex.mean() / ex.std(ddof=1) * np.sqrt(252)),
                max_dd=float(dd.max()))


def year_returns(dates, r):
    out = {}
    for d, x in zip(dates, r):
        out[d[:4]] = out.get(d[:4], 1.0) * (1.0 + x)
    return {y: v - 1.0 for y, v in out.items()}


def rank_weights(scores):
    """The teammate's rank_budget: ascending ranks, ties get the average rank, weight = 2 (rank - 1) / (n (n - 1))."""
    n = len(scores)
    out = []
    for v in scores:
        less = sum(1 for u in scores if u < v)
        eq = sum(1 for u in scores if u == v)
        out.append(2.0 * (less + (eq + 1) / 2.0 - 1.0) / (n * (n - 1.0)))
    return out


def month_checks(run):
    """Self-check of the monthly records (protocol amendment 5, section 5, item 2), the same set as chk5 on the page, done again
    locally. Returns (failed items, sectors left out)."""
    bad, dropped = [], []
    for m in run["months"]:
        ml = m["ml"]
        n = len(ml["el"])
        w = [1.0 / n] * n if ml["kind"] == "eq" else rank_weights(ml["sc"])
        if any(abs(a - b) > 1e-12 for a, b in zip(w, ml["w"])):
            bad.append((m["d"], "w"))
        pos = {str(ETF[t]): x for t, x in zip(ml["el"], ml["w"]) if x > 0}
        tot = sum(pos.get(s, 0.0) for s in m["p"])
        for s, v in m["p"].items():
            if not pos.get(s, 0) > 0 or abs(v - pos[s] / tot) > 1e-6:
                bad.append((m["d"], "p", s))
        if set(pos) != set(m["p"]):
            dropped.append((m["d"], sorted(set(pos) - set(m["p"]))))
        if sum(m["k"].values()) != 15 or min(m["k"].values()) < 1 or set(m["k"]) != set(m["p"]):
            bad.append((m["d"], "k"))
        hs, cnt = {}, {}
        for h in m["hold"]:
            hs[str(h[1])] = hs.get(str(h[1]), 0.0) + h[2] / 1e6
            cnt[str(h[1])] = cnt.get(str(h[1]), 0) + 1
        if cnt != {s: k for s, k in m["k"].items()}:
            bad.append((m["d"], "cnt"))
        if m["left"] == 0 and any(abs(hs.get(s, 0.0) - v) > 2e-5 for s, v in m["p"].items()):
            bad.append((m["d"], "hold"))
        if abs(sum(h[2] for h in m["hold"]) / 1e6 + m["left"] - 1) > 3e-5 or max(h[2] for h in m["hold"]) > 200001:
            bad.append((m["d"], "sum/cap"))
    return bad, dropped


def overlap(ma, mb):
    """Target holdings of two groups in one month: names in common, weight overlap (the smaller of the two weights, summed),
    sector-weight overlap. Weights are shares of the stock book."""
    wa = {h[0]: h[2] / 1e6 for h in ma["hold"]}
    wb = {h[0]: h[2] / 1e6 for h in mb["hold"]}
    common = set(wa) & set(wb)
    secs = set(ma["p"]) | set(mb["p"])
    return (len(common), sum(min(wa[x], wb[x]) for x in common),
            sum(min(ma["p"].get(s, 0.0), mb["p"].get(s, 0.0)) for s in secs))


def write_csv(name, head, rows):
    with open(TAB / (PRE + name), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(head)
        w.writerows(rows)


def data_csv(path, head, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(head)
        w.writerows(rows)


def load():
    """Join the compact bundle (v = 8) and the local copy of the F3 in-sample run of 12-05 into full records for the four groups."""
    raw = json.loads((SRC / "bundle_M.json").read_text())
    assert raw["v"] == 8 and raw["win"] == "IS"
    old = json.loads((SRC / "bundle_W_win.json").read_text())["groups"]["IS"]
    f3, same = old["runs"]["F3w"], raw["m1same"]
    assert same["sha"] == f3["sha"] and same["id"] == f3["bt"] and all(same["same"].values()), "M1 is not the local F3w@IS"
    dates, n = old["dates"], raw["n"]
    assert len(dates) == n and dates[0] == raw["first"] and dates[-1] == raw["last"]
    els = [e.split(" ") for e in raw["els"]]
    runs = {}
    for lab, o in raw["runs"].items():                      # the order is M1, M2, M3, M4; M4 needs M3
        run = dict(id=o["id"], sha=o["sha"], sec=o["sec"], secErrors=o["secErrors"], nav=o["nav"], traded=o["traded"], boot=o["boot"],
                   stats=o["stats"], ml=o.get("ml"))
        if lab == "M1":
            run.update(r=f3["r"], gross=f3["gross"],
                       months=[dict(d=m["d"], sig=m["sig"], left=m["left"], p=m["p"], k=m["k"], hold=[h[:3] for h in m["hold"]], ml=None)
                               for m in f3["months"]])
        else:
            r, g = [x / 1e8 for x in o["r"]], [x / 1e4 for x in o["g"]]
            if "i0" in o:                                   # M4: before the first trading day on which it differs from M3, use M3's
                r, g = runs["M3"]["r"][:o["i0"]] + r, runs["M3"]["gross"][:o["i0"]] + g
            months = []
            for i, m in enumerate(o["ms"]):
                if m["hold"] == 0:                          # M4: a month whose sector shares, slots and holdings all equal M3's
                    q = runs["M3"]["months"][i]
                    assert q["d"] == m["d"] and q["left"] == m["left"]
                    x = dict(d=m["d"], sig=m["sig"], left=m["left"], p=q["p"], k=q["k"], hold=q["hold"])
                else:
                    x = dict(d=m["d"], sig=m["sig"], left=m["left"], p={s: v / 1e6 for s, v in m["p"].items()}, k=m["k"], hold=m["hold"])
                ml = m.get("ml")
                if ml is None:                              # M2 has no model record
                    x["ml"] = None
                    months.append(x)
                    continue
                el = els[ml["e"]]
                k = len(el)
                if o["ml"]["kind"] == "eq":
                    rec = dict(kind="eq", sc=None, w=[1.0 / k] * k)
                elif ml["c"]:
                    rec = dict(kind="en", sc=[ml["s"]] * k, w=[1.0 / k] * k)
                else:
                    rec = dict(kind="en", sc=ml["s"], w=[2.0 * q / (k * (k - 1.0)) for q in ml["q"]])
                rec.update(el=el, fit=ml.get("fit"), const=ml.get("c") or 0, sig=m["sig"])
                x["ml"] = rec
                months.append(x)
            run.update(r=r, gross=g, months=months, i0=o.get("i0"))
        assert len(run["r"]) == n and len(run["gross"]) == n and len(run["months"]) == o["months"] == 60, lab
        runs[lab] = run
    return raw, dict(dates=dates, rf=old["rf"], spy=old["spy"]), runs


def main():
    raw, sh, runs = load()
    dates, rf, spy = sh["dates"], np.array(sh["rf"]), np.array(sh["spy"])
    meta = raw["meta"]
    (DATA / "a5_page_meta.json").write_text(json.dumps(dict(
        t=raw["t"], att=meta["att"], chk=dict(meta["chk"], trial=meta["trial"], fpMonths=raw["fpMonths"], fpDiff=raw["fpDiff"], m1same=raw["m1same"])),
        ensure_ascii=False, indent=1))
    n = len(dates)
    assert dates[0] == "2015-01-02" and dates[-1] == "2019-12-31" and n == 1258
    blocks, summary, checks = {}, {}, {}

    # ---- Table 1: the four groups side by side ----
    stat = {}
    for lab, _, _ in GROUPS:
        run = runs[lab]
        r = np.array(run["r"])
        assert run["secErrors"] == 0
        m = metrics(r, rf)
        st = run["stats"]
        for a, b in ((m["cagr"], st["cagr"]), (m["sharpe"], st["sharpe"]), (m["max_dd"], st["max_dd"])):
            assert abs(a - b) < 2e-6, (lab, a, b)                 # the engine's own statistics are rounded to 6 decimals
        assert abs((1 + m["total"]) * START_CASH - run["nav"]) < 50, (lab, m["total"], run["nav"])
        assert st["rebuild_failures"] == 0 and st["order_failures"] == 0 and st["risk_data_gaps"] == 0, lab
        assert run["boot"]["built"] == "2015-01-02" and run["boot"]["late"] == 0, lab
        m.update(total=run["nav"] / START_CASH - 1, exposure=st["avg_exposure"]["net"], turnover=st["annual_one_way_turnover"],
                 fees=st["fees"], names=st["avg_names_daily"], nav=run["nav"], years=year_returns(dates, r))
        stat[lab] = m
    ms = metrics(spy, rf)
    ms.update(years=year_returns(dates, spy))
    assert all(abs(ms[k] - runs["M1"]["stats"]["spy"][k]) < 2e-6 for k in ("cagr", "sharpe", "max_dd"))
    head = ["Group", "Which sectors, how the money is split", "Period return", "Annual return", "Sharpe", "Max drawdown", "Average stock exposure",
            "Annual turnover", "Fees (USD)", "Fees / starting capital"]
    rows = [[name, what, spct(stat[lab]["total"], 2), pct(stat[lab]["cagr"]), f3(stat[lab]["sharpe"]), pct(stat[lab]["max_dd"], 1),
             pct(stat[lab]["exposure"], 1), "%.2f×" % stat[lab]["turnover"], "{:,.0f}".format(stat[lab]["fees"]),
             pct(stat[lab]["fees"] / START_CASH, 2)] for lab, name, what in GROUPS]
    rows.append(["SPY (reference)", "buy and hold", spct(ms["total"], 2), pct(ms["cagr"]), f3(ms["sharpe"]), pct(ms["max_dd"], 1), "100%", "—", "—", "—"])
    blocks["T1"] = md(head, rows)
    write_csv("summary.csv", ["label", "group", "total_return", "cagr", "sharpe", "max_dd", "vol", "avg_stock_exposure",
                              "annual_one_way_turnover", "fees_usd", "final_nav", "days", "qc_backtest", "payload_sha256"],
              [[lab, name, stat[lab]["total"], stat[lab]["cagr"], stat[lab]["sharpe"], stat[lab]["max_dd"], stat[lab]["vol"],
                stat[lab]["exposure"], stat[lab]["turnover"], stat[lab]["fees"], stat[lab]["nav"], n, runs[lab]["id"], runs[lab]["sha"]]
               for lab, name, _ in GROUPS] + [["SPY", "SPY", ms["total"], ms["cagr"], ms["sharpe"], ms["max_dd"], ms["vol"], 1, "", "", "", n, "", ""]])

    # ---- Table 2: returns by year ----
    years = ["2015", "2016", "2017", "2018", "2019"]
    head = ["Year"] + [name for _, name, _ in GROUPS] + ["SPY", "Group 4 − Group 3", "Group 3 − Group 2", "Group 2 − Group 1"]
    rows = []
    for y in years:
        v = {lab: stat[lab]["years"][y] for lab, _, _ in GROUPS}
        rows.append([y] + [spct(v[lab], 1) for lab, _, _ in GROUPS] + [spct(ms["years"][y], 1), dp(v["M4"] - v["M3"], 1),
                                                                        dp(v["M3"] - v["M2"], 1), dp(v["M2"] - v["M1"], 1)])
    blocks["T2"] = md(head, rows)
    write_csv("yearly.csv", ["year", "M1", "M2", "M3", "M4", "SPY"],
              [[y] + [stat[lab]["years"][y] for lab, _, _ in GROUPS] + [ms["years"][y]] for y in years])
    # average stock exposure by year
    gy = {}
    for lab, _, _ in GROUPS:
        g = np.array(runs[lab]["gross"])
        gy[lab] = {y: float(g[[d[:4] == y for d in dates]].mean()) for y in years}
    blocks["T2b"] = md(["Year"] + [name for _, name, _ in GROUPS], [[y] + [pct(gy[lab][y], 1) for lab, _, _ in GROUPS] for y in years])

    # ---- Table 3: average sector shares (mean of the 60 monthly target sector shares, of the stock book) ----
    sw, sn, sk = {}, {}, {}
    for lab, _, _ in GROUPS:
        ms_ = runs[lab]["months"]
        sw[lab] = {s: sum(m["p"].get(str(s), 0.0) for m in ms_) / len(ms_) for s in ORDER}
        sn[lab] = {s: sum(1 for m in ms_ if str(s) in m["p"]) for s in ORDER}
        sk[lab] = {s: sum(m["k"].get(str(s), 0) for m in ms_) / len(ms_) for s in ORDER}
        assert abs(sum(sw[lab].values()) - 1) < 1e-4, lab
    head = ["Sector"] + [name for _, name, _ in GROUPS] + ["Months held by Groups 3 / 4 (of 60)"]
    rows = [[SECT[s]] + [pct(sw[lab][s], 1) if sn[lab][s] else "not held" for lab, _, _ in GROUPS] + ["%d / %d" % (sn["M3"][s], sn["M4"][s])]
            for s in ORDER]
    blocks["T3"] = md(head, rows)
    blocks["T3k"] = md(["Sector"] + [name for _, name, _ in GROUPS],
                       [[SECT[s]] + ["%.1f" % sk[lab][s] if sn[lab][s] else "—" for lab, _, _ in GROUPS] for s in ORDER])
    write_csv("sector_weights.csv", ["sector_code", "sector", "M1_avg_weight", "M2_avg_weight", "M3_avg_weight", "M4_avg_weight",
                                     "M1_months", "M2_months", "M3_months", "M4_months", "M1_avg_names", "M2_avg_names",
                                     "M3_avg_names", "M4_avg_names"],
              [[s, SECT[s]] + [sw[lab][s] for lab, _, _ in GROUPS] + [sn[lab][s] for lab, _, _ in GROUPS]
               + [sk[lab][s] for lab, _, _ in GROUPS] for s in ORDER])
    # number of sectors held each month (Groups 3 and 4): the rebalance days on which the count of eligible ETFs changes
    steps = []
    for m in runs["M4"]["months"]:
        k = len(m["ml"]["el"])
        if not steps or steps[-1][2] != k:
            steps.append([m["d"], m["d"], k, list(m["ml"]["el"])])
        steps[-1][1] = m["d"]
    assert [len(a["ml"]["el"]) for a in runs["M3"]["months"]] == [len(a["ml"]["el"]) for a in runs["M4"]["months"]]
    blocks["T3n"] = md(["Rebalance days from", "to", "Eligible ETFs (= sectors held)", "Missing"],
                       [[a, b, "%d" % k, ", ".join(sorted(set(ETF) - set(el))) or "—"] for a, b, k, el in steps])
    summary["eligible_steps"] = [[a, b, k] for a, b, k, _ in steps]

    # ---- Checks: is the batch on one set of data; self-check of the monthly records; M4 against M3 ----
    assert raw["fpMonths"] == 60
    checks["fingerprint_months_different"] = raw["fpDiff"]         # the monthly list fingerprints of the four groups were compared on the page
    for lab in ("M3", "M4"):
        bad, dropped = month_checks(runs[lab])
        checks["month_checks_" + lab] = dict(bad=len(bad), first=bad[:5], dropped=dropped)
    m3, m4 = runs["M3"]["months"], runs["M4"]["months"]
    const = [int(m["ml"]["const"]) for m in m4]
    first_free = const.index(0) if 0 in const else 60
    same_book = [json.dumps(a["hold"]) == json.dumps(b["hold"]) for a, b in zip(m3, m4)]
    checks["m4_vs_m3"] = dict(
        constant_months=sum(const), first_nonconstant=m4[first_free]["d"] if first_free < 60 else None,
        books_identical_before_first_nonconstant=all(same_book[:first_free]),
        constant_months_same_shares_and_slots=all(a["p"] == b["p"] and a["k"] == b["k"] for a, b, c in zip(m3, m4, const) if c),
        months_with_identical_books=sum(same_book),
        daily_returns_identical_before=bool(np.array_equal(
            np.array(runs["M3"]["r"])[[d < m4[first_free]["d"] for d in dates]],
            np.array(runs["M4"]["r"])[[d < m4[first_free]["d"] for d in dates]])) if first_free < 60 else True)

    # ---- Table 4: the model of Group 4 ----
    ml = runs["M4"]["ml"]
    assert ml["kind"] == "en" and ml["err"] is None and len(ml["models"]) == 20
    ic = {row[0]: row for row in ml["ic"]}
    by_year = {y: dict(months=0, const=0, ic=[]) for y in years}
    mrows = []
    for i, m in enumerate(m4):
        y = m["d"][:4]
        r_ = m["ml"]
        by_year[y]["months"] += 1
        by_year[y]["const"] += int(r_["const"])
        v = ic.get(m["d"], [None, None, 0, None])
        if v[3] is not None:
            by_year[y]["ic"].append(v[3])
        top = low = ""
        if not r_["const"]:
            order = sorted(zip(r_["sc"], r_["el"]))
            low, top = order[0][1], order[-1][1]
        c, w, sx = overlap(m3[i], m)
        mrows.append([m["d"], r_["sig"], r_["fit"], len(r_["el"]), int(r_["const"]), "" if v[3] is None else v[3], v[2], top, low,
                      len(m["p"]), c, round(w, 6), round(sx, 6), int(same_book[i])])
    write_csv("monthly_M4.csv", ["rebalance_date", "signal_date", "model_fit_date", "eligible_etfs", "constant_prediction", "rank_ic",
                                 "labels_matured", "highest_score_etf", "lowest_score_etf", "sectors_held", "names_shared_with_M3",
                                 "weight_overlap_with_M3", "sector_weight_overlap_with_M3", "book_identical_to_M3"], mrows)
    head = ["Year", "Rebalance months", "Months with the same prediction for every sector", "Teammate's published table (same / months)",
            "Months with a defined rank IC", "Mean IC", "Months with IC > 0"]
    rows, all_ic = [], []
    for y in years:
        b = by_year[y]
        all_ic += b["ic"]
        rows.append([y, b["months"], b["const"], "%d / %d" % MATE_CONST[int(y)], len(b["ic"]),
                     "—" if not b["ic"] else "%+.3f" % np.mean(b["ic"]), "—" if not b["ic"] else sum(1 for x in b["ic"] if x > 0)])
    rows.append(["Total", 60, sum(const), "35 / 59", len(all_ic), "—" if not all_ic else "%+.3f" % np.mean(all_ic),
                 sum(1 for x in all_ic if x > 0)])
    blocks["T4"] = md(head, rows)
    summary["ic"] = dict(months=len(all_ic), mean=float(np.mean(all_ic)) if all_ic else None, positive=sum(1 for x in all_ic if x > 0),
                         median=float(np.median(all_ic)) if all_ic else None, constant_months=sum(const),
                         by_year={y: dict(months=by_year[y]["months"], const=by_year[y]["const"], ic_n=len(by_year[y]["ic"]),
                                          ic_mean=float(np.mean(by_year[y]["ic"])) if by_year[y]["ic"] else None) for y in years})
    checks["constant_by_year_vs_teammate"] = {y: [by_year[y]["const"], by_year[y]["months"], list(MATE_CONST[int(y)])] for y in years}
    # the 20 fits
    head = ["Fit date", "Chosen alpha", "Validation error of the three alphas (×10⁻⁴)", "Validation years", "Training rows (months)",
            "Training sample up to", "All coefficients zero", "Non-zero coefficients"]
    rows, frows = [], []
    for x in ml["models"]:
        nz = [(f, c) for f, c in zip(FEATURES, x["coef"]) if c != 0]
        assert x["all_zero"] == (not nz)
        rows.append([x["asof"], "%g" % x["alpha"], " / ".join("%.4f" % (x["cv_mse"][k] * 1e4) for k in ("0.0001", "0.001", "0.01")),
                     x["folds"], "%d (%d)" % (x["train_rows"], x["train_dates"]), x["train_last"], "yes" if x["all_zero"] else "no",
                     "—" if not nz else "; ".join("%s %+.5f" % (f, c) for f, c in nz)])
        frows.append([x["asof"], x["alpha"]] + [x["cv_mse"][k] for k in ("0.0001", "0.001", "0.01")]
                     + [x["folds"], x["validation_rows"], x["train_rows"], x["train_dates"], x["train_first"], x["train_last"], x["label_end"],
                        int(x["all_zero"]), x["intercept"]] + x["coef"] + [x["iterations"], x["rows_sha"]])
        assert x["label_end"] < x["asof"] and x["train_first"] == "2010-01-29"
    blocks["T5"] = md(head, rows)
    write_csv("model_fits.csv", ["fit_date", "alpha", "cv_mse_alpha_0.0001", "cv_mse_alpha_0.001", "cv_mse_alpha_0.01", "cv_years",
                                 "validation_rows", "train_rows", "train_months", "train_first", "train_last", "label_end", "all_zero",
                                 "intercept"] + ["coef_" + f for f in FEATURES] + ["iterations", "training_rows_sha256_16"], frows)
    alphas = {}
    for x in ml["models"]:
        alphas[x["alpha"]] = alphas.get(x["alpha"], 0) + 1
    summary["fits"] = dict(n=20, alpha_counts={str(k): v for k, v in sorted(alphas.items())},
                           all_zero=sum(1 for x in ml["models"] if x["all_zero"]),
                           zero_fit_dates=[x["asof"] for x in ml["models"] if x["all_zero"]],
                           libraries=ml["models"][0]["libraries"])
    # the average weight the model gives each sector, next to equal weight (months with a non-constant prediction only)
    free = [m for m in m4 if not m["ml"]["const"]]
    if free:
        rows = []
        for t in sorted(ETF, key=lambda x: ORDER.index(ETF[x])):
            got = [(m["ml"]["w"][m["ml"]["el"].index(t)], 1.0 / len(m["ml"]["el"]), max(m["ml"]["w"]))
                   for m in free if t in m["ml"]["el"]]
            if got:
                rows.append([SECT[ETF[t]], t, len(got), pct(np.mean([g[0] for g in got]), 1), pct(np.mean([g[1] for g in got]), 1),
                             sum(1 for g in got if g[0] == g[2]), sum(1 for g in got if g[0] == 0.0)])
        blocks["T5w"] = md(["Sector", "ETF", "Months eligible", "Average model weight", "Equal weight would be", "Months ranked first",
                            "Months ranked last (weight 0)"], rows)
    else:
        blocks["T5w"] = "(No month with a non-constant prediction.)"

    # ---- Table 6: overlap of the holdings of Group 4 and Group 3 ----
    def ov_rows(pick):
        got = [overlap(a, b) for a, b, c in zip(m3, m4, const) if pick(c)]
        if not got:
            return None
        return [len(got), "%.1f" % np.mean([g[0] for g in got]), min(g[0] for g in got), pct(np.mean([g[1] for g in got]), 1),
                pct(min(g[1] for g in got), 1), pct(np.mean([g[2] for g in got]), 1),
                sum(1 for a, b, c in zip(same_book, same_book, const) if pick(c) and a)]
    head = ["Months", "Count", "Names in common (of 15, mean)", "Fewest", "Weight overlap (mean)", "Lowest", "Sector-weight overlap (mean)",
            "Months with identical holdings"]
    rows = []
    for name, pick in (("Months with the same prediction for every sector", lambda c: c == 1), ("Other months", lambda c: c == 0),
                       ("All 60 months", lambda c: True)):
        v = ov_rows(pick)
        rows.append([name] + (v if v else ["0"] + ["—"] * 6))
    blocks["T6"] = md(head, rows)
    # the four groups pair by pair (means)
    labs = [g[0] for g in GROUPS]
    pair = {}
    for i, a in enumerate(labs):
        for b in labs[i + 1:]:
            got = [overlap(x, y) for x, y in zip(runs[a]["months"], runs[b]["months"])]
            pair[a + "-" + b] = [float(np.mean([g[k] for g in got])) for k in range(3)]
    blocks["T6p"] = md(["Pair", "Names in common (mean)", "Weight overlap (mean)", "Sector-weight overlap (mean)"],
                       [["Group %s and Group %s" % (k[1], k[4]), "%.1f" % v[0], pct(v[1], 1), pct(v[2], 1)] for k, v in pair.items()])
    write_csv("overlap_pairs.csv", ["pair", "avg_names_shared", "avg_weight_overlap", "avg_sector_weight_overlap"],
              [[k] + v for k, v in pair.items()])
    summary["overlap_pairs"] = pair
    # correlation of daily returns
    cor = np.corrcoef(np.array([runs[lab]["r"] for lab in labs] + [list(spy)]))
    blocks["T6c"] = md(["Correlation of daily returns"] + [g[1] for g in GROUPS] + ["SPY"],
                       [[nm] + ["%.3f" % cor[i][j] for j in range(5)] for i, nm in enumerate([g[1] for g in GROUPS] + ["SPY"])])

    # ---- list of backtests ----
    blocks["RUNS"] = md(["Group", "Label", "Sector option", "QC backtest", "Payload hash (first 12)", "Final value (USD)"],
                        [[name, "`%s`" % lab, "`%s`" % runs[lab]["sec"], "`%s`" % runs[lab]["id"][:8], "`%s`" % runs[lab]["sha"][:12],
                          "{:,.2f}".format(runs[lab]["nav"])] for lab, name, _ in GROUPS])

    # ---- data files (the SPY and BIL daily return columns of the working files are not written here) ----
    data_csv(DATA / "daily_M_IS.csv", ["date"] + ["r_" + l for l in labs] + ["stock_exposure_" + l for l in labs],
             [[d] + ["%.8f" % runs[l]["r"][i] for l in labs] + ["%.4f" % runs[l]["gross"][i] for l in labs]
              for i, d in enumerate(dates)])
    hrows = []
    for lab in labs:
        for m in runs[lab]["months"]:
            for h in m["hold"]:
                hrows.append([lab, m["d"], m["sig"], h[0], h[1], SECT[h[1]], "%.6f" % (h[2] / 1e6), "%.6f" % m["p"][str(h[1])],
                              m["k"][str(h[1])]])
    data_csv(DATA / "holdings_M_IS.csv", ["label", "rebalance_date", "signal_date", "ticker", "sector_code", "sector",
                                         "target_weight_of_stock_part", "sector_share", "sector_slots"], hrows)
    with open(DATA / "ml_M4_monthly.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["rebalance_date", "signal_date", "model_fit_date", "etf", "sector_code", "sector", "predicted_excess_return_21d",
                    "sector_weight", "constant_prediction"])
        for m in m4:
            r_ = m["ml"]
            for t_, s, x in zip(r_["el"], r_["sc"], r_["w"]):
                w.writerow([m["d"], r_["sig"], r_["fit"], t_, ETF[t_], SECT[ETF[t_]], repr(s), "%.10f" % x, int(r_["const"])])

    summary.update(stats={lab: {k: v for k, v in stat[lab].items()} for lab in labs}, spy=ms, checks=checks,
                   runs={lab: dict(id=runs[lab]["id"], sha=runs[lab]["sha"], sec=runs[lab]["sec"]) for lab in labs},
                   sector_weights={lab: {str(s): sw[lab][s] for s in ORDER} for lab in labs}, bundle_time=raw["t"],
                   m4_first_day_different=dates[runs["M4"]["i0"]] if runs["M4"]["i0"] < n else None)
    (TAB / (PRE + "summary.json")).write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    (TAB / (PRE + "blocks.json")).write_text(json.dumps(blocks, ensure_ascii=False, indent=1))
    titles = [("T1", "Table 1. The four groups side by side (2015-01-02 to 2019-12-31, each run on its own from cash)"), ("T2", "Table 2. Returns by year"),
              ("T2b", "Table 2b. Average stock exposure by year"),
              ("T3", "Table 3. Average sector shares (mean of the 60 monthly target sector shares, of the stock book)"),
              ("T3k", "Table 3b. Average number of names per sector"),
              ("T3n", "Table 3c. Sectors held each month by Groups 3 and 4"),
              ("T4", "Table 4. Group 4: months with the same prediction for every sector, and rank IC"), ("T5", "Table 5. The 20 fits"),
              ("T5w", "Table 5b. Weights the model gives the sectors (months with a non-constant prediction only)"),
              ("T6", "Table 6. Overlap of the holdings of Group 4 and Group 3"),
              ("T6p", "Table 6b. The four groups pair by pair"), ("T6c", "Table 6c. Correlation of daily returns"), ("RUNS", "List of backtests")]
    (TAB / (PRE + "tables.md")).write_text("\n\n".join("**%s**\n\n%s" % (t, blocks[k]) for k, t in titles) + "\n", encoding="utf-8")
    print(json.dumps(checks, ensure_ascii=False, indent=1))
    print(blocks["T1"])
    print(blocks["T2"])


if __name__ == "__main__":
    main()
