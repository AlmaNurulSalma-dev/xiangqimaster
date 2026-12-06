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

---

## Added back on 2026-12-04 — the dataset correction (length risk)

This is the one entry here that **adds** text rather than removing it, so it is
recorded against the 8-page limit rather than as a saving.

**Why.** D1's two source archives were never deduplicated against each other.
75.6% of the unique games in the WXF file appear verbatim in the DPXQ file, and
because the split was by game identifier rather than by content, 36.9% of the
positions in the test split also occurred in train. The published 34.3%
move-prediction accuracy was therefore measured partly on training data.

**What changed in `21_cog_paper.md`.**

- Table `d1stats`: 141,356 games / 11,624,921 positions → **109,421 /
  8,911,231**, with a new "Removed: duplicate copies | 31,935" row, and the
  split, outcome and mean-length rows updated to the deduplicated manifest
  (`data/splits_dedup/dataset_manifest.json`).
- Processing: five stages → **six**, the new stage being deduplication on the
  canonical move sequence, placed before the split so the parts are disjoint by
  content.
- Section VI: "disjoint from training at the level of whole games" → disjoint
  **by content**, with the reason.
- Section VII-C: 63.2% / 32.3% / 34.3% → **61.8% / 31.7% / 33.0%**, plus a
  caveat that the accuracies are the deduplicated network's while the Elo
  figures are the pre-deduplication network's, which is the one in the league.
- Section VII-D item 3: the 13.6%-vs-34.3% teacher comparison is **kept**,
  because both halves were measured on the same pre-deduplication split and are
  comparable to each other; a clause now says so and gives 33.0% alongside.

**Net length.** +1,003 characters in `cog.tex`, markup included.

**Page count: verified, still 8.** `tectonic` was no longer on the machine, so
0.17.0 was downloaded and the paper rebuilt. Counted from two independent
sources: `cog.log` says `Output written on cog.xdv (8 pages, 424420 bytes)`, and
pdfplumber counts 8 pages in `cog.pdf` itself. Zero overfull boxes, three
underfull (cosmetic line breaking). The slack is on page 8, whose right column
now ends at y=348 of a 719-pt text block, against y=150 before this change — so
the addition cost about 198 pt and roughly 370 pt, a little over half a column,
is left. `check_anonymity.py` on the rebuilt PDF: no identifying text, all
metadata fields empty.

Also confirmed in the rendered text: 109,421 appears once, 8,911,231 once,
31,935 twice, 33.0 twice, and the two deliberate survivors appear exactly once
each — 34.3 in the teacher comparison and 141,356 in the replay-validation
sentence. No stale figure is left anywhere in the PDF.

If a later change does spill to 9 pages, the cheapest cuts are the VII-C
provenance caveat (move it to a footnote) and the 26-times clause in the
processing paragraph.

**Deliberately not changed.** Section V's "replay-validation of 141,356 recorded
human games" stands: 141,356 games really were replay-validated, before
deduplication removed copies. It is a count of validation work, not of corpus
size.

---

## 2026-12-06 — an addition: the league's reproducibility limit

The second entry that *adds* text. Recorded here for the same reason as the
first: the page limit is 8, and the only honest way to spend space is to say
what was spent and what is left.

**What was added.** One paragraph at the end of Section V-I, stating that the
league's games are not bit-reproducible from the recorded seed, why (the runner
reuses one instance of each agent across pairs, so the random player's generator
state and the engine's process state carry over), the measured size of the
effect (0.835 or 0.900 against the 0.845 recorded, for one pair replayed twice),
and the thing a reader most needs: that this biases nothing, because each state
is a different but equally valid sample, and that a replay disagreeing with the
table is therefore not evidence against the table.

**Why it is in the paper at all.** The title claims a *reproducible* comparison
and Section V-I is titled "Implementation and reproducibility". The existing
"determinism where it matters" sentence is correctly scoped to the dataset split
and is not false, but a reader would reasonably carry the claim across to the
league. Leaving the limit for a reader to find would be exactly the failure the
paper's own methodology section criticises.

