// Builds Math585_F5_Final_Presentation.pptx from the report's figures and data files.
// Run: NODE_PATH=<folder with pptxgenjs> node build_deck.js <path to the pptx skill's apply_theme.js>
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.argv[2]);

const ROOT = path.resolve(__dirname, "..");
const FIG = (n) => path.join(ROOT, "final_f5", "figures", n + ".png");
const DATA = (n) => path.join(ROOT, "final_f5", "data", n);
const OUT = path.join(__dirname, "Math585_F5_Final_Presentation.pptx");
const diag = JSON.parse(fs.readFileSync(DATA("diagnostics_summary.json"), "utf8"));
const SPAN = diag.periods[0].slice(0, 4) + "–" + diag.periods[diag.periods.length - 1].slice(-2); // e.g. 2000–26

const THEME = {
  name: "Market Attention", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "14213D", lt1: "FFFFFF", dk2: "1F2A44", lt2: "EEF3FA", accent1: "257DE0", accent2: "F47230",
            accent3: "00B894", accent4: "6A4CE2", accent5: "8C8C8C", accent6: "F2A600", hlink: "257DE0", folHlink: "6A4CE2" },
};
const HEX = THEME.colors;
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Follow the Market's Attention (F5)";
pres.author = "Math 585 team";
const C = pres.SchemeColor;
const W = 13.333;

// ------------------------------------------------------------------ layouts
pres.defineSlideMaster({
  title: "DARK_TITLE", background: { color: C.text1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.0, w: 11.7, h: 1.4, fontFace: "Cambria", fontSize: 44, bold: true, color: C.background1, valign: "bottom", align: "left" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.6, w: 11.7, h: 2.6, fontFace: "Calibri", fontSize: 20, color: C.background2, valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: C.background1 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.8, fontFace: "Cambria", fontSize: 30, bold: true, color: C.text1, valign: "top", align: "left", margin: 0 }, text: "" } },
    { text: { text: "Math 585 · Follow the Market's Attention (F5)", options: { x: 0.6, y: 7.05, w: 8, h: 0.3, fontSize: 10, color: C.accent5, margin: 0 } } },
  ],
  slideNumber: { x: 12.2, y: 7.05, w: 0.6, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
});
pres.defineSlideMaster({
  title: "SECTION", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.6, w: 11.7, h: 1.2, fontFace: "Cambria", fontSize: 40, bold: true, color: C.background1, valign: "bottom", align: "left" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.9, w: 11.7, h: 1.2, fontFace: "Calibri", fontSize: 20, color: C.background2, valign: "top" }, text: "" } },
  ],
});

let n = 0;
const seen = new Set();
function slide(master, section, title, notes) {
  if (!seen.has(section)) { pres.addSection({ title: section }); seen.add(section); }
  const s = pres.addSlide({ masterName: master, sectionTitle: section });
  if (title) s.addText(title, { placeholder: "title" });
  if (notes) s.addNotes(notes);
  n += 1;
  return s;
}
const TXT = (extra) => Object.assign({ isTextBox: true, fontFace: "Calibri", fontSize: 16, color: C.text1, valign: "top", margin: 0.05 }, extra);

function card(s, x, y, w, h, head, body, color, id, fs) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: id + "-card" });
  s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: y + 0.25, w: 0.5, h: 0.5, fill: { color }, line: { color }, objectName: id + "-dot" });
  s.addText(head, TXT({ x: x + 0.9, y: y + 0.2, w: w - 1.1, h: 0.6, fontSize: 18, bold: true, valign: "middle", objectName: id + "-head" }));
  s.addText(body, TXT({ x: x + 0.25, y: y + 0.95, w: w - 0.5, h: h - 1.1, fontSize: fs || 16, paraSpaceAfter: 6, objectName: id + "-body" }));
}

function stat(s, x, y, w, big, label, color, id) {
  s.addText(big, TXT({ x, y, w, h: 0.9, fontFace: "Cambria", fontSize: 44, bold: true, color, objectName: id + "-num" }));
  s.addText(label, TXT({ x, y: y + 0.9, w, h: 0.7, fontSize: 13, color: C.text2, objectName: id + "-lbl" }));
}

function table(s, rows, opts) {
  const head = rows[0].map((t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text1 } } }));
  const body = rows.slice(1).map((r, i) => r.map((t) => ({ text: String(t), options: { fill: { color: i % 2 ? C.background1 : C.background2 } } })));
  s.addTable([head].concat(body), Object.assign({ fontFace: "Calibri", fontSize: 13, color: C.text1, border: { type: "solid", pt: 0.5, color: "D9E1EE" }, valign: "middle", margin: 0.06 }, opts));
}

function img(s, name, x, y, w, h, alt) {
  s.addImage({ path: FIG(name), x, y, w, h, altText: alt, sizing: { type: "contain", w, h } });
}

// ------------------------------------------------------------------ 1 title
let s = slide("DARK_TITLE", "Opening", "Follow the Market's Attention",
  "One sentence: the market's attention tells us where the opportunities are, fundamentals tell us which to trust, and two machine-learned risk models tell us how much to hold. Long-only, US large caps, T-bills for the rest.");
