# Rewrite plan: restructuring the thesis paper along JiangJun's architecture

**Target venue:** IEEE CoG 2027 · **Model paper:** JiangJun (CoG 2023), broken down in
`research/papers/jiangjun-breakdown.md`
**Current draft:** `research/proposal/main.tex` (IEEE conference, proposal form)
**Date:** 2026-11-19

---

## 0. The diagnosis in one paragraph

Your current draft is a **well-built proposal for an experiment**. Its spine is
*"nobody has compared these paradigms, so we will, carefully."* That is a methodology
argument, and methodology arguments are the weakest kind at CoG, because the reviewer's
question — "so what did you learn about Xiangqi or about learning?" — is answered only by a
ranking. JiangJun's spine is different: *"the game has this structure; here is what that
structure does to existing methods; here is a method that respects it."* The rewrite is not
a reorganisation of your sections. It is **promoting your head-to-head matrix from a result
to an object of study**, so that your paper claims something about Xiangqi rather than
about your own experimental hygiene.

The good news: you already own the two things JiangJun lacks (a classical-search baseline
and an absolute engine anchor), and you own **141,356 human games against their 10,000+**.
The rewrite is mostly reframing plus one genuinely new analysis section.

---

## 1. The reframe (decide this before writing a single sentence)

| | Current draft | After rewrite |
|---|---|---|
| **Spine** | No controlled comparison exists → we build one | Xiangqi's strategy space has a measurable structure → each paradigm occupies a different part of it → that explains the ranking and the ceiling |
| **Contribution type** | Evaluation / methodological | Empirical finding about the game + a paradigm-to-geometry mapping |
| **Headline claim** | MCTS ranks highest (RQ1) | All five learning paradigms saturate at the same layer of the strategy space, ~X Elo below Pikafish — the ceiling is a property of the *scale*, not of the *paradigm* |
| **Role of Elo** | The dependent variable | One of three metrics; Elo is the transitive axis, and you additionally measure the non-transitive structure |
| **Role of RQ3** | An ablation about levers | The evidence that the ceiling is structural — your strongest result, currently buried in §4 |

Your existing H3 finding — *Minimax, PPO, IL→PPO, MCTS, distillation and a 4× bigger net
all hit the same ~1690 ceiling* — is **the paper**. In the current draft it is a hypothesis
in "Expected Results". Converging ceilings across six methods is a far more interesting
result than a ranking, and it is exactly the kind of claim JiangJun's machinery can make
rigorous: if they all saturate at the same strength, do they saturate on the *same
strategies*, or are they a non-transitive cluster of equally-strong-but-different players?
That is a real research question, answerable with the data you already have on disk.

---

## 2. Target section structure

Mapping JiangJun's skeleton onto your material. "NEW" marks work that does not exist yet.

| § | Your section | Source | Status |
|---|---|---|---|
| — | Abstract | rewrite | Reframe: structure → paradigms → ceiling → anchored Elo |
| 1 | Introduction | reuse ~60% of current intro | Replace "no comparison exists" motivation with the ceiling/geometry motivation |
| 2 | Related Work | reuse, re-axis | **Replace Table 1 (`tab:gap`)**: one axis, not three checkmark columns |
| 3 | Xiangqi: the Game | reuse (fig 1, 2, tensor) | Already strong. Add why 9×10 + cannon + stalemate-is-loss matter *for strategy-space structure*, not just branching factor |
| 4 | **Structure of the Xiangqi strategy space** | **NEW** | The missing section. Two subsections: 4.1 metrics, 4.2 findings on 141k human games |
| 5 | Paradigms and apparatus | reuse method section | Rename from "Proposed Methodology". 5.1 shared stack, 5.2 the six agents, 5.3 **evaluation metrics as numbered definitions** |
| 6 | Experiments | results on disk + new runs | 6.1 the ladder (Elo anchored to Pikafish), 6.2 geometry of the agent pool, 6.3 the ceiling ablation, 6.4 qualitative/endgame case study |
| 7 | Discussion and limitations | **NEW** | JiangJun has none — writing one is free differentiation |
| 8 | Conclusion | rewrite | Short, restates 3 claims |

Note the shape change: **the current §3 (method) and §4 (expected results) become §5 and §6,
and a brand-new §4 about the game slots in front of them.** That single insertion is what
makes the structure JiangJun's rather than a standard student-project paper's.

---

