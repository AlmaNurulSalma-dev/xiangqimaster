# Project Handbook

@SUBTITLE XiangqiMaster: Comparing Ways for an AI to Learn Chinese Chess (象棋), and Finding Out Why Search Helps

@META ^Alma Nurul Salma (诺艾玛)
@META Student ID L25020007
@META ^Nanjing Xiaozhuang University (南京晓庄学院)
@META Project handbook · 15 December 2026, revised 20 December 2026
@META Covers 19 September to 14 December 2026
@META Repository: https://github.com/AlmaNurulSalma-dev/xiangqimaster

@ABSTRACT
This handbook is the single reference for XiangqiMaster, my undergraduate thesis project on Xiangqi (象棋, Chinese chess). It records what the project is built from, what I did in what order, why I took each decision, what each step showed and what it led to. The project began by comparing several ways for a computer to learn the game, each trained with the same neural network: copying the moves of human masters; learning only from winning and losing its own games, with a reinforcement-learning method called Proximal Policy Optimisation (PPO); looking ahead through imagined continuations before each move (Monte Carlo tree search, the method behind AlphaGo); copying a much stronger Xiangqi-playing program, the Pikafish engine; and a classical look-ahead program with no learning at all. Making the network larger, giving it a far stronger teacher or training it for longer did not make it play better. Only looking ahead at the moment of choosing a move did. Following my supervisor's direction, I then asked why looking ahead helps, using a method from a recent study of large language models. Over 2,000 positions the program had never seen, the answer is that look-ahead mostly reorders the moves the network already favoured rather than finding new ones; it needs both of the network's outputs to do so; and it keeps improving slowly as it is given more time to think. The handbook also records the hardware, the data, the demonstration interface, a dated timeline, the decisions and their reasons, the defects I found and corrected, and the questions still open.

@KEYWORDS Xiangqi, Chinese chess, Monte Carlo tree search, imitation learning, reinforcement learning, knowledge distillation, pass@k, reproducibility

---

## I. INTRODUCTION

XiangqiMaster is my undergraduate thesis project on Xiangqi (象棋), Chinese chess. It began as a comparison of ways for an AI to learn the game, run on one game, with one board representation, one network architecture and one evaluation league, so that the source of the learning signal is the only thing that changes from one agent to the next.

The early result shaped everything after it. Almost every change I made to the network itself had no effect on playing strength: a network four times larger, an engine teacher far stronger than any human, more training epochs. The one thing that added strength was search at decision time. Around 22 November 2026 my supervisor, Prof. Wu, pointed the work towards a paper of the "why does a method work" kind, modelled on the Tsinghua study of reinforcement learning in language models [1]. The project therefore has two papers:

- **The CoG paper**, eight pages in IEEE Conference on Games format under double-anonymous review: the comparison of learning paradigms and the joint league, written in the structure of the JiangJun paper [2].
- **The mechanism paper**: why search helps.

The code, the data pipeline and the results are all in one GitHub repository, https://github.com/AlmaNurulSalma-dev/xiangqimaster [3]. The project's methodological stance is honest measurement, after Henderson *et al.* [4], who showed that reported differences between reinforcement-learning methods often come from implementation details and evaluation choices rather than from the methods themselves. So I do not report a number until I have checked it against a second source, and I report every failed prediction as failed. The defence is planned for the end of May 2027.

I compiled this handbook from the repository's commit history, the training log, the project's status file, the documents in the repository and the code itself. Work discussed but never committed is absent. I did not open the external links while writing it, apart from the repository address; each should be opened once before it is cited elsewhere.

## II. HARDWARE AND SOFTWARE

I checked the hardware on the machine itself on 14 December 2026 ({{t:hw}}). Every training run in this handbook ran on that laptop. I prepared a Google Colab notebook early on, but did not use Colab for training: runs of this length would have needed the paid subscription that was recommended to me, and my own laptop offered more for the purpose.

My supervisor later gave me access to a server with two NVIDIA RTX 5880 Ada GPUs of 48 GB each. Soon after that, my Claude account, which I use as a coding assistant, was banned, and I have held off using the server since. No run in this handbook used it.

@TABLE hw | Hardware and software used for XiangqiMaster
| Item | Value |
|---|---|
| Laptop | HP Victus 16 (16-r0xxx) |
| GPU | NVIDIA GeForce RTX 4060 Laptop GPU, 8 GB |
| CPU | 13th Gen Intel Core i7-13700HX |
| RAM | 31.7 GB |
| Language | Python 3.12 |
| Deep learning | PyTorch 2.14.1 with CUDA 12.6 |
| Environment | Gymnasium |
| Reinforcement learning | Stable-Baselines3 and sb3-contrib |
| Numerics | NumPy |
| Engine | Pikafish, release 2026-09-06 |
| Dashboard | Streamlit and Plotly |
| Demonstration | HTML and JavaScript, served by Python |
| Testing | pytest, 293 tests |

The GPU figure is the one both `nvidia-smi` and PyTorch report (8,188 MiB). PyTorch [5] trains the networks; Gymnasium [6] gives the game the standard environment interface; Stable-Baselines3 [7] and its companion sb3-contrib [8] provide the PPO implementation; Pikafish [9] is the engine opponent, teacher and judge.

## III. REPOSITORY ORGANISATION

{{t:repo}} maps the repository. Three files describe its state: `project.md` says what the project is, `status.md` records every result with its date and what was not checked, and `AGENTS.md` sets out how to work in it, including the verification rules and the three serious bugs of Section XII.

