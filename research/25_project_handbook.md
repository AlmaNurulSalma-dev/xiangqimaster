# XiangqiMaster: the complete project handbook

**Repository:** <https://github.com/AlmaNurulSalma-dev/xiangqimaster> · **Written:** 14 December
2026 · **Covers:** 19 September to 14 December 2026

This is the single reference for what the project is, what it is built from, what was done in
what order, why each decision was taken, what each step showed and what it led to. It replaces
`25_project_history_review.md`, whose timeline is section 9 here.

**How it was compiled, and its limits.** From the 234+ git commits, `docs/13-WORKLOG.md` (the
training log), `status.md`, the documents in `research/` and `docs/`, the code itself, and the
memory notes earlier Claude Code sessions left. Transcripts of earlier sessions were not read one
by one, so work discussed in a chat but never committed is absent. Figures are taken from the
files named beside them. **External links were not opened while writing this**; the GitHub
repository link is confirmed from `git remote`, the Pikafish site is the one you gave, and the
rest are the standard addresses for those projects and papers and should be clicked once before
they are cited anywhere.

---

## Contents

1. What the project is, in one page
2. Hardware and software (confirmed)
3. Where everything is: the repository map
4. The data: where the games come from
5. The paradigms, explained
6. Search, depth and the engine
7. How strength and quality are measured (Elo, pass@k, approval)
8. The web demo, page by page
9. The timeline, with the reason for each step
10. Every decision and why
11. What we found, in order, and what we did about it
12. Bugs and corrections
13. Open questions
14. References and links

---

## 1. What the project is, in one page

XiangqiMaster is a master's thesis project on Chinese chess (Xiangqi). It began as a **comparison
of AI paradigms**: learning from human games, learning from reward alone, learning with search,
learning from an engine, and no learning at all (classical search). Every agent was trained on a
single gaming laptop.

The early result shaped everything after it. **Almost every lever pulled on the network itself
was flat**: four times the capacity, a superhuman teacher, more epochs. The one thing that added
strength was **search at decision time**. Around 22 November 2026 the supervisor, Prof. Wu,
pointed the work towards a paper of the "why does a method work" kind, modelled on a Tsinghua
study of large language models. So the project now has two papers:

- **The CoG paper** (`research/21_cog_paper.md`, 8 pages, IEEE Conference on Games format,
  double-anonymous): the paradigm comparison and the joint league.
- **The mechanism paper** (not yet drafted, and waiting by decision; results in `status.md` and
  `research/24_mechanism_results_summary.pdf`): *why* search helps. The answer so far: **search
  re-ranks the network's own top candidate moves rather than finding new ones, and it needs both
  the policy (to propose) and the value head (to choose).**

The defence is planned for the end of May 2027.

---

## 2. Hardware and software (confirmed)

You asked whether "RTX 4060, 8 GB" is right. **It is**, checked on 14 December 2026 on the
machine itself:

| Item | Value | How it was checked |
|---|---|---|
| Laptop | HP Victus 16 (model 16-r0xxx) | Windows system information |
| GPU | **NVIDIA GeForce RTX 4060 Laptop GPU, 8,188 MiB (8 GB)** | `nvidia-smi`, and PyTorch reports the same device |
| CPU | 13th Gen Intel Core i7-13700HX | Windows system information |
| RAM | 31.7 GB | Windows system information |
| Training Python | 3.12.0 venv at `C:\Users\kinet\xiangqi-venv` | `python --version` in the venv |
| PyTorch | 2.14.1 with CUDA 12.6 (`+cu126`) | `torch.__version__` |
| Pikafish | release dated 2026-09-06 | the engine's own `uci` banner |

Two qualifications, so that "trained on an RTX 4060" is said precisely:

- **Every training run in `docs/13-WORKLOG.md` ran on this laptop.** A Colab notebook exists
  (`notebooks/xiangqi_colab_training.ipynb` and a `_safe` variant) and Colab was tried early,
  but it kept disconnecting mid-epoch; that is why checkpointing was added on 1 October.
- **The supervisor's server** (2× NVIDIA RTX 5880 Ada, 48 GB each, recorded in
  `research/09_slide_plan.md`) is available but **no run in this repository records using it.**

Other software: Gymnasium (the environment interface), stable-baselines3 and sb3-contrib
(MaskablePPO), NumPy, Streamlit and Plotly (dashboard), pytest (293 tests collected), reportlab
and pdfplumber (PDF builds and checks), SciencePlots (figure style). No TeX is installed; the
LaTeX paper is built with a downloaded `tectonic` binary that you run yourself.

---

## 3. Where everything is: the repository map

