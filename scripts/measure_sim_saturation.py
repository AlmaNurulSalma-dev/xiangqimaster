"""Experiment B1: more simulations must saturate.

The claim under test
--------------------
If search only reweights the network's prior, then once the reweighting has
converged, extra search has nothing left to reorder. Approval of search's move
should rise with the simulation count and then flatten, and the prior rank of
the chosen move should stop moving. If approval keeps climbing at 800, the
mechanism is wrong (brief, section 3, B1).

How the counts are measured: one search, snapshotted
----------------------------------------------------
`run_mcts` is deterministic without root noise, and nothing in it depends on
`n_simulations` except the length of its loop. The tree after 25 simulations
of an 800-simulation search is therefore the tree a 25-simulation search ends
with. This script runs the same steps as `run_mcts` (root expansion, then
`_simulate` in a loop, both taken from `src.agents.mcts`, nothing edited) and
reads the root's visit counts at 25, 50, 100, 200, 400 and 800. The move at each
count is the first argmax of visits, as `MCTSAgent.select_move` chooses it.

Two checks guard the shortcut:
- the 400 snapshot must reproduce the MCTS move stored in
  `results/pass_at_k/positions.jsonl` (searched there by a separate run);
- ``--verify-every k`` reruns `run_mcts` itself at every count on every k-th
  position and records whether its move equals the snapshot's.

No engine is run: approval is read from the stored per-move engine scores.
Nothing is trained, nothing is added to `results/league/`.

Usage::

    set PYTHONPATH=.
    <venv-python> scripts/measure_sim_saturation.py --positions 500 --resume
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

DEFAULT_COUNTS = (25, 50, 100, 200, 400, 800)


def ucci(a: int) -> str:
    return move_to_ucci(action_space.index_to_move(a))


def snapshot(root) -> dict:
    counts = mcts_mod.visit_count_policy(root)
    actions = list(counts)
    visits = np.array([counts[a] for a in actions], dtype=float)
    chosen = int(actions[int(np.argmax(visits))])  # as MCTSAgent.select_move
    total = visits.sum()
    order = np.argsort(-visits, kind="stable")[:5]
    return {
        "move": ucci(chosen),
        "top_share": float(visits.max() / total) if total else None,
        "n_visited": int((visits > 0).sum()),
        "q_chosen_child_pov": float(root.children[chosen].value()),
        "top_visits": [[ucci(actions[i]), int(visits[i])] for i in order],
    }


def search_with_snapshots(board, net, counts, c_puct) -> dict[int, dict]:
    """The steps of `mcts_mod.run_mcts` (no noise), read at each count."""
    root = mcts_mod.Node(prior=0.0)
    legal = mcts_mod.generate_legal_moves(board)
    priors, _ = mcts_mod._evaluate(net, board, legal)
    for action, prior in priors.items():
        root.children[action] = mcts_mod.Node(prior)
    out = {}
    want = set(counts)
    for i in range(1, max(counts) + 1):
        mcts_mod._simulate(root, board, net, c_puct)
        if i in want:
            out[i] = snapshot(root)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="results/pass_at_k/positions.jsonl")
    ap.add_argument("--splits", default="data/splits_dedup")
    ap.add_argument("--checkpoint", default="results/checkpoints/il_dedup_phase1.pt")
    ap.add_argument("--positions", type=int, default=500)
    ap.add_argument("--subset-seed", type=int, default=0)
    ap.add_argument("--counts", default=",".join(map(str, DEFAULT_COUNTS)))
    ap.add_argument("--verify-every", type=int, default=25,
                    help="rerun run_mcts at every count on every k-th position (0: never)")
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--out", default="results/sim_saturation")
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    counts = sorted(int(c) for c in args.counts.split(","))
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
        print(f"resuming: {len(done)} positions already present")
    elif os.path.exists(rec_path) and os.path.getsize(rec_path) > 0:
        print("output exists; pass --resume or choose another --out")
        return 2

    src = [json.loads(l) for l in open(args.src, encoding="utf-8") if l.strip()]
    # same seeded subset as B3 (scripts/measure_degraded_prior.py)
    idx = sorted(random.Random(args.subset_seed).sample(range(len(src)), min(args.positions, len(src))))
    subset = [src[i] for i in idx]
    print(f"{len(subset)} of {len(src)} positions (subset seed {args.subset_seed}); counts {counts}")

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
                c_puct=MCTS_C_PUCT, counts_parsed=counts,
                subset_games=[r["game"] for r in subset])
    # keep the first run's manifest; a later invocation (resume, extension) gets its own
    man = os.path.join(args.out, "manifest.json")
    if os.path.exists(man):
        man = os.path.join(args.out, "manifest-%s.json" % time.strftime("%Y%m%d-%H%M%S"))
    with open(man, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)

    t0 = time.time()
    n_new = repro_bad = verify_bad = verify_n = 0
    total = sum(1 for r in subset if r["game"] not in done)
    for pos_i, r in enumerate(subset):
        gi, ply = r["game"], r["ply"]
        if gi in done:
            continue
        board = Board()
        for mv in games[gi].moves[:ply]:
            board.apply_move(*mv)
        if board_to_fen(board) != r["fen"]:
            print(f"  FEN mismatch at game {gi}; skipped", flush=True)
            continue
        full_rank = {m: i + 1 for i, (m, _) in enumerate(r["net_topk"])}
        ts = time.time()
        snaps = search_with_snapshots(board, net, counts, MCTS_C_PUCT)
        secs = time.time() - ts
        for n, s in snaps.items():
            s["rank_in_full_prior"] = full_rank.get(s["move"])  # None: beyond stored top-50
        rec = {"game": gi, "snapshots": {str(n): s for n, s in snaps.items()},
               "secs": round(secs, 3)}
        if 400 in snaps:
            rec["reproduces_stored_mcts_at_400"] = snaps[400]["move"] == r["mcts"]
            repro_bad += snaps[400]["move"] != r["mcts"]
        if args.verify_every and pos_i % args.verify_every == 0:
            ver = {}
            for n in counts:
                root = mcts_mod.run_mcts(board, net, n_simulations=n, c_puct=MCTS_C_PUCT)
                c = mcts_mod.visit_count_policy(root)
                acts = list(c)
                mv = ucci(int(acts[int(np.argmax([c[a] for a in acts]))]))
                ver[str(n)] = mv == snaps[n]["move"]
                verify_n += 1
                verify_bad += mv != snaps[n]["move"]
            rec["run_mcts_matches_snapshot"] = ver
        with open(rec_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
        n_new += 1
        if n_new % 10 == 0:
            el = time.time() - t0
            print("  %d/%d positions  %.0fs, ~%.0f min left  (400 != stored: %d; run_mcts != snapshot: %d of %d)"
                  % (n_new, total, el, (total - n_new) * el / n_new / 60,
                     repro_bad, verify_bad, verify_n), flush=True)

    print("wrote %d positions in %.0fs; 400 != stored MCTS: %d; run_mcts != snapshot: %d of %d"
          % (n_new, time.time() - t0, repro_bad, verify_bad, verify_n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