**Net length.** +728 characters of Markdown.

**Page count: verified, still 8.** Two independent sources again: `cog.log` says
`Output written on cog.xdv (8 pages, 431460 bytes)`, and pdfplumber counts 8
pages in `cog.pdf`. Zero overfull boxes, three underfull (the same three as
before, all cosmetic). Page 8's right column now ends at y=509 of the 719-pt
block, against y=348 before this change: the paragraph cost about 161 pt, and
roughly **210 pt — about a third of a column — is left.** The margin is now
thin enough that the next addition should expect to displace something.

`check_anonymity.py` on the rebuilt PDF: no identifying text, every metadata
field empty. The regeneration was run with `--anonymous`; without that flag
`md_to_ieee.py` writes the real author block, which has happened once before.

Also confirmed in the rendered text: the three new figures 0.835, 0.900 and
0.845 each appear exactly once, and every dataset figure is unchanged from the
previous entry — 109,421 once, 8,911,231 once, 31,935 twice, 33.0 twice, and the
two deliberate survivors 34.3 and 141,356 once each.

**Still the cheapest cuts if a later change spills to 9 pages:** the VII-C
provenance caveat (to a footnote), then the 26-times clause in the processing
paragraph. This new paragraph is a worse candidate than either: it is the one
place the limitation is stated.

---

## 2026-12-06 (second entry) — the ranking in VII-A is marked provisional

**What happened first.** A correction was approved to change Section VI-A's
"the pool is anchored at 1500" to the joint league's absolute anchor of 2600.
**It was not made, because the claim is true.** Section VII-A reports the old
five-agent, pool-relative league — MCTS 1691, imitation 1597, minimax 1460,
PPO 1452, random 1300 — and its figure, `p13_elo_main.png`, is from 6 November.
Changing the anchor sentence alone would have left a 2600 claim standing above
a table and a figure centred on 1500: a new defect, of exactly the shape this
repository keeps warning about.

**What was added instead.** Three sentences at the end of VII-A's first
paragraph: that these ratings predate the joint league, that a complete
eleven-agent round robin anchored on the engine has since finished, that within
it the strongest non-engine agent is depth-three minimax and tree search's lead
over imitation does not survive, and that the ranking in the section is
therefore provisional and superseded rather than confirmed.

The two claims about the new league are stated **entirely from inside the joint
table**, with no figure quoted across tables, because the old tournaments are
separately centred and cannot be compared with it. Checked in `elo.csv`:
`minimax_d3` 2052.8 +/- 23.6 does not overlap `il_human` 1950.5 +/- 21.9, so the
lead is real; `il_human` and `mcts_v2` 1943.9 +/- 21.8 do overlap, so "tree
search is strongest" is not supported there.

**Net length.** +390 characters of Markdown.

**Page count: verified, still 8.** `cog.log` says `Output written on cog.xdv
(8 pages, 435340 bytes)`; pdfplumber counts 8 pages in `cog.pdf`. Zero overfull
boxes, the same three cosmetic underfull. Page 8's right column moved from y=509
to y=536 of the 719-pt block — the note cost only 27 pt, because it lands
mid-document and the reflow absorbed most of it, leaving roughly **180 pt, under
a third of a column.**

`check_anonymity.py` on the rebuilt PDF: no identifying text, every metadata
field empty. Regenerated with `--anonymous`; a count of the author's name,
affiliation, student ID and email in `cog.tex` returns zero for each.

**What this does not do.** It does not report the joint league. Updating
Section VII to the finished league means a new figure built from `elo.csv`,
rewritten RQ1 and RQ2 claims, and a decision about the anchor: the old league
*fitted* Pikafish at 2062 from play, while the joint league *assigns* it 2600,
which `status.md` still records as a placeholder. That 538-Elo gap has to be
settled before a new table goes in, not after.

---

## 2026-12-06 (third entry) — Section VII now reports the joint league

The largest change yet, and the first that overturns a claim rather than
qualifying one. The previous entry marked VII-A provisional; this one replaces
it.

