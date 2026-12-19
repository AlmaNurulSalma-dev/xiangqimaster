"""The Android export: committed fixtures agree with the Python code they came from.

The fixtures (export/android/*.json) are committed; the .onnx files and the
checkpoints are not, so tests that need them skip when they are absent.
"""

from __future__ import annotations

import json
import os

import numpy as np
import pytest

from src.environment import action_space, encoder
from src.environment.board import Board
from src.environment.elephanteye import board_to_fen
from src.export.android import (
    EXPORT_DIR, FIXTURES_DIR, MODELS, MODELS_DIR, checkpoint_path, parity_positions,
)


def _load(path):
    if not os.path.exists(path):
        pytest.skip(f"{os.path.relpath(path, EXPORT_DIR)} not generated")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def test_ten_models_and_not_the_resume_snapshot():
    assert len(MODELS) == 10
    assert len({m.id for m in MODELS}) == 10
    assert "mcts_agent3_v2.pt" not in {m.checkpoint for m in MODELS}


def test_parity_positions_are_deterministic_and_mixed():
    a, b = parity_positions(), parity_positions()
    assert len(a) == 20
    assert [x.position_key() for x in a] == [y.position_key() for y in b]
    assert {x.to_move for x in a} == {1, -1}


def test_action_space_json_matches_python():
    data = _load(os.path.join(EXPORT_DIR, "action_space.json"))
    assert data["size"] == 2086
    assert [tuple(m) for m in data["moves"]] == list(action_space.INDEX_TO_MOVE)


def test_positions_fixture_matches_encoder_and_rules():
    data = _load(os.path.join(FIXTURES_DIR, "positions.json"))
    boards = parity_positions()
    assert len(data["positions"]) == len(boards)
    for entry, board in zip(data["positions"], boards):
        assert entry["fen"] == board_to_fen(board)
        assert entry["to_move"] == board.to_move
        assert np.array_equal(np.array(entry["grid"]), board.grid)
        assert np.array_equal(
            np.array(entry["encoder"], dtype=np.float32).reshape(14, 10, 9),
            encoder.encode(board),
        )
        assert entry["legal_indices"] == sorted(np.flatnonzero(action_space.legal_mask(board)))


def test_black_to_move_is_rotated_in_input_but_not_in_actions():
    """The rule the Java port must copy, pinned on a concrete position."""
    board = Board()
    board.apply_move(3, 0, 4, 0)          # Red soldier a3-a4; Black to move
    t = encoder.encode(board)
    # Black's general sits at absolute (9, 4); rotated, it is at (0, 4) in "my" planes.
    assert t[0, 0, 4] == 1.0 and t[0, 9, 4] == 0.0
    # ...while Black's legal moves are indexed in absolute rows 5..9.
    legal = [action_space.index_to_move(i) for i in np.flatnonzero(action_space.legal_mask(board))]
    assert all(m[0] >= 5 for m in legal if board.grid[m[0], m[1]] < 0)
    assert all(board.grid[m[0], m[1]] < 0 for m in legal)


@pytest.mark.parametrize("spec", MODELS, ids=[m.id for m in MODELS])
def test_onnx_matches_fixture(spec):
    ort = pytest.importorskip("onnxruntime")
    path = os.path.join(MODELS_DIR, f"{spec.id}.onnx")
    if not os.path.exists(path):
        pytest.skip(f"{spec.id}.onnx not exported")
    fixture = _load(os.path.join(FIXTURES_DIR, f"logits_{spec.id}.json"))
    boards = parity_positions()
    x = np.stack([encoder.encode(b) for b in boards]).astype(np.float32)
    logits, value = ort.InferenceSession(path, providers=["CPUExecutionProvider"]).run(
        ["logits", "value"], {"board": x})
    for i, entry in enumerate(fixture["positions"]):
        assert np.abs(np.array(entry["logits"]) - logits[i]).max() <= 1e-4
        assert abs(entry["value"] - value[i, 0]) <= 1e-4
        mask = action_space.legal_mask(boards[i])
        assert mask[entry["best_index"]]
        assert entry["best_index"] == int(np.where(mask, logits[i], -np.inf).argmax())


@pytest.mark.parametrize("spec", [m for m in MODELS if m.kind == "ppo"][:1], ids=lambda m: m.id)
def test_ppo_wrapper_matches_sb3(spec):
    """PPOPolicyNet must be SB3's own play path, not a lookalike."""
    if not os.path.exists(checkpoint_path(spec)):
        pytest.skip("checkpoint absent")
    import torch

    from src.export.android import load_ppo, load_torch_model

    net, _ = load_torch_model(spec)
    policy = load_ppo(checkpoint_path(spec)).policy
    policy.set_training_mode(False)
    x = torch.from_numpy(np.stack([encoder.encode(b) for b in parity_positions()[:5]]))
    with torch.no_grad():
        ours, v = net(x)
        theirs = policy.get_distribution(x).distribution.logits
        assert torch.allclose(torch.log_softmax(ours, 1), theirs, atol=1e-5)
        assert torch.allclose(v, policy.predict_values(x), atol=1e-6)


def test_extra_agents_play_legal_moves():
    from dashboard.components.agents_ui import AGENT_NAMES, EXTRA_AGENT_NAMES, make_agent

    if not EXTRA_AGENT_NAMES:
        pytest.skip("no extra checkpoints on this machine")
    assert not set(EXTRA_AGENT_NAMES) & set(AGENT_NAMES)   # web roster untouched
    board = parity_positions()[5]
    mask = action_space.legal_mask(board)
    for name in EXTRA_AGENT_NAMES:
        assert mask[make_agent(name, mcts_sims=4).select_move(board, mask)], name


def test_extra_agents_have_cards_and_are_accepted():
    pytest.importorskip("plotly")   # webapp.server imports src.utils.render
    from dashboard.components.agents_ui import EXTRA_AGENT_NAMES
    from webapp import server

    for name in EXTRA_AGENT_NAMES:
        assert name in server._EXTRA_CHARACTERS
        assert name not in server._CHARACTERS
    if EXTRA_AGENT_NAMES:
        game = server.start_human_game("red", EXTRA_AGENT_NAMES[0])
        assert "error" not in game
