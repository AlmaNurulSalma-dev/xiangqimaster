"""Unit tests for the demo web app's server-side game logic.

``webapp/server.py`` is no longer a thin shim over the dashboard components: it
carries piece identity across a game, decides when a game is over and why, and
answers the compare endpoint. That is exactly the kind of code the rest of the
project tests (docs/11-CODING-STANDARDS.md section 9), so it is tested here.

Everything below avoids the engine and the trained checkpoints —
``evaluate_snapshots`` is stubbed and only the checkpoint-free agents are used —
so these tests run anywhere, say nothing about Pikafish's opinions, and finish
in seconds.
"""

from __future__ import annotations

import pytest

from src.environment.board import Board
from src.environment.move_generator import generate_legal_moves
from src.utils.config import BLACK, CHARIOT, GENERAL, RED
from webapp import server


# ─── helpers ────────────────────────────────────────────────────────────────
def _position(cells: dict, turn: int) -> Board:
    """A hand-built board: ``{(row, col): signed_piece}`` plus the side to move."""
    board = Board(empty=True)
    for (row, col), value in cells.items():
        board.grid[row, col] = value
    board.to_move = turn
    return board


def _mate_position() -> Board:
    """Black's General is checked on its file, and both escapes are covered."""
    return _position(
        {(9, 3): -GENERAL, (0, 3): CHARIOT, (0, 4): CHARIOT, (0, 5): GENERAL},
        BLACK,
    )


def _stalemate_position() -> Board:
    """Black is NOT in check but has no legal move — a loss in Xiangqi."""
    return _position(
        {(9, 3): -GENERAL, (0, 4): CHARIOT, (8, 8): CHARIOT, (0, 5): GENERAL},
        BLACK,
    )


@pytest.fixture
def stub_eval(monkeypatch):
    """Replace the engine/value-head evaluation with a fixed, level score."""
    def _evaluate(snapshots, **_kwargs):
        return [
            {"red_cp": 0, "is_mate": False, "fill": 0.5,
             "label": "Balanced", "source": "stub"}
            for _ in snapshots
        ]
    monkeypatch.setattr(server, "evaluate_snapshots", _evaluate)
    return _evaluate


# ─── PieceTracker ───────────────────────────────────────────────────────────
def test_tracker_gives_every_piece_a_distinct_id():
    tracker = server.PieceTracker(Board())
    ids = list(tracker.ids.values())
    assert len(ids) == 32
    assert len(set(ids)) == 32


def test_tracker_carries_the_id_to_the_destination():
    board = Board()
    tracker = server.PieceTracker(board)
    moved = tracker.id_at(2, 7)                 # the right-hand red cannon
    captured = tracker.apply((2, 7, 2, 4))      # ...slides to the centre file

    assert captured is None                     # nothing stood there
    assert tracker.id_at(2, 4) == moved
    assert (2, 7) not in tracker.ids


def test_tracker_reports_the_captured_piece():
    board = Board()
    tracker = server.PieceTracker(board)
    victim = tracker.id_at(9, 1)                # black's left horse
    captured = tracker.apply((2, 1, 9, 1))      # red cannon takes it

    assert captured == victim
    assert tracker.id_at(9, 1) != victim        # the square now holds the cannon


def test_ids_survive_a_whole_sequence_of_moves():
    """Identity is the point of the tracker: the same piece keeps one id."""
    board = Board()
    tracker = server.PieceTracker(board)
    cannon = tracker.id_at(2, 7)
    for move in ((2, 7, 2, 4), (2, 4, 2, 2), (2, 2, 5, 2)):
        board.apply_move(*move)
        tracker.apply(move)
    assert tracker.id_at(5, 2) == cannon


# ─── serialisation ──────────────────────────────────────────────────────────
def test_serialize_tags_every_piece_with_its_id():
    board = Board()
    tracker = server.PieceTracker(board)
    pieces = server._serialize(board, tracker)

    assert len(pieces) == 32
    assert all(p["id"] for p in pieces)
    assert len({p["id"] for p in pieces}) == 32
    assert sum(1 for p in pieces if p["red"]) == 16


