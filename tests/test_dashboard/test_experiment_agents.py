"""The demo's search-experiment bots: the patch must never outlive one search.

`ExperimentSearchAgent` swaps `src.agents.mcts._evaluate` for the length of a
search. If the swap leaked, every later search in the server process, the
ordinary MCTS bot included, would quietly run a degraded network.
"""
from __future__ import annotations

import pytest
import torch

import src.agents.mcts as mcts_mod
from dashboard.components.experiment_agents import (
    ARMS,
    ExperimentSearchAgent,
    _transform_priors,
)
from src.environment import action_space
from src.environment.board import Board
from src.models.network import PolicyValueNetwork


@pytest.fixture(scope="module")
def tiny_net():
    torch.manual_seed(0)
    return PolicyValueNetwork(channels=8, num_blocks=1).eval()


@pytest.mark.parametrize("arm", ARMS)
def test_every_arm_plays_a_legal_move_and_restores_the_search(tiny_net, arm):
    original = mcts_mod._evaluate
    agent = ExperimentSearchAgent(tiny_net, arm=arm, n_simulations=8, seed=0)
    board = Board()
    mask = action_space.legal_mask(board)
    move = agent.select_move(board, mask)
    assert mask[move]
    assert mcts_mod._evaluate is original


def test_the_search_is_restored_even_when_it_fails(tiny_net, monkeypatch):
    original = mcts_mod._evaluate

    def boom(*args, **kwargs):
        raise RuntimeError("search failed")

    monkeypatch.setattr(mcts_mod, "_simulate", boom)
    agent = ExperimentSearchAgent(tiny_net, arm="uniform", n_simulations=4)
    with pytest.raises(RuntimeError):
        agent.select_move(Board())
    assert mcts_mod._evaluate is original


def test_prior_transforms_match_the_experiment():
    priors = {1: 0.5, 2: 0.3, 3: 0.2}
    top1 = _transform_priors(priors, "top1")
    assert top1 == {1: 1.0, 2: 0.0, 3: 0.0}
    uniform = _transform_priors(priors, "uniform")
    assert all(v == pytest.approx(1 / 3) for v in uniform.values())
    # the value arms leave the priors alone
    assert _transform_priors(priors, "value_zero") is priors


def test_an_unknown_arm_is_refused(tiny_net):
    with pytest.raises(ValueError):
        ExperimentSearchAgent(tiny_net, arm="top2")
