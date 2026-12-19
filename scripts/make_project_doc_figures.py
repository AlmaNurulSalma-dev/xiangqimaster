"""Figures for the first project document (research/29_project_document.md).

One visual system for the whole document: cream paper, ink, cinnabar red and
the demo's blue. Every chart is drawn from the experiments' own result files,
never typed in, so the document can be regenerated when a run is extended:

- results/league/elo_random1500.csv, head_to_head.csv   (the joint league)
- data/splits_dedup/dataset_manifest.json               (dataset D1)
- results/test_report/test_move_accuracy_dedup.csv      (move prediction)
- results/pass_at_k/pass_at_k.json                      (pass@k)
- results/where_search_helps/summary.json               (D)
- results/degraded_prior, value_ablation, sim_saturation(_long)/summary.json

Writes PNGs at 300 dpi to research/figures/project_doc/.

    C:/Users/kinet/xiangqi-venv/Scripts/python.exe scripts/make_project_doc_figures.py
"""
from __future__ import annotations

import csv
import json
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "figures", "project_doc")

# the document's palette; categorical slots validated with the dataviz checker
# against the cream surface (CVD and normal-vision separation pass; gold is
# under 3:1 contrast, so every gold mark carries a direct label)
PAPER = "#FBF8F2"
INK = "#1B1B2B"
INK2 = "#5E5B6B"
RULE = "#DDD6C8"
BLUE = "#2F55D4"
RED = "#C8372D"
JADE = "#0F9970"
GOLD = "#C98A12"
VIOLET = "#8A4FC9"
GREY = "#9A97A6"
TINT = "#EFE9DD"

FAMILY = {  # paradigm -> (colour, label)
    "engine_anchor": (INK, "engine (anchor)"),
    "classical_search": (GOLD, "classical search"),
    "imitation": (BLUE, "imitation learning"),
    "selfplay_rl_search": (RED, "self-play + search"),
    "engine_distillation": (JADE, "distillation"),
    "imitation_then_rl": (VIOLET, "reinforcement learning"),
    "selfplay_rl": (VIOLET, "reinforcement learning"),
    "floor": (GREY, "floor"),
}
NICE = {
    "pikafish_d8": "Pikafish (depth 8)", "minimax_d3": "Minimax, depth 3",
    "il_human": "Imitation (human games)", "mcts_v2": "MCTS v2 (self-play)",
    "minimax_d2": "Minimax, depth 2", "distill_big": "Distilled, 4x network",
    "distill_small": "Distilled, 1x network", "minimax_d1": "Minimax, depth 1",
    "il_then_ppo": "Imitation, then PPO", "ppo_scratch": "PPO from scratch",
    "random": "Random (floor)",
}

plt.rcParams.update({
    "font.family": "Segoe UI", "font.size": 9, "axes.edgecolor": INK2,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.7,
    "xtick.major.width": 0.7, "ytick.major.width": 0.7, "savefig.dpi": 300,
    "figure.facecolor": PAPER, "axes.facecolor": PAPER, "savefig.facecolor": PAPER,
    "axes.titleweight": "bold", "axes.titlesize": 9.5,
})


def p(*a):
    return os.path.join(ROOT, *a)


def load(rel):
    with open(p(rel), encoding="utf-8") as fh:
        return json.load(fh)


def wilson(x, n):
    z = 1.959964
    d = 1 + z * z / n
    c = (x + z * z / (2 * n)) / d
    h = z * math.sqrt(x * (1 - x) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def grid(ax, axis="y"):
    ax.grid(axis=axis, color=RULE, lw=0.7)
    ax.set_axisbelow(True)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print("wrote", name)


# ───────────────────────── diagrams ─────────────────────────

def box(ax, x, y, w, h, text, fc=PAPER, ec=INK, tc=INK, fs=8.5, bold=False, lw=1.1, sub=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.012",
                                fc=fc, ec=ec, lw=lw))
    if sub:
        ax.text(x + w / 2, y + h * 0.62, text, ha="center", va="center", fontsize=fs, color=tc,
                weight="bold" if bold else "normal")
        ax.text(x + w / 2, y + h * 0.3, sub, ha="center", va="center", fontsize=fs - 1.4,
                color=tc if fc not in (PAPER, TINT) else INK2)
    else:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc,
                weight="bold" if bold else "normal", linespacing=1.25)