def test_notation_is_iccs():
    # the central cannon opening, the move the corpus writes as H2-E2
    assert server._notate((2, 7, 2, 4)) == "H2-E2"
    assert server._notate((0, 0, 9, 0)) == "A0-A9"


# ─── status reporting ───────────────────────────────────────────────────────
def test_status_of_a_quiet_opening_position():
    status = server._status(Board())
    assert status["over"] is False
    assert status["check"] is False
    assert "result" not in status


def test_status_reports_check_without_ending_the_game():
    board = _position({(9, 3): -GENERAL, (0, 3): CHARIOT, (0, 5): GENERAL}, BLACK)
    status = server._status(board)

    assert status["check"] is True
    assert status["over"] is False
    assert status["checkPos"] == {"r": 9, "c": 3}


def test_status_calls_checkmate_a_win_for_the_other_side():
    status = server._status(_mate_position())

    assert status["over"] is True
    assert status["reason"] == "checkmate"
    assert status["result"] == "red"        # Black is to move and cannot reply
    assert status["check"] is False         # the game is over, not merely checked


def test_status_calls_stalemate_a_loss_too():
    """Xiangqi differs from chess here, and the UI must say which it was."""
    status = server._status(_stalemate_position())

    assert status["over"] is True
    assert status["reason"] == "stalemate"
    assert status["result"] == "red"


# ─── frames ─────────────────────────────────────────────────────────────────
def test_frame_for_a_quiet_move(stub_eval):
    board = Board()
    tracker = server.PieceTracker(board)
    move = (2, 7, 2, 4)
    board.apply_move(*move)
    frame = server._frame_for(board, move, tracker, stub_eval([board])[0])

    assert frame["move"] == {"fr": 2, "fc": 7, "tr": 2, "tc": 4}
    assert frame["capture"] is False
    assert frame["capturedId"] is None
    assert frame["over"] is False
    assert len(frame["pieces"]) == 32


def test_frame_for_a_capture_names_the_piece_that_left(stub_eval):
    board = Board()
    tracker = server.PieceTracker(board)
    victim = tracker.id_at(9, 1)
    move = (2, 1, 9, 1)
    board.apply_move(*move)
    frame = server._frame_for(board, move, tracker, stub_eval([board])[0])

    assert frame["capture"] is True
    assert frame["capturedId"] == victim
    assert len(frame["pieces"]) == 31
    assert victim not in {p["id"] for p in frame["pieces"]}


def test_opening_frame_has_no_move(stub_eval):
    board = Board()
    frame = server._frame_for(board, None, server.PieceTracker(board),
                              stub_eval([board])[0])
    assert frame["move"] is None
    assert frame["capture"] is False


# ─── a whole game ───────────────────────────────────────────────────────────
def test_play_game_marks_the_ply_cap_as_a_draw(stub_eval, monkeypatch):
    """A game that merely runs out of moves is a draw, not a win for anyone."""
    monkeypatch.setattr(server, "_MAX_PLIES", 6)
    result = server.play_game("Random", "Random")

    assert result["plies"] == 6
    assert len(result["frames"]) == 7           # one per position, plus the start
    last = result["frames"][-1]
    assert last["over"] is True
    assert last["result"] == "draw"
    assert last["reason"] == "move limit"


def test_play_game_frames_carry_stable_ids(stub_eval, monkeypatch):
    monkeypatch.setattr(server, "_MAX_PLIES", 4)
    frames = server.play_game("Random", "Random")["frames"]

    # every id in a later frame was present in the one before it, or was
    # captured — ids are never reissued mid-game
    for earlier, later in zip(frames, frames[1:]):
        before = {p["id"] for p in earlier["pieces"]}
        after = {p["id"] for p in later["pieces"]}
        assert after <= before


# ─── compare ────────────────────────────────────────────────────────────────
def test_compare_asks_every_agent_the_same_position(stub_eval):
    result = server.compare_position([], ["Random", "Minimax d1"])

    assert result["turn"] == "red"
    assert [a["agent"] for a in result["agents"]] == ["Random", "Minimax d1"]
    for answer in result["agents"]:
        assert answer["notation"]
        assert set(answer["move"]) == {"fr", "fc", "tr", "tc"}
        # neither of these has a network, so there is no instinct to report
        assert answer["opinion"] is None
        assert answer["followedInstinct"] is None


