"""UCCI engine interface for ElephantEye / Pikafish (docs/08-EVALUATION.md 2.3).

Xiangqi engines speak **UCCI** (Universal Chinese Chess Interface), not UCI.
This module converts our board to a Xiangqi FEN, converts moves to/from UCCI
coordinate strings (``b2e2``), and drives an engine subprocess to get its best
move for a position — giving an absolute, fixed-strength benchmark opponent.

Layer note: this stays Layer-1 pure (imports ``board``/``config`` only). The
``BaseAgent`` wrapper that plugs an engine into the tournament lives in
``src/agents/engine_agent.py``.

UCCI coordinates: files ``a``-``i`` = columns 0-8, ranks ``0``-``9`` = rows 0-9
(rank 0 is Red's back rank at the bottom), so our ``(row, col)`` maps directly.
"""

from __future__ import annotations

import subprocess

from src.environment.board import Board
from src.environment.move_generator import FullMove
from src.utils.config import (
    ADVISOR,
    BOARD_COLS,
    BOARD_ROWS,
    CANNON,
    CHARIOT,
    ELEPHANT,
    GENERAL,
    HORSE,
    RED,
    SOLDIER,
)

# Xiangqi FEN piece letters (uppercase = Red). Horse=N, Elephant=B (chess-style).
_FEN_CHAR = {
    GENERAL: "k", ADVISOR: "a", ELEPHANT: "b", HORSE: "n",
    CHARIOT: "r", CANNON: "c", SOLDIER: "p",
}


def move_to_ucci(move: FullMove) -> str:
    """``(from_row, from_col, to_row, to_col)`` → a UCCI string like ``a0a1``."""
    from_row, from_col, to_row, to_col = move
    return (
        f"{chr(ord('a') + from_col)}{from_row}"
        f"{chr(ord('a') + to_col)}{to_row}"
    )


def ucci_to_move(text: str) -> FullMove:
    """UCCI string like ``a0a1`` → ``(from_row, from_col, to_row, to_col)``."""
    text = text.strip()
    from_col = ord(text[0]) - ord("a")
    from_row = int(text[1])
    to_col = ord(text[2]) - ord("a")
    to_row = int(text[3])
    return (from_row, from_col, to_row, to_col)


def board_to_fen(board: Board) -> str:
    """Serialize a board to a Xiangqi FEN (ranks top→bottom, plus side to move)."""
    ranks: list[str] = []
    for row in range(BOARD_ROWS - 1, -1, -1):
        run = 0
        cells = ""
        for col in range(BOARD_COLS):
            value = board.piece_at(row, col)
            if value == 0:
                run += 1
                continue
            if run:
                cells += str(run)
                run = 0
            char = _FEN_CHAR[abs(value)]
            cells += char.upper() if value > 0 else char
        if run:
            cells += str(run)
        ranks.append(cells)
    side = "w" if board.to_move == RED else "b"
    return "/".join(ranks) + " " + side


