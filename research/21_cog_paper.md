# Benchmarking Four Artificial-Intelligence Paradigms in Xiangqi: A Controlled and Reproducible Comparison

@META Alma Nurul Salma (诺艾玛) · Student ID L25020007 · Nanjing Xiaozhuang University (南京晓庄学院)
@META A controlled benchmarking study · November 2026

@ABSTRACT
Computer game playing has produced four fundamentally different and historically successful families of artificial intelligence: adversarial tree search, supervised imitation of human experts, self-play reinforcement learning, and the hybrid of Monte Carlo tree search with a learned neural network. Each family has been demonstrated separately and on different games, which makes the published results difficult to compare: the domain, the network architecture, the amount of data and the amount of computation all differ simultaneously. This paper presents a controlled study that removes those confounds. All four paradigms are implemented on a single domain, Xiangqi (Chinese chess), using one shared board representation, one shared action space, one shared neural architecture and one shared evaluation league, so that the only variable that changes is the learning algorithm itself. The paper describes the completed system, the three datasets and their processing, the experimental protocol, the results obtained to date, and the computational limits of a single-laptop research setting. Of the five interventions tried in order to raise playing strength, only the presence of search at decision time produced a change distinguishable from noise.

@KEYWORDS Xiangqi, Chinese chess, game artificial intelligence, Monte Carlo tree search, imitation learning, reinforcement learning, benchmarking, reproducibility

---

## I. INTRODUCTION
### A. Background


The history of artificial intelligence in board games is, in effect, a history of four competing answers to a single question: how should a machine decide what to do next? The first answer was explicit search. Shannon formalised the idea that a machine could play chess by enumerating continuations and evaluating the resulting positions with a hand-written function [1], and Knuth and Moore later showed that large parts of that enumeration can be skipped without changing the result, which made the approach practical [2]. This line of work culminated in Deep Blue, the system that defeated the reigning world chess champion using highly optimised search and a human-engineered evaluation function [3].

The second answer was to learn from people. Rather than specifying what a good move is, a network is trained to reproduce the moves that strong human players actually chose. The technique originates in behaviour cloning for autonomous driving, where a network was trained to imitate a human driver's steering [4], and it is now a standard first stage in game-playing systems; a survey of the field describes both its appeal and its central weakness, namely that a cloned policy degrades once it reaches states the demonstrator never visited [5]. That weakness was characterised formally as a compounding-error problem caused by the mismatch between the training distribution and the distribution the learned policy itself induces [6].

The third answer was to discard human data and let the system discover strategy by trial and error. Modern policy-gradient methods made this practical at scale, with Proximal Policy Optimization (PPO) becoming the default algorithm because it is comparatively stable and simple to tune [7]. Self-play reinforcement learning of this kind reached professional human level in domains far less structured than board games, including real-time strategy [8].

The fourth answer combines the previous two. AlphaGo paired a network trained on human games with Monte Carlo tree search and defeated a professional Go player [9]. AlphaGo Zero then removed the human data entirely, learning from self-play alone [10], and AlphaZero generalised the same algorithm to chess and shogi [11]. The search component of these systems derives from Monte Carlo tree search as introduced by Coulom [12] and given its bandit-based selection rule by Kocsis and Szepesvári [13], with the broader design space catalogued in a survey of the field [14].

### B. The problem, and where it comes from


The four paradigms above are rarely compared against one another. They are compared against *humans*, or against the previous state of the art in whatever domain the authors chose. This matters because the published demonstrations differ along several axes simultaneously. AlphaZero is reported on chess, shogi and Go with a large residual network and thousands of accelerators [11]; PPO is reported on continuous-control benchmarks and video games [7]; behaviour cloning is reported on driving and robotics [5]. A practitioner who asks the straightforward engineering question — *given one game and a fixed amount of compute, which of these four should I build?* — cannot answer it from the literature, because no two of those results share a domain, an architecture, or how much compute was used.

This is not a hypothetical concern. It is a documented methodological problem in reinforcement learning: Henderson *et al.* showed that reported performance differences in deep reinforcement learning are frequently attributable to implementation details, random seeds, and evaluation choices rather than to the algorithms being compared, and they argued explicitly for controlled, shared-codebase comparisons with reported variance [15]. The present project is a direct response to that argument, applied to a domain in which it has not yet been done.

### C. Aim


To produce a controlled, reproducible and analysed answer to the question of which artificial-intelligence paradigm plays Xiangqi best under a fixed and honestly reported amount of compute, and to deliver the evaluation league as a reusable research artefact.

### D. Research questions


**RQ1 — Ranking.** When the domain, the state representation, the action space, the network architecture and the evaluation protocol are held constant, how do adversarial search, imitation learning, self-play reinforcement learning, and Monte Carlo tree search with a learned network rank against one another on a single Elo scale?

**RQ2 — The imitation effect.** Does initialising self-play reinforcement learning from an imitation-learned policy improve the final agent relative to learning from random initialisation, or does it constrain it? The literature motivates both outcomes: imitation gives a strong starting policy [5], but it also imposes the demonstrator's distribution, which can be a liability once the policy departs from it [6].

