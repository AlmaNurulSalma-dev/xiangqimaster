"""Analyse Experiment B3 (`results/degraded_prior/positions.jsonl`).

Joined to `results/pass_at_k/positions.jsonl` for the stored engine scores and
the network's ranking. Pure function of the two files.

What is reported, per config
----------------------------
- **Approval** of search's move at 25/50/100cp, Wilson 95%, and paired against
  the unmodified search and against the network's own top-1 (McNemar).
- **Coverage** of the prior at m (truncation only): the share of positions where
  at least one of the network's top-m moves is approved. The prediction is that
  approval under ``trunc:m`` tracks this and does not exceed it by much.
- **Rescues** (truncation only), the decisive count: positions where *none* of
  the top m is approved, yet search's move is. Such a move is necessarily outside
  the top m. Under search-as-reweighting rescues should be rare; the baseline is
  ``rand-outside``, the chance that a uniformly random move from outside the top
  m is approved in those same positions.
- **Outside choices**: how often search plays a move outside the root's
  degraded support, and how often those are approved.
- For ``temp:inf`` the policy carries no information, so its approval against
  the uniform-random baseline (density) and against the network's top-1 is what
  the value head and tree contribute by themselves.

Internal consistency is checked, not assumed: for ``trunc:m`` configs the
recorded "inside the root support" flag must equal "rank in the full prior <= m".
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from collections import defaultdict

MARGINS = (25, 50, 100)
BASE = "trunc:all,scope:all"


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


def parse(name):
    d = dict(x.split(":") for x in name.split(","))
    kind = "trunc" if "trunc" in d else "temp"
    return kind, d[kind], d.get("scope", "all")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rec", default="results/degraded_prior/positions.jsonl")
    ap.add_argument("--src", default="results/pass_at_k/positions.jsonl")
    ap.add_argument("--out", default="results/degraded_prior")
    args = ap.parse_args()

    src = {r["game"]: r for r in load(args.src)}
    by_cfg: dict[str, dict[int, dict]] = defaultdict(dict)
    for r in load(args.rec):
        by_cfg[r["config"]][r["game"]] = r
    # only positions complete in every config, so all comparisons are paired
    cfgs = list(by_cfg)
    games = sorted(set.intersection(*(set(v) for v in by_cfg.values())))
    n = len(games)
    lines = []
    say = lambda s="": (print(s), lines.append(s))
    say("positions complete in all %d configs: %d" % (len(cfgs), n))
    if n == 0:
        return 1

    base = by_cfg[BASE]
    rep = [base[g].get("reproduces_stored_mcts") for g in games]
    say("unmodified search reproduces the stored MCTS move: %d of %d" % (sum(bool(x) for x in rep), n))

    def top1(g):
        return src[g]["net_topk"][0][0]

    def rank_list(g):
        return [m for m, _ in src[g]["net_topk"]]

    summary = {"n": n, "baseline_reproduced": sum(bool(x) for x in rep), "configs": {}}

    # reference rows
    say("\nreference, same positions: network top-1 approval@50 %.3f; uniform random move %.3f"
        % (sum(passes(src[g]["engine_scores"], top1(g), 50) for g in games) / n,
           sum(sum(passes(src[g]["engine_scores"], m, 50) for m in src[g]["engine_scores"])
               / len(src[g]["engine_scores"]) for g in games) / n))

    say("\n=== approval of search's move, by config (50cp unless stated) ===")
    say("%-22s %13s %7s %7s  %s" % ("config", "approved@50", "@25", "@100",
                                   "vs unmodified (only-this/only-base, p) | vs net top-1 (p)"))
    order = sorted(cfgs, key=lambda c: (parse(c)[2], parse(c)[0],
                                        -float("inf") if parse(c)[1] in ("all", "inf") else -float(parse(c)[1])))
    for c in order:
        recs = by_cfg[c]
        row = {}
        for mg in MARGINS:
            row[mg] = sum(passes(src[g]["engine_scores"], recs[g]["move"], mg) for g in games)
        b = sum(passes(src[g]["engine_scores"], recs[g]["move"], 50)
                and not passes(src[g]["engine_scores"], base[g]["move"], 50) for g in games)
        cc = sum(passes(src[g]["engine_scores"], base[g]["move"], 50)
                 and not passes(src[g]["engine_scores"], recs[g]["move"], 50) for g in games)
        b1 = sum(passes(src[g]["engine_scores"], recs[g]["move"], 50)
                 and not passes(src[g]["engine_scores"], top1(g), 50) for g in games)
        c1 = sum(passes(src[g]["engine_scores"], top1(g), 50)
                 and not passes(src[g]["engine_scores"], recs[g]["move"], 50) for g in games)
        _, h = wilson(row[50], n)
        say("%-22s %.3f+/-%.3f  %.3f  %.3f   %3d/%3d p=%-8.2g | %+.3f p=%.2g"
            % (c, row[50] / n, h, row[25] / n, row[100] / n, b, cc, mcnemar(b, cc),
               (b1 - c1) / n, mcnemar(b1, c1)))
        summary["configs"][c] = {"approved": {str(m): row[m] / n for m in MARGINS},
                                 "ci50": h, "vs_base": [b, cc, mcnemar(b, cc)],
                                 "vs_top1": [b1, c1, mcnemar(b1, c1)]}

    say("\n=== truncation: coverage, rescues, and choices outside the support ===")
    say("%-22s %8s %8s %9s %10s %12s %10s %9s"
        % ("config", "cover@m", "approved", "no-cover", "rescued", "rand-outside",
           "outside", "out-appr"))
    incons = 0
    for c in order:
        kind, val, scope = parse(c)
        if kind != "trunc" or val == "all":
            continue
        m = int(float(val))
        recs = by_cfg[c]
        cover = nocover = rescued = out = out_ok = 0
        rand_out = 0.0
        for g in games:
            s = src[g]["engine_scores"]
            rl = rank_list(g)
            top = rl[:m]
            cov = any(passes(s, x, 50) for x in top)
            cover += cov
            mv = recs[g]["move"]
            rk = recs[g]["rank_in_full_prior"]
            inside_by_rank = rk is not None and rk <= m
            incons += inside_by_rank != recs[g]["inside_root_support"]
            ok = passes(s, mv, 50)
            if not recs[g]["inside_root_support"]:
                out += 1
                out_ok += ok
            if not cov:
                nocover += 1
                rescued += ok
                rest = [x for x in s if x not in top]
                rand_out += (sum(passes(s, x, 50) for x in rest) / len(rest)) if rest else 0.0
        appr = sum(passes(src[g]["engine_scores"], recs[g]["move"], 50) for g in games)
        say("%-22s %8.3f %8.3f %9d %5d (%.2f) %12.3f %10d %9s"
            % (c, cover / n, appr / n, nocover, rescued, rescued / nocover if nocover else float("nan"),
               rand_out / nocover if nocover else float("nan"), out,
               "%.2f" % (out_ok / out) if out else "-"))
        summary["configs"][c].update(coverage=cover / n, no_cover=nocover, rescued=rescued,
                                     rand_outside=(rand_out / nocover) if nocover else None,
                                     outside=out, outside_approved=out_ok)
    say("consistency: 'inside support' flag disagrees with 'rank <= m' in %d records" % incons)
    summary["support_flag_inconsistencies"] = incons

    say("\n=== root visits spent outside the degraded support (median share) ===")
    for c in order:
        recs = by_cfg[c]
        shares = sorted(recs[g]["root_visits_outside_support"] / max(recs[g]["root_visits_total"], 1)
                        for g in games)
        say("  %-22s median %.3f, 90th pct %.3f, positions with any %d"
            % (c, shares[n // 2], shares[int(0.9 * n)], sum(1 for x in shares if x > 0)))

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    with open(os.path.join(args.out, "analysis.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\nwrote %s" % args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