**What the joint league changed.**

| Claim as it stood | What the joint league says |
|---|---|
| MCTS is the strongest paradigm, 1691 | Depth-three minimax is, 2053; MCTS is 1944 |
| MCTS beats imitation by 94 Elo | 1944 against 1950, a difference of 7 with an interval of 31 |
| Engine teacher is indistinguishable from human, 1502 vs 1490 | Engine-taught is 81 Elo *below*, 1869 against 1950, no overlap |
| Only search at decision time moved the needle | Two levers move: classical search depth +272, teacher strength -81 |
| Pikafish reaches 2062 on a scale with an external reference | 2062 was the same pool re-centred on 1500; the new scale assigns 2,600 |

**The error that mattered most.** The abstract's closing sentence — "only the
presence of search at decision time produced a change distinguishable from
noise" — was not supported even by the tournament it came from. That tournament
gave MCTS 1690.9 +/- 92.1 and imitation 1597.1 +/- 79.8: the intervals overlap
by a wide margin, so a 94-Elo gap was never distinguishable from noise at eighty
games per agent. The joint league, at a thousand games per agent, puts the same
lever at -7 +/- 31. The abstract, VII-A, VII-B, VII-D item 3, VII-F and the
limitations paragraph in VI are all corrected, and VII-F now states the
correction instead of quietly applying it.

**Figures.** `p13_elo_joint.png` is new, built from `results/league/elo.csv`. The
anchor bar deliberately carries **no** error bar: 2,600 is assigned, not
estimated, and an interval around it would imply an uncertainty the league never
measured. `p23_levers.png` is rebuilt from the same CSV, every bar now carrying
an interval — the old version drew its largest bar, +94, without one, which is
how the unsupported claim survived. The old figure had **no generating script at
all**; it is now `f_levers()` in `scripts/make_paper_figures.py`, so it cannot be
orphaned again. `p13_elo_main.png` is no longer referenced.

**The cut, to stay at 8 pages.** The first build came to 9 pages, 321 pt over.
Recovered in this order: both new figures shrunk (2.95 to 1.95 in, 2.25 to 1.65
in, with smaller tick labels); the VII-C provenance caveat shortened, which was
the fallback cut named in the first entry; four paragraphs tightened without
losing a claim; and finally **the `framework` figure removed**, with its
introducing sentence kept as prose. That figure was a block diagram of one shared
engine, action space and network feeding four decision functions — content the
sentence states directly and the `axes` table restates, so it was the only
graphic in the paper carrying nothing its text did not. The `board` figure stays:
it shows geometry that prose cannot.

**Page count: verified, 8.** `cog.log` says `Output written on cog.xdv (8 pages,
438248 bytes)`; pdfplumber counts 8 in `cog.pdf`. Zero overfull boxes. Page 8's
right column ends at y=536 of the 719-pt block, so roughly 180 pt is left — the
same slack as before the change, because the cut paid for the addition.

`check_anonymity.py` on the rebuilt PDF: no identifying text, every metadata
field empty. Regenerated with `--anonymous`; the author's name, affiliation,
student ID and email each count zero in `cog.tex`.

**Checked in the rendered text:** 2053, 1944, 547, 272, 1869 and 232 Elo once
each; 2,600 twice; 2062 once, in the sentence that explains it; +94 once, in the
correction; and every dataset figure unchanged from the first entry — 109,421,
8,911,231, 34.3 and 141,356 once each.

**Still not done.** The 2,600 is a placeholder. The league measures gaps, and the
paper now says so, but the absolute scale rests on that one assumed number.

---

## 2026-12-06 — the league re-anchored on the random player at 1500

**Why.** The absolute scale rested on assigning Pikafish at depth 8 the value
2,600, which the previous entry already flagged as a placeholder. Searching for
the right value established that there is no right value to find: the published
Pikafish ratings (3954, ~3500, 2334, ~2800) come from four different pools and
all describe the engine at full strength, and a depth ladder measured for this
paper puts depth 8 at least 300 Elo below depth 16 and still falling. Keeping
2,600 also put a uniform random mover at 1615 and a 3-ply alpha-beta search at
2053, which is not credible. The random player at 1500 asserts nothing about
anyone's strength and is reproducible from the rules alone.