| Folder or file | What is in it |
|---|---|
| `README.md`, `PROJECT_GUIDE.md` (+ `.docx`) | the original overview and a long learning guide |
| `project.md` | what the project is, for a new reader |
| `status.md` | **the current state**: every result, dated, with what was not checked |
| `AGENTS.md` (also `agents.md`) | how to work in the repo; the verification rules and the three bugs |
| `docs/01-GAME-RULES.md` … `12-GLOSSARY.md` | the design documents: rules, architecture, environment, data pipeline, network, agents, training, evaluation, experiments, dashboard, coding standards, glossary |
| `docs/13-WORKLOG.md` | the training log: every run, its command and its outcome |
| `src/environment/` | the game: `board.py`, `pieces.py`, `rules.py`, `move_generator.py`, `action_space.py` (2,086 possible moves), `encoder.py` (board → 14×10×9 tensor), `xiangqi_env.py` (Gymnasium), `elephanteye.py` (UCCI/UCI engine interface, used for Pikafish) |
| `src/data/` | the data pipeline: `wxf_parser.py`, `pgn_adapter.py`, `game_loader.py`, `dataset.py`, `data_loader.py`, `pipeline.py`, and `pikafish_selfplay.py` (engine games for distillation) |
| `src/models/` | the policy-value network: `network.py`, `blocks.py`, `heads.py`, `sb3_extractor.py` (lets PPO use the same body) |
| `src/agents/` | every player: `random_agent.py`, `minimax_agent.py`, `neural_agent.py` (imitation and distillation), `ppo_agent.py`, `mcts.py` + `mcts_agent.py`, `engine_agent.py` (Pikafish) |
| `src/training/` | `il_train.py` / `imitation.py` (imitation and distillation), `ppo_train.py` + `self_play_env.py`, `mcts_train.py` (AlphaZero-style self-play), `callbacks.py` |
| `src/evaluation/` | `elo.py`, `metrics.py`, `tournament.py`, `opening_analysis.py` |
| `experiments/` | Experiments 1 to 5 (`exp1_main_comparison.py` … `exp5_mcts_ablation.py`), `joint_round_robin.py` (the league), `recover_head_to_head.py` |
| `scripts/` | everything run since November: the league runner, the pass@k and mechanism measurements (`measure_*.py`) and analyses (`analyse_*.py`), figure scripts, the PDF and LaTeX builders and checkers |
| `results/checkpoints/` | trained models (not in git): `il_agent2_phase1.pt`, `il_dedup_phase1.pt`, `ppo_agent1*.zip`, `ppo_agent2*.zip`, `mcts_agent3.pt`, `mcts_agent3_v2.best.pt` (+ replay buffer), `distill_pikafish.pt`, `distill_big.pt` |
| `results/exp1`, `exp1_agent3*`, `exp5_mcts_v2`, `exp_distill`, `exp_bignet` | the early, separately centred Elo tables |
| `results/league/` | the joint league: `pairs.jsonl`, `elo.csv`, `elo_random1500.csv`, `head_to_head.csv`, `manifest.json` |
| `results/pass_at_k/` | the 2,000 positions with every legal move scored by Pikafish |
| `results/negative_control`, `where_search_helps`, `degraded_prior`, `sim_saturation`, `sim_saturation_long`, `value_ablation` | Experiments F, D, B3, B1, the long B1 run, and C |
| `results/test_report/` | move-prediction accuracy, the leaked and the clean split side by side |
| `results/logs/` | training logs |
| `data/raw/` | the two source game files: `dpxq-99813games.pgns`, `WXF-41743games.pgns` |
| `data/splits/`, `data/splits_dedup/` | train/validation/test splits; the second is the clean one |
| `data/pikafish/`, `data/pikafish_splits/` | the 5,000 engine games and their splits |
| `engines/pikafish/` | the Pikafish engine binaries (Windows, Linux, macOS, Android) and its licence |
| `webapp/` | the defence demo: `index.html`, `server.py`, `assets/` (portraits, walkers, street, dragon), `NOTES.md` |
| `dashboard/` | a Streamlit dashboard (`app.py` and five pages: live game, Elo comparison, learning curves, opening analysis, game explorer) |
| `notebooks/` | the Colab training notebooks |
| `research/` | proposals, presentations, the consultation papers, the CoG paper, the mechanism brief and results note, this handbook |
| `research/papers/` | breakdowns of the five reference papers, the Tsinghua and JiangJun PDFs, the "implementable ideas" report |
| `research/paper/` | the LaTeX build of the CoG paper (`cog.tex` is generated) |
| `research/proposal/` | the thesis proposal, its form and `references.bib` |
| `research-method/` | research design, measurement, validity, data management, ethics |
| `tests/` | the test suite, one folder per source package |

---

## 4. The data: where the games come from

### 4.1 Human games (dataset D1)

