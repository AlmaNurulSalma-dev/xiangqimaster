@META title | XiangqiMaster
@META subtitle | Teaching a machine Chinese chess (象棋), and measuring honestly what makes it stronger
@META kicker | Project document, first submission
@META author | Alma Nurul Salma
@META id | Student ID L25020007
@META school | 南京晓庄学院
@META supervisor | Supervisor: Prof 吴海勇
@META cover | research/figures/project_doc/screens/05_ai_vs_ai_review.png

# 0. At a glance

> One game, one neural network, one evaluation league and eleven ways of choosing a move. The project asks which way of learning works best at a fixed, modest scale, and then asks the harder question: *why* the winner wins.

@STATS 141,356 | human master games read and checked ;; 1,149,349 | parameters in the one network every learned agent shares ;; 5,500 | league games behind one Elo scale ;; 2,000 | positions where every legal move was scored by an engine

XiangqiMaster is my master's thesis project on Xiangqi (象棋, Chinese chess). It began as a controlled comparison of the main families of game-playing artificial intelligence: classical search, imitation of human experts, reinforcement learning from self-play, search guided by a learned network and distillation from a superhuman engine. Every agent is built on the same rules engine, the same board encoding and, where it learns, the same policy-value network, so that the only thing that differs between two agents is the way it decides what to play.

The first result shaped everything after it. Almost every lever pulled on the network itself made no measurable difference: four times the capacity, a superhuman teacher, more training. The one thing that made the network stronger was **search at decision time**. Following my supervisor's direction, the second half of the project therefore studies *why* search helps. Measured move by move against the Pikafish engine, the answer so far is that search does not discover new moves. It chooses better among the few moves the network already ranks highly, and it needs both halves of the network to do so: the policy to propose candidates and the value head to choose between them.

This document is the first version of the project write-up. It follows the structure the course asks for: background, research objectives, the main content of the research, the main technologies, the problems that had to be solved and how they were solved (with design and code), a summary and the references.

@BOX How to read the numbers in this document
Every figure here was checked against the file that produced it, and the file is named. A rating comes with its 95% confidence interval and the number of games behind it; a proportion comes with the number of positions. Where something has not been checked, the text says so. This is deliberate: the thesis is partly an argument about honest measurement, so a number that looks better than its evidence would undermine its own premise.
@END

@CONTENTS

# 1. Background

> Four historically separate answers to the question "how should a machine decide what to play?" have never been compared on equal terms. Xiangqi is a good place to do it.

## Why compare paradigms at all

Computer game playing has produced several distinct ways of building a player. **Adversarial search**, the oldest, looks ahead through moves and replies and scores the positions it reaches with a hand-written evaluation; it goes back to von Neumann's minimax theorem (1928) and Shannon's 1950 paper on programming a computer to play chess. **Imitation learning** trains a network to predict the move a human expert would play; AlphaGo's first policy network was trained exactly this way on human Go games (Silver et al., 2016). **Reinforcement learning** lets an agent improve from the outcomes of its own games, with algorithms such as Proximal Policy Optimisation (Schulman et al., 2017). **Search guided by a learned network**, the AlphaZero family (Silver et al., 2017; 2018), combines the two: a network proposes and evaluates, and Monte Carlo tree search looks ahead.

Each of these was demonstrated on a different game, with a different architecture and at a very different computational scale. The engineering question a practitioner actually faces, *given one game and a fixed budget, which of these should I build?*, therefore cannot be answered from the literature. Comparing published Elo ratings across papers compares everything at once: the game, the network, the data and the hardware.

## Why Xiangqi

Xiangqi is the most widely played board game in China. It is a two-player, zero-sum game of perfect information, so the classical theory of game search applies to it unchanged, but it is harder to search than Western chess: its branching factor is about 38 against about 35, a typical game is about 95 plies (single moves by one side) long against about 70, and its estimated game-tree complexity is around 10^150 against 10^123. Its rules also contain traps that make a correct simulator a real engineering task: the cannon captures only by jumping over exactly one piece, the horse can be blocked at its first step, the generals may never face each other on an open file, and each general is confined to a small palace.

Academically, Xiangqi is under-served. There are a handful of single-system papers, including JiangJun (Li et al., 2023), a recent Monte Carlo tree search player (Yilmaz et al., 2025) and Xiangqi-R1, which trains a language model to reason about positions (Chen et al., 2025), but to my knowledge none of them compares paradigms under controlled conditions. Practically, the game has two things a rigorous study needs and that cost nothing: a large public corpus of professional games, and Pikafish, a strong open-source engine that can serve both as an opponent and as an impartial judge of individual moves.

@PULL Comparing published ratings across papers compares everything at once: the game, the network, the data and the hardware.

## The second question

In November 2026 my supervisor, Prof 吴海勇, pointed the work towards a different kind of contribution: rather than only reporting which method works, analyse *why* it works. The model for this is a study from Tsinghua University (Yue et al., 2025), which asked whether reinforcement learning really gives a language model new reasoning ability. By letting the model sample many answers and measuring pass@k, the chance that at least one of *k* answers is correct, the authors showed that reinforcement learning mostly makes answers the base model could already produce more likely to be chosen.

This project is well placed to ask the same question of search. Search is the method everyone agrees works; the network it searches over is the "base model"; and Pikafish can score every legal move in a position to the hundredth of a soldier, which is a stronger verifier than the answer-matching available for language tasks.

## The scale, stated once

