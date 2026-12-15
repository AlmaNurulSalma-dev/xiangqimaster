"""Typeset the consultation report as a two-column IEEE paper.

Typography is matched to the project's own IEEEtran proposal, measured from
that PDF: Times 16 pt bold title, 11 pt author, 10 pt affiliation, 9 pt bold
abstract, 10/12 pt body, 10 pt centred small-caps section heads, 8 pt figure
captions, 7.8 pt table bodies, two 248 pt columns with an 18 pt gutter on US
Letter with 49 pt side margins.
"""
import os
import re
import io

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, Image, Table, TableStyle, ListFlowable,
                                ListItem, KeepTogether, PageBreak, FrameBreak,
                                NextPageTemplate)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image as PILImage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys as _sys
_a = [x for x in _sys.argv[1:] if not x.startswith("-")]
SRC = os.path.abspath(_a[0]) if _a else os.path.join(
    ROOT, "research", "13_advisor_consultation.md")
OUT = os.path.abspath(_a[1]) if len(_a) > 1 else os.path.splitext(SRC)[0] + ".pdf"
WF = r"C:\Windows\Fonts"

pdfmetrics.registerFont(TTFont("TM", os.path.join(WF, "times.ttf")))
pdfmetrics.registerFont(TTFont("TM-B", os.path.join(WF, "timesbd.ttf")))
pdfmetrics.registerFont(TTFont("TM-I", os.path.join(WF, "timesi.ttf")))
pdfmetrics.registerFont(TTFont("TM-BI", os.path.join(WF, "timesbi.ttf")))
pdfmetrics.registerFontFamily("TM", normal="TM", bold="TM-B", italic="TM-I",
                              boldItalic="TM-BI")
CJK = "TM"
for cand, idx in (("msyh.ttc", 0), ("simsun.ttc", 0), ("simhei.ttf", None)):
    pth = os.path.join(WF, cand)
    if os.path.exists(pth):
        try:
            pdfmetrics.registerFont(TTFont("CJK", pth) if idx is None
                                    else TTFont("CJK", pth, subfontIndex=idx))
            CJK = "CJK"
            break
        except Exception:
            pass

PW, PH = letter
LM = RM = 49.0
TM_ = 52.0
BM = 56.0
GUT = 18.0
COLW = (PW - LM - RM - GUT) / 2.0
SPANW = PW - LM - RM
BODYH = PH - TM_ - BM
BK = colors.black
MUTE = colors.HexColor("#3f3f3f")

S = dict(
    title=ParagraphStyle("title", fontName="TM-B", fontSize=16, leading=19,
                         alignment=TA_CENTER, spaceAfter=10),
    auth=ParagraphStyle("auth", fontName="TM", fontSize=11, leading=13,
                        alignment=TA_CENTER),
    meta=ParagraphStyle("meta", fontName="TM", fontSize=10, leading=13,
                        alignment=TA_CENTER),
    # "@SUBTITLE" under the title, and "@META ^line" for the last line of a
    # group in the author block, so that who wrote it and what the document is
    # read as two blocks rather than one run of text.
    subtitle=ParagraphStyle("subtitle", fontName="TM-I", fontSize=12,
                            leading=15, alignment=TA_CENTER, spaceAfter=10),
    metagap=ParagraphStyle("metagap", fontName="TM", fontSize=10, leading=13,
                           alignment=TA_CENTER, spaceAfter=7),
    abs=ParagraphStyle("abs", fontName="TM-B", fontSize=9, leading=10.4,
                       alignment=TA_JUSTIFY, spaceAfter=5),
    h1=ParagraphStyle("h1", fontName="TM", fontSize=10, leading=12,
                      alignment=TA_CENTER, spaceBefore=11, spaceAfter=4),
    h2=ParagraphStyle("h2", fontName="TM-I", fontSize=10, leading=12,
                      spaceBefore=7, spaceAfter=2),
    h3=ParagraphStyle("h3", fontName="TM-I", fontSize=9.6, leading=11.5,
                      spaceBefore=5, spaceAfter=1),
    body=ParagraphStyle("body", fontName="TM", fontSize=10, leading=12,
                        alignment=TA_JUSTIFY, firstLineIndent=10, spaceAfter=0),
    flat=ParagraphStyle("flat", fontName="TM", fontSize=10, leading=12,
                        alignment=TA_JUSTIFY, spaceAfter=0),
    eq=ParagraphStyle("eq", fontName="TM", fontSize=9.6, leading=12,
                      alignment=TA_CENTER),
    eqn=ParagraphStyle("eqn", fontName="TM", fontSize=9.6, leading=12,
                       alignment=TA_LEFT),
    cap=ParagraphStyle("cap", fontName="TM", fontSize=8, leading=9.3,
                       alignment=TA_JUSTIFY, spaceBefore=3),
    tnum=ParagraphStyle("tnum", fontName="TM", fontSize=8, leading=9.4,
                        alignment=TA_CENTER, spaceBefore=4),
    tcap=ParagraphStyle("tcap", fontName="TM", fontSize=8, leading=9.4,
                        alignment=TA_CENTER, spaceAfter=2),
    cell=ParagraphStyle("cell", fontName="TM", fontSize=7.8, leading=9.0,
                        alignment=TA_LEFT),
    cellh=ParagraphStyle("cellh", fontName="TM-B", fontSize=7.8, leading=9.0,
                         alignment=TA_LEFT),
    bul=ParagraphStyle("bul", fontName="TM", fontSize=10, leading=12,
                       alignment=TA_JUSTIFY, spaceAfter=1),
    ref=ParagraphStyle("ref", fontName="TM", fontSize=8, leading=9.0,
                       alignment=TA_JUSTIFY, leftIndent=13,
                       firstLineIndent=-13, spaceAfter=1.0),
)
ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X",
         "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII"]