- **Where they came from.** The GitHub repository **CGLemon/chinese-chess-PGN**
  (<https://github.com/CGLemon/chinese-chess-PGN>), which collects two archives of professional
  and semi-professional games in standard PGN:
  - **dpxq** (东萍象棋网, <http://www.dpxq.com/>): 99,813 games, `data/raw/dpxq-99813games.pgns`;
  - **WXF**, World Xiangqi Federation records: 41,743 games, `data/raw/WXF-41743games.pgns`.
- **Their notation.** The xqbase dialect of ICCS coordinates (uppercase, with a dash, such as
  `C3-C4`); xqbase is the Xiangqi database site <https://www.xqbase.com/>.
- **How they are read.** `src/data/pgn_adapter.py` splits the PGN and reads the result,
  `src/data/wxf_parser.py` turns WXF or ICCS moves into board coordinates, and
  `src/data/game_loader.py` turns each game into positions. Full legality checking was left off
  (`"validated": false` in the manifest), because the collection had already removed illegal
  games; instead a random sample of **500 games is replayed through our own rules**, and all 500
  were legal. Of 141,556 games read, 26 were dropped as under 10 plies and 174 as over 300.
  `src/data/pipeline.py` runs the whole chain:
  `python -m src.data.pipeline --raw data/raw --out data/splits --notation iccs --spot-check 500`.
- **The first split:** 141,356 legal games, 11.6 million positions, split 113,084 / 14,135 /
  14,137 games (train / validation / test). Kept in `data/splits/`, but **it leaks** (section
  12): use `data/splits_dedup/`, 109,421 unique games and 8.91 million positions.

### 4.2 What was tried before that

- **`donkeyid/xiangqi-dataset`** (claimed about 800,000 games): the planned source; it does not
  exist (GitHub 404, checked September 2026).
- **`kaifeiji/xiangqi`** (<https://github.com/kaifeiji/xiangqi>): turned out to be a processing
  codebase, not a dataset.
- **Scraping dpxq ourselves** with **chijason99/XiangqiOpponentGameScraper**
  (<https://github.com/chijason99/XiangqiOpponentGameScraper>), which writes PGN through the
  XiangqiCore library. The pipeline was taught to read its output (commit `ae031a9`, 21
  September), but its Windows executable was broken (its Playwright browser driver was
  missing), so the ready-made CGLemon archive was used instead. **The scraper is not in this
  repository**; only the support for its output format is, inside `src/data/pgn_adapter.py` and
  `wxf_parser.py`.
- Fallbacks noted but not used: the Kaggle "onlinexiangqi" set (about 10,000 blitz games) and
  the 01xq database (`docs/04-DATA-PIPELINE.md`).

### 4.3 Engine games (dataset D2) and the replay buffer (D3)

- **D2:** 5,000 games of Pikafish against itself at depth 8, with six random opening moves so
  the games differ, made by `src/data/pikafish_selfplay.py`. 815,000 positions, about 59%
  draws. Used to train the distilled networks.
- **D3:** the MCTS self-play replay buffer, `results/checkpoints/mcts_agent3_v2.pt.buffer.pkl`.

---

## 5. The paradigms, explained

All learned agents share one network design, an AlphaZero-style **policy-value network**
(`src/models/network.py`): a residual convolutional body (64 channels, 10 residual blocks,
**1,149,349 parameters**) that reads the board as a 14×10×9 tensor and has two outputs:

- a **policy**: a probability for each of the 2,086 possible moves, masked to the legal ones;
- a **value**: one number between -1 and +1 for who is winning.

The paradigms differ in **where the training signal comes from**. Ratings below are from the
joint league (`results/league/elo_random1500.csv`), random = 1500, 100 games per pair; it is the
only table in which the agents can be compared with one another.

### 5.1 Random: the floor

- **What it is.** Picks one legal move uniformly at random (`src/agents/random_agent.py`, in
  effect one line: `rng.choice(legal_moves)`). Nothing is learned.
- **Why it is there.** Anything that has learned something should beat it, and it is the
  **anchor of the Elo scale** (fixed at 1500), because it is the one agent whose strength is
  defined exactly (section 10).

### 5.2 Classical minimax with alpha-beta: no learning at all

- **What it is.** The textbook game-tree search. It tries every move, every reply and so on to
  a fixed **depth**, scores the end positions with a hand-written evaluation, and assumes both
  sides play their best: we maximise, the opponent minimises. **Alpha-beta pruning** skips
  branches that cannot change the decision, so the answer is identical to full minimax but much
  faster.
- **Our implementation.** Written in this project, not taken from any engine:
  `src/agents/minimax_agent.py` (20 September), following `docs/06-AGENTS.md`. It uses the
  negamax form of alpha-beta, orders captures first so pruning works better, and scores a
  position by **material only**, using the piece values in `docs/01-GAME-RULES.md` §8 and
  `src/utils/config.py`: chariot 9, cannon 4.5, horse 4, advisor 2, elephant 2, soldier 1 (more
  once it has crossed the river). Ties are broken by move-generation order, so it is fully
  deterministic.
- **Where the ideas come from.** Minimax: John von Neumann (1928); applied to chess by Claude
  Shannon (1950). Alpha-beta: analysed formally by Knuth and Moore (1975). The piece values are
  conventional ones; **the repository records no specific source for them**, so find one before
  citing them.
- **Ratings.** `minimax_d1` 1665.9, `minimax_d2` 1781.8, `minimax_d3` **1937.6**, the highest
  agent below Pikafish. Unexplained so far (section 13): its moves are approved by Pikafish only
  0.528 of the time, below the imitation network's 0.683.

### 5.3 Imitation learning (behavioural cloning): learning from human masters

- **What it is.** Supervised learning on human games: the policy is trained to predict the
  move the master actually played (cross-entropy loss) and the value to predict the game's
  result (mean-squared error). Also called behavioural cloning. The idea goes back at least to
  Pomerleau's ALVINN (1989); for board games the landmark is **AlphaGo** (Silver et al., 2016),
  whose first policy network was trained exactly this way on human Go games.
- **Our runs.** `src/training/il_train.py`; 9.3 million positions, 30 epochs, about 17 minutes
  an epoch. First checkpoint `il_agent2_phase1.pt` (2 October); after the leak was found,
  `il_dedup_phase1.pt` on the clean split.
- **Results.** Top-1 move-prediction accuracy **33.0%** on the clean split (the earlier 34.28%
  was partly measured on training positions). League rating `il_human` **1835.3 ± 21.9**, the
  strongest learned agent without search. Note that the league used the older checkpoint.

### 5.4 PPO: learning from reward alone

- **What it is.** Proximal Policy Optimisation, a reinforcement-learning algorithm by
  **Schulman et al. (OpenAI, 2017)**. The agent plays, receives +1 for a win and -1 for a loss,
  and nudges its policy towards moves that led to wins; the "proximal" part clips each update so
  the policy cannot change too much in one step, which keeps training stable. We use
  **MaskablePPO** from sb3-contrib, which lets the agent choose only among legal moves.
- **Our runs.** `src/training/ppo_train.py`, each start trained twice, separately: 500,000 steps
  against random, and 250,000 steps against itself (self-play, about 2.5 hours). The league and
  the ratings below use the **self-play** versions. Minimax is available as a training opponent,
  but no saved model used it:
  - **PPO from scratch** (`ppo_agent1*.zip`), starting from random weights;
  - **imitation then PPO** (`ppo_agent2*.zip`), see 5.5.
- **Results.** Both rate **1603.2**, the weakest learned agents. Against random, most of
  their games were draws, many at the 300-move limit, and the results are close to even: 16
  wins, 69 draws and 15 losses from scratch; 19, 71 and 10 from imitation.
  At this budget (hours on a laptop) win/loss alone is far too sparse a signal.

### 5.5 Imitation then PPO

- **The idea.** Two stages: imitate the masters first, then improve from experience with PPO,
  much as a person learns from a teacher and then from playing.
- **What actually happens.** Only the **early layers (the convolutional body)** are copied from
  the imitation network. The library (stable-baselines3) builds its own policy and value heads,
  which start from fresh weights. So the move-choosing skill learned from humans is not carried
  over. This was misunderstood until 26 November (section 12).
- **Result.** 1603.2, the same as PPO from scratch and far below imitation alone (1835.3).

### 5.6 AlphaZero-style MCTS: search on top of the network

- **What it is.** At each move, Monte Carlo tree search looks ahead through a few hundred
  imagined continuations. The **policy** says which moves are worth exploring (the *prior*), the
  **value head** scores the positions reached, so no game has to be played out, and the move
  visited most is played. Moves are chosen by the **PUCT** rule, which balances a move's average
  value against its prior and how rarely it has been tried (`src/agents/mcts.py`; c_puct 1.5).
- **Where it comes from.** MCTS: Coulom (2006) and, as UCT, Kocsis and Szepesvári (2006); survey
  by Browne et al. (2012). The network-guided form: **AlphaGo** (2016), **AlphaGo Zero** (2017)
  and **AlphaZero** (2018) by Silver et al. at DeepMind; PUCT is from Rosin (2011) as adapted by
  AlphaGo.
- **Our runs.** `src/training/mcts_train.py`: the agent plays itself with search (100
  simulations a move, Dirichlet noise at the root for exploration), and the network learns to
  predict search's choices and the outcomes. 20 iterations of 25 games, warm-started from
  imitation. Version 1 lost strength because every resume emptied the replay buffer (1703 →
  1582 in its own table); version 2 saved the buffer and fixed it: `mcts_agent3_v2.best.pt`.
- **Results.** League `mcts_v2` **1828.7**, level with imitation. Because its network was trained
  further, it is *not* the imitation network with search added; the mechanism experiments
  therefore run search over the **frozen** imitation network (section 7.3).

### 5.7 Distillation from Pikafish: learning from a superhuman teacher

- **What it is.** Training a student network to imitate a stronger teacher's outputs. The term
  "knowledge distillation" is from **Hinton, Vinyals and Dean (2015)**; here the teacher is the
  Pikafish engine and the student copies its moves, exactly as imitation learning copies
  humans'.
- **Our runs.** D2 (section 4.3), then `il_train.py` on it with mirror augmentation:
  `distill_pikafish.pt` (small, the standard 1.15M network) and `distill_big.pt` (128 channels,
  15 blocks, about 4.85M parameters).
- **Why a small and a big one.** The small one predicted Pikafish's move only about 13.6% of the
  time, far below imitation's 34% on humans. Either the engine's moves are harder to imitate,
  or **the network is too small to absorb what the engine knows**. Training a 4× network on the
  same data separates the two.
- **Results.** The big one reached about 14.8% (+0.8 points), and in the league they sit at
  1738.1 and 1754.1, both below human imitation. Capacity was not the bottleneck at this scale;
  this was one of the "flat levers" (section 11). Unexplained: the distilled network's moves are
  approved by Pikafish less often (0.526) than the imitation network's (0.683).

### 5.8 Pikafish: the ceiling, not a paradigm

- **What it is.** The strongest open-source Xiangqi engine, derived from Stockfish, with a
  neural (NNUE) evaluation and a highly optimised alpha-beta search. Website
  <https://www.pikafish.com/en/>, code <https://github.com/official-pikafish/Pikafish>, GPL-3.0.
  We use release 2026-09-06 from `engines/pikafish/`.
- **Its three jobs here.** An opponent in the league (depth 8, rated **2484.8 ± 87.2**, score
  0.985); the teacher for distillation (depth 8); and the **judge** that scores every legal move
  in the pass@k experiments (depth 12).

---

## 6. Search, depth and the engine

- **Ply.** One move by one side. Two plies make one "move" in the everyday sense.
- **Depth.** How far a search looks ahead, in plies. Minimax at depth 1 sees only its own move;
  at depth 2, its move and the reply; at depth 3, a reply to the reply. Strength rises steeply
  with it (1665.9 → 1781.8 → 1937.6).
- **Pikafish's depth is nominal.** Pikafish extends sharp lines (checks, captures) and prunes
  poor ones, so "depth 8" is not exactly eight plies in every branch. We use depth 8 to play and
  to generate D2, and depth 12 to judge moves.
- **Simulations.** MCTS's equivalent of depth: how many imagined continuations it runs per move
  (100 in training, 400 in the mechanism experiments, up to 3,200 in the long B1 run).
- **Centipawn (cp).** The engine's unit of advantage: one hundredth of a soldier. "Within 50cp
  of the best" means at most half a soldier worse than the engine's best move.

---

## 7. How strength and quality are measured

### 7.1 Elo

- **What it is.** A rating in which a difference of 400 points means the stronger side is
  expected to score about 91%. Invented by **Arpad Elo** for chess (book, 1978). We fit ratings
  to all game results at once (a Bradley-Terry fit, Bradley and Terry 1952) in
  `src/evaluation/elo.py`, with 95% intervals.
- **The one comparable table** is the joint league (section 9, 5 and 6 December). The six earlier
  tables are each centred separately and **must not be quoted against each other**.

### 7.2 pass@k: where it comes from

- **In code generation.** pass@k asks a model for *k* answers to a problem and counts the
  problem solved if **any** of the *k* is correct. It was introduced by **Kulal et al. (2019,
  SPoC)** and made standard, with an unbiased estimator, by **Chen et al. (2021)**, the OpenAI
  Codex paper ("Evaluating Large Language Models Trained on Code").
- **The paper we mirror.** **Yue et al. (2025), "Does Reinforcement Learning Really Incentivize
  Reasoning Capacity in LLMs Beyond the Base Model?"**, LeapLab, Tsinghua University, NeurIPS
  2025 Oral, arXiv 2504.13837 (<https://arxiv.org/abs/2504.13837>, project page
  <https://limit-of-RLVR.github.io>). They compared language models before and after
  reinforcement learning. At small *k* the RL model wins; at large *k* the base model catches up
  or overtakes it. Conclusion: RL mostly makes answers the base model could already give **more
  likely to be chosen**; it does not create new ability. A local copy and a full study guide are
  in `research/papers/`.
- **Why we adopted it.** Prof. Wu sent this paper for the **shape of its argument**: take a
  method everyone agrees works, do not improve it, and design a measurement that asks what it is
  actually doing. Our method everyone agrees works is search, and the exact Xiangqi analogue of
  "RL model against base model" is **search against the network it searches over**.

### 7.3 Our version: move-level pass@k and "approval"

- **The question.** For a position, the network ranks every legal move. Search plays one. Where
  in the network's ranking does search's move sit, and is it any good?
- **"Approved".** Pikafish (depth 12, MultiPV wide enough to cover every legal move) scores every
  legal move. A move is **approved** if it is within 50cp of Pikafish's best. Results are also
  reported at 10, 25, 100 and 200cp.
- **pass@k for the network.** A position passes at *k* if any of the network's top-*k* moves is
  approved.
- **The comparison.** Search (MCTS, 400 simulations) over the **frozen** imitation network
  `il_dedup_phase1.pt`, so the only difference between "network" and "search" is search.
- **The sample.** 2,000 positions, one from each of 2,000 distinct games in the clean test split.
  All engine scores are stored in `results/pass_at_k/positions.jsonl`, so any margin or *k* can be
  recomputed without the engine.
- **Two ways it differs from the LLM version, found by checking:**
  - **There is no "large k" in Xiangqi.** A position has about 40 legal moves, so pass@50 asks
    whether any legal move passes, which is true by construction. The Tsinghua crossover curve
    cannot be reproduced here and must not be claimed.
  - **The unbiased estimator does not apply to the network.** A network's top-*k* is a fixed
    ranking, not *k* random samples. The estimator is used only for the random-move baseline.
- **Statistics used throughout.** McNemar's test (paired: same positions, two methods), Wilson
  intervals for proportions, bootstrap intervals over positions, and exact binomial or
  Poisson-binomial tails for small counts. Each experiment's **decision rule was written into its
  analysis script before its data were analysed.**

---

## 8. The web demo, page by page

Built for the defence: the supervisor is results-oriented and the plan is to open with a demo
that visibly works. One hand-written HTML file and a small Python server, no framework and no
build step, so it runs offline in an exam room. Run it with
`C:/Python314/python.exe webapp/server.py` and open <http://localhost:8502>. Screenshots taken
14 December 2026.

**Landing screen.** The title over a replaying game, and a street of players along the foot.

![Landing screen](figures/ui/01_landing.jpg)

**Loading screen.** A pixel-art street, eight walkers of different heights and a dragon that
crosses the sky as the bar fills (about 4.6 seconds).

![Loading screen](figures/ui/02_loading.jpg)

**Choosing an opponent.** Eight league agents, each behind a portrait, a name and a short
story, ordered from weakest to strongest. Since 19 December every card carries its Elo from the
league with bots (`results/league_with_bots/elo_random1500.csv`, 16 agents, random fixed at
1500), and a test checks each card against that file. This fit differs from the 11-agent ratings in
section 5 by at most 15 points for the agents both contain. Two cards carry a mark because the
demo runs them differently from the league: the Seer (MCTS) at 48 simulations rather than 100,
shown as "~1826", and the Old Man (Pikafish) at depth 12 rather than 8, shown as "2498+".
The imitation card says 141,356 human games, which is true of the older checkpoint the demo
uses (`il_agent2_phase1.pt`). The screenshot below predates the five experiment bots, which sit
below the fold.

**The search experiments.** Since 16 December, five more bots sit below the eight, one per arm
of the mechanism experiments, so the demo shows why search helps as well as who is strongest.
Each is MCTS over the frozen network the experiments used, `il_dedup_phase1.pt`, with one part
of the search changed exactly as the experiment changed it
(`dashboard/components/experiment_agents.py`; `mcts.py` is not edited). At the experiments'
400 simulations they reproduced the stored experiment moves in 15 of 16 positions tried; the
one miss is a position with an exact visit tie. They run at 48 simulations, in the demo and in
the league with bots alike, so their cards carry an Elo without a mark: the Dreamer 1955 ± 27,
the Gambler 1890 ± 26, the Scholar 1887 ± 26, the Stubborn One 1862 ± 25 and the Wanderer
1641 ± 27 (50 games per new pair, six random opening plies).

| Bot | What is changed | Approved in the experiment |
|---|---|---|
| The Scholar | nothing: the network plus search | 0.755 |
| The Stubborn One | search may follow only the network's top move | 0.691 |
| The Dreamer | the value head returns 0 | 0.684 |
| The Gambler | the value head returns random numbers | 0.631 |
| The Wanderer | the prior is replaced by equal weights | 0.519 |

Approval is the share of 2,000 positions where Pikafish (depth 12) rated the move within 50cp
of its best; the network alone scores 0.683. Played in order, the five show that search helps
only with both the network's list of moves and its judgement, and is worse than no search
without the list. One gap remains: the Copyist runs `il_agent2_phase1.pt`, not the network
these five search, so the Copyist and the Scholar are not yet exactly "the same network with
and without search" (see `status.md`).

![Choose your opponent](figures/ui/03_choose_opponent.jpg)

**Play against an agent.** The matchup on the left, the board in the centre with the "who is
ahead" bar, and the roster on the right.

![Play setup](figures/ui/04_play_setup.jpg)

**Watch AI against AI.** Two agents play; every move gets a verdict (brilliant, best, good,
inaccuracy, mistake, blunder) as a badge on the board and a mark in the move list, and the panel
on the right plots Pikafish's reading of the lead after every move.

![AI vs AI, live](figures/ui/05_ai_vs_ai_live.jpg)

**Game over and review.** The result, the biggest swing, a rematch, and an engine review of the
whole game at depth 10.

![Game over](figures/ui/06_game_over.jpg)

**Compare.** The same position put to several agents at once, each with its move and Pikafish's
score for it: "same position, different answers".

![Compare](figures/ui/07_compare.jpg)

There is also a **Streamlit dashboard** (`dashboard/app.py`, port 8501) with five pages: live
game, Elo comparison, learning curves, opening analysis and a game explorer. It predates the web
demo and is not screenshotted here.

---

## 9. The timeline, with the reason for each step

### Phase 1: foundations (19 to 23 September)

**19 September: the rules.** Scaffolding, `Board`, each piece's movement, legal move generation,
the action space, the encoder and a Gymnasium environment. *Why:* every agent needs a correct
simulator, and Xiangqi's rules have traps (the flying general, the blocked horse, the cannon's
screen). *Result:* a working environment with tests.

**20 September: everything written at once.** The policy-value network; minimax; PPO; the WXF
parser and imitation dataset; imitation learning; MCTS; code for Experiments 1 to 5 (main
comparison, training efficiency, openings, curriculum, MCTS simulation ablation); a Streamlit
dashboard; Elo and tournaments. *Why:* the thesis was designed as a comparison, so the whole
frame was built first.

**21 to 22 September: data and engines.** The engine interface (UCCI, later UCI for Pikafish);
ICCS notation; the scraper's format; the xqbase dialect; the end-to-end pipeline scaled to over
100,000 games; a lazy dataset to fit in memory; the bridge from imitation to PPO; a Colab
notebook. *Why:* the planned dataset did not exist and the scraper was broken (section 4.2).
*Result:* 141,356 legal games, 500 of 500 spot-checked legal.

**23 September:** README training section and `PROJECT_GUIDE`.

### Phase 2: training every agent (1 to 26 October)

**1 to 3 October: surviving interruptions.** Checkpoints inside an epoch, resume for PPO,
logging. *Why:* Colab and the laptop kept dropping mid-training.

**2 October: imitation learning.** Validation accuracy 26% → about 34%, then flat.
`il_agent2_phase1.pt`, the first trained model.

**3 October: PPO**, from scratch and from imitation (about 7.5 hours). A zip-reading bug in
stable-baselines3 with torch 2.14.1 was fixed with a fallback loader.

**4 October: self-play variants and MCTS v1.** MCTS v1 trained over seven stop-and-resume cycles,
each of which emptied the replay buffer; strength fell from 1703 to 1582.

**13 to 21 October: MCTS v2.** Buffer saved to disk, best checkpoint kept, run as a detached
process so it survived sessions closing. Back to about 1691.

**24 October: distillation from Pikafish.** 5,000 engine games, a network trained on them. About
13.6% accuracy; in its tournament level with human imitation (1501 against 1489).

**25 to 26 October: a 4× network.** About 14.8%; no real strength gain. Trained in bursts
because the laptop overheated.

**The conclusion of this phase** (from `docs/13-WORKLOG.md`): imitation alone beat every PPO
variant (Experiment 1: 1689); search over the network was strongest (1703, then 1691); 100 to 800
simulations did not clearly help at the game level (20 games a point); and four levers (search,
epochs, an engine teacher, capacity) all stopped near 1690. The limit was read as capacity and
scale, not the algorithm.

### Phase 3: proposal, presentations and the demo (1 to 18 November)

**1 to 2 November:** the Lab 8 capstone proposal, pitch, defence material, peer-review template
and quality audit; several retitles to a "multi-agent league" framing; the worklog reconstructed;
a test-set accuracy report.

**4 November:** the web demo (board, pieces, pixel intro, advantage bar). *Why:* a results-oriented
supervisor, and a defence that opens with a demo.

**5 to 8 November:** a presentation study guide, the spoken script, an IEEE-format consultation
paper and its audit, the four-page proposal rewrite, 5- and 3-minute pitches, the proposal form.

**12 November: supervisor consultation.** The consultation paper updated with the "search against
scale" findings and the server; a demo concept and schedule; a 13-slide script; human-against-AI
mode.

**16 to 18 November:** compare mode, opponents with faces and stories, a verdict on every move.

### Phase 4: the CoG paper and three serious bugs (19 November to 6 December)

**19 November.** The **head-to-head bug** found and repaired (section 12). The **joint league**
runner written, because the six old tables could not be compared. Prof. Wu judged the proposal
conference-worthy and asked for JiangJun to be used as a guide to **structure and style only**;
the proposal was restructured (`research/18_paper_rewrite_plan.md`) and the paradigm set fixed at
six plus a floor and an anchor (`research/19_paradigm_decision.md`). The CoG version cut from 16
to 9 pages; an anonymous build mode added.

**20 November.** The CoG paper at 8 pages, built as real IEEEtran LaTeX, with an anonymity
checker; every cut logged in `research/21_cog_paper_CUT-LOG.md`.

**21 November.** The **repeated-games bug** found (section 12); six random opening plies added;
the league restarted under that protocol.

**22 to 23 November.** **Prof. Wu's new direction**: a "why does it work" paper, modelled on the
Tsinghua pass@k paper. The **"same network" bug** found (section 12), which fixed the design: run
search over the frozen imitation network. `project.md`, `status.md`, `AGENTS.md` and the
research-method documents written.

**25 to 26 November.** Breakdowns of five reference papers (JiangJun, Tsinghua, PSRO, Spinning
Tops, Chinchilla); a Word report on what is implementable; the `thesis-documents` skill. The
**A1 correction**: the claim that RL "degraded the imitation policy by about 245 Elo" rested on a
false premise (section 5.5).

**27 November.** The **dataset leak** found (section 12); deduplication added; imitation training
made resumable; `il_dedup_phase1.pt` trained on the clean split.

**28 November.** A paired comparison of two checkpoints with a bootstrap over games (+0.419
points [+0.189, +0.652], p = 0.0006; the per-game interval is about 2.2× wider than per-position).
A piece-preference analysis: the imitation network moves the cannon 4.2 points less often than
humans, spread across preparing and idle moves, so the tidier claim was dropped. Demo loading-screen
art in parallel.

**30 November.** The "implementable ideas" report recast as an IEEE two-column paper with plotted
ratings.

**2 to 5 December.** Clean D1 figures propagated (accuracy 33.0%); the CoG paper regenerated, still
8 pages. On 5 December the league **finished: 55 of 55 pairs, 5,500 games, 45 h 46 min,
interrupted five times and resumed each time.**

**6 December.** The league checked twice (the move limit, reproducibility; section 12); the Elo
scale anchored on random = 1500; the CoG paper updated; **the pass@k instrument built.**

### Phase 5: the mechanism experiments (10 to 14 December)

All on the frozen imitation network, 2,000 positions, MCTS at 400 simulations unless stated, no
training, nothing added to the league.

**10 December: pass@k.** Search's move is in the network's top ten in 95.2% of positions and
**never** outside its top fifty; it is approved more often than the network's top choice (0.755
against 0.683, p < 0.0001); where the network departs from the master, search recovers 46% of what
that costs. The rejection criterion written in advance did not fire. The experiment brief
(`research/23_mechanism_paper_BRIEF.md`) written.

**10 December: F, the negative control.** Moves from agents sharing no weights with the network
already fall in its top ten 72% to 86% of the time, so 95.2% must be read against them. Search's
excess is significant against each. F cannot show search *cannot* leave the prior, so the burden
moved to B3.

**10 December: D, where search helps.** The gain grows with how costly a typical move is: +1.8
points in the easiest fifth of positions to +13.2 in the hardest, +5.9 [+2.1, +9.6] with the density
of good moves held fixed.

**10 to 11 December: B3, degrading the prior (first 500 positions).** Cutting the prior to its top
five changes nothing; to its top one removes the whole gain; a uniform prior is worse than no
search. The strict claim (search *cannot* find a move outside the list) is false.

**11 December: B1, more simulations (500).** 400 → 800 looked flat (-0.4): "saturation at 400".

**11 December: C, replacing the value head (500).** Value 0: search becomes the network's top
choice. Value noise: worse than no search. All the gain is the value head's, and only with the
prior.

**12 December.** The note for Prof. Wu written. **Graded noise**: real value plus noise; the gain
survives up to s.d. 0.2 and is gone by 0.8. **B1 on 2,000: reversed.** 400 → 800 is +1.2 [+0.2,
+2.2], p = 0.02, which fires the decision rule; the first 500 had happened to point the predicted
way. **C on 2,000:** unchanged.

**13 December.** **B3 on 2,000:** the core holds; search now rescues slightly above chance even
when every node is cut, but less often than simply playing the network's second choice would (20%
against 36%). The note rebuilt. **Decision: the mechanism results stay out of the CoG paper.** The
long B1 run started, with its rule committed first; paused twice for shutdowns.

**14 December.** The long run finished: approval still rising at 3,200 simulations, about a point
per doubling. The note and its saturation figure updated to 3,200. This handbook written.

---

## 10. Every decision and why

| Decision | Why |
|---|---|
| Build our own rules engine rather than use a library | every agent, the encoder and the legality spot check depend on it |
| One policy-value network for all learned agents | so differences between paradigms come from the training signal, not the architecture |
| 64 channels, 10 blocks (1.15M parameters) | what trains in hours on an 8 GB laptop GPU |
| CGLemon's archive rather than scraping | the planned dataset did not exist and the scraper's executable was broken |
| Split by game, never by position | positions from one game are near-copies; splitting by position would leak |
| Deduplicate D1 by move sequence (27 November) | the two archives shared 31,935 games, and 36.9% of test positions also occurred in training |
| Checkpoint inside epochs, resume everywhere | Colab disconnects, thermal shutdowns and planned shutdowns; the laptop died mid-run twice |
| Save the MCTS replay buffer | its loss on every resume cost 120 Elo in v1 |
| Distil from Pikafish | to test whether a far stronger teacher gives a stronger student |
| A 4× distilled network | to test whether network capacity was the bottleneck |
| Keep PPO in the paper | it isolates "experience without search", and its failure is a finding (`19_paradigm_decision.md`) |
| One joint league instead of six tables | the old tables are separately centred and cannot be compared |
| Six random opening plies in every league game | deterministic agents otherwise replay one game |
| Keep `minimax_d3` in the league despite costing about 19 hours | a pool missing a row is not one comparable pool |
| Anchor Elo on random = 1500, not on Pikafish | no defensible absolute rating exists for Pikafish at depth 8; random's strength is exact by definition |
| JiangJun for structure and style only | the supervisor's instruction, confirmed; its analytical apparatus (Nash clustering and so on) is out of scope |
| A "why it works" paper modelled on Tsinghua | Prof. Wu's direction, about 22 November |
| Search over the **frozen** imitation network | the trained MCTS network differs from imitation's, so "same network with and without search" was false of it |
| Pikafish at depth 12 as the judge, MultiPV over all legal moves | every legal move needs its own score, not only the engine's top move; depth 12 is stronger than the depth-8 opponent and still affordable for 2,000 positions |
| 50cp as the main margin, 10 to 200cp reported | 50cp is half a soldier; reporting several shows conclusions do not hang on one threshold |
| 2,000 positions, one per distinct game | positions from the same game are not independent |
| McNemar and paired bootstrap | the same positions are scored by both methods, so the comparison is paired |
| A written decision rule before each analysis | so a result cannot be reinterpreted after it is seen; the B1 reversal shows why |
| Run the mechanism ablations by patching the search in the script's own process | no change to `src/`, so the league and every earlier result stay exactly reproducible |
| Run B3, B1 and C on 500 first, then extend to 2,000 | to see results within a day; the extension then showed 500 was too few for B1 and part of B3 |
| Keep the mechanism results out of the CoG paper (13 December, your decision) | the CoG paper is at its 8-page limit, and the results are the core of a separate paper |
| Report failed predictions as failed | the thesis argues for honest measurement (Henderson et al., 2018); a failed prediction stated plainly is more credible |

---

## 11. What we found, in order, and what we did about it

1. **Imitation beats PPO at this scale** (Experiment 1). *Action:* kept PPO as a paradigm, because
   its failure isolates what search and human data each add.
2. **Search over the network is the strongest agent; the network's own levers are flat** (capacity,
   teacher, epochs). *Action:* this became the mechanism question.
3. **The old Elo tables could not be compared, and one matrix was corrupt.** *Action:* repaired the
   matrices, then ran one joint league.
4. **Deterministic agents replayed games.** *Action:* random openings; the league restarted.
5. **"Same network with and without search" was false.** *Action:* search over the frozen imitation
   network for all mechanism work.
6. **The dataset leaked.** *Action:* deduplicated, retrained, republished accuracy as 33.0%.
7. **The league's PPO draws were the move limit, and the league is not reproducible from its
   seeds.** *Action:* both reported in the paper; the fix (rebuilding stateful agents per pair) is a
   new protocol and has not been applied.
8. **Search re-ranks, it does not discover** (pass@k). *Action:* designed F, D, B3, B1, C.
9. **Part of the "95% inside the top ten" is Xiangqi, not search** (F). *Action:* always quoted against
   the controls; B3 made decisive.
10. **Search helps most where moves are costly** (D).
11. **The gain lives in the top five; without the prior search is worse than none** (B3).
12. **The value head does all the work, and only with the prior** (C); **it tolerates random error**
    (graded noise).
13. **Approval does not saturate** (B1 at 2,000, then to 3,200). *Action:* the claim changed from
    "saturates at 400" to "about a point per doubling, inside the prior's list".

---

## 12. Bugs and corrections

| When | What was wrong | How it was caught | What was done |
|---|---|---|---|
| 4 Oct | MCTS v1 lost strength across resumes | its Elo fell 1703 → 1582 | replay buffer saved; v2 retrained |
| 19 Nov | head-to-head matrix mixed win rate and score | `Minimax_d2` showed 0.0 while scoring 0.540 | matrices recovered; checked by refitting Elo to within 0.05 |
| 21 Nov | deterministic agents replayed two games fifty times | `avg_plies` of exactly 51.5 | six random opening plies |
| 23 Nov | "MCTS uses the same network as imitation" | comparing the checkpoints' first convolution | search over the frozen network; three documents corrected |
| 26 Nov | "RL degraded the imitation policy" | reading `ppo_train.py`: only the body is copied | interpretation corrected; Elo unchanged |
| 27 Nov to 4 Dec | 36.9% of test positions were in training | deduplicating the two archives | clean split; accuracy 33.0% |
| 6 Dec | PPO "draws" were games hitting the 300-move cap | replaying the pairs with ply counts | reported; Elo barely moves |
| 6 Dec | league not reproducible from its seeds | a control pair replayed differently | reported; not fixed, because the fix is a new protocol |
| 10 Dec | pass@50 meaningless; LLM estimator misapplied | `sat@k` showed k ≥ legal moves in 95% of positions | instrument redesigned for Xiangqi |
| 12 Dec | B1 "saturation at 400" | extending from 500 to 2,000 positions | claim reversed by the pre-written rule |

---

## 13. Open questions

- **Systematic error in the value head.** Graded noise tested only random error. A weaker network
  is wrong in the same direction every time. Needs a second checkpoint (no new training); waiting
  on Prof. Wu (question 2 in the note).
- **Beyond 3,200 simulations.** 6,400 would take about 25 hours.
- **Why minimax depth 3 outrates every learned agent** while its moves are approved less often.
- **Why the distilled network's moves are approved less often** than imitation's.
- **The league's reproducibility fix** (a new protocol, a replay of all 55 pairs): a decision.
- **Which imitation network the Copyist should run** in the demo: the league's checkpoint, or
  the one the experiment bots search. Planned in `status.md`, not yet checked.
- **The mechanism paper** waits: the supervisor decided on 16 December to align the demo with
  the experiments first.

---

## 14. References and links

**This project**
- Repository: <https://github.com/AlmaNurulSalma-dev/xiangqimaster>

**Engines, data and tools**
- Pikafish: <https://www.pikafish.com/en/> · <https://github.com/official-pikafish/Pikafish>
- CGLemon/chinese-chess-PGN (the human games): <https://github.com/CGLemon/chinese-chess-PGN>
- dpxq (东萍象棋网), the source of 99,813 games: <http://www.dpxq.com/>
- xqbase, the source of the ICCS dialect: <https://www.xqbase.com/>
- World Xiangqi Federation (WXF): the source of 41,743 games (no link recorded in the repository)
- XiangqiOpponentGameScraper (tried, not used): <https://github.com/chijason99/XiangqiOpponentGameScraper>
- kaifeiji/xiangqi (a processing codebase): <https://github.com/kaifeiji/xiangqi>
- Gymnasium: <https://gymnasium.farama.org/>
- Stable-Baselines3: <https://github.com/DLR-RM/stable-baselines3> · sb3-contrib (MaskablePPO):
  <https://github.com/Stable-Baselines-Team/stable-baselines3-contrib>
- PyTorch: <https://pytorch.org/>

**The paper being mirrored, and the guide paper**
- Yue, Y., Chen, Z., Lu, R., Zhao, A., Wang, Z., Yue, Y., Song, S., Huang, G. (2025). Does
  Reinforcement Learning Really Incentivize Reasoning Capacity in LLMs Beyond the Base Model?
  NeurIPS 2025. <https://arxiv.org/abs/2504.13837>
- Li, Y. et al. (2023). Mastering Xiangqi by Tackling Non-Transitivity in Two-Player Zero-Sum
  Games (JiangJun). TMLR. <https://arxiv.org/abs/2308.04719>

**pass@k**
- Kulal, S. et al. (2019). SPoC: Search-based Pseudocode to Code. NeurIPS 2019.
- Chen, M. et al. (2021). Evaluating Large Language Models Trained on Code.
  <https://arxiv.org/abs/2107.03374>

**Paradigms**
- Imitation: Pomerleau, D. (1989). ALVINN. NIPS 1988. Silver, D. et al. (2016). Mastering the Game
  of Go with Deep Neural Networks and Tree Search. *Nature* 529.
- PPO: Schulman, J. et al. (2017). Proximal Policy Optimization Algorithms.
  <https://arxiv.org/abs/1707.06347>
- MCTS: Coulom, R. (2006). Efficient Selectivity and Backup Operators in Monte-Carlo Tree Search.
  Kocsis, L., Szepesvári, C. (2006). Bandit Based Monte-Carlo Planning. Browne, C. et al. (2012).
  A Survey of Monte Carlo Tree Search Methods. *IEEE TCIAIG* 4(1). Rosin, C. (2011). Multi-armed
  Bandits with Episode Context.
- AlphaGo Zero and AlphaZero: Silver, D. et al. (2017). Mastering the Game of Go without Human
  Knowledge. *Nature* 550. Silver, D. et al. (2018). A General Reinforcement Learning Algorithm
  that Masters Chess, Shogi, and Go through Self-Play. *Science* 362.
- Distillation: Hinton, G., Vinyals, O., Dean, J. (2015). Distilling the Knowledge in a Neural
  Network. <https://arxiv.org/abs/1503.02531>
- Minimax and alpha-beta: von Neumann, J. (1928). Zur Theorie der Gesellschaftsspiele.
  Shannon, C. (1950). Programming a Computer for Playing Chess. *Philosophical Magazine* 41.
  Knuth, D., Moore, R. (1975). An Analysis of Alpha-Beta Pruning. *Artificial Intelligence* 6.
- Residual networks: He, K. et al. (2016). Deep Residual Learning for Image Recognition. CVPR.

**Measurement and method**
- Elo, A. (1978). *The Rating of Chessplayers, Past and Present.*
- Bradley, R., Terry, M. (1952). Rank Analysis of Incomplete Block Designs. *Biometrika* 39.
- McNemar, Q. (1947). Note on the Sampling Error of the Difference between Correlated
  Proportions. *Psychometrika* 12.
- Wilson, E. (1927). Probable Inference, the Law of Succession, and Statistical Inference. *JASA*
  22.
- Henderson, P. et al. (2018). Deep Reinforcement Learning that Matters. AAAI.

**Other papers studied** (breakdowns in `research/papers/`): PSRO (Lanctot et al., NIPS 2017),
Real World Games Look Like Spinning Tops (Czarnecki et al., NeurIPS 2020), Chinchilla (Hoffmann et
al., NeurIPS 2022). Cited in the proposal: Vinyals et al. (2019, AlphaStar), Yilmaz et al. (2025,
Xiangqi with MCTS, arXiv 2506.15880), Chen et al. (2025, Xiangqi-R1, arXiv 2507.12215).
