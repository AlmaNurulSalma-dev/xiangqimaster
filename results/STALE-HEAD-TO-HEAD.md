# ⚠ The committed head-to-head CSVs are unusable — do not cite them

**Date:** 2026-11-19 · **Fixed in:** `experiments/exp1_main_comparison.py` (`_write_head_to_head`)
**Regression test:** `tests/test_experiments/test_exp1.py::test_head_to_head_matrix_is_score_based_and_mirror_consistent`

## The bug

`_write_head_to_head` filled the two halves of the matrix from two different statistics:

```python
win_rate[(a, b)] = stats.win_rate      # wins / games          (a draw counts 0)
win_rate[(b, a)] = 1.0 - stats.score   # 1 - (wins + 0.5*draws)/games
```

Under the 300-ply cap these agents draw constantly, so the two quantities differ a lot. A
drawn match showed up as `0.0` — a total loss — for whichever agent happened to land in the
first half of the matrix. This is why `Minimax_d2` reads `0.0` against every opponent in
`exp1/exp1_head_to_head.csv` while its score column says `0.540`: it almost never *wins*, it
draws.

The writer now uses `stats.score` on both sides, so the matrix is mirror-consistent
(`cell[a][b] + cell[b][a] == 1`) and the header names the statistic.

## Why these files cannot be repaired in place

Recovering the correct score needs to know, per pair, *which* of the two cells was the
`win_rate` one. That depends on the insertion order of the `agents` dict passed to `run_exp1`,
because `round_robin` iterates `list(agents)` while the CSV is written alphabetically. **No
runner script recorded that order** — these round-robins were run ad hoc, and nothing in the
repo captures the agent dict (`grep -rl run_exp1` finds only the module, the tests and docs).

Algebraically the ambiguity does not resolve either: both orientations imply the same
inequality (`cell[i][j] + cell[j][i] <= 1`), so the files are genuinely undecidable.

**Therefore the tournaments must be re-run.** The Elo columns in `exp1_elo.csv` are unaffected
by this bug (`fit_ratings` reads `stats.score` directly), but they remain pool-relative and
too thin to separate agents — see `research/19_paradigm_decision.md` §2.2.

## Affected artifacts

| File | Status |
|---|---|
| `exp1/exp1_head_to_head.csv` | **unusable** — mixed statistics |
| `exp1_agent3/exp1_head_to_head.csv` | **unusable** |
| `exp1_agent3_20iter/exp1_head_to_head.csv` | **unusable** |
| `exp1_agent3_v2/exp1_head_to_head.csv` | **unusable** |
| `exp_bignet/exp1_head_to_head.csv` | **unusable** |
| `exp_distill/exp1_head_to_head.csv` | **unusable** |
| `figures/headtohead.png` | **unusable** — plotted from the above; appears as Fig. 5 right panel in `research/proposal/main.tex` |
| `*/exp1_elo.csv` | numerically correct, but pool-relative and under-powered |
| `figures/*_elo.png` | same caveat as the Elo CSVs |

## What to do next

Re-run as **one joint round-robin** containing every agent in
`research/19_paradigm_decision.md` §1 plus Pikafish, in a single pool, with enough games per
pair for non-overlapping confidence intervals (hundreds, not the 20–50 used so far). Commit the
runner script this time so the agent order and configuration are reproducible.