#: --single typesets one wide column and drops the IEEE conventions: headings
#: stay in sentence case and are set flush left, tables are numbered in arabic
#: and captioned below rather than above in small caps, and the type is a little
#: larger because a 514 pt measure needs more leading than a 248 pt one. Used for
#: documents written to be read rather than submitted. The two-column build is
#: unchanged and is still the default.
SINGLE = "--single" in _sys.argv[1:]
if SINGLE:
    LM = RM = 72.0
    COLW = SPANW = PW - LM - RM
    S["title"].alignment = TA_LEFT
    S["title"].fontSize, S["title"].leading = 17, 21
    S["auth"].alignment = S["meta"].alignment = TA_LEFT
    S["h1"].alignment = TA_LEFT
    S["h1"].fontName, S["h1"].fontSize, S["h1"].leading = "TM-B", 12.5, 15
    S["h1"].spaceBefore, S["h1"].spaceAfter = 15, 5
    S["h2"].fontName, S["h2"].fontSize, S["h2"].leading = "TM-B", 11, 13.5
    S["h2"].spaceBefore, S["h2"].spaceAfter = 11, 3
    for k in ("body", "flat", "bul"):
        S[k].fontSize, S[k].leading = 10.5, 14.4
    S["body"].firstLineIndent = 0
    S["body"].spaceAfter = S["flat"].spaceAfter = 7
    S["cap"].fontSize, S["cap"].leading = 9, 11.2
    S["tcap"].alignment = TA_LEFT
    S["tcap"].fontSize, S["tcap"].leading = 9, 11.2
    S["tcap"].spaceAfter, S["tcap"].spaceBefore = 0, 4
    for k in ("cell", "cellh"):
        S[k].fontSize, S[k].leading = 8.6, 10.6
FIGN, TABN, EQN = {}, {}, {}


def resolve(t):
    def f(m):
        k, i = m.group(1), m.group(2)
        if k == "f":
            return "Fig. %s" % FIGN.get(i, "?")
        return "Table %s" % TABN.get(i, "?")
    return re.sub(r"\{\{([ft]):([A-Za-z0-9_]+)\}\}", f, t)


ALLOWED = ("i", "b", "sub", "sup", "super", "br/")


