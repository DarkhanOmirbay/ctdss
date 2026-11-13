// Ward 2.0 — final project presentation (10 slides, 16:9). Data from data.json (real app outputs).
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const md = require("react-icons/md");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const DIR = __dirname;
const OUT = process.argv[2] || path.join(DIR, "out", "Ward2_Final_Presentation.pptx");
const D = JSON.parse(fs.readFileSync(path.join(DIR, "data.json"), "utf8"));

const THEME = {
  name: "Ward",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1D2733", lt1: "FFFFFF", dk2: "16324F", lt2: "EEF3F8",
    accent1: "1B7DB5", accent2: "E4572E", accent3: "2E7D32", accent4: "6A4C93",
    accent5: "0E7490", accent6: "B45309", hlink: "1B7DB5", folHlink: "6A4C93",
  },
};
const HEX = THEME.colors;
const MUTED = "5F6B7A", CARD = "F3F6F9", BORDER = "D5DBE3", GRID = "E3E8EE", SOFT_CORAL = "FCE9E4";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Ward 2.0 — Cognitive System with a DSS Element";
pres.author = "Darkhan Omirbay, Yerzen Arman, Beknur Yerzhanov";
const C = pres.SchemeColor;
const W = 13.333;

// stage colours: perception/attention teal, memory/learning purple, reasoning/decision/action blue, DSS coral
const STAGE = { 1: C.accent5, 2: C.accent5, 3: C.accent4, 7: C.accent4, 4: C.accent1, 5: C.accent1, 6: C.accent1 };

// ------------------------------------------------------------------ layouts
pres.defineSlideMaster({
  title: "WARD_DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.45, w: 10, h: 1.0, fontSize: 54, bold: true,
      color: C.background1, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "WARD_CONTENT",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 11.4, h: 0.8, fontSize: 34, bold: true,
      color: C.text1, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.13, y: 6.95, w: 0.6, h: 0.35, fontSize: 18, color: "8A96A3", align: "right" },
});

// ------------------------------------------------------------------ helpers
async function icon(name, color = "FFFFFF", size = 256) {
  const Comp = md[name];
  if (!Comp) throw new Error("icon not found: " + name);
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: String(size) }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}
const shadow = () => ({ type: "outer", color: "000000", opacity: 0.16, blur: 6, offset: 2, angle: 90 });

function text(slide, t, o) {
  slide.addText(t, Object.assign({ isTextBox: true, margin: 0, fontSize: 20, color: C.text1, valign: "top" }, o));
}
async function iconCircle(slide, name, x, y, d, fill, color = "FFFFFF", objectName) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName });
  const pad = d * 0.22;
  slide.addImage({ data: await icon(name, color), x: x + pad, y: y + pad, w: d - 2 * pad, h: d - 2 * pad });
}
function badge(slide, n, x, y, color, d = 0.5) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color }, line: { color: C.background1, width: 1.5 },
    objectName: `badge ${n}` });
  text(slide, String(n), { x, y, w: d, h: d, fontSize: 20, bold: true, color: C.background1, align: "center", valign: "middle" });
}
function arrow(slide, x1, y1, x2, y2, color = MUTED, width = 2, head = true, dash) {
  const o = { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1),
    line: Object.assign({ color, width }, head ? { endArrowType: "triangle" } : {}, dash ? { dashType: dash } : {}),
    flipH: x2 < x1, flipV: y2 < y1 };
  slide.addShape(pres.shapes.LINE, o);
}
// "method → why" tile with a gear icon (slides 4–6)
async function methodTile(slide, x, y, w, method, why) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 1.0, fill: { color: CARD }, line: { color: CARD }, rectRadius: 0.1 });
  slide.addImage({ data: await icon("MdSettings", MUTED), x: x + 0.2, y: y + 0.29, w: 0.42, h: 0.42 });
  text(slide, [
    { text: method, options: { bold: true, color: C.text1, breakLine: true } },
    { text: "→ " + why, options: { color: MUTED } },
  ], { x: x + 0.8, y: y + 0.1, w: w - 0.95, h: 0.8, fontSize: 20, valign: "middle" });
}
function header(slide, n, name, x, y, color, w = 5) {
  badge(slide, n, x, y, color);
  text(slide, name, { x: x + 0.65, y: y - 0.02, w: w - 0.65, h: 0.55, fontSize: 26, bold: true, valign: "middle" });
}

