"""Write the Python→Java parity fixtures for the Android port.

    python -m scripts.make_parity_fixtures

Run after ``scripts.export_onnx``: the logits come from the exported fp32
ONNX files, which that script has already checked against PyTorch and against
the project's own agents. Writes, under ``export/android/``:

* ``action_space.json`` — the 2086 moves, index → [from_row, from_col, to_row, to_col]
* ``fixtures/positions.json`` — the 20 parity positions: FEN, grid, side to
  move, encoder tensor, legal moves, check/game state
* ``fixtures/logits_<id>.json`` — per model: logits, value, chosen legal move

Coordinates: row 0 is Red's back rank, row 9 Black's; column 0 is the a-file.
Piece codes are +Red / −Black, types 1..7 (src/utils/config.py). The encoder
tensor is player-relative (rotated 180° when Black is to move); action indices
and legal moves are ABSOLUTE. See src/export/android.py.
"""

from __future__ import annotations

import json
import os
import sys

import numpy as np

from src.environment import action_space, encoder, rules
from src.environment.elephanteye import board_to_fen
from src.environment.move_generator import generate_legal_moves
from src.export.android import (
    EXPORT_DIR, FIXTURES_DIR, INPUT_NAME, MODELS, MODELS_DIR, OUTPUT_NAMES,
    parity_positions,
)
from src.utils.config import (
    ACTION_SPACE_SIZE, ADVISOR, BLACK, CANNON, CHARIOT, ELEPHANT, GENERAL,
    HORSE, RED, SOLDIER,
)


def _f(x: float) -> float:
    """float32 → the shortest decimal that round-trips to the same float32."""
    return float(np.format_float_positional(np.float32(x), unique=True, trim="-"))


def write_action_space() -> str:
    path = os.path.join(EXPORT_DIR, "action_space.json")
    moves = [list(m) for m in action_space.INDEX_TO_MOVE]
    assert len(moves) == ACTION_SPACE_SIZE
    with open(path, "w", encoding="utf-8") as f:
        json.dump({
            "size": ACTION_SPACE_SIZE,
            "entry": ["from_row", "from_col", "to_row", "to_col"],
            "frame": "absolute: row 0 = Red back rank, row 9 = Black back rank, col 0 = a-file. "
                     "NOT rotated for Black, unlike the encoder input.",
            "source": "src/environment/action_space.py (cchess-zero label order)",
            "moves": moves,
        }, f, separators=(",", ":"))
    return path


def write_positions(boards) -> str:
    out = []
    for i, b in enumerate(boards):
        legal = generate_legal_moves(b)
        idx = sorted(action_space.move_to_index(m) for m in legal)
        out.append({
            "index": i,
            "fen": board_to_fen(b),
            "to_move": int(b.to_move),
            "grid": b.grid.astype(int).tolist(),
            "in_check": bool(rules.is_in_check(b, b.to_move)),
            "encoder": encoder.encode(b).astype(int).ravel().tolist(),
            "legal_indices": idx,
            "legal_moves": [list(action_space.index_to_move(k)) for k in idx],
        })
    path = os.path.join(FIXTURES_DIR, "positions.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({
            "piece_codes": {"general": GENERAL, "advisor": ADVISOR, "elephant": ELEPHANT,
                            "horse": HORSE, "chariot": CHARIOT, "cannon": CANNON,
                            "soldier": SOLDIER, "red": RED, "black": BLACK},
            "grid": "grid[row][col], row 0 = Red back rank",
            "encoder": "flattened C-order (14, 10, 9): channels 0-6 side to move's "
                       "general..soldier, 7-13 opponent's; rotated 180 deg when Black to move",
            "positions": out,
        }, f, separators=(",", ":"))
    return path


def write_logits(boards) -> list[str]:
    import onnxruntime as ort

    x = np.stack([encoder.encode(b) for b in boards]).astype(np.float32)
    masks = np.stack([action_space.legal_mask(b) for b in boards])
    paths = []
    for spec in MODELS:
        onnx_path = os.path.join(MODELS_DIR, f"{spec.id}.onnx")
        sess = ort.InferenceSession(onnx_path, providers=["CPUExecutionProvider"])
        logits, value = sess.run(list(OUTPUT_NAMES), {INPUT_NAME: x})
        best = np.where(masks, logits, -np.inf).argmax(axis=1)
        path = os.path.join(FIXTURES_DIR, f"logits_{spec.id}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({
                "model": spec.id,
                "onnx": f"models/{spec.id}.onnx",
                "tolerance": 1e-4,
                "positions": [
                    {"index": i, "value": _f(value[i, 0]), "best_index": int(best[i]),
                     "best_move": list(action_space.index_to_move(int(best[i]))),
                     "logits": [_f(v) for v in logits[i]]}
                    for i in range(len(boards))
                ],
            }, f, separators=(",", ":"))
        paths.append(path)
    return paths


def main() -> int:
    os.makedirs(FIXTURES_DIR, exist_ok=True)
    missing = [m.id for m in MODELS if not os.path.exists(os.path.join(MODELS_DIR, f"{m.id}.onnx"))]
    if missing:
        print(f"missing ONNX models {missing}; run python -m scripts.export_onnx first", file=sys.stderr)
        return 1
    boards = parity_positions()
    for p in [write_action_space(), write_positions(boards), *write_logits(boards)]:
        print(f"wrote {os.path.relpath(p, EXPORT_DIR)} ({os.path.getsize(p)/1e3:.0f} KB)")
    sides = sum(1 for b in boards if b.to_move == BLACK)
    print(f"{len(boards)} positions, {sides} with Black to move, "
          f"{sum(rules.is_in_check(b, b.to_move) for b in boards)} in check")
    return 0


if __name__ == "__main__":
    sys.exit(main())
