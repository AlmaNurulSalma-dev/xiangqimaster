"""Joint round-robin: every paradigm in one pool, anchored to Pikafish.

Why this module exists, and why it is not ``exp1_main_comparison``:

* **One pool.** ``run_exp1`` was invoked ad hoc on different subsets, and each
  run re-centred its fitted ratings on 1500. ``Minimax_d2`` came out at 1523.6,
  1460.3, 1584.5 and 1473.7 in four different pools — those numbers cannot be
  read across tables. Every agent has to play in a single round-robin for the
  ratings to mean one thing.
* **An absolute anchor.** With a fixed-depth engine in the pool, the fitted
  scale can be shifted so the engine sits at its known rating, which makes every
  other rating absolute rather than pool-relative.
* **A recorded run.** No script ever recorded which agents were in a pool or in
  what order, so the orientation of each cell in the old head-to-head CSVs was
  left implicit (those files are recoverable, but only by solving for it — see
  ``results/STALE-HEAD-TO-HEAD.md``). This module writes a manifest and keys
  every pair canonically, so orientation is never implicit again.
* **Resumable.** Hundreds of games per pair over a dozen agents runs for days on
  one machine. Pair results are appended to ``pairs.jsonl`` as they finish, and
  ``resume=True`` picks up where a killed run stopped.

Outputs, all in ``out_dir``:

* ``pairs.jsonl``     — one record per completed pair (the durable raw result),
* ``elo.csv``         — fitted rating, CI, score and games per agent,
* ``head_to_head.csv`` — mirror-consistent score matrix (draw = 0.5),
* ``manifest.json``   — agent order, paradigms, seed, games per pair, git commit.
"""

from __future__ import annotations

import csv
import dataclasses
import json
import os
import subprocess
import time
from dataclasses import dataclass, field
from typing import Callable, Iterable

from src.agents.base_agent import BaseAgent
from src.evaluation import elo
from src.evaluation.metrics import summarize
from src.evaluation.tournament import play_match

#: Random legal moves played before the agents take over, so that two
#: deterministic agents do not replay one game per colour. Without this a
#: hundred-game match carries the information of a single game. Dataset D2
#: randomises six plies for the same reason.
DEFAULT_OPENING_PLIES = 6

#: Rating assigned to the anchor agent. Everything else is measured against it,
#: so this single number sets the absolute scale — state it, and its engine
#: settings, explicitly in the paper.
DEFAULT_ANCHOR_RATING = 2600.0


@dataclass
class AgentSpec:
    """One entry in the pool.

    ``build`` is a thunk rather than a built agent so that a resumed run never
    has to load a checkpoint (or start an engine) for pairs it will skip.
    """

    name: str
    paradigm: str
    build: Callable[[], BaseAgent]
    #: Free-form provenance for the manifest: checkpoint path, depth, net size.
    meta: dict = field(default_factory=dict)


@dataclass
class JointResult:
    elo: dict[str, float]
    scores: dict[tuple[str, str], float]
    games: dict[tuple[str, str], int]


def pair_key(a: str, b: str) -> tuple[str, str]:
    """Canonical, order-independent identity for an unordered pairing.

    Scores are always stored from the *first* element's perspective, so a cell's
    orientation is fixed by the names themselves and not by iteration order.
    """
    return (a, b) if a <= b else (b, a)


def anchor_ratings(
    ratings: dict[str, float],
    *,
    anchor: str | None,
    anchor_rating: float,
) -> dict[str, float]:
    """Shift fitted ratings onto an absolute scale.

    With ``anchor`` naming an agent, the whole scale is translated so that agent
    lands on ``anchor_rating``; rating *differences* are untouched, since only
    the origin is arbitrary. With ``anchor=None`` the ratings are recentred so
    their mean is ``anchor_rating`` (the old pool-relative behaviour).
    """
    if not ratings:
        return {}
    if anchor is None:
        shift = anchor_rating - sum(ratings.values()) / len(ratings)
    else:
        if anchor not in ratings:
            raise KeyError(f"anchor {anchor!r} is not in the pool: {sorted(ratings)}")
        shift = anchor_rating - ratings[anchor]
    return {name: rating + shift for name, rating in ratings.items()}


