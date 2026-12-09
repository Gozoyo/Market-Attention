// Builds Math585_F5_Final_Presentation.pptx: plain names (our strategy / baseline / S&P 500), few words, charts first.
// Run: NODE_PATH=<node_modules with pptxgenjs> node build_deck.js <path to the pptx skill's apply_theme.js>
// Charts: DECK=1 python ../final_f5/analysis/charts.py writes the slide versions into ./figures.
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.argv[2]);

const ROOT = path.resolve(__dirname, "..");
const FIG = (n) => path.join(__dirname, "figures", n + ".png");
const DATA = (n) => path.join(ROOT, "final_f5", "data", n);
const OUT = path.join(__dirname, "Math585_F5_Final_Presentation.pptx");
const diag = JSON.parse(fs.readFileSync(DATA("diagnostics_summary.json"), "utf8"));
const SPAN = diag.periods[0].slice(0, 4) + "–" + diag.periods[diag.periods.length - 1].slice(-2);
const L00 = fs.existsSync(path.join(ROOT, "final_f5", "data", "raw", "final_L00.json"));

const THEME = {
  name: "Market Attention", headFontFace: "Calibri", bodyFontFace: "Calibri",
  colors: { dk1: "1A1A1A", lt1: "FFFFFF", dk2: "555555", lt2: "F3F5F8", accent1: "257DE0", accent2: "F47230",
            accent3: "00B894", accent4: "6A4CE2", accent5: "8C8C8C", accent6: "F2A600", hlink: "257DE0", folHlink: "6A4CE2" },
};
const HEX = THEME.colors;
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Follow the Market's Attention";
pres.author = "Math 585 team";
const C = pres.SchemeColor;

// ------------------------------------------------------------------ layouts: white, one accent line, nothing else
pres.defineSlideMaster({
  title: "COVER", background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.9, y: 1.9, w: 11.5, h: 1.5, fontSize: 46, bold: true, color: C.text1, valign: "bottom", align: "left" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.9, y: 3.8, w: 11.5, h: 2.8, fontSize: 20, color: C.text2, valign: "top", align: "left" }, text: "" } },
    { line: { x: 0.95, y: 3.6, w: 1.2, h: 0, line: { color: C.accent1, width: 3 } } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: C.background1 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.8, fontSize: 30, bold: true, color: C.text1, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
});

pres.defineSlideMaster({
  title: "DIVIDER", background: { color: C.background2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.9, y: 2.4, w: 11.5, h: 1.2, fontSize: 40, bold: true, color: C.text1, valign: "bottom", align: "left" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.9, y: 3.8, w: 11.5, h: 2.4, fontSize: 20, color: C.text2, valign: "top", align: "left" }, text: "" } },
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
const TXT = (o) => Object.assign({ isTextBox: true, fontFace: "Calibri", fontSize: 18, color: C.text1, valign: "top", margin: 0.05 }, o);
const note = (s, text, y = 6.45) => s.addText(text, TXT({ x: 0.6, y, w: 12.1, h: 0.5, fontSize: 16, color: C.text2, objectName: "takeaway" }));
const big = (s, x, y, w, num, label, color, id) => {
  s.addText(num, TXT({ x, y, w, h: 0.85, fontSize: 40, bold: true, color, objectName: id + "-n" }));
  s.addText(label, TXT({ x, y: y + 0.85, w, h: 0.7, fontSize: 14, color: C.text2, objectName: id + "-l" }));
};
const box = (s, x, y, w, h, id) => s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: id });

function table(s, rows, opts) {
  const head = rows[0].map((t) => ({ text: t, options: { bold: true, color: C.text1, fill: { color: C.background2 } } }));
  const body = rows.slice(1).map((r) => r.map((t) => ({ text: String(t) })));
  s.addTable([head].concat(body), Object.assign({ fontFace: "Calibri", fontSize: 15, color: C.text1,
    border: [{ type: "none" }, { type: "none" }, { type: "solid", pt: 0.75, color: "DDDDDD" }, { type: "none" }], valign: "middle", margin: 0.07 }, opts));
}
function img(s, name, x, y, w, h, alt) {
  s.addImage({ path: FIG(name), x, y, w, h, altText: alt, sizing: { type: "contain", w, h } });
}
// a quiet native bar chart
function bars(s, series, opt) {
  s.addChart(pres.charts.BAR, series, Object.assign({
    barDir: "col", barGapWidthPct: 55, chartColors: [HEX.accent1, HEX.accent2, HEX.accent5, HEX.accent3, HEX.accent4],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 12, dataLabelColor: HEX.dk1, dataLabelFontFace: "+mn-lt", dataLabelFormatCode: "0.0",
    showLegend: series.length > 1, legendPos: "t", legendFontSize: 13, legendFontFace: "+mn-lt", legendColor: HEX.dk1,
    catAxisLabelColor: "555555", valAxisLabelColor: "777777", catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 13, valAxisLabelFontSize: 11, valGridLine: { color: "EEEEEE", size: 0.5 }, catGridLine: { style: "none" },
    showTitle: false,
  }, opt));
}
const chartTitle = (t) => ({ showTitle: true, title: t, titleFontSize: 14, titleColor: HEX.dk2, titleFontFace: "+mn-lt" });
const OURS = "Our strategy", BASE = "Baseline", SPX = "S&P 500";

// a divider: part number above the title, keywords below
function divider(section, num, title, keywords, notes) {
  const s = slide("DIVIDER", section, title, notes);
  s.addText("PART " + num, TXT({ x: 0.9, y: 1.7, w: 6, h: 0.6, fontSize: 18, bold: true, color: C.accent1, objectName: "part" }));
  s.addText(keywords, { placeholder: "body" });
  return s;
}

