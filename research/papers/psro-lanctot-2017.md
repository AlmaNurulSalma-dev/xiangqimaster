# PSRO — full breakdown

**Title:** A Unified Game-Theoretic Approach to Multiagent Reinforcement Learning
**Authors:** Marc Lanctot, Vinicius Zambaldi, Audrūnas Gruslys, Angeliki Lazaridou, Karl Tuyls,
Julien Pérolat, David Silver, Thore Graepel — all DeepMind
**Venue: NIPS 2017** (31st Conference on Neural Information Processing Systems, Long Beach).
Verified from the paper's own running header and the arXiv comments field. NIPS was renamed
NeurIPS in 2018, so **cite it as NIPS 2017**.
**arXiv:** 1711.00832 (v1 2 Nov 2017, v2 7 Nov 2017 — camera-ready with appendix)

> **Why this paper is in your folder.** JiangJun's entire method is PSRO with MCTS as the
> oracle. Read this to understand what JiangJun's "Populationer" actually is, and where its
> Nash-weighted opponent sampling comes from.

---

## Part I — The problem it names

### 1. Independent RL overfits to opponents

The simplest multi-agent RL is **InRL**: each agent treats the others as part of its
environment. That environment is non-stationary and non-Markovian, so convergence guarantees
evaporate — but the paper's point is sharper and more empirical than that:

> Policies learned by InRL **overfit to the other agents' policies** during training, and fail
> to generalise at execution.

The paper observes that RL research has paid little attention to overfitting *to the
environment*, and argues it matters far more in multi-agent settings, where you must react to
whatever behaviour you actually meet.

### 2. Joint Policy Correlation — a metric for that overfitting

This is the paper's measurement contribution, and it is beautifully simple.

Run **D** instances of the *same* experiment, differing only in the random seed. Instance d
yields policies (π₁ᵈ, π₂ᵈ). Build a **D × D matrix** whose (i, j) entry is the mean return over
T = 100 episodes when player 1 uses π₁ from instance i and player 2 uses π₂ from instance j.

- **Diagonal** entries: partners from the same training run.
- **Off-diagonal** entries: partners that never trained together.

Then the average proportional loss is

$$R_- = \frac{\bar{D} - \bar{O}}{\bar{D}}$$

with D̄ the diagonal mean and Ō the off-diagonal mean. For n players, Uᵢ is a dᵑ tensor, D̄ᵢ
averages the d "matched" entries and Ōᵢ the dᵑ − d others; for large n, Ō can be sampled.

**Worked example from the paper:** D̄ = 30.44, Ō = 20.03, so R₋ = 0.342.

### 3. What JPC reveals (Table 1)

Gridworld laser tag, DCH(Reactor, 2, 10) against InRL:

| Game | InRL D̄ / Ō / R₋ | DCH D̄ / Ō / R₋ | JPC reduction |
|---|---|---|---|
| Laser Tag small2 | 30.44 / 20.03 / **0.342** | 28.20 / 26.63 / **0.055** | 28.7% |
| Laser Tag small3 | 23.06 / 9.06 / **0.625** | 27.00 / 23.45 / **0.082** | 54.3% |
| Laser Tag small4 | 20.15 / 5.71 / **0.717** | 18.72 / 15.90 / **0.150** | 56.7% |
| Gathering (field) | 147.34 / 146.89 / 0.003 | 139.70 / 138.74 / 0.007 | — |
| Pathfind (merge) | 108.73 / 106.32 / 0.022 | 90.15 / 91.49 / < 0 | — |

Read the first row carefully: **even on small2, which is nearly fully observable, an
independently trained policy loses 34.2% of its reward when paired with another independently
trained policy from an identical setup.** The effect grows as partial observability increases
(small2 → small4). Gathering and pathfind show no JPC problem, "presumably because coordination
is not required."

---

## Part II — The algorithm

### 4. Lineage

- **Double Oracle** (McMahan et al., 2003): maintain restricted strategy sets Πᵗ ⊂ Π; solve the
  restricted subgame for equilibrium σ\*,ᵗ; each player adds a **best response from the full
  space**; repeat. Converges in two-player games; worst case enumerates everything (think RPS).
- **EGTA** (empirical game-theoretic analysis): build a small empirical game by discovering
  strategies, estimate expected utilities by simulation, record them in an empirical payoff
  table, analyse, repeat.
- **PSRO** = Double Oracle where *the meta-game's choices are policies rather than actions*,
  with any meta-solver pluggable, and approximate (RL-trained) best responses instead of exact
  ones.

The key enabling observation: **fix the other players, and the environment becomes Markovian
again**, so computing a best response reduces to solving an MDP — and any RL algorithm can be
the oracle.

### 5. Algorithm 1 (PSRO)

