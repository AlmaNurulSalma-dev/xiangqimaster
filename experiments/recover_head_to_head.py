"""Recover the corrupted head-to-head matrices written before the fix in 7fb84cf.

The old ``_write_head_to_head`` filled the two halves of the matrix from two
different statistics::

    cell[(a, b)] = stats.win_rate      # wins / games        (a draw counts 0)
    cell[(b, a)] = 1.0 - stats.score   # 1 - (wins + 0.5*draws)/games

so for each pair one cell is a win rate (information that cannot be inverted)
and the other is a score share (which can). Which cell is which depended on the
insertion order of the ``agents`` dict, and no runner recorded it.

**The matrix alone is not enough, but it is not the only evidence.** The ``score``
column of ``exp1_elo.csv`` is unaffected by the bug — ``_aggregate_score`` reads
``stats.score`` directly — and gives one equation per agent. So each pair
contributes a single binary unknown (which orientation), and the agent totals
constrain them jointly. For the pools in this project (at most 21 pairs) the
assignment can simply be enumerated, and in practice it resolves uniquely.

Recovery is only accepted when every consistent assignment agrees on every
pair's score; otherwise :class:`AmbiguousRecovery` is raised rather than
silently picking a reading.
"""

from __future__ import annotations

import itertools

#: Enumerating more than this many pairs is refused rather than left to run for
#: hours. The project's largest pool has 21 pairs (7 agents).
MAX_PAIRS = 24


class RecoveryError(Exception):
    """Base class for a recovery that must not be used."""


class NoRecovery(RecoveryError):
    """No orientation assignment reproduces the known agent totals."""


class AmbiguousRecovery(RecoveryError):
    """Several assignments fit and they disagree about some pair's score."""


def pairs_of(names: list[str]) -> list[tuple[str, str]]:
    """Every unordered pair, canonically ordered and sorted."""
    return sorted(
        {(a, b) if a <= b else (b, a) for i, a in enumerate(names) for b in names[i + 1:]}
    )


def mean_scores(
    scores: dict[tuple[str, str], float], names: list[str]
) -> dict[str, float]:
    """Each agent's mean score over its opponents, as ``exp1_elo.csv`` reports it.

    Every pair is played the same number of games in these round-robins, so the
    game-weighted mean reduces to the plain mean over opponents.
    """
    totals = {n: 0.0 for n in names}
    counts = {n: 0 for n in names}
    for (a, b), s in scores.items():
        totals[a] += s
        counts[a] += 1
        totals[b] += 1.0 - s
        counts[b] += 1
    return {n: (totals[n] / counts[n] if counts[n] else 0.0) for n in names}


def is_corrupt(cell: dict[tuple[str, str], float], names: list[str],
               tol: float = 1e-9) -> bool:
    """True if any mirrored pair fails ``cell[a][b] + cell[b][a] == 1``.

    A genuine score matrix can never do this, so it is positive evidence of the
    bug rather than an inference from the file's provenance.
    """
    return any(
        abs(cell[(a, b)] + cell[(b, a)] - 1.0) > tol
        for a, b in pairs_of(names)
        if (a, b) in cell and (b, a) in cell
    )


def corrupt_matrix(
    scores: dict[tuple[str, str], float],
    *,
    win_rates: dict[tuple[str, str], float],
    flipped: set[tuple[str, str]],
) -> dict[tuple[str, str], float]:
    """Reproduce the old writer's output, for tests.

    ``flipped`` names the pairs the old ``round_robin`` happened to store in the
    opposite order, which is exactly the unknown recovery has to solve for.
    """
    cell: dict[tuple[str, str], float] = {}
    for pair, score_a in scores.items():
        a, b = pair
        if pair in flipped:
            # round_robin stored this pair as (b, a), so the writer put b's win
            # rate in cell[(b, a)] and b's score share in cell[(a, b)].
            cell[(b, a)] = _win_rate_of_b(score_a, win_rates[pair])
            cell[(a, b)] = 1.0 - (1.0 - score_a)  # = score_a
        else:
            cell[(a, b)] = win_rates[pair]        # a's win rate
            cell[(b, a)] = 1.0 - score_a          # a's score share
    return cell


def _win_rate_of_b(score_a: float, win_rate_a: float) -> float:
    """B's win rate, given A's score and win rate (draws split the remainder)."""
    draws = 2.0 * (score_a - win_rate_a)
    return max(0.0, 1.0 - win_rate_a - draws)


def recover_scores(
    cell: dict[tuple[str, str], float],
    names: list[str],
    target_mean_score: dict[str, float],
    *,
    tol: float = 1.5e-3,
) -> dict[tuple[str, str], float]:
    """Solve for each pair's true score.

    Args:
        cell: the corrupted matrix, both orientations present.
        names: the agents, as the matrix labels them.
        target_mean_score: each agent's mean score, from ``exp1_elo.csv``.
        tol: slack per agent, to absorb the CSVs' 3-decimal rounding.

    Returns:
        ``{(a, b): score_of_a}`` for each canonical pair.

    Raises:
        NoRecovery: nothing fits the totals.
        AmbiguousRecovery: several assignments fit and disagree.
    """
    pairs = pairs_of(names)
    if len(pairs) > MAX_PAIRS:
        raise RecoveryError(
            f"{len(pairs)} pairs exceeds the {MAX_PAIRS}-pair enumeration limit"
        )
    n_opponents = len(names) - 1

    readings: list[tuple[float, float]] = []
    for a, b in pairs:
        x, y = cell[(a, b)], cell[(b, a)]
        # Stored as (a,b): y = 1 - score_a, so score_a = 1 - y.
        # Stored as (b,a): x = 1 - score_b = score_a.
        readings.append((1.0 - y, x))

    solutions: list[tuple[float, ...]] = []
    for bits in itertools.product((0, 1), repeat=len(pairs)):
        totals = {n: 0.0 for n in names}
        candidate = tuple(readings[i][bit] for i, bit in enumerate(bits))
        for (a, b), s in zip(pairs, candidate):
            totals[a] += s
            totals[b] += 1.0 - s
        if all(
            abs(totals[n] / n_opponents - target_mean_score[n]) <= tol for n in names
        ):
            solutions.append(candidate)

    if not solutions:
        raise NoRecovery(
            "no orientation assignment reproduces the agent totals; the matrix "
            "and the Elo table may not come from the same run"
        )
    distinct = {tuple(round(v, 6) for v in s) for s in solutions}
    if len(distinct) > 1:
        raise AmbiguousRecovery(
            f"{len(solutions)} assignments fit the totals and they disagree on "
            f"at least one pair ({len(distinct)} distinct matrices); recovery is "
            "not unique for this result set"
        )
    return dict(zip(pairs, solutions[0]))


__all__ = [
    "MAX_PAIRS",
    "AmbiguousRecovery",
    "NoRecovery",
    "RecoveryError",
    "corrupt_matrix",
    "is_corrupt",
    "mean_scores",
    "pairs_of",
    "recover_scores",
]
