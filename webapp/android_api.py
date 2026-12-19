"""HTTP API for the Android client (docs/XiangqiMaster_Android_Requirements.md §7).

Mounted by webapp/server.py under ``/api/android/``. Plain JSON over HTTP, so
the phone needs nothing but HttpURLConnection:

=====================================  ==========================================
GET  /api/android/ping                 {"ok": true, "agents": n}
POST /api/android/bestmove             {"agent", "moves": [[fr,fc,tr,tc],...]} → {"move", "ms"}
GET  /api/android/models/<file>        an exported .onnx (export/android/models/)
GET  /api/android/manifest             export/android/manifest.json
GET  /api/android/puzzles              webapp/android_puzzles.json
GET  /api/android/leaderboard          players ordered by wins
POST /api/android/result               {"player", "result": "win|loss|draw", "opponent", "mode"}
POST /api/android/room                 {"action": "create|join|move|resign|leave", ...}
GET  /api/android/room?code=X&since=N  the room, with moves from ply N on
=====================================  ==========================================

Rooms are the online 1v1 / bot-in-room / AI-vs-AI broadcast backend. A seat
is a human (whoever holds it posts its moves) or a bot run ON THE HOST'S
PHONE: the host posts the bot's moves too. The server only checks that the
move is legal and that the poster owns the seat whose turn it is. Clients
poll ``state`` with ``since`` so each poll carries only new moves.

State is kept in memory and written to webapp/android_data/state.json after
every change, so a restart keeps rooms and the leaderboard.
"""

from __future__ import annotations

import json
import os
import random
import threading
import time

from src.environment import action_space, rules
from src.environment.board import Board
from src.environment.move_generator import generate_legal_moves
from src.utils.config import RED

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, ".."))
_DATA_DIR = os.path.join(_HERE, "android_data")
_STATE = os.path.join(_DATA_DIR, "state.json")
_PUZZLES = os.path.join(_HERE, "android_puzzles.json")
_MODELS = os.path.join(_ROOT, "export", "android", "models")
_MANIFEST = os.path.join(_ROOT, "export", "android", "manifest.json")

_LOCK = threading.Lock()
_ROOM_TTL = 6 * 3600          # rooms untouched this long are dropped


class ApiError(Exception):
    pass


