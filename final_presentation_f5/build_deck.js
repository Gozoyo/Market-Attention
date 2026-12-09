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

// ------------------------------------------------------------------ 1 cover
let s = slide("COVER", "Opening", "Follow the Market's Attention",
  "One sentence: buy what the market trades most, if the business really earns money; two risk models decide how much to hold. Long-only US large caps; idle money in T-bills.");
s.addText([
  { text: "Buy what the market trades most, if the business earns it.", options: { breakLine: true } },
  { text: "Two risk models decide how much to hold.", options: { breakLine: true } },
  { text: " ", options: { breakLine: true, fontSize: 12 } },
  { text: "Zhengyue Guo · Haici Song · Ethan Cheng · Advait Bhaskar Pandit", options: { breakLine: true, fontSize: 16 } },
  { text: "Math 585 Final Project · Duke University · December 2026", options: { fontSize: 16 } },
], { placeholder: "body" });

// ------------------------------------------------------------------ 2 team
s = slide("CONTENT", "Opening", "Team roles", "Roles as agreed by the team.");
[["Zhengyue Guo", "ML Method, Risk Control", "risk-model weights, volatility forecast, re-entry rule, code verification"],
 ["Haici Song", "Long Strategy and testing", "stock selection by trading volume and fundamentals, sectors, long-only tests"],
 ["Ethan Cheng", "Short-Long and testing", "short and hedge designs, panic and earnings-regime tests"],
 ["Advait Bhaskar Pandit", "Reasoning and test Supporting", "literature behind each indicator, parameter reasoning, test support"]].forEach((t, i) => {
  const y = 1.5 + i * 1.3;
  s.addText(t[0], TXT({ x: 0.6, y, w: 3.6, h: 0.5, fontSize: 22, bold: true, objectName: "name" + i }));
  s.addText(t[1], TXT({ x: 4.3, y, w: 8.4, h: 0.5, fontSize: 22, bold: true, color: C.accent1, objectName: "role" + i }));
  s.addText(t[2], TXT({ x: 4.3, y: y + 0.5, w: 8.4, h: 0.5, fontSize: 15, color: C.text2, objectName: "desc" + i }));
});

// ------------------------------------------------------------------ 3 idea
s = slide("CONTENT", "The idea", "Four questions, one rule each",
  "Every rule answers one question about where the market's money goes. Each has a reason outside the backtest.");
[["Where is the money?", "63-day dollar volume", "picks sectors and candidates"],
 ["Is the business real?", "gross profit, cash-backed earnings", "rank: 50% volume, 25% each check"],
 ["How much of each stock?", "risk model 1: correlation tree", "stocks that move together share one budget"],
 ["How much in total?", "risk model 2: volatility forecast", "hold less when risk is high; rest in T-bills"]].forEach((t, i) => {
  const x = 0.6 + i * 3.08;
  box(s, x, 1.5, 2.9, 3.9, "q" + i);
  s.addText(String(i + 1), TXT({ x: x + 0.25, y: 1.7, w: 1, h: 0.8, fontSize: 40, bold: true, color: C.accent1, objectName: "qn" + i }));
  s.addText([{ text: t[0], options: { bold: true, fontSize: 20, breakLine: true } }, { text: t[1], options: { breakLine: true, color: C.accent1 } }, { text: t[2], options: { color: C.text2 } }],
    TXT({ x: x + 0.25, y: 2.6, w: 2.45, h: 2.7, fontSize: 16, paraSpaceAfter: 8, objectName: "qt" + i }));
});
note(s, "Out quickly when risk rises; back in steps when it has fallen.", 5.8);

// ------------------------------------------------------------------ 4 baseline vs ours
s = slide("CONTENT", "The idea", "What changed from our baseline",
  "Baseline = our previous version, delivered in Round 9. Same stock picks. We changed only how much to hold of each stock and in total.");