def arrow(ax, a, b, color=INK2, lw=1.1, style="-|>"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=9, color=color, lw=lw,
                                 shrinkA=0, shrinkB=0))


def fig_apparatus():
    """One game, one network, one interface; only the decision function changes."""
    fig, ax = plt.subplots(figsize=(7.0, 3.55))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    # shared layer
    ax.text(0.0, 0.965, "SHARED BY EVERY AGENT", fontsize=7, color=RED, weight="bold")
    box(ax, 0.00, 0.74, 0.22, 0.17, "Rules engine", sub="board, legal moves", bold=True)
    box(ax, 0.265, 0.74, 0.22, 0.17, "Action space", sub="2,086 moves", bold=True)
    box(ax, 0.53, 0.74, 0.22, 0.17, "Encoder", sub="14 x 10 x 9 tensor", bold=True)
    box(ax, 0.795, 0.74, 0.205, 0.17, "Policy-value net", sub="1,149,349 parameters", bold=True,
        fc=INK, tc=PAPER)
    for x0 in (0.22, 0.485, 0.75):
        arrow(ax, (x0 + 0.004, 0.825), (x0 + 0.041, 0.825))
    # interface rule
    ax.plot([0, 1], [0.64, 0.64], color=RED, lw=1.4)
    ax.text(0.5, 0.64, "  select_move(board) -> action  ", ha="center", va="center", fontsize=8.2,
            family="Consolas", color=RED, weight="bold",
            bbox=dict(fc=PAPER, ec="none", pad=1.5))
    # agents
    ax.text(0.0, 0.565, "INTERCHANGEABLE DECISION FUNCTIONS", fontsize=7, color=RED, weight="bold")
    agents = [("Random", "no learning", GREY), ("Minimax d1-d3", "hand-written eval", GOLD),
              ("Imitation", "141k human games", BLUE), ("PPO", "reward only", VIOLET),
              ("Imitation > PPO", "humans, then reward", VIOLET), ("MCTS", "self-play + search", RED),
              ("Distilled 1x / 4x", "engine games", JADE), ("Pikafish", "engine, anchor", INK)]
    w = 0.235
    gap = (1 - 4 * w) / 3
    for i, (a, s, c) in enumerate(agents):
        x = (i % 4) * (w + gap)
        y = 0.43 if i < 4 else 0.30
        ax.add_patch(FancyBboxPatch((x, y), w, 0.105, boxstyle="round,pad=0,rounding_size=0.01",
                                    fc=PAPER, ec=c, lw=1.4))
        ax.add_patch(plt.Rectangle((x, y), 0.012, 0.105, fc=c, ec="none"))
        ax.text(x + 0.025, y + 0.07, a, ha="left", va="center", fontsize=7.6, weight="bold", color=INK)
        ax.text(x + 0.025, y + 0.03, s, ha="left", va="center", fontsize=6.8, color=INK2)
    # evaluation
    ax.text(0.0, 0.235, "ONE EVALUATION", fontsize=7, color=RED, weight="bold")
    box(ax, 0.0, 0.02, 0.485, 0.18, "Joint league", fc=TINT, ec=TINT, bold=True,
        sub="11 agents, 55 pairs x 100 games, Elo with random = 1500")
    box(ax, 0.515, 0.02, 0.485, 0.18, "Pikafish as judge", fc=TINT, ec=TINT, bold=True,
        sub="every legal move scored, depth 12, 2,000 positions")
    save(fig, "f01_apparatus.png")


