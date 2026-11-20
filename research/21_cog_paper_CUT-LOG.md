# What was cut to reach CoG length, and what is left to cut

**Source:** `research/20_conference_paper.md` (16 pages) → **`research/21_cog_paper.md` (9 pages)**
**Target:** IEEE CoG full technical paper, **8 pages including references and appendices**
**Date:** 2026-11-19

The 16-page version is untouched and remains the document for the supervisor and
for the thesis chapters. Everything below was removed from the CoG version only, and
every cut is one command away from being reversed.

---

## Where it stands

| | pages |
|---|---|
| Starting point (`20_conference_paper_submission.pdf`) | 16 |
| After cutting duplicated and orphaned material | 9 |
| **After the final pass** | **8** |
| CoG limit | **8** |

**It fits.** Verified on the built PDF: all nine sections and the references
render, all 26 references are still cited, every figure and table is referenced
and every reference resolves, and with `--anonymous` there is no name, student
ID, affiliation or email anywhere.

## What was cut, and why each one was safe

### Removed because the paper said it twice
- **VII-F's five-item enumeration.** It repeated VII-D's four interventions with the
  same numbers. The framing sentence, the levers figure and the conclusion stayed.
- **Four "Flow" paragraphs** (methods M1–M4). Each restated its own Definition as a
  procedure.
- **Dataset D3's full description**, compressed to one paragraph: VII-E already
  reports the replay-buffer finding, with the 1703 → 1582 → 1691 numbers.
- **The table of six studies.** Section VII describes each study in turn.

### Removed because it pointed at something no longer in the paper
- **Appendix A** (Output and Demonstrable Impact) and with it the two demonstrator
  screenshots. This is future work, not a result.
- **The "Educational" contribution** in IX, which described the interactive platform.

### Removed because the citation or the surrounding sentence carries it
- **The masking equation** — the sentence before it states the rule in words.
- **The PPO clipped-surrogate equation** — quoted from [7] rather than defined here.

### Removed figures (14 of 19) and tables (3 of 6)
Figures dropped: `moves`, `pipeline`, `sources`, `pika`, `tensor`, `arch`, `m1`,
`m2`, `m3`, `m4`, `acc`, `ablsearch`, `ablcap`, `compute`.
**`m1`–`m4` were not referenced anywhere in the text** — four figures that cost
space and were never pointed at.
Tables dropped: `vschess`, `hw`, `studies`.

Kept: `board`, `framework`, `elomain`, `eloeng`, `levers`; tables `gap`, `d1stats`,
`axes`. These are the figures the argument actually leans on — the apparatus, the
ranking, the engine anchor, and the levers chart that carries the headline finding.

### Removed as narrative rather than result
- **I-E Objectives (O1–O5)** — restates the research questions and the contributions.
- **I-G Structure of this paper** — a reading guide an 8-page paper does not need.
- **Six "Design decision" boxes** — they argue for choices the method section states.
- **IV-A Acquisition** — the abandoned-scraper story. Good provenance for a thesis,
  an aside in a paper.
- **VII-G's four proposed next steps.** The statement that every result came from one
  laptop was kept.

### Layout
- The apparatus figure now sits in one column instead of spanning both, which no
  longer needs a page frame of its own.

---

## The final pass, and one correction

The table in an earlier version of this log listed "the abstract | 182 words".
That was the abstract's **size**, not the saving: trimming it to a normal IEEE
length frees about 30 words, not 182. The recommendation built on that number
was therefore short by roughly 150 words, and the real gap to 8 pages was about
500 words rather than 250.

What closed it:

| Cut | Words | Why it was safe |
|---|---|---|
| Related Work's eight "*Useful point:*" clauses | 374 | Removed with the sentence introducing [18] rescued, since Section VIII cites it |
| III-A and III-B merged into one paragraph | included above | The board figure shows what the prose walked through |
| The abstract's inventory sentence | included above | It listed the paper's own contents |
| **I-A, the background narrative** | **288** | **See below** |

The last one is the important one. Section I-A narrated the history of the four
paradigms citing references [1] through [14]; Section II-A then reviews the same
four groups **citing all fourteen of the same references**. Every citation in
I-A reappeared in II-A. Compressing I-A to a framing paragraph that defers to
Section II is deduplication, not loss — and it was the largest single
redundancy left in the paper.

### Two things the integrity check caught

- Dropping the "Design decision 4" box in the first pass orphaned the `axes`
  table: it was still printed but nothing pointed at it. It has an introduction
  again.
- Compressing III-A swallowed the `@FIG board` block, because the figure sat
  inside that subsection. The board figure — the only picture of the game — was
  silently gone from one build. It is back.

Both were found by checking that every figure and table defined is referenced
and vice versa, not by reading the PDF.

### Not a regression

Equations are defined but never referenced by a `{{e:...}}` marker. That is the
source document's own style: `13_advisor_consultation.md` has no such markers
either.

## Rebuilding

```powershell
C:\Users\kinet\xiangqi-venv\Scripts\python.exe scripts\build_consult_pdf.py research\21_cog_paper.md research\21_cog_paper.pdf --anonymous
```

`--anonymous` blanks the author line and the embedded PDF Author field, which CoG's
double-anonymous review requires. The build was verified to contain no name, student
ID, affiliation or email, no unresolved `{{...}}` markers, and no reference to a
section or appendix that is not present.

## Still to decide, beyond length

- The paper is built by `scripts/build_consult_pdf.py`, a reportlab **imitation** of
  IEEEtran, not the official IEEE template. For an IEEE submission this should move
  to `research/paper/main.tex`, which uses the real IEEEtran class and already builds.
- "this thesis" and "subsequent student" still appear once each. They do not break
  anonymity, but they read oddly in a conference paper.
