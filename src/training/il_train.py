"""Run imitation learning on the persisted data splits — Agent 2, Phase 1.

Ties the data pipeline to the trainer: load the game-level splits written by
``src.data.pipeline`` (JSONL), wrap them in a memory-light
:class:`LazyXiangqiILDataset`, and train the Policy-Value network to imitate
human moves (``train_imitation``). The resulting checkpoint initialises Agent 2
Phase 2 (PPO fine-tuning).

Usage::

    # full corpus (a GPU / Colab job)
    python -m src.training.il_train --splits data/splits --epochs 30 --device cuda

    # quick local smoke test on a subset
    python -m src.training.il_train --limit-train 2000 --limit-val 500 --epochs 1

Training over the full ~9.3M-position train split is a GPU job; ``--limit-train``
caps the number of GAMES loaded so the flow can be exercised locally.
"""

from __future__ import annotations

import argparse
import os

from src.data.dataset import LazyXiangqiILDataset
from src.data.data_loader import make_dataloader
from src.data.pipeline import load_split_jsonl
from src.data.wxf_parser import Game
from src.models.network import PolicyValueNetwork
from src.training.imitation import (load_network, load_training_state,
                                    save_checkpoint, train_imitation)
from src.utils.config import (
    IL_BATCH_SIZE,
    IL_EPOCHS,
    IL_LEARNING_RATE,
    NN_CHANNEL_WIDTH,
    NN_NUM_RES_BLOCKS,
)


def _load_split(splits_dir: str, name: str, limit: int | None) -> list[Game]:
    path = os.path.join(splits_dir, f"{name}.jsonl")
    games = load_split_jsonl(path)
    if limit is not None:
        games = games[:limit]
    return games