def fig_network():
    fig, ax = plt.subplots(figsize=(7.0, 2.25))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    box(ax, 0.0, 0.34, 0.15, 0.36, "Board", sub="14 planes x 10 x 9", bold=True, fc=TINT, ec=TINT)
    box(ax, 0.19, 0.34, 0.14, 0.36, "Conv 3x3", sub="64 ch, BN, ReLU", bold=True)
    # residual tower as a stack
    for i in range(5):
        ax.add_patch(FancyBboxPatch((0.37 + i * 0.008, 0.30 + i * 0.022), 0.20, 0.36,
                                    boxstyle="round,pad=0,rounding_size=0.012",
                                    fc=INK if i == 4 else "#3A3A50", ec=PAPER, lw=0.8))
    ax.text(0.37 + 0.032 + 0.10, 0.52, "10 residual blocks", ha="center", va="center", fontsize=8.5,
            color=PAPER, weight="bold")
    ax.text(0.37 + 0.032 + 0.10, 0.42, "64 channels each", ha="center", va="center", fontsize=7.2,
            color="#C9C6D6")
    box(ax, 0.66, 0.60, 0.15, 0.30, "Policy head", sub="conv 1x1, linear", bold=True, ec=BLUE)
    box(ax, 0.66, 0.10, 0.15, 0.30, "Value head", sub="conv 1x1, 2 linear", bold=True, ec=RED)
    box(ax, 0.85, 0.60, 0.15, 0.30, "2,086 logits", sub="legal moves only", fc=BLUE, ec=BLUE,
        tc=PAPER, bold=True)
    box(ax, 0.85, 0.10, 0.15, 0.30, "one number", sub="tanh, -1 to +1", fc=RED, ec=RED, tc=PAPER,
        bold=True)
    arrow(ax, (0.152, 0.52), (0.188, 0.52))
    arrow(ax, (0.332, 0.52), (0.368, 0.52))
    arrow(ax, (0.61, 0.56), (0.658, 0.72))
    arrow(ax, (0.61, 0.44), (0.658, 0.28))
    arrow(ax, (0.812, 0.75), (0.848, 0.75))
    arrow(ax, (0.812, 0.25), (0.848, 0.25))
    ax.text(0.5, 0.03, "", fontsize=1)
    save(fig, "f02_network.png")


def fig_data():
    m = load("data/splits_dedup/dataset_manifest.json")
    st, dd, sz = m["stats"], m["dedupe"], m["split_sizes"]
    read = st["total_games"]
    legal = dd["games_in"]
    uniq = dd["unique_games"]
    assert read - st["too_short"] - st["too_long"] == legal
    assert legal - dd["duplicate_copies_dropped"] == uniq
    assert sz["train_games"] + sz["val_games"] + sz["test_games"] == uniq
    fig, ax = plt.subplots(figsize=(7.0, 2.6))
    rows = [("Games read", read, "dpxq 99,813 + WXF 41,743", INK2),
            ("Length 10 to 300 plies", legal,
             "%d too short, %d too long removed" % (st["too_short"], st["too_long"]), INK2),
            ("Unique games", uniq, "%s duplicate copies removed (27 Nov)" % format(dd["duplicate_copies_dropped"], ","), BLUE)]
    ys = [3, 2, 1]
    for y, (lab, v, note, c) in zip(ys, rows):
        ax.barh(y, v, height=0.62, color=c if c == BLUE else "#C9C4B6", lw=0)
        ax.text(v + 1500, y, format(v, ","), va="center", fontsize=8.5, weight="bold", color=INK)
        ax.text(1500, y, note, va="center", fontsize=7.4, color=PAPER if c == BLUE else INK)
    # split bar
    x = 0
    for lab, key, c in (("train", "train", BLUE), ("val", "val", GOLD), ("test", "test", RED)):
        v = sz[key + "_games"]
        ax.barh(0, v, left=x, height=0.62, color=c, lw=0, edgecolor=PAPER)
        if key == "train":
            ax.text(x + 1500, 0, "train %s games, %.2fM positions" % (format(v, ","), sz["train_examples"] / 1e6),
                    va="center", fontsize=7.4, color=PAPER)
        x += v + 300
    ax.text(x + 1500, 0, "val %s / test %s" % (format(sz["val_games"], ","), format(sz["test_games"], ",")),
            va="center", fontsize=8, color=INK, weight="bold")
    ax.set_yticks([3, 2, 1, 0])
    ax.set_yticklabels([r[0] for r in rows] + ["Split by game, 80/10/10"])
    ax.set_xlim(0, read * 1.13)
    ax.set_xlabel("games")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: "%dk" % (v / 1000)))
    grid(ax, "x")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    save(fig, "f03_data.png")


# ───────────────────────── results ─────────────────────────