// ------------------------------------------------------------------ cover
let s = slide("COVER", "Opening", "Follow the Market's Attention",
  "One sentence: buy what the market trades most, if the business really earns money; two risk models decide how much to hold. US large caps; idle money in T-bills.");
s.addText([
  { text: "Buy what the market trades most, if the business earns it.", options: { breakLine: true } },
  { text: "HRP and a HAR volatility forecast decide how much to hold.", options: { breakLine: true } },
  { text: " ", options: { breakLine: true, fontSize: 12 } },
  { text: "Zhengyue Guo · Haici Song · Ethan Cheng · Advait Bhaskar Pandit", options: { breakLine: true, fontSize: 16 } },
  { text: "Math 585 Final Project · Duke University · December 2026", options: { fontSize: 16 } },
], { placeholder: "body" });

// ------------------------------------------------------------------ team
s = slide("CONTENT", "Opening", "Team roles", "Roles as agreed by the team.");
[["Zhengyue Guo", "ML Method, Risk Control", "HRP weights, HAR volatility forecast, re-entry rule, code verification"],
 ["Haici Song", "Long Strategy and testing", "stock selection: dollar volume, profitability, accruals, sectors; long-side tests"],
 ["Ethan Cheng", "Short-Long and testing", "short-leg and hedge designs, panic and earnings-regime tests"],
 ["Advait Bhaskar Pandit", "Reasoning and test Supporting", "literature behind each indicator, parameter reasoning, test support"]].forEach((t, i) => {
  const y = 1.5 + i * 1.3;
  s.addText(t[0], TXT({ x: 0.6, y, w: 3.6, h: 0.5, fontSize: 22, bold: true, objectName: "name" + i }));
  s.addText(t[1], TXT({ x: 4.3, y, w: 8.4, h: 0.5, fontSize: 22, bold: true, color: C.accent1, objectName: "role" + i }));
  s.addText(t[2], TXT({ x: 4.3, y: y + 0.5, w: 8.4, h: 0.5, fontSize: 15, color: C.text2, objectName: "desc" + i }));
});

// ------------------------------------------------------------------ roadmap
s = slide("CONTENT", "Opening", "The talk in four parts",
  "The whole talk follows one logic: pick the stocks the market's attention points to, check the business, size the risk, then discuss the opposite side and how we got here.");
[["1", "Picking the stocks", "Dollar volume · Gross profitability · Accruals · Five sectors · PCA themes", "including the designs we tried"],
 ["2", "Setting the weights", "HRP · HAR volatility forecast · 15% volatility target", "the two tools we apply, and the results"],
 ["3", "The short side", "PCA · Always-on short · Panic hedge · Bust hedge", "when shorting helps, and when it hurts"],
 ["4", "How the strategy evolved", "14 rounds of research", "what each step added and taught us"]].forEach((t, i) => {
  const x = 0.6 + i * 3.08;
  box(s, x, 1.5, 2.9, 4.3, "part" + i);
  s.addText(t[0], TXT({ x: x + 0.25, y: 1.7, w: 1, h: 0.8, fontSize: 40, bold: true, color: C.accent1, objectName: "pn" + i }));
  s.addText([{ text: t[1], options: { bold: true, fontSize: 21, breakLine: true } }, { text: t[2], options: { breakLine: true, color: C.accent1 } }, { text: t[3], options: { color: C.text2 } }],
    TXT({ x: x + 0.25, y: 2.6, w: 2.45, h: 3.1, fontSize: 16, paraSpaceAfter: 10, objectName: "pt" + i }));
});


// ================================================================== PART 1: stocks
divider("Part 1 · Picking the stocks", 1, "Picking the stocks",
  "Dollar volume · Gross profitability · Accruals · Five sectors · PCA themes\nWhere is the money, and does the business deserve it?",
  "Part 1 answers which 15 stocks we hold. The market's attention (dollar volume) finds the candidates; two accounting checks keep only businesses with real, cash-backed profits; five sectors keep one theme from taking every slot.");

s = slide("CONTENT", "Part 1 · Picking the stocks", "Three indicators: math, market, risk",
  "Not 'it worked in the backtest': each row has a reason that stands without our data. In Round 6, adding the two accounting checks beat dollar volume alone in all four test periods; shuffling the quality ranks at random did as well only 5.5% of the time.");
table(s, [
  ["Indicator", "Math", "Market reason", "Risk role", "Weight"],
  ["Dollar volume", "price × shares traded, 63-day average", "attention leads returns (Barber & Odean 2008; Gervais et al. 2001)", "most liquid: exit in a day", "50%"],
  ["Gross profitability", "gross profit ÷ total assets", "real profit predicts returns (Novy-Marx 2013)", "drops hype without profit", "25%"],
  ["Low accruals", "(net income − operating cash flow) ÷ assets", "cash-backed earnings persist (Sloan 1996)", "avoids earnings that reverse", "25%"],
], { x: 0.6, y: 1.5, w: 12.1, colW: [2.2, 3.0, 3.9, 2.2, 0.8], fontSize: 16, rowH: 0.95 });
note(s, "Adding the two checks beat dollar volume alone in all four test periods (Round 6; random ranks did as well only 5.5% of the time).", 5.6);

s = slide("CONTENT", "Part 1 · Picking the stocks", "The selection rule, every month",
  "Decide at 10:00 from yesterday's close; trade at the close; 10 bp per side.");
