"""Assembles paper_full.md: the main text, Section 10 (filled from data), Sections 11-14, references and appendices.
Appendix B and C are generated from final_f5/data so every number in them traces to a file."""
import json, os, re, subprocess, sys
import pandas as pd

H = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(H, "..", "final_f5", "data")
RAW = os.path.join(D, "raw")
subprocess.run([sys.executable, os.path.join(H, "fill_sec10.py")], check=True, stdout=subprocess.DEVNULL)
read = lambda n: open(os.path.join(H, n), encoding="utf-8").read()

l00 = "1,256 days" if os.path.exists(os.path.join(RAW, "final_L00.json")) else "running at the time of writing; the research run is in Appendix C"
tail = read("tail.md").replace("{L00_STATUS}", l00)

# ---------------------------------------------------------------- Appendix A: the rules
appA = r"""
---

## Appendix A. Full rule specification

**A.1 The monthly book (first trading day of each month, 10:00 a.m., data up to the prior close)**

1. Universe: the S&P 500 constituents of the day with a full year (252 days) of closes. Where a company has two share classes in the index, the class with the higher dollar volume is kept. For 2000–2009 the 500 stocks with the largest dollar volume are used instead, because index membership is not available before 2010 in our data.
2. Dollar volume: the average of close × volume over the last 63 trading days.
3. Sectors: technology, communication services, healthcare, consumer defensive and utilities (Morningstar sector codes). Stocks of the other six sectors are never held.
4. Sector budget: the dollar volume of all eligible stocks of the sector divided by the total of the five sectors.
5. Slots: each sector's quota is 15 × its budget, at least one name; the remaining slots go to the largest remainders.
6. Pool: the sector's ⌈slots × 10 / 3⌉ most traded stocks.
7. Ranks within the pool, as percentiles: dollar volume; gross profit / total assets; minus accruals, where accruals = (net income − operating cash flow) / average total assets. Annual report data, used only after the filing date; a missing value gets 0.5.
8. Composite = 0.50 × dollar-volume rank + 0.25 × gross-profitability rank + 0.25 × low-accruals rank.
9. Keep rule: a holding stays while its composite rank is within 2 × the sector's slots. The other slots go to the best-ranked names not held.
10. Attention weight: within each sector proportional to dollar volume, scaled to the sector's budget.
11. HRP weight (ML 1): from the 252 daily returns of the 15 names, correlation distance d = √((1 − ρ)/2), single-linkage tree, quasi-diagonal order, recursive bisection with inverse-variance allocation (López de Prado 2016).
12. Final weight: √(attention weight × HRP weight), normalised to 1, no name above 20%; the excess is spread over the other names in proportion to their weights.

**A.2 The volatility cap (every trading day, 10:00 a.m.)**

1. Daily returns of the current book at its target weights: the last 252 days.
2. σ₂₁: their standard deviation over the last 21 days, annualised with √252.
3. HAR forecast (ML 2): least-squares fit of log σ over the next 21 days on log σ over the last 5, 21 and 63 days, on the past 252 days whose 21-day target has already ended (Corsi 2009). The fitted value for today, annualised.
4. Target exposure = min(1, 0.15 / max(HAR forecast, σ₂₁)).
5. On the first trading day of the month the exposure is set to the target. On other days it is changed only if the target differs from the exposure in force by more than 0.10.
6. Money not in stocks is held in BIL (1–3 month Treasury bills). There is no leverage and no short position.

**A.3 Execution and costs**

Decisions are taken at 10:00 a.m. from data up to the previous close; orders are market-on-close. Every trade, BIL included, pays 10 bp of traded value. The account starts with USD 10 million.
"""

# ---------------------------------------------------------------- Appendix B: full metrics
m = pd.read_csv(os.path.join(D, "metrics.csv"))
short = {"F5 HRP only (A1)": "A1", "F3 + always-on junk short (B3)": "B3", "F3 + panic junk hedge (B4)": "B4",
         "F4 (HRP + junk short)": "F4", "G2 regime switch": "G2", "G1 regime switch": "G1",
         "G5 F5 + panic junk hedge": "G5", "SPY (benchmark)": "SPY"}
