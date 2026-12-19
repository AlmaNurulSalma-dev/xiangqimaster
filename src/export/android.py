"""Shared pieces of the Android export (docs/XiangqiMaster_Android_Requirements.md §4b).

Three things live here so the exporter, the fixture writer and the tests agree:

* :data:`MODELS` — the 10 checkpoints that ship to Android, and what each one is;
* :func:`load_torch_model` — each checkpoint as one ``nn.Module`` mapping a
  ``(N, 14, 10, 9)`` board tensor to ``(logits (N, 2086), value (N, 1))``;
* :func:`parity_positions` — the fixed, seeded positions every check runs on.

Coordinate frames — the trap for the Java port
----------------------------------------------
The *input* is player-relative: :func:`src.environment.encoder.encode` rotates
the board 180° when Black is to move. The *output* is not: logit ``i`` scores
``action_space.INDEX_TO_MOVE[i]`` in absolute board coordinates, and the legal
mask is built in absolute coordinates too (``NeuralAgent``, ``PPOAgent``). The
Java client must rotate the input and must NOT rotate the action index.

``mcts_agent3_v2.pt`` is deliberately absent: it is the training-resume
snapshot, and the selected model is ``mcts_agent3_v2.best.pt``.
"""

from __future__ import annotations

import os
import random
from dataclasses import dataclass

import torch
from torch import nn

from src.environment.board import Board
from src.environment.move_generator import generate_legal_moves

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CHECKPOINTS = os.path.join(ROOT, "results", "checkpoints")
EXPORT_DIR = os.path.join(ROOT, "export", "android")
MODELS_DIR = os.path.join(EXPORT_DIR, "models")
FIXTURES_DIR = os.path.join(EXPORT_DIR, "fixtures")

INPUT_NAME = "board"
OUTPUT_NAMES = ("logits", "value")


@dataclass(frozen=True)
class ModelSpec:
    id: str            # file stem on Android: models/<id>.onnx
    checkpoint: str    # file name in results/checkpoints/
    kind: str          # "pv" (PolicyValueNetwork .pt) or "ppo" (MaskablePPO .zip)
    character: str     # roster character (webapp/server.py _CHARACTERS)
    version: str       # version label within the character
    league_name: str | None  # name in results/league/elo_random1500.csv, if it played


MODELS: tuple[ModelSpec, ...] = (
    ModelSpec("il_human", "il_agent2_phase1.pt", "pv", "The Copyist", "v1", "il_human"),
    ModelSpec("il_dedup", "il_dedup_phase1.pt", "pv", "The Copyist", "dedup", None),
    ModelSpec("mcts_v1", "mcts_agent3.pt", "pv", "The Seer", "v1", None),
    ModelSpec("mcts_v2", "mcts_agent3_v2.best.pt", "pv", "The Seer", "v2", "mcts_v2"),
    ModelSpec("distill_small", "distill_pikafish.pt", "pv", "The Understudy", "small", "distill_small"),
    ModelSpec("distill_big", "distill_big.pt", "pv", "The Understudy", "big", "distill_big"),
    ModelSpec("ppo1", "ppo_agent1.zip", "ppo", "The Loner", "vs-random", None),
    ModelSpec("ppo1_selfplay", "ppo_agent1_selfplay.zip", "ppo", "The Loner", "self-play", "ppo_scratch"),
    ModelSpec("ppo2", "ppo_agent2.zip", "ppo", "The Dropout", "vs-random", None),
    ModelSpec("ppo2_selfplay", "ppo_agent2_selfplay.zip", "ppo", "The Dropout", "self-play", "il_then_ppo"),
)


def checkpoint_path(spec: ModelSpec) -> str:
    return os.path.join(CHECKPOINTS, spec.checkpoint)


# ─── Loading ────────────────────────────────────────────────────────────────
def pv_state_dict(path: str) -> dict:
    from src.training.imitation import CHECKPOINT_FORMAT

    blob = torch.load(path, map_location="cpu", weights_only=False)
    if isinstance(blob, dict) and blob.get("format") == CHECKPOINT_FORMAT:
        blob = blob["model"]
    if isinstance(blob, dict) and "state_dict" in blob:
        blob = blob["state_dict"]
    return blob


