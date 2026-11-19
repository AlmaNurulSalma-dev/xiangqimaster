# JiangJun paper — structure and argument breakdown

**Paper:** "Mastering Xiangqi by Tackling Non-Transitivity in Two-Player Zero-Sum Games"
**Venue:** IEEE Conference on Games (CoG) 2023 · arXiv:2308.04719
**Local copy:** `research/papers/jiangjun-2308.04719.pdf`

> Source note: this breakdown was built from the ar5iv HTML mirror of the arXiv version.
> Body sections (1–7) come from verbatim page text. Appendix-level numbers (network width/depth,
> hyperparameters, Elo formula) came through a mirror *summary* and must be re-checked against
> the PDF before any of them are cited in the thesis.

---

## 1. The one-sentence thesis of the paper

Strength in a two-player zero-sum game is not a single number: the strategy space has a
**"spinning top" geometry** — a transitive axis (stronger/weaker) wrapped in non-transitive
cycles (rock-paper-scissors between policies) that are *widest at intermediate skill*. So an
agent trained by **self-play against its own latest checkpoint** can cycle instead of improve.
JiangJun replaces latest-opponent self-play with **Nash-weighted opponent selection over a
population** (PSRO) on top of AlphaZero-style MCTS, and shows this both reduces measured
non-transitivity and produces a Master-level Xiangqi agent (99.41% win rate vs humans).

The novelty claim is not "we beat Xiangqi". It is: **non-transitivity had been studied in
imperfect-information games; this is the first empirical study of it in a perfect-information
game of chess-scale complexity, with a method that addresses it.**

---

## 2. Section-by-section structure

| § | Title | Job it does |
|---|-------|-------------|
| — | Abstract | Problem (non-transitivity) → data study (>10k human records) → method (MCTS + PSRO) → result (99.41% vs humans) → evidence (RPP + visualizations) |
| 1 | Introduction | Motivates non-transitivity as an *open problem for perfect-information games*; states three contributions; headline numbers up front |
| 2 | Related Work | Taxonomy of **opponent-selection schemes** (Table 1) + PSRO lineage + MCTS+RL lineage (Fig 1 timeline) |
| 3 | Xiangqi: the Game | Rules, 9×10 board, UCCI move notation, complexity 10^150 (chess 10^128, Go 10^360) |
| 4 | Real-World Xiangqi Data Analysis | **Empirical geometry**: 4.1 metrics for non-transitivity, 4.2 spinning-top result on human data + an AlphaZero cycle |
| 5 | JiangJun: the Method | 5.1 algorithm (MCTS Actor + Populationer), 5.2 computational complexity, 5.3 evaluation metrics |
| 6 | Experiment Results | 6.1 conquering non-transitivity (RP-ELO, RPP, exploitability, gamescapes), 6.2 human–AI deployment, 6.3 endgame case study |
| 7 | Conclusion | Restates geometry → method → result |
| A–F | Appendices | A Elo, B pseudocode (Alg 1–2), C state representation, D training framework + hyperparameters, E WeChat mini-program, F endgame trajectories |

Note the shape: **two results sections in sequence, one descriptive and one prescriptive.**
§4 analyses *the game*, not their agent. That is the structural move your supervisor most likely
wants you to copy — see section 5 of this document.

---

## 3. Key arguments and the machinery behind each

### 3.1 §4 — "the game itself is non-transitive, and here is how to measure it"

Data: **>10,000 human game records from PlayOK**, bucketed into Elo bins. A bin-vs-bin payoff
matrix `M` is built from head-to-head records; where a pair has no games, the entry is filled
from an Elo model:

- **Eq 4:** `E_ij = 2·p(i beats j) − 1`, with `p` logistic in the bin-midpoint rating difference
  at scale `ln(10)/400`; then antisymmetrized `M_ij = (E_ij + E_ji)/2`, `M_ji = −M_ij`.

Three measurement tools, all borrowed rather than invented (useful precedent for you):