def read_elo():
    with open(p("results/league/elo_random1500.csv"), encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def fig_elo():
    rows = read_elo()
    rows.sort(key=lambda r: float(r["elo"]))
    fig, ax = plt.subplots(figsize=(7.0, 3.3))
    seen = set()
    for i, r in enumerate(rows):
        e, ci = float(r["elo"]), float(r["elo_ci95"])
        c, lab = FAMILY[r["paradigm"]]
        ax.plot([e - ci, e + ci], [i, i], color=c, lw=2.2, solid_capstyle="round", alpha=0.45)
        ax.plot(e, i, "o", ms=7.5, color=c, mec=PAPER, mew=1.4,
                label=lab if lab not in seen else None)
        seen.add(lab)
        ax.text(e + ci + 14, i, "%.1f" % e, va="center", fontsize=7.6, color=INK)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([NICE[r["agent"]] for r in rows])
    ax.axvline(1500, color=GREY, lw=0.8, ls=":")
    ax.set_xlabel("Elo, 95% interval (random fixed at 1500; 100 games per pair, 1,000 per agent)")
    ax.set_xlim(1420, 2640)
    grid(ax, "x")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="lower right", frameon=False, fontsize=7.4, handletextpad=0.3, labelspacing=0.35)
    save(fig, "f04_elo.png")
    return rows


def fig_h2h():
    order = [r["agent"] for r in sorted(read_elo(), key=lambda r: -float(r["elo"]))]
    with open(p("results/league/head_to_head.csv"), encoding="utf-8") as fh:
        rd = list(csv.reader(fh))
    cols = rd[0][1:]
    mat = {row[0]: {c: (float(v) if v else None) for c, v in zip(cols, row[1:])} for row in rd[1:]}
    # the repaired matrix must be score, and symmetric: s(a,b) + s(b,a) = 1
    for a in order:
        for b in order:
            if a != b:
                assert abs(mat[a][b] + mat[b][a] - 1) < 1e-6, (a, b)
    cmap = LinearSegmentedColormap.from_list("rb", [RED, "#F3EEE6", BLUE])
    fig, ax = plt.subplots(figsize=(6.4, 5.0))
    data = [[(mat[a][b] if a != b else float("nan")) for b in order] for a in order]
    im = ax.imshow(data, cmap=cmap, vmin=0, vmax=1)
    for i, a in enumerate(order):
        for j, b in enumerate(order):
            if a == b:
                ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, fc=TINT, ec="none"))
                continue
            v = mat[a][b]
            ax.text(j, i, ("%.2f" % v).lstrip("0") if v < 1 else "1", ha="center", va="center",
                    fontsize=6.8, color=PAPER if abs(v - 0.5) > 0.32 else INK)
    short = {"pikafish_d8": "Pikafish", "minimax_d3": "Minimax d3", "il_human": "Imitation",
             "mcts_v2": "MCTS v2", "minimax_d2": "Minimax d2", "distill_big": "Distil 4x",
             "distill_small": "Distil 1x", "minimax_d1": "Minimax d1", "il_then_ppo": "Imit.>PPO",
             "ppo_scratch": "PPO", "random": "Random"}
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels([short[a] for a in order], rotation=45, ha="right", fontsize=7.6)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([short[a] for a in order], fontsize=7.6)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cb.set_label("score of the row agent (win = 1, draw = 0.5)", fontsize=7.6)
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=7)
    save(fig, "f05_head_to_head.png")


