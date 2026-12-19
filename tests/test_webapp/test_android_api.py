"""Tests for the Android client's server API (webapp/android_api.py) and its puzzles.

State is redirected to a temporary file, so the real webapp/android_data is never
touched. The puzzle test replays every stored solution with the project's own
rules and a FEN parser written here, independent of the generator script, and
checks that the line is legal and leaves the defender without a move.
"""

from __future__ import annotations

import json

import pytest

from src.environment import rules
from src.environment.board import Board
from src.environment.elephanteye import _FEN_CHAR, board_to_fen
from src.environment.move_generator import generate_legal_moves
from src.utils.config import BLACK, RED
from webapp import android_api as aa


@pytest.fixture(autouse=True)
def fresh_state(tmp_path, monkeypatch):
    monkeypatch.setattr(aa, "_DATA_DIR", str(tmp_path))
    monkeypatch.setattr(aa, "_STATE", str(tmp_path / "state.json"))
    monkeypatch.setattr(aa, "_DB", {"rooms": {}, "players": {}})
    yield


def _create(**kw):
    req = {"action": "create", "player": "ana", "mode": "human", "side": "red"}
    req.update(kw)
    return aa.room_action(req)


def _move(code, player, ply, move):
    return aa.room_action({"action": "move", "code": code, "player": player, "ply": ply, "move": list(move)})


# ─── Leaderboard ────────────────────────────────────────────────────────────
def test_leaderboard_orders_by_wins_and_scores_draws_as_half():
    for player, result in [("a", "win"), ("a", "draw"), ("b", "win"), ("b", "win"), ("c", "loss")]:
        aa.report_result({"player": player, "result": result})
    rows = aa.leaderboard()["players"]
    assert [r["player"] for r in rows] == ["b", "a", "c"]
    assert [r["rank"] for r in rows] == [1, 2, 3]
    a = rows[1]
    assert (a["wins"], a["draws"], a["games"], a["score"]) == (1, 1, 2, 0.75)


def test_report_result_rejects_bad_outcome_and_empty_name():
    with pytest.raises(aa.ApiError):
        aa.report_result({"player": "a", "result": "won"})
    with pytest.raises(aa.ApiError):
        aa.report_result({"player": "  ", "result": "win"})


def test_state_is_persisted(tmp_path):
    aa.report_result({"player": "a", "result": "win"})
    saved = json.loads((tmp_path / "state.json").read_text(encoding="utf-8"))
    assert saved["players"]["a"]["wins"] == 1


# ─── Rooms ──────────────────────────────────────────────────────────────────
def test_human_room_join_then_moves_are_checked():
    room = _create()
    code = room["code"]
    assert len(code) == 6 and room["status"] == "waiting"
    with pytest.raises(aa.ApiError, match="playing|waiting"):
        _move(code, "ana", 0, (3, 0, 4, 0))
    room = aa.room_action({"action": "join", "code": code, "player": "bo"})
    assert room["status"] == "playing" and room["black"]["owner"] == "bo"

    with pytest.raises(aa.ApiError, match="not yours"):
        _move(code, "bo", 0, (3, 0, 4, 0))            # Black may not move for Red
    with pytest.raises(aa.ApiError, match="illegal"):
        _move(code, "ana", 0, (0, 0, 5, 0))           # chariot through its own soldier
    with pytest.raises(aa.ApiError, match="stale"):
        _move(code, "ana", 3, (3, 0, 4, 0))
    room = _move(code, "ana", 0, (3, 0, 4, 0))
    assert room["ply"] == 1

    state = aa.room_state(code, since=1)
    assert state["moves"] == [] and state["ply"] == 1
    assert aa.room_state(code, since=0)["moves"] == [[3, 0, 4, 0]]


def test_third_person_becomes_spectator_and_rejoin_keeps_seat():
    code = _create()["code"]
    aa.room_action({"action": "join", "code": code, "player": "bo"})
    room = aa.room_action({"action": "join", "code": code, "player": "cy"})
    assert room["spectators"] == ["cy"]
    room = aa.room_action({"action": "join", "code": code, "player": "ana"})
    assert room["red"]["owner"] == "ana" and room["spectators"] == ["cy"]


