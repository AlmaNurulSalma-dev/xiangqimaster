# Analysing Why Search Helps in Xiangqi: Policy Sharpening and Non-Transitivity Measurements on an Existing Agent Pool

@META Alma Nurul Salma (L25020007)
@META 南京晓庄学院 (Nanjing Xiaozhuang University)
@META Supervisor: Prof. 吴海勇

@ABSTRACT
We compare four decision-making paradigms for Xiangqi, adversarial search, imitation of human play, self-play reinforcement learning and search guided by a learned network, over one shared environment and one shared evaluation league. The rating table alone does not settle the question the project set out to answer: search guided by a learned network leads imitation by 93.8 Elo, but at 80 games per agent the intervals are 92.1 and 79.8 and overlap substantially, so the original hypothesis is not established by playing strength. We therefore ask what else the existing agents can be made to reveal. Nine analyses drawn from two recent papers are assessed against the checkpoints already trained. Five measure whether search and reinforcement learning discover behaviour a base policy lacks or merely sharpen what it already contains, and four measure whether the paradigms form a strength ordering at all or a set of mutually beating strategies. All nine run on existing checkpoints and cost between minutes and a day each; none requires training a new model. Four further analyses from the same papers are out of reach, and the compute each would need is stated rather than estimated. We also report a confound that reached three earlier documents before the training code was read: warm-starting the reinforcement-learning agent transfers only the shared body of the network, so the 244.7 Elo gap between imitation and that agent is not reinforcement learning degrading an imitation policy. The joint league that would make ratings comparable across pools is 30 of 55 pairs complete and still running.

@KEYWORDS Xiangqi, computer game playing, Monte Carlo tree search, imitation learning, reinforcement learning, non-transitivity, Elo rating, pass@k

## I. Introduction

Comparisons between game-playing paradigms are usually read off a rating table,
and a rating table answers only one question: which agent won more. It does not
say why. When two paradigms are trained on different domains, at different
scales and with different architectures, as published results for Xiangqi
largely are, even that one answer is hard to interpret.

We therefore built a controlled comparison. Four paradigms, adversarial search,
imitation of human play, self-play reinforcement learning and search guided by a
learned network, are implemented over one board representation, one action space
and one network architecture, and evaluated in one league anchored to a strong
open-source engine, so that the decision function is the only component that
changes between arms.

The result is that the rating table does not settle the question. Search guided
by a learned network leads imitation by 93.8 Elo, but at 80 games per agent the
intervals are 92.1 and 79.8 and overlap substantially, and the head-to-head
matrix puts the pair level at 0.50. Running more games would narrow the
intervals; it would not say what search contributes.

This report asks what the agents already trained can be made to reveal instead.
Nine analyses are drawn from two recent papers, one on whether reinforcement
learning extends a model's reasoning beyond its base model and one on
non-transitivity in Xiangqi, and each is assessed against the checkpoints we
hold: what it would cost, what it would establish, and what it could not be
claimed to show. Five of them ask whether search and reinforcement learning
discover behaviour a base policy lacks or merely sharpen what it already
contains. Four ask whether the paradigms form a strength ordering at all.

Section II identifies the two papers. Section III defines the vocabulary, since
the terms are drawn from two literatures that do not share one. Section IV
describes the apparatus and the hardware. Section V reports the measurements
that already exist and says plainly which support a claim and which do not.
Sections VI and VII set out the proposed analyses, Section VIII those beyond
reach, and Section IX the limitations that apply to all of them.

One convention is used throughout and is worth stating once. Where a rating or a
score is given, its 95 per cent confidence interval and the number of games
behind it are given with it, and where two intervals overlap the comparison is
reported as not established rather than as a result. The methodological argument
of this project concerns results that look stronger than their evidence, so
applying that standard to its own numbers is not optional.

## II. Related Work

Both papers were recommended by the supervisor, and both are freely available.

The first is JiangJun, by Yang Li and colleagues, which trains a Xiangqi agent by explicitly attacking non-transitivity rather than assuming a ladder of strength. Its venue is frequently misreported: it appeared in *Transactions on Machine Learning Research* in July 2023, not at a conference, and its OpenReview record under forum id MMsyqXIJuk carries the reviews. The arXiv version, 2308.04719, runs to 28 pages.

The second asks whether reinforcement learning with verifiable rewards extends a language model's reasoning beyond what its base model can already produce, and answers that it does not. It is by Yang Yue and colleagues, was accepted at NeurIPS 2025 as an Oral and took best paper at the ICML 2025 AI4MATH workshop; the arXiv version is 2504.13837. For brevity it is called the Tsinghua paper throughout.