def fig_accuracy():
    with open(p("results/test_report/test_move_accuracy_dedup.csv"), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    order = ["opening", "midgame", "endgame", "overall"]
    rows = {r["phase"]: r for r in rows}
    fig, ax = plt.subplots(figsize=(7.0, 2.5))
    x = range(len(order))
    series = [("top1_unmasked", "top-1, all 2,086 moves", GREY), ("top1_masked", "top-1, legal moves only", BLUE),
              ("top3_masked", "top-3, legal moves only", RED)]
    wdt = 0.26
    for k, (key, lab, c) in enumerate(series):
        xs = [i + (k - 1) * wdt for i in x]
        vs = [float(rows[o][key]) for o in order]
        ax.bar(xs, vs, width=wdt - 0.03, color=c, label=lab, lw=0)
        for xx, v in zip(xs, vs):
            ax.text(xx, v + 0.015, "%.0f" % (v * 100), ha="center", fontsize=7, color=INK)
    ax.set_xticks(list(x))
    ax.set_xticklabels(["%s\n%s positions" % (o.capitalize(), format(int(rows[o]["positions"]), ",")) for o in order],
                       fontsize=7.8)
    ax.set_ylim(0, 1)
    ax.set_ylabel("share of human moves predicted")
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    grid(ax)
    ax.legend(frameon=False, fontsize=7.4, ncol=3, loc="upper right", bbox_to_anchor=(1, 1.13))
    save(fig, "f06_accuracy.png")


def fig_passk():
    d = load("results/pass_at_k/pass_at_k.json")
    c = next(x for x in d["curves"] if x["margin"] == 50)
    n = d["n_positions"]
    ks = [1, 3, 5, 10, 20]
    fig, ax = plt.subplots(figsize=(7.0, 2.7))
    net = [c["pass@%d" % k] for k in ks]
    rnd = [c["rand@%d" % k] for k in ks]
    ax.plot(ks, net, "-o", color=BLUE, lw=2, ms=5, label="network: any of its top-k moves approved")
    ax.plot(ks, rnd, "--o", color=GREY, lw=1.6, ms=4, label="k random legal moves (expected)")
    lo, hi = wilson(c["mcts_approved"], n)
    ax.axhspan(lo, hi, color=RED, alpha=0.15, lw=0)
    ax.axhline(c["mcts_approved"], color=RED, lw=1.6)
    ax.text(26, c["mcts_approved"] - 0.035, "search plays ONE move:\napproved %.3f" % c["mcts_approved"],
            va="top", fontsize=7.4, color=RED, weight="bold")
    ax.axhline(c["human_approved"], color=INK2, lw=1, ls=":")
    ax.text(26, c["human_approved"] + 0.02, "the master's move: %.3f" % c["human_approved"], va="bottom",
            fontsize=7.4, color=INK2)
    for k, v in zip(ks, net):
        ax.text(k, v + 0.035, "%.3f" % v, ha="center", fontsize=7, color=BLUE,
                bbox=dict(fc=PAPER, ec="none", pad=0.6))
    ax.set_xscale("log")
    ax.set_xticks(ks)
    ax.set_xticklabels([str(k) for k in ks])
    ax.set_xlim(0.85, 75)
    ax.set_ylim(0, 1.09)
    ax.set_xlabel("k (how many of the network's best-ranked moves may be tried)")
    ax.set_ylabel("share of 2,000 positions")
    grid(ax)
    ax.legend(frameon=False, fontsize=7.4, loc="lower right", bbox_to_anchor=(0.62, 0.02))
    save(fig, "f07_pass_at_k.png")
    return c


def fig_where():
    w = load("results/where_search_helps/summary.json")
    bins = w["features"]["spread"]["bins"]
    fig, ax = plt.subplots(figsize=(7.0, 2.5))
    xs = range(len(bins))
    g = [b["gain"] * 100 for b in bins]
    lo = [b["gain"] * 100 - b["gain_ci"][0] * 100 for b in bins]
    hi = [b["gain_ci"][1] * 100 - b["gain"] * 100 for b in bins]
    ax.bar(xs, g, color=[RED if v > 3 else "#E3A49F" for v in g], width=0.6, lw=0)
    ax.errorbar(xs, g, yerr=[lo, hi], fmt="none", ecolor=INK, lw=0.9, capsize=3)
    for x, v, b in zip(xs, g, bins):
        ax.text(x + 0.33, v, "+%.1f" % v, va="center", fontsize=7.6, color=INK, weight="bold")
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xticks(list(xs))
    ax.set_xticklabels(["%s\n(%s)" % (lab, ("%d to %d cp" % (b["lo"], b["hi"])) if b["hi"] < 1999 else "%d cp and over" % b["lo"]) for lab, b in
                        zip(["easiest fifth", "second", "middle", "fourth", "hardest fifth"], bins)],
                       fontsize=7.4)
    ax.set_ylabel("search minus network,\npoints approved")
    ax.set_xlabel("positions grouped by how much a typical legal move costs (median loss, centipawns)")
    grid(ax)
    save(fig, "f08_where_search_helps.png")
    return bins


def fig_ablation():
    b3 = load("results/degraded_prior/summary.json")
    c = load("results/value_ablation/summary.json")
    n3, nc = b3["n"], c["n"]
    rows = [
        ("Network alone, top choice", c["arms"]["net top-1"]["approved"]["50"], nc, "none"),
        ("Search, prior made uniform", b3["configs"]["temp:inf,scope:all"]["approved"]["50"], n3, "cut"),
        ("Search, value = random noise", c["arms"]["value:noise"]["approved"]["50"], nc, "cut"),
        ("Search, value = 0", c["arms"]["value:zero"]["approved"]["50"], nc, "cut"),
        ("Search, prior cut to top 1", b3["configs"]["trunc:1,scope:all"]["approved"]["50"], n3, "cut"),
        ("Search, prior cut to top 5", b3["configs"]["trunc:5,scope:all"]["approved"]["50"], n3, "keep"),
        ("Search, unmodified", c["arms"]["value:net"]["approved"]["50"], nc, "full"),
    ]
    col = {"none": GREY, "cut": "#E3A49F", "keep": "#7F96E6", "full": BLUE}
    fig, ax = plt.subplots(figsize=(7.0, 2.9))
    ys = list(range(len(rows)))[::-1]
    for y, (lab, v, n, g) in zip(ys, rows):
        lo, hi = wilson(v, n)
        ax.barh(y, v, height=0.64, color=col[g], lw=0)
        ax.errorbar(v, y, xerr=[[v - lo], [hi - v]], color=INK, lw=0.9, capsize=2.5)
        ax.text(hi + 0.008, y, "%.3f" % v, va="center", fontsize=7.6, color=INK, weight="bold")
    ax.axvline(rows[0][1], color=INK2, lw=1, ls="--")
    ax.text(rows[0][1], ys[0] + 0.62, "  network alone", fontsize=7, color=INK2, va="bottom")
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows])
    ax.set_xlim(0.4, 0.83)
    ax.set_xlabel("share of moves approved by Pikafish (within 50cp of its best), 2,000 positions, 95% interval")
    grid(ax, "x")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    save(fig, "f09_ablation.png")
    return rows


