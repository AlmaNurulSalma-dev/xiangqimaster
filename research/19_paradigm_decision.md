# Decision: the final paradigm set for the CoG paper

**Date:** 2026-11-19 · **Decides open question 1 of** `research/18_paper_rewrite_plan.md`
**Evidence base:** `results/exp1`, `results/exp1_agent3_v2`, `results/exp_bignet`,
`results/exp_distill`, `results/exp5_mcts_v2`, `docs/13-WORKLOG.md`

---

## 1. The decision

**Six learning paradigms on one axis, plus a floor and an anchor.** PPO stays in as a
headline paradigm; engine distillation is promoted from ablation lever to paradigm.

| # | Paradigm | Learning signal | Agent on disk | Role in the paper |
|---|---|---|---|---|
| 0 | Random | none | `RandomAgent` | floor |
| 1 | Classical search | hand-crafted evaluation + depth | `Minimax_d1/d2/d3` | the non-learning control; depth is its own lever |
| 2 | Imitation | 113k human games | `il_agent2_phase1.pt` | the human-data ceiling |
| 3 | Self-play RL, no search | own experience | `ppo_agent1*.zip` | isolates "experience without search" |
| 4 | Imitation → self-play RL | human then own experience | `ppo_agent2*.zip` | **RQ2** |
| 5 | Self-play RL + search | own experience + MCTS | `mcts_agent3_v2.best.pt` | the AlphaZero cell |
| 6 | Engine distillation | Pikafish labels | `distill_pikafish.pt`, `distill_big.pt` | the cell no published work occupies |
| 7 | Pikafish | — | engine | upper anchor, absolute Elo |

### Why PPO stays (the decisive reason)

From `results/exp1/exp1_elo.csv`, one pool, 7 agents:

```
IL_only      1688.9 ± 47.2
ILPPO_rand   1525.7 ± 39.5
PPO_s_self   1481.4 ± 39.4
PPO_s_rand   1453.8 ± 39.7
ILPPO_self   1444.2 ± 39.9
Random       1382.4 ± 42.1
```

Imitation alone rates **1688.9**. Fine-tuning that same network with self-play PPO rates
**1444.2** — a drop of about **245 Elo**, with non-overlapping confidence intervals. Self-play
reinforcement learning did not merely fail to help; it **destroyed** a working policy.

That is the most interesting single number in your whole lab notebook, and it is a *direct
empirical answer to RQ2*. Deleting PPO to get a tidy four-paradigm story would throw away the
paper's best negative result. Negative results that are cleanly measured and honestly reported
are well received at CoG; a four-row ranking table is not.

So the framing flips: PPO is not a weak agent that embarrasses the comparison. **PPO is the
evidence that, at single-GPU scale, the human-data signal is worth more than the self-play
signal** — and that reinforcement learning on top of imitation is actively harmful without the
compute to escape the degradation. That claim is specific, surprising, and yours.

### Why distillation is promoted

It has two trained checkpoints and its own round-robin (`results/exp_bignet`,
`results/exp_distill`), so it costs nothing to include. More importantly, it is the one cell on
the signal-source axis that **no published Xiangqi work occupies** — JiangJun, Yilmaz et al.
and Xiangqi-R1 are all in rows 2, 5 or elsewhere. An unoccupied cell is a contribution; an
ablation lever is a footnote.

### Why Minimax stays one paradigm with three depths

d1/d2/d3 are not three paradigms — they are one paradigm with its compute lever varied, which
is exactly how you should present search simulations for MCTS too. This keeps the axis honest:
**one row per signal source, depth/simulations as a within-row lever.**

### Consequences for the research questions

- **RQ1 (ranking)** survives unchanged, but the answer is no longer "MCTS wins" — see §3.
- **RQ2** is now a *headline* result, not a secondary one. Reword it from the neutral "does
  imitation pretraining improve the subsequent PPO?" to the directional finding you actually
  have: **"self-play fine-tuning degrades an imitation policy by ~245 Elo at this scale."**
- **RQ3 (binding constraint)** needs rewriting — see §3.

---

## 2. Two problems found in the results while deciding this

These are load-bearing. Neither invalidates the project, but both must be fixed before any of
these numbers go into a paper.

### 2.1 The head-to-head matrix mixes two different statistics (a bug)

`experiments/exp1_main_comparison.py:91-93`:

```python
win_rate[(a, b)] = stats.win_rate      # wins / games        (draws count as 0)
win_rate[(b, a)] = 1.0 - stats.score   # 1 - (wins+0.5*draws)/games
```

Cell *(a,b)* is a **win rate** and the mirror cell *(b,a)* is a **score share**. The matrix is
therefore not internally consistent, and with many draws the two differ a lot.

