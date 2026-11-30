// Rebuilds research/papers/implementable-ideas.docx from the Markdown source.
//
//   node scripts/build_implementable_docx.js [out.docx] [source.md]
//
// Defaults to research/papers/implementable-ideas.docx built from
// research/22_implementable_ideas.md. Run from the repo root so that
// require('docx') resolves.
//
// ONE SOURCE, TWO OUTPUTS. The same Markdown builds the PDF through
// scripts/build_consult_pdf.py --single. Earlier this script held the prose
// itself, which meant the document had two sources that had to be kept in step
// by hand; they drifted within a day, and the .docx was still telling readers
// that the figures did not exist yet after they had been drawn. Edit the
// Markdown, never this file's content, and never the .docx.
//
// DELIBERATE CHOICES, asked for by the author. Do not "fix" these back:
//   * Times New Roman throughout, not the Calibri in references/typography.md.
//   * All text black. No coloured headings.
//   * NO EM DASH and NO EN DASH anywhere, including in table cells.
//   * Headings are noun phrases. No questions, no "What ...", no "From the ...".
//
// The figures come from scripts/make_figures.py and must be built first.

const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, ImageRun,
  Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType,
  LevelFormat, convertInchesToTwip, ExternalHyperlink,
} = require('docx');
const fs = require('fs');
const path = require('path');

const ROOT = path.dirname(__dirname);
const OUT = process.argv[2] || 'research/papers/implementable-ideas.docx';
const SRC = process.argv[3] || 'research/22_implementable_ideas.md';

const SERIF = 'Times New Roman';
const HDR_FILL = 'F2F2F2';
const CONTENT_W = 9360;          // DXA, a 6.5 in measure inside 1 in margins
const CONTENT_PX = 624;          // the same measure in pixels at 96 dpi
const MAX_IMG_PX = 386;          // 290 pt, the cap the PDF build uses

// --- cross-references ----------------------------------------------------
// The Markdown refers to tables as {{t:id}} so that adding or removing one
// cannot leave a stale number behind. The PDF builder resolves these to roman
// numerals; here they become arabic, matching this document's own captions.
const TABLE_NUMBER = {};
function scanTableNumbers(lines) {
  let n = 0;
  for (const line of lines) {
    const m = line.trim().match(/^@TABLE\s+([A-Za-z0-9_]+)\|/);
    if (m) TABLE_NUMBER[m[1]] = ++n;
  }
}
function resolve(text) {
  return text.replace(/\{\{t:([A-Za-z0-9_]+)\}\}/g, (_, id) => {
    const n = TABLE_NUMBER[id];
    if (!n) throw new Error('unknown table reference: ' + id);
    return 'Table ' + n;
  });
}

// --- inline markup: **bold**, *italic*, `code` ---------------------------
function runs(text, base = {}) {
  text = resolve(text);
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*)/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) out.push(new TextRun({ ...base, text: text.slice(last, m.index) }));
    const t = m[0];
    if (t.startsWith('**')) out.push(new TextRun({ ...base, text: t.slice(2, -2), bold: true }));
    else out.push(new TextRun({ ...base, text: t.slice(1, -1), italics: true }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ ...base, text: text.slice(last) }));
  return out;
}

// A bullet that ends in a URL becomes a real hyperlink, so the supervisor can
// click through to the papers instead of retyping an arXiv identifier.
function runsWithLink(text, base = {}) {
  const m = text.match(/^(.*?)(https?:\/\/\S+)$/);
  if (!m) return runs(text, base);
  return [
    ...runs(m[1], base),
    new ExternalHyperlink({
      children: [new TextRun({ ...base, text: m[2], color: '000000', underline: {} })],
      link: m[2],
    }),
  ];
}

const P = (text) => new Paragraph({
  children: runsWithLink(text), spacing: { after: 150, line: 276 },
});
const H1 = (text) => new Paragraph({ text, heading: HeadingLevel.HEADING_1 });
const H2 = (text) => new Paragraph({ text, heading: HeadingLevel.HEADING_2 });
const BULLET = (text) => new Paragraph({
  children: runsWithLink(text), numbering: { reference: 'bullets', level: 0 },
  spacing: { after: 90, line: 276 },
});
const CAP = (text) => new Paragraph({
  children: runs(text, { size: 18, italics: true, color: '000000' }),
  spacing: { before: 70, after: 220, line: 240 },
});

