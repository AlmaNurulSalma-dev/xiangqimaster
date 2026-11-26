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

# F1's palette, settled by the author over five rounds with an image model. The
# rule that made it stop looking like an infographic: boxes stay white with a
# thin slate outline, and colour appears only inside the small pictograms.
SLATE = "#3A4A58"
INK = {"search": "#2F5C8A", "imitation": "#2E6B45",
       "selfplay": "#9A6B16", "guided": "#5B3D7A"}
TINT = {"search": "#D3E2F2", "imitation": "#D6EBDD",
        "selfplay": "#F2E3C4", "guided": "#E2D7EC"}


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


def arrow(ax, p, q, lw=LW, shrink=0.0, color="black"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=9,
                                 linewidth=lw, color=color,
                                 shrinkA=shrink, shrinkB=shrink, zorder=3))


def save(fig, name):
    path = os.path.join(OUTDIR, name)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print("wrote", os.path.relpath(path, ROOT), os.path.getsize(path), "bytes")


# --- F1. The shared apparatus --------------------------------------------
# The pictograms. Each takes a centre and a half-size so that the two trees are
# literally the same function called twice: an image model could not be made to
# draw them identically across five attempts, and their identity is the claim
# the fourth box makes.
def _tree(ax, cx, cy, s, key, alternate=False):
    """A symmetric three-level binary tree: 1 root, 2, then 4 leaves."""
    ink, tint = INK[key], TINT[key]
    levels = [[0.0], [-1.0, 1.0], [-1.5, -0.5, 0.5, 1.5]]
    r = 0.165 * s
    pts = []
    for li, xs in enumerate(levels):
        y = cy + s * (0.85 - li * 0.85)
        pts.append([(cx + x * s * 0.62, y) for x in xs])
    for i, (x, y) in enumerate(pts[1]):
        ax.plot([pts[0][0][0], x], [pts[0][0][1], y], color=ink, lw=LW, zorder=3)
    for i, (x, y) in enumerate(pts[2]):
        px, py = pts[1][i // 2]
        ax.plot([px, x], [py, y], color=ink, lw=LW, zorder=3)
    for li, row in enumerate(pts):
        for j, (x, y) in enumerate(row):
            # Alternating fills read as the two players taking turns, which is
            # what adversarial search is. Kept from the image model's version.
            dark = alternate and (li % 2 == 0)
            ax.add_patch(Circle((x, y), r, facecolor=ink if dark else tint,
                                edgecolor=ink, linewidth=LW, zorder=4))


def _sheets(ax, cx, cy, s, key):
    """A short stack of game records with an arrow leaving it."""
    ink, tint = INK[key], TINT[key]
    w, h = 1.05 * s, 1.35 * s
    for k in (2, 1, 0):
        off = 0.17 * s * k
        ax.add_patch(Rectangle((cx - w / 2 - off + 0.2 * s, cy - h / 2 + off),
                               w, h, facecolor=tint, edgecolor=ink,
                               linewidth=LW, zorder=3 + (2 - k)))
    for k in range(3):
        y = cy + 0.34 * s - k * 0.33 * s
        ax.plot([cx - 0.28 * s, cx + 0.42 * s], [y, y], color=ink, lw=LW,
                zorder=7)
    ax.add_patch(FancyArrowPatch((cx + 0.95 * s, cy), (cx + 1.75 * s, cy),
                                 arrowstyle="-|>", mutation_scale=8,
                                 linewidth=LW, color=ink, zorder=5))


def _cycle(ax, cx, cy, s, key):
    """Two squares with a closed loop of arrows between them."""
    ink, tint = INK[key], TINT[key]
    d = 0.46 * s
    for sx in (-1.0, 1.0):
        ax.add_patch(Rectangle((cx + sx * 0.95 * s - d / 2, cy - d / 2), d, d,
                               facecolor=tint, edgecolor=ink, linewidth=LW,
                               zorder=4))
    for rad, y in ((-0.55, 1.0), (-0.55, -1.0)):
        a = (cx - 0.95 * s, cy + y * 0.1 * s)
        b = (cx + 0.95 * s, cy + y * 0.1 * s)
        p, q = (a, b) if y > 0 else (b, a)
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=8,
                                     linewidth=LW, color=ink,
                                     shrinkA=9, shrinkB=9,
                                     connectionstyle="arc3,rad=%.2f" % rad,
                                     zorder=3))


