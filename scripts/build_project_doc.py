"""Build the first project document as a magazine-style A4 PDF.

Source: research/29_project_document.md. Output: research/29_project_document.pdf.

    C:/Users/kinet/xiangqi-venv/Scripts/python.exe scripts/build_project_doc.py

This is deliberately not the IEEE two-column build (build_consult_pdf.py): the
course asked for a project document, and the brief was a readable, designed
report rather than a conference paper. The text stays in Markdown, with a few
directives, so it can be edited and rebuilt rather than patched in the PDF.

Markdown understood:
  # N. Title            section opener on a new page (N = section number)
  > text                the standfirst directly under a section opener
  ## Title / ### Title  headings
  paragraphs, "- " bullets, pipe tables after @TABLE, ```python fences
  **bold**, *italic*, `code`, {{f:key}} -> "Figure n", {{t:key}} -> "Table n"
Directives:
  @META key | value
  @FIG key | path | caption            full-width figure
  @FIG2 k1 | path1 | k2 | path2 | cap  two figures side by side, one number
  @SHOT key | path | caption           screenshot (framed)
  @SHOT2 k1 | path1 | k2 | path2 | cap two screenshots side by side
  @TABLE key | caption                 the pipe table that follows
  @BOX title ... @END                  tinted callout box
  @PULL text                           pull quote
  @STATS v | label ;; v | label ...    row of figure tiles
  @CONTENTS                            table of contents
"""
from __future__ import annotations

import os
import re
import sys

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, Image, KeepTogether,
                                PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle,
                                XPreformatted)
from reportlab.platypus.flowables import BalancedColumns

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "research", "29_project_document.md")
OUT = os.path.join(ROOT, "research", "29_project_document.pdf")

# ───────────────────────── fonts and colours ─────────────────────────
FONTS = r"C:\Windows\Fonts"
for name, fn in [("Serif", "georgia.ttf"), ("Serif-Bold", "georgiab.ttf"), ("Serif-Italic", "georgiai.ttf"),
                 ("Serif-BoldItalic", "georgiaz.ttf"), ("Sans", "segoeui.ttf"), ("Sans-Bold", "segoeuib.ttf"),
                 ("Sans-Italic", "segoeuii.ttf"), ("Sans-BoldItalic", "segoeuiz.ttf"),
                 ("Sans-Semi", "seguisb.ttf"), ("Sans-Light", "segoeuil.ttf"), ("Mono", "consola.ttf"),
                 ("Mono-Bold", "consolab.ttf"), ("CJK", "Deng.ttf"), ("CJK-Bold", "Dengb.ttf"),
                 ("Kai", "simkai.ttf")]:
    pdfmetrics.registerFont(TTFont(name, os.path.join(FONTS, fn)))
pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-Bold", italic="Serif-Italic",
                              boldItalic="Serif-BoldItalic")
pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans-Italic",
                              boldItalic="Sans-BoldItalic")
pdfmetrics.registerFontFamily("Mono", normal="Mono", bold="Mono-Bold", italic="Mono", boldItalic="Mono-Bold")
pdfmetrics.registerFontFamily("CJK", normal="CJK", bold="CJK-Bold", italic="CJK", boldItalic="CJK-Bold")

C = colors.HexColor
PAPER, INK, INK2, BODY = C("#FBF8F2"), C("#1B1B2B"), C("#5E5B6B"), C("#2A2A3A")
RULE, TINT, RED, BLUE, GOLD = C("#DDD6C8"), C("#EFE9DD"), C("#C8372D"), C("#2F55D4"), C("#C98A12")
SOFTBLUE, INK_SOFT = C("#9FB2F0"), C("#26263A")

PW, PH = A4
ML, MR, MT, MB = 18 * mm, 18 * mm, 24 * mm, 20 * mm
FW = PW - ML - MR
GUTTER = 7 * mm