Three further papers are referred to below because the two above build on them, and are listed here so that no reference in this report is unexplained. Czarnecki and colleagues, *Real World Games Look Like Spinning Tops* (NeurIPS 2020, arXiv:2004.09468), is the source both of Nash clustering and of the spinning-top picture of a strategy space, both of which JiangJun reuses. Lanctot and colleagues (NIPS 2017, arXiv:1711.00832) introduce PSRO, the population training method JiangJun builds on. Hoffmann and colleagues, on compute-optimal language model training (NeurIPS 2022, arXiv:2203.15556), is the model of a paper that measures rather than improves, which is the form the Tsinghua paper takes.

## III. Terminology

These terms are used repeatedly below. They are collected here so that the body text does not have to stop and define them twice.

Three terms concern how strength is measured here. A **pool** is one round-robin tournament; ratings are fitted within a pool and centred inside it, so a rating from one pool cannot be compared with a rating from another. **Elo** is a rating fitted so that the difference between two ratings predicts the expected score between them, obtained here by maximum likelihood over all games in one pool and then centred on 1500. **Score** is points per game, counting a win as 1, a draw as 0.5 and a loss as 0; a score of 0.50 means two agents are level, not that one lost. The distinction matters because mixing score with win rate has already produced a false result in this project, in which an agent that drew constantly read as losing every game.

Four concern the networks themselves. A **paradigm** is a family of methods for deciding a move, and is the object of comparison here: adversarial search, imitation of human play, self-play reinforcement learning, or search guided by a learned network. The **policy head** is the output layer that produces a probability for each legal move, and **policy entropy** is the Shannon entropy of that distribution; a low value means the network concentrates its probability on a few moves, which is called a sharp policy. A **warm start** initialises a new model from the weights of an existing one rather than from random values, and whether all of those weights transfer or only some of them matters a great deal, as Section IX-A shows.

Three are borrowed from the language-model literature and transfer to moves. **pass@k** samples k candidates and records whether at least one is correct, reported as a curve over k rather than as a single number. A **centipawn** is one hundredth of a pawn, the unit an engine uses to score a position, and it supplies the notion of correctness that pass@k needs. Finally, a relation is **transitive** if A beating B and B beating C implies A beats C, a ladder of strength, and **non-transitive** when A beats B, B beats C and C beats A, a cycle in which no single ordering by strength exists; a **Nash equilibrium**, a mixture over strategies that no player can profitably deviate from, is used here as a way to summarise a payoff matrix that contains such cycles.

## IV. Experimental Setup

The project compares four ways of deciding a Xiangqi move on one shared implementation, so that the method is the only thing that differs. One board representation, one action space, one network architecture and one evaluation tournament are shared across all four. A random player sets the floor and the open-source engine Pikafish sets the ceiling. The question is not which agent is strongest in absolute terms, which is already known, but how much each paradigm contributes when everything around it is held constant.

@FIG span|apparatus|research/papers/figures/apparatus.png|All four paradigms are implemented over one shared environment and evaluated in one league, with a random player as the floor and the engine as the ceiling, so the decision function is the only component that changes between arms. The figure is a schematic and reports no measurement.

Every proposed experiment in this document uses assets that already exist. None requires training a new model from scratch.

@TABLE t4|Project assets. Nothing in Sections VI and VII requires anything beyond this list.
| Asset | Detail | Role in the proposed work |
|---|---|---|
| Trained checkpoints | il_agent2_phase1 (imitation); ppo_agent1 and ppo_agent2, each with and without self-play, stored as Stable-Baselines3 .zip files; mcts_agent3, mcts_agent3_v2 and mcts_agent3_v2.best; distill_pikafish; distill_big | Ten policies, including three successive MCTS checkpoints from a single training run |
| Initialisation of each | ppo_agent1 from random weights. ppo_agent2 from the imitation checkpoint, but transferring **only the shared body**, with fresh policy and value heads. mcts_agent3_v2 from the **whole** imitation network. Both verified by reading the training code | Decides which pairs may be compared as a base model and its descendant. See Section IX-A |
| Pikafish engine | Open-source UCI Xiangqi engine, run on CPU | Scores any move to centipawn precision, so it acts as the verifier for Section VI |
| Held-out test split | 14,137 games and 1,163,111 positions, disjoint from training at whole-game level | Positions for move-level analysis |
| Head-to-head matrices | Six pools, repaired and verified. See Section IX-B before using them | Input to the population-level measurements in Section VII |
| Evaluation arena | Colour-balanced, randomised openings, resumable after interruption | Runs any new pairing |
| Hardware, used | One NVIDIA GeForce RTX 4060 Laptop GPU, 8 GB, roughly 100 GPU-hours in total | Produced every number in this document |
| Hardware, available | A server provided by the supervisor with two NVIDIA RTX 5880 Ada Generation GPUs, 48 GB each | Not yet used for any result. See Section IX-F |

