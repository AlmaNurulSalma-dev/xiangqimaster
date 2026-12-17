"""The mechanism experiments' search arms, as playable agents for the demo.

Each agent here is one arm of an experiment in `status.md`, run the same way the
experiment ran it: MCTS over the frozen imitation network `il_dedup_phase1.pt`,
with the network's priors or value changed exactly as the measurement scripts
changed them.

=================  =========================================  =====================
arm                what is changed                            source
=================  =========================================  =====================
``full``           nothing: the network plus search           pass@k, B3 trunc:all
``top1``           every node's priors cut to the top move    B3 ``trunc:1,scope:all``
``uniform``        every node's priors flattened to uniform   B3 ``temp:inf,scope:all``
``value_zero``     the value head always returns 0            C ``zero``
``value_noise``    the value head returns uniform(-1, 1)      C ``noise``
=================  =========================================  =====================

How the change is made. As in `scripts/measure_degraded_prior.py` and
`scripts/measure_value_ablation.py`, `src/agents/mcts.py` is **not edited**: for
the length of one search, the module-level `src.agents.mcts._evaluate` is
replaced by a version that calls the original and then transforms its output,
and it is put back afterwards. The league and every earlier result therefore
stay exactly reproducible.

That replacement is visible to every search in the process, and the demo server
answers requests on several threads. So every MCTS search the demo runs, these
arms and the ordinary MCTS agent alike, takes one lock (`MCTS_LOCK`), and no
search can ever see another's patch.

The one setting that differs from the experiments is the simulation count, which
the caller chooses: the experiments used 400, and the demo uses fewer so that a
bot answers in seconds.
"""
from __future__ import annotations

import threading

import numpy as np

import src.agents.mcts as mcts_mod
from src.agents.mcts_agent import MCTSAgent

#: Held for the whole of every MCTS search the demo runs.
MCTS_LOCK = threading.Lock()

ARMS = ("full", "top1", "uniform", "value_zero", "value_noise")


def _transform_priors(priors: dict[int, float], arm: str) -> dict[int, float]:
    """The B3 prior transforms, over legal moves, as the measurement script does."""
    if arm not in ("top1", "uniform"):
        return priors
    acts = list(priors)
    p = np.array([priors[a] for a in acts], dtype=np.float64)
    if arm == "uniform":
        q = np.ones_like(p)
    else:  # top1: keep the single highest prior (stable order breaks ties)
        if len(p) <= 1:
            return priors
        keep = np.argsort(-p, kind="stable")[:1]
        q = np.zeros_like(p)
        q[keep] = p[keep]
    q = q / q.sum()
    return {a: float(v) for a, v in zip(acts, q)}


class LockedMCTSAgent(MCTSAgent):
    """The ordinary MCTS agent, searching only while it holds `MCTS_LOCK`."""

    def select_move(self, board, legal_mask=None):
        with MCTS_LOCK:
            return super().select_move(board, legal_mask)


class ExperimentSearchAgent(MCTSAgent):
    """MCTS with one experiment arm's change applied to the network's output."""

    def __init__(self, network, *, arm: str, seed: int | None = None, **kwargs):
        if arm not in ARMS:
            raise ValueError(f"unknown arm {arm!r}; expected one of {ARMS}")
        super().__init__(network, **kwargs)
        self.arm = arm
        self._noise_rng = np.random.default_rng(seed)

    def _patched_evaluate(self, original):
        arm, rng = self.arm, self._noise_rng

        def evaluate(network, board, legal_moves):
            priors, value = original(network, board, legal_moves)
            priors = _transform_priors(priors, arm)
            if arm == "value_zero":
                value = 0.0
            elif arm == "value_noise":
                value = float(rng.uniform(-1.0, 1.0))
            return priors, value

        return evaluate

    def select_move(self, board, legal_mask=None):
        with MCTS_LOCK:
            original = mcts_mod._evaluate
            if self.arm != "full":
                mcts_mod._evaluate = self._patched_evaluate(original)
            try:
                return super().select_move(board, legal_mask)
            finally:
                mcts_mod._evaluate = original


__all__ = ["ARMS", "ExperimentSearchAgent", "LockedMCTSAgent", "MCTS_LOCK"]