Every result in this document was produced on one gaming laptop: an HP Victus 16 with an NVIDIA GeForce RTX 4060 Laptop GPU (8 GB), an Intel Core i7-13700HX and 31.7 GB of memory, checked on the machine on 14 December 2026. Comparable published systems used three to four orders of magnitude more computation. I report the scale as a parameter of the study rather than apologising for it: the conclusions are conclusions about *this* scale, and the interesting question is which of them would survive a larger one.

# 2. Research objectives

> Three questions about ranking, one about mechanism, and a demonstrator that shows both to a non-specialist.

## The comparison

The first objective is a fair comparison. With the domain, the board representation, the network architecture and the evaluation protocol all held constant, only the source of the training signal is allowed to change. The design is summed up in one table: one row per source of knowledge, one agent per row.

@TABLE agents | The agents in the study. Each is defined by where its knowledge comes from; everything else is shared.
| Agent | What it learns from | Role |
|---|---|---|
| Random | nothing | the floor, and the anchor of the Elo scale |
| Minimax, depth 1 to 3 | a hand-written evaluation and search depth | classical search, no learning |
| Imitation | 141,356 human master games | behavioural cloning |
| PPO from scratch | its own games, reward only | reinforcement learning without search |
| Imitation, then PPO | human games, then its own games | does a human start help reinforcement learning? |
| MCTS v2 | its own games with search | the AlphaZero recipe |
| Distilled, 1x and 4x | 5,000 Pikafish games | learning from a superhuman teacher |
| Pikafish, depth 8 | not trained here | the ceiling |

Three research questions follow from the design.

- **RQ1, ranking.** With everything else held constant, how do the paradigms rank on one Elo scale?
- **RQ2, the imitation effect.** Does starting reinforcement learning from an imitation policy improve the final agent, or constrain it?
- **RQ3, the binding constraint.** When an agent stops improving, what is responsible: search depth, network capacity, data or the algorithm?

## The mechanism

The second objective, added in November 2026, is to explain the one effect the comparison found: why search over the network beats the network alone. The hypothesis under test is **search as reweighting**: search re-ranks the network's own candidate moves rather than finding moves the network did not consider. Each experiment was designed so that a specific result would contradict this hypothesis, and each decision rule was written into its analysis script before the data were analysed.

## The demonstrator

The third objective is practical. The thesis will be defended in front of examiners who are not specialists in game-playing AI, so the project includes an interactive web demonstrator in which anyone can play against the agents, watch two of them play, see every move graded by the engine and put one position to several agents at once. Since December it also contains one bot per arm of the mechanism experiments, so the demo shows *why* search helps as well as *who* is strongest.

@BOX What this project does not claim
Engine-level play is not a target at this scale, and nothing here claims it. The contribution is a controlled comparison, an attribution of what limits each paradigm, and a measured account of what search does, all at a stated and modest scale. A ranking whose confidence intervals overlap is reported as no separation, not dressed up as a result.
@END

# 3. Main content of the research

> Three pieces of work: a league in which every paradigm meets every other, a set of experiments that take search apart, and a demo that puts both in front of a person.

## 3.1 One apparatus for every agent

The core design decision is that every agent, however different inside, exposes one method: `select_move(board) -> action`. The rules engine, the 2,086-move action space and the board encoder are shared by all of them, and every learned agent uses the same policy-value network. Nothing else about an agent is visible to the rest of the system, so the tournament code, the evaluation and the demo treat a random mover and a tree search identically ({{f:apparatus}}).

@FIG apparatus | research/figures/project_doc/f01_apparatus.png | The apparatus. Everything above the red line is shared; only the decision function below it changes between agents. One league and one judge evaluate them all, so a difference between two agents can only come from how they decide.

The network is an AlphaZero-style residual network sized to train in hours on an 8 GB laptop GPU ({{f:network}}). It reads the board as 14 planes of 10 by 9 (one plane per piece type and colour) and has two outputs: a **policy**, a probability for each of the 2,086 possible moves, masked so that only legal moves can be chosen, and a **value**, one number between -1 and +1 estimating who is winning.

@FIG network | research/figures/project_doc/f02_network.png | The policy-value network shared by every learned agent: a 3x3 input convolution, ten residual blocks of 64 channels and two heads, 1,149,349 parameters in total. The policy says which moves are worth playing; the value says how good the position is. The value head ends in tanh (the hyperbolic tangent), a function that squeezes any number into the range -1 to +1, so the value reads as a verdict: +1 a certain win for the side to move, -1 a certain loss, 0 level.

## 3.2 The data

The human games come from the public CGLemon/chinese-chess-PGN collection, which gathers two archives in standard PGN notation: 99,813 games from dpxq (东萍象棋网) and 41,743 from World Xiangqi Federation records. The dataset I had originally planned to use, advertised as about 800,000 games, turned out not to exist, and a scraper I tried for dpxq could not run because its browser driver was missing; the ready-made archive replaced both.

The pipeline reads each game, converts its moves into board coordinates and turns every position into a training example. Rather than validating every move of every game, which the source had already filtered for illegal games, a random sample of 500 games is replayed through my own rules engine as a check; all 500 were legal. Games under 10 or over 300 plies are dropped, and since 27 November identical games are removed before splitting, for reasons explained in section 5 ({{f:data}}).

@FIG data | research/figures/project_doc/f03_data.png | From raw archives to the clean training split (dataset D1). The two archives shared tens of thousands of identical games; removing them left 109,421 unique games, split 80/10/10 by game rather than by position so that no game contributes to both training and testing.