table(s, [
  ["", BASE + " (previous version)", OURS],
  ["Which 15 stocks", "most traded, profitable, cash-backed, 5 sectors", "same"],
  ["Weight of each stock", "by trading volume", "blend of trading volume and risk model, max 20%"],
  ["How much in stocks", "15% ÷ last month's volatility", "15% ÷ higher of last month's and forecast volatility"],
], { x: 0.6, y: 1.5, w: 12.1, colW: [2.6, 4.5, 5.0], fontSize: 17, rowH: 0.7 });
bars(s, [{ name: BASE, labels: ["Max drawdown 2010–19 (%)", "Largest single stock (%)"], values: [17.1, Math.round(1000 * diag.top_f3_all) / 10] },
         { name: OURS, labels: ["Max drawdown 2010–19 (%)", "Largest single stock (%)"], values: [13.6, Math.round(1000 * diag.top_f5_all) / 10] }],
  { x: 0.6, y: 4.5, w: 6.8, h: 2.5, chartColors: [HEX.accent2, HEX.accent1], legendPos: "r", barDir: "bar", catAxisLabelFontSize: 12 });
s.addText("Same picks, smaller bets on stocks that move together, earlier warning when risk rises.",
  TXT({ x: 7.8, y: 4.9, w: 4.9, h: 1.6, fontSize: 19, color: C.text2 }));

// ------------------------------------------------------------------ 5 questions
s = slide("CONTENT", "The idea", "Your questions, our answers", "Each comment from the last review and where it is answered.");
table(s, [
  ["Question", "Answer", "Slide"],
  ["Sectors, not the whole market?", "5 sectors; trading volume sets each sector's share", "7"],
  ["When to come back?", "only when measured and forecast risk have both fallen", "14"],
  ["Justify the indicators", "math, market reason and risk role for each", "6"],
  ["Reason from bad periods", "every in-sample drawdown traced to its cause", "13"],
  ["Explain, not only backtest", "each change has a reason stated before its result", "4, 9, 10"],
  ["Consistency, not surprise", "lower drawdown in every period; 80% of years Sharpe ≥ 0.6", "11, 16"],
], { x: 0.6, y: 1.5, w: 12.1, colW: [4.0, 7.1, 1.0], fontSize: 17, rowH: 0.68 });

// ------------------------------------------------------------------ 6 indicators
s = slide("CONTENT", "Foundation", "Why each indicator: math, market, risk",
  "Not 'it worked in the backtest': each row has a reason that stands without our data.");
table(s, [
  ["Indicator", "Math", "Market reason", "Risk role"],
  ["Trading volume", "price × shares, 63 days", "attention leads returns (Barber & Odean 2008)", "easiest to exit"],
  ["Gross profitability", "gross profit ÷ assets", "real profit predicts returns (Novy-Marx 2013)", "drops hype without profit"],
  ["Low accruals", "earnings − cash flow", "cash-backed earnings last (Sloan 1996)", "avoids earnings that reverse"],
  ["Risk-model weights", "correlation tree", "co-moving stocks are one bet (López de Prado 2016)", "no group dominates"],
  ["Volatility forecast", "week, month, quarter of volatility", "volatility clusters (Corsi 2009)", "15% cap ≈ 1.55% daily VaR"],
], { x: 0.6, y: 1.5, w: 12.1, colW: [2.4, 2.8, 4.4, 2.5], fontSize: 15, rowH: 0.8 });

// ------------------------------------------------------------------ 7 sectors
s = slide("CONTENT", "Foundation", "Sectors: the money sets each budget",
  "Each sector's budget is its share of the five sectors' trading volume, at least one stock each. All five added return in-sample.");
img(s, "sector_budget", 0.6, 1.3, 7.2, 4.5, "Monthly sector budgets");
bars(s, [{ name: "Return added", labels: diag.sectors_is.map((r) => r.sector.replace("Communication Services", "Comm. services").replace("Consumer Defensive", "Staples")),
  values: diag.sectors_is.map((r) => Math.round(1000 * r.total) / 10) }],
  Object.assign({ x: 8.1, y: 1.3, w: 4.6, h: 4.5, barDir: "bar", chartColors: [HEX.accent1], showLegend: false, catAxisLabelFontSize: 12 }, chartTitle("Return added 2010–19, points")));
note(s, "Technology's share moved between " + diag.tech_min + "% and " + diag.tech_max + "% (" + SPAN + "): the budget follows the money.", 6.1);

