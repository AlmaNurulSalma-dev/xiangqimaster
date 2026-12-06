"""Read `positions.jsonl` and answer the search-as-reweighting question.

Everything here is a pure function of the recorded file, so a different margin
or a different k costs nothing. Three things are reported.

1. **The network's pass@k curve**, with two guards that matter more than the
   curve itself.

   *Saturation.* The k grid (1, 3, 5, 10, 20, 50) is borrowed from the
   language-model setting, where the candidate pool is effectively unbounded. A
   xiangqi position has about forty legal moves, so **k = 50 asks "does any legal
   move pass?", which is true by construction** -- the engine's own best move is
   always within any margin of itself. Measured on the first sample, k >= n_legal
   held in 11 of 12 positions at k = 50, and pass@50 came out at exactly 1.000 in
   every row. That column is arithmetic, not a finding. The `sat@k` column
   reports the share of positions where k >= n_legal, and any cell whose sat@k is
   not near zero must not be read as a result.

   *The right null.* pass@k must be read against the best of k moves drawn at
   random from the same position, not against zero. That baseline is exactly
   where the estimator in `research-method/02-measurement.md` belongs --
   1 - C(n-c, k)/C(n, k) for n legal moves of which c pass. It is worth being
   clear that the estimator does **not** apply to the network's own pass@k, as
   that document implies: the top-k here is a deterministic ranking, not k
   samples, so there is no sampling variance for it to reduce. Same formula,
   different quantity.

2. **Where the move MCTS played sits in the network's own ranking.** If search
   almost always plays something the network already ranked at the top, search
   is reweighting inside the prior, not reaching outside it.

3. **The pre-registered rejection criterion**, verbatim from `status.md`: search
   is reaching outside the prior if MCTS plays a move outside the network's
   top-50 in more than 10% of positions *and* those moves are engine-approved at
   a rate at least 10 points above the network's own top-1.

Proportions carry Wilson 95% intervals. Each position comes from a distinct
game, so the positions are independent and the interval is honest -- which is
the whole reason the sampler works that way.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

MARGINS = (10, 25, 50, 100, 200)
KS = (1, 3, 5, 10, 20, 50)


def wilson(k: int, n: int) -> tuple[float, float]:
    """Wilson 95% interval; returns (centre, half-width)."""
    if n == 0:
        return 0.0, 0.0
    z = 1.959964
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c, h


def best_of_k(n_legal: int, n_pass: int, k: int) -> float:
    """P(at least one of k moves drawn without replacement passes).

    1 - C(n-c, k) / C(n, k), the estimator from `02-measurement.md`, used here
    for the random baseline -- the quantity it actually describes. k >= n_legal
    gives 1.0, which is the saturation the `sat@k` row flags.
    """
    if n_legal <= 0 or n_pass <= 0:
        return 0.0
    if k >= n_legal:
        return 1.0
    miss = 1.0
    for i in range(k):
        num = n_legal - n_pass - i
        if num <= 0:
            return 1.0
        miss *= num / (n_legal - i)
    return 1.0 - miss


def passes(scores: dict[str, int], move: str, margin: int) -> bool:
    if not scores or move not in scores:
        return False
    return scores[move] >= max(scores.values()) - margin


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rec", default="results/pass_at_k/positions.jsonl")
    ap.add_argument("--out", default="results/pass_at_k")
    args = ap.parse_args()

    recs = []
    with open(args.rec, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                recs.append(json.loads(line))
    n = len(recs)
    if n == 0:
        print("no records", file=sys.stderr)
        return 1
    print("positions: %d (distinct games: %d)" % (n, len({r["game"] for r in recs})))
    print("legal moves per position: min %d median %d max %d"
          % (min(r["n_legal"] for r in recs),
             sorted(r["n_legal"] for r in recs)[n // 2],
             max(r["n_legal"] for r in recs)))

    rows = []
    for margin in MARGINS:
        # how many of this position's legal moves pass, per position
        npass = [sum(1 for m in r["engine_scores"]
                     if passes(r["engine_scores"], m, margin)) for r in recs]
        base = sum(c / max(len(r["engine_scores"]), 1)
                   for c, r in zip(npass, recs)) / n
        line = {"margin": margin, "random_move_baseline": round(base, 4)}
        for k in KS:
            hit = 0
            for r in recs:
                top = [m for m, _ in r["net_topk"][:k]]
                if any(passes(r["engine_scores"], m, margin) for m in top):
                    hit += 1
            c, h = wilson(hit, n)
            line["pass@%d" % k] = round(hit / n, 4)
            line["pass@%d_ci" % k] = round(h, 4)
            # best of k uniformly drawn legal moves: the null for THIS k
            line["rand@%d" % k] = round(
                sum(best_of_k(r["n_legal"], cc, k) for cc, r in zip(npass, recs)) / n, 4)
            # share of positions where k >= n_legal, i.e. where pass@k is
            # saturated by construction and means nothing
            line["sat@%d" % k] = round(
                sum(1 for r in recs if k >= r["n_legal"]) / n, 4)
        # the human move and the MCTS move, scored the same way
        for label, key in (("human", "human"), ("mcts", "mcts")):
            hit = sum(1 for r in recs if passes(r["engine_scores"], r[key], margin))
            line["%s_approved" % label] = round(hit / n, 4)
            line["%s_approved_ci" % label] = round(wilson(hit, n)[1], 4)
        rows.append(line)

    print("\n=== pass@k for the imitation policy, by centipawn margin ===")
    print("each cell: pass@k / rand@k, where rand@k is the best of k random legal")
    print("moves; the sat row is the share of positions where k >= n_legal, in")
    print("which pass@k is 1 by construction and means nothing.")
    print("margin  " + "  ".join("%13s" % ("pass@%d" % k) for k in KS)
          + "    human    mcts")
    for r in rows:
        print("%5d   " % r["margin"]
              + "  ".join("%6.3f/%6.3f" % (r["pass@%d" % k], r["rand@%d" % k])
                          for k in KS)
              + "   %6.3f  %6.3f" % (r["human_approved"], r["mcts_approved"]))
    print("sat     " + "  ".join("%13.2f" % rows[0]["sat@%d" % k] for k in KS))
    print("\n(95%% Wilson half-width on pass@1 is +/-%.3f; on pass@50 +/-%.3f)"
          % (rows[0]["pass@1_ci"], rows[0]["pass@50_ci"]))

    # --- where MCTS's move sits in the network's ranking ---
    ranks = [r["mcts_rank_in_policy"] for r in recs]
    print("\n=== the move MCTS played, located in the network's own ranking ===")
    for k in (1, 3, 5, 10, 50):
        inside = sum(1 for x in ranks if x <= k)
        c, h = wilson(inside, n)
        print("  inside the network's top-%-2d : %6.1f%% +/- %.1f" % (k, 100 * inside / n, 100 * h))
    srt = sorted(ranks)
    print("  rank: median %d, 90th pct %d, max %d"
          % (srt[n // 2], srt[int(0.9 * n)], srt[-1]))
    probs = sorted(r["mcts_policy_prob"] for r in recs)
    print("  policy probability of the move search chose: median %.3f, 10th pct %.3f"
          % (probs[n // 2], probs[int(0.1 * n)]))

    # --- MCTS against the network's own top-1, PAIRED ---
    # Both are evaluated on the same positions, so comparing two independent
    # Wilson intervals throws most of the power away. McNemar's test uses only
    # the positions where the two disagree, which is the whole information
    # content of a paired binary comparison.
    print("" + chr(10) + "=== search against the network's own top choice, paired ===")
    print("margin   top-1   mcts    diff   mcts-only  net-only   McNemar p")
    for margin in MARGINS:
        b = c = 0   # b: mcts passes, top-1 does not; c: the reverse
        t1 = mc = 0
        for r in recs:
            a_ok = passes(r["engine_scores"], r["net_topk"][0][0], margin)
            m_ok = passes(r["engine_scores"], r["mcts"], margin)
            t1 += a_ok
            mc += m_ok
            if m_ok and not a_ok:
                b += 1
            elif a_ok and not m_ok:
                c += 1
        # exact binomial two-sided test on b out of b+c at p=0.5
        nn = b + c
        if nn == 0:
            pval = 1.0
        else:
            tail = sum(math.comb(nn, i) for i in range(0, min(b, c) + 1)) / 2 ** nn
            pval = min(1.0, 2 * tail)
        print("%5d  %6.3f  %6.3f  %+6.3f  %8d  %8d  %10.4f"
              % (margin, t1 / n, mc / n, (mc - t1) / n, b, c, pval))

    # --- the pre-registered rejection criterion ---
    print("\n=== the pre-registered rejection criterion (status.md) ===")
    outside = [r for r in recs if r["mcts_rank_in_policy"] > 50]
    frac_out = len(outside) / n
    print("  MCTS plays outside the network's top-50 in %.1f%% of positions "
          "(threshold: more than 10%%)" % (100 * frac_out))
    verdict_ok = frac_out > 0.10
    if outside:
        ap_out = sum(1 for r in outside if passes(r["engine_scores"], r["mcts"], 50)) / len(outside)
        ap_top1 = sum(1 for r in recs if passes(r["engine_scores"], r["net_topk"][0][0], 50)) / n
        print("  those moves approved at 50cp: %.1f%% against the network's top-1 at %.1f%% "
              "(threshold: at least 10 points higher)" % (100 * ap_out, 100 * ap_top1))
        verdict_ok = verdict_ok and (ap_out - ap_top1) >= 0.10
    else:
        print("  no such positions, so the second half of the criterion cannot fire")
    print("  => search reaching OUTSIDE the prior: %s" % ("YES" if verdict_ok else "NO"))

    os.makedirs(args.out, exist_ok=True)
    out = os.path.join(args.out, "pass_at_k.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump({"n_positions": n, "curves": rows,
                   "mcts_rank_inside": {str(k): sum(1 for x in ranks if x <= k) / n
                                        for k in (1, 3, 5, 10, 50)},
                   "mcts_outside_top50_fraction": frac_out}, fh, indent=2)
    print("\nwrote %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