**RQ3 — The binding constraint.** When an agent stops improving, which factor is responsible: the depth of search, the capacity of the network, the quality or quantity of the training data, or the learning algorithm itself?

### F. Contributions


This work makes four contributions.

1. A single reproducible codebase in which four distinct AI paradigms play the same game through the same interfaces, so that differences in measured strength are attributable to the algorithms rather than to the surrounding engineering.
2. An evaluation league for Xiangqi that reports relative Elo with confidence intervals, anchored where possible to an open-source engine, together with a held-out move-prediction accuracy metric.
3. An empirical finding, obtained from four independent ablations, that at the scale available to a single-laptop researcher the binding constraint on strength is model capacity and the amount of training data rather than the choice of algorithm.
4. An open artefact — a rules engine, three documented datasets, trained checkpoints, and an interactive demonstrator — intended for reuse by subsequent students.

## II. RELATED WORK AND THE RESEARCH GAP
Each work below is summarised for the point it contributes to this project.

### A. Work on the individual paradigms

**Adversarial search.** Shannon established the minimax formulation for games [1]; Knuth and Moore analysed alpha-beta pruning and quantified the savings it provides [2]; Campbell *et al.* documented Deep Blue, showing that search plus a hand-engineered evaluation was sufficient to beat the human world champion [3]. *Useful point for this project:* this paradigm needs no data and no training, so it provides a learning-free control condition against which every learned agent can be measured.

**Imitation learning.** Pomerleau demonstrated behaviour cloning by training a network to copy a human driver [4]; Hussein *et al.* survey the methods and their failure modes [5]; Ross *et al.* formalised the distribution-shift problem and proposed an iterative correction [6]. *Useful point:* imitation is cheap and strong in states resembling the training data, but theory predicts degradation in unfamiliar states — a prediction that the endgame results in Section VII-C appear to confirm.

**Self-play reinforcement learning.** Sutton and Barto give the formal framework [17]; Schulman *et al.* introduced PPO, the clipped-objective policy-gradient method used here [7]; Vinyals *et al.* showed self-play reaching grandmaster level in a far less structured domain [8]. *Useful point:* self-play needs no human data but is sample-hungry, which makes it the paradigm most sensitive to limited compute.

**Monte Carlo tree search with learned evaluation.** Coulom introduced Monte Carlo tree search [12]; Kocsis and Szepesvári supplied the bandit-based selection rule that makes it converge [13]; Browne *et al.* survey the variants [14]. Silver *et al.* combined the search with deep networks in AlphaGo [9], removed the human data in AlphaGo Zero [10], and generalised the method across games in AlphaZero [11]; Schrittwieser *et al.* extended it to a learned model of the environment [21]. *Useful point:* this is the strongest known recipe, but the published versions were trained with thousands of accelerators [11], which is precisely the condition this project cannot reproduce and therefore must measure honestly.

**Methodology.** Henderson *et al.* demonstrated that reported differences between deep reinforcement learning algorithms are often artefacts of implementation and evaluation choices, and recommended controlled comparisons in a shared codebase with reported variance [15]. *Useful point:* this paper supplies the methodological justification for the entire design of this project. Tian *et al.* reimplemented AlphaZero openly and reported the resources required, providing a concrete reference for the compute gap discussed in Section VIII [18].

### B. Work specific to Xiangqi

Li *et al.* introduced JiangJun, a Xiangqi system that addresses non-transitivity in two-player zero-sum games; it is trained on a large corpus of human games and is, to the author's knowledge, the most substantial peer-reviewed Xiangqi learning system to date [19]. *Useful point:* it establishes Xiangqi as a venue for serious machine-learning research and provides a reference for corpus-scale supervised training, but it studies a single method rather than comparing families.

Yilmaz *et al.* describe an AlphaZero-style Xiangqi player combining deep reinforcement learning with Monte Carlo tree search, and report the complexity figures quoted above [16]. *Useful point:* it confirms that the AlphaZero recipe transfers to Xiangqi, and supplies the domain-complexity numbers; again, it evaluates one method.

Chen *et al.* propose Xiangqi-R1, using Xiangqi as a testbed for spatial and strategic reasoning in large language models trained with reinforcement learning [20]. *Useful point:* it shows the research community now treats Xiangqi as a reasoning benchmark rather than a curiosity, which strengthens the motivation; it is nonetheless orthogonal to the classical paradigms compared here.

### C. The gap

{{t:gap}} makes the gap explicit. Every study listed advances one paradigm. None holds the domain, the representation, the architecture and the evaluation fixed while varying the paradigm, and none reports a like-for-like ranking of the four families on Xiangqi together with an analysis of *why* the ranking comes out as it does.

@TABLE gap | Positioning of this project against the literature
| Study | Domain | Paradigms studied | Compares paradigms head to head? | Analyses why one wins? |
|---|---|---|---|---|
| Campbell et al. [3] | Chess | Search | No | No |
| Silver et al. [9], [10], [11] | Go, chess, shogi | MCTS + network (and IL as a stage) | Partly, as ablations within one system | Partly |
| Schulman et al. [7] | Control, video games | Self-play RL | No | No |
| Li et al. [19] | Xiangqi | Supervised + population methods | No | No |
| Yilmaz et al. [16] | Xiangqi | MCTS + network | No | No |
| Chen et al. [20] | Xiangqi | LLM reasoning | No | No |
| **This project** | **Xiangqi** | **All four, shared code** | **Yes** | **Yes, that is the objective** |