Two further datasets support the other paradigms. **D2** is 5,000 games of Pikafish against itself at depth 8, each starting with six random opening moves so that the games differ: about 815,000 positions, used to train the distilled networks. **D3** is the replay buffer of the self-play search agent.

## 3.3 Training the agents

Each paradigm was trained on the same laptop between 1 and 26 October 2026; the training log records every run with its command and its outcome.

- **Imitation learning** trains the policy to predict the master's move (cross-entropy) and the value to predict the result (mean squared error): 30 epochs over about 9.3 million positions, roughly 17 minutes an epoch. On the clean test split the network predicts the master's exact move 33.0% of the time, 41.2% when illegal moves are masked out, and has it in its top three 65.8% of the time ({{f:accuracy}}).
- **PPO**, a reinforcement-learning algorithm, was trained by self-play for about 250,000 steps per run, from scratch and starting from the imitation network, using MaskablePPO so that only legal moves can be chosen.
- **MCTS v2** follows the AlphaZero recipe: the agent plays itself with 100 simulations a move, and the network learns to predict search's choices and the game outcomes; it is warm-started from the imitation network.
- **Distillation** trains the same network on Pikafish's moves instead of human ones, once at the standard size and once with four times the capacity (128 channels, 15 blocks).

@FIG accuracy | research/figures/project_doc/f06_accuracy.png | How often the imitation network predicts the human master's move on the clean test split (162,502 positions from 2,000 test games). Openings are largely book moves and easy to predict; the endgame, where a single precise move matters most, is hardest.

## 3.4 The joint league

Early in the project each experiment produced its own Elo table, and each table was centred separately, so the six tables could not be compared with one another. I replaced them with one **joint league**: all eleven agents in one pool, every pair playing 100 games with colours balanced, each game starting from six random opening plies. The league ran for 45.8 hours over 55 pairs and 5,500 games and saved every finished pair to disk, so it could resume after each interruption. Ratings are fitted to all results at once with a Bradley-Terry model, and the scale is anchored on the random agent at 1500, because random is the one player whose strength is defined exactly.

@FIG elo | research/figures/project_doc/f04_elo.png | The joint league: Elo with 95% intervals, 1,000 games per agent. Minimax at depth 3 rates highest below the engine; imitation and self-play search sit together; both reinforcement-learning agents are the weakest learned players.

@TABLE league | The joint league (results/league/elo_random1500.csv). Score counts a win as 1 and a draw as 0.5, over each agent's 1,000 games.
| Agent | Paradigm | Elo | 95% interval | Score |
|---|---|---|---|---|
| Pikafish, depth 8 | engine | 2484.8 | ± 87.2 | 0.985 |
| Minimax, depth 3 | classical search | 1937.6 | ± 23.6 | 0.705 |
| Imitation | imitation learning | 1835.3 | ± 21.9 | 0.590 |
| MCTS v2 | self-play with search | 1828.7 | ± 21.8 | 0.582 |
| Minimax, depth 2 | classical search | 1781.8 | ± 21.6 | 0.523 |
| Distilled, 4x | engine distillation | 1754.1 | ± 21.5 | 0.488 |
| Distilled, 1x | engine distillation | 1738.1 | ± 21.6 | 0.468 |
| Minimax, depth 1 | classical search | 1665.9 | ± 22.2 | 0.375 |
| Imitation, then PPO | reinforcement learning | 1603.2 | ± 23.5 | 0.298 |
| PPO from scratch | reinforcement learning | 1603.2 | ± 23.5 | 0.298 |
| Random | floor | 1500.0 | ± 27.6 | 0.188 |

Four findings stand out. First, **imitation and self-play search cannot be separated**: 1835.3 and 1828.7, with intervals that overlap almost entirely. My original hypothesis, that the search agent would rank highest, is therefore reported as failed. Second, **reinforcement learning from reward alone did not work at this budget**: both PPO agents rate 1603.2, and most of their games against random reached the move limit, because a win-or-loss signal is far too sparse to learn from in a few hours. Third, **a superhuman teacher did not help**: the distilled networks rate below human imitation, and four times the capacity bought 16 Elo, within the noise. Fourth, **classical search at depth 3 outrates every learned agent**, even though, as section 3.5 shows, its individual moves are approved by the engine less often. That last point is not yet explained.

The full matrix of results ({{f:h2h}}) shows the same picture pair by pair, and it carries a lesson of its own: an earlier version of this matrix mixed two different statistics, and section 5 describes how that was caught.

@FIG h2h | research/figures/project_doc/f05_head_to_head.png | Head-to-head scores from the joint league, 100 games per cell, rows sorted by Elo. Each cell is the row agent's score (win = 1, draw = 0.5), so blue means the row agent did better and red worse; every pair of opposite cells sums to exactly 1.

@PULL Almost every lever pulled on the network itself was flat. The one thing that added strength was search at decision time.

## 3.5 Taking search apart

The league says search helps; the mechanism experiments ask how. Instead of playing games, they score single moves. For 2,000 positions, one from each of 2,000 distinct games in the clean test split, Pikafish at depth 12 scores **every legal move**, and all the scores are stored, so any threshold can be recomputed without the engine. A move is **approved** if it is within 50 centipawns (half a soldier) of the engine's best; the conclusions are the same at 25 and at 100 centipawns.

The network under study is the imitation network, **frozen**, and search is Monte Carlo tree search at 400 simulations over it. Nothing is retrained, so the only difference between "network" and "search" is the search itself.