def test_compare_follows_the_moves_it_is_given(stub_eval):
    result = server.compare_position([(2, 7, 2, 4)], ["Minimax d1"])
    assert result["turn"] == "black"


def test_compare_counts_distinct_answers(stub_eval):
    result = server.compare_position([], ["Minimax d1", "Minimax d1"])
    # the same agent twice must agree with itself
    assert result["distinct"] == 1


def test_compare_refuses_a_finished_position(stub_eval, monkeypatch):
    monkeypatch.setattr(server, "Board", _mate_position)
    with pytest.raises(server.HumanMoveError):
        server.compare_position([], ["Minimax d1"])


def test_compare_reuses_agents_between_calls(stub_eval):
    first = server._compare_agent("Minimax d1")
    assert server._compare_agent("Minimax d1") is first


def test_compare_skips_agents_this_machine_does_not_have(stub_eval):
    result = server.compare_position([], ["Random", "Nonexistent Agent"])
    assert [a["agent"] for a in result["agents"]] == ["Random"]


# ─── taking a move back, and resigning ──────────────────────────────────────
def _started_game(side="red"):
    """A real human-vs-AI session against the checkpoint-free Random agent."""
    return server.start_human_game(side, "Random")


def test_undo_returns_the_position_to_the_human(stub_eval):
    started = _started_game()
    sid = started["sessionId"]
    first = started["legal"][0]
    server.human_move(sid, *first)
    back = server.undo_move(sid)
    # one opening frame and nothing else: both plies are gone
    assert len(back["frames"]) == 1
    assert back["frames"][0]["move"] is None
    assert back["legal"], "it is the human's move again, so there are hints"


def test_undo_keeps_the_piece_ids_the_browser_already_has(stub_eval):
    started = _started_game()
    sid = started["sessionId"]
    before = {p["id"] for p in started["frames"][0]["pieces"]}
    server.human_move(sid, *started["legal"][0])
    back = server.undo_move(sid)
    assert {p["id"] for p in back["frames"][0]["pieces"]} == before


def test_move_without_reply_then_reply(stub_eval):
    # the page asks for the AI's reply separately, so your move's verdict is
    # on screen while the AI thinks
    started = _started_game()
    sid = started["sessionId"]
    mine = server.human_move(sid, *started["legal"][0], reply=False)
    assert len(mine["frames"]) == 1 and mine["awaitingReply"]
    with pytest.raises(server.HumanMoveError):
        server.human_move(sid, *started["legal"][0], reply=False)   # not your turn
    theirs = server.ai_reply(sid)
    assert len(theirs["frames"]) == 1 and theirs["legal"]
    with pytest.raises(server.HumanMoveError):
        server.ai_reply(sid)                                         # already replied


def test_undo_refuses_when_the_human_has_not_moved(stub_eval):
    started = _started_game()
    with pytest.raises(server.HumanMoveError):
        server.undo_move(started["sessionId"])


def test_undo_leaves_a_playable_session(stub_eval):
    started = _started_game()
    sid = started["sessionId"]
    server.human_move(sid, *started["legal"][0])
    back = server.undo_move(sid)
    # the session still works afterwards, which a desynced board would not
    assert server.human_move(sid, *back["legal"][0])["frames"]


def test_resign_forgets_the_session(stub_eval):
    sid = _started_game()["sessionId"]
    assert server.resign_game(sid)["gameOver"] is True
    with pytest.raises(server.HumanMoveError):
        server.resign_game(sid)


# ─── routing ────────────────────────────────────────────────────────────────
@pytest.fixture
def live_server():
    """The real handler on an ephemeral port.

    Only the routes that need no engine and no checkpoint are exercised here;
    this is about the router, not about play.
    """
    import threading
    from http.server import ThreadingHTTPServer

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{httpd.server_address[1]}"
    finally:
        httpd.shutdown()
        httpd.server_close()
        thread.join(timeout=5)


def _get(base: str, path: str):
    import urllib.error
    import urllib.request

    try:
        with urllib.request.urlopen(base + path, timeout=10) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