```
input:  initial policy sets Π for all players
        compute expected utilities U^Π for each joint π ∈ Π
        initialise meta-strategies σ_i = Uniform(Π_i)

while epoch e ∈ {1, 2, ...}:
    for player i ∈ [n]:
        for many episodes:
            sample π_{-i} ~ σ_{-i}                 # opponents drawn from the meta-strategy
            train oracle π'_i over ρ ~ (π'_i, π_{-i})   # RL best response
        Π_i = Π_i ∪ {π'_i}
    compute missing entries in U^Π by simulation
    compute a meta-strategy σ from U^Π            # the meta-solver
output σ_i for each player
```

Note the cost: U^Π takes time **exponential in |Π|** to fill, because every new policy must be
evaluated against every joint combination of the others'.

### 6. The reductions — why "unified" is in the title

Everything is a choice of the opponent meta-strategy σ₋ᵢ over the K previous opponent policies:

| Set σ₋ᵢ to | You get |
|---|---|
| (0, …, 1, 0) — all mass on the most recent | **iterated best response** |
| (0, …, 0, 1) — all mass on a fixed last policy | **independent RL** |
| (1/K, …, 1/K, 0) — uniform over all previous | **fictitious play** |
| Nash of the meta-game, n = 2 | **Double Oracle** |

That single table is the paper's conceptual payload: four familiar algorithms are four points
in one parameter space. **JiangJun sits at the Double Oracle corner** — Nash-weighted sampling
over the population.

### 7. Why mix at all (§3, final paragraph)

The paper's own argument against the two extremes:

- **Fictitious play** is agnostic to *which* policies it responds to, so it tends to sharpen the
  meta-strategy by regenerating the same responses.
- **Responses to Double Oracle equilibria** (i) overfit to one equilibrium in n-player or
  general-sum games, and (ii) fail to generalise to regions no equilibrium reaches in zero-sum
  games.

So: meta-strategies with **full support**, mixing in γ exploration over policy selection.

### 8. Meta-strategy solvers

With K+1 policies, exploration γ guarantees each policy probability ≥ γ/(K+1).

**Regret matching:**

$$R_i(\pi_{i,k}) \leftarrow R_i(\pi_{i,k}) + u_i(\pi_{i,k}, \sigma_{-i}) - u_i(\sigma), \qquad
\sigma_i(\pi_{i,k}) = \frac{R^+(\pi_{i,k})}{\sum_k R^+(\pi_{i,k})}$$

(uniform if the denominator is non-positive), then σ'ᵢ = γ·Unif(K+1) + (1−γ)·σᵢ.

**Hedge:** accumulate rewards xᵢ,ₖ ← xᵢ,ₖ + uᵢ(πᵢ,ₖ, σ₋ᵢ), then softmax with inverse
temperature γ/(K+1).

**Replicator dynamics**, asymmetric two-population form:

$$\dot{x}_k = x_k\big[(Ay)_k - x^T A y\big], \qquad \dot{y}_k = y_k\big[(x^T B)_k - x^T B y\big]$$

**Projected replicator dynamics (PRD)** — the paper's own contribution. Discretise with step δ
and project back onto the γ-exploratory simplex:

