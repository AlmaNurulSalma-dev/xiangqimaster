"""Experiment B3: degrade the prior, and see whether search can rescue it.

The claim under test
--------------------
Search-as-reweighting says search selects better *within* the network's own
ranking. If so, it cannot rescue what the prior does not rank: truncate the
policy to its top m and search's approval should fall to what those m moves
allow, and positions where none of the top m is approved should stay lost.
Flatten the prior to uniform (T = infinity) and what remains is what the value
head and the tree contribute by themselves.

Why truncation is a real test here, not true by construction
------------------------------------------------------------
`src/agents/mcts.py` keeps every legal move as a child, whatever its prior, and
scores an unvisited child at Q = 0. A move whose prior is zero therefore gets no
exploration bonus but can still be selected once the visited moves start to look
bad (Q < 0). Search *can* reach outside a truncated prior; this measures whether
it does, and whether it pays when it does.

How the prior is degraded
-------------------------
`MCTSAgent` and `mcts.py` are not edited. In this process only, the module-level
`src.agents.mcts._evaluate` is replaced by a version that calls the original and
then transforms the priors over **legal** moves:

- ``trunc:m``  keep the m highest priors, renormalise, set the rest to 0;
- ``temp:T``   p -> p^(1/T), renormalised; ``temp:inf`` is uniform over legal moves.

``scope=all`` applies the transform at every node of the tree, so search runs
over a degraded network. ``scope=root`` applies it at the root only, so the
subtrees are searched with the full prior: that gives search the best chance to
find a good move outside the root's top m, and is the harder test for the claim.

The move is chosen exactly as `MCTSAgent.select_move` chooses it
(`run_mcts`, then the first argmax of root visit counts). The ``trunc:all``
config is the unmodified search, and it must reproduce the move stored in
`results/pass_at_k/positions.jsonl`; that is the second-source check.

No engine is run: approval is read from the stored per-move engine scores.
Nothing is trained, nothing is added to `results/league/`.

Usage::

    set PYTHONPATH=.
    <venv-python> scripts/measure_degraded_prior.py --positions 500 --resume
"""
from __future__ import annotations

import argparse
import json
import math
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

DEFAULT_CONFIGS = ("trunc:all,scope:all",
                   "trunc:1,scope:all", "trunc:3,scope:all", "trunc:5,scope:all",
                   "trunc:10,scope:all", "trunc:20,scope:all",
                   "temp:2,scope:all", "temp:4,scope:all", "temp:inf,scope:all",
                   "trunc:1,scope:root", "trunc:3,scope:root", "trunc:5,scope:root",
                   "trunc:10,scope:root")

_ORIG_EVALUATE = mcts_mod._evaluate


def parse_config(s: str) -> dict:
    d = dict(part.split(":") for part in s.split(","))
    kind = "trunc" if "trunc" in d else "temp"
    raw = d[kind]
    val = math.inf if raw in ("all", "inf") else float(raw)
    return {"name": s, "kind": kind, "value": val, "scope": d.get("scope", "all")}


def transform(priors: dict[int, float], cfg: dict) -> dict[int, float]:
    acts = list(priors)
    p = np.array([priors[a] for a in acts], dtype=np.float64)
    if cfg["kind"] == "trunc":
        if math.isinf(cfg["value"]) or cfg["value"] >= len(p):
            return priors
        m = int(cfg["value"])
        keep = np.argsort(-p, kind="stable")[:m]
        q = np.zeros_like(p)
        q[keep] = p[keep]
    else:
        T = cfg["value"]
        if math.isinf(T):
            q = np.ones_like(p)
        elif T == 1:
            return priors
        else:
            q = np.power(np.maximum(p, 1e-300), 1.0 / T)
    q = q / q.sum()
    return {a: float(v) for a, v in zip(acts, q)}


