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
| **Datasets** | D1 141,356 human games (11.6M positions, committed manifest); D2 5,000 engine games; D3 MCTS replay buffer |
| **CoG paper** | `research/paper/cog.pdf` — 8 pages, real IEEEtran, anonymous, builds clean |
| **Tsinghua study guide** | `research/papers/tsinghua-passk-study-guide.md` |

### Test suite

293 tests are collected. The last **full** suite run was green at 263 tests, before the
opening-randomisation and round-robin tests were added; since then only the affected
subsets have been run to completion (`tests/test_evaluation` and `tests/test_experiments`,
60 passing). Run the whole suite before the next milestone rather than assuming it.

## In flight

**Joint round-robin** — `results/league`, **30 of 55 pairs**, running. 3,000 of 5,500 games
played, 20h 31m of play recorded, 2,464s per pair on average. It was interrupted twice and
resumed both times; resuming skips the finished pairs, and the runner refuses to resume if the
protocol does not match what the manifest stored (100 games per pair, 6 random opening plies,
seed 0, anchor `pikafish_d8` = 2600).

The scope question below was decided by running it: `minimax_d3` is **in**. Its three finished
pairs cost 3h 07m, 3h 13m and 4h 43m, which is the bulk of the time, but the pool is only
comparable if it is complete.

Remaining: 25 pairs, roughly **37 hours**. Nine of those are against `minimax_d3` or
`pikafish_d8` and account for most of it; the rest finish in minutes each.

There is no checkpoint *inside* a pair — a pair is written to `pairs.jsonl` only after all 100
of its games finish. Stopping mid-pair loses that pair entirely, so it is worth waiting for the
current one to be recorded before shutting the machine down.

### Two results to check when it finishes

Neither is a known bug. Both are the shape AGENTS.md says to chase, and neither has been looked
at yet, so neither should be quoted until it has.

- **`il_human` vs `minimax_d2` drew 76 of 100** (8W/76D/16L). `avg_plies` is not round, so the
  games are distinct (73.11); the likely explanation is two positional agents locking each
  other up.
- **`il_then_ppo` won 2 games in 600**, across all six of its finished pairs: 1, 0, 0, 0, 0, 1,
  while drawing 56, 52, 38, 45, 70 and 84 of them. An agent that essentially never wins but
  draws constantly is exactly the shape of the head-to-head bug recorded in AGENTS.md, where
  the data was wrong rather than the agent weak. Here it may well be honest — `il_then_ppo` has
  been near the bottom from the start — but two wins in six hundred games is too clean to pass
  without checking.

Draw rate across the league so far: **49.9%** of 3,000 games. That matters for what can be
claimed: draws carry less information than decisive games, so the confidence intervals will be
wider than a count of 5,500 games suggests.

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

## Open decisions

1. Does the pass@k analysis go **in the CoG paper**, or stay a separate NeurIPS-style paper?
   They are different papers and the answer changes what gets written next.
2. ~~Resume the round-robin without `minimax_d3`?~~ **Decided: it stays in.** Dropping it
   would have saved roughly 30 hours, but the whole point of the joint league is one comparable
   pool, and a pool missing a row is not that.
3. What rating is Pikafish assigned, at what depth and on what hardware?
