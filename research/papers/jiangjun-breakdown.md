# JiangJun — full breakdown

**Title:** JiangJun: Mastering Xiangqi by Tackling Non-Transitivity in Two-Player Zero-Sum Games
**Authors:** Yang Li¹\*, Kun Xiong², Yingping Zhang², Jiangcheng Zhu², Stephen McAleer³,
Wei Pan¹, Jun Wang⁴, Zonghong Dai²†, Yaodong Yang⁵†
¹University of Manchester · ²Huawei · ³Carnegie Mellon · ⁴University College London ·
⁵Peking University
(\*work done during an internship at Huawei; †corresponding authors)

**Venue: Transactions on Machine Learning Research (TMLR), July 2023.** Reviewed on OpenReview
(`forum?id=MMsyqXIJuk`). arXiv:2308.04719, 28 pages.
**Local copy:** `jiangjun-2308.04719.pdf`

> ⚠ **Correction.** Earlier versions of this file called this a CoG 2023 paper. It is not.
> Page 1 of the PDF carries the running head "Published in Transactions on Machine Learning
> Research (July/2023)". TMLR is a **journal**, which is also why the paper is single-column
> Latin Modern rather than two-column IEEE. If you are targeting IEEE CoG, do not use this
> paper's physical layout as your template — only its structure.

---

## Part I — What the paper is doing

### 1. The thesis in one paragraph

Strength in a two-player zero-sum game is not one number. The strategy space has a **transitive
axis** (stronger/weaker) wrapped in **non-transitive cycles** (rock-paper-scissors between
policies), and those cycles are widest at intermediate skill. An agent trained by self-play
against its own latest checkpoint can therefore *cycle* instead of improve. JiangJun replaces
latest-opponent self-play with **Nash-weighted opponent selection over a population** (PSRO) on
top of AlphaZero-style MCTS.

### 2. The novelty claim, precisely

Not "we mastered Xiangqi". The claim is positional:

> Non-transitivity and PSRO-style remedies have been studied extensively in
> **imperfect-information** games (poker, Stratego, StarCraft). They have "to our knowledge
> not been studied in perfect-information games." Xiangqi, at 10¹⁵⁰ game-tree complexity —
> between chess (10¹²⁸) and Go (10³⁶⁰) — is the testbed.

Three stated contributions: (1) geometry of Xiangqi from >10,000 human records, revealing a
spinning top; (2) the JiangJun algorithm; (3) human evaluation via WeChat reaching 99.41%.

### 3. Structure

| § | Title | Function |
|---|---|---|
| 1 | Introduction | contributions and headline numbers up front |
| 2 | Related Work | three blocks: opponent-selection taxonomy, non-transitivity/PSRO lineage, MCTS+RL timeline |
| 3 | Xiangqi: the Game | rules, UCCI notation, 9×10 board |
| 4 | Real-World Xiangqi Data Analysis | **4.1** metrics · **4.2** the spinning-top finding |
| 5 | JiangJun: the Method | **5.1** algorithm · **5.2** complexity · **5.3** evaluation metrics |
| 6 | Experiment Results | **6.1** non-transitivity · **6.2** human–AI · **6.3** endgames |
| 7 | Conclusion | restates |
| A–F | Appendices | Elo · algorithms · state repr. · training framework · mini-program · endgame trajectories |

**The structural move to notice:** §4 analyses *the game*, not their agent. Two results
sections in sequence — one descriptive, one prescriptive. That is what makes it a paper rather
than a system report, and it is the single thing most worth copying.

---

## Part II — The machinery, in detail

### 4. Formalisation (§4.1)

The game is a tuple **(n, W, M)**: n players/agents W = {w₁…wₙ}, and a payoff matrix
M ∈ ℝⁿˣⁿ built from an **antisymmetric** payoff function φ(wᵢ, wⱼ) = −φ(wⱼ, wᵢ), defined from
win probability as

$$\phi(w_i, w_j) := p(w_i, w_j) - \tfrac{1}{2}$$

so φ > 0 is a win, φ < 0 a loss, φ = 0 a tie. This makes Xiangqi a **symmetric zero-sum
functional-form game** in the sense of Balduzzi et al.