def _git_commit() -> str | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        return out.stdout.strip() or None
    except Exception:
        return None


def _load_done(path: str) -> dict[tuple[str, str], dict]:
    if not os.path.exists(path):
        return {}
    done: dict[tuple[str, str], dict] = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            done[tuple(record["pair"])] = record
    return done


def _write_manifest(path: str, specs: list[AgentSpec], n_games: int, seed: int | None,
                    anchor: str | None, anchor_rating: float,
                    opening_random_plies: int) -> None:
    manifest = {
        "agent_order": [s.name for s in specs],
        "paradigms": {s.name: s.paradigm for s in specs},
        "meta": {s.name: s.meta for s in specs},
        "n_games_per_pair": n_games,
        "opening_random_plies": opening_random_plies,
        "seed": seed,
        "anchor": anchor,
        "anchor_rating": anchor_rating,
        "git_commit": _git_commit(),
        "written_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)


def run_joint_round_robin(
    specs: Iterable[AgentSpec],
    n_games: int,
    *,
    seed: int | None = 0,
    out_dir: str,
    resume: bool = False,
    anchor: str | None = None,
    anchor_rating: float = DEFAULT_ANCHOR_RATING,
    opening_random_plies: int = DEFAULT_OPENING_PLIES,
    verbose: bool = False,
) -> JointResult:
    """Play every pair once, fit ratings, and write the tables.

    Args:
        specs: the pool. Names must be unique; the order is recorded verbatim.
        n_games: games **per pair**, colours alternating within each pair.
        resume: reuse any pair already present in ``pairs.jsonl``.
        anchor: name of the fixed-rating agent, or ``None`` to recentre on the mean.
    """
    specs = list(specs)
    if len(specs) < 2:
        raise ValueError("need at least two agents for a round-robin")
    names = [s.name for s in specs]
    if len(set(names)) != len(names):
        dupes = sorted({n for n in names if names.count(n) > 1})
        raise ValueError(f"duplicate agent names in the pool: {dupes}")

    os.makedirs(out_dir, exist_ok=True)
    pairs_path = os.path.join(out_dir, "pairs.jsonl")

    done = _load_done(pairs_path) if resume else {}
    if done:
        stale = {k: v for k, v in done.items() if v.get("n_games") != n_games}
        if stale:
            raise ValueError(
                f"n_games changed: {pairs_path} holds pairs played over "
                f"{sorted({v.get('n_games') for v in stale.values()})} games, "
                f"but this run asks for {n_games}. Start a new out_dir instead "
                "of mixing sample sizes in one pool."
            )
        # Pairs played from the fixed opening are not comparable with pairs
        # played from randomised ones, so resuming across the change is refused
        # rather than silently producing a mixed pool.
        old = {v.get("opening_random_plies", 0) for v in done.values()}
        if old != {opening_random_plies}:
            raise ValueError(
                f"opening_random_plies changed: {pairs_path} holds pairs played "
                f"with {sorted(old)} random opening plies, but this run asks "
                f"for {opening_random_plies}. Those are different protocols; "
                "start a new out_dir."
            )
    elif not resume and os.path.exists(pairs_path):
        os.remove(pairs_path)

    # Write the manifest before playing anything, not only at the end: a run
    # takes hours, and until it finishes there is otherwise nothing on disk
    # saying how many pairs it intends to play. Rewritten after the loop so the
    # finished run records its own timestamp.
    manifest_path = os.path.join(out_dir, "manifest.json")
    _write_manifest(manifest_path, specs, n_games, seed, anchor, anchor_rating,
                    opening_random_plies)

    by_name = {s.name: s for s in specs}
    built: dict[str, BaseAgent] = {}

    def agent(name: str) -> BaseAgent:
        if name not in built:
            built[name] = by_name[name].build()
        return built[name]

    # Deterministic pair order, independent of the spec order.
    todo = sorted(
        {pair_key(a, b) for i, a in enumerate(names) for b in names[i + 1 :]}
    )
    for index, (a, b) in enumerate(todo):
        if (a, b) in done:
            continue
        pair_seed = None if seed is None else seed + 1000 * (index + 1)
        t0 = time.time()
        outcomes = play_match(agent(a), agent(b), n_games, seed=pair_seed,
                              opening_random_plies=opening_random_plies)
        stats = summarize(outcomes)
        record = {
            "pair": [a, b],
            "n_games": n_games,
            # Always from the first element's perspective.
            "score_a": stats.score,
            "wins_a": stats.wins,
            "draws": stats.draws,
            "losses_a": stats.losses,
            "avg_plies": stats.avg_game_length,
            "seed": pair_seed,
            "opening_random_plies": opening_random_plies,
            "seconds": round(time.time() - t0, 1),
        }
        with open(pairs_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
        done[(a, b)] = record
        if verbose:
            print(
                f"[{index + 1}/{len(todo)}] {a} vs {b}: "
                f"score {stats.score:.3f} "
                f"({stats.wins}W/{stats.draws}D/{stats.losses}L) "
                f"in {record['seconds']}s",
                flush=True,
            )

    pairwise = [
        (a, b, rec["score_a"], rec["n_games"]) for (a, b), rec in sorted(done.items())
    ]
    fitted = elo.fit_ratings(pairwise)
    ratings = anchor_ratings(fitted, anchor=anchor, anchor_rating=anchor_rating)

    scores = {(a, b): rec["score_a"] for (a, b), rec in done.items()}
    games = {(a, b): rec["n_games"] for (a, b), rec in done.items()}
    result = JointResult(elo=ratings, scores=scores, games=games)

    _write_elo_table(result, os.path.join(out_dir, "elo.csv"), by_name)
    _write_head_to_head(result, os.path.join(out_dir, "head_to_head.csv"))
    _write_manifest(
        os.path.join(out_dir, "manifest.json"), specs, n_games, seed, anchor,
        anchor_rating, opening_random_plies,
    )
    return result


def _aggregate(name: str, result: JointResult) -> tuple[float, int]:
    total, n = 0.0, 0
    for (a, b), score in result.scores.items():
        g = result.games[(a, b)]
        if a == name:
            total += score * g
            n += g
        elif b == name:
            total += (1.0 - score) * g
            n += g
    return (total / n if n else 0.0), n


def _write_elo_table(result: JointResult, path: str, by_name: dict[str, AgentSpec]) -> None:
    rows = []
    for name, rating in sorted(result.elo.items(), key=lambda kv: -kv[1]):
        score, n = _aggregate(name, result)
        rows.append(
            (
                name,
                by_name[name].paradigm if name in by_name else "",
                round(rating, 1),
                round(elo.elo_confidence_interval(score, n), 1),
                round(score, 3),
                n,
            )
        )
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["agent", "paradigm", "elo", "elo_ci95", "score", "games"])
        w.writerows(rows)


def _write_head_to_head(result: JointResult, path: str) -> None:
    """Score matrix (win = 1, draw = 0.5), mirror-consistent by construction."""
    names = sorted(result.elo)
    cell: dict[tuple[str, str], float] = {}
    for (a, b), score in result.scores.items():
        cell[(a, b)] = score
        cell[(b, a)] = 1.0 - score
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["score (win=1, draw=0.5) \\ opponent", *names])
        for a in names:
            w.writerow(
                [a]
                + ["" if a == b else round(cell.get((a, b), float("nan")), 3) for b in names]
            )


__all__ = [
    "AgentSpec",
    "JointResult",
    "DEFAULT_ANCHOR_RATING",
    "anchor_ratings",
    "pair_key",
    "run_joint_round_robin",
]
