# 02 — Measurement and instruments

How each number in this project is produced, what it assumes, and how precise it actually is.

---

## 1. The Elo instrument

### Model
The expected score of A against B with ratings R_A, R_B:

$$E_A = \frac{1}{1 + 10^{(R_B - R_A)/400}}$$

Ratings are **fitted** to the whole round-robin score matrix by iterative maximum likelihood,
not updated game-by-game as in a live ladder. A score counts a win as 1, a draw as ½, a loss
as 0.

### Three assumptions, each of which this project has had to confront

1. **Transitivity.** Elo compresses all pairings onto one axis, so it cannot represent
   rock-paper-scissors structure. If A beats B, B beats C and C beats A, the fit reports three
   similar ratings and the cycle disappears. Mitigation: the full head-to-head matrix is
   reported alongside the ratings, never the ratings alone.
2. **A single latent strength per agent.** Deterministic agents violate the spirit of this:
   their result against a given opponent from a given opening is a constant, not a draw from a
   distribution. This is why openings are randomised.
3. **Pool-relativity.** The fit is invariant to adding a constant to every rating. A pool is
   therefore centred by convention (1500) or anchored to a known agent. **Two ratings from two
   different pools are not comparable.** In this project `Minimax_d2` reads 1523.6, 1460.3,
   1584.5 and 1473.7 in four separate pools — the same agent, four numbers.

### Anchoring
With a fixed-depth engine in the pool, the whole scale is translated so the engine sits at an
assigned rating. Differences are untouched; only the origin moves. This converts a
pool-relative number into an absolute one — **and inherits whatever uncertainty attaches to the
engine's assigned rating**, which must be stated with the depth and hardware it was measured
at. The current value is a placeholder.

### Precision
The 95% interval comes from the delta method: the standard error of the score is propagated
through the logistic mapping,

$$\mathrm{SE}(p) = \sqrt{\frac{p(1-p)}{n}}, \qquad \mathrm{CI}_{95} = 1.96 \cdot \frac{400}{\ln 10} \cdot \frac{\mathrm{SE}(p)}{p(1-p)}$$

Roughly ±40 Elo at 400 games per agent, ±70–100 at 80–100. **n is the number of *independent*
games.** The formula cannot detect that its games were duplicates; only the protocol can
guarantee they were not.

## 2. Move-prediction accuracy

On the held-out test split, disjoint at whole-game level: how often does the network's
highest-probability legal move equal the move the human master played? Reported raw over all
2,086 actions, legality-masked top-1 and top-3, and broken down by game phase.

Elo measures strength; this measures *what was learned*. They can diverge, and the divergence
is informative: the imitation network matches 61.8% of master moves in the opening but only
31.7% in the endgame — the behaviour imitation-learning theory predicts, where coverage thins.
(Measured on the deduplicated split; the earlier figures of 63.2% and 32.3% came from a split
that leaked 36.9% of its test positions into training.)

**It is not a measure of move quality.** A move the master did not play may be equally good or
better. It measures agreement with a demonstrator, which is the construct imitation learning
actually optimises.

## 3. The planned pass@k instrument

Defined in [`../status.md`](../status.md). Two properties make it worth the trouble:

- **It removes the selector.** Best-of-N or voting needs something to pick the answer; if the
  picker fails, a correct candidate is discarded and scored as a failure. pass@k asks only
  whether the candidate was *produced*. To measure a boundary, remove everything that could
  hide it.
- **The verifier is strong.** Pikafish scores any move to centipawn precision, so "was this
  move good?" has a defensible answer. The paper this design is modelled on had to spend a
  subsection defending its verifier against guessing; this project does not.

The low-variance estimator worth borrowing: sample n ≥ k candidates once, count c correct, and
compute pass@k for every k ≤ n from the same pool, rather than re-sampling per k —

$$\mathrm{pass@}k = \mathbb{E}\left[1 - \binom{n-c}{k} \Big/ \binom{n}{k}\right]$$

## 4. Cost

Wall-clock per pairing and GPU-hours per condition, recorded per pair in the run's
`pairs.jsonl`. Reported because "which paradigm is strongest" is not decision-relevant without
what it cost; a method that wins by consuming thirty times the compute has not won the
practitioner's question.

## 5. Instrument integrity: three failures and what they teach

Every one of these produced plausible, publishable-looking numbers.

| Failure | How it was caught | The general lesson |
|---|---|---|
| The head-to-head matrix stored win rate in one half and score in the other, so a drawing agent read as losing everything | an agent whose row was all `0.0` had a score column of `0.540` — the two disagreed | **cross-check an instrument against a second quantity it must agree with** |
| Deterministic agents replayed one game; n=100 carried the information of n=2 | `avg_plies` was exactly `51.5`, the mean of 51 and 52 | **suspicious regularity is evidence**; a round number where noise belongs is a finding |
| A validity check passed on a LaTeX file whose cross-references had all silently vanished, because the remaining labels still resolved | counting floats that were *referenced*, not just defined | **a check that can pass while the thing is broken is the dangerous kind** |

Two further cautions, from checkers that raised false alarms: one treated an escaped `\%` as a
comment and truncated the line; one matched the author's name inside "Philosophic**al Ma**gazine"
because PDF extraction had dropped a space. **A checker that cries wolf gets ignored, which is
worse than having none.**

## 6. What is measured versus what is claimed

| Claim in the paper | Instrument | Honest strength |
|---|---|---|
| paradigm ranking | fitted Elo, one pool | pending the joint round-robin; current tables are not mutually comparable |
| imitation pretraining degrades RL | Elo difference within one pool | supported: non-overlapping intervals in `exp1` |
| search is the only lever that moved strength | Elo differences across levers | directional; the MCTS–IL interval overlap, so "no separation" is the defensible wording |
| distance to engine strength | anchored Elo | supported in direction; the magnitude depends on the anchor's assigned rating |
