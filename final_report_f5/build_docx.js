// Converts paper_full.md into paper.docx (US Letter, styled headings, real tables, embedded figures).
// Pass --submission to build the concise standalone edition from submission.md.
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell, WidthType, ShadingType,
  ImageRun, AlignmentType, LevelFormat, BorderStyle, Footer, PageNumber, TableOfContents, PageBreak, Bookmark, InternalHyperlink,
} = require("docx");

const H = __dirname;
const concise = process.argv.includes("--submission");
const source = concise ? "submission.md" : "paper_full.md";
const output = concise ? "submission.docx" : "paper.docx";
const md = fs.readFileSync(path.join(H, source), "utf8").split(/\r?\n/);
const FONT = "Calibri", HEAD = "Cambria", INK = "14213D", ACCENT = "257DE0";
const PAGE_W = 12240, MARGIN = 1440, TEXT_W = PAGE_W - 2 * MARGIN; // 6.5 in of text

// inline markdown: **bold**, *italic*, `code`
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(...runs(t.slice(2, -2), { ...base, bold: true }));
    else if (t.startsWith("`")) out.push(new TextRun({ text: t.slice(1, -1), ...base, font: "Consolas", size: 19 }));
    else out.push(...runs(t.slice(1, -1), { ...base, italics: true }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}

function table(lines) {
  const rows = lines.filter((l, i) => !(i === 1 && /^\|[\s:|-]+\|$/.test(l.trim())))
    .map((l) => l.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((c) => c.trim()));
  const ncol = Math.max(...rows.map((r) => r.length));
  // column widths from content length, first column wider
  const len = Array.from({ length: ncol }, (_, j) => Math.max(4, ...rows.map((r) => Math.min(60, (r[j] || "").replace(/\*/g, "").length))));
  // Use stable widths for the submission's short column headings and numeric values.
  const submissionWeights = {
    Sector: [26, 23, 16, 10, 25],
    "Position sizing": [32, 27, 16, 10, 15],
    Period: [25, 11, 11, 11, 16, 26],
    Window: [23, 19, 19, 15, 10, 14],
    Measure: [52, 16, 16, 16],
    Portfolio: [14, 42, 13, 13, 18],
    "Team member": [24, 76],
  };
  const weights = (concise && submissionWeights[rows[0][0]]) || len;
  const tot = weights.reduce((a, b) => a + b, 0);
  const widths = weights.map((x) => Math.floor((TEXT_W * x) / tot));
  widths[0] += TEXT_W - widths.reduce((a, b) => a + b, 0);
  const small = concise ? 19 : (ncol >= 7 ? 16 : 18);
  const border = { style: BorderStyle.SINGLE, size: 2, color: "C9D3E3" };
  return new Table({
    width: { size: TEXT_W, type: WidthType.DXA }, columnWidths: widths,
    rows: rows.map((r, i) => new TableRow({
      tableHeader: i === 0, cantSplit: true,
      children: widths.map((w, j) => new TableCell({
        width: { size: w, type: WidthType.DXA },
        borders: { top: border, bottom: border, left: border, right: border },
        shading: i === 0 ? { type: ShadingType.CLEAR, color: "auto", fill: INK } : (i % 2 === 0 ? { type: ShadingType.CLEAR, color: "auto", fill: "EEF3FA" } : undefined),
        margins: { top: 40, bottom: 40, left: 80, right: 80 },
        children: [new Paragraph({ alignment: concise && i > 0 && j > 0 && /^[+−]?\d/.test(r[j]) ? AlignmentType.RIGHT : AlignmentType.LEFT, keepNext: concise && i < rows.length - 1, spacing: { before: 0, after: 0 }, children: runs(r[j] || "", i === 0 ? { bold: true, color: "FFFFFF", size: small } : { size: small }) })],
      })),
    })),
  });
}

function image(caption, file) {
  const p = path.resolve(H, file);
  const buf = fs.readFileSync(p);
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20); // PNG header
  const wpx = concise ? 552 : 600, hpx = Math.round((wpx * h) / w);
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 60 },
      children: [new ImageRun({ type: "png", data: buf, transformation: { width: wpx, height: hpx }, altText: { title: caption.slice(0, 60), description: caption, name: path.basename(p) } })] }),
    new Paragraph({ style: "Caption", keepNext: false, children: runs(caption) }),
  ];
}

const sectionLabels = ["Selection", "Sizing", "Model tests", "Returns", "Risk", "Hedges", "Execution", "Conclusion"];
function submissionNavigation() {
  const items = [];
  sectionLabels.forEach((label, i) => {
    if (i) items.push(new TextRun({ text: "   ·   ", color: INK, size: 19 }));
    items.push(new InternalHyperlink({ anchor: "F5Section" + (i + 1),
      children: [new TextRun({ text: label, color: "205C8A", size: 19, underline: {} })] }));
  });
  return new Paragraph({ spacing: { before: 80, after: 120 }, children: items });
}

