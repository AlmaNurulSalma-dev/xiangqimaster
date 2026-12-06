"""Move-level pass@k: does search add skill, or reweight what the net proposes?

The question
------------
At this scale every lever on the network was flat and only tree search at
decision time moved playing strength, which leaves two explanations: search
*adds* skill the network lacks, or it only *selects* better among moves the
network already ranks highly. This measures which.

Design, and the confound it avoids
----------------------------------
The obvious comparison -- the trained MCTS agent against the imitation agent --
is confounded: `mcts_agent3_v2` was warm-started from the imitation checkpoint
and **then trained further**, and the two checkpoints' first convolution
differs, so "the same network with and without search" is false of it. This
script therefore runs MCTS over the **frozen** imitation network, which
`MCTSAgent` supports at no training cost. The trained agent answers a different
question and is not used here.

What is recorded, and why it is recorded rather than summarised
---------------------------------------------------------------
One JSON line per position, holding the engine's score for *every* legal move,
the network's top-50 policy moves with their probabilities, and the move MCTS
played. pass@k at any k, for any centipawn margin, is then a pure function of
that file. The margin is a free parameter -- a generous one passes everything,
a strict one nothing -- so it must be reported as a curve, and that is only
possible if the raw scores are kept. The engine search is also 95% of the cost;
re-running it to try another margin would be waste.

Sampling: one position per game
-------------------------------
Positions within a game are strongly dependent -- the same material, the same
plan, often the same tactical motif. Taking 50 positions from 40 games would
give 2,000 numbers with nothing like 2,000 positions' worth of information, and
the confidence interval would be overstated. That error has already been made
once in this project (a 100-game match that was two games replayed fifty times
each), so here each sampled position comes from a **distinct game**, at a ply
drawn from a seeded RNG.

Verifier
--------
Pikafish with MultiPV set above any xiangqi position's legal move count, so one
search scores every root move. Validated against two independent constraints:
the scored move set must equal this project's own legal-move generator (a
different code path entirely), and the best move must agree with a plain search
of the same depth. Disagreement on the latter is possible and not a defect --
MultiPV disables root pruning, so a full-width search may order moves
differently -- but it is counted and reported.

Resumable, because the laptop dies
----------------------------------
Each position is appended as it finishes and `--resume` skips the ones already
in the file. Ctrl+C in the window; do not close it.

Usage::

    set PYTHONPATH=.
    <venv-python> scripts/measure_pass_at_k.py --positions 2000 --resume
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import torch

from src.agents.mcts_agent import MCTSAgent
from src.data.pipeline import load_split_jsonl
from src.environment import action_space, encoder
from src.environment.board import Board
from src.environment.elephanteye import (ElephantEyeEngine, board_to_fen,
                                         move_to_ucci)
from src.training.imitation import load_network
from src.utils.config import NN_CHANNEL_WIDTH, NN_NUM_RES_BLOCKS

EXE = os.path.join("engines", "pikafish", "extracted",
                   "Pikafish-Windows-x86-64-universal.exe")
TOPK_STORED = 50          # the largest k the design asks for
MIN_PLY, MAX_PLY = 10, 160  # skip book-opening and very long tails


def softmax_masked(logits: np.ndarray, mask: np.ndarray) -> np.ndarray:
    z = np.where(mask, logits, -np.inf)
    z = z - z.max()
    e = np.exp(z)
    return e / e.sum()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--splits", default="data/splits_dedup")
    ap.add_argument("--checkpoint", default="results/checkpoints/il_dedup_phase1.pt")
    ap.add_argument("--positions", type=int, default=2000)
    ap.add_argument("--engine-depth", type=int, default=12)
    ap.add_argument("--multipv", type=int, default=128)
    ap.add_argument("--simulations", type=int, default=400)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--out", default="results/pass_at_k")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--engine-exe", default=EXE)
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

    games = load_split_jsonl(os.path.join(args.splits, "test.jsonl"))
    print(f"{len(games)} test games loaded from {args.splits}")

    device = torch.device(args.device)
    net = load_network(args.checkpoint, channels=NN_CHANNEL_WIDTH,
                       num_blocks=NN_NUM_RES_BLOCKS, device=device)
    net.to(device).eval()
    mcts = MCTSAgent(net, n_simulations=args.simulations, deterministic=True)

    exe = os.path.abspath(args.engine_exe)
    if not os.path.exists(exe):
        print(f"engine not found at {exe}", file=sys.stderr)
        return 1
    eng = ElephantEyeEngine([exe], depth=args.engine_depth, protocol="uci",
                            cwd=os.path.dirname(exe)).start()

    # one position per game, ply chosen by a seeded RNG so the sample is a
    # property of --seed and not of the order the loop happens to run in
    rng = random.Random(args.seed)
    plan: list[tuple[int, int]] = []
    for gi, g in enumerate(games):
        n = len(g.moves)
        if n <= MIN_PLY + 1:
            continue
        plan.append((gi, rng.randrange(MIN_PLY, min(n, MAX_PLY))))
        if len(plan) >= args.positions:
            break

    meta = dict(vars(args))
    meta["positions_planned"] = len(plan)
    with open(os.path.join(args.out, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)

    t0 = time.time()
    n_new = legal_mismatch = best_disagree = 0
    for gi, ply in plan:
        if gi in done:
            continue
        board = Board()
        for mv in games[gi].moves[:ply]:
            board.apply_move(*mv)
        human = games[gi].moves[ply]
        mask = action_space.legal_mask(board)
        if not mask.any():
            continue

        scores = eng.analyse_multipv(board, depth=args.engine_depth,
                                     multipv=args.multipv)
        ours = {move_to_ucci(action_space.index_to_move(int(i))): int(i)
                for i in np.nonzero(mask)[0]}
        if set(ours) != set(scores):
            legal_mismatch += 1
        _, _, plain_best = eng.analyse(board, depth=args.engine_depth)
        eng_best = max(scores, key=scores.get) if scores else None
        if plain_best is not None and eng_best is not None \
                and move_to_ucci(plain_best) != eng_best:
            best_disagree += 1

        x = torch.from_numpy(encoder.encode(board)[None]).to(device).float()
        with torch.no_grad():
            logits, _ = net(x)
        probs = softmax_masked(logits[0].cpu().numpy().astype(np.float64), mask)
        order = np.argsort(-probs)[:TOPK_STORED]
        topk = [[move_to_ucci(action_space.index_to_move(int(i))),
                 round(float(probs[i]), 6)] for i in order if mask[i]]

        mcts_idx = mcts.select_move(board, mask)
        mcts_ucci = move_to_ucci(action_space.index_to_move(int(mcts_idx)))
        full_order = list(np.argsort(-probs))
        mcts_rank = full_order.index(int(mcts_idx)) + 1

        rec = {
            "game": gi, "ply": ply, "fen": board_to_fen(board),
            "n_legal": int(mask.sum()),
            "engine_scores": scores,
            "engine_best": eng_best,
            "plain_best": move_to_ucci(plain_best) if plain_best else None,
            "net_topk": topk,
            "human": move_to_ucci(human),
            "mcts": mcts_ucci,
            "mcts_rank_in_policy": mcts_rank,
            "mcts_policy_prob": round(float(probs[int(mcts_idx)]), 6),
        }
        with open(rec_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
        n_new += 1
        if n_new % 25 == 0:
            el = time.time() - t0
            left = (len(plan) - len(done) - n_new) * el / n_new
            print("  %d/%d  %.0fs elapsed, ~%.0f min left  "
                  "(legal mismatches %d, best-move disagreements %d)"
                  % (n_new, len(plan) - len(done), el, left / 60,
                     legal_mismatch, best_disagree), flush=True)

    eng.close()
    print("wrote %d new positions to %s in %.0fs" % (n_new, rec_path, time.time() - t0))
    print("legal-set mismatches: %d of %d" % (legal_mismatch, n_new))
    print("MultiPV vs plain best-move disagreements: %d of %d" % (best_disagree, n_new))
    return 0


if __name__ == "__main__":
    sys.exit(main())
