# Where this project stands

**Last updated:** 17 December 2026 · **Defence:** end of May 2027

> What the project *is*: [`project.md`](project.md). How to work in it: [`agents.md`](agents.md).

---

## The research pitch

**The problem and the mechanism.** At single-laptop scale every lever we pulled on the network
itself was flat — quadrupling capacity, a superhuman teacher, eightfold search simulations,
more epochs — and the only intervention that moved playing strength was adding tree search at
decision time, which raises the question of whether search is *adding* skill the network lacks
or merely *selecting* better among moves the network already proposes.

**The label, the comparison, the metric.** We call this **search-as-reweighting**, and we test
it by comparing MCTS against the imitation network it searches over — the same frozen
policy–value weights, with and without search — using **move-level pass@k**: the fraction of
held-out positions where at least one of the network's top-k policy moves is within 50
centipawns of Pikafish's best, measured as the smallest k at which the network alone matches
the move search actually plays.

**What would reject it.** On the held-out set, MCTS plays a move outside the imitation
network's top-50 policy moves in more than 10% of positions, *and* those moves are
engine-approved (within 50cp) at a rate at least 10 points higher than the network's own top-1.
That is search reaching outside the prior, not reweighting inside it.

### The weakest point, stated up front

A reviewer will attack the comparison as confounded, and they would be right about the obvious
version of it: `mcts_agent3_v2` was **trained further** after warm-starting from the imitation
checkpoint, so its weights are not the imitation network's. This is verified, not assumed — the
two checkpoints' first convolution differs. "The same network, with and without search" is
false of that agent.

The design above therefore specifies MCTS searching the **frozen imitation checkpoint**.
`MCTSAgent` takes a network as an argument, so this costs no training. The trained `mcts_v2`
stays as a separate arm, where it answers a different question: how much of its strength is
search and how much is the extra training.

Second weakness: the premise that search helps is not yet established at the strength level.
`MCTS_v2` 1690.9 ± 92.1 against `IL_only` 1597.1 ± 79.8 **overlap**. The pass@k analysis does
not depend on the Elo gap being significant, but the paper should not claim it is.

---

## Done

| | |
|---|---|
| **Rules engine, action space, encoder, environment** | complete; 293 tests in the suite |
| **All paradigms trained** | IL, PPO from scratch, IL→PPO, MCTS v1/v2, distillation at two net sizes |
| **Datasets** | D1 **109,421** unique human games (8.91M positions, `data/splits_dedup`) after removing 31,935 duplicate copies the two source archives shared; the pre-dedup 141,356-game split is kept in `data/splits` but leaks 36.9% of test positions into train; D2 5,000 engine games; D3 MCTS replay buffer |
| **CoG paper** | `research/paper/cog.pdf` — 8 pages, real IEEEtran, anonymous, builds clean |
| **Tsinghua study guide** | `research/papers/tsinghua-passk-study-guide.md` |

### Test suite

293 tests are collected. The last **full** suite run was green at 263 tests, before the
opening-randomisation and round-robin tests were added; since then only the affected
subsets have been run to completion (`tests/test_evaluation` and `tests/test_experiments`,
60 passing). Run the whole suite before the next milestone rather than assuming it.

## The joint league, finished

**Joint round-robin** — **finished.** `results/league`, **55 of 55 pairs**, 5,500 games,
45h 46m of play, 2,996s per pair on average. It was interrupted five times — three by the
laptop, twice by a planned shutdown — and resumed each time; resuming skips the finished pairs,
and the runner refuses to resume if the protocol does not match what the manifest stored (100
games per pair, 6 random opening plies, seed 0, anchor `pikafish_d8` = 2600).

The scope question below was decided by running it: `minimax_d3` is **in**. Its ten pairs cost
about 19 hours, the bulk of the run, but the pool is only comparable if it is complete.

### The one comparable Elo table

From `results/league/elo_random1500.csv`, **anchored on the random player at 1500**. This is
the only table in the project that may be read down the column; the six older ones are each
separately centred and must not be quoted against each other.

The runner wrote `elo.csv` with `pikafish_d8` assigned 2600. That number is not defensible (see
the anchor entry below), so `scripts/anchor_league_elo.py` re-anchors it on the random player and
writes a second file; the raw runner output is left untouched. The shift is -115.2 Elo. Anchoring
is a pure translation, so **no gap, no interval and no score changed** — checked by recomputing
all five levers from the re-anchored file and getting the same five values (+271.7, -81.2, +16.0,
-6.6, +0.0). `pikafish_d8` now carries a real +/-87.2 rather than a meaningless one: here its
rating is estimated, not assigned. The interval is wide because 985/1000 pins a rating only
loosely from below.

| Agent | Paradigm | Elo | ±95% | Score |
|---|---|---|---|---|
| `pikafish_d8` | engine | 2484.8 | 87.2 | 0.985 |
| `minimax_d3` | classical search | 1937.6 | 23.6 | 0.705 |
| `il_human` | imitation | 1835.3 | 21.9 | 0.590 |
| `mcts_v2` | selfplay RL + search | 1828.7 | 21.8 | 0.582 |
| `minimax_d2` | classical search | 1781.8 | 21.6 | 0.523 |
| `distill_big` | engine distillation | 1754.1 | 21.5 | 0.488 |
| `distill_small` | engine distillation | 1738.1 | 21.6 | 0.468 |
| `minimax_d1` | classical search | 1665.9 | 22.2 | 0.375 |
| `il_then_ppo` | imitation → RL | 1603.2 | 23.5 | 0.298 |
| `ppo_scratch` | selfplay RL | 1603.2 | 23.5 | 0.298 |
| `random` | floor (anchor) | 1500.0 | — | 0.188 |

**`il_human` (1950.5) is an older checkpoint than the accuracy figures.** The league entered
`il_agent2_phase1.pt`, trained before deduplication; the 33.0% accuracy reported for D1 is
`il_dedup_phase1.pt`. The two were not separately re-rated. Both the paper and the test report
say so.

**Verified, not assumed.** `head_to_head.csv` was checked against two independent sources before
being believed, because this is the file that was corrupted before: zero mirror violations
(every pair of cells sums to 1.0), zero cells disagreeing with the 55 records in `pairs.jsonl`,
and row means matching the score column of `elo.csv` to within 0.0005, which is three-decimal
rounding. The old defect — half the matrix holding win rate and half holding score — is gone.

**The tie at 1718.4 is arithmetic, not a bug.** `il_then_ppo` and `ppo_scratch` both total
exactly 298.5 points of 1,000, from *different* per-opponent profiles (0.36 against
`minimax_d1` versus 0.445, 0.26 against `distill_small` versus 0.28). In a **complete** round
robin each agent faces the same field, so if two agents' ratings are equal their opponents'
ratings are the same multiset and equal ratings are a fixed point of `fit_ratings`: Elo there is
a function of total score alone. The confidence half-width is a function of (score, n) by
construction, so it matches too.

### Results to check: one settled, three open

All are the shape AGENTS.md says to chase. The first was chased and is settled; the rest should
not be quoted until they have been.

- **The move limit was doing the drawing. Checked 2026-12-06, and confirmed.** `MAX_PLIES` is
  300 and a game that reaches it is scored a draw. Both suspect pairs were replayed from the
  `pair_seed` stored in `pairs.jsonl`, recording per-game ply counts, in their own directories
  (`results/league_plycheck*`); `MAX_PLIES` was not touched.

  | Pair | At the cap | Draws at the cap | Median plies | Score, capped games dropped |
  |---|---|---|---|---|
  | `ppo_scratch` vs `random` | 58 / 100 | 58 of 69 (84%) | 300 | 0.5119 over 42 (league: 0.505) |
  | `il_then_ppo` vs `random` | 66 / 100 | 66 of 71 (93%) | 300 | 0.6324 over 34 (league: 0.545) |
  | `il_human` vs `random` (control) | **0 / 100** | 0 of 33 | 61 | 0.8350 over 100 |

  Both replays reproduced their stored record exactly — score, W/D/L and `avg_plies` — so these
  are the same games, with the ply counts no longer summarised away. The median ply count in
  both suspect pairs is **300**: more than half of those games never ended. The control, chosen
  because its `avg_plies` was ordinary (75.75) while it still drew 29, has **no** game within
  126 plies of the cap, which separates a real draw from a manufactured one cleanly.

  **What this does and does not change.** It does *not* move the Elo much: dropping every capped
  game shifts `ppo_scratch` from 0.505 to 0.5119. It does change what the number means. "An
  agent that draws a lot" is the wrong description; "an agent that cannot finish a game" is the
  right one, and the two are indistinguishable in the score matrix. For the paper it bears on
  the confidence intervals: 58 and 66 games stopped by an arbitrary rule carry far less
  information than that many real draws, so the interval implied by n=1,000 is too narrow for
  those two rows. The tie at 1718.4 is also partly this: the same mechanism acted on both
  agents.

- **The league is not reproducible from its stored seeds, and the cause is found.** Checked
  2026-12-06. This started as a control pair that unexpectedly failed its reproduction check and
  ended somewhere worse than the move-limit finding.

  `experiments/joint_round_robin.py` caches each agent in `built` and reuses the same instance
  for every pair. `RandomAgent` holds one `np.random.default_rng(seed)` for its lifetime, so
  `random`'s RNG state at the start of a pair depends on every pair it already played **in that
  process** — and because the run was interrupted and resumed five times, that history differs
  from any fresh replay. Demonstrated directly on `il_human` vs `random`, seed 27000:

  | | Score | W/D/L | avg plies |
  |---|---|---|---|
  | stored in `pairs.jsonl` | 0.8450 | 70/29/1 | 75.75 |
  | shared `RandomAgent`, first replay | 0.8350 | 67/33/0 | 68.84 |
  | shared `RandomAgent`, second replay | **0.9000** | 80/20/0 | 67.10 |
  | fresh `RandomAgent`, first replay | 0.8350 | 67/33/0 | 68.84 |
  | fresh `RandomAgent`, second replay | 0.8350 | 67/33/0 | 68.84 |

  A fresh opponent gives the same answer every time; a reused one does not. 0.835 against 0.900
  is a 6.5-point swing in score, tens of Elo — not rounding.

  **The engine is stateful too.** `minimax_d1` vs `pikafish_d8`, seed 43000, replayed twice
  through one engine process: 0.0250 then 0.0050, against 0.0100 stored. Both participants are
  otherwise deterministic, so this is the Pikafish process carrying state across games.

  **What was ruled out before concluding this.** The imitation network is not the culprit:
  30 forward passes on one position are bit-identical, the top-1 minus top-2 legal logit has a
  median of 1.068 and never falls below 8.5e-3 over 60 plies, and `il_agent2_phase1.pt` has not
  been touched since 2026-10-02. `NeuralAgent`, `MCTSAgent` and the PPO agents are all built
  with `deterministic=True`, and `MinimaxAgent` is built with `rng=None`, which makes its
  tie-breaking strict. The randomness is in the two stateful participants, not in the networks.

  **What this does and does not mean.** It does **not** bias anything: every game was really
  played, and a different RNG state gives a different but equally valid sample of the same
  distribution. What is false is the reproducibility claim — the manifest records a seed, and the
  methodology documents say the run can be rebuilt exactly. For the 19 pairs involving `random`
  or `pikafish_d8` it cannot. **Do not describe the league as reproducible from the stored seed,
  and do not describe a replay that differs as a discrepancy in the results.**

  The fix is to build stateful agents fresh per pair, or reseed them from `pair_seed` before each
  pair, and to reset the engine between games. It is not applied, and must not be applied
  quietly: it changes every number in `elo.csv`, which makes it a different protocol and means
  replaying all 55 pairs. That is a decision, not a cleanup.