def _grid(ax, cx, cy, s, nx=9, ny=10):
    """An empty board grid, taller than it is wide. Nothing inside it."""
    w = s * 0.86
    h = w * (ny - 1) / (nx - 1)
    x0, y0 = cx - w / 2, cy - h / 2
    for i in range(nx):
        x = x0 + w * i / (nx - 1)
        ax.plot([x, x], [y0, y0 + h], color=SLATE, lw=0.55, zorder=3)
    for j in range(ny):
        y = y0 + h * j / (ny - 1)
        ax.plot([x0, x0 + w], [y, y], color=SLATE, lw=0.55, zorder=3)


def _matrix(ax, cx, cy, s, n=6):
    """A round-robin matrix whose shaded diagonal is the unplayed self-pairings."""
    w = s * 0.86
    c = w / n
    x0, y0 = cx - w / 2, cy - w / 2
    for i in range(n):
        for j in range(n):
            fc = SLATE if i == j else "white"
            ax.add_patch(Rectangle((x0 + j * c, y0 + (n - 1 - i) * c), c, c,
                                   facecolor=fc, edgecolor=SLATE, linewidth=0.55,
                                   zorder=3))


def f1():
    fig, ax = axes(9.0, 5.2, (0, 100), (0, 57))

    def panel(x, y, w, h):
        ax.add_patch(Rectangle((x, y), w, h, facecolor="white",
                               edgecolor=SLATE, linewidth=LW, zorder=2))

    # left and right columns: the apparatus every arm shares
    panel(3, 10, 19, 34)
    _grid(ax, 12.5, 33.5, 15.0)
    ax.text(12.5, 20.0, "Shared\nenvironment", ha="center", va="center",
            fontsize=12.5, color="black")
    ax.text(12.5, 6.4, "board representation\naction space\nnetwork architecture",
            ha="center", va="center", fontsize=9.6, color="black")

    panel(78, 10, 19, 34)
    _matrix(ax, 87.5, 33.5, 15.0)
    ax.text(87.5, 19.0, "Shared\nevaluation\nleague", ha="center", va="center",
            fontsize=12.5, color="black")
    ax.text(87.5, 6.8, "colour-balanced\nrandomised openings",
            ha="center", va="center", fontsize=9.6, color="black")

    # the four methods, each box white with its pictogram in its own colour
    boxes = [
        ("Adversarial search", "search", "tree_alt"),
        ("Imitation of human play", "imitation", "sheets"),
        ("Self-play reinforcement learning", "selfplay", "cycle"),
        ("Search guided by a learned network", "guided", "tree_net"),
    ]
    bx, bw, bh, gap = 35, 30, 9.2, 1.5
    top = 48.5
    targets = [40.0, 35.0, 30.0, 25.0]
    for k, (label, key, glyph) in enumerate(boxes):
        y = top - (k + 1) * bh - k * gap
        panel(bx, y, bw, bh)
        gy = y + bh * 0.66
        ty = y + bh * 0.21
        if glyph == "tree_alt":
            _tree(ax, bx + bw / 2, gy, 2.6, key, alternate=True)
        elif glyph == "sheets":
            _sheets(ax, bx + bw / 2 - 1.0, gy, 2.3, key)
        elif glyph == "cycle":
            _cycle(ax, bx + bw / 2, gy, 2.4, key)
        else:
            _tree(ax, bx + bw / 2 - 3.4, gy, 2.6, key)
            ax.add_patch(Rectangle((bx + bw / 2 + 2.6, gy - 0.85), 3.6, 1.7,
                                   facecolor=TINT[key], edgecolor=INK[key],
                                   linewidth=LW, zorder=4))
            ax.add_patch(FancyArrowPatch((bx + bw / 2 + 2.4, gy),
                                         (bx + bw / 2 + 0.3, gy),
                                         arrowstyle="-|>", mutation_scale=8,
                                         linewidth=LW, color=INK[key], zorder=4))
        ax.text(bx + bw / 2, ty, label, ha="center", va="center", fontsize=10.2,
                color="black")
        arrow(ax, (22.4, 27.0), (34.4, y + bh / 2), color=SLATE)
        arrow(ax, (bx + bw + 0.4, y + bh / 2), (77.4, targets[k]), color=SLATE)

    ax.text(50, 52.8, "Random player, the floor", ha="center", va="center",
            fontsize=10.2, color="black")
    ax.text(50, 4.0, "Pikafish engine, the ceiling", ha="center", va="center",
            fontsize=10.2, color="black")
    save(fig, "f1.png")


