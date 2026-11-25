# Structure

Section order and titles are read before the body. They announce what kind of
document this is, and a wrong title undoes careful prose.

## The conference paper

The order follows JiangJun's, which is why the rewrite exists:

1. Introduction
2. Related Work and the Research Gap
3. The Domain: Xiangqi
4. Data: Sources and Processing
5. Method
6. Experimental Design and Evaluation Protocol
7. Results
8. Limitations and Discussion
9. Conclusion

Two moves distinguish this from the obvious arrangement, and both are
deliberate: **Related Work comes before the domain description**, and **Data
comes before Method**. A reader meets the field, then the game, then the
material, then what was done with it.

### Section titles that give the game away

A paper is read by someone deciding whether to keep reading. These titles say
"this is a progress report":

| Avoid | Use |
|---|---|
| Solution Blueprint | Method |
| Results Obtained So Far | Results · Experiment Results |
| Conclusion and **Expected** Contributions | Conclusion |
| Proposed Methodology | Method |
| Expected Results | Results |

*Blueprint* is a plan. *So far* says the work is unfinished. *Expected* is
proposal voice — a paper's contributions are delivered.

## The genre shift: proposal to paper

A proposal argues *this is worth doing*. A paper argues *this was done, and here
is what it found*. Converting one into the other is not a reorganisation; every
tense, hedge and promise turns over.

| Proposal | Paper |
|---|---|
| Proposed Methodology | Method, past tense: *we trained*, not *we will train* |
| Expected Results and Contributions | Results (what happened) + Conclusion (what it means) |
| H1–H3 as hypotheses | findings, each with its number and interval — **including the hypothesis that failed** |
| "preliminary runs are consistent with…" | the measurements, with their limits |
| "the proposed study will formalise…" | the tighter numbers, or an explicit limitation |
| a timeline table | delete, or move to an appendix |
| "We propose a controlled study" | "We present a controlled study" |

Search the draft for `will`, `is scheduled`, `expected`, `so far`, `we propose`,
`we hypothesise`, `this report`. Each is a place the conversion was incomplete.

## The consultation report

The paper structure, plus the sections a supervisor needs and a reviewer does
not: Computational Constraints, Output and Impact, Project Schedule, Expected
Contributions, Risks and Mitigation, Questions for the Supervisor, and
appendices.

When the same content becomes a submission, those sections move to appendices or
leave — and `scripts/build_consult_pdf.py --submission` drops them from the PDF
without removing them from the source, so one Markdown file serves both.

**Check cross-references when sections are dropped.** Text that survives and
points at a dropped appendix dangles in the submitted PDF. Reword to name the
thing rather than its location: "time-boxed in the project schedule", not "in
Appendix B".

## A paper breakdown or study guide

Written to be read *instead of* the PDF:

1. Metadata — authors, affiliations, **verified venue**, arXiv id, local path
2. What the paper is doing — the thesis in a paragraph, the novelty claim
3. The machinery in detail — definitions, equations, algorithms, written out
4. Results — the numbers, in tables
5. Reading it critically — inconsistencies, thin baselines, what is conceded
6. **What it means for this project** — the section that justifies the document

Section 6 is the point. A breakdown without it is a summary, and summaries of
papers are not worth writing.

## A methodology document

Specific to this study, never generic. Every threat names the actual failure that
occurred or could occur here; every variable is this project's variable. A
methodology document that could describe any study describes none.

Standard skeleton: design type · unit of analysis · variables and their
operationalisation · sampling · randomisation · measurement instruments and their
assumptions · threats to validity across the four categories · data management ·
ethics.

## Tables and lists

**Tables** are for comparisons the reader will scan: conditions against metrics,
prior work against an axis, candidate experiments against cost. A table with one
column of real content is a list.

Give every table a caption that states the claim, not the contents. Not "Results
of the experiments" but "Where prior work leaves the gap this study fills".

**Lists** are for genuinely parallel items. Three or more, each the same kind of
thing. If the items need a sentence of connective tissue between them, they are
prose.

**Do not bullet an argument.** An argument has structure — because, therefore,
but — and bullets destroy it. Reserve lists for inventories, steps and criteria.

## The gap table

One axis, one table, every system placed on it, with this project's own cell
visible. The axis for this project is **the source of the learning signal**:
none, hand-written evaluation, human games, own experience, human-then-own,
own-plus-search, engine labels, full engine.

Avoid the weak form: three checkmark columns whose rows mix games, algorithms and
methodology papers, which reads as "we tick more boxes". When the table is built
on one axis, the table *is* the experimental design.

## Length

| Document | Target |
|---|---|
| Conference paper | the venue's limit, **including references and appendices** |
| Consultation report | as long as it needs; completeness beats brevity |
| Breakdown or study guide | long; it replaces the paper |
| Internal note | short; one decision per note |

For a paper, check the limit before writing, not after. IEEE CoG full technical
papers are 8 pages including everything.
