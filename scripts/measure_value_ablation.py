"""Experiment C: which head does the work.

The question
------------
MCTS uses the policy head as a prior and the value head to evaluate leaves.
Replace the value head's output with a constant, and separately with noise, and
re-measure approval of search's move (brief, section 3, C). What survives
without an informative value is what search gets from re-ranking the prior by
itself; the difference to the unmodified search is the value head's share.

What to expect, so the result can be read
-----------------------------------------
With ``value:zero`` every leaf is worth 0, so Q stays 0 and PUCT spreads visits
in proportion to the prior: search should return the network's own top-1 in most
positions. It is not exactly top-1, for one reason worth knowing: a position
with no legal moves is scored -1 inside `_simulate` without calling `_evaluate`,
so search still sees checkmate and stalemate ends. Those terminal scores are
left untouched here; ``terminal_seen`` records whether the tree reached one.

How the value is replaced
-------------------------
`MCTSAgent` and `mcts.py` are not edited. In this process only, the module-level
`src.agents.mcts._evaluate` is wrapped: it calls the original (so the priors are
the network's, unchanged) and replaces the returned value.

- ``value:net``    unchanged; must reproduce the MCTS move stored in
                   `results/pass_at_k/positions.jsonl` (the second-source check);
- ``value:zero``   0.0 for every leaf;
- ``value:noise``  uniform on [-1, 1], from `numpy.random.default_rng(game)`, so
                   each position's noise is fixed and the run is reproducible;
- ``value:gauss:s`` the real value plus N(0, s), clipped to [-1, 1], same seeding:
                   graded damage, to see how much value accuracy the gain needs.
                   The same seed across s gives common random numbers.

The move is chosen as `MCTSAgent.select_move` chooses it: `run_mcts`, then the
first argmax of root visits. No engine is run; approval is read from stored
engine scores. Nothing is trained, nothing is added to `results/league/`.

Usage::

    set PYTHONPATH=.
    <venv-python> scripts/measure_value_ablation.py --positions 500 --resume
"""
from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import torch

import src.agents.mcts as mcts_mod
from src.data.pipeline import load_split_jsonl
from src.environment import action_space
from src.environment.board import Board
from src.environment.elephanteye import board_to_fen, move_to_ucci
from src.training.imitation import load_network
from src.utils.config import MCTS_C_PUCT, NN_CHANNEL_WIDTH, NN_NUM_RES_BLOCKS

DEFAULT_CONFIGS = ("value:net", "value:zero", "value:noise")

_ORIG_EVALUATE = mcts_mod._evaluate
_ORIG_SIMULATE = mcts_mod._simulate


class Patch:
    def __init__(self, kind: str, rng: np.random.Generator, param: float | None = None):
        self.kind = kind
        self.param = param
        self.rng = rng
        self.n_eval = 0
        self.terminal_seen = 0

    def evaluate(self, network, board, legal_moves):
        priors, value = _ORIG_EVALUATE(network, board, legal_moves)
        self.n_eval += 1
        if self.kind == "zero":
            value = 0.0
        elif self.kind == "noise":
            value = float(self.rng.uniform(-1.0, 1.0))
        elif self.kind == "gauss":
            # the real value plus N(0, sigma), clipped to the value head's range
            value = float(np.clip(value + self.rng.normal(0.0, self.param), -1.0, 1.0))
        return priors, value

    def simulate(self, root, root_board, network, c_puct):
        before = self.n_eval
        _ORIG_SIMULATE(root, root_board, network, c_puct)
        # a simulation that did not call _evaluate ended at a node with no legal moves
        if self.n_eval == before:
            self.terminal_seen += 1


