# Working in this repo

Notes for anyone — human or AI — picking this project up. Read
[`project.md`](project.md) for what it is and [`status.md`](status.md) for where it stands.

---

## The one rule

**This is a thesis about honest measurement.** Its methodological argument cites Henderson
et al. on results that look better than the evidence supports. So a number that is wrong here
costs more than a bug: it undermines the paper's own premise.

Concretely: never report a figure you have not checked, say when something is unverified, and
when a result looks too clean, go and find out why. Three real bugs in this repo were found
exactly that way, and each had already produced published-looking numbers.

## Three bugs worth knowing about, because they rhyme

1. **The head-to-head matrix mixed two statistics.** One half held win rate, the other score,
   so a drawing agent read as losing every game. `Minimax_d2` showed `0.0` against everyone
   while its score column said `0.540`. The published figure said it lost; it had drawn.
2. **Deterministic agents replayed one game.** A 100-game match between two neural agents was
   two distinct games repeated fifty times each — `avg_plies` of exactly `51.5` gave it away.
   The confidence interval from n=100 was overstated about sevenfold. Fixed by randomising six
   opening plies, the same device dataset D2 already used.
3. **"MCTS searches the same network as IL" was false.** The MCTS agent is warm-started from the
   imitation checkpoint but trained further; the two checkpoints' first convolution differs.
   The claim had already reached three documents before anyone compared the weights.

The pattern: each looked plausible, each survived review, and each was caught by checking a
number against a second source. **Suspicious cleanliness is a signal.** 100% draws, a round
`avg_plies`, an agent that never wins but scores 0.54 — chase those.

## Verify like this

- **Two sources beat one.** The corrupt head-to-head CSVs were recoverable only because
  `exp1_elo.csv`'s score column was an independent constraint. Ask what else constrains a number.
- **Check a constraint you did not use to produce the answer.** The repair was accepted because
  refitting Elo from the recovered scores reproduced the published column to within 0.05.
- **Check the artefact, not the log.** A build log says what the tool complained about. Open the
  PDF and count the pages.
- **Beware checkers that cry wolf.** Two false alarms came from checkers: one treated an escaped
  `\%` as a comment and truncated a line; one matched "Alma" inside "Philosophic**al Ma**gazine".
  A checker that is wrong is worse than none.
- **A check that passes while the thing is broken is the dangerous kind.** Label/ref checking
  passed on a LaTeX file where every cross-reference had silently vanished, because the labels
  still resolved. `scripts/check_ieee_tex.py` now also requires every float to be referenced.

## The tools

| Script | What it does |
|---|---|
| `scripts/run_joint_round_robin.py` | the league: all agents in one pool, resumable, Pikafish-anchored |
| `scripts/joint_progress.py` | progress of a live or dead run; says which, and does not guess |
| `scripts/repair_head_to_head.py` | recovers the corrupted matrices; dry run by default |
| `scripts/md_to_ieee.py` | `research/21_cog_paper.md` → IEEEtran LaTeX |
| `scripts/check_ieee_tex.py` | labels, citations, graphics, floats, unconverted markers |
| `scripts/check_anonymity.py` | a built PDF against double-anonymous review, metadata included |
| `scripts/build_consult_pdf.py` | the reportlab build; `--submission`, `--anonymous`, `--single` for a one-column report, `--span-centred` to set each full-width figure in the middle of a page of its own |
| `scripts/extract_paper_figures.py` | cuts the cited figures out of the two source papers at 300 dpi |
| `scripts/build_implementable_docx.js` | rebuilds `research/papers/implementable-ideas.docx`; the .docx is generated |
| `research/paper/build.ps1` | `-Name cog` builds the LaTeX paper |

## Environment

- **Use the project venv:** `C:\Users\kinet\xiangqi-venv\Scripts\python.exe`. The system Python
  lacks `reportlab`, `pdfplumber` and `PIL`. The venv also carries `SciencePlots`, whose
  `ieee` style sets one-column width and type sizes for plotted figures. It needs the
  `no-latex` variant: no TeX is on PATH, so TikZ and `usetex` are both out of reach here.
- **LaTeX is not installed.** A downloaded `tectonic` binary builds the paper; the sandbox will
  not execute it, so the user runs `build.ps1` themselves.
- Tests: `python -m pytest`. The full suite takes about eleven minutes; `tests/test_evaluation`
  and `tests/test_experiments` together take about ten and cover most of what matters here.

## Long runs

The laptop thermally throttles and has died mid-run twice. Everything long must checkpoint and
resume — the league appends each pair to `pairs.jsonl` as it finishes, and `--resume` skips
them. **Ctrl+C in the window; do not just close it**, or the process keeps running detached.
Check with `joint_progress.py`, which now reports whether anything is actually alive.

## Writing

- The CoG paper's source is `research/21_cog_paper.md`; `cog.tex` is **generated**, so edit the
  Markdown and regenerate.
- `research/papers/implementable-ideas.docx` is **generated** too, by
  `scripts/build_implementable_docx.js`. Edit the script and rebuild. The previous build script
  was left in a session scratchpad, was cleaned up, and had to be reconstructed from text
  extracted out of the `.docx` — which only worked because that document has no images.
- Page limit is **8 including references and appendices**, and review is **double-anonymous**.
  Run `check_anonymity.py` on the built PDF, not on the source: the leak that matters most was
  in the PDF metadata, invisible on the page.
- Every cut made to reach 8 pages is recorded in `research/21_cog_paper_CUT-LOG.md` with its
  justification. Add to it rather than cutting silently.

## Don't

- Don't commit files you did not change. `webapp/` has had uncommitted work in it throughout;
  stage by path, not `git add -A`.
- Don't mix protocols in one results directory. Pairs played with and without randomised
  openings are not comparable, and the runner refuses to resume across the change.
- Don't quote the six existing Elo tables against each other. They are separately centred.
