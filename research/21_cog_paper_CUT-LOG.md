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
| After cutting duplicated and orphaned material | **9** |
| CoG limit | **8** |

Every page is 96% full, so the ninth page is not a stub: reaching 8 means removing
roughly **900 more words** out of 6,866. That is the one part I did not decide
alone, because what remains is not repetition — it is argument you chose to make.

---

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

## The last page: 900 words, and it is your call

No single candidate is big enough; three or four of these together would do it. Word
counts are measured, not estimated.

| Candidate | Words | What you lose |
|---|---|---|
| Related Work's five "*Useful point:*" clauses | 242 | Your own reading of why each prior work matters here. Distinctive, and unusual for the venue. |
| VII-G, the Braun and Chen discussion | 222 | Engagement with 2024–2026 work, including the counter-case that a searchless agent reached top-0.1% play. Reviewers tend to value this. |
| III-A and III-B, board and piece description | 241 | The prose walk-through of the rules. The board figure and III-C would carry it. |
| IV-B and IV-C, datasets D2 and D3 | 255 | The provenance of the distillation and MCTS corpora. The distillation result in VII-D depends on D2 existing. |
| The abstract | 182 | It is currently ~180 words after the rewrite; trimming to ~150 is normal for IEEE. |

My suggestion, if you want one: **III-A/B + the abstract trim + VII-G** reaches about
645 words and costs the least argument, because the board figure already shows what
III-A and III-B describe. But dropping VII-G costs the most in reviewer goodwill, so
**Related Work's "Useful point" clauses + III-A/B + the abstract** is the safer 665.
Either way you are still about 250 words short, which one pass of tightening across
the Introduction and Section V would cover.

---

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
