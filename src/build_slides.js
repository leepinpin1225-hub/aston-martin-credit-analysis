const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/mnt/skills/public/pptx/scripts/apply_theme.js");
const m = require("../outputs/model.json");
const THEME = { name: "Credit Navy", headFontFace: "Arial", bodyFontFace: "Arial",
  colors: { dk1: "1F2933", lt1: "FFFFFF", dk2: "002D72", lt2: "F2F5F9", accent1: "056DAE", accent2: "C8102E", accent3: "8FB8DE", accent4: "6B7280", accent5: "1E7B4F", accent6: "B26B00", hlink: "056DAE", folHlink: "002D72" } };
const pres = new pptxgen(); pres.layout = "LAYOUT_16x9"; pres.author = "Jane Lee"; pres.title = "Aston Martin Lagonda - Credit Committee Pack (practice)";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const f0 = v => (v < 0 ? "-" : "") + Math.abs(v).toLocaleString("en-GB", { maximumFractionDigits: 0 });
pres.defineSlideMaster({ title: "TITLE_ONLY", background: { color: "FFFFFF" },
  objects: [
    { rect: { x: 0, y: 0, w: 10, h: 0.08, fill: { color: C.text2 } } },
    { text: { text: "Practice credit committee pack by Jane Lee | public data to 30 Sep 2026 | not affiliated with Citi or Aston Martin", options: { x: 0.4, y: 5.28, w: 8.2, h: 0.25, fontSize: 8, color: C.accent4, isTextBox: true } } },
    { placeholder: { options: { name: "title", type: "title", x: 0.4, y: 0.22, w: 9.2, h: 0.75, fontSize: 22, bold: true, color: C.text2, valign: "top", margin: 0 }, text: "Title" } },
  ], slideNumber: { x: 9.2, y: 5.25, fontSize: 8, color: C.accent4 } });
const L = m.ltm, pb = m.projection.base, pd = m.projection.downside;

// ---------- Slide 1: snapshot ----------
pres.addSection({ title: "Committee pack" });
let s = pres.addSlide({ masterName: "TITLE_ONLY", sectionTitle: "Committee pack" });
s.addText("Decline the £100m facility as proposed: the borrower cannot fund itself to the March 2029 maturity", { placeholder: "title" });
s.addText([{ text: "Borrower  ", options: { bold: true, color: C.text2 } }, { text: "Aston Martin Lagonda Global Holdings plc (LSE: AML), UK ultra-luxury car maker", options: { breakLine: true } },
  { text: "Request  ", options: { bold: true, color: C.text2 } }, { text: "Hypothetical £100m super senior working-capital facility", options: { breakLine: true } },
  { text: "Internal view  ", options: { bold: true, color: C.text2 } }, { text: "CCC+, in line with Moody's Caa1 and S&P / Fitch CCC+ to CCC" }],
  { x: 0.4, y: 1.05, w: 9.2, h: 0.85, fontSize: 12, color: C.text1, isTextBox: true, margin: 0, paraSpaceAfter: 4 });
const kp = [[L.net_leverage.toFixed(1) + "x", "Net debt / LTM EBITDA"], ["£" + f0(L.adj_ebitda) + "m", "LTM adj. EBITDA"], ["−£" + f0(-L.free_cash_flow) + "m", "LTM free cash flow"], ["£" + f0(m.notes_2029_gbp) + "m", "Notes due Mar-2029"]];
kp.forEach((k, i) => {
  const x = 0.4 + i * 2.33;
  s.addShape(pres.shapes.RECTANGLE, { x, y: 2.05, w: 2.13, h: 1.25, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: "kpi" + i });
  s.addText(k[0], { x: x + 0.15, y: 2.15, w: 1.9, h: 0.6, fontSize: 26, bold: true, color: i === 0 || i === 3 ? C.accent2 : C.text2, isTextBox: true, margin: 0 });
  s.addText(k[1], { x: x + 0.15, y: 2.8, w: 1.9, h: 0.35, fontSize: 11, color: C.accent4, isTextBox: true, margin: 0 });
});
s.addShape(pres.shapes.RECTANGLE, { x: 0.4, y: 3.5, w: 9.2, h: 1.55, fill: { color: C.text2 }, line: { color: C.text2 }, objectName: "verdict" });
s.addText([{ text: "Why decline", options: { bold: true, fontSize: 13, breakLine: true } },
  { text: "Free cash flow stays negative in both cases; base-case liquidity falls below £150m in 2027 and runs out in 2028.", options: { bullet: true, breakLine: true } },
  { text: "The July 2026 drop-down shows new money can rank ahead of existing secured lenders.", options: { bullet: true, breakLine: true } },
  { text: "Would reconsider: 12-18 months, super senior and asset-backed, £150m minimum liquidity tested monthly.", options: { bullet: true } }],
  { x: 0.6, y: 3.58, w: 8.9, h: 1.4, fontSize: 12, color: C.background1, isTextBox: true, margin: 0, paraSpaceAfter: 3 });