## 3. The new §4 in detail (the heart of the rewrite)

### 4.1 Preliminaries for measuring non-transitivity
Define, citing the sources, exactly as JiangJun does — this is borrowed machinery, not
invention, so it costs you little and buys you a lot of credibility:
- Antisymmetric payoff matrix `M` over a set of players.
- **Nash clustering / layered geometry** (Czarnecki et al. 2020): `N_{i+1} = supp(Nash(M | Π \ ⋃_{j≤i} N_j))`.
- **3-cycle count** via `diag(A³)` with `A_ij = 1[M_ij > 0]`.
- **Elo** as the transitive axis.
- **RPP** (Balduzzi et al. 2019): `v(A,B) = pᵀ M_AB q`.

### 4.2 Findings on human play
The feasibility question I checked: **your PGNs have no `[Elo]` tags** (`data/raw/WXF-41743games.pgns`,
`dpxq-99813games.pgns` carry `[Red]`, `[Black]`, `[Result]` and nothing else). This is not a
blocker — it is an upgrade:

1. Build the player-vs-player graph from all 141,356 games.
2. **Fit** per-player ratings by Bradley–Terry / maximum-likelihood Elo (what BayesElo does).
   JiangJun simply *took* PlayOK's published Elo; you *estimate* ratings from the result graph
   with confidence intervals. Methodologically that is strictly stronger, and it is a
   defensible sentence in your paper.
3. Bin players by fitted rating, build the bin-vs-bin `M` from real head-to-heads, and fall
   back to the Elo model (their Eq 4) only for empty cells — *and report how many cells needed
   the fallback*, which they do not.
4. Compute Nash cluster sizes and 3-cycle counts per bin. **Does Xiangqi show the same
   spinning top as their PlayOK sample, at 14× the data and on tournament rather than
   casual-online play?**

Either outcome is publishable. Confirmation = independent replication at much larger scale on
a different population (professional tournament vs online casual). Divergence = a finding
about how the population, not the game, generates the geometry. Say which you will claim only
after you have run it.

**Honest caveats to write into the section** (reviewers will raise them, so pre-empt):
sparse player graph, many players with few games, disconnected components must be dropped,
tournament play is a biased high-skill sample truncating the low-Elo end of the top, and
historical games span decades so ratings drift.

### Cost estimate
This is a pandas + `numpy.linalg` + a small LP (`scipy.optimize.linprog`) job over a PGN
header parse. **No GPU, no training.** A few days of work, a dozen hours of compute at most.
That is a remarkably cheap way to acquire a whole results section.

---

## 4. The new §5.3 (evaluation metrics as definitions)

Currently your metrics live in a dense paragraph inside the methodology. Promote them to a
numbered subsection with three definitions, mirroring JiangJun's §5.3 — this is what lets §6
make strong claims without re-justifying itself:

1. **Def 1 — Anchored Elo.** Round-robin, colour-balanced, fitted by maximum likelihood with
   95% CIs, with **Pikafish at a fixed reference rating** so ratings are absolute rather than
   pool-relative. Write the anchoring argument explicitly: state what Pikafish's rating is
   taken to be, under which time control and hardware, and that your numbers inherit that
   scale's uncertainty. **This is your single clearest advantage over JiangJun**, whose RP-ELO
   is pool-relative and whose 99.41% is unanchored. Give it a paragraph, not a clause.
2. **Def 2 — RPP between paradigm populations.** Treat each paradigm's checkpoints as a
   population (you have several checkpoints per agent on disk: `mcts_agent3` v1/v2,
   `ppo_agent1/2` with and without self-play, `distill_pikafish` vs `distill_big`).
   `v(A,B) > 0` says paradigm A genuinely dominates paradigm B rather than merely beating its
   final checkpoint. **This turns your pairwise table into a claim about paradigms, not about
   individual trained artifacts** — which is the main validity objection to a four-paradigm
   comparison, and it answers it with one equation.
3. **Def 3 — Approximate exploitability** *(optional, scope-dependent)*. Honest version for a
   single consumer GPU: use **Minimax at depth 3 and Pikafish at fixed low depth as
   fixed probe opponents** rather than training a learned best response per agent. Do not call
   it exploitability if you do that — call it *probe-opponent worst-case score* and say plainly
   that it is a lower bound. A reviewer will respect the honesty; they will not respect a
   mislabelled metric. Cut this entirely if time is short — Def 1 and Def 2 carry the paper.