class ElephantEyeEngine:
    """Drives a UCCI engine subprocess (ElephantEye, Pikafish, …).

    Pass the engine command (a path, or a list like ``[python, fake_engine.py]``
    for testing). Use as a context manager, or call ``start()`` / ``close()``.
    """

    def __init__(
        self,
        command: str | list[str],
        *,
        depth: int = 6,
        read_limit: int = 10_000,
        protocol: str = "ucci",
        cwd: str | None = None,
        threads: int | None = None,
        hash_mb: int | None = None,
    ) -> None:
        self.command = [command] if isinstance(command, str) else list(command)
        self.depth = depth
        self.read_limit = read_limit
        if protocol not in ("ucci", "uci"):
            raise ValueError("protocol must be 'ucci' (ElephantEye) or 'uci' (Pikafish)")
        self.protocol = protocol  # ElephantEye speaks UCCI; Pikafish speaks UCI
        self.cwd = cwd  # engine working dir (lets Pikafish find pikafish.nnue)
        self.threads = threads  # CPU search threads (more = stronger per move)
        self.hash_mb = hash_mb  # transposition-table size in MB
        self.proc: subprocess.Popen | None = None

    def start(self) -> "ElephantEyeEngine":
        self.proc = subprocess.Popen(
            self.command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            bufsize=1,
            cwd=self.cwd,
        )
        self._send(self.protocol)                 # "ucci" or "uci"
        self._read_until(self.protocol + "ok")    # "ucciok" or "uciok"
        if self.threads is not None:
            self._send(f"setoption name Threads value {self.threads}")
        if self.hash_mb is not None:
            self._send(f"setoption name Hash value {self.hash_mb}")
        return self

    def bestmove(self, board: Board, *, depth: int | None = None) -> FullMove:
        """Ask the engine for its best move in ``board``'s position."""
        self._send(f"position fen {board_to_fen(board)}")
        self._send(f"go depth {depth or self.depth}")
        line = self._read_until("bestmove")
        return ucci_to_move(line.split()[1])

    def evaluate(self, board: Board, *, depth: int | None = None) -> tuple[int, bool]:
        """Return ``(score_cp, is_mate)`` for ``board`` from the side-to-move's
        perspective.

        Parses the engine's ``info ... score cp/mate`` lines (the last one before
        ``bestmove`` is the final evaluation); a ``mate`` score is mapped to a
        large signed centipawn magnitude. For an advantage/eval meter, not play.
        """
        assert self.proc is not None and self.proc.stdout is not None
        self._send(f"position fen {board_to_fen(board)}")
        self._send(f"go depth {depth or self.depth}")
        score_cp = 0
        is_mate = False
        for _ in range(self.read_limit):
            line = self.proc.stdout.readline()
            if line == "":  # engine exited unexpectedly
                raise RuntimeError("engine ended before 'bestmove'")
            text = line.strip()
            if text.startswith("info") and " score " in text:
                toks = text.split()
                try:
                    i = toks.index("score")
                    kind, value = toks[i + 1], int(toks[i + 2])
                except (ValueError, IndexError):
                    continue
                if kind == "cp":
                    score_cp, is_mate = value, False
                elif kind == "mate":  # plies to mate → large signed cp
                    score_cp = 30000 - abs(value) if value >= 0 else -(30000 - abs(value))
                    is_mate = True
            elif text.startswith("bestmove"):
                break
        return score_cp, is_mate

    def analyse(
        self, board: Board, *, depth: int | None = None
    ) -> tuple[int, bool, FullMove | None]:
        """One search, three answers: ``(score_cp, is_mate, best_move)``.

        ``evaluate()`` throws the engine's move away and ``bestmove()`` throws
        its score away, so asking for both costs two searches. A post-game
        review wants both at every position, which doubles the wait for no
        reason — this reads them out of the same search.
        """
        assert self.proc is not None and self.proc.stdout is not None
        self._send(f"position fen {board_to_fen(board)}")
        self._send(f"go depth {depth or self.depth}")
        score_cp = 0
        is_mate = False
        best: FullMove | None = None
        for _ in range(self.read_limit):
            line = self.proc.stdout.readline()
            if line == "":
                raise RuntimeError("engine ended before 'bestmove'")
            text = line.strip()
            if text.startswith("info") and " score " in text:
                toks = text.split()
                try:
                    i = toks.index("score")
                    kind, value = toks[i + 1], int(toks[i + 2])
                except (ValueError, IndexError):
                    continue
                if kind == "cp":
                    score_cp, is_mate = value, False
                elif kind == "mate":
                    score_cp = 30000 - abs(value) if value >= 0 else -(30000 - abs(value))
                    is_mate = True
            elif text.startswith("bestmove"):
                parts = text.split()
                if len(parts) > 1 and parts[1] not in ("(none)", "none", "null"):
                    try:
                        best = ucci_to_move(parts[1])
                    except Exception:
                        best = None
                break
        return score_cp, is_mate, best

    def analyse_multipv(
        self, board: Board, *, depth: int | None = None, multipv: int = 128
    ) -> dict[str, int]:
        """Score *every* root move in one search: ``{ucci_move: score_cp}``.

        ``analyse()`` returns the engine's opinion of the position, which is the
        score of its best move only. Asking "how good is each of the other
        legal moves?" with repeated ``searchmoves`` calls costs one search per
        move; MultiPV answers it in one, because the engine reports a principal
        variation per root move.

        Scores are from the side to move's point of view and are comparable
        within a position, which is all the caller needs: the margin is always
        taken against the best score in the same dictionary. They are NOT
        comparable across positions, and the engine's MultiPV maximum (128 in
        the Pikafish build used here) caps how many moves can be scored --
        enough for xiangqi, where no position has that many legal moves.

        Only the deepest iteration's line is kept per move: a depth-limited
        search prints a full set of MultiPV lines at every iteration, and the
        shallow ones would otherwise overwrite the deep ones for moves whose
        rank changed.
        """
        assert self.proc is not None and self.proc.stdout is not None
        self._send(f"setoption name MultiPV value {multipv}")
        self._send(f"position fen {board_to_fen(board)}")
        self._send(f"go depth {depth or self.depth}")
        best_depth: dict[str, int] = {}
        scores: dict[str, int] = {}
        for _ in range(self.read_limit):
            line = self.proc.stdout.readline()
            if line == "":
                raise RuntimeError("engine ended before 'bestmove'")
            text = line.strip()
            if text.startswith("bestmove"):
                break
            if not text.startswith("info") or " multipv " not in text:
                continue
            toks = text.split()
            try:
                d = int(toks[toks.index("depth") + 1])
                i = toks.index("score")
                kind, value = toks[i + 1], int(toks[i + 2])
                move = toks[toks.index("pv") + 1]
            except (ValueError, IndexError):
                continue
            if kind == "cp":
                cp = value
            elif kind == "mate":
                cp = 30000 - abs(value) if value >= 0 else -(30000 - abs(value))
            else:
                continue
            if d >= best_depth.get(move, -1):
                best_depth[move] = d
                scores[move] = cp
        # leave the engine as it was found, so an ordinary bestmove() call
        # after this one is not silently a MultiPV search
        self._send("setoption name MultiPV value 1")
        return scores

    def close(self) -> None:
        if self.proc is None:
            return
        try:
            self._send("quit")
        except (BrokenPipeError, ValueError, OSError):
            pass
        try:
            self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.proc.kill()
        self.proc = None

    def __enter__(self) -> "ElephantEyeEngine":
        return self.start()

    def __exit__(self, *exc) -> None:
        self.close()

    # ─── Low-level I/O ────────────────────────────────────────────────────
    def _send(self, command: str) -> None:
        assert self.proc is not None and self.proc.stdin is not None
        self.proc.stdin.write(command + "\n")
        self.proc.stdin.flush()

    def _read_until(self, token: str) -> str:
        assert self.proc is not None and self.proc.stdout is not None
        for _ in range(self.read_limit):
            line = self.proc.stdout.readline()
            if line == "":  # engine exited unexpectedly
                raise RuntimeError(f"engine ended before '{token}'")
            if line.strip().startswith(token):
                return line.strip()
        raise RuntimeError(f"'{token}' not received within {self.read_limit} lines")


__all__ = [
    "move_to_ucci",
    "ucci_to_move",
    "board_to_fen",
    "ElephantEyeEngine",
]
