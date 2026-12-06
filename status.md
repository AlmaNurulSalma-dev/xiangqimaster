# Where this project stands

**Last updated:** 30 November 2026 · **Defence:** end of May 2027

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

From `results/league/elo.csv`, anchored on `pikafish_d8` = 2600 on the absolute scale. This is
the only table in the project that may be read down the column; the six older ones are each
separately centred and must not be quoted against each other.

| Agent | Paradigm | Elo | ±95% | Score |
|---|---|---|---|---|
| `pikafish_d8` | engine anchor | 2600.0 | 87.2 | 0.985 |
| `minimax_d3` | classical search | 2052.8 | 23.6 | 0.705 |
| `il_human` | imitation | 1950.5 | 21.9 | 0.590 |
| `mcts_v2` | selfplay RL + search | 1943.9 | 21.8 | 0.582 |
| `minimax_d2` | classical search | 1897.0 | 21.6 | 0.523 |
| `distill_big` | engine distillation | 1869.3 | 21.5 | 0.488 |
| `distill_small` | engine distillation | 1853.3 | 21.6 | 0.468 |
| `minimax_d1` | classical search | 1781.1 | 22.2 | 0.375 |
| `il_then_ppo` | imitation → RL | 1718.4 | 23.5 | 0.298 |
| `ppo_scratch` | selfplay RL | 1718.4 | 23.5 | 0.298 |
| `random` | floor | 1615.2 | 27.6 | 0.188 |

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

- **`il_human` does not replay deterministically, and this was found by accident.** The control
  above was meant only as a contrast, but it **failed** the reproduction check that both PPO
  pairs passed: stored 0.845 with 70W/29D/1L and `avg_plies` 75.75, replayed 0.835 with
  67W/33D/0L and 68.84, from the same seed 27000 through the same `play_match`. The cap
  conclusion above survives it — no game came near 300 either way — but it means `il_human`'s
  league row cannot be re-derived from the seed, unlike `ppo_scratch`'s and `il_then_ppo`'s. The
  suspects are non-determinism in the `NeuralAgent` move choice or in torch on CPU. Unchecked.
  **Nothing about `il_human` should be described as reproducible from the stored seed until it
  is.**

  One run of the check also exited with code 4 and no traceback, after the two PPO pairs had
  printed, and the same command then succeeded. The cause is not known and should not be
  guessed at.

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

## Not started

- **The pass@k analysis above.** Needs no training; everything it uses is on disk.
- **Pikafish's assigned rating.** Currently a placeholder of 2600 at depth 8. The whole absolute
  scale hangs on this number and the hardware it was measured on. It can be changed after the
  fact: `--anchor-rating <n> --resume` refits from stored results without replaying a game.

## Known problems in the existing results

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

- **The runner prints nothing while a pair is in progress.** Output appears only when a pair
  finishes, which is why two mid-run deaths could not be diagnosed: `run.log` held only the
  startup lines. Per-game output would make the next failure readable.

- **The documented way to run the league does not work.** `python scripts/run_joint_round_robin.py`
  fails with `ModuleNotFoundError: No module named 'experiments'`, because running it as a script
  puts `scripts/` on the path rather than the repository root. `PYTHONPATH` must be set to the
  repository root first. This cost one pair of about two hours' play before it was noticed.

## Open decisions

1. Does the pass@k analysis go **in the CoG paper**, or stay a separate NeurIPS-style paper?
   They are different papers and the answer changes what gets written next.
2. ~~Resume the round-robin without `minimax_d3`?~~ **Decided: it stays in.** Dropping it
   would have saved roughly 30 hours, but the whole point of the joint league is one comparable
   pool, and a pool missing a row is not that.
3. What rating is Pikafish assigned, at what depth and on what hardware?