---

## 5. Related work: replace the gap table

Your `tab:gap` has three checkmark columns (Xiangqi / cross-paradigm / equal-compute) and
rows that mix games, algorithms and methodology papers. It reads as *"we tick more boxes"*,
which is the standard weak gap table. Replace it with **one axis: the source of the learning
signal** — the axis your own paper varies:

| Signal source | Representative work | Your agent |
|---|---|---|
| None (random) | — | Random floor |
| Hand-crafted evaluation + search | classical Xiangqi engines | Minimax d1/d2/d3 |
| Human games (imitation) | AlphaGo's SL policy, BC baselines | IL agent |
| Own experience, no search | PPO | PPO from scratch |
| Human games then own experience | AlphaGo | IL → PPO |
| Own experience + search | AlphaZero, JiangJun | MCTS agent |
| Engine labels (distillation) | — | Pikafish distillation |
| Full engine | Pikafish | upper anchor |

Every agent you have is a row, prior work is placed on the same axis, and the table *is* the
experimental design instead of a scoreboard. Keep a second short paragraph for the
non-transitivity lineage (spinning top, PSRO, RPP) since §4 depends on it.

---

## 6. What the rewrite requires from the lab, in priority order

| # | Work | Why it is this priority | Cost |
|---|---|---|---|
| 1 | **Pikafish anchor runs** | Without it you have no absolute Elo and your main advantage over JiangJun evaporates. Already on the Dec 2026 schedule | Days of CPU |
| 2 | **Fitted human ratings + spinning-top analysis** (§4) | Creates the new section; no GPU | ~1 week |
| 3 | **RPP between paradigm populations** (Def 2) | Uses checkpoints already on disk; converts the ranking into a paradigm-level claim | ~2 days + round-robin games |
| 4 | **Nash clustering / 3-cycles over your own agent pool** (§6.2) | Directly answers "same ceiling — same strategies, or a non-transitive cluster?" | ~2 days |
| 5 | Tighter round-robins for non-overlapping CIs | The claims in §6.1 need them | GPU/CPU weeks |
| 6 | Endgame or qualitative case study (§6.4) | JiangJun's §6.3 shows this is expected at CoG; cheap and makes the paper readable | ~3 days |
| 7 | Probe-opponent worst-case score (Def 3) | Nice-to-have; cut first if time is short | ~1 week |

Items 2, 3 and 4 are **analysis of data you already have**. That is the cheapest possible
route to a restructured paper, and it is why this rewrite is realistic before CoG 2027.

---

## 7. Open questions I could not settle from the repo

1. ~~**Which four paradigms are final?**~~ **DECIDED** — see `research/19_paradigm_decision.md`: six paradigms on one axis, PPO stays, distillation promoted.
   Original note: Your message to me named *Minimax d1/2/3, imitation,
   self-play MCTS, engine distillation*. `main.tex` names *Minimax, PPO-from-scratch,
   IL→PPO, MCTS* — distillation appears only as an ablation lever, and PPO is a headline
   paradigm. The worklog shows checkpoints for **all six**. Six agents on one axis is a
   better paper than four (the table in §5 above assumes six); but the abstract, RQ2 and the
   figures all have to agree. This needs deciding before any writing starts, because RQ2
   ("does imitation pretraining help the subsequent RL?") only exists if PPO stays.
2. **Is this a CoG paper or the thesis chapter structure, or both?** CoG is ~8 pages; your
   thesis is 5 chapters. The plan above is the CoG paper. The mapping to chapters is
   mechanical afterwards (§4 and §6 become Chapter 4), but if your university's chapter
   template is rigid, the plan should be written against it directly.
3. **What rating do you assign Pikafish, and under what settings?** The whole absolute scale
   hangs off this one number and its justification.

---

## 8. Suggested order of writing

1. Settle the three open questions in §7.
2. Rewrite the **abstract and introduction** to the new spine first — everything else follows
   the frame they set, and it is much cheaper to find out the frame is wrong in two pages than
   in eight.
3. Build the §5 taxonomy table and §5.3 definitions (no new data needed).
4. Run lab item 2; write §4.
5. Run lab items 1, 3, 4; write §6.
6. Write §7 limitations, then §8 conclusion, then revise the abstract against what you
   actually found.

Do **not** write §6 before §4 exists. The ordering is the whole point of copying this
paper's architecture: §4 is what gives §6 something to be about.