1. **Layered geometry / Nash clustering** (Def 4.1–4.2, after Czarnecki et al. 2020):
   `N_0 = ∅`, `N_{i+1} = supp(Nash(M restricted to Π minus the union of N_j for j ≤ i))`. Peel off
   Nash-support layers; the *size* of each layer measures how much non-transitivity exists at
   that skill level.
2. **RPS 3-cycle count** (Eq 3 / Thm 4.1): binarize to `A_ij = 1 if M_ij > 0 else 0`; the number
   of 3-cycles through each node is read off the diagonal of `A³`.
3. **Elo** as the transitive axis.

**Result:** Nash cluster size peaks at mid-Elo (win rate ≈ 0.4–0.6) and collapses at both the
weak and the strong end — a spinning top. Plus a concrete cycle among AlphaZero checkpoints:
black beats red 0.62, red beats blue 0.54, red beats black 0.63 (≥100 games per pair).

That AlphaZero triple is the hinge of the whole paper: it turns "non-transitivity" from a
theoretical worry into a demonstrated failure of the baseline method.

### 3.2 §5 — the method

Two components around a standard AlphaZero core:

- **MCTS Actor.** ResNet `f_θ(s) → (p, v)`; state `{0,1}^{9×10×14}`; trajectories `(s, π, z, v, p)`
  into a replay buffer. Loss **Eq 5:** `l = (z − v)² − α·πᵀ log p + β‖θ‖²`, with α, β ∈ (0,1).
- **Populationer** (the contribution). Keeps past policies plus a Nash buffer of tuples; maintains
  `M` antisymmetrically; **samples opponents from the top-n agents by Nash weight**; evicts the
  lowest-weight agent when adding a new one. Nash is computed as a **max-entropy LP (Eq 2)**:
  maximize `−Σ p_j log p_j` subject to `Mp ≤ 0`, `p ≥ 0`, `1ᵀp = 1`. Best response follows PSRO
  (**Eq 1**).

§5.2 is a short complexity section: MCTS worst case `O(b^d · n · C)` with `b ≈ 30–80`, `d > 40`,
`n = 800 or 1800` simulations, `C` = inference time; simplex worst case `O(2^k · poly(k))`.
It is a loose worst-case bound, not a measurement.

### 3.3 §5.3 — three evaluation metrics (most relevant to your Elo plan)

1. **RP-ELO** — relative-population Elo. All agents initialized at 1500; the candidate plays
   **100 games against each population member**; Elo updated from those results. A
   *population-relative* rating, not an absolute one.
2. **RPP — relative population performance** (Def 5.1 / Eq 6, after Balduzzi et al. 2019):
   `v(A,B) = pᵀ M_AB q`, where `(p,q)` is the Nash of the cross-population payoff matrix.
   `v > 0` is read as "population A genuinely improved on B rather than merely cycling around
   it." **This is the paper's answer to "how do you show progress is transitive?"**
3. **Exploitability** (Eq 7–8): `(1/n) Σ_i [u_i(br(π_−i), π_−i) − u_i(π)]`, reducing in zero-sum
   to `(1/n) Σ_i u_i(br(π_−i), π_−i)`. Best responses are *approximated* by training AlphaZero
   agents against the frozen target (≈150,000 steps, 40 V100s).

### 3.4 §6 — results

- **RP-ELO milestones:** 227k steps → 60% vs AlphaZero; 726k → 85%; 940k → 99.35% vs humans
  (≈1,300 games). The AlphaZero baseline is characterized as roughly 9-dan.
- **vs behavior cloning:** 96.40% over >100 games. The BC baseline is ResNet-18 trained on
  **300,000 samples**, 9×10×14 input, 2048-dim one-hot move output.
- **Exploitability:** JiangJun **8.41%** vs AlphaZero **25.53%**.
- **RPP:** positive and rising throughout, except at 13k and 14k steps.
- **Gamescapes / Schur embeddings** (Fig 6): 21 agents at three training points; second-order
  regression after Z-score outlier removal; the fitted curve becomes almost straight, read as
  the population approaching transitivity.