@FIG passk | research/figures/project_doc/f07_pass_at_k.png | Move-level pass@k on 2,000 positions: the share where at least one of the network's top-k moves is approved. Search, which plays a single move, is approved 0.755 of the time: better than the network's first choice (0.683) and below what its top three would offer (0.858). Random moves are shown for scale.

**Search improves on the network and stays inside its list.** Search is approved more often than the network's own first choice: 0.755 against 0.683, with 259 positions where only search is approved and 115 where only the network is (paired McNemar test, p < 0.0001). Its move lies in the network's top ten in 95.2% of positions and never outside its top fifty. A negative control shows why that number needs care: moves by players that share no weights with the network, such as minimax and the distilled network, already fall in its top ten 71.6% and 85.8% of the time. Search's excess over each control is still highly significant.

**Search helps most where moves are expensive.** Grouping positions by how much a typical legal move costs ({{f:where}}), the gain grows from +1.8 points in the easiest fifth to +13.2 in the hardest. Holding the density of good moves fixed, it is still +5.9 points [+2.1, +9.6].

@FIG where | research/figures/project_doc/f08_where_search_helps.png | Where search helps: gain in approval over the network's first choice, by fifths of 2,000 positions ordered by the median cost of a legal move, with 95% bootstrap intervals. In easy positions almost any reasonable move is fine and search has little to add.

**The two heads only work together.** {{f:ablation}} sets the ablations side by side. Cutting the policy to its five best moves at every node costs nothing, but cutting it to one removes the whole gain: search does its work inside a list of about five moves. Replacing the value head with a constant turns search into a copy of the network's first choice; replacing it with random noise makes search leave that choice almost as often as the real value does, but for worse moves, and it ends below the network without search. A uniform policy with the real value head reaches only 0.519.

@FIG ablation | research/figures/project_doc/f09_ablation.png | Taking search apart, 2,000 positions, Wilson 95% intervals. Search gains only when both the policy (which moves to consider) and the value head (which of them is best) are informative; removing either brings it to, or below, the network alone.

**The value head need not be precise, and more search keeps helping.** Adding random noise to the value at every leaf costs nothing up to a standard deviation of 0.2, and the gain is gone by 0.8 ({{f:noise}}); search averages independent errors away. And approval does not stop at 400 simulations, as I had predicted ({{f:saturation}}): on all 2,000 positions it rises by about one point per doubling, to 0.787 at 3,200 simulations, while the share of positions where search keeps the network's first choice falls from 78% at 25 simulations to 49% at 3,200.

@FIG saturation | research/figures/project_doc/f10_saturation.png | More search keeps helping, slowly. *Left:* approval against simulations per move on 2,000 positions, with 95% intervals; the grey band is the network alone. My pre-registered prediction, saturation by 400 simulations, failed. *Right:* the share of positions where search plays the network's own first choice keeps falling as search grows.

@FIG noise | research/figures/project_doc/f11_value_noise.png | The value head need not be precise. Approval when random noise of the given standard deviation is added to the value at every leaf, 500 positions, Wilson 95% intervals: the gain survives noise up to 0.2 and is gone by 0.8.

@TABLE mech | Each mechanism experiment, the prediction it tested and the outcome, on 2,000 positions unless stated.
| Experiment | Prediction | Result | Outcome |
|---|---|---|---|
| Pass@k | search beats the network's first choice | 0.755 against 0.683, p < 0.0001 | held |
| F, negative control | top-10 coverage exceeds non-search players | 95.2% against 71.6% to 85.8% | held, effect smaller than it first looked |
| D, where it helps | gain grows with the cost of a typical move | +1.8 to +13.2 points across fifths | held |
| B3, degrade the policy | cutting the policy removes the gain | top 5: 0.756; top 1: 0.691; uniform: 0.519 | held; strict form failed (rare rescues) |
| B1, more simulations | approval saturates by 400 | +1.2 points [+0.2, +2.2] from 400 to 800 | **failed**: about a point per doubling |
| C, remove the value | without the value, no gain | value 0: 0.684; noise: 0.631 | held |

## 3.6 The demonstrator

The demo is one hand-written HTML file and a small Python server, with no framework and no build step, so it runs offline in an examination room. It is styled as a pixel-art Chinese street: a landing page, a loading screen, and a roster of opponents, each with a portrait, a story and a five-block strength meter with its league Elo ({{f:roster}}).

@SHOT2 landing | research/figures/project_doc/screens/01_landing.png | roster | research/figures/project_doc/screens/03_choose_opponent.png | *Left:* the landing page. *Right:* choosing an opponent. Eight league agents ordered from weakest to strongest, each card carrying its Elo from the joint league.

Below the eight league players sit five **search experiment** bots, one per arm of the mechanism experiments ({{f:bots}}). Each runs search over the same frozen network the experiments used, with one part of the search removed exactly as the experiment removed it. At the experiments' 400 simulations they reproduced the stored experiment moves in 15 of 16 positions tried; the one miss is an exact tie in visit counts.

@SHOT bots | research/figures/project_doc/screens/03b_experiment_bots.png | The five search-experiment bots. Playing them in order shows the result of section 3.5 at the board: search helps only with both the network's list of moves and its judgement, and without the list it is worse than no search at all. They were not played in the league, so their cards carry no Elo.

@TABLE bots | The experiment bots and the arm each one plays. Approval is from the 2,000-position experiments; the network alone scores 0.683.
| Bot | What is changed in the search | Approved |
|---|---|---|
| The Scholar | nothing: the network plus search | 0.755 |
| The Stubborn One | search may follow only the network's top move | 0.691 |
| The Dreamer | the value head returns 0 | 0.684 |
| The Gambler | the value head returns random numbers | 0.631 |
| The Wanderer | the policy is replaced by equal weights | 0.519 |