// ------------------------------------------------------------------ 8 rules
s = slide("CONTENT", "Foundation", "The rules",
  "Monthly: what to hold. Daily: how much. Decide at 10:00 from yesterday's close, trade at the close, 10 bp per side.");
s.addText("Every month: what to hold", TXT({ x: 0.6, y: 1.3, w: 6, h: 0.4, fontSize: 16, bold: true, color: C.text2 }));
[["Budgets", "sector share of trading volume"], ["15 stocks", "at least 1 per sector"], ["Rank", "50% volume, 25% profit, 25% cash"], ["Keep", "while in sector's top 2 × slots"], ["Weigh", "volume × risk model, max 20%"]].forEach((t, i) => {
  const x = 0.6 + i * 2.46;
  box(s, x, 1.8, 2.26, 1.7, "step" + i);
  s.addText([{ text: t[0], options: { bold: true, fontSize: 20, breakLine: true } }, { text: t[1], options: { fontSize: 14, color: C.text2 } }],
    TXT({ x: x + 0.15, y: 1.95, w: 1.96, h: 1.45, objectName: "stept" + i }));
  if (i < 4) s.addText("›", TXT({ x: x + 2.23, y: 2.35, w: 0.25, h: 0.6, fontSize: 24, color: C.accent5, align: "center", margin: 0 }));
});
s.addText("Every day: how much to hold", TXT({ x: 0.6, y: 3.9, w: 6, h: 0.4, fontSize: 16, bold: true, color: C.text2 }));
s.addText("stocks = min(100%, 15% ÷ higher of last month's and forecast volatility)", TXT({ x: 0.6, y: 4.4, w: 12.1, h: 0.7, fontSize: 26, bold: true, color: C.accent1 }));
s.addText("Trade only when the target moves more than 10 points.  Rest in T-bills.  No leverage, no shorts.", TXT({ x: 0.6, y: 5.2, w: 12.1, h: 0.5, fontSize: 17, color: C.text2 }));

// ------------------------------------------------------------------ 9 risk weights
s = slide("CONTENT", "What we improved", "Risk model 1: stocks that move together are one bet",
  "The risk model groups stocks by how they move together and gives each group a budget. Used alone it put 68% in five quiet defensive stocks (end-2019), so we blend it with the trading-volume weight.");
bars(s, [{ name: "bets", labels: [BASE, OURS], values: [Math.round(10 * diag.bets_f3_all) / 10, Math.round(10 * diag.bets_f5_all) / 10] }],
  Object.assign({ x: 0.6, y: 1.3, w: 3.5, h: 5.0, chartColors: [HEX.accent2, HEX.accent1], showLegend: false, barGapWidthPct: 30, valAxisMinVal: 0 }, chartTitle("Independent bets (of 15)")));
bars(s, [{ name: "top", labels: [BASE, OURS], values: [Math.round(1000 * diag.top_f3_all) / 10, Math.round(1000 * diag.top_f5_all) / 10] }],
  Object.assign({ x: 4.2, y: 1.3, w: 3.5, h: 5.0, chartColors: [HEX.accent2, HEX.accent1], showLegend: false, barGapWidthPct: 30 }, chartTitle("Largest single stock, %")));
s.addText("Monthly averages, " + SPAN, TXT({ x: 0.6, y: 6.35, w: 7, h: 0.4, fontSize: 13, color: C.text2 }));
s.addText([
  { text: "Group stocks by correlation", options: { breakLine: true } },
  { text: "Split money between groups by risk", options: { breakLine: true } },
  { text: "Blend: √(volume weight × risk weight)", options: { bold: true, color: C.accent1 } },
], TXT({ x: 8.0, y: 1.6, w: 4.7, h: 2.4, fontSize: 19, paraSpaceAfter: 14 }));
s.addText("A stock needs both the market's attention and diversification value to be large.", TXT({ x: 8.0, y: 4.4, w: 4.7, h: 1.4, fontSize: 16, color: C.text2 }));