@TABLE repo | Where everything is in the repository
| Path | Contents |
|---|---|
| `docs/01` to `12` | design documents: rules, architecture, environment, data, network, agents, training, evaluation, experiments, dashboard, standards, glossary |
| `docs/13-WORKLOG.md` | every training run, its command and outcome |
| `src/environment/` | board, pieces, rules, move generation, action space (2,086 moves), encoder (14×10×9 tensor), Gymnasium environment, engine interface |
| `src/data/` | WXF and ICCS parsers, PGN adapter, game loader, dataset, pipeline, Pikafish self-play generator |
| `src/models/` | the policy-value network, its blocks and heads, and the adapter that lets PPO use the same body |
| `src/agents/` | random, minimax, neural (imitation and distillation), PPO, MCTS, engine (Pikafish) |
| `src/training/` | imitation and distillation, PPO and its self-play environment, AlphaZero-style MCTS self-play |
| `src/evaluation/` | Elo fitting, metrics, tournaments, opening analysis |
| `experiments/` | Experiments 1 to 5 and the joint round-robin |
| `scripts/` | the league runner, the pass@k and mechanism measurements and analyses, figure scripts |
| `results/checkpoints/` | trained models (not in git) |
| `results/league/` | the joint league: pairs, Elo, head-to-head, manifest |
| `results/pass_at_k/` | 2,000 positions, every legal move scored |
| `results/negative_control/` etc. | Experiments F, D, B3, B1 (and its long run) and C |
| `data/raw/` | the two downloaded game files |
| `data/splits_dedup/` | the clean training, validation and test split |
| `data/pikafish/` | the 5,000 engine games |
| `engines/pikafish/` | the engine binaries and licence |
| `webapp/` | the defence demonstration |
| `dashboard/` | a Streamlit dashboard, five pages |
| `research/` | proposals, presentations, papers, this handbook |
| `research/papers/` | breakdowns of five reference papers and two source PDFs |
| `research-method/` | design, measurement, validity, data management, ethics |
| `tests/` | the test suite, one folder per package |

## IV. DATA

I use three datasets and label them D1, D2 and D3 ("D" for dataset) so that the rest of the work can refer to them briefly. D1 is the human games, which I downloaded. D2 is games the Pikafish engine played against itself, which I generated. D3 is the games my search agent played against itself during its own training, which the training generates as it goes. {{t:data}} summarises them.

@TABLE data | The three datasets
| | D1 | D2 | D3 |
|---|---|---|---|
| What | human master games | Pikafish against itself | MCTS agent against itself |
| Obtained by | downloading | generating | generated during training |
| Size | 109,421 games, 8.91M positions (after cleaning) | 5,000 games, about 815,000 positions | about 269 MB |
| Used to train | imitation network | distilled networks | MCTS network |

### A. D1: human games, from download to clean data