## V. Baseline Measurements

The tables below are the measurements the proposed work would build on. They are reported per pool, because ratings fitted in different pools are centred separately and must not be read across. The same classical search agent appears at 1523.6, 1460.3, 1584.5 and 1473.7 in four different pools, which is a property of the fitting and not of the agent.

@TABLE t5|Pool one. The gap between imitation and the PPO agent initialised from it is 244.7 Elo, and the two intervals do not overlap, so this difference is established. Section IX.1 explains why it must not be described as reinforcement learning degrading the imitation policy.
| Agent | Elo | 95% CI | Score | Games |
|---|---|---|---|---|
| IL_only (imitation) | 1688.9 | ± 47.2 | 0.777 | 300 |
| ILPPO_rand | 1525.7 | ± 39.5 | 0.543 | 300 |
| Minimax_d2 | 1523.6 | ± 39.4 | 0.540 | 300 |
| PPO_s_self | 1481.4 | ± 39.4 | 0.473 | 300 |
| PPO_s_rand | 1453.8 | ± 39.7 | 0.430 | 300 |
| ILPPO_self | 1444.2 | ± 39.9 | 0.415 | 300 |
| Random | 1382.4 | ± 42.1 | 0.322 | 300 |

@FIG inline|ratings-pool2|research/papers/figures/ratings-pool2.png|Fitted ratings for pool two with their 95 per cent intervals, 80 games per agent. The shaded band is the region where the intervals of the two highest-rated agents overlap, from 1598.8 to 1676.9 Elo, a width of 78.1. Search guided by a learned network leads imitation by 93.8 Elo, but that lead is smaller than either interval, so the project's leading hypothesis is not established by playing strength; the repaired head-to-head matrix agrees, putting the pair level at 0.50. Ratings are centred on 1500 within this pool and are not comparable with any other pool, which is why only one pool is plotted.

@TABLE t6|Pool two. The search agent leads imitation by 93.8 Elo, but the intervals overlap by a wide margin at 80 games per agent. The project's first hypothesis, that search would rate highest, is therefore **not established**. The repaired head-to-head matrix agrees: the search agent scores 0.50 against imitation, which is level.
| Agent | Elo | 95% CI | Score | Games |
|---|---|---|---|---|
| MCTS_v2 | 1690.9 | ± 92.1 | 0.781 | 80 |
| IL_only | 1597.1 | ± 79.8 | 0.650 | 80 |
| Minimax_d2 | 1460.3 | ± 76.7 | 0.438 | 80 |
| ILPPO_rand | 1452.3 | ± 77.0 | 0.425 | 80 |
| Random | 1299.5 | ± 94.1 | 0.206 | 80 |

@TABLE t7|Pool three. The engine's own interval is ± 218.1 because it scored 0.975 and almost never lost, which leaves its rating poorly constrained. The network distilled from the engine and the network trained on human games are 12.0 Elo apart with intervals of ± 68, so they are indistinguishable here. This matters for experiment A5 in Section VI.
| Agent | Elo | 95% CI | Score | Games |
|---|---|---|---|---|
| Pikafish_d8 (engine) | 2061.8 | ± 218.1 | 0.975 | 100 |
| Distill_pika | 1501.5 | ± 68.4 | 0.545 | 100 |
| IL_human | 1489.5 | ± 68.2 | 0.530 | 100 |
| Minimax_d2 | 1473.7 | ± 68.1 | 0.510 | 100 |
| ILPPO_rand | 1300.7 | ± 75.0 | 0.290 | 100 |
| Random | 1172.8 | ± 95.4 | 0.150 | 100 |

One further existing result should be read as a negative. An ablation over the number of search simulations, used only 20 games per setting and is non-monotonic: the fitted rating at 100 simulations and at 800 simulations is identical at 1597.1. That is noise rather than a trend, and no claim rests on it.

## VI. Proposed Analyses: Sharpening or Discovery

@FIG inline|analyses|research/papers/figures/analyses.png|The nine proposed analyses, grouped by the question each answers, with the estimated cost of each. All nine run on checkpoints that already exist; none requires training a new model. Costs are estimates, not measurements.

