"""Tests for recovering the corrupted head-to-head matrices.

See results/STALE-HEAD-TO-HEAD.md for what went wrong and why it is solvable.
"""

from __future__ import annotations

import pytest

from experiments.recover_head_to_head import (
    AmbiguousRecovery,
    NoRecovery,
    corrupt_matrix,
    is_corrupt,
    mean_scores,
    recover_scores,
)


def _truth() -> dict[tuple[str, str], float]:
    """Known per-pair scores, from the first name's perspective.

    These particular values are uniquely recoverable under all 64 possible
    orientations, so the tests exercise recovery rather than the ambiguity
    guard. Not every result set has that property — recovery is a solve, not
    a decoding, and it is allowed to come back ambiguous.
    """
    return {
        ("a", "b"): 0.80,
        ("a", "c"): 0.35,
        ("a", "d"): 0.95,
        ("b", "c"): 0.15,
        ("b", "d"): 0.70,
        ("c", "d"): 0.90,
    }


# --- the helpers the tests lean on -------------------------------------------


def test_corrupt_matrix_reproduces_the_original_bug():
    """One half win rate, the other half score share — as the old writer did."""
    truth = {("a", "b"): 0.5}
    # An all-draw match: score 0.5, win rate 0.0.
    cell = corrupt_matrix(truth, win_rates={("a", "b"): 0.0}, flipped=set())
    assert cell[("a", "b")] == 0.0  # win rate
    assert cell[("b", "a")] == 0.5  # 1 - score
    assert is_corrupt(cell, ["a", "b"])


def test_a_clean_matrix_is_not_flagged_as_corrupt():
    cell = {("a", "b"): 0.75, ("b", "a"): 0.25}
    assert not is_corrupt(cell, ["a", "b"])


def test_mean_scores_averages_over_opponents():
    truth = {("a", "b"): 1.0, ("a", "c"): 0.0, ("b", "c"): 0.5}
    means = mean_scores(truth, ["a", "b", "c"])
    assert means["a"] == pytest.approx(0.5)   # 1.0 and 0.0
    assert means["b"] == pytest.approx(0.25)  # 0.0 and 0.5
    assert means["c"] == pytest.approx(0.75)  # 1.0 and 0.5


# --- recovery -----------------------------------------------------------------


@pytest.mark.parametrize(
    "flipped",
    [
        set(),
        {("a", "b")},
        {("a", "b"), ("c", "d"), ("b", "d")},
        {("a", "b"), ("a", "c"), ("a", "d"), ("b", "c"), ("b", "d"), ("c", "d")},
    ],
)
def test_recovery_returns_the_true_scores_whatever_the_orientation(flipped):
    """Which half held the win rate depended on dict order; recovery must not."""
    names = ["a", "b", "c", "d"]
    truth = _truth()
    # Win rates are <= score and otherwise arbitrary: the information the bug destroyed.
    win_rates = {pair: max(0.0, s - 0.25) for pair, s in truth.items()}
    cell = corrupt_matrix(truth, win_rates=win_rates, flipped=flipped)

    recovered = recover_scores(cell, names, mean_scores(truth, names))

    for pair, score in truth.items():
        assert recovered[pair] == pytest.approx(score), f"{pair} misrecovered"


def test_recovery_tolerates_the_three_decimal_rounding_in_the_csvs():
    names = ["a", "b", "c", "d"]
    truth = _truth()
    cell = corrupt_matrix(
        truth,
        win_rates={pair: max(0.0, s - 0.25) for pair, s in truth.items()},
        flipped={("a", "c")},
    )
    rounded = {k: round(v, 3) for k, v in mean_scores(truth, names).items()}
    recovered = recover_scores(cell, names, rounded)
    for pair, score in truth.items():
        assert recovered[pair] == pytest.approx(score)


def test_recovery_raises_when_no_assignment_fits():
    names = ["a", "b", "c", "d"]
    truth = _truth()
    cell = corrupt_matrix(
        truth, win_rates={p: max(0.0, s - 0.25) for p, s in truth.items()},
        flipped=set(),
    )
    impossible = {n: 0.123 for n in names}
    with pytest.raises(NoRecovery):
        recover_scores(cell, names, impossible)


def test_recovery_raises_when_two_readings_disagree():
    """Ambiguity must fail loudly rather than silently pick one reading."""
    # Two agents, one pair: the totals constrain both orientations equally,
    # and the two readings give different scores (0.2 vs 0.9).
    cell = {("a", "b"): 0.2, ("b", "a"): 0.1}
    with pytest.raises(AmbiguousRecovery):
        recover_scores(cell, ["a", "b"], {"a": 0.55, "b": 0.45}, tol=0.5)


def test_recovered_matrix_is_mirror_consistent():
    names = ["a", "b", "c", "d"]
    truth = _truth()
    cell = corrupt_matrix(
        truth, win_rates={p: max(0.0, s - 0.25) for p, s in truth.items()},
        flipped={("b", "c")},
    )
    rec = recover_scores(cell, names, mean_scores(truth, names))
    for (a, b), s in rec.items():
        assert 0.0 <= s <= 1.0
        assert (b, a) not in rec, "scores are stored once, canonically"
