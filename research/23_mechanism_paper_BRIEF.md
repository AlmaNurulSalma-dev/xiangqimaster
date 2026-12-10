# Brief: the search-as-reweighting mechanism paper

**For whoever picks this up, human or AI.** Read `AGENTS.md` first — its one rule
governs everything here. Then `status.md` for where the project stands. This file
is only about the mechanism paper, and it is the plan, not the results.

Written 2026-12-10. Check `git log` before trusting the status section.

---

## 1. What this paper is, and what it is not

Prof. Wu steered the thesis toward an **"analyse why a method works"** paper rather
than a "design a new method" one, modelled on **arXiv 2504.13837** (Yue et al., on
whether RL expands what LLMs can reason about). That paper's design, which is what
is being mirrored:

1. start from a result nobody disputes — RL-trained models beat their base models;
2. re-measure it with pass@k at large k;
3. at large k the base model catches up, so RL mainly makes good answers **more
   likely to be sampled** rather than creating new ability.

Nothing new is built in that paper and nothing is improved. The product is an
explanation. **Do not turn this into a new-method paper.** If a better agent falls
out of the analysis, that is a different paper.

### The claim here

At single-laptop scale, tree search at decision time does **not** extend what the
network can propose. It **selects better within the network's own ranking.** Call
it *search-as-reweighting*.

### Why this project can ask it sharply

The Xiangqi analogue cannot reproduce the LLM paper's headline shape: there is no
large-k regime. A position has about forty legal moves, so pass@50 asks "does any
legal move pass?", true by construction (measured: k >= n_legal in 96% of positions,
and the column came out 1.000 in every row). That is a real limitation and must be
stated.

It comes paired with two advantages the LLM paper could not have:

- **Complete enumeration.** Every legal move is scored, not a sample, so the
  question becomes "at what rank exactly did search's move sit", which is stronger
  than "did any of k samples succeed".
- **An exact verifier.** Pikafish scores any move in centipawns. Yue et al. spent a
  subsection defending their verifier because a correct final answer can be reached
  by wrong reasoning; that objection barely applies here.

So the framing is not "we repeated Yue et al. in Xiangqi". It is: *in a domain where
the candidate set can be enumerated and correctness measured, the same question
admits a sharper answer.*

---

## 2. What is already measured (do not redo this)

`scripts/measure_pass_at_k.py` → `results/pass_at_k/positions.jsonl`,
analysed by `scripts/analyse_pass_at_k.py`. At **n = 2,000** (complete)
(one position per **distinct** test game, dedup split, frozen `il_dedup_phase1.pt`,
Pikafish depth 12 MultiPV, MCTS 400 simulations):

| quantity | value |
|---|---|
| search's move inside the network's top-1 | 57.2% ± 2.2 |
| inside top-5 | 88.1% ± 1.4 |
| inside top-10 | **95.2% ± 0.9** |
| inside top-50 | 100% — **never outside** |
| rank: median / 90th / max | 1 / 7 / 39 |
| approval of search's move vs network top-1, 50cp, **paired** | +7.2 points, p < 0.0001 |

The paired comparison matters: unpaired Wilson intervals are ±2.5 each and throw
the power away. McNemar is in the analysis script.

**Verifier validation, both independent of the result:** the scored move set equals
this project's own legal-move generator in **0 mismatches of 2,000**; and in the
71-of-327 positions where MultiPV's best differs from a plain search's best, the
median gap is 5cp, 93% are within 25cp, and there are **zero negative gaps** —
MultiPV never prefers a move its own scoring rates worse.

### Already-corrected mistakes, so they are not repeated