def fig_saturation():
    s = load("results/sim_saturation/summary.json")
    n = s["n"]
    lg = load("results/sim_saturation_long/summary.json")
    assert lg["n"] == n
    for k in ("400", "800"):
        assert abs(lg["levels"][k]["approved"]["50"] - s["levels"][k]["approved"]["50"]) < 1e-9
    for k, v in lg["levels"].items():
        s["levels"].setdefault(k, v)
    sims = sorted(int(k) for k in s["levels"] if int(k) > 0)
    ap = [s["levels"][str(k)]["approved"]["50"] for k in sims]
    ci = [wilson(x, n) for x in ap]
    top1 = s["levels"]["0"]["approved"]["50"]
    r1 = [s["levels"][str(k)]["rank1"] for k in sims]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.6), gridspec_kw={"wspace": 0.3})
    lo0, hi0 = wilson(top1, n)
    a.axhspan(lo0, hi0, color=GREY, alpha=0.2, lw=0)
    a.axhline(top1, color=INK2, lw=1, ls="--")
    a.text(sims[-1], top1 - 0.01, "network alone", ha="right", va="top", fontsize=7.2, color=INK2)
    a.fill_between(sims, [l for l, _ in ci], [h for _, h in ci], color=BLUE, alpha=0.15, lw=0)
    a.plot(sims, ap, "-o", color=BLUE, lw=2, ms=4.5)
    for k, v in zip(sims, ap):
        if k in (25, 100, 400, 3200):
            a.text(k, v + 0.012, "%.3f" % v, ha="center", fontsize=7, color=BLUE)
    lab = lambda k: "%gk" % (k / 1000) if k >= 1000 else str(k)  # noqa: E731
    for ax in (a, b):
        ax.set_xscale("log", base=2)
        ax.set_xticks(sims)
        ax.set_xticklabels([lab(k) for k in sims], fontsize=7.4)
        ax.set_xlabel("simulations per move")
        grid(ax)
    a.set_ylim(0.62, 0.82)
    a.set_ylabel("share approved (50cp)")
    a.set_title("Approval: still rising at 3,200", loc="left")
    b.plot(sims, r1, "-o", color=RED, lw=2, ms=4.5)
    b.set_ylim(0.4, 0.85)
    b.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    b.set_ylabel("share of positions")
    b.set_title("How often search keeps the first choice", loc="left")
    save(fig, "f10_saturation.png")
    return sims, ap, r1