# ───────────────────────── styles ─────────────────────────
S = {
    "body": ParagraphStyle("body", fontName="Sans", fontSize=9.3, leading=14.1, textColor=BODY,
                           spaceAfter=6.5, alignment=TA_LEFT),
    "h2": ParagraphStyle("h2", fontName="Serif-Bold", fontSize=15, leading=19, textColor=INK,
                         spaceBefore=10, spaceAfter=7),
    "h3": ParagraphStyle("h3", fontName="Sans-Semi", fontSize=10, leading=13.5, textColor=INK,
                         spaceBefore=6, spaceAfter=3),
    "bullet": ParagraphStyle("bullet", fontName="Sans", fontSize=9.3, leading=14.1, textColor=BODY,
                             leftIndent=11, bulletIndent=0, spaceAfter=4, bulletFontName="Sans-Bold",
                             bulletColor=RED, bulletFontSize=8),
    "cap": ParagraphStyle("cap", fontName="Sans", fontSize=7.9, leading=11, textColor=INK2, spaceBefore=4),
    "cell": ParagraphStyle("cell", fontName="Sans", fontSize=7.8, leading=10.2, textColor=BODY),
    "cellh": ParagraphStyle("cellh", fontName="Sans-Semi", fontSize=7.6, leading=10, textColor=PAPER),
    "boxt": ParagraphStyle("boxt", fontName="Sans-Semi", fontSize=9.6, leading=13, textColor=INK, spaceAfter=4),
    "boxb": ParagraphStyle("boxb", fontName="Sans", fontSize=8.8, leading=13, textColor=BODY),
    "pull": ParagraphStyle("pull", fontName="Serif", fontSize=17, leading=23, textColor=RED, alignment=TA_CENTER),
    "stand": ParagraphStyle("stand", fontName="Serif", fontSize=12.6, leading=18, textColor=INK2),
    "statv": ParagraphStyle("statv", fontName="Serif-Bold", fontSize=21, leading=25, textColor=INK),
    "statl": ParagraphStyle("statl", fontName="Sans", fontSize=7.8, leading=10.4, textColor=INK2),
    "code": ParagraphStyle("code", fontName="Mono", fontSize=7.5, leading=10.3, textColor=C("#E9E6F2")),
    "ref": ParagraphStyle("ref", fontName="Sans", fontSize=8.2, leading=11.6, textColor=BODY, leftIndent=10,
                          firstLineIndent=-10, spaceAfter=3.5),
    "toc": ParagraphStyle("toc", fontName="Serif", fontSize=12, leading=16, textColor=INK),
    "tocs": ParagraphStyle("tocs", fontName="Sans", fontSize=8.4, leading=11.5, textColor=INK2),
}

# ───────────────────────── inline markup ─────────────────────────
CJK_RE = re.compile(r"([\u3000-\u9fff\uff00-\uffef]+)")


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Refs:
    fig: dict = {}
    tab: dict = {}


def inline(t, mono_color="#C8372D"):
    codes = []

    def keep(m):
        codes.append(m.group(1))
        return "\x00%d\x00" % (len(codes) - 1)

    t = re.sub(r"`([^`]+)`", keep, t)
    t = esc(t)
    t = re.sub(r"\{\{f:(\w+)\}\}", lambda m: "Figure %s" % Refs.fig.get(m.group(1), "??"), t)
    t = re.sub(r"\{\{t:(\w+)\}\}", lambda m: "Table %s" % Refs.tab.get(m.group(1), "??"), t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)
    t = re.sub(r"(https?://[^\s,;)]+)", r'<link href="\1" color="#2F55D4">\1</link>', t)
    t = re.sub(r"10\^(\d+)", r"10<super>\1</super>", t)
    t = CJK_RE.sub(r'<font name="CJK">\1</font>', t)
    t = re.sub(r"\x00(\d+)\x00",
               lambda m: '<font name="Mono" color="%s" size="-0.6">%s</font>' % (mono_color, esc(codes[int(m.group(1))])), t)
    return t


