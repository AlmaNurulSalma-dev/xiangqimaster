"""Integration test for Experiment 1 (main comparison), on quick agents."""

from __future__ import annotations

import os

from experiments.exp1_main_comparison import run_exp1
from src.agents.minimax_agent import MinimaxAgent
from src.agents.random_agent import RandomAgent


def test_exp1_ranks_minimax_above_random_and_writes_tables(tmp_path):
    agents = {
        "minimax": MinimaxAgent(depth=1),
        "random_a": RandomAgent(seed=1),
        "random_b": RandomAgent(seed=2),
    }
    result = run_exp1(agents, n_games=4, seed=0, out_dir=str(tmp_path))

    # Every agent got a rating; Minimax should top the field.
    assert set(result.elo) == set(agents)
    assert result.elo["minimax"] == max(result.elo.values())

    # Result tables were written.
    assert os.path.exists(tmp_path / "exp1_elo.csv")
    assert os.path.exists(tmp_path / "exp1_head_to_head.csv")


def test_exp1_requires_two_agents():
    import pytest

    with pytest.raises(ValueError):
        run_exp1({"only": RandomAgent(seed=0)}, n_games=2)


def test_head_to_head_matrix_is_score_based_and_mirror_consistent(tmp_path):
    """A draw-heavy match must be reported as score, not win rate.

    Regression test: the two halves of the matrix used to be filled from
    different statistics (``win_rate`` above the diagonal, ``1 - score``
    below), so a drawing agent appeared to lose every game.
    """
    import csv

    from experiments.exp1_main_comparison import Exp1Result, _write_head_to_head
    from src.evaluation.metrics import summarize
    from src.evaluation.metrics import DRAW, GameOutcome, WIN
    from src.utils.config import RED

    # A draws 1 and draws 3 more: score 0.5, win_rate 0.0.
    outcomes = [GameOutcome(result=DRAW, plies=40, a_color=RED) for _ in range(4)]
    stats = summarize(outcomes)
    assert stats.score == 0.5 and stats.win_rate == 0.0

    result = Exp1Result(
        elo={"drawer": 1500.0, "other": 1500.0},
        head_to_head={("drawer", "other"): stats},
    )
    path = tmp_path / "h2h.csv"
    _write_head_to_head(result, str(path))

    with open(path, newline="", encoding="utf-8") as f:
        all_rows = list(csv.reader(f))
    header, rows = all_rows[0], {r[0]: r for r in all_rows[1:]}
    i_drawer, i_other = header.index("drawer"), header.index("other")

    ab = float(rows["drawer"][i_other])
    ba = float(rows["other"][i_drawer])

    # The all-draw match is a 0.5 for both sides, not a 0.0 for one of them.
    assert ab == 0.5, f"drawer vs other should be 0.5, got {ab}"
    assert ba == 0.5, f"other vs drawer should be 0.5, got {ba}"
    # And the matrix must be mirror-consistent in general.
    assert ab + ba == 1.0
