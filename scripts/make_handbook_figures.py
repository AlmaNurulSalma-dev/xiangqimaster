"""Figures for the project handbook (research/26_project_handbook_ieee.md).

One figure: the joint-league Elo of every agent, listed in the order the agents
were first built or trained rather than by rating, so the chart reads as the
project's history as well as its result. Ratings and 95% intervals are read
from results/league/elo_random1500.csv; nothing is typed in by hand except the
dates, which come from docs/13-WORKLOG.md and the git history.

    PYTHONPATH=. python scripts/make_handbook_figures.py
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "results", "league", "elo_random1500.csv")
OUT = os.path.join(ROOT, "research", "figures", "handbook_elo_timeline.png")

# (league name, label on the chart, when it was first built or trained)
ORDER = [
    ("random", "Random", "20 Sep"),
    ("minimax_d1", "Minimax, depth 1", "20 Sep"),
    ("minimax_d2", "Minimax, depth 2", "20 Sep"),
    ("minimax_d3", "Minimax, depth 3", "20 Sep"),
    ("il_human", "Imitation of human games", "2 Oct"),
    ("ppo_scratch", "PPO from scratch", "3 Oct"),
    ("il_then_ppo", "Imitation then PPO", "3 Oct"),
    ("mcts_v2", "AlphaZero-style MCTS", "4 to 21 Oct"),
    ("pikafish_d8", "Pikafish engine, depth 8", "24 Oct"),
    ("distill_small", "Distilled from Pikafish, small", "24 Oct"),
    ("distill_big", "Distilled from Pikafish, big", "25 to 26 Oct"),
]

INK = "#1f1f1f"
MUTED = "#6b6b6b"
MARK = "#2a5db0"


def main():
    with open(SRC, newline="") as fh:
        rows = {r["agent"]: r for r in csv.DictReader(fh)}
    assert set(rows) == {a for a, _, _ in ORDER}, sorted(rows)

    plt.rcParams.update({"font.family": "Times New Roman", "font.size": 8})
    fig, ax = plt.subplots(figsize=(3.5, 3.3), dpi=300)
    n = len(ORDER)
    for i, (agent, label, when) in enumerate(ORDER):
        y = n - 1 - i
        elo, ci = float(rows[agent]["elo"]), float(rows[agent]["elo_ci95"])
        # A bar from the anchor shows how far each agent stands above random,
        # which is the one quantity this scale defines; the whisker is the
        # 95% interval.
        ax.barh(y, elo - 1500, left=1500, height=0.62, color=MARK,
                edgecolor="white", lw=0, zorder=2)
        ax.plot([elo - ci, elo + ci], [y, y], color=INK, lw=0.7, zorder=3)
        ax.text(max(elo + ci, 1500) + 22, y, "%.0f" % elo, va="center",
                ha="left", color=INK, fontsize=7)
    ax.axvline(1500, color=MUTED, lw=0.6, ls=(0, (3, 2)), zorder=1)
    ax.set_yticks(range(n))
    ax.set_yticklabels(["%s  (%s)" % (lab, when) for _, lab, when in ORDER][::-1],
                       fontsize=7, color=INK)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xlim(1420, 2700)
    ax.set_xlabel("Elo (random fixed at 1500)", color=INK)
    ax.grid(axis="x", color="#e3e3e3", lw=0.5, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", colors=MUTED, labelsize=7)
    fig.tight_layout()
    fig.savefig(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