s.addText([
  { text: "Long dollar-volume selection, sized by HRP, scaled by a HAR volatility forecast (F5)", options: { breakLine: true } },
  { text: " ", options: { breakLine: true, fontSize: 10 } },
  { text: "Zhengyue Guo · Haici Song · Ethan Cheng · Advait Bhaskar Pandit", options: { breakLine: true, fontSize: 16 } },
  { text: "Math 585 Final Project · Duke University · December 2026", options: { fontSize: 16 } },
], { placeholder: "body" });

// ------------------------------------------------------------------ 2 team
s = slide("CONTENT", "Opening", "Team roles and responsibilities",
  "Roles as agreed by the team. Each person presents the part they owned.");
const team = [
  ["Zhengyue Guo", "ML Method, Risk Control", "HRP and HAR risk models, the volatility cap and its re-entry rule, risk statistics, final code verification", C.accent1],
  ["Haici Song", "Long Strategy and testing", "Attention + fundamentals selection (F1 to F3), the five-sector structure, long-only backtests", C.accent2],
  ["Ethan Cheng", "Short-Long and testing", "Hedge and short-leg designs (B1–B5, F4), panic and regime-switch tests (Round 14)", C.accent3],
  ["Advait Bhaskar Pandit", "Reasoning and test Supporting", "Literature behind each indicator, narrative and parameter reasoning, test support", C.accent4],
];
team.forEach((t, i) => {
  const x = 0.6 + (i % 2) * 6.15, y = 1.45 + Math.floor(i / 2) * 2.7;
  card(s, x, y, 5.95, 2.45, t[0], [{ text: t[1], options: { bold: true, breakLine: true, fontSize: 20, color: C.accent1 } }, { text: t[2], options: { fontSize: 16 } }], t[3], "team" + i);
});

// ------------------------------------------------------------------ 3 story
s = slide("CONTENT", "The story", "One question about attention, asked four times",
  "Every rule answers one question about the crowd. Each answer has a reason that does not depend on the backtest. The fourth answer also gives the rule for coming back.");
const q = [
  ["Where is the attention?", "Where the money trades: 63-day dollar volume sets the sector budgets and the candidates", C.accent1],
  ["Is it justified?", "Only if the business earns, in cash: rank = 0.50 attention + 0.25 gross profitability + 0.25 low accruals", C.accent2],
  ["How much of each name?", "ML 1, HRP: weight = √(attention weight × HRP weight), at most 20% per name", C.accent3],
  ["How much in total?", "ML 2, HAR: exposure = min(1, 15% / max(forecast, last month's vol)); rest in T-bills", C.accent4],
];
q.forEach((t, i) => card(s, 0.6 + i * 3.08, 1.5, 2.9, 3.9, t[0], t[1], t[2], "q" + i, 18));
s.addText("Out fast when either risk estimate rises, back in steps when both have fallen.", TXT({ x: 0.6, y: 5.8, w: 12.1, h: 0.6, fontSize: 22, italic: true, bold: true, color: C.accent1, objectName: "q-tag" }));

// ------------------------------------------------------------------ 4 professor
s = slide("CONTENT", "The story", "Your questions, our answers",
  "These are the six comments from the last review. Each has a slide later in the deck.");
table(s, [
  ["Your question", "Our answer", "Slide"],
  ["Look at sectors, not the whole market", "The selection runs inside 5 sectors; the crowd's dollar volume sets each budget", "7"],
  ["When to come back?", "Exposure returns only when measured AND forecast volatility both fall, in steps > 10 pts", "13"],
  ["Justify the indicators: math, market, risk", "Each indicator has a definition, a mechanism from the literature and a risk role; no tuned parameter added", "5"],
  ["Reason from bad periods; in-sample should behave well", "Every 2010–19 drawdown traced to its cause; in-sample Sharpe 1.12, MDD 13.6%", "11, 12"],
  ["Explain the reasons, not only the backtest", "Each change explained before its result; the one post-hoc rule is disclosed", "8–10"],
  ["Consistency, not surprise", "Lower drawdown than F3 in every long period; 80% of rolling years Sharpe ≥ 0.6", "10, 15"],
], { x: 0.6, y: 1.5, w: 12.1, colW: [3.8, 7.3, 1.0], fontSize: 16, rowH: 0.72 });

// ------------------------------------------------------------------ 5 theory
s = slide("CONTENT", "Foundation", "Every indicator: math, market, risk",
  "This answers 'not OK to say because it works in the backtest'. Each row is a reason that stands without our data.");
table(s, [
  ["Indicator", "Math", "Market (literature)", "Risk role"],
  ["Dollar volume (63 d)", "price × shares traded, one quarter", "attention is scarce; high volume precedes returns (Barber & Odean 2008; Gervais et al. 2001)", "the most liquid names: exit in a day at 10 bp"],
  ["Gross profitability", "gross profit / assets", "cleanest profit measure; predicts returns (Novy-Marx 2013)", "drops crowd names with no economic profit"],
  ["Low accruals", "earnings − cash flow, scaled", "cash-backed earnings persist (Sloan 1996)", "avoids earnings that reverse"],
  ["HRP weights", "correlation tree + recursive bisection", "co-moving names are one bet (López de Prado 2016)", "no group of names dominates the book"],
  ["HAR forecast", "log σ₂₁ ~ log σ₅, σ₂₁, σ₆₃", "volatility clusters and is forecastable (Corsi 2009; Moreira & Muir 2017)", "15% cap ≈ 95% one-day VaR ≤ 1.55%"],
], { x: 0.6, y: 1.5, w: 12.1, colW: [2.2, 2.7, 4.6, 2.6], fontSize: 15, rowH: 0.8 });

