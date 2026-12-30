// Build an EV charging offer deck (intro deck, technical offer, financial slides) in the default clean template.
// Usage: node build_deck.js spec.json [path/to/pptx-skill/scripts/apply_theme.js]
// spec: { output, style:{primary,accent,highlight,font,logo}, company:{name,confidential,website}, slides:[...] }
// Slide types: cover, section, bullets, twocol, table, spec, image, gallery, gantt, steps, kpis, chart, closing.
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const spec = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const applyThemePath = process.argv[3];
const st = Object.assign({ primary: "0B3C49", accent: "1B998B", highlight: "F2A541", font: "Calibri" }, spec.style || {});
const co = Object.assign({ name: "Your Company" }, spec.company || {});
const conf = (co.confidential || `${co.name} - Confidential`);
const baseDir = path.dirname(path.resolve(process.argv[2]));
const resolve = (p) => (p ? (path.isAbsolute(p) ? p : path.join(baseDir, p)) : null);
const exists = (p) => p && fs.existsSync(p);
const clean = (h) => String(h || "").replace(/^#/, "").slice(0, 6).toUpperCase();

const THEME = {
  name: `${co.name} offer`.replace(/&/g, "and"),
  headFontFace: st.font, bodyFontFace: st.font,
  colors: { dk1: "1B1F23", lt1: "FFFFFF", dk2: clean(st.primary), lt2: "EEF3F4", accent1: clean(st.accent),
    accent2: clean(st.highlight), accent3: "2E6F9E", accent4: "7A8B99", accent5: "D1495B", accent6: "66C7B8",
    hlink: "2E6F9E", folHlink: "7A8B99" },
};
const HEX = { text: "1B1F23", muted: "5E6B75", primary: THEME.colors.dk2, accent: THEME.colors.accent1, light: "EEF3F4",
  line: "D5DDE1", white: "FFFFFF", highlight: THEME.colors.accent2 };

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.theme = { headFontFace: st.font, bodyFontFace: st.font };
pres.company = co.name.replace(/&/g, "&amp;");
pres.title = spec.title || "Offer";
const C = pres.SchemeColor;
const W = 10, H = 5.625, M = 0.5;

pres.defineSlideMaster({ title: "COVER", background: { color: HEX.primary }, objects: [
  { placeholder: { options: { name: "title", type: "title", x: M, y: 1.35, w: 5.6, h: 1.6, fontSize: 32, bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
  { placeholder: { options: { name: "body", type: "body", x: M, y: 3.1, w: 5.6, h: 0.9, fontSize: 16, color: C.background2, valign: "top", margin: 0 }, text: "" } },
] });
pres.defineSlideMaster({ title: "SECTION", background: { color: HEX.primary }, objects: [
  { placeholder: { options: { name: "title", type: "title", x: M, y: 2.2, w: 8.5, h: 1.0, fontSize: 36, bold: true, color: C.background1, align: "left", margin: 0 }, text: "" } },
] });
pres.defineSlideMaster({ title: "CONTENT", background: { color: HEX.white },
  objects: [{ text: { text: conf, options: { x: M, y: 5.22, w: 6, h: 0.25, fontSize: 9, color: HEX.muted, margin: 0 } } },
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.32, w: 9, h: 0.62, fontSize: 28, bold: true, color: C.text2, valign: "middle", align: "left", margin: 0 }, text: "" } }],
  slideNumber: { x: 9.0, y: 5.2, w: 0.5, h: 0.28, fontSize: 9, color: HEX.muted, align: "right" } });
pres.defineSlideMaster({ title: "CLOSING", background: { color: HEX.primary }, objects: [
  { placeholder: { options: { name: "title", type: "title", x: M, y: 1.6, w: 9, h: 1.0, fontSize: 40, bold: true, color: C.background1, align: "left", margin: 0 }, text: "" } },
  { placeholder: { options: { name: "body", type: "body", x: M, y: 2.8, w: 9, h: 1.6, fontSize: 16, color: C.background2, valign: "top", margin: 0 }, text: "" } },
] });

let section = spec.first_section || "Introduction";
pres.addSection({ title: section });
function add(master) {
  const o = { masterName: master };
  if (section) o.sectionTitle = section;
  return pres.addSlide(o);
}
function kicker(s, text, y = 0.95) {
  if (text) s.addText(text, { x: M, y, w: 9, h: 0.32, fontSize: 13, color: HEX.muted, margin: 0, isTextBox: true });
}
function placeholderBox(s, x, y, w, h, label) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: HEX.light }, line: { color: HEX.line, dashType: "dash", width: 1 } });
  s.addText(label || "Drawing to be added", { x: x + 0.2, y: y + h / 2 - 0.3, w: w - 0.4, h: 0.6, fontSize: 13, color: HEX.muted, align: "center", italic: true, isTextBox: true });
}
function picture(s, img, x, y, w, h, label) {
  const p = resolve(img);
  if (exists(p)) s.addImage({ path: p, x, y, w, h, sizing: { type: "contain", w, h } });
  else placeholderBox(s, x, y, w, h, label);
}
function bulletsText(items, size = 14) {
  return items.map((it, i) => {
    const runs = [];
    if (typeof it === "string") runs.push({ text: it, options: { bullet: { indent: 14 }, fontSize: size, color: HEX.text, paraSpaceAfter: 6, breakLine: i < items.length - 1 } });
    else {
      runs.push({ text: (it.head ? it.head + (it.text ? ": " : "") : ""), options: { bullet: { indent: 14 }, bold: true, fontSize: size, color: HEX.text } });
      runs.push({ text: it.text || "", options: { fontSize: size, color: HEX.text, paraSpaceAfter: 6, breakLine: i < items.length - 1 } });
    }
    return runs;
  }).flat();
}
function iconRows(s, items, x, y, w, maxH) {
  const n = items.length, gap = 0.12, rowH = Math.min(0.95, (maxH - gap * (n - 1)) / n);
  items.forEach((it, i) => {
    const yy = y + i * (rowH + gap);
    s.addShape(pres.shapes.OVAL, { x, y: yy + 0.04, w: 0.42, h: 0.42, fill: { color: HEX.accent }, line: { color: HEX.accent } });
    s.addText(String(i + 1), { x, y: yy + 0.04, w: 0.42, h: 0.42, fontSize: 13, bold: true, color: HEX.white, align: "center", valign: "middle", margin: 0, isTextBox: true });
    const head = typeof it === "string" ? it : it.head; const text = typeof it === "string" ? "" : it.text;
    s.addText([{ text: head || "", options: { bold: true, fontSize: 14, color: HEX.text, breakLine: !!text } },
      ...(text ? [{ text, options: { fontSize: 12, color: HEX.muted } }] : [])],
      { x: x + 0.6, y: yy, w: w - 0.6, h: rowH, valign: "top", margin: 0, isTextBox: true, fit: "shrink" });
  });
}
function table(s, columns, rows, x, y, w, widths, fontSize = 11) {
  const colW = widths && widths.length === columns.length ? widths.map((v) => (v * w) / widths.reduce((a, b) => a + b, 0)) : columns.map(() => w / columns.length);
  const head = columns.map((c) => ({ text: String(c), options: { bold: true, color: HEX.white, fill: { color: HEX.primary }, fontSize } }));
  const body = rows.map((r, ri) => r.map((c) => ({ text: c === null || c === undefined ? "" : String(c), options: { fontSize, color: HEX.text, fill: { color: ri % 2 ? HEX.light : HEX.white } } })));
  s.addTable([head, ...body], { x, y, w, colW, border: { type: "solid", pt: 0.5, color: HEX.line }, margin: 0.05, valign: "middle", autoPage: false });
}