s.addNotes("Recommendation first: decline the hundred-million facility as proposed. Leverage is about 6.7 times on LTM EBITDA of 233 million, free cash flow is still negative, and 1.35 billion of secured notes mature in March 2029. Our internal view is CCC-plus, in line with the agencies.");

// ---------- Slide 2: drivers and projections ----------
s = pres.addSlide({ masterName: "TITLE_ONLY", sectionTitle: "Committee pack" });
s.addText("Even in the base case, liquidity runs out before the 2029 notes mature", { placeholder: "title" });
const labels = ["Sep-26", "Dec-26", "Dec-27", "Dec-28"];
s.addChart(pres.charts.LINE, [
  { name: "Base", labels, values: [L.liquidity, ...pb.map(r => Math.round(r.liquidity))] },
  { name: "Downside", labels, values: [L.liquidity, ...pd.map(r => Math.round(r.liquidity))] },
  { name: "£150m floor", labels, values: [150, 150, 150, 150] }],
  { x: 0.4, y: 1.05, w: 5.3, h: 3.85, chartColors: ["056DAE", "C8102E", "9AA3AF"], lineSize: 2, lineDataSymbolSize: 6,
    showTitle: true, title: "Liquidity (£m)", titleFontSize: 12, titleColor: "002D72", titleFontFace: "+mj-lt",
    showLegend: true, legendPos: "b", legendFontSize: 10, legendFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
    catAxisLabelColor: "6B7280", valAxisLabelColor: "6B7280", valGridLine: { color: "E5E9F0", size: 0.5 }, catGridLine: { style: "none" },
    showValue: false });
s.addText(`Dec-28 liquidity: base −£${f0(-pb[2].liquidity)}m, downside −£${f0(-pd[2].liquidity)}m`, { x: 0.4, y: 4.98, w: 5.3, h: 0.25, fontSize: 9, color: C.accent2, isTextBox: true, margin: 0, align: "center" });
const rows = [["", "Base 27E", "Base 28E", "Down 27E", "Down 28E"],
  ["Adj. EBITDA", f0(pb[1].ebitda), f0(pb[2].ebitda), f0(pd[1].ebitda), f0(pd[2].ebitda)],
  ["Free cash flow", f0(pb[1].fcf), f0(pb[2].fcf), f0(pd[1].fcf), f0(pd[2].fcf)],
  ["Net debt / EBITDA", pb[1].net_leverage.toFixed(1) + "x", pb[2].net_leverage.toFixed(1) + "x", pd[1].net_leverage.toFixed(1) + "x", pd[2].net_leverage.toFixed(1) + "x"],
  ["EBITDA / interest", pb[1].interest_cover.toFixed(2) + "x", pb[2].interest_cover.toFixed(2) + "x", pd[1].interest_cover.toFixed(2) + "x", pd[2].interest_cover.toFixed(2) + "x"]];
s.addTable(rows.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || j === 0, color: i === 0 ? "FFFFFF" : "1F2933", fill: { color: i === 0 ? "002D72" : (i % 2 ? "F2F5F9" : "FFFFFF") }, align: j ? "right" : "left" } }))),
  { x: 5.9, y: 1.1, w: 3.7, colW: [1.3, 0.6, 0.6, 0.6, 0.6], fontSize: 9, border: { type: "none" }, rowH: 0.3 });
s.addText([{ text: "Key credit drivers", options: { bold: true, color: C.text2, breakLine: true } },
  { text: "Volume and mix: recovering on Valhalla deliveries", options: { bullet: true, breakLine: true } },
  { text: "Interest c. £197m a year plus capex of £300m+", options: { bullet: true, breakLine: true } },
  { text: "Refinancing: last money was private credit at SONIA + 6.75%", options: { bullet: true } }],
  { x: 5.9, y: 2.75, w: 3.7, h: 2.2, fontSize: 11, color: C.text1, isTextBox: true, margin: 0, paraSpaceAfter: 4 });
s.addNotes("Our base case lets revenue grow 8 percent a year and margins reach 21 percent. Even so, interest of about 197 million and capex above 300 million keep free cash flow negative, so liquidity drops below a 150 million floor in 2027 and runs out in 2028. In the downside, interest cover falls below one times in 2027.");