- At n=327 the effect looked like it grew with the margin ("search filters
  blunders"). At n=2,000 it is **flat** across margins. That was noise.
- The estimator in `research-method/02-measurement.md`,
  1 - C(n-c,k)/C(n,k), does **not** apply to the network's pass@k: the top-k is a
  deterministic ranking, not k samples. It is correct for the **random baseline**,
  and is used there.

---

## 3. The experiments, in priority order

Everything below uses checkpoints and data already on disk. **No training. No new
league.** Adding an agent to `results/league/` costs ten pairs and risks the one
comparable table; see `AGENTS.md`.

### F. The negative control — RUN THIS FIRST

**It can kill the headline.** "Search's move is inside the network's top-10 in 95%
of positions" may say nothing about search: good moves are concentrated, so *any*
competent agent's move might sit inside the network's top-10. Run the identical
instrument with the **move chosen by `minimax_d3`**, by `distill_big`, and by a
**uniform random legal move**, located in the same network's ranking.

- Random must land near chance (expected median rank ~n_legal/2, about 20).
- If `minimax_d3` — which shares no weights with the network — also lands inside
  the top-10 at ~95%, then the coverage number is a property of Xiangqi, not of
  search, and the claim must be rebuilt around the **paired approval gain** alone.

Record it either way. A control that kills a finding before submission is the
cheapest thing in this project.

### B3. Degrade the prior and predict the fall — the strongest positive test

If search only reweights, it cannot rescue what the prior does not rank. Truncate
the policy to its top **m** (m = 3, 5, 10, 20, all) before search, and also flatten
it with temperature T (1, 2, 4, ∞ = uniform over legal moves). Re-measure approval.

- Prediction: approval tracks the prior's coverage at that m, and search **cannot**
  recover an approved move that the prior placed outside the top m.
- With T = ∞ the policy carries no information, so whatever survives is what the
  **value head plus tree** contribute by themselves. That number is the honest
  ceiling on "search adding skill".

`MCTSAgent` takes a network; a thin wrapper that masks or tempers the policy output
is enough. Do not edit `MCTSAgent` itself.

### B1. More simulations must saturate

The existing MCTS simulation ablation (8× from 100 to 800, no gain) is recorded in
`status.md` as noise at 20 games per setting. Under the reweighting mechanism it is
**a prediction, not a null**: once the reweighting has converged, extra search has
nothing left to reorder. Re-measure it at position level on the *same* positions,
simulations = 25, 50, 100, 200, 400, 800, recording approval and the rank of the
chosen move at each.

- Prediction: approval rises then flattens; the rank distribution stops moving.
- This is far more powerful than 20 games, because n is positions, not games.
- If approval keeps climbing at 800, the mechanism is wrong. Say so.

### C. Which head does the work

MCTS uses the policy head as a prior and the value head to evaluate leaves. Replace
the value head with a constant (and separately with noise) and re-measure. The
difference isolates what search contributes beyond re-ranking the prior. Cheap, and
it answers the first question a reviewer will ask.

### D. Where search helps

Condition the paired approval gain on position features already recorded in
`positions.jsonl`: `n_legal`, `ply`, and the **spread of engine scores across legal
moves** (compute it from `engine_scores`). Prediction: the gain is largest where the
spread is large — where the prior's mistakes are expensive. Needs no new runs at
all, only the existing file.

### E. The human-move anomaly — RESOLVED 2026-12-10, do not redo

The master's move is engine-approved more often (0.881 at 50cp) than either the
network (0.683) or search (0.755). This is **not** an anomaly: it is the
move-prediction accuracy gap expressed in centipawns. The network reproduces the
human move in 38.4% of positions, where the two are the same move and approval is
identical by construction (0.952). In the other 61.6% it departs to a materially
worse move — 0.515 against the human's 0.838 — and **search recovers 46% of that
loss** (0.665). Full decomposition in `status.md`.

That number is the most quotable thing the measurement produced, and it is a
prediction of the mechanism rather than a surprise: the better move was already on
the network's list, so search could find it.

---

## 4. What to record, and how

- **One JSONL per experiment**, one line per position, appended as it finishes, plus
  a `manifest.json` of every parameter. Raw per-move engine scores are kept so that
  any margin or any k can be recomputed without re-searching — the engine is ~95% of
  the cost.
- **Resumable, always.** The laptop thermally throttles and has killed runs. Two long
  runs have also exited with **code 4 and no traceback** (see `status.md`); cause
  unknown. Everything long must append-and-skip. Ctrl+C in the window; do not close it.
- **One position per distinct game.** Positions inside a game are dependent; 50
  positions from 40 games are not 2,000 positions' worth of evidence. This project
  has already published an overstated interval exactly that way.
- **Paired tests for paired data** (McNemar), Wilson intervals for proportions.
- Write findings into `status.md` as they land, with the date and what was *not*
  checked. Add every paper cut to `research/21_cog_paper_CUT-LOG.md`.

---

## 5. Files that matter

| Path | What it is |
|---|---|
| `AGENTS.md` | the one rule, the three bugs, the environment, the don'ts |
| `status.md` | running record; the league table, open decisions, known problems |
| `scripts/measure_pass_at_k.py` | the instrument; resumable, one position per game |
| `scripts/analyse_pass_at_k.py` | pass@k curves, saturation guard, random null, McNemar |
| `src/environment/elephanteye.py` | `analyse_multipv()` scores every root move in one search |
| `src/agents/mcts_agent.py` | takes a network as an argument — this is why no training is needed |
| `research/22_implementable_ideas.md` | §VI-C–E, the original design for this analysis |
| `research-method/02-measurement.md` | §3, the instrument; note the estimator caveat above |
| `research-method/03-validity.md` | why MCTS must search the **frozen** checkpoint |
| `research/21_cog_paper.md` | the CoG paper source; `cog.tex` is generated |
| `research/21_cog_paper_CUT-LOG.md` | every cut, with its justification |

**Environment.** Use `C:\Users\kinet\xiangqi-venv\Scripts\python.exe`; set
`PYTHONPATH` to the repo root or `experiments` will not import. LaTeX is not on
PATH; a downloaded `tectonic` at `C:\Users\kinet\tectonic-bin\tectonic.exe` builds
the paper.

---

## 6. The open decision this work does not get to make

**Does this go in the CoG paper, or become a separate paper?** The CoG paper is at
**8 of 8 permitted pages with zero slack** — page 8 ends at y=718.7 of a 719-pt
block — so anything added there must be paid for by an equal cut. That is the
user's decision, not the implementer's. Until it is made, write findings into
`status.md`, not into the paper.
