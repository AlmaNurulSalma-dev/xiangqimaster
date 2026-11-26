# JiangJun and Tsinghua Methods: A Detailed Implementation Assessment

@META Alma Nurul Salma (L25020007), Nanjing Xiaozhuang University
@META Xiangqi paradigm-comparison project · 26 November 2026
@META Prepared for supervisory review. Written to be self-contained, so that it can be read without access to the repository.

## 1. Scope and reading notes

This document sets out which methods from two recommended papers can be run on this project, what each would cost, what each would establish, and what the results could not be claimed to show. It is written to be self-contained. Every technical term is defined where it first appears, and every number states the file it was read from, so that a reader can check any claim against the repository without asking the author.

Section 2 identifies the two papers and where to obtain them. Section 3 defines the vocabulary. Section 4 describes the project and the hardware. Section 5 reports the measurements that already exist, with their sources, and says plainly which of them support a claim and which do not. Sections 6 and 7 set out the proposed experiments from each paper. Section 8 lists what is out of reach and why. Section 9 collects the limitations that apply to everything above. Section 10 accounts for the figures: which are drawn here, which are reproduced from the source papers and under what terms, and which one is deliberately absent.

One convention is used throughout and is worth stating once. Where a rating or a score is given, its 95 per cent confidence interval and the number of games behind it are given with it. Where two intervals overlap, the document says the comparison is not established rather than reporting the larger number as a result. This project's methodological argument is about results that look stronger than their evidence, so applying that standard to its own numbers is not optional.

## 2. The two source papers

Both papers were recommended by the supervisor. Both are freely available, and local copies are kept in the repository under research/papers/.

@TABLE t1|The two recommended papers. The venue of the first is often misreported; it is TMLR, not a conference.
| Field | JiangJun | Tsinghua paper |
|---|---|---|
| Title | JiangJun: Mastering Xiangqi by Tackling Non-Transitivity in Two-Player Zero-Sum Games | Does Reinforcement Learning Really Incentivize Reasoning Capacity in LLMs Beyond the Base Model? |
| First author | Yang Li et al. | Yang Yue et al. |
| Venue | Transactions on Machine Learning Research (TMLR), July 2023. Reviewed on OpenReview, forum id MMsyqXIJuk. It is not a conference paper, which is why it is set in one column. | NeurIPS 2025, accepted as an Oral. Also best paper at the ICML 2025 AI4MATH workshop. |
| arXiv | 2308.04719, 28 pages | 2504.13837, v1 April 2025 through v5 November 2025 |
| Local copy | research/papers/jiangjun-2308.04719.pdf | research/papers/tsinghua-2504.13837.pdf |
| Local breakdown | research/papers/jiangjun-breakdown.md | research/papers/tsinghua-passk-study-guide.md |

- JiangJun, abstract and PDF: https://arxiv.org/abs/2308.04719
- JiangJun, direct PDF: https://arxiv.org/pdf/2308.04719
- JiangJun, OpenReview record with the reviews: https://openreview.net/forum?id=MMsyqXIJuk
- Tsinghua paper, abstract and PDF: https://arxiv.org/abs/2504.13837
- Tsinghua paper, direct PDF: https://arxiv.org/pdf/2504.13837
Three further papers are referred to below because the two above build on them. They are listed here so that no reference in this document is unexplained.

@TABLE t2|Supporting references, with verified venues.
| Paper | Identity | Why it appears here |
|---|---|---|
| Czarnecki et al., Real World Games Look Like Spinning Tops | NeurIPS 2020, arXiv:2004.09468 | The source of Nash clustering and of the spinning-top picture of a strategy space, both reused by JiangJun |
| Lanctot et al., A Unified Game-Theoretic Approach to Multiagent Reinforcement Learning | NIPS 2017, arXiv:1711.00832 | Introduces PSRO, the population training method JiangJun builds on |
| Hoffmann et al., Training Compute-Optimal Large Language Models | NeurIPS 2022, arXiv:2203.15556. The proceedings title differs from the arXiv title | The model of a paper that measures rather than improves, which is the style the Tsinghua paper follows |

## 3. Vocabulary

These terms are used repeatedly below. They are collected here so that the body text does not have to stop and define them twice.