# ───────────────────────── custom flowables ─────────────────────────
class Marker(Flowable):
    """Zero-size flowable that records which section a page belongs to."""

    def __init__(self, num, title, opener=False):
        super().__init__()
        self.num, self.title, self.opener = num, title, opener
        self.width = self.height = 0

    def wrap(self, *a):
        return 0, 0

    def draw(self):
        doc = self.canv._doctemplate
        doc.section = (self.num, self.title)
        page = self.canv.getPageNumber()
        if self.opener:
            doc.opener_pages.add(page)
            doc.toc_pages[self.num] = page


class Opener(Flowable):
    def __init__(self, num, title, stand):
        super().__init__()
        self.num, self.title, self.stand = num, title, stand
        self.sp = Paragraph(inline(stand), S["stand"]) if stand else None

    def wrap(self, aw, ah):
        self.tp = Paragraph(esc(self.title), ParagraphStyle("t", fontName="Serif-Bold", fontSize=30, leading=35,
                                                            textColor=INK))
        _, th = self.tp.wrap(aw * 0.86, ah)
        sh = self.sp.wrap(aw * 0.80, ah)[1] if self.sp else 0
        self.th, self.sh = th, sh
        self.height = 88 + th + (14 + sh if sh else 0) + 30
        return aw, self.height

    def draw(self):
        c = self.canv
        h = self.height
        c.setFillColor(RED)
        c.setFont("Serif-Bold", 64)
        c.drawString(-2, h - 58, "%02d" % self.num)
        c.setFillColor(INK)
        c.rect(0, h - 76, 26, 2.2, stroke=0, fill=1)
        self.tp.drawOn(c, 0, h - 88 - self.th)
        if self.sp:
            self.sp.drawOn(c, 0, h - 88 - self.th - 14 - self.sh)
        c.setStrokeColor(INK)
        c.setLineWidth(0.8)
        c.line(0, 8, FW, 8)


class Rule(Flowable):
    def __init__(self, w=None, color=RULE, t=0.6, sb=4, sa=4):
        super().__init__()
        self.w, self.color, self.t, self.sb, self.sa = w, color, t, sb, sa

    def wrap(self, aw, ah):
        self.aw = self.w or aw
        return self.aw, self.sb + self.sa

    def draw(self):
        self.canv.setStrokeColor(self.color)
        self.canv.setLineWidth(self.t)
        self.canv.line(0, self.sa, self.aw, self.sa)


class Pull(Flowable):
    def __init__(self, text):
        super().__init__()
        self.p = Paragraph(inline(text), S["pull"])

    def wrap(self, aw, ah):
        self.aw = aw
        _, self.ph = self.p.wrap(aw * 0.74, ah)
        self.height = self.ph + 40
        return aw, self.height

    def draw(self):
        c = self.canv
        c.setStrokeColor(INK)
        c.setLineWidth(1.2)
        c.line(self.aw / 2 - 18, self.height - 6, self.aw / 2 + 18, self.height - 6)
        c.line(self.aw / 2 - 18, 6, self.aw / 2 + 18, 6)
        self.p.drawOn(c, self.aw * 0.13, 20)


# ───────────────────────── block builders ─────────────────────────
def img_size(path):
    with PILImage.open(path) as im:
        return im.size


def caption(label, text):
    return Paragraph('<font name="Sans-Semi" color="#C8372D" size="7.4">%s</font>&nbsp;&nbsp;%s'
                     % (label, inline(text)), S["cap"])