- **`il_human` vs `minimax_d2` drew 76 of 100** (8W/76D/16L). `avg_plies` is not round, so the
  games are distinct (73.11); the likely explanation is two positional agents locking each other
  up.
- **`il_then_ppo` won 27 games in 1,000.** Nineteen of the 27 are against `random`; against the
  eight agents above it, it won twice. Less alarming than it looked at 2-in-600: the agent does
  win when it can, it simply almost never can. It stays on the list because the *shape* matches
  the head-to-head bug in AGENTS.md, and the row is cheap to re-derive from `pairs.jsonl`.

Draw rate across the finished league: **45.2%** of 5,500 games (2,486 draws). That matters for
what can be claimed: draws carry less information than decisive games, so the confidence
intervals are wider than a count of 5,500 games suggests.

## Search-as-reweighting: measured 2026-12-10

`scripts/measure_pass_at_k.py` on **2,000 positions**, one per **distinct** test game
(deduplicated split), MCTS at 400 simulations over the **frozen** `il_dedup_phase1.pt`,
verified by Pikafish at depth 12 with MultiPV above the legal-move count. Analysed by
`scripts/analyse_pass_at_k.py`. Raw per-move engine scores are kept in
`results/pass_at_k/positions.jsonl`, so any margin or any k recomputes without re-searching.

**The finding. Search does not reach outside the network's proposals; it chooses better
among them.**

| | |
|---|---|
| search's move inside the network's top-1 | 57.2% +/- 2.2 |
| inside top-5 | 88.1% +/- 1.4 |
| inside top-10 | **95.2% +/- 0.9** |
| inside top-50 | 100% -- **never once outside** |
| rank of search's move: median / 90th / max | 1 / 7 / 39 |

And the reweighting is worth something. Paired (McNemar, same positions), search's move is
engine-approved more often than the network's own top choice at **every** margin:

| margin | net top-1 | search | difference | p |
|---|---|---|---|---|
| 10cp | 0.505 | 0.579 | +7.3 | <0.0001 |
| 50cp | 0.683 | 0.755 | +7.2 | <0.0001 |
| 200cp | 0.855 | 0.916 | +6.1 | <0.0001 |

The pre-registered rejection criterion did not fire: it needed search outside the top-50 in
more than 10% of positions, and the figure is 0.0%.

**The human-move anomaly, chased and explained.** The master's move is approved far more
often (0.881 at 50cp) than either the network (0.683) or search (0.755), which was not
predicted. It is not an anomaly: it is the move-prediction accuracy gap, in centipawns.

| | n | human | net top-1 | search |
|---|---|---|---|---|
| net top-1 **is** the human move | 768 (38.4%) | 0.952 | 0.952 | 0.900 |
| they **differ** | 1,232 (61.6%) | 0.838 | 0.515 | 0.665 |

Where the network reproduces the demonstrator the two are the same move and approval is
identical by construction. Where it departs -- 61.6% of positions -- it departs to a
materially worse move, 0.515 against 0.838. **Search recovers (0.665-0.515)/(0.838-0.515) =
46% of what the network loses by departing**, which is exactly what reweighting predicts: the
better move was already on the network's list, and search found it. The gap is widest in the
midgame (ply 30-59: net 0.577, human 0.848).

**Two design defects in the borrowed instrument, found and fixed.**

- **k = 50 is meaningless here.** A position has ~40 legal moves, so pass@50 asks "does any
  legal move pass?", true by construction; `sat@k` shows k >= n_legal in 95% of positions at
  k=50, and the column reads 1.000 in every row. The k grid came from the language-model
  setting, where candidates are unbounded. There is **no large-k regime in Xiangqi**, so the
  Yue et al. crossover shape cannot be reproduced and must not be claimed.
- **The estimator in `research-method/02-measurement.md` is in the wrong place.** 1 -
  C(n-c,k)/C(n,k) does not apply to the network's pass@k -- a deterministic top-k ranking has
  no sampling variance to reduce. It is exactly right for the **random-move null**, and is
  used there. Every pass@k cell is now reported against that null, which matters: at a 200cp
  margin **48.0% of all legal moves** pass.

**Verifier validation, both independent of the result.** The scored move set equalled this
project's own legal-move generator in **0 mismatches of 2,000** -- a different code path, via
FEN. Of the positions where MultiPV's best differed from a plain search's best (158 of 2,000
counted across both runs), the median gap was 5cp, 93% were within 25cp, and there were
**zero negative gaps**: MultiPV never preferred a move its own scoring rated worse.

**One reading I got wrong and corrected.** At n=327 the effect appeared to grow as the margin
loosened, which suggested search was filtering blunders rather than finding best moves. At
n=2,000 it is flat across margins. That was noise, and the partial number should not have been
given a mechanism.

### Experiment F, the negative control: run 2026-12-10

**Verdict: the headline survives, but not as written above.** Most of "95% inside the top-10"
is a property of Xiangqi and of the network, not of search. Competent moves from agents that
share no weights with the network already land in its top-10 72-86% of the time. What is
specific to search is the **excess over that**, and it is large and significant against every
control. **Never quote 95.2% against zero or against random; quote it against the controls.**

`scripts/measure_negative_control.py` -> `results/negative_control/positions.jsonl`, analysed
by `scripts/analyse_negative_control.py` (`analysis.txt`, `summary.json`). Same 2,000
positions, same frozen `il_dedup_phase1.pt`, the engine scores read from
`results/pass_at_k/positions.jsonl`. No engine was run, nothing was trained, and nothing was
added to `results/league/`. Each control's move is located in the same network's ranking.

| whose move | inside top-1 | top-5 | **top-10** | median rank | approved @50cp |
|---|---|---|---|---|---|
| MCTS (400 sims, frozen net) | 57.2% | 88.1% | **95.2% +/- 0.9** | 1 | 0.755 |
| `distill_big` (greedy) | 34.8% | 71.5% | 85.8% +/- 1.5 | 3 | 0.526 |
| Pikafish's best (reference) | 36.1% | 71.5% | 84.5% +/- 1.6 | 2 | 1.000 |
| an engine-approved move at random, 50cp (exact) | 25.4% | 56.1% | 73.1% | -- | 1.000 |
| `minimax_d3` (league build) | 23.6% | 55.4% | 71.6% +/- 2.0 | 4 | 0.528 |
| uniform random legal move | 4.7% | 18.4% | 33.0% +/- 2.1 | 17 | 0.212 |
| human move (reference; the net imitates it) | 38.4% | 75.2% | 87.4% +/- 1.5 | 2 | 0.881 |

Paired against MCTS on "inside top-10" (McNemar): vs `minimax_d3` 527 MCTS-only against 56,
p ~ 1e-97; vs `distill_big` 254 against 68, p ~ 1e-26; vs Pikafish's best 271 against 59,
p ~ 1e-33. The approval gain over the network's top-1 at 50cp is **+7.2 points (259 against
115, p ~ 7e-14)**, and the controls, each paired the same way, all fall *below* the top-1.

**Checked against a second source, and all agreed.**
- Every one of the 2,000 positions reproduced the stored record: the board (FEN), the stored
  top-50 ordering and the stored MCTS rank. 0 mismatches.
- The sampled random arm matches the exact formula min(k,n)/n at every k (top-10 33.0% sampled
  against 32.3% exact); median rank 17 against an expected 19.
- `analyse_pass_at_k.py`, run independently on the same file, gives the same paired counts at
  50cp (259 / 115).

**How to read it, and what it does not show.**
- The baseline for "inside the top-10" is about **72-86%, not 33%**. Good moves are
  concentrated, as the brief feared; the brief's worry was right in kind, but the effect is
  not large enough to absorb MCTS's 95%.
- **The excess is partly by design, and F cannot separate the two.** MCTS uses this network's
  policy as its PUCT prior, so its moves are pulled towards the network's ranking whatever the
  mechanism. F shows that the coverage is not *only* Xiangqi. It does **not** show that search
  *cannot* reach outside the prior. That is B3's job: truncate or flatten the prior and see
  what search recovers. The claim should lean on B3 and on the paired approval gain, with
  coverage reported against these controls as supporting evidence.
- When MCTS does leave the top-10 (97 positions), its move is approved at only 0.474, against
  0.769 inside. In this sample, going outside the prior does not pay.

**Not checked.**
- **How often `minimax_d3` breaks a tie.** Its evaluation is material-only and ties go by
  move-generation order, so some of its moves are arbitrary among equals. Its rank is partly
  move-order, not judgement. Counting root ties needs a second pass; not done.
- **`distill_big` is approved less often (0.526) than the imitation net's top-1 (0.683), even
  though its targets came from Pikafish.** Unexpected, and not chased. Candidates: its
  training depth or its targets differ from this verifier's, or the distillation itself
  underfit. It does not affect F's conclusion, which uses only its rank, but it should not be
  quoted until explained.
- **`minimax_d3` is approved less often than the network's top-1 (0.528 against 0.683), yet
  outranks `il_human` in the league (1937.6 against 1835.3).** The checkpoints differ
  (`il_agent2_phase1.pt` in the league, `il_dedup_phase1.pt` here), and per-move approval at a
  50cp margin is not playing strength. Unexplained; not to be put next to each other in print.
- Only MCTS at 400 simulations was tested. How the excess changes with the simulation count
  is B1.

The plan for what follows is `research/23_mechanism_paper_BRIEF.md`. B3 is now the most
important experiment, because F has handed the burden of the claim to it.

### Experiment D, where search helps: analysed 2026-12-10

**Verdict: the brief's prediction holds, and it is not only arithmetic.** Search's gain over
the network's top-1 grows with how expensive a typical move is, and the growth survives
holding the obvious confound fixed.

`scripts/analyse_where_search_helps.py` -> `results/where_search_helps/` (`analysis.txt`,
`summary.json`). A pure function of `results/pass_at_k/positions.jsonl`: no run, no engine, no
training. Its overall figures reproduce the pass@k analysis exactly (top-1 0.683, search
0.755, 259 search-only against 115 top-1-only), which is the second-source check.

**Definitions, fixed before looking.** Approval at 50cp as everywhere else. *Spread* = best
minus median of the legal-move scores after clipping to +/-1000cp, because the engine encodes
mate as about +/-30000 and 277 of 2,000 positions hold a move that blunders into mate; an
unclipped spread would measure only that. *Density* = share of legal moves approved. Quintile
bins, bootstrap intervals over positions.

| spread quintile (cp) | n | density | top-1 | search | gain [95% CI] | recovery | harm |
|---|---|---|---|---|---|---|---|
| 0-72 | 398 | 0.621 | 0.920 | 0.937 | +1.8 [-0.8, +4.3] | 0.50 (of 32) | 0.025 |
| 73-144 | 397 | 0.195 | 0.746 | 0.798 | +5.3 [+1.0, +9.6] | 0.48 | 0.091 |
| 145-242 | 402 | 0.102 | 0.604 | 0.654 | +5.0 [+0.5, +9.7] | 0.34 | 0.140 |
| 244-428 | 402 | 0.078 | 0.550 | 0.657 | +10.7 [+6.2, +15.2] | 0.37 | 0.109 |
| 429+ | 401 | 0.060 | 0.599 | 0.731 | **+13.2 [+8.7, +18.0]** | 0.46 | 0.087 |