@pytest.mark.parametrize("path", ["/", "/?v=1", "/index.html", "/index.html?v=2"])
def test_the_app_is_served_whatever_the_query_string(live_server, path):
    """A query on the URL must not turn the app into a 404."""
    status, body = _get(live_server, path)
    assert status == 200
    assert b"<title>XIANGQIMASTER</title>" in body


def test_agents_endpoint_describes_the_roster(live_server):
    import json

    status, body = _get(live_server, "/api/agents")
    payload = json.loads(body)

    assert status == 200
    assert "Random" in payload["agents"]
    assert payload["start"]["pieces"]           # the opening position, for the board
    for character in payload["characters"].values():
        assert character["persona"]
        # Every card carries its rating from the league with bots (checked
        # against the CSV in test_card_elo_matches_the_league_with_bots).
        assert character["elo"]
        # the difficulty pips on the roster cards: every opponent has to carry
        # one, or a card renders with an empty ladder under its name
        assert character["level"] in (1, 2, 3, 4, 5)


def test_assets_cannot_be_escaped(live_server):
    """The asset route serves sprites, not whatever is above them on disk."""
    assert _get(live_server, "/assets/pieces/pieces.svg")[0] == 200
    assert _get(live_server, "/assets/../server.py")[0] == 404
    assert _get(live_server, "/assets/pieces/missing.svg")[0] == 404


def test_unknown_paths_are_refused(live_server):
    assert _get(live_server, "/nonsense")[0] == 404


# ─── post-game review ──────────────────────────────────────────────────────


def test_review_says_so_when_no_engine_is_installed(monkeypatch):
    """The review is argued by the engine; without one it declines rather than
    inventing verdicts."""
    monkeypatch.setattr(
        server, "_review_engine", lambda: (False, lambda: None)
    )
    out = server.review_game([[2, 1, 2, 4]])
    assert out["engine"] is None
    assert out["plies"] == []


def test_general_squares_counts_only_the_generals_own_moves():
    """Pressure is read off the position: a General with nowhere to step is the
    plainest statement of it there is."""
    board = Board()
    # from the opening both Generals have exactly one square to step to
    assert server._general_squares(board, RED) == 1
    assert server._general_squares(board, -RED) == 1


def test_mobility_matches_the_move_generator():
    board = Board()
    assert server._mobility(board, RED) == len(generate_legal_moves(board, RED))


# Each card's agent, as the league with bots names it.
_CARD_TO_LEAGUE = {
    "Random": "random", "Minimax d1": "minimax_d1", "Minimax d2": "minimax_d2",
    "Minimax d3": "minimax_d3", "IL (human)": "il_human", "MCTS v2": "mcts_v2",
    "Distill (Pikafish)": "distill_small", "Pikafish MAX": "pikafish_d8",
    "IL + search": "search_full", "IL + search, top move only": "search_top1",
    "IL + search, no move list": "search_uniform",
    "IL + search, no judgement": "search_value_zero",
    "IL + search, random judgement": "search_value_noise",
}


def test_card_elo_matches_the_league_with_bots():
    """The Elo on each card is the league-with-bots fit, rounded, and its level
    follows the bands (below 1600, 1600s, 1700s, 1800 and up, the engine).

    The ratings were typed into server.py by hand; this reads them back against
    the file they came from, so a later refit cannot leave the cards behind.
    """
    import csv
    import os

    path = os.path.join(os.path.dirname(__file__), "..", "..", "results",
                        "league_with_bots", "elo_random1500.csv")
    if not os.path.exists(path):
        pytest.skip("results/league_with_bots/elo_random1500.csv not present")
    with open(path, newline="", encoding="utf-8") as fh:
        fitted = {r["agent"]: float(r["elo"]) for r in csv.DictReader(fh)}
    for card, league in _CARD_TO_LEAGUE.items():
        c = server._CHARACTERS[card]
        assert c["elo"].strip("~+") == str(round(fitted[league])), card
        elo = fitted[league]
        band = 5 if league == "pikafish_d8" else (
            1 if elo < 1600 else 2 if elo < 1700 else 3 if elo < 1800 else 4)
        assert c["level"] == band, card