def _load() -> dict:
    try:
        with open(_STATE, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    data.setdefault("rooms", {})
    data.setdefault("players", {})
    return data


_DB = _load()


def _save() -> None:
    os.makedirs(_DATA_DIR, exist_ok=True)
    tmp = _STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(_DB, f)
    os.replace(tmp, _STATE)


def _name(value) -> str:
    name = str(value or "").strip()[:24]
    if not name:
        raise ApiError("player name is required")
    return name


# ─── Leaderboard ────────────────────────────────────────────────────────────
def _record(player: str, outcome: str) -> None:
    p = _DB["players"].setdefault(player, {"wins": 0, "losses": 0, "draws": 0})
    key = {"win": "wins", "loss": "losses", "draw": "draws"}[outcome]
    p[key] += 1
    p["updated"] = int(time.time())


def report_result(req: dict) -> dict:
    outcome = req.get("result")
    if outcome not in ("win", "loss", "draw"):
        raise ApiError("result must be win, loss or draw")
    with _LOCK:
        _record(_name(req.get("player")), outcome)
        _save()
    return {"ok": True}


def leaderboard() -> dict:
    with _LOCK:
        rows = [{"player": k, **v} for k, v in _DB["players"].items()]
    rows.sort(key=lambda r: (-r["wins"], r["losses"], r["player"].lower()))
    for i, r in enumerate(rows, 1):
        r["rank"] = i
        games = r["wins"] + r["losses"] + r["draws"]
        r["games"] = games
        r["score"] = round((r["wins"] + 0.5 * r["draws"]) / games, 3) if games else 0.0
    return {"players": rows}


# ─── Rooms ──────────────────────────────────────────────────────────────────
def _board_of(room: dict) -> Board:
    b = Board()
    for m in room["moves"]:
        b.apply_move(*m)
    return b


def _new_code() -> str:
    while True:
        code = f"{random.randint(0, 999999):06d}"
        if code not in _DB["rooms"]:
            return code


def _seat(kind, owner, bot=None) -> dict:
    return {"kind": kind, "owner": owner, "bot": bot}


def _gc() -> None:
    now = time.time()
    for code in [c for c, r in _DB["rooms"].items() if now - r["touched"] > _ROOM_TTL]:
        del _DB["rooms"][code]


def _public(room: dict, since: int = 0) -> dict:
    out = {k: v for k, v in room.items() if k != "moves"}
    out["ply"] = len(room["moves"])
    out["since"] = since
    out["moves"] = room["moves"][since:]
    return out


def _finish(room: dict, result: str, reason: str) -> None:
    room["status"] = "finished"
    room["result"] = result
    room["reason"] = reason
    # the leaderboard counts games between two human seats only
    red, black = room["red"], room["black"]
    if red["kind"] == "human" and black["kind"] == "human" and red["owner"] and black["owner"]:
        if result == "draw":
            _record(red["owner"], "draw")
            _record(black["owner"], "draw")
        else:
            winner, loser = (red, black) if result == "red" else (black, red)
            _record(winner["owner"], "win")
            _record(loser["owner"], "loss")


def room_action(req: dict) -> dict:
    action = req.get("action")
    with _LOCK:
        _gc()
        if action == "create":
            return _create(req)
        code = str(req.get("code") or "")
        room = _DB["rooms"].get(code)
        if room is None:
            raise ApiError(f"no room {code!r}")
        player = _name(req.get("player"))
        if action == "join":
            out = _join(room, player)
        elif action == "move":
            out = _move(room, player, req)
        elif action == "resign":
            out = _resign(room, player)
        elif action == "leave":
            room["spectators"] = [s for s in room["spectators"] if s != player]
            out = room
        else:
            raise ApiError("action must be create, join, move, resign or leave")
        room["touched"] = time.time()
        _save()
        return _public(out)


def _create(req: dict) -> dict:
    host = _name(req.get("player"))
    mode = req.get("mode", "human")            # human | bot | broadcast
    side = req.get("side", "red")
    if side not in ("red", "black"):
        raise ApiError("side must be red or black")
    other = "black" if side == "red" else "red"
    room = {
        "code": _new_code(), "mode": mode, "host": host, "created": time.time(),
        "touched": time.time(), "status": "waiting", "result": None, "reason": None,
        "spectators": [], "moves": [], "red": None, "black": None,
    }
    if mode == "human":
        room[side] = _seat("human", host)
        room[other] = _seat("human", None)
    elif mode == "bot":
        # the host plays one side; a bot on the host's phone plays the other,
        # and a friend may join to watch
        room[side] = _seat("human", host)
        room[other] = _seat("bot", host, _bot_name(req.get("bot")))
        room["status"] = "playing"
    elif mode == "broadcast":
        room["red"] = _seat("bot", host, _bot_name(req.get("redBot")))
        room["black"] = _seat("bot", host, _bot_name(req.get("blackBot")))
        room["status"] = "playing"
    else:
        raise ApiError("mode must be human, bot or broadcast")
    _DB["rooms"][room["code"]] = room
    _save()
    return _public(room)


def _bot_name(value) -> str:
    name = str(value or "").strip()
    if not name:
        raise ApiError("a bot name is required")
    return name[:40]


def _join(room: dict, player: str) -> dict:
    for side in ("red", "black"):
        seat = room[side]
        if seat["owner"] == player:
            return room                                   # rejoin
    for side in ("red", "black"):
        seat = room[side]
        if seat["kind"] == "human" and seat["owner"] is None and room["status"] == "waiting":
            seat["owner"] = player
            room["status"] = "playing"
            return room
    if player not in room["spectators"]:
        room["spectators"].append(player)
    return room


def _move(room: dict, player: str, req: dict) -> dict:
    if room["status"] != "playing":
        raise ApiError(f"the game is {room['status']}")
    ply = int(req.get("ply", -1))
    if ply != len(room["moves"]):
        raise ApiError(f"stale move: the game is at ply {len(room['moves'])}, not {ply}")
    board = _board_of(room)
    side = "red" if board.to_move == RED else "black"
    if room[side]["owner"] != player:
        raise ApiError(f"it is {side}'s turn and that seat is not yours")
    move = tuple(int(v) for v in req.get("move") or [])
    if move not in generate_legal_moves(board):
        raise ApiError("illegal move")
    board.apply_move(*move)
    room["moves"].append(list(move))
    counts: dict = {}
    replay = Board()
    counts[replay.position_key()] = 1
    for m in room["moves"]:
        replay.apply_move(*m)
        counts[replay.position_key()] = counts.get(replay.position_key(), 0) + 1
    res = rules.get_game_result(board, repetition_count=counts[board.position_key()],
                                ply_count=len(room["moves"]))
    if res == rules.DRAW:
        _finish(room, "draw", "repetition or move limit")
    elif res != rules.ONGOING:
        _finish(room, "red" if res == RED else "black",
                "checkmate" if rules.is_in_check(board, board.to_move) else "stalemate")
    return room


def _resign(room: dict, player: str) -> dict:
    if room["status"] == "finished":
        return room
    for side, other in (("red", "black"), ("black", "red")):
        if room[side]["owner"] == player and room[side]["kind"] == "human":
            _finish(room, other, f"{side} resigned")
            return room
    raise ApiError("only a player in this room can resign")


def room_state(code: str, since: int) -> dict:
    with _LOCK:
        room = _DB["rooms"].get(code)
        if room is None:
            raise ApiError(f"no room {code!r}")
        return _public(room, max(0, since))


# ─── AI moves, models, puzzles ──────────────────────────────────────────────
def best_move(req: dict, make_agent, known: list, lock) -> dict:
    name = req.get("agent")
    if name not in known:
        raise ApiError(f"unknown agent: {name!r}")
    board = Board()
    for m in req.get("moves") or []:
        move = tuple(int(v) for v in m)
        if move not in generate_legal_moves(board):
            raise ApiError(f"illegal move in history: {list(move)}")
        board.apply_move(*move)
    if not generate_legal_moves(board):
        raise ApiError("the game is over")
    t0 = time.time()
    with lock:
        agent = make_agent(name, mcts_sims=int(req.get("sims") or 48), varied=bool(req.get("vary")))
        index = agent.select_move(board, action_space.legal_mask(board))
    return {"move": list(action_space.index_to_move(int(index))), "index": int(index),
            "ms": int((time.time() - t0) * 1000), "agent": name}


def model_path(name: str) -> str | None:
    if "/" in name or "\\" in name or not name.endswith(".onnx"):
        return None
    path = os.path.join(_MODELS, name)
    return path if os.path.isfile(path) else None


def manifest() -> dict:
    with open(_MANIFEST, encoding="utf-8") as f:
        return json.load(f)


def puzzles() -> dict:
    with open(_PUZZLES, encoding="utf-8") as f:
        return json.load(f)
