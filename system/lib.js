// Shared theme + mini-DSL for MAT3121 documentation set
const fs = require('fs');
const D = require('docx');
const { Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell, WidthType, ShadingType,
  BorderStyle, Header, Footer, PageNumber, TableOfContents, ImageRun, PageBreak, LevelFormat, TabStopType } = D;
const G = '1E3A2C', G2 = '2C5440', Y = 'E9C46A', M = '59636E', LB = 'EEF3EC', FONT = 'Calibri', MONO = 'Consolas';
const W = 9638; // A4 text width (DXA) with 2 cm margins

function runs(t, base = {}) {          // **bold**, `code`
  const out = []; const re = /(\*\*[^*]+\*\*|`[^`]+`)/g; let i = 0, m;
  while ((m = re.exec(t))) {
    if (m.index > i) out.push(new TextRun({ text: t.slice(i, m.index), ...base }));
    const s = m[0];
    if (s[0] === '*') out.push(new TextRun({ text: s.slice(2, -2), bold: true, ...base }));
    else out.push(new TextRun({ text: s.slice(1, -1), font: MONO, size: 19, color: '8A3A12', ...base }));
    i = m.index + s.length;
  }
  if (i < t.length) out.push(new TextRun({ text: t.slice(i), ...base }));
  return out;
}
const P = (t, o = {}) => new Paragraph({ children: runs(t), spacing: { after: 120, line: 300 }, ...o });
const border = { style: BorderStyle.SINGLE, size: 4, color: 'D8DEE4' };
const borders = { top: border, bottom: border, left: border, right: border };
function table(head, rows, widths) {
  const tot = widths.reduce((a, b) => a + b, 0); widths = widths.map(w => Math.floor(w / tot * W)); widths[widths.length - 1] += W - widths.reduce((a, b) => a + b, 0);
  const cell = (t, i, h, z) => new TableCell({ width: { size: widths[i], type: WidthType.DXA }, borders,
    shading: { type: ShadingType.CLEAR, color: 'auto', fill: h ? G : (z ? 'F6F8F5' : 'FFFFFF') },
    margins: { top: 70, bottom: 70, left: 110, right: 110 },
    children: String(t).split('\n').map(x => new Paragraph({ spacing: { after: 0, line: 264 }, children: runs(x, h ? { bold: true, color: 'FFFFFF', size: 19 } : { size: 19 }) })) });
  return [new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: widths,
    rows: [new TableRow({ tableHeader: true, children: head.map((t, i) => cell(t, i, true)) }),
      ...rows.map((r, k) => new TableRow({ cantSplit: true, children: r.map((t, i) => cell(t, i, false, k % 2)) }))] }),
    new Paragraph({ spacing: { after: 160 }, children: [] })];
}
function code(lines) {
  return lines.map((l, i) => new Paragraph({ shading: { type: ShadingType.CLEAR, color: 'auto', fill: '1F2A24' },
    spacing: { before: i ? 0 : 80, after: i === lines.length - 1 ? 160 : 0, line: 250 }, indent: { left: 120, right: 120 },
    children: [new TextRun({ text: l || ' ', font: MONO, size: 18, color: 'E6EDE3' })] }));
}
function callout(title, text, fill = 'FBF6E6', bar = Y) {
  return [new Paragraph({ shading: { type: ShadingType.CLEAR, color: 'auto', fill }, border: { left: { style: BorderStyle.SINGLE, size: 24, color: bar, space: 8 } },
    spacing: { before: 120, after: 0 }, indent: { left: 200, right: 120 }, children: [new TextRun({ text: title, bold: true, color: G })] }),
  new Paragraph({ shading: { type: ShadingType.CLEAR, color: 'auto', fill }, border: { left: { style: BorderStyle.SINGLE, size: 24, color: bar, space: 8 } },
    spacing: { after: 180, line: 290 }, indent: { left: 200, right: 120 }, children: runs(text) })];
}
function image(file, wpx) {
  const buf = fs.readFileSync(file); const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 80 },
    children: [new ImageRun({ type: 'png', data: buf, transformation: { width: wpx, height: Math.round(wpx * h / w) },
      altText: { title: file, description: file, name: file } })] });
}
const cap = t => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: t, italics: true, size: 18, color: M })] });

function render(blocks) {
  const out = [];
  for (const b of blocks) {
    const [k, a, c, d] = b;
    if (k === 'h1') out.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: !!c, children: [new TextRun(a)] }));
    else if (k === 'h2') out.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(a)] }));
    else if (k === 'h3') out.push(new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(a)] }));
    else if (k === 'p') out.push(P(a));
    else if (k === 'ul') a.forEach(t => out.push(new Paragraph({ numbering: { reference: 'b', level: 0 }, spacing: { after: 60, line: 280 }, children: runs(t) })));
    else if (k === 'ol') { const ref = 'n' + (render.n = (render.n || 0) + 1); render.refs.push(ref); a.forEach(t => out.push(new Paragraph({ numbering: { reference: ref, level: 0 }, spacing: { after: 60, line: 280 }, children: runs(t) }))); }
    else if (k === 'table') out.push(...table(a, c, d));
    else if (k === 'code') out.push(...code(a));
    else if (k === 'note') out.push(...callout(a, c));
    else if (k === 'warn') out.push(...callout(a, c, 'FDECEA', 'E76F51'));
    else if (k === 'ok') out.push(...callout(a, c, 'E8F4EA', '2A9D8F'));
    else if (k === 'img') { out.push(image(a, c)); if (d) out.push(cap(d)); }
    else if (k === 'br') out.push(new Paragraph({ children: [new PageBreak()] }));
  }
  return out;
}
render.refs = [];

function cover(meta) {
  const band = (t, size, color, bold, after, fill = G) => new Paragraph({ shading: { type: ShadingType.CLEAR, color: 'auto', fill }, spacing: { before: 0, after: 0, line: 300 },
    indent: { left: 0 }, children: [new TextRun({ text: t, size, color, bold, font: FONT })], border: {}, keepLines: true, ...(after ? { spacing: { after } } : {}) });
  const sp = n => new Paragraph({ shading: { type: ShadingType.CLEAR, color: 'auto', fill: G }, spacing: { after: 0, line: n }, children: [new TextRun(' ')] });
  return [
    sp(1800), band('   MAT 3121 · NUMERICAL ANALYSIS II · OPEN COURSE', 20, Y, true), sp(300),
    band('   ' + meta.title, 52, 'FFFFFF', true), sp(200), band('   ' + meta.subtitle, 26, 'DFE8DA', false), sp(1500), band('   MathEdges · Jamalpur, Bangladesh · ' + meta.date, 18, Y, false), sp(500),
    new Paragraph({ spacing: { before: 400, after: 80 }, border: { bottom: { style: BorderStyle.SINGLE, size: 12, color: Y, space: 4 } }, children: [new TextRun({ text: meta.kind, bold: true, color: G, size: 24 })] }),
    ...meta.info.map(([k, v]) => new Paragraph({ spacing: { after: 40 }, tabStops: [{ type: TabStopType.LEFT, position: 2600 }], children: [new TextRun({ text: k, bold: true, color: G2 }), new TextRun({ text: '\t' + v, color: '333333' })] })),
    new Paragraph({ spacing: { before: 500 }, children: [new TextRun({ text: meta.abstract, italics: true, color: M })] }),
    new Paragraph({ children: [new PageBreak()] }),
    new Paragraph({ spacing: { after: 160 }, children: [new TextRun({ text: 'Contents', bold: true, size: 36, color: G })] }),
    new TableOfContents('Contents', { hyperlink: true, headingStyleRange: '1-2' }),
    new Paragraph({ children: [new PageBreak()] })];
}

async function build(meta, blocks, outfile) {
  render.refs = []; render.n = 0;
  const body = render(blocks);
  const doc = new Document({
    creator: 'MathEdges', title: meta.title, description: meta.subtitle, features: { updateFields: true },
    styles: { default: { document: { run: { font: FONT, size: 22, color: '1F2328' } } },
      paragraphStyles: [
        { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 34, bold: true, color: G },
          paragraph: { spacing: { before: 360, after: 160 }, keepNext: true, outlineLevel: 0, border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: Y, space: 4 } } } },
        { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 27, bold: true, color: G2 }, paragraph: { spacing: { before: 260, after: 100 }, keepNext: true, outlineLevel: 1 } },
        { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 23, bold: true, color: '8A6D1E' }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 2 } }] },
    numbering: { config: [{ reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 300 } }, run: { color: G2 } } }] },
      ...render.refs.map(r => ({ reference: r, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } }, run: { bold: true, color: G2 } } }] }))] },
    sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } }, titlePage: true },
      headers: { default: new Header({ children: [new Paragraph({ border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: 'D8DEE4', space: 4 } }, tabStops: [{ type: TabStopType.RIGHT, position: W }],
        children: [new TextRun({ text: 'MAT 3121 Open Course', size: 16, color: M, bold: true }), new TextRun({ text: '\t' + meta.title, size: 16, color: M })] })] }), first: new Header({ children: [] }) },
      footers: { default: new Footer({ children: [new Paragraph({ tabStops: [{ type: TabStopType.RIGHT, position: W }], children: [new TextRun({ text: '© MathEdges · CC BY-NC-SA 4.0 · ' + meta.date, size: 16, color: M }), new TextRun({ children: ['\tPage ', PageNumber.CURRENT, ' of ', PageNumber.TOTAL_PAGES], size: 16, color: M })] })] }), first: new Footer({ children: [] }) },
      children: [...cover(meta), ...body] }] });
  fs.writeFileSync(outfile, await Packer.toBuffer(doc));
}
module.exports = { build };