$$x \leftarrow P(x + \delta \dot{x}), \qquad P(x) = \arg\min_{x' \in \Delta_\gamma^{K+1}} \lVert x' - x \rVert$$

where Δ_γ^{K+1} = {x : x_k ≥ γ/(K+1), Σx_k = 1}. The point is **directed** exploration, rather
than the isotropic diffusion or mutation terms used in standard replicator dynamics.

> Note for reading JiangJun: it does **not** use PRD. It uses the Double Oracle corner with a
> **maximum-entropy** Nash solver, which plays the role PRD plays here — picking one
> equilibrium out of many, in a way that keeps support spread.

### 9. DCH: making it scale

The RL best-response step is slow, and each epoch may relearn what the last one knew. **Deep
Cognitive Hierarchies** fixes the number of levels K in advance and runs **nK processes in
parallel** (level 0 = uniform random). Each process trains one oracle, updates its own
meta-strategy, and periodically saves both to shared disk; it keeps copies of other oracles at
its level and below, refreshed periodically.

U^Π is never stored explicitly. Memory goes from **Kⁿ** payoff-tensor entries to **O(n²K²)**.
The cost: processes work from slightly stale copies, so DCH only *approximates* PSRO — accuracy
traded for scale.

**Decoupled meta-solvers** take this further: they are "essentially sample-based adversarial
bandits" — decoupled regret matching, Exp3 (decoupled Hedge), decoupled PRD — where only the
sampled arm gives feedback, and γ exploration is needed to keep estimates unbiased.

---

## Part III — Experiments

### 10. Setup

Oracles trained with **Reactor** (Retrace(λ) off-policy evaluation, β-LOO policy gradient,
recurrent nets). Two domains:

**First-person gridworld games.** Partial observability: 17 spaces ahead, 10 to each side, 2
behind; 21×20×3 RGB observations. Actions include turning, stepping, and an endless light beam;
an agent tagged twice is teleported to a spawn point. Variants: **laser tag** (1 point per tag),
**gathering** (apples, no tagging), **pathfind** (both score when both reach their
destinations). 1,000 steps per episode.

**Leduc poker.** Six cards (two suits × J/Q/K), one private card each, two betting rounds, at
most two raises per round (2 and 4 chips), one public card after round 1. Illegal moves get a
penalty of the lower payoff bound minus 1 (−14), which makes the game general-sum — so CFR and
exploitability are computed on the *original* game.

### 11. Metric: NashConv

$$\mathrm{NashConv}(\sigma) = \sum_{i=1}^{n} \max_{\sigma'_i} u_i(\sigma'_i, \sigma_{-i}) - u_i(\sigma)$$

The total gain available from each player unilaterally deviating to a best response — distance
from Nash, and in two-player zero-sum the standard **exploitability**.

### 12. Findings

**Ablation: is the meta-strategy needed at execution?** Using only the top-level policy π_{i,10}
gives R₋ = 0.147 / 0.27 / 0.118 on small2–4 — worse than the full mixture's 0.055 / 0.082 /
0.150 on the first two. **The meta-strategy matters at execution, not only in training.**

**How many levels?** On small4: level 3 → R₋ = 0.246; level 5 → 0.156; level 10 → 0.150.
Diminishing returns after about five.

**Versus NFSP in Leduc.** DCH and PSRO converge faster early — plausibly because their
meta-strategy beats fictitious play's uniform one. But the curves plateau, and NFSP reaches
lower exploitability eventually. The paper's explanation is worth remembering: NFSP learns an
accurate mixed average strategy **deep in the tree**, whereas PSRO and DCH mix **at the top,
over whole policies**. Conversely PSRO/DCH do better against *fixed* opponents, because their
oracles are trained to exploit them — framed as NFSP computing a safe equilibrium versus
PSRO/DCH computing a **robust counter-strategy**.

**Best meta-solver:** decoupled replicator dynamics, then decoupled regret matching, then Exp3.
Best γ was 0.4 for minimising NashConv but 0.1 for exploitation — the two objectives want
different exploration.

---

## Part IV — Reading it critically

### 13. Limitations

The paper has no dedicated limitations section. What it concedes in passing:

- DCH trades convergence accuracy for scalability, and plateaus higher than NFSP in two-player
  Leduc, plausibly from asynchronous updates.
- Hyperparameter tuning for DCH was limited by resource cost; the learning rate is the most
  sensitive parameter by far.
- Equilibrium-based responses overfit to a particular equilibrium in n-player or general-sum
  games — which is the motivation for γ, not a solved problem.

**Future work** they name: diversity among oracles via policy-dissimilarity penalties (this is
the line Diverse-PSRO and DPP-PSRO later took up), general response-graph topologies, opponent
modelling, fast online adaptation, and transferable oracles via successor features.

### 14. Scale, in context

These are 2017 experiments: gridworlds and Leduc poker, not Go or Xiangqi. The *ideas*
generalised; the evidence here is small-scale. When JiangJun applies PSRO to a 10¹⁵⁰-complexity
perfect-information game with 90 V100s, that is a substantial extrapolation from what this
paper demonstrated.

---

## Part V — What it means for your project

### 15. Reading JiangJun through this paper

| JiangJun | PSRO equivalent |
|---|---|
| Populationer | the meta-game Π and its meta-solver |
| max-entropy Nash solver | the meta-strategy solver, at the Double Oracle corner |
| sampling opponents from top-n by Nash weight | sampling π₋ᵢ ~ σ₋ᵢ |
| MCTS Actor | the **oracle** — the RL best-response step |
| evicting the lowest-weight agent | not in PSRO; a practical memory bound JiangJun adds |

Seeing this makes JiangJun's contribution clearer and smaller than its abstract suggests:
**PSRO with MCTS as the oracle, applied to a perfect-information game.** That is a legitimate
contribution — it is the novelty they claim — but the machinery is 2017's.

### 16. The idea most worth stealing: JPC

Your project has **exactly the problem JPC measures**, and does not currently measure it.

Your agents are trained once each, with one seed. The Henderson et al. critique you cite is
about precisely this. JPC gives you a concrete, cheap instrument: train a condition with **D
seeds**, then build the D × D matrix of cross-seed pairings and report R₋.

In your single-agent-strength setting the natural adaptation is: does an agent trained with
seed A perform as well against opponents from seed B's run as against its own? A large R₋ would
say your Elo numbers are partly measuring *which run you happened to keep*, which is the
strongest version of the variance objection a reviewer can make — and you would have measured
it rather than waited for them to raise it.

### 17. Why your project cannot simply adopt PSRO

Worth stating in your related work. PSRO needs the **oracle step** — training a fresh best
response per epoch — which at JiangJun's scale meant 78 GPUs generating self-play. At one
laptop GPU, one PSRO epoch is already beyond budget. Your design holds training fixed and
varies the *decision function* instead, which is a different and cheaper question.

---

## Related reading in this folder

- [`jiangjun-breakdown.md`](jiangjun-breakdown.md) — PSRO + MCTS applied to Xiangqi
- [`spinning-tops-czarnecki-2020.md`](spinning-tops-czarnecki-2020.md) — why populations are
  needed in the first place