class Patch:
    """Installs the degraded `_evaluate` for one config; tracks the root call."""

    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.root_pending = False
        self.root_priors: dict[int, float] | None = None

    def evaluate(self, network, board, legal_moves):
        priors, value = _ORIG_EVALUATE(network, board, legal_moves)
        is_root = self.root_pending
        self.root_pending = False
        if self.cfg["scope"] == "all" or is_root:
            priors = transform(priors, self.cfg)
        if is_root:
            self.root_priors = priors
        return priors, value


def search(board, net, n_sim, c_puct, patch: Patch):
    patch.root_pending = True
    mcts_mod._evaluate = patch.evaluate
    try:
        root = mcts_mod.run_mcts(board, net, n_simulations=n_sim, c_puct=c_puct)
    finally:
        mcts_mod._evaluate = _ORIG_EVALUATE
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
    ap.add_argument("--out", default="results/degraded_prior")
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    configs = [parse_config(s) for s in args.configs.split(";") if s.strip()]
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

    src = [json.loads(l) for l in open(args.src, encoding="utf-8") if l.strip()]
    # a seeded subset, so it does not depend on the order of the test split
    idx = sorted(random.Random(args.subset_seed).sample(range(len(src)), min(args.positions, len(src))))
    subset = [src[i] for i in idx]
    print(f"{len(subset)} of {len(src)} positions (subset seed {args.subset_seed}); "
          f"{len(configs)} configs")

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
                c_puct=MCTS_C_PUCT, subset_games=[r["game"] for r in subset],
                configs_parsed=[{**c, "value": str(c["value"])} for c in configs])
    # keep the first run's manifest; a later invocation (resume, extension) gets its own
    man = os.path.join(args.out, "manifest.json")
    if os.path.exists(man):
        man = os.path.join(args.out, "manifest-%s.json" % time.strftime("%Y%m%d-%H%M%S"))
    with open(man, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)

    t0 = time.time()
    n_new = 0
    total = len(subset) * len(configs) - len(done)
    repro_bad = 0
    # position-major order: a crash leaves whole positions, not whole configs
    for r in subset:
        gi, ply = r["game"], r["ply"]
        todo = [c for c in configs if (gi, c["name"]) not in done]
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
            patch = Patch(cfg)
            ts = time.time()
            chosen, visits = search(board, net, args.simulations, MCTS_C_PUCT, patch)
            secs = time.time() - ts
            mv = move_to_ucci(action_space.index_to_move(chosen))
            # the root's degraded prior, as ranks: which moves had prior > 0
            rp = patch.root_priors or {}
            support = {move_to_ucci(action_space.index_to_move(a)) for a, p in rp.items() if p > 0}
            vis_ucci = {move_to_ucci(action_space.index_to_move(a)): v for a, v in visits.items()}
            outside_visits = sum(v for m, v in vis_ucci.items() if m not in support)
            rec = {
                "game": gi, "config": cfg["name"], "move": mv,
                "rank_in_full_prior": full_rank.get(mv),  # None means beyond the stored top-50
                "inside_root_support": mv in support,
                "root_support_size": len(support),
                "root_visits_outside_support": int(outside_visits),
                "root_visits_total": int(sum(vis_ucci.values())),
                "top_visits": sorted(vis_ucci.items(), key=lambda kv: -kv[1])[:5],
                "secs": round(secs, 3),
            }
            if cfg["name"] == "trunc:all,scope:all":
                rec["reproduces_stored_mcts"] = mv == r["mcts"]
                repro_bad += mv != r["mcts"]
            with open(rec_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec) + "\n")
            n_new += 1
        if n_new and (n_new // len(configs)) % 10 == 0:
            el = time.time() - t0
            print("  %d/%d records  %.0fs, ~%.0f min left  (baseline not reproducing stored move: %d)"
                  % (n_new, total, el, (total - n_new) * el / n_new / 60, repro_bad), flush=True)

    print("wrote %d records in %.0fs; baseline mismatches with stored MCTS move: %d"
          % (n_new, time.time() - t0, repro_bad))
    return 0


if __name__ == "__main__":
    sys.exit(main())
