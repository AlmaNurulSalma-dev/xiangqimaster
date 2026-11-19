"""Tests for the joint round-robin runner (experiments/joint_round_robin.py)."""

from __future__ import annotations

import json
import os

import pytest

from experiments.joint_round_robin import (
    AgentSpec,
    anchor_ratings,
    pair_key,
    run_joint_round_robin,
)
from src.agents.minimax_agent import MinimaxAgent
from src.agents.random_agent import RandomAgent


def _specs() -> list[AgentSpec]:
    return [
        AgentSpec("random_a", "floor", lambda: RandomAgent(seed=1)),
        AgentSpec("minimax_d1", "classical", lambda: MinimaxAgent(depth=1)),
        AgentSpec("random_b", "floor", lambda: RandomAgent(seed=2)),
    ]


# --- pair identity -----------------------------------------------------------


def test_pair_key_is_order_independent():
    """The root cause of the old head-to-head bug: pair identity depended on
    the agents dict insertion order, so a cell's orientation was unrecoverable."""
    assert pair_key("b", "a") == pair_key("a", "b")
    assert pair_key("a", "b") == ("a", "b")  # canonical: sorted


# --- anchoring ---------------------------------------------------------------


def test_anchor_ratings_shifts_so_anchor_hits_its_assigned_rating():
    fitted = {"engine": 1600.0, "agent": 1400.0, "weak": 1200.0}
    out = anchor_ratings(fitted, anchor="engine", anchor_rating=2500.0)

    assert out["engine"] == pytest.approx(2500.0)
    # Differences are preserved; only the origin moves.
    assert out["agent"] == pytest.approx(2300.0)
    assert out["weak"] == pytest.approx(2100.0)


def test_anchor_ratings_rejects_unknown_anchor():
    with pytest.raises(KeyError):
        anchor_ratings({"a": 1500.0}, anchor="nope", anchor_rating=2000.0)


def test_anchor_ratings_without_anchor_recentres_on_the_mean():
    out = anchor_ratings({"a": 1600.0, "b": 1400.0}, anchor=None, anchor_rating=1500.0)
    assert sum(out.values()) / 2 == pytest.approx(1500.0)


# --- the run ------------------------------------------------------------------


def test_run_writes_tables_manifest_and_per_pair_records(tmp_path):
    out = str(tmp_path)
    result = run_joint_round_robin(_specs(), n_games=2, seed=0, out_dir=out)

    for name in ("elo.csv", "head_to_head.csv", "pairs.jsonl", "manifest.json"):
        assert os.path.exists(os.path.join(out, name)), f"missing {name}"

    # Every unordered pair of 3 agents was played exactly once.
    with open(os.path.join(out, "pairs.jsonl"), encoding="utf-8") as f:
        records = [json.loads(line) for line in f]
    assert len(records) == 3
    assert {tuple(r["pair"]) for r in records} == {
        ("minimax_d1", "random_a"),
        ("minimax_d1", "random_b"),
        ("random_a", "random_b"),
    }

    # The manifest records what the old ad-hoc runs did not: agent order, seed,
    # games per pair, and the paradigm each agent stands for.
    manifest = json.loads(
        open(os.path.join(out, "manifest.json"), encoding="utf-8").read()
    )
    assert manifest["agent_order"] == ["random_a", "minimax_d1", "random_b"]
    assert manifest["n_games_per_pair"] == 2
    assert manifest["seed"] == 0
    assert manifest["paradigms"]["minimax_d1"] == "classical"

    assert set(result.elo) == {"random_a", "minimax_d1", "random_b"}


def test_head_to_head_is_mirror_consistent(tmp_path):
    import csv

    out = str(tmp_path)
    run_joint_round_robin(_specs(), n_games=2, seed=0, out_dir=out)

    with open(os.path.join(out, "head_to_head.csv"), newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    header, body = rows[0], {r[0]: r for r in rows[1:]}

    for a in body:
        for b in body:
            if a == b:
                continue
            ab = float(body[a][header.index(b)])
            ba = float(body[b][header.index(a)])
            assert ab + ba == pytest.approx(1.0), f"{a} vs {b}: {ab} + {ba} != 1"


def test_resume_skips_pairs_already_played(tmp_path):
    out = str(tmp_path)
    run_joint_round_robin(_specs(), n_games=2, seed=0, out_dir=out)
    mtime = os.path.getmtime(os.path.join(out, "pairs.jsonl"))
    with open(os.path.join(out, "pairs.jsonl"), encoding="utf-8") as f:
        first = [json.loads(line) for line in f]

    # A second run with an agent that would crash if actually asked to play:
    # resume must not play the finished pairs again.
    def _explode():
        raise AssertionError("a completed pair was replayed")

    specs = [
        AgentSpec("random_a", "floor", _explode),
        AgentSpec("minimax_d1", "classical", _explode),
        AgentSpec("random_b", "floor", _explode),
    ]
    run_joint_round_robin(specs, n_games=2, seed=0, out_dir=out, resume=True)

    with open(os.path.join(out, "pairs.jsonl"), encoding="utf-8") as f:
        second = [json.loads(line) for line in f]
    assert second == first, "resume must not append or alter finished pairs"
    assert os.path.getmtime(os.path.join(out, "pairs.jsonl")) == mtime


def test_resume_rejects_a_changed_games_per_pair(tmp_path):
    out = str(tmp_path)
    run_joint_round_robin(_specs(), n_games=2, seed=0, out_dir=out)
    with pytest.raises(ValueError, match="n_games"):
        run_joint_round_robin(_specs(), n_games=50, seed=0, out_dir=out, resume=True)


def test_duplicate_agent_names_are_rejected(tmp_path):
    specs = [
        AgentSpec("same", "floor", lambda: RandomAgent(seed=1)),
        AgentSpec("same", "floor", lambda: RandomAgent(seed=2)),
    ]
    with pytest.raises(ValueError, match="duplicate"):
        run_joint_round_robin(specs, n_games=2, seed=0, out_dir=str(tmp_path))