[["Sector budgets", "each sector's share of the five sectors' dollar volume"], ["15 slots", "split by budget, at least 1 per sector"], ["Candidates", "about 3 per slot: the sector's most traded"], ["Rank", "0.50 dollar volume + 0.25 profitability + 0.25 low accruals"], ["Keep rule", "hold while in the sector's top 2 × slots"]].forEach((t, i) => {
  const x = 0.6 + i * 2.46;
  box(s, x, 1.6, 2.26, 3.3, "step" + i);
  s.addText(String(i + 1), TXT({ x: x + 0.15, y: 1.7, w: 0.6, h: 0.6, fontSize: 28, bold: true, color: C.accent1 }));
  s.addText([{ text: t[0], options: { bold: true, fontSize: 21, breakLine: true } }, { text: t[1], options: { fontSize: 17, color: C.text2 } }],
    TXT({ x: x + 0.15, y: 2.4, w: 1.96, h: 2.4, objectName: "stept" + i }));
  if (i < 4) s.addText("›", TXT({ x: x + 2.23, y: 2.9, w: 0.25, h: 0.6, fontSize: 24, color: C.accent5, align: "center", margin: 0 }));
});
s.addText([{ text: "Exit: ", options: { bold: true } }, { text: "a stock leaves when it falls out of its sector's top 2 × slots.   " },
  { text: "Re-entry: ", options: { bold: true } }, { text: "the same rule as entry, at the next monthly rebalance." }],
  TXT({ x: 0.6, y: 5.4, w: 12.1, h: 0.9, fontSize: 19 }));

s = slide("CONTENT", "Part 1 · Picking the stocks", "Five sectors: the money sets each budget",
  "The professor's first point. Technology, communication services, healthcare, consumer defensive and utilities: sectors where gross profitability is meaningful and profits are least tied to credit and commodity cycles. Each budget is the sector's share of dollar volume. All five added return in-sample.");
img(s, "sector_budget", 0.6, 1.3, 7.2, 4.5, "Monthly sector budgets");
bars(s, [{ name: "Return added", labels: diag.sectors_is.map((r) => r.sector.replace("Communication Services", "Comm. services").replace("Consumer Defensive", "Staples")),
  values: diag.sectors_is.map((r) => Math.round(1000 * r.total) / 10) }],
  Object.assign({ x: 8.1, y: 1.3, w: 4.6, h: 4.5, barDir: "bar", chartColors: [HEX.accent1], showLegend: false, catAxisLabelFontSize: 12 }, chartTitle("Return added 2010–19, points")));
note(s, "Technology's budget moved between " + diag.tech_min + "% and " + diag.tech_max + "% (" + SPAN + "): the budget follows the money.", 6.1);

s = slide("CONTENT", "Part 1 · Picking the stocks", "What we tried for picking stocks",
  "All on 2010–2019 with the same weights and volatility cap. Sector designs from Round 9; machine-learning selection from Rounds 10–11. Learning which stocks will rise did not work; the five-sector design was the best and is what we keep. Its 2020–26 results were visible when we chose it; we disclose that.");
const TRY = [["One pool of the 50 most traded, no sectors", 0.96], ["All 11 sectors", 0.98], ["5 sectors, 20 stocks", 1.06], ["5 sectors, sized by all 3 indicators", 1.02],
  ["PCA themes instead of sectors (best of 3)", 0.84], ["ML: ridge ranking of next-month returns", 0.92], [SPX, 0.90], ["Chosen: 5 sectors, 15 stocks", 1.07]];
bars(s, [{ name: "Sharpe 2010–19", labels: TRY.map((t) => t[0]), values: TRY.map((t) => t[1]) }],
  Object.assign({ x: 0.6, y: 1.3, w: 8.2, h: 5.4, barDir: "bar", showLegend: false, dataLabelFormatCode: "0.00", catAxisLabelFontSize: 13, valAxisMinVal: 0,
    chartColors: [HEX.accent5, HEX.accent5, HEX.accent5, HEX.accent5, HEX.accent4, HEX.accent4, "C8C8C8", HEX.accent1] }, chartTitle("Sharpe ratio 2010–2019")));
s.addText([
  { text: "Sectors beat one pool", options: { bold: true, breakLine: true } },
  { text: "one pool put 52% in seven tech giants", options: { color: C.text2, breakLine: true } },
  { text: "Five sectors beat eleven", options: { bold: true, breakLine: true } },
  { text: "eleven ends up close to the index", options: { color: C.text2, breakLine: true } },
  { text: "ML for picking failed", options: { bold: true, breakLine: true } },
  { text: "40 names a month carry little signal; an ElasticNet sector model also learned nothing", options: { color: C.text2 } },
], TXT({ x: 9.1, y: 1.5, w: 3.6, h: 5.0, fontSize: 16, paraSpaceAfter: 6 }));

s = slide("CONTENT", "Part 1 · Picking the stocks", "A flexible alternative: PCA themes instead of fixed sectors",
  "Round 11. We wanted sectors that adapt to the market instead of a fixed list. Take the 100 most traded stocks, remove the first principal component (the market's common move), and group what is left by co-movement into six themes (Ward clustering, refit monthly). Then pick inside each theme as before. The themes made sense (technology, healthcare, financials, energy, materials, industrials), but every budget rule did worse than five fixed sectors with dollar-volume budgets. Flexible themes drift into banks, energy and materials: the cycles our five sectors avoid.");