@TABLE t3|Terms used in this document.
| Term | Meaning as used in this document |
|---|---|
| Paradigm | A family of methods for deciding a move: adversarial search, imitation of human play, self-play reinforcement learning, or search guided by a learned network. The object of comparison in this project. |
| Elo | A rating fitted so that the difference between two ratings predicts the expected score between them. Fitted here by maximum likelihood over all games in one pool, then centred on 1500. |
| Score | Points per game, counting a win as 1, a draw as 0.5 and a loss as 0. A score of 0.50 means the two agents are level, not that one lost. |
| Pool | One round-robin tournament. Ratings are fitted within a pool and centred inside it, so a rating from one pool cannot be compared with a rating from another. |
| Policy head | The output layer of the network that produces a probability for each legal move. |
| Policy entropy | The Shannon entropy of that probability distribution. A low value means the network puts most of its probability on a few moves, which is called a sharp or concentrated policy. |
| pass@k | Sample k candidate answers and record whether at least one is correct. Reported as the fraction of problems where that happens, as a curve over k. |
| Centipawn | One hundredth of a pawn, the unit a chess or Xiangqi engine uses to score a position. |
| Transitive | If A beats B and B beats C then A beats C. A ladder of strength. |
| Non-transitive | A beats B, B beats C, and C beats A. A cycle, so no single ordering by strength exists. |
| Nash equilibrium | A mixture over strategies that no player can profitably deviate from. Used here as a way to summarise a payoff matrix. |
| Warm start | Initialising a new model from the weights of an existing one instead of from random values. Whether all of the weights transfer or only some of them matters a great deal, and is the subject of section 9. |

## 4. The project and its hardware

The project compares four ways of deciding a Xiangqi move on one shared implementation, so that the method is the only thing that differs. One board representation, one action space, one network architecture and one evaluation tournament are shared across all four. A random player sets the floor and the open-source engine Pikafish sets the ceiling. The question is not which agent is strongest in absolute terms, which is already known, but how much each paradigm contributes when everything around it is held constant.

@FIG inline|f1|research/papers/figures/f1.png|All four paradigms are implemented over one shared environment and evaluated in one league, so the decision function is the only component that changes between arms. The figure is a schematic and reports no measurement.

Every proposed experiment in this document uses assets that already exist. None requires training a new model from scratch.

@TABLE t4|Project assets. Nothing in sections 6 and 7 requires anything beyond this list.
| Asset | Detail | Role in the proposed work |
|---|---|---|
| Trained checkpoints | il_agent2_phase1 (imitation); ppo_agent1 and ppo_agent2, each with and without self-play, stored as Stable-Baselines3 .zip files; mcts_agent3, mcts_agent3_v2 and mcts_agent3_v2.best; distill_pikafish; distill_big. All under results/checkpoints/ | Ten policies, including three successive MCTS checkpoints from a single training run |
| Initialisation of each | ppo_agent1 from random weights. ppo_agent2 from the imitation checkpoint, but transferring **only the shared body**, with fresh policy and value heads. mcts_agent3_v2 from the **whole** imitation network. Verified in src/training/ppo_train.py and src/training/mcts_train.py | Decides which pairs may be compared as a base model and its descendant. See section 9.1 |
| Pikafish engine | Open-source UCI Xiangqi engine, run on CPU | Scores any move to centipawn precision, so it acts as the verifier for section 6 |
| Held-out test split | 14,137 games and 1,163,111 positions, disjoint from training at whole-game level | Positions for move-level analysis |
| Head-to-head matrices | Six pools, repaired and verified. See section 9.2 before using them | Input to the population-level measurements in section 7 |
| Evaluation arena | Colour-balanced, randomised openings, resumable after interruption | Runs any new pairing |
| Hardware, used | One NVIDIA GeForce RTX 4060 Laptop GPU, 8 GB, roughly 100 GPU-hours in total | Produced every number in this document |
| Hardware, available | A server provided by the supervisor with two NVIDIA RTX 5880 Ada Generation GPUs, 48 GB each | Not yet used for any result. See section 9.6 |

## 5. Existing measurements and what they support

The tables below are the measurements the proposed work would build on. They are reported per pool, because ratings fitted in different pools are centred separately and must not be read across. The same classical search agent appears at 1523.6, 1460.3, 1584.5 and 1473.7 in four different pools, which is a property of the fitting and not of the agent.

