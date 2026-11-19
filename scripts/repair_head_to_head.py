"""Repair the corrupted head-to-head CSVs in results/.

Each result directory is repaired independently:

1. read ``exp1_head_to_head.csv`` and confirm it really is corrupt
   (some mirrored pair with ``cell[a][b] + cell[b][a] != 1``),
2. read the agent totals from ``exp1_elo.csv`` — unaffected by the bug,
3. solve for each pair's true score (``experiments/recover_head_to_head.py``),
4. **verify against a constraint not used in solving**: refit Elo from the
   recovered scores and compare with the ``elo`` column of ``exp1_elo.csv``,
5. only then rewrite the CSV, as a proper mirror-consistent score matrix.

A directory whose recovery is ambiguous, inconsistent, or fails the refit check
is left untouched and reported.

The original files stay in git history (they were committed before the repair),
so ``--write`` overwrites in place rather than leaving ``.orig`` copies around.

Usage::

    python -m scripts.repair_head_to_head              # dry run, reports only
    python -m scripts.repair_head_to_head --write      # rewrite the CSVs
"""

from __future__ import annotations

import argparse
import csv
import os
import sys

from experiments.recover_head_to_head import (
    RecoveryError,
    is_corrupt,
    pairs_of,
    recover_scores,
)
from src.evaluation import elo

RESULT_DIRS = [
    "exp1",
    "exp1_agent3",
    "exp1_agent3_20iter",
    "exp1_agent3_v2",
    "exp_bignet",
    "exp_distill",
]
#: Refit ratings must land this close to the published ones to accept a repair.
REFIT_TOLERANCE_ELO = 1.0


def _read(d: str, root: str):
    h2h = os.path.join(root, d, "exp1_head_to_head.csv")
    elo_csv = os.path.join(root, d, "exp1_elo.csv")
    with open(h2h, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    names = rows[0][1:]
    cell = {
        (r[0], names[j]): float(v)
        for r in rows[1:]
        for j, v in enumerate(r[1:])
        if v != ""
    }
    with open(elo_csv, newline="", encoding="utf-8") as f:
        table = list(csv.DictReader(f))
    published = {
        r["agent"]: (float(r["score"]), int(r["games"]), float(r["elo"])) for r in table
    }
    return h2h, names, cell, published


def _write(path: str, names: list[str], scores: dict[tuple[str, str], float]) -> None:
    cell: dict[tuple[str, str], float] = {}
    for (a, b), s in scores.items():
        cell[(a, b)] = s
        cell[(b, a)] = 1.0 - s
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["score (win=1, draw=0.5) \\ opponent", *names])
        for a in names:
            w.writerow(
                [a] + ["" if a == b else round(cell[(a, b)], 3) for b in names]
            )


def repair(d: str, root: str, write: bool) -> bool:
    try:
        path, names, cell, published = _read(d, root)
    except FileNotFoundError as exc:
        print(f"{d:<20} SKIP   {exc.filename} not found")
        return False

    if not is_corrupt(cell, names):
        print(f"{d:<20} OK     already a consistent score matrix; untouched")
        return True

    n_opp = len(names) - 1
    totals = {n: published[n][0] for n in names}
    try:
        scores = recover_scores(cell, names, totals)
    except RecoveryError as exc:
        print(f"{d:<20} FAIL   {type(exc).__name__}: {exc}")
        return False

    # Held-out check: the Elo column was never used to solve, so refitting from
    # the recovered scores and reproducing it is independent evidence.
    games = published[names[0]][1] // n_opp
    refit = elo.fit_ratings([(a, b, s, games) for (a, b), s in scores.items()])
    err = max(abs(refit[n] - published[n][2]) for n in names)
    if err > REFIT_TOLERANCE_ELO:
        print(f"{d:<20} FAIL   refit differs from elo.csv by {err:.2f} Elo")
        return False

    broken = sum(
        1 for a, b in pairs_of(names) if abs(cell[(a, b)] + cell[(b, a)] - 1.0) > 1e-9
    )
    action = "REPAIRED" if write else "would repair"
    print(
        f"{d:<20} {action:<12} {broken}/{len(pairs_of(names))} pairs were "
        f"inconsistent; refit matches within {err:.2f} Elo"
    )
    if write:
        _write(path, names, scores)
    return True


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true",
                    help="rewrite the CSVs (default is a dry run)")
    ap.add_argument("--root", default="results")
    ap.add_argument("--dirs", default=",".join(RESULT_DIRS))
    args = ap.parse_args(argv)

    dirs = [d.strip() for d in args.dirs.split(",") if d.strip()]
    if not args.write:
        # ASCII only: the Windows console runs cp1252 here (see docs/13-WORKLOG.md).
        print("DRY RUN - pass --write to rewrite the CSVs\n")
    ok = [repair(d, args.root, args.write) for d in dirs]
    failed = len(ok) - sum(ok)
    if failed:
        print(f"\n{failed} directory(ies) left untouched; see the lines above",
              file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
