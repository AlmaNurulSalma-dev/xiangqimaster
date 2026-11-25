# Verification before handing anything over

Every check here exists because it caught a real defect in this project. None is
hypothetical.

## The governing idea

**A check that can pass while the thing is broken is the dangerous kind.**

A LaTeX validity check once passed on a file where every single cross-reference
had silently vanished — because the remaining labels still resolved. The check
was looking at the wrong half of the relationship. Now it also requires every
figure and table *defined* to be *referenced*.

When designing any check, ask: *if this were broken in the worst plausible way,
would my check still pass?*

## Checking facts

- **Never write a number you have not just checked against its source.** Three
  times in this project a plausible figure reached several documents before
  anyone compared it against the source: JiangJun's venue (TMLR, not CoG), the
  claim that the search agent shares the imitation network's weights (it does
  not), and the test count.
- **Two sources beat one.** The corrupted head-to-head matrices were recoverable
  only because a second file constrained them independently. When a number looks
  doubtful, ask what else constrains it.
- **Validate against a constraint you did not use to produce the answer.** The
  matrix repair was accepted because refitting Elo from the recovered scores
  reproduced the published column to within 0.05.
- **Suspicious cleanliness is a signal.** 100% draws, a perfectly round
  `avg_plies`, an agent that never wins but scores 0.54 — chase those rather than
  reporting them.
- **A subagent's report is a claim, not a result.** Verify anything load-bearing
  against the artefact yourself. One such report was right and overturned a claim
  of mine; another flagged two numbers as unreproducible and was correct about
  one of them.

## Checking the artefact, not the log

A build log says what the tool complained about. It does not say what came out.

- **Open the PDF and count the pages.** Do not trust the build script's count —
  the page tree lives inside a compressed object stream, and a regex over the raw
  bytes reports zero.
- **Read the rendered pages.** For a `.docx`, convert and read every page back as
  an image. Tables, bullets and headings all render differently from how they
  look in the source.
- **Overfull boxes matter; underfull ones do not.** `Overfull \hbox` means
  content is sticking out of the column, which is visible. `Underfull` is
  cosmetic line breaking. A build script that reports only the latter is
  reporting the wrong one.

## The checks that are scripted

| Script | Checks |
|---|---|
| `scripts/check_ieee_tex.py` | labels vs references, citations vs bibitems, graphics exist, environments balanced, **every float referenced**, no unconverted `{{…}}` markers |
| `scripts/check_anonymity.py` | page text **and embedded PDF metadata**, unconverted markers, unresolved references |
| `scripts/joint_progress.py` | whether a long run is actually alive, rather than inferring from file timestamps |
| `scripts/repair_head_to_head.py` | verifies a recovery against a held-out constraint before writing |

Run them on the **built artefact**, not the source.

## Anonymous submission

Double-anonymous review needs two things checked, and only one of them is
visible.

1. **The page text** — no name, student ID, affiliation, email.
2. **The embedded document metadata** — the `Author` field. The reportlab build
   carried the author's name and student ID there: invisible on every page,
   readable by anyone who opens the file's properties, and a routine way an
   anonymous submission is unmasked.

Also check figures: screenshots can carry a name, a URL or a username that no
text search will find. Open them.

**Match on word boundaries.** A substring search reports "Alma" inside
"Philosophic**al Ma**gazine", because PDF extraction drops the space. A checker
that cries wolf gets ignored, which is worse than having none.

## Word files

- **Strip folder entries from the archive.** Word has refused a `.docx` that
  contains them when the file is opened through a cloud co-editing service — and
  this project lives in OneDrive. Rewrite the zip keeping only file entries, then
  reopen it to confirm.
- **Render and read every page**, then check the page count, word count and table
  count.

## Before claiming work is done

- Say which tests were run and which were not. "293 tests collected; the last
  full run was green at 263, before these were added; the affected subsets pass"
  is honest. "Tests pass" is not, if you only ran a subset.
- If a result could not be verified, say so in the deliverable, not only in chat.
- If a figure could not be reproduced from its source, flag it in the text rather
  than repeating it.

## Committing

- **Stage by path.** `git add -A` has swept in another session's uncommitted work
  in `webapp/`. Name the files.
- **Write what was verified, not only what was changed.** The commit message is
  where "checked against the PDF" belongs, so that a later reader knows which
  claims were tested.
- **Correct earlier commits explicitly** when something they asserted turns out
  to be wrong. The history is the audit trail for a thesis about honest
  measurement.