### 5. Maximum-entropy Nash (Eq. 2)

Multiple Nash equilibria can exist; they pick the unique **maximum-entropy** one by linear
programming:

$$p^\star = \arg\max_p \; -\sum_{j \in k} p_j \log p_j \quad \text{s.t.} \quad Mp \le 0_k,\; p \ge 0_k,\; \mathbf{1}^T p = 1$$

Uniqueness follows from convexity (they cite Ortiz et al., 2007). This matters: without a
uniqueness rule, "the Nash cluster" would be ill-defined and the whole §4 analysis would be
unreproducible.

### 6. Layered geometry and Nash clustering (Def. 4.1, 4.2)

**Definition 4.1 (layered game geometry, after Czarnecki et al.):** Π factorises into k
disjoint layers Lᵢ whose union is Π, layers are fully transitive between each other, and there
is some z with |Lᵢ| ≤ |Lᵢ₊₁| for i < z and |Lᵢ| ≥ |Lᵢ₊₁| for i ≥ z. (Sizes grow, then shrink —
the spinning top.)

**Definition 4.2 (Nash clustering):**

$$N_{i+1} = \operatorname{supp}\left(\mathrm{Nash}\left(M \,\middle|\, \Pi \setminus \bigcup_{j \le i} N_j\right)\right), \qquad N_0 = \emptyset$$

Solve for the Nash equilibrium, take its support as a cluster, remove those strategies, repeat.
**The size of each cluster is the non-transitivity at that skill level.**

### 7. Rock-paper-scissors cycles (Thm 4.1)

Longest-cycle length would be the natural measure but is NP-hard. So they count 3-cycles.
Binarise M into an adjacency matrix:

$$A_{i,j} = \begin{cases} 1 & M_{i,j} > 0 \\ 0 & \text{otherwise}\end{cases}$$

(Aᵏ)ᵢⱼ counts k-length paths from i to j, so the **diagonal of A³** counts RPS cycles through
each node. Cheap, exact, and a perfectly good proxy.

### 8. Filling the payoff matrix from human data (Eq. 4)

Human players are binned by Elo; bin bₖ = [bₖᴸ, bₖᴴ]. For bins with actual head-to-head records,
the expected payoff is the average game score (win 1, tie 0, loss −1). **Where no records
exist**, the Elo model fills the cell:

$$E_{ij} = 2p(i > j) - 1 = \frac{2}{1 + \exp\!\left(-\frac{\ln 10}{400}\left(\frac{b_i^H - b_i^L}{2} - \frac{b_j^H - b_j^L}{2}\right)\right)} - 1$$

Then symmetrise: **Mᵢⱼ = (Eᵢⱼ + Eⱼᵢ)/2** and **Mⱼᵢ = −Mᵢⱼ**.

> **Methodological caveat worth noticing.** The matrix is part measurement, part model. Cells
> with no games are filled by the very Elo model whose adequacy the analysis is implicitly
> testing. The paper never reports **how many cells needed the fallback**, so a reader cannot
> tell how much of the spinning top is data and how much is the logistic curve. If you run this
> analysis yourself, report that fraction — it is a free improvement over the original.

---

## Part III — The method (§5)

### 9. Two modules

**Populationer** keeps (a) a population of previous JiangJun policies, and (b) a **Nash buffer**
of game-result tuples **(n₀, n₁, n₂)**, where n₀ ∈ {1, 0, −1} is the red player's score and
n₁, n₂ name the red and black players. Red and black alternate until k games are played.

The payoff matrix is then built by, for each tuple, **adding n₀ to M[n₁,n₂] and subtracting n₀
from M[n₂,n₁]** — antisymmetric by construction. Max-entropy Nash gives a distribution over the
population; opponents are sampled from the **top-n agents by Nash weight**; the agent with the
lowest probability is **evicted** and replaced by the newest.

**MCTS Actor** is AlphaZero: ResNet f_θ(s) = (p, v), state as a binary **9 × 10 × 14** tensor
(first seven planes red's pieces, last seven black's). Simulations from the root produce visit
distribution π; a move is sampled a ~ π; the final score z ∈ {+1, 0, −1}. Each trajectory
stores **(s, π, z, v, p)** in the replay buffer.