[["1", "100 most traded", "all sectors, 252 days of returns"], ["2", "Remove PC1", "take out the market's common move"], ["3", "6 themes", "group what is left by co-movement"], ["4", "Budget, then pick", "3 budget rules tested; same stock ranking"]].forEach((t, i) => {
  const y = 1.4 + i * 1.2;
  box(s, 0.6, y, 4.3, 1.05, "pstep" + i);
  s.addText(t[0], TXT({ x: 0.75, y: y + 0.17, w: 0.5, h: 0.7, fontSize: 26, bold: true, color: C.accent4 }));
  s.addText([{ text: t[1], options: { bold: true, breakLine: true } }, { text: t[2], options: { color: C.text2, fontSize: 14 } }],
    TXT({ x: 1.3, y: y + 0.12, w: 3.5, h: 0.85, fontSize: 17, objectName: "pstept" + i }));
});
const PV = ["PCA themes, risk budgets", "PCA themes, dollar-volume budgets", "PCA themes, √(volume × risk) budgets", "5 sectors, dollar-volume budgets (chosen)"];
const PCOL = [HEX.accent4, HEX.accent4, HEX.accent4, HEX.accent1];
[["Annual return, %", [9.9, 10.3, 10.3, 14.4], "0.0"], ["Sharpe", [0.76, 0.77, 0.84, 1.07], "0.00"], ["Max drawdown, %", [19.7, 17.0, 17.4, 17.1], "0.0"]].forEach((m, k) => {
  bars(s, [{ name: m[0], labels: ["Risk", "Volume", "√(V × R)", "Sectors"], values: m[1] }],
    Object.assign({ x: 5.2 + k * 2.55, y: 1.3, w: 2.5, h: 4.5, showLegend: false, valAxisMinVal: 0, dataLabelFormatCode: m[2], dataLabelFontSize: 11,
      catAxisLabelFontSize: 10, valAxisLabelFontSize: 9, chartColors: PCOL, barGapWidthPct: 35 }, chartTitle(m[0])));
});
s.addText("2010–2019, same weights and volatility cap. Purple: budgets across PCA themes. Blue: budgets across five fixed sectors by dollar volume.",
  TXT({ x: 5.2, y: 5.85, w: 7.5, h: 0.5, fontSize: 12, color: C.text2 }));
note(s, "More flexible, but worse: dollar volume across five fixed sectors stayed best on return and Sharpe.", 6.45);

// ================================================================== PART 2: weights
divider("Part 2 · Setting the weights", 2, "Setting the weights",
  "HRP (Hierarchical Risk Parity) · HAR volatility forecast · 15% volatility target\nHow much of each stock, and how much in total?",
  "Part 2 keeps the same 15 stocks and changes only how much we hold. Machine learning is used for risk, which is persistent and well measured, not for returns.");

s = slide("CONTENT", "Part 2 · Setting the weights", "Same stocks, two new tools",
  "Baseline = our previous version (Round 9). Same 15 stocks. We changed only the weight of each stock (HRP) and the total amount in stocks (HAR).");
table(s, [
  ["", BASE + " (previous version)", OURS],
  ["Which 15 stocks", "dollar volume + profitability + accruals, 5 sectors", "same"],
  ["Weight of each stock", "by dollar volume", "√(dollar-volume weight × HRP weight), max 20%"],
  ["How much in stocks", "15% ÷ last month's volatility", "15% ÷ max(HAR forecast, last month's volatility)"],
  ["Rest", "T-bills", "T-bills"],
], { x: 0.6, y: 1.5, w: 12.1, colW: [2.6, 4.5, 5.0], fontSize: 18, rowH: 0.8 });
note(s, "Machine learning for risk, not for returns: risk is persistent and well measured from daily data; next month's winners are not.", 5.9);

s = slide("CONTENT", "Part 2 · Setting the weights", "Tool 1 · HRP: stocks that move together are one bet",
  "Hierarchical Risk Parity builds a correlation tree from 252 days of returns and splits money between branches by inverse variance. Alone it put 68% in five quiet defensive stocks at end-2019, so we take the geometric mean with the dollar-volume weight.");
bars(s, [{ name: "bets", labels: [BASE, OURS], values: [Math.round(10 * diag.bets_f3_all) / 10, Math.round(10 * diag.bets_f5_all) / 10] }],
  Object.assign({ x: 0.6, y: 1.3, w: 3.5, h: 5.0, chartColors: [HEX.accent2, HEX.accent1], showLegend: false, barGapWidthPct: 30, valAxisMinVal: 0 }, chartTitle("Independent bets (of 15)")));
bars(s, [{ name: "top", labels: [BASE, OURS], values: [Math.round(1000 * diag.top_f3_all) / 10, Math.round(1000 * diag.top_f5_all) / 10] }],
  Object.assign({ x: 4.2, y: 1.3, w: 3.5, h: 5.0, chartColors: [HEX.accent2, HEX.accent1], showLegend: false, barGapWidthPct: 30, valAxisMinVal: 0 }, chartTitle("Largest single stock, %")));
s.addText("Monthly averages, " + SPAN, TXT({ x: 0.6, y: 6.35, w: 7, h: 0.4, fontSize: 13, color: C.text2 }));
s.addText([
  { text: "1. Correlation distance √((1 − ρ)/2)", options: { breakLine: true } },
  { text: "2. Tree of stocks that move together", options: { breakLine: true } },
  { text: "3. Split money between branches by risk", options: { breakLine: true } },
  { text: "4. Weight = √(dollar volume × HRP)", options: { bold: true, color: C.accent1 } },
], TXT({ x: 8.0, y: 1.5, w: 4.7, h: 2.8, fontSize: 18, paraSpaceAfter: 12 }));
s.addText("A stock needs both the market's attention and diversification value to be large.", TXT({ x: 8.0, y: 4.6, w: 4.7, h: 1.2, fontSize: 16, color: C.text2 }));