**Problem statement.** There is no controlled, reproducible comparison of the four principal game-AI paradigms on a single domain, and consequently no evidence-based guidance on which paradigm to choose, or on what actually limits each one, when resources are constrained.

**Proposed solution.** Implement all four paradigms over one shared Xiangqi environment, one shared state and action representation, and one shared network; evaluate them in a single Elo league with confidence intervals and an engine anchor; and attribute the resulting differences through targeted ablations on search, capacity, data source and amount of training.

---

## III. THE DOMAIN: XIANGQI
### A. Board and objective

Xiangqi, also called Chinese chess, is played on a grid of nine files and ten ranks. Unlike international chess, the pieces occupy the *intersections* of the lines rather than the squares between them, giving ninety playable points. The two sides are Red, which moves first, and Black. The objective is the same as in chess: to checkmate the opposing General. A side that has no legal move loses, so stalemate is a loss rather than a draw.

Two regions of the board carry special rules. A horizontal band across the middle, the *river*, divides the two halves and changes how pieces behave when they cross it. At each end sits a three-by-three *palace*, marked by diagonals, which the General and the two Advisors may never leave. {{f:board}} shows the starting position with these regions highlighted.

@FIG col | board | research/proposal/figures/gfig1_board.png | The Xiangqi board: a 9 x 10 grid of intersections with the river across the middle and a palace at each end, shown in the opening position. Red moves first.

### B. The pieces

There are seven piece types per side. Several correspond closely to chess pieces, which makes the game quick to learn: the chariot is a rook, the horse is a knight, and the soldier is a restricted pawn. Three have no chess equivalent and are the source of most of the tactical difficulty. The general and its two advisors never leave the palace; the elephant moves two points diagonally, is blocked by an occupied midpoint, and may never cross the river; and the cannon moves like a chariot but captures only by jumping exactly one intervening piece.


### C. Why the rules make the problem harder

Three rules in particular raise the computational difficulty relative to chess. The Cannon captures only by jumping over exactly one intervening piece, so the legality and value of a capture depends on the contents of the squares between attacker and target, and that relationship changes with every move anywhere on the file or rank. The Horse is blocked by an adjacent piece, so unlike the chess knight it cannot be treated as a fixed offset table. The Soldier gains a lateral step only after crossing the river, so the same piece type has two distinct movement rules depending on where it stands.

The quantitative consequence is that Xiangqi has a larger branching factor and longer games than chess, and therefore a substantially larger game tree; reported figures place the branching factor near thirty-eight against roughly thirty-five for chess, average game length near ninety-five plies against roughly seventy, and game-tree complexity near 10^150 against roughly 10^123 [16].


---

## IV. DATA: SOURCES AND PROCESSING
Three distinct datasets are used. One is downloaded; two are generated by the project itself. All three are written in the same JSON-lines schema, which records the game outcome and the move sequence, so that a single loading and encoding path serves all of them.


### A. Dataset D1 — the human game corpus

**Provenance.** The human corpus is the publicly released collection *chinese-chess-PGN*, which bundles two independently assembled archives: records from the World Xiangqi Federation, and records from the DPXQ archive associated with the Chinese Xiangqi portal dpxq.com. Both are distributed in standard PGN with ICCS coordinate movetext.


**Processing.** The pipeline executes five stages. **(1) Parse** the movetext, auto-detecting WXF or ICCS notation. **(2) Replay-validate** every game move by move through the project's own rules engine, discarding any game containing an illegal or unparseable move; this both cleans the data and acts as a test of the rules engine itself. **(3) Filter** by length, retaining games between ten and three hundred plies. **(4) Encode** each position into the 14 x 10 x 9 tensor with its policy label (the index of the move played) and value label (the game result). **(5) Split** at the level of whole games, eighty/ten/ten with a fixed seed, so that no position from a training game can appear in validation or test.

**Outcome.** {{t:d1stats}} reports the resulting statistics, all of which are recorded in a committed manifest for reproducibility. A random sample of five hundred games was re-validated independently and all five hundred replayed legally.

@TABLE d1stats | Dataset D1 after processing
| Quantity | Value |
|---|---|
| Games downloaded (WXF + DPXQ) | 41,743 + 99,813 = 141,556 |
| Rejected: illegal | 0 |
| Rejected: shorter than 10 plies | 26 |
| Rejected: longer than 300 plies | 174 |
| Games retained | 141,356 |
| Positions (training examples) | 11,624,921 |
| Split: train / validation / test (games) | 113,084 / 14,135 / 14,137 |
| Split: train / validation / test (positions) | 9,296,810 / 1,165,000 / 1,163,111 |
| Outcomes: Red win / Black win / draw | 53,764 / 39,860 / 47,732 |
| Mean game length | 82.24 plies |
| Spot-check legality (500 games) | 500 / 500 |