def test_resign_finishes_and_counts_human_games_only():
    code = _create()["code"]
    aa.room_action({"action": "join", "code": code, "player": "bo"})
    room = aa.room_action({"action": "resign", "code": code, "player": "bo"})
    assert (room["status"], room["result"]) == ("finished", "red")
    players = {r["player"]: r for r in aa.leaderboard()["players"]}
    assert players["ana"]["wins"] == 1 and players["bo"]["losses"] == 1

    bot_code = _create(mode="bot", bot="Random")["code"]
    aa.room_action({"action": "resign", "code": bot_code, "player": "ana"})
    players = {r["player"]: r for r in aa.leaderboard()["players"]}
    assert players["ana"]["losses"] == 0                # a bot room is not counted


def test_bot_room_host_posts_the_bots_moves():
    room = _create(mode="bot", side="black", bot="Minimax_d2")
    code = room["code"]
    assert room["status"] == "playing"
    assert room["red"] == {"kind": "bot", "owner": "ana", "bot": "Minimax_d2"}
    aa.room_action({"action": "join", "code": code, "player": "bo"})     # watches
    with pytest.raises(aa.ApiError, match="not yours"):
        _move(code, "bo", 0, (3, 0, 4, 0))
    assert _move(code, "ana", 0, (3, 0, 4, 0))["ply"] == 1


def _random_game_ending_in_mate():
    """A random legal game that ends with the side to move having no move."""
    import random
    for seed in range(500):
        rng, board, line = random.Random(seed), Board(), []
        while len(line) < 200:
            moves = generate_legal_moves(board)
            if not moves:
                return line
            m = rng.choice(moves)
            board.apply_move(*m)
            line.append(m)
    raise AssertionError("no random game ended in mate")


def test_checkmate_in_a_room_finishes_it():
    line = _random_game_ending_in_mate()
    code = _create()["code"]
    aa.room_action({"action": "join", "code": code, "player": "bo"})
    for ply, m in enumerate(line):
        assert aa.room_state(code, 0)["status"] == "playing"
        room = _move(code, "ana" if ply % 2 == 0 else "bo", ply, m)
    assert room["status"] == "finished"
    assert room["result"] == ("red" if len(line) % 2 == 1 else "black")
    assert room["reason"] in ("checkmate", "stalemate")
    with pytest.raises(aa.ApiError, match="finished"):
        _move(code, "ana", len(line), line[0])


def test_unknown_room_and_action():
    with pytest.raises(aa.ApiError, match="no room"):
        aa.room_state("000000", 0)
    code = _create()["code"]
    with pytest.raises(aa.ApiError, match="action"):
        aa.room_action({"action": "dance", "code": code, "player": "ana"})


# ─── Models ─────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("name", ["../server.py", "..\\x.onnx", "a/b.onnx", "manifest.json", "nope.onnx"])
def test_model_path_refuses_anything_but_an_exported_model(name):
    assert aa.model_path(name) is None


# ─── Puzzles ────────────────────────────────────────────────────────────────
_PIECE_OF = {ch: t for t, ch in _FEN_CHAR.items() if ch}


def _from_fen(fen: str) -> Board:
    """Parse the FEN written by board_to_fen (ranks top→bottom, upper case = Red)."""
    placement, side = fen.split()
    board = Board()
    board.grid.fill(0)
    for i, rank in enumerate(placement.split("/")):
        row, col = 9 - i, 0
        for ch in rank:
            if ch.isdigit():
                col += int(ch)
            else:
                t = _PIECE_OF[ch.lower()]
                board.grid[row, col] = t * (RED if ch.isupper() else BLACK)
                col += 1
        assert col == 9, fen
    board.to_move = RED if side == "w" else BLACK
    return board


def test_fen_parser_round_trips():
    b = Board()
    assert board_to_fen(_from_fen(board_to_fen(b))) == board_to_fen(b)


PUZZLES = aa.puzzles()["puzzles"]


def test_puzzle_set_shape():
    ids = [p["id"] for p in PUZZLES]
    assert len(ids) == len(set(ids)) >= 10
    for p in PUZZLES:
        assert p["difficulty"] == p["mate_in"]
        assert len(p["solution"]) == 2 * p["mate_in"] - 1


@pytest.mark.parametrize("puzzle", PUZZLES, ids=lambda p: p["id"])
def test_puzzle_solution_is_legal_and_wins(puzzle):
    board = _from_fen(puzzle["fen"])
    attacker = board.to_move
    assert rules.get_game_result(board) == rules.ONGOING
    for move in puzzle["solution"]:
        assert tuple(move) in generate_legal_moves(board), (puzzle["id"], move)
        board.apply_move(*move)
    assert rules.get_game_result(board) == attacker
