"""Which pieces does a network reach for, compared with the humans it imitates?

For every position in a set of human games this records the piece type the
human actually moved, and the piece type each network would have moved --
argmax over the LEGAL moves, which is how ``NeuralAgent`` really picks. The
difference between those two distributions is the network's own taste.

Each share is split three ways, because the halves turned out to behave
differently and reporting only the total hides that: a network can take cannon
captures as often as a human while almost never manoeuvring the cannon.

* **capture** -- the move takes a piece.
* **arming** -- it takes nothing, but the piece attacks MORE enemy pieces from
  its new square than from its old one. For a cannon this is exactly the
  screen-forming move the finding is about: a cannon only ever attacks through
  exactly one intervening piece, so gaining a target means a screen now stands
  between it and an enemy. The same count applies to every piece, which is what
  makes the classes comparable across them.
* **idle** -- it takes nothing and attacks nothing new: retreats, blocks,
  shuffles, development that has not yet pointed at anything.

"Arming" counts raw targets and says nothing about whether the threat is any
good -- the opponent moves next and may simply answer it. It measures what the
policy was reaching for, not what it achieved.

Two things here are deliberate, and both exist because of mistakes made while
exploring this:

1. **Intervals are bootstrapped over GAMES, not positions.** Positions come in
   games, and a network that misreads an opening misreads the thirty positions
   that follow it, so a per-position interval overstates the precision by an
   unknown factor. The same argument, and the same cluster bootstrap, is in
   ``scripts/paired_model_comparison.py``.

2. **The comparison is paired.** Every draw of the bootstrap rebuilds the human
   share and the network share from the SAME resampled games, so the interval
   is on the difference and not on two independently noisy numbers.

What this does NOT measure: quality. It says which piece each policy would
move, not whether moving it was good.

Usage::

    <venv-python> -m scripts.piece_preference \
        --test <path-to>/test.jsonl \
        --model "IL=results/checkpoints/il_dedup_phase1.pt" \
        --model "distil=results/checkpoints/distill_pikafish.pt" \
        --limit-games 420 --device cuda --out results/piece_preference

Writes ``per_game.csv`` (one row per game/model/piece/class -- the raw material
for any other test) and ``summary.json``.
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
from src.environment.pieces import piece_moves
from src.training.imitation import load_network
from src.utils.config import (
    ADVISOR,
    CANNON,
    CHARIOT,
    ELEPHANT,
    GENERAL,
    HORSE,
    NN_CHANNEL_WIDTH,
    NN_NUM_RES_BLOCKS,
    SOLDIER,
)

#: Printed in this order; the pieces the finding is about come first.
ORDER = [CANNON, CHARIOT, HORSE, SOLDIER, ADVISOR, ELEPHANT, GENERAL]
NAMES = {CANNON: "cannon", CHARIOT: "chariot", HORSE: "horse",
         SOLDIER: "soldier", ADVISOR: "advisor", ELEPHANT: "elephant",
         GENERAL: "general"}
PIECE_INDEX = {p: i for i, p in enumerate(ORDER)}
#: Stored classes, mutually exclusive and exhaustive.
CLASSES = ("capture", "arming", "idle")
#: Printed classes: the three above plus two sums of them.
VIEWS = ("capture", "arming", "idle", "quiet", "all")


def expand_views(x: np.ndarray) -> np.ndarray:
    """Append the derived ``quiet`` and ``all`` columns to a class axis.

    Takes ``(..., 3)`` and returns ``(..., 5)``. ``quiet`` is arming + idle,
    which is the old two-way split, kept so the narrower result can be read
    against the earlier one.
    """
    quiet = x[..., 1:3].sum(axis=-1, keepdims=True)
    everything = x.sum(axis=-1, keepdims=True)
    return np.concatenate([x, quiet, everything], axis=-1)


def parse_models(specs: list[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for spec in specs:
        if "=" not in spec:
            raise SystemExit(f"--model needs LABEL=path, got {spec!r}")
        label, path = spec.split("=", 1)
        label, path = label.strip(), path.strip()
        if label in out:
            raise SystemExit(f"duplicate model label {label!r}")
        if label == "human":
            raise SystemExit("'human' is reserved for the reference distribution")
        out[label] = path
    if not out:
        raise SystemExit("at least one --model is required")
    return out


def _targets(board: Board, row: int, col: int) -> int:
    """How many enemy pieces the piece on ``(row, col)`` can capture."""
    colour = board.color_at(row, col)
    if colour == 0:
        return 0
    return sum(1 for r, c in piece_moves(board, row, col)
               if board.color_at(r, c) == -colour)


def classify(board: Board, index: int) -> tuple[int, int] | None:
    """(piece slot, class) for a move index: 0 capture, 1 arming, 2 idle.

    ``board`` is the position BEFORE the move and is left untouched: the
    arming test runs on a clone.
    """
    fr, fc, tr, tc = action_space.index_to_move(int(index))
    piece = board.type_at(fr, fc)
    slot = PIECE_INDEX.get(piece)
    if slot is None:          # should not happen: a move comes from a piece
        return None
    if board.piece_at(tr, tc) != 0:
        return slot, 0
    before = _targets(board, fr, fc)
    after_board = board.clone()
    after_board.apply_move(fr, fc, tr, tc)
    after = _targets(after_board, tr, tc)
    return slot, 1 if after > before else 2


def score_positions(games, nets: dict[str, torch.nn.Module], device,
                    batch_size: int) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """Per-game move counts for the humans and every network.

    Returns ``(tally, n_pos, labels)`` where ``tally`` has shape
    ``(n_models + 1, n_games, 7, 2)`` and row 0 is the humans. Every network
    sees the same encoded tensor in the same forward pass, so a difference can
    only come from the weights.
    """
    labels = ["human", *nets]
    n = len(games)
    tally = np.zeros((len(labels), n, len(ORDER), len(CLASSES)), dtype=np.int64)
    n_pos = np.zeros(n, dtype=np.int64)

    buf_x: list[np.ndarray] = []
    buf_mask: list[np.ndarray] = []
    buf_board: list[Board] = []
    buf_game: list[int] = []
    buf_human: list[int] = []
    t0 = time.time()

    def flush() -> None:
        if not buf_x:
            return
        x = torch.from_numpy(np.stack(buf_x)).to(device).float()
        with torch.no_grad():
            logits = {lab: net(x)[0].cpu().numpy() for lab, net in nets.items()}
        for i, (snap, gi, human_idx) in enumerate(
                zip(buf_board, buf_game, buf_human)):
            n_pos[gi] += 1
            got = classify(snap, human_idx)
            if got is not None:
                tally[0, gi, got[0], got[1]] += 1
            for row, lab in enumerate(nets, start=1):
                lg = logits[lab][i]
                pick = int(np.argmax(np.where(buf_mask[i], lg, -1e9)))
                got = classify(snap, pick)
                if got is not None:
                    tally[row, gi, got[0], got[1]] += 1
        buf_x.clear(); buf_mask.clear(); buf_board.clear()
        buf_game.clear(); buf_human.clear()

    for gi, game in enumerate(games):
        board = Board()
        for move in game.moves:
            buf_x.append(encoder.encode(board))
            buf_mask.append(action_space.legal_mask(board))
            # The Board mutates in place, so it has to be snapshotted here.
            # Keeping a reference instead silently classifies every position
            # in the batch against the LAST board of the batch -- which is why
            # the exploratory version of this ran with an effective batch size
            # of one and took twenty times as long.
            buf_board.append(board.clone())
            buf_game.append(gi)
            buf_human.append(action_space.move_to_index(move))
            if len(buf_x) >= batch_size:
                flush()
            board.apply_move(*move)
        if (gi + 1) % 100 == 0:
            print(f"  {gi + 1}/{n} games, {int(n_pos.sum())} positions, "
                  f"{time.time() - t0:.0f}s", flush=True)
    flush()
    return tally, n_pos, labels


def bootstrap_diffs(tally: np.ndarray, n_pos: np.ndarray, reps: int,
                    rng: np.random.Generator) -> np.ndarray:
    """Resampled share differences against the humans.

    Returns shape ``(reps, n_models, 7, 5)``; the last axis is ``VIEWS``.
    Each draw rebuilds the human share and every network share from the same
    resampled games, so the pairing survives.
    """
    n = len(n_pos)
    n_models = tally.shape[0] - 1
    out = np.empty((reps, n_models, len(ORDER), len(VIEWS)))
    for r in range(reps):
        idx = rng.integers(0, n, size=n)
        total = n_pos[idx].sum()
        if total == 0:
            out[r] = np.nan
            continue
        shares = expand_views(tally[:, idx].sum(axis=1) / total)
        out[r] = shares[1:] - shares[0]
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", required=True, help="JSONL of human games")
    ap.add_argument("--model", action="append", default=[], metavar="LABEL=PATH",
                    help="a checkpoint to compare against the humans; repeatable")
    ap.add_argument("--channels", type=int, default=NN_CHANNEL_WIDTH)
    ap.add_argument("--num-blocks", type=int, default=NN_NUM_RES_BLOCKS)
    ap.add_argument("--limit-games", type=int, default=0)
    ap.add_argument("--batch-size", type=int, default=512)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--reps", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    models = parse_models(args.model)
    games = load_split_jsonl(args.test)
    if args.limit_games:
        games = games[: args.limit_games]
    print(f"{len(games)} games from {args.test}", flush=True)

    device = torch.device(args.device)
    nets = {}
    for label, path in models.items():
        nets[label] = load_network(
            path, channels=args.channels, num_blocks=args.num_blocks,
            device=device).to(device).eval()
        print(f"{label} = {path}", flush=True)

    tally, n_pos, labels = score_positions(games, nets, device, args.batch_size)
    keep = n_pos > 0
    if not keep.all():
        print(f"dropping {int((~keep).sum())} game(s) with no positions")
        tally, n_pos = tally[:, keep], n_pos[keep]

    total = int(n_pos.sum())
    if total == 0:
        raise SystemExit("no positions scored")

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "per_game.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["game", "positions", "model", "piece", "class", "moves"])
        for gi in range(tally.shape[1]):
            for mi, label in enumerate(labels):
                for pi, piece in enumerate(ORDER):
                    for ci, cls in enumerate(CLASSES):
                        w.writerow([gi, int(n_pos[gi]), label, NAMES[piece],
                                    cls, int(tally[mi, gi, pi, ci])])

    rng = np.random.default_rng(args.seed)
    boot = bootstrap_diffs(tally, n_pos, args.reps, rng)

    # Point estimates from the real sample, not from the bootstrap mean.
    shares = expand_views(tally.sum(axis=1) / total)

    summary = {
        "test": args.test, "games": int(len(n_pos)), "positions": total,
        "models": models, "bootstrap_reps": args.reps, "seed": args.seed,
        "share_pct": {}, "diff_pp": {},
    }
    class_labels = VIEWS
    for mi, label in enumerate(labels):
        summary["share_pct"][label] = {
            NAMES[p]: {c: round(float(shares[mi, pi, ci]) * 100, 3)
                       for ci, c in enumerate(class_labels)}
            for pi, p in enumerate(ORDER)
        }
    for mi, label in enumerate(labels[1:]):
        entry: dict = {}
        for pi, p in enumerate(ORDER):
            per_class = {}
            for ci, c in enumerate(class_labels):
                draws = boot[:, mi, pi, ci]
                lo, hi = np.percentile(draws, [2.5, 97.5])
                diff = float(shares[mi + 1, pi, ci] - shares[0, pi, ci])
                per_class[c] = {
                    "diff_pp": round(diff * 100, 3),
                    "ci95_pp": [round(float(lo) * 100, 3),
                                round(float(hi) * 100, 3)],
                    "p_two_sided": round(float(2 * min((draws <= 0).mean(),
                                                       (draws >= 0).mean())), 5),
                }
            entry[NAMES[p]] = per_class
        summary["diff_pp"][label] = entry

    print(f"\n{len(n_pos)} games, {total:,} positions, "
          f"{args.reps} bootstrap draws over games")
    for label in labels[1:]:
        print(f"\n{label} minus human, percentage points of all moves")
        print(f"  {'piece':<9}{'class':<9}{'human':>8}{label:>9}"
              f"{'diff':>8}{'95% CI':>20}{'p':>9}")
        for p in ORDER:
            for c in class_labels:
                d = summary["diff_pp"][label][NAMES[p]][c]
                h = summary["share_pct"]["human"][NAMES[p]][c]
                m = summary["share_pct"][label][NAMES[p]][c]
                star = "  *" if d["ci95_pp"][0] > 0 or d["ci95_pp"][1] < 0 else ""
                print(f"  {NAMES[p]:<9}{c:<9}{h:>7.1f}%{m:>8.1f}%"
                      f"{d['diff_pp']:>+8.2f}"
                      f"   [{d['ci95_pp'][0]:+6.2f}, {d['ci95_pp'][1]:+6.2f}]"
                      f"{d['p_two_sided']:>9.4f}{star}")
            print()
    print("  * = the 95% interval excludes zero")

    with open(os.path.join(args.out, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"\nwrote {args.out}/per_game.csv and summary.json")


if __name__ == "__main__":
    main()
