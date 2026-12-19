"""Export the 10 Android checkpoints to ONNX (fp32 + int8) and verify them.

    python -m scripts.export_onnx              # export all, then verify
    python -m scripts.export_onnx --only il_human,ppo1
    python -m scripts.export_onnx --verify-only

Writes ``export/android/models/<id>.onnx`` and ``<id>.int8.onnx``, plus
``export/android/manifest.json`` (what each file is) and
``export/android/verification.json`` (what was checked and the numbers).

Every model has one input ``board`` of shape ``(N, 14, 10, 9)`` and two
outputs, ``logits (N, 2086)`` and ``value (N, 1)``. See src/export/android.py
for the coordinate-frame rule the Java side must follow.

What "verified" means here — three checks, each against a different source:

1. fp32 ONNX vs the PyTorch module it was exported from: logits and value
   within 1e-4 on the 20 parity positions.
2. The move the ONNX model picks (argmax over legal moves) vs the move the
   project's real agent plays (``NeuralAgent`` / ``PPOAgent``, deterministic).
   This catches a wrapper that exports the wrong path, which check 1 cannot.
3. For PPO: the wrapper's logits vs SB3's own ``get_distribution`` logits.

int8 is quantized and cannot meet 1e-4; its check is that the chosen legal
move agrees with fp32, and the actual largest differences are recorded.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time

import numpy as np
import torch

from src.environment import action_space, encoder
from src.export.android import (
    EXPORT_DIR, INPUT_NAME, MODELS, MODELS_DIR, OUTPUT_NAMES,
    checkpoint_path, load_torch_model, parity_positions,
)

OPSET = 17
TOL = 1e-4


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def export_one(net: torch.nn.Module, out_path: str) -> None:
    example = torch.zeros(2, 14, 10, 9, dtype=torch.float32)
    program = torch.onnx.export(
        net,
        (example,),
        input_names=[INPUT_NAME],
        output_names=list(OUTPUT_NAMES),
        dynamic_shapes=({0: torch.export.Dim("batch", min=1, max=4096)},),
        opset_version=OPSET,
        dynamo=True,
    )
    program.save(out_path)


def quantize_one(fp32_path: str, int8_path: str) -> None:
    from onnxruntime.quantization import QuantType, quantize_dynamic

    # Only the fully-connected layers. Quantizing the convolutions too was
    # measured on il_human: largest logit error 4.9 and 2 of 20 chosen moves
    # changed. Linear-only: error 1.1 and 20 of 20 moves kept, 3.5 MB vs 4.7.
    quantize_dynamic(
        fp32_path, int8_path, weight_type=QuantType.QInt8,
        op_types_to_quantize=["MatMul", "Gemm"],
    )


def _ort(path: str):
    import onnxruntime as ort

    return ort.InferenceSession(path, providers=["CPUExecutionProvider"])


def _masked_argmax(logits: np.ndarray, masks: np.ndarray) -> np.ndarray:
    return np.where(masks, logits, -np.inf).argmax(axis=1)


def _reference_moves(spec, net) -> list[int]:
    """The move the project's own agent plays — an independent source."""
    boards = parity_positions()
    if spec.kind == "pv":
        from src.agents.neural_agent import NeuralAgent

        agent = NeuralAgent(net, name=spec.id, deterministic=True)
    else:
        from src.agents.ppo_agent import PPOAgent
        from src.export.android import load_ppo

        agent = PPOAgent(load_ppo(checkpoint_path(spec)), deterministic=True)
    return [agent.select_move(b) for b in boards]


