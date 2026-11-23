# XiangqiMaster — what this project is

**Author:** Alma Nurul Salma (L25020007) · Nanjing Xiaozhuang University, dual-degree UII × NXU
**Supervisor:** Prof. Wu (老师)
**Thesis defence:** end of May 2027

> This file says what the project *is* and why. For where it currently *stands*, read
> [`status.md`](status.md). For how to work in this repo, read [`agents.md`](agents.md).
> For the full plain-English walkthrough of the code, read [`PROJECT_GUIDE.md`](PROJECT_GUIDE.md)
> and [`docs/README.md`](docs/README.md).

---

## The question

Computer game playing produced four historically distinct answers to "how should a machine
decide what to do next?" — adversarial search, imitation of human experts, self-play
reinforcement learning, and the hybrid of tree search with a learned network. Each was
demonstrated on a different game, with a different architecture, at a different compute scale.
So the straightforward engineering question — *given one game and a fixed budget, which should
I build?* — cannot be answered from the literature.

This project answers it for **Xiangqi** (象棋, Chinese chess) by holding everything else fixed.

## The design

One rules engine, one 2,086-move action space, one 14×10×9 board encoding, one policy–value
network, one evaluation league. **Only the decision function changes.** Every agent implements
a single interface, `select_move(board) -> action`, and nothing else about an agent is visible
to the rest of the system.

| Signal the agent learns from | Agent |
|---|---|
| none | `random` — the floor |
| hand-written evaluation + search depth | `minimax_d1/d2/d3` |
| 113k human games | `il_human` |
| own experience, no search | `ppo_scratch` |
| human games, then own experience | `il_then_ppo` |
| own experience + search | `mcts_v2` |
| engine labels | `distill_small`, `distill_big` |
| — | `pikafish_d8` — the engine ceiling |

That column is the study: one axis, one row per source of knowledge.

## Why Xiangqi

Scientifically it is harder to search than chess — branching ≈38 against ≈35, games ≈95 plies
against ≈70, game-tree complexity ≈10^150 against ≈10^123 — while staying a perfect-information,
zero-sum, two-player game, so the classical theory applies unchanged. Academically it is
under-served: a handful of single-system papers, none comparing paradigms. Practically, a large
public corpus of human games exists and Pikafish gives an absolute reference, so a rigorous
evaluation needs no proprietary resources.

## Research questions

- **RQ1 — ranking.** With domain, representation, architecture and protocol held constant, how
  do the paradigms rank on one Elo scale?
- **RQ2 — the imitation effect.** Does initialising self-play RL from an imitation policy
  improve the final agent, or constrain it?
- **RQ3 — the binding constraint.** When an agent stops improving, what is responsible: search
  depth, network capacity, data, or the algorithm?

## The second question, added November 2026

Prof. Wu steered the work toward an **"analyse why a method works"** paper, modelled on the
Tsinghua pass@k paper (arXiv 2504.13837), with NeurIPS in view. That paper shows RL makes good
answers *more likely to be sampled* rather than creating new ability, by letting the base model
sample many times.

This project is well placed to mirror it, with one caveat that matters. The MCTS agent is
warm-started from the imitation checkpoint, but it is then **trained further**, so its weights
are not the imitation network's — verified: the two checkpoints' first convolution differs.
Isolating search exactly therefore means running MCTS over the **frozen imitation checkpoint**,
which the code already supports, and keeping the trained MCTS agent as a separate arm.

What is unambiguously in this project's favour is the verifier: Pikafish scores any move to
centipawn precision, which is stronger than the answer-matching that cost the Tsinghua paper a
subsection of defence. See
[`research/papers/tsinghua-passk-study-guide.md`](research/papers/tsinghua-passk-study-guide.md).

## Outputs

- **CoG paper** — IEEE Conference on Games, 8 pages, built from `research/21_cog_paper.md`.
- **Thesis** — defence end of May 2027.
- **Artefacts** — rules engine, three documented datasets, trained checkpoints, an evaluation
  league, and an interactive demonstrator.

## What this project does not claim

Engine-level play is not an achievable target at this scale, and the paper says so. The
contribution is a controlled comparison and an attribution of what limits each paradigm,
measured honestly at a stated scale. Every result to date came from a single consumer laptop
GPU; the scale is reported as a parameter of the study, not apologised for.