// ------------------------------------------------------------------ 6 rules
s = slide("CONTENT", "Foundation", "The rules: monthly book, daily risk",
  "Decide at 10:00 from yesterday's close, trade market-on-close, 10 bp per side on everything. No leverage, no shorts.");
const steps = [["1", "Sector budgets", "share of 5 sectors' dollar volume"], ["2", "15 slots", "largest remainder, ≥ 1 per sector"], ["3", "Rank candidates", "0.50 DV + 0.25 GP + 0.25 low accruals"], ["4", "Keep rule", "hold while in top 2 × slots"], ["5", "Weights", "√(DV × HRP), cap 20%"]];
steps.forEach((t, i) => {
  const x = 0.6 + i * 2.46;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.5, w: 2.26, h: 2.1, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: "step" + i });
  s.addText(t[0], TXT({ x: x + 0.15, y: 1.6, w: 0.6, h: 0.6, fontFace: "Cambria", fontSize: 28, bold: true, color: C.accent1, objectName: "stepn" + i }));
  s.addText([{ text: t[1], options: { bold: true, breakLine: true } }, { text: t[2], options: { fontSize: 13 } }], TXT({ x: x + 0.15, y: 2.25, w: 1.96, h: 1.3, fontSize: 15, objectName: "stept" + i }));
});
s.addText("Monthly: what to hold", TXT({ x: 0.6, y: 1.05, w: 6, h: 0.4, fontSize: 14, bold: true, color: C.accent5 }));
s.addText("Daily: how much to hold", TXT({ x: 0.6, y: 3.9, w: 6, h: 0.4, fontSize: 14, bold: true, color: C.accent5 }));
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 4.3, w: 12.1, h: 2.4, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: "daily" });
s.addText([
  { text: "exposure = min(1, 15% / max(HAR forecast, last-21-day volatility))", options: { bold: true, fontSize: 20, breakLine: true } },
  { text: "Scale down: any day either estimate rises.  Scale up: only when both have fallen.  Trade only if the change > 10 points.", options: { breakLine: true } },
  { text: "Stock exits: monthly, when it leaves the top 2 × slots of its sector.  Re-entry: the same rule as entry.  Idle money: BIL (T-bills)." },
], TXT({ x: 0.9, y: 4.5, w: 11.5, h: 2.0, fontSize: 15, paraSpaceAfter: 8 }));


// ------------------------------------------------------------------ 7 sectors
s = slide("CONTENT", "Foundation", "Sectors: the crowd sets the budgets",
  "The professor's first point. The same selection runs inside five sectors; each sector's budget is its share of the five sectors' dollar volume, with at least one name each. The final code records each sector's contribution every month.");
img(s, "sector_budget", 0.6, 1.3, 7.4, 3.6, "Monthly sector budgets 2000-2026");
table(s, [["Sector, 2010–19", "Avg budget", "Contribution*"]].concat(diag.sectors_is.map((r) => [r.sector, (100 * r.budget).toFixed(0) + "%", "+" + (100 * r.total).toFixed(0) + " pts"])),
  { x: 8.3, y: 1.4, w: 4.4, colW: [2.2, 1.0, 1.2], fontSize: 13 });
s.addText("* sum of monthly weight × return inside the stock book, before the volatility cap", TXT({ x: 8.3, y: 4.5, w: 4.4, h: 0.6, fontSize: 11, color: C.text2 }));
s.addText([
  { text: "Why sectors: rank like against like; no theme takes every slot (Ehsani, Harvey & Li 2023)", options: { bullet: true, breakLine: true } },
  { text: "Why these five: gross profitability is meaningful; profits least tied to credit and commodity cycles", options: { bullet: true, breakLine: true } },
  { text: "Why dollar-volume budgets: the budget moves when the money moves, e.g. technology " + diag.tech_min + "–" + diag.tech_max + "% of the budget over " + SPAN, options: { bullet: true } },
], TXT({ x: 0.6, y: 5.1, w: 12.1, h: 1.7, fontSize: 15, paraSpaceAfter: 6 }));

// ------------------------------------------------------------------ 7 HRP
s = slide("CONTENT", "Improvement: two ML risk models", "ML 1 · HRP: names that move together are one bet",
  "HRP learns a correlation tree from 252 days of returns and splits money between branches by inverse variance. Alone it turned the strategy defensive (68% in five quiet names at end-2019), so F5 takes the geometric mean with the attention weight: a name needs both attention and diversification value to be large.");