**Training loss (Eq. 5):**

$$l = (z - v)^2 - \alpha\,\pi^T \log p + \beta \lVert\theta\rVert^2, \qquad \alpha, \beta \in (0,1)$$

### 10. Complexity (§5.2)

MCTS Actor: **O(bᵈ × n × C)** with branching factor b ≈ 30–80 (position-dependent), depth
d > 40, simulations n = 800 or 1800, C the network inference time. Nash solver by simplex:
**O(2ᵏ × poly(k))**.

The paper itself says this "should be interpreted as a worst-case approximation, whereas in
practical scenarios the time complexity often falls substantially below this estimate." It is a
bound, not a measurement — no wall-clock is given. A reviewer would ask for one.

### 11. Three evaluation metrics (§5.3) — the part most relevant to your work

**RP-ELO (relative population Elo).** All agents start at **1500**; the candidate plays **100
games against each population member**; ratings are updated from those results. The motivation
is stated plainly: in a non-transitive game, improvement against the *last* agent is
uninformative, because others may still beat you. This is a **population-relative** rating, not
an absolute one.

**RPP (relative population performance), Def. 5.1, after Balduzzi et al.:**

$$v(A,B) := p^T \cdot M_{A,B} \cdot q$$

where (p, q) is the Nash of the cross-population payoff matrix. **v > 0 means population A
genuinely improved on B rather than merely cycling around it.** This is their answer to "how do
you show progress is real?"

**Exploitability (Eq. 7, simplified to Eq. 8 in zero-sum):**

$$\mathrm{Expl}(\pi) = \frac{1}{n}\sum_i \big(u_i(\mathrm{br}(\pi_{-i}), \pi_{-i}) - u_i(\pi)\big) \;\longrightarrow\; \frac{1}{n}\sum_i u_i(\mathrm{br}(\pi_{-i}), \pi_{-i})$$

Exact best responses are infeasible, so **standard AlphaZero is trained as an approximate best
response** (~150,000 steps, 40 V100s).

---

## Part IV — Results (§6)

### 12. Compute

**90 V100 GPUs** on Huawei Cloud ModelArts: **78 for MCTS Actors, 4 for Training, 8 for the
Populationer**. A further **40 V100s** for the exploitability study. This is the number to keep
in mind whenever you compare your single laptop GPU against this paper.

### 13. Headline numbers

| Measure | Value |
|---|---|
| RP-ELO milestone: 60% vs AlphaZero | 227k steps |
| RP-ELO milestone: 85% vs AlphaZero | 726k steps |
| 99.35% vs humans (~1,300 games) | 940k steps |
| vs behaviour cloning | **96.40%** over >100 games |
| Exploitability: JiangJun vs AlphaZero | **8.41% vs 25.53%** |
| RPP | positive and rising throughout, **except at 13k and 14k steps** |

The BC baseline: ResNet-18 on **300,000 samples**, 9×10×14 input, **2048-dim one-hot output**.

### 14. The human deployment (Table 2)

WeChat mini-program, six months, **7,061 games**:

| Phase | W | T | L | Total | Win rate |
|---|---|---|---|---|---|
| Month 1 (training) | 717 | 11 | 8 | 736 | 97.42% |
| Month 2 (training) | 724 | 0 | 17 | 741 | 97.71% |
| Month 3 (training) | 462 | 0 | 3 | 465 | 99.35% |
| **Months 4–6 (evaluation)** | **5089** | **3** | **27** | **5119** | **99.41%** |

### 15. Visualisations

**Gamescapes (Fig. 6):** populations of **21 agents** at three training points; payoff matrices
coloured −0.5 to 0.5; below each, a 2-D **Schur decomposition** embedding with a second-order
regression, outliers removed by Z-score. The logic, from Balduzzi: *a purely transitive game
embeds as a line; a non-transitive one forms a cycle.* The fitted curve is almost straight at
all three points, read as approaching transitivity.