Recovery is P(search approved | top-1 not); harm is P(search not | top-1 approved). Top
quintile minus bottom: **+11.5 points [+6.2, +16.2]**, and +11.0 / +10.2 at 25cp / 100cp, so
the shape does not depend on the margin.

**The confound, checked post hoc.** Spread and density correlate at -0.77, and where most
moves pass the gain is near zero by construction (Q1: 62% of legal moves approved). Two checks,
both added *after* seeing the table and labelled so in the script:
- Within each density quintile, the high-spread half has the larger gain in **all five**
  strata; pooled, **+5.9 points [+2.1, +9.6]** with density held fixed.
- Linear model on ranks, gain ~ spread + density: spread **+16.3 [+5.3, +27.1]** from lowest
  to highest, density +1.5 [-9.5, +12.4]. Given spread, density adds nothing.

In the widest-spread fifth, where a random legal move is approved 6% of the time, search
turns 46% of the network's failures into approved moves. That is what reweighting predicts:
the prior's mistakes cost most there, and the better move is still on its list (F: inside the
top-10 in 95%).

**The other features.** `n_legal`: flat, top minus bottom +2.1 [-3.8, +7.8]. `ply`: peaks in
the midgame (ply 32-44, +12.3 [+7.8, +16.9]) and is smallest in the opening (ply 10-19, +2.4),
where the network's top-1 is already approved 90.5% of the time; top minus bottom +4.6
[-0.2, +9.7], not significant. The midgame peak agrees with the human-move decomposition
above, but it was not predicted and is reported as description, not as a finding.

**Not checked.**
- **Other spread definitions.** Standard deviation, interquartile range, best minus second
  best were deliberately not tried, so that the result was not chosen among them. Whether it
  holds under them is unknown.
- **Multiplicity.** Four features by five bins, intervals uncorrected. Only the spread trend
  was predicted; treat the rest as description.
- **Spread and ply interact?** Not modelled. Spread correlates with `ply` at only -0.08, so
  the two effects are not obviously the same one, but that is not a test.
- **Recovery is not monotone** (0.50, 0.48, 0.34, 0.37, 0.46). The gain decomposes as
  P(top-1 fails) x recovery - P(top-1 passes) x harm. From Q1 to Q3 it rises because the top-1
  fails more often (8% to 40%), giving search something to recover. From Q3 to Q5 the top-1
  fails equally often (40% in both), and the rise comes from recovery going up (0.34 to 0.46)
  and harm going down (0.14 to 0.09). Recovery and harm intervals were not computed, so this
  split is a reading of point estimates, not a tested claim.
- Only MCTS at 400 simulations, as in F.

### Experiment B3, degrading the prior: run 2026-12-11, extended to 2,000 positions 2026-12-13

**Verdict, at n=2,000: the weak form of the claim holds, the strict form does not, and the
strict form now fails in both scopes.** Search's gain lives in the prior's top five, and with
no prior it falls well below the network's own top-1. But "search *cannot* recover an
approved move the prior placed outside the top m", the brief's wording, is false. It does,
rarely: above chance when only the root's prior is truncated, and now also, by a smaller
margin, when every node's is. On 500 positions the all-nodes rescues were at chance
(p=0.12); that was a power problem.

`scripts/measure_degraded_prior.py` -> `results/degraded_prior/` (`positions.jsonl`,
`manifest.json`, a timestamped manifest for the extension, `run.log`);
`scripts/analyse_degraded_prior.py` -> `analysis.txt`, `summary.json`. Same frozen
`il_dedup_phase1.pt`, MCTS at 400 simulations. The policy was transformed by patching
`src.agents.mcts._evaluate` inside the script's own process. `MCTSAgent` and `mcts.py` are
untouched. `trunc:m` keeps the top m priors and renormalises. `temp:T` is p^(1/T), with
`temp:inf` uniform. `scope:all` applies the transform at every node, `scope:root` at the root
only. The first 500 positions (the seeded subset shared with B1 and C) ran 2026-12-10 to 11;
the other 1,500 of the 2,000 pass@k positions ran 2026-12-12 to 13 by `--positions 2000
--resume` (14.3 hours, 19,500 searches). 0 lines lost.

**Checks.**
- The unmodified configuration reproduces the stored pass@k MCTS move in **2,000 of 2,000**
  positions, and its approval (0.668 / 0.755 / 0.842 at 25/50/100cp) equals C's `value:net`
  and B1's 400 snapshot on the same positions.
- Every arm's approval at 50cp, and every rescue count below, was recounted from the raw
  `engine_scores` by a separate script (scratch, not committed): all match the analysis.
- The first 500 positions' 6,500 records are unchanged; 26,000 records, 0 duplicates.
- The "inside the support" flag disagrees with "rank <= m" in 0 of 26,000 records.

**Approval at 50cp**, n = 2,000. Network top-1 0.683; uniform random move 0.210.

| prior given to search | approved | vs unmodified (only-this / only-base, McNemar p) | vs top-1 |
|---|---|---|---|
| unmodified | **0.755** | - | +7.2 |
| top-20 / top-10, all nodes | 0.757 / 0.757 | 9/5, 33/28 | +7.4 |
| top-5, all nodes | 0.756 | 69/66, p=0.86 | +7.3 |
| top-3, all nodes | 0.747 | 102/118, p=0.31 | +6.4 |
| **top-1, all nodes** | **0.691** | 124/253, p=2.8e-11 | **+0.7, p=0.27** |
| top-1, root only | 0.734 | 107/150, p=0.0087 | +5.1 |
| T=2 | 0.739 | 86/118, p=0.03 | +5.6 |
| T=4 | 0.697 | 111/227, p=2.7e-10 | +1.4, p=0.25 |
| **uniform (T=inf)** | **0.519** | 89/561, p=1.2e-84 | **-16.4**, p=7.1e-38 |

The same ordering holds at 25cp and 100cp (`analysis.txt`). On the first 500 alone the key
rows read 0.766 / 0.762 / 0.680 / 0.498 (unmodified, top-5, top-1, uniform).

- **The gain is inside the top 5.** Cutting the prior to five moves at every node changes
  approval by +0.1 points. Cutting it to one removes the whole gain. Search reorders a short
  list.
- **Without the prior, search is worse than no search.** With a uniform prior, value head plus
  tree reach 0.519. That is far above a random move (0.210) but 16 points below the network's
  plain top-1. This is the brief's "honest ceiling" on search adding skill by itself.

**Rescues**, the decisive count: positions where none of the prior's top m is approved, yet
search's move is. "Chance" is the mean over those positions of the share of moves outside the
top m that are approved. The p-value is now exact: a one-sided Poisson-binomial tail using
each position's own chance rate, which replaces the 500-position table's approximate
binomial test.

| truncation | no top-m approved | rescued | rate | chance | p | full prior's next move approved |
|---|---|---|---|---|---|---|
| top-1, all nodes | 634 | 87 | 0.137 | 0.109 | 0.0075 | 0.363 |
| top-1, root only | 634 | **126** | **0.199** | 0.109 | **5.8e-14** | 0.363 |
| top-3, all nodes | 284 | 32 | 0.113 | 0.071 | 0.0045 | 0.215 |
| top-3, root only | 284 | 38 | 0.134 | 0.071 | 5.8e-5 | 0.215 |
| top-5, all nodes | 183 | 17 | 0.093 | 0.059 | 0.042 | 0.202 |
| top-5, root only | 183 | 21 | 0.115 | 0.059 | 0.0024 | 0.202 |
| top-10, either | 79 | 7 | 0.089 | 0.050 | 0.097 | not computed |

On the 1,500 new positions alone, the top-1 rows give p=0.023 (all nodes) and 2.9e-8 (root
only), so the result does not rest on the first 500.

- **Search does rescue, above chance, in both scopes.** The root-only rate is about twice
  chance; the all-nodes rate is 1.3 times. Neither is large: 126 of 2,000 positions (6.3%)
  at best, and only after the prior has been forced down to its top-1.
- **But search rescues less often than the network's own next choice would.** In the 634
  positions where the top-1 is not approved, simply playing the network's rank-2 move is
  approved 36% of the time; search, with the full prior below the root, manages 20%. Search
  outside the support beats a random move, not the prior.
- **Where the rescues land in the full prior.** Under top-1 at the root only, 44 of 126 are
  the network's rank 2-3, 95 are inside its top 10, the deepest rank 39. Under top-1 at all
  nodes, 32 of 87 at rank 2-3, 60 inside the top 10. Rescues come back mostly to moves the
  full network already ranked highly.
- How search leaves the support at all is inferred, not tested. In this PUCT an unvisited
  child has Q = 0. Once the supported move's backed-up Q is negative, a zero-prior child can
  win the selection.

**Not checked.**
- **Independence.** The rescue tests treat positions as independent. Each of the 2,000 comes
  from a different test game (checked: 2,000 distinct games), but games can share openings,
  and that was not checked.
- **The Q = 0 mechanism for leaving the support** was not verified against visit traces.
- **The rescue-rank tabulation and the "next move" comparison are descriptive**, from a scratch
  script, with no baseline for what rank a chance rescue would have.
- One network, 400 simulations, c_puct 1.5, one seed: search is deterministic, so no seed
  variance. B1 shows approval still rising past 400, so the rescue rates at higher counts are
  unknown.
- T=1 (unmodified) and `trunc:all` are the same run; the brief's T = 1 arm is that row.

### Experiment B1, more simulations: run 2026-12-11, extended to 2,000 positions 2026-12-12

**Verdict, revised on 2026-12-12: approval does not saturate at 400. By the rule fixed in
advance, the saturation prediction is contradicted.** On 500 positions the 400 -> 800 step
was -0.4 points and the prediction held; on all 2,000 it is **+1.2 [+0.2, +2.2]**, p=0.02.
The gain per doubling does shrink (+2.5 points from 50 to 100, +0.6 to +1.2 per doubling
after), so the curve flattens without stopping. The chosen move's rank keeps drifting, as
before.

`scripts/measure_sim_saturation.py` -> `results/sim_saturation/` (`positions.jsonl`,
`manifest.json`, `manifest-20261212-101804.json` for the extension, `run.log`);
`scripts/analyse_sim_saturation.py` -> `analysis.txt`, `summary.json`. Same frozen
`il_dedup_phase1.pt`, c_puct 1.5. The search is deterministic, so the tree after n
simulations of an 800-simulation search is the tree an n-simulation search ends with. The
script runs the steps of `run_mcts` once to 800 and reads the root at 25, 50, 100, 200, 400
and 800; nothing in `src/` is edited. First 500 positions (the B3 subset) in 43 minutes on
2026-12-11; the other 1,500 of the 2,000 pass@k positions in 124 minutes on 2026-12-12, by
`--positions 2000 --resume`. 0 lines lost.

**Decision rule, written into the analysis script before the first run was analysed:** the
mechanism is contradicted if the 400 -> 800 step at 50cp is positive with a 95% interval
excluding zero. On 500 positions it did not fire; on 2,000 it does.

**Checks.**
- The 400 snapshot reproduces the stored pass@k MCTS move in **2,000 of 2,000** positions.
- `run_mcts` itself, rerun at every count on every 25th position, agrees with the snapshot in
  **474 of 474** searches (79 positions).