def figure(path, cap, num, framed=False, maxh=118 * mm):
    full = os.path.join(ROOT, path)
    w, h = img_size(full)
    dw = FW
    dh = dw * h / w
    if dh > maxh:
        dh, dw = maxh, maxh * w / h
    im = Image(full, width=dw, height=dh)
    if framed:
        t = Table([[im]], colWidths=[dw + 2], rowHeights=[dh + 2])
        t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, INK), ("LEFTPADDING", (0, 0), (-1, -1), 1),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 1), ("TOPPADDING", (0, 0), (-1, -1), 1),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
        im = t
    im.hAlign = "CENTER"
    return KeepTogether([Spacer(1, 6), im, caption("FIGURE %d" % num, cap), Spacer(1, 10)])


def figure2(p1, p2, cap, num, framed=False):
    gap = 6 * mm
    ims = []
    sizes = [img_size(os.path.join(ROOT, p)) for p in (p1, p2)]
    # same height, widths fill the frame
    r1, r2 = sizes[0][0] / sizes[0][1], sizes[1][0] / sizes[1][1]
    hh = (FW - gap) / (r1 + r2)
    for p, r in ((p1, r1), (p2, r2)):
        im = Image(os.path.join(ROOT, p), width=hh * r, height=hh)
        if framed:
            t = Table([[im]], colWidths=[hh * r + 2], rowHeights=[hh + 2])
            t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, INK)] +
                                  [(k, (0, 0), (-1, -1), 1) for k in
                                   ("LEFTPADDING", "RIGHTPADDING", "TOPPADDING", "BOTTOMPADDING")]))
            im = t
        ims.append(im)
    t = Table([[ims[0], "", ims[1]]], colWidths=[hh * r1 + 2, gap - 4, hh * r2 + 2])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")] +
                          [(k, (0, 0), (-1, -1), 0) for k in
                           ("LEFTPADDING", "RIGHTPADDING", "TOPPADDING", "BOTTOMPADDING")]))
    return KeepTogether([Spacer(1, 6), t, caption("FIGURE %d" % num, cap), Spacer(1, 10)])


def table(rows, cap, num):
    header, body = rows[0], rows[1:]
    ncol = len(header)
    # column widths from content length, with a floor so short columns stay readable
    # weight each column by its typical cell length, never narrower than its longest word
    def plain(x):
        return re.sub(r"[*`]", "", x)
    lens = []
    for i in range(ncol):
        cells = [plain(r[i]) for r in rows]
        longest_word = max(len(w) for c in cells for w in (c.split() or [""]))
        mean = sum(len(c) for c in cells) / len(cells)
        lens.append(max(longest_word * 1.25 + 2, min(mean, 60)))
    tot = sum(lens)
    cw = [FW * L / tot for L in lens]
    data = [[Paragraph(inline(x, "#FFFFFF"), S["cellh"]) for x in header]]
    for r in body:
        data.append([Paragraph(inline(x), S["cell"]) for x in r])
    t = Table(data, colWidths=cw, repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), INK), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
          ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
          ("LINEBELOW", (0, -1), (-1, -1), 1.0, INK)]
    for i in range(1, len(data)):
        if i % 2 == 0:
            st.append(("BACKGROUND", (0, i), (-1, i), TINT))
    t.setStyle(TableStyle(st))
    cap_p = caption("TABLE %d" % num, cap)
    if len(body) <= 14:
        return KeepTogether([Spacer(1, 4), cap_p, Spacer(1, 4), t, Spacer(1, 12)])
    return [Spacer(1, 4), cap_p, Spacer(1, 4), t, Spacer(1, 12)]


def box(title, lines):
    inner = [Paragraph(inline(title), S["boxt"])]
    for para in "\n".join(lines).split("\n\n"):
        if para.strip():
            inner.append(Paragraph(inline(" ".join(para.split("\n"))), S["boxb"]))
    t = Table([["", inner]], colWidths=[3, FW - 3])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), RED), ("BACKGROUND", (1, 0), (1, 0), TINT),
                           ("LEFTPADDING", (1, 0), (1, 0), 12), ("RIGHTPADDING", (1, 0), (1, 0), 14),
                           ("TOPPADDING", (1, 0), (1, 0), 10), ("BOTTOMPADDING", (1, 0), (1, 0), 11),
                           ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (0, 0), (0, 0), 0)]))
    return KeepTogether([Spacer(1, 6), t, Spacer(1, 12)])