@TABLE t5|Pool one, from results/exp1/exp1_elo.csv. The gap between imitation and the PPO agent initialised from it is 244.7 Elo, and the two intervals do not overlap, so this difference is established. Section 9.1 explains why it must not be described as reinforcement learning degrading the imitation policy.
| Agent | Elo | 95% CI | Score | Games |
|---|---|---|---|---|
| IL_only (imitation) | 1688.9 | ± 47.2 | 0.777 | 300 |
| ILPPO_rand | 1525.7 | ± 39.5 | 0.543 | 300 |
| Minimax_d2 | 1523.6 | ± 39.4 | 0.540 | 300 |
| PPO_s_self | 1481.4 | ± 39.4 | 0.473 | 300 |
| PPO_s_rand | 1453.8 | ± 39.7 | 0.430 | 300 |
| ILPPO_self | 1444.2 | ± 39.9 | 0.415 | 300 |
| Random | 1382.4 | ± 42.1 | 0.322 | 300 |

@TABLE t6|Pool two, from results/exp1_agent3_v2/exp1_elo.csv. The search agent leads imitation by 93.8 Elo, but the intervals overlap by a wide margin at 80 games per agent. The project's first hypothesis, that search would rate highest, is therefore **not established**. The repaired head-to-head matrix agrees: the search agent scores 0.50 against imitation, which is level.
| Agent | Elo | 95% CI | Score | Games |
|---|---|---|---|---|
| MCTS_v2 | 1690.9 | ± 92.1 | 0.781 | 80 |
| IL_only | 1597.1 | ± 79.8 | 0.650 | 80 |
| Minimax_d2 | 1460.3 | ± 76.7 | 0.438 | 80 |
| ILPPO_rand | 1452.3 | ± 77.0 | 0.425 | 80 |
| Random | 1299.5 | ± 94.1 | 0.206 | 80 |

@TABLE t7|Pool three, from results/exp_distill/exp1_elo.csv. The engine's own interval is ± 218.1 because it scored 0.975 and almost never lost, which leaves its rating poorly constrained. The network distilled from the engine and the network trained on human games are 12.0 Elo apart with intervals of ± 68, so they are indistinguishable here. This matters for experiment A5 in section 6.
| Agent | Elo | 95% CI | Score | Games |
|---|---|---|---|---|
| Pikafish_d8 (engine) | 2061.8 | ± 218.1 | 0.975 | 100 |
| Distill_pika | 1501.5 | ± 68.4 | 0.545 | 100 |
| IL_human | 1489.5 | ± 68.2 | 0.530 | 100 |
| Minimax_d2 | 1473.7 | ± 68.1 | 0.510 | 100 |
| ILPPO_rand | 1300.7 | ± 75.0 | 0.290 | 100 |
| Random | 1172.8 | ± 95.4 | 0.150 | 100 |

One further existing result should be read as a negative. An ablation over the number of search simulations, in results/exp5_mcts_v2/exp5_mcts_ablation.csv, used only 20 games per setting and is non-monotonic: the fitted rating at 100 simulations and at 800 simulations is identical at 1597.1. That is noise rather than a trend, and no claim rests on it.

## 6. Tsinghua methods: policy sharpening and pass@k

The paper asks whether reinforcement learning gives a language model reasoning it did not have, or only makes it more likely to produce reasoning it could already have produced. The answer it reports is the second. Sampling many candidate answers from the base model and from the trained model, the trained model is better when only one sample is allowed, but the base model catches up and overtakes it when many samples are allowed. The conclusion is that the trained model is sampling more efficiently from a set of behaviours the base model already contained.

The structure transfers to this project wherever a model was built on top of another model, so the comparison is a base and its descendant. We have **one** such pair rather than the two we first believed, and section 9.1 explains why.

@FIG inline|tsinghua-fig1|research/papers/figures/sources/tsinghua-fig1.png|The Tsinghua result in one figure. On the left, search trees sampled from a base model and from its reinforcement-learning-trained counterpart: the trained model samples a correct path more often on problem A, but on problem B a path the base model could reach has disappeared. On the right, pass@k over training steps, where more training raises the curve at small k and lowers it at large k. Reproduced from Yue et al. (2025), Figure 1. The experiments in this section ask whether the same pattern holds for a move policy in Xiangqi.

