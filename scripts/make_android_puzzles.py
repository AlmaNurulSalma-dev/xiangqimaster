"""Generate verified mate puzzles (残局) for the Android app.

    python -m scripts.make_android_puzzles

Positions are sparse endgames built at random: both Generals, a few Red
attackers, sometimes a Black defender. A position is kept only if a full
search proves Red to move mates in exactly N (1–3) and the first move is the
ONLY one that mates that fast — so the puzzle has one answer. The solution
line stores Red's moves and Black's longest defence.

Writes ``webapp/android_puzzles.json`` (served by webapp/android_api.py).
"""

from __future__ import annotations

import json
import os
import random
import sys

from src.environment import rules
from src.environment.board import Board
from src.environment.elephanteye import board_to_fen
from src.environment.move_generator import generate_legal_moves
from src.utils.config import (
    ADVISOR, BLACK, CANNON, CHARIOT, ELEPHANT, GENERAL, HORSE, RED, SOLDIER,
)

OUT = os.path.join(os.path.dirname(__file__), "..", "webapp", "android_puzzles.json")
NAMES = {CHARIOT: "Chariot", HORSE: "Horse", CANNON: "Cannon", SOLDIER: "Soldier"}


def mates_in(board: Board, n: int) -> bool:
    """Side to move (the attacker) forces mate within n of its own moves."""
    if n <= 0:
        return False
    for m in generate_legal_moves(board):
        child = board.clone()
        child.apply_move(*m)
        if defender_lost_within(child, n - 1):
            return True
    return False


def defender_lost_within(board: Board, n: int) -> bool:
    replies = generate_legal_moves(board)
    if not replies:
        return True                      # no move: lost (mate or stalemate)
    if n == 0:
        return False
    for r in replies:
        child = board.clone()
        child.apply_move(*r)
        if not mates_in(child, n):
            return False
    return True


def solution_line(board: Board, n: int) -> list:
    """Red's mating move, Black's longest defence, ... until mate."""
    line = []
    b = board.clone()
    for k in range(n, 0, -1):
        move = next(m for m in generate_legal_moves(b)
                    if defender_lost_within(_after(b, m), k - 1))
        line.append(list(move))
        b.apply_move(*move)
        replies = generate_legal_moves(b)
        if not replies:
            break
        # the defence that survives longest; ties → generation order
        def depth(r):
            c = _after(b, r)
            return next(j for j in range(0, k) if mates_in(c, j)) if k > 1 else 0
        best = max(replies, key=depth) if k > 1 else replies[0]
        line.append(list(best))
        b.apply_move(*best)
    return line


def _after(b, m):
    c = b.clone()
    c.apply_move(*m)
    return c


def random_endgame(rng: random.Random):
    b = Board(empty=True)
    b.to_move = RED
    b.grid[rng.randint(0, 2), rng.randint(3, 5)] = RED * GENERAL
    b.grid[rng.randint(7, 9), rng.randint(3, 5)] = BLACK * GENERAL
    attackers = rng.choice([[CHARIOT], [CHARIOT, HORSE], [CHARIOT, CANNON], [HORSE, CANNON],
                            [HORSE, SOLDIER], [CHARIOT, SOLDIER], [CANNON, SOLDIER, SOLDIER],
                            [HORSE, HORSE], [CHARIOT, CHARIOT]])
    for p in attackers:
        for _ in range(50):
            r, c = rng.randint(0, 9), rng.randint(0, 8)
            if p == SOLDIER and r < 5:
                continue
            if b.grid[r, c] == 0:
                b.grid[r, c] = RED * p
                break
    defenders = rng.choice([[], [], [ADVISOR], [ADVISOR, ADVISOR], [ELEPHANT], [ADVISOR, ELEPHANT]])
    spots = {ADVISOR: [(9, 3), (9, 5), (8, 4), (7, 3), (7, 5)],
             ELEPHANT: [(9, 2), (9, 6), (7, 0), (7, 4), (7, 8), (5, 2), (5, 6)]}
    for p in defenders:
        r, c = rng.choice(spots[p])
        if b.grid[r, c] == 0:
            b.grid[r, c] = BLACK * p
    return b, attackers


def main() -> int:
    rng = random.Random(1219)
    want = {1: 6, 2: 8, 3: 4}
    found = {1: [], 2: [], 3: []}
    seen = set()
    tries = 0
    while any(len(found[n]) < want[n] for n in want) and tries < 60000:
        tries += 1
        b, attackers = random_endgame(rng)
        if rules.generals_face(b) or rules.is_in_check(b, BLACK) or rules.is_in_check(b, RED):
            continue
        if not generate_legal_moves(b) or b.position_key() in seen:
            continue
        seen.add(b.position_key())
        for n in (1, 2, 3):
            if len(found[n]) >= want[n]:
                continue
            if mates_in(b, n - 1) if n > 1 else False:
                break                                    # mates faster: not this n
            if not mates_in(b, n):
                continue
            first = [m for m in generate_legal_moves(b) if defender_lost_within(_after(b, m), n - 1)]
            if len(first) != 1:
                break                                    # more than one answer
            found[n].append({
                "fen": board_to_fen(b),
                "mate_in": n,
                "material": " + ".join(NAMES[p] for p in attackers),
                "solution": solution_line(b, n),
            })
            print(f"mate in {n}: {len(found[n])}/{want[n]}  ({tries} tries)", flush=True)
            break

    puzzles = []
    for n in (1, 2, 3):
        for k, p in enumerate(found[n], 1):
            puzzles.append({
                "id": f"m{n}-{k:02d}",
                "title": f"{p['material']} — mate in {n}",
                "difficulty": n,
                **p,
            })
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"source": "scripts/make_android_puzzles.py — each solution proven by full search; "
                             "the first move is the unique fastest mate",
                   "puzzles": puzzles}, f, indent=1, ensure_ascii=False)
    print(f"wrote {len(puzzles)} puzzles after {tries} tries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