def verify_one(spec) -> dict:
    boards = parity_positions()
    x = np.stack([encoder.encode(b) for b in boards]).astype(np.float32)
    masks = np.stack([action_space.legal_mask(b) for b in boards])

    net, _ = load_torch_model(spec)
    with torch.no_grad():
        t_logits, t_value = (o.numpy() for o in net(torch.from_numpy(x)))

    report: dict = {"id": spec.id, "positions": len(boards)}
    fp32 = _ort(os.path.join(MODELS_DIR, f"{spec.id}.onnx"))
    o_logits, o_value = fp32.run(list(OUTPUT_NAMES), {INPUT_NAME: x})
    report["fp32_max_abs_logits"] = float(np.abs(o_logits - t_logits).max())
    report["fp32_max_abs_value"] = float(np.abs(o_value - t_value).max())

    onnx_moves = _masked_argmax(o_logits, masks)
    ref_moves = np.array(_reference_moves(spec, net))
    report["agent_move_agreement"] = int((onnx_moves == ref_moves).sum())

    if spec.kind == "ppo":
        from src.export.android import load_ppo

        policy = load_ppo(checkpoint_path(spec)).policy
        policy.set_training_mode(False)
        with torch.no_grad():
            obs = torch.from_numpy(x)
            sb3_logits = policy.get_distribution(obs).distribution.logits.numpy()
            sb3_value = policy.predict_values(obs).numpy()
        # SB3's Categorical normalises logits (subtracts logsumexp), so compare
        # log-softmax of both sides; argmax and softmax are unchanged by it.
        def lsm(a):
            return a - np.log(np.exp(a - a.max(1, keepdims=True)).sum(1, keepdims=True)) - a.max(1, keepdims=True)
        report["sb3_max_abs_logsoftmax"] = float(np.abs(lsm(o_logits) - lsm(sb3_logits)).max())
        report["sb3_max_abs_value"] = float(np.abs(o_value - sb3_value).max())

    int8 = _ort(os.path.join(MODELS_DIR, f"{spec.id}.int8.onnx"))
    q_logits, q_value = int8.run(list(OUTPUT_NAMES), {INPUT_NAME: x})
    report["int8_max_abs_logits"] = float(np.abs(q_logits - o_logits).max())
    report["int8_max_abs_value"] = float(np.abs(q_value - o_value).max())
    report["int8_move_agreement"] = int((_masked_argmax(q_logits, masks) == onnx_moves).sum())

    n = len(boards)
    checks = [
        report["fp32_max_abs_logits"] <= TOL,
        report["fp32_max_abs_value"] <= TOL,
        report["agent_move_agreement"] == n,
    ]
    if spec.kind == "ppo":
        checks += [report["sb3_max_abs_logsoftmax"] <= TOL, report["sb3_max_abs_value"] <= TOL]
    report["fp32_pass"] = all(checks)
    report["int8_pass"] = report["int8_move_agreement"] == n
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--only", help="comma-separated model ids")
    ap.add_argument("--verify-only", action="store_true")
    args = ap.parse_args()

    specs = [m for m in MODELS if not args.only or m.id in args.only.split(",")]
    os.makedirs(MODELS_DIR, exist_ok=True)
    manifest_path = os.path.join(EXPORT_DIR, "manifest.json")
    manifest = {}
    if os.path.exists(manifest_path):
        with open(manifest_path, encoding="utf-8") as f:
            manifest = {m["id"]: m for m in json.load(f)["models"]}

    if not args.verify_only:
        for spec in specs:
            t0 = time.time()
            net, info = load_torch_model(spec)
            fp32 = os.path.join(MODELS_DIR, f"{spec.id}.onnx")
            int8 = os.path.join(MODELS_DIR, f"{spec.id}.int8.onnx")
            export_one(net, fp32)
            quantize_one(fp32, int8)
            import onnx

            opsets = {o.domain or "ai.onnx": o.version for o in onnx.load(fp32).opset_import}
            manifest[spec.id] = {
                "id": spec.id,
                "character": spec.character,
                "version": spec.version,
                "checkpoint": spec.checkpoint,
                "checkpoint_sha256": _sha256(checkpoint_path(spec)),
                "league_name": spec.league_name,
                **info,
                "opset": opsets,
                "files": {
                    "fp32": {"path": f"models/{spec.id}.onnx", "bytes": os.path.getsize(fp32), "sha256": _sha256(fp32)},
                    "int8": {"path": f"models/{spec.id}.int8.onnx", "bytes": os.path.getsize(int8), "sha256": _sha256(int8)},
                },
            }
            print(f"exported {spec.id:15s} {info['parameters']:>9,d} params "
                  f"fp32 {os.path.getsize(fp32)/1e6:5.1f} MB  int8 {os.path.getsize(int8)/1e6:5.1f} MB "
                  f"({time.time()-t0:.0f}s)", flush=True)
        ordered = [manifest[m.id] for m in MODELS if m.id in manifest]
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump({
                "opset": OPSET,
                "input": {"name": INPUT_NAME, "shape": ["N", 14, 10, 9], "dtype": "float32"},
                "outputs": {"logits": ["N", 2086], "value": ["N", 1]},
                "frames": "input is player-relative (rotated 180 deg when Black to move); "
                          "logit i scores action_space.json[i] in ABSOLUTE board coordinates",
                "models": ordered,
            }, f, indent=2)

    reports = []
    for spec in specs:
        r = verify_one(spec)
        reports.append(r)
        print(f"verify {r['id']:15s} fp32 dLogit {r['fp32_max_abs_logits']:.1e} dValue {r['fp32_max_abs_value']:.1e} "
              f"agent {r['agent_move_agreement']}/{r['positions']}  "
              f"int8 dLogit {r['int8_max_abs_logits']:.2f} moves {r['int8_move_agreement']}/{r['positions']}  "
              f"{'PASS' if r['fp32_pass'] else 'FAIL'}"
              + (f"  sb3 dLsm {r['sb3_max_abs_logsoftmax']:.1e}" if 'sb3_max_abs_logsoftmax' in r else ""),
              flush=True)

    ver_path = os.path.join(EXPORT_DIR, "verification.json")
    old = {}
    if os.path.exists(ver_path):
        with open(ver_path, encoding="utf-8") as f:
            old = {r["id"]: r for r in json.load(f)["models"]}
    old.update({r["id"]: r for r in reports})
    with open(ver_path, "w", encoding="utf-8") as f:
        json.dump({"tolerance": TOL, "models": [old[m.id] for m in MODELS if m.id in old]}, f, indent=2)

    return 0 if all(r["fp32_pass"] for r in reports) else 1


if __name__ == "__main__":
    sys.exit(main())
