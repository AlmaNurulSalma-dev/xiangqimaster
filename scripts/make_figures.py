"""Draw the schematic figures for research/22_implementable_ideas.md.

    C:\\Users\\kinet\\xiangqi-venv\\Scripts\\python.exe scripts/make_figures.py

Writes research/papers/figures/f1.png through f4.png at 300 dpi.

WHY THESE ARE DRAWN AND NOT GENERATED. An earlier attempt specified these four
as prompts for an image model, with the labels to be added afterwards in Word.
The generated F1 came back as five empty rectangles, which is exactly what the
prompt asked for and exactly as useless as it sounds: a box-and-arrow diagram
carries its meaning in its labels, and an image model cannot be told to put a
specific word in a specific box. Drawing them here fixes the geometry, sets the
labels in the document's own typeface, and makes the figures regenerable. An
image model is still the right tool for a picture that is illustrative rather
than structural; it is the wrong tool for a diagram.

Conventions, matching the document: Times New Roman, black on white, one light
grey fill, thin uniform lines, and no em dash or en dash in any label.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, Circle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "research", "papers", "figures")
os.makedirs(OUTDIR, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "savefig.dpi": 300,
    "savefig.facecolor": "white",
})

GREY = "#ececec"
MID = "#bfbfbf"
DARK = "#8c8c8c"
LW = 0.9


def axes(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    return fig, ax


def box(ax, x, y, w, h, fc="white"):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor="black",
                           linewidth=LW, zorder=2))


def arrow(ax, p, q, lw=LW, shrink=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=9,
                                 linewidth=lw, color="black",
                                 shrinkA=shrink, shrinkB=shrink, zorder=3))


def save(fig, name):
    path = os.path.join(OUTDIR, name)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print("wrote", os.path.relpath(path, ROOT), os.path.getsize(path), "bytes")


# --- F1. The shared apparatus --------------------------------------------
def f1():
    fig, ax = axes(9.0, 4.4, (0, 100), (0, 49))
    box(ax, 4, 11, 16, 27, GREY)
    ax.text(12, 24.5, "Shared\nenvironment", ha="center", va="center", fontsize=12.5)
    ax.text(12, 8.0, "board representation\naction space\nnetwork architecture",
            ha="center", va="center", fontsize=9.2)

    box(ax, 80, 11, 16, 27, GREY)
    ax.text(88, 24.5, "Shared\nevaluation\nleague", ha="center", va="center", fontsize=12.5)
    ax.text(88, 8.0, "colour-balanced\nrandomised openings",
            ha="center", va="center", fontsize=9.2)

    names = ["Adversarial search", "Imitation of human play",
             "Self-play reinforcement\nlearning",
             "Search guided by a\nlearned network"]
    ys = [34.0, 26.5, 19.0, 11.5]
    # The incoming arrows land at four separate points on the league's edge.
    # Converging them all on one point draws a black blob where the heads meet.
    targets = [33.0, 27.5, 22.0, 16.5]
    for name, y, ty in zip(names, ys, targets):
        box(ax, 36, y, 28, 6.0)
        ax.text(50, y + 3.0, name, ha="center", va="center", fontsize=10.2)
        arrow(ax, (20, 24.5), (35.4, y + 3.0))
        arrow(ax, (64.6, y + 3.0), (79.6, ty))

    ax.text(50, 44.5, "Random player, the floor", ha="center", va="center", fontsize=10.2)
    ax.text(50, 4.0, "Pikafish engine, the ceiling", ha="center", va="center", fontsize=10.2)
    save(fig, "f1.png")


# --- F2. What transferred from what ---------------------------------------
def f2():
    fig, ax = axes(9.0, 4.8, (0, 100), (0, 53))
    bw, bh = 19.0, 21.0

    def split_box(x, y, upper_fc, label, upper_text, lower_text):
        box(ax, x, y, bw, bh * 2 / 3, MID)
        box(ax, x, y + bh * 2 / 3, bw, bh / 3, upper_fc)
        ax.text(x + bw / 2, y + bh + 2.6, label, ha="center", va="center",
                fontsize=11.0, fontweight="bold")
        ax.text(x + bw / 2, y + bh * 5 / 6, upper_text, ha="center", va="center",
                fontsize=8.8)
        ax.text(x + bw / 2, y + bh / 3, lower_text, ha="center", va="center",
                fontsize=8.8)

    # The whole-network descendant goes above and the body-only one below, so
    # that the broad band rises and the thin arrow falls. With the two swapped
    # they cross in mid-air, which reads as though both transfers were the same.
    split_box(5, 16, DARK, "il_agent2_phase1", "policy and\nvalue heads",
              "shared body\nconv and\nresidual tower")
    split_box(70, 29, DARK, "mcts_agent3_v2", "policy and\nvalue heads",
              "shared body")
    split_box(70, 3, "white", "ppo_agent2", "fresh\nheads", "shared body")

    # One arrow per compartment that actually moves. An earlier version drew the
    # whole-network transfer as a broad tapering band, which looked like a
    # different kind of thing rather than two transfers instead of one.
    arrow(ax, (24.5, 34.0), (69.4, 44.0))   # heads   -> mcts heads
    arrow(ax, (24.5, 25.0), (69.4, 36.0))   # body    -> mcts body
    ax.text(46, 42.0, "heads", ha="center", va="center", fontsize=10.0)
    ax.text(46, 28.6, "body", ha="center", va="center", fontsize=10.0)

    arrow(ax, (24.5, 20.0), (69.4, 10.0))   # body    -> ppo body
    ax.text(46, 13.4, "body only, heads start fresh", ha="center", va="center",
            fontsize=10.0)
    save(fig, "f2.png")


# --- F3. A three-cycle -----------------------------------------------------
def f3():
    fig, ax = axes(4.4, 4.4, (0, 50), (0, 50))
    r = 5.0
    pts = {"A": (25, 40), "B": (40, 14), "C": (10, 14)}
    for name, (x, y) in pts.items():
        ax.add_patch(Circle((x, y), r, facecolor=GREY, edgecolor="black",
                            linewidth=LW, zorder=2))
        ax.text(x, y, name, ha="center", va="center", fontsize=12)
    for a, b in (("A", "B"), ("B", "C"), ("C", "A")):
        ax.add_patch(FancyArrowPatch(pts[a], pts[b], arrowstyle="-|>",
                                     mutation_scale=11, linewidth=LW,
                                     color="black", shrinkA=r * 5.6,
                                     shrinkB=r * 5.6,
                                     connectionstyle="arc3,rad=-0.22",
                                     zorder=3))
    ax.text(38.5, 30.0, "beats", ha="center", va="center", fontsize=9.0,
            rotation=-60)
    save(fig, "f3.png")


# --- F4. The spinning top --------------------------------------------------
def f4():
    import numpy as np
    fig, ax = axes(4.2, 5.2, (0, 42), (0, 52))
    y = np.linspace(0, 1, 400)
    # Pointed at both ends and widest in the middle. The exponent above one is
    # what makes the top a spike rather than a dome: the narrow top is the part
    # that carries the argument, since it is where the cycles disappear.
    w = np.sin(np.pi * y) ** 1.35
    cx, base, height, half = 24.0, 6.0, 38.0, 9.0
    xs = np.concatenate([cx + half * w, (cx - half * w)[::-1]])
    ys = np.concatenate([base + height * y, (base + height * y)[::-1]])
    ax.fill(xs, ys, facecolor=GREY, edgecolor="black", linewidth=LW, zorder=2)

    arrow(ax, (9.0, base), (9.0, base + height))
    ax.text(6.4, base + height / 2, "transitive strength", ha="center",
            va="center", fontsize=9.0, rotation=90)

    ax.add_patch(FancyArrowPatch((cx - half, 3.0), (cx + half, 3.0),
                                 arrowstyle="<|-|>", mutation_scale=9,
                                 linewidth=LW, color="black", zorder=3))
    ax.text(cx, 0.8, "extent of non-transitivity", ha="center", va="center",
            fontsize=9.0)
    ax.text(cx + half + 1.4, base + height * 0.5, "intermediate skill",
            ha="left", va="center", fontsize=9.0)
    save(fig, "f4.png")


if __name__ == "__main__":
    f1()
    f2()
    f3()
    f4()