s = slide("CONTENT", "Part 2 · Setting the weights", "Tool 2 · HAR: forecast next month's risk",
  "HAR regresses the book's next-21-day log volatility on its last week, month and quarter (Corsi 2009), refitted daily on finished data. Alone it was too slow in the Covid crash, so we use the higher of the forecast and last month's measured volatility. Added after seeing that result; no parameter.");
bars(s, [{ name: "Max drawdown", labels: ["Last month only (baseline)", "HAR forecast only", "max(HAR, last month) (ours)", SPX], values: [15.0, 26.8, 14.4, 33.7] }],
  Object.assign({ x: 0.6, y: 1.3, w: 7.4, h: 5.2, chartColors: [HEX.accent2, HEX.accent5, HEX.accent1, "C8C8C8"], showLegend: false, catAxisLabelFontSize: 12 },
    chartTitle("Max drawdown in the Covid window Feb–Jul 2020, %")));
s.addText([
  { text: "log σ(next 21d) ~ log σ5 + log σ21 + log σ63", options: { bold: true, breakLine: true } },
  { text: "Alone it falls too fast after a spike, so we take the max with last month's volatility", options: { breakLine: true } },
  { text: "Out: cut as soon as either estimate rises above 15%", options: { bold: true, color: C.accent2, breakLine: true } },
  { text: "In: add back only when both have fallen", options: { bold: true, color: C.accent1, breakLine: true } },
  { text: "15% target ≈ 1.55% daily 95% VaR", options: { color: C.text2 } },
], TXT({ x: 8.4, y: 1.5, w: 4.3, h: 4.8, fontSize: 17, paraSpaceAfter: 12 }));

s = slide("CONTENT", "Part 2 · Results", "Return, Sharpe, drawdown: vs the S&P 500 and our baseline",
  "Three periods, each run from cash, same costs. Against the S&P 500: about the same return or more, a higher Sharpe and a lower drawdown in every period. Against our baseline: a little less return in the two rising periods, a similar Sharpe (the difference is not statistically significant), and a lower drawdown in every period. Our claim is lower risk, not higher return.");
const PER = ["2010–19 (in-sample)", "2000–09", "2020–26"];
const M3 = { ret: [[13.4, 1.1, 15.7], [14.4, 0.8, 20.4], [13.5, -1.0, 14.4]], sh: [[1.12, 0.11, 0.93], [1.07, 0.10, 1.07], [0.90, 0.04, 0.63]], dd: [[13.6, 39.9, 19.5], [17.1, 48.5, 20.2], [19.3, 55.2, 33.7]] };
[["ret", "Annual return, %", "0.0"], ["sh", "Sharpe ratio", "0.00"], ["dd", "Max drawdown, % (lower is better)", "0.0"]].forEach((m, k) => {
  bars(s, [[OURS, 0], [BASE, 1], [SPX, 2]].map(([nm, q]) => ({ name: nm, labels: PER, values: M3[m[0]][q] })),
    Object.assign({ x: 0.6 + k * 4.1, y: 1.3, w: 3.95, h: 4.9, barGapWidthPct: 40, chartColors: [HEX.accent1, HEX.accent2, HEX.accent5], dataLabelFormatCode: m[2],
      dataLabelFontSize: 10, catAxisLabelFontSize: 11, legendFontSize: 12, showLegend: k === 0 }, chartTitle(m[1])));
});
note(s, "Vs the S&P 500: higher Sharpe, lower drawdown in every period.  Vs our baseline: lower drawdown in every period, slightly less return.", 6.35);

s = slide("CONTENT", "Part 2 · Results", "In-sample 2010–2019: the market's return with less risk",
  "2010–2019 is our granted in-sample period. 13.4% a year like the S&P 500, with Sharpe 1.12 vs 0.90 and max drawdown 13.6% vs 19.3%.");
img(s, "equity_is", 0.6, 1.3, 7.8, 5.6, "Growth of 10 million 2010-2019");
big(s, 8.8, 1.4, 1.9, "1.12", "Sharpe (S&P 0.90)", C.accent1, "s1");
big(s, 10.8, 1.4, 1.9, "13.6%", "max drawdown (S&P 19.3%)", C.accent1, "s2");
big(s, 8.8, 3.3, 1.9, "0.72%", "daily vol (guide < 1%)", C.accent1, "s3");
big(s, 10.8, 3.3, 1.9, "13.4%", "a year (S&P 13.5%)", C.accent1, "s4");
big(s, 8.8, 5.2, 1.9, "1.2%", "daily 95% VaR", C.accent1, "s5");
big(s, 10.8, 5.2, 1.9, "65%", "positive months", C.accent1, "s6");

s = slide("CONTENT", "Part 2 · Results", "Reasoning from the bad periods",
  "Every deep drawdown was a market-wide sell-off, not a single-stock accident, and the volatility rule cut exposure within days each time.");
const EP = ["Late 2018: Fed, trade war", "2015: China, oil", "2010: flash crash, euro", "2011: US downgrade", "Early 2018: volatility shock"];
bars(s, [{ name: OURS, labels: EP, values: [13.6, 12.9, 11.0, 11.0, 10.5] }, { name: BASE, labels: EP, values: [17.1, 14.1, 10.5, 11.3, 10.9] }, { name: SPX, labels: EP, values: [19.4, 12.9, 15.7, 18.7, 10.1] }],
  Object.assign({ x: 0.6, y: 1.3, w: 12.1, h: 4.9, chartColors: [HEX.accent1, HEX.accent2, HEX.accent5], catAxisLabelFontSize: 12 }, chartTitle("Five deepest in-sample drawdowns, %")));
