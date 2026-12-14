"""Figures for the search-as-reweighting summary (research/24_mechanism_results_summary.md).

Reads only the experiments' own `summary.json` files, so the figures are
regenerated, never edited, when a run is extended:

- results/sim_saturation/summary.json   (B1)
- results/degraded_prior/summary.json   (B3)
- results/value_ablation/summary.json   (C, and the graded-noise arms when present)

Writes research/figures/mechanism/m1_saturation.png, m2_ablation.png and, if
the graded-noise arms are in C's summary, m3_value_noise.png. Intervals are
Wilson 95% recomputed here from the approval rate and n.
"""
from __future__ import annotations

import json
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "figures", "mechanism")

INK = "#191919"
INK2 = "#666666"
GRID = "#e6e6e6"
BLUE = "#257de0"     # categorical slot 1
ORANGE = "#f47230"   # categorical slot 2
GREY = "#9a9a9a"

plt.rcParams.update({
    "font.family": "Times New Roman", "font.size": 9, "axes.edgecolor": INK2,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "savefig.dpi": 300,
})


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return json.load(fh)


def wilson(p, n):
    z = 1.959964
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def grid(ax, axis="y"):
    ax.grid(axis=axis, color=GRID, lw=0.6)
    ax.set_axisbelow(True)


def simlabel(c):
    return "%gk" % (c / 1000) if c >= 1000 else str(c)


def fig_saturation():
    s = load("results/sim_saturation/summary.json")
    n = s["n"]
    # the long run (to 3200) searched the same positions; its 400 and 800 moves equal B1's
    # move for move (checked 2026-12-14), so its higher counts extend the same curve
    long_path = os.path.join(ROOT, "results/sim_saturation_long/summary.json")
    if os.path.exists(long_path):
        lg = load("results/sim_saturation_long/summary.json")
        if lg["n"] == n:
            for c in ("400", "800"):
                assert abs(lg["levels"][c]["approved"]["50"] - s["levels"][c]["approved"]["50"]) < 1e-9
            for c, v in lg["levels"].items():
                s["levels"].setdefault(c, v)
    levels = sorted(int(k) for k in s["levels"])
    sims = [c for c in levels if c > 0]
    p = [s["levels"][str(c)]["approved"]["50"] for c in sims]
    ci = [wilson(x, n) for x in p]
    top1 = s["levels"]["0"]["approved"]["50"]
    lo0, hi0 = wilson(top1, n)

    fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 2.5), gridspec_kw={"wspace": 0.32})
    a.axhspan(lo0, hi0, color=GREY, alpha=0.18, lw=0)
    a.axhline(top1, color=GREY, lw=1, ls="--")
    a.text(sims[-1], top1 - 0.012, "network top-1, no search", ha="right", va="top",
           fontsize=7.5, color=INK2)
    a.errorbar(sims, p, yerr=[[x - l for x, (l, _) in zip(p, ci)], [h - x for x, (_, h) in zip(p, ci)]],
               color=BLUE, lw=2, marker="o", ms=4.5, capsize=2.5, elinewidth=0.9)
    a.set_xscale("log", base=2)
    a.set_xticks(sims)
    a.set_xticklabels([simlabel(c) for c in sims])
    a.set_xlabel("simulations per move")
    a.set_ylabel("share of moves approved (50cp)")
    a.set_ylim(0.6, 0.82)
    a.set_xlim(sims[0] / 1.3, sims[-1] * 1.3)
    grid(a)

    r1 = [s["levels"][str(c)]["rank1"] for c in sims]
    deep = [s["levels"][str(c)]["rank4_10"] + s["levels"][str(c)]["rank_gt10"] for c in sims]
    b.plot(sims, r1, color=BLUE, lw=2, marker="o", ms=4.5)
    b.plot(sims, deep, color=ORANGE, lw=2, marker="s", ms=4.5)
    b.text(sims[-1] * 1.08, r1[-1], "rank 1", va="center", fontsize=7.5, color=INK)
    b.text(sims[-1] * 1.08, deep[-1], "rank 4+", va="center", fontsize=7.5, color=INK)
    b.set_xscale("log", base=2)
    b.set_xticks(sims)
    b.set_xticklabels([simlabel(c) for c in sims])
    b.set_xlim(sims[0] / 1.3, sims[-1] * 1.9)
    b.set_ylim(0, 1)
    b.set_xlabel("simulations per move")
    b.set_ylabel("share of positions")
    grid(b)
    for ax, t in ((a, "Approval"), (b, "Rank of the chosen move in the prior")):
        ax.set_title(t, fontsize=9, loc="left", color=INK)
    fig.savefig(os.path.join(OUT, "m1_saturation.png"), bbox_inches="tight")
    plt.close(fig)
    return n


