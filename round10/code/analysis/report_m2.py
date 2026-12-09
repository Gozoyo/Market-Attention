"""Round 10 (Round 9 stage C, addendum to protocol amendment 5): the added part of the report (Section 10 onwards) and the
lines added to the opening numbers. Called by report_m.py.

  {{T7}}, {{T12}} ...    tables in tables/r9c_ml2_blocks.json
  added opening lines    computed here from tables/r9c_ml2_summary.json, not copied by hand
  {{CHECKS2}}            the seven checks: the local ones are in r9c_ml2_summary.json, the page ones in data/a5b_page_meta.json
  {{FACTS2}}, {{n_*}}    report_m2_notes.json (sentences report_m2_notes.py computes from the same summary)
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TAB, DATA = ROOT / "tables", ROOT / "data"
LABS = ["M1", "M2", "M3", "M4"]
SHORT = {"M1": "Group 1", "M2": "Group 2", "M3": "Group 3", "M4": "Group 4"}


def pct(x, n=2):
    return "%.*f%%" % (n, x * 100)


def head2(s):
    seg, st = s["segments"], s["stats"]
    out = ["- **Addendum (evening of 12-08): the same four groups on 2010–2019 continuous and on the two stress windows** (Section 10 onwards). In 2010–2014 Group 4 uses a momentum rank; there is no machine-learning prediction in those five years. From 2015 it is Elastic Net."]
    for name, title in (("2010–2014", "2010–2014 (the first five years of the ten-year continuous backtest)"),
                        ("2015–2019", "2015–2019 (the last five years of the same backtest, not the standalone run above)"),
                        ("Ten years", "Ten years (2010-01-04 to 2019-12-31)")):
        parts = []
        for lab in LABS + ["SPY"]:
            x = seg["%s|%s" % (name, lab)]
            tag = SHORT.get(lab, "SPY") + (" (momentum rank)" if lab == "M4" and name == "2010–2014" else "")
            parts.append("%s %s / %.3f / %s" % (tag, pct(x["cagr"]), x["sharpe"], pct(x["max_dd"], 1)))
        out.append("  - **%s**, annual return / Sharpe / maximum drawdown: %s." % (title, "; ".join(parts)))
    d = {name: (seg[name + "|M4"]["cagr"] - seg[name + "|M3"]["cagr"], seg[name + "|M4"]["sharpe"] - seg[name + "|M3"]["sharpe"])
         for name in ("2010–2014", "2015–2019", "Ten years")}
    out.append("  - **Group 4 minus Group 3** (annual return / Sharpe): 2010–2014 %+.2f percentage points / %+.3f (in these five years this is momentum rank minus equal weight); 2015–2019 %+.2f percentage points / %+.3f; "
               "ten years %+.2f percentage points / %+.3f." % (d["2010–2014"][0] * 100, d["2010–2014"][1], d["2015–2019"][0] * 100, d["2015–2019"][1],
                                                            d["Ten years"][0] * 100, d["Ten years"][1]))
    for win, title in (("covid", "Covid stress window (2020-02-03 to 2020-07-31, run on its own from cash)"),
                       ("lday", "Liberation Day stress window (2025-01-02 to 2025-07-01, run on its own from cash)")):
        parts = []
        for lab in LABS + ["SPY"]:
            x = st["%s|%s" % (win, lab)]
            parts.append("%s %+.2f%% / %.3f / %s" % (SHORT.get(lab, "SPY"), x["total"] * 100, x["sharpe"], pct(x["max_dd"], 1)))
        same = s["checks"]["const_months_same_as_M3_" + win]
        tail = " In this window the model gives every sector the same prediction in every month, so Group 4 is Group 3." if same["months"] == st["%s|M4" % win]["months"] else ""
        out.append("  - **%s**, period return / Sharpe / maximum drawdown: %s.%s" % (title, "; ".join(parts), tail))
    return "\n".join(out)


def checks2(s, meta):
    ck, pg, tr = s["checks"], meta["chk"], meta["trial"]
    rows = []
    rows.append("1. **Local tests**: `test_sector.py` 20 cases, `test_sector_ml.py` 9 cases and `test_f3_main.py` all pass. The ones covering \"what existed was not changed\": with the two additions of this step removed, "
                "`main.py` is character for character the engine of amendment 5; with the seven additions of amendment 5 removed as well, it is character for character the engine of the addendum to amendment 4.")
    a, b = tr["a"], tr["b"]
    rows.append("2. **Trial runs** (the year 2010, two runs): both completed without errors. In all 12 months of 2010 the number of eligible ETFs is %d; the first rebalance, %s, uses signal day %s. "
                "Of the 12 months of `M4ck`, %d use the momentum rank and %d the model; items failing the self-check of the monthly records: `M3ck` %d, `M4ck` %d; "
                "the daily returns of the two trial runs differ on %d days (a momentum rank and equal weight are not the same, so they should differ), the list fingerprints in %d months, and of the %d common fills %d differ in price." % (
                    a["seg"][0][0], a["first"][0], a["first"][1], b["mom"], b["fit"], tr["chk"]["a"]["nbad"], tr["chk"]["b"]["nbad"],
                    tr["same"]["rDifferent"], tr["same"]["fpDifferent"], tr["px"]["common"], tr["px"]["different"]))
    fp = s["fp"]
    px = pg["px"]
    rows.append("3. **Is the batch on one set of data**: months in which the monthly list fingerprints of the four backtests of a window differ: %s. Fill prices compared order by order on \"security id, order time, order type\": %s. "
                "Cases of one ticker at one time mapping to two security ids: %d." % (
                    ", ".join("`%s` %d (of %d months)" % (w, fp[w][1], fp[w][0]) for w in ("T10", "covid", "lday")),
                    "; ".join("`%s`: of the %s common fills of the six pairs, %d differ" % (w, "{:,}".format(sum(p["common"] for p in px[w])), sum(p["different"] for p in px[w]))
                              for w in ("T10", "covid", "lday")),
                    sum(v["clash"] for w in pg["clash"].values() for v in w.values())))
    old = s["old"]
    parts = []
    for win, lab in (("T10", "M1"), ("T10", "M2"), ("covid", "M1"), ("lday", "M1")):
        o = old[win][lab]
        full = all(o["same"].values())
        parts.append("`%s`@`%s` against `%s` (`%s`): %s" % (lab, win, o["label"], o["id"][:8],
                     "daily returns, stock exposure and monthly records all identical" if full else "daily returns differ on %d days (of %d, largest difference %.2e), monthly records %s, final value %s against %s" % (
                         o["rDifferent"], o["days"][0], o["rMaxAbs"], "identical" if o["same"]["months"] else "different",
                         "{:,.2f}".format(o["nav"][0]), "{:,.2f}".format(o["nav"][1]))))
    opx = pg["oldpx"]
    rows.append("4. **The existing versions were not changed** (against the 12-05 backtests of the same rules): %s. Fill prices: %s." % (
        "; ".join(parts), "; ".join("`%s`@`%s`: of the %s common fills, %d differ" % (p["a"].split("@")[0], p["a"].split("@")[1], "{:,}".format(p["common"]), p["different"]) for p in opx)))
    c = s["cmpIS"]["M4"]
    c3 = s["cmpIS"]["M3"]
    rows.append("5. **Model**: the %d fits of `M4`@`T10` in 2015–2019 against those of `M4`@`IS` of amendment 5: the hash of the training rows is the same in %d, alpha and coefficients in %d; "
                "over these 60 months the eligible ETFs differ in %d months, the predictions in %d months%s, the sector shares in %d months. The sector shares of Group 3 differ in %d months. "
                "Months in which the target holdings of the two ways of running differ: Group 4 %d, Group 3 %d, all in 2015 (the continuous run carries on from the holdings of the first five years, and the rule \"names held last month are kept first\" then selects different stocks; see 11.3). The 6 fits of the stress windows are in 13.3." % (
                    c["fits"][0], c["fitRowsSame"], c["fitCoefSame"], c["elDiff"], c["scDiff"],
                    " (largest difference %.1e)" % c["scMax"] if c["scDiff"] else "", c["pDiff"], c3["pDiff"], c["bookDiff"], c3["bookDiff"]))
    cs = [ck["const_months_same_as_M3_" + w] for w in ("T10", "covid", "lday")]
    mc = [ck["month_checks_%s_%s" % (lab, w)] for w in ("T10", "covid", "lday") for lab in ("M3", "M4")]
    cb = ck["const_months_books_T10"]
    rows.append("6. **Group 4 against Group 3**: in the months with the same score for every sector (%d in the decade, %d in Covid, %d in Liberation Day), the sector shares and slots of Group 4 %s "
                "(in the ten-year run the target holdings are also identical in %d of these months, see 13.5; in the two stress windows in all of them). "
                "Self-check of the monthly records of the six backtests (two groups × three windows), %d months in all (sector shares agree with the recorded weights, slots add up to 15, at least 1 name per sector, holdings add up to the sector share sector by sector, "
                "no stock above 20%%, momentum before 2015 and a fit date after): %d failed items, %d months with a sector left out." % (
                    cs[0]["months"], cs[1]["months"], cs[2]["months"], "are all the same as Group 3's" if all(x["same"] for x in cs) else "**are not all the same as Group 3's**",
                    sum(v["identical"] for v in cb.values()),
                    sum(x["months"] for x in mc), sum(x["bad"] for x in mc), sum(len(x["dropped"]) for x in mc)))
    etf = pg["etfOrders"]
    mx = max(a["nodesBefore"]["ours"] + 1 for a in meta["att"] if a.get("nodesBefore"))
    rows.append("7. **Record of the backtests, and nodes**: ids, LEAN version and submission times of the 14 backtests (2 trial runs, 12 main runs) are in `code/attempts.md`. Nodes were counted before every submission: at most %d backtests of this account ran at the same time, all in `R9 Sector`. "
                "Groups 3 and 4 subscribe to the 11 sector ETFs for their history only; orders in sector ETFs in the order tables of the six backtests: %d in all." % (mx, sum(sum(v.values()) for v in etf.values())))
    return "\n".join(rows)


def render(s1_fill):
    """Returns (the lines added to the opening numbers, the body from Section 10 on). Returns (None, None) while the files do not exist yet."""
    need = [TAB / "r9c_ml2_blocks.json", TAB / "r9c_ml2_summary.json", DATA / "a5b_page_meta.json", HERE / "report_m2_notes.json"]
    if not all(p.exists() for p in need):
        return None, None
    blocks = json.loads(need[0].read_text())
    s = json.loads(need[1].read_text())
    meta = json.loads(need[2].read_text())
    notes = json.loads(need[3].read_text())
    att = [a for a in meta["att"] if a["win"] != "ck"]
    fill = dict(blocks)
    fill.update(CHECKS2=checks2(s, meta), FACTS2="\n".join("%d. %s" % (i, x) for i, x in enumerate(notes["FACTS2"], 1)),
                cid2=att[0]["cid"][:12] + "…", lean2=" / ".join(sorted({a["lean"] for a in meta["att"]})),
                days_T10="{:,}".format(s["stats"]["T10|M1"]["days"]), days_covid=str(s["stats"]["covid|M1"]["days"]), days_lday=str(s["stats"]["lday|M1"]["days"]),
                months_covid=str(s["stats"]["covid|M2"]["months"]), months_lday=str(s["stats"]["lday|M2"]["months"]))
    fill.update({k: v for k, v in notes.items() if isinstance(v, str)})
    text = (HERE / "report_m2_template.md").read_text(encoding="utf-8")
    for k, v in notes.items():
        if isinstance(v, str) and not v.strip():
            text = re.sub(r"^- \{\{%s\}\}\n" % re.escape(k), "", text, flags=re.M)
    missing = [k for k in re.findall(r"\{\{(\w+)\}\}", text) if k not in fill]
    assert not missing, missing
    return head2(s), re.sub(r"\{\{(\w+)\}\}", lambda m: fill[m.group(1)], text)