The paper asks whether reinforcement learning gives a language model reasoning it did not have, or only makes it more likely to produce reasoning it could already have produced. The answer it reports is the second. Sampling many candidate answers from the base model and from the trained model, the trained model is better when only one sample is allowed, but the base model catches up and overtakes it when many samples are allowed. The conclusion is that the trained model is sampling more efficiently from a set of behaviours the base model already contained.

The structure transfers to this project wherever a model was built on top of another model, so the comparison is a base and its descendant. We have **one** such pair rather than the two we first believed, and Section IX-A explains why.

@FIG span|tsinghua-fig1|research/papers/figures/sources/tsinghua-fig1.png|The Tsinghua result in one figure. On the left, search trees sampled from a base model and from its reinforcement-learning-trained counterpart: the trained model samples a correct path more often on problem A, but on problem B a path the base model could reach has disappeared. On the right, pass@k over training steps, where more training raises the curve at small k and lowers it at large k. Reproduced from Yue et al. (2025), Figure 1. The experiments in this section ask whether the same pattern holds for a move policy in Xiangqi.

### A. Policy entropy of a base network and its descendant

**Cost:** minutes, for one inference pass over held-out positions. **Status:** runnable today.

**The pair.** mcts_agent3_v2 was initialised from the whole imitation network and then trained further by self-play, so its policy head is a continuation of the imitation policy head. That is the relationship the Tsinghua comparison needs.

**Method.** Take positions from the held-out split. For each, read the policy head of both networks, mask out illegal moves, renormalise, and compute the Shannon entropy of each distribution. Report the distribution of entropies rather than a single mean, since a mean would hide whether the effect is uniform across positions or concentrated in some of them.

**What it would establish.** Whether further self-play training concentrated the probability mass it inherited. If it did, we have a candidate mechanism rather than a restatement, and we can then ask whether that concentration helped or hurt.

**Limitation.** Entropy alone does not prove causation, which is why A2 exists. Note also that because the agents are deterministic in play, entropy here describes the distribution the network outputs and not the moves it actually makes.

### B. The entropy-matched control

**Cost:** hours. **Status:** runnable, and only worth running if A1 finds a difference.

**Method.** Raise the sampling temperature of the sharpened policy until its entropy matches the base policy's, then replay the evaluation at that temperature. Temperature here is a divisor applied to the network's output before the probabilities are formed; a higher value flattens the distribution.

**What it would establish.** Whether reduced entropy is the cause of a strength difference or merely a symptom of it. If the entropy-matched agent recovers the lost strength, concentration is the mechanism. If it does not, something else is responsible and the paper should say so.

**Why it matters beyond this project.** This is the move that makes the Tsinghua paper credible. The authors name the most plausible alternative explanation for their own result, build the experiment that would have supported it, run it, and report that it does not hold. A finding that survives its own best counter-test is far stronger than one that was never tested, and that is the habit worth copying.

@FIG span|tsinghua-fig18|research/papers/figures/sources/tsinghua-fig18.png|The control that experiment A2 copies. Each panel compares the base model with the trained model sampled at a temperature chosen to match the base model's output entropy, so that the comparison is not simply one of sharpness. Reproduced from Yue et al. (2025), Figure 18.

### C. Move-level pass@k

**Cost:** hours to a day, depending on how many positions are sampled. **Status:** runnable, and the largest single piece of analysis proposed here.

**Method.** For each held-out position, take the network's k highest-probability legal moves for k in 1, 3, 5, 10, 20 and 50. Ask Pikafish to score every legal move in the position. A move passes if its score is within a chosen margin, for example 50 centipawns, of the engine's best move. pass@k is the fraction of positions where at least one of the network's top k moves passes. Then ask the question the project actually cares about: whether the move the search agent plays is inside the network's top k, and for which k.

**What it would establish.** Whether search contributes skill the network does not have, or only selects better among moves the network already ranks highly. If the search agent's move is almost always inside the network's top few, then search is reweighting rather than discovering, which is the Xiangqi analogue of the Tsinghua finding.

**An advantage over the original paper, worth stating.** The Tsinghua authors had to defend their verifier at length, because grading mathematics by its final answer allows a model to arrive at the right number by a wrong route, and their filter for that is described in the paper as heuristic. An engine scores every move numerically, so the objection that cost them a subsection barely applies here.

**Limitation.** The centipawn margin is a free parameter. A generous margin passes almost everything and a strict one passes almost nothing, so the result must be reported as a curve across several margins rather than at a single chosen value.

### D. Probability of the chosen move under the base policy

**Cost:** included in A3. **Status:** runnable.