### 6.1 A1, policy entropy of a base network and its descendant

**Cost:** minutes, for one inference pass over held-out positions. **Status:** runnable today.

**The pair.** mcts_agent3_v2 was initialised from the whole imitation network and then trained further by self-play, so its policy head is a continuation of the imitation policy head. That is the relationship the Tsinghua comparison needs.

**Method.** Take positions from the held-out split. For each, read the policy head of both networks, mask out illegal moves, renormalise, and compute the Shannon entropy of each distribution. Report the distribution of entropies rather than a single mean, since a mean would hide whether the effect is uniform across positions or concentrated in some of them.

**What it would establish.** Whether further self-play training concentrated the probability mass it inherited. If it did, we have a candidate mechanism rather than a restatement, and we can then ask whether that concentration helped or hurt.

**Limitation.** Entropy alone does not prove causation, which is why A2 exists. Note also that because the agents are deterministic in play, entropy here describes the distribution the network outputs and not the moves it actually makes.

### 6.2 A2, the entropy-matched control

**Cost:** hours. **Status:** runnable, and only worth running if A1 finds a difference.

**Method.** Raise the sampling temperature of the sharpened policy until its entropy matches the base policy's, then replay the evaluation at that temperature. Temperature here is a divisor applied to the network's output before the probabilities are formed; a higher value flattens the distribution.

**What it would establish.** Whether reduced entropy is the cause of a strength difference or merely a symptom of it. If the entropy-matched agent recovers the lost strength, concentration is the mechanism. If it does not, something else is responsible and the paper should say so.

**Why it matters beyond this project.** This is the move that makes the Tsinghua paper credible. The authors name the most plausible alternative explanation for their own result, build the experiment that would have supported it, run it, and report that it does not hold. A finding that survives its own best counter-test is far stronger than one that was never tested, and that is the habit worth copying.

@FIG inline|tsinghua-fig18|research/papers/figures/sources/tsinghua-fig18.png|The control that experiment A2 copies. Each panel compares the base model with the trained model sampled at a temperature chosen to match the base model's output entropy, so that the comparison is not simply one of sharpness. Reproduced from Yue et al. (2025), Figure 18.

### 6.3 A3, move-level pass@k

**Cost:** hours to a day, depending on how many positions are sampled. **Status:** runnable, and the largest single piece of analysis proposed here.

**Method.** For each held-out position, take the network's k highest-probability legal moves for k in 1, 3, 5, 10, 20 and 50. Ask Pikafish to score every legal move in the position. A move passes if its score is within a chosen margin, for example 50 centipawns, of the engine's best move. pass@k is the fraction of positions where at least one of the network's top k moves passes. Then ask the question the project actually cares about: whether the move the search agent plays is inside the network's top k, and for which k.

**What it would establish.** Whether search contributes skill the network does not have, or only selects better among moves the network already ranks highly. If the search agent's move is almost always inside the network's top few, then search is reweighting rather than discovering, which is the Xiangqi analogue of the Tsinghua finding.

**An advantage over the original paper, worth stating.** The Tsinghua authors had to defend their verifier at length, because grading mathematics by its final answer allows a model to arrive at the right number by a wrong route, and their filter for that is described in the paper as heuristic. An engine scores every move numerically, so the objection that cost them a subsection barely applies here.

**Limitation.** The centipawn margin is a free parameter. A generous margin passes almost everything and a strict one passes almost nothing, so the result must be reported as a curve across several margins rather than at a single chosen value.

### 6.4 A4, the probability of the chosen move under the base policy

**Cost:** included in A3. **Status:** runnable.

**Method and purpose.** The Tsinghua authors measured the perplexity of answers produced after training under the untrained model, and found them in the region the untrained model was already likely to produce. The equivalent here is simpler. Record the probability the imitation policy assigns to the move the search agent chose. If that probability is consistently high, search is selecting from inside the prior rather than escaping it.

@FIG inline|tsinghua-fig6|research/papers/figures/sources/tsinghua-fig6.png|Perplexity of responses under the base and the trained model. The trained model's own outputs are almost perfectly predicted by the base model, which is the evidence that they already lay inside the base model's distribution. Reproduced from Yue et al. (2025), Figure 6. Experiment A4 is the move-level analogue: the probability the imitation policy assigned to the move the search agent chose.

