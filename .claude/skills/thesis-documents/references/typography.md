# Typography

Measured once from the project's own IEEEtran proposal and implemented in
`scripts/build_consult_pdf.py`. These are settled decisions. Reproduce them;
do not re-derive them, and do not change them unless asked.

## Page geometry — two-column reportlab build

| | Value |
|---|---|
| Page | US Letter, 612 × 792 pt |
| Side margins | 49 pt each |
| Top margin | 52 pt |
| Bottom margin | 56 pt |
| Columns | 2 |
| Column width | 248 pt |
| Gutter | 18 pt |
| Spanning width | 514 pt |

## Type scale

All Times (`TM` = regular, `TM-B` = bold, `TM-I` = italic). Size / leading:

| Element | Font | Size / leading | Notes |
|---|---|---|---|
| Title | TM-B | 16 / 19 | centred |
| Author | TM | 11 / 13 | centred |
| Affiliation, metadata | TM | 10 / 13 | centred |
| Abstract | TM-B | 9 / 10.4 | bold, justified |
| Section head (h1) | TM | 10 / 12 | centred, small caps, roman numeral |
| Subsection (h2) | TM-I | 10 / 12 | italic, letter |
| Sub-subsection (h3) | TM-I | 9.6 / 11.5 | |
| **Body** | **TM** | **10 / 12** | justified, first line indented |
| Equation | TM | 9.6 / 12 | numbered right |
| Figure caption | TM | 8 / 9.3 | |
| Table caption | TM | 8 / 9.4 | small caps "TABLE n" above |
| Table body | TM | 7.8 / 9.0 | |
| Table header | TM-B | 7.8 / 9.0 | |
| Bullets | TM | 10 / 12 | |
| References | TM | 8 / 9.0 | |

The reference size of 8/9 is deliberate and already tight. If a document runs
long, it is **not** the place to save space.

## CJK

Chinese characters (象棋, 诺艾玛, 南京晓庄学院) need a CJK font. The reportlab
build probes Microsoft YaHei, SimSun then SimHei. In LaTeX, the `\zh{}` macro
wraps Noto Serif SC, loaded from `research/proposal/NotoSerifSC.ttf` — a 24 MB
file that is shared rather than copied between build directories.

## The LaTeX build

`research/paper/cog.tex` is **generated** by `scripts/md_to_ieee.py`. Edit the
Markdown source, never the `.tex`.

It uses the real `IEEEtran` class with `fontspec` (so **XeLaTeX**, not pdfLaTeX),
TeX Gyre Termes for the body and Noto Serif SC for CJK. Figures, the font and
`references.bib` are referenced from `../proposal/` rather than copied.

Points the converter already handles, which are easy to get wrong by hand:

- **Section titles are title-cased with a stop-word list**, because IEEEtran sets
  headings in small caps where a stray capital on "and" shows as a full-size
  letter among small ones.
- **Subsection cross-references point at the subsection label**, since IEEEtran
  renders those as "VII-D" by itself. Gluing a letter onto the section reference
  produces "VIID".
- **Wide tables are set as `table*`** and every tabular is wrapped in a
  `\resizebox` that shrinks only if it would otherwise overflow.
- **Straight quotes are paired into ``…''**, because XeLaTeX sets a straight `"`
  as a vertical typewriter mark.

## Word documents

For a `.docx`, match the spirit rather than the exact measurements — a Word
report is read on screen, not printed in two columns.

| Element | Setting |
|---|---|
| Page | US Letter, 1 inch margins |
| Body | Calibri 11 pt, line spacing 1.15 |
| Title | Calibri 20 pt bold, colour `1F3864` |
| Heading 1 | Calibri 15 pt bold, colour `1F3864`, 16 pt before / 7 pt after |
| Heading 2 | Calibri 12 pt bold, colour `2E5496`, 12 pt before / 5 pt after |
| Table text | 9.5 pt, header row shaded `E8EEF4` |

Set `font`, `before`, `after` and `keepNext` explicitly on **every** heading
level: the built-in styles set none of them, and the defaults look wrong.

## Colour

Restrained and functional. The two blues above for headings, a pale blue-grey
for table header rows, black for body text. Colour carries meaning in figures,
never decoration in prose.

Do not introduce an accent colour, a coloured rule, or a logo. The documents read
as academic because they look like other academic documents.

## Fitting a page limit

**Cut words.** Never shrink the type, narrow the margins or tighten the leading —
that makes the page harder to read and is visible to anyone who has set a paper
before.

Cut in this order: repetition first, then narrative asides, then material the
document states twice, then the least load-bearing argument. Record every cut and
its reason in the document's cut log (`research/21_cog_paper_CUT-LOG.md` is the
model). A cut that is logged can be reversed; one that is not is lost.

Never cut: a number's confidence interval or sample size, a stated limitation, or
an acknowledgement of what is unverified.
