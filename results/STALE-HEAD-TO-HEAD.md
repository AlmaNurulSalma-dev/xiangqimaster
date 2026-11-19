# ✅ REPAIRED — the head-to-head CSVs have been recovered

> **Status 2026-11-19:** all six CSVs were repaired by
> `python -m scripts.repair_head_to_head --write`, and `headtohead.png` was regenerated
> from `exp1_agent3_v2`. The history below is kept because the repair is a *solve*, not a
> decoding, and anyone citing these numbers should know how they were reconstructed.
>
> Still true: ratings remain pool-relative across the six tables and some pairs ran as few
> as 4 games, so CIs overlap nearly everywhere. The joint round-robin is still required.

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

## These files CAN be repaired in place (corrects an earlier claim in this file)

An earlier version of this note said the files were unrecoverable. **That was wrong**, and the
reasoning behind it was incomplete. It argued that recovering the correct score needs to know,
per pair, which of the two cells held the `win_rate` — that this depends on the insertion order
of the `agents` dict passed to `run_exp1` (because `round_robin` iterates `list(agents)` while
the CSV is written alphabetically), that no runner script recorded that order, and that both
orientations imply the same inequality `cell[i][j] + cell[j][i] <= 1`.

Each of those statements is true, but the conclusion does not follow, because it only ever
considered the matrix in isolation. **`exp1_elo.csv` is a second, independent source of
information.** Its `score` column is unaffected by the bug (`_aggregate_score` reads
`stats.score` directly), and it gives one linear constraint per agent on the per-pair scores.

For each pair `(p,q)` with `x = cell[p][q]` and `y = cell[q][p]`, exactly two readings exist:

| orientation | `score(p)` | `score(q)` |
|---|---|---|
| pair stored as `(p,q)` | `1 - y` | `y` |
| pair stored as `(q,p)` | `x` | `1 - x` |

That is one binary unknown per pair — 21 of them for a 7-agent pool — against 7 known agent
totals. Brute-forcing all 2²¹ assignments and keeping those that reproduce every agent's total
to within the CSV's 3-decimal rounding resolves **every pair uniquely**.

### Verification

Recovery was checked against a constraint *not used in solving*: feeding the recovered per-pair
scores back through `elo.fit_ratings` must reproduce the `elo` column of `exp1_elo.csv`.

| result set | consistent assignments | ambiguous pairs | refit vs `elo.csv` |
|---|---|---|---|
| `exp1` | 2 | 0 | matches (< 1 Elo) |
| `exp1_agent3` | 2 | 0 | matches |
| `exp1_agent3_20iter` | 2 | 0 | matches |
| `exp1_agent3_v2` | 4 | 0 | matches |
| `exp_bignet` | 1 | 0 | matches |
| `exp_distill` | 8 | 0 | matches |

Where several assignments satisfy the totals, they *agree on every pair's score* — the
remaining freedom is only in pairs whose two orientations give the identical value, so the
recovered matrix is unique in all six cases.

(That the matrix is genuinely corrupt is confirmed independently: in `exp1`, **20 of 21** pairs
have `x + y != 1`, which a true score matrix can never do.)

### What this does and does not change

It means **no games have to be replayed to recover the head-to-head matrices**, and
`figures/headtohead.png` can be regenerated from the repaired CSVs.

It does **not** rescue these results for the paper. The remaining problems are untouched by the
repair: ratings are pool-relative and not comparable across the six tables, and several pairs
were played over as few as four games, so confidence intervals overlap almost everywhere — see
`research/19_paradigm_decision.md` §2.2. The joint round-robin is still needed, for statistical
power and the Pikafish anchor, not for data recovery.

## Affected artifacts

| File | Status |
|---|---|
| `exp1/exp1_head_to_head.csv` | **wrong as written** — mixed statistics; recoverable |
| `exp1_agent3/exp1_head_to_head.csv` | **wrong as written**; recoverable |
| `exp1_agent3_20iter/exp1_head_to_head.csv` | **wrong as written**; recoverable |
| `exp1_agent3_v2/exp1_head_to_head.csv` | **wrong as written**; recoverable |
| `exp_bignet/exp1_head_to_head.csv` | **wrong as written**; recoverable |
| `exp_distill/exp1_head_to_head.csv` | **wrong as written**; recoverable |
| `figures/headtohead.png` | **wrong** — plotted from the above; appears as Fig. 5 right panel in `research/proposal/main.tex`; regenerate after repair |
| `*/exp1_elo.csv` | numerically correct, but pool-relative and under-powered |
| `figures/*_elo.png` | same caveat as the Elo CSVs |

## What was done

`scripts/repair_head_to_head.py` recovers each directory, verifies the recovery against the
refit constraint, and only then rewrites the CSV. Results, all accepted:

| directory | inconsistent pairs | refit vs `elo.csv` |
|---|---|---|
| `exp1` | 20/21 | 0.03 Elo |
| `exp1_agent3` | 9/10 | 0.05 Elo |
| `exp1_agent3_20iter` | 9/10 | 0.03 Elo |
| `exp1_agent3_v2` | 8/10 | 0.05 Elo |
| `exp_bignet` | 10/10 | 0.04 Elo |
| `exp_distill` | 12/15 | 0.04 Elo |

The originals remain in git history (committed before the repair).

## What is still to do

**Re-caption Fig. 5 in `research/proposal/main.tex`.** It currently claims the MCTS agent
"dominates its column"; in the repaired matrix MCTS scores **0.50 against IL**, so it does
not. Separately — and for different reasons — re-run as **one joint round-robin**
containing every agent in
`research/19_paradigm_decision.md` §1 plus Pikafish, in a single pool, with enough games per
pair for non-overlapping confidence intervals (hundreds, not the 20–50 used so far). Commit the
runner script this time so the agent order and configuration are reproducible.