def stats(spec):
    items = [x.split("|") for x in spec.split(";;")]
    cells = []
    for v, lab in items:
        cells.append([Paragraph(esc(v.strip()), S["statv"]), Spacer(1, 3), Paragraph(inline(lab.strip()), S["statl"])])
    n = len(cells)
    gap = 5 * mm
    w = (FW - gap * (n - 1)) / n
    row, cw = [], []
    for i, c in enumerate(cells):
        row.append(c)
        cw.append(w)
        if i < n - 1:
            row.append("")
            cw.append(gap)
    t = Table([row], colWidths=cw)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
          ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 8)]
    for i in range(0, len(row), 2):
        st.append(("LINEABOVE", (i, 0), (i, 0), 2.2, RED))
    t.setStyle(TableStyle(st))
    return [Spacer(1, 2), t, Spacer(1, 16)]


KW = r"\b(def|for|if|in|return|raise|continue|not|None|class|import|from|as|with|else|elif)\b"


def code(lines):
    out = []
    for ln in lines:
        e = esc(ln)
        cm = ""
        if "#" in e and not re.search(r'"[^"]*#', e):
            i = e.index("#")
            e, cm = e[:i], '<font color="#E0B455">%s</font>' % e[i:]
        e = re.sub(r'(f?"[^"]*")', r'<font color="#9FD8B4">\1</font>', e)
        e = re.sub(KW, r'<font color="#9FB2F0">\1</font>', e)
        out.append(e + cm)
    x = XPreformatted("\n".join(out), S["code"])
    t = Table([[x]], colWidths=[FW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), INK), ("LEFTPADDING", (0, 0), (-1, -1), 12),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 10),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 10)]))
    return KeepTogether([Spacer(1, 4), t, Spacer(1, 10)])


def contents(sections, pages):
    rows = []
    for num, title, stand in sections:
        if num == 0:
            continue
        pg = pages.get(num, "")
        rows.append([Paragraph('<font name="Serif-Bold" color="#C8372D">%02d</font>' % num, S["toc"]),
                     [Paragraph(esc(title), S["toc"]), Paragraph(inline(stand), S["tocs"])],
                     Paragraph('<font name="Serif">%s</font>' % pg,
                               ParagraphStyle("pg", parent=S["toc"], alignment=2))])
    t = Table(rows, colWidths=[14 * mm, FW - 30 * mm, 16 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.5, RULE),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    return [KeepTogether([Spacer(1, 6),
                          Paragraph('<font name="Sans-Semi" size="7.5" color="#C8372D">CONTENTS</font>', S["body"]),
                          Rule(color=INK, t=1.0, sb=0, sa=2), t])]


# ───────────────────────── parsing ─────────────────────────
def parse(text):
    lines = text.splitlines()
    meta, blocks = {}, []
    i = 0
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1
            continue
        if s.startswith("@META"):
            k, v = [x.strip() for x in s[5:].split("|", 1)]
            meta[k] = v
        elif s.startswith("# "):
            m = re.match(r"#\s+(\d+)\.\s+(.*)", s)
            stand = ""
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].strip().startswith(">"):
                stand = lines[j].strip()[1:].strip()
                i = j
            blocks.append(("open", int(m.group(1)), m.group(2), stand))
        elif s.startswith("### "):
            blocks.append(("h3", s[4:]))
        elif s.startswith("## "):
            blocks.append(("h2", s[3:]))
        elif s.startswith("```"):
            j = i + 1
            buf = []
            while not lines[j].strip().startswith("```"):
                buf.append(lines[j])
                j += 1
            blocks.append(("code", buf))
            i = j
        elif s.startswith("@BOX"):
            title = s[4:].strip()
            j = i + 1
            buf = []
            while lines[j].strip() != "@END":
                buf.append(lines[j])
                j += 1
            blocks.append(("box", title, buf))
            i = j
        elif s.startswith("@TABLE"):
            key, cap = [x.strip() for x in s[6:].split("|", 1)]
            j = i + 1
            rows = []
            while j < len(lines) and lines[j].strip().startswith("|"):
                cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                j += 1
            blocks.append(("table", key, cap, rows))
            i = j - 1
        elif s.startswith("@FIG2") or s.startswith("@SHOT2"):
            k1, p1, k2, p2, cap = [x.strip() for x in s.split(None, 1)[1].split("|", 4)]
            blocks.append(("fig2", k1, p1, k2, p2, cap, s.startswith("@SHOT2")))
        elif s.startswith("@FIG") or s.startswith("@SHOT"):
            k, pth, cap = [x.strip() for x in s.split(None, 1)[1].split("|", 2)]
            blocks.append(("fig", k, pth, cap, s.startswith("@SHOT")))
        elif s.startswith("@PULL"):
            blocks.append(("pull", s[5:].strip()))
        elif s.startswith("@STATS"):
            blocks.append(("stats", s[6:].strip()))
        elif s.startswith("@CONTENTS"):
            blocks.append(("contents",))
        elif s.startswith("- "):
            blocks.append(("li", s[2:]))
        else:
            buf = [s]
            j = i + 1
            while j < len(lines) and lines[j].strip() and not re.match(r"(#|@|- |```|\||>)", lines[j].strip()):
                buf.append(lines[j].strip())
                j += 1
            blocks.append(("p", " ".join(buf)))
            i = j - 1
        i += 1
    return meta, blocks