**Method and purpose.** The Tsinghua authors measured the perplexity of answers produced after training under the untrained model, and found them in the region the untrained model was already likely to produce. The equivalent here is simpler. Record the probability the imitation policy assigns to the move the search agent chose. If that probability is consistently high, search is selecting from inside the prior rather than escaping it.

@FIG inline|tsinghua-fig6|research/papers/figures/sources/tsinghua-fig6.png|Perplexity of responses under the base and the trained model. The trained model's own outputs are almost perfectly predicted by the base model, which is the evidence that they already lay inside the base model's distribution. Reproduced from Yue et al. (2025), Figure 6. Experiment A4 is the move-level analogue: the probability the imitation policy assigned to the move the search agent chose.

### E. The distillation contrast

**Cost:** included in A3, since the checkpoint exists. **Status:** runnable, with a complication noted below.

**Method and purpose.** Reinforcement learning is bounded by what the base model can already produce, but distillation from a stronger teacher is not, so a distilled model's pass@k curve should sit above its base model everywhere. This contrast is the structural device that turns the Tsinghua result from "reinforcement learning disappoints" into something larger: the boundary is set by where the knowledge comes from. We hold distill_pikafish, a network trained on engine-generated games, which is exactly that positive control.

**A complication to anticipate rather than discover late.** {{t:t7}} shows the engine-taught network at 1501.5 ± 68.4 and the human-taught network at 1489.5 ± 68.2 in the same pool, a difference of 12.0 Elo against intervals of ± 68. On playing strength they are indistinguishable. If the distillation curve also fails to rise above the imitation curve, the contrast does not fire and the finding becomes harder to frame. That would itself be a reportable result, but it should be expected.

@FIG inline|tsinghua-fig7|research/papers/figures/sources/tsinghua-fig7.png|The positive control that experiment A5 reproduces. pass@k for a base model, an instruction-tuned model, a reinforcement-learning-trained model and a distilled model: the distilled curve sits above the base model at every k, while the reinforcement-learning curve does not. Reproduced from Yue et al. (2025), Figure 7. The project holds distill_pikafish, which is the same kind of positive control, with the caveat in {{t:t7}} that it and the human-taught network are indistinguishable on playing strength.

## VII. Proposed Analyses: Non-Transitivity

@FIG span|jiangjun-fig3|research/papers/figures/sources/jiangjun-fig3.png|The spinning-top geometry, measured for Xiangqi rather than argued for. On the left the game geometry, with an example of a non-transitive triple among AlphaZero agents inset. On the right the profile of real Xiangqi play: the horizontal axis is Nash cluster size, a measure of how much non-transitivity exists at a given strength, and it is widest in the middle of the rating range. Reproduced from Li et al. (2023), Figure 3. This is the same game as this project, which is why it is reproduced here rather than redrawn from the general description in Czarnecki et al.

JiangJun observes that a game's space of strategies has a transitive axis, along which stronger beats weaker, wrapped in non-transitive cycles where A beats B, B beats C and C beats A. Those cycles are widest at intermediate skill and narrow at the top and the bottom, which is the shape the spinning-top picture refers to. The practical consequence is that an agent trained only against its own most recent version can go round a cycle instead of improving, while appearing to win.

The measurements are cheap and their inputs already exist, subject to Section IX-B.

### A. Nash clustering over the existing agent pool

**Cost:** about an hour, since the matrices exist and the computation is a small linear program. **Status:** runnable.

**Method.** Find the Nash equilibrium of the payoff matrix. The strategies it places weight on form the first cluster. Remove them and repeat on what remains. The index of a cluster measures transitive strength, and the size of a cluster measures how much non-transitivity exists at that strength.

**What it would establish.** Something sharper than the present wording. At the moment the result is reported as overlapping confidence intervals, which is a statement about measurement precision. Nash clustering would instead say whether the paradigms occupy one layer of the strategy space rather than a ladder, which is a structural claim about the game.

**Limitation, and it is a real one.** Czarnecki et al. generated roughly a thousand agents per game by sweeping search depth and simulation count in order to cover the skill range deliberately, and they included agents that try to lose. We have six paradigms plus a floor and an engine. Cluster sizes computed over a pool that small describe the pool, not Xiangqi, so the claim must be phrased as a statement about the agents compared.

@FIG inline|jiangjun-fig7|research/papers/figures/sources/jiangjun-fig7.png|Nash distributions over a population, compared between AlphaZero on the left and JiangJun on the right. Each band is one population: weight spread across many agents indicates non-transitivity at that level, weight concentrated on few indicates a clear best response. Reproduced from Li et al. (2023), Figure 7. Experiment B1 computes the same quantity over this project's pool, which is roughly fifty times smaller.

