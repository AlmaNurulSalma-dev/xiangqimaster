"""Plot the fitted ratings of one pool with their 95 per cent intervals.

    C:\\Users\\kinet\\xiangqi-venv\\Scripts\\python.exe scripts/plot_ratings.py

Writes research/papers/figures/ratings-pool2.png at 300 dpi.

THIS FIGURE REPORTS MEASUREMENTS, so it is plotted from the file and never
drawn. It exists to make one thing visible: the top two intervals overlap, so
the project's leading hypothesis is not established by playing strength. A
hand-drawn or generated version would show tidy separated bars, which is the
opposite of the point, and a reader cannot tell an invented interval from a
measured one.

Only one pool is plotted. Ratings are fitted within a pool and then centred on
1500, so two pools drawn side by side would invite exactly the comparison that
is invalid: the same search agent reads 1523.6, 1460.3, 1584.5 and 1473.7 across
four pools without changing at all.
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import scienceplots  # noqa: F401  registers the 'science' and 'ieee' styles

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "results", "exp1_agent3_v2", "exp1_elo.csv")
OUT = os.path.join(ROOT, "research", "papers", "figures", "ratings-pool2.png")

SLATE = "#3A4A58"
ACCENT = "#2F5C8A"

#: The names in the results files are internal. These are what the document
#: calls each agent, so the figure and the prose agree.
LABEL = {
    "MCTS_v2": "Search guided by a\nlearned network",
    "IL_only": "Imitation of human play",
    "Minimax_d2": "Adversarial search",
    "ILPPO_rand": "Self-play reinforcement\nlearning",
    "Random": "Random player",
}


def main():
    # SciencePlots' ieee style sets the one-column width, the type sizes and
    # 600 dpi in one line, so those numbers stop being guesses. 'no-latex' is
    # required here: there is no LaTeX on this machine. Its default serif is a
    # Times clone, overridden to real Times New Roman so the figure's lettering
    # matches the document's body text rather than merely resembling it.
    plt.style.use(["science", "ieee", "no-latex"])
    plt.rcParams.update({
        "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"],
        "savefig.facecolor": "white",
    })

    with open(SRC, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    rows.sort(key=lambda r: float(r["elo"]))

    names = [LABEL.get(r["agent"], r["agent"]) for r in rows]
    elo = [float(r["elo"]) for r in rows]
    ci = [float(r["elo_ci95"]) for r in rows]
    games = {int(r["games"]) for r in rows}
    assert len(games) == 1, "pool has an uneven number of games per agent"

    fig, ax = plt.subplots()   # the ieee style sets the size
    y = range(len(rows))
    ax.errorbar(elo, y, xerr=ci, fmt="o", markersize=4.2, color=ACCENT,
                ecolor=ACCENT, elinewidth=1.0, capsize=3.0, capthick=1.0,
                zorder=3)
    ax.set_yticks(list(y))
    ax.set_yticklabels(names)
    ax.set_xlabel("Elo, centred on 1500 within this pool")
    
    ax.grid(axis="x", color="#d8dde2", linewidth=0.6, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(SLATE)
        ax.spines[side].set_linewidth(0.8)

    # The two highest-rated agents are the comparison the project set out to
    # make, so their overlap is marked rather than left to the reader's eye.
    # Two intervals overlap over [max of the lower bounds, min of the upper
    # bounds]. An earlier version shaded from the second agent's lower bound to
    # the first agent's lower bound, which is a different interval entirely and
    # happened to look plausible.
    top, second = rows[-1], rows[-2]
    lo = max(float(r["elo"]) - float(r["elo_ci95"]) for r in (top, second))
    hi = min(float(r["elo"]) + float(r["elo_ci95"]) for r in (top, second))
    assert lo < hi, "the top two intervals do not overlap; redraw the claim"
    ax.axvspan(lo, hi, color=ACCENT, alpha=0.10, zorder=1)

    fig.tight_layout(pad=0.4)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)

    print("wrote", os.path.relpath(OUT, ROOT), os.path.getsize(OUT), "bytes")
    print("games per agent:", games.pop())
    print("overlap of the top two: %.1f to %.1f Elo, width %.1f" % (lo, hi, hi - lo))
    for r in rows[::-1]:
        print("  %-12s %8.1f +/- %5.1f" % (r["agent"], float(r["elo"]),
                                           float(r["elo_ci95"])))


if __name__ == "__main__":
    main()