def inline(t, esc=True):
    t = resolve(t)
    if esc:
        t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        # restore the small set of inline tags that prose is allowed to use,
        # so hand-written markup never shows up literally in the output
        for tag in ALLOWED:
            t = t.replace("&lt;%s&gt;" % tag, "<%s>" % tag)
            t = t.replace("&lt;/%s&gt;" % tag, "</%s>" % tag)
    t = re.sub(r"`([^`]+)`", r'<font face="Courier" size="8">\1</font>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", t)
    t = re.sub(r"(\d)\^(\d+)", r"\1<super>\2</super>", t)
    if CJK != "TM":
        t = re.sub(r"([\u3000-\u9fff\uff00-\uffef]+)",
                   r'<font face="%s">\1</font>' % CJK, t)
    return t


CELLFS = 8.6 if SINGLE else 7.8


def col_widths(rows, width, pad=5.5):
    """Column widths that never break a word: every column is at least as wide
    as its longest single word, and the slack is shared out by preferred width."""
    nc = len(rows[0])
    minw, prefw = [], []
    for i in range(nc):
        mw = pw = 0.0
        for ri, r in enumerate(rows):
            raw = r[i] if i < len(r) else ""
            txt = re.sub(r"[*`]", "", raw)
            fn = "TM-B" if ri == 0 else "TM"
            full = pdfmetrics.stringWidth(txt, fn, CELLFS)
            # short labels (dates, statuses) are atomic: never let them wrap
            if len(txt) <= 12:
                mw = max(mw, full)
            for word in txt.split():
                mw = max(mw, pdfmetrics.stringWidth(word, fn, CELLFS))
            pw = max(pw, full)
        minw.append(mw + pad)
        prefw.append(max(pw + pad, mw + pad))
    tmin = sum(minw)
    if tmin >= width:
        return [width * m / tmin for m in minw]
    extra = width - tmin
    want = [max(p - m, 0.1) for p, m in zip(prefw, minw)]
    tw = sum(want)
    return [m + extra * w / tw for m, w in zip(minw, want)]


def mk_table(caption, rows, num, width):
    head, body = rows[0], rows[1:]
    nc = len(head)
    widths = col_widths(rows, width)
    data = [[Paragraph(inline(c), S["cellh"]) for c in head]]
    for r in body:
        r = (r + [""] * nc)[:nc]
        data.append([Paragraph(inline(c), S["cell"]) for c in r])
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="CENTER")
    t.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.9, BK),
        ("LINEBELOW", (0, 0), (-1, 0), 0.5, BK),
        ("LINEBELOW", (0, -1), (-1, -1), 0.9, BK),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 1.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.8),
        ("LEFTPADDING", (0, 0), (-1, -1), 2.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    if SINGLE:
        out = [Spacer(1, 4), t,
               Paragraph("Table %d.&nbsp; %s" % (num, inline(caption)),
                         S["tcap"]),
               Spacer(1, 10)]
    else:
        out = [Paragraph("TABLE %s" % ROMAN[num], S["tnum"]),
               Paragraph(inline(caption).upper(), S["tcap"]), t, Spacer(1, 6)]
    return out


def mk_eq(markup, num, width):
    """Centre the equation with a right-aligned number, shrinking the type
    until the expression fits on a single line inside the column."""
    txt = resolve(markup)
    avail = width - 20
    body = None
    for fs in (9.6, 9.0, 8.4, 7.8, 7.2, 6.6):
        st = ParagraphStyle("eq%d" % num, parent=S["eq"], fontSize=fs,
                            leading=fs * 1.25)
        cand = Paragraph(txt, st)
        _, h = cand.wrap(avail, 500)
        if h <= fs * 1.9:
            body = cand
            break
    if body is None:
        body = Paragraph(txt, ParagraphStyle("eqs%d" % num, parent=S["eq"],
                                             fontSize=6.6, leading=8.2))
    tag = Paragraph("(%d)" % num, S["eqn"])
    t = Table([[body, tag]], colWidths=[avail, 20], hAlign="CENTER")
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 3),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return [t]


def fig_parts(path, width, num, caption, scale=1.0, fill=False):
    full = os.path.join(ROOT, path.replace("/", os.sep))
    with PILImage.open(full) as im:
        iw, ih = im.size
        dpi = (im.info.get("dpi") or (None,))[0]
    w = width * scale
    # Never print a figure larger than it was made. A panel cropped from a
    # 159 pt column and then stretched to a 248 pt one is magnified by half
    # again, and its lettering arrives bigger than the body text around it,
    # which is what made two of these look wrong on the page.
    if dpi and not fill:
        natural = iw * 72.0 / dpi * scale
        if natural < w:
            w = natural
    h = w * ih / iw
    # A square or portrait figure at full measure is nearly a page tall in a
    # one-column report, and KeepTogether then pushes it to the next page and
    # leaves half of this one blank. Cap the height instead.
    cap_h = 290.0 if SINGLE else 560.0
    if h > cap_h:
        h = cap_h; w = h * iw / ih
    img = Image(full, width=w, height=h)
    img.hAlign = "CENTER"
    cap = Paragraph("%s %d.&nbsp; %s" % ("Figure" if SINGLE else "Fig.",
                                     num, inline(caption)), S["cap"])
    return img, cap, h