def fig_noise():
    c = load("results/value_ablation/summary.json")
    n = c["gauss_n"]
    arms = {k: v for k, v in c["arms"].items() if k.startswith("value:gauss:")}
    sig = sorted(float(k.split(":")[2]) for k in arms)
    ap = [arms["value:gauss:%g" % s]["approved"]["50"] for s in sig]
    ci = [wilson(x, n) for x in ap]
    top1, full = c["gauss_ref"]["net top-1"], c["gauss_ref"]["value:net"]
    fig, ax = plt.subplots(figsize=(3.6, 2.5))
    ax.axhline(top1, color=INK2, lw=1, ls="--")
    ax.axhline(full, color=BLUE, lw=1, ls=":")
    tr = ax.get_yaxis_transform()
    ax.text(1.02, top1, "network\nalone", transform=tr, va="center", fontsize=7, color=INK2)
    ax.text(1.02, full, "exact\nvalue", transform=tr, va="center", fontsize=7, color=BLUE)
    ax.errorbar(sig, ap, yerr=[[x - l for x, (l, _) in zip(ap, ci)], [h - x for x, (_, h) in zip(ap, ci)]],
                color=RED, lw=2, marker="o", ms=4.5, capsize=2.5, elinewidth=0.9)
    ax.set_xscale("log", base=2)
    ax.set_xticks(sig)
    ax.set_xticklabels(["%g" % s for s in sig])
    ax.set_xlabel("noise added to the value (s.d.)")
    ax.set_ylabel("share approved, 500 positions")
    grid(ax)
    save(fig, "f11_value_noise.png")


def fig_timeline():
    import datetime as dt
    D = lambda m, d: dt.date(2026, m, d)  # noqa: E731
    phases = [
        ("Foundations: rules, network, agents, data", D(9, 19), D(9, 23), INK),
        ("Training every agent on one laptop", D(10, 1), D(10, 26), BLUE),
        ("Proposal, presentations, web demo", D(11, 1), D(11, 18), GOLD),
        ("Paper, joint league, three bugs found", D(11, 19), D(12, 6), VIOLET),
        ("Mechanism experiments", D(12, 10), D(12, 14), RED),
        ("Demo aligned with the experiments", D(12, 15), D(12, 17), JADE),
    ]
    marks = [(D(11, 22), "supervisor: a 'why it works' paper"), (D(12, 5), "league done: 5,500 games")]
    fig, ax = plt.subplots(figsize=(7.0, 2.5))
    for i, (lab, a, b, c) in enumerate(phases):
        y = len(phases) - 1 - i
        ax.barh(y, (b - a).days + 1, left=a, height=0.55, color=c, lw=0)
        ax.text(b + dt.timedelta(days=1.2), y, lab, va="center", fontsize=7.6, color=INK)
    for (d, t), yy in zip(marks, (len(phases) - 0.25, len(phases) - 0.85)):
        ax.axvline(d, color=RED, lw=0.8, ls=":")
        ax.text(d + dt.timedelta(days=1), yy, t, fontsize=6.8, color=RED, ha="left",
                bbox=dict(fc=PAPER, ec="none", pad=0.8))
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlim(D(9, 15), D(12, 31) + dt.timedelta(days=28))
    ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator())
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %Y"))
    ax.set_ylim(-0.6, len(phases) + 0.2)
    grid(ax, "x")
    save(fig, "f12_timeline.png")


def main():
    os.makedirs(OUT, exist_ok=True)
    fig_apparatus()
    fig_network()
    fig_data()
    fig_elo()
    fig_h2h()
    fig_accuracy()
    fig_passk()
    fig_where()
    fig_ablation()
    fig_saturation()
    fig_noise()
    fig_timeline()


if __name__ == "__main__":
    main()