def search(board, net, n_sim, c_puct, patch: Patch):
    mcts_mod._evaluate = patch.evaluate
    mcts_mod._simulate = patch.simulate
    try:
        root = mcts_mod.run_mcts(board, net, n_simulations=n_sim, c_puct=c_puct)
    finally:
        mcts_mod._evaluate = _ORIG_EVALUATE
        mcts_mod._simulate = _ORIG_SIMULATE
    counts = mcts_mod.visit_count_policy(root)
    actions = list(counts)
    visits = np.array([counts[a] for a in actions], dtype=float)
    chosen = int(actions[int(np.argmax(visits))])  # as MCTSAgent.select_move
    return chosen, dict(zip(actions, visits.astype(int).tolist()))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="results/pass_at_k/positions.jsonl")
    ap.add_argument("--splits", default="data/splits_dedup")
    ap.add_argument("--checkpoint", default="results/checkpoints/il_dedup_phase1.pt")
    ap.add_argument("--positions", type=int, default=500)
    ap.add_argument("--subset-seed", type=int, default=0)
    ap.add_argument("--simulations", type=int, default=400)
    ap.add_argument("--configs", default=";".join(DEFAULT_CONFIGS))
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--out", default="results/value_ablation")
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    configs = [c.strip() for c in args.configs.split(";") if c.strip()]
    os.makedirs(args.out, exist_ok=True)
    rec_path = os.path.join(args.out, "positions.jsonl")

    done: set[tuple[int, str]] = set()
    if args.resume and os.path.exists(rec_path):
        with open(rec_path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                    done.add((r["game"], r["config"]))
                except Exception:
                    pass
        print(f"resuming: {len(done)} (position, config) records already present")
    elif os.path.exists(rec_path) and os.path.getsize(rec_path) > 0:
        print("output exists; pass --resume or choose another --out")
        return 2

    src = [json.loads(l) for l in open(args.src, encoding="utf-8") if l.strip()]
    # same seeded subset as B3 and B1
    idx = sorted(random.Random(args.subset_seed).sample(range(len(src)), min(args.positions, len(src))))
    subset = [src[i] for i in idx]
    print(f"{len(subset)} of {len(src)} positions (subset seed {args.subset_seed}); configs {configs}")

    games = load_split_jsonl(os.path.join(args.splits, "test.jsonl"))
    device = torch.device(args.device)
    net = load_network(args.checkpoint, channels=NN_CHANNEL_WIDTH,
                       num_blocks=NN_NUM_RES_BLOCKS, device=device)
    net.to(device).eval()

    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True,
                                text=True).stdout.strip()
    except Exception:
        commit = None
    meta = dict(vars(args))
    meta.update(git_commit=commit, written_at=time.strftime("%Y-%m-%d %H:%M:%S"),
                c_puct=MCTS_C_PUCT, subset_games=[r["game"] for r in subset])
    # keep the first run's manifest; a later invocation (resume, extension) gets its own
    man = os.path.join(args.out, "manifest.json")
    if os.path.exists(man):
        man = os.path.join(args.out, "manifest-%s.json" % time.strftime("%Y%m%d-%H%M%S"))
    with open(man, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)

    t0 = time.time()
    n_new = repro_bad = 0
    total = len(subset) * len(configs) - len(done)
    for r in subset:
        gi, ply = r["game"], r["ply"]
        todo = [c for c in configs if (gi, c) not in done]
        if not todo:
            continue
        board = Board()
        for mv in games[gi].moves[:ply]:
            board.apply_move(*mv)
        if board_to_fen(board) != r["fen"]:
            print(f"  FEN mismatch at game {gi}; skipped", flush=True)
            continue
        full_rank = {m: i + 1 for i, (m, _) in enumerate(r["net_topk"])}
        for cfg in todo:
            parts = cfg.split(":")
            patch = Patch(parts[1], np.random.default_rng(gi),
                          float(parts[2]) if len(parts) > 2 else None)
            ts = time.time()
            chosen, visits = search(board, net, args.simulations, MCTS_C_PUCT, patch)
            secs = time.time() - ts
            mv = move_to_ucci(action_space.index_to_move(chosen))
            vis = {move_to_ucci(action_space.index_to_move(a)): v for a, v in visits.items()}
            rec = {
                "game": gi, "config": cfg, "move": mv,
                "rank_in_full_prior": full_rank.get(mv),  # None: beyond the stored top-50
                "top_visits": sorted(vis.items(), key=lambda kv: -kv[1])[:5],
                "terminal_seen": patch.terminal_seen,
                "n_eval": patch.n_eval,
                "secs": round(secs, 3),
            }
            if cfg == "value:net":
                rec["reproduces_stored_mcts"] = mv == r["mcts"]
                repro_bad += mv != r["mcts"]
            with open(rec_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec) + "\n")
            n_new += 1
        if n_new and (n_new // len(configs)) % 20 == 0:
            el = time.time() - t0
            print("  %d/%d records  %.0fs, ~%.0f min left  (value:net not reproducing stored move: %d)"
                  % (n_new, total, el, (total - n_new) * el / n_new / 60, repro_bad), flush=True)

    print("wrote %d records in %.0fs; value:net mismatches with stored MCTS move: %d"
          % (n_new, time.time() - t0, repro_bad))
    return 0


if __name__ == "__main__":
    sys.exit(main())