**Where the games come from.** The games originate on two sites: dpxq (东萍象棋网, https://dpxq.com/) [10], a large Chinese archive of professional and semi-professional games, and the World Xiangqi Federation (WXF). I did not scrape either site myself in the end. I first tried to scrape dpxq with XiangqiOpponentGameScraper [11], an open-source tool that downloads games and writes them as PGN files through the XiangqiCore library, and I taught the pipeline to read its output on 21 September. But the tool's Windows executable was broken: the Playwright browser driver it needs to load pages was missing, so it could not fetch anything.

**What I used instead.** A ready-made collection on GitHub, CGLemon/chinese-chess-PGN [12], which already holds both sources and which I simply downloaded. So the dpxq games are in the project, but through this collection rather than through my own scraping. Its README describes two sets: 99,813 games from dpxq's game repository (棋谱仓库) and 41,743 games from the WXF website, all in ICCS coordinate notation (for example `C3-C4`), the format used by the xqbase site [13]. It says games containing illegal moves were already removed and that repeated games had not been checked. It does not say how the games were collected. I stored the two files as `data/raw/dpxq-99813games.pgns` and `data/raw/WXF-41743games.pgns`.

**From raw files to positions.** The pipeline (`src/data/pipeline.py`) works in four steps:

1. **Parse.** `pgn_adapter.py` splits each file into games and reads each result; `wxf_parser.py` turns each ICCS move into board coordinates.
2. **Filter.** Of 141,556 games read, none failed to parse; 26 were dropped as too short (under 10 plies) and 174 as too long (over 300 plies), leaving 141,356.
3. **Check legality.** Because the collection had already removed illegal games, I did not check every game against my rules, which would have been slow. Instead the pipeline replays a random sample of 500 games through my own rules engine; all 500 were legal.
4. **Turn games into positions and split by game.** Each position becomes one training example: the board as a 14×10×9 tensor, the move the master played, and the game's result. Games, not positions, are split 80/10/10 into training, validation and test, because positions from one game are near-copies of each other. The first split gave 113,084 / 14,135 / 14,137 games and 11.6 million positions.

**The cleaning step added later.** On 27 November I found that the two archives overlap: 31,935 games appear more than once, and 36.9% of test positions also occurred in training. Deduplicating by move sequence left 109,421 unique games, split 87,536 / 10,942 / 10,943, with 8.91 million positions. This clean split, `data/splits_dedup/`, is the one all later work uses.

**Other sources I looked at.** The planned source, a GitHub dataset `donkeyid/xiangqi-dataset` said to hold 800,000 games, does not exist (the page returns 404). The repository `kaifeiji/xiangqi` [14] turned out to be code for processing games, not a dataset. A Kaggle collection of about 10,000 blitz games and the 01xq database were noted as fallbacks and not used.

### B. D2: engine games

Nothing was downloaded. `src/data/pikafish_selfplay.py` makes Pikafish play itself at search depth 8. A deterministic engine would play the same game every time, so the first six moves of each game are random. Five thousand games took about 2.2 hours and gave about 815,000 positions, 59% of them from drawn games. They are written in the same format as D1, so the same training code reads them and only the teacher changes. The games are split into training and validation, and during training each position is also used in its mirrored form, since Xiangqi is symmetric left to right.

### C. D3: the search agent's own games

D3 is produced by the MCTS agent while it trains (Section V-F). After each move it stores the position, how often search visited each candidate move, and, once the game ends, its result. Nothing is downloaded or cleaned: the data is the training. The buffer is saved to disk beside the agent's checkpoint so that training can stop and resume without losing it.

## V. THE AGENTS, IN THE ORDER I BUILT THEM

All learned agents share one network, an AlphaZero-style policy-value network (`src/models/network.py`) with a residual convolutional body [15] of 64 channels and 10 blocks, 1,149,349 parameters. It reads the board as a 14×10×9 tensor and has two outputs: a *policy*, a probability for each of 2,086 possible moves restricted to the legal ones, and a *value*, a number between -1 and +1 for who is winning. The paradigms differ in where the training signal comes from.

{{f:elo}} gives each agent's rating in the joint league, the one tournament in which every agent played every other (100 games per pair, 5,500 games in all), and lists them in the order I built them, which is also the order of this section. Elo is explained in Section VII-A; for now, longer bars are stronger agents.

@FIG col | elo | research/figures/handbook_elo_timeline.png | Each agent's Elo in the joint league, listed in the order the agents were built, with its 95% interval. Bars start at the random agent, fixed at 1500. Pikafish is far ahead; below it, minimax at depth 3, imitation and MCTS lead, and both PPO agents are barely above random.

{{t:agents}} says in one line what each of the eleven agents in the league is.

@TABLE agents | The eleven agents in the league, in plain words
| Agent | What it is |
|---|---|
| random | Picks any legal move at random. Learns nothing |
| minimax d1 | A calculator that looks one move ahead and counts pieces |
| minimax d2 | The same calculator, looking at its move and the reply |
| minimax d3 | The same calculator, three moves deep |
| il human | The network trained to copy human masters' moves |
| ppo scratch | The network trained only by winning and losing (PPO), starting from nothing |
| il then ppo | Copies masters first, then trains by winning and losing |
| mcts v2 | The network plus look-ahead (MCTS), trained by playing itself |
| pikafish d8 | The Pikafish engine, searching 8 moves deep |
| distill small | The network trained to copy Pikafish's moves |
| distill big | The same, with a network four times larger |

### A. Random: the floor (20 September)

The random agent (`src/agents/random_agent.py`) picks one legal move uniformly at random; in effect it is one line, `rng.choice(legal_moves)`. Anything that has learned something should beat it.

It also fixes the rating scale. Elo ratings only say how far apart two players are; the scale has no natural zero, so one player has to be pinned to a number by convention. I pin the random agent at 1500, the traditional starting rating, because its strength is defined exactly and anyone can reproduce it: it needs no training, no checkpoint, no engine version and no particular hardware. Pinning Pikafish instead would tie the scale to an engine version, a search depth and a machine that nobody else can reproduce exactly.

### B. Classical minimax with alpha-beta (20 September)

**Where the name comes from.** Minimax is neither a dataset nor a program name. It is a decision rule from game theory: choose the move that **mini**mises the **max**imum loss the opponent can inflict. John von Neumann proved in 1928 that every two-player zero-sum game has a value under this rule [16], and Claude Shannon proposed in 1950 that a computer could play chess by applying it to a search of future moves [17]. Almost every chess and Xiangqi program before machine learning was built on it.

**How it works.** The program tries every move, every reply and so on to a fixed *depth*, scores the positions it reaches with a hand-written evaluation, and assumes both sides play their best: one side picks the move with the highest score, the other the lowest. Alpha-beta pruning, analysed by Knuth and Moore [18], skips branches that cannot change the decision, so the result is identical to full minimax but much faster.

**My implementation.** I wrote it for this project rather than taking it from an engine: `src/agents/minimax_agent.py`, following the design in `docs/06-AGENTS.md`. It uses the negamax form of alpha-beta, tries captures first so that pruning works better, and scores a position by material only: chariot 9, cannon 4.5, horse 4, advisor 2, elephant 2, soldier 1, more once it has crossed the river. Ties go to the first move generated, so it is fully deterministic. The piece values are conventional ones; the repository records no source for them, and one should be found before they are cited. I built it to have a reference that involves no learning at all, and at three depths to see how much strength look-ahead alone buys. Depth 3 is the strongest agent below Pikafish, even though Pikafish approves its moves only 0.528 of the time, less than the imitation network's 0.683. I have not yet explained that.

### C. Imitation learning (2 October)

Imitation learning, also called behavioural cloning, is supervised learning on human games: the policy learns to predict the move the master played (cross-entropy loss), and the value learns to predict the result (mean-squared error). It goes back at least to Pomerleau's ALVINN, which learned to steer a car by imitating a human driver [19]; for board games the landmark is AlphaGo [20], whose first policy network was trained this way on human Go games. I trained on D1 for 30 epochs at about 17 minutes an epoch (`src/training/il_train.py`). The first checkpoint is `il_agent2_phase1.pt`; after the leak was found, `il_dedup_phase1.pt` was trained on the clean split. Its top-1 move-prediction accuracy is 33.0% on clean test data; the earlier 34.28% was measured partly on positions it had trained on. It is the strongest learned agent without search (1835.3 ± 21.9); the league used the older checkpoint.

### D. PPO: learning from winning and losing (3 October)

Proximal Policy Optimisation, by Schulman *et al.* at OpenAI [21], is a reinforcement-learning method. The agent plays, receives +1 for a win and -1 for a loss, and shifts its policy towards the moves that led to wins. Each update is clipped so that the policy cannot change too much at once, which keeps training stable; that limit is the "proximal" in the name. I use MaskablePPO from sb3-contrib [8], which lets the agent choose only among legal moves.

The league's two PPO agents each trained for 250,000 steps against a copy of themselves, about 2.5 hours (`src/training/ppo_train.py`). Separate 500,000-step runs against random were not entered. Minimax was also available as an opponent, but no saved model used it. The imitation network existed by then but had not been connected to that environment as an opponent, and the MCTS and distilled agents did not exist yet. Training PPO against those stronger agents is planned as further work. The two PPO agents rate 1603.2, the weakest learned agents. Against random they are close to even, with most games drawn, many at the 300-move limit: 16 wins, 69 draws and 15 losses from scratch; 19, 71 and 10 from imitation.

### E. Imitation then PPO (3 October)

The idea is two stages, imitating the masters and then improving from experience, much as a person learns from a teacher and then from playing. In practice only the convolutional body is copied from the imitation network. Stable-Baselines3 builds its own policy and value heads, which start from fresh weights, so the move-choosing skill learned from humans is not carried over. I misunderstood this until 26 November. The agent rates 1603.2, the same as PPO from scratch.

### F. AlphaZero-style MCTS (4 to 21 October)

**What MCTS is.** MCTS stands for Monte Carlo Tree Search. "Tree search" because it builds a tree of possible future moves; "Monte Carlo" because, like the casino it is named after, it relies on sampling many possibilities rather than examining all of them. Before each move it runs a few hundred *simulations*, imagined continuations from the current position. The network's policy says which moves are worth trying (the *prior*), the value head scores the positions reached so that no game has to be played to the end, and the move visited most is played. MCTS comes from Coulom [22] and, as UCT, from Kocsis and Szepesvári [23], surveyed by Browne *et al.* [24]. The network-guided form is AlphaGo [20], AlphaGo Zero [25] and AlphaZero [26], all by DeepMind.

**What PUCT is.** At each step of a simulation, MCTS must decide which move to try next. PUCT, short for Predictor plus Upper Confidence bounds applied to Trees, is the rule AlphaGo used, adapted from Rosin [27]. It scores each candidate as its average value so far plus a bonus that is large when the network's prior rates the move highly and the move has been tried few times. Good moves get explored more, but a move the network likes is not ignored just because it has not yet been tried. A constant, c_puct (1.5 here), sets how much the bonus counts (`src/agents/mcts.py`).

**My runs.** `src/training/mcts_train.py` makes the agent play itself with search at 100 simulations a move, with random noise at the first step so that it explores. The network then learns to predict search's choices and the outcomes, from D3. There were 20 iterations of 25 games, starting from the imitation network. Version 1 lost strength because every resume emptied its replay buffer; version 2 saved the buffer (`mcts_agent3_v2.best.pt`). It rates 1828.7, level with imitation. Because its network was trained further, it is not the imitation network with search added. The mechanism experiments therefore run search over the imitation network, kept frozen.

### G. Pikafish: the ceiling (24 October)

Pikafish [9] is a free, open-source Xiangqi engine: a program that plays the game by search, not a trained agent of mine. It is derived from Stockfish, the strongest open-source chess engine, and inherits its two strengths. Its search is a heavily optimised alpha-beta that looks much deeper than mine in the same time. Its evaluation is an NNUE ("efficiently updatable neural network"), a small network trained on very large numbers of engine games that scores a position far better than counting material. It runs on an ordinary CPU, speaks the standard UCI engine protocol, and is released under the GPL-3.0 licence. I use release 2026-09-06 from `engines/pikafish/`. In my league it scores 0.985 against everything else and rates 2484.8 ± 87.2.

It has three jobs. It is an opponent in the league (search depth 8); it is the teacher for distillation, generating D2 at depth 8; and it is the judge that scores every legal move in the pass@k experiments, at depth 12.

**Why depth 8.** The repository records no explicit reasoning for the number; 8 is the default I gave the data generator when I wrote it on 24 October, and the league then used the same depth. Three reasons support it after the fact. It is cheap: 5,000 games at depth 8 took about 2.2 hours, which made a dataset of that size practical on the laptop. It is already far stronger than every agent of mine, scoring 0.985 against the whole league, so a deeper Pikafish would mainly raise its own rating rather than change the order below it. And it keeps the league opponent identical to the teacher of D2, so the distilled students are measured against exactly the engine they copied. It is not Pikafish at full strength: a depth ladder places depth 8 at least 300 Elo below depth 16. For judging moves I use depth 12, deeper than the opponent, because a judge should be stronger than what it judges.

### H. Distillation from Pikafish (24 to 26 October)

Knowledge distillation trains a student network to imitate a stronger teacher; the term is from Hinton, Vinyals and Dean [28]. Here the teacher is Pikafish and the student copies its moves from D2, exactly as imitation learning copies humans' from D1. I trained two students, the standard network (`distill_pikafish.pt`) and a larger one with 128 channels and 15 blocks, about 4.85 million parameters (`distill_big.pt`).

I made two because of the first result. The small one predicted Pikafish's move only about 13.6% of the time, far below imitation's 34% on humans. Either the engine's moves are harder to imitate, or the network is too small to absorb what the engine knows. Training a network four times larger on the same data separates the two. The big one reached about 14.8%, and the two rate 1738.1 and 1754.1, both below human imitation, so capacity was not the bottleneck at this scale. Not yet explained: Pikafish approves the distilled network's moves less often (0.526) than the imitation network's (0.683).

## VI. SEARCH, DEPTH AND THE ENGINE

A *ply* is one move by one side. *Depth* is how far a search looks ahead in plies: minimax at depth 1 sees only its own move, at depth 2 its move and the reply, at depth 3 a reply to the reply, and its rating rises steeply with depth (1665.9, 1781.8, 1937.6). Pikafish's depth is nominal, because it extends sharp lines such as checks and captures and cuts poor ones short. I use depth 8 to play and to generate D2, and depth 12 to judge. *Simulations* are the MCTS equivalent: imagined continuations per move, 100 in training, 400 in the mechanism experiments and up to 3,200 in the long run. A *centipawn* (cp) is the engine's unit of advantage, one hundredth of a soldier; "within 50cp of the best" means at most half a soldier worse than the engine's choice.

## VII. MEASUREMENT

### A. Elo

An Elo rating difference of 400 means the stronger side is expected to score about 91%. The system is Arpad Elo's, devised for chess [29]. I fit ratings to all results at once with a Bradley-Terry model [30] in `src/evaluation/elo.py`, with 95% intervals, and fix the random agent at 1500 (Section V-A). The joint league is the only table in which agents can be compared; the six earlier tables were each centred separately and must not be quoted against one another.

### B. pass@k and the paper I mirror

In code generation, pass@k asks a model for *k* answers to a problem and counts the problem solved if any of them is correct. It was introduced by Kulal *et al.* [31] and made standard, with an unbiased estimator, by Chen *et al.* in the Codex paper [32]. Yue *et al.* [1] (LeapLab, Tsinghua University; NeurIPS 2025 Oral; arXiv 2504.13837) used it to compare language models before and after reinforcement learning. At small *k* the trained model wins; at large *k* the original model catches up or overtakes it. Their conclusion is that reinforcement learning mostly makes answers the original model could already give more likely to be chosen, rather than creating new ability.

Prof. Wu sent me this paper for the shape of its argument: take a method everyone agrees works, do not try to improve it, and design a measurement that asks what it is actually doing. My method that everyone agrees works is search, and the closest Xiangqi counterpart of a trained model against its original is search against the network it searches over.

### C. My version: move-level pass@k and approval

For a position, the network ranks every legal move and search plays one; the question is where search's move sits in that ranking, and whether it is any good. Pikafish at depth 12, set to score every legal move, provides the judgement: a move is *approved* if it is within 50cp of Pikafish's best, and I also report results at 10, 25, 100 and 200cp. A position passes at *k* if any of the network's top *k* moves is approved. Search is MCTS at 400 simulations over the frozen imitation network `il_dedup_phase1.pt`, so the only difference between network and search is search. The sample is 2,000 positions, one from each of 2,000 distinct games in the clean test split, with every engine score stored so that any margin or *k* can be recomputed without the engine.

Checking the instrument showed two ways it must differ from the language-model version. First, there is no large *k* in Xiangqi: a position has about 40 legal moves, so pass@50 asks whether any legal move passes, which is true by construction, and the Tsinghua crossover cannot be reproduced. Second, the unbiased estimator does not apply to a network, whose top *k* is a fixed ranking rather than *k* random samples; I use it only for the random-move baseline.

### D. Statistics

Comparisons are paired, because both methods are scored on the same positions: McNemar's test [33] for paired proportions, Wilson intervals [34] for single proportions, bootstrap intervals over positions or games, and exact binomial or Poisson-binomial tails for small counts. I wrote each experiment's decision rule into its analysis script before analysing its data.

## VIII. THE DEMONSTRATION INTERFACE

I built the demonstration for the defence, which I plan to open with a demo that visibly works. It is one hand-written HTML file and a small Python server, with no framework, no build step and nothing fetched from the internet at run time, so that it runs in an exam room; it is started with `webapp/server.py` and opened at `localhost:8502`. The screenshots were taken on 14 and 15 December 2026.

The landing screen ({{f:landing}}) shows the title over a replaying game, and the loading screen ({{f:loading}}) a pixel-art street with walkers and a dragon that crosses the sky as the bar fills. Choosing an opponent ({{f:choose}}) presents eight league agents, and below them, since 16 December, five bots from the search experiments, each behind a portrait, a name, a short story and a five-block strength bar. Since 19 December each card carries the agent's Elo from a 16-agent league that adds the five bots to the eleven agents of {{f:elo}} (random fixed at 1500; 50 games for each new pair, with six random opening plies), and a test checks every card against that file; the eleven agents move by at most 15 points between the two fits. Two cards carry a mark because the demo runs them differently from the league: the Seer (MCTS) uses 48 simulations here against 100 in the league, shown as "~1826", and the Old Man runs Pikafish at depth 12 against depth 8, so it is at least as strong as its league rating, shown as "2498+". Before 15 December the cards showed figures from the early, separately centred tables, and the Courier (minimax depth 1) and the Retiree (minimax depth 3), which had never been rated in them, had lost their strength bar altogether. The play screen ({{f:setup}}) places the matchup on the left, the board with a "who is ahead" bar in the centre and the roster on the right. In AI-against-AI mode ({{f:live}}) every move receives a verdict, from brilliant to blunder, and a panel plots Pikafish's reading of the lead after every move. At the end ({{f:over}}) the result, the biggest swing and an engine review at depth 10 are shown; the "Compare failed" message at the foot of that screenshot appeared because I pressed Compare after the game had ended. The compare screen ({{f:compare}}) puts one position to several agents at once, each with its move and Pikafish's score for it.

@FIG col | landing | research/figures/ui/01_landing.jpg | Landing screen of the demonstration.
@FIG col | loading | research/figures/ui/02_loading.jpg | Loading screen, about 4.6 seconds.
@FIG col | choose | research/figures/ui/03_choose_opponent.jpg | Choosing an opponent: eight agents, each with a portrait, a story, a strength bar and its league Elo, ordered from weakest to strongest.
@FIG col | setup | research/figures/ui/04_play_setup.jpg | Playing against an agent: matchup, board with the advantage bar, and roster.
@FIG col | live | research/figures/ui/05_ai_vs_ai_live.jpg | Two agents playing, with a verdict on every move and the engine's reading of the lead.
@FIG col | over | research/figures/ui/06_game_over.jpg | Game over, with the result, the biggest swing and an engine review.
@FIG col | compare | research/figures/ui/07_compare.jpg | The compare screen: one position, several agents, their moves and Pikafish's scores.

### How each bot is implemented in the demo

The first eight bots in the demo are league agents, built by the same code the league uses (`make_agent` in `dashboard/components/agents_ui.py`) and served by `webapp/server.py`. Nothing is retrained or simplified for the website; the networks run on the CPU so that the demo needs no GPU. {{t:demo}} gives each of them.

@TABLE demo | How each demo bot is built
| Bot | League agent | How the demo runs it |
|---|---|---|
| The Nephew | random | picks a legal move at random |
| The Courier | minimax d1 | my minimax program at depth 1 |
| The Shopkeeper | minimax d2 | the same program at depth 2 |
| The Retiree | minimax d3 | the same program at depth 3 |
| The Copyist | il human | the imitation network `il_agent2_phase1.pt`; plays its top move, no search |
| The Understudy | distill small | the distilled network `distill_pikafish.pt`; plays its top move, no search |
| The Seer | mcts v2 | the MCTS network `mcts_agent3_v2.best.pt` with search, 48 simulations a move |
| The Old Man | pikafish d8 | the Pikafish engine at depth 12, all CPU cores but one |

Three settings differ from the league, each for speed or show. The Seer uses 48 simulations rather than 100, so that it answers quickly; the early simulation experiment, with 20 games a point, showed no clear gain in game results from more simulations. The Old Man searches at depth 12 rather than 8, because in the demo it is meant to be unbeatable. And the "Vary play" switch, off by default, makes the network bots pick a move in proportion to their own probabilities rather than always the top one, and makes minimax break exact ties at random, so that the same pairing does not replay the same game; the move is still the model's own. Three league agents are not in the demo: the two PPO agents, which barely beat random, and the larger distilled network, which plays almost like the smaller one.

After meeting my supervisor on 16 December I added five more bots, so that the demo shows the mechanism experiments as well as the league ({{t:expbots}}). Each is search over the frozen imitation network the experiments used, `il_dedup_phase1.pt`, with one part of the search changed exactly as the experiment changed it; the code is in `dashboard/components/experiment_agents.py`, and the search code itself is not edited. At the experiments' 400 simulations these bots reproduced the stored experiment moves in 15 of 16 positions I tried; the one difference was a position where the two top moves had exactly the same number of visits. In the demo they use 48 simulations, like the Seer, so a move can differ from the experiment's; the league played them at 48 too.

@TABLE expbots | The five search-experiment bots, from the full search to each part taken away
| Bot | What is changed | Approved |
|---|---|---|
| The Scholar | nothing: the network plus search | 0.755 |
| The Stubborn One | search may follow only the network's top move | 0.691 |
| The Dreamer | the network's judgement of a position is switched off | 0.684 |
| The Gambler | that judgement is replaced by random numbers | 0.631 |
| The Wanderer | the network's list of good moves is replaced by equal weights | 0.519 |

The last column is the share of moves Pikafish approved in the experiment, over 2,000 positions at 400 simulations; the network alone, with no search, scores 0.683. Played one after another, the five show the finding in the order a reader would ask for it: search helps, but only with both the network's list of moves and its judgement, and without the list it is worse than no search at all. In games the order is not the same. Played in the league at the demo's 48 simulations, the Dreamer rates 1955 ± 27, the Gambler 1890 ± 26, the Scholar 1887 ± 26, the Stubborn One 1862 ± 25 and the Wanderer 1641 ± 27. The Dreamer leads because the Scholar, once its judgement says it is winning, often repeats moves into a draw rather than finish the game: in replays against the Nephew it took a mate in one 11 times out of 96 chances, against 17 out of 25 for the Dreamer.

Pikafish also works behind the scenes. It reads the position after every move to drive the "who is ahead" bar and the verdicts, and reviews the finished game at depth 10.

An older Streamlit dashboard (`dashboard/app.py`) has five pages: a live game, an Elo comparison, learning curves, opening analysis and a game explorer.

## IX. TIMELINE

### A. Foundations, 19 to 23 September

On 19 September I wrote the rules: the board, each piece's movement, legal move generation, the action space, the encoder and a Gymnasium environment, because every agent needs a correct simulator and Xiangqi's rules have traps such as the flying general, the blocked horse and the cannon's screen. On 20 September I wrote the whole frame at once, because the thesis was designed as a comparison: the network, the random and minimax agents, PPO, the imitation dataset and training, MCTS, code for Experiments 1 to 5 (main comparison, training efficiency, openings, curriculum, simulation ablation), a dashboard, and Elo. On 21 and 22 September came the engine interface, the ICCS and xqbase notations, support for the scraper's output and the end-to-end pipeline, scaled past 100,000 games, because the planned dataset did not exist and the scraper failed. On 23 September the README and the project guide followed.

### B. Training every agent, 1 to 26 October

From 1 to 3 October I added checkpointing inside epochs, resume and logging, so that a run interrupted by a crash or shutdown could continue. I trained imitation learning on 2 October (validation accuracy rising from 26% to about 34%), PPO from scratch and from imitation on 3 October (about 7.5 hours; a file-loading bug in Stable-Baselines3 with torch 2.14.1 was fixed with a fallback loader), and the self-play variants and MCTS version 1 on 4 October. MCTS version 1 was trained over seven stop-and-resume cycles that each emptied its buffer, and its rating fell from 1703 to 1582; version 2, trained from 13 to 21 October as a detached process with the buffer saved, recovered to about 1691. Distillation from 5,000 Pikafish games followed on 24 October (about 13.6% accuracy; 1501 against human imitation's 1489 in its own table), and the four-times network on 25 and 26 October (about 14.8%), trained in short bursts because the laptop overheated.

The conclusion of this phase, from the training log, was that imitation beat every PPO variant (Experiment 1: 1689), that search over the network was strongest, that 100 to 800 simulations did not clearly help at game level with 20 games a point, and that four levers (search, epochs, an engine teacher, capacity) all stopped near 1690. I read the limit as one of capacity and scale, not of the algorithm.

### C. Proposal, presentations and demonstration, 1 to 18 November

On 1 and 2 November came the capstone proposal, pitch, defence material, peer-review template and quality audit, several retitles towards a "multi-agent league" framing, the reconstructed worklog and a test-set accuracy report. On 4 November I began the web demonstration, because my supervisor is results-oriented. From 5 to 8 November came a presentation study guide, the spoken script, an IEEE-format consultation paper and its audit, the four-page proposal, pitches of five and three minutes, and the proposal form. On 12 November I updated the consultation paper with the findings on search against scale, and wrote a demo concept, schedule, slide script and a human-against-AI mode. From 16 to 18 November the demo gained the compare mode, the opponents' faces and stories, and a verdict on every move.

### D. The CoG paper and three serious bugs, 19 November to 6 December

On 19 November I found and repaired the head-to-head bug, and wrote the joint league runner because the six old tables could not be compared. Prof. Wu judged the proposal conference-worthy and asked me to use JiangJun [2] as a guide to structure and style only. I restructured the proposal, fixed the paradigm set at six plus a floor and an anchor, and cut the CoG version from 16 to 9 pages with an anonymous build mode. On 20 November it reached eight pages as real IEEEtran LaTeX, with an anonymity checker and every cut logged. On 21 November I found the repeated-games bug, added six random opening plies, and restarted the league under that protocol.

On 22 and 23 November came Prof. Wu's new direction and the "same network" bug, which fixed the design of everything that followed: search over the frozen imitation network. I wrote the project, status and working-rules files and the research-method documents. On 25 and 26 November I took apart five reference papers (JiangJun, Tsinghua, PSRO [35], Spinning Tops [36], Chinchilla [37]), wrote a report on what is implementable, and made the correction about imitation then PPO. On 27 November I found the dataset leak, added deduplication, made imitation training resumable and trained `il_dedup_phase1.pt`. On 28 November I compared two checkpoints with a bootstrap over games (+0.419 points [+0.189, +0.652], p = 0.0006, the per-game interval about 2.2 times wider than per-position), and a piece-preference analysis found that the imitation network moves the cannon 4.2 points less often than humans, spread evenly across preparing and idle moves, so I dropped the tidier claim. On 30 November the report became an IEEE two-column paper.

From 2 to 5 December I propagated the clean figures (accuracy 33.0%) and regenerated the CoG paper at eight pages. On 5 December the league finished: 55 of 55 pairs, 5,500 games, 45 h 46 min, interrupted five times and resumed each time. On 6 December I checked it twice (Section XII), anchored the scale on random = 1500, updated the CoG paper, and built the pass@k instrument.

### E. The mechanism experiments, 10 to 14 December

All of these use the frozen imitation network, the 2,000 positions and MCTS at 400 simulations unless stated; no model was trained and nothing was added to the league. {{t:mech}} gives the outcomes.

@TABLE mech | The mechanism experiments: prediction and outcome, 2,000 positions
| Experiment | Prediction | Result |
|---|---|---|
| pass@k (10 Dec) | search beats the network's top choice | 0.755 vs 0.683, p < 0.0001; top ten 95.2%, never outside top fifty |
| F, negative control (10 Dec) | coverage exceeds that of agents without search | 95.2% vs 72% to 86%; held, smaller than it looked |
| D, where it helps (10 Dec) | gain grows with a typical move's cost | +1.8 to +13.2 points by fifth; +5.9 with density fixed |
| B3, degrade the prior (11 and 13 Dec) | cutting the prior removes the gain | top five 0.756, top one 0.691, uniform 0.519; strict form failed |
| C, remove the value (11 and 12 Dec) | without the value, no gain | value 0: 0.684; noise: 0.631; held |
| C, graded noise (12 Dec, 500) | how precise the value must be | survives s.d. 0.2, gone by 0.8 |
| B1, simulations (12 to 14 Dec) | approval saturates by 400 | +1.2, +1.1, +0.9 per doubling to 3,200; failed |

On 10 December the pass@k measurement showed search's move in the network's top ten in 95.2% of positions and never outside its top fifty, and approved more often than the network's top choice; where the network departs from the master, search recovers 46% of what that costs. The negative control F showed that moves from agents sharing no weights with the network already fall in its top ten 72% to 86% of the time, so the 95.2% must be read against those controls; and since F cannot show that search cannot leave the prior, the burden moved to B3. Experiment D showed the gain growing with how costly a typical move is.

I first ran B3 and C on 500 positions on 11 December: cutting the prior to its top five changed nothing, cutting it to one removed the gain, a uniform prior was worse than no search, a zero value made search reproduce the network's top choice, and a noisy value made it worse than no search. B1 on 500 positions showed 400 to 800 simulations flat (-0.4), which I read at the time as saturation. On 12 December I wrote the note for Prof. Wu; the graded-noise test showed the gain surviving random error up to s.d. 0.2; and B1 on 2,000 positions reversed: 400 to 800 gave +1.2 [+0.2, +2.2], p = 0.02, firing the rule written in advance. C on 2,000 was unchanged. On 13 December B3 on 2,000 confirmed the core but found search rescuing approved moves slightly above chance even with every node cut, though less often than simply playing the network's second choice would (20% against 36%). I decided that the mechanism results stay out of the CoG paper. A run to 3,200 simulations began with its rule committed first, was paused twice for shutdowns, and finished on 14 December: approval still rising, about a point per doubling.

## X. DECISIONS AND THEIR REASONS

{{t:dec}} lists the decisions I took and the reason for each.

@TABLE dec | Decisions and why they were taken
| Decision | Reason |
|---|---|
| Write my own rules engine | every agent, the encoder and the legality check depend on it |
| One network for all learned agents | differences then come from the training signal, not the architecture |
| 64 channels, 10 blocks | trains in hours on the 8 GB GPU |
| The laptop rather than Colab | Colab would have needed a paid subscription for runs this long |
| CGLemon's collection, not scraping | the planned dataset did not exist; the scraper was broken |
| A 500-game legality sample, not every game | the collection had already removed illegal games; 500 of 500 passed |
| Split by game | positions from one game are near-copies |
| Deduplicate D1 | 31,935 repeated games; 36.9% of test positions were in training |
| Checkpoint and resume everywhere | crashes, overheating and shutdowns; runs died mid-way twice |
| Save the MCTS replay buffer | losing it cost about 120 Elo in version 1 |
| Distil from Pikafish | does a far stronger teacher give a stronger student |
| A four-times distilled network | was capacity the bottleneck |
| Keep PPO | it isolates experience without search; its failure is a finding |
| One joint league | the old tables are separately centred |
| Six random opening plies | deterministic agents otherwise replay one game |
| Keep minimax depth 3 (about 19 hours) | a pool missing a row is not one pool |
| Anchor on random = 1500 | its strength is exact and reproducible; an engine's depends on version and machine |
| JiangJun for structure and style only | my supervisor's instruction |
| A "why it works" paper | my supervisor's direction, about 22 November |
| Search over the frozen network | the trained MCTS network is not imitation's |
| Pikafish depth 12, every move scored | each legal move needs its own score; stronger than the depth-8 opponent and affordable |
| 50cp main margin, 10 to 200cp reported | half a soldier; conclusions should not hang on one threshold |
| One position per distinct game | positions from one game are not independent |
| Paired tests | both methods are scored on the same positions |
| Decision rules written first | results cannot be reinterpreted after they are seen |
| Change search in the script, not in `src/` | the league and earlier results stay reproducible |
| 500 positions first, then 2,000 | results within a day; the extension showed 500 was too few |
| Mechanism results out of CoG (13 Dec) | the CoG paper is at its limit; the results anchor a separate paper |
| Report failures as failures | the thesis argues for honest measurement [4] |

## XI. FINDINGS AND RESPONSES

The findings came in this order, each with what I did about it. Imitation beat PPO, and I kept PPO because its failure isolates what search and human data each add. Search over the network was the strongest agent while changes to the network itself were flat, which became the mechanism question. The old Elo tables could not be compared and one matrix was corrupt, so I repaired the matrices and ran one joint league. Deterministic agents replayed games, so I randomised the openings and restarted the league. The claim of the same network with and without search was false, so all mechanism work runs over the frozen imitation network. The dataset leaked, so I deduplicated it, retrained the network and republished the accuracy as 33.0%. The league's PPO draws were the move limit, and the league is not reproducible from its seeds; both are reported in the paper, and the fix, a new protocol, has not been applied.

Search reorders rather than discovers (pass@k), which led me to design F, D, B3, B1 and C. Part of the coverage is a property of Xiangqi (F), so I quote coverage against controls and made B3 decisive. Search helps most where moves are costly (D). The gain lives in the prior's top five, and without the prior search is worse than none (B3). The value head does all the work, and only with the prior (C), and it tolerates random error (graded noise). Approval does not saturate (B1 at 2,000, then to 3,200), so the claim changed from saturation at 400 to about a point per doubling, still inside the prior's list.

## XII. DEFECTS AND CORRECTIONS

{{t:bugs}} lists every defect I found, how it was caught and what I did. The three marked as serious in the working rules share a pattern: each looked plausible, each survived review, and each was caught by checking a number against a second source.

@TABLE bugs | Defects found, how they were caught, and what was done
| When | Defect | Caught by | Action |
|---|---|---|---|
| 4 Oct | MCTS v1 lost strength across resumes | Elo fell 1703 to 1582 | buffer saved; v2 retrained |
| 19 Nov | head-to-head mixed win rate and score | `Minimax_d2` at 0.0 while scoring 0.540 | matrices recovered; Elo refit to within 0.05 |
| 21 Nov | two games replayed fifty times each | `avg_plies` of exactly 51.5 | six random opening plies |
| 23 Nov | "MCTS uses imitation's network" | the first convolutions differ | frozen network; three documents corrected |
| 26 Nov | "reinforcement learning degraded the imitation policy" | reading `ppo_train.py` | interpretation corrected |
| 27 Nov | 36.9% of test positions in training | deduplicating the archives | clean split; 33.0% |
| 6 Dec | PPO draws were the 300-move cap | replaying with ply counts | reported |
| 6 Dec | league not reproducible from seeds | a control pair replayed differently | reported; fix is a new protocol |
| 10 Dec | pass@50 meaningless; estimator misapplied | k at least the legal-move count in 95% | instrument redesigned |
| 12 Dec | "saturation at 400" | extending 500 to 2,000 positions | claim reversed by the rule |
| 15 Dec | two demo cards lost their strength bar | comparing the cards | bar drawn from the level when no Elo exists |
| 15 Dec | demo cards showed Elo from the old tables | comparing them with the league | league Elo on every card |

## XIII. OPEN QUESTIONS

- **Systematic error in the value head.** The graded-noise test covers random error only; a weaker network errs the same way every time. It needs a second checkpoint but no new training, and waits on Prof. Wu's answer.
- **Beyond 3,200 simulations.** A run to 6,400 would take about 25 hours.
- **Why minimax at depth 3 outrates every learned agent** while its moves are approved less often.
- **Why the distilled network's moves are approved less often** than imitation's.
- **PPO against stronger opponents**: imitation, MCTS and the distilled agents.
- **The league's reproducibility fix**, a new protocol and a replay of all 55 pairs, is a decision rather than a cleanup.

## REFERENCES

[1] Y. Yue, Z. Chen, R. Lu, A. Zhao, Z. Wang, Y. Yue, S. Song, and G. Huang, "Does reinforcement learning really incentivize reasoning capacity in LLMs beyond the base model?" in *Proc. NeurIPS*, 2025, arXiv:2504.13837.

[2] Y. Li, K. Xiong, Y. Zhang, J. Zhu, S. McAleer, W. Pan, J. Wang, Z. Dai, and Y. Yang, "Mastering Xiangqi by tackling non-transitivity in two-player zero-sum games," *Trans. Mach. Learn. Res.*, 2023, arXiv:2308.04719.

[3] A. N. Salma, "XiangqiMaster," GitHub repository, 2026. https://github.com/AlmaNurulSalma-dev/xiangqimaster

[4] P. Henderson, R. Islam, P. Bachman, J. Pineau, D. Precup, and D. Meger, "Deep reinforcement learning that matters," in *Proc. AAAI*, 2018.

[5] PyTorch. https://pytorch.org/

[6] Gymnasium, Farama Foundation. https://gymnasium.farama.org/

[7] Stable-Baselines3. https://github.com/DLR-RM/stable-baselines3

[8] sb3-contrib (MaskablePPO). https://github.com/Stable-Baselines-Team/stable-baselines3-contrib

[9] Pikafish. https://www.pikafish.com/en/ and https://github.com/official-pikafish/Pikafish

[10] dpxq (东萍象棋网). https://dpxq.com/

[11] chijason99, "XiangqiOpponentGameScraper," GitHub. https://github.com/chijason99/XiangqiOpponentGameScraper

[12] CGLemon, "chinese-chess-PGN," GitHub. https://github.com/CGLemon/chinese-chess-PGN

[13] xqbase. https://www.xqbase.com/

[14] kaifeiji, "xiangqi," GitHub. https://github.com/kaifeiji/xiangqi

[15] K. He, X. Zhang, S. Ren, and J. Sun, "Deep residual learning for image recognition," in *Proc. CVPR*, 2016.

[16] J. von Neumann, "Zur Theorie der Gesellschaftsspiele," *Math. Ann.*, vol. 100, 1928.

[17] C. E. Shannon, "Programming a computer for playing chess," *Philos. Mag.*, vol. 41, 1950.

[18] D. E. Knuth and R. W. Moore, "An analysis of alpha-beta pruning," *Artif. Intell.*, vol. 6, no. 4, 1975.

[19] D. A. Pomerleau, "ALVINN: An autonomous land vehicle in a neural network," in *Proc. NIPS*, 1989.

[20] D. Silver *et al.*, "Mastering the game of Go with deep neural networks and tree search," *Nature*, vol. 529, 2016.

[21] J. Schulman, F. Wolski, P. Dhariwal, A. Radford, and O. Klimov, "Proximal policy optimization algorithms," arXiv:1707.06347, 2017.

[22] R. Coulom, "Efficient selectivity and backup operators in Monte-Carlo tree search," in *Proc. Comput. Games*, 2006.

[23] L. Kocsis and C. Szepesvári, "Bandit based Monte-Carlo planning," in *Proc. ECML*, 2006.

[24] C. B. Browne *et al.*, "A survey of Monte Carlo tree search methods," *IEEE Trans. Comput. Intell. AI Games*, vol. 4, no. 1, 2012.

[25] D. Silver *et al.*, "Mastering the game of Go without human knowledge," *Nature*, vol. 550, 2017.

[26] D. Silver *et al.*, "A general reinforcement learning algorithm that masters chess, shogi, and Go through self-play," *Science*, vol. 362, 2018.

[27] C. D. Rosin, "Multi-armed bandits with episode context," *Ann. Math. Artif. Intell.*, vol. 61, 2011.

[28] G. Hinton, O. Vinyals, and J. Dean, "Distilling the knowledge in a neural network," arXiv:1503.02531, 2015.

[29] A. E. Elo, *The Rating of Chessplayers, Past and Present*. New York: Arco, 1978.

[30] R. A. Bradley and M. E. Terry, "Rank analysis of incomplete block designs," *Biometrika*, vol. 39, 1952.

[31] S. Kulal *et al.*, "SPoC: Search-based pseudocode to code," in *Proc. NeurIPS*, 2019.

[32] M. Chen *et al.*, "Evaluating large language models trained on code," arXiv:2107.03374, 2021.

[33] Q. McNemar, "Note on the sampling error of the difference between correlated proportions or percentages," *Psychometrika*, vol. 12, 1947.

[34] E. B. Wilson, "Probable inference, the law of succession, and statistical inference," *J. Amer. Statist. Assoc.*, vol. 22, 1927.

[35] M. Lanctot *et al.*, "A unified game-theoretic approach to multiagent reinforcement learning," in *Proc. NIPS*, 2017.

[36] W. M. Czarnecki *et al.*, "Real world games look like spinning tops," in *Proc. NeurIPS*, 2020.

[37] J. Hoffmann *et al.*, "Training compute-optimal large language models," in *Proc. NeurIPS*, 2022.
