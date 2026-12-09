"""Round 10 (Round 9 stage C, protocol amendment 5): join the hand-written text and the tables laid out by analyze_m.py into
report.md.

  {{T1}}, {{T4}} ...   tables in tables/r9c_ml_blocks.json
  {{HEAD}}             the opening lines of numbers, computed here from tables/r9c_ml_summary.json, not copied by hand
  {{CHECKS}}           results of the seven checks: the local ones are in r9c_ml_summary.json, the page ones in data/a5_page_meta.json
  {{FACTS}}, {{name}}  hand-written sentences in report_m_notes.json (an empty one drops its line)
Usage: python analyze_m.py && python report_m_notes.py && python analyze_m2.py && python report_m2_notes.py && python report_m.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TAB, DATA = ROOT / "tables", ROOT / "data"
OUT = ROOT / "report.md"
NAME = {"M1": "Group 1 (F3)", "M2": "Group 2", "M3": "Group 3", "M4": "Group 4"}
WHAT = {"M1": "five sectors, by dollar volume", "M2": "eleven sectors, by dollar volume", "M3": "sectors with an eligible ETF, equal weight",
        "M4": "the same sectors, Elastic Net rank weights"}


def pct(x, n=2):
    return "%.*f%%" % (n, x * 100)


def dp(x, n=2):
    return "%+.*f percentage points" % (n, x * 100)


def head(s):
    st, sp, ck, ic, fits = s["stats"], s["spy"], s["checks"], s["ic"], s["fits"]
    out = ["- **Annual return / Sharpe / maximum drawdown of the four groups** (2015-01-02 to 2019-12-31, each run on its own from cash):"]
    for lab in ("M1", "M2", "M3", "M4"):
        x = st[lab]
        out.append("  - %s (%s%s): %s / %.3f / %s, period return %+.2f%%" % (NAME[lab].replace(" (F3)", ""), "F3, " if lab == "M1" else "", WHAT[lab],
                                                               pct(x["cagr"]), x["sharpe"], pct(x["max_dd"], 1), x["total"] * 100))
    out.append("  - SPY over the same days: %s / %.3f / %s, period return %+.2f%%" % (pct(sp["cagr"]), sp["sharpe"], pct(sp["max_dd"], 1), sp["total"] * 100))
    for a, b in (("M4", "M3"), ("M3", "M2"), ("M2", "M1")):
        out.append("- **%s minus %s**: annual return %s, Sharpe %+.3f, maximum drawdown %s, period return %s." % (
            NAME[a].replace(" (F3)", ""), NAME[b].replace(" (F3)", ""), dp(st[a]["cagr"] - st[b]["cagr"]), st[a]["sharpe"] - st[b]["sharpe"],
            dp(st[a]["max_dd"] - st[b]["max_dd"], 1), dp(st[a]["total"] - st[b]["total"])))
    out.append("  - These three differences are computed from unrounded figures and can differ by 0.01 from subtracting the lines above.")
    mv = ck["m4_vs_m3"]
    out.append("- **Model**: of the 20 quarterly fits, %d have all seven coefficients at zero (the same prediction for every sector, so equal weight for that quarter). "
               "Of the 60 rebalance months, %d have the same prediction for every sector; in those months the sector shares and slots of Group 4 are %s; "
               "they differ in the other %d months. The holdings of the two groups are identical in %d months." % (
                   fits["all_zero"], mv["constant_months"], "the same as Group 3's" if mv["constant_months_same_shares_and_slots"] else "not always the same as Group 3's",
                   60 - mv["constant_months"], mv["months_with_identical_books"]))
    if ic["months"]:
        out.append("- **Rank IC** (rank correlation between the predictions and the realised excess returns over the next 21 trading days): defined in %d months, mean %+.3f, median %+.3f, above zero in %d months." % (
            ic["months"], ic["mean"], ic["median"], ic["positive"]))
    else:
        out.append("- **Rank IC**: not defined in any month (the prediction is the same for every sector in every month).")
    return "\n".join(out)


def checks(s, meta):
    ck, pg = s["checks"], meta["chk"]
    mv = ck["m4_vs_m3"]
    t = pg["trial"]
    rows = []
    rows.append("1. **Local tests**: `test_sector.py` 19 cases, `test_sector_ml.py` 6 cases and `test_f3_main.py` all pass. Two of them cover \"the existing versions were not changed\": "
                "with the seven additions of this round removed, `main.py` is character for character the engine of the addendum to amendment 4; `sector.py` before and after the change gives the same results for the thirteen existing versions.")
    rows.append("2. **Trial runs** (2015-01-01 to 2015-04-15, two runs): both completed without errors. Items failing the self-check of the monthly records: `M3ck` %d, `M4ck` %d. "
                "Both fits of `M4ck` have all-zero coefficients; its daily returns differ from those of `M3ck` on %d days and its monthly holdings in %d months." % (
                    t["a"]["nbad"], t["b"]["nbad"], t["same"]["rDifferent"], t["same"]["bookDifferent"]))
    px = pg["px"]
    rows.append("3. **Is the batch on one set of data**: months in which the monthly list fingerprint of the four main backtests differs (size of the list, number eligible, each sector's share of dollar volume and number of names; 60 months): %d. "
                "Fill prices compared order by order on \"security id, order time, order type\": %s. Cases of one ticker at one time mapping to two security ids: %d." % (
                    ck["fingerprint_months_different"],
                    "; ".join("%s and %s: of the %d common fills, %d differ" % (p["a"].split("@")[0], p["b"].split("@")[0], p["common"], p["different"]) for p in px),
                    sum(v["clash"] for v in pg["clash"].values())))
    f = pg["m1_vs_f3w"]
    rows.append("4. **The existing version was not changed**: `M1` against the F3 in-sample run of 12-05 (`F3w`@`IS`, `ea2998f4`): daily returns differ on %d days (of %d), monthly holdings in %d months, "
                "list fingerprints in %d months, final value %s against %s; %d fills against %d, fill prices differ in %d. %s" % (
                    f["same5"]["rDifferent"], f["same5"]["days"][0], f["same5"]["bookDifferent"], f["same5"]["fpDifferent"],
                    "{:,.2f}".format(f["same5"]["nav"][0]), "{:,.2f}".format(f["same5"]["nav"][1]), f["px"]["orders"][0], f["px"]["orders"][1],
                    f["px"]["different"],
                    "Compared row by row, the order table has %d rows in swapped positions (two orders at the same time with the same quantity changed places); after sorting the two tables are identical." % f["orderRowsIdentical"]["differentPositions"]
                    if f["orderRowsIdentical"]["differentPositions"] else "The order tables are identical row by row."))
    cy = ck["constant_by_year_vs_teammate"]
    full = [y for y, v in cy.items() if v[0] == v[1]]
    none = [y for y, v in cy.items() if v[0] == 0]
    assert sorted(full + none) == sorted(cy), cy
    his_same = all((v[2][0] == v[2][1]) == (v[0] == v[1]) and (v[2][0] == 0) == (v[0] == 0) for v in cy.values())
    rows.append("5. **Model**: alpha, coefficients and training rows of the 20 fits are in Table 5. Months with the same prediction for every sector are set next to the teammate's published figures, year by year, in Table 4: here every month of %s is such a month and no month of %s is; "
                "his published table %s (his table ends at 2019-11, so 2019 has 11 months). The months in which the number of eligible ETFs goes from 9 to 10 and from 10 to 11 are in the table of Section 1 and are the same as in his." % (
                    ", ".join(full), ", ".join(none), "shows the same pattern year by year" if his_same else "**does not match this**"))
    rows.append("6. **Group 4 against Group 3**: in the %d months with the same prediction for every sector, the sector shares and slots of the two groups are %s. The first rebalance day with a non-constant prediction is %s; before it the holdings of the two groups are %s and their daily returns %s." % (
        mv["constant_months"], "all the same" if mv["constant_months_same_shares_and_slots"] else "**not all the same**",
        mv["first_nonconstant"] or "(none)", "the same month by month" if mv["books_identical_before_first_nonconstant"] else "**not the same month by month**",
        "the same day by day" if mv["daily_returns_identical_before"] else "**not the same day by day**"))
    for lab in ("M3", "M4"):
        c = ck["month_checks_" + lab]
        if c["bad"] or c["dropped"]:
            rows[-1] += " Self-check of the monthly records of `%s`: %d failed items, %d months with a sector left out." % (lab, c["bad"], len(c["dropped"]))
    if not any(ck["month_checks_" + lab]["bad"] or ck["month_checks_" + lab]["dropped"] for lab in ("M3", "M4")):
        rows[-1] += " Self-check of the monthly records of the two groups over 60 months (weights can be recomputed from the predictions, slots add up to 15, at least 1 name per sector, holdings add up to the sector share sector by sector, no stock above 20%): 0 failed items, and no month with a sector left out."
    etf = pg["etfOrders"]
    rows.append("7. **Record of the backtests, and nodes**: ids, LEAN version and submission times of the 6 backtests (2 trial runs, 4 main runs) are in `code/attempts.md`. Nodes were counted before every submission: at most %d backtests of this account ran at the same time, all in `R9 Sector`. "
                "Groups 3 and 4 subscribe to the 11 sector ETFs for their history only; orders in sector ETFs in the order tables: `M3` %d, `M4` %d." % (
                    max(a["nodesBefore"]["ours"] + 1 for a in meta["att"] if a.get("nodesBefore")), etf["M3"], etf["M4"]))
    return "\n".join(rows)


def main():
    blocks = json.loads((TAB / "r9c_ml_blocks.json").read_text())
    s = json.loads((TAB / "r9c_ml_summary.json").read_text())
    meta = json.loads((DATA / "a5_page_meta.json").read_text())
    notes = json.loads((HERE / "report_m_notes.json").read_text())
    att = {(a["label"], a["win"]): a for a in meta["att"]}
    main_runs = [att[(lab, "IS")] for lab in ("M1", "M2", "M3", "M4")]
    leans = sorted({a["lean"] for a in meta["att"]})
    fill = dict(blocks)
    fill.update(HEAD=head(s), CHECKS=checks(s, meta), FACTS="\n".join("%d. %s" % (i, x) for i, x in enumerate(notes["FACTS"], 1)),
                run_date=notes["run_date"], run_time=notes["run_time"], days="1,258", cid=main_runs[0]["cid"][:12] + "…",
                lean=" / ".join(leans), libs=", ".join("%s %s" % (k, v) for k, v in s["fits"]["libraries"].items()))
    fill.update({k: v for k, v in notes.items() if isinstance(v, str)})
    text = (HERE / "report_m_template.md").read_text(encoding="utf-8")
    # a hand-written sentence left empty: its whole line ("- {{name}}") is dropped
    for k, v in notes.items():
        if isinstance(v, str) and not v.strip():
            text = re.sub(r"^- \{\{%s\}\}\n" % re.escape(k), "", text, flags=re.M)
    missing = [k for k in re.findall(r"\{\{(\w+)\}\}", text) if k not in fill]
    assert not missing, missing
    # Addendum to amendment 5 (2010–2019 continuous and the two stress windows): a few lines are added after the opening numbers and
    # the body follows Section 9; the template and the text above stay as they are.
    import report_m2
    extra_head, extra_body = report_m2.render(fill)
    if extra_head:
        fill["HEAD"] = fill["HEAD"] + "\n" + extra_head
    text = re.sub(r"\{\{(\w+)\}\}", lambda m: fill[m.group(1)], text)
    if extra_body:
        text = text.rstrip("\n") + "\n" + extra_body
    OUT.write_text(text, encoding="utf-8")
    print(OUT.name, len(text), "chars")


if __name__ == "__main__":
    main()
