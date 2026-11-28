"""Compare two Policy-Value checkpoints on one position set, PAIRED by game.

Why this exists. Two accuracy numbers measured on the same positions are not
two independent samples, and the positions themselves are not independent of
each other: they come in games, and a model that misreads one opening will
misread the thirty positions that follow it. Quoting a difference of a few
tenths of a point with a confidence interval computed from the POSITION count
overstates it by an unknown factor, because the effective sample size is
closer to the number of GAMES.

So this script does two things an ordinary evaluation cannot:

* it scores both networks on the SAME encoded position in the same batch, so
  the comparison is exactly paired and no difference can come from the two
  runs having seen different data;
* it keeps per-game tallies, so the difference can be resampled over games
  (a cluster bootstrap) rather than over positions.

It deliberately reports the naive position-level interval next to the clustered
one. The gap between them is the point: it is how much a per-position interval
would have exaggerated the result.

Usage::

    <venv-python> -m scripts.paired_model_comparison \
        --test <path-to>/test.jsonl \
        --checkpoint-a results/checkpoints/il_agent2_phase1.pt \
        --checkpoint-b results/checkpoints/il_dedup_phase1.pt \
        --device cuda --out results/paired_dedup

Writes ``per_game.csv`` (one row per game, the raw material for any other test)
and ``summary.json``.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import torch

from src.data.pipeline import load_split_jsonl
from src.environment import action_space, encoder
from src.environment.board import Board
from src.training.imitation import load_network
from src.utils.config import NN_CHANNEL_WIDTH, NN_NUM_RES_BLOCKS


def score_positions(games, net_a, net_b, device, batch_size):
    """Per-game correct counts for both nets on identical positions.

    Returns an (n_games, 5) int array: positions, a_top1, b_top1, a_top1m,
    b_top1m. Both networks see the same encoded tensor in the same forward
    pass, so a difference can only come from the weights.
    """
    n = len(games)
    tally = np.zeros((n, 5), dtype=np.int64)
    buf_x, buf_a, buf_m, buf_g = [], [], [], []
    t0 = time.time()

    def flush():
        if not buf_x:
            return
        x = torch.from_numpy(np.stack(buf_x)).to(device).float()
        with torch.no_grad():
            la, _ = net_a(x)
            lb, _ = net_b(x)
        la = la.cpu().numpy()
        lb = lb.cpu().numpy()
        for i, (act, mask, gi) in enumerate(zip(buf_a, buf_m, buf_g)):
            tally[gi, 0] += 1
            for col, lg in ((1, la[i]), (2, lb[i])):
                if int(np.argmax(lg)) == act:
                    tally[gi, col] += 1
            for col, lg in ((3, la[i]), (4, lb[i])):
                if int(np.argmax(np.where(mask, lg, -1e9))) == act:
                    tally[gi, col] += 1
        buf_x.clear(); buf_a.clear(); buf_m.clear(); buf_g.clear()

    for gi, game in enumerate(games):
        board = Board()
        for move in game.moves:
            buf_x.append(encoder.encode(board))
            buf_a.append(action_space.move_to_index(move))
            buf_m.append(action_space.legal_mask(board))
            buf_g.append(gi)
            if len(buf_x) >= batch_size:
                flush()
            board.apply_move(*move)
        if (gi + 1) % 250 == 0:
            print(f"  {gi + 1}/{n} games, {tally[:, 0].sum()} positions, "
                  f"{time.time() - t0:.0f}s", flush=True)
    flush()
    return tally


def cluster_bootstrap(correct_a, correct_b, n_pos, reps, rng):
    """Resample GAMES with replacement; return the difference distribution.

    Each draw rebuilds both accuracies from the same resampled games, so the
    pairing survives the resampling -- that is what makes the interval narrow
    despite the per-game accuracies themselves being very variable.
    """
    n = len(n_pos)
    out = np.empty(reps)
    for r in range(reps):
        idx = rng.integers(0, n, size=n)
        tot = n_pos[idx].sum()
        out[r] = (correct_b[idx].sum() - correct_a[idx].sum()) / tot
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", required=True, help="JSONL of games to score")
    ap.add_argument("--checkpoint-a", required=True)
    ap.add_argument("--checkpoint-b", required=True)
    ap.add_argument("--channels", type=int, default=NN_CHANNEL_WIDTH)
    ap.add_argument("--num-blocks", type=int, default=NN_NUM_RES_BLOCKS)
    ap.add_argument("--limit-games", type=int, default=0)
    ap.add_argument("--batch-size", type=int, default=512)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--reps", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    games = load_split_jsonl(args.test)
    if args.limit_games:
        games = games[: args.limit_games]
    print(f"{len(games)} games from {args.test}", flush=True)

    device = torch.device(args.device)
    kw = dict(channels=args.channels, num_blocks=args.num_blocks, device=device)
    net_a = load_network(args.checkpoint_a, **kw).to(device).eval()
    net_b = load_network(args.checkpoint_b, **kw).to(device).eval()
    print(f"A = {args.checkpoint_a}\nB = {args.checkpoint_b}", flush=True)

    tally = score_positions(games, net_a, net_b, device, args.batch_size)
    n_pos = tally[:, 0]
    keep = n_pos > 0
    if not keep.all():
        print(f"dropping {int((~keep).sum())} game(s) with no positions")
        tally, n_pos = tally[keep], n_pos[keep]

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "per_game.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["positions", "a_top1", "b_top1", "a_top1m", "b_top1m"])
        w.writerows(tally.tolist())

    total = int(n_pos.sum())
    rng = np.random.default_rng(args.seed)
    summary = {"games": int(len(n_pos)), "positions": total,
               "checkpoint_a": args.checkpoint_a,
               "checkpoint_b": args.checkpoint_b,
               "bootstrap_reps": args.reps, "seed": args.seed,
               "metrics": {}}

    for label, ca, cb in (("top1_unmasked", tally[:, 1], tally[:, 2]),
                          ("top1_masked", tally[:, 3], tally[:, 4])):
        acc_a, acc_b = ca.sum() / total, cb.sum() / total
        diff = acc_b - acc_a
        boot = cluster_bootstrap(ca, cb, n_pos, args.reps, rng)
        lo, hi = np.percentile(boot, [2.5, 97.5])
        # The naive interval: positions treated as independent, which is the
        # assumption this script exists to avoid. Reported only for contrast.
        disagree = int(np.abs(cb - ca).sum())  # upper bound on discordant pairs
        se_naive = np.sqrt(max(disagree, 1)) / total
        summary["metrics"][label] = {
            "acc_a": round(float(acc_a), 6), "acc_b": round(float(acc_b), 6),
            "diff_pp": round(float(diff) * 100, 4),
            "ci95_pp": [round(float(lo) * 100, 4), round(float(hi) * 100, 4)],
            "p_two_sided": round(float(2 * min((boot <= 0).mean(),
                                               (boot >= 0).mean())), 5),
            "naive_se_pp_for_contrast": round(float(se_naive) * 100, 4),
        }
        m = summary["metrics"][label]
        print(f"\n{label}")
        print(f"  A {acc_a:.4f}   B {acc_b:.4f}   diff {m['diff_pp']:+.3f} pp")
        print(f"  cluster bootstrap 95% CI over {len(n_pos)} games: "
              f"[{m['ci95_pp'][0]:+.3f}, {m['ci95_pp'][1]:+.3f}] pp")
        print(f"  two-sided bootstrap p = {m['p_two_sided']:.4f}")
        print(f"  (a per-position SE would have been "
              f"~{m['naive_se_pp_for_contrast']:.3f} pp -- not used)")

    with open(os.path.join(args.out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\nwrote {args.out}/per_game.csv and summary.json")


if __name__ == "__main__":
    main()