def cols(top):
    h = BODYH - top
    if SINGLE:
        return [Frame(LM, BM, SPANW, h, id="L", leftPadding=0, rightPadding=0,
                      topPadding=0, bottomPadding=0)]
    return [Frame(LM, BM, COLW, h, id="L", leftPadding=0, rightPadding=0,
                  topPadding=0, bottomPadding=0),
            Frame(LM + COLW + GUT, BM, COLW, h, id="R", leftPadding=0,
                  rightPadding=0, topPadding=0, bottomPadding=0)]


def deco(canv, doc):
    canv.saveState()
    canv.setFont("TM", 9)
    canv.setFillColor(MUTE)
    canv.drawCentredString(PW / 2, 32, "%d" % doc.page)
    canv.restoreState()


def meta_para(k, m):
    """One line of the author block. The first is the author; a line written
    with a leading ^ closes a group and leaves a gap after it."""
    gap = m.startswith("^")
    m = m[1:].lstrip() if gap else m
    if k == 0:
        st = S["auth"]
        if gap:
            st = ParagraphStyle("authgap", parent=st, spaceAfter=7)
        return Paragraph(inline(m), st)
    return Paragraph(inline(m), S["metagap"] if gap else S["meta"])


def prescan(lines):
    f = t = e = 0
    for ln in lines:
        s2 = ln.strip()
        if s2.startswith("@FIG "):
            f += 1
            FIGN[s2.split("|")[1].strip()] = f
        elif s2.startswith("@TABLE "):
            t += 1
            TABN[s2.split("|")[0][7:].strip()] = (str(t) if SINGLE
                                                  else ROMAN[t])
        elif s2.startswith("@EQ "):
            e += 1
            EQN[s2.split("|")[1].strip()] = e


#: Appendices that exist for the supervisory consultation and have no place in a
#: conference submission. --submission drops them from the PDF; nothing is
#: removed from the Markdown source, so the full report still builds by default.
NOT_FOR_SUBMISSION = (
    "APPENDIX B", "APPENDIX C", "APPENDIX D", "APPENDIX E", "APPENDIX F",
)
SUBMISSION = "--submission" in _sys.argv[1:]

#: --span-centred puts each full-width figure in the middle of a page of
#: its own rather than at the top of a page shared with text.
SPAN_CENTRED = "--span-centred" in _sys.argv[1:]

#: Double-anonymous review (IEEE CoG uses it) forbids anything on the paper that
#: identifies the author. --anonymous replaces the author line; the Markdown
#: source keeps it, so the supervisor's copy is unaffected.
ANONYMOUS = "--anonymous" in _sys.argv[1:]
ANON_LINE = "Anonymous submission · Paper ID to be assigned by the chairs"


def drop_consultation_appendices(lines):
    """Remove the non-paper appendices, from their heading to the next one."""
    out, skipping = [], False
    for ln in lines:
        s = ln.strip()
        if s.startswith("## "):
            head = s[3:].strip().upper()
            skipping = any(head.startswith(p) for p in NOT_FOR_SUBMISSION)
        if not skipping:
            out.append(ln)
    return out


