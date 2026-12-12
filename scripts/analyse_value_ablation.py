"""Analyse Experiment C (`results/value_ablation/positions.jsonl`).

Joined to `results/pass_at_k/positions.jsonl` for engine scores and the
network's ranking. Pure function of the two files. Only positions complete in
every config are used, so every comparison is paired.

Reported per config: approval at 25/50/100cp (Wilson 95%); paired McNemar
against the unmodified search (``value:net``) and against the network's top-1;
how often the move *is* the network's top-1; where it sits in the prior. For
``value:zero``, the positions whose tree reached a terminal node (checkmate or
stalemate, scored -1 without the value head) are split out, because those are
the one way search can still beat the prior without the value head.

Decision rule, fixed 2026-12-11 before any C result was seen: the value head
does the work if ``value:zero`` and ``value:noise`` are both no better than the
network's top-1 (McNemar p >= 0.05, or worse), while ``value:net`` is better.
"""
from __future__ import annotations

import argparse
import json
import math
import os
from collections import defaultdict

MARGINS = (25, 50, 100)
CONFIGS = ("value:net", "value:zero", "value:noise")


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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rec", default="results/value_ablation/positions.jsonl")
    ap.add_argument("--src", default="results/pass_at_k/positions.jsonl")
    ap.add_argument("--out", default="results/value_ablation")
    args = ap.parse_args()

    src = {r["game"]: r for r in load(args.src)}
    by = defaultdict(dict)
    for r in load(args.rec):
        by[r["config"]][r["game"]] = r
    cfgs = [c for c in CONFIGS if c in by]
    games = sorted(set.intersection(*(set(by[c]) for c in cfgs)))
    n = len(games)
    lines = []
    say = lambda s="": (print(s), lines.append(s))
    say("positions complete in all %d configs: %d" % (len(cfgs), n))
    if not n:
        return 1
    rep = sum(bool(by["value:net"][g].get("reproduces_stored_mcts")) for g in games)
    say("value:net reproduces the stored MCTS move: %d of %d" % (rep, n))

    sc = lambda g: src[g]["engine_scores"]
    top1 = lambda g: src[g]["net_topk"][0][0]
    arms = {"net top-1": {g: top1(g) for g in games}}
    for c in cfgs:
        arms[c] = {g: by[c][g]["move"] for g in games}

    summary = {"n": n, "reproduced": rep, "arms": {}}
    say("\n=== approval (50cp unless stated) ===")
    say("%-12s %13s %7s %7s  %-24s %-24s %s" % ("arm", "approved@50", "@25", "@100",
                                               "vs value:net (b/c, p)", "vs net top-1 (b/c, p)",
                                               "move == top-1"))
    for a, mv in arms.items():
        k = {m: sum(passes(sc(g), mv[g], m) for g in games) for m in MARGINS}
        _, h = wilson(k[50], n)

        def pair(other):
            b = sum(passes(sc(g), mv[g], 50) and not passes(sc(g), other[g], 50) for g in games)
            c = sum(passes(sc(g), other[g], 50) and not passes(sc(g), mv[g], 50) for g in games)
            return b, c, mcnemar(b, c)

        pn = pair(arms["value:net"]) if "value:net" in arms else (0, 0, 1)
        pt = pair(arms["net top-1"])
        same = sum(mv[g] == top1(g) for g in games) / n
        say("%-12s %.3f+/-%.3f  %.3f  %.3f  %3d/%3d p=%-11.2g %3d/%3d p=%-11.2g %.3f"
            % (a, k[50] / n, h, k[25] / n, k[100] / n, *pn, *pt, same))
        summary["arms"][a] = {"approved": {str(m): k[m] / n for m in MARGINS}, "wilson_half_50": h,
                              "vs_net": pn, "vs_top1": pt, "same_as_top1": same}

    say("\n=== where the chosen move sits in the prior ===")
    say("%-12s %7s %7s %7s %7s" % ("arm", "rank1", "2-3", "4-10", ">10"))
    for c in cfgs:
        rs = [by[c][g]["rank_in_full_prior"] for g in games]
        say("%-12s %7.3f %7.3f %7.3f %7.3f" % (
            c, sum(r == 1 for r in rs) / n, sum(r is not None and 2 <= r <= 3 for r in rs) / n,
            sum(r is not None and 4 <= r <= 10 for r in rs) / n, sum(r is None or r > 10 for r in rs) / n))

    if "value:zero" in by:
        say("\n=== value:zero, split by whether the tree reached a terminal node ===")
        for label, sel in (("terminal seen", lambda g: by["value:zero"][g]["terminal_seen"] > 0),
                           ("none", lambda g: by["value:zero"][g]["terminal_seen"] == 0)):
            gs = [g for g in games if sel(g)]
            if not gs:
                say("  %-14s n=0" % label)
                continue
            z = sum(passes(sc(g), by["value:zero"][g]["move"], 50) for g in gs) / len(gs)
            t = sum(passes(sc(g), top1(g), 50) for g in gs) / len(gs)
            nt = sum(passes(sc(g), by["value:net"][g]["move"], 50) for g in gs) / len(gs)
            dif = sum(by["value:zero"][g]["move"] != top1(g) for g in gs)
            say("  %-14s n=%3d  zero %.3f  top-1 %.3f  net %.3f  (zero's move != top-1 in %d)"
                % (label, len(gs), z, t, nt, dif))

    # graded damage: the real value plus N(0, s), on the positions complete in
    # every gauss arm and in value:net (a subset of the main table's positions
    # when the main arms have been extended further than the gauss arms)
    gcfgs = sorted((c for c in by if c.startswith("value:gauss:")), key=lambda c: float(c.split(":")[2]))
    if gcfgs:
        gg = sorted(set.intersection(*(set(by[c]) for c in gcfgs + ["value:net"])))
        m = len(gg)
        say("\n=== value = real value + N(0, s), clipped to [-1, 1]; %d positions ===" % m)
        ref = {"net top-1": sum(passes(sc(g), top1(g), 50) for g in gg) / m,
               "value:net": sum(passes(sc(g), by["value:net"][g]["move"], 50) for g in gg) / m}
        say("  reference on these positions: net top-1 %.3f, unmodified search %.3f"
            % (ref["net top-1"], ref["value:net"]))
        say("%-17s %13s %7s %7s  %-24s %-24s %s" % ("arm", "approved@50", "@25", "@100",
                                                    "vs value:net (b/c, p)", "vs net top-1 (b/c, p)",
                                                    "move == top-1"))
        for c in gcfgs:
            k = {mg: sum(passes(sc(g), by[c][g]["move"], mg) for g in gg) for mg in MARGINS}
            _, h = wilson(k[50], m)

            def pair2(other):
                b = sum(passes(sc(g), by[c][g]["move"], 50) and not passes(sc(g), other(g), 50) for g in gg)
                d = sum(passes(sc(g), other(g), 50) and not passes(sc(g), by[c][g]["move"], 50) for g in gg)
                return b, d, mcnemar(b, d)

            pn = pair2(lambda g: by["value:net"][g]["move"])
            pt = pair2(top1)
            same = sum(by[c][g]["move"] == top1(g) for g in gg) / m
            say("%-17s %.3f+/-%.3f  %.3f  %.3f  %3d/%3d p=%-11.2g %3d/%3d p=%-11.2g %.3f"
                % (c, k[50] / m, h, k[25] / m, k[100] / m, *pn, *pt, same))
            summary["arms"][c] = {"approved": {str(mg): k[mg] / m for mg in MARGINS},
                                  "wilson_half_50": h, "vs_net": pn, "vs_top1": pt,
                                  "same_as_top1": same}
        summary["gauss_n"] = m
        summary["gauss_ref"] = ref

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    with open(os.path.join(args.out, "analysis.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\nwrote", args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