### B. Counting three-cycles

**Cost:** minutes. **Status:** runnable.

**Method.** Finding the longest cycle in a strategy space is NP-hard, which means no efficient exact algorithm is known, so JiangJun counts cycles of length three instead. Binarise the payoff matrix so an entry is 1 where the row agent beats the column agent and 0 otherwise. The diagonal of that matrix cubed then counts the three-cycles passing through each agent. The result is exact and the implementation is one line.

**Limitation.** With around ten agents the number of possible three-cycles is small, so the measurement is coarse. It can show that cycles exist. It cannot support a claim about how non-transitivity varies with skill.

### C. Cycling among successive training checkpoints

**Cost:** a few hours of play between three existing checkpoints. **Status:** runnable.

**Method and purpose.** JiangJun's motivating result is that three successive AlphaZero-style checkpoints from a single self-play run beat each other in a cycle, which is what turns non-transitivity from a theoretical worry into a demonstrated failure of the standard method. We hold three checkpoints from our own self-play run: mcts_agent3, mcts_agent3_v2 and mcts_agent3_v2.best. Playing them against one another with randomised openings and enough games per pairing would show whether the same cycling appears here.

**What it would establish.** If they cycle, that is an independent replication of JiangJun's motivating observation on a different system at a far smaller scale, which is a finding in its own right. If they do not, that is also worth reporting, since it bounds when the problem appears.

**Caution.** Three checkpoints admit only one possible three-cycle, so the outcome is a single observation rather than a measurement. The checkpoints also differ in training length, which is a confound: a cycle among them could reflect the stage of training rather than non-transitivity in the game.

@FIG inline|jiangjun-fig6|research/papers/figures/sources/jiangjun-fig6.png|Payoff matrices and the low-dimensional gamescapes derived from them, at three points in training. Red indicates the row agent beating the column agent. A pool with a strict strength ordering would show a clean split either side of the diagonal; these do not. Reproduced from Li et al. (2023), Figure 6.

### D. Relative population performance

@FIG inline|jiangjun-fig5|research/papers/figures/sources/jiangjun-fig5.png|What the measurement looks like when it is run for a whole training run. On the left, population Elo rising and then flattening; on the right, relative population performance, which stays near zero and fluctuates rather than trending, meaning later populations were not reliably better than earlier ones. Reproduced from Li et al. (2023), Figure 5. Experiment B4 computes the right-hand quantity for a handful of checkpoints rather than a thousand.

**Cost:** a round-robin, which Section IX-F prices at 44 to 74 hours on the laptop, followed by one Nash computation. **Status:** the most expensive item proposed, and the only one that needs a scope decision first.

**Method.** Relative population performance, written v(A,B), compares two populations rather than two agents. It is the value of the Nash equilibrium of the matrix of outcomes between them. A positive value means population A genuinely improved on population B rather than cycling around it.

**What it would establish.** The strongest objection to a four-paradigm comparison is that it compares individual trained artifacts rather than the paradigms themselves: a different seed or a different stopping point might have given a different ranking. Treating each paradigm's checkpoints as a population and comparing populations addresses that objection directly, with one equation.

**Limitation.** We have at most two or three checkpoints per paradigm, and they were not saved with this use in mind. Populations of that size make the measure noisy, and the result would have to be presented with that stated.

@TABLE t10|Opponent selection strategies across eleven published algorithms, after Li et al. (2023), their Table 1. This project's self-play arm uses the first row, the latest checkpoint only, which is the cheapest strategy and the one most exposed to cycling.
| Opponent selection strategy | Algorithms |
|---|---|
| Latest | AlphaZero (Silver et al., 2018), Suphx (Li et al., 2020), ACH (Fu et al., 2022), DouZero (Zha et al., 2021), PerfectDou (Guan et al., 2022) |
| History, random | AlphaGo (Silver et al., 2016) |
| History, best | AlphaGo Zero (Silver et al., 2017) |
| History, top k | AlphaHoldem (Zhao et al., 2022) |
| Population-based | AlphaStar (Vinyals et al., 2019) |
| Mixed | OpenAI Five (Berner et al., 2019), Jue Wu (Wu et al., 2018) |

## VIII. Analyses Beyond Available Compute

These remain out of reach even with the server described in Section IX-F. Two GPUs against the 90 used by JiangJun is a factor of forty-five in device count, so hardware of this kind narrows the gap without closing it.

