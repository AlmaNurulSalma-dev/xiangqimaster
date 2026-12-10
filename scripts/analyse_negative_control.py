"""Analyse Experiment F: is "inside the network's top-10" a property of search?

Reads `results/negative_control/positions.jsonl` (written by
`measure_negative_control.py`) and joins it to `results/pass_at_k/positions.jsonl`
for the engine scores. Pure function of those two files.

For every arm -- MCTS, minimax_d3, distill_big, a sampled random move, plus the
human move and Pikafish's best as references -- it reports where the arm's move
sits in the imitation network's ranking and how often it is engine-approved.

Two exact baselines are computed, not sampled, as second sources:

- ``random (exact)``: rank uniform on 1..n_legal, so P(rank <= k) = min(k, n)/n.
  The sampled random arm must agree with it; if it does not, the sampler or the
  ranking is wrong.
- ``approved (exact)``: a move drawn uniformly from the moves within 50cp of the
  engine's best. This is the direct test of "good moves are concentrated": if a
  random *good* move is already inside the top-10 at ~95%, coverage measures
  Xiangqi and the network, not the agent. Ranks beyond the stored top-50 are
  treated as > 50, which is exact for every k <= 50.

Paired comparisons (same positions) use McNemar's exact test; proportions carry
Wilson 95% intervals. One position per distinct game, so positions are
independent.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

KS = (1, 3, 5, 10, 20, 50)
ARMS = ("mcts", "minimax_d3", "distill_big", "random", "human", "engine_best", "net_top1")


def wilson(k: int, n: int) -> tuple[float, float]:
    if n == 0:
        return 0.0, 0.0
    z = 1.959964
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c, h


def mcnemar(b: int, c: int) -> float:
    nn = b + c
    if nn == 0:
        return 1.0
    tail = sum(math.comb(nn, i) for i in range(0, min(b, c) + 1)) / 2 ** nn
    return min(1.0, 2 * tail)


def passes(scores: dict, move: str, margin: int) -> bool:
    return move in scores and scores[move] >= max(scores.values()) - margin


def load(path: str) -> list[dict]:
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return out


def pct(sorted_vals, q):
    return sorted_vals[min(len(sorted_vals) - 1, int(q * len(sorted_vals)))]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rec", default="results/negative_control/positions.jsonl")
    ap.add_argument("--src", default="results/pass_at_k/positions.jsonl")
    ap.add_argument("--out", default="results/negative_control/summary.json")
    args = ap.parse_args()

    src = {r["game"]: r for r in load(args.src)}
    recs = [r for r in load(args.rec) if r["game"] in src]
    n = len(recs)
    if n == 0:
        print("no records", file=sys.stderr)
        return 1
    bad = [r["game"] for r in recs
           if not (r["fen_ok"] and r["topk_reproduced"] and r["mcts_rank_reproduced"])]
    print("positions: %d (distinct games %d); reproduction failures: %d"
          % (n, len({r["game"] for r in recs}), len(bad)))
    none_rank = {a: sum(1 for r in recs if r["rank"].get(a) is None) for a in ARMS}
    print("moves with no rank (not legal here?): %s" % none_rank)

    summary = {"n": n, "reproduction_failures": bad, "arms": {}}

    # ---- coverage: where each arm's move sits in the network's ranking ----
    print("\n=== share of positions where the arm's move is inside the network's top-k ===")
    print("%-18s" % "arm" + "".join("%15s" % ("top-%d" % k) for k in KS)
          + "   med  p90  max  med rank/n_legal")
    for a in ARMS:
        ranks = [r["rank"][a] for r in recs if r["rank"].get(a) is not None]
        m = len(ranks)
        row, cov = "%-18s" % a, {}
        for k in KS:
            hit = sum(1 for x in ranks if x <= k)
            _, h = wilson(hit, m)
            cov[k] = (hit / m, h)
            row += "  %5.1f%% +/-%3.1f" % (100 * hit / m, 100 * h)
        srt = sorted(ranks)
        rel = sorted(r["rank"][a] / r["n_legal"] for r in recs if r["rank"].get(a) is not None)
        row += "  %4d %4d %4d   %.3f" % (pct(srt, .5), pct(srt, .9), srt[-1], pct(rel, .5))
        print(row)
        summary["arms"][a] = {"n": m, "coverage": {str(k): cov[k][0] for k in KS},
                              "coverage_ci": {str(k): cov[k][1] for k in KS},
                              "rank_median": pct(srt, .5), "rank_p90": pct(srt, .9),
                              "rank_max": srt[-1]}

    # exact random baseline
    row = "%-18s" % "random (exact)"
    ex = {}
    for k in KS:
        v = sum(min(k, r["n_legal"]) / r["n_legal"] for r in recs) / n
        ex[k] = v
        row += "  %5.1f%%        " % (100 * v)
    exp_med = sorted((r["n_legal"] + 1) / 2 for r in recs)
    row += "  %4.1f (expected median rank)" % pct(exp_med, .5)
    print(row)
    summary["random_exact_coverage"] = {str(k): ex[k] for k in KS}

    # exact "random approved move" baseline, at 50cp
    for margin in (25, 50, 100):
        row = "%-18s" % ("approved@%d (ex)" % margin)
        cov = {}
        for k in KS:
            tot = 0.0
            for r in recs:
                s = src[r["game"]]
                good = [mv for mv in s["engine_scores"] if passes(s["engine_scores"], mv, margin)]
                rk = {mv: i + 1 for i, (mv, _) in enumerate(s["net_topk"])}
                tot += sum(1 for mv in good if rk.get(mv, 10 ** 6) <= k) / len(good)
            cov[k] = tot / n
            row += "  %5.1f%%        " % (100 * cov[k])
        print(row)
        summary["approved_exact_coverage_%d" % margin] = {str(k): cov[k] for k in KS}

    # sampled vs exact random: the second-source check
    print("\nsampled random vs exact: " + ", ".join(
        "top-%d %.3f vs %.3f" % (k, summary["arms"]["random"]["coverage"][str(k)], ex[k])
        for k in KS))

    # ---- paired coverage: MCTS against each control, inside top-10 ----
    print("\n=== inside the top-10, paired against MCTS (McNemar) ===")
    for k in (1, 5, 10):
        for a in ("minimax_d3", "distill_big", "random", "human", "engine_best"):
            b = c = 0
            for r in recs:
                mi = r["rank"]["mcts"] <= k
                ai = (r["rank"].get(a) or 10 ** 6) <= k
                b += mi and not ai
                c += ai and not mi
            print("  top-%-2d  mcts vs %-12s  mcts-only %4d  %s-only %4d  p=%.2g"
                  % (k, a, b, a, c, mcnemar(b, c)))

    # ---- approval, paired against the network's top-1 ----
    print("\n=== engine approval, paired against the network's top-1 (McNemar) ===")
    print("margin  arm               approved      top-1   diff   arm-only top1-only  p")
    summary["approval"] = {}
    for margin in (25, 50, 100):
        for a in ARMS:
            if a == "net_top1":
                continue
            hit = b = c = t1 = 0
            for r in recs:
                s = src[r["game"]]["engine_scores"]
                ok = passes(s, r["moves"][a], margin)
                tk = passes(s, r["moves"]["net_top1"], margin)
                hit += ok
                t1 += tk
                b += ok and not tk
                c += tk and not ok
            _, h = wilson(hit, n)
            print("%5d   %-16s %.3f+/-%.3f  %.3f  %+.3f  %7d %8d  %.2g"
                  % (margin, a, hit / n, h, t1 / n, (hit - t1) / n, b, c, mcnemar(b, c)))
            summary["approval"]["%s@%d" % (a, margin)] = {
                "rate": hit / n, "ci": h, "top1": t1 / n, "arm_only": b,
                "top1_only": c, "p": mcnemar(b, c)}

    # ---- approval of each arm's move, conditional on where it sits ----
    print("\n=== approval@50 split by whether the arm's move is inside the top-10 ===")
    for a in ("mcts", "minimax_d3", "distill_big", "random"):
        ins = [r for r in recs if r["rank"][a] <= 10]
        out = [r for r in recs if r["rank"][a] > 10]
        f = lambda rs: (sum(passes(src[r["game"]]["engine_scores"], r["moves"][a], 50)
                            for r in rs) / len(rs)) if rs else float("nan")
        print("  %-12s inside: %.3f (n=%d)   outside: %.3f (n=%d)"
              % (a, f(ins), len(ins), f(out), len(out)))

    secs = sorted(r["minimax_secs"] for r in recs)
    print("\nminimax_d3 time per move: median %.1fs, max %.1fs" % (pct(secs, .5), secs[-1]))

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    print("wrote %s" % args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