// ------------------------------------------------------------------ slides
async function build() {
  // ===== 1 Title =====
  pres.addSection({ title: "Introduction" });
  let s = pres.addSlide({ masterName: "WARD_DARK", sectionTitle: "Introduction" });
  s.addText("Ward 2.0", { placeholder: "title" });
  text(s, "Cognitive lifestyle coach for type 2 diabetes with a decision-support module",
    { x: 0.6, y: 1.45, w: 12.2, h: 0.5, fontSize: 24, color: "CADCFC" });
  text(s, "Darkhan Omirbay · Yerzen Arman · Beknur Yerzhanov", { x: 0.6, y: 2.02, w: 10, h: 0.45, fontSize: 22, bold: true, color: C.background1 });
  text(s, "Final project · Cognitive System with a DSS Element", { x: 0.6, y: 2.5, w: 10, h: 0.4, fontSize: 18, color: "A9B8CC" });
  const heroW = 10.6, heroH = heroW * 706 / 1992;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6 - 0.08, y: 3.1 - 0.08, w: heroW + 0.16, h: heroH + 0.16,
    fill: { color: C.background1 }, line: { color: C.background1 }, rectRadius: 0.1, shadow: shadow(), objectName: "app frame" });
  s.addImage({ path: path.join(DIR, "images", "hero.png"), x: 0.6, y: 3.1, w: heroW, h: heroH, altText: "Ward 2.0 app: seven-stage cognitive cycle for scenario E1" });
  s.addNotes("[≈10 s] We are Darkhan, Yerzen and Beknur. Ward 2.0 is a cognitive coach for people with type 2 diabetes. " +
    "It runs the full cognitive cycle on real glucose data, and its decision-support module leaves the final choice to the person.");

  // ===== 2 Problem, user, decision =====
  s = pres.addSlide({ masterName: "WARD_CONTENT", sectionTitle: "Introduction" });
  s.addText("Problem, user and decision", { placeholder: "title" });
  const t = D.e1_curve.t, g = D.e1_curve.g;
  const cx = 0.6, cy = 1.35, cw = 7.7, ch = 5.55, L = { x: 0.11, y: 0.04, w: 0.86, h: 0.8 };
  s.addChart(pres.charts.LINE, [{ name: "Glucose, mg/dL", labels: t.map((x, i) => (i % 6 === 0 ? x : "")), values: g }], {
    x: cx, y: cy, w: cw, h: ch, layout: L, chartColors: [HEX.accent2], lineSize: 4, lineDataSymbol: "none",
    catAxisLabelFrequency: 1, catAxisLabelRotate: 0, valAxisMinVal: 80, valAxisMaxVal: 260, valAxisMajorUnit: 60,
    catAxisLabelFontSize: 18, valAxisLabelFontSize: 18, catAxisLabelColor: MUTED, valAxisLabelColor: MUTED,
    catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", showLegend: false,
    valGridLine: { color: GRID, size: 1 }, catGridLine: { style: "none" }, catAxisLineColor: BORDER, valAxisLineShow: false,
  });
  const px = cx + cw * L.x, pw = cw * L.w, py = cy + ch * L.y, ph = ch * L.h;
  const X = (i) => px + pw * (i + 0.5) / t.length, Y = (v) => py + ph * (1 - (v - 80) / 180);
  arrow(s, px, Y(180), px + pw, Y(180), "8A96A3", 2, false, "dash");
  text(s, "180 limit", { x: px + 0.1, y: Y(180) + 0.06, w: 1.6, h: 0.35, fontSize: 18, color: MUTED });
  const iLunch = t.indexOf("11:45");
  arrow(s, X(iLunch), py, X(iLunch), py + ph, MUTED, 1.5, false, "dash");
  text(s, "lunch", { x: X(iLunch) + 0.08, y: py + 0.05, w: 1.2, h: 0.35, fontSize: 18, color: MUTED });
  text(s, `+${Math.round(D.e1.rise)} mg/dL`, { x: X(20), y: Y(259), w: 3.2, h: 0.55, fontSize: 30, bold: true, color: C.accent2 });
  const cards = [
    ["MdPerson", "User", "Adult with type 2 diabetes and a CGM", C.accent1],
    ["MdTrendingUp", "Problem", "Meal spikes; generic advice is ignored", C.accent2],
    ["MdBalance", "Decision", "Which change after this meal?", C.accent3],
  ];
  for (let i = 0; i < cards.length; i++) {
    const [ic, label, body, col] = cards[i];
    const x = 8.75, y = 1.45 + i * 1.85;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 3.98, h: 1.6, fill: { color: CARD }, line: { color: CARD }, rectRadius: 0.1 });
    await iconCircle(s, ic, x + 0.2, y + 0.42, 0.76, col);
    text(s, label, { x: x + 1.12, y: y + 0.16, w: 2.75, h: 0.4, fontSize: 22, bold: true });
    text(s, body, { x: x + 1.12, y: y + 0.58, w: 2.75, h: 0.9, fontSize: 20, color: C.text1 });
  }
  s.addNotes("[≈30 s] Our user is an adult with type 2 diabetes who wears a glucose sensor. This is real CGMacros data: after this lunch, glucose rose by 119 mg/dL and stayed above 180 for 80 minutes. Such spikes are common and modifiable, but generic advice is ignored because it does not fit the person. Ward supports one decision: what to change after this kind of meal — walk, swap the starch, change the food order, eat less starch, or nothing.");

  // ===== 3 Architecture =====
  pres.addSection({ title: "System" });
  s = pres.addSlide({ masterName: "WARD_CONTENT", sectionTitle: "System" });
  s.addText("Architecture: one cognitive cycle", { placeholder: "title" });
  const BW = 2.55, BH = 1.1, xs = [1.75, 4.55, 7.35, 10.15], yTop = 2.05, yBot = 4.45;
  const stages = [
    [1, "Perception", "features", xs[0], yTop], [2, "Attention", "focus", xs[1], yTop],
    [3, "Memory", "history, barriers", xs[2], yTop], [4, "Reasoning", "options, constraints", xs[3], yTop],
    [5, "Decision-making", "proposal", xs[3], yBot], [6, "Action", "message, files", xs[2], yBot],
    [7, "Learning", "updated model", xs[1], yBot],
  ];
  for (const [n, name, outp, x, y] of stages) {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: BW, h: BH, fill: { color: CARD }, line: { color: BORDER, width: 1 },
      rectRadius: 0.1, objectName: `stage ${n}` });
    badge(s, n, x - 0.18, y - 0.18, STAGE[n]);
    text(s, name, { x: x + 0.38, y: y + 0.14, w: BW - 0.45, h: 0.42, fontSize: 21, bold: true });
    text(s, outp, { x: x + 0.38, y: y + 0.58, w: BW - 0.45, h: 0.38, fontSize: 18, color: MUTED });
  }
  const midT = yTop + BH / 2, midB = yBot + BH / 2;
  arrow(s, xs[0] + BW, midT, xs[1] - 0.04, midT); arrow(s, xs[1] + BW, midT, xs[2] - 0.04, midT);
  arrow(s, xs[2] + BW, midT, xs[3] - 0.04, midT);
  arrow(s, xs[3] + BW / 2, yTop + BH, xs[3] + BW / 2, yBot - 0.04);
  arrow(s, xs[3], midB, xs[2] + BW + 0.04, midB); arrow(s, xs[2], midB, xs[1] + BW + 0.04, midB);
  // learning → memory (next cycle)
  const lx = xs[1] + BW / 2, mx = xs[2] + BW / 2, yLoop = 3.72;
  arrow(s, lx, yBot, lx, yLoop, C.accent4, 2.25, false);
  arrow(s, lx, yLoop, mx, yLoop, C.accent4, 2.25, false);
  arrow(s, mx, yLoop, mx, yTop + BH + 0.04, C.accent4, 2.25, true);
  text(s, "next cycle", { x: lx + 0.15, y: yLoop - 0.42, w: 2.2, h: 0.36, fontSize: 18, color: C.accent4, bold: true });
  // inputs
  const ins = ["MdMonitorHeart", "MdEditNote", "MdPhotoCamera", "MdMic"];
  for (let i = 0; i < ins.length; i++) await iconCircle(s, ins[i], 0.55 + (i % 2) * 0.44, 2.08 + Math.floor(i / 2) * 0.52, 0.42, C.accent5);
  arrow(s, 1.46, midT, xs[0] - 0.04, midT, MUTED, 2);
  // DSS + human
  const dx = xs[3] - 0.65, dy = 5.75, DW = BW + 0.65;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: dx, y: dy, w: DW, h: 1.0, fill: { color: SOFT_CORAL }, line: { color: C.accent2, width: 1.5 },
    rectRadius: 0.1, objectName: "DSS" });
  await iconCircle(s, "MdPerson", dx + 0.15, dy + 0.2, 0.6, C.accent2);
  text(s, "DSS: ranking + why", { x: dx + 0.85, y: dy + 0.1, w: DW - 0.95, h: 0.4, fontSize: 18, bold: true, color: C.accent2 });
  text(s, "you decide", { x: dx + 0.85, y: dy + 0.5, w: DW - 0.95, h: 0.4, fontSize: 18, bold: true, color: C.text1 });
  arrow(s, xs[3] + BW / 2, yBot + BH, xs[3] + BW / 2, dy - 0.04, C.accent2, 2);
  arrow(s, dx, dy + 0.5, xs[2] + BW / 2, dy + 0.5, C.accent2, 2, false);
  arrow(s, xs[2] + BW / 2, dy + 0.5, xs[2] + BW / 2, yBot + BH + 0.04, C.accent2, 2, true);
  s.addNotes("[≈35 s] One pipeline, seven separate modules: each stage's output is the next stage's input. Perception turns sensor data, the meal note, a photo and a voice note into features; Attention selects what matters; Memory brings back history and barriers; Reasoning infers the options and constraints; Decision-making makes Ward's own proposal. The DSS shows the ranking and why — and you decide. Action delivers the result, and Learning updates the model and weights for the next cycle.");

  // ===== 4 Perception + Attention =====
  s = pres.addSlide({ masterName: "WARD_CONTENT", sectionTitle: "System" });
  s.addText("Perception + Attention", { placeholder: "title" });
  header(s, 1, "Perception", 0.6, 1.4, STAGE[1]);
  const pin = [["MdMonitorHeart", "CGM"], ["MdEditNote", "note"], ["MdPhotoCamera", "photo"], ["MdMic", "voice"]];
  for (let i = 0; i < pin.length; i++) {
    const x = 0.75 + i * 1.42;
    await iconCircle(s, pin[i][0], x, 2.25, 0.95, C.accent5);
    text(s, pin[i][1], { x: x - 0.25, y: 3.28, w: 1.45, h: 0.38, fontSize: 18, color: MUTED, align: "center" });
  }
  arrow(s, 3.38, 3.75, 3.38, 4.2, MUTED, 2);
  const chips = [[`peak ${Math.round(D.e1.peak)}`, 0.75], [`rise +${Math.round(D.e1.rise)}`, 3.45]];
  for (const [label, x] of chips) {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 4.3, w: 2.45, h: 0.8, fill: { color: "E0F2F5" }, line: { color: "E0F2F5" }, rectRadius: 0.12 });
    text(s, label, { x, y: 4.3, w: 2.45, h: 0.8, fontSize: 26, bold: true, color: C.accent5, align: "center", valign: "middle" });
  }
  await methodTile(s, 0.6, 5.7, 5.8, "Two-sensor fusion, features", "robust to noisy data");
  header(s, 2, "Attention", 6.95, 1.4, STAGE[2]);
  const att = [...D.e4_attention].reverse(); // bar charts draw the first category at the bottom
  const catNames = { "low glucose": "Night low", "reported symptoms": "Symptoms", "Libre-only low": "Sensor artefact" };
  const nameOf = (item) => Object.entries(catNames).find(([k]) => item.startsWith(k))[1];
  const bx = 6.95, by = 2.15, bw = 5.8, bh = 3.3, BL = { x: 0.38, y: 0.06, w: 0.56, h: 0.76 };
  s.addChart(pres.charts.BAR, [
    { name: "selected", labels: att.map((a) => nameOf(a.item)), values: att.map((a) => (a.gate === "ignored" ? 0 : a.score)) },
    { name: "ignored", labels: att.map((a) => nameOf(a.item)), values: att.map((a) => (a.gate === "ignored" ? a.score : 0)) },
  ], {
    x: bx, y: by, w: bw, h: bh, layout: BL, barDir: "bar", barGrouping: "stacked", barGapWidthPct: 55,
    chartColors: [HEX.accent3, "9AA5B1"], valAxisMinVal: 0, valAxisMaxVal: 1, valAxisMajorUnit: 0.5, valAxisLabelFormatCode: "0%",
    catAxisLabelFontSize: 18, valAxisLabelFontSize: 18, catAxisLabelColor: C.text1, valAxisLabelColor: MUTED,
    catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", showLegend: false,
    valGridLine: { color: GRID, size: 1 }, catGridLine: { style: "none" }, catAxisLineColor: BORDER,
  });
  const bpx = bx + bw * BL.x, bpw = bw * BL.w, bpy = by + bh * BL.y, bph = bh * BL.h;
  const thrX = bpx + bpw * 0.4;
  arrow(s, thrX, bpy - 0.12, thrX, bpy + bph, C.accent2, 2, false, "dash");
  text(s, "threshold", { x: thrX + 0.08, y: bpy - 0.2, w: 1.6, h: 0.35, fontSize: 18, color: C.accent2, bold: true });
  const iIgn = att.findIndex((a) => a.gate === "ignored");
  const yIgn = bpy + bph * (1 - (iIgn + 0.5) / att.length);
  text(s, "ignored", { x: bpx + bpw * att[iIgn].score + 0.12, y: yIgn - 0.18, w: 1.4, h: 0.36, fontSize: 18, color: MUTED, bold: true });
  await methodTile(s, 6.95, 5.7, 5.8, "Weighted salience + IsolationForest", "safety items first");
  s.addNotes("[≈30 s] Perception fuses two real glucose sensors, fills short gaps and extracts features such as the peak and the rise; text uses rule-based NLP, photos and voice an optional ViT and Whisper. Attention scores every item with named weights plus an IsolationForest novelty signal. Here, at night: a confirmed low and the symptoms pass the threshold; a false low from one sensor scores 0.1 and is ignored.");

  // ===== 5 Memory + Learning =====
  s = pres.addSlide({ masterName: "WARD_CONTENT", sectionTitle: "System" });
  s.addText("Memory + Learning", { placeholder: "title" });
  header(s, 3, "Memory", 0.6, 1.4, STAGE[3]);
  const eff = D.effects;
  const withM = eff[0], noM = eff[2];
  const hdr = (t2, fill, color) => ({ text: t2, options: { bold: true, fill: { color: fill }, color, align: "center" } });
  const cell = (t2, o = {}) => ({ text: t2, options: Object.assign({ align: "center" }, o) });
  s.addTable([
    [hdr("", "FFFFFF", HEX.dk1), hdr("with memory", HEX.accent4, "FFFFFF"), hdr("without", "9AA5B1", "FFFFFF")],
    [cell("walk", { bold: true, align: "left" }), cell(withM.walk, { color: HEX.accent2, bold: true }), cell(noM.walk)],
    [cell("evidence", { bold: true, align: "left" }), cell(String(withM["personal evidence"]), { color: HEX.accent3, bold: true }),
      cell(String(noM["personal evidence"]))],
  ], { x: 0.6, y: 2.35, w: 5.8, colW: [1.7, 2.15, 1.95], rowH: 0.95, fontSize: 24, color: HEX.dk1, valign: "middle",
    border: { type: "solid", pt: 1, color: BORDER }, margin: [0.05, 0.12, 0.05, 0.12] });
  await methodTile(s, 0.6, 5.7, 5.8, "SQLite + working memory", "remembers barriers");
  header(s, 7, "Learning", 6.95, 1.4, STAGE[7]);
  s.addChart(pres.charts.LINE, [
    { name: "model", labels: D.curve.n.map((n) => (n % 5 === 0 ? String(n) : "")), values: D.curve.model },
    { name: "mean", labels: D.curve.n.map((n) => (n % 5 === 0 ? String(n) : "")), values: D.curve.base },
  ], {
    x: 6.95, y: 1.95, w: 5.8, h: 3.6, chartColors: [HEX.accent4, "9AA5B1"], lineSize: 4, lineDataSymbol: "none",
    valAxisMinVal: 0, valAxisMaxVal: 70, valAxisMajorUnit: 20, catAxisLabelFrequency: 1, catAxisLabelRotate: 0,
    catAxisLabelFontSize: 18, valAxisLabelFontSize: 18, catAxisLabelColor: MUTED, valAxisLabelColor: MUTED,
    catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
    showLegend: true, legendPos: "t", legendFontSize: 18, legendFontFace: "+mn-lt", legendColor: HEX.dk1,
    showValAxisTitle: true, valAxisTitle: "error, mg/dL", valAxisTitleFontSize: 18, valAxisTitleColor: MUTED, valAxisTitleFontFace: "+mn-lt",
    showCatAxisTitle: true, catAxisTitle: "meals learned", catAxisTitleFontSize: 18, catAxisTitleColor: MUTED, catAxisTitleFontFace: "+mn-lt",
    valGridLine: { color: GRID, size: 1 }, catGridLine: { style: "none" }, catAxisLineColor: BORDER,
  });
  await methodTile(s, 6.95, 5.7, 5.8, "Ridge, Beta, policy updates", "works with few meals");
  s.addNotes("[≈35 s] Memory is SQLite long-term memory plus working memory, and it changes results. For the same lunch, with memory the walk is blocked — the person said they can't walk after lunch at work — and Ward has personal evidence; without memory, neither. Learning: a personal ridge model of the glucose rise, retrained every meal; Beta acceptance from feedback; and policy weights that move when the person overrides Ward. The model's error falls to 29 mg/dL, while predicting the mean stays near 58.");

  // ===== 6 Reasoning, Decision-making, Action =====
  s = pres.addSlide({ masterName: "WARD_CONTENT", sectionTitle: "System" });
  s.addText("Reasoning, Decision-making, Action", { placeholder: "title" });
  const colX = [0.6, 4.88, 9.16], colW = 3.6;
  header(s, 4, "Reasoning", colX[0], 1.4, STAGE[4], colW);
  const kg = ["burrito", "white rice", "fast carbs", "spike"];
  for (let i = 0; i < kg.length; i++) {
    const y = 2.15 + i * 0.86;
    const last = i === kg.length - 1;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: colX[0] + 0.35, y, w: 2.9, h: 0.58, rectRadius: 0.29,
      fill: { color: last ? SOFT_CORAL : "E7F1F8" }, line: { color: last ? HEX.accent2 : HEX.accent1, width: 1.25 } });
    text(s, kg[i], { x: colX[0] + 0.35, y, w: 2.9, h: 0.58, fontSize: 22, bold: true, align: "center", valign: "middle",
      color: last ? C.accent2 : C.accent1 });
    if (!last) arrow(s, colX[0] + 1.8, y + 0.58, colX[0] + 1.8, y + 0.84, MUTED, 2);
  }
  await methodTile(s, colX[0], 5.7, colW, "12 rules + graph", "traceable");
  header(s, 5, "Decision-making", colX[1], 1.4, STAGE[5], colW);
  const funnel = [["Safety gate", SOFT_CORAL, HEX.accent2], ["WSM", "E7F1F8", HEX.accent1], ["Proposal", "E3F1E4", HEX.accent3]];
  for (let i = 0; i < funnel.length; i++) {
    const y = 2.3 + i * 1.08, inset = i * 0.25;
    const [label, fill, col] = funnel[i];
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: colX[1] + 0.1 + inset, y, w: 3.4 - 2 * inset, h: 0.66, rectRadius: 0.1,
      fill: { color: fill }, line: { color: col, width: 1.25 } });
    text(s, label, { x: colX[1] + 0.1 + inset, y, w: 3.4 - 2 * inset, h: 0.66, fontSize: 22, bold: true, align: "center", valign: "middle", color: col });
    if (i < funnel.length - 1) arrow(s, colX[1] + 1.8, y + 0.66, colX[1] + 1.8, y + 1.03, MUTED, 2);
  }
  await methodTile(s, colX[1], 5.7, colW, "Safety, then WSM", "explainable choice");
  header(s, 6, "Action", colX[2], 1.4, STAGE[6], colW);
  const outs = [["MdPictureAsPdf", "PDF"], ["MdEmail", "e-mail"], ["MdEvent", "calendar"], ["MdStorage", "record"]];
  for (let i = 0; i < outs.length; i++) {
    const x = colX[2] + 0.25 + (i % 2) * 1.75, y = 2.25 + Math.floor(i / 2) * 1.6;
    await iconCircle(s, outs[i][0], x + 0.25, y, 0.9, C.accent1);
    text(s, outs[i][1], { x: x - 0.1, y: y + 0.95, w: 1.6, h: 0.38, fontSize: 18, color: MUTED, align: "center" });
  }
  await methodTile(s, colX[2], 5.7, colW, "Standard formats", "reaches people");
  s.addNotes("[≈30 s] Reasoning forward-chains twelve IF–THEN rules over a knowledge graph — burrito, white rice, fast carbohydrate, spike — and shows every step. Decision-making applies the safety gate first, so lows go to a professional, then ranks the options by WSM with Ward's policy weights: that is Ward's own choice. Action makes the result leave the app: a message, a PDF report, an e-mail, a calendar reminder and database records.");

  // ===== 7 DSS =====
  pres.addSection({ title: "Decision support" });
  s = pres.addSlide({ masterName: "WARD_CONTENT", sectionTitle: "Decision support" });
  s.addText("DSS: Ward recommends, you decide", { placeholder: "title" });
  const wImgH = 5.3, wImgW = wImgH * 726 / 1150;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6 - 0.06, y: 1.35 - 0.06, w: wImgW + 0.12, h: wImgH + 0.12, fill: { color: "FFFFFF" },
    line: { color: BORDER, width: 1 }, rectRadius: 0.06 });
  s.addImage({ path: path.join(DIR, "images", "dss_weights.png"), x: 0.6, y: 1.35, w: wImgW, h: wImgH, altText: "DSS weight sliders" });
  const rX = 0.6 + wImgW + 0.35, rW = 5.15, rH = rW * 764 / 1176;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: rX - 0.06, y: 1.35 - 0.06, w: rW + 0.12, h: rH + 0.12, fill: { color: "FFFFFF" },
    line: { color: BORDER, width: 1 }, rectRadius: 0.06 });
  s.addImage({ path: path.join(DIR, "images", "dss_reco.png"), x: rX, y: 1.35, w: rW, h: rH, altText: "DSS recommendation and ranking" });
  // you decide
  const yd = 1.35 + rH + 0.35;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: rX - 0.06, y: yd, w: rW + 0.12, h: 6.9 - yd, fill: { color: SOFT_CORAL },
    line: { color: HEX.accent2, width: 1.5 }, rectRadius: 0.1, objectName: "you decide" });
  await iconCircle(s, "MdHowToReg", rX + 0.2, yd + (6.9 - yd) / 2 - 0.42, 0.84, C.accent2);
  text(s, "You confirm any option; Action executes it", { x: rX + 1.25, y: yd + 0.15, w: rW - 1.4, h: 6.9 - yd - 0.3,
    fontSize: 22, bold: true, valign: "middle", color: C.text1 });
  const steps = [["1", "4–6 alternatives"], ["2", "6 criteria: ↑ benefit, ↓ cost"], ["3", "Weights: sliders or AHP"],
    ["4", "WSM rank + why"], ["5", "What-if, Monte Carlo"]];
  const sx = rX + rW + 0.4, sw = W - 0.6 - sx;
  for (let i = 0; i < steps.length; i++) {
    const y = 1.4 + i * 1.1;
    badge(s, steps[i][0], sx, y + 0.05, C.accent2, 0.46);
    text(s, steps[i][1], { x: sx + 0.6, y, w: sw - 0.6, h: 0.95, fontSize: 20, bold: i === 3, valign: "top" });
  }
  s.addNotes("[≈35 s] The DSS. Reasoning gives four to six alternatives, each scored on six criteria: three benefits — expected reduction from the personal model, acceptance from feedback, personal evidence from memory — and three costs — time, effort and risk. You set the weights with sliders or AHP. WSM ranks, TOPSIS cross-checks, and the explanation shows each criterion's contribution. What-if, sensitivity and Monte Carlo test robustness. Then you confirm any option, and Action executes it.");

  // ===== 8 Results =====
  pres.addSection({ title: "Evaluation" });
  s = pres.addSlide({ masterName: "WARD_CONTENT", sectionTitle: "Evaluation" });
  s.addText("Results and quality evaluation", { placeholder: "title" });
  const a = D.agreement;
  const stats = [
    [`${D.suite_pass}/5`, "scenarios correct", C.accent3],
    [`${Math.round(D.curve.model_mae)} vs ${Math.round(D.curve.base_mae)}`, "mg/dL error, model vs mean", C.accent4],
    [`${D.lecture7}/6`, "Lecture 7 checks", C.accent1],
    [`${Math.round(a.E3 * 100)}–${Math.round(a.E1 * 100)} %`, "WSM = TOPSIS winner", C.accent5],
  ];
  for (let i = 0; i < stats.length; i++) {
    const x = 0.6 + i * 3.1, y = 1.55;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 2.85, h: 2.75, fill: { color: CARD }, line: { color: CARD }, rectRadius: 0.12 });
    text(s, stats[i][0], { x, y: y + 0.35, w: 2.85, h: 1.1, fontSize: 48, bold: true, color: stats[i][2], align: "center", valign: "middle" });
    text(s, stats[i][1], { x: x + 0.2, y: y + 1.6, w: 2.45, h: 0.9, fontSize: 20, color: C.text1, align: "center" });
  }
  // learning effect: same E3 lunch, old vs learned model
  const ly = 4.85;
  text(s, "Same E3 lunch:", { x: 0.6, y: ly + 0.22, w: 2.5, h: 0.5, fontSize: 22, bold: true });
  const pills = [["E1-era model", "keep routine", "9AA5B1"], ["learned model", "swap starch", HEX.accent3]];
  for (let i = 0; i < pills.length; i++) {
    const x = 3.2 + i * 4.85;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: ly, w: 4.0, h: 0.95, fill: { color: i ? "E3F1E4" : CARD },
      line: { color: pills[i][2], width: 1.5 }, rectRadius: 0.47 });
    text(s, [{ text: pills[i][0] + ": ", options: { color: MUTED } }, { text: pills[i][1], options: { bold: true, color: i ? HEX.accent3 : HEX.dk1 } }],
      { x, y: ly, w: 4.0, h: 0.95, fontSize: 22, align: "center", valign: "middle" });
  }
  arrow(s, 7.25, ly + 0.475, 8.0, ly + 0.475, MUTED, 2.5);
  s.addNotes("[≈30 s] Results: all five scenarios reach the expected decision. Predicting each meal only from earlier ones, the personal model's error is 29 mg/dL against 58 for the mean. Our WSM, TOPSIS and AHP reproduce Lecture 7 exactly, and WSM and TOPSIS agree on the winner for 83 to 90 percent of random weights. Learning matters: the same lunch with the first model gives 'keep routine'; with the learned model, the swap.");

  // ===== 9 Limitations =====
  s = pres.addSlide({ masterName: "WARD_CONTENT", sectionTitle: "Evaluation" });
  s.addText("Limitations, risks, ethics", { placeholder: "title" });
  const lim = [["MdPerson", "n = 1 participant", C.accent4], ["MdReplay", "Replay, scripted feedback", C.accent4],
    ["MdTune", "Ratings: our judgement", C.accent6], ["MdLocalHospital", "Not a medical device", C.accent2],
    ["MdLock", "Local, consent, forget", C.accent1], ["MdHowToReg", "Human decides", C.accent3]];
  for (let i = 0; i < lim.length; i++) {
    const x = 0.6 + (i % 3) * 4.1, y = 1.5 + Math.floor(i / 3) * 2.3;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 3.85, h: 2.0, fill: { color: CARD }, line: { color: CARD }, rectRadius: 0.12 });
    await iconCircle(s, lim[i][0], x + 0.3, y + 0.55, 0.9, lim[i][2]);
    text(s, lim[i][1], { x: x + 1.4, y: y + 0.3, w: 2.3, h: 1.4, fontSize: 22, bold: true, valign: "middle" });
  }
  text(s, "Data: CGMacros, PhysioNet, CC BY-NC-SA 4.0", { x: 0.6, y: 6.25, w: 10, h: 0.4, fontSize: 18, color: MUTED });
  s.addNotes("[≈25 s] Limits: one participant and about thirty meals, so the model is associational, not causal. The data is replayed and our feedback scripted; effort ratings are our judgement. Ward is not a medical device: safety rules come first and lows escalate to a professional. Data stays local, media need consent, and memory can be deleted. The person decides and stays responsible.");

  // ===== 10 Conclusions → demo =====
  pres.addSection({ title: "Close" });
  s = pres.addSlide({ masterName: "WARD_DARK", sectionTitle: "Close" });
  s.addText("Ward closes the loop", { placeholder: "title" });
  const conc = [["MdViewModule", "Seven modules, one pipeline"], ["MdInsights", "DSS ranks and explains; you decide"],
    ["MdAutorenew", "Learns from your feedback"]];
  for (let i = 0; i < conc.length; i++) {
    const y = 2.0 + i * 1.15;
    await iconCircle(s, conc[i][0], 0.6, y, 0.8, C.accent1);
    text(s, conc[i][1], { x: 1.65, y: y + 0.08, w: 8, h: 0.65, fontSize: 28, color: C.background1, valign: "middle" });
  }
  const rcx = 10.0, rcy = 3.95, R = 2.1;
  s.addShape(pres.shapes.OVAL, { x: rcx - R, y: rcy - R, w: 2 * R, h: 2 * R, fill: { color: "16324F", transparency: 100 },
    line: { color: "5B7A9C", width: 2.5 }, objectName: "cycle ring" });
  for (let k = 1; k <= 7; k++) {
    const a = (-90 + (k - 1) * 360 / 7) * Math.PI / 180, d = 0.82;
    badge(s, k, rcx + R * Math.cos(a) - d / 2, rcy + R * Math.sin(a) - d / 2, STAGE[k], d);
  }
  await iconCircle(s, "MdPerson", rcx - 0.75, rcy - 0.75, 1.5, C.accent2);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 5.75, w: 5.6, h: 1.0, fill: { color: C.accent2 }, line: { color: C.accent2 },
    rectRadius: 0.5, objectName: "demo cue" });
  s.addImage({ data: await icon("MdPlayCircle", "FFFFFF"), x: 0.85, y: 5.92, w: 0.66, h: 0.66 });
  text(s, "Live demo: E1 → E3", { x: 1.7, y: 5.75, w: 4.4, h: 1.0, fontSize: 28, bold: true, color: C.background1, valign: "middle" });
  s.addNotes("[≈15 s] Ward closes the cognitive loop: seven separate modules in one pipeline, a DSS that ranks and explains " +
    "while the person decides, and learning from feedback. Now the live demo: scenario E1, then E3 after feedback.");

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
}

build().catch((e) => { console.error(e); process.exit(1); });