@TABLE t8|What is not attempted, and the figure that decides it in each case.
| Method | What the original required | Position here |
|---|---|---|
| Training the JiangJun algorithm itself | 90 V100 GPUs, 78 of them dedicated to generating self-play games | One epoch of that exceeds this project's entire compute budget to date. Not attempted. |
| Exploitability as JiangJun computes it | An approximate best response trained per agent, roughly 150,000 steps on 40 V100 GPUs | Exploitability measures how badly a strategy loses to an opponent trained specifically to beat it, so it requires training that opponent. A cheaper substitute is to use Pikafish at a fixed depth as a probe opponent, but Pikafish is a strong general opponent rather than a tailored one. It must therefore be named a probe-opponent worst-case score and described as a lower bound, never as exploitability. |
| The spinning-top profile over human play | Over ten thousand human games binned by their published Elo ratings | Our corpus of human games carries no rating tags, so there is nothing to bin by. Ratings could be fitted from the graph of results first, which is possible and arguably methodologically stronger, but it is a separate piece of work. See Section IX-E. |

## IX. Threats to Validity

### A. Two confounds in what was warm-started from what

Both of these are the same mistake made twice: assuming a warm start was complete when it was partial. Each reached a document before anyone read the training code, so both are recorded here explicitly.

@FIG inline|warmstart|research/papers/figures/warmstart.png|What each descendant inherited. Warm-starting the reinforcement-learning agent transfers only the shared body, so its policy head was never the imitation policy; the search agent loads the whole network, which is why it is the only base-and-descendant pair available to Sections VI-A, VI-B and VI-D. Green marks weights that came from the imitation network, white marks weights that began at random.

**The PPO agent is not a fine-tuned imitation policy.** Warm-starting PPO from the imitation checkpoint transfers only the shared body of the network, that is the input convolution and the residual tower. The policy and value heads belong to the reinforcement-learning library and begin from fresh weights. The two networks therefore share a feature extractor and nothing else. The consequence is a matter of interpretation rather than of arithmetic: the 244.7 Elo gap in {{t:t5}} is real and its intervals do not overlap, but it is not reinforcement learning degrading the imitation policy, because that policy was never carried across. Only an imitation representation was. Any sentence of the form "reinforcement learning made the imitation policy worse" has to go, here and in the paper. The agent is named ILPPO in the results files, and that name is what carried the assumption.

**The MCTS agent is not the imitation network with search added to it.** It is warm-started from the imitation checkpoint and then trained further, so its weights are not the imitation network's. This was checked by comparing the two checkpoints, whose first convolutional layer differs in both checksum and mean. The convenient description "the same network, with and without search" is false of that agent and a reviewer would see it at once. The fix costs nothing, because the search agent takes a network as an argument: run the analysis with search over the frozen imitation checkpoint, and keep the trained agent as a separate arm answering a different question, namely how much of its strength comes from search and how much from the extra training.

One consequence for Section VI is worth repeating. Only mcts_agent3_v2 is a true continuation of the imitation network, because MCTS training loads the whole network. Experiments A1, A2 and A4 depend on that relationship and use that pair. A3 and A5 do not depend on it, since they compare a network's own move ranking against the engine or against the move the search agent chose.

### B. Head-to-head matrices repaired rather than re-measured

The original files mixed two different statistics: one half of each matrix held win rate and the other held score. The effect was that an agent which drew often read as losing every game. The values were recovered by solving against the score column of the corresponding Elo table, and the recovery was accepted only after refitting Elo from the recovered matrix reproduced the published column to within 0.05. That is a strong check, because it uses a constraint that was not used to produce the answer. The matrices are nonetheless a reconstruction, and any use of them should say so.

### C. Ratings from different pools are not comparable

Each round-robin was fitted and then centred on 1500 independently, so ratings may be compared only within a single pool. Tables 5, 6 and 7 are therefore presented separately and never read across. The clearest illustration is the classical search agent, which appears at 1523.6, 1460.3, 1584.5 and 1473.7 in four pools without changing at all. The joint league described in Section IX-F exists to remove this limitation.

### D. The leading hypothesis is not established

The project proposed that search guided by a learned network would rate highest. {{t:t6}} gives it at 1690.9 ± 92.1 against imitation at 1597.1 ± 79.8, from 80 games per agent, and those intervals overlap substantially. The repaired head-to-head matrix agrees, with the search agent scoring 0.50 against imitation, which is level. The hypothesis is therefore not supported by the present evidence. The analysis proposed in Section VI does not require that gap to be significant, but the paper must not describe it as though it were.

### E. A corpus limited by rating tags rather than by size