During a game the board sits in the centre with a bar showing who is ahead; every move is graded against the engine (brilliant, best, good, inaccuracy, mistake, blunder) and marked on the board and in the move list; and the right-hand panel plots the engine's reading of the lead after every move ({{f:review}}). At the end the whole game is reviewed at depth 10, and a **Compare** panel puts the current position to several agents at once, with each one's move and the engine's score for it ({{f:compare}}).

@SHOT review | research/figures/project_doc/screens/05_ai_vs_ai_review.png | A finished game between Pikafish and the imitation network, stepped back to move 35. The last move is graded on the board and explained on the right; the engine review counts each player's marks; the curve shows the lead after every move.

@SHOT compare | research/figures/project_doc/screens/07_compare.png | Same position, different answers. Four agents are asked about one position; each answer carries the engine's score, and the best of them is marked. The search agent also shows the candidate moves its network proposed.

# 4. Main technologies

> A small, deliberate stack: one language, one deep-learning library, one engine and a handful of statistical tools, chosen so that everything runs on one laptop and can be reproduced.

## 4.1 The stack

@TABLE stack | The technologies used, and what each does in the project. Versions were checked on the training machine on 14 December 2026.
| Technology | Used for |
|---|---|
| Python 3.12 | the whole research code base: rules, data, training, evaluation |
| PyTorch 2.14.1 with CUDA 12.6 | the policy-value network, imitation and distillation training, MCTS |
| Gymnasium | the environment interface every agent plays through |
| Stable-Baselines3 and sb3-contrib | PPO, in its MaskablePPO form so that only legal moves are chosen |
| NumPy | board arrays, masks, statistics |
| Pikafish (release 2026-09-06) | opponent in the league, teacher for distillation and judge of every move, over the UCI protocol |
| pytest | the test suite, one folder per source package |
| Matplotlib | every chart in this document, drawn from the result files |
| HTML, CSS and JavaScript, Python http.server | the web demonstrator, with no framework and no build step |
| Streamlit and Plotly | an earlier analysis dashboard with five pages |
| reportlab, pdfplumber and Playwright | building and checking the PDF documents, and the screenshots in them |

## 4.2 The rules engine

Every result depends on a correct simulator, so the rules are my own code rather than a library: the board, each piece's movement, legal-move generation including the flying-general rule and the blocked horse, an action space that numbers all 2,086 possible from-to moves, and an encoder that turns a position into the 14 x 10 x 9 tensor the network reads. The engine also speaks the UCI protocol to Pikafish, and reads the two notations the source archives use.

## 4.3 Monte Carlo tree search with a learned network

At each move, search runs a fixed number of simulations. Each simulation walks down the tree choosing moves by the **PUCT** rule, which balances a move's average value so far against the prior probability the policy gives it and how rarely it has been tried; it expands the position it reaches, asks the value head how good that position is instead of playing the game out, and passes the result back up the path. The move visited most often is played. The selection step is a few lines of code:

```python
def _select_child(node: Node, c_puct: float) -> tuple[int, "Node"]:
    """Pick the child maximizing the PUCT score."""
    sqrt_total = np.sqrt(node.visit_count)
    best_score = -np.inf
    for action, child in node.children.items():
        q = -child.value()  # child value is from the opponent's perspective
        u = c_puct * child.prior * sqrt_total / (1 + child.visit_count)
        score = q + u
        if score > best_score:
            best_score, best_action, best_child = score, action, child
    return best_action, best_child
```

This short function is why the mechanism result is plausible: the prior *P* decides which children ever receive visits, and the value *Q* decides which of them keeps receiving them. Remove *P* and search explores everything thinly; remove *Q* and it simply follows *P*.

## 4.4 Measurement and statistics

- **Elo**, fitted to all games at once with a Bradley-Terry model and reported with 95% intervals; a difference of 400 points means the stronger side expects to score about 91%.
- **Move-level pass@k and approval**, the instrument built for the mechanism study, with every legal move scored by Pikafish at depth 12 (MultiPV wide enough to cover every legal move).
- **McNemar's test** for paired comparisons on the same positions, **Wilson intervals** for proportions, **bootstrap intervals** resampled over positions, and exact binomial tails for small counts.
- **Pre-registered decision rules**: each analysis script contains its rule before the data are analysed, so a result cannot be reinterpreted after it is seen.

@BOX Why the language-model version of pass@k could not be copied
Two differences were found by checking rather than assumed. A Xiangqi position has about 40 legal moves, so pass@50 asks whether *any* legal move is approved, which is true by construction: there is no "large k" and the crossover curve of the Tsinghua paper cannot exist here. And a network's top-k is a fixed ranking, not k random samples, so the unbiased pass@k estimator applies only to the random-move baseline. The instrument was redesigned for Xiangqi before any result was claimed.
@END

# 5. Problems, and how they were solved

> Most of the real work was here. Some problems were expected; the most instructive ones were defects in results that already looked publishable.

The table below lists the main problems in the order they were met. The ones marked *solved* are closed and their fix has been validated; the ones marked *open* are described in section 5.9.

