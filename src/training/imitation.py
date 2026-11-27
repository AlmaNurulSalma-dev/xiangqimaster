"""Imitation Learning training — Agent 2, Phase 1 (docs/07-TRAINING.md section 2).

Supervised pre-training of the Policy-Value network to imitate human moves:

* policy loss = cross-entropy between the policy logits and the human's move,
* value loss  = MSE between the predicted value and the game outcome,
* total loss  = policy_loss + value_loss.

The resulting checkpoint is the initialization for Agent 2 Phase 2 (PPO
fine-tuning via ``ppo_train``). Success is measured by top-1 move-prediction
accuracy on a held-out set (40-55% is typical for professional imitation).
"""

from __future__ import annotations

import os
from collections.abc import Callable
from dataclasses import dataclass

import torch
from torch import nn
from torch.utils.data import DataLoader

from src.models.network import PolicyValueNetwork
from src.utils.config import (
    IL_LEARNING_RATE,
    IL_EPOCHS,
    NN_CHANNEL_WIDTH,
    NN_L2_WEIGHT_DECAY,
    NN_NUM_RES_BLOCKS,
)


@dataclass
class EpochStats:
    """Metrics recorded after one training epoch."""

    epoch: int
    train_loss: float
    train_policy_loss: float
    train_value_loss: float
    val_accuracy: float | None = None