This is the one place where the project is constrained by data rather than by computation. The human-game corpus carries no player ratings, which is what blocks the spinning-top profile in {{t:t8}}. The requirement is a *rated* corpus rather than simply a larger one, because ratings are what allow human play to be grouped by strength. Collecting or fitting them is the next piece of data work planned. Whether a larger corpus would also raise the imitation baseline has not been tested, so no benefit is claimed for it here.

### F. Scale, hardware and the cost of the league

Every result reported above was produced on one consumer laptop GPU, an RTX 4060 Laptop with 8 GB of memory, on the order of 100 GPU-hours in total. Sustained training caused thermal throttling, which was managed by running in cooled bursts with reduced batch sizes. Conclusions are therefore indexed to that scale, and the document says so rather than implying generality. The Tsinghua authors are careful in the same way, leaving open whether scaling reinforcement learning further would eventually break the boundary they identify.

Since those runs the supervisor has provided a server with two NVIDIA RTX 5880 Ada Generation GPUs, 48 GB each. Nothing in this document has been run on it, so it is reported as a resource and not as a result.

The league that experiment B4 needs is priced as follows. It is 30 of 55 pairs complete and still running, with 3,000 of 5,500 games played and 20 hours 31 minutes of play recorded, averaging 2,464 seconds per pair. It has been interrupted twice and resumed both times. The remaining 25 pairs are roughly 37 hours, and nine of them, those involving the depth-3 search agent or the engine, account for most of that: a single depth-3 pair has taken as long as 4 hours 43 minutes where depth 2 takes about 47 minutes. Dropping the depth-3 agent would have saved roughly 30 hours and was considered, but it was kept, because a pool missing a row is not the comparable pool the league exists to produce.

Two features of the league so far bear on what it will support, and neither has been investigated yet, so neither should be quoted. The draw rate is 49.9 per cent across 3,000 games, which means the intervals will be wider than a count of 5,500 games suggests, since a draw carries less information than a decisive game. And one agent, the reinforcement-learning agent warm-started from imitation, has won 2 games in 600 while drawing between 38 and 84 of each hundred. That shape, an agent that almost never wins but draws constantly, is the same shape that turned out to be a data fault once before in this project, so it is being checked rather than reported.

### G. Determinism

The neural agents play deterministically. This has already distorted a result once: before opening randomisation was added, a hundred-game match between two of them consisted of two distinct games repeated fifty times each, and the confidence interval computed from 100 games was overstated by roughly a factor of seven. Every new experiment must randomise openings, and results obtained with and without randomisation must not be pooled.

## X. Conclusion

The rating table does not answer the question this project set out to ask.
Search guided by a learned network leads imitation by 93.8 Elo at 80 games per
agent, with intervals of 92.1 and 79.8; the repaired head-to-head matrix puts
the two level at 0.50. More games would narrow those intervals, but they would
not say why search helps, which is the question that makes the comparison worth
reporting.

Nine analyses are proposed here that would. Five ask whether search and
reinforcement learning discover behaviour the base policy lacks or merely
sharpen what it already holds; four ask whether the four paradigms form a
strength ordering at all. All nine run on checkpoints that already exist, and
the most expensive is a day of computation. We suggest beginning with move-level
pass@k, because it is the one that answers the central question directly and
because the engine supplies a numerical verifier, which spares it the objection
the original authors had to defend at length.

Two things should be settled before the writing starts. The first is whether
this analysis belongs in the conference paper alongside the comparison, or
becomes a paper of its own; they are different papers, and the answer changes
what is written next. The second is the rating assigned to the engine, since
the entire absolute scale hangs on that single number and on the hardware it was
measured on.

### A. A note on the figures

Every figure in this document is reproduced from one of the two source papers
and reports other people's measurements rather than results of this project.
Each caption names its source. They were extracted from the published PDFs at
300 dpi rather than captured from the screen, because a screen capture is fixed
at the screen's resolution. Reproducing a figure with its source named is fair
use in a report of this kind; before any of them appears in a submitted paper,
the licence of that paper has to be checked.

The fitted ratings of {{t:t6}} are plotted rather than drawn for a specific
reason: a drawn version would show tidy separated bars, and the overlap between
the top two intervals is the whole point.

One figure that belongs here is absent. It is this project's
own pass@k curves for the base and the descendant network. That data does not
exist: it is the output of the analysis in Section VI-C, which has not been run,
and drawing a plausible crossover before measuring one would be inventing the
central result.

That standard is the one this document applies to its own numbers throughout. A
reader cannot tell an invented curve from a measured one, and in work whose
argument is that results are often reported as stronger than the evidence
supports, a drawn curve presented as data would undermine the argument it was
meant to illustrate.
