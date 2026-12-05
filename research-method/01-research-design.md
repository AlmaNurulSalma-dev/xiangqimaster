# 01 — Research design

> Methodology documents for the research-methods course. Index:
> [`README.md`](README.md). The engineering specifications live in
> [`../docs/`](../docs/); the research questions and hypotheses in
> [`../research/03_research_framework.md`](../research/03_research_framework.md).

---

## 1. Design type

A **controlled comparative experiment**, conducted in a simulation environment.

It is experimental rather than observational: the researcher assigns the condition (which
decision function plays) rather than observing conditions that occur naturally. It is
**within-environment** — every condition is measured in the same rule engine, against the same
opponents, under one protocol — which removes between-environment variation by construction
rather than by statistical adjustment.

It is **not** a randomised controlled trial in the clinical sense: there are no human subjects
and no allocation of participants. The randomisation present is over *game openings and
colours*, not over units.

## 2. Unit of analysis

Two levels, deliberately distinguished, because conflating them is how this project once
overstated its precision:

| Level | Unit | Used for |
|---|---|---|
| Primary | **the agent** | the Elo rating and the ranking (RQ1, RQ3) |
| Secondary | **the game** | the score matrix the ratings are fitted from |
| Tertiary | **the position** | move-prediction accuracy and the planned pass@k analysis |

A game is the sampling unit for strength. **Games are only independent if they differ**, which
is the direct reason opening randomisation exists (see §6).

## 3. Variables

### Independent variable
**The decision function** — the procedure mapping an encoded position to an action. Levels:

`random` · `minimax_d1` · `minimax_d2` · `minimax_d3` · `il_human` · `ppo_scratch` ·
`il_then_ppo` · `mcts_v2` · `distill_small` · `distill_big` · `pikafish_d8`

The levels are not arbitrary: they are one per **source of the learning signal** (none,
hand-written evaluation, human games, own experience, human-then-own, own-plus-search, engine
labels, full engine). Search depth and network size are *within-level* manipulations, not
separate levels.

### Dependent variables

| | Operationalisation |
|---|---|
| **Primary: playing strength** | Elo fitted by maximum likelihood from a colour-balanced round-robin score matrix, reported with a 95% confidence interval by the delta method, anchored to a fixed-depth engine |
| Secondary: policy quality | top-1 and top-3 move-prediction accuracy on the held-out test split, legality-masked and unmasked, broken down by game phase |
| Secondary: cost | wall-clock and GPU-hours per condition |

### Controlled variables
Held identical across every condition: the rule engine, the 2,086-move action space and legal
masking, the 14×10×9 side-to-move-relative encoding, the policy–value architecture, the
opponent pool, the 300-ply cap, colour balancing, the random seed, and the number of games per
pairing.

### Known confounds not fully controlled
Stated here rather than buried: **training budget is not equalised across paradigms in units of
computation** — it is matched in self-play environment steps for the RL conditions, while
imitation consumes a fixed corpus and minimax consumes none. A result is therefore "at this
budget", not "at equal compute". See [`03-validity.md`](03-validity.md).

## 4. Operationalisation: turning constructs into measurements

This is the step a methods examiner looks for, so it is set out explicitly.

| Construct | Measured as | Why this and not something else |
|---|---|---|
| "plays better" | Elo from head-to-head results | transitive-by-construction summary of pairwise outcomes; comparable within a pool |
| "how much better, absolutely" | Elo anchored on a fixed-depth engine | a pool-relative number means nothing outside its pool |
| "has learned human play" | top-k move agreement with master games on held-out positions | strength alone cannot distinguish *what* was learned |
| "search adds skill rather than selecting" | move-level pass@k against an engine-approved-move criterion | planned; see [`../status.md`](../status.md) |

**A measurement that does not discriminate is not a measurement.** When two distillation
networks drew 100 of 100 games, the score matrix carried no information about them; the fix was
to the protocol, not the statistics.

## 5. Sampling

- **Positions and games (corpus).** Not a random sample of all Xiangqi: a convenience sample of
  published tournament records, 109,421 unique games retained of 141,556 collected (200 failed
  the length filter; 31,935 were duplicate copies the two archives shared). The population it
  generalises to is *recorded competitive human play*, not casual or online play. The corpus is
  deduplicated on the canonical move sequence **before** splitting 80/10/10 with a fixed seed,
  so the parts are disjoint by content and not merely by game identity.
- **Evaluation games.** The round-robin is a **census of pairings**, not a sample: every agent
  meets every other. Sampling occurs *within* a pairing, over openings and colours.

## 6. Randomisation and balancing

- **Colour.** Alternated within each pairing, so Red's first-move advantage cancels.
- **Openings.** Six uniformly random legal plies begin each game. Without this, deterministic
  agents replay one game per colour: a 100-game match was found to contain **two** distinct
  games, repeated fifty times each. The games were not independent and the interval computed
  from n=100 was overstated roughly sevenfold.
- **Opening pairing.** The two games of a colour-balanced pair share the *same* opening, so no
  agent is handed a favourable opening its opponent never sees.
- **Seeds.** Fixed and recorded per pairing, so a run is reproducible.

## 7. Comparison strategy

Each learned condition is read against two reference points, which is what makes the numbers
interpretable:

- a **floor** (`random`) — an agent that cannot beat it is not functioning;
- a **ceiling** (`pikafish_d8`) — gives the scale an external meaning and makes the remaining
  gap reportable rather than invisible.

`minimax` additionally serves as a **learning-free control**: it uses no data and no training,
so every learned agent can be expressed as a gain or loss relative to a system that learned
nothing.

## 8. What this design can and cannot support

**Can:** a ranking at a stated budget; the direction and size of the imitation-pretraining
effect; which of several levers moves strength; the distance to an engine.

**Cannot:** claims about behaviour at larger scale; claims about Xiangqi's intrinsic ceiling;
claims that one paradigm is better *in general*. Every conclusion is indexed to the scale
reported in [`04-data-management.md`](04-data-management.md) §5.
