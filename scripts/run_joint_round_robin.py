"""Run the joint round-robin: every paradigm in one pool, anchored to Pikafish.

This is the runner that the ad-hoc ``run_exp1`` invocations never were — it is
committed, it records the pool and the seed, and it resumes after a crash. See
``experiments/joint_round_robin.py`` for why each of those matters, and
``results/STALE-HEAD-TO-HEAD.md`` for what went wrong without them.

Examples
--------
Smoke test (minutes, meaningless ratings, proves the pool loads)::

    python -m scripts.run_joint_round_robin --games 2 --no-engine \
        --out results/joint_smoke

The real run (days; resume after any interruption with the same command)::

    python -m scripts.run_joint_round_robin --games 400 --device cuda \
        --out results/joint_v1 --resume

Pick a subset while a checkpoint is retraining::

    python -m scripts.run_joint_round_robin --games 400 --out results/joint_v1 \
        --only random,minimax_d2,il_human,mcts_v2,pikafish_d8 --resume
"""

from __future__ import annotations

import argparse
import os
import re
import sys

CKPT = "results/checkpoints"
PIKAFISH_EXE = "engines/pikafish/extracted/Pikafish-Windows-x86-64-universal.exe"


def _infer_architecture(path: str) -> tuple[int, int]:
    """Read ``(channels, num_blocks)`` off a checkpoint's tensor shapes.

    The checkpoints were trained at different sizes (the distillation ablation
    used a 4.85M-parameter net against the usual 1.15M), and loading one into
    the wrong architecture fails with a shape mismatch. Reading the shapes is
    more reliable than remembering which flag each run used.
    """
    import torch

    sd = torch.load(path, map_location="cpu")
    if isinstance(sd, dict) and "state_dict" in sd:
        sd = sd["state_dict"]
    channels = sd["input_conv.conv.weight"].shape[0]
    blocks = {
        int(m.group(1))
        for k in sd
        for m in [re.match(r"residual_tower\.(\d+)\.", k)]
        if m
    }
    return int(channels), len(blocks)


def _network(path: str, device: str):
    from src.training.imitation import load_network

    channels, num_blocks = _infer_architecture(path)
    net = load_network(path, channels=channels, num_blocks=num_blocks, device=device)
    net.to(device).eval()
    return net