- The first 500 positions' records are byte-for-byte what was committed on 2026-12-11
  (500 of 500 snapshot sets identical).
- The 400 -> 800 contrast was recounted from the raw `engine_scores`, apart from the analysis
  script: 66 positions approved only at 800, 41 only at 400, exact McNemar p=0.020.

| simulations | approved@50 | step from previous [95% CI] | only-new / only-old, p | move is net top-1 | rank 2-3 | 4-10 | >10 | changed since previous |
|---|---|---|---|---|---|---|---|---|
| 0 (top-1) | 0.683 | - | - | 1.000 | - | - | - | - |
| 25 | 0.700 | +1.7 [+0.4, +3.0] | 105/71, p=0.013 | 0.782 | 0.159 | 0.036 | 0.023 | 0.218 |
| 50 | 0.718 | +1.8 [+0.8, +2.8] | 74/39, p=0.0013 | 0.749 | 0.196 | 0.043 | 0.011 | 0.144 |
| 100 | 0.743 | +2.5 [+1.5, +3.5] | 84/34, p=4.7e-6 | 0.681 | 0.220 | 0.081 | 0.018 | 0.143 |
| 200 | 0.749 | +0.7 [-0.4, +1.7] | 72/59, p=0.29 | 0.618 | 0.237 | 0.114 | 0.031 | 0.169 |
| 400 | 0.755 | +0.6 [-0.4, +1.7] | 70/58, p=0.33 | 0.572 | 0.238 | 0.141 | 0.049 | 0.154 |
| 800 | **0.767** | **+1.2 [+0.2, +2.2]** | 66/41, p=0.020 | 0.532 | 0.249 | 0.162 | 0.057 | 0.147 |

- **The 500-position result was a sampling accident in the direction of the prediction.**
  Split by subset, 400 -> 800 is -0.4 points on the first 500 (15/17, p=0.86) and +1.8 on
  the other 1,500 (51/24, p=0.002). The 500 are a seeded random sample of the 2,000, so the
  pooled figure is the estimate; the 2026-12-11 entry's "Not checked" had named exactly this
  power gap.
- **The curve flattens but does not stop.** Most of the gain comes by 100 simulations
  (+6.0 of +8.4 points); 100 -> 800 adds +2.5 [+1.0, +4.0]. Saying "saturates at 400" was
  wrong; "diminishing returns after about 100" is what the data support. The same holds at
  25cp (400 -> 800 +1.4 [+0.4, +2.5]) and 100cp (+0.9 [+0.1, +1.8]).
- **The rank distribution keeps moving.** Search plays the network's top-1 in 0.78 of
  positions at 25 and 0.53 at 800; moves beyond rank 10 rise from 2% to 6%. From 400 to 800
  the move changes in 14.7% of positions, and on balance those changes now help (66 gained,
  41 lost) rather than cancel out.
- What this does to the mechanism: B3 and C are untouched (search's gain needs the value head
  and lives in the prior's top five). What fails is the claim that the reweighting is
  finished by 400. Longer search keeps finding approved moves further down the prior, slowly.

**Not checked.**
- **Beyond 800.** Measured 2026-12-14 to 3,200 simulations; see the next section.
- **Why longer search keeps helping.** Not chased. The C noise arms suggest the backed-up Q
  is averaging leaf error away, so more visits would separate near-equal moves better.
  Untested.
- One network, c_puct 1.5, no root noise. The earlier game-level ablation (100 -> 800, 20
  games each) is a different measurement and is not compared with this one.

### Experiment B1, long run to 3,200 simulations: run 2026-12-13 to 14

**Verdict: approval is still rising at 3,200 simulations, by the rule fixed before the run,
though only just.** Each doubling past 400 adds about one point (+1.2, +1.1, +0.9), so the
curve looks closer to linear in log(simulations) than to a plateau. The 1,600 -> 3,200 step
is +0.9 [+0.1, +1.8]: its interval excludes zero by 0.1 points, and the exact McNemar p is
0.0505. Read it as "has not stopped", not as a firm rise of that size.

`scripts/measure_sim_saturation.py --counts 400,800,1600,3200 --verify-every 100` ->
`results/sim_saturation_long/` (`positions.jsonl`, `manifest.json` and two timestamped
manifests for the resumes, `run.log`, `analysis.txt`, `summary.json`), analysed by the same
`scripts/analyse_sim_saturation.py`. Same network, c_puct 1.5, the same 2,000 positions. One
3,200-simulation search per position, read at 400, 800, 1,600 and 3,200. Started 2026-12-13
07:52, paused twice for shutdowns at the user's request (591 and 1,827 positions done) and
resumed with `--resume`; about 12.3 hours of search (12,594 + about 27,600 + 3,937 s), 0 lines lost.

**Decision rule, committed in `28aee27` before the run started:** approval has stopped rising
by 3,200 if the 1,600 -> 3,200 step at 50cp has a 95% interval including zero and an upper end
below +1.2 points; if the step is positive with an interval excluding zero, it is still
rising; anything else is undecided.

**Checks.**
- The 400 snapshot reproduces the stored pass@k MCTS move in **2,000 of 2,000** positions.
- The 400 and 800 snapshots equal B1's 400 and 800 moves in **2,000 of 2,000** positions each:
  a separate run, so the two files agree move for move.
- `run_mcts`, rerun at every count on every 100th position, agrees with the snapshot in
  **80 of 80** searches.
- Approval at every count and the 1,600 -> 3,200 contrast were recounted from the raw
  `engine_scores` apart from the analysis script: 0.755 / 0.7675 / 0.7785 / 0.7875, and 47
  against 29, exact McNemar p = 0.0505. All match.

| simulations | approved@50 | @25 | @100 | step from previous [95% CI] | only-new / only-old, p | move is net top-1 | rank >10 | changed since previous |
|---|---|---|---|---|---|---|---|---|
| 0 (top-1) | 0.683 | 0.603 | 0.772 | - | - | 1.000 | - | - |
| 400 | 0.755 | 0.668 | 0.842 | +7.2 [+5.3, +9.0] | 259/115, p=7e-14 | 0.572 | 0.049 | - |
| 800 | 0.767 | 0.683 | 0.851 | +1.2 [+0.2, +2.2] | 66/41, p=0.02 | 0.532 | 0.057 | 0.147 |
| 1,600 | 0.778 | 0.695 | 0.860 | +1.1 [+0.1, +2.1] | 64/42, p=0.041 | 0.497 | 0.069 | 0.142 |
| 3,200 | **0.787** | 0.702 | 0.869 | **+0.9 [+0.1, +1.8]** | 47/29, p=0.05 | 0.489 | 0.071 | 0.118 |

- **The gain keeps coming, at about a point per doubling.** 400 -> 3,200 is +3.2 [+1.8, +4.7] at
  50cp, +3.4 at 25cp and +2.8 at 100cp. Most of search's total gain (+10.4 points over top-1
  at 3,200) still arrives by 400 (+7.2), but not all of it.
- **The rank drift slows.** The share of top-1 moves falls 0.572 -> 0.532 -> 0.497 -> 0.489:
  it nearly stops between 1,600 and 3,200 while approval still rises. The share of moves that
  change per doubling falls from 14.7% to 11.8%, and the median visit share of the chosen move
  rises from 0.62 to 0.79, so search is settling.
- **What it does to the mechanism.** Nothing to the core: even at 3,200, moves beyond the
  network's rank 10 are 7.1%, so search is still choosing within the prior's list. What it
  changes is the framing of B1: there is no simulation count at which "search has finished
  reweighting" in this range. The defensible statement is diminishing absolute returns per
  simulation (roughly constant per doubling), not saturation.

**Not checked.**
- **Beyond 3,200.** Each doubling doubles the cost; 6,400 would take about 25 hours.
- **Whether "a point per doubling" is a law or three points on a curve.** Three steps, each
  barely significant; no model was fitted.
- **Why it keeps helping.** Untested, as in B1. The value-noise arms suggest averaging; not
  shown.
- One network, c_puct 1.5, no root noise.

### Experiment C, which head does the work: run 2026-12-11, extended to 2,000 positions 2026-12-12

**Verdict, unchanged at n=2,000: the value head does all of the gain, and it needs the prior
to do it.** When search gets a value head that says nothing, it returns the network's top-1
and gains nothing. With B3, this gives the mechanism in one sentence: **the prior proposes a
short list, the value head chooses from it, and neither does anything alone.**

`scripts/measure_value_ablation.py` -> `results/value_ablation/` (`positions.jsonl`,
`manifest.json`, `manifest-20261212-122245.json` for the extension, `run.log`);
`scripts/analyse_value_ablation.py` -> `analysis.txt`, `summary.json`. Same network, 400
simulations, c_puct 1.5. The first 500 positions are the B3 and B1 subset (60 minutes,
2026-12-11); the other 1,500 of the 2,000 pass@k positions ran on 2026-12-12 (173 minutes,
4,500 searches), by `--positions 2000 --resume`. 0 lines lost. The leaf value is replaced by
patching `src.agents.mcts._evaluate` in the script's own process; the priors are the
network's, unchanged, and nothing in `src/` is edited. Arms:
- `value:net`, unchanged;
- `value:zero`, 0 at every leaf;
- `value:noise`, uniform on [-1, 1], seeded per position.

Terminal positions are still scored -1 by `_simulate` without calling `_evaluate`, so search
still sees checkmate; `terminal_seen` records when it did.

**Decision rule, written into the analysis script before any C result was seen:** the value
head does the work if `value:zero` and `value:noise` are both no better than the network's
top-1 while `value:net` is better.

**Checks.**
- `value:net` reproduces the stored pass@k MCTS move in **2,000 of 2,000** positions.
- Its approval at 25/50/100cp (0.668 / 0.755 / 0.842) matches B1's 400-simulation snapshot
  on the same 2,000 positions exactly, and top-1 (0.683) matches B1.
- All three arms' approval at 50cp was recounted from the raw `engine_scores`, apart from the
  analysis script: all match. The first 500 positions' 4,000 records (including the noise
  arms) are unchanged, and there are no duplicate (position, arm) records.
- **Internal check:** with a zero value and no terminal node in the tree, PUCT should
  spread visits in proportion to the prior and return top-1. It does in **1,605 of 1,609**
  such positions.

| arm | approved@50 | @25 | @100 | vs net top-1 (only-arm / only-top-1, p) | move is top-1 | rank >10 |
|---|---|---|---|---|---|---|
| network top-1 | 0.683 | 0.603 | 0.772 | - | 1.000 | - |
| search, real value | **0.755** | 0.668 | 0.842 | 259/115, p=7e-14 | 0.572 | 0.049 |
| search, value = 0 | **0.684** | 0.606 | 0.772 | 17/14, p=0.72 | **0.965** | 0.002 |
| search, value = noise | **0.631** | 0.541 | 0.724 | 92/195, **worse**, p=1.2e-9 | 0.643 | 0.069 |

On the first 500 alone (2026-12-11) the same rows read 0.672 / 0.766 / 0.662 / 0.610; every
conclusion below held there too.

- **Without an informative value, search is the prior's argmax.** `value:zero` plays the
  top-1 in 96.5% of positions and is approved at 0.684 against 0.683. The whole +7.2-point
  gain is the value head's.
