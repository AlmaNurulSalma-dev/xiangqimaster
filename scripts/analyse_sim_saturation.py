"""Analyse Experiment B1 (`results/sim_saturation/positions.jsonl`).

Joined to `results/pass_at_k/positions.jsonl` for the stored engine scores and
the network's ranking. Pure function of the two files.

Prediction (brief, B1): approval of search's move rises with the simulation
count and then flattens, and the prior rank of the chosen move stops moving.
If approval keeps climbing at 800, the mechanism is wrong.

What is reported, per simulation count (0 = the network's own top-1)
- approval at 25/50/100cp, Wilson 95%;
- the gain per doubling: paired difference to the previous count, with a
  bootstrap 95% interval over positions and a McNemar p. Saturation means these
  shrink to zero; "keeps climbing" means the 400 -> 800 step is still clearly
  positive;
- where the chosen move sits in the network's prior: share at rank 1, ranks 2-3,
  4-10, beyond 10; and the share of positions whose move changed since the
  previous count;
- the median share of root visits on the chosen move.

Decision rule, fixed 2026-12-11 before the full run was analysed: the mechanism
is contradicted if the 400 -> 800 step at 50cp is positive with a 95% interval
that excludes zero. An interval that includes zero is *consistent* with
saturation, not proof of it: at n = 500 a step of about 3 points would not be
detected, so the interval's upper end is reported as the largest step not ruled
out.

Long run, `results/sim_saturation_long/` (counts 400, 800, 1600, 3200, all 2,000
positions). Decision rule fixed 2026-12-13, before that run started, after the
400 -> 800 step on 2,000 positions came out at +1.2 [+0.2, +2.2]: approval has
stopped rising by 3200 if the 1600 -> 3200 step at 50cp has a 95% interval that
includes zero and an upper end below +1.2 points. If that step is positive with
an interval excluding zero, approval is still rising at 3200. Anything else is
reported as undecided.

Checks reported, not assumed: the 400 snapshot against the stored MCTS move, and
the `run_mcts` reruns against the snapshots.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import statistics

MARGINS = (25, 50, 100)


def wilson(k, n):
    if n == 0:
        return 0.0, 0.0
    z = 1.959964
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c, h


def mcnemar(b, c):
    nn = b + c
    if nn == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(nn, i) for i in range(min(b, c) + 1)) / 2 ** nn)


def passes(s, mv, margin):
    return mv in s and s[mv] >= max(s.values()) - margin


def load(p):
    out = []
    with open(p, encoding="utf-8") as fh:
        for l in fh:
            l = l.strip()
            if l:
                try:
                    out.append(json.loads(l))
                except json.JSONDecodeError:
                    pass
    return out


def boot_ci(diffs, B=2000, seed=0):
    rng = random.Random(seed)
    n = len(diffs)
    means = sorted(sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    return means[int(0.025 * B)], means[int(0.975 * B) - 1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rec", default="results/sim_saturation/positions.jsonl")
    ap.add_argument("--src", default="results/pass_at_k/positions.jsonl")
    ap.add_argument("--out", default="results/sim_saturation")
    args = ap.parse_args()

    src = {r["game"]: r for r in load(args.src)}
    recs = {}
    for r in load(args.rec):
        recs[r["game"]] = r  # last record wins; duplicates are counted below
    raw_n = len(load(args.rec))
    games = sorted(recs)
    n = len(games)
    counts = sorted(int(c) for c in recs[games[0]]["snapshots"])
    lines = []
    say = lambda s="": (print(s), lines.append(s))
    say("positions: %d (records %d, duplicates %d); counts %s" % (n, raw_n, raw_n - n, counts))

    rep = [recs[g].get("reproduces_stored_mcts_at_400") for g in games]
    say("400-sim snapshot reproduces the stored MCTS move: %d of %d" % (sum(bool(x) for x in rep), n))
    ver = [v for g in games for v in recs[g].get("run_mcts_matches_snapshot", {}).values()]
    say("run_mcts rerun agrees with the snapshot: %d of %d (on %d positions)"
        % (sum(ver), len(ver), sum("run_mcts_matches_snapshot" in recs[g] for g in games)))

    def move(g, c):
        return src[g]["net_topk"][0][0] if c == 0 else recs[g]["snapshots"][str(c)]["move"]

    def rank(g, c):
        if c == 0:
            return 1
        return recs[g]["snapshots"][str(c)]["rank_in_full_prior"]

    levels = [0] + counts
    summary = {"n": n, "reproduced_400": sum(bool(x) for x in rep),
               "verify_agree": sum(ver), "verify_n": len(ver), "levels": {}}

    say("\n=== approval by simulation count (0 = network top-1) ===")
    say("%6s %15s %7s %7s   %-28s %s" % ("sims", "approved@50", "@25", "@100",
                                         "step gain@50 [95% CI]", "only-new/only-old, p"))
    prev = None
    for c in levels:
        app = {m: [passes(src[g]["engine_scores"], move(g, c), m) for g in games] for m in MARGINS}
        k = sum(app[50])
        _, h = wilson(k, n)
        row = {"approved": {str(m): sum(app[m]) / n for m in MARGINS}, "wilson_half_50": h}
        step = ""
        if prev is not None:
            pa = prev[1]
            diffs = [int(a) - int(b) for a, b in zip(app[50], pa)]
            lo, hi = boot_ci(diffs)
            b = sum(d == 1 for d in diffs)
            cc = sum(d == -1 for d in diffs)
            p = mcnemar(b, cc)
            step = "%+.1f [%+.1f, %+.1f]  (vs %d)" % (100 * sum(diffs) / n, 100 * lo, 100 * hi, prev[0])
            step = "%-28s %3d/%3d p=%.2g" % (step, b, cc, p)
            row["step"] = {"from": prev[0], "gain": sum(diffs) / n, "ci": [lo, hi],
                           "only_new": b, "only_old": cc, "p": p}
        say("%6d %.3f+/-%.3f  %.3f  %.3f   %s" % (c, k / n, h, sum(app[25]) / n, sum(app[100]) / n, step))
        summary["levels"][str(c)] = row
        prev = (c, app[50])

    # each lower count against the highest, the saturation contrasts, at all margins
    say("\n=== saturation contrasts (paired, bootstrap 95%) ===")
    top = counts[-1]
    for a, b in [(c, top) for c in counts if c >= 100 and c < top]:
        if a not in counts or b not in counts:
            continue
        for m in MARGINS:
            diffs = [int(passes(src[g]["engine_scores"], move(g, b), m))
                     - int(passes(src[g]["engine_scores"], move(g, a), m)) for g in games]
            lo, hi = boot_ci(diffs)
            say("  %4d -> %4d  @%3dcp  %+.1f [%+.1f, %+.1f] points"
                % (a, b, m, 100 * sum(diffs) / n, 100 * lo, 100 * hi))
            summary.setdefault("contrasts", {})["%d->%d@%d" % (a, b, m)] = [sum(diffs) / n, lo, hi]

    say("\n=== where the chosen move sits in the prior, and how much it moves ===")
    say("%6s %7s %7s %7s %7s %8s  %s" % ("sims", "rank1", "2-3", "4-10", ">10", "changed", "median top-visit share"))
    for i, c in enumerate(levels):
        rs = [rank(g, c) for g in games]
        b1 = sum(r == 1 for r in rs) / n
        b23 = sum(r is not None and 2 <= r <= 3 for r in rs) / n
        b410 = sum(r is not None and 4 <= r <= 10 for r in rs) / n
        bgt = sum(r is None or r > 10 for r in rs) / n
        ch = "" if i == 0 else "%.3f" % (sum(move(g, c) != move(g, levels[i - 1]) for g in games) / n)
        ts = "" if c == 0 else "%.2f" % statistics.median(recs[g]["snapshots"][str(c)]["top_share"] for g in games)
        say("%6d %7.3f %7.3f %7.3f %7.3f %8s  %s" % (c, b1, b23, b410, bgt, ch, ts))
        summary["levels"][str(c)].update(rank1=b1, rank2_3=b23, rank4_10=b410, rank_gt10=bgt)

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    with open(os.path.join(args.out, "analysis.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\nwrote", args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