def fig_ablation():
    b3 = load("results/degraded_prior/summary.json")
    c = load("results/value_ablation/summary.json")
    n3, nc = b3["n"], c["n"]
    rows = [  # label, approval, n, group
        ("network top-1, no search", c["arms"]["net top-1"]["approved"]["50"], nc, "none"),
        ("search, uniform prior", b3["configs"]["temp:inf,scope:all"]["approved"]["50"], n3, "cut"),
        ("search, value = noise", c["arms"]["value:noise"]["approved"]["50"], nc, "cut"),
        ("search, value = 0", c["arms"]["value:zero"]["approved"]["50"], nc, "cut"),
        ("search, prior cut to top-1", b3["configs"]["trunc:1,scope:all"]["approved"]["50"], n3, "cut"),
        ("search, prior cut to top-5", b3["configs"]["trunc:5,scope:all"]["approved"]["50"], n3, "cut"),
        ("search, unmodified", c["arms"]["value:net"]["approved"]["50"], nc, "full"),
    ]
    col = {"none": GREY, "cut": "#84b9f3", "full": BLUE}
    fig, ax = plt.subplots(figsize=(6.6, 2.6))
    ys = list(range(len(rows)))[::-1]
    for y, (lab, p, n, g) in zip(ys, rows):
        lo, hi = wilson(p, n)
        ax.barh(y, p, height=0.62, color=col[g], edgecolor="white", lw=1)
        ax.errorbar(p, y, xerr=[[p - lo], [hi - p]], color=INK, lw=0.9, capsize=2.5)
        ax.text(0.86, y, "%.3f" % p, va="center", ha="right", fontsize=7.5, color=INK)
    ax.axvline(rows[0][1], color=GREY, lw=1, ls="--")
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows])
    ax.set_xlim(0, 0.87)
    ax.set_xlabel("share of moves approved (50cp)")
    grid(ax, "x")
    fig.savefig(os.path.join(OUT, "m2_ablation.png"), bbox_inches="tight")
    plt.close(fig)
    return n3, nc


def fig_value_noise():
    c = load("results/value_ablation/summary.json")
    arms = {k: v for k, v in c["arms"].items() if k.startswith("value:gauss:")}
    if not arms or "gauss_n" not in c:
        return None
    n = c["gauss_n"]
    sig = sorted(float(k.split(":")[2]) for k in arms)
    p = [arms["value:gauss:%g" % s]["approved"]["50"] for s in sig]
    ci = [wilson(x, n) for x in p]
    fig, ax = plt.subplots(figsize=(3.3, 2.4))
    top1 = c["gauss_ref"]["net top-1"]
    full = c["gauss_ref"]["value:net"]
    ax.axhline(top1, color=GREY, lw=1, ls="--")
    ax.axhline(full, color=BLUE, lw=1, ls=":")
    # reference labels sit outside the plot, at the right end of their lines, clear of the data
    tr = ax.get_yaxis_transform()
    ax.text(1.02, top1, "top-1,\nno search", transform=tr, ha="left", va="center", fontsize=7.5, color=INK2)
    ax.text(1.02, full, "unmodified\nsearch", transform=tr, ha="left", va="center", fontsize=7.5, color=INK2)
    ax.errorbar(sig, p, yerr=[[x - l for x, (l, _) in zip(p, ci)], [h - x for x, (_, h) in zip(p, ci)]],
                color=BLUE, lw=2, marker="o", ms=4.5, capsize=2.5, elinewidth=0.9)
    ax.set_xscale("log", base=2)
    ax.set_xticks(sig)
    ax.set_xticklabels(["%g" % s for s in sig])
    ax.set_xlabel("noise added to the value, s.d.")
    ax.set_ylabel("share approved (50cp)")
    grid(ax)
    fig.savefig(os.path.join(OUT, "m3_value_noise.png"), bbox_inches="tight")
    plt.close(fig)
    return n


def main():
    os.makedirs(OUT, exist_ok=True)
    print("m1 n=%d" % fig_saturation())
    print("m2 n=%d/%d" % fig_ablation())
    r = fig_value_noise()
    print("m3 n=%s" % r if r else "m3 skipped: no graded-noise arms in C's summary yet")


if __name__ == "__main__":
    main()
