# Test-Set Report — Move-Prediction Accuracy (Imitation-Learning Net)

> **Corrected 2026-12-04.** An earlier version of this report headlined **34.3%**
> and stated that the test split was "fully disjoint from train/val at the game
> level". That claim was true of game *identity* and false of game *content*:
> the two PGN archives behind D1 were never deduplicated against each other, and
> **36.9% of the positions in that test split appear verbatim in train**. The
> 34.3% figure was therefore measured partly on training data. The number to
> quote is **33.0%**, from a network trained and tested on the deduplicated
> split. The old table is kept below, labelled, because several documents cite
> it and the two must be told apart.

How often the imitation-learning network predicts the **human expert's actual
move**, on a held-out test split.

- **Metrics:**
  - `top1_unmasked` — argmax over all 2086 actions (the metric used during
    training, so it is comparable to the validation number),
  - `top1_masked` / `top3_masked` — after masking illegal moves (how the agent
    actually selects — see `NeuralAgent`).
- **Phases** by ply: opening (<20), midgame (20–59), endgame (≥60).
- **Script:** `scripts/eval_test_move_accuracy.py`.

## The current figures — deduplicated split

Checkpoint `results/checkpoints/il_dedup_phase1.pt` (C=64 / N=10, ~1.15M params),
trained on `data/splits_dedup` (109,421 games / 7,131,635 training examples).
Sample: 2,000 test games → **162,502 positions**, disjoint from train by content.
Data: `test_move_accuracy_dedup.csv`.

| Phase | Positions | Top-1 (unmasked) | Top-1 (masked) | Top-3 (masked) |
|---|--:|--:|--:|--:|
| **Overall** | 162,502 | **33.0%** | **41.2%** | **65.8%** |
| Opening (ply <20) | 39,991 | 60.9% | 61.8% | 86.8% |
| Midgame (20–59) | 72,801 | 27.8% | 36.4% | 60.8% |
| Endgame (≥60) | 49,710 | 18.3% | 31.7% | 56.2% |

## Superseded — pre-deduplication split, contaminated

Checkpoint `results/checkpoints/il_agent2_phase1.pt`, trained on `data/splits`
(141,356 games). Sample: 2,000 test games → 163,416 positions, of which **36.9%
also occur in train**. Data: `test_move_accuracy_leaked.csv`.
**Do not quote these numbers as held-out accuracy.**

| Phase | Positions | Top-1 (unmasked) | Top-1 (masked) | Top-3 (masked) |
|---|--:|--:|--:|--:|
| Overall | 163,416 | 34.3% | 42.3% | 66.5% |
| Opening (ply <20) | 39,998 | 62.2% | 63.2% | 87.8% |
| Midgame (20–59) | 72,425 | 29.5% | 37.7% | 61.8% |
| Endgame (≥60) | 50,993 | 19.1% | 32.3% | 56.5% |

## Findings

1. **The 1.3-point drop is the leak coming out, not a regression.** 33.0% is what
   the network could always do on positions it had not seen. The two tables above
   are measured on different sets and **must not be differenced**: 34.3% − 33.0%
   is not an effect size.
2. **Deduplication did not cost accuracy — it gained a little.** Measured
   properly, both checkpoints were scored on the same 1,705 games / 133,954
   positions, a set constructed to be unseen by *both* models (necessary because
   the old clean subset lies 79.9% inside the new train split, and the new test
   split lies 84.4% inside the old train split):

   | metric | old net | new net | diff | 95% CI (cluster bootstrap, 10k reps) | p |
   |---|--:|--:|--:|:--:|--:|
   | top-1 unmasked | 0.3346 | 0.3388 | +0.419 pp | [+0.189, +0.652] | 0.0006 |
   | top-1 masked | 0.4133 | 0.4184 | +0.509 pp | [+0.272, +0.739] | 0.0002 |

   Resampling is over games, not positions; clustering widens the interval about
   2.2x over a per-position one (the naive SE would have been 0.053 pp) and the
   difference survives it. Quote the interval, never the point estimate alone,
   and never the per-position SE. Data: `report_fair_{old,new}` in the data-work
   directory, produced by `scripts/paired_model_comparison.py`, which was
   cross-checked by reproducing 0.3346 and 0.3388 independently.
3. **Legal masking lifts it meaningfully:** overall top-1 41.2% and top-3 65.8%
   — two-thirds of the time the human's move is in the net's top three legal
   choices.
4. **Clear phase pattern — strong opening, hard endgame.** The net reproduces
   human opening theory well (masked top-1 61.8%, top-3 86.8%) but degrades
   through the midgame into the endgame (masked top-1 31.7%, top-3 56.2%). The
   pattern is unchanged by deduplication, so it is not an artefact of the leak.
5. **Same difficulty curve the LLM papers report.** Xiangqi-R1 (Chen *et al.*,
   2025) likewise reports accuracy falling in the midgame/endgame and attributes
   it to limited model capacity — the identical pattern here, from a ~1.15M-param
   convolutional net, is consistent with this project's broader
   *capacity-is-the-bottleneck* finding.

## Caveat on which network is which

The network entered in the joint league, and therefore every Elo figure for
`il_human`, is the **pre-deduplication** checkpoint `il_agent2_phase1.pt`. The
accuracy above is the **deduplicated** checkpoint `il_dedup_phase1.pt`. The two
have not been separately re-rated. Any document that places an Elo and an
accuracy side by side must say so.

## Relation to the journal metrics

Xiangqi-R1 reports `legal@1`, a 3-class position assessment, and `best@1` (match
to Pikafish's *best* move). The tables above are the direct analog of its
**board-move accuracy** but measured against the **human expert's move** rather
than the engine's. A `best@1`-style match-rate against Pikafish can be added as a
follow-up (slower, since it queries the engine per position).

## Reproduce

```bash
C:\Users\kinet\xiangqi-venv\Scripts\python.exe scripts/eval_test_move_accuracy.py \
    --splits data/splits_dedup --checkpoint results/checkpoints/il_dedup_phase1.pt \
    --limit-games 2000 --device cuda --out results/test_report
```

Note the pairing: `data/splits_dedup` goes with `il_dedup_phase1.pt`, and
`data/splits` with `il_agent2_phase1.pt`. Crossing them measures a model against
a split that overlaps its own training data.