### 6.5 A5, the distillation contrast

**Cost:** included in A3, since the checkpoint exists. **Status:** runnable, with a complication noted below.

**Method and purpose.** Reinforcement learning is bounded by what the base model can already produce, but distillation from a stronger teacher is not, so a distilled model's pass@k curve should sit above its base model everywhere. This contrast is the structural device that turns the Tsinghua result from "reinforcement learning disappoints" into something larger: the boundary is set by where the knowledge comes from. We hold distill_pikafish, a network trained on engine-generated games, which is exactly that positive control.

**A complication to anticipate rather than discover late.** Table 7 shows the engine-taught network at 1501.5 ± 68.4 and the human-taught network at 1489.5 ± 68.2 in the same pool, a difference of 12.0 Elo against intervals of ± 68. On playing strength they are indistinguishable. If the distillation curve also fails to rise above the imitation curve, the contrast does not fire and the finding becomes harder to frame. That would itself be a reportable result, but it should be expected.

@FIG inline|tsinghua-fig7|research/papers/figures/sources/tsinghua-fig7.png|The positive control that experiment A5 reproduces. pass@k for a base model, an instruction-tuned model, a reinforcement-learning-trained model and a distilled model: the distilled curve sits above the base model at every k, while the reinforcement-learning curve does not. Reproduced from Yue et al. (2025), Figure 7. The project holds distill_pikafish, which is the same kind of positive control, with the caveat in Table 7 that it and the human-taught network are indistinguishable on playing strength.

## 7. JiangJun methods: non-transitivity measurements

@FIG inline|jiangjun-fig3|research/papers/figures/sources/jiangjun-fig3.png|The spinning-top geometry, measured for Xiangqi rather than argued for. On the left the game geometry, with an example of a non-transitive triple among AlphaZero agents inset. On the right the profile of real Xiangqi play: the horizontal axis is Nash cluster size, a measure of how much non-transitivity exists at a given strength, and it is widest in the middle of the rating range. Reproduced from Li et al. (2023), Figure 3. This is the same game as this project, which is why it is reproduced here rather than redrawn from the general description in Czarnecki et al.

JiangJun observes that a game's space of strategies has a transitive axis, along which stronger beats weaker, wrapped in non-transitive cycles where A beats B, B beats C and C beats A. Those cycles are widest at intermediate skill and narrow at the top and the bottom, which is the shape the spinning-top picture refers to. The practical consequence is that an agent trained only against its own most recent version can go round a cycle instead of improving, while appearing to win.

The measurements are cheap and their inputs already exist, subject to section 9.2.

### 7.1 B1, Nash clustering over the existing agent pool

**Cost:** about an hour, since the matrices exist and the computation is a small linear program. **Status:** runnable.

**Method.** Find the Nash equilibrium of the payoff matrix. The strategies it places weight on form the first cluster. Remove them and repeat on what remains. The index of a cluster measures transitive strength, and the size of a cluster measures how much non-transitivity exists at that strength.

**What it would establish.** Something sharper than the present wording. At the moment the result is reported as overlapping confidence intervals, which is a statement about measurement precision. Nash clustering would instead say whether the paradigms occupy one layer of the strategy space rather than a ladder, which is a structural claim about the game.

**Limitation, and it is a real one.** Czarnecki et al. generated roughly a thousand agents per game by sweeping search depth and simulation count in order to cover the skill range deliberately, and they included agents that try to lose. We have six paradigms plus a floor and an engine. Cluster sizes computed over a pool that small describe the pool, not Xiangqi, so the claim must be phrased as a statement about the agents compared.

@FIG inline|jiangjun-fig7|research/papers/figures/sources/jiangjun-fig7.png|Nash distributions over a population, compared between AlphaZero on the left and JiangJun on the right. Each band is one population: weight spread across many agents indicates non-transitivity at that level, weight concentrated on few indicates a clear best response. Reproduced from Li et al. (2023), Figure 7. Experiment B1 computes the same quantity over this project's pool, which is roughly fifty times smaller.

### 7.2 B2, counting three-cycles

**Cost:** minutes. **Status:** runnable.