- **A wrong value is worse than none.** Noise moves search off the top-1 nearly as often as
  the real value does (36% against 43%), but to worse moves: 5.2 points below top-1. Leaving
  the prior's top choice pays only when the value is informative.
- **Put together with B3.** Real value with a uniform prior gives 0.519 (B3). Real prior with no value gives 0.684. Both
  together give 0.755. The gain exists only in combination, and B3 located it in the
  prior's top five.
- **Terminal nodes alone do little.** In the 391 positions where the zero-value tree reached
  a node with no legal moves, search left the top-1 in 67, and approval there is 0.555
  against the top-1's 0.540 (on the 500 it was 0.479 against 0.521, the other way). Those
  positions are harder for everyone (top-1 0.540 against 0.718 elsewhere), so the split is
  descriptive, not a comparison.

**Not checked.**
- **Only one constant.** A constant other than 0 is not equivalent: the sign flips at every
  ply, so it biases selection. Not run. The real value plus noise at several levels was run
  on 2026-12-12, on the first 500 only; see the next section.
- **`terminal_seen` counts simulations that ended at a node with no legal moves**, without
  telling checkmate from stalemate. Not separated.
- One network, 400 simulations. B1 now shows approval still rising past 400, so the size of
  the value head's share at 800 simulations is not measured, though value = 0 would still
  return top-1.
- The run log's "records left" counter was wrong during the extension (it counted the noise
  arms' records as done work, so it showed 4500/2000). Display only; the records are checked
  above.

### Experiment C, graded value noise: run 2026-12-12

**Verdict: the gain survives a lot of random error in the value, and fades only when the
error is comparable to the value's own spread across positions.** Up to s.d. 0.2 nothing
changes; at 0.4 the gain is smaller but still clear of top-1; at 0.8 it is no longer
distinguishable from top-1.

Same script, network, 400 simulations, c_puct 1.5 and 500 positions as C. Arm
`value:gauss:s` replaces each leaf value v with clip(v + N(0, s), -1, 1), drawn fresh at
every evaluation from a generator seeded per position. 96 minutes, 2,500 searches, 0 lines
lost; written to the same `results/value_ablation/positions.jsonl` (new manifest
`manifest-20261212-084202.json`).

**Checks.**
- In the same run, `value:net` still reproduces the stored MCTS move in 500 of 500.
- The reference values on these positions are top-1 0.672 and search 0.766, as in C.
- Approval at 50cp for every gauss arm was recomputed from the raw `engine_scores` in
  `results/pass_at_k/positions.jsonl`, independently of the analysis script: all five match.

| noise s.d. | approved@50 | @25 | @100 | vs real value (only-arm / only-real, p) | vs net top-1 (p) | move is top-1 |
|---|---|---|---|---|---|---|
| 0 (real value) | 0.766 | 0.696 | 0.856 | - | 73/26, p=2.5e-6 | 0.590 |
| 0.05 | 0.776 | 0.700 | 0.864 | 7/2, p=0.18 | 74/22, p=9.4e-8 | 0.590 |
| 0.1 | 0.778 | 0.710 | 0.866 | 11/5, p=0.21 | 71/18, p=1.3e-8 | 0.598 |
| 0.2 | 0.776 | 0.692 | 0.860 | 18/13, p=0.47 | 74/22, p=9.4e-8 | 0.592 |
| 0.4 | 0.752 | 0.678 | 0.832 | 16/23, p=0.34 | 67/27, p=4.5e-5 | 0.592 |
| 0.8 | 0.706 | 0.616 | 0.824 | 24/54, **worse**, p=0.0009 | 53/36, p=0.089 | 0.564 |

**The scale of s.** Measured the same day on the same 500 positions with the frozen network
(inference only; scratch script, not committed): the root value has s.d. 0.481 across
positions. Within a position, the mover's value over the prior's top five replies has a
median s.d. of 0.136, and the best of them leads the second by a median 0.094 (n=493).

- **Noise of s.d. 0.2 is larger than the typical gap between the top candidates, and costs
  nothing.** Search averages it away: each leaf gets an independent draw, and a move's Q is
  the mean over its subtree's visits. The arms at 0.05 to 0.2 sit one point above the real
  value; that is not a difference (p 0.18 to 0.47) and should not be read as noise helping.
- **At 0.8 the gain is gone, not reversed.** It is 3.4 points above top-1 (p=0.089) and
  6.0 below the real value (p=0.0009). Uniform noise (C) went further, below top-1, because
  it carries no information at all.
- **The share of top-1 moves hardly moves** (0.590 to 0.564). Noise does not make search
  leave the top-1 more often; it makes the moves it leaves for worse.

**Not checked.**
- **Only independent, unbiased error.** A value head that is wrong in the same direction on
  every visit to a position (a systematic error) is what a weaker network has, and averaging
  does not remove it. This arm does not measure that. A second, weaker checkpoint would.
- One seed per position for the noise; the run-to-run spread of each arm is not measured.
- The value-scale numbers come from an uncommitted scratch script, measured once.
- 500 positions; the other 1,500 were run on 2026-12-12 for the three main C arms only.

## Supervisor meeting: 16 December 2026

Met Prof. Wu in person with the agenda in `research/27_supervisor_meeting_script.md`: the
paradigm comparison, the flow to "search is what helps", the mechanism results and the demo.
**His verdict, as the user reported it: the work is fine.** Two decisions came out of it:

- **The mechanism paper waits.** Drafting it is deferred.
- **Next: make the experiments and the demo match.** The demo shows the league agents, but
  none of the mechanism results: its search bot runs over the trained MCTS network rather than
  the frozen imitation network the experiments use, and Compare mode does not show the
  network's own ranking. Closing that gap is the current work.

Not recorded: his exact words, and any further suggestions. Only the user's summary above.

### The demo gets the search experiments: 16 December 2026

Five new bots in the web demo, one per experiment arm, listed after the league players under
"The search experiments". Each is MCTS over the frozen network the experiments used,
`il_dedup_phase1.pt`, built by `dashboard/components/experiment_agents.py`, which changes the
network's output exactly as the measurement scripts did (the same swap of `mcts._evaluate`,
undone after each search). `mcts.py` itself is not edited. Nothing was trained and nothing
was added to `results/league/`.

| Bot | Arm | Approved in the experiment (2,000 positions, 400 sims) |
|---|---|---|
| The Scholar | full search | 0.755 |
| The Stubborn One | top-1 prior, all nodes (B3) | 0.691 |
| The Dreamer | value head set to 0 (C) | 0.6845 |
| The Gambler | value head uniform(-1, 1) (C) | 0.6315 |
| The Wanderer | uniform prior, all nodes (B3) | 0.519 |

The card figures were checked against `results/degraded_prior/summary.json` and
`results/value_ablation/summary.json`. The bots have no Elo and the cards say so; the
difficulty pips are a reading aid from the approval rate, not a rating.

**Checked.** At 400 simulations the demo bots reproduce the stored experiment moves in 15 of
16 cases (4 positions, 4 arms). The one difference, game 3 full search, is a position where
the stored run had an exact visit tie, 158 to 158; the stored run was on the GPU and the
demo runs on the CPU. Eight new tests (`tests/test_dashboard/test_experiment_agents.py`)
check that the swap is always undone, also when a search fails. The demo tests pass with the
demo's Python (`C:\Python314`); the venv lacks `plotly`, which `webapp/server.py` imports.

**Not checked.**
- That the tie explains game 3: the CPU run's visit counts were not read.
- Every demo search now holds one lock, so two people using the demo at once wait for each
  other. Fine for a defence; not tested under load.
- The demo uses 48 simulations, not the experiments' 400, so a bot's move can differ from
  the experiment's. The cards quote the 400-simulation figures.
- No portraits yet for the five; the cards show a sigil. *(18 December: the five portraits are in,
  `webapp/assets/portraits/{scholar,stubbornone,wanderer,dreamer,gambler}.png`, converted from the
  user's generated images with the recipe in `PROMPTS.md`: 128 px, BOX resize, 96 colours.)*

**Deferred, to plan: which imitation network the Copyist should use.** The Copyist still
runs `il_agent2_phase1.pt`, whose league Elo (1835) is on its card. The experiment bots run
`il_dedup_phase1.pt`, the network all the mechanism results were measured on. So the
Copyist and the Scholar are not exactly "the same network, with and without search", and the
Copyist's top move can differ from the Scholar's network's (from the start position, both
networks pick H2-E2 first, at p 0.569 and 0.484). To decide: compare the two checkpoints
and their move agreement on the test positions, then either move the Copyist to
`il_dedup_phase1.pt` (and lose its league Elo, or rate it in a separate run) or add a plain
"no search" bot on `il_dedup_phase1.pt` beside it.

### The demo's interface, after the UX audit: 17 December 2026

`research/28_ux_audit.md` listed fifteen problems. Fourteen are fixed in `webapp/index.html`
(and, for Compare, `webapp/server.py`); number 3, the loading screen that only pretends to
load, was left as it is at my own choice.

- **Move marks** explain themselves: hover or tap a mark for its name and meaning, a key
  sits under the board, and the move list and the review use the same icons.
- **Who is ahead** uses one scale everywhere, from win chance: level, a little better,
  winning, decisive. Before, +340 centipawns read "slight advantage" above the board and
  "winning" in the move note.
- **Leaving a game** asks first (menu, the other mode, key 1, Escape); choosing the mode you
  are already in no longer resets the game.
- **Help** (the ? button or key ?) covers playing, the pieces, the scale, the marks, Elo and
  the experiment players. **Sound** can be turned off (M) and stays off.
- **Your own name and picture**, kept in the browser only.
- **Moves** show the piece and say it in words on hover; file letters are capitals.
- **Compare** can ask any players, with two presets (learning methods, search
  experiments). For a search player it shows the network's top three moves, each with its
  probability and Pikafish's score, and marks the one search played. From the start position
  the network gives H2-E2 48%, which agrees with the 0.484 recorded above for
  `il_dedup_phase1.pt`.
- One word, "player", in the interface; names no longer break mid-word; the page no longer
  jumps after a move; the landing footer is readable.
- Nothing changes size when a game starts. The last-move note and the mark key moved out of
  the board column into a "Last move" panel on the right, so the board keeps its pre-game
  size (458 px at 1280 by 800, 618 px at 1440 by 900, before and after). The matchup keeps
  its pre-game layout as well: two tiles side by side, picture on top, then name, nickname,
  five blocks with the Elo and the method; the "took" row and turn label are gone. Measured
  at 1280 by 800, the matchup and moves panels are 364 px and 314 px tall both before and
  after Play.
- The engine review no longer sits under the move list. Added there at the end of a game, it
  took the list's height and left one row to scroll on a short screen. It is now a small
  table in the "Last move" panel beside the mark key (one column per mark, one row per
  player), and the Compare button is one slim line. At 1280 by 800 after a finished game the
  move list is 204 px tall, about eight rows; the advantage graph gives up height for it and
  sits at its 150 px minimum. Not checked on the user's own, shorter screen.

**Checked** in the browser at desktop size and at 375 px: each of the above by hand, no
script errors in the console (the only 404s are the five portraits not yet made), and the
50 demo tests pass.

**Not checked.**
- The page is still 3 px wider than a 375 px screen. The overflow is the board itself
  (`sizeBoard`), not something this change added; not fixed.
- Compare's Pikafish scores for the network's top three are each a fresh engine call, so a
  Compare with five search players takes several seconds; not timed.
