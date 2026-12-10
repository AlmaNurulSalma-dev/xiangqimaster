"""Experiment D: where does search help?

Conditions the paired approval gain (search's move against the network's own
top-1, same positions) on position features already in
`results/pass_at_k/positions.jsonl`. No new runs. Pure function of that file.

Prediction from the brief: the gain is largest where the spread of engine scores
across legal moves is large -- where the prior's mistakes are expensive.

Definitions, fixed before the result was looked at
--------------------------------------------------
- **Approval** at margin m: a move's score is within m cp of the best legal move.
  Primary m = 50, as everywhere else in this analysis.
- **Mate scores.** The engine maps mate to about +/-30000. 277 of 2,000 positions
  hold at least one such move, almost always a blunder into mate, so any spread
  over raw scores measures "is there a mating blunder available". Scores are
  clipped to +/-1000 before computing spread; approval uses raw scores, as before.
- **Spread (primary)** = best - median of the clipped legal-move scores: what a
  typical legal move costs. Chosen over the standard deviation because it is not
  driven by the one or two worst moves.
- **Density** = share of legal moves that are approved. This is the obvious
  mechanical confound: where nearly every move passes, top-1 and search both
  pass and the gain is ~0 by construction, so "the gain is larger where the
  spread is larger" is partly arithmetic. It is reported in every bin, and the
  gain is decomposed into **recovery** P(search passes | top-1 fails) and **harm**
  P(search fails | top-1 passes), which are not bounded the same way.
- **Bins** are quintiles of each feature. Intervals on the gain are a bootstrap
  over positions (2,000 resamples, seed 0); positions come from distinct games,
  so they are independent. The trend test is the top-quintile gain minus the
  bottom-quintile gain, with its own bootstrap interval.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np

CLIP = 1000
MARGINS = (25, 50, 100)
B = 2000


def load(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def passes(scores, move, margin):
    return move in scores and scores[move] >= max(scores.values()) - margin


def spearman(a, b):
    ra = np.argsort(np.argsort(a, kind="stable"), kind="stable").astype(float)
    rb = np.argsort(np.argsort(b, kind="stable"), kind="stable").astype(float)
    return float(np.corrcoef(ra, rb)[0, 1])


def quintile_bins(x):
    """Bin index 0..4 by quintile; ties kept together, so bins may be unequal."""
    edges = np.quantile(x, [0.2, 0.4, 0.6, 0.8])
    return np.searchsorted(edges, x, side="right"), edges


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rec", default="results/pass_at_k/positions.jsonl")
    ap.add_argument("--out", default="results/where_search_helps")
    args = ap.parse_args()
    recs = load(args.rec)
    n = len(recs)
    rng = np.random.default_rng(0)

    feat = {"spread": [], "n_legal": [], "ply": [], "density50": []}
    t1 = {m: [] for m in MARGINS}
    mc = {m: [] for m in MARGINS}
    for r in recs:
        s = r["engine_scores"]
        c = np.clip(np.array(list(s.values()), dtype=float), -CLIP, CLIP)
        feat["spread"].append(c.max() - np.median(c))
        feat["n_legal"].append(r["n_legal"])
        feat["ply"].append(r["ply"])
        feat["density50"].append(sum(passes(s, mv, 50) for mv in s) / len(s))
        for m in MARGINS:
            t1[m].append(passes(s, r["net_topk"][0][0], m))
            mc[m].append(passes(s, r["mcts"], m))
    feat = {k: np.array(v, dtype=float) for k, v in feat.items()}
    t1 = {m: np.array(v, dtype=bool) for m, v in t1.items()}
    mc = {m: np.array(v, dtype=bool) for m, v in mc.items()}

    lines = []
    say = lambda s="": (print(s), lines.append(s))

    # second source: the overall figures must match the pass@k analysis
    b = int((mc[50] & ~t1[50]).sum())
    c = int((t1[50] & ~mc[50]).sum())
    say("positions %d; at 50cp top-1 %.3f, search %.3f, gain %+.3f (search-only %d, top-1-only %d)"
        % (n, t1[50].mean(), mc[50].mean(), mc[50].mean() - t1[50].mean(), b, c))
    say("  [must equal status.md: 0.683 / 0.755 / +7.2, 259 / 115]")

    say("\nfeature correlations (Spearman):")
    keys = list(feat)
    for i, a in enumerate(keys):
        say("  " + "  ".join("%s~%s %+.2f" % (a, k, spearman(feat[a], feat[k]))
                             for k in keys[i + 1:]))

    summary = {"n": n, "overall_50": {"top1": float(t1[50].mean()), "search": float(mc[50].mean()),
                                      "search_only": b, "top1_only": c}, "features": {}}
    for name in ("spread", "n_legal", "ply", "density50"):
        x = feat[name]
        bins, edges = quintile_bins(x)
        say("\n=== by %s (quintile edges %s) ===" % (name, ", ".join("%.3g" % e for e in edges)))
        say("bin  range            n    density  top-1  search   gain [95%% CI]        recovery  harm")
        rows = []
        for q in range(5):
            idx = np.nonzero(bins == q)[0]
            if len(idx) == 0:
                continue
            g = mc[50][idx].astype(float) - t1[50][idx].astype(float)
            boot = [g[rng.integers(0, len(g), len(g))].mean() for _ in range(B)]
            lo, hi = np.percentile(boot, [2.5, 97.5])
            fail = idx[~t1[50][idx]]
            ok = idx[t1[50][idx]]
            rec_ = mc[50][fail].mean() if len(fail) else float("nan")
            harm = (~mc[50][ok]).mean() if len(ok) else float("nan")
            row = {"bin": q, "lo": float(x[idx].min()), "hi": float(x[idx].max()), "n": int(len(idx)),
                   "density": float(feat["density50"][idx].mean()),
                   "top1": float(t1[50][idx].mean()), "search": float(mc[50][idx].mean()),
                   "gain": float(g.mean()), "gain_ci": [float(lo), float(hi)],
                   "recovery": float(rec_), "n_top1_fail": int(len(fail)),
                   "harm": float(harm), "n_top1_ok": int(len(ok))}
            rows.append(row)
            say("Q%d  %6.3g-%-7.3g %5d   %.3f   %.3f  %.3f  %+.3f [%+.3f,%+.3f]  %.3f(%d)  %.3f(%d)"
                % (q + 1, row["lo"], row["hi"], row["n"], row["density"], row["top1"],
                   row["search"], row["gain"], lo, hi, rec_, len(fail), harm, len(ok)))
        # trend: top minus bottom quintile, bootstrap over each bin independently
        lo_i = np.nonzero(bins == bins.min())[0]
        hi_i = np.nonzero(bins == bins.max())[0]
        gl = mc[50][lo_i].astype(float) - t1[50][lo_i].astype(float)
        gh = mc[50][hi_i].astype(float) - t1[50][hi_i].astype(float)
        diffs = [gh[rng.integers(0, len(gh), len(gh))].mean()
                 - gl[rng.integers(0, len(gl), len(gl))].mean() for _ in range(B)]
        dlo, dhi = np.percentile(diffs, [2.5, 97.5])
        say("  top minus bottom quintile, gain: %+.3f [%+.3f, %+.3f]" % (gh.mean() - gl.mean(), dlo, dhi))
        rob = {}
        for m in (25, 100):
            gl_m = (mc[m][lo_i].astype(float) - t1[m][lo_i].astype(float)).mean()
            gh_m = (mc[m][hi_i].astype(float) - t1[m][hi_i].astype(float)).mean()
            rob[m] = gh_m - gl_m
        say("  same difference at 25cp %+.3f, at 100cp %+.3f (robustness to the margin)" % (rob[25], rob[100]))
        summary["features"][name] = {"edges": [float(e) for e in edges], "bins": rows,
                                     "top_minus_bottom": float(gh.mean() - gl.mean()),
                                     "top_minus_bottom_ci": [float(dlo), float(dhi)],
                                     "top_minus_bottom_25": float(rob[25]),
                                     "top_minus_bottom_100": float(rob[100])}

    # ---- POST HOC: is it spread, or only density? ----
    # Added after the quintile table showed spread and density correlate at
    # -0.77. Not pre-specified; reported as a check, not as the finding.
    say("\n=== POST HOC: spread with density held fixed ===")
    g = mc[50].astype(float) - t1[50].astype(float)
    sp, de = feat["spread"], feat["density50"]
    dq, _ = quintile_bins(de)
    halves = []
    say("density stratum   n    low-spread half gain   high-spread half gain")
    for q in range(5):
        idx = np.nonzero(dq == q)[0]
        med = np.median(sp[idx])
        lo, hi = idx[sp[idx] <= med], idx[sp[idx] > med]
        halves.append((lo, hi))
        say("  D%d            %4d    %+.3f (n=%d)          %+.3f (n=%d)"
            % (q + 1, len(idx), g[lo].mean(), len(lo), g[hi].mean(), len(hi)))
    los = np.concatenate([h[0] for h in halves])
    his = np.concatenate([h[1] for h in halves])
    srng = np.random.default_rng(1)
    boots = []
    for _ in range(2 * B):
        H = np.concatenate([g[srng.choice(hi, len(hi))] for _, hi in halves])
        L = np.concatenate([g[srng.choice(lo, len(lo))] for lo, _ in halves])
        boots.append(H.mean() - L.mean())
    blo, bhi = np.percentile(boots, [2.5, 97.5])
    d = g[his].mean() - g[los].mean()
    say("  high minus low spread, within density strata: %+.3f [%+.3f, %+.3f]" % (d, blo, bhi))
    rk = lambda v: np.argsort(np.argsort(v, kind="stable"), kind="stable") / (len(v) - 1)
    X = np.column_stack([np.ones(n), rk(sp), rk(de)])
    beta = np.linalg.lstsq(X, g, rcond=None)[0]
    bb = []
    for _ in range(2 * B):
        i = srng.integers(0, n, n)
        bb.append(np.linalg.lstsq(X[i], g[i], rcond=None)[0])
    bb = np.array(bb)
    say("  linear model gain ~ rank(spread) + rank(density), lowest-to-highest effect:")
    lpm = {}
    for k, nm in ((1, "spread"), (2, "density")):
        lo_, hi_ = np.percentile(bb[:, k], [2.5, 97.5])
        lpm[nm] = [float(beta[k]), float(lo_), float(hi_)]
        say("    %-8s %+.3f [%+.3f, %+.3f]" % (nm, beta[k], lo_, hi_))
    summary["post_hoc_spread_given_density"] = {
        "high_minus_low": float(d), "ci": [float(blo), float(bhi)], "lpm": lpm}

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    with open(os.path.join(args.out, "analysis.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\nwrote %s" % args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