**Nash distributions (Fig. 7), ~115k steps:** AlphaZero's Nash is nearly **uniform** over its
checkpoints — no checkpoint dominates, the signature of cycling. JiangJun's **latest agent
dominates** its own population's Nash.

---

## Part V — Reading it critically

### 16. The internal inconsistency in their headline example

This is worth checking yourself, because it sits on the paper's most quoted result. §4.2
describes a non-transitive triple among AlphaZero checkpoints (black, red, blue):

> "the black player wins against the red player with a probability of 0.62, and the red player
> wins against the blue player with a probability of 0.54. Still, **the red player wins against
> the black player with a probability of 0.63**."

As written, black beats red (0.62) **and** red beats black (0.63) — the same pair, both
directions. That is not a cycle, it is a contradiction. A genuine 3-cycle needs the third edge
to be *blue beats black*. The figure shows three arrows labelled 62%, 54%, 63%, so the intent
is clearly a cycle and the **prose mislabels one edge**.

Each pair was played "at least 100 times", so the data is presumably fine. But if you cite this
example, describe the cycle from the figure, not from the sentence.

### 17. Other things a careful reader notices

- **Table 1's count disagrees with itself.** The body says opponent-selection strategies are
  "grouped into 5 categories"; the caption says "six distinct categories". The table lists six.
- **"Master level" vs "9-dan".** AlphaZero is described as "comparable to a 9-dan player" and
  JiangJun as "Master level"; neither is anchored to a rating scale.
- **1703 vs 1706.** The text says the evaluation stage averaged "approximately 1703 games each
  month"; 5119/3 = 1706.3.
- **Exploitability compares two approximations.** The best responses are themselves trained
  AlphaZero agents, so 8.41% vs 25.53% is a comparison of two approximate quantities. The
  *direction* is credible; the precision is not.
- **No limitations or future-work section at all.** The conclusion only restates.
- **No causal link** between the non-transitivity metrics and final strength. There is no
  ablation isolating the Populationer: the paper never shows the same system *without* Nash
  opponent selection. That is the single most obvious missing experiment.

### 18. Thin baselines

One AlphaZero. One BC agent (>100 games). **No classical-search baseline and no engine anchor
at all.** The 99.41% human result is impressive but unanchored: the opponent pool is a
self-selected sample of WeChat users of unknown strength, with unknown resignation behaviour.

---

## Part VI — What this means for your project

### 19. Where you are already ahead

| | JiangJun | Yours |
|---|---|---|
| classical-search baseline | none | Minimax d1–d3 |
| absolute anchor | none — Elo is pool-relative, 99.41% is unanchored | Pikafish at fixed depth |
| paradigm comparison | one method | six on one axis |
| limitations section | none | planned |

Those four lines are your contribution statement. You do not have to beat them on compute —
you cannot, 90 V100s versus one laptop GPU — and you do not need to.

### 20. The three structural moves to borrow

1. **Lead with a property of the game, not of your agent.** §3 game → §4 analysis of the
   strategy space → §5 method motivated by §4. Your draft currently goes straight from
   apparatus to scores.
2. **Define the evaluation metrics in their own subsection before the results.** §5.3 is half a
   page and earns the whole of §6. Your anchored-Elo protocol deserves the same treatment, as
   a numbered definition with the anchoring argument spelled out.
3. **One comparison axis, one table.** They chose "opponent selection" and put eleven systems
   on it. You choose "source of the learning signal" and put your agents plus prior work on it.
   That table *is* your experimental design, rather than a scoreboard.

### 21. What to cite it for

The non-transitivity framing, the spinning-top reference (via Czarnecki), RP-ELO and RPP as
population-relative metrics, and as the strongest prior Xiangqi learning system. **Not** as a
CoG paper, and **not** for its layout.

---

## Related reading in this folder

- [`spinning-tops-czarnecki-2020.md`](spinning-tops-czarnecki-2020.md) — the geometry §4 measures
- [`psro-lanctot-2017.md`](psro-lanctot-2017.md) — the algorithm §5 builds on
- [`tsinghua-passk-study-guide.md`](tsinghua-passk-study-guide.md) — the paper your supervisor
  wants mirrored
