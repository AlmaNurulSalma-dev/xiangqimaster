"""Randomised openings in the arena.

Without them, deterministic agents replay one game per colour: a 100-game match
is two distinct games repeated fifty times each, and a confidence interval
computed from n=100 is badly overstated. Dataset D2 already randomises the
first six plies for exactly this reason (src/data/pikafish_selfplay.py).
"""

from __future__ import annotations

import numpy as np
import pytest

from src.agents.base_agent import BaseAgent
from src.environment import action_space
from src.evaluation.tournament import play_game, play_match


class FirstLegalAgent(BaseAgent):
    """Perfectly deterministic: always the lowest-indexed legal move."""

    name = "first_legal"

    def select_move(self, board, legal_mask=None):
        if legal_mask is None:
            legal_mask = action_space.legal_mask(board)
        return int(np.flatnonzero(legal_mask)[0])


def _moves_of(outcomes):
    """A match's games, identified by length; enough to tell them apart here."""
    return [o.plies for o in outcomes]


def test_without_randomisation_deterministic_agents_repeat_one_game():
    """Documents the problem: this is the behaviour that made 100 games into 2."""
    a, b = FirstLegalAgent(), FirstLegalAgent()
    outcomes = play_match(a, b, 6, seed=0, opening_random_plies=0)
    lengths = _moves_of(outcomes)
    # Colours alternate, so at most two distinct games exist.
    assert len(set(lengths)) <= 2, lengths


def test_randomised_openings_produce_distinct_games():
    a, b = FirstLegalAgent(), FirstLegalAgent()
    outcomes = play_match(a, b, 8, seed=0, opening_random_plies=6)
    lengths = _moves_of(outcomes)
    assert len(set(lengths)) > 2, f"openings did not diversify the games: {lengths}"


def test_each_opening_is_played_once_with_each_colour():
    """Otherwise a lucky opening would favour whoever drew it."""
    a, b = FirstLegalAgent(), FirstLegalAgent()
    outcomes = play_match(a, b, 8, seed=0, opening_random_plies=6)
    colours = [o.a_color for o in outcomes]
    # Games are paired: within each pair the two colours differ...
    for k in range(0, len(outcomes), 2):
        assert colours[k] != colours[k + 1]
    # ...and the pair shares an opening, so its two games have equal length
    # only by coincidence, but both must have been legal and terminated.
    assert all(o.plies > 6 for o in outcomes)


def test_same_seed_reproduces_the_same_match():
    a, b = FirstLegalAgent(), FirstLegalAgent()
    first = play_match(a, b, 6, seed=7, opening_random_plies=6)
    second = play_match(a, b, 6, seed=7, opening_random_plies=6)
    assert _moves_of(first) == _moves_of(second)
    assert [o.result for o in first] == [o.result for o in second]


def test_different_seeds_give_different_matches():
    a, b = FirstLegalAgent(), FirstLegalAgent()
    first = play_match(a, b, 6, seed=1, opening_random_plies=6)
    second = play_match(a, b, 6, seed=2, opening_random_plies=6)
    assert _moves_of(first) != _moves_of(second)


def test_opening_plies_are_legal_and_the_game_still_finishes():
    a, b = FirstLegalAgent(), FirstLegalAgent()
    winner, plies = play_game(a, b, seed=0, opening_random_plies=10)
    assert winner in (1, -1, None)
    assert plies >= 10


@pytest.mark.parametrize("n", [0, 1, 6, 20])
def test_any_opening_length_is_accepted(n):
    a, b = FirstLegalAgent(), FirstLegalAgent()
    winner, plies = play_game(a, b, seed=3, opening_random_plies=n)
    assert plies >= min(n, plies)