// ------------------------------------------------------------------ 10 forecast
s = slide("CONTENT", "What we improved", "Risk model 2: forecast next month's risk",
  "A regression on last week's, month's and quarter's volatility forecasts the next 21 days. Alone it was too slow in the Covid crash (26.8% drawdown), so we use the higher of the forecast and last month's measured volatility. This rule was added after seeing that result; it has no parameter.");
bars(s, [{ name: "Max drawdown", labels: ["Last month only (baseline)", "Forecast only", "Higher of the two (ours)", SPX], values: [15.0, 26.8, 14.4, 33.7] }],
  Object.assign({ x: 0.6, y: 1.3, w: 7.4, h: 5.2, chartColors: [HEX.accent2, HEX.accent5, HEX.accent1, HEX.accent5], showLegend: false, catAxisLabelFontSize: 12 },
    chartTitle("Max drawdown in the Covid window Feb–Jul 2020, %")));
s.addText([
  { text: "After a calm spell: forecast is higher, so we trim early", options: { breakLine: true } },
  { text: "After a spike: forecast falls too fast", options: { breakLine: true } },
  { text: "So use the higher one: the model can add caution, never remove it", options: { bold: true, color: C.accent1 } },
], TXT({ x: 8.4, y: 1.6, w: 4.3, h: 3.6, fontSize: 18, paraSpaceAfter: 14 }));
s.addText("Added after seeing the Covid result; no parameter.", TXT({ x: 8.4, y: 5.5, w: 4.3, h: 0.6, fontSize: 14, italic: true, color: C.text2 }));

// ------------------------------------------------------------------ 11 every period
s = slide("CONTENT", "What we improved", "Lower drawdown than the baseline in every period",
  "The Sharpe difference is not statistically significant (bootstrap 2010–19: +0.05, 95% interval −0.12 to +0.22). Our claim is lower risk, not higher return.");
const P = ["2000–09", "2010–19 (in-sample)", "2020–26", "2022 window", "Covid 2020"];
bars(s, [{ name: BASE, labels: P, values: [48.5, 17.1, 20.2, 14.7, 15.0] }, { name: OURS, labels: P, values: [39.9, 13.6, 19.5, 13.3, 14.4] }],
  Object.assign({ x: 0.6, y: 1.3, w: 12.1, h: 4.9, chartColors: [HEX.accent2, HEX.accent1] }, chartTitle("Maximum drawdown, %")));
note(s, "The Sharpe difference vs the baseline is not significant: we claim lower risk, not higher return.");

// ------------------------------------------------------------------ 12 in-sample
s = slide("CONTENT", "In-sample 2010–2019", "In-sample: the market's return with less risk",
  "2010–2019 is our granted in-sample period. 13.4% a year like the S&P 500, with Sharpe 1.12 vs 0.90 and max drawdown 13.6% vs 19.3%.");
img(s, "equity_is", 0.6, 1.3, 7.8, 5.6, "Growth of 10 million 2010-2019");
big(s, 8.8, 1.4, 1.9, "1.12", "Sharpe (S&P 0.90)", C.accent1, "s1");
big(s, 10.8, 1.4, 1.9, "13.6%", "max drawdown (S&P 19.3%)", C.accent1, "s2");
big(s, 8.8, 3.3, 1.9, "0.72%", "daily vol (guide < 1%)", C.accent1, "s3");
big(s, 10.8, 3.3, 1.9, "13.4%", "a year (S&P 13.5%)", C.accent1, "s4");
big(s, 8.8, 5.2, 1.9, "1.2%", "daily 95% VaR", C.accent1, "s5");
big(s, 10.8, 5.2, 1.9, "65%", "positive months", C.accent1, "s6");

// ------------------------------------------------------------------ 13 bad periods
s = slide("CONTENT", "In-sample 2010–2019", "Reasoning from the bad periods",
  "Every deep drawdown was a market-wide sell-off, not a single-stock accident, and the volatility rule cut exposure within days each time.");