s.addText([
  { text: "1. Distance d = √((1 − ρ)/2), single-linkage tree", options: { breakLine: true } },
  { text: "2. Order names along the tree", options: { breakLine: true } },
  { text: "3. Split again and again; each half gets money ∝ 1 / its variance", options: { breakLine: true } },
  { text: "4. F5 weight = √(attention weight × HRP weight), cap 20%", options: { bold: true, breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "Why the geometric mean: HRP alone put 68% in WMT, PG, JNJ, NEE, MRK (end-2019) and turned the strategy defensive. The mean keeps the crowd's signal and adds diversification.", options: { fontSize: 14, color: C.text2 } },
], TXT({ x: 0.6, y: 1.5, w: 6.2, h: 4.6, fontSize: 17, paraSpaceAfter: 6 }));
stat(s, 7.3, 1.5, 2.6, diag.bets_f5_all.toFixed(1), "effective independent bets, F5 weights (monthly mean " + SPAN + ")", C.accent1, "b5");
stat(s, 10.1, 1.5, 2.6, diag.bets_f3_all.toFixed(1), "with F3's attention-only weights", C.accent2, "b3");
stat(s, 7.3, 3.9, 2.6, "13.6%", "max drawdown 2010–19 (F3 17.1%)", C.accent1, "m5");
stat(s, 10.1, 3.9, 2.6, (100 * diag.top_f5_all).toFixed(0) + "%", "average largest single weight (F3 " + (100 * diag.top_f3_all).toFixed(0) + "%)", C.accent1, "t5");

// ------------------------------------------------------------------ 8 HAR
s = slide("CONTENT", "Improvement: two ML risk models", "ML 2 · HAR: forecast the next month's risk",
  "Every day F5 regresses the book's next-21-day log volatility on its last week, month and quarter of log volatility, using only days whose target is already over. The maximum rule means the model can add caution but never remove F3's alarm. It was added after F5a lost 26.8% in Covid; it has no parameter and is disclosed.");
s.addText([
  { text: "log σ(next 21 d) = b₀ + b₁ log σ₅ + b₂ log σ₂₁ + b₃ log σ₆₃", options: { bold: true, fontSize: 20, breakLine: true } },
  { text: "Fitted every day by least squares on the book's own last 252 days (Corsi 2009). No future data: only days whose next 21 days are over.", options: { breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "After a calm spell: forecast > last month → F5 trims before the storm.", options: { breakLine: true } },
  { text: "After a spike: forecast < last month → used alone it stays invested too long.", options: { breakLine: true } },
  { text: "So the cap uses max(forecast, last month): the model may add caution, never remove it.", options: { bold: true, color: C.accent1 } },
], TXT({ x: 0.6, y: 1.5, w: 7.2, h: 4.8, fontSize: 16, paraSpaceAfter: 6 }));
table(s, [["Covid window, Feb–Jul 2020", "Max drawdown"], ["F3 (last month only)", "15.0%"], ["F5a (forecast only)", "26.8%"], ["F5 (max of the two)", "14.4%"], ["SPY", "33.7%"]],
  { x: 8.3, y: 1.6, w: 4.4, colW: [3.0, 1.4], fontSize: 15 });
s.addText("The one rule added after seeing a result; no parameter; both versions reported.", TXT({ x: 8.3, y: 4.3, w: 4.4, h: 1.0, fontSize: 13, italic: true, color: C.text2 }));

// ------------------------------------------------------------------ 9 F3 -> F5
s = slide("CONTENT", "Improvement: two ML risk models", "F3 → F5: lower drawdown in every period",
  "The Sharpe differences are not statistically distinguishable from zero (block bootstrap), so we do not claim a higher Sharpe. The claim is lower risk with the same engine, everywhere. The cost is return in crowd-led rallies, which the design predicts.");
s.addChart(pres.charts.BAR, [
  { name: "F3", labels: ["2000–09", "2010–19 (IS)", "2020–26", "OOS B 2022", "Covid 2020"], values: [48.5, 17.1, 20.2, 14.7, 15.0] },
  { name: "F5", labels: ["2000–09", "2010–19 (IS)", "2020–26", "OOS B 2022", "Covid 2020"], values: [39.9, 13.6, 19.5, 13.3, 14.4] },
], { x: 0.6, y: 1.4, w: 7.4, h: 5.3, barDir: "col", barGapWidthPct: 60, chartColors: [HEX.accent2, HEX.accent1],
  showTitle: true, title: "Maximum drawdown, %", titleFontSize: 14, titleColor: HEX.dk1, titleFontFace: "+mn-lt",
  showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 11, dataLabelColor: HEX.dk1, dataLabelFontFace: "+mn-lt",
  showLegend: true, legendPos: "t", legendFontSize: 12, legendFontFace: "+mn-lt", legendColor: HEX.dk1,
  catAxisLabelColor: "444444", valAxisLabelColor: "444444", catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", catAxisLabelFontSize: 11, valAxisLabelFontSize: 11,
  valGridLine: { color: "E6E6E6", size: 0.5 }, catGridLine: { style: "none" } });
table(s, [["Sharpe", "F3", "F5"], ["2010–19 (IS)", "1.07", "1.12"], ["2015–19", "0.96", "0.97"], ["2000–09", "0.10", "0.11"], ["2020–26", "1.07", "0.93"]],
  { x: 8.4, y: 1.5, w: 4.3, colW: [2.1, 1.1, 1.1], fontSize: 15 });
s.addText("F5 − F3 Sharpe, 95% bootstrap interval, 2010–19: +0.05 [−0.12, +0.22]. Not significant: our claim is lower risk, not higher Sharpe.", TXT({ x: 8.4, y: 4.4, w: 4.3, h: 1.6, fontSize: 14, color: C.text2 }));

// ------------------------------------------------------------------ 10 in-sample
s = slide("CONTENT", "In-sample 2010–2019", "In-sample: the market's return with ¾ of its risk",
  "2010–2019 is the in-sample period granted to our team. F5 earned 13.4% a year like SPY, with Sharpe 1.12 against 0.90, max drawdown 13.6% against 19.3%, beta 0.69 and alpha 3.7% a year.");
img(s, "equity_is", 0.6, 1.3, 7.6, 5.5, "Growth of 10 million, F5, F3 and SPY, 2010-2019, with drawdowns");
stat(s, 8.6, 1.3, 2.0, "1.12", "Sharpe (SPY 0.90)", C.accent1, "is1");
stat(s, 10.7, 1.3, 2.0, "13.6%", "max drawdown (SPY 19.3%)", C.accent1, "is2");
stat(s, 8.6, 3.1, 2.0, "0.72%", "daily vol (guide < 1%)", C.accent1, "is3");
stat(s, 10.7, 3.1, 2.0, "1.2%", "daily 95% VaR", C.accent1, "is4");
stat(s, 8.6, 4.9, 2.0, "+3.7%", "annual alpha, beta 0.69", C.accent1, "is5");
stat(s, 10.7, 4.9, 2.0, "65%", "positive months", C.accent1, "is6");

// ------------------------------------------------------------------ 11 bad periods
s = slide("CONTENT", "In-sample 2010–2019", "Reasoning from the bad periods",
  "Every deep drawdown is a market-wide sell-off, not a stock accident; the cap acts within days each time; F5 recovers faster than F3 because it entered 2018 smaller. F3's 2012 Apple drawdown (20% weight) is gone: F5 held 9.4%.");
table(s, [
  ["Peak → trough", "Cause", "F5 depth / months", "F3", "SPY", "F5 cut on → back on"],
  ["Aug 2018 → Dec 2018", "Fed tightening, trade war; crowd tech leaders fell most", "13.6% / 7.9", "17.1% / 13.6", "19.4%", "17 Oct → 6 Feb 2019 (low 45%)"],
  ["Jul 2015 → Aug 2015", "China devaluation, then oil collapse", "12.9% / 8.3", "14.1% / 11.6", "12.9%", "25 Aug → 8 Oct (low 55%)"],
  ["Apr 2010 → Jul 2010", "Flash Crash, euro debt crisis", "11.0% / 5.3", "10.5%", "15.7%", "11 May → 7 Jul (low 62%)"],
  ["Jul 2011 → Aug 2011", "US downgrade, euro crisis", "11.0% / 5.7", "11.3% / 5.8", "18.7%", "9 Aug → 29 Dec (low 42%)"],
  ["Jan 2018 → Apr 2018", "Volatility shock, Facebook data scandal, tariffs", "10.5% / 7.1", "10.9% / 5.9", "10.1%", "6 Feb → 30 May (low 36%)"],
], { x: 0.6, y: 1.5, w: 12.1, colW: [2.1, 3.7, 1.7, 1.4, 0.9, 2.3], fontSize: 15, rowH: 0.62 });
s.addText("No drawdown comes from a single stock: the name cap and HRP stop that. F3's 2012 Apple drawdown (Apple at the 20% cap) is not among F5's five deepest.", TXT({ x: 0.6, y: 5.6, w: 12.1, h: 0.9, fontSize: 15, italic: true, color: C.text2 }));

// ------------------------------------------------------------------ 12 covid
s = slide("CONTENT", "Risk management", "When to come back: Covid 2020",
  "Exposure falls as either estimate rises and returns only when both have fallen. The HAR forecast was too low in March 2020; the maximum keeps the measured alarm. Cost: late re-entry in a V-shaped recovery (F5 +10.9% from the low vs SPY +47.1%).");
img(s, "covid_reentry", 0.6, 1.2, 7.0, 5.75, "Covid window: returns, volatility estimates and exposure");
table(s, [["Date", "Exposure"], ["21 Feb (peak)", "100%"], ["28 Feb", "65%"], ["20 Mar", "20%"], ["1 Apr (lowest)", "16%"], ["7 May", "52%"], ["3 Jun (back)", "95%"]],
  { x: 8.0, y: 1.3, w: 4.7, colW: [2.9, 1.8], fontSize: 14 });
s.addText([
  { text: "To the 23 Mar low: F5 −11.5%, SPY −30.3%", options: { bold: true, breakLine: true } },
  { text: "Low to end of July: F5 +10.9%, SPY +47.1%", options: { breakLine: true } },
  { text: "A rule that waits for evidence comes back late in a V. We accept it: coming back on a guess is not a rule.", options: { fontSize: 13, color: C.text2 } },
], TXT({ x: 8.0, y: 4.6, w: 4.7, h: 2.1, fontSize: 15, paraSpaceAfter: 6 }));

// ------------------------------------------------------------------ 13 risk layers
s = slide("CONTENT", "Risk management", "Seven risk layers, one per risk",
  "The volatility cap is our VaR limit: a 15% forecast volatility caps forecast 95% one-day VaR at about 1.55% of equity. We use it instead of a stop-loss: stops help only when losses trend (Kaminski and Lo 2014), and crowd sell-offs usually rebound.");
table(s, [
  ["Risk", "Layer", "Limit"],
  ["One stock", "name cap", "≤ 20% of the book"],
  ["Co-moving group", "HRP weights", "one group, one risk budget"],
  ["One sector", "dollar-volume budgets", "≥ 1 name in each of 5 sectors"],
  ["Book volatility (VaR)", "HAR cap", "forecast vol ≤ 15% ⇒ 95% 1-day VaR ≤ ~1.55%"],
  ["Fast crash", "max(forecast, σ₂₁)", "the model can only add caution"],
  ["Leverage / shorts", "none", "exposure ≤ 100%"],
  ["Liquidity", "most traded stocks only", "exit in a day at 10 bp"],
], { x: 0.6, y: 1.5, w: 7.6, colW: [2.3, 2.4, 2.9], fontSize: 15, rowH: 0.6 });
s.addText("Why no stop-loss", TXT({ x: 8.6, y: 1.4, w: 4.1, h: 0.5, fontSize: 20, bold: true, fontFace: "Cambria" }));
s.addText([
  { text: "Stops help only when losses trend (Kaminski & Lo 2014); crowd sell-offs usually rebound.", options: { bullet: true, breakLine: true } },
  { text: "The cap is a stop on risk, not price: it acts before the loss and has a built-in way back.", options: { bullet: true, breakLine: true } },
  { text: "A drawdown limit needs two tuned numbers (how deep, when back); only the backtest could set them.", options: { bullet: true } },
], TXT({ x: 8.6, y: 2.0, w: 4.1, h: 4.4, fontSize: 15, paraSpaceAfter: 10 }));

// ------------------------------------------------------------------ 14 consistency
s = slide("CONTENT", "Consistency", "Consistency, not surprise",
  "Over 12-month windows ending 2011–2019, F5 is above the 0.6 Sharpe guideline 80% of the time, F3 71%, SPY 68%. One losing year in ten, the smallest of the three in 2018.");
img(s, "rolling_sharpe", 0.6, 1.3, 8.2, 3.6, "Rolling 12-month Sharpe 2001-2026");
stat(s, 9.2, 1.3, 3.5, "80%", "of rolling years with Sharpe ≥ 0.6 in-sample (F3 71%, SPY 68%)", C.accent1, "c1");
stat(s, 9.2, 3.2, 3.5, "9 / 10", "positive years 2010–19; worst −4.1% (2018)", C.accent1, "c2");
const yr = fs.readFileSync(DATA("yearly.csv"), "utf8").trim().split(/\r?\n/).map((l) => l.split(","));
const hdr = yr[0]; const col = (k) => hdr.indexOf(k);
const yrs = yr.slice(1).filter((r) => +r[0] >= 2010 && +r[0] <= 2019);
s.addChart(pres.charts.BAR, ["F5", "F3", "SPY"].map((k) => ({ name: k, labels: yrs.map((r) => r[0]), values: yrs.map((r) => Math.round(1000 * +r[col(k)]) / 10) })),
  { x: 0.6, y: 5.0, w: 12.1, h: 1.95, barDir: "col", barGapWidthPct: 40, chartColors: [HEX.accent1, HEX.accent2, HEX.accent5],
    showTitle: false, showLegend: true, legendPos: "r", legendFontSize: 11, legendFontFace: "+mn-lt", legendColor: HEX.dk1,
    catAxisLabelColor: "444444", valAxisLabelColor: "444444", catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", catAxisLabelFontSize: 10, valAxisLabelFontSize: 10,
    valGridLine: { color: "E6E6E6", size: 0.5 }, catGridLine: { style: "none" }, valAxisTitle: "year %", showValAxisTitle: true, valAxisTitleFontSize: 10, valAxisTitleColor: "444444" });

// ------------------------------------------------------------------ 15 OOS
s = slide("CONTENT", "Out of sample", "Out-of-sample and stress windows (same parameters)",
  "Each window from cash. F5 beats SPY in all three OOS windows and loses less than SPY's drawdown everywhere except OOS C. The 10% drawdown and 4-month guides are not met in 2022, Covid and 2025, nor in-sample (13.6%): meeting them would mean holding about half the stocks and half the return.");
table(s, [
  ["Window", "F5 return", "SPY", "F5 Sharpe", "F5 MDD", "SPY MDD", "Daily vol", "Guides met"],
  ["IS 2015–2019", "+75.3%", "+72.8%", "0.97", "13.6%", "19.3%", "0.71%", "Sharpe, vol"],
  ["OOS A 2024 H1", "+30.4%", "+15.5%", "3.73", "4.5%", "5.4%", "0.83%", "all four"],
  ["OOS B Apr–Sep 2022", "−13.0%", "−20.2%", "−2.15", "13.3%", "21.1%", "0.82%", "vol"],
  ["OOS C May–Oct 2026", "+13.6%", "+5.7%", "1.75", "7.2%", "4.5%", "0.81%", "all four"],
  ["Covid Feb–Jul 2020", "−1.9%", "+2.5%", "−0.14", "14.4%", "33.7%", "1.17%", "return > −15%"],
  ["Liberation Day 2025 H1", "−1.5%", "+6.0%", "−0.38", "14.6%", "18.8%", "1.01%", "return > −15%"],
], { x: 0.6, y: 1.5, w: 12.1, colW: [2.6, 1.3, 1.1, 1.3, 1.2, 1.3, 1.3, 2.0], fontSize: 16, rowH: 0.52 });
s.addText("Inside the long runs (not from cash) both stress windows end slightly positive: Covid +0.6%, 2025 H1 +0.1%.", TXT({ x: 0.6, y: 5.6, w: 12.1, h: 0.8, fontSize: 15, italic: true, color: C.text2 }));

// ------------------------------------------------------------------ 16 longer horizon
s = slide("CONTENT", "Out of sample", "A longer horizon and other regimes",
  "Bonus criterion: other regimes. 2000–09 (top 500 universe because index membership is unavailable): F5 lost less than F3 and SPY. 2020–26: a crowd-led rally where F5 gives up return to F3 for lower drawdown, and still beats SPY.");
img(s, "equity_bear", 0.6, 1.3, 7.4, 5.5, "2000-2009 growth of 10 million: F5, F3, B4, G2 and SPY");
table(s, [["", "2000–09", "2020–26"], ["F5 return / yr", "+1.1%", "+15.7%"], ["SPY return / yr", "−1.0%", "+14.4%"], ["F5 Sharpe (F3, SPY)", "0.11 (0.10, 0.04)", "0.93 (1.07, 0.63)"], ["F5 max DD", "39.9%", "19.5%"], ["F3 max DD", "48.5%", "20.2%"], ["SPY max DD", "55.2%", "33.7%"]],
  { x: 8.3, y: 1.4, w: 4.4, colW: [1.8, 1.3, 1.3], fontSize: 13 });
s.addText("A long-only book cannot make money in a decade the market loses twice; it can lose less.", TXT({ x: 8.3, y: 5.0, w: 4.4, h: 1.2, fontSize: 14, italic: true, color: C.text2 }));

// ------------------------------------------------------------------ 17 PCA
s = slide("CONTENT", "Discussion and future route", "PCA: in a panic, the crowd moves as one",
  "Reporting only, not a trading rule. The first principal component of the 100 most traded stocks explains more of their co-movement in panic months. That is when diversification inside the long book fails and why a hedge or short leg would be needed in a true bear market.");
img(s, "pca_bets", 0.6, 1.3, 7.6, 5.5, "PC1 share of the crowd's correlation and effective bets of the book, 2000-2026");
stat(s, 8.6, 1.4, 2.0, (100 * diag.pc1_panic).toFixed(0) + "%", "PC1 share in panic months", C.accent4, "p1");
stat(s, 10.7, 1.4, 2.0, (100 * diag.pc1_calm).toFixed(0) + "%", "in calm months", C.accent5, "p2");
s.addText([
  { text: "When the crowd panics, one factor (the market) explains much more of every stock's move.", options: { bullet: true, breakLine: true } },
  { text: "Diversification inside a long book shrinks exactly when it is needed: the cap must cut the whole book.", options: { bullet: true, breakLine: true } },
  { text: "This is why the next step is the short side, not more longs.", options: { bullet: true } },
], TXT({ x: 8.6, y: 3.4, w: 4.1, h: 3.3, fontSize: 15, paraSpaceAfter: 8 }));

// ------------------------------------------------------------------ 18 the opposite side
s = slide("CONTENT", "Discussion and future route", "The opposite side: short attention without support",
  "Perhaps this works well in a bear market, but we are not using it: the data period is dominated by V-shaped recoveries, where a short leg pays for insurance never claimed, and with one bust caught and one missed we are not sure how to judge it. It is the future route; a faster fundamental signal such as analyst revisions is the next test.");
table(s, [
  ["Version", "Short leg on when", "2010–19 Sharpe / MDD", "2000–09 Sharpe / MDD", "Bust years"],
  ["F5 (main)", "never", "1.12 / 13.6%", "0.11 / 39.9%", "2002 −14.8%, 2008 −19.5%"],
  ["B3", "always, 30% of the book", "1.06 / 15.7%", "−0.09 / 49.9%", "2002 −14.2%, 2008 −23.2%"],
  ["B4", "every panic, beta-sized", "0.87 / 17.4%", "0.31 / 32.2%", "2002 −1.9%, 2008 +4.5%"],
  ["G2 (Round 14)", "panic AND crowd earnings falling", "1.08 / 16.6%", "0.15 / 42.0%", "2002 +3.2%, 2008 −22.8%"],
], { x: 0.6, y: 1.4, w: 12.1, colW: [1.8, 3.2, 2.3, 2.3, 2.5], fontSize: 15, rowH: 0.5 });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 4.3, w: 12.1, h: 2.45, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: "future" });
s.addText([
  { text: "Perhaps it works well in a bear market. ", options: { bold: true } },
  { text: "We are not using it because our data period is dominated by V-shaped recoveries (2010, 2011, 2015, 2018, 2020, 2025), where a short leg pays for insurance never claimed. With one bust caught (2002) and one missed (2008, earnings filed too late), we are not sure how to judge it yet.", options: { breakLine: true } },
  { text: "Future route: a faster fundamental signal (analyst earnings revisions) to time the short leg.", options: { bold: true, color: C.accent1 } },
], TXT({ x: 0.9, y: 4.45, w: 11.5, h: 2.2, fontSize: 18, paraSpaceAfter: 10 }));