const body = [];
let i = 0, inTitle = true, firstH2 = true;
while (i < md.length) {
  const l = md[i];
  if (!l.trim()) { i++; continue; }
  if (l.startsWith("# ")) { body.push(new Paragraph({ heading: HeadingLevel.TITLE, children: runs(l.slice(2)) })); i++; continue; }
  if (l.startsWith("## ")) {
    const t = l.slice(3);
    if (inTitle) { // the subtitle line straight after the title
      body.push(new Paragraph({ style: "Subtitle", children: runs(t) }));
      inTitle = false; i++; continue;
    }
    if (firstH2 && concise) {
      body.push(submissionNavigation());
      firstH2 = false;
    }
    if (firstH2) { // table of contents before the executive summary, then a page break
      body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new TextRun("Contents")] }));
      body.push(new TableOfContents("Contents", { hyperlink: true, headingStyleRange: "1-2" }));
      firstH2 = false;
    }
    const big = /^(\d+\.|Executive|References|Appendix|Team|Statement)/.test(t);
    const number = t.match(/^(\d+)\./);
    const children = concise && number
      ? [new Bookmark({ id: "F5Section" + number[1], children: runs(t) })]
      : runs(t);
    body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: !concise && big, children })); i++; continue;
  }
  if (l.startsWith("### ")) { body.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: runs(l.slice(4)) })); i++; continue; }
  if (/^---+\s*$/.test(l)) { i++; continue; } // section breaks are page breaks above
  if (l.startsWith("![")) {
    const m = l.match(/^!\[(.*)\]\((.*)\)\s*$/);
    body.push(...image(m[1], m[2])); i++; continue;
  }
  if (l.startsWith("|")) {
    const t = []; while (i < md.length && md[i].startsWith("|")) t.push(md[i++]);
    body.push(table(t));
    if (!concise) body.push(new Paragraph({ spacing: { before: 0, after: 80 }, children: [] }));
    continue;
  }
  if (/^- /.test(l)) { body.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: runs(l.slice(2)) })); i++; continue; }
  if (/^\d+\. /.test(l)) {
    // one numbered list per run of consecutive items (restart numbering per list)
    const inst = "n" + i;
    while (i < md.length && /^\d+\. /.test(md[i])) {
      body.push(new Paragraph({ numbering: { reference: "numbers", level: 0, instance: inst }, children: runs(md[i].replace(/^\d+\. /, "")) }));
      i++;
      while (i < md.length && !md[i].trim() && /^\d+\. /.test(md[i + 1] || "")) i++;
    }
    continue;
  }
  if (concise && l.startsWith("**Table ")) {
    body.push(new Paragraph({ keepNext: true, spacing: { before: 100, after: 60 }, children: runs(l) }));
    i++; continue;
  }
  if (inTitle) { body.push(new Paragraph({ style: "Byline", children: runs(l) })); i++; continue; }
  body.push(new Paragraph({ children: runs(l) })); i++;
}

const doc = new Document({
  creator: "Math 585 team", title: "Follow the Market's Attention (F5)",
  features: { updateFields: true },
  styles: {
    default: { document: { run: { font: FONT, size: 22, color: "1F2A44" }, paragraph: { spacing: { after: concise ? 100 : 120, line: 276 } } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", run: { font: HEAD, size: 52, bold: true, color: INK }, paragraph: { spacing: { before: concise ? 0 : 2400, after: 240 }, keepNext: true } },
      { id: "Subtitle", name: "Subtitle", basedOn: "Normal", run: { font: HEAD, size: 30, color: ACCENT }, paragraph: { spacing: { before: 0, after: concise ? 140 : 480 }, keepNext: true } },
      { id: "Byline", name: "Byline", basedOn: "Normal", run: { font: FONT, size: 24, color: INK }, paragraph: { spacing: { before: 0, after: 120 } } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: HEAD, size: 32, bold: true, color: INK }, paragraph: { spacing: { before: concise ? 160 : 360, after: 160 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: HEAD, size: 26, bold: true, color: ACCENT }, paragraph: { spacing: { before: concise ? 140 : 280, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: "Caption", name: "Caption", basedOn: "Normal", run: { font: FONT, size: 18, italics: true, color: "4A5670" }, paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 0, after: concise ? 100 : 240 } } },
    ],
  },
  numbering: { config: [
    { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
    { reference: "numbers", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: PAGE_W, height: 15840 }, margin: { top: concise ? 1220 : MARGIN, bottom: concise ? 1220 : MARGIN, left: MARGIN, right: MARGIN } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
      new TextRun({ text: "Follow the Market's Attention (F5) · page ", size: 16, color: "8C8C8C" }),
      new TextRun({ children: [PageNumber.CURRENT], size: 16, color: "8C8C8C" })] })] }) },
    children: body,
  }],
});

Packer.toBuffer(doc).then((b) => { fs.writeFileSync(path.join(H, output), b); console.log(output, body.length, "blocks"); });