- Keyboard-only and screen-reader use were not tested beyond the labels added.

### The demo in Chinese: 18 December 2026

**19 December 2026:** at the user's request, the "The search experiments" heading and note
above the five experiment bots in the opponent picker were removed from the English page
(`webapp/index.html`, `openRoster`), and the matching entry was dropped from `build_zh.py`.
Checked: neither server sends the heading, and the Chinese picker shows 13 cards and no group
heading. Not checked: the English picker by eye (only the HTML served on 8502 was checked).

**19 December 2026, your own tile:** the "You" tile on the matchup card now says it can be
edited: a pixel pencil on the picture, an "Edit name & picture" plate under the name (kept
during a game), a pointer and hover, and a tooltip. The dialog gains six drawn pictures (cat,
farmer, winter coat, artist, dancing auntie, panda hoodie; prompts 15 to 20 in
`webapp/assets/portraits/PROMPTS.md`) and an upload. An upload is cut to its centre square at
128px, stored as a JPEG data URL in localStorage and never sent to the server. A drawn picture
whose PNG is missing removes its own button, so none of the six shows until its file is added.
Both languages. Checked in the browser: upload of a generated test image (crop, save, tile,
about 1 KB stored), the Chinese text, the plate during a game. Not checked: a real photo of
several MB, the localStorage-full message, and the six pictures themselves, which are not
drawn yet. Later the same day the "Kept in this browser only" line was removed from the dialog,
and the six pictures were drawn and installed (`you-cat.png` to `you-panda.png`, 128px, about
8 to 9 KB each, made with the BOX-resize and quantise step in PROMPTS.md). Checked: all six
serve on 8502 and 8503, all seven drawn pictures appear in both pickers, and choosing the cat
puts it on the matchup tile. The picker is now a six-column grid (6 + 5, or 6 + 6 with an
upload) instead of 64px tiles wrapping five to a row; checked in both languages, 55px tiles.
Then, at the user's request, the four plain coloured figures were removed and three drawn
slots added (bird walker, pancake cook, dog; prompts 21 to 23), for ten pictures in a 5 by 2
grid; an upload now sits beside the upload button instead of in the grid. A saved choice of
a removed figure falls back to the default. Checked in English: 5 per row, the upload tile
beside the button, picking a grid picture clears it. The three pictures were then drawn and
installed (`you-birdman.png`, `you-cook.png`, `you-dog.png`), and the default picture changed
from the lion dance to the cat. Checked in both languages with an empty profile: ten pictures
in two rows of five, the cat selected and on the matchup tile. A browser that already saved a
choice keeps it; only a new visitor, or one who never saved, gets the cat. That left the user's
own browser on the lion, so a profile saved before the change (no `v` field) that holds the
lion now moves to the cat once, keeping the name; saves now write `v:2`, so a lion chosen
from here on stays. Checked in both languages with a stored `{name:'Alma',pic:'lion'}`: it
loads as the cat with the name kept, and a lion saved after the change stays a lion.

**19 December 2026, the verdict on your move:** it used to arrive in the same response as the
AI's reply and was replaced by the AI's verdict about 260 ms later, so it could not be read.
Now `human_move(..., reply=False)` returns your move scored on its own and a new `reply`
action plays the AI's move; the page shows your verdict while the AI thinks, and against the
AI the Last move box keeps two entries, your move and the reply. Without `reply:false` the
server behaves as before. Checked: `tests/test_webapp` 37 passed (one new test); in the
Chinese demo against the Seer, your verdict was on screen while the Seer was still thinking
and both entries remained after it moved; the English page still works against a server
running the old code. Not checked: the English demo with its server restarted on the new code.

The two-entry Last move box made the "Who is ahead" chart hang out of the bottom of its panel
on shorter windows: the panel's 150px minimum held the heading plus a chart of at least 110px,
which does not fit. The chart's minimum in the right column is now 72px (its height elsewhere).
Checked at a 700px-tall window with both entries showing: panel 150px, chart 72px, 16px inside
the panel. Not checked by eye at the user's exact window size.

My supervisor asked for the demo with a Chinese interface as well as the English one. It lives
in `webapp_zh/`, kept apart so the English demo is not touched, and runs on its own port:
`python webapp_zh/server.py` serves `http://127.0.0.1:8503` (the English one stays on 8502;
`.claude/launch.json` has an entry for each). Only the words change.

- `webapp_zh/build_zh.py` generates `webapp_zh/index.html` from `webapp/index.html` with a
  table of exact English pieces and their Chinese. Each piece must occur the stated number of
  times or the build stops and names it, so a later edit to the English page cannot silently
  leave English behind. **After any change to `webapp/index.html`, rerun the build.**
- `webapp_zh/server.py` imports `webapp/server.py` and runs it unchanged, swapping in the
  Chinese page, Chinese card text and Chinese error messages. Elo and level are read from the
  English cards at start-up, so the coming league update reaches both versions.
- **Only text changes; the layout is the English page's.** At the user's request (same day)
  no size or spacing is altered: the CSS differs from the English page in four lines, the two
  font stacks (Chinese falls back to ZCOOL QingKe HuangYou and Noto Sans SC from Google Fonts,
  else Microsoft YaHei) and two CSS text strings. The cost is that Chinese in the 8 px pixel
  labels (header buttons, some panel titles) is small.