@TABLE problems | Problems met so far, how each was found and what was done.
| Problem | How it showed itself | Solution | Status |
|---|---|---|---|
| No usable dataset | the planned source did not exist; the scraper could not run | public PGN archive and my own pipeline | solved |
| Training kept being interrupted | cloud sessions dropped mid-epoch; the laptop overheated | checkpoints inside epochs and resume everywhere | solved |
| Self-play search lost strength | Elo fell from 1703 to 1582 across resumes | the replay buffer is saved with the checkpoint | solved |
| Six Elo tables that could not be compared | each was centred separately | one joint league with a fixed anchor | solved |
| A corrupt head-to-head matrix | an agent showed 0.0 while its score column said 0.540 | matrices recovered and checked against the Elo fit | solved |
| Deterministic agents replayed one game | an average game length of exactly 51.5 plies | six random opening plies per game | solved |
| "Same network with and without search" was false | the two checkpoints' first layers differ | search over the frozen imitation network | solved |
| Test positions leaked into training | 36.9% of test positions also occurred in training | deduplication by move sequence; network retrained | solved |
| The league is not reproducible from its seeds | a control pair replayed differently | reported; the fix is a new protocol | open |

## 5.1 Building a dataset that did not exist

**Problem.** The thesis plan depended on a dataset of about 800,000 games that, when checked in September 2026, returned a 404 page. A second candidate turned out to be processing code rather than data, and a scraper for dpxq failed because its browser driver was missing.

**Design.** I switched to the CGLemon collection and wrote a pipeline that accepts the notations the archives actually use: a PGN adapter, a parser for WXF and ICCS coordinate notation, a game loader that turns each game into positions and a pipeline that runs the chain end to end with a legality spot check. Splits are made **by game, never by position**, because positions from one game are near-copies of each other.

**Result.** 141,356 games of legal length, of which a random 500 were replayed through my own rules engine without a single illegal move.

## 5.2 Training on a laptop that keeps stopping

**Problem.** Colab disconnected in the middle of epochs, and the laptop throttled under sustained load and twice shut down mid-run.

**Design.** Every long job checkpoints *inside* an epoch and can resume from the last checkpoint: imitation training, PPO, self-play and the league itself, which appends each finished pair to a file and skips finished pairs on restart. The first self-play run taught a further lesson: each resume silently emptied the replay buffer, and the agent's rating fell from 1703 to 1582 in its own table. Version 2 saves the buffer to disk with the checkpoint, keeps the best checkpoint and runs as a detached process.

**Guarding the protocol.** Resuming is only safe if the resumed run plays the same experiment. The league runner refuses to resume across a change of protocol rather than silently mixing two kinds of game in one pool:

```python
# Pairs played from the fixed opening are not comparable with pairs
# played from randomised ones, so resuming across the change is refused
# rather than silently producing a mixed pool.
old = {v.get("opening_random_plies", 0) for v in done.values()}
if old != {opening_random_plies}:
    raise ValueError(
        f"opening_random_plies changed: {pairs_path} holds pairs played "
        f"with {sorted(old)} random opening plies, but this run asks "
        f"for {opening_random_plies}. Those are different protocols; "
        "start a new out_dir.")
```

## 5.3 A fair comparison: one league, one anchor

**Problem.** Six earlier Elo tables were each centred on their own pool, so a rating of 1690 in one meant something different from 1690 in another.

**Design.** One pool of eleven agents, all 55 pairs, 100 games each with colours balanced, one Bradley-Terry fit. The scale is anchored on random at 1500 rather than on Pikafish, because no defensible absolute rating exists for Pikafish at depth 8, while random's strength is exact by definition. Minimax at depth 3 stayed in the pool although its pairs took about 19 hours, because a pool with a missing row is not one comparable pool.

## 5.4 Three defects in results that looked finished

These three are the most instructive problems of the project, because each produced a plausible, published-looking number that had already reached other documents.

**The head-to-head matrix mixed two statistics.** One half of the matrix held win rate and the other half score, so an agent that drew most of its games looked as if it lost them all: Minimax at depth 2 showed 0.0 against everyone while its own score column said 0.540. The matrices were recovered from the raw results, and the repair was accepted only because refitting Elo from the recovered scores reproduced the published ratings to within 0.05 points, a check that had not been used to produce them. The figure script now asserts that every pair of opposite cells sums to exactly 1.

**Deterministic agents replayed one game.** A 100-game match between two neural agents turned out to contain two distinct games, each repeated fifty times; an average length of exactly 51.5 plies gave it away. The confidence interval computed from n = 100 was therefore about seven times too narrow. The fix was the same device the engine dataset already used: six random opening plies at the start of every game. The league was restarted under that protocol.

**"Search uses the same network as imitation" was false.** The self-play search agent is warm-started from the imitation network but then trained further, and comparing the two checkpoints' first convolution showed that the weights differ. Any comparison between the two agents is therefore not "the same network with and without search". All the mechanism experiments run search over the **frozen** imitation network instead, which the code already supported.

@PULL Each defect looked plausible, survived review and was caught by checking a number against a second source.

## 5.5 The dataset leak

**Problem.** The two source archives overlap. 141,356 games held only 109,421 distinct move sequences, and 36.9% of the positions in the first test split also appeared, verbatim, in training. The first accuracy figure, 34.3%, was therefore partly measured on training data.

**Design.** Duplicates are removed by their full move sequence before splitting. A move sequence determines the position after every ply, so an identical sequence is the identical game; the game's result is deliberately left out of the key, and repeats with disagreeing results are counted as a labelling conflict rather than kept as two contradictory training signals.

