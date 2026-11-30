"""Draw the three schematic figures for the report.

    C:\\Users\\kinet\\xiangqi-venv\\Scripts\\python.exe scripts/draw_schematics.py

Writes, at 300 dpi, into research/papers/figures/:
    apparatus.png   the shared apparatus, Section IV
    warmstart.png   what each descendant inherited, Section IX-A

WHY THESE ARE DRAWN AND NOT GENERATED. The layout follows a reference the author
chose after several rounds with an image model: white boxes with one thin slate
outline, a small coloured pictogram at the left of each box, a hairline rule
between pictogram and label, and braces rather than boxes for the floor and the
ceiling. The style the model could produce; the geometry it could not. Across
attempts the boxes came out different sizes, the arrows into the league
converged on one point or went missing entirely, and the two search trees that
must be identical differed every time.

What the layout code guarantees, because each of these failed when left to
chance: one size for every box in a column, computed once and reused; every
arrow landing at its own point on an edge; and the two trees drawn by the same
function called twice, so they cannot differ.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGDIR = os.path.join(ROOT, "research", "papers", "figures")

SLATE = "#3A4A58"
LW = 0.9
INK = {"search": "#2F5C8A", "imitation": "#2E6B45", "selfplay": "#9A6B16",
       "guided": "#5B3D7A", "hub": SLATE}
TINT = {"search": "#D3E2F2", "imitation": "#D6EBDD", "selfplay": "#F2E3C4",
        "guided": "#E2D7EC", "hub": "#DBE1E7"}

# Set once, at import: the labels must be the document's own typeface, and a
# figure that silently falls back to the sans-serif default looks pasted in.
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "savefig.dpi": 300,
    "savefig.facecolor": "white",
})


# --- primitives -----------------------------------------------------------
def canvas(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.subplots_adjust(left=0.005, right=0.995, top=0.995, bottom=0.005)
    return fig, ax


def box(ax, x, y, w, h):
    ax.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor=SLATE,
                           linewidth=LW, zorder=2))


def arrow(ax, p, q, color=SLATE, scale=8):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=scale,
                                 linewidth=LW, color=color, zorder=3))


def rule(ax, x, y0, y1):
    """The hairline between a pictogram and its label."""
    ax.plot([x, x], [y0, y1], color=SLATE, lw=0.7, zorder=3)


def brace(ax, x0, x1, y, depth, up=True):
    """A bracket with a central stem, opening toward the boxes it gathers."""
    s = 1.0 if up else -1.0
    ax.plot([x0, x1], [y, y], color=SLATE, lw=0.8, zorder=3)
    for x in (x0, x1):
        ax.plot([x, x], [y, y - s * depth], color=SLATE, lw=0.8, zorder=3)
    mx = (x0 + x1) / 2
    ax.plot([mx, mx], [y, y + s * depth], color=SLATE, lw=0.8, zorder=3)


def stem(ax, x, y0, y1):
    ax.plot([x, x], [y0, y1], color=SLATE, lw=0.8, zorder=3)


def spread(lo, hi, n):
    """n points evenly inset from both ends, so no two arrowheads coincide."""
    step = (hi - lo) / (n + 1)
    return [lo + step * (i + 1) for i in range(n)]


def save(fig, name):
    os.makedirs(FIGDIR, exist_ok=True)
    path = os.path.join(FIGDIR, name)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("wrote", os.path.relpath(path, ROOT), os.path.getsize(path), "bytes")


# --- pictograms -----------------------------------------------------------
def tree(ax, cx, cy, s, key, alternate=False):
    """Three levels, seven nodes, four leaves. Called twice, identically."""
    ink, tint = INK[key], TINT[key]
    rows = [[0.0], [-1.0, 1.0], [-1.5, -0.5, 0.5, 1.5]]
    pts = [[(cx + x * s * 0.58, cy + s * (0.78 - i * 0.78)) for x in xs]
           for i, xs in enumerate(rows)]
    for x, y in pts[1]:
        ax.plot([pts[0][0][0], x], [pts[0][0][1], y], color=ink, lw=LW, zorder=3)
    for i, (x, y) in enumerate(pts[2]):
        px, py = pts[1][i // 2]
        ax.plot([px, x], [py, y], color=ink, lw=LW, zorder=3)
    for i, row in enumerate(pts):
        for x, y in row:
            dark = alternate and i % 2 == 0
            ax.add_patch(Circle((x, y), 0.15 * s,
                                facecolor=ink if dark else "white",
                                edgecolor=ink, linewidth=LW, zorder=4))


def sheets(ax, cx, cy, s, key):
    ink, tint = INK[key], TINT[key]
    w, h = 1.15 * s, 1.0 * s
    for k in (2, 1, 0):
        off = 0.16 * s * k
        ax.add_patch(Rectangle((cx - w / 2 - off, cy - h / 2 + off), w, h,
                               facecolor=tint, edgecolor=ink, linewidth=LW,
                               zorder=3 + (2 - k)))
    for k in range(3):
        y = cy + 0.24 * s - k * 0.24 * s
        ax.plot([cx - 0.42 * s, cx + 0.42 * s], [y, y], color=ink, lw=LW,
                zorder=7)


def cycle(ax, cx, cy, s, key):
    ink, tint = INK[key], TINT[key]
    d = 0.48 * s
    for sx in (-1.0, 1.0):
        ax.add_patch(Rectangle((cx + sx * 0.85 * s - d / 2, cy - d / 2), d, d,
                               facecolor=tint, edgecolor=ink, linewidth=LW,
                               zorder=4))
    for sign in (1.0, -1.0):
        a = (cx - sign * 0.85 * s, cy + sign * 0.06 * s)
        b = (cx + sign * 0.85 * s, cy + sign * 0.06 * s)
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=7,
                                     linewidth=LW, color=ink, shrinkA=7,
                                     shrinkB=7,
                                     connectionstyle="arc3,rad=-0.6", zorder=3))


def board(ax, cx, cy, s, nx=9, ny=10):
    """A Xiangqi board: nine files, ten ranks, the river and both palaces."""
    ink = INK["hub"]
    w = s
    h = w * (ny - 1) / (nx - 1)
    x0, y0 = cx - w / 2, cy - h / 2
    cw, ch = w / (nx - 1), h / (ny - 1)
    for i in range(nx):
        x = x0 + cw * i
        if i in (0, nx - 1):
            ax.plot([x, x], [y0, y0 + h], color=ink, lw=0.6, zorder=3)
        else:
            ax.plot([x, x], [y0, y0 + ch * 4], color=ink, lw=0.6, zorder=3)
            ax.plot([x, x], [y0 + ch * 5, y0 + h], color=ink, lw=0.6, zorder=3)
    for j in range(ny):
        y = y0 + ch * j
        ax.plot([x0, x0 + w], [y, y], color=ink, lw=0.6, zorder=3)
    for base in (0, ny - 3):
        px, py = x0 + cw * 3, y0 + ch * base
        ax.plot([px, px + cw * 2], [py, py + ch * 2], color=ink, lw=0.6, zorder=3)
        ax.plot([px, px + cw * 2], [py + ch * 2, py], color=ink, lw=0.6, zorder=3)


def matrix(ax, cx, cy, s, n=6):
    """A round-robin matrix. Only the diagonal is shaded: no agent plays itself."""
    c = s / n
    x0, y0 = cx - s / 2, cy - s / 2
    for i in range(n):
        for j in range(n):
            ax.add_patch(Rectangle((x0 + j * c, y0 + (n - 1 - i) * c), c, c,
                                   facecolor=INK["hub"] if i == j else "white",
                                   edgecolor=INK["hub"], linewidth=0.55,
                                   zorder=3))


# --- figure A, the shared apparatus ---------------------------------------
METHODS = [
    ("Adversarial search", "search", "tree_alt"),
    ("Imitation of human play", "imitation", "sheets"),
    ("Self-play reinforcement\nlearning", "selfplay", "cycle"),
    ("Search guided by a\nlearned network", "guided", "tree_net"),
]


def apparatus():
    """Laid out as one column, top to bottom, not three columns across the page.

    Across the page it was a full-width float, and a full-width float must start
    a new page, which left most of the preceding page empty. Sideways it also
    forced the labels down to about 4 pt once scaled into a column. Vertically
    it fits a column at its own size, so it breaks nothing and stays readable.
    """
    rows = ([("Random player, the floor", "hub", None)]
            + list(METHODS)
            + [("Pikafish engine, the ceiling", "hub", None)])

    rh, gap, hub_h, link = 8.4, 1.3, 13.0, 5.0
    height = hub_h + link + len(rows) * rh + (len(rows) - 1) * gap + link + hub_h
    fig, ax = canvas(3.4, 3.4 * height / 100.0, (0, 100), (0, height))

    def hub(y, pic, title, lines):
        box(ax, 0, y, 100, hub_h)
        pic(ax, 11.0, y + hub_h / 2, 11.0)
        rule(ax, 22.0, y + 1.2, y + hub_h - 1.2)
        ax.text(26.0, y + hub_h * 0.66, title, ha="left", va="center",
                fontsize=8.2, color="black")
        ax.text(26.0, y + hub_h * 0.26, lines, ha="left", va="center",
                fontsize=6.3, color="black")

    y = height - hub_h
    hub(y, board, "Shared environment",
        "board representation  ·  action space  ·  network architecture")
    arrow(ax, (50, y), (50, y - link + 0.4), scale=7)
    y -= link

    top_of_stack = y
    for label, key, glyph in rows:
        y -= rh
        box(ax, 0, y, 100, rh)
        gy = y + rh / 2
        if glyph is None:
            ax.text(50, gy, label, ha="center", va="center", fontsize=7.4,
                    color="black", style="italic")
            continue
        if glyph == "tree_alt":
            tree(ax, 11.0, gy, 2.5, key, alternate=True)
        elif glyph == "sheets":
            sheets(ax, 11.0, gy, 2.4, key)
        elif glyph == "cycle":
            cycle(ax, 11.0, gy, 2.9, key)
        else:
            tree(ax, 8.8, gy, 2.5, key)
            ax.add_patch(Rectangle((13.8, gy - 0.8), 2.8, 1.6,
                                   facecolor="white", edgecolor=INK[key],
                                   linewidth=LW, zorder=4))
            arrow(ax, (13.7, gy), (11.9, gy), color=INK[key], scale=5)
        rule(ax, 22.0, y + 1.0, y + rh - 1.0)
        ax.text(26.0, gy, label.replace("\n", " "), ha="left", va="center",
                fontsize=7.4, color="black")
        y -= gap
    y += gap

    arrow(ax, (50, y), (50, y - link + 0.4), scale=7)
    y -= link + hub_h
    hub(y, matrix, "Shared evaluation league",
        "colour-balanced  ·  randomised openings")

    save(fig, "apparatus.png")


# --- figure B, what each descendant inherited -----------------------------
def warmstart():
    """Colour means provenance here, and it is borrowed from figure A on
    purpose: green is the imitation arm there, so a green compartment came from
    the imitation network and a white one started from fresh weights."""
    ink = INK["imitation"]
    body, heads = TINT["imitation"], "#B7DCC4"

    fig, ax = canvas(9.0, 4.6, (0, 100), (0, 51))
    bw, bh = 21.0, 22.0

    def net(x, y, name, heads_fc, heads_txt, body_txt, heads_ec=None):
        ax.add_patch(Rectangle((x, y), bw, bh * 2 / 3, facecolor=body,
                               edgecolor=ink, linewidth=LW, zorder=2))
        ax.add_patch(Rectangle((x, y + bh * 2 / 3), bw, bh / 3,
                               facecolor=heads_fc, edgecolor=heads_ec or ink,
                               linewidth=LW, zorder=2))
        ax.text(x + bw / 2, y + bh + 2.6, name, ha="center", va="center",
                fontsize=11.0, color="black", family="monospace")
        ax.text(x + bw / 2, y + bh * 5 / 6, heads_txt, ha="center",
                va="center", fontsize=8.8, color="black")
        ax.text(x + bw / 2, y + bh / 3, body_txt, ha="center", va="center",
                fontsize=8.8, color="black")

    # the whole-network descendant goes above and the body-only one below, so
    # that its arrows rise and the single arrow falls; swapped, they cross
    net(5, 14, "il_agent2_phase1", heads, "policy and\nvalue heads",
        "shared body\nconv and\nresidual tower")
    net(72, 27, "mcts_agent3_v2", heads, "policy and\nvalue heads",
        "shared body")
    net(72, 1, "ppo_agent2", "white", "fresh\nheads", "shared body",
        heads_ec=SLATE)

    arrow(ax, (26.4, 32.0), (71.4, 42.0), color=ink)
    arrow(ax, (26.4, 23.0), (71.4, 34.0), color=ink)
    ax.text(48, 40.2, "heads", ha="center", va="center", fontsize=9.8,
            color="black")
    ax.text(48, 26.8, "body", ha="center", va="center", fontsize=9.8,
            color="black")
    arrow(ax, (26.4, 18.0), (71.4, 8.0), color=ink)
    ax.text(46, 15.6, "body only, heads start fresh", ha="center", va="center",
            fontsize=9.8, color="black")

    save(fig, "warmstart.png")


if __name__ == "__main__":
    apparatus()
    warmstart()