for (const sl of spec.slides) {
  if (sl.type === "section") { section = sl.title; pres.addSection({ title: sl.title }); }

  if (sl.type === "cover") {
    const s = add("COVER");
    s.addText(sl.title, { placeholder: "title" });
    s.addText([sl.client ? { text: `Prepared for ${sl.client}`, options: { breakLine: true } } : null, { text: [sl.date, sl.ref].filter(Boolean).join("  ·  ") }].filter(Boolean), { placeholder: "body" });
    picture(s, sl.image, 6.4, 0.6, 3.1, 4.4, " ");
    const logo = resolve(st.logo);
    if (exists(logo)) s.addImage({ path: logo, x: M, y: 0.45, w: 1.6, h: 0.6, sizing: { type: "contain", w: 1.6, h: 0.6 } });
    else s.addText(co.name, { x: M, y: 0.45, w: 4, h: 0.5, fontSize: 18, bold: true, color: HEX.white, margin: 0, isTextBox: true });
    if (co.website) s.addText(co.website, { x: M, y: 4.85, w: 4, h: 0.3, fontSize: 11, color: HEX.light, margin: 0, isTextBox: true });
  } else if (sl.type === "section") {
    const s = add("SECTION");
    if (sl.number) s.addText(String(sl.number), { x: M, y: 1.45, w: 2, h: 0.7, fontSize: 40, bold: true, color: HEX.highlight, margin: 0, isTextBox: true });
    s.addText(sl.title, { placeholder: "title" });
  } else if (sl.type === "closing") {
    const s = add("CLOSING");
    s.addText(sl.title || "Thank you", { placeholder: "title" });
    s.addText((sl.lines || []).map((l, i, a) => ({ text: l, options: { breakLine: i < a.length - 1 } })), { placeholder: "body" });
  } else {
    // content slide types; tables auto-split
    if (sl.type === "table" && sl.rows && sl.rows.length > (sl.max_rows || 9)) {
      const per = sl.max_rows || 9, parts = Math.ceil(sl.rows.length / per);
      for (let i = 0; i < parts; i++) {
        const s = add("CONTENT");
        s.addText(`${sl.title} (${i + 1} of ${parts})`, { placeholder: "title" });
        kicker(s, sl.kicker);
        table(s, sl.columns, sl.rows.slice(i * per, (i + 1) * per), M, sl.kicker ? 1.4 : 1.15, 9, sl.widths, sl.font_size || 11);
        if (sl.note) s.addText(sl.note, { x: M, y: 4.85, w: 9, h: 0.3, fontSize: 10, color: HEX.muted, margin: 0, isTextBox: true });
      }
      continue;
    }
    const s = add("CONTENT");
    s.addText(sl.title, { placeholder: "title" });
    kicker(s, sl.kicker);
    const top = sl.kicker ? 1.45 : 1.2, bottom = 5.0;
    if (sl.notes) s.addNotes(sl.notes);
    switch (sl.type) {
      case "bullets": {
        const hasImg = sl.image || sl.image_label;
        const w = hasImg ? 5.1 : 9;
        if (sl.style === "icons") iconRows(s, sl.items, M, top, w, bottom - top);
        else s.addText(bulletsText(sl.items), { x: M, y: top, w, h: bottom - top, valign: "top", margin: 0, isTextBox: true, fit: "shrink" });
        if (hasImg) picture(s, sl.image, 5.9, top, 3.6, bottom - top, sl.image_label);
        break;
      }
      case "twocol": {
        [sl.left, sl.right].forEach((col, i) => {
          const x = M + i * 4.65;
          s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: top, w: 4.35, h: bottom - top, rectRadius: 0.08, fill: { color: HEX.light }, line: { color: HEX.light } });
          s.addText(col.head, { x: x + 0.25, y: top + 0.15, w: 3.9, h: 0.4, fontSize: 16, bold: true, color: HEX.primary, margin: 0, isTextBox: true });
          s.addText(bulletsText(col.items, 13), { x: x + 0.25, y: top + 0.6, w: 3.9, h: bottom - top - 0.75, valign: "top", margin: 0, isTextBox: true, fit: "shrink" });
        });
        break;
      }
      case "table":
        table(s, sl.columns, sl.rows, M, top, 9, sl.widths, sl.font_size || 11);
        if (sl.note) s.addText(sl.note, { x: M, y: 4.85, w: 9, h: 0.3, fontSize: 10, color: HEX.muted, margin: 0, isTextBox: true });
        break;
      case "spec": {
        if (sl.product) s.addText(sl.product, { x: M, y: top - 0.05, w: 5.9, h: 0.35, fontSize: 14, bold: true, color: HEX.accent, margin: 0, isTextBox: true });
        const rows = sl.rows.slice(0, 12);
        table(s, ["Parameter", "Specification"], rows, M, top + 0.35, 5.9, [2, 3.4], 9);
        picture(s, sl.image, 6.75, top, 2.75, bottom - top - 0.55, "Product image");
        if (sl.source) s.addText(sl.source, { x: 6.75, y: bottom - 0.45, w: 2.75, h: 0.45, fontSize: 9, color: HEX.muted, margin: 0, isTextBox: true, fit: "shrink" });
        break;
      }
      case "image": {
        const side = sl.points && sl.points.length;
        picture(s, sl.image, M, top, side ? 5.8 : 9, (bottom - top) - (sl.caption ? 0.35 : 0), sl.image_label || "Drawing to be added");
        if (side) s.addText(bulletsText(sl.points, 12), { x: 6.55, y: top, w: 2.95, h: bottom - top, valign: "top", margin: 0, isTextBox: true, fit: "shrink" });
        if (sl.caption) s.addText(sl.caption, { x: M, y: bottom - 0.3, w: 9, h: 0.3, fontSize: 10, color: HEX.muted, margin: 0, isTextBox: true });
        break;
      }
      case "gallery": {
        const imgs = (sl.images && sl.images.length ? sl.images : [null, null, null]).slice(0, 6);
        const n = imgs.length, cols = n <= 3 ? n : 3, rows = Math.ceil(n / cols), gw = (9 - 0.3 * (cols - 1)) / cols, gh = ((bottom - top) - 0.3 * (rows - 1)) / rows;
        imgs.forEach((im, i) => picture(s, im, M + (i % cols) * (gw + 0.3), top + Math.floor(i / cols) * (gh + 0.3), gw, gh, sl.image_label || "Photo to be added"));
        break;
      }
      case "gantt": {
        const weeks = sl.weeks || 12, tasks = sl.tasks || [];
        const labelW = 2.9, gx = M + labelW, gw = 9 - labelW, cw = gw / weeks, rh = Math.min(0.42, (bottom - top - 0.55) / Math.max(tasks.length, 1));
        for (let wk = 0; wk < weeks; wk++) s.addText(`W${wk + 1}`, { x: gx + wk * cw, y: top, w: cw, h: 0.3, fontSize: 9, color: HEX.muted, align: "center", margin: 0, isTextBox: true });
        tasks.forEach((t, i) => {
          const y = top + 0.35 + i * rh;
          s.addShape(pres.shapes.RECTANGLE, { x: M, y, w: 9, h: rh, fill: { color: i % 2 ? HEX.white : HEX.light }, line: { color: i % 2 ? HEX.white : HEX.light } });
          s.addText(t[0], { x: M + 0.08, y, w: labelW - 0.1, h: rh, fontSize: 11, color: HEX.text, valign: "middle", margin: 0, isTextBox: true, fit: "shrink" });
          const a = Math.max(1, t[1]), b = Math.min(weeks, t[2] || t[1]);
          s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: gx + (a - 1) * cw + 0.03, y: y + rh * 0.22, w: (b - a + 1) * cw - 0.06, h: rh * 0.56, rectRadius: 0.05, fill: { color: t[3] === "milestone" ? HEX.highlight : HEX.accent }, line: { color: t[3] === "milestone" ? HEX.highlight : HEX.accent } });
        });
        if (sl.note) s.addText(sl.note, { x: M, y: 4.85, w: 9, h: 0.3, fontSize: 10, color: HEX.muted, margin: 0, isTextBox: true });
        break;
      }
      case "steps": {
        const steps = sl.steps.slice(0, 6), n = steps.length, gap = 0.2, w = (9 - gap * (n - 1)) / n;
        steps.forEach((it, i) => {
          const x = M + i * (w + gap);
          s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: top + 0.2, w, h: Math.min(bottom - top - 0.3, 2.6), rectRadius: 0.08, fill: { color: HEX.light }, line: { color: HEX.light } });
          s.addShape(pres.shapes.OVAL, { x: x + 0.2, y: top + 0.4, w: 0.5, h: 0.5, fill: { color: HEX.accent }, line: { color: HEX.accent } });
          s.addText(String(i + 1), { x: x + 0.2, y: top + 0.4, w: 0.5, h: 0.5, fontSize: 15, bold: true, color: HEX.white, align: "center", valign: "middle", margin: 0, isTextBox: true });
          s.addText([{ text: it.head, options: { bold: true, fontSize: 14, color: HEX.text, breakLine: true } }, { text: it.text || "", options: { fontSize: 11, color: HEX.muted } }],
            { x: x + 0.2, y: top + 1.05, w: w - 0.4, h: Math.min(bottom - top - 1.3, 1.6), valign: "top", margin: 0, isTextBox: true, fit: "shrink" });
        });
        if (sl.note) s.addText(sl.note, { x: M, y: 4.85, w: 9, h: 0.3, fontSize: 10, color: HEX.muted, margin: 0, isTextBox: true });
        break;
      }
      case "kpis": {
        const tiles = sl.tiles.slice(0, 4), n = tiles.length, gap = 0.25, w = (9 - gap * (n - 1)) / n;
        tiles.forEach((t, i) => {
          const x = M + i * (w + gap);
          s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: top, w, h: 1.45, rectRadius: 0.08, fill: { color: i === 0 ? HEX.primary : HEX.light }, line: { color: i === 0 ? HEX.primary : HEX.light } });
          s.addText(t.label, { x: x + 0.2, y: top + 0.12, w: w - 0.4, h: 0.3, fontSize: 12, color: i === 0 ? HEX.light : HEX.muted, margin: 0, isTextBox: true });
          s.addText(t.value, { x: x + 0.2, y: top + 0.42, w: w - 0.4, h: 0.6, fontSize: 26, bold: true, color: i === 0 ? HEX.white : HEX.primary, margin: 0, isTextBox: true, fit: "shrink" });
          if (t.note) s.addText(t.note, { x: x + 0.2, y: top + 1.02, w: w - 0.4, h: 0.33, fontSize: 10, color: i === 0 ? HEX.light : HEX.muted, margin: 0, isTextBox: true, fit: "shrink" });
        });
        if (sl.items) s.addText(bulletsText(sl.items, 13), { x: M, y: top + 1.7, w: 9, h: bottom - top - 1.75, valign: "top", margin: 0, isTextBox: true, fit: "shrink" });
        break;
      }
      case "chart": {
        const ch = sl.chart, side = sl.items && sl.items.length;
        const data = ch.series.map((sr) => ({ name: sr.name, labels: ch.labels, values: sr.values }));
        const multi = ch.series.length > 1;
        s.addChart(ch.kind === "line" ? pres.charts.LINE : pres.charts.BAR, data, {
          x: M, y: top, w: side ? 6.1 : 9, h: bottom - top, barDir: "col", chartColors: [HEX.accent, HEX.primary, HEX.highlight].slice(0, Math.max(1, ch.series.length)),
          showTitle: !!ch.title, title: ch.title, titleFontSize: 12, titleColor: HEX.text, titleFontFace: "+mn-lt",
          showLegend: multi, legendPos: "b", legendFontSize: 10, legendFontFace: "+mn-lt",
          showValue: !!ch.show_values, dataLabelFontSize: 9, dataLabelFontFace: "+mn-lt", dataLabelFormatCode: ch.value_format || "#,##0", dataLabelPosition: ch.kind === "line" ? "t" : "outEnd",
          valAxisLabelFormatCode: ch.value_format || "#,##0", valAxisLabelFontSize: 9, catAxisLabelFontSize: 9, valAxisLabelFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt",
          valAxisLabelColor: HEX.muted, catAxisLabelColor: HEX.muted, valGridLine: { color: "E3E8EB", size: 0.5 }, catGridLine: { style: "none" },
          lineSize: 2, lineDataSymbolSize: 6,
        });
        if (side) s.addText(bulletsText(sl.items, 12), { x: 6.85, y: top, w: 2.65, h: bottom - top, valign: "top", margin: 0, isTextBox: true, fit: "shrink" });
        if (sl.note) s.addText(sl.note, { x: M, y: 4.85, w: 9, h: 0.3, fontSize: 10, color: HEX.muted, margin: 0, isTextBox: true });
        break;
      }
      default:
        s.addText(`Unknown slide type: ${sl.type}`, { x: M, y: top, w: 9, h: 0.5, fontSize: 14, isTextBox: true });
    }
  }
}

(async () => {
  const out = path.resolve(baseDir, spec.output || "offer.pptx");
  await pres.writeFile({ fileName: out });
  if (applyThemePath && fs.existsSync(applyThemePath)) {
    const { applyTheme } = require(path.resolve(applyThemePath));
    await applyTheme(out, THEME);
  }
  console.log(JSON.stringify({ written: out, slides: spec.slides.length, themed: !!applyThemePath }));
})();