```python
def dedupe_games(games: list[Game]) -> tuple[list[Game], dict]:
    """Drop games whose move sequence is a verbatim repeat of an earlier one."""
    seen: dict[tuple, int] = {}          # move sequence -> index of the keeper
    unique: list[Game] = []
    duplicates = conflicting_outcomes = 0
    for game in games:
        key = game.moves
        if key in seen:
            duplicates += 1
            if unique[seen[key]].outcome != game.outcome:
                conflicting_outcomes += 1
            continue
        seen[key] = len(unique)
        unique.append(game)
    ...
```

**Result.** The network was retrained on the clean split and the accuracy republished as 33.0%. The old table is kept, labelled as contaminated, because earlier documents cite it and the two must be told apart.

## 5.6 Measuring *why*: building the instrument

**Problem.** Game results cannot explain a mechanism; they only say who won. The pass@k idea from language models had to be translated to a board game, and two parts of it did not translate (section 4.4).

**Design.** A move-level instrument: for each of 2,000 positions, one per distinct test game, Pikafish scores every legal move once at depth 12 and the scores are stored. Pass@k at any k and approval at any margin are then pure functions of that file, so trying another threshold costs nothing and needs no engine. Each ablation is applied by patching the search inside the analysis script's own process, so the source code of the agents, and therefore every earlier result, stays exactly reproducible.

**Result.** Six experiments on 2,000 positions, plus a graded-noise test on 500, each with its decision rule fixed in advance ({{t:mech}}). One of those rules fired against my own prediction: on the first 500 positions approval looked flat from 400 to 800 simulations, and on all 2,000 it rose by 1.2 points with an interval excluding zero. The claim was changed from "saturates at 400" to "about a point per doubling".

## 5.7 Showing results to people who are not specialists

**Problem.** A defence audience needs to *see* the result, and a demo that depends on a framework or an internet connection can fail in an examination room.

**Design.** One HTML file and a Python standard-library server; the board, the pieces and the portraits are drawn assets; the engine and the networks run locally. Strength is shown in a form anyone can read, five blocks and a word, with the league Elo underneath, and every move is graded by the same engine that judges the experiments, so the demo and the thesis use one source of truth.

**Refinements in December.** A UX audit of the demo (research/28_ux_audit.md) led to a series of fixes: the board keeps the same size before and during a game, the matchup panel keeps its layout, move marks explain themselves on hover, and the end-of-game engine review moved beside the mark key so that it no longer squeezes the move list. Five experiment bots were added so that the demo shows the mechanism result as well as the league.

## 5.8 Why the problems matter

The three defects in section 5.4 rhyme. Each looked plausible, each survived review and each was caught by checking a number against a second, independent source: the score column against the matrix, the game length against the sample size, the weights against the claim. A result that looks too clean, such as 100% draws, a perfectly round average length or an agent that never wins but scores 0.54, is now treated as a signal to investigate rather than a result to report.

## 5.9 Problems still open

