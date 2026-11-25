---
name: thesis-documents
description: >
  Write, rebuild or revise any document for the XiangqiMaster thesis project —
  conference papers, consultation reports, methodology documents, study guides,
  Word deliverables, figures and slide content. Use this skill whenever the task
  involves producing or editing prose, a PDF, a .docx or a figure for this
  project, even when the user only says "write it up", "make a report", "turn
  this into a paper", "send this to my supervisor", "make a doc about X", or
  asks for a document in Indonesian ("bikin dokumen", "bikin laporan", "tulis
  ulang"). It carries the project's typography, section conventions, academic
  voice, content discipline, build pipelines and the pre-delivery checks, so
  documents come out right the first time instead of after several rounds of
  revision.
---

# Documents for the XiangqiMaster thesis project

This skill exists because the project's documents are good, and the reason they
are good keeps getting rediscovered from scratch. The typography was measured
once from an IEEEtran proposal and then re-derived; the voice was negotiated once
and then re-negotiated; facts that were established were not written down and so
were asserted wrongly later. Each rediscovery costs a round of revision.

Everything below is a decision already made. Follow it, and say so when you
deviate.

## The one principle everything else serves

**This is a thesis about honest measurement.** Its methodological argument cites
Henderson et al. on results that look better than the evidence supports. A number
overstated in any document undermines the project's own premise.

That is also, concretely, why these documents do not read as machine-written. A
generic draft hedges without specifics, praises without numbers, and never admits
a failure. This project's documents name the failure, give the number, and state
the limit. Keep doing that and the prose takes care of itself.

## Before you write anything

1. **Read [`../../../status.md`](../../../status.md)** for what is currently true, unverified or
   undecided. Numbers change; that file is the current state.
2. **Read [`../../../AGENTS.md`](../../../AGENTS.md)** for the verification discipline and the bugs this
   project has already produced.
3. **Never state a number you have not just checked.** Three times in this
   project's history a plausible figure reached several documents before anyone
   compared it against its source. Check, then write.

## Choosing the output

| The user wants | Build it with | Notes |
|---|---|---|
| Conference paper (IEEE) | `research/21_cog_paper.md` → `scripts/md_to_ieee.py` → `research/paper/build.ps1 -Name cog` | Real IEEEtran. The `.tex` is **generated** — edit the Markdown |
| Long internal report / consultation document | Markdown with `@FIG`/`@TABLE`/`@EQ` → `scripts/build_consult_pdf.py` | Two-column reportlab build; `--submission` and `--anonymous` flags |
| Word deliverable | a `docx` (npm) script, then render and inspect | See `references/docx.md` |
| Internal note, breakdown, plan, study guide | plain Markdown in `research/` or `research/papers/` | Still follows the voice and content rules |

Do not invent a fourth pipeline. If none of these fits, say so and ask.

## The five rules of content

These are what make the documents trustworthy, and they are not negotiable
without saying so out loud.

**1. Every number carries the evidence that supports it.** A rating comes with
its confidence interval and the number of games; an accuracy comes with the size
of the held-out set; a claim about one condition says which pool it came from.
"MCTS reached 1691" is incomplete. "MCTS reached 1690.9 ± 92.1 over 80 games,
in a pool centred on 1500" is a claim a reader can check.

**2. State the scale a conclusion is indexed to.** Every result in this project
comes from one consumer laptop GPU, roughly 100 GPU-hours. Comparable published
systems used three to four orders of magnitude more. Say so, and present the
scale as a parameter of the study rather than apologising for it.

**3. Report the hypothesis that failed, as failed.** H1 predicted the search
agent would rank highest; the intervals overlap. The honest wording is "no
separation", not a ranking dressed up. A paper that reports a failed prediction
plainly is more credible than one that quietly drops it.

**4. Name what is unverified.** If a figure could not be reproduced from its
source, say that in the text rather than repeating it. If the full test suite has
not been run since the last change, say which subset was.

**5. Record defects rather than silently fixing them.** When a result turns out
to have been produced by a bug, write up what happened, how it was found, and how
the fix was validated. `results/STALE-HEAD-TO-HEAD.md` is the model.

## Voice

Formal academic English, British spelling (*characterised*, *analysed*,
*apologised*, *recognise*). Precise, plain, unhurried. Technical vocabulary is
kept in full — *non-transitivity*, *pass@k*, *centipawn*, *exploitability*,
*Nash clustering* — and each term is explained once, at first use, in a clause
rather than a footnote.

The full guidance, with worked before/after examples and the list of words that
make a draft read as machine-written, is in
[`references/voice.md`](references/voice.md). **Read it before writing more than
a paragraph of prose.**

**Also load the author's personal `my-writing-style` skill**, which holds the
decisions they have made themselves about how their writing should sound, measured
from their own messages and from this project's documents. Where it and this file
disagree, **their skill wins** — it records choices they made explicitly, and
overriding them costs a revision cycle. It currently settles two things this file
gets wrong or leaves open: first person (*We present …*) is wanted in the paper,
and seven words the slop table would otherwise strip are allowed.

The short version of the voice guidance:

- Lead with the thing, not with throat-clearing. Not "It is worth noting that the
  results indicate…" but "Imitation alone rates 1688.9."
- Prefer a verb to a nominalisation: *we measured*, not *measurement was
  performed*.
- One idea per sentence. Length varies; rhythm comes from the variation.
- A paragraph earns its place by making one point. If you cannot say what the
  point is, cut it.
- Avoid: *delve, leverage, robust, comprehensive, seamless, it's worth noting,
  it is important to note, in today's landscape, plays a crucial role*. They are
  filler, and readers now read them as a signature.
- Do not use three parallel items in every sentence. The pattern is conspicuous.

## Structure

Section order and titles carry meaning, and a reviewer reads them first. A title
that says *Blueprint*, *so far* or *Expected* announces a progress report rather
than a paper.

| Document kind | Structure |
|---|---|
| Conference paper | Introduction · Related Work · The Domain · Data · Method · Experimental Design · Results · Limitations · Conclusion |
| Consultation report | the paper structure plus Computational Constraints, Schedule, Risks, Questions |
| Breakdown or study guide | what it is → the machinery in detail → results → read critically → **what it means for this project** |
| Methodology document | specific to this study, never generic; every threat names the actual failure |

The last row matters most. A methodology document that could describe any study
describes none.

Full detail, including the genre shift from proposal to paper and the exact
wording changes it requires, is in
[`references/structure.md`](references/structure.md).

## Typography

Measured from the project's own IEEEtran proposal and implemented in
`scripts/build_consult_pdf.py`. Do not re-derive these; do not change them
without being asked.

US Letter, side margins 49 pt, top 52 pt, bottom 56 pt, two columns of 248 pt
with an 18 pt gutter. Times throughout: title 16 pt bold, author 11 pt,
affiliation 10 pt, abstract 9 pt bold, **body 10/12**, section heads 10 pt
centred small caps, figure captions 8 pt, table bodies 7.8 pt, references 8/9.

Exact style table, the Word equivalents, and the colour guidance are in
[`references/typography.md`](references/typography.md).

**Never shrink type or margins to fit a page limit.** Cut words instead, and
record the cut and its reason in the document's cut log.

## Figures

Figures are evidence, not decoration. Each one must be referred to in the text,
and the caption must say what the reader should take from it, not merely what is
plotted.

Conventions, the palette, and what to do about colour-blind safety are in
[`references/figures.md`](references/figures.md). For any chart, load the
`dataviz` skill as well — it carries the palette and chart-type rules.

## Before you hand anything over

Run the checks in [`references/verification.md`](references/verification.md).
They exist because each caught a real defect in this project:

- every cross-reference resolves, and **every figure and table defined is also
  referenced** — a check on labels alone passed on a file where every
  cross-reference had silently vanished;
- the built artefact is inspected, not the build log — open the PDF and count
  the pages;
- for anonymous submission, the **embedded document metadata** is checked as well
  as the page text, because that is where the author's name survived a blanked
  title page;
- a `.docx` is rendered and read back page by page, and its archive carries no
  folder entries, which has caused Word to refuse a file opened from a cloud
  drive.

## When the user writes in Indonesian

Reply in Indonesian. **Keep the document itself in English** unless they ask
otherwise: the thesis, the paper and the supervisor correspondence are all in
English, and a mixed-language document helps nobody. Technical terms stay in
English in both.

## Deviating

Every rule here is a decision someone made for a reason. If a task needs you to
break one, that is fine — say which rule, and why, in one line. Silent deviation
is what produces the revision rounds this skill exists to prevent.