function cell(text, { bold = false, fill = null, width } = {}) {
  return new TableCell({
    width: { size: width, type: WidthType.DXA },
    shading: fill ? { type: ShadingType.CLEAR, fill, color: 'auto' } : undefined,
    margins: { top: 50, bottom: 50, left: 90, right: 90 },
    children: [new Paragraph({
      children: runs(text, { size: 18, bold, color: '000000' }),
      spacing: { after: 0, line: 240 },
    })],
  });
}

// Column widths from the longest cell in each column, so a table of short codes
// does not get the same width as one of full sentences. docx needs the widths
// twice, on the table and on every cell, or Word ignores them.
function columnWidths(rows) {
  const nc = rows[0].length;
  const score = [];
  for (let i = 0; i < nc; i++) {
    let longest = 1;
    for (const r of rows) longest = Math.max(longest, String(r[i] || '').length);
    score.push(Math.max(Math.sqrt(longest), 2.4));
  }
  const total = score.reduce((a, b) => a + b, 0);
  const w = score.map(s => Math.round(CONTENT_W * s / total));
  w[nc - 1] = CONTENT_W - w.slice(0, nc - 1).reduce((a, b) => a + b, 0);
  return w;
}

function table(header, rows) {
  const widths = columnWidths([header, ...rows]);
  return new Table({
    width: { size: CONTENT_W, type: WidthType.DXA },
    columnWidths: widths,
    rows: [
      new TableRow({
        tableHeader: true,
        children: header.map((h, i) => cell(h, { bold: true, fill: HDR_FILL, width: widths[i] })),
      }),
      ...rows.map(r => new TableRow({
        children: header.map((_, i) => cell(r[i] || '', { width: widths[i] })),
      })),
    ],
  });
}

// --- images ---------------------------------------------------------------
// Read the size out of the PNG header rather than guessing an aspect ratio: a
// figure redrawn at a different shape would otherwise come out stretched.
function pngSize(file) {
  const b = fs.readFileSync(file);
  if (b.length < 24 || b.toString('ascii', 12, 16) !== 'IHDR') {
    throw new Error('not a PNG: ' + file);
  }
  const size = { w: b.readUInt32BE(16), h: b.readUInt32BE(20), dpi: null };
  // pHYs carries pixels per metre; it is what stops a small panel from being
  // blown up past the size it was rendered at.
  for (let i = 8; i + 8 < b.length;) {
    const len = b.readUInt32BE(i);
    const type = b.toString('ascii', i + 4, i + 8);
    if (type === 'pHYs' && b[i + 16] === 1) {
      size.dpi = b.readUInt32BE(i + 8) * 0.0254;
      break;
    }
    if (type === 'IDAT') break;
    i += 12 + len;
  }
  return size;
}

function figure(file, scale = 1, fill = false) {
  const full = path.join(ROOT, file.replace(/\//g, path.sep));
  const { w, h, dpi } = pngSize(full);
  let width = Math.round(CONTENT_PX * scale);
  if (dpi && !fill) width = Math.min(width, Math.round(w * 96 / dpi * scale));
  let height = Math.round(width * h / w);
  if (height > MAX_IMG_PX) {
    height = MAX_IMG_PX;
    width = Math.round(height * w / h);
  }
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 120, after: 0 },
    children: [new ImageRun({
      // Without `type`, docx-js writes the part as media/<hash>.undefined and
      // Word shows an empty frame where the picture should be.
      type: 'png',
      data: fs.readFileSync(full),
      transformation: { width, height },
    })],
  });
}

// --- parse ------------------------------------------------------------------
const lines = fs.readFileSync(path.join(ROOT, SRC), 'utf-8').split(/\r?\n/);
scanTableNumbers(lines);   // must run before any text is rendered
const body = [];
let para = [];
let fign = 0, tabn = 0;
let docTitle = '';

function flush() {
  if (para.length) { body.push(P(para.join(' '))); para = []; }
}