note(s, "All five are market-wide sell-offs; none comes from one stock. The baseline's 2012 Apple drop (20% weight) is gone.");

s = slide("CONTENT", "Part 2 · Results", "When to come back: Covid 2020",
  "Exposure falls as either estimate rises and returns only when both have fallen. No stop-loss: stops help only when losses trend (Kaminski and Lo 2014). Cost: late re-entry in a V-shaped recovery.");
img(s, "covid_reentry", 0.6, 1.2, 7.4, 5.8, "Covid window: returns, risk estimates, stock exposure");
big(s, 8.5, 1.4, 4.2, "−11.5%", "to the 23 March low (S&P −30.3%)", C.accent1, "c1");
big(s, 8.5, 3.2, 4.2, "16%", "lowest stock exposure, 1 April", C.accent1, "c2");
big(s, 8.5, 5.0, 4.2, "+10.9%", "low to end of July (S&P +47.1%): the cost of waiting", C.accent2, "c3");

s = slide("CONTENT", "Part 2 · Results", "Consistency, not surprise",
  "Over 12-month windows ending 2011–2019 our Sharpe is above 0.6 in 80% of them, the baseline 71%, the S&P 500 68%. One losing year in ten: 2018, −4.1%.");
img(s, "rolling_sharpe", 0.6, 1.3, 8.2, 3.6, "Rolling 12-month Sharpe");
big(s, 9.2, 1.4, 3.5, "80%", "of in-sample years with Sharpe ≥ 0.6 (baseline 71%, S&P 68%)", C.accent1, "k1");
big(s, 9.2, 3.2, 3.5, "9 of 10", "positive years 2010–19", C.accent1, "k2");
const yr = fs.readFileSync(DATA("yearly.csv"), "utf8").trim().split(/\r?\n/).map((l) => l.split(","));
const col = (k) => yr[0].indexOf(k);
const yrs = yr.slice(1).filter((r) => +r[0] >= 2010 && +r[0] <= 2019);
bars(s, [["F5", OURS], ["F3", BASE], ["SPY", SPX]].map(([k, nm]) => ({ name: nm, labels: yrs.map((r) => r[0]), values: yrs.map((r) => Math.round(1000 * +r[col(k)]) / 10) })),
  { x: 0.6, y: 5.0, w: 12.1, h: 2.0, barGapWidthPct: 40, chartColors: [HEX.accent1, HEX.accent2, HEX.accent5], showValue: false, legendPos: "r", catAxisLabelFontSize: 11 });

s = slide("CONTENT", "Part 2 · Results", "Course windows: same rules, each run from cash",
  "Ahead of the S&P 500 in all three out-of-sample windows. Behind it in the two stress windows, but both losses are under 2% (guide: no worse than −15%). Drawdowns above 10% in 2022, Covid and 2025.");
const W = ["2015–19 in-sample", "2024 H1", "Apr–Sep 2022", "May–Oct 2026", "Covid 2020", "2025 H1"];
bars(s, [{ name: OURS, labels: W, values: [75.3, 30.4, -13.0, 13.6, -1.9, -1.5] }, { name: SPX, labels: W, values: [72.8, 15.5, -20.2, 5.7, 2.5, 6.0] }],
  Object.assign({ x: 0.6, y: 1.3, w: 12.1, h: 4.9, chartColors: [HEX.accent1, HEX.accent5] }, chartTitle("Total return over each window, %")));
note(s, "Out-of-sample: ahead of the S&P 500 in all three windows. Stress windows: both losses under 2% (guide: no worse than −15%).");

s = slide("CONTENT", "Part 2 · Results", "A harder decade: 2000–2009",
  "Bonus criterion: another regime. In 2000–09 (top-500 universe; index lists unavailable) we lost less than the baseline and the S&P 500. Holding stocks alone cannot make money when the market falls twice; it can lose less, and here a short side helped.");
img(s, "equity_bear", 0.6, 1.3, 7.8, 5.6, "2000-2009 growth of 10 million");
big(s, 8.8, 1.4, 3.9, "39.9%", "our max drawdown (baseline 48.5%, S&P 55.2%)", C.accent1, "h1");
big(s, 8.8, 3.2, 3.9, "+1.1%", "a year (S&P −1.0%)", C.accent1, "h2");
s.addText("The panic hedge (green line) did best here: Part 3.", TXT({ x: 8.8, y: 5.2, w: 3.9, h: 1.0, fontSize: 16, color: C.text2 }));

// ================================================================== PART 3: short side
divider("Part 3 · The short side", 3, "The short side",
  "PCA · Always-on short · Panic hedge · Bust hedge\nShort the attention that the business does not support",
  "Part 3: the other side of the same idea, shorting the most traded stocks whose fundamentals do not support the attention. The version we run today holds stocks, because in 2010-19 the short side did not pay. We still think it is useful: in the long declines of 2000-09 it helped a lot.");

s = slide("CONTENT", "Part 3 · The short side", "PCA: in a panic, stocks move as one",
  "The first principal component (PC1, the market factor) of the 100 most traded stocks explains much more of their movement in panic months. Diversification inside a long book fails exactly then; only holding less or shorting helps. Reporting only, not a trading rule (Kritzman et al. 2011).");