**Method.** Finding the longest cycle in a strategy space is NP-hard, which means no efficient exact algorithm is known, so JiangJun counts cycles of length three instead. Binarise the payoff matrix so an entry is 1 where the row agent beats the column agent and 0 otherwise. The diagonal of that matrix cubed then counts the three-cycles passing through each agent. The result is exact and the implementation is one line.

**Limitation.** With around ten agents the number of possible three-cycles is small, so the measurement is coarse. It can show that cycles exist. It cannot support a claim about how non-transitivity varies with skill.

@FIG inline|f3|research/papers/figures/f3.png|A non-transitive cycle. A beats B, B beats C and C beats A, so no ordering of the three by strength exists. The diagonal of the cubed binarised payoff matrix counts cycles of this form.

### 7.3 B3, cycling among the project's own MCTS checkpoints

**Cost:** a few hours of play between three existing checkpoints. **Status:** runnable.

**Method and purpose.** JiangJun's motivating result is that three successive AlphaZero-style checkpoints from a single self-play run beat each other in a cycle, which is what turns non-transitivity from a theoretical worry into a demonstrated failure of the standard method. We hold three checkpoints from our own self-play run: mcts_agent3, mcts_agent3_v2 and mcts_agent3_v2.best. Playing them against one another with randomised openings and enough games per pairing would show whether the same cycling appears here.

**What it would establish.** If they cycle, that is an independent replication of JiangJun's motivating observation on a different system at a far smaller scale, which is a finding in its own right. If they do not, that is also worth reporting, since it bounds when the problem appears.

**Caution.** Three checkpoints admit only one possible three-cycle, so the outcome is a single observation rather than a measurement. The checkpoints also differ in training length, which is a confound: a cycle among them could reflect the stage of training rather than non-transitivity in the game.

@FIG inline|jiangjun-fig6|research/papers/figures/sources/jiangjun-fig6.png|Payoff matrices and the low-dimensional gamescapes derived from them, at three points in training. Red indicates the row agent beating the column agent. A pool with a strict strength ordering would show a clean split either side of the diagonal; these do not. Reproduced from Li et al. (2023), Figure 6.

### 7.4 B4, relative population performance

@FIG inline|jiangjun-fig5|research/papers/figures/sources/jiangjun-fig5.png|What the measurement looks like when it is run for a whole training run. On the left, population Elo rising and then flattening; on the right, relative population performance, which stays near zero and fluctuates rather than trending, meaning later populations were not reliably better than earlier ones. Reproduced from Li et al. (2023), Figure 5. Experiment B4 computes the right-hand quantity for a handful of checkpoints rather than a thousand.

**Cost:** a round-robin, which section 9.6 prices at 44 to 74 hours on the laptop, followed by one Nash computation. **Status:** the most expensive item proposed, and the only one that needs a scope decision first.

**Method.** Relative population performance, written v(A,B), compares two populations rather than two agents. It is the value of the Nash equilibrium of the matrix of outcomes between them. A positive value means population A genuinely improved on population B rather than cycling around it.

**What it would establish.** The strongest objection to a four-paradigm comparison is that it compares individual trained artifacts rather than the paradigms themselves: a different seed or a different stopping point might have given a different ranking. Treating each paradigm's checkpoints as a population and comparing populations addresses that objection directly, with one equation.

**Limitation.** We have at most two or three checkpoints per paradigm, and they were not saved with this use in mind. Populations of that size make the measure noisy, and the result would have to be presented with that stated.

@FIG inline|jiangjun-tab1|research/papers/figures/sources/jiangjun-tab1.png|Opponent selection strategies across eleven published algorithms. This project's self-play arm uses the first row, the latest checkpoint only, which is the cheapest strategy and the one most exposed to cycling. Reproduced from Li et al. (2023), Table 1.

## 8. Infeasible methods

These remain out of reach even with the server described in section 9.6. Two GPUs against the 90 used by JiangJun is a factor of forty-five in device count, so hardware of this kind narrows the gap without closing it.