def pv_architecture(state_dict: dict) -> tuple[int, int]:
    """``(channels, num_blocks)`` read off the tensor shapes, not remembered."""
    channels = int(state_dict["input_conv.conv.weight"].shape[0])
    blocks = {
        int(k.split(".")[1]) for k in state_dict if k.startswith("residual_tower.")
    }
    return channels, len(blocks)


class PPOPolicyNet(nn.Module):
    """The deterministic play path of a MaskablePPO policy, as one module.

    ``features_extractor → mlp_extractor → (action_net, value_net)`` — the
    shared-extractor path SB3 takes in ``get_distribution``/``predict_values``.
    Observations are float Boxes, so SB3's preprocessing is the identity.
    """

    def __init__(self, policy) -> None:
        super().__init__()
        if not policy.share_features_extractor:
            raise ValueError("expected a shared features extractor")
        self.features_extractor = policy.features_extractor
        self.mlp_extractor = policy.mlp_extractor
        self.action_net = policy.action_net
        self.value_net = policy.value_net

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        features = self.features_extractor(x)
        latent_pi, latent_vf = self.mlp_extractor(features)
        return self.action_net(latent_pi), self.value_net(latent_vf)


def load_ppo(path: str):
    """The MaskablePPO model itself (used as the independent reference)."""
    from src.training.ppo_train import load_ppo_agent

    return load_ppo_agent(path, device="cpu").model


def load_torch_model(spec: ModelSpec) -> tuple[nn.Module, dict]:
    """``(module in eval mode, architecture info)`` for one checkpoint."""
    path = checkpoint_path(spec)
    if spec.kind == "pv":
        from src.models.network import PolicyValueNetwork

        sd = pv_state_dict(path)
        channels, blocks = pv_architecture(sd)
        net = PolicyValueNetwork(channels=channels, num_blocks=blocks)
        net.load_state_dict(sd)
        info = {"family": "PolicyValueNetwork", "channels": channels, "num_blocks": blocks}
    elif spec.kind == "ppo":
        model = load_ppo(path)
        net = PPOPolicyNet(model.policy)
        ext = model.policy.features_extractor
        info = {
            "family": "MaskablePPO",
            "channels": int(ext.input_conv.conv.weight.shape[0]),
            "num_blocks": len(ext.tower),
            "features_dim": int(ext.features_dim),
        }
    else:
        raise ValueError(spec.kind)
    net.eval()
    info["parameters"] = sum(p.numel() for p in net.parameters())
    return net, info


# ─── Positions ──────────────────────────────────────────────────────────────
#: plies into a seeded random game. Mixed parity → both sides to move.
_PLIES = (0, 1, 2, 3, 5, 8, 12, 17, 23, 30, 38, 47, 57, 68, 80, 95, 110, 130, 151, 175)


def parity_positions(seed: int = 20261219) -> list[Board]:
    """20 fixed positions: the start, then seeded random-playout positions.

    Random playouts reach sparse, endgame-like boards at high ply. A playout
    that ends before its target ply is replaced by the next seed, so the list
    is deterministic and every position has at least one legal move.
    """
    positions: list[Board] = []
    for i, target in enumerate(_PLIES):
        attempt = 0
        while True:
            rng = random.Random(seed + 1000 * i + attempt)
            board = Board()
            ok = True
            for _ in range(target):
                moves = generate_legal_moves(board)
                if not moves:
                    ok = False
                    break
                board.apply_move(*rng.choice(moves))
            if ok and generate_legal_moves(board):
                positions.append(board)
                break
            attempt += 1
    return positions


__all__ = [
    "ModelSpec", "MODELS", "checkpoint_path", "load_torch_model", "load_ppo",
    "PPOPolicyNet", "pv_architecture", "pv_state_dict", "parity_positions",
    "EXPORT_DIR", "MODELS_DIR", "FIXTURES_DIR", "INPUT_NAME", "OUTPUT_NAMES",
]
