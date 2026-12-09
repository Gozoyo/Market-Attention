"""Fills the data placeholders in sec10.md from the diagnostics files and writes sec10_filled.md."""
import os, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "..", "final_f5", "data")
m = pd.read_csv(os.path.join(D, "monthly_diagnostics.csv")); c = pd.read_csv(os.path.join(D, "sector_contribution.csv"))
m["panic"] = m["panic"].astype(str) == "True"
rows = []
for per, g in m.groupby("period"):
    rows.append(f"| {per} | {100*g.loc[~g.panic,'pc1'].mean():.0f}% | {100*g.loc[g.panic,'pc1'].mean():.0f}% | {int(g.panic.sum())} of {len(g)} |")
rows.append(f"| All months | {100*m.loc[~m.panic,'pc1'].mean():.0f}% | {100*m.loc[m.panic,'pc1'].mean():.0f}% | {int(m.panic.sum())} of {len(m)} |")
per = "2010-2019"; ci = c[c.period == per]; mi = m[m.period == per]
srow = []
for sec, g in sorted(ci.groupby("sector"), key=lambda t: -mi["budget_" + t[0]].mean()):
    b = mi["budget_" + sec].mean(); t = g.contribution.sum()
    srow.append(f"| {sec} | {100*b:.0f}% | {100*t:+.0f} points | {t/b:.2f} |")
srow.append(f"| Total | 100% | {100*ci.contribution.sum():+.0f} points | |")
f = dict(PC1_TABLE="\n".join(rows), PC1_PANIC=f"{100*m.loc[m.panic,'pc1'].mean():.0f}", PC1_CALM=f"{100*m.loc[~m.panic,'pc1'].mean():.0f}",
         BETS_F5=f"{m.bets_f5.mean():.1f}", BETS_F3=f"{m.bets_f3.mean():.1f}", TOP_F3=f"{100*m.top_weight_f3.mean():.0f}",
         TOP_F5=f"{100*m.top_weight_f5.mean():.0f}", SECTOR_PERIOD="2010–2019, in-sample", SECTOR_TABLE="\n".join(srow),
         TECH_MIN=f"{100*m.budget_Technology.min():.0f}", TECH_MAX=f"{100*m.budget_Technology.max():.0f}")
s = open(os.path.join(H, "sec10.md"), encoding="utf-8").read()
for k, v in f.items(): s = s.replace("{" + k + "}", v)
assert "{" not in s.replace("{(", ""), [l for l in s.splitlines() if "{" in l]
open(os.path.join(H, "sec10_filled.md"), "w", encoding="utf-8", newline="\n").write(s)
print("\n".join(rows)); print("\n".join(srow)); print({k: v for k, v in f.items() if "TABLE" not in k})
