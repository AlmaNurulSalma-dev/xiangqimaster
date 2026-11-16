"""Play a game between two agents and record it for step-through playback.

Used by the live-game and game-explorer pages: it returns the moves plus a
board snapshot after each ply (index 0 is the starting position), so a slider
can scrub through the game rendering each position.
"""

from __future__ import annotations

from typing import Iterator

from src.agents.base_agent import BaseAgent
from src.environment import action_space
from src.environment.board import Board
from src.environment.move_generator import FullMove, generate_legal_moves
from src.utils.config import MAX_PLIES, RED


def iter_game(
    red_agent: BaseAgent,
    black_agent: BaseAgent,
    *,
    seed: int | None = None,
    max_plies: int = MAX_PLIES,
) -> "Iterator[tuple[FullMove | None, Board]]":
    """Yield ``(move, board)`` after every ply, opening with ``(None, start)``.

    The same play loop as :func:`record_game`, surfaced one ply at a time so a
    caller can react while the game is still being played — the demo web app
    streams each position to the browser instead of making the viewer wait for
    the whole game to finish first.
    """
    board = Board()
    yield None, board.clone()

    played = 0
    while played < max_plies:
        legal = generate_legal_moves(board)
        if not legal:
            break  # terminal: side to move has no reply
        agent = red_agent if board.to_move == RED else black_agent
        mask = action_space.legal_mask(board)
        move = action_space.index_to_move(agent.select_move(board, mask))
        board.apply_move(*move)
        played += 1
        yield move, board.clone()


def record_game(
    red_agent: BaseAgent,
    black_agent: BaseAgent,
    *,
    seed: int | None = None,
    max_plies: int = MAX_PLIES,
) -> tuple[list[FullMove], list[Board]]:
    """Return ``(moves, snapshots)`` where ``snapshots[k]`` is the board after
    ``k`` plies (so ``len(snapshots) == len(moves) + 1``)."""
    moves: list[FullMove] = []
    snapshots: list[Board] = []
    for move, board in iter_game(
        red_agent, black_agent, seed=seed, max_plies=max_plies
    ):
        if move is not None:
            moves.append(move)
        snapshots.append(board)
    return moves, snapshots


__all__ = ["iter_game", "record_game"]