@TABLE t8|What is not attempted, and the figure that decides it in each case.
| Method | What the original required | Position here |
|---|---|---|
| Training the JiangJun algorithm itself | 90 V100 GPUs, 78 of them dedicated to generating self-play games | One epoch of that exceeds this project's entire compute budget to date. Not attempted. |
| Exploitability as JiangJun computes it | An approximate best response trained per agent, roughly 150,000 steps on 40 V100 GPUs | Exploitability measures how badly a strategy loses to an opponent trained specifically to beat it, so it requires training that opponent. A cheaper substitute is to use Pikafish at a fixed depth as a probe opponent, but Pikafish is a strong general opponent rather than a tailored one. It must therefore be named a probe-opponent worst-case score and described as a lower bound, never as exploitability. |
| The spinning-top profile over human play | Over ten thousand human games binned by their published Elo ratings | Our corpus of human games carries no rating tags, so there is nothing to bin by. Ratings could be fitted from the graph of results first, which is possible and arguably methodologically stronger, but it is a separate piece of work. See section 9.5. |

## 9. Constraints on the results

### 9.1 Two confounds about what was warm-started from what

Both of these are the same mistake made twice: assuming a warm start was complete when it was partial. Each reached a document before anyone read the training code, so both are recorded here explicitly.

**The PPO agent is not a fine-tuned imitation policy.** Warm-starting PPO from the imitation checkpoint transfers only the shared body of the network, that is the input convolution and the residual tower. The policy and value heads belong to the reinforcement-learning library and begin from fresh weights. The two networks therefore share a feature extractor and nothing else. The consequence is a matter of interpretation rather than of arithmetic: the 244.7 Elo gap in Table 5 is real and its intervals do not overlap, but it is not reinforcement learning degrading the imitation policy, because that policy was never carried across. Only an imitation representation was. Any sentence of the form "reinforcement learning made the imitation policy worse" has to go, here and in the paper. The agent is named ILPPO in the results files, and that name is what carried the assumption.

**The MCTS agent is not the imitation network with search added to it.** It is warm-started from the imitation checkpoint and then trained further, so its weights are not the imitation network's. This was checked by comparing the two checkpoints, whose first convolutional layer differs in both checksum and mean. The convenient description "the same network, with and without search" is false of that agent and a reviewer would see it at once. The fix costs nothing, because the search agent takes a network as an argument: run the analysis with search over the frozen imitation checkpoint, and keep the trained agent as a separate arm answering a different question, namely how much of its strength comes from search and how much from the extra training.

@FIG inline|f2|research/papers/figures/f2.png|What each descendant inherited. Warm-starting PPO transfers only the shared body, so its policy head was never the imitation policy. MCTS training loads the whole network, which is why it is the only base-and-descendant pair available to sections 6.1, 6.2 and 6.4.

One consequence for section 6 is worth repeating. Only mcts_agent3_v2 is a true continuation of the imitation network, because MCTS training loads the whole network. Experiments A1, A2 and A4 depend on that relationship and use that pair. A3 and A5 do not depend on it, since they compare a network's own move ranking against the engine or against the move the search agent chose.

### 9.2 The head-to-head matrices were repaired, not re-measured

The original files mixed two different statistics: one half of each matrix held win rate and the other held score. The effect was that an agent which drew often read as losing every game. The values were recovered by solving against the score column of the corresponding Elo table, and the recovery was accepted only after refitting Elo from the recovered matrix reproduced the published column to within 0.05. That is a strong check, because it uses a constraint that was not used to produce the answer. The matrices are nonetheless a reconstruction, and any use of them should say so.

### 9.3 Ratings from different pools are not comparable

Each round-robin was fitted and then centred on 1500 independently, so ratings may be compared only within a single pool. Tables 5, 6 and 7 are therefore presented separately and never read across. The clearest illustration is the classical search agent, which appears at 1523.6, 1460.3, 1584.5 and 1473.7 in four pools without changing at all. The joint league described in section 9.6 exists to remove this limitation.

### 9.4 The leading hypothesis is not established

The project proposed that search guided by a learned network would rate highest. Table 6 gives it at 1690.9 ± 92.1 against imitation at 1597.1 ± 79.8, from 80 games per agent, and those intervals overlap substantially. The repaired head-to-head matrix agrees, with the search agent scoring 0.50 against imitation, which is level. The hypothesis is therefore not supported by the present evidence. The analysis proposed in section 6 does not require that gap to be significant, but the paper must not describe it as though it were.

### 9.5 The corpus is limited by rating tags rather than by size