rows = []
for per, g in m.groupby("period", sort=False):
    rows.append(f"\n**{per}**\n\n| Strategy | Return / yr | Sharpe | Sortino | Max DD | Longest DD (months) | Daily vol | VaR 95% | CVaR 95% | Beta |\n|---|---|---|---|---|---|---|---|---|---|")
    for _, r in g.iterrows():
        pct = lambda x: "" if pd.isna(x) else f"{100 * x:.1f}%"
        pct2 = lambda x: "" if pd.isna(x) else f"{100 * x:.2f}%"
        num = lambda x, k=2: "" if pd.isna(x) else f"{x:.{k}f}"
        rows.append(f"| {short.get(r.strategy, r.strategy)} | {pct(r.cagr)} | {num(r.sharpe)} | {num(r.sortino)} | {pct(r.max_dd)} | "
                    f"{num(r.longest_dd_months, 1)} | {pct2(r.daily_vol)} | {pct2(r.var95_daily)} | {pct2(r.cvar95_daily)} | {num(r.beta)} |")
appB = ("\n---\n\n## Appendix B. Full statistics of every tested version\n\n"
        "Returns are annualised over each window (short windows are annualised too, so read them with care). VaR and CVaR are one-day, historical, "
        "as a share of equity. A1 = F5's selection with HRP weights only; B3 = F3 with an always-on short of 30% in the junk basket; "
        "B4 = F3 with a panic-only, beta-sized junk short; F4 = HRP weights with the junk short; G1, G2 = Round 14 regime switches; G5 = F5 with the B4 hedge.\n"
        + "\n".join(rows) + "\n")

# ---------------------------------------------------------------- Appendix C: runs and files
runs = []
for f in sorted(os.listdir(RAW)):
    if not f.endswith(".json") or f == "ping.json":
        continue
    try:
        meta = json.load(open(os.path.join(RAW, f), encoding="utf-8")).get("_meta", {})
    except Exception:
        continue
    if f.startswith("final_") or f.startswith("r13_F5b") or f in ("r11_A0.json", "r14_G2.json") or f.startswith("r14_G2_") or f.startswith("r11_A0_"):
        src = {"final": "Final code, 40728674", "r14": "Round 14, 40725242", "r13": "Round 13 engine", "r11": "Round 11 engine"}[f.split("_")[0]]
        runs.append(f"| `{f}` | {src} | `{str(meta.get('id', ''))[:12]}` |")
appC = ("\n---\n\n## Appendix C. QuantConnect runs and files\n\n"
        "**Projects.** Final code: \"Math585 F5 Final (Attention DV, HRP, HAR)\", project 40728674. Research engines: Round 11 (F3, A1–A5, B1–B5), "
        "Round 13 (F5a, F5b) and Round 14 (project 40725242, G1–G5). The F3 project of Round 9 (40528275) is unchanged.\n\n"
        "**Daily series used in this report** (in `final_f5/data/raw/`, one JSON per run: dates, strategy return, T-bill return, SPY return, stock exposure, "
        "volatility estimates and, for the final runs, the monthly books):\n\n| File | Source (project) | Backtest id (first 12 characters) |\n|---|---|---|\n"
        + "\n".join(runs) + "\n\n"
        "**Analysis files** (in `final_f5/`): `analysis/metrics.py` computes every statistic in this report from the raw files and writes `data/metrics.csv`, "
        "`yearly.csv`, `drawdowns.csv`, `rolling_sharpe.csv` and `bootstrap.csv`; `analysis/diagnostics.py` writes the PCA, effective-bets and sector "
        "tables (`monthly_diagnostics.csv`, `sector_contribution.csv`); `analysis/charts.py` draws Figures 1–7. `code/main.py` is the final QuantConnect file.\n")

full = read("paper.md").rstrip() + "\n" + read("sec10_filled.md").rstrip() + "\n\n" + tail.strip() + "\n" + read("references.md") + appA + appB + appC
open(os.path.join(H, "paper_full.md"), "w", encoding="utf-8", newline="\n").write(full)

# citation check: every (Author ... year) in the text must have a reference entry
refs = read("references.md")
cited = set(re.findall(r"([A-Z][A-Za-zé-]+)(?:,? (?:and|&) [A-Z][A-Za-zé-]+| et al\.|, [A-Z][A-Za-z-]+,? and [A-Z][A-Za-z-]+)? \(?((?:19|20)\d\d)\)?", full.split("## References")[0]))
miss = sorted({(a, y) for a, y in cited if a not in ("In", "From", "Before", "Over", "Around", "Every", "Sector", "December", "Liberation") and
               not re.search(re.escape(a) + r"[^\n]*\(" + y, refs) and len(a) > 2 and a[0].isupper() and not re.match(r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|In-sample)", a)})
print("words:", len(full.split()), "| uncited-check:", miss)