img(s, "pca_bets", 0.6, 1.3, 7.8, 5.6, "PC1 share and independent bets");
big(s, 8.8, 1.4, 1.9, (100 * diag.pc1_panic).toFixed(0) + "%", "PC1 share in panic months", C.accent4, "p1");
big(s, 10.8, 1.4, 1.9, (100 * diag.pc1_calm).toFixed(0) + "%", "in calm months", C.accent5, "p2");
s.addText("In a panic, owning different stocks helps little. Only holding less, or shorting, does.", TXT({ x: 8.8, y: 3.4, w: 3.9, h: 2, fontSize: 18, color: C.text2 }));

s = slide("CONTENT", "Part 3 · The short side", "Three ways to add a short side",
  "The short basket: the 10 most traded stocks with the weakest profitability and accruals ranks (the opposite of our long side). Three timings were tested on top of the baseline, each with 0.5% a year borrowing cost.");
table(s, [
  ["Design", "Short leg on when", "Sharpe / max drawdown 2010–19"],
  [OURS + " (no short)", "never", "1.12 / 13.6%"],
  ["Always-on short", "always, 30% of the book", "1.06 / 15.7%"],
  ["Panic hedge", "S&P below 200-day average and volatile; sized to beta", "0.87 / 17.4%"],
  ["Bust hedge", "panic AND more than half the crowd reports falling earnings", "1.08 / 16.6%"],
], { x: 0.6, y: 1.5, w: 12.1, colW: [3.0, 5.9, 3.2], fontSize: 18, rowH: 0.8 });
note(s, "In 2010–19 each short version had a lower Sharpe and a deeper drawdown: the sell-offs were V-shaped. The next slides show where it helps.", 5.8);

s = slide("CONTENT", "Part 3 · The short side", "The V-shape problem: when the short is on",
  "Shaded: days the panic hedge was on. In 2000–09 the declines lasted, and the hedge added 36% over the baseline. In 2010–19 every panic was a V: the hedge turned on near the bottom and lost on the rebound, costing 26%. The bust hedge waits for earnings to fall too: 179 days in 2000–09, 1 day in 2010–19.");
img(s, "hedge_v", 0.6, 1.25, 9.9, 4.7, "S&P 500 with hedge-on days, and what the hedge added");
big(s, 10.7, 1.4, 2.1, "+36%", "panic hedge vs baseline, 2000–09: long declines", C.accent3, "v1");
big(s, 10.7, 3.4, 2.1, "−26%", "2010–19: V-shaped sell-offs, short loses on the rebound", C.accent2, "v2");
note(s, "Shorting helps when a fall keeps going and hurts when it snaps back. The hard part is telling the two apart in time.", 6.25);

s = slide("CONTENT", "Part 3 · The short side", "Perhaps it works in a bear market",
  "Perhaps it works well in a bear market, but we are not using it: our data period is dominated by V-shaped recoveries, where a short leg pays for insurance never claimed. With one bust caught (2002) and one missed (2008), we are not sure how to judge it. Future route.");
const YR = ["2002", "2008"];
bars(s, [{ name: OURS, labels: YR, values: [-14.8, -19.5] }, { name: "Always-on short", labels: YR, values: [-14.2, -23.2] },
         { name: "Panic hedge", labels: YR, values: [-1.9, 4.5] }, { name: "Bust hedge", labels: YR, values: [3.2, -22.8] },
         { name: SPX, labels: YR, values: [-22.0, -36.8] }],
  Object.assign({ x: 0.6, y: 1.3, w: 7.0, h: 5.4, chartColors: [HEX.accent1, HEX.accent2, HEX.accent3, HEX.accent4, HEX.accent5], legendPos: "b", legendFontSize: 12 },
    chartTitle("Return in the two bust years, %")));
box(s, 8.0, 1.4, 4.7, 5.2, "future");
s.addText([
  { text: "Why we think it is useful", options: { bold: true, breakLine: true } },
  { text: "In long declines it pays: the panic hedge gained in 2008 and lost little in 2002.", options: { breakLine: true, color: C.text2 } },
  { text: "In V-shaped sell-offs it costs: 2010–19 was mostly V-shapes. The bust hedge caught 2002 but missed 2008 (earnings filed too late).", options: { breakLine: true, color: C.text2 } },
  { text: "The hard part is timing, not the idea.", options: { breakLine: true, color: C.text2 } },
  { text: "Next step: a faster earnings signal (analyst revisions) to time it.", options: { bold: true, color: C.accent1 } },
], TXT({ x: 8.25, y: 1.6, w: 4.25, h: 4.9, fontSize: 17, paraSpaceAfter: 12 }));

// ================================================================== PART 4: evolution
divider("Part 4 · How the strategy evolved", 4, "How the strategy evolved",
  "14 rounds · rules written before results · logic first, results not much worse\nEach step fixed one weakness of the last",
  "Part 4 shows how the strategy got here and what each step taught us.");

s = slide("CONTENT", "Part 4 · How the strategy evolved", "Fourteen rounds, one weakness fixed at a time",
  "Each step kept what worked and fixed one weakness. Since Round 12 our rule: adopt a change if its logic is clear and its results are not much worse.");