# --- F2. What transferred from what ---------------------------------------
def f2():
    # Colour carries provenance here, and it is borrowed from F1 on purpose:
    # green is the imitation arm there, so a green compartment is one that came
    # from the imitation network and a white one started from fresh weights.
    IL = INK["imitation"]
    BODY = TINT["imitation"]
    HEADS = "#B7DCC4"

    fig, ax = axes(9.0, 4.9, (0, 100), (0, 54))
    bw, bh = 20.0, 21.0

    def split_box(x, y, label, heads_fc, heads_text, body_text, heads_ec=None):
        ax.add_patch(Rectangle((x, y), bw, bh * 2 / 3, facecolor=BODY,
                               edgecolor=IL, linewidth=LW, zorder=2))
        ax.add_patch(Rectangle((x, y + bh * 2 / 3), bw, bh / 3,
                               facecolor=heads_fc,
                               edgecolor=heads_ec or IL, linewidth=LW, zorder=2))
        ax.text(x + bw / 2, y + bh + 2.4, label, ha="center", va="center",
                fontsize=11.0, fontweight="bold", color="black")
        ax.text(x + bw / 2, y + bh * 5 / 6, heads_text, ha="center",
                va="center", fontsize=8.8, color="black")
        ax.text(x + bw / 2, y + bh / 3, body_text, ha="center", va="center",
                fontsize=8.8, color="black")

    # The whole-network descendant goes above and the body-only one below, so
    # that its arrows rise and the single arrow falls. With the two swapped they
    # cross in mid-air, which reads as though both transfers were the same.
    split_box(4, 16, "il_agent2_phase1", HEADS, "policy and\nvalue heads",
              "shared body\nconv and\nresidual tower")
    split_box(70, 29, "mcts_agent3_v2", HEADS, "policy and\nvalue heads",
              "shared body")
    split_box(70, 3, "ppo_agent2", "white", "fresh\nheads", "shared body",
              heads_ec=SLATE)

    # One arrow per compartment that actually moves. An earlier version drew the
    # whole-network transfer as a broad tapering band, which looked like a
    # different kind of thing rather than two transfers instead of one.
    arrow(ax, (24.4, 34.0), (69.4, 44.0), color=IL)   # heads -> mcts heads
    arrow(ax, (24.4, 25.0), (69.4, 36.0), color=IL)   # body  -> mcts body
    ax.text(46, 42.2, "heads", ha="center", va="center", fontsize=10.0,
            color="black")
    ax.text(46, 28.8, "body", ha="center", va="center", fontsize=10.0,
            color="black")

    arrow(ax, (24.4, 20.0), (69.4, 10.0), color=IL)   # body  -> ppo body
    ax.text(46, 13.6, "body only, heads start fresh", ha="center", va="center",
            fontsize=10.0, color="black")
    save(fig, "f2.png")


# --- F3. A three-cycle -----------------------------------------------------
def f3():
    # Amber is the self-play arm in F1, and cycling is what self-play against a
    # single latest checkpoint risks, so the cycle is drawn in that colour. F3
    # and F4 share it because they are two views of the same phenomenon.
    ink, tint = INK["selfplay"], TINT["selfplay"]
    fig, ax = axes(4.4, 4.4, (0, 50), (0, 50))
    r = 5.0
    pts = {"A": (25, 40), "B": (40, 14), "C": (10, 14)}
    for a, b in (("A", "B"), ("B", "C"), ("C", "A")):
        ax.add_patch(FancyArrowPatch(pts[a], pts[b], arrowstyle="-|>",
                                     mutation_scale=11, linewidth=1.1,
                                     color=ink, shrinkA=r * 5.6,
                                     shrinkB=r * 5.6,
                                     connectionstyle="arc3,rad=-0.22",
                                     zorder=3))
    for name, (x, y) in pts.items():
        ax.add_patch(Circle((x, y), r, facecolor=tint, edgecolor=ink,
                            linewidth=LW, zorder=4))
        ax.text(x, y, name, ha="center", va="center", fontsize=12,
                color="black", zorder=5)
    ax.text(38.5, 30.0, "beats", ha="center", va="center", fontsize=9.0,
            rotation=-60, color="black")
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
    ax.fill(xs, ys, facecolor=TINT["selfplay"], edgecolor=INK["selfplay"],
            linewidth=LW, zorder=2)

    arrow(ax, (9.0, base), (9.0, base + height), color=SLATE)
    ax.text(6.4, base + height / 2, "transitive strength", ha="center",
            va="center", fontsize=9.0, rotation=90)

    ax.add_patch(FancyArrowPatch((cx - half, 3.0), (cx + half, 3.0),
                                 arrowstyle="<|-|>", mutation_scale=9,
                                 linewidth=LW, color=SLATE, zorder=3))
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