const EP = ["Late 2018: Fed, trade war", "2015: China, oil", "2010: flash crash, euro", "2011: US downgrade", "Early 2018: volatility shock"];
bars(s, [{ name: OURS, labels: EP, values: [13.6, 12.9, 11.0, 11.0, 10.5] }, { name: BASE, labels: EP, values: [17.1, 14.1, 10.5, 11.3, 10.9] }, { name: SPX, labels: EP, values: [19.4, 12.9, 15.7, 18.7, 10.1] }],
  Object.assign({ x: 0.6, y: 1.3, w: 12.1, h: 4.9, chartColors: [HEX.accent1, HEX.accent2, HEX.accent5], catAxisLabelFontSize: 12 }, chartTitle("Five deepest in-sample drawdowns, %")));
note(s, "All five are market-wide sell-offs; none comes from one stock. The baseline's 2012 Apple drop (20% weight) is gone.");

// ------------------------------------------------------------------ 14 covid
s = slide("CONTENT", "Risk control", "When to come back: Covid 2020",
  "Exposure falls as either estimate rises and returns only when both have fallen. Cost: late re-entry in a V-shaped recovery. A rule that comes back on a guess is not a rule.");
img(s, "covid_reentry", 0.6, 1.2, 7.4, 5.8, "Covid window: returns, risk estimates, stock exposure");
big(s, 8.5, 1.4, 4.2, "−11.5%", "to the 23 March low (S&P −30.3%)", C.accent1, "c1");
big(s, 8.5, 3.2, 4.2, "16%", "lowest stock exposure, 1 April", C.accent1, "c2");
big(s, 8.5, 5.0, 4.2, "+10.9%", "low to end of July (S&P +47.1%): the cost of waiting", C.accent2, "c3");

// ------------------------------------------------------------------ 15 risk layers
s = slide("CONTENT", "Risk control", "One limit for each risk",
  "The volatility cap is our VaR limit and replaces a stop-loss: stops help only when losses trend (Kaminski and Lo 2014), and market sell-offs usually rebound.");
table(s, [
  ["Risk", "Limit"],
  ["One stock", "≤ 20% of stocks"],
  ["Stocks that move together", "one risk budget per group"],
  ["One sector", "≥ 1 stock in each of 5 sectors"],
  ["Whole book", "forecast volatility ≤ 15%  ⇒  daily 95% VaR ≤ ~1.55%"],
  ["Fast crash", "use the higher of forecast and measured risk"],
  ["Leverage, shorts", "none"],
  ["Liquidity", "most traded stocks only"],
], { x: 0.6, y: 1.4, w: 8.0, colW: [3.0, 5.0], fontSize: 17, rowH: 0.62 });
s.addText([{ text: "No stop-loss", options: { bold: true, fontSize: 22, breakLine: true } },
  { text: "Market sell-offs usually rebound; stops only help when losses trend (Kaminski & Lo 2014). The cap cuts risk before the loss and has a rule to come back.", options: { color: C.text2 } }],
  TXT({ x: 9.0, y: 1.5, w: 3.7, h: 4, fontSize: 16, paraSpaceAfter: 10 }));

// ------------------------------------------------------------------ 16 consistency
s = slide("CONTENT", "Consistency", "Consistency, not surprise",
  "Over 12-month windows ending 2011–2019 our Sharpe is above 0.6 in 80% of them, the baseline 71%, the S&P 500 68%. One losing year in ten: 2018, −4.1%.");
img(s, "rolling_sharpe", 0.6, 1.3, 8.2, 3.6, "Rolling 12-month Sharpe");
big(s, 9.2, 1.4, 3.5, "80%", "of in-sample years with Sharpe ≥ 0.6 (baseline 71%, S&P 68%)", C.accent1, "k1");
big(s, 9.2, 3.2, 3.5, "9 of 10", "positive years 2010–19", C.accent1, "k2");
const yr = fs.readFileSync(DATA("yearly.csv"), "utf8").trim().split(/\r?\n/).map((l) => l.split(","));
const col = (k) => yr[0].indexOf(k);
const yrs = yr.slice(1).filter((r) => +r[0] >= 2010 && +r[0] <= 2019);
bars(s, [["F5", OURS], ["F3", BASE], ["SPY", SPX]].map(([k, nm]) => ({ name: nm, labels: yrs.map((r) => r[0]), values: yrs.map((r) => Math.round(1000 * +r[col(k)]) / 10) })),
  { x: 0.6, y: 5.0, w: 12.1, h: 2.0, barGapWidthPct: 40, chartColors: [HEX.accent1, HEX.accent2, HEX.accent5], showValue: false, legendPos: "r", catAxisLabelFontSize: 11 });