def number(blocks):
    f = t = 0
    for b in blocks:
        if b[0] == "fig":
            f += 1
            Refs.fig[b[1]] = f
        elif b[0] == "fig2":
            f += 1
            Refs.fig[b[1]] = f
            Refs.fig[b[3]] = f
        elif b[0] == "table":
            t += 1
            Refs.tab[b[1]] = t


def story(meta, blocks, toc_pages):
    out = []
    cols = []
    sections = [(b[1], b[2], b[3]) for b in blocks if b[0] == "open"]
    in_refs = [False]

    def flush():
        if cols:
            out.append(BalancedColumns(list(cols), nCols=2, innerPadding=GUTTER / 2, spaceBefore=0,
                                       spaceAfter=4))
            cols.clear()

    first = True
    for b in blocks:
        k = b[0]
        if k == "open":
            flush()
            if not first:
                out.append(PageBreak())
            first = False
            in_refs[0] = b[2].lower().startswith("references")
            out.append(Marker(b[1], b[2], opener=True))
            out.append(Opener(b[1], b[2], b[3]))
            out.append(Spacer(1, 6))
        elif k == "h2":
            flush()
            m = re.match(r"(\d+\.\d+)\s+(.*)", b[1])
            txt = ('<font color="#C8372D">%s</font>&nbsp;&nbsp;%s' % (m.group(1), inline(m.group(2)))) if m else inline(b[1])
            out.append(CondPageBreak(70 * mm))
            out.append(Paragraph(txt, S["h2"]))
        elif k == "h3":
            cols.append(Paragraph(inline(b[1]), S["h3"]))
        elif k == "p":
            cols.append(Paragraph(inline(b[1]), S["body"]))
        elif k == "li":
            st = S["ref"] if in_refs[0] else S["bullet"]
            if in_refs[0]:
                cols.append(Paragraph(inline(b[1]), st))
            else:
                cols.append(Paragraph(inline(b[1]), st, bulletText="\u25a0"))
        elif k == "code":
            flush()
            out.append(code(b[1]))
        elif k == "box":
            flush()
            out.append(box(b[1], b[2]))
        elif k == "table":
            flush()
            r = table(b[3], b[2], Refs.tab[b[1]])
            out.extend(r if isinstance(r, list) else [r])
        elif k == "fig":
            flush()
            out.append(figure(b[2], b[3], Refs.fig[b[1]], framed=b[4],
                              maxh=(100 * mm if not b[4] else 104 * mm)))
        elif k == "fig2":
            flush()
            out.append(figure2(b[2], b[4], b[5], Refs.fig[b[1]], framed=b[6]))
        elif k == "pull":
            flush()
            out.append(Pull(b[1]))
        elif k == "stats":
            flush()
            out.extend(stats(b[1]))
        elif k == "contents":
            flush()
            out.extend(contents(sections, toc_pages))
    flush()
    return out