def build_pool(args) -> list:
    """Assemble the pool declared in research/19_paradigm_decision.md §1.

    Entries whose checkpoint is missing are skipped with a warning rather than
    crashing the run, so a partial pool still produces a usable table.
    """
    from experiments.joint_round_robin import AgentSpec

    specs: list[AgentSpec] = []

    def add(name, paradigm, build, **meta):
        specs.append(AgentSpec(name, paradigm, build, meta=meta))

    def ckpt(fname: str) -> str | None:
        path = os.path.join(CKPT, fname)
        if os.path.exists(path):
            return path
        print(f"  ! skipping {fname}: not found in {CKPT}", file=sys.stderr)
        return None

    # 0. floor
    from src.agents.random_agent import RandomAgent

    add("random", "floor", lambda: RandomAgent(seed=0, name="random"))

    # 1. classical search — one paradigm, depth is its within-row lever
    from src.agents.minimax_agent import MinimaxAgent

    for d in args.minimax_depths:
        add(
            f"minimax_d{d}",
            "classical_search",
            (lambda d=d: MinimaxAgent(depth=d, name=f"minimax_d{d}")),
            depth=d,
        )

    # 2. imitation of human games
    from src.agents.neural_agent import NeuralAgent

    if (p := ckpt("il_agent2_phase1.pt")):
        add(
            "il_human",
            "imitation",
            lambda p=p: NeuralAgent(_network(p, args.device), name="il_human",
                                    device=args.device),
            checkpoint=p,
        )

    # 3/4. self-play RL without search, from scratch and from the IL checkpoint
    from src.training.ppo_train import load_ppo_agent

    for name, fname, paradigm in (
        ("ppo_scratch", "ppo_agent1_selfplay.zip", "selfplay_rl"),
        ("il_then_ppo", "ppo_agent2_selfplay.zip", "imitation_then_rl"),
    ):
        if (p := ckpt(fname)):
            add(
                name,
                paradigm,
                lambda p=p, name=name: load_ppo_agent(p, device=args.device, name=name),
                checkpoint=p,
            )

    # 5. self-play RL with search
    from src.agents.mcts_agent import MCTSAgent

    if (p := ckpt("mcts_agent3_v2.best.pt")):
        add(
            "mcts_v2",
            "selfplay_rl_search",
            lambda p=p: MCTSAgent(
                _network(p, args.device),
                n_simulations=args.mcts_simulations,
                name="mcts_v2",
            ),
            checkpoint=p,
            n_simulations=args.mcts_simulations,
        )

    # 6. engine distillation, at both net sizes
    for name, fname in (("distill_small", "distill_pikafish.pt"),
                        ("distill_big", "distill_big.pt")):
        if (p := ckpt(fname)):
            ch, nb = _infer_architecture(p)
            add(
                name,
                "engine_distillation",
                lambda p=p, name=name: NeuralAgent(
                    _network(p, args.device), name=name, device=args.device
                ),
                checkpoint=p,
                channels=ch,
                num_blocks=nb,
            )

    # 7. the anchor
    if not args.no_engine:
        if not os.path.exists(args.engine_exe):
            print(f"  ! engine not found at {args.engine_exe}; running WITHOUT an "
                  "anchor, so ratings stay pool-relative", file=sys.stderr)
        else:
            from src.agents.engine_agent import EngineAgent
            from src.environment.elephanteye import ElephantEyeEngine

            exe = os.path.abspath(args.engine_exe)

            def _engine():
                eng = ElephantEyeEngine(
                    [exe], depth=args.engine_depth, protocol="uci",
                    cwd=os.path.dirname(exe),  # so Pikafish finds pikafish.nnue
                ).start()
                return EngineAgent(eng, depth=args.engine_depth,
                                   name=f"pikafish_d{args.engine_depth}")

            add(f"pikafish_d{args.engine_depth}", "engine_anchor", _engine,
                depth=args.engine_depth, exe=args.engine_exe)

    if args.only:
        wanted = {n.strip() for n in args.only.split(",") if n.strip()}
        unknown = wanted - {s.name for s in specs}
        if unknown:
            raise SystemExit(f"--only names no such agent: {sorted(unknown)}")
        specs = [s for s in specs if s.name in wanted]
    return specs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--games", type=int, default=400,
                    help="games PER PAIR (400 gives roughly +/-40 Elo; 20-50 is noise)")
    ap.add_argument("--out", default="results/joint_v1", help="output directory")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--resume", action="store_true",
                    help="reuse pairs already in <out>/pairs.jsonl")
    ap.add_argument("--only", default="", help="comma-separated subset of agent names")
    ap.add_argument("--minimax-depths", default="1,2,3",
                    help="comma-separated depths for the classical baseline")
    ap.add_argument("--mcts-simulations", type=int, default=100)
    ap.add_argument("--opening-random-plies", type=int, default=None,
                    help="random legal moves before the agents take over; "
                         "0 makes deterministic agents replay one game")
    ap.add_argument("--engine-exe", default=PIKAFISH_EXE)
    ap.add_argument("--engine-depth", type=int, default=8)
    ap.add_argument("--anchor-rating", type=float, default=None,
                    help="Elo assigned to the engine; sets the absolute scale")
    ap.add_argument("--no-engine", action="store_true",
                    help="leave the anchor out (ratings stay pool-relative)")
    args = ap.parse_args(argv)
    args.minimax_depths = [int(d) for d in args.minimax_depths.split(",") if d.strip()]

    from experiments.joint_round_robin import (
        DEFAULT_ANCHOR_RATING,
        DEFAULT_OPENING_PLIES,
        run_joint_round_robin,
    )

    print("building the pool ...", flush=True)
    specs = build_pool(args)
    anchor = next((s.name for s in specs if s.paradigm == "engine_anchor"), None)
    if args.anchor_rating is not None:
        rating = args.anchor_rating
    elif anchor is not None:
        rating = DEFAULT_ANCHOR_RATING
    else:
        # No anchor: the scale is arbitrary, so keep the project's usual 1500
        # centre rather than centring the pool on the engine's rating.
        rating = 1500.0

    opening = (args.opening_random_plies if args.opening_random_plies is not None
               else DEFAULT_OPENING_PLIES)

    n_pairs = len(specs) * (len(specs) - 1) // 2
    print(f"{len(specs)} agents, {n_pairs} pairs, {args.games} games/pair "
          f"= {n_pairs * args.games} games total")
    for s in specs:
        print(f"  {s.name:<16} {s.paradigm}")
    if anchor:
        print(f"anchored on {anchor} = {rating} Elo (absolute scale)")
    else:
        print("NO ANCHOR: ratings are pool-relative and not comparable to other runs")
    if opening:
        print(f"openings: {opening} random plies per game, shared by the two "
              "colour assignments of each pairing")
    else:
        print("WARNING: no opening randomisation. Deterministic agents will "
              "replay one game per colour, so the games are not independent "
              "and any confidence interval will be overstated.")

    result = run_joint_round_robin(
        specs,
        n_games=args.games,
        seed=args.seed,
        out_dir=args.out,
        resume=args.resume,
        anchor=anchor,
        anchor_rating=rating,
        opening_random_plies=opening,
        verbose=True,
    )

    print(f"\nwrote {args.out}/elo.csv, head_to_head.csv, pairs.jsonl, manifest.json")
    for name, r in sorted(result.elo.items(), key=lambda kv: -kv[1]):
        print(f"  {name:<16} {r:8.1f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