// ---------- Slide 3: documents, risks, terms ----------
s = pres.addSlide({ masterName: "TITLE_ONLY", sectionTitle: "Committee pack" });
s.addText("The July drop-down cut noteholder recovery; any facility must block further leakage", { placeholder: "title" });
s.addShape(pres.shapes.RECTANGLE, { x: 0.4, y: 1.1, w: 2.2, h: 1.55, fill: { color: "FFFFFF" }, line: { color: C.text2, width: 1.5 }, objectName: "group" });
s.addText([{ text: "Restricted group", options: { bold: true, color: C.text2, breakLine: true } }, { text: "2029 secured notes £1.35bn", options: { breakLine: true } }, { text: "RCF £170m (repaid)" }],
  { x: 0.5, y: 1.2, w: 2.0, h: 1.35, fontSize: 10, color: C.text1, isTextBox: true, margin: 0, valign: "top" });
s.addShape(pres.shapes.RIGHT_ARROW, { x: 2.7, y: 1.65, w: 0.6, h: 0.4, fill: { color: C.accent2 }, line: { color: C.accent2 }, objectName: "arrow" });
s.addText("brand & IP", { x: 2.55, y: 2.1, w: 0.9, h: 0.3, fontSize: 8, color: C.accent2, align: "center", isTextBox: true, margin: 0 });
s.addShape(pres.shapes.RECTANGLE, { x: 3.4, y: 1.1, w: 2.2, h: 1.55, fill: { color: "FFFFFF" }, line: { color: C.accent2, width: 1.5 }, objectName: "newco" });
s.addText([{ text: "New subsidiary", options: { bold: true, color: C.accent2, breakLine: true } }, { text: "HPS term loan £450m, first claim", options: { breakLine: true } }, { text: "Delayed draw £100m (undrawn)" }],
  { x: 3.5, y: 1.2, w: 2.0, h: 1.35, fontSize: 10, color: C.text1, isTextBox: true, margin: 0, valign: "top" });
const r = m.recovery;
s.addChart(pres.charts.BAR, [{ name: "Notes recovery", labels: ["Before Jul-26", "After drop-down"], values: [Math.round(r.before.notes_recovery_pct * 100), Math.round(r.after.notes_recovery_pct * 100)] }],
  { x: 5.9, y: 1.05, w: 3.7, h: 1.75, barDir: "col", chartColors: ["8FB8DE", "C8102E"], invertedColors: ["8FB8DE"], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0\"%\"", dataLabelFontSize: 10,
    showTitle: true, title: "Illustrative 2029 notes recovery (%)", titleFontSize: 10, titleColor: "002D72", titleFontFace: "+mj-lt", showLegend: false,
    valAxisHidden: true, valAxisMaxVal: 100, valGridLine: { style: "none" }, catGridLine: { style: "none" }, catAxisLabelColor: "6B7280", catAxisLabelFontFace: "+mn-lt" });
const tt = [["Risk", "Mitigant / term we would require"],
  ["Cash burn to 2028", "Tenor 12-18 months, well inside Mar-2029"],
  ["Subordination by new money", "No further liens, drop-downs or unrestricted subsidiaries without consent"],
  ["Liquidity squeeze", "£150m minimum liquidity, tested monthly; borrowing base, cash dominion"],
  ["Litigation with bondholders", "Cross-default to notes and HPS loan; MAC on court outcome"]];
s.addTable(tt.map((row, i) => row.map((c, j) => ({ text: c, options: { bold: i === 0, color: i === 0 ? "FFFFFF" : "1F2933", fill: { color: i === 0 ? "002D72" : (i % 2 ? "F2F5F9" : "FFFFFF") } } }))),
  { x: 0.4, y: 2.95, w: 9.2, colW: [2.6, 6.6], fontSize: 10, border: { type: "none" }, rowH: 0.36 });
s.addNotes("The documents matter as much as the numbers. In July new lenders took a first claim on assets moved into a new subsidiary; in our illustrative downside, noteholder recovery falls from about 76 percent to 56 percent. If the relationship requires exposure, we would lend only short-dated, super senior and asset-backed, with a monthly 150 million liquidity test and a blocker on further drop-downs. What would change our view: two quarters of positive free cash flow and a refinancing of the 2029 notes.");

pres.writeFile({ fileName: "slides/AML_Credit_Committee_Pack.pptx" }).then(async f => { await applyTheme(f, THEME); console.log("written", f); });