### B. Dataset D2 — engine self-play for distillation

**Provenance.** Generated by the project using Pikafish, an open-source UCI Xiangqi engine, playing against itself.


**Processing.** A deterministic engine playing itself would produce the same game repeatedly, so the first six plies of each game are random legal moves to force opening diversity; thereafter both sides are played by the engine at search depth eight. A game terminates on checkmate, stalemate, position repetition, or the ply limit. Each finished game is appended immediately to the output file, which makes a long generation run crash-safe and resumable. Because the output uses the same schema as D1, the identical supervised training code consumes it without modification; the only thing that changes is the teacher.

**Outcome.** Five thousand games were generated in approximately 2.2 hours, yielding roughly 815,000 positions, of which about 59% were draws.


### C. Dataset D3 — MCTS self-play replay buffer

Generated by the agent itself while method M4 trains. During each self-play game the agent records the encoded position, the normalised visit-count distribution over legal moves, and the final result from that position's perspective. Twenty iterations of twenty-five games produce a buffer of approximately 269 MB, which is persisted to disk between training sessions; Section VII-E reports what happened when it was not.

**Note on PPO.** Method M3 also generates experience by self-play, but it is consumed immediately by the on-policy update and is not retained as a dataset, so it is not counted among the three.

---

## V. SOLUTION BLUEPRINT
### A. System overview

The system is organised as a single substrate shared by every agent. Only the decision procedure between "encoded position" and "chosen action" differs between paradigms. This is the structural device that makes the comparison controlled, and it follows directly from the methodological recommendation of Henderson *et al.* [15].

{{f:framework}} shows the apparatus as a whole: one shared engine, action space and policy-value network feed four interchangeable decision functions, and every agent is rated on a single Elo scale by a colour-balanced round robin anchored to an engine.

Concretely, the substrate is five modules. The *environment* implements the rules and generates legal moves. The *action space* assigns every geometrically possible move a fixed index. The *encoder* turns a position into a tensor. The *network* maps that tensor to a move distribution and a scalar evaluation. The *arena* plays agents against each other and fits ratings. Every agent implements a single interface, `select_move(board) -> action`, and nothing else about an agent is visible to the rest of the system. Adding a fifth paradigm therefore requires implementing one function, which is what makes the league reusable rather than a one-off experiment.

@FIG col | framework | research/proposal/figures/gfig4_framework.png | The controlled apparatus. One shared engine, action space and policy-value network feed four interchangeable decision functions, which are the only variable, and all agents are rated on a single Elo scale by a colour-balanced round robin anchored to Pikafish.

### B. State representation, action space and masking

A position is encoded as a binary tensor of shape 14 x 10 x 9. The ten-by-nine plane matches the board; the fourteen channels are the seven piece types of the side to move followed by the seven piece types of the opponent. Encoding from the perspective of the side to move means the network always "plays Red", which removes the need for a separate side-to-move input and spares the network from having to learn the Red and Black views of the same position separately.

The action space is a fixed list of 2,086 entries covering every geometrically possible move on the board. In any given position only a small subset is legal — about forty-four in the opening. The environment therefore produces a boolean legality mask of length 2,086, and every agent applies it before selecting: illegal logits are set to negative infinity so that their probability after the softmax is exactly zero. The same mask is supplied to the reinforcement-learning trainer, so illegal actions are excluded during learning as well as during play. The probability assigned to any illegal move is therefore exactly zero rather than merely small. This guarantees that no agent can ever propose an illegal move, that no gradient is spent on unplayable actions during training, and that all learned agents face an identical decision problem.


### C. The shared network

Imitation learning, self-play reinforcement learning and Monte Carlo tree search all use the same policy-value network: an input convolution, a tower of ten residual blocks of width sixty-four, and two heads — a policy head emitting 2,086 logits and a value head emitting a scalar in the interval from minus one to one. The network has approximately 1.15 million parameters. Using one architecture for three paradigms is deliberate: it means that any measured difference between them cannot be attributed to the network.


### D. Method M1 — Minimax with alpha-beta pruning

**Definition.** The agent treats the game as a finite zero-sum tree and assumes optimal play by both sides. It expands the tree to a fixed depth, evaluates the leaves with a hand-written function, and propagates values upward by alternating maximisation and minimisation [1]. Alpha-beta pruning discards branches that provably cannot affect the root value [2].

Writing *T*(*s*, *a*) for the position reached by playing *a* in *s*, and *h* for the hand-written evaluation, the value backed up to the root is

@EQ | minimax | <i>V</i><sub><i>d</i></sub>(<i>s</i>) = max<sub><i>a</i> &#8712; <i>A</i>(<i>s</i>)</sub> [ &#8722;<i>V</i><sub><i>d</i>&#8722;1</sub>(<i>T</i>(<i>s</i>, <i>a</i>)) ],&nbsp;&nbsp; <i>V</i><sub>0</sub>(<i>s</i>) = <i>h</i>(<i>s</i>)

with alpha-beta pruning discarding any subtree whose bounds prove it cannot alter the value at the root, which leaves the result unchanged while removing a large fraction of the work [2].