// ------------------------------------------------------------------ 19 live
s = slide("CONTENT", "Conclusion", "Why it may work live, and what could break it",
  "Four structural reasons; three named risks. The ML is refitted daily on the strategy's own last year, so nothing learned in the backtest is carried into live trading.");
card(s, 0.6, 1.4, 5.95, 4.4, "Why it may work live", [
  { text: "Attention is scarce; accruals reverse; volatility clusters: structural, not fitted", options: { bullet: true, breakLine: true } },
  { text: "HRP and HAR refit every day on the last 252 days: no coefficient from the backtest", options: { bullet: true, breakLine: true } },
  { text: "Learning risk generalises; learning returns failed in our tests (A2–A5)", options: { bullet: true, breakLine: true } },
  { text: "Most liquid US stocks, monthly, market-on-close: live fills ≈ backtest", options: { bullet: true } },
], C.accent3, "live", 19);
card(s, 6.75, 1.4, 5.95, 4.4, "What could break it", [
  { text: "A long bear market led by the crowd's own names (2000–02): F5 loses less, not nothing", options: { bullet: true, breakLine: true } },
  { text: "Attention stops carrying information (volume dominated by passive flows)", options: { bullet: true, breakLine: true } },
  { text: "Very fast V-shaped crashes: any evidence-based rule re-enters late", options: { bullet: true } },
], C.accent2, "risk", 19);
s.addText("We report these risks rather than tune them away.", TXT({ x: 0.6, y: 6.05, w: 12.1, h: 0.6, fontSize: 20, italic: true, bold: true, color: C.accent1, objectName: "risk-tag" }));