const STEPS = [
  ["R1–3", "Replicated 22 public strategies", "none met the course targets"],
  ["R4–5", "Dollar volume only + 15% volatility cap", "one signal is fragile"],
  ["R6", "+ gross profitability, accruals", "attention needs a quality check"],
  ["R7–8", "Market-timing rules; a credit-spread switch", "timing helps only in 2008"],
  ["R9", "Five sectors, dollar-volume budgets", "less concentration (baseline)"],
  ["R10–11", "ML and long-short tests", "learn risk, not returns"],
  ["R12–13", "HRP weights + HAR forecast", "our final strategy"],
  ["R14", "Regime-switch short", "future route"],
];
s.addShape(pres.shapes.LINE, { x: 0.8, y: 2.65, w: 11.7, h: 0, line: { color: "CCCCCC", width: 2 }, objectName: "timeline" });
STEPS.forEach((t, i) => {
  const x = 0.6 + i * 1.53, last = i === 6;
  s.addShape(pres.shapes.OVAL, { x: x + 0.55, y: 2.48, w: 0.34, h: 0.34, fill: { color: last ? C.accent1 : (i === 4 ? C.accent2 : "BBBBBB") }, line: { color: C.background1, width: 2 }, objectName: "dot" + i });
  s.addText(t[0], TXT({ x, y: 1.8, w: 1.45, h: 0.5, fontSize: 19, bold: true, align: "center", color: last ? C.accent1 : C.text1 }));
  s.addText([{ text: t[1], options: { bold: true, breakLine: true } }, { text: t[2], options: { color: C.text2 } }],
    TXT({ x, y: 3.1, w: 1.45, h: 3.0, fontSize: 15, align: "center", paraSpaceAfter: 6, objectName: "stepx" + i }));
});
note(s, "Orange: the baseline (Round 9).  Blue: the strategy we present (Round 13).", 6.3);

s = slide("CONTENT", "Part 4 · How the strategy evolved", "Each step: same return, less risk",
  "Same period, 2010–2019, same costs. Return stayed near the market's; quality checks and sectors raised the Sharpe; HRP and HAR lowered the drawdown.");
const VER = ["Round 6: top-50 pool + quality", "Round 9: five sectors (baseline)", "Round 13: + HRP + HAR (ours)", SPX];
bars(s, [{ name: "Return", labels: VER, values: [14.1, 14.4, 13.4, 13.5] }],
  Object.assign({ x: 0.6, y: 1.3, w: 4.0, h: 5.0, showLegend: false, valAxisMinVal: 0, catAxisLabelFontSize: 11, chartColors: [HEX.accent5, HEX.accent2, HEX.accent1, "C8C8C8"] }, chartTitle("Annual return 2010–2019, %")));
bars(s, [{ name: "Sharpe", labels: VER, values: [0.96, 1.07, 1.12, 0.90] }],
  Object.assign({ x: 4.65, y: 1.3, w: 4.0, h: 5.0, showLegend: false, valAxisMinVal: 0, dataLabelFormatCode: "0.00", catAxisLabelFontSize: 11, chartColors: [HEX.accent5, HEX.accent2, HEX.accent1, "C8C8C8"] }, chartTitle("Sharpe 2010–2019")));
bars(s, [{ name: "Max drawdown", labels: VER, values: [18.9, 17.1, 13.6, 19.3] }],
  Object.assign({ x: 8.7, y: 1.3, w: 4.0, h: 5.0, showLegend: false, valAxisMinVal: 0, catAxisLabelFontSize: 12, chartColors: [HEX.accent5, HEX.accent2, HEX.accent1, "C8C8C8"] }, chartTitle("Max drawdown 2010–2019, %")));
note(s, "Two choices were made after seeing results: the five-sector set (2020–26 visible) and the max(HAR, last month) rule (after Covid).", 6.45);

// ================================================================== close
s = slide("CONTENT", "Conclusion", "Why it may work live, and what could break it",
  "Reasons are structural. HRP and HAR refit every day on the last year, so nothing learned in the backtest is carried forward.");
const col2 = (x, head, items, color) => {
  s.addText(head, TXT({ x, y: 1.4, w: 5.9, h: 0.6, fontSize: 22, bold: true, color }));
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })), TXT({ x, y: 2.1, w: 5.9, h: 3.4, fontSize: 18, paraSpaceAfter: 12 }));
};
col2(0.6, "Why it may work", ["Attention, real profits and volatility clustering are structural", "HRP and HAR refit daily: no coefficient from the backtest", "Most liquid US stocks: live fills ≈ backtest"], C.accent3);
col2(6.8, "What could break it", ["A long bear market led by the most traded stocks", "Dollar volume stops carrying information", "Very fast V-shaped rebounds: we come back late"], C.accent2);
s.addText([{ text: "QuantConnect project 40728674", options: { bold: true } }, { text: "  ·  one main.py  ·  checked day by day against the tested runs: zero difference in " + (L00 ? "8" : "7") + " runs" + (L00 ? "" : " (2000–09 still running)") }],
  TXT({ x: 0.6, y: 5.6, w: 12.1, h: 0.6, fontSize: 16, color: C.text2 }));

s = slide("COVER", "Conclusion", "Follow the market's attention.",
  "Close: attention picks, fundamentals check, HRP and HAR size. The version we run today holds stocks; we think the short side is useful in long declines and is the next step.");
s.addText([
  { text: "Attention picks. Fundamentals check. HRP and HAR size.", options: { breakLine: true, bold: true, color: C.accent1 } },
  { text: "2010–2019: return 13.4% (S&P 13.5%) · Sharpe 1.12 (0.90) · max drawdown 13.6% (19.3%)", options: { breakLine: true } },
  { text: "Lower drawdown than our baseline in every period", options: { breakLine: true } },
  { text: " ", options: { breakLine: true, fontSize: 10 } },
  { text: "How we see it: ride the trend when the market rises; when it falls for real, a short side helps. The open question is telling a real fall from a V in time.", options: { breakLine: true, fontSize: 16, italic: true } },
  { text: " ", options: { breakLine: true, fontSize: 10 } },
  { text: "Thank you. Questions?", options: { bold: true, fontSize: 24, color: C.text1 } },
], { placeholder: "body" });

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT, n, "slides");
})();