**Configuration.** Depths of one, two and three plies are used. Depth two is the standard opponent in the league. There is no training and no data; the only tunable quantity is depth.


### E. Method M2 — Imitation learning

**Definition.** Supervised learning of a policy from recorded expert decisions. Each position from a human game becomes a training example whose policy target is the move the human played and whose value target is the eventual result of that game [4], [5].

For a sampled position *s*, with the move the human actually played and the eventual game result *z* taken from the mover's perspective, the objective is the sum of a classification term and a regression term,

@EQ | ilos | <i>L</i>(&#952;) = &#8722;log <i>p</i><sub>&#952;</sub>(<i>a</i><sup>h</sup> | <i>s</i>) + ( <i>v</i><sub>&#952;</sub>(<i>s</i>) &#8722; <i>z</i> )<sup>2</sup>

weighted equally. No search is performed at decision time: the agent simply plays the highest-probability legal move.

**Configuration.** Learning rate 10^-3, batch size 512, Adam optimiser, thirty epochs. Because 11.6 million encoded tensors do not fit in memory, positions are encoded lazily by replaying each game on access.


### F. Method M3 — Self-play reinforcement learning with PPO

**Definition.** The agent improves by playing against a copy of itself and adjusting its policy in the direction of outcomes that produced wins, using the clipped surrogate objective of PPO to limit the size of each update [7], [17].

The clipping term is what keeps each update from moving the policy so far that the collected data stop being informative [7].

**Configuration.** Learning rate 3 x 10^-4, 2,048 steps per update, batch size 512, four epochs per update, clipping parameter 0.2, discount 0.99, entropy coefficient 0.01, 500,000 environment steps. Two variants are trained: **M3a** from random initialisation, and **M3b** initialised from the M2 network. The contrast between them is the experiment that answers RQ2.


### G. Method M4 — Monte Carlo tree search with the learned network

**Definition.** Before each move the agent builds a search tree by simulation. The network supplies prior probabilities and a position evaluation, which replaces the random rollouts of classical MCTS [12], [13], [14]; the construction follows AlphaZero [11].

Each edge of the tree stores a visit count *N*, a total value *W*, a mean value *Q* = *W*/*N*, and the network prior *P*. Selection descends by the PUCT rule

@EQ | puct | <i>a</i>* = arg max<sub><i>a</i></sub> [ <i>Q</i>(<i>s</i>,<i>a</i>) + <i>c</i><sub>puct</sub> <i>P</i>(<i>s</i>,<i>a</i>) &#8730;( &#931;<sub><i>b</i></sub> <i>N</i>(<i>s</i>,<i>b</i>) ) / ( 1 + <i>N</i>(<i>s</i>,<i>a</i>) ) ]

which trades the value already measured against the prior weighted by how little the edge has been explored [13], [14]. Crucially, the leaf is scored by a single network evaluation rather than by a random rollout, which is the substitution that made the method effective in AlphaGo [9].

**Configuration.** Exploration constant 1.5; one hundred simulations per move during training and forty-eight in the live demonstrator; Dirichlet noise with alpha 0.3 and weight 0.25 at the root during self-play; visit-count sampling for the first thirty plies to maintain diversity. Training runs for twenty iterations of twenty-five self-play games, with two network epochs per iteration, warm-started from the M2 checkpoint.


@TABLE axes | The four paradigms span two design axes
| | Knowledge is hand-written | Knowledge from human data | Knowledge from self-play |
|---|---|---|---|
| **No search at decision time** | — | M2 Imitation learning | M3 PPO self-play |
| **Search at decision time** | M1 Minimax | M4, warm-started from M2 | M4 MCTS + network |

### H. Reference points

Two non-paradigm agents bound the scale. A **random legal-move player** is the floor; any agent that fails to beat it decisively is not functioning. **Pikafish**, a strong open-source UCI Xiangqi engine, is the ceiling and is also used as a teacher in a distillation study and as the position evaluator in the demonstrator.

### I. Implementation and reproducibility

The system is written in Python with PyTorch, and reinforcement learning uses the maskable PPO implementation of the Stable-Baselines3 contributed library. Three properties were designed in deliberately. First, *determinism where it matters*: the dataset split is seeded and its statistics are recorded in a committed manifest, so the corpus can be rebuilt exactly. Second, *interruptibility*: every trainer checkpoints within an epoch as well as between epochs and can resume, because a single laptop cannot be relied upon to run for days uninterrupted; the MCTS trainer additionally persists its replay buffer, for the reason given in Section VII-E. Third, *testability*: 224 automated tests cover the environment, the data pipeline, the models, the agents, the trainers and the evaluation code, and the replay-validation of 141,356 recorded human games doubles as a large-scale conformance test of the rule engine itself.

---

## VI. EXPERIMENTAL DESIGN AND EVALUATION PROTOCOL
### A. Primary metric: relative Elo from a round-robin league

Agents are evaluated by playing a complete round robin and converting the resulting score matrix into Elo ratings [22]. Ratings are *relative*: the pool is anchored at 1500, so a number is meaningful only against the other agents in the same tournament, and never as an official human rating. Every reported rating carries a 95% confidence interval, following the recommendation that variance be reported rather than suppressed [15]. Colour is alternated so that no agent benefits from moving first. Ratings are fitted so that the expected score between two agents follows the logistic relation

@EQ | elo | <i>E</i><sub>A</sub> = 1 / ( 1 + 10<sup>(<i>R</i><sub>B</sub> &#8722; <i>R</i><sub>A</sub>)/400</sup> )

and a 95% confidence interval is reported for every rating [22].

### B. Secondary metric: held-out move-prediction accuracy

Elo measures playing strength but not what a network has learned. A second metric therefore measures how often the imitation network predicts the move a human master actually played, on the test split, which is disjoint from training at the level of whole games. Both the raw top-one accuracy over all 2,086 actions and the legality-masked top-one and top-three accuracies are reported, and results are broken down by game phase.

### C. Controls

Four controls keep the comparison fair: a single rules engine and action space for all agents; a single network architecture for all learned agents; a matched number of self-play steps where two learning methods are compared; and a fixed random seed with the split recorded in a committed manifest.

### D. The studies

Six studies have been completed, each targeting a specific question; Section VII reports each in turn.


### E. Threats to validity

Three are acknowledged. *Scale*: all conclusions hold at the scale of Section VIII and may not extrapolate. *Anchoring*: Elo is comparable within a tournament, not across tournaments, so cross-study comparisons in this paper are made only where agents appeared in the same league. *Sample size*: the later leagues use 80 to 100 games per agent, which yields confidence intervals of roughly 70 to 100 Elo; differences smaller than that are not claimed as significant.

---

## VII. RESULTS OBTAINED SO FAR
### A. Ranking (RQ1)

{{f:elomain}} gives the main league, a five-agent round robin. Monte Carlo tree search over the learned network is the strongest paradigm at 1691 Elo, ahead of imitation learning at 1597, minimax at 1460, imitation-initialised PPO at 1452, and the random floor at 1300. {{f:eloeng}} repeats the exercise with the engine included, which places all learned agents on a scale that has an external reference: Pikafish at search depth eight reaches 2062, roughly 570 Elo above the best project agent in that league.

@FIG col | elomain | research/figures/paper/p13_elo_main.png | Main league: relative Elo of the four paradigms with 95% confidence intervals, from a colour-balanced round robin anchored at 1500.

@FIG col | eloeng | research/figures/paper/p14_elo_engine.png | Engine-anchored league. Including Pikafish at search depth eight places every learned agent on a scale with an external reference and exposes a gap of about 570 Elo.

### B. The imitation effect (RQ2)

The result here was contrary to expectation and is the most interesting finding so far. In the separate seven-agent round robin of study S1, which included every PPO variant and is therefore anchored differently from the five-agent league above, imitation learning *alone* scored 1689 Elo, while every self-play variant scored between 1444 and 1526 — including the variants initialised from the imitation network. Self-play at the scale used here did not improve on imitation; in the self-play-opponent configuration it actively degraded it. The explanation consistent with the literature is sample efficiency: policy-gradient self-play is known to require very large numbers of environment interactions [7], [8], and 500,000 steps is several orders of magnitude below what the landmark results used [11], [18]. The honest conclusion at this stage is therefore not "self-play is inferior" but "self-play is not competitive at this scale", which is exactly the kind of claim this project is designed to make precisely.

### C. What the network learned

The imitation network's accuracy varies sharply by game phase. After masking illegal moves it predicts the human's exact move 63.2% of the time in the opening but only 32.3% in the endgame; unmasked, the overall figure is 34.3%. This is the behaviour the imitation-learning literature predicts: the opening is a comparatively small, heavily repeated region of the state space that is well covered by the demonstrations, whereas endgames are long-tailed and tactical, and performance degrades where coverage thins [5], [6].


### D. The binding constraint (RQ3)

Four separate interventions were attempted to push strength higher, and none produced a significant gain.

1. **More search.** Increasing the MCTS simulation count eightfold, from 100 to 800 per move, did not improve the score against the network baseline. This ablation used twenty games per setting, so it establishes the absence of a large effect rather than the absence of any effect; it is scheduled for repetition at a larger sample.
2. **More capacity.** Quadrupling the network from 1.15 M to 4.85 M parameters produced a 43-Elo change within the same tournament, well inside the 95% confidence interval of roughly 78 Elo.
3. **A stronger teacher.** The engine-distilled network reached 1502 Elo against 1490 for the human-taught network in the same league — statistically indistinguishable — and its move-prediction accuracy plateaued at about 13.6% against 34.3% for the human-taught network on the same unmasked metric.
4. **More training.** Validation top-one accuracy rose from about 26% to about 34% over the first two-thirds of training and then stopped improving, so the remaining epochs added capacity utilisation rather than skill.


Four independent levers converging on the same ceiling is the signature of a shared upstream constraint rather than four separate algorithmic limits. The interpretation adopted here is that at this scale the system is limited by model capacity in combination with the volume of training signal that the available compute can deliver — a relationship that has been characterised quantitatively in other domains, where model size and data must be scaled together for either to help [23], [24]. It is important to state what this does *not* claim: it does not claim that Xiangqi has an intrinsic 1690 ceiling, only that this scale does.

### E. A methodological finding

During the first MCTS training run the replay buffer was discarded each time training was resumed after an interruption. The agent regressed from 1703 to 1582 Elo. After the buffer was made persistent and a best-checkpoint criterion was added, a retrained agent recovered to 1691. These three figures come from separate tournaments but from an identical opponent pool and anchor, so the comparison between them is legitimate. The regression was therefore caused by the training infrastructure, not by the algorithm. This is a small, concrete instance of precisely the phenomenon Henderson *et al.* warned about [15], and it is reported because it would otherwise have been silently attributed to the method.

### F. Why the top agent leads

Section VII-D asks what limits a given paradigm from improving further; a separate question is which single factor contributes most to better performance in the first place. The five interventions listed above, plus one comparison across paradigms rather than within one, answer it from measurements already reported. In the same five-agent round robin, Monte Carlo tree search over the learned network reached 1691 Elo against imitation learning's 1597, a 94-Elo gap, with the engine, encoding, network and protocol held identical between them ({{f:elomain}}).

{{f:levers}} places these five outcomes on one scale. Items 1 through 4 cluster near zero, each one within or close to its own confidence interval; item 5 is an order of magnitude larger than any of them. Of everything tried so far, only the presence of search at decision time produced a change large enough to be distinguishable from noise. This is reported as the finding the measurements support, not as the only factor that could matter: the search-depth ablation (item 1) used twenty games per setting and is scheduled for repetition at a larger sample, and none of the five interventions has yet been repeated at the larger scale now available, so a lever that was flat at this scale is not thereby shown to be flat at every scale.

@FIG col | levers | research/figures/paper/p23_levers.png | What moved the needle. Elo change from each lever tried, holding everything else fixed. Network capacity and teacher strength are each within their own confidence interval; adding search at decision time is not.

### G. What the recent literature says, and what is still open

The same pattern has just been reported independently, at a much larger scale. Braun trained a self-play chess agent under a stated compute limit and found that raising the search depth alone lifted a policy-only agent from 1658 to 3251 Elo, a gain of about 1593 points from search with the network held fixed [25]. That a 94-Elo gap at this project's scale and a 1593-Elo gap at a much larger one point the same way is read here as corroboration, not proof at every scale, since the two studies differ in game, network and scale.

The literature also contains a genuine counter-case, and it is reported rather than set aside. Chen *et al.* trained a Xiangqi agent to a reported top-0.1%-of-human-players level using supervised learning followed by reinforcement learning and no search at all [26]. The amount of training behind their result is substantially larger than this project's. The honest reading is that search is the lever that helped *at this project's scale*; whether a searchless agent can reach the same strength here once trained at a comparable scale to Chen *et al.*'s is an open question this project has not yet tested, not one it can rule out.

**A standing limitation, stated plainly.** Every result in this paper, including everything in this section, was produced on a single consumer laptop GPU (Section VIII-A). None of it has yet been run on the larger server now available.

---

## VIII. COMPUTATIONAL CONSTRAINTS
### A. The available hardware

All results reported in this paper were produced on a single consumer laptop. Sustained training caused thermal throttling, which was managed by training in cooled bursts with reduced batch sizes and worker counts. Since this work was first drafted, access to a server with two workstation-class GPUs has become available, intended specifically for the next steps listed in Section VII-G. No result in this paper has been produced there yet; every number above remains a single-laptop result, and the server is reported here as a resource now available, not as something already used.


### B. The scale gap

This project's scale sits beside the published landmark systems, and beside the server now available, as follows. AlphaZero used five thousand first-generation tensor processing units to generate self-play games together with sixty-four second-generation units for training [11]; an open reimplementation reported on the order of two thousand GPUs [18]. Moving from one laptop GPU to two workstation GPUs narrows that gap by less than one order of magnitude; it does not close it. The gap to the landmark systems remains three to four orders of magnitude in accelerators, before accounting for duration, even once the new server is in use.


### C. What this means for the project

Two consequences follow, and both are stated plainly rather than hidden. First, **AlphaGo-level or engine-level play is not an achievable target for this thesis.** Reaching it would require resources of a different order, and claiming otherwise would be dishonest. Second, and more constructively, **this does not invalidate the research question.** The contribution is not "the strongest Xiangqi agent"; it is "a controlled comparison and an attribution of what limits each paradigm, measured rigorously at a stated scale." A result of the form "at scale B, paradigm X dominates paradigm Y, and the binding constraint is Z" is scientifically meaningful and is exactly what the literature currently lacks [15]. The scale used is therefore reported as a parameter of the study rather than apologised for as a weakness.

---

## IX. CONCLUSION AND EXPECTED CONTRIBUTIONS
**Scientific.** The first controlled, like-for-like comparison of the four principal game-AI paradigms on Xiangqi, with an explicit attribution of what limits each one, addressing a methodological gap that has been argued for in the literature but rarely executed [15].

**Domain.** An addition to the small body of Xiangqi AI research [16], [19], [20], in a game whose complexity exceeds that of chess [16] but which remains comparatively unstudied.

**Practical.** Reusable artefacts: a validated rules engine, three documented datasets with a reproducible build, trained checkpoints, an evaluation league, and a demonstrator. A subsequent student can add a fifth paradigm by implementing a single interface.

---

## REFERENCES
[1] C. E. Shannon, "Programming a computer for playing chess," *Philosophical Magazine*, vol. 41, no. 314, pp. 256–275, 1950.

[2] D. E. Knuth and R. W. Moore, "An analysis of alpha-beta pruning," *Artificial Intelligence*, vol. 6, no. 4, pp. 293–326, 1975.

[3] M. Campbell, A. J. Hoane Jr., and F.-h. Hsu, "Deep Blue," *Artificial Intelligence*, vol. 134, no. 1–2, pp. 57–83, 2002.

[4] D. A. Pomerleau, "Efficient training of artificial neural networks for autonomous navigation," *Neural Computation*, vol. 3, no. 1, pp. 88–97, 1991.

[5] A. Hussein, M. M. Gaber, E. Elyan, and C. Jayne, "Imitation learning: A survey of learning methods," *ACM Computing Surveys*, vol. 50, no. 2, art. 21, 2017.

[6] S. Ross, G. J. Gordon, and J. A. Bagnell, "A reduction of imitation learning and structured prediction to no-regret online learning," in *Proc. 14th Int. Conf. Artificial Intelligence and Statistics (AISTATS)*, PMLR vol. 15, pp. 627–635, 2011.

[7] J. Schulman, F. Wolski, P. Dhariwal, A. Radford, and O. Klimov, "Proximal policy optimization algorithms," arXiv:1707.06347, 2017.

[8] O. Vinyals *et al.*, "Grandmaster level in StarCraft II using multi-agent reinforcement learning," *Nature*, vol. 575, pp. 350–354, 2019.

[9] D. Silver *et al.*, "Mastering the game of Go with deep neural networks and tree search," *Nature*, vol. 529, no. 7587, pp. 484–489, 2016.

[10] D. Silver *et al.*, "Mastering the game of Go without human knowledge," *Nature*, vol. 550, no. 7676, pp. 354–359, 2017.

[11] D. Silver *et al.*, "A general reinforcement learning algorithm that masters chess, shogi, and Go through self-play," *Science*, vol. 362, no. 6419, pp. 1140–1144, 2018.

[12] R. Coulom, "Efficient selectivity and backup operators in Monte-Carlo tree search," in *Computers and Games*, LNCS vol. 4630, pp. 72–83, 2006.

[13] L. Kocsis and C. Szepesvári, "Bandit based Monte-Carlo planning," in *Proc. European Conf. Machine Learning (ECML)*, LNCS vol. 4212, pp. 282–293, 2006.

[14] C. B. Browne *et al.*, "A survey of Monte Carlo tree search methods," *IEEE Transactions on Computational Intelligence and AI in Games*, vol. 4, no. 1, pp. 1–43, 2012.

[15] P. Henderson, R. Islam, P. Bachman, J. Pineau, D. Precup, and D. Meger, "Deep reinforcement learning that matters," in *Proc. AAAI Conf. Artificial Intelligence*, vol. 32, no. 1, 2018.

[16] B. Yilmaz, J. Hu, and J. Liu, "Deep reinforcement learning Xiangqi player with Monte Carlo tree search," arXiv:2506.15880, 2025.

[17] R. S. Sutton and A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed. Cambridge, MA: MIT Press, 2018.

[18] Y. Tian *et al.*, "ELF OpenGo: An analysis and open reimplementation of AlphaZero," in *Proc. 36th Int. Conf. Machine Learning (ICML)*, PMLR vol. 97, pp. 6244–6253, 2019.

[19] Y. Li *et al.*, "Mastering Xiangqi by tackling non-transitivity in two-player zero-sum games," *Transactions on Machine Learning Research (TMLR)*, 2023, arXiv:2308.04719.

[20] Y. Chen, S. Liu, Y. Lyu, C. Zhang, J. Shi, and T. Xu, "Xiangqi-R1: Enhancing spatial strategic reasoning in LLMs for Chinese chess via reinforcement learning," arXiv:2507.12215, 2025.

[21] J. Schrittwieser *et al.*, "Mastering Atari, Go, chess and shogi by planning with a learned model," *Nature*, vol. 588, pp. 604–609, 2020.

[22] A. E. Elo, *The Rating of Chessplayers, Past and Present*. New York: Arco, 1978.

[23] J. Hoffmann *et al.*, "Training compute-optimal large language models," in *Advances in Neural Information Processing Systems (NeurIPS)*, 2022.

[24] J. Kaplan *et al.*, "Scaling laws for neural language models," arXiv:2001.08361, 2020.

[25] B. Braun, "Engineering efficient self-play chess: search, replay, and throughput under limited compute," arXiv:2609.37447, 2026.

[26] Y. Chen, J. Lin, and Z. Shu, "Mastering Chinese chess AI (Xiangqi) without search," arXiv:2410.04865, 2024.

---