// ------------------------------------------------------------------ 20 code
s = slide("CONTENT", "Conclusion", "Code on QuantConnect: one file, verified",
  "The final file was written from the delivered F3 file plus the two ML functions and reporting diagnostics, then checked against the research engine day by day: zero difference.");
s.addText([
  { text: "Project: Math585 F5 Final (Attention DV, HRP, HAR), id 40728674", options: { bold: true, breakLine: true } },
  { text: "main.py, about 820 lines, laid out like the report: parameters with reasons → ML 1 hrp_weights → ML 2 har_forecast → fundamentals and sectors → algorithm (universe, daily driver, monthly book, cap, orders, report)", options: { breakLine: true } },
  { text: "No parameters needed: runs 2010–2019, S&P 500, USD 10M; start / end / universe select the other periods", options: { breakLine: true } },
  { text: "Look-ahead control: signals from yesterday's close; fundamentals after filing; HAR fit only on finished targets", options: { breakLine: true } },
  { text: "Verified day by day against the tested F5 runs: identical returns and exposure (max difference 0) in every run checked", options: { bold: true, color: C.accent1 } },
], TXT({ x: 0.6, y: 1.5, w: 7.6, h: 5.2, fontSize: 17, paraSpaceAfter: 12 }));
stat(s, 8.8, 1.5, 3.9, "0", "largest daily difference in return or exposure vs the tested F5 runs", C.accent1, "v1");
const L00 = fs.existsSync(path.join(ROOT, "final_f5", "data", "raw", "final_L00.json"));
stat(s, 8.8, 3.4, 3.9, L00 ? "8 runs" : "7 runs", L00 ? "verified: 2000–09, 2010–19, 2020–26 and the five course windows" : "verified: 2010–19, 2020–26 and the five course windows (2000–09 still running)", C.accent1, "v2");
stat(s, 8.8, 5.2, 3.9, "~820", "lines in one main.py, in the same order as the report", C.accent1, "v3");

// ------------------------------------------------------------------ 21 conclusion
s = slide("DARK_TITLE", "Conclusion", "Attention picks, fundamentals check, ML sizes",
  "Close on the one-sentence story and the in-sample numbers. Invite questions on the future route.");
s.addText([
  { text: "In-sample 2010–2019: Sharpe 1.12 vs SPY 0.90 · max drawdown 13.6% vs 19.3% · daily vol 0.72% · 95% VaR 1.2%", options: { breakLine: true } },
  { text: "Lower drawdown than F3 in every long period; 80% of rolling years with Sharpe ≥ 0.6", options: { breakLine: true } },
  { text: "Next: the opposite side, a short leg on attention without support, timed by a faster fundamental signal", options: { breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "Thank you. Questions?", options: { bold: true, fontSize: 24 } },
], { placeholder: "body" });

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT, n, "slides");
})();