This is why `Minimax_d2`'s row in `results/exp1/exp1_head_to_head.csv` reads `0.0` against every
agent while its score column says `0.540`: Minimax draws constantly and almost never wins, so
its *win rate* is 0 while its *score* is around 0.5. The published figure
`results/figures/headtohead.png` — the right-hand panel of Fig. 5 in the proposal — plots those
zeros as if Minimax lost every game. **The figure currently misrepresents the data.**

Fix: use `stats.score` on both sides (`win_rate[(a,b)] = stats.score`,
`win_rate[(b,a)] = 1.0 - stats.score`) and label the matrix "score (win + ½ draw)", or report
win/draw/loss as three separate panels. One line of code, then regenerate the figure.

### 2.2 Ratings are not comparable across pools, and pairs are too thin

`Minimax_d2` is rated **1523.6 / 1460.3 / 1584.5 / 1473.7** in the four different pools, because
each round-robin is re-centred on `anchor_mean=1500`. These are pool-relative ratings and
**cannot be read across tables** — yet the worklog's "everything hits the same ~1690 ceiling"
conclusion implicitly does read across them.

What the data actually supports, pool by pool:

- Within one pool, `MCTS_v2` (1690.9 ± 92.1) and `IL_only` (1597.1 ± 79.8) have **overlapping
  CIs** — MCTS is *not* shown to beat imitation.
- In `exp_bignet`, `Minimax_d2`, `Distill_big`, `IL_human` and `Distill_small` all sit within
  ±55 Elo with CIs of ±77 — **statistically indistinguishable**.
- `Pikafish_d8` rates **2061.8** against this field, roughly **370–560 Elo above everything you
  have trained**. That gap is the real, defensible headline.
- The MCTS simulation ablation (`exp5_mcts_v2`) is non-monotonic (0.50, 0.25, 0.25, 0.50) on
  **20 games per setting** — pure noise. It cannot be published as it stands.

So the honest version of the H3 claim is **not** "six methods converge on 1690". It is:
**"no learning paradigm we trained separates from the others beyond confidence intervals, and
all sit several hundred Elo below a mid-depth Pikafish."** That is still a strong, publishable
ceiling claim — and it is the one the data supports.

(An earlier version of this paragraph went on to propose measuring whether the inseparable
paradigms are *the same player* or *a non-transitive cluster of different players*, via Nash
clustering and 3-cycle counts. That is out of scope: the JiangJun rewrite is structure and
writing style only, and their analytical apparatus is not being adopted — see
`research/18_paper_rewrite_plan.md` §0. The "no separation" claim itself stands on the Elo
CIs alone and needs no extra machinery.)

### 2.3 What this requires

**One joint round-robin containing every agent in §1 plus Pikafish, in a single pool, with
enough games per pair for non-overlapping CIs.** At ±40 Elo you need on the order of a few
hundred games per pair, not 20–50. This supersedes the "Dec 2026: add Pikafish anchor" line in
the proposal timeline and should be the lab's first priority, ahead of everything in §6 of the
rewrite plan.

---

## 3. Knock-on edits to `main.tex`

| Location | Change |
|---|---|
| Title | "Minimax, Imitation, Self-Play RL, and MCTS" → cover six paradigms, e.g. *"What Signal Teaches a Xiangqi Engine? Six Learning Paradigms Against an Absolute Anchor"* |
| Abstract | "four paradigms" → six; replace "we rank" with the ceiling + anchor finding |
| §Intro, RQ2 | restate directionally (degradation, with the ~245 Elo figure) |
| §Intro, RQ3 | reframe from "which lever binds" to "no paradigm separates; the gap to engine strength is the binding constraint" |
| `tab:gap` | replace with the signal-source axis table (§5 of the rewrite plan) |
| §Method, "The four agents" | rewrite as six rows + floor + anchor; move distillation out of the ablation |
| Fig. 5 (`headtohead.png`) | regenerate after fixing 2.1; re-caption |
| Fig. 5 (`elo_bars.png`) | regenerate from the joint round-robin once it exists; the claim "MCTS ≈ 1691 tops the ladder" must go, since its CI overlaps IL |
| §Expected Results, H1–H3 | H1 (MCTS highest) is **not supported** — rewrite as "no separation"; H2 is supported and strengthened; H3 is supported only in the reframed form |
| §Threats to validity | add pool-relative rating non-comparability, and draw-heavy play under the 300-ply cap |

---

## 4. One correction to what I told you earlier

In my first pass over the worklog I repeated its claim that "six methods all hit the same ~1690
ceiling" and called it the paper. The convergence claim does not survive contact with the CSVs:
the ratings come from four separately centred pools and cannot be compared that way, and within
any single pool the agents' confidence intervals overlap. The ceiling story is still the paper
— but as "no separation between paradigms, all far below Pikafish", which needs the joint
round-robin in §2.3 to state properly.