def train_from_splits(
    splits_dir: str = "data/splits",
    *,
    epochs: int = IL_EPOCHS,
    batch_size: int = IL_BATCH_SIZE,
    learning_rate: float = IL_LEARNING_RATE,
    mirror: bool = False,
    draw_value: float = 0.0,
    limit_train: int | None = None,
    limit_val: int | None = None,
    num_workers: int = 0,
    device: str = "cpu",
    seed: int | None = None,
    save_path: str | None = None,
    resume: bool = False,
    save_every: int = 0,
    channels: int = NN_CHANNEL_WIDTH,
    num_blocks: int = NN_NUM_RES_BLOCKS,
):
    """Load splits, build lazy datasets + loaders, and run imitation training.

    If ``save_path`` is set, a checkpoint is written after EVERY epoch, and —
    when ``save_every > 0`` — also every ``save_every`` optimizer steps WITHIN an
    epoch (both overwrite ``save_path``). Intra-epoch saving matters on Colab,
    where one epoch over millions of positions can take many minutes and a
    disconnect would otherwise lose it all. With ``resume=True`` and an existing
    ``save_path``, training continues from those weights.
    """
    train_games = _load_split(splits_dir, "train", limit_train)
    val_games = _load_split(splits_dir, "val", limit_val)

    train_ds = LazyXiangqiILDataset(
        train_games, draw_value=draw_value, mirror=mirror
    )
    val_ds = LazyXiangqiILDataset(val_games, draw_value=draw_value)

    print(
        f"train: {len(train_games)} games / {len(train_ds)} examples | "
        f"val: {len(val_games)} games / {len(val_ds)} examples"
    )

    train_loader = make_dataloader(
        train_ds, batch_size=batch_size, shuffle=True, num_workers=num_workers
    )
    val_loader = make_dataloader(
        val_ds, batch_size=batch_size, shuffle=False, num_workers=num_workers
    )

    # Resume from an existing checkpoint if asked (Colab restart), else build a
    # fresh network at the requested size (channels/num_blocks let us scale up).
    network = None
    opt_state, epochs_done = None, 0
    if resume and save_path is not None and os.path.isfile(save_path):
        network = load_network(save_path, channels=channels, num_blocks=num_blocks,
                               device=device)
        opt_state, epochs_done = load_training_state(save_path)
        print(f"resuming from {save_path}")
        if epochs_done:
            # --epochs is the TOTAL the run is meant to reach, not a fresh
            # allowance each restart. Without this a laptop that is shut down
            # nightly trains for ever, and nothing in the log says how many
            # epochs the weights have actually seen.
            print(f"  {epochs_done} epoch(s) already done; "
                  f"{max(0, epochs - epochs_done)} to go"
                  + ("" if opt_state else "  (no optimizer state in this "
                                          "checkpoint — it predates the "
                                          "resumable format)"))
        else:
            print("  weights only: this checkpoint carries no epoch count or "
                  "optimizer state, so the epoch numbering restarts")
    else:
        network = PolicyValueNetwork(channels=channels, num_blocks=num_blocks)
    n_params = sum(p.numel() for p in network.parameters())
    print(f"network: C={channels} N={num_blocks} -> {n_params/1e6:.2f}M params")

    if save_path is not None:
        os.makedirs(os.path.dirname(save_path) or ".", exist_ok=True)

    # Filled in by train_imitation as soon as the optimizer exists, so the two
    # checkpoint callbacks below can save it with the weights.
    opt_box: dict = {}
    # Total epochs the weights have seen, across every restart.
    done_box: dict = {"n": epochs_done}

    def _report(stats, net):
        acc = "n/a" if stats.val_accuracy is None else f"{stats.val_accuracy:.3f}"
        print(
            f"epoch {stats.epoch:>3} | loss {stats.train_loss:.4f} "
            f"(p {stats.train_policy_loss:.4f} / v {stats.train_value_loss:.4f}) "
            f"| val top-1 {acc}",
            flush=True,
        )
        done_box["n"] = stats.epoch + 1
        if save_path is not None:  # checkpoint every epoch (survive disconnects)
            save_checkpoint(net, save_path, optimizer=opt_box.get("opt"),
                            epoch=done_box["n"])

    def _checkpoint_steps(step, net):
        # Intra-epoch checkpoint: overwrite save_path every `save_every` steps.
        # epochs_done stays at the last COMPLETED epoch: a mid-epoch checkpoint
        # has not finished the one it is inside, and claiming it had would skip
        # the rest of that epoch on the next resume.
        if save_path is not None and save_every and step % save_every == 0:
            save_checkpoint(net, save_path, optimizer=opt_box.get("opt"),
                            epoch=done_box["n"])
            print(f"  [checkpoint] step {step} -> {save_path}", flush=True)

    network, history = train_imitation(
        train_loader,
        val_loader,
        network=network,
        epochs=max(0, epochs - epochs_done),
        start_epoch=epochs_done,
        optimizer_state=opt_state,
        on_optimizer_ready=lambda o: opt_box.__setitem__("opt", o),
        learning_rate=learning_rate,
        device=device,
        seed=seed,
        on_epoch_end=_report,
        on_batch_end=_checkpoint_steps if save_every else None,
    )

    if save_path is not None:
        print(f"checkpoint saved to {save_path}")

    return network, history


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Train Agent 2 Phase 1 (IL).")
    parser.add_argument("--splits", default="data/splits", help="split dir (JSONL)")
    parser.add_argument("--epochs", type=int, default=IL_EPOCHS)
    parser.add_argument("--batch-size", type=int, default=IL_BATCH_SIZE)
    parser.add_argument("--lr", type=float, default=IL_LEARNING_RATE)
    parser.add_argument("--mirror", action="store_true", help="mirror augmentation")
    parser.add_argument("--limit-train", type=int, default=None, help="cap train games")
    parser.add_argument("--limit-val", type=int, default=None, help="cap val games")
    parser.add_argument("--num-workers", type=int, default=0)
    parser.add_argument("--device", default="cpu", help="cpu or cuda")
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument(
        "--save", default="results/checkpoints/il_agent2_phase1.pt",
        help="checkpoint output path (empty to skip saving)",
    )
    parser.add_argument(
        "--resume", action="store_true",
        help="continue from an existing --save checkpoint (Colab restart)",
    )
    parser.add_argument(
        "--save-every", type=int, default=0,
        help="also checkpoint every N optimizer steps within an epoch "
             "(0 = only at epoch end). Use on Colab so a mid-epoch disconnect "
             "still saves, e.g. 500.",
    )
    parser.add_argument("--channels", type=int, default=NN_CHANNEL_WIDTH,
                        help="network body width C (bigger = more capacity)")
    parser.add_argument("--num-blocks", type=int, default=NN_NUM_RES_BLOCKS,
                        help="number of residual blocks N")
    args = parser.parse_args(argv)

    train_from_splits(
        args.splits,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr,
        mirror=args.mirror,
        limit_train=args.limit_train,
        limit_val=args.limit_val,
        num_workers=args.num_workers,
        device=args.device,
        seed=args.seed,
        save_path=args.save or None,
        resume=args.resume,
        save_every=args.save_every,
        channels=args.channels,
        num_blocks=args.num_blocks,
    )


__all__ = ["train_from_splits", "main"]


if __name__ == "__main__":
    main()