def _prepare_batch(
    batch: tuple, device: torch.device
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    tensors, actions, values = batch
    tensors = tensors.to(device).float()
    actions = actions.to(device).long()
    values = values.to(device).float().unsqueeze(1)  # (batch, 1)
    return tensors, actions, values


def run_epoch(
    network: PolicyValueNetwork,
    loader: DataLoader,
    optimizer: torch.optim.Optimizer,
    device: torch.device,
    *,
    on_batch_end: Callable[[int, PolicyValueNetwork], None] | None = None,
    step_offset: int = 0,
) -> tuple[float, float, float]:
    """Train for one epoch; return (avg_total, avg_policy, avg_value) loss.

    ``on_batch_end(global_step, network)`` is called after every optimizer step
    (``global_step`` counts batches across the whole run via ``step_offset``).
    Use it for intra-epoch checkpointing so a crash mid-epoch still saves — vital
    on Colab, where one epoch over millions of positions can take many minutes.
    """
    network.train()
    policy_loss_fn = nn.CrossEntropyLoss()
    value_loss_fn = nn.MSELoss()

    total, total_p, total_v, n_batches = 0.0, 0.0, 0.0, 0
    for batch in loader:
        tensors, actions, values = _prepare_batch(batch, device)
        logits, value = network(tensors)
        policy_loss = policy_loss_fn(logits, actions)
        value_loss = value_loss_fn(value, values)
        loss = policy_loss + value_loss

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        total += loss.item()
        total_p += policy_loss.item()
        total_v += value_loss.item()
        n_batches += 1
        if on_batch_end is not None:
            on_batch_end(step_offset + n_batches, network)

    return total / n_batches, total_p / n_batches, total_v / n_batches


@torch.no_grad()
def evaluate(
    network: PolicyValueNetwork,
    loader: DataLoader,
    device: torch.device,
) -> float:
    """Return top-1 move-prediction accuracy over ``loader``."""
    network.eval()
    correct, total = 0, 0
    for batch in loader:
        tensors, actions, _ = _prepare_batch(batch, device)
        logits, _ = network(tensors)
        predictions = logits.argmax(dim=1)
        correct += int((predictions == actions).sum().item())
        total += actions.shape[0]
    return correct / total if total else 0.0


def train_imitation(
    train_loader: DataLoader,
    val_loader: DataLoader | None = None,
    *,
    network: PolicyValueNetwork | None = None,
    epochs: int = IL_EPOCHS,
    learning_rate: float = IL_LEARNING_RATE,
    weight_decay: float = NN_L2_WEIGHT_DECAY,
    device: str | torch.device = "cpu",
    seed: int | None = None,
    start_epoch: int = 0,
    optimizer_state: dict | None = None,
    on_optimizer_ready: Callable[[torch.optim.Optimizer], None] | None = None,
    on_epoch_end: Callable[[EpochStats, PolicyValueNetwork], None] | None = None,
    on_batch_end: Callable[[int, PolicyValueNetwork], None] | None = None,
) -> tuple[PolicyValueNetwork, list[EpochStats]]:
    """Train (or continue training) the network by imitation learning.

    ``on_epoch_end(stats, network)`` is called after every epoch and
    ``on_batch_end(global_step, network)`` after every optimizer step — use
    either to checkpoint (important on Colab, which disconnects). ``start_epoch``
    offsets the reported epoch numbers when resuming. Returns the network +
    per-epoch stats.
    """
    if seed is not None:
        torch.manual_seed(seed)

    device = torch.device(device)
    if network is None:
        network = PolicyValueNetwork()
    network.to(device)

    optimizer = torch.optim.AdamW(
        network.parameters(), lr=learning_rate, weight_decay=weight_decay
    )
    # Restoring the optimizer matters more than it looks: AdamW's per-parameter
    # moment estimates are what make its steps the size they are, and a fresh
    # optimizer takes them from zero, so the first steps after every resume are
    # mis-scaled. On a machine that gets shut down often, that penalty is paid
    # again at each restart.
    if optimizer_state is not None:
        optimizer.load_state_dict(optimizer_state)
    # Hands the optimizer to the caller so its checkpoint callbacks can save it
    # alongside the weights. A parameter rather than a wider callback signature,
    # so every existing on_epoch_end/on_batch_end keeps working untouched.
    if on_optimizer_ready is not None:
        on_optimizer_ready(optimizer)

    history: list[EpochStats] = []
    step_offset = 0
    for epoch in range(start_epoch, start_epoch + epochs):
        train_loss, p_loss, v_loss = run_epoch(
            network, train_loader, optimizer, device,
            on_batch_end=on_batch_end, step_offset=step_offset,
        )
        step_offset += len(train_loader)
        val_acc = evaluate(network, val_loader, device) if val_loader else None
        stats = EpochStats(
            epoch=epoch,
            train_loss=train_loss,
            train_policy_loss=p_loss,
            train_value_loss=v_loss,
            val_accuracy=val_acc,
        )
        history.append(stats)
        if on_epoch_end is not None:
            on_epoch_end(stats, network)
    return network, history


CHECKPOINT_FORMAT = "il-training-state/1"


def save_checkpoint(
    network: PolicyValueNetwork,
    path: str,
    *,
    optimizer: torch.optim.Optimizer | None = None,
    epoch: int | None = None,
) -> None:
    """Save a checkpoint, atomically.

    With neither ``optimizer`` nor ``epoch`` this writes the bare
    ``state_dict`` it always wrote: PPO, MCTS, the dashboard and the eval
    scripts all read these files, and a weights-only checkpoint is what the
    Agent 2 Phase 2 initialization wants.

    With them it writes a wrapped dict that also carries the optimizer state
    and the number of epochs already finished, so an interrupted run can pick
    up where it stopped instead of restarting its epoch count from zero.
    :func:`load_network` reads both shapes.

    The write goes to a temporary file and is renamed into place. ``torch.save``
    straight to ``path`` leaves a half-written file if the machine dies
    mid-write — and the whole point of checkpointing here is surviving exactly
    that. ``os.replace`` is atomic, so the checkpoint is either the old one or
    the new one, never a corrupt mixture.
    """
    payload: dict | dict[str, torch.Tensor]
    if optimizer is None and epoch is None:
        payload = network.state_dict()
    else:
        payload = {
            "format": CHECKPOINT_FORMAT,
            "model": network.state_dict(),
            "optimizer": optimizer.state_dict() if optimizer is not None else None,
            "epochs_done": epoch,
        }
    part = f"{path}.part"
    torch.save(payload, part)
    os.replace(part, path)


def load_training_state(path: str) -> tuple[dict | None, int]:
    """Return ``(optimizer_state, epochs_done)`` from a checkpoint.

    A weights-only checkpoint — anything written before this format existed,
    including every run already on disk — has neither, so it yields
    ``(None, 0)`` and resuming from it behaves as it always did: the weights
    survive, the optimizer restarts. That is the honest answer rather than a
    guess at how far such a run had got.
    """
    if not os.path.isfile(path):
        return None, 0
    blob = torch.load(path, map_location="cpu", weights_only=False)
    if isinstance(blob, dict) and blob.get("format") == CHECKPOINT_FORMAT:
        return blob.get("optimizer"), int(blob.get("epochs_done") or 0)
    return None, 0


def load_network(
    path: str,
    *,
    channels: int = NN_CHANNEL_WIDTH,
    num_blocks: int = NN_NUM_RES_BLOCKS,
    device: str | torch.device = "cpu",
) -> PolicyValueNetwork:
    """Load an IL checkpoint (saved by :func:`save_checkpoint`) into a network.

    ``channels``/``num_blocks`` must match those the checkpoint was trained with.
    This is how Agent 2 Phase 2 (PPO fine-tuning) picks up the IL body — see
    ``ppo_train.transfer_il_weights``.
    """
    network = PolicyValueNetwork(channels=channels, num_blocks=num_blocks)
    blob = torch.load(path, map_location=device, weights_only=False)
    # Either shape save_checkpoint writes: the bare state_dict every other
    # consumer already expects, or the wrapped training state a resumable run
    # saves. Unwrapping here means PPO, MCTS, the dashboard and the eval
    # scripts need no change and keep loading whichever they are handed.
    if isinstance(blob, dict) and blob.get("format") == CHECKPOINT_FORMAT:
        blob = blob["model"]
    network.load_state_dict(blob)
    return network


__all__ = [
    "EpochStats",
    "run_epoch",
    "evaluate",
    "train_imitation",
    "save_checkpoint",
    "load_network",
    "load_training_state",
    "CHECKPOINT_FORMAT",
]