- **All English goes, not only sentences:** the title is 象棋大师, VS is 对, ELO is 等级分,
  AI is 电脑, and the agent ids, Pikafish (皮卡鱼), minimax, MCTS, alpha-beta and AlphaZero
  are said in Chinese. Moves are written in Chinese notation (炮二平五, 马８进７) instead of the
  letter coordinates (H2-E2), in the move list, the move notes, the engine's suggestion and
  Compare (the server writes Compare's moves the same way). The letters under the board
  become the files 九 to 一.

**Checked in the browser, 18 December:** a scan of every text node and every title,
aria-label, alt and placeholder, taken on the roster, mid-game, in Compare (search
experiments preset), after resigning, and through an AI vs AI game to its review, finds no
Latin letter except the key names M and Esc in the help line and the sound button's tooltip.
The notation was checked against standard openings: 炮八平五, 马八进七, 车九进一, 兵三进一,
相七进五, 仕六进五 for Red and 炮８平５, 马８进７, 车１进１, 卒５进１ for Black, and in play
(炮二平五, 炮２进７, 马二进三, 炮２平４). Two server errors return in Chinese.

**Not checked.** The translation has not been read by a native speaker. The phone layout was
not looked at. The 前/中/后 forms for two or three like pieces on one file are written but
were not seen in a game; five or more soldiers on one file are numbered, not checked. The opponent tooltip still says the ratings come "from separate
experiments", as the English page does; both are out of date since the joint league, and the fix belongs in
the English page first.

### Rating the five experiment bots: script written 18 December 2026, run started 20:17

The five demo bots had no Elo. `scripts/run_league_with_bots.py` puts them in one pool with
the eleven league agents and refits all sixteen together, random = 1500. The 55 league pairs
are **reused** from `results/league/pairs.jsonl` (100 games, same protocol), and only the 65
new pairs are played, at **50 games** each (the user's choice, 18 December, to halve the run).
Results go to `results/league_with_bots/`; nothing is written to `results/league/`. The bots
run at **48 simulations**, the demo's setting, not the experiments' 400.

**Checked.** Before playing anything the script refits the league from its own pairs and stops
if any rating differs from `elo_random1500.csv` by more than 0.1; it differs by 0.08 at most
(rounding). A smoke run (2 games per pair, three league agents, all five bots) wrote every file.
Measured move time at 48 simulations on the GPU: 0.32 to 0.45 s, consistent with `mcts_v2`'s
league timing at 100 simulations.

**Not yet known.** The run time is estimated at 25 to 30 hours, not measured. Once it finishes,
the eleven league ratings will shift a little (they are refitted with the new games); the demo
cards will then take all sixteen ratings from the new table, while the paper, the handbook and
the project document keep the original eleven-agent league. The two tables must not be quoted
against each other.

**Finished 19 December 2026, 20:07.** 65 of 65 pairs, 3,250 new games, all with six random
opening plies. `elo_random1500.csv` (sixteen agents, random = 1500):

| Agent | Elo ± 95% CI | Agent | Elo ± 95% CI |
|---|---|---|---|
| pikafish_d8 | 2498.2 ± 74.9 | mcts_v2 | 1826.2 ± 19.4 |
| search_value_zero (Dreamer) | 1954.8 ± 27.0 | minimax_d2 | 1797.0 ± 19.3 |
| minimax_d3 | 1945.4 ± 20.9 | distill_big | 1743.0 ± 19.3 |
| search_value_noise (Gambler) | 1889.5 ± 25.6 | distill_small | 1726.3 ± 19.4 |
| search_full (Scholar) | 1886.6 ± 25.6 | minimax_d1 | 1660.8 ± 20.2 |
| search_top1 (Stubborn One) | 1862.2 ± 25.3 | search_uniform (Wanderer) | 1640.8 ± 26.8 |
| il_human | 1830.7 ± 19.4 | il_then_ppo | 1602.9 ± 21.4 |
| | | ppo_scratch | 1601.1 ± 21.4 |

**Checked.** Every agent's score and game count in the CSV recomputed from the raw pairs of
both files: 16 of 16 match. The head-to-head matrix satisfies s(a,b) + s(b,a) = 1 exactly.
The eleven league agents moved by at most 15.2 points (minimax_d2) against
`results/league/elo_random1500.csv`, every shift inside its interval. The one all-draw pair,
`il_then_ppo` against `search_uniform` (50 of 50 drawn), was replayed for four games with the
same seeds: every game ended in a threefold repetition, both agents shuttling one piece back
and forth. That is the agents' behaviour, not a scoring bug. The replay's lengths (30 to 47
plies) did not match the run's average of 60.9, so these games are not exactly reproducible
from the seed; not investigated.

**Why the Dreamer outrates the Scholar (diagnosed 19 December 2026).** The gap is draws,
not losses. Head to head the Scholar is slightly ahead (5 wins, 43 draws, 2 losses over 50).
Across the fourteen opponents both met, the Scholar won 240, drew 392 and lost 68; the Dreamer
won 368, drew 257 and lost 75. Against Random alone the Scholar drew 16 of 50 and the Dreamer 3.

Replaying 20 games of each against Random (seeded scratch replays, not the league's seeds): the
Scholar drew 9, every one by threefold repetition while far ahead on material (for example 48
against 16 in rough piece values); the Dreamer drew 3 and won the rest in a median of about 44
plies. The Scholar had a mate in one available 96 times and played it 11 times; the Dreamer had
one 25 times and played it 17 times. In those games the network's value at the Scholar's root
averaged +1.00 over its last ten moves.

The mechanism, from `src/agents/mcts.py` and consistent with those counts: a mating move's child
has no legal moves and is scored -1 for the side to move, so the mover sees +1. Once the value
head is saturated at about +1, every other child is also worth about +1 to the mover, so the
mate earns no extra credit and visits follow the prior; the search also has no notion of
repetition, so shuffling in a won position looks as good as winning. With the value set to 0,
ordinary moves are worth 0 and a mate inside the tree stands out at +1, so the Dreamer takes it.
Experiment C could not see this: it scored single moves in positions from human games, where
won-but-unconverted positions are rare, and against approval at 50 centipawns rather than results.

**Measured** the draws, missed mates and root values above. **Inferred, not measured**: that the
mating child's Q ties with its siblings at the root (read from the code, not logged). **The Seer (`mcts_v2`, same `mcts.py`), checked the same way at the league's 100 simulations,
20 scratch replays per opponent.** Against Random it won 18 and drew 2 (both by repetition), but
played a mate in one on only 18 of 91 occasions, with its network's root value mostly above +0.85;
it wins slowly (most games 70 to 117 plies, one 193) because Random eventually blunders. So the
missed-mate failure is present. Against the Courier (`minimax_d1`) it won 7, drew 11 and lost 2,
every draw by repetition, but a mate in one was available in only 2 of those 11 draws; in the
rest its root value averaged between -0.62 and +0.88, so those are positions it had not yet won,
not won positions it failed to finish. Most of the Seer's draws against stronger agents are
therefore **not** explained by this mechanism. **Follow-up the same day: the two open checks.** Scratch replays again, seeded, not the
league's games; material is a rough count (advisor and elephant 2, horse 4, cannon 4.5, chariot
9, soldier 1) and "ahead" or "behind" means a difference of at least 8 at the end.

| Seer setting, opponent | Games | Seer W/D/L | Draws: Seer ahead / level / behind | Mate in one taken |
|---|---|---|---|---|
| 48 sims, Random | 20 | 16 / 4 / 0 | 4 / 0 / 0 | 16 of 198 |
| 48 sims, minimax_d1 | 20 | 9 / 11 / 0 | 1 / 5 / 5 | 9 of 16 |
| 100 sims, minimax_d2 | 12 | 0 / 12 / 0 | 0 / 4 / 8 | none available |
| 100 sims, il_human | 12 | 2 / 9 / 1 | 1 / 4 / 4 | 2 of 5 |
| 100 sims, distill_big | 12 | 2 / 8 / 2 | 2 / 5 / 1 | 2 of 5 |

Every draw was by threefold repetition. **At the demo's 48 simulations the missed-mate failure is
worse than at 100**: against Random the Seer took 8% of its mates in one (16 of 198), against 20%
(18 of 91) at 100, and drew 4 won games rather than 2. **Against the league agents it explains
almost none of the draws**: of 40 draws, the Seer was clearly ahead in 4, and a mate in one was
on the board in only 1 of those. The rest end level or with the Seer behind, so in many it is the
opponent that failed to convert (against minimax_d2 the Seer was behind in 8 of 12). Two further
observations, not followed up: the Seer's network often reads clearly winning while behind on this
material count (for example +0.77 at 32.5 against 48), so its value head may be optimistic; and
minimax and the imitation agents also repeat rather than convert, so the high draw rates are
largely a property of this pool, in which no non-engine agent reliably finishes a game.

**The Seer's value head, checked 19 December 2026.** Network value v in [-1, 1] read as an
expected score (v + 1) / 2, against Pikafish turned into one with a logistic, 1 / (1 + 10^(-cp/400)).

*On the 2,000 human-game test positions* (`results/pass_at_k/positions.jsonl`, stored Pikafish
scores): the Seer is **not** optimistic on average (bias -0.02) but is weakly informative and
overconfident both ways. Correlation with Pikafish 0.22, against 0.78 for `il_dedup_phase1`
(the Scholar's and Dreamer's network); sign agreement where |cp| >= 100 is 64% against 92%; in
roughly level positions (|cp| < 100, n = 1,246) it reads |v| > 0.5 in 38% against 13%. Where
Pikafish has the side to move more than 600 cp ahead (n = 35) the Seer averages only +0.36.

*In its own games* (100 simulations, 18 scratch games: 6 each against minimax_d2, il_human and
Random, Pikafish depth 10 on every third Seer move, n = 180): **here it is optimistic**, bias
+0.19. In the 51 positions Pikafish scores at -300 cp or worse for the Seer, its mean value is
+0.44 and 55% read above +0.5; these come from 10 different games, so it is not one game's
artefact. Against minimax_d2 the 16 such positions average +0.71. In the games it drew, the
median Pikafish score was -182 cp while its mean value was +0.58. So its optimism is specific
to the positions its own play produces, which fits a value head trained on its own self-play
outcomes, although that cause is **inferred, not tested**. Consequence, also inferred: in
positions it is actually losing, its search believes it is winning and does not defend, and in
won positions a near-saturated value hides mates as described above.

**Small samples.** 180 positions from 18 games; the binned rows outside the two extremes hold
4 to 17 positions each and should not be read on their own. Nothing was changed: fixing it (a bonus for
shorter wins, or repetition in the tree) would change agents the league has already rated.

**Applied.** The thirteen demo cards (`webapp/server.py`) now carry these ratings, rounded,
with levels from the same bands (the Stubborn One, the Dreamer and the Gambler rose to 4, the
Wanderer to 2); the Android extra cards for distill_big and ppo_scratch take this table too.
`tests/test_webapp` now checks every card's Elo and level against the CSV (72 passed). The
help text's example ratings were updated in both languages and the Chinese page rebuilt. The
user manual's cast table reads its ratings from the CSV.

**Applied, 20 December 2026.** The handbook's demo passages took the same ratings:
`research/25_project_handbook.md` and `research/26_project_handbook_ieee.md` now give "~1826"
and "2498+" and the five bots' Elo, which they had said was missing; the IEEE version also says
in one sentence why the Dreamer outrates the Scholar, and its PDF was rebuilt (still 11 pages;
Table VIII now breaks across two columns). The Android app's hard-coded roster
(`XiangqiMasterAndroid`, `agents/Bots.java`) took every card's Elo and level from
`webapp/server.py`; all other card text already matched. The handbook's result tables and those
of the CoG paper and the project document were **not** changed: they report the 11-agent league
(100 games a pair), a different protocol. **Not checked**: the Android app on the emulator; the
running demo server on port 8502 still serves the old ratings until it is restarted.

### Course project document, first submission: 17 December 2026

The course asked for a first project document (background, objectives, main content,
technologies, problems and solutions with design and code, summary, references). It is
`research/29_project_document.pdf`, 28 A4 pages in a magazine layout, built from
`research/29_project_document.md` by `scripts/build_project_doc.py`. Edit the Markdown and
rebuild; the PDF is generated. This is a fourth build pipeline, outside the three the
thesis-documents skill lists, because the brief was a designed report rather than an IEEE
paper.

Its figures are new: `scripts/make_project_doc_figures.py` draws twelve charts into
`research/figures/project_doc/` from the result files, with assertions on the numbers
(the head-to-head matrix must satisfy s(a,b) + s(b,a) = 1; the dedup funnel must add up).
`scripts/shoot_demo_screens.py` takes the eight demo screenshots with Playwright, starting
its own server on port 8507.

**Checked against their source files** while writing: the parameter count (1,149,349, from
an instantiated network), the league table and its score column (`elo_random1500.csv`), the
league's 55 pairs, 5,500 games, 45 h 46 min and six random opening plies, the dedup
manifest, the clean-split accuracy table, pass@k and the random baseline, the negative
control (including minimax's 0.528 approval), where search helps, the ablation arms, the
saturation curve and the value-noise test, the review depth of 10 (`webapp/server.py`) and
Python 3.12.0 in the venv. The built PDF was searched for em and en dashes (none), for
unresolved figure or table references (none) and read page by page as rendered images.

**Taken from the handbook without rechecking against a primary source:** the training
details (30 epochs, about 17 minutes each; PPO's steps, stated as 500,000 and corrected to
250,000 on 23 December, see *Known problems*; MCTS v1 1703 to 1582; 1 to 26 October), D2's 815,000 positions, the 500-game legality sample, minimax d3's 19
hours, the hardware list, B1's +1.2 [+0.2, +2.2] and the 15 of 16 experiment-bot
reproductions.

**Not checked.** The web addresses in the references were not reopened. The textbooks and
the forums section are standard sources the project draws on, not a record of what was read;
the user should keep only those they consulted. The PDF has not been opened in Adobe Reader
or printed.

### Software user manual for the demo: 19 December 2026

The course's Software User Manual template (`Software_User_Manual_EN.docx`, kept in the
user's Downloads, not in the repository) is filled in for the demo as
`research/30_user_manual.docx`: A4, Times New Roman, the template's nine sections in its
order, at most 30 pages. Every screen is shown in both editions from the same moment of
one scripted session. The `.docx` is **generated** by `scripts/build_user_manual_docx.js`
from screenshots that `scripts/shoot_manual_screens.py` takes with Playwright, on its own
servers at ports 8511 (English) and 8512 (Chinese); edit the script and rebuild. Template
sections that do not apply (accounts, database initialisation) say so in place rather than
being dropped. The template's last appendix, notes on using the template, is left out.

**Elo is left open.** Every rating in the manual's cast table reads "to follow", except the
Nephew's 1500, which is fixed by construction. When `results/league_with_bots/` finishes and
has been checked, put the figures into `ELO` in the build script and rebuild. The
screenshots still show the cards' earlier ratings from the eleven-agent league, and say so.

**Checked** while writing, against the code or the machine rather than memory: the
thirteen agents and the checkpoint and engine paths (`dashboard/components/agents_ui.py`),
the cast's names in both languages (`_CHARACTERS`, `_ZH`), the six verdict sentences, the
compare presets, what Take back undoes (`undo_move`), every keyboard shortcut (the keydown
handler), the 20-character name limit, both browser storage keys, the server binding to
127.0.0.1, and the versions in the software table (Python 3.14.0 with PyTorch 2.14.0 CPU,
the venv's 3.12.0 with 2.14.1+cu126, NumPy 2.4.1, Pikafish 2026-09-06 from its own `uci`
reply, Playwright 1.55.0, Node 24.11.0, docx 9.7.1). One claim was corrected before it got
in: the draft said the Seer and the Copyist share a network, which is the bug AGENTS.md
lists third; the Seer's network is started from the Copyist's and trained further, and the
five experiment bots use a third checkpoint, `il_dedup_phase1.pt`. The built document: 27
A4 pages from Word's own layout, the contents updated by Word, a PDF exported through Word
(this time it did not hang) and read page by page as images, no em or en dash in its text,
every figure and table cited in the prose, no folder entries in the archive.

**Revised the same day at the user's request:** a thesis-style subtitle; the date set to 19
December 2026; the configuration table (Table 5) now lists all thirteen opponents, the four
classical ones as built into `src/agents/`; and Appendix D now holds 28 references from the
literature rather than the project's own files. Ten of those (the literature review's) were
verified against publisher and arXiv records; the other eighteen are copied from the project
document's list, whose sources were not reopened, and the appendix says so. Rebuilt: 29 A4
pages from Word's layout, contents updated, no dashes, no folder entries.

**Revised 23 December 2026 (version 1.1)**, after the demo's roster became one list ordered by
Elo. All 24 screenshots were retaken, and the cast table now follows the picker's order. (The
ratings have come from the league CSV since 19 December, so the "Elo is left open" paragraph
above and the last sentence of "Not checked" below no longer hold.) Errors corrected in the
text: the web tests are 72, not 37; the English server also reads `HOST`, which the manual had
denied, while the Chinese server does not; the picker card carries a story, not a nickname and
a method; the start button carries the opponent's name. One more was found from the
screenshots: the manual said a pairing always replays the same game, but the Old Man against
the Copyist gave a different game in every run compared, so the text now excepts Pikafish and
says that Figures 8 and 9 show different games in the two editions. Rebuilt: 29 A4 pages from
Word's layout, contents updated, no dashes, no folder entries, `tests/test_webapp` 72 passed.
**Not checked:** opening the page from a phone through `HOST`; the hardware table and the
references were not reopened.

**Found while writing, not fixed:** keys 1 and 2 run opposite to the tabs (1 is AI vs AI,
2 is You vs AI, while the tabs show You vs AI first). The manual says so.

**Not checked.** The hardware table describes the one laptop; no minimum was measured. The
page without internet (Google Fonts unreachable) was not looked at. Phones, tablets and
browsers other than Chromium were not tried. `git clone` followed by copying the
checkpoints was not rehearsed on a clean machine. The screenshots' ratings are the old ones,
as the manual states.

## Not started

- **The mechanism experiments in `research/23_mechanism_paper_BRIEF.md` are all run**
  (pass@k, F, D, B3, B1, C; E resolved), each on the positions and settings recorded above.
  What is not started is what each section lists under "Not checked". The brief's section 6
  is decided: none of it goes into the CoG paper (see Open decisions).
- **Pikafish's assigned rating: searched for, and there is no defensible number.** Checked
  2026-12-06. Published figures for Pikafish are 3954 (one arXiv paper, pool not stated), about
  3500 (a forum recollection), 2334 +/- 84 (Mistboard, anchored on random legal moves = 1500)
  and about 2800 (xiangqi.ca, the top of a scale they set themselves). Those are four different
  origins, not a disagreement about strength, and **every one of them is for Pikafish at full
  strength, not at depth 8 on this laptop.** On the human scale the Chinese and Asian
  federations use, 2800 was first crossed in May 2023 and not held; the top peaks are 2773,
  2755 and 2675.

  **2600 is almost certainly too high, and the table says so itself.** If the engine at depth 8
  is 2600, then depth-three alpha-beta with a hand-written evaluation is 2053, around a strong
  national master, and a player choosing uniformly at random among legal moves is 1615, around a
  decent club player. Both are impossible. An anchor whose floor is absurd is the wrong anchor,
  and no measurement is needed to see it.

  **Anchored on the random player at 1500 — applied 2026-12-06.** It is a defined, reproducible
  reference that needs no guess about anyone's absolute strength, and it is stated as a
  convention rather than claimed as a fact. The shift is -115.2 and changes no difference:
  `pikafish_d8` 2484.8, `minimax_d3` 1937.6, `il_human` 1835.3, `mcts_v2` 1828.7, `minimax_d2`
  1781.8, `distill_big` 1754.1, `distill_small` 1738.1, `minimax_d1` 1665.9, both PPO variants
  1603.2, `random` 1500.0. No game needs replaying; anchoring only translates the scale.
  Applied by `scripts/anchor_league_elo.py` to `results/league/elo_random1500.csv`; the two
  figures (`p13_elo_joint.png`, `p23_levers.png`) and Sections I, IV and VII of the paper now
  read from it. `elo.csv` is left as the runner wrote it. The paper keeps one sentence saying
  the earlier run assigned 2600 and why that was dropped, rather than deleting the history.
  Rebuilt `cog.pdf`: 8 pages, verified with pdfplumber on the PDF, not from the log. The
  rewritten paragraph first took it to 9 pages (150pt over), and was cut from 201 words to
  130 to pay for itself; page 8 now ends at y=718.7 of the 719-pt block, so there is no slack
  left at all. 2053, 1944, 1869 and 1718 each now count zero in the rendered text; 2600
  appears once, in the sentence that explains it.

  **One caveat on that, against my own first reading.** Mistboard uses the same convention and
  reports Pikafish at 2334, which looks like corroboration of the 2484.8 above. It is weaker
  than it looks: a fitted Elo scale depends on the whole field, not only on where the origin is
  pinned, so two leagues with different opponents and different draw rates are still not
  comparable. Taken at face value it would also say this project's depth-8 engine is 150 Elo
  *stronger* than Mistboard's full-strength Pikafish, which the depth ladder below rules out.

- **How far depth 8 is from full search, measured.** `scripts/measure_depth_ladder.py`, 40 games
  per pair, six random opening plies, both engines built fresh for each match:

  | Match | Score for d8 | W/D/L | Elo difference |
  |---|---|---|---|
  | d8 vs d4 | 0.812 | 26/13/1 | **+255 +/- 138** |
  | d8 vs d10 | 0.325 | 0/26/14 | **-127 +/- 115** |
  | d8 vs d12 | 0.250 | 1/18/21 | **-191 +/- 124** |
  | d8 vs d16 | 0.150 | 0/12/28 | **-301 +/- 151** |

  Monotone in depth, and still falling at 16, at roughly 55 to 65 Elo per two plies across this
  range. So depth 8 is at least 300 Elo below depth 16 and far further below a full-strength
  engine at a tournament time control, which is what every published figure describes. That is
  the use of this table: it is the measured amount by which any external rating for the engine
  would have to be carried *down* before it could be attached to this pool. Extrapolating past
  depth 16 is not measurement and is not done here.

  The intervals are wide because 40 games is a small match; the deepest pair alone took 31
  minutes. The signs and the ordering are what this supports, not the exact figures.

## Known problems in the existing results

**The PPO training budget was overstated (found and corrected 23 December 2026).** The CoG
paper, the handbook and the project document said the PPO agents trained for 500,000 steps.
The two in the league, `ppo_agent1_selfplay.zip` and `ppo_agent2_selfplay.zip`, trained for
**251,904** (read from the saved models and from their logs: 2.40 and 2.47 hours), and as
separate runs, not as continuations. The 501,760-step runs are `ppo_agent1.zip` and
`ppo_agent2.zip`, trained against random; they were never in the joint league. The handbook
also said the league's PPO agents "rarely lose" to random. They do lose: 16 wins, 69 draws and
15 losses from scratch, 19, 71 and 10 from imitation (`results/league/pairs.jsonl`). It also
listed minimax as a training opponent; no checkpoint or log of such a run was found.
**Corrected** in `research/21_cog_paper.md`, `research/paper/cog.tex`,
`research/25_project_handbook.md`, `research/26_project_handbook_ieee.md` and
`research/29_project_document.md`, with the PDFs of the last two rebuilt. No rating changed.
**Not done:** `research/paper/cog.pdf` needs `build.ps1 -Name cog` and a page count (limit 8),
and `research/21_cog_paper.pdf` was already older than its source. The earlier documents
(`08`, `09`, `11`, `13` and `20`) are left as they were written.

- **The six published Elo tables are not comparable.** Each round-robin was re-centred on 1500,
  so `Minimax_d2` reads 1523.6 / 1460.3 / 1584.5 / 1473.7 across four pools. The joint league
  exists to fix this.
- **The old head-to-head CSVs were repaired, not re-measured.** They mixed win rate and score;
  the values were recovered by solving against the Elo table's score column and verified by
  refitting to within 0.05 Elo. See `results/STALE-HEAD-TO-HEAD.md`.
- **H1 is not supported.** The proposal hypothesised MCTS highest; its CI overlaps IL's. The
  repaired matrix agrees: MCTS scores 0.50 against IL.
- **Figure captions in the proposal are stale.** `fig:elo`'s caption still says the MCTS agent
  "dominates its column".
- **The MCTS simulation ablation is noise.** Non-monotonic over 20 games per setting.

- **`--only` corrupts a results directory, and the defect is still unfixed.** Recorded here
  because the note that used to hold it (`results/league/STALE-README.md`) was deleted once the
  tables it warned about were rewritten correctly. `_write_manifest` in
  `experiments/joint_round_robin.py` writes `manifest.json`, `elo.csv` and `head_to_head.csv`
  unconditionally on its way out, for whatever pool the run held. A run restricted with
  `--only ppo_scratch,random` on 2026-12-03 therefore narrowed `manifest.json`'s `agent_order`
  from 11 agents to 2, wrote an unanchored Elo table (`pikafish_d8` at 3263.7 where the protocol
  pins it at 2600), left `paradigm` blank for 9 of 11 agents, and made `joint_progress.py`
  report one missing pair when three were missing. `pairs.jsonl` was untouched throughout and is
  the durable record; the finished full-pool run rewrote both tables correctly.

  The same unconditional write happens on an ordinary `--resume`: the 2026-12-05 resume rewrote
  `manifest.json` with a new `written_at` and `git_commit`. There it is harmless, because the
  pool is identical, and it was checked field by field after the fact. The fix is for
  `_write_manifest` to compare the existing `agent_order` with the current pool and keep the
  wider one or stop, the way the protocol check already does. **Until then, do not use `--only`
  in a directory that holds results.** It has caused damage twice.

- **`joint_progress.py`'s remaining-time estimate is unreliable and should not be quoted.** Its
  additive fit of `seconds ≈ c_a + c_b` yields physically impossible negative per-agent costs
  for five of the eleven agents. Over the last day of the run its "finishing around" moved from
  Sat 02:07 to Sat 17:22 while the same pair played, which shows it responding to elapsed time
  rather than to remaining work. Everything else the script reports — pair counts, liveness,
  per-pair results — is read straight from `pairs.jsonl` and is sound.

- **A long background run has now exited with code 4, no traceback, twice.** First the
  ply-check run on 2026-12-06, which died after the two PPO pairs printed and whose
  `per_game.json` for `il_then_ppo` was therefore never written; then the pass@k run on
  2026-12-10, which stopped at 1,540 of 2,000 positions after 10,515s. Neither left a
  traceback, an exception or a non-empty stderr, and in both cases the same command
  afterwards ran further. **The cause is not known and is not guessed at here.** Both runs
  were resumable and lost nothing permanent, which is the only reason this is an annoyance
  rather than a disaster -- `AGENTS.md` is right that everything long must checkpoint.
  Candidates not yet tested: the laptop's thermal shutdown (it has killed two runs before),
  the engine subprocess dying and taking the parent with it, and the host killing the
  background job. Worth instrumenting before the next long run, not worth theorising about.

- **The runner prints nothing while a pair is in progress.** Output appears only when a pair
  finishes, which is why two mid-run deaths could not be diagnosed: `run.log` held only the
  startup lines. Per-game output would make the next failure readable.

- **The documented way to run the league does not work.** `python scripts/run_joint_round_robin.py`
  fails with `ModuleNotFoundError: No module named 'experiments'`, because running it as a script
  puts `scripts/` on the path rather than the repository root. `PYTHONPATH` must be set to the
  repository root first. This cost one pair of about two hours' play before it was noticed.

## Open decisions

1. ~~Does the pass@k analysis go **in the CoG paper**, or stay a separate NeurIPS-style
   paper?~~ **Decided 2026-12-13 by the user: it stays whole for the mechanism paper.** The
   CoG paper (8 of 8 pages) is not changed for it; none of the pass@k, F, D, B3, B1 or C
   results go into `research/21_cog_paper.md`.
2. ~~Resume the round-robin without `minimax_d3`?~~ **Decided: it stays in.** Dropping it
   would have saved roughly 30 hours, but the whole point of the joint league is one comparable
   pool, and a pool missing a row is not that.
3. ~~What rating is Pikafish assigned, at what depth and on what hardware?~~ **Decided
   2026-12-06: nothing is assigned to Pikafish.** There is no defensible absolute value for
   depth 8 (see the anchor entry above), so the scale is anchored on the random player at
   1500 as a stated convention and Pikafish's rating is estimated like everyone else's.
