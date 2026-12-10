"""Experiment F: the negative control for search-as-reweighting.

The finding it can kill
-----------------------
`measure_pass_at_k.py` found the move MCTS plays inside the imitation network's
top-10 in ~95% of positions. That may say nothing about search: good moves are
concentrated, so *any* competent agent's move might sit inside the network's
top-10. This script locates other agents' moves in the **same** network's
ranking, on the **same** positions, so the coverage numbers can be read against
something.

Arms
----
- ``minimax_d3``  -- alpha-beta, material evaluation, built exactly as the league
  builds it (`MinimaxAgent(depth=3)`, no rng, so ties go by generation order).
  Shares no weights with the network: the decisive control.
- ``distill_big`` -- `NeuralAgent` over `distill_big.pt`, greedy, as in the league.
  A different network trained on engine targets; shares no weights, but shares an
  architecture and a training input distribution.
- ``random``      -- one uniform legal move per position, seeded by the game index
  so a position's draw does not depend on the order positions are processed in.
  Its expectation is also computable exactly (rank uniform on 1..n_legal), which
  the analysis uses as a second source for the sampled arm.

Two further references cost nothing because they are already in
`positions.jsonl`: the human move and Pikafish's best move. They are analysed but
are not controls in the brief's sense -- the network was trained on human moves.

What is not re-done
-------------------
The engine scores for every legal move are read from `positions.jsonl`. No engine
is started. The network's policy is recomputed from the reconstructed board, and
that recomputation is **checked** against the stored record: the stored top-50
must match, and the stored MCTS rank must be reproduced from the recomputed
ranking. A mismatch is counted and recorded per position, not hidden.

Resumable. One line per position appended to ``<out>/positions.jsonl``, keyed by
game index. Positions recorded by the pass@k run after this one finishes are
picked up by running again with ``--resume``.

Usage::

    set PYTHONPATH=.
    <venv-python> scripts/measure_negative_control.py --resume
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import torch

from src.agents.minimax_agent import MinimaxAgent
from src.agents.neural_agent import NeuralAgent
from src.data.pipeline import load_split_jsonl
from src.environment import action_space, encoder
from src.environment.board import Board
from src.environment.elephanteye import board_to_fen, move_to_ucci
from src.training.imitation import load_network
from src.utils.config import NN_CHANNEL_WIDTH, NN_NUM_RES_BLOCKS

from scripts.run_joint_round_robin import _network  # the league's own loader


def softmax_masked(logits: np.ndarray, mask: np.ndarray) -> np.ndarray:
    # identical to measure_pass_at_k.softmax_masked, so the ranking is the same
    z = np.where(mask, logits, -np.inf)
    z = z - z.max()
    e = np.exp(z)
    return e / e.sum()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="results/pass_at_k/positions.jsonl")
    ap.add_argument("--splits", default="data/splits_dedup")
    ap.add_argument("--checkpoint", default="results/checkpoints/il_dedup_phase1.pt")
    ap.add_argument("--distill", default="results/checkpoints/distill_big.pt")
    ap.add_argument("--minimax-depth", type=int, default=3)
    ap.add_argument("--random-seed-base", type=int, default=0)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--out", default="results/negative_control")
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    rec_path = os.path.join(args.out, "positions.jsonl")
    done: set[int] = set()
    if args.resume and os.path.exists(rec_path):
        with open(rec_path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    done.add(json.loads(line)["game"])
                except Exception:
                    pass
        print(f"resuming: {len(done)} positions already recorded")

    src = []
    with open(args.src, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                src.append(json.loads(line))
            except json.JSONDecodeError:
                # the pass@k run may be mid-write on its last line
                print("  skipping an unparsable line in the source (in progress?)")
    print(f"{len(src)} source positions in {args.src}")

    games = load_split_jsonl(os.path.join(args.splits, "test.jsonl"))
    device = torch.device(args.device)
    net = load_network(args.checkpoint, channels=NN_CHANNEL_WIDTH,
                       num_blocks=NN_NUM_RES_BLOCKS, device=device)
    net.to(device).eval()
    minimax = MinimaxAgent(depth=args.minimax_depth, name=f"minimax_d{args.minimax_depth}")
    distill = NeuralAgent(_network(args.distill, args.device), name="distill_big",
                          device=args.device)

    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True,
                                text=True).stdout.strip()
    except Exception:
        commit = None
    meta = dict(vars(args))
    meta["git_commit"] = commit
    meta["written_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    meta["arms"] = {
        "minimax_d3": "MinimaxAgent(depth=3), rng=None, as in run_joint_round_robin.py",
        "distill_big": "NeuralAgent(distill_big.pt), deterministic=True, as in the league",
        "random": "np.random.default_rng(random_seed_base + game).choice(legal indices)",
    }
    with open(os.path.join(args.out, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)

    t0 = time.time()
    n_new = fen_mismatch = topk_mismatch = mcts_rank_mismatch = 0
    todo = [r for r in src if r["game"] not in done]
    for r in todo:
        gi, ply = r["game"], r["ply"]
        board = Board()
        for mv in games[gi].moves[:ply]:
            board.apply_move(*mv)
        mask = action_space.legal_mask(board)
        fen_ok = board_to_fen(board) == r["fen"]
        fen_mismatch += not fen_ok

        x = torch.from_numpy(encoder.encode(board)[None]).to(device).float()
        with torch.no_grad():
            logits, _ = net(x)
        probs = softmax_masked(logits[0].cpu().numpy().astype(np.float64), mask)
        full_order = [int(i) for i in np.argsort(-probs)]
        rank_of = {move_to_ucci(action_space.index_to_move(i)): k + 1
                   for k, i in enumerate(full_order) if mask[i]}
        prob_of = {move_to_ucci(action_space.index_to_move(i)): float(probs[i])
                   for i in np.nonzero(mask)[0]}

        # second source: the stored record must be reproduced
        stored_top = [m for m, _ in r["net_topk"]]
        recomputed_top = [m for m, _ in sorted(rank_of.items(), key=lambda kv: kv[1])][:len(stored_top)]
        topk_ok = stored_top == recomputed_top
        topk_mismatch += not topk_ok
        mcts_ok = rank_of.get(r["mcts"]) == r["mcts_rank_in_policy"]
        mcts_rank_mismatch += not mcts_ok

        legal_idx = np.nonzero(mask)[0]
        rnd_idx = int(np.random.default_rng(args.random_seed_base + gi).choice(legal_idx))
        t_mm = time.time()
        mm_idx = int(minimax.select_move(board, mask))
        mm_secs = time.time() - t_mm
        ds_idx = int(distill.select_move(board, mask))

        moves = {
            "minimax_d3": move_to_ucci(action_space.index_to_move(mm_idx)),
            "distill_big": move_to_ucci(action_space.index_to_move(ds_idx)),
            "random": move_to_ucci(action_space.index_to_move(rnd_idx)),
            "human": r["human"],
            "engine_best": r["engine_best"],
            "mcts": r["mcts"],
            "net_top1": stored_top[0],
        }
        rec = {
            "game": gi, "ply": ply, "n_legal": int(mask.sum()),
            "fen_ok": fen_ok, "topk_reproduced": topk_ok, "mcts_rank_reproduced": mcts_ok,
            "moves": moves,
            "rank": {a: rank_of.get(m) for a, m in moves.items()},
            "prob": {a: (round(prob_of[m], 6) if m in prob_of else None)
                     for a, m in moves.items()},
            "minimax_secs": round(mm_secs, 3),
        }
        with open(rec_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
        n_new += 1
        if n_new % 25 == 0:
            el = time.time() - t0
            print("  %d/%d  %.0fs, ~%.0f min left  (fen %d, top-k %d, mcts-rank %d mismatches)"
                  % (n_new, len(todo), el, (len(todo) - n_new) * el / n_new / 60,
                     fen_mismatch, topk_mismatch, mcts_rank_mismatch), flush=True)

    print("wrote %d new positions to %s in %.0fs" % (n_new, rec_path, time.time() - t0))
    print("fen mismatches %d, stored top-k not reproduced %d, stored mcts rank not reproduced %d"
          % (fen_mismatch, topk_mismatch, mcts_rank_mismatch))
    return 0


if __name__ == "__main__":
    sys.exit(main())
