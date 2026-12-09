"""Round 10 (Round 9 stage C, addendum to protocol amendment 5): the sentences under the tables of the added part of the
report and its "to know before reading the numbers", computed from the summary and written to report_m2_notes.json.

Every sentence only states numbers (which months, how many times, the same or not), not whether they are good or bad. Every
number used in a sentence is read from tables/r9c_ml2_summary.json and data/a5b_page_meta.json, and an assert pins the
condition under which the sentence holds; if the data change and the condition fails, this script stops instead of quietly
writing a sentence that is no longer true.
Usage: python analyze_m2.py && python report_m2_notes.py && python report_m.py
"""
import csv
import json
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TAB, DATA = ROOT / "tables", ROOT / "data"
LABS = ["M1", "M2", "M3", "M4"]
SECT = {"XLRE": "Real Estate", "XLC": "Communication Services"}


def et(iso):
    """The submission time recorded on the page (UTC) as US Eastern time (UTC-5 in December)."""
    return datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S") - timedelta(hours=5)


def main():
    s = json.loads((TAB / "r9c_ml2_summary.json").read_text())
    meta = json.loads((DATA / "a5b_page_meta.json").read_text())
    st, seg, yr, ck = s["stats"], s["segments"], s["years"], s["checks"]
    n = {}

    # 10.2 eligible ETFs
    t10 = s["eligible"]["T10"]
    d0, sig0 = ck["first_rebalance"]["T10"]
    assert t10[0]["first"] == d0 == "2010-01-04" and t10[0]["etfs"] == 9 and not any(e for w in ("T10", "covid", "lday") for lab in LABS for e in st["%s|%s" % (w, lab)]["events"] if e["t"] == "no_sector")
    parts = ["In the ten-year backtest the 9 older ETFs are all eligible from the first rebalance (%s, signal day %s), and there is no month in which none is eligible" % (d0, sig0)]
    prev = t10[0]["list"]
    for e in t10[1:]:
        new = [t for t in e["list"] if t not in prev]
        parts.append("from the %s rebalance there are %d (adding %s, %s)" % (e["first"][:7], e["etfs"], ", ".join(new), ", ".join(SECT[t] for t in new)))
        prev = e["list"]
    assert all(len(s["eligible"][w]) == 1 and s["eligible"][w][0]["etfs"] == 11 for w in ("covid", "lday"))
    n["n_t11"] = "; ".join(parts) + ". In the two stress windows all 11 are eligible in every month, and Groups 3 and 4 hold 11 sectors."

    # 11.1
    n["n_t7"] = ""
    c5 = sum(s["constant"][str(y)][0] for y in range(2015, 2020))
    assert all(s["constant"][str(y)][0] == 0 for y in range(2010, 2015))
    cb = ck["const_months_books_T10"]
    cb_same = sum(v["identical"] for v in cb.values())
    assert sum(v["months"] for v in cb.values()) == c5 and ck["const_months_same_as_M3_T10"] == dict(months=c5, same=True)
    assert all(v["min_common"] >= 14 for v in cb.values()) and cb["2016"]["identical"] == 12
    n["n_t7d"] = ("\"Group 4 − Group 3\" in 2010–2014 is momentum rank minus equal weight; in 2015–2019 it is Elastic Net minus equal weight, and in %d of those months the model gives every sector the same prediction, "
                  "so in those months the sector shares and slots of the two groups are the same (the holdings are not always identical, see 13.5). \"Group 3 − Group 2\" differs in two things at once: equal weight against share of dollar volume, "
                  "and the set of sectors (in 2010–2014 Group 3 holds 9 sectors and Group 2 holds 11)." % c5)

    # 11.2
    pos = {h: sum(1 for y in ys if yr["M4"][str(y)] - yr["M3"][str(y)] > 0) for h, ys in (("a", range(2010, 2015)), ("b", range(2015, 2020)))}
    with open(DATA / "daily_M_T10.csv", newline="", encoding="utf-8") as fh:
        daily = list(csv.DictReader(fh))
    d15, d19 = [next((x["date"], float(x["r_M4"]) - float(x["r_M3"])) for x in daily if x["date"][:4] == y) for y in ("2015", "2019")]
    assert d15[0] == "2015-01-02" and d19[0] == "2019-01-02"
    zero = [y for y in range(2015, 2020) if round((yr["M4"][str(y)] - yr["M3"][str(y)]) * 100, 1) == 0]
    neg = {h: sum(1 for y in ys if round((yr["M4"][str(y)] - yr["M3"][str(y)]) * 100, 1) < 0) for h, ys in (("a", range(2010, 2015)), ("b", range(2015, 2020)))}
    pos = {h: sum(1 for y in ys if round((yr["M4"][str(y)] - yr["M3"][str(y)]) * 100, 1) > 0) for h, ys in (("a", range(2010, 2015)), ("b", range(2015, 2020)))}
    assert pos["a"] + neg["a"] == 5 and pos["b"] + neg["b"] + len(zero) == 5
    n["n_t8"] = ("Group 4 minus Group 3: in the five years 2010–2014 (momentum rank) it is positive in %d and negative in %d; in the five years 2015–2019 (Elastic Net) it is positive in %d and negative in %d%s. "
                 "In 2015, 2016 and 2019 the model gives the same prediction for every sector in every month, and the target sector shares and slots of the two groups are the same; the differences in these three years come from the stock side "
                 "(the months in which 1 of the 15 names differs, see 13.5) and from the first trading day of the year (the rebalance orders fill only at that day's close, and until the close the holdings are still last month's: "
                 "on %s Group 4 minus Group 3 is %+.2f percentage points, on %s %+.2f percentage points)." % (
                     pos["a"], neg["a"], pos["b"], neg["b"], ", and flat in %s" % " and ".join(str(y) for y in zero) if zero else "",
                     d15[0], d15[1] * 100, d19[0], d19[1] * 100))
    assert all(s["constant"][str(y)] == [12, 12] for y in (2015, 2016, 2019)) and all(s["constant"][str(y)][0] == 0 for y in (2017, 2018))

    # 11.3
    c4, c3 = s["cmpIS"]["M4"], s["cmpIS"]["M3"]
    assert c4["months"] == [60, 60] and c3["months"] == [60, 60] and c4["dDiff"] == 0 and c3["dDiff"] == 0
    same_model = c4["fitsSame"] and c4["scDiff"] == 0 and c4["pDiff"] == 0 and c3["pDiff"] == 0 and c4["elDiff"] == 0
    if same_model:
        txt = "On the model side the two ways of running do not differ: the training samples, alpha and coefficients of the 20 fits are the same, and the predictions and sector shares of the 60 months are the same month by month. "
    else:
        txt = ("On the model side: of the 20 fits, the training samples are the same in %d and alpha and coefficients in %d; of the 60 months, the predictions differ in %d, the sector shares of Group 4 in %d and "
               "the sector shares of Group 3 in %d. " % (c4["fitRowsSame"], c4["fitCoefSame"], c4["scDiff"], c4["pDiff"], c3["pDiff"]))
    bd = ck["books_T10_vs_standalone_2015_2019"]

    def span(rows):
        if not rows:
            return "none"
        a, b = rows[0][0][:7], rows[-1][0][:7]
        return "%d month%s (%s)" % (len(rows), "" if len(rows) == 1 else "s", a if a == b else "%s to %s" % (a, b))
    assert all(bd[lab][-1][0] < "2016-07-01" for lab in LABS if bd[lab]) and all(bd[lab][-1][0] < "2016-01-01" for lab in ("M3", "M4"))
    n["n_t9"] = txt + ("The difference is on the stock side: months, of the 60, in which the target holdings of the two ways of running differ: Group 1 %s, Group 2 %s, Group 3 %s, Group 4 %s; "
                       "after that the monthly target holdings of each group are the same in both, and the difference in portfolio value is what these months left behind." % tuple(span(bd[lab]) for lab in LABS))
    n["fits_same"] = "use the same training samples, with alpha and coefficients the same fit by fit" if c4["fitsSame"] else "were checked fit by fit (see Section 14, item 5)"

    # Section 12
    parts = []
    for w, name in (("covid", "Covid"), ("lday", "Liberation Day")):
        a, b = st[w + "|M4"], st[w + "|M3"]
        cm = ck["const_months_same_as_M3_" + w]
        if cm["months"] == a["months"] and a["nav"] == b["nav"]:
            parts.append(name)
    if len(parts) == 2:
        n["n_t10"] = ("In the two windows the figures of Group 4 and Group 3 are identical item by item: the 6 fits these two windows use have all-zero coefficients (see 13.3), the model gives every sector the same prediction in every month, "
                      "the sector weights are equal weights, and the holdings and daily returns of the two groups are exactly the same.")
    else:
        n["n_t10"] = "Windows in which the figures of Group 4 and Group 3 are identical item by item: %s." % (", ".join(parts) or "none")
    late = [w for w in ("covid", "lday") if st[w + "|M1"]["boot"]["late"]]
    if late:
        assert late == ["covid"] and all(st["covid|" + lab]["boot"]["built"] == "2020-02-04" for lab in LABS)
        n["n_t10"] += (" In the Covid window all four groups build their positions on 2020-02-04: on 02-03 the platform had not yet served the constituent list, and the engine builds on the first trading day that has a list, with the same month-end signal, "
                       "as in the F3 report for this window.")

    # 13.1
    a5 = json.loads((TAB / "r9c_ml_summary.json").read_text())["checks"]["constant_by_year_vs_teammate"]
    same_years = all(s["constant"][str(y)] == a5[str(y)][:2] for y in range(2015, 2020))
    n["n_t12"] = ("In the ten-year backtest the months of 2015–2019 with the same score for every sector number %d, %s. The two stress windows have %d rebalance months in all, and in every one the scores are all the same." % (
        c5, "the same year by year as in the standalone run above" if same_years else "not the same year by year as in the standalone run above (see the table)",
        s["constant"]["covid"][1] + s["constant"]["lday"][1]))
    assert s["constant"]["covid"][0] == s["constant"]["covid"][1] and s["constant"]["lday"][0] == s["constant"]["lday"][1]

    # 13.2
    icm = s["ic"]["2010–2014 (momentum rank)"]
    ice = s["ic"]["2015–2019 (Elastic Net, continuous run)"]
    assert s["ic"]["Covid stress (Elastic Net)"]["months"] == 0 and s["ic"]["Liberation Day stress (Elastic Net)"]["months"] == 0
    assert ck["ic_2015_2019_same_as_standalone"]
    n["n_t13"] = ("Of the 60 months of the momentum rank, the IC is defined in %d, with mean %+.3f and %d months above zero. For Elastic Net in the continuous run it is defined in %d months, with mean %+.3f and %d months above zero; "
                  "the scores of these 60 months are the same as in the standalone run, so the monthly IC is the same too, and the last two rows of the table are the same set of figures. "
                  "In the two stress windows the scores are all the same in every month, and no month has an IC that can be computed." % (icm["months"], icm["mean"], icm["positive"], ice["months"], ice["mean"], ice["positive"]))

    # 13.3
    fits = s["fits"]["covid"] + s["fits"]["lday"]
    assert len(fits) == 6 and all(f["all_zero"] and f["alpha"] == 0.01 for f in fits)
    n["n_t14"] = ("All 6 fits choose 0.01, the largest of the three alphas, and all seven coefficients are shrunk to zero. Validation years: %d in the Covid window (2013–2019) and %d in the Liberation Day window (2013–2024)." % (
        s["fits"]["covid"][0]["folds"], s["fits"]["lday"][0]["folds"]))

    # 13.4, 13.5
    n["n_t15"] = ("In 2010–2014 Groups 3 and 4 hold 9 sectors, without Real Estate and Communication Services (XLRE was listed only in 2015 and XLC only in 2018); Group 2 holds all eleven sectors from start to end. "
                  "In 2015–2019 Groups 3 and 4 hold Real Estate from %s and Communication Services from %s, so the monthly averages in these two rows are low. In the stress windows the columns of Groups 3 and 4 are the same." % (
                      t10[1]["first"][:7], t10[2]["first"][:7]))
    assert [e["etfs"] for e in t10] == [9, 10, 11] and "XLRE" in t10[1]["list"] and "XLC" not in t10[1]["list"]
    ov = s["overlap"]
    assert ov["Covid"]["identical"] == ov["Covid"]["months"] and ov["Liberation Day"]["identical"] == ov["Liberation Day"]["months"]
    a5m = ck["a5_standalone_m4_vs_m3"]
    assert ov["2015–2019"]["identical"] == cb_same and a5m["constant_months"] == c5
    n["n_t16"] = ("In the two stress windows the target holdings of the two groups are identical in every month. Months with identical holdings in the ten-year backtest: %d in 2010–2014 and %d in 2015–2019. "
                  "In the %d months of 2015–2019 in which the model gives the same prediction for every sector, the sector shares and slots of the two groups are the same, but the holdings are identical in only %d of them (%d in 2015, %d in 2016, %d in 2019); "
                  "in the other %d months 1 of the 15 names differs: when the engine selects stocks, \"names held last month are kept first\", and the two groups enter these months with different holdings "
                  "(at the end of 2014 one group holds the book of equal weight and the other the book of the momentum rank; at the end of 2018 one holds equal weight and the other the model's rank), so 1 of the names each keeps is different. "
                  "In the standalone run above, of these %d months the holdings are identical in %d." % (
                      ov["2010–2014"]["identical"], ov["2015–2019"]["identical"], c5, cb_same, cb["2015"]["identical"], cb["2016"]["identical"],
                      cb["2019"]["identical"], c5 - cb_same, c5, a5m["months_with_identical_books"]))

    # to know before reading the numbers
    old = s["old"]
    m1 = {w: all(old[w]["M1"]["same"].values()) for w in ("T10", "covid", "lday")}
    m2 = old["T10"]["M2"]
    facts = [
        "**In 2010–2014 Group 4 is not machine learning.** In those five years the model cannot be fitted yet, and the sector weights come from a momentum rank (the rank of the 126-trading-day return minus SPY's). The difference between Group 4 and Group 3 in these five years is the difference between a momentum rank and equal weight. "
        "The way the momentum score is computed is the reading taken here of the \"126-trading-day momentum\" in our teammate's protocol; his branch has no code that computes this score.",
        "**There are two sets of figures for 2015–2019.** Those of Section 11 are the last five years cut out of the ten-year continuous backtest, starting from the holdings of the first five years; those of Section 2 start on their own from cash. The rules are the same in both, the figures differ because the starting points differ, and 11.3 sets them side by side.",
        "**The two stress windows are half a year each, run on their own from cash, and are reference only.** The 6 fits of the model in these two windows have all-zero coefficients, so Group 4 is Group 3; the two identical rows in the tables are not a typo.",
        "**What the sector ETFs cover has changed over time.** Before September 2016 real-estate stocks were counted in the financial ETF (XLF), and before September 2018 communication-services stocks were split between the technology ETF (XLK) and the consumer-discretionary ETF (XLY). "
        "The rule here is \"a sector is held only if it has its own ETF and that ETF is eligible\", so Groups 3 and 4 buy no stocks of these two sectors before the real-estate ETF and the communication-services ETF are eligible; the model and the momentum score also look at the ETFs as they were defined at the time.",
        "**The sector label of a stock is the platform's label of today**, applied back to 2010 (the same as in F3 and in all earlier sector versions).",
        "**This batch uses the platform data of 12-08.** " + (
            "In all three windows Group 1 is identical item by item to the 12-05 backtest of the same rules (daily returns, stock exposure, monthly records)" if all(m1.values()) else
            "Group 1 against the 12-05 backtests of the same rules: " + ", ".join("`%s` %s" % (w, "identical item by item" if v else "not fully identical") for w, v in m1.items()))
        + ("; the ten-year backtest of Group 2 is also identical item by item to the one of 12-05." if all(m2["same"].values()) else
           "; the daily returns of the ten-year backtest of Group 2 differ from the one of 12-05 on %d days (of %d)." % (m2["rDifferent"], m2["days"][0])),
    ]
    att = [a for a in meta["att"] if a["win"] != "ck"]
    t = sorted(et(a["submitted"]) for a in meta["att"])
    assert len(att) == 12 and len(meta["att"]) == 14 and all(str(a["status"]).startswith("Completed") for a in meta["att"])
    n.update(FACTS2=facts, run_date2=t[0].strftime("%Y-%m-%d"), run_time2="%s to %s" % (t[0].strftime("%H:%M"), t[-1].strftime("%H:%M")))
    (HERE / "report_m2_notes.json").write_text(json.dumps(n, ensure_ascii=False, indent=1), encoding="utf-8")
    print("notes:", ", ".join(k for k in n))


if __name__ == "__main__":
    main()