// ------------------------------------------------------------------ 17 course windows
s = slide("CONTENT", "Out of sample", "Course windows: same rules, each run from cash",
  "Ahead of the S&P 500 in all three out-of-sample windows. Behind it in the two stress windows, but both losses are under 2% (guide: no worse than −15%). Drawdowns above 10% in 2022, Covid and 2025.");
const W = ["2015–19 in-sample", "2024 H1", "Apr–Sep 2022", "May–Oct 2026", "Covid 2020", "2025 H1"];
bars(s, [{ name: OURS, labels: W, values: [75.3, 30.4, -13.0, 13.6, -1.9, -1.5] }, { name: SPX, labels: W, values: [72.8, 15.5, -20.2, 5.7, 2.5, 6.0] }],
  Object.assign({ x: 0.6, y: 1.3, w: 12.1, h: 4.9, chartColors: [HEX.accent1, HEX.accent5] }, chartTitle("Total return over each window, %")));
note(s, "Out-of-sample: ahead of the S&P 500 in all three windows. Stress windows: both losses under 2% (guide: no worse than −15%).");

// ------------------------------------------------------------------ 18 longer horizon
s = slide("CONTENT", "Out of sample", "A harder decade: 2000–2009",
  "Bonus criterion: another regime. In 2000–09 (top-500 universe; index lists unavailable) we lost less than the baseline and the S&P 500. A long-only book cannot make money when the market loses twice; it can lose less.");
img(s, "equity_bear", 0.6, 1.3, 7.8, 5.6, "2000-2009 growth of 10 million");
big(s, 8.8, 1.4, 3.9, "39.9%", "our max drawdown (baseline 48.5%, S&P 55.2%)", C.accent1, "h1");
big(s, 8.8, 3.2, 3.9, "+1.1%", "a year (S&P −1.0%)", C.accent1, "h2");
s.addText("The panic hedge (green line) did best here: see the next section.", TXT({ x: 8.8, y: 5.2, w: 3.9, h: 1.0, fontSize: 16, color: C.text2 }));

// ------------------------------------------------------------------ 19 PCA
s = slide("CONTENT", "Discussion and future route", "PCA: in a panic, stocks move as one",
  "The first principal component (the market factor) of the 100 most traded stocks explains much more of their movement in panic months. Diversification inside a long book fails exactly then, which is why the next step is a short side. Reporting only, not a trading rule.");
img(s, "pca_bets", 0.6, 1.3, 7.8, 5.6, "Market factor share and independent bets");
big(s, 8.8, 1.4, 1.9, (100 * diag.pc1_panic).toFixed(0) + "%", "market factor share in panics", C.accent4, "p1");
big(s, 10.8, 1.4, 1.9, (100 * diag.pc1_calm).toFixed(0) + "%", "in calm months", C.accent5, "p2");
s.addText("In a panic, owning different stocks helps little. Only holding less, or shorting, does.", TXT({ x: 8.8, y: 3.4, w: 3.9, h: 2, fontSize: 18, color: C.text2 }));

// ------------------------------------------------------------------ 20 the opposite side
s = slide("CONTENT", "Discussion and future route", "The opposite side: short the hype without profits",
  "Short the most traded stocks with the weakest profits and cash. Perhaps it works well in a bear market, but our data period is dominated by V-shaped recoveries, where a short leg pays for insurance never claimed. With one bust caught (2002) and one missed (2008), we are not sure how to judge it. Future route.");
const YR = ["2002", "2008"];
bars(s, [{ name: OURS + " (long only)", labels: YR, values: [-14.8, -19.5] }, { name: "Always-on short", labels: YR, values: [-14.2, -23.2] },
         { name: "Panic hedge", labels: YR, values: [-1.9, 4.5] }, { name: "Bust hedge (panic + falling earnings)", labels: YR, values: [3.2, -22.8] },
         { name: SPX, labels: YR, values: [-22.0, -36.8] }],
  Object.assign({ x: 0.6, y: 1.3, w: 7.0, h: 5.4, chartColors: [HEX.accent1, HEX.accent2, HEX.accent3, HEX.accent4, HEX.accent5], legendPos: "b", legendFontSize: 12 },
    chartTitle("Return in the two bust years, %")));
