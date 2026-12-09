"""Round 10 (Round 9 stage C, protocol amendment 5): the sentences of the report that carry numbers, computed from the data
brought back and written to report_m_notes.json (read by report_m.py).

Numbers only: every sentence says "which item is how much", not whether it is good or bad.
Usage: python analyze_m.py && python report_m_notes.py && python report_m.py
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

import analyze_m as A

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ET = timezone(timedelta(hours=-5))                          # US Eastern standard time in December


def pct(x, n=2):
    return "%.*f%%" % (n, x * 100)


def sp(x, n=2):
    return "%+.*f%%" % (n, x * 100)


def et(s):
    return datetime.strptime(s[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).astimezone(ET)


def main():
    raw, sh, runs = A.load()
    dates, rf = sh["dates"], np.array(sh["rf"])
    s = json.loads((ROOT / "tables" / "r9c_ml_summary.json").read_text())
    meta = json.loads((ROOT / "data" / "a5_page_meta.json").read_text())
    st = {lab: runs[lab]["stats"] for lab in runs}
    m3, m4 = runs["M3"]["months"], runs["M4"]["months"]
    att = {(a["label"], a["win"]): a for a in meta["att"]}
    times = [et(att[(lab, "IS")]["created"]) for lab in ("M1", "M2", "M3", "M4")]
    trial = [et(att[(lab, "ckm")]["created"]) for lab in ("M3ck", "M4ck")]
    secs = [att[(lab, "IS")]["seconds"] for lab in ("M1", "M2", "M3", "M4")]

    def sub(lab, lo, hi):
        idx = [i for i, d in enumerate(dates) if lo <= d < hi]
        return A.metrics(np.array(runs[lab]["r"])[idx], rf[idx])

    notes = {"run_date": times[0].strftime("%Y-%m-%d"), "run_time": "%s to %s" % (times[0].strftime("%H:%M"), times[-1].strftime("%H:%M"))}

    notes["t1_note"] = ("Annual turnover is %.2f× for Group 4 and %.2f× for Group 3; the one-way turnover of the monthly target holdings averages %s against %s; fees are USD %s against USD %s, a difference of USD %s (%s of the starting capital)." % (
        st["M4"]["annual_one_way_turnover"], st["M3"]["annual_one_way_turnover"], pct(st["M4"]["avg_target_turnover"], 1),
        pct(st["M3"]["avg_target_turnover"], 1), "{:,.0f}".format(st["M4"]["fees"]), "{:,.0f}".format(st["M3"]["fees"]),
        "{:,.0f}".format(st["M4"]["fees"] - st["M3"]["fees"]), pct((st["M4"]["fees"] - st["M3"]["fees"]) / 1e7, 2)))

    i0 = runs["M4"]["i0"]
    seg = {name: {lab: sub(lab, lo, hi) for lab in ("M3", "M4")} for name, lo, hi in (("a", "2015", "2017"), ("b", "2017", "2019"), ("c", "2019", "2020"))}
    assert abs(seg["a"]["M3"]["total"] - seg["a"]["M4"]["total"]) < 1e-12
    y19 = [(a, b) for a, b in zip(m3, m4) if a["d"][:4] == "2019"]
    diff = sorted({(tuple(sorted({h[0] for h in a["hold"]} - {h[0] for h in b["hold"]})), tuple(sorted({h[0] for h in b["hold"]} - {h[0] for h in a["hold"]})))
                   for a, b in y19})
    same19 = [a["d"] for a, b in y19 if json.dumps(a["hold"]) == json.dumps(b["hold"])]
    assert diff == [((), ()), (("CCI",), ("SPG",))] and same19 == ["2019-12-02"], (diff, same19)
    dec18 = [h[0] for h in [m for m in m4 if m["d"] == "2018-12-03"][0]["hold"] if h[1] == 104]
    jan19 = [[h[0] for h in [m for m in mm if m["d"] == "2019-01-02"][0]["hold"] if h[1] == 104] for mm in (m3, m4)]
    assert dec18 == ["AMT"] and jan19 == [["AMT", "CCI"], ["AMT", "SPG"]], (dec18, jan19)
    notes["t2_note"] = (
        "In 2015 and 2016 Group 4 and Group 3 are the same day by day (the model gives the same prediction for every sector in every month); the first trading day on which the two groups differ is %s. Period returns in three stretches (Group 3 / Group 4): "
        "2015–2016 %s / %s; 2017–2018 %s / %s; 2019 %s / %s. "
        "In 2019 the model again gives the same prediction for every sector in every month, and the sector shares and slots of the two groups are the same in every month, but from January to November the holdings differ by one real-estate stock (CCI in Group 3, SPG in Group 4, each 3%% to 5%% of the stock book); in December the holdings are identical. "
        "Where that one stock comes from: in December 2018 Group 4 had only 1 slot in real estate and kept AMT only; in January 2019 it was back to 2 slots and the new name selected on the composite score was SPG; Group 3 had held CCI all along and kept it under F3's retention rule (a name held last month stays if it ranks within 2 × the slots)." % (
            dates[i0], sp(seg["a"]["M3"]["total"]), sp(seg["a"]["M4"]["total"]), sp(seg["b"]["M3"]["total"]), sp(seg["b"]["M4"]["total"]),
            sp(seg["c"]["M3"]["total"]), sp(seg["c"]["M4"]["total"])))

    gmax = {lab: max(runs[lab]["gross"]) for lab in runs}
    notes["t2b_note"] = ("The 100.1%% in the table is not a typo: the share counts of the orders are computed at 10:00 from the previous close, and after the fills at the close the value of the stocks can be slightly above the portfolio value. All four groups have such days; the highest single day is between %s and %s." % (
        pct(min(gmax.values()), 1), pct(max(gmax.values()), 1)))

    free = [m for m in m4 if not m["ml"]["const"]]
    assert len(free) == 24 and {len(m["ml"]["el"]) for m in free} == {10} and {len(m["p"]) for m in free} == {9}
    assert all(len(set(m["ml"]["sc"])) == 10 for m in free)
    mx = {lab: [max(h[2] for h in m["hold"]) / 1e6 for m in runs[lab]["months"]] for lab in runs}
    notes["t3_note"] = ("The two numbers in the last column are Group 3 / Group 4. The months Group 4 is short of are those in which the sector's prediction ranks last and its weight is 0. "
                        "In the %d months with a non-constant prediction (%s to %s) 10 sectors are eligible in every month: the first in rank gets 20.0%%, each rank below gets 2.2 percentage points less and the last gets 0, so 9 sectors are actually held each month. "
                        "Largest share of the stock book held in one stock in any month: Group 1 %s, Group 2 %s, Group 3 %s, Group 4 %s." % (
                            len(free), free[0]["d"], free[-1]["d"], pct(max(mx["M1"]), 1), pct(max(mx["M2"]), 1), pct(max(mx["M3"]), 1), pct(max(mx["M4"]), 1)))

    models = runs["M4"]["ml"]["models"]
    zero = [x for x in models if x["all_zero"]]
    nz = [x for x in models if not x["all_zero"]]
    assert all(x["alpha"] == 0.01 for x in zero) and all(x["alpha"] == 0.001 for x in nz)
    feats = A.FEATURES
    signs = {f: sorted({(c > 0) - (c < 0) for c in (x["coef"][i] for x in nz) if c != 0}) for i, f in enumerate(feats)}
    used = {f: sum(1 for x in nz if x["coef"][i] != 0) for i, f in enumerate(feats)}
    assert signs["mom126_excess"] == [-1] and signs["price_sma200"] == [-1] and signs["mom63_x_dv_change"] == [1] and signs["drawdown63"] == [-1]
    assert used["mom63_excess"] == 0 and used["dv_change"] == 0
    notes["t5_note"] = (
        "In %d of the 20 fits the largest alpha (0.01) is chosen, and in these %d fits all seven coefficients are zero (the 8 fits from %s to %s and the 4 from %s to %s); the other %d fits (%s to %s) choose 0.001 and have 4 to 5 non-zero coefficients. "
        "In those %d fits the sign of each coefficient is the same every time: the 126-day excess return (non-zero in %d fits) and price relative to the 200-day average (%d fits) are negative, the drawdown from the 63-day high (%d fits) is negative, "
        "63-day excess return × change in dollar volume (%d fits) is positive, and 21-day ÷ 63-day volatility (%d fits) is positive; the coefficients of the 63-day excess return and of the change in dollar volume on their own are zero in all %d fits. "
        "The coefficients refer to standardised features and their size is between 0.00002 and 0.0025 (the target is the 21-day excess return)." % (
            len(zero), len(zero), zero[0]["asof"], zero[7]["asof"], zero[8]["asof"], zero[-1]["asof"], len(nz), nz[0]["asof"], nz[-1]["asof"],
            len(nz), used["mom126_excess"], used["price_sma200"], used["drawdown63"], used["mom63_x_dv_change"], used["vol21_vol63"], len(nz)))
    assert signs["vol21_vol63"] == [1]

    ic = [row[3] for row in runs["M4"]["ml"]["ic"] if row[3] is not None]
    notes["t4_note"] = ("The %d months in which it is defined: mean %+.3f, median %+.3f, standard deviation %.3f, lowest %+.3f, highest %+.3f, above zero in %d months and below zero in %d. Each month is a rank correlation across 10 sectors. The monthly figures are in `tables/r9c_ml_monthly_M4.csv`." % (
        len(ic), np.mean(ic), np.median(ic), np.std(ic, ddof=1), min(ic), max(ic), sum(1 for x in ic if x > 0), sum(1 for x in ic if x < 0)))

    notes["t5w_note"] = ("In each of these %d months there are 10 sectors, and equal weight would be 10.0%% each. Communication Services (XLC) was not yet eligible and is not in the table. The sectors ranked first (20%%) most often are Energy, in %d months, and Consumer Defensive, in %d months; "
                         "Technology is never ranked first and is ranked last in %d months." % (
                             len(free), sum(1 for m in free if m["ml"]["w"][m["ml"]["el"].index("XLE")] == max(m["ml"]["w"])),
                             sum(1 for m in free if m["ml"]["w"][m["ml"]["el"].index("XLP")] == max(m["ml"]["w"])),
                             sum(1 for m in free if m["ml"]["w"][m["ml"]["el"].index("XLK")] == 0)))

    same = [a["d"] for a, b in zip(m3, m4) if json.dumps(a["hold"]) == json.dumps(b["hold"])]
    assert len(same) == 25 and same[23] == "2016-12-01" and same[24] == "2019-12-02"
    notes["t6_note"] = ("The 25 months with identical holdings are the 24 months from 2015-01 to 2016-12 and 2019-12. The 11 months with the same prediction for every sector but not fully identical holdings are 2019-01 to 2019-11; the difference is the one real-estate stock described in Section 3.")

    lean = sorted({a["lean"] for a in meta["att"]})
    assert len(lean) == 1
    f = meta["chk"]["m1_vs_f3w"]
    notes["FACTS"] = [
        "**This round ran only one window, the in-sample one.** 2020 onwards and the five out-of-sample / stress windows of the course were not run (the task said not to run them).",
        "**The difference between Group 4 and Group 3 comes from 24 months only.** In 36 of the 60 months the model gives every sector the same prediction, and in those months the sector weights of Group 4 are equal weights. The daily returns of the two groups are the same day by day up to the end of 2016; in 2017 and 2018 the sector weights differ; in 2019 the sector weights are the same again and a difference of one stock remains.",
        "**Group 3 and Group 2 differ in two things** (equal weight against share of dollar volume; the set of sectors). From 2015-01 to 2016-10 Group 3 has no Real Estate and no Communication Services, and from 2016-11 to 2019-06 no Communication Services; Group 2 holds all eleven sectors from start to end. A version with \"eleven sectors at equal weight from start to end\" was not run separately in this round (it is not among the four groups fixed in advance).",
        "**The timing is not the same as our teammate's.** His signal is the close of the first trading day of the month, filled at the close of the second trading day; here, as in F3, the features are those of the last close of the previous month, the decision is made at 10:00 on the first trading day of the month and the fill is at that day's close, one trading day earlier. The training samples and fit dates of the 20 fits are the same. "
        "So each month's prediction is not his number and cannot be checked one by one; what can be checked is the pattern: in his table the months with the same prediction for every sector are every month of 2015, 2016 and 2019 (35 of 59 months), and here they are every month of the same three years (36 of 60 months; the extra month is 2019-12, which his table does not have). The number of eligible ETFs goes from 9 to 10 and from 10 to 11 in the same months.",
        "**He buys sector ETFs; here individual stocks are bought.** The sector weights are handed to F3's stock-selection engine: each sector picks stocks for its slots and the money inside a sector is split by dollar volume. The figures of the ETF portfolios in his report (Elastic Net: annual return 9.0% / Sharpe 0.75; equal weight: 8.2% / 0.68) are not the same thing as Group 4 and Group 3 here.",
        "**At equal weight the slots are handed out in the order of the sector codes.** In months with nine sectors: Basic Materials, Consumer Cyclical, Financial Services, Consumer Defensive, Healthcare and Utilities get 2 names each, and Energy, Industrials and Technology 1 each; in months with ten sectors: Basic Materials, Consumer Cyclical, Financial Services, Real Estate and Consumer Defensive get 2 each and the others 1 each. In months with eleven sectors: Basic Materials, Consumer Cyclical, Financial Services and Real Estate get 2 each and the others 1 each. This is what F3's existing largest-remainder method gives when all weights are equal, not a rule set separately. The money is not affected by the slots: every sector gets 1 ÷ n.",
        "**Platform data against 12-05.** Group 1 as rerun in this batch and the F3 in-sample run of 12-05: the daily returns of %d days, the holdings of 60 months and the prices of %d fills are all identical, and the final value is USD %s in both. One diagnostic figure differs: the average market-cap rank of the holdings, %.3f against %.3f (market cap does not enter F3's rules). The LEAN version of this batch is %s; on 12-05 it was 2.5.0.0.18312." % (
            f["same5"]["days"][0], f["px"]["common"], "{:,.2f}".format(f["same5"]["nav"][0]), f["statsDiff"][0][1], f["statsDiff"][0][2], lean[0]),
        "**The model uses the data the platform served on the day of the backtest.** The adjusted prices of the sector ETFs and of SPY are the version of %s; if the platform later changes its adjustment factors, a rerun can give predictions that differ in the last digits. Features, labels and prices stay on the platform; what is brought back is the predictions, the weights, the coefficients and the IC." % notes["run_date"],
        "**Run time of the four backtests**: %s minutes (Groups 1 to 4). The two trial runs were submitted on %s at %s and %s US Eastern time." % (
            ", ".join("%.1f" % (x / 60) for x in secs), trial[0].strftime("%Y-%m-%d"), trial[0].strftime("%H:%M"), trial[1].strftime("%H:%M")),
    ]
    (HERE / "report_m_notes.json").write_text(json.dumps(notes, ensure_ascii=False, indent=1), encoding="utf-8")
    print("notes", len(notes))


if __name__ == "__main__":
    main()