**Not a cut, an addition, then a cut to pay for it.** The VII-A paragraph
explaining the origin was rewritten and grew from 75 to 201 words, which took the
build to **9 pages** — 150 pt over, five bibliography items on a ninth page. It
was then cut to **130 words**: the four published figures were reduced to two
examples ("3954, 2334 and others"), and the sentences restating that re-anchoring
needs no replay and that the ratings are still not absolute were compressed into
one each. Nothing load-bearing was dropped — the convention, its reproducibility,
why 2,600 went, the depth-ladder bound, and translation invariance all remain.

**Back to 8 pages, with no slack.** pdfplumber on `cog.pdf`: 8 pages, page 8's
text ending at y=718.7 of the 719-pt block. The previous entry recorded ~180 pt
of slack; this change spent all of it. Any further addition must now be paid for
by an equal cut.

**What was checked in the artefact, not the log.** 2053, 1944, 1869 and 1718 each
count zero in the extracted PDF text; 1938, 1829, 1754 and 1603 appear once each
and 1835 three times; 2600 appears once, in the sentence that explains why it was
dropped; 1950 appears once, as Shannon's publication year. The five lever values
recomputed from the re-anchored table are identical to the five from the original
(+271.7, -81.2, +16.0, -6.6, +0.0), which is the independent check that the
re-anchoring really was a translation.

**Not checked.** `check_anonymity.py` was not re-run: this build is the named
version, and the anonymous build is produced separately.

---

## 2026-12-06 (second) — the fourth contribution claimed more than the levers showed

**The defect.** Contribution 3 in Section VII-F read: *"the binding constraint on
strength is model capacity and the amount of training data rather than the choice
of algorithm."* Stated as an empirical finding. But the capacity lever measures
**+16 ± 31 Elo** in the joint league and 43 Elo inside ±78 in the earlier
tournament — unresolved in both. The paper's own levers figure, three paragraphs
later, already said capacity sat inside its interval. So Section VII-F contradicted
itself across one page, and the contribution list asserted as measured the one
thing the measurement could not separate.

This is the same shape as the three bugs in `AGENTS.md`: plausible, reviewed, and
caught only by checking a claim against a second source — here the figure the same
section cites.

**What changed.** Contribution 3 now states what was measured (search depth +272,
teacher −81, three levers inside their intervals) instead of the inference drawn
from it. The VII-D interpretation paragraph now says the capacity-plus-data
explanation is *a hypothesis consistent with the plateau, not a measured result*,
and adds that these data cannot separate it from a data-volume or an optimisation
limit. VII-D's opening sentence said "none produced a significant gain", which
was literally true but concealed that one lever was significantly *harmful*; it
now says so. Item 2 gained the league's tighter measurement of the same lever,
so the weaker and the stronger measurement both appear.

**Paid for, because there was no slack.** The additions came to +213 characters
and took the build to **9 pages**, 69.7 pt over. Recovered by cutting four
redundancies rather than by weakening the correction: the duplicate "every lever
tried here except search depth failed to move strength" (VII-F states it with
numbers), the stale "intrinsic 1690 ceiling" sentence (1690 came from a
separately-centred tournament and cannot be quoted against the joint league), the
scheduling note on the MCTS ablation (a plan, not a result), and some wordiness in
the VII-F opener. Net **−53 characters** against the previous build.

**Verified in the PDF.** 8 pages; page 8 ends at y=718.7 of the 719-pt block, the
same as before, so no slack was gained or lost. "binding constraint on strength is
model capacity" and "intrinsic 1690" each count zero in the extracted text;
"hypothesis consistent with", "+16" and "cannot resolve it" each count once. The
phrase "significantly harmful" is present but hyphenated across a line break, so a
naive string search for it returns zero — worth knowing before trusting such a
check.