- **Systematic error in the value head.** The noise test covered random error only. A weaker network is wrong in the same direction on every visit, which averaging cannot remove; testing that needs a second checkpoint, already available, and no new training.
- **Why minimax at depth 3 outrates every learned agent** while its individual moves are approved by the engine less often (0.528 against the imitation network's 0.683).
- **The league's reproducibility.** Replaying a control pair from its seed gave different games, because some agents carry state between games. The fix is a new protocol and a replay of all 55 pairs, which is a decision still to be made.
- **The demo's imitation bot** runs the league's checkpoint rather than the clean one the experiment bots search over, so the two are not yet exactly "the same network with and without search" at the board.
- **Beyond 3,200 simulations.** Approval was still rising; the next doubling would take about 25 hours.

# 6. Summary

> What has been built, what has been found and what comes next.

**What has been built.** A Xiangqi rules engine with a 2,086-move action space and a board encoder; a data pipeline and three documented datasets, including a deduplicated corpus of 109,421 human games; eleven agents covering five paradigms behind one interface; a resumable league that played 5,500 games; a move-level measurement instrument with every legal move of 2,000 positions scored by Pikafish; and an offline web demonstrator with thirteen playable opponents.

**What has been found.** At this scale, imitation of human masters and self-play search reach the same strength (1835.3 and 1828.7, intervals overlapping), reinforcement learning from reward alone stays far behind (1603.2), and neither a superhuman teacher nor four times the network capacity closes the gap. The one reliable source of extra strength is search at decision time. Taken apart move by move, search turns out to re-rank the network's own shortlist rather than to discover new moves: its gain lives inside the network's top five candidates, it needs the policy to propose and the value head to choose, it is largest in positions where mistakes are expensive, and it keeps growing slowly with more simulations. Two of my own predictions failed, the ranking of search above imitation and the saturation of search at 400 simulations, and both are reported as failed.

**What comes next.** The schedule to the defence at the end of May 2027 has three parts. First, a paper on the paradigm comparison for the IEEE Conference on Games, already drafted at its eight-page limit. Second, a paper on the mechanism of search, which needs the systematic-error test on a second network. Third, the thesis itself, with the demonstrator aligned to the experiments and the open problems in section 5.9 either resolved or reported as limits.

@PULL Search does not find new moves. It chooses better among the few the network already believes in.

# 7. References

> Literature, textbooks, websites and forums. The web addresses come from the project's own records and were not re-opened while this document was compiled.

## Literature

- Browne, C. B., Powley, E., Whitehouse, D., Lucas, S. M., Cowling, P. I., Rohlfshagen, P., Tavener, S., Perez, D., Samothrakis, S. and Colton, S. (2012). A survey of Monte Carlo tree search methods. *IEEE Transactions on Computational Intelligence and AI in Games*, 4(1), 1-43.
- Bradley, R. A. and Terry, M. E. (1952). Rank analysis of incomplete block designs: I. The method of paired comparisons. *Biometrika*, 39(3/4), 324-345.
- Chen, M. et al. (2021). Evaluating large language models trained on code. arXiv:2107.03374.
- Chen, Y., Liu, S., Lyu, Y., Zhang, C., Shi, J. and Xu, T. (2025). Xiangqi-R1: Enhancing spatial strategic reasoning in LLMs for Chinese chess via reinforcement learning. arXiv:2507.12215.
- Coulom, R. (2006). Efficient selectivity and backup operators in Monte-Carlo tree search. *Computers and Games*, LNCS 4630, 72-83.
- He, K., Zhang, X., Ren, S. and Sun, J. (2016). Deep residual learning for image recognition. *CVPR*, 770-778.
- Henderson, P., Islam, R., Bachman, P., Pineau, J., Precup, D. and Meger, D. (2018). Deep reinforcement learning that matters. *AAAI*, 32(1).
- Hinton, G., Vinyals, O. and Dean, J. (2015). Distilling the knowledge in a neural network. arXiv:1503.02531.
- Knuth, D. E. and Moore, R. W. (1975). An analysis of alpha-beta pruning. *Artificial Intelligence*, 6(4), 293-326.
- Kocsis, L. and Szepesvári, C. (2006). Bandit based Monte-Carlo planning. *ECML*, LNCS 4212, 282-293.
- Kulal, S., Pasupat, P., Chandra, K., Lee, M., Padon, O., Aiken, A. and Liang, P. (2019). SPoC: Search-based pseudocode to code. *NeurIPS*.
- Li, Y., Xiong, K., Zhang, Y., Zhu, J., McAleer, S., Pan, W., Wang, J., Dai, Z. and Yang, Y. (2023). Mastering Xiangqi by tackling non-transitivity in two-player zero-sum games (JiangJun). *Transactions on Machine Learning Research*. arXiv:2308.04719.
- McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika*, 12(2), 153-157.
- Pomerleau, D. A. (1989). ALVINN: An autonomous land vehicle in a neural network. *Advances in Neural Information Processing Systems 1*, 305-313.
- Rosin, C. D. (2011). Multi-armed bandits with episode context. *Annals of Mathematics and Artificial Intelligence*, 61(3), 203-230.
- Schulman, J., Wolski, F., Dhariwal, P., Radford, A. and Klimov, O. (2017). Proximal policy optimization algorithms. arXiv:1707.06347.
- Shannon, C. E. (1950). Programming a computer for playing chess. *Philosophical Magazine*, 41(314), 256-275.
- Silver, D. et al. (2016). Mastering the game of Go with deep neural networks and tree search. *Nature*, 529, 484-489.
- Silver, D. et al. (2017). Mastering the game of Go without human knowledge. *Nature*, 550, 354-359.
- Silver, D. et al. (2018). A general reinforcement learning algorithm that masters chess, shogi and Go through self-play. *Science*, 362, 1140-1144.
- von Neumann, J. (1928). Zur Theorie der Gesellschaftsspiele. *Mathematische Annalen*, 100, 295-320.
- Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association*, 22(158), 209-212.
- Yilmaz, B., Hu, J. and Liu, J. (2025). Deep reinforcement learning Xiangqi player with Monte Carlo tree search. arXiv:2506.15880.
- Yue, Y., Chen, Z., Lu, R., Zhao, A., Wang, Z., Yue, Y., Song, S. and Huang, G. (2025). Does reinforcement learning really incentivize reasoning capacity in LLMs beyond the base model? *NeurIPS*. arXiv:2504.13837.

## Textbooks

- Elo, A. E. (1978). *The Rating of Chessplayers, Past and Present.* New York: Arco.
- Goodfellow, I., Bengio, Y. and Courville, A. (2016). *Deep Learning.* Cambridge, MA: MIT Press.
- Russell, S. and Norvig, P. (2020). *Artificial Intelligence: A Modern Approach*, 4th edition. Hoboken: Pearson.
- Sutton, R. S. and Barto, A. G. (2018). *Reinforcement Learning: An Introduction*, 2nd edition. Cambridge, MA: MIT Press.

## Websites, software and data

- XiangqiMaster repository: https://github.com/AlmaNurulSalma-dev/xiangqimaster
- Pikafish engine: https://www.pikafish.com/en/ and https://github.com/official-pikafish/Pikafish (GPL-3.0)
- CGLemon/chinese-chess-PGN, the human game archives: https://github.com/CGLemon/chinese-chess-PGN
- PyTorch: https://pytorch.org/
- Gymnasium: https://gymnasium.farama.org/
- Stable-Baselines3: https://github.com/DLR-RM/stable-baselines3 and sb3-contrib: https://github.com/Stable-Baselines-Team/stable-baselines3-contrib
- XiangqiOpponentGameScraper (tried, not used): https://github.com/chijason99/XiangqiOpponentGameScraper
- Project page of the Tsinghua pass@k study: https://limit-of-RLVR.github.io

## Forums and communities

- 东萍象棋网 (dpxq), the Xiangqi game database and community behind 99,813 of the human games: http://www.dpxq.com/
- 象棋百科全书 (xqbase), the source of the ICCS notation dialect the archives use: https://www.xqbase.com/
- The Pikafish wiki and FAQ, distributed with the engine (engines/pikafish/ in the repository).
