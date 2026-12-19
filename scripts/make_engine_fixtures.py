"""Engine parity fixtures for the Java port: rules, Minimax and MCTS.

    python -m scripts.make_engine_fixtures

Writes ``export/android/fixtures/engine.json``. The Java engine must reproduce,
from the Python reference code itself:

* ``rules`` — legal moves (as action indices), check, and whether the side to
  move has any move, on 200 seeded random-playout positions, including
  finished ones;
* ``minimax`` — the move ``MinimaxAgent`` (deterministic) picks at depth 1–3;
* ``mcts`` — visit counts and the chosen move of ``run_mcts`` over the
  ``il_dedup`` and ``mcts_v2`` networks, for the search arms that are
  deterministic (full, top1, uniform, value_zero).

The MCTS fixtures run the search over the exported fp32 ONNX model rather than
PyTorch, so Java and Python search over bit-identical network outputs and only
the search code is being compared.
"""

from __future__ import annotations

import json
import os
import random
import sys

import numpy as np

import src.agents.mcts as mcts_mod
from dashboard.components.experiment_agents import _transform_priors
from src.agents.minimax_agent import MinimaxAgent
from src.environment import action_space, encoder, rules
from src.environment.board import Board
from src.environment.elephanteye import board_to_fen
from src.environment.move_generator import generate_legal_moves
from src.export.android import FIXTURES_DIR, MODELS_DIR

SEED = 4242


def random_positions(n: int, seed: int) -> list[Board]:
    rng = random.Random(seed)
    out = []
    while len(out) < n:
        board = Board()
        target = rng.randint(0, 220)
        for _ in range(target):
            moves = generate_legal_moves(board)
            if not moves:
                break
            board.apply_move(*rng.choice(moves))
        out.append(board)
    return out


def _entry(b: Board) -> dict:
    return {"fen": board_to_fen(b), "grid": b.grid.astype(int).tolist(), "to_move": int(b.to_move)}


class OnnxNet:
    """Stands in for the torch network inside ``mcts._evaluate``."""

    def __init__(self, path):
        import onnxruntime as ort

        self.sess = ort.InferenceSession(path, providers=["CPUExecutionProvider"])

    def logits_value(self, board):
        x = encoder.encode(board)[None].astype(np.float32)
        logits, value = self.sess.run(["logits", "value"], {"board": x})
        return logits[0], float(value[0, 0])


def _make_evaluate(arm: str):
    def evaluate(net, board, legal_moves):
        logits, value = net.logits_value(board)
        idx = [action_space.move_to_index(m) for m in legal_moves]
        ll = logits[idx] - logits[idx].max()
        w = np.exp(ll)
        p = w / w.sum()
        priors = {i: float(q) for i, q in zip(idx, p)}
        priors = _transform_priors(priors, arm)
        if arm == "value_zero":
            value = 0.0
        return priors, value
    return evaluate


def mcts_case(board, net, arm, sims):
    original = mcts_mod._evaluate
    mcts_mod._evaluate = _make_evaluate(arm)
    try:
        root = mcts_mod.run_mcts(board, net, n_simulations=sims, c_puct=1.5)
    finally:
        mcts_mod._evaluate = original
    counts = mcts_mod.visit_count_policy(root)
    actions = list(counts)
    best = actions[int(np.argmax([counts[a] for a in actions]))]
    return {"visits": {str(a): c for a, c in counts.items() if c}, "best_index": int(best)}


def main() -> int:
    boards = random_positions(200, SEED)
    rule_cases = []
    for b in boards:
        legal = generate_legal_moves(b)
        rule_cases.append({
            **_entry(b),
            "legal_indices": [action_space.move_to_index(m) for m in legal],  # generation order
            "in_check": bool(rules.is_in_check(b, b.to_move)),
            "generals_face": bool(rules.generals_face(b)),
            "has_legal": bool(legal),
        })
    live = [b for b in boards if generate_legal_moves(b)]

    minimax_cases = []
    for depth, count in ((1, 30), (2, 20), (3, 6)):
        agent = MinimaxAgent(depth=depth)
        for b in live[:count]:
            minimax_cases.append({**_entry(b), "depth": depth, "best_index": agent.select_move(b)})
        print(f"minimax d{depth}: {count} cases", flush=True)

    mcts_cases = []
    for model in ("il_dedup", "mcts_v2"):
        path = os.path.join(MODELS_DIR, f"{model}.onnx")
        if not os.path.exists(path):
            print(f"skip MCTS fixtures for {model}: run scripts.export_onnx first", file=sys.stderr)
            continue
        net = OnnxNet(path)
        for arm in ("full", "top1", "uniform", "value_zero"):
            for b in live[40:44]:
                mcts_cases.append({**_entry(b), "model": model, "arm": arm, "sims": 32,
                                   "c_puct": 1.5, **mcts_case(b, net, arm, 32)})
        print(f"mcts {model}: done", flush=True)

    os.makedirs(FIXTURES_DIR, exist_ok=True)
    path = os.path.join(FIXTURES_DIR, "engine.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"rules": rule_cases, "minimax": minimax_cases, "mcts": mcts_cases},
                  f, separators=(",", ":"))
    n_term = sum(not c["has_legal"] for c in rule_cases)
    n_check = sum(c["in_check"] for c in rule_cases)
    print(f"wrote {path}: {len(rule_cases)} rule cases ({n_term} finished, {n_check} in check), "
          f"{len(minimax_cases)} minimax, {len(mcts_cases)} mcts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