# ───────────────────────── pages ─────────────────────────
def draw_mixed(c, x, y, text, font, size):
    """drawString that switches to the CJK font for Chinese characters."""
    for i, part in enumerate(CJK_RE.split(text)):
        if not part:
            continue
        f = "CJK" if i % 2 else font
        c.setFont(f, size)
        c.drawString(x, y, part)
        x += c.stringWidth(part, f, size)


class Doc(BaseDocTemplate):
    def __init__(self, path, meta, **kw):
        super().__init__(path, pagesize=A4, leftMargin=ML, rightMargin=MR, topMargin=MT, bottomMargin=MB,
                         title="%s: %s" % (meta["title"], meta["subtitle"]), author=meta["author"],
                         subject=meta["kicker"], **kw)
        self.meta = meta
        self.section = (0, "")
        self.opener_pages = set()
        self.toc_pages = {}
        frame = Frame(ML, MB, FW, PH - MT - MB, id="body", leftPadding=0, rightPadding=0, topPadding=0,
                      bottomPadding=0)
        cover = Frame(ML, MB, FW, PH - MT - MB, id="cover")
        self.addPageTemplates([PageTemplate("cover", [cover], onPage=self.draw_cover),
                               PageTemplate("body", [frame], onPage=self.paper, onPageEnd=self.chrome)])

    def paper(self, c, doc):
        c.saveState()
        c.setFillColor(PAPER)
        c.rect(0, 0, PW, PH, stroke=0, fill=1)
        c.restoreState()

    def chrome(self, c, doc):
        page = c.getPageNumber()
        c.saveState()
        num, title = self.section
        if page not in self.opener_pages:
            y = PH - 13 * mm
            c.setFont("Sans-Semi", 6.8)
            c.setFillColor(INK)
            c.drawString(ML, y, "XIANGQIMASTER")
            c.setFont("Sans", 6.8)
            c.setFillColor(INK2)
            c.drawString(ML + c.stringWidth("XIANGQIMASTER", "Sans-Semi", 6.8) + 8, y,
                         "Project document, first submission")
            c.drawRightString(PW - MR, y, ("%02d  %s" % (num, title)).upper() if num else "AT A GLANCE")
            c.setStrokeColor(RULE)
            c.setLineWidth(0.6)
            c.line(ML, y - 4, PW - MR, y - 4)
        # folio
        c.setFont("Serif-Bold", 10)
        c.setFillColor(INK)
        if page % 2 == 0:
            c.drawString(ML, 10 * mm, str(page))
            c.setFont("Sans", 6.8)
            c.setFillColor(INK2)
            c.drawString(ML + 14, 10 * mm, self.meta["author"])
        else:
            c.drawRightString(PW - MR, 10 * mm, str(page))
            c.setFont("Sans", 6.8)
            c.setFillColor(INK2)
            c.drawRightString(PW - MR - 14, 10 * mm, self.meta["author"])
        c.setFillColor(RED)
        c.rect(PW / 2 - 4, 10 * mm + 1, 8, 2, stroke=0, fill=1)
        c.restoreState()

    def draw_cover(self, c, doc):
        m = self.meta
        c.saveState()
        c.setFillColor(INK)
        c.rect(0, 0, PW, PH, stroke=0, fill=1)
        # the characters, large and quiet, behind everything
        c.setFillColor(INK_SOFT)
        c.setFont("Kai", 330)
        c.drawString(PW - 250, PH - 330, "\u8c61")
        c.drawString(PW - 250, PH - 640, "\u68cb")
        # top line
        c.setFillColor(GOLD)
        c.setFont("Sans-Semi", 8)
        c.drawString(ML, PH - 22 * mm, m["kicker"].upper())
        c.setStrokeColor(C("#3A3A52"))
        c.setLineWidth(0.6)
        c.line(ML, PH - 25 * mm, PW - MR, PH - 25 * mm)
        # title
        c.setFont("Serif-Bold", 58)
        c.setFillColor(PAPER)
        y = PH - 58 * mm
        c.drawString(ML - 2, y, "Xiangqi")
        c.setFillColor(SOFTBLUE)
        c.drawString(ML - 2 + c.stringWidth("Xiangqi", "Serif-Bold", 58), y, "Master")
        c.setFillColor(RED)
        c.rect(ML, y - 12 * mm, 30, 3, stroke=0, fill=1)
        sub = Paragraph(inline(m["subtitle"]), ParagraphStyle("cs", fontName="Serif", fontSize=17, leading=23,
                                                           textColor=C("#E7E3F0")))
        w, h = sub.wrap(FW * 0.78, 200)
        sub.drawOn(c, ML, y - 16 * mm - h)
        # the demo, as it really looks
        path = os.path.join(ROOT, m["cover"])
        iw, ih = img_size(path)
        dw = FW
        dh = dw * ih / iw
        iy = 52 * mm
        c.setFillColor(PAPER)
        c.rect(ML - 3, iy - 3, dw + 6, dh + 6, stroke=0, fill=1)
        c.drawImage(path, ML, iy, width=dw, height=dh)
        c.setFillColor(C("#B9B6C8"))
        c.setFont("Sans", 7)
        c.drawString(ML, iy - 9 * mm, "The web demonstrator during a game: the engine (red) against the network "
                                      "that learned from human masters (black).")
        # author block
        c.setStrokeColor(C("#3A3A52"))
        c.line(ML, 34 * mm, PW - MR, 34 * mm)
        c.setFillColor(PAPER)
        c.setFont("Sans-Semi", 12)
        c.drawString(ML, 25 * mm, m["author"])
        c.setFont("Sans", 8.4)
        c.setFillColor(C("#B9B6C8"))
        draw_mixed(c, ML, 20 * mm, m["id"] + "   \u00b7   " + m["supervisor"], "Sans", 8.4)
        draw_mixed(c, ML, 15.5 * mm, m["school"], "Sans", 8.4)
        c.setFillColor(RED)
        c.setFont("Kai", 22)
        c.drawRightString(PW - MR, 18 * mm, "\u8c61\u68cb")
        c.restoreState()


def build(path, meta, blocks, toc_pages):
    doc = Doc(path, meta)
    fl = [Spacer(1, 1)]
    from reportlab.platypus.doctemplate import NextPageTemplate
    fl += [NextPageTemplate("body"), PageBreak()]
    fl += story(meta, blocks, toc_pages)
    doc.build(fl)
    return doc


def main():
    with open(SRC, encoding="utf-8") as fh:
        meta, blocks = parse(fh.read())
    number(blocks)
    tmp = OUT + ".pass1.pdf"
    d1 = build(tmp, meta, blocks, {})
    pages = dict(d1.toc_pages)
    os.remove(tmp)
    d2 = build(OUT, meta, blocks, pages)
    if d2.toc_pages != pages:
        print("warning: contents page numbers moved between passes", pages, d2.toc_pages, file=sys.stderr)
    print("wrote", OUT, "sections at pages", d2.toc_pages)


if __name__ == "__main__":
    main()