def build():
    lines = io.open(SRC, encoding="utf-8").read().split("\n")
    if SUBMISSION:
        before = len(lines)
        lines = drop_consultation_appendices(lines)
        print(f"submission build: dropped {before - len(lines)} lines "
              f"({', '.join(NOT_FOR_SUBMISSION)})")
    prescan(lines)
    story, templates = [], []
    i, n = 0, len(lines)
    fign = tabn = eqn = spann = 0
    para, meta, abstract, titleblk, title_flow = [], [], [], [], []
    mode, in_title, doc_title = None, True, ""

    def flush(first=True):
        if para:
            story.append(Paragraph(inline(" ".join(para)),
                                   S["body"] if first else S["flat"]))
            para.clear()

    while i < n:
        raw = lines[i]
        s2 = raw.strip()
        if s2.startswith("# ") and not s2.startswith("##"):
            doc_title = re.sub(r"[*`]", "", s2[2:])
            titleblk.append(Paragraph(inline(s2[2:]), S["title"])); i += 1
        elif s2.startswith("@SUBTITLE "):
            titleblk.append(Paragraph(inline(s2[10:]), S["subtitle"])); i += 1
        elif s2.startswith("@META "):
            line = s2[6:]
            if ANONYMOUS:
                # The first @META is the author block; later ones describe the
                # work and carry no identity.
                line = ANON_LINE if not meta else line
            meta.append(line); i += 1
        elif s2 == "@ABSTRACT":
            mode = "abs"; i += 1
        elif s2.startswith("@KEYWORDS "):
            for k, m in enumerate(meta):
                titleblk.append(meta_para(k, m))
            meta = []
            title_flow.extend(titleblk)
            story.extend(titleblk); titleblk = []
            story.append(NextPageTemplate("main"))
            story.append(FrameBreak())
            if abstract:
                story.append(Paragraph("<i>Abstract</i>&mdash;" + inline(" ".join(abstract)),
                                       S["abs"]))
                abstract = []
            story.append(Paragraph("<i>Index Terms</i>&mdash;" + inline(s2[10:]), S["abs"]))
            mode, in_title = None, False
            i += 1
        elif s2.startswith("@FIG "):
            flush()
            p = s2[5:].split("|", 3)
            kind, fid, path, cap = (p[0].strip(), p[1].strip(),
                                    p[2].strip(), p[3].strip())
            # "inline:0.75" prints the figure at three quarters of the width it
            # would otherwise take. Used where a figure is legible smaller and
            # its lettering would otherwise dwarf the body text.
            scale, fill = 1.0, False
            if ":" in kind:
                kind, how = kind.split(":", 1)
                # "fill" overrides the natural-size cap, for a figure that is
                # meant to line up with the text block rather than sit inside
                # it. Everything else is a fraction of the available width.
                if how == "fill":
                    fill = True
                else:
                    scale = float(how)
            fign += 1
            if kind == "span":
                spann += 1
                img, capp, h = fig_parts(path, SPANW, fign, cap, scale, fill)
                _, ch = capp.wrap(SPANW, 400)
                top = h + ch + 13
                tid = "sp%d" % spann
                if SPAN_CENTRED:
                    # The figure sits in the middle of a page of its own. A
                    # full-width float is normally set at the top of a page
                    # with text below it; centring it costs that text's space,
                    # which the build reports so the cost is not silent.
                    templates.append(PageTemplate(
                        id=tid,
                        frames=[Frame(LM, BM, SPANW, BODYH, id="T",
                                      leftPadding=0, rightPadding=0,
                                      topPadding=0, bottomPadding=0)],
                        onPage=deco))
                    story += [NextPageTemplate(tid), PageBreak(),
                              Spacer(1, max((BODYH - top) / 2.0, 0)),
                              img, capp,
                              NextPageTemplate("main"), PageBreak()]
                    print("figure %d is centred on a page of its own; "
                          "%.0f pt of column space goes with it"
                          % (fign, BODYH - top))
                else:
                    templates.append(PageTemplate(
                        id=tid,
                        frames=[Frame(LM, PH - TM_ - top, SPANW, top, id="T",
                                      leftPadding=0, rightPadding=0,
                                      topPadding=0, bottomPadding=0)]
                               + cols(top), onPage=deco))
                    story += [NextPageTemplate(tid), PageBreak(), img, capp,
                              FrameBreak(), NextPageTemplate("main")]
            else:
                img, capp, h = fig_parts(path, COLW, fign, cap, scale, fill)
                story += [Spacer(1, 4), KeepTogether([img, capp]), Spacer(1, 7)]
            i += 1
        elif s2.startswith("@EQ "):
            flush()
            p = s2[4:].split("|", 2)
            eqn += 1
            story.extend(mk_eq(p[2].strip(), eqn, COLW))
            i += 1
        elif s2.startswith("@TABLE "):
            flush()
            cap = s2.split("|", 1)[1].strip()
            i += 1
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                c = [x.strip() for x in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", x or "-") for x in c):
                    rows.append(c)
                i += 1
            tabn += 1
            story.extend(mk_table(cap, rows, tabn, COLW))
        elif s2.startswith("|"):
            flush()
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                c = [x.strip() for x in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", x or "-") for x in c):
                    rows.append(c)
                i += 1
            tabn += 1
            story.extend(mk_table("Anticipated questions and prepared responses",
                                  rows, tabn, COLW))
        elif s2.startswith("#### "):
            flush(); story.append(Paragraph(inline(s2[5:]), S["h3"])); i += 1
        elif s2.startswith("### "):
            flush(); story.append(Paragraph(inline(s2[4:]), S["h2"])); i += 1
        elif s2.startswith("## "):
            flush()
            if SINGLE and in_title:
                for k, m in enumerate(meta):
                    titleblk.append(meta_para(k, m))
                meta = []
                titleblk.append(Spacer(1, 10))
                story.extend(titleblk); titleblk = []
                in_title = False
            story.append(Paragraph(
                inline(s2[3:]) if SINGLE else inline(s2[3:]).upper(),
                S["h1"])); i += 1
        elif re.match(r"^[-*] ", s2):
            flush()
            items = []
            while i < n and re.match(r"^[-*] ", lines[i].strip()):
                items.append(ListItem(Paragraph(inline(lines[i].strip()[2:]), S["bul"]),
                                      leftIndent=12))
                i += 1
            story.append(ListFlowable(items, bulletType="bullet", start="square",
                                      bulletFontSize=5.0 if SINGLE else 3.4,
                                      leftIndent=14 if SINGLE else 11))
            story.append(Spacer(1, 3))
        elif re.match(r"^\d+\. ", s2):
            flush()
            items = []
            while i < n and re.match(r"^\d+\. ", lines[i].strip()):
                items.append(ListItem(Paragraph(
                    inline(re.sub(r"^\d+\. ", "", lines[i].strip())), S["bul"]),
                    leftIndent=14))
                i += 1
            story.append(ListFlowable(items, bulletType="1", leftIndent=13))
            story.append(Spacer(1, 3))
        elif re.match(r"^\[\d+\] ", s2):
            flush(); story.append(Paragraph(inline(s2), S["ref"])); i += 1
        elif s2 in ("---", ""):
            flush(); i += 1
        else:
            if mode == "abs":
                abstract.append(s2)
            elif in_title:
                titleblk.append(Paragraph(inline(s2), S["meta"]))
            else:
                para.append(s2)
            i += 1
    flush()

    doc = BaseDocTemplate(OUT, pagesize=letter, leftMargin=LM, rightMargin=RM,
                          topMargin=TM_, bottomMargin=BM,
                          title=doc_title or "Research document",
                          # The embedded Author survives a blanked title page and
                          # is the usual way an anonymous submission is unmasked.
                          author="Anonymous" if ANONYMOUS
                          else "Alma Nurul Salma (L25020007)")
    TH = 18.0
    for fl in title_flow:
        TH += fl.wrap(SPANW, 400)[1] + getattr(fl.style, "spaceAfter", 0)
    if SINGLE:
        single = PageTemplate(id="first", frames=cols(0), onPage=deco)
        doc.addPageTemplates([single,
                              PageTemplate(id="main", frames=cols(0),
                                           onPage=deco)] + templates)
        doc.build(story)
        print("wrote", OUT, os.path.getsize(OUT), "bytes")
        print("single column | figures %d | tables %d | equations %d"
              % (fign, tabn, eqn))
        return
    first = PageTemplate(id="first",
                         frames=[Frame(LM, PH - TM_ - TH, SPANW, TH, id="T",
                                       leftPadding=0, rightPadding=0,
                                       topPadding=0, bottomPadding=0)] + cols(TH),
                         onPage=deco)
    main = PageTemplate(id="main", frames=cols(0), onPage=deco)
    doc.addPageTemplates([first, main] + templates)
    doc.build(story)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")
    print("figures %d (span %d) | tables %d | equations %d" % (fign, spann, tabn, eqn))


if __name__ == "__main__":
    build()