- **Nash distribution at ≈115k steps** (Fig 7): AlphaZero's Nash is near-uniform over its
  checkpoints (no checkpoint dominates — the cycling signature), while JiangJun's latest agent
  dominates its own Nash.
- **Human deployment** (Table 2, WeChat mini-program, 6 months, **7,061 games**):

  | Phase | W | T | L | Total | Win rate |
  |---|---|---|---|---|---|
  | Month 1 (training) | 717 | 11 | 8 | 736 | 97.42% |
  | Month 2 (training) | 724 | 0 | 17 | 741 | 97.71% |
  | Month 3 (training) | 462 | 0 | 3 | 465 | 99.35% |
  | Months 4–6 (evaluation) | 5089 | 3 | 27 | 5119 | **99.41%** |

- **Endgame case study:** three Pawns vs full Advisors+Bishops (pawn pincer), and double
  Knight+Pawn vs double Knight+single Bishop.

**Compute:** up to **90 V100** (78 Actor / 4 Training / 8 Populationer) on Huawei Cloud ModelArts,
plus 40 V100s for the exploitability study; >3,000 CPU cores (appendix).

### 3.5 §2 — how they position against prior work

Table 1 classifies 11 systems by **which opponents they train against**: *Latest* (AlphaZero,
Suphx, ACH, DouZero, PerfectDou), *History-Random* (AlphaGo), *History-Best* (AlphaGo Zero),
*History-Top-K* (AlphaHoldem), *Population* (AlphaStar), *Mixed* (OpenAI Five, JueWu). Then the
PSRO lineage (Double Oracle, PSRO, PSRO_rN, Pipeline PSRO) and the diversity variants
(Diverse-PSRO, DPP-PSRO, α-PSRO / α-Rank). The claim: all of that non-transitivity work lives in
imperfect-information games; JiangJun is the first in perfect-information games.

The rhetoric is worth copying: **one axis of comparison, one table, every baseline placed on that
axis, and your method as the cell nobody occupied.**

---

## 4. What the paper does *not* do (your openings)

- **No limitations and no future-work section at all.** The conclusion only restates.
- Non-transitivity is never **causally** linked to final strength — there is correlation between
  lower exploitability and higher win rate, but no ablation isolating the Populationer.
- Exploitability rests on *approximate* best responses, so "8.41% vs 25.53%" compares two
  approximations.
- Human evaluation is uncontrolled: unknown opponent strength distribution, selection effects,
  resignation behaviour. 99.41% is impressive but unanchored — **no absolute Elo**.
- Baselines are thin: one AlphaZero, one BC agent (>100 games only). **No classical search
  baseline and no strong engine anchor at all.**
- Small internal inconsistencies to be careful about if you cite them: Table 1's caption says six
  categories while the text says five; "Master level" vs "~9-dan" used loosely; 1703 vs 1706
  games per month.

Two of those gaps are where your thesis is stronger than theirs: **you have a four-paradigm
comparison that includes classical search, and you have Pikafish as an absolute anchor.** JiangJun
has neither. That is the wedge for your contribution statement.

---

## 5. The three structural moves to borrow

1. **Lead with a property of the game, not a property of your agent.** §3 (the game) → §4
   (empirical analysis of the game's strategy space) → §5 (a method motivated by §4). Your
   paradigm comparison currently reads as "four agents, here are their scores"; JiangJun's shape
   would make it "here is the structure of Xiangqi strategy space, and here is what each paradigm
   does inside that structure."
2. **Define your evaluation metrics in their own subsection, before the results.** Their §5.3 is
   half a page and earns the whole of §6. Your Elo-anchored-to-Pikafish protocol deserves the same
   treatment: a numbered definition with the anchoring argument spelled out.
3. **One comparison axis plus one taxonomy table.** They chose "opponent selection". You would
   choose "source of the learning signal": none (Random), hand-crafted evaluation + search depth
   (Minimax 1/2/3), human games (imitation), own experience + search (self-play MCTS), engine
   labels (distillation), full engine (Pikafish). Every row of your results table is then a point
   on one axis — which is what makes a paradigm comparison a *paper* rather than a leaderboard.