box(s, 8.0, 1.4, 4.7, 5.2, "future");
s.addText([
  { text: "Perhaps it works in a bear market.", options: { bold: true, breakLine: true } },
  { text: "We do not use it: our data period is mostly V-shaped recoveries, where a short leg pays for insurance never claimed (panic hedge in-sample Sharpe 0.87).", options: { breakLine: true, color: C.text2 } },
  { text: "One bust caught, one missed: we are not sure how to judge it.", options: { breakLine: true, color: C.text2 } },
  { text: "Future route: a faster earnings signal (analyst revisions) to time it.", options: { bold: true, color: C.accent1 } },
], TXT({ x: 8.25, y: 1.6, w: 4.25, h: 4.9, fontSize: 17, paraSpaceAfter: 12 }));

// ------------------------------------------------------------------ 21 live and limits
s = slide("CONTENT", "Conclusion", "Why it may work live, and what could break it",
  "Reasons are structural. The risk models refit every day on the last year, so nothing learned in the backtest is carried forward. Two choices were made after seeing results; we state them.");
const col2 = (x, head, items, color) => {
  s.addText(head, TXT({ x, y: 1.4, w: 5.9, h: 0.6, fontSize: 22, bold: true, color }));
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })), TXT({ x, y: 2.1, w: 5.9, h: 3.4, fontSize: 18, paraSpaceAfter: 12 }));
};
col2(0.6, "Why it may work", ["Attention, real profits and volatility clustering are structural", "Risk models refit daily: no coefficient from the backtest", "Most liquid US stocks: live fills ≈ backtest"], C.accent3);
col2(6.8, "What could break it", ["A long bear market led by the most traded stocks", "Trading volume stops carrying information", "Very fast V-shaped rebounds: we come back late"], C.accent2);
note(s, "Chosen after seeing results: the five-sector set (2020–26 visible) and the higher-of-two rule (after Covid).", 4.9);

// ------------------------------------------------------------------ 22 code
s = slide("CONTENT", "Conclusion", "Code on QuantConnect",
  "One file, laid out like the report. Checked day by day against the tested runs: zero difference.");
s.addText([
  { text: "QuantConnect project 40728674", options: { bold: true, breakLine: true } },
  { text: "one file, main.py, laid out like the report", options: { color: C.text2, breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "Runs 2010–2019, S&P 500, USD 10M with no parameters", options: { bullet: true, breakLine: true } },
  { text: "Signals from yesterday's close; fundamentals only after filing", options: { bullet: true, breakLine: true } },
  { text: "Risk models fitted only on finished data", options: { bullet: true } },
], TXT({ x: 0.6, y: 1.5, w: 7.4, h: 5, fontSize: 19, paraSpaceAfter: 10 }));
big(s, 8.8, 1.5, 3.9, "0", "difference in daily return or exposure vs the tested runs", C.accent1, "v1");
big(s, 8.8, 3.4, 3.9, L00 ? "8 runs" : "7 runs", L00 ? "checked: three long periods and five course windows" : "checked: 2010–19, 2020–26 and five course windows (2000–09 running)", C.accent1, "v2");

// ------------------------------------------------------------------ 23 close
s = slide("COVER", "Conclusion", "Attention picks. Fundamentals check. Risk models size.",
  "Close on the one-line story and the in-sample numbers.");
s.addText([
  { text: "2010–2019: Sharpe 1.12 vs 0.90 · max drawdown 13.6% vs 19.3% · daily vol 0.72%", options: { breakLine: true } },
  { text: "Lower drawdown than our baseline in every period", options: { breakLine: true } },
  { text: "Next: the short side, timed by a faster earnings signal", options: { breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "Thank you. Questions?", options: { bold: true, fontSize: 24, color: C.text1 } },
], { placeholder: "body" });

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT, n, "slides");
})();