This is the one place where the project is constrained by data rather than by computation. The human-game corpus carries no player ratings, which is what blocks the spinning-top profile in Table 8. The requirement is a *rated* corpus rather than simply a larger one, because ratings are what allow human play to be grouped by strength. Collecting or fitting them is the next piece of data work planned. Whether a larger corpus would also raise the imitation baseline has not been tested, so no benefit is claimed for it here.

### 9.6 Scale, hardware and the cost of the round-robin

Every result reported above was produced on one consumer laptop GPU, an RTX 4060 Laptop with 8 GB of memory, on the order of 100 GPU-hours in total. Sustained training caused thermal throttling, which was managed by running in cooled bursts with reduced batch sizes. Conclusions are therefore indexed to that scale, and the document says so rather than implying generality. The Tsinghua authors are careful in the same way, leaving open whether scaling reinforcement learning further would eventually break the boundary they identify.

Since those runs the supervisor has provided a server with two NVIDIA RTX 5880 Ada Generation GPUs, 48 GB each. Nothing in this document has been run on it, so it is reported as a resource and not as a result.

The round-robin that experiment B4 needs is priced as follows. The joint league is stopped at 6 of 55 pairs; it stopped on 21 November and nothing is running. At the observed rate the full pool is roughly 74 hours, and the classical search agent at depth 3 accounts for about 30 of those: at depth 3 it took over 10,000 seconds against a single opponent where depth 2 took 2,809. Dropping the depth-3 agent removes about 30 hours and costs no claim, because in the project's own taxonomy search depth is a lever within the classical-search row rather than a paradigm of its own. The six finished pairs remain valid either way. On the server the pairings are independent of one another and can be split across the two devices, and the memory headroom removes the reduced batch sizes, but no speed-up is quoted because none has been measured.

### 9.7 Determinism

The neural agents play deterministically. This has already distorted a result once: before opening randomisation was added, a hundred-game match between two of them consisted of two distinct games repeated fifty times each, and the confidence interval computed from 100 games was overstated by roughly a factor of seven. Every new experiment must randomise openings, and results obtained with and without randomisation must not be pooled.

## 10. Figures, their sources and the discipline that governs them

The figures in this document come from two places, and the distinction matters
more than it may appear.

Three are drawn by scripts/make_figures.py and are schematics: they show a
structure and report no measurement, so drawing them is honest. They are
Figure 1, the shared apparatus; the three-cycle in section 7.2; and the warm
start diagram in section 9.1. Each regenerates from that script, so a label can
be corrected without redrawing anything.

Nine are reproduced from the two source papers and are other people's
measurements. Every one names its source in its own caption, and none is
presented as a result of this project. They were cut from the papers in the
repository at 300 dpi by scripts/extract_paper_figures.py rather than captured
from the screen, because a screen capture is fixed at the screen's resolution
and the smallest came out at about 70 dpi for the width used here.

Reproducing a figure with its source named is fair use in a supervisory report.
If any of them is to appear in a submitted paper, the licence of that paper has
to be checked first, since not every preprint permits it.

One figure that belongs in this document is deliberately absent.

@TABLE t9|The figure this document still lacks, and why it may not be drawn by hand or by an image model.
| Figure | Placement | What it must show | Why it is not here |
|---|---|---|---|
| Fitted ratings with intervals | Section 5 | The ratings of Table 6 as points with their 95 per cent intervals drawn to scale, so that the overlap between the top two is visible rather than asserted | It reports this project's own measurements. It must be plotted from results/exp1_agent3_v2/exp1_elo.csv, because a drawn version would show tidy separated bars, which is the opposite of the point |

This project's own pass@k curves are not listed even as a gap, because the data
does not exist: they are the output of experiment A3, which has not been run.
Drawing a plausible crossover before measuring one would be inventing the
central result.

That standard is the same one this document applies to its numbers. An image
model asked for a chart produces plausible curves, and a reader cannot tell an
invented curve from a measured one. In a project whose argument is that results
are often reported as stronger than their evidence supports, a drawn curve
presented as data would undermine the argument it was meant to illustrate.

The same lesson arrived from the other direction while these figures were being
made. The three schematics were first specified as prompts for an image model,
and the first result came back as five empty rectangles, which is exactly what
the prompt asked for, because it forbade text. Five further rounds produced the
visual style used here but never the details that carry the meaning: two search
trees that had to be identical came out different every time. An image model is
the right tool for an illustration and the wrong tool for a diagram.