for (let i = 0; i < lines.length; i++) {
  const s = lines[i].trim();

  if (s.startsWith('# ') && !s.startsWith('##')) {
    docTitle = s.slice(2).replace(/[*`]/g, '');
    body.push(new Paragraph({
      children: [new TextRun({ text: s.slice(2), bold: true, size: 32, color: '000000' })],
      spacing: { after: 110, line: 276 },
    }));
  } else if (s.startsWith('@META ')) {
    body.push(new Paragraph({
      children: [new TextRun({ text: s.slice(6), size: 20, color: '000000' })],
      spacing: { after: 40, line: 276 },
    }));
  } else if (s.startsWith('@FIG ')) {
    flush();
    const p = s.slice(5).split('|');
    const file = p[2].trim(), caption = p.slice(3).join('|').trim();
    const kind = p[0].trim();
    const how = kind.includes(':') ? kind.split(':')[1] : null;
    const fill = how === 'fill';
    const scale = how && !fill ? parseFloat(how) : 1;
    fign += 1;
    body.push(figure(file, scale, fill));
    body.push(CAP(`Figure ${fign}. ${caption}`));
  } else if (s.startsWith('@TABLE ')) {
    flush();
    const caption = s.slice(7).split('|').slice(1).join('|').trim();
    const rows = [];
    i += 1;
    while (i < lines.length && lines[i].trim().startsWith('|')) {
      const cells = lines[i].trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim());
      if (!cells.every(c => /^:?-{2,}:?$/.test(c || '-'))) rows.push(cells);
      i += 1;
    }
    i -= 1;
    tabn += 1;
    body.push(table(rows[0], rows.slice(1)));
    body.push(CAP(`Table ${tabn}. ${caption}`));
  } else if (s.startsWith('#### ')) {
    flush(); body.push(H2(s.slice(5)));
  } else if (s.startsWith('### ')) {
    flush(); body.push(H2(s.slice(4)));
  } else if (s.startsWith('## ')) {
    flush(); body.push(H1(s.slice(3)));
  } else if (/^[-*] /.test(s)) {
    flush(); body.push(BULLET(s.slice(2)));
  } else if (s === '' || s === '---') {
    flush();
  } else {
    para.push(s);
  }
}
flush();

const doc = new Document({
  creator: 'Alma Nurul Salma (L25020007)',
  title: docTitle || 'Implementable ideas',
  styles: {
    default: {
      document: {
        run: { font: SERIF, size: 21, color: '000000' },
        paragraph: { spacing: { line: 276 } },
      },
      heading1: {
        run: { font: SERIF, size: 25, bold: true, color: '000000' },
        paragraph: { spacing: { before: 300, after: 120, line: 276 }, keepNext: true },
      },
      heading2: {
        run: { font: SERIF, size: 22, bold: true, color: '000000' },
        paragraph: { spacing: { before: 220, after: 90, line: 276 }, keepNext: true },
      },
    },
  },
  numbering: {
    config: [{
      reference: 'bullets',
      levels: [{
        level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 360, hanging: 240 } } },
      }],
    }],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 },
        margin: {
          top: convertInchesToTwip(1), bottom: convertInchesToTwip(1),
          left: convertInchesToTwip(1), right: convertInchesToTwip(1),
        },
      },
    },
    children: body,
  }],
});

// Word has refused a .docx containing ZIP folder entries when the file is opened
// through a cloud co-editing service, and this project lives in OneDrive. docx-js
// writes them, so rewrite the archive keeping only file entries. Done with python
// rather than a zip library, because no suitable one is installed here and the
// project already depends on python. `zip -d file '*/'` fails silently on Windows.
const STRIP = `
import shutil, sys, zipfile
src = sys.argv[1]
zin = zipfile.ZipFile(src)
names = [n for n in zin.namelist() if not n.endswith('/')]
dropped = len(zin.namelist()) - len(names)
with zipfile.ZipFile(src + '.tmp', 'w', zipfile.ZIP_DEFLATED) as zout:
    for n in names:
        zout.writestr(zin.getinfo(n), zin.read(n))
zin.close()
shutil.move(src + '.tmp', src)
print('stripped %d folder entries, %d parts remain' % (dropped, len(names)))
`;

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(OUT, buf);
  console.log('wrote', OUT, buf.length, 'bytes');
  console.log('figures', fign, '| tables', tabn);
  const r = require('child_process').spawnSync(
    process.env.PYTHON || 'python', ['-c', STRIP, OUT], { encoding: 'utf-8' });
  if (r.status === 0) process.stdout.write(r.stdout);
  else {
    console.error('WARNING: could not strip ZIP folder entries.');
    console.error(r.stderr || r.error);
    process.exitCode = 1;
  }
});
