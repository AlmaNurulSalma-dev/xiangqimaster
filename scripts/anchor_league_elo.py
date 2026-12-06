"""Re-anchor the joint league on the random player at 1500.

Why this exists
---------------
`results/league/elo.csv` is written by the runner with `pikafish_d8` assigned
2,600.  That number is not defensible: every published Pikafish rating (3954,
~3500, 2334, ~2800) describes the engine at full strength in a pool we did not
play, and `scripts/measure_depth_ladder.py` measured depth 8 at least 300 Elo
below depth 16 and still falling.  So 2,600 was a guess, and it put the floor
in an absurd place -- a uniform random mover at 1615 and a 3-ply alpha-beta
search at 2053.

Anchoring the random player at 1500 instead asserts nothing about anybody's
absolute strength.  It is a *convention*, and one anyone can reproduce: a
uniform random legal-move player is fully specified by the rules of xiangqi.

Anchoring is a pure translation -- `anchor_ratings()` shifts every rating by one
constant, so no difference between two agents changes and no game needs
replaying.  The shift here is -115.2.

One consequence worth stating: in the engine-anchored file `pikafish_d8` had an
assigned rating and its interval was meaningless.  Here it is an *estimated*
quantity like every other, so its +/-87.2 is real and must be shown.  That
interval is wide because the engine won 985 of 1000 games: a near-perfect score
constrains a rating only loosely from below.

The raw runner output is left untouched; this writes a second file beside it.
"""
import csv
import sys

SRC = "results/league/elo.csv"
DST = "results/league/elo_random1500.csv"
ANCHOR = "random"
TARGET = 1500.0


def main() -> int:
    with open(SRC, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    by = {r["agent"]: r for r in rows}
    if ANCHOR not in by:
        print("no %r row in %s" % (ANCHOR, SRC))
        return 1
    shift = TARGET - float(by[ANCHOR]["elo"])
    for r in rows:
        r["elo"] = "%.1f" % (float(r["elo"]) + shift)
    # the anchor must land exactly on its value, not within rounding of it
    assert float(by[ANCHOR]["elo"]) == TARGET, by[ANCHOR]["elo"]
    with open(DST, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print("shift %+.1f Elo -> %s" % (shift, DST))
    for r in rows:
        print("  %-14s %8s +/- %5s" % (r["agent"], r["elo"], r["elo_ci95"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
