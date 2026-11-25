# Spinning Tops — full breakdown

**Title:** Real World Games Look Like Spinning Tops
**Authors:** Wojciech Marian Czarnecki, Gauthier Gidel, Brendan Tracey, Karl Tuyls,
Shayegan Omidshafiei, David Balduzzi, Max Jaderberg — all DeepMind (London and Paris)
**Venue: NeurIPS 2020** — confirmed in the official proceedings
([abstract page](https://proceedings.neurips.cc/paper/2020/hash/ca172e964907a97d5ebd876bfdd4adbd-Abstract.html)).
Advances in Neural Information Processing Systems 33. Poster session 2, 8 December 2020.
**arXiv:** 2004.09468 (v1 20 Apr 2020, v2 17 Jun 2020)

> **Why this paper is in your folder.** JiangJun's §4 — the entire spinning-top analysis, the
> layered geometry, Nash clustering — is this paper's apparatus, applied to Xiangqi. Read this
> and JiangJun's §4 becomes a replication rather than an invention.
>
> Worth knowing: the NeurIPS **meta-review calls it borderline**, accepted because its
> perspective might spark new ideas. It is an influential hypothesis paper, not a settled
> result.

---

## Part I — The hypothesis

### 1. Games of Skill

A real-world game is a **Game of Skill** when it has two properties:

1. **Progress.** Practise and you improve, and you beat weaker players. Game-theoretically:
   a strong **transitive** component.
2. **Diverse styles.** Many qualitatively different strategies exist, each with strengths and
   weaknesses, performing similarly on average. Players of similar skill can have lopsided
   results against each other. This richness **gradually disappears as players get stronger** —
   non-transitive components shrink relative to the transitive one as skill rises.

Together these give a **cone**: a wide, highly cyclic base and a narrow top of strong
strategies. Then add strategies that aim *to lose* — a mirrored narrowing below — and the cone
becomes a **spinning top**.

### 2. The two axes

| Axis | Meaning | Measured by |
|---|---|---|
| **Upright** | transitive strength | Nash cluster **index** |
| **Radial** | non-transitivity | Nash cluster **size** (equivalently, cycle count) |

The prediction: non-transitivity rises rapidly from the bottom, peaks in the **middle** of the
skill range, then falls quickly near the strongest strategies.

---

## Part II — The formal apparatus

### 3. Setting

Finite, normal-form, symmetric, deterministic, zero-sum games. Payoff
f(πᵢ, πⱼ) = −f(πⱼ, πᵢ) ∈ [−1, 1]; πᵢ beats πⱼ iff f > 0. Asymmetric games (turn-based ones like
Xiangqi) are **symmetrised by playing each side once**. A strategy is a deterministic map from
states to actions.

**Monotonic game:** f(πᵢ,πⱼ) > 0 and f(πⱼ,πₖ) > 0 implies f(πᵢ,πₖ) > 0.
**Cycle of length ℓ:** {π₁ … π_ℓ} with f(π_{i+1}, π_i) > 0 for each i, and f(π₁, π_ℓ) > 0.

### 4. Definition 2 — k-layered finite Game of Skill

Π factorises into layers L₁ … L_k such that:

- the layers' union is Π and they are pairwise disjoint;
- layers are **fully transitive** between each other: for i < j, every πᵢ ∈ Lᵢ beats every
  πⱼ ∈ Lⱼ;
- there exists z with |Lᵢ| ≤ |Lᵢ₊₁| for i < z, and |Lᵢ| ≥ |Lᵢ₊₁| for i ≥ z.

Non-transitivity lives **inside** a layer; the layer index is transitive skill. Every finite
game is k-layered for some k (k = 1 is uninformative); every monotonic game has as many layers
as strategies.

### 5. Definition 3 — Nash clustering

$$N_{i+1} = \operatorname{supp}\left(\mathrm{Nash}\left(P \,\middle|\, \Pi \setminus \bigcup_{j \le i} N_j\right)\right), \qquad N_0 = \emptyset$$

Find the Nash equilibrium of the restricted game, take its **support** as a cluster, remove
those strategies, repeat. Because several Nash clusterings can exist, they use the
**maximum-entropy** equilibrium at each step, unique by convexity (Ortiz et al., 2007).

> This is verbatim the definition JiangJun reproduces as its Definition 4.2, including the
> max-entropy uniqueness device.

### 6. Relative Population Performance

For sets Π_A, Π_B with (p_A, p_B) the Nash of the restricted asymmetric game:

$$\mathrm{RPP}(\Pi_A, \Pi_B) = p_A^T \, P_{AB} \, p_B$$

Due to Balduzzi et al. (2019). This is also JiangJun's RPP, used there as a training-progress
metric rather than a structural one.

### 7. Theorem 1 — long cycles exist because games are temporal

**Definition 1 (n-bit communicative).** Using the win/draw/loss sign of the payoff, a game is
*n-bit communicative* if each player can transmit n bits to the other before reaching a node
after which neither win nor loss is still attainable.

**Theorem 1.** For any at-least-n-bit-communicative game and **any** antisymmetric
P ∈ {−1,0,1}^{⌊2ⁿ⌋×⌊2ⁿ⌋}, there exist ⌊2ⁿ⌋ pure strategies realising P. In particular a cyclic
P gives a cycle of length ⌊2ⁿ⌋.

The proof idea is lovely and worth internalising: **each strategy first "announces" its binary
ID through its opening moves, then plays to win, draw or lose according to P.** Non-transitivity
is not an accident of a game's rules — it is a consequence of games being long enough for
players to condition on each other.

**Consequences they compute:**

| Game | Bits | Implied cycle length |
|---|---|---|
| Tic-Tac-Toe | **5.58** | every 47×47 payoff matrix is realisable |
| Go | ≥ **1000** | ≥ 2¹⁰⁰⁰ > 10¹⁰⁰ |
| StarCraft / DOTA / Quake (10 min) | ≥ **36,000** | 60 Hz × 600 s; "very loose" |

### 8. Theorem 2 — Nash clustering is monotone

For each j > i: **RPP(Cᵢ, Cⱼ) ≥ 0.** Later clusters do not beat earlier ones. Note the
relaxation: it is the *cluster as a whole* that is at least as good, not every individual
strategy.

### 9. Theorem 3 — why population coverage is the thing that matters

> If the population Pₜ contains a **full Nash cluster** Cᵢ, then finding a π that beats every
> member of Pₜ guarantees π lies in some C_k with **k ≤ i**.

This is the paper's prescriptive core: **beating a population only guarantees transitive
progress if that population covers a whole Nash cluster.** Beating one opponent, or an
arbitrary handful, guarantees nothing.

### 10. Proposition 3 — and why the bound is useless in practice

Fixed-memory fictitious play (replace one member with a strategy that beats all current
members) converges in layered Games of Skill **if |P⁰| ≥ |L_k|**, the lowest occupied layer's
size. The authors say plainly that this is impractical: L_z is unknowable without traversing
the full game tree. **The theory says "use a big enough population" and cannot tell you how big.**

---

## Part III — Experiments

### 11. Games and how strategies were generated

Nine two-player zero-sum symmetric real-world games from **OpenSpiel**: Connect Four,
Tic-Tac-Toe, Misère Tic-Tac-Toe, Hex 3×3, Go 3×3, Go 4×4, Quoridor 3×3, Quoridor 4×4, and
**StarCraft II** (using AlphaStar league payoffs rather than re-run agents).

Strategies come from **Alpha-Beta and MCTS with varied strength parameters** — search depth for
alpha-beta, simulation count for MCTS — each instantiated with several seeds, plus **alpha-beta
agents that actively seek to lose**, to populate the lower cone. About **1,000 agents per game**
after de-duplication, then all pairwise matches.

The paper states openly that this "does not guarantee uniform sampling."

### 12. Findings

- **Games of Skill** (Connect Four, Tic-Tac-Toe, Hex, Go, Quoridor): the spinning-top profile
  appears. Cluster sizes peak mid-range and shrink at both ends. Non-trivial clusters persist
  among the strongest, which they attribute to game symmetries.
- **Blotto** is *not* a Game of Skill: cluster sizes keep **growing** with strength, because
  permutation invariance demands uniform mixing over permutations. They note this is
  interesting for complexity but makes a poor game to play.
- **Disc game:** cyclic at every population size.
- **Elo (purely transitive) game:** converges "even with a population of size 1."
- Tic-Tac-Toe has **more than 10⁵⁶⁷** behaviourally unique pure strategies, so enumeration is
  hopeless and all of this is sampling.

### 13. The population-size experiment

Build the empirical game; start from the **k weakest** strategies; repeatedly replace the oldest
member with a strategy that beats the whole current population on average; use a **pessimistic
oracle** that picks the *weakest* qualifying strategy, to avoid biasing towards strong ones.

Results:

- Small populations **cycle**, in every game.
- As the population grows, strength rises but **saturates at suboptimal cycles**.
- **Above a critical size**, training converges to the best strategies in almost all real-world
  games.
- Non-real-world games break the pattern: Disc cycles forever; Elo converges at size 1.

---

## Part IV — What it prescribes, and what it admits

### 14. Prescriptions

- **Use populations, and cover the current skill level.** Theorem 3 makes coverage the
  operative requirement; the coverage needed **shrinks as agents get stronger**, which is why
  the top of the spinning top is narrow.
- **Do not train by deliberately forming cycles.** Asking agents to lose to some opponents is
  "likely to fail" — there are too many ways to lose and no transitive progress in any of them.
- **Priors buy you altitude.** Search, architecture and imitation-learning initialisation start
  an agent higher up the top, reducing the multi-agent machinery needed. Figure 3 maps recent
  systems onto regions of the top.
- **Exploiters** (as in AlphaStar) explicitly cover non-transitivities, implicitly expanding
  the current Nash.
- Classical game-theory games like Blotto may be **unrepresentative** of real AI challenges.

### 15. Limitations, in their own words

- It is a **hypothesis**. §4 says explicitly that the analysis "does not prove that real world
  games follow the Games of Skill geometry"; the support is sampled.
- **Sampling is not uniform**, and weak strategies are under-sampled.
- Nash clustering is "not the only nor the best way" to decompose transitive and non-transitive
  components.
- **Only pure strategies** are analysed; neural agents are treated as near-deterministic. Mixed
  strategies are future work.
- Theorem 1 gives **lower bounds**; Proposition 2 is "very loose".
- The StarCraft II data comes from AlphaStar's league, so its coverage is skewed by how that
  league was built.

---

## Part V — What it means for your project

### 16. It explains your own result better than your current framing does

Your Section VII reports that **no learning paradigm separates from the others beyond
confidence intervals**. The spinning-top reading of that is immediate: at a fixed modest skill
level, agents cluster, and within a cluster relative strength is noisy and possibly cyclic.
That is not a disappointing comparison — it is the predicted shape of a strategy space at a
given altitude.

This is also why your **100%-draw pairings** before opening randomisation were a signal and not
just a protocol bug: agents of near-identical strength drawn from the same region of the top
genuinely do look alike.

### 17. The cheap experiment it suggests

You already compute a full head-to-head matrix of all your agents. Nash clustering is then
**one linear program away** (`scipy.optimize.linprog`), and 3-cycle counts are
`numpy.diag(A @ A @ A)` on the binarised matrix. That would let you say:

> "Our paradigms do not merely rate similarly; they occupy the **same Nash cluster** — they are
> one layer of the strategy space, not a ladder."

That is a sharper claim than "the intervals overlap", and it uses data you already have.

**But note the scope discipline:** your rewrite was explicitly narrowed to structure and style,
with JiangJun's analytical apparatus out of scope. This belongs in the *separate* analysis
paper your supervisor is steering you toward, not smuggled into the CoG submission.

### 18. The caution it gives you

Two of this paper's limitations land directly on you if you adopt the method:

- **Sampling.** Their agents came from alpha-beta and MCTS at varied strengths, deliberately
  spanning the skill range, including deliberate losers. Your pool is **six paradigms plus a
  floor and an engine** — not a sampling of the strategy space. Nash cluster sizes computed over
  it describe *your pool*, not Xiangqi.
- **Pure strategies.** Their framework assumes deterministic strategies. Yours **are**
  deterministic, which fits — but that is the same property that made your 100 games into two.

### 19. How to cite it

As the origin of the Game of Skill hypothesis, layered geometry, and Nash clustering — and as
**NeurIPS 2020**, which is also a concrete example for your supervisor's point: a paper that
proposes no new method, measures a structural property, and lands at a top venue.

---

## Related reading in this folder

- [`jiangjun-breakdown.md`](jiangjun-breakdown.md) — applies this apparatus to Xiangqi
- [`psro-lanctot-2017.md`](psro-lanctot-2017.md) — the population method this motivates
- [`tsinghua-passk-study-guide.md`](tsinghua-passk-study-guide.md) — the same genre, five years
  later, in a different domain
