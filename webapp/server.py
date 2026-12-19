"""Tiny stdlib web server for the XiangqiMaster demo prototype.

A chessgpt.ai-style single-page front-end (``index.html``) talks to two JSON
endpoints here. No third-party web framework — just ``http.server`` — so it runs
on the same Python that already has the project + PyTorch installed.

Endpoints
---------
GET  /                 → the single-page app (index.html)
GET  /api/agents       → {"agents": [...display names...], "characters": {...}}
GET  /api/play/stream  → Server-Sent Events: one frame per ply, as it is played
POST /api/play         → the same game, but only once it is finished
POST /api/move         → human-vs-AI: start / move / undo / resign (_handle_move)
POST /api/review       → a finished game, judged move by move by the engine.
POST /api/compare      → several agents' answers to ONE position, with the
                         engine's verdict on each and, where the agent has a
                         network, what that network wanted before search

The heavy work is playing the agents and scoring every position with Pikafish
or the value head. The streaming endpoint interleaves the two so the board
starts moving at once; the POST endpoint does the whole game first and is kept
as a fallback for clients without EventSource.
"""

from __future__ import annotations

import json
import os
import sys
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, ".."))
sys.path.insert(0, _ROOT)

from dashboard.components.advantage import evaluate_snapshots  # noqa: E402
from dashboard.components.agents_ui import (  # noqa: E402
    AGENT_NAMES, ALL_AGENT_NAMES, EXTRA_AGENT_NAMES, make_agent,
)
from dashboard.components.game_playback import iter_game, record_game  # noqa: E402
from src.environment import action_space, rules  # noqa: E402
from src.environment.board import Board  # noqa: E402
from src.environment.move_generator import generate_legal_moves  # noqa: E402
from src.utils.config import GENERAL, RED  # noqa: E402
from src.utils.render import piece_label  # noqa: E402

# One game at a time: the Pikafish engine singleton used for scoring is a single
# subprocess, so serialise play requests.
_PLAY_LOCK = threading.Lock()
_MAX_PLIES = 140   # keep demo games from dragging on
_MCTS_SIMS = 48    # fewer sims = much faster, strength barely changes (ablation)

# Human-vs-AI sessions, keyed by a generated session id. Each entry holds the
# live Board, the instantiated AI agent (kept alive across moves so an engine
# subprocess or loaded network isn't recreated on every request), which colour
# the human plays, and the PieceTracker carrying piece identity across the
# session (so the browser can animate moves and captures).
_SESSIONS: dict[str, dict] = {}
_SESSIONS_LOCK = threading.Lock()

# Character metadata for the opponent-select screen.
#
# Each agent is a person as well as a paradigm. "name" is who they are at the
# board — a courier who must get going, a retiree with all afternoon — "nick"
# is what the park would call them (every street player has one), "blurb" is
# their story — two sentences of who that person is, which is also the brief
# the portrait was drawn from — and "persona" names the PARADIGM.
#
# "persona" used to read "The Calculator", "The Rookie" and so on. Two "The X"
# labels on one card, one a person and one an abstraction, competed instead of
# complementing: a reader could not tell which was the character's name. It is
# now the thing the thesis actually compares — random play, classical search,
# imitation learning, self-play, distillation, an outside engine — printed in
# the pixel font as a category, which no one will mistake for a name. Three agents share the persona "The Calculator";
# the names are what tell them apart, and together they read as a ladder of how
# much time a life allows for thinking, which is exactly what search depth is.
# The AGENT NAME is never replaced by it — that is what the thesis measured,
# and every card still prints it. Only agents actually available on this
# machine are exposed to the frontend (filtered against AGENT_NAMES below).
#
# About the Elo values (updated 2026-12-19). Every card carries its rating
# from ONE fit, results/league_with_bots/elo_random1500.csv: the joint league's
# 55 pairs (100 games each) plus 65 pairs with the five experiment bots (50
# games each), sixteen agents in one pool, anchored on Random = 1500. Adding the
# bots moved the eleven league ratings by at most 15 points, all inside their
# intervals; results/league/elo_random1500.csv is the paper's table and is left
# as it was. Do not mix the two files on the cards: they are separately fitted. Two cards differ from the league setting and say so with a
# mark: the Seer runs at 48 simulations here against 100 in the league ("~"),
# and the Old Man runs Pikafish at depth 12 here against depth 8 in the league,
# so it is at least as strong as its league rating ("+").
# "level" is those same Elo values said in a way a stranger can act on: 1 is
# the floor, 5 is the engine. It is a reading aid on the cards, printed BESIDE
# the Elo and never instead of it — the numbers are the thesis result, and the
# whole roster stays visible and playable whatever the level says.
_CHARACTERS = {
    "Random": {
        "name": "The Nephew", "nick": "Flip-Flops",
        "blurb": "A teenager in flip-flops, playing one-handed while he scrolls his phone. He has not looked at the board once.",
        "persona": "Random play", "elo": "1500", "level": 1,
        "why": "Learns nothing at all. The floor every other agent is measured against.",
    },
    "Minimax d1": {
        "name": "The Courier", "nick": "Quick Hand",
        "blurb": "A delivery rider, helmet still on, engine still running. He slaps the piece down and he is gone — one glance is all the time his day allows.",
        "persona": "Classical search", "elo": "1661", "level": 2,
        "why": "Classical alpha-beta search, one ply deep. No learning of any kind.",
    },
    "Minimax d2": {
        "name": "The Shopkeeper", "nick": "Second Thoughts",
        "blurb": "A shop owner in his apron, stool carried out onto the pavement. He lifts the piece, puts it back, lifts it again, one eye on his shop the whole time.",
        "persona": "Classical search", "elo": "1797", "level": 3,
        "why": "Classical alpha-beta search with a hand-written evaluation, two plies deep.",
    },
    "Minimax d3": {
        "name": "The Retiree", "nick": "Cold Tea",
        "blurb": "A retiree with a big thermos and nowhere else to be. He has not moved in five minutes; his tea went cold and he does not care.",
        "persona": "Classical search", "elo": "1945", "level": 4,
        "why": "The same classical search, three plies deep — slower, and harder to beat.",
    },
    "IL (human)": {
        "name": "The Copyist", "nick": "The Notebook",
        "blurb": "A man with a worn notebook full of other people's games. Every move he plays is a move he once watched somebody else make.",
        "persona": "Imitation learning", "elo": "1831", "level": 4,
        "why": "Trained on 141,356 human games to predict the move a person would play.",
    },
    "MCTS v2": {
        "name": "The Seer", "nick": "Crouching Dragon",
        "blurb": "Every park has one, and everybody knows his nickname. Fan folded, eyes closed — he is already six moves further down the road than you.",
        "persona": "Self-play + search", "elo": "~1826", "level": 4,
        "why": "AlphaZero-style: searches ahead, guided by the network.",
    },
    "Distill (Pikafish)": {
        "name": "The Understudy", "nick": "The Shadow",
        "blurb": "The boy who sits behind the legend every single day and copies his hands. He plays like the old man, and not yet like himself.",
        "persona": "Engine distillation", "elo": "1726", "level": 3,
        "why": "Taught by the engine instead of by humans, to test whether a machine teacher wins.",
    },
    "Pikafish MAX": {
        "name": "The Old Man", "nick": "The Statue",
        "blurb": "The old man who never speaks, never moves and never loses. People have forgotten his name; they just point at him.",
        "persona": "Outside engine", "elo": "2498+", "level": 5,
        "why": "Not one of the four paradigms — an outside engine, included as the ceiling.",
    },
    # The mechanism experiments, one bot per arm (dashboard/components/
    # experiment_agents.py). Each is MCTS over the frozen network the
    # experiments used, il_dedup_phase1.pt, at the demo's 48 simulations
    # (400 in the experiments). Their Elo is from the league with bots, played
    # at these same 48 simulations, so unlike the Seer they carry no "~". The
    # "why" lines quote the experiment at 400 simulations, which measured
    # agreement with Pikafish, not playing strength; the two disagree for the
    # Dreamer and the Gambler (status.md, 19 December 2026).
    "IL + search": {
        "name": "The Scholar", "nick": "Second Look",
        "blurb": "He keeps the Copyist's notebook, but before every move he stops and reads each idea a few moves further before he plays.",
        "persona": "Search experiment", "group": "experiment", "elo": "1887", "level": 4,
        "why": "The imitation network plus search. In the experiment Pikafish approved 75.5% of its moves, against 68.3% for the network alone.",
    },
    "IL + search, top move only": {
        "name": "The Stubborn One", "nick": "One Idea",
        "blurb": "He has one move in mind and will not hear of another. He thinks hard, but only ever about that one.",
        "persona": "Search experiment", "group": "experiment", "elo": "1862", "level": 4,
        "why": "Search that may only follow the network's first choice. The gain from search disappears: 69.1% approved.",
    },
    "IL + search, no move list": {
        "name": "The Wanderer", "nick": "Every Door",
        "blurb": "He gives every move the same attention, the foolish ones as much as the good ones, and runs out of time for both.",
        "persona": "Search experiment", "group": "experiment", "elo": "1641", "level": 2,
        "why": "Search without the network's list of good moves. Worse than no search at all: 51.9% approved.",
    },
    "IL + search, no judgement": {
        "name": "The Dreamer", "nick": "Can't Tell",
        "blurb": "He reads the lines far ahead, but cannot tell who is winning at the end of them, so he plays his first instinct.",
        "persona": "Search experiment", "group": "experiment", "elo": "1955", "level": 4,
        "why": "Search with the value head switched off. It just repeats the network's first choice: 68.4% approved.",
    },
    "IL + search, random judgement": {
        "name": "The Gambler", "nick": "Coin Toss",
        "blurb": "He reads ahead like the Scholar, then decides who is winning by tossing a coin.",
        "persona": "Search experiment", "group": "experiment", "elo": "1890", "level": 4,
        "why": "Search with a value head that returns random numbers. Worse than no search: 63.1% approved.",
    },
}

# Cards for the extra agents (agents_ui.EXTRA_AGENT_NAMES): the remaining
# checkpoints, served for the Android client only. They are kept out of
# _CHARACTERS on purpose, so the web roster — and the Chinese page, which
# translates every _CHARACTERS card — stays exactly as it was. "version" names
# the variant of a character already on the roster. An Elo is given only where
# that exact checkpoint played in the league (results/league_with_bots/elo_random1500.csv); "level"
# then follows the same bands as the cards above. Never-rated agents get None.
_EXTRA_CHARACTERS = {
    "MCTS v1": {
        "name": "The Seer", "nick": "Crouching Dragon", "version": "v1",
        "blurb": "The Seer as he was the first summer in the park, before he learned to sit still.",
        "persona": "Self-play + search", "elo": None, "level": None,
        "why": "The first MCTS self-play run (20 iterations, fragmented training); v2 replaced it.",
    },
    "Distill (big)": {
        "name": "The Understudy", "nick": "The Shadow", "version": "big",
        "blurb": "The same boy, a few years on: he has watched the old man for longer and remembers more of it.",
        "persona": "Engine distillation", "elo": "1743", "level": 3,
        "why": "Taught by the engine like the Understudy, with a network four times larger (4.85M parameters).",
    },
    "IL (dedup)": {
        "name": "The Copyist", "nick": "The Notebook", "version": "dedup",
        "blurb": "The Copyist after he crossed out every game he had written down twice.",
        "persona": "Imitation learning", "elo": None, "level": None,
        "why": "Imitation learning on the de-duplicated games. The search experiments are built on this network.",
    },
    "PPO 1 (vs random)": {
        "name": "The Loner", "nick": "Own Table", "version": "vs random",
        "blurb": "He learned the game alone, at a folding table against a cousin who moved at random. Nobody ever showed him an opening.",
        "persona": "Reinforcement learning", "elo": None, "level": None,
        "why": "PPO from scratch, trained against a random opponent. No human games, no search.",
    },
    "PPO 1 (self-play)": {
        "name": "The Loner", "nick": "Own Table", "version": "self-play",
        "blurb": "Later he stopped waiting for the cousin and played both sides himself, evening after evening.",
        "persona": "Reinforcement learning", "elo": "1601", "level": 2,
        "why": "PPO from scratch, then self-play. No human games, no search.",
    },
    "PPO 2 (vs random)": {
        "name": "The Dropout", "nick": "Torn Notebook", "version": "vs random",
        "blurb": "He copied the Copyist's notebook for a while, then tore out the pages and went off to find his own moves.",
        "persona": "Imitation, then RL", "elo": None, "level": None,
        "why": "Starts from the imitation network, then PPO against a random opponent.",
    },
    "PPO 2 (self-play)": {
        "name": "The Dropout", "nick": "Torn Notebook", "version": "self-play",
        "blurb": "Now he practises only against himself, and the notebook's moves are fading from his hand.",
        "persona": "Imitation, then RL", "elo": "1603", "level": 2,
        "why": "Starts from the imitation network, then PPO self-play.",
    },
}


class PieceTracker:
    """Stable identity for every piece on the board.

    A board snapshot only says *what sits where*, never *which piece moved*.
    Without identity the browser has to tear down and rebuild all 32 pieces on
    every ply, which makes smooth movement and capture animation impossible.
    This assigns each piece an id once at the start of a game and carries that
    id along as moves are applied, so the front end can diff frame to frame.
    """

    __slots__ = ("ids",)

    def __init__(self, board) -> None:
        self.ids: dict[tuple[int, int], str] = {}
        counters: dict[tuple[str, int], int] = {}
        for color in (RED, -RED):
            side = "r" if color == RED else "b"
            for row, col, piece_type in board.pieces_of(color):
                key = (side, piece_type)
                n = counters.get(key, 0)
                counters[key] = n + 1
                self.ids[(row, col)] = f"{side}{piece_type}_{n}"

    def apply(self, move) -> str | None:
        """Carry the mover's id to its destination.

        Returns the id of the captured piece, or ``None`` for a quiet move —
        which is also how the front end knows a capture happened and which
        element to animate out.
        """
        from_row, from_col, to_row, to_col = move
        captured = self.ids.pop((to_row, to_col), None)
        moved = self.ids.pop((from_row, from_col), None)
        if moved is not None:
            self.ids[(to_row, to_col)] = moved
        return captured

    def id_at(self, row: int, col: int) -> str:
        # The fallback should never fire in normal play; it keeps a desynced
        # tracker from crashing the demo mid-presentation.
        return self.ids.get((row, col), f"x{row}_{col}")


def _serialize(board, tracker: PieceTracker) -> list[dict]:
    """A board → a flat list of pieces (with stable ids) for the front end."""
    pieces = []
    for color in (RED, -RED):
        for row, col, piece_type in board.pieces_of(color):
            pieces.append({
                "id": tracker.id_at(row, col),
                "r": row, "c": col,
                "t": piece_label(piece_type, color),
                "red": color == RED,
            })
    return pieces


def _status(board) -> dict:
    """Check / game-over state of ``board``, from the side to move's view.

    The side to move losing when it has no legal reply covers BOTH checkmate
    and stalemate, since stalemate is a loss in Xiangqi (docs/01-GAME-RULES.md
    section 6.3) — the two are distinguished only for the wording shown to the
    viewer. ``checkPos`` is where the threatened General stands, so the board
    can point at it.
    """
    over = not generate_legal_moves(board)
    in_check = rules.is_in_check(board, board.to_move)
    status: dict = {"check": in_check and not over, "over": over}
    if in_check or over:
        position = board.find_general(board.to_move)
        if position is not None:
            status["checkPos"] = {"r": position[0], "c": position[1]}
    if over:
        status["result"] = "black" if board.to_move == RED else "red"
        status["reason"] = "checkmate" if in_check else "stalemate"
    return status


def play_game(red: str, black: str, varied: bool = False) -> dict:
    """Play ``red`` vs ``black`` and return every position + its advantage."""
    moves, snapshots = record_game(
        make_agent(red, mcts_sims=_MCTS_SIMS, varied=varied),
        make_agent(black, mcts_sims=_MCTS_SIMS, varied=varied),
        max_plies=_MAX_PLIES,
    )
    evals = evaluate_snapshots(snapshots)

    tracker = PieceTracker(snapshots[0])
    frames = [
        _frame_for(board, moves[k - 1] if k > 0 else None, tracker, evals[k])
        for k, board in enumerate(snapshots)
    ]
    # record_game stops at the ply cap as well as at a terminal position, so a
    # game that simply ran out of moves is a draw rather than a win.
    if frames and not frames[-1]["over"] and len(moves) >= _MAX_PLIES:
        frames[-1].update(over=True, result="draw", reason="move limit")

    return {
        "red": red,
        "black": black,
        "plies": len(moves),
        "source": evals[0]["source"] if evals else "n/a",
        "frames": frames,
    }


# Agents are stateless between games, so the compare screen reuses them rather
# than reloading a checkpoint on every click.
_COMPARE_AGENTS: dict[str, object] = {}


def _compare_agent(name: str):
    if name not in _COMPARE_AGENTS:
        _COMPARE_AGENTS[name] = make_agent(name, mcts_sims=_MCTS_SIMS)
    return _COMPARE_AGENTS[name]


def _notate(move) -> str:
    """ICCS coordinate notation (``B2-B9``) — the dialect the corpus uses."""
    fr, fc, tr, tc = move
    return f"{'ABCDEFGHI'[fc]}{fr}-{'ABCDEFGHI'[tc]}{tr}"


def _network_opinion(agent, board, top_k: int = 3) -> dict | None:
    """What the agent's *network* thinks, before any search refines it.

    Returns the policy head's top legal moves with their probabilities and the
    value head's assessment, or ``None`` for an agent that has no network
    (Minimax, Random, the engine). Contrasting this with the move the agent
    actually plays is the point of the compare screen: for the MCTS agent the
    two can differ, and that difference IS the search doing its work.
    """
    network = getattr(agent, "network", None)
    if network is None:
        return None

    import numpy as np
    import torch

    from src.environment import encoder

    observation = encoder.encode(board)
    with torch.no_grad():
        logits, value = network(torch.from_numpy(observation).unsqueeze(0))
    logits = logits.squeeze(0).cpu().numpy()

    mask = action_space.legal_mask(board)
    masked = np.where(mask, logits, -np.inf)
    finite = masked[np.isfinite(masked)]
    if finite.size == 0:
        return None
    probs = np.exp(masked - finite.max())
    probs[~mask] = 0.0
    probs /= probs.sum()

    order = np.argsort(probs)[::-1][:top_k]
    return {
        "top": [
            {"notation": _notate(action_space.index_to_move(int(i))),
             "move": list(action_space.index_to_move(int(i))),
             "p": round(float(probs[i]), 4)}
            for i in order if probs[i] > 0
        ],
        # the value head speaks from the side to move's point of view
        "value": round(float(value.squeeze().item()), 3),
    }


def compare_position(moves: list, names: list[str]) -> dict:
    """Ask several agents what they would play in the SAME position.

    This is the screen the thesis is actually about: hold the position fixed,
    vary only the paradigm, and show that they disagree — and, via the engine's
    score for each answer, which disagreement was the costly one.
    """
    board = Board()
    for move in moves:
        board.apply_move(*move)
    if not generate_legal_moves(board):
        raise HumanMoveError("this position is already over — nothing to compare")

    results = []
    # Two agents picking the same move must be shown the same score. Pikafish
    # keeps a transposition table between calls, so searching the identical
    # position twice can come back a few centipawns apart — scoring each
    # distinct move once removes that distraction (and the duplicate work).
    scored: dict = {}
    for name in names:
        if name not in ALL_AGENT_NAMES:
            continue
        agent = _compare_agent(name)
        mask = action_space.legal_mask(board)
        move = action_space.index_to_move(agent.select_move(board, mask))

        if move not in scored:
            after = board.clone()
            after.apply_move(*move)
            scored[move] = evaluate_snapshots([after])[0]
        ev = scored[move]

        opinion = _network_opinion(agent, board)
        # Pikafish's score for each of the network's own top moves, so the
        # page can show where search's choice sits in the network's ranking:
        # the move-level pass@k result, on one position
        if opinion:
            for t in opinion["top"]:
                tm = tuple(t["move"])
                if tm not in scored:
                    after = board.clone()
                    after.apply_move(*tm)
                    scored[tm] = evaluate_snapshots([after])[0]
                t["redCp"] = scored[tm]["red_cp"]
        chosen = _notate(move)
        results.append({
            "agent": name,
            "move": {"fr": move[0], "fc": move[1], "tr": move[2], "tc": move[3]},
            "notation": chosen,
            "redCp": ev["red_cp"],
            "label": ev["label"],
            "opinion": opinion,
            # did search end up somewhere its own network would not have gone?
            "followedInstinct": (
                None if not opinion or not opinion["top"]
                else opinion["top"][0]["notation"] == chosen
            ),
        })

    return {
        "turn": "red" if board.to_move == RED else "black",
        "agents": results,
        "distinct": len({r["notation"] for r in results}),
    }


class HumanMoveError(ValueError):
    """An illegal or malformed human move, or an unknown session.

    Raised instead of letting a bad request crash the server; ``do_POST``
    catches it and reports a 400 with the message, per the project's
    convention of surfacing errors to the UI rather than 500-crashing.
    """


def _frame_for(board, move_tuple, tracker: PieceTracker, ev) -> dict:
    """Build one playback frame for a single board.

    ``board`` is the position *after* ``move_tuple`` was played, so the tracker
    is advanced by that move first — which is what yields ``capturedId``.
    """
    captured = tracker.apply(move_tuple) if move_tuple is not None else None
    frame = {
        "pieces": _serialize(board, tracker),
        "move": None,
        "capture": captured is not None,
        "capturedId": captured,
        "redCp": ev["red_cp"],
        "fill": ev["fill"],
        "label": ev["label"],
        "mate": ev["is_mate"],
    }
    if move_tuple is not None:
        fr, fc, tr, tc = move_tuple
        frame["move"] = {"fr": fr, "fc": fc, "tr": tr, "tc": tc}
    frame.update(_status(board))
    return frame


# ─── post-game review ──────────────────────────────────────────────────────
# Depth for the review search. Higher than the advantage bar's: the bar is
# redrawn after every ply while a game is being watched, the review runs once
# at the end and is the thing the verdicts are argued from.
_REVIEW_DEPTH = 10


def _review_engine():
    from dashboard.components.agents_ui import pikafish_available, pikafish_engine
    return pikafish_available(), pikafish_engine


def _mobility(board, color: int) -> int:
    return len(generate_legal_moves(board, color))


def _general_squares(board, color: int) -> int:
    """How many squares that side's General can still step to.

    A General with nowhere to go is the plainest statement of pressure there
    is, and it is a property of the position rather than of the material.
    """
    spot = None
    for row, col, piece_type in board.pieces_of(color):
        if piece_type == GENERAL:
            spot = (row, col)
            break
    if spot is None:
        return 0
    return sum(1 for m in generate_legal_moves(board, color)
               if (m[0], m[1]) == spot)


def review_game(moves: list[list[int]]) -> dict:
    """Walk a finished game and say, for every move, what the engine thought.

    The grade is the engine's own loss: the score of the position it would
    have reached minus the score of the one that was actually reached. The
    REASONS are read off the position rather than off the material — how much
    the opponent can still do, whether their General still has squares,
    whether the piece that moved can simply be taken, whether the move walked
    into check. "You dropped a chariot" is a symptom; the review is after the
    cause.
    """
    available, engine_factory = _review_engine()
    if not available:
        return {"engine": None, "plies": []}
    engine = engine_factory()

    board = Board()
    positions = [board.clone()]
    for mv in moves:
        board.apply_move(*(int(v) for v in mv))
        positions.append(board.clone())

    # one search per position, reused for both its score and its best move
    infos = []
    for pos in positions:
        if not generate_legal_moves(pos, pos.to_move):
            infos.append((0, True, None))          # nothing to search
            continue
        try:
            infos.append(engine.analyse(pos, depth=_REVIEW_DEPTH))
        except Exception:
            infos.append((0, False, None))

    out = []
    for k, mv in enumerate(moves, start=1):
        before, after = positions[k - 1], positions[k]
        mover = before.to_move
        other = -mover
        cp_before, mate_before, best = infos[k - 1]
        cp_after, mate_after, opp_best = infos[k]

        # Both scores are from the side to move at that position, so the value
        # of the played move to its mover is -cp_after, and the engine's own
        # line was worth cp_before. The difference is what the move cost.
        loss = None
        if not (mate_before or mate_after):
            loss = int(cp_before + cp_after)

        fr, fc, tr, tc = (int(v) for v in mv)
        played_best = best is not None and tuple(int(v) for v in best) == (fr, fc, tr, tc)

        # Can the piece that just moved simply be taken, with no answer?
        hangs = False
        if opp_best is not None and (int(opp_best[2]), int(opp_best[3])) == (tr, tc):
            probe = after.clone()
            probe.apply_move(*opp_best)
            hangs = not any((int(m[2]), int(m[3])) == (tr, tc)
                            for m in generate_legal_moves(probe, mover))

        out.append({
            "k": k,
            "loss": loss,
            # the mover's score before the move (None near a mate): lets a
            # client turn `loss` into lost win chance, as the web review does
            "cpBefore": None if mate_before else int(cp_before),
            "best": [int(v) for v in best] if best is not None else None,
            "playedBest": played_best,
            "check": rules.is_in_check(after, other),
            "intoCheck": rules.is_in_check(after, mover),
            "hangs": hangs,
            "oppMovesBefore": _mobility(before, other),
            "oppMovesAfter": _mobility(after, other),
            "myMovesBefore": _mobility(before, mover),
            "myMovesAfter": _mobility(after, mover),
            "oppGeneralBefore": _general_squares(before, other),
            "oppGeneralAfter": _general_squares(after, other),
            "capture": _piece_at(before, tr, tc),
            "moved": _piece_at(before, fr, fc),
        })
    return {"engine": "Pikafish", "depth": _REVIEW_DEPTH, "plies": out}


def _piece_at(board, row: int, col: int):
    for r, c, piece_type in board.pieces_of(RED):
        if (r, c) == (row, col):
            return piece_label(piece_type, RED)
    for r, c, piece_type in board.pieces_of(-RED):
        if (r, c) == (row, col):
            return piece_label(piece_type, -RED)
    return None


def _legal_for_human(session_id: str) -> list[list[int]]:
    """Every legal move the human may now play, as ``[fr, fc, tr, tc]`` rows.

    The browser draws a dot on each destination when a piece is picked up: a
    first-time player cannot be expected to know how a Cannon or an Elephant
    moves, and "click and find out" teaches it by trial and rejection. Sent
    once per reply rather than asked for per click, so selecting a piece costs
    no round trip. Empty when it is not the human's turn (or the game is over).
    """
    sess = _SESSIONS.get(session_id)
    if sess is None:
        return []
    board = sess["board"]
    if board.to_move != sess["human_color"]:
        return []
    return [list(m) for m in generate_legal_moves(board)]


def _play_ai_ply(session_id: str) -> tuple[dict | None, bool]:
    """Let a session's AI agent play one move. Returns ``(frame, game_over)``;
    ``frame`` is ``None`` only if the game was already over."""
    sess = _SESSIONS[session_id]
    board = sess["board"]
    if not generate_legal_moves(board):
        return None, True
    mask = action_space.legal_mask(board)
    move = action_space.index_to_move(sess["agent"].select_move(board, mask))
    board.apply_move(*move)
    sess["moves"].append(tuple(int(v) for v in move))
    ev = evaluate_snapshots([board])[0]
    frame = _frame_for(board, move, sess["tracker"], ev)
    return frame, frame["over"]


def start_human_game(human_side: str, ai_agent_name: str, varied: bool = False) -> dict:
    """Start a new human-vs-AI session. If the AI plays Red, it moves first,
    since Red always moves first in Xiangqi."""
    if human_side not in ("red", "black"):
        raise HumanMoveError("humanSide must be 'red' or 'black'")
    if ai_agent_name not in ALL_AGENT_NAMES:
        raise HumanMoveError(f"unknown agent: {ai_agent_name!r}")

    human_color = RED if human_side == "red" else -RED
    ai_color = -human_color
    agent = make_agent(ai_agent_name, mcts_sims=_MCTS_SIMS, varied=varied)

    board = Board()
    tracker = PieceTracker(board)
    session_id = uuid.uuid4().hex
    ev0 = evaluate_snapshots([board])[0]
    frames = [_frame_for(board, None, tracker, ev0)]

    with _SESSIONS_LOCK:
        _SESSIONS[session_id] = {
            "board": board,
            "agent": agent,
            "agent_name": ai_agent_name,
            "human_color": human_color,
            "ai_color": ai_color,
            "tracker": tracker,
            "moves": [],
        }

    game_over = False
    if ai_color == RED:
        ai_frame, game_over = _play_ai_ply(session_id)
        if ai_frame is not None:
            frames.append(ai_frame)

    legal = [] if game_over else _legal_for_human(session_id)
    return {
        "sessionId": session_id,
        "humanColor": human_side,
        "frames": frames,
        "gameOver": game_over,
        "legal": legal,
    }


def human_move(session_id: str, fr: int, fc: int, tr: int, tc: int,
               reply: bool = True) -> dict:
    """Apply one human move, validating legality, then let the session's AI
    reply if the game isn't over. Raises ``HumanMoveError`` on anything that
    should be reported to the UI as a 400 rather than crash the server.

    With ``reply=False`` the AI does not move yet: the human's move comes back
    scored on its own, so the page can show its verdict while the AI thinks,
    and the page then asks for the reply with ``ai_reply``. Before this, the
    verdict on your move arrived in the same response as the AI's reply and
    was on screen for a quarter of a second."""
    with _SESSIONS_LOCK:
        sess = _SESSIONS.get(session_id)
    if sess is None:
        raise HumanMoveError("unknown or expired session")

    board = sess["board"]
    if board.to_move != sess["human_color"]:
        raise HumanMoveError("it is not the human's turn")

    try:
        action = action_space.move_to_index((fr, fc, tr, tc))
    except KeyError:
        raise HumanMoveError("not a move this action space can encode") from None
    if not action_space.legal_mask(board)[action]:
        raise HumanMoveError("illegal move")

    board.apply_move(fr, fc, tr, tc)
    sess["moves"].append((fr, fc, tr, tc))
    ev = evaluate_snapshots([board])[0]
    frame = _frame_for(board, (fr, fc, tr, tc), sess["tracker"], ev)
    game_over = frame["over"]
    frames = [frame]

    if not reply and not game_over:
        return {"sessionId": session_id, "frames": frames, "gameOver": False,
                "legal": [], "awaitingReply": True}

    if not game_over:
        ai_frame, game_over = _play_ai_ply(session_id)
        if ai_frame is not None:
            frames.append(ai_frame)

    legal = [] if game_over else _legal_for_human(session_id)
    if game_over:
        with _SESSIONS_LOCK:
            _SESSIONS.pop(session_id, None)

    return {"sessionId": session_id, "frames": frames, "gameOver": game_over,
            "legal": legal}


def ai_reply(session_id: str) -> dict:
    """The AI's move after ``human_move(..., reply=False)``."""
    with _SESSIONS_LOCK:
        sess = _SESSIONS.get(session_id)
    if sess is None:
        raise HumanMoveError("unknown or expired session")
    if sess["board"].to_move != sess["ai_color"]:
        raise HumanMoveError("it is not the AI's turn")
    ai_frame, game_over = _play_ai_ply(session_id)
    frames = [ai_frame] if ai_frame is not None else []
    legal = [] if game_over else _legal_for_human(session_id)
    if game_over:
        with _SESSIONS_LOCK:
            _SESSIONS.pop(session_id, None)
    return {"sessionId": session_id, "frames": frames, "gameOver": game_over,
            "legal": legal}


def undo_move(session_id: str) -> dict:
    """Take back the human's last move (and the AI's reply with it).

    There is no undo on ``Board``, so the position is rebuilt by replaying the
    session's move list from the opening position. ``PieceTracker`` assigns ids
    deterministically from the starting board, so a replayed game hands the
    browser the same piece ids it already has and the diffing renderer keeps
    working. Returns the whole frame list, which the front end swaps in.
    """
    with _SESSIONS_LOCK:
        sess = _SESSIONS.get(session_id)
    if sess is None:
        raise HumanMoveError("unknown or expired session")

    moves = sess["moves"]
    if not moves:
        raise HumanMoveError("nothing to take back yet")

    # Truncate to the most recent position that is the human's to play again.
    human_is_red = sess["human_color"] == RED
    keep = len(moves) - 1
    while keep > 0 and ((keep % 2 == 0) != human_is_red):
        keep -= 1
    if keep == len(moves) or ((keep % 2 == 0) != human_is_red):
        raise HumanMoveError("nothing to take back yet")

    kept = [tuple(m) for m in moves[:keep]]
    board = Board()
    tracker = PieceTracker(board)
    frames = [_frame_for(board, None, tracker, evaluate_snapshots([board])[0])]
    for move in kept:
        board.apply_move(*move)
        frames.append(
            _frame_for(board, move, tracker, evaluate_snapshots([board])[0])
        )

    with _SESSIONS_LOCK:
        sess["board"] = board
        sess["tracker"] = tracker
        sess["moves"] = list(kept)

    return {
        "sessionId": session_id,
        "frames": frames,
        "gameOver": False,
        "legal": _legal_for_human(session_id),
    }


def resign_game(session_id: str) -> dict:
    """Give up: drop the session so its board and agent are not kept alive.

    The result screen is the browser's business — the server only needs to
    forget the game, and to say plainly that it is gone.
    """
    with _SESSIONS_LOCK:
        existed = _SESSIONS.pop(session_id, None) is not None
    if not existed:
        raise HumanMoveError("unknown or expired session")
    return {"sessionId": session_id, "resigned": True, "gameOver": True}


# What may be served out of webapp/assets/ (the sprites and nothing else).
_ASSET_TYPES = {".svg": "image/svg+xml", ".png": "image/png"}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code: int = 200) -> None:
        self._send(code, json.dumps(obj).encode("utf-8"), "application/json")

    def _sse(self, event: str, payload) -> None:
        body = f"event: {event}\ndata: {json.dumps(payload)}\n\n"
        self.wfile.write(body.encode("utf-8"))
        self.wfile.flush()

    def _handle_stream(self) -> None:
        """Stream one game to the browser as it is played (Server-Sent Events).

        ``/api/play`` plays the whole game and scores every position before the
        browser sees anything, which for a slow pairing is tens of seconds of
        blank board. Here each ply is evaluated and sent the moment it exists,
        so the match starts moving immediately and the viewer watches it happen
        rather than waiting for a recording.
        """
        query = parse_qs(urlsplit(self.path).query)
        red = (query.get("red") or [AGENT_NAMES[-1]])[0]
        black = (query.get("black") or [AGENT_NAMES[0]])[0]
        # ?vary=1 — break ties by coin toss so a rematch is a different game
        varied = (query.get("vary") or ["0"])[0] == "1"

        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Accel-Buffering", "no")   # tell any proxy not to buffer
        self.end_headers()

        try:
            with _PLAY_LOCK:
                tracker = None
                plies = 0
                source = "n/a"
                for move, board in iter_game(
                    make_agent(red, mcts_sims=_MCTS_SIMS, varied=varied),
                    make_agent(black, mcts_sims=_MCTS_SIMS, varied=varied),
                    max_plies=_MAX_PLIES,
                ):
                    if tracker is None:
                        tracker = PieceTracker(board)
                    ev = evaluate_snapshots([board])[0]
                    frame = _frame_for(board, move, tracker, ev)
                    if move is not None:
                        plies += 1
                        # iter_game stops once it has played _MAX_PLIES, so this
                        # is the last frame and nobody was checkmated: a draw.
                        if plies >= _MAX_PLIES and not frame["over"]:
                            frame.update(over=True, result="draw", reason="move limit")
                    else:
                        source = ev["source"]
                        self._sse("meta", {"red": red, "black": black, "source": source})
                    self._sse("frame", frame)
                self._sse("done", {"plies": plies, "source": source})
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            return                      # the viewer navigated away mid-game
        except Exception as exc:        # report to the UI instead of dying silently
            try:
                self._sse("fail", {"error": str(exc)})
            except OSError:
                pass

    def do_GET(self) -> None:  # noqa: N802
        # Route on the path alone: "/?x=1" is still the app, and a stale
        # bookmark with a query on it should not land on a bare 404.
        route = urlsplit(self.path).path
        if route.startswith("/api/android/"):
            self._handle_android_get(route)
        elif route == "/api/play/stream":
            self._handle_stream()
        elif route in ("/", "/index.html"):
            try:
                with open(os.path.join(_HERE, "index.html"), "rb") as fh:
                    self._send(200, fh.read(), "text/html; charset=utf-8")
            except OSError:
                self._send(404, b"index.html not found", "text/plain")
        elif route == "/api/agents":
            board = Board()
            start = _frame_for(board, None, PieceTracker(board), {
                "red_cp": 0, "fill": 0.5,
                "label": "Starting position", "is_mate": False,
            })
            characters = {name: _CHARACTERS[name] for name in AGENT_NAMES if name in _CHARACTERS}
            # extraAgents / extraCharacters: for the Android client; the web
            # page reads only "agents" and "characters", so its roster is unchanged
            extra = {n: _EXTRA_CHARACTERS[n] for n in EXTRA_AGENT_NAMES if n in _EXTRA_CHARACTERS}
            self._json({"agents": AGENT_NAMES, "characters": characters, "start": start,
                        "extraAgents": EXTRA_AGENT_NAMES, "extraCharacters": extra})
        elif route.startswith("/assets/"):
            self._send_asset(route)
        elif route == "/favicon.ico":
            self._send(204, b"", "image/x-icon")
        else:
            self._send(404, b"not found", "text/plain")

    def _send_asset(self, path: str) -> None:
        """Serve a file from webapp/assets/ — the generated piece sprites.

        Resolves the path first and then checks the result really is inside the
        assets directory, so '..' segments cannot walk out of it, and only
        serves the handful of extensions that belong there.
        """
        relative = path.lstrip("/").split("?", 1)[0]
        full = os.path.realpath(os.path.join(_HERE, relative))
        root = os.path.realpath(os.path.join(_HERE, "assets"))
        ctype = _ASSET_TYPES.get(os.path.splitext(full)[1].lower())
        if ctype is None or not full.startswith(root + os.sep):
            self._send(404, b"not found", "text/plain")
            return
        try:
            with open(full, "rb") as fh:
                self._send(200, fh.read(), ctype)
        except OSError:
            self._send(404, b"not found", "text/plain")

    def do_POST(self) -> None:  # noqa: N802
        if self.path.startswith("/api/android/"):
            self._handle_android_post(urlsplit(self.path).path)
        elif self.path == "/api/play":
            self._handle_play()
        elif self.path == "/api/move":
            self._handle_move()
        elif self.path == "/api/compare":
            self._handle_compare()
        elif self.path == "/api/review":
            self._handle_review()
        else:
            self._send(404, b"not found", "text/plain")

    # ─── Android client (webapp/android_api.py) ──────────────────────────
    def _handle_android_get(self, route: str) -> None:
        from webapp import android_api as aa

        try:
            query = parse_qs(urlsplit(self.path).query)
            name = route[len("/api/android/"):]
            if name == "ping":
                self._json({"ok": True, "agents": len(ALL_AGENT_NAMES)})
            elif name == "room":
                code = (query.get("code") or [""])[0]
                since = int((query.get("since") or ["0"])[0])
                self._json(aa.room_state(code, since))
            elif name == "leaderboard":
                self._json(aa.leaderboard())
            elif name == "puzzles":
                self._json(aa.puzzles())
            elif name == "manifest":
                self._json(aa.manifest())
            elif name.startswith("models/"):
                path = aa.model_path(name[len("models/"):])
                if path is None:
                    self._send(404, b"no such model", "text/plain")
                else:
                    with open(path, "rb") as fh:
                        self._send(200, fh.read(), "application/octet-stream")
            else:
                self._send(404, b"not found", "text/plain")
        except aa.ApiError as exc:
            self._json({"error": str(exc)}, code=400)
        except (OSError, ValueError) as exc:
            self._json({"error": str(exc)}, code=500)

    def _handle_android_post(self, route: str) -> None:
        from webapp import android_api as aa

        try:
            req = self._read_json()
            name = route[len("/api/android/"):]
            if name == "bestmove":
                self._json(aa.best_move(req, make_agent, ALL_AGENT_NAMES, _PLAY_LOCK))
            elif name == "room":
                self._json(aa.room_action(req))
            elif name == "result":
                self._json(aa.report_result(req))
            else:
                self._send(404, b"not found", "text/plain")
        except aa.ApiError as exc:
            self._json({"error": str(exc)}, code=400)
        except (KeyError, TypeError, ValueError) as exc:
            self._json({"error": f"bad request: {exc}"}, code=400)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length) or b"{}")

    def _handle_play(self) -> None:
        try:
            req = self._read_json()
            red = req.get("red") or AGENT_NAMES[-1]
            black = req.get("black") or AGENT_NAMES[0]
            with _PLAY_LOCK:
                result = play_game(red, black)
            self._json(result)
        except Exception as exc:  # report the error to the UI instead of 500-crashing
            self._json({"error": str(exc)}, code=400)

    def _handle_review(self) -> None:
        """Post-game review: every move judged against what the engine would
        have played, with the facts each verdict is argued from."""
        try:
            req = self._read_json()
            moves = [[int(v) for v in m] for m in (req.get("moves") or [])]
            if not moves:
                raise ValueError("no moves to review")
            with _PLAY_LOCK:
                result = review_game(moves)
            self._json(result)
        except Exception as exc:
            self._json({"error": str(exc)}, code=400)

    def _handle_move(self) -> None:
        """One human-vs-AI step: either start a session (``action: "start"``)
        play a move, take one back, or resign (``move`` / ``undo`` / ``resign``).
        A ``HumanMoveError`` (illegal move, bad session, bad request) is
        reported as a 400 with a clear message rather than a 500 crash;
        anything else is still caught, matching ``_handle_play``'s contract.
        """
        try:
            req = self._read_json()
            action = req.get("action")
            with _PLAY_LOCK:
                if action == "start":
                    result = start_human_game(
                        req.get("humanSide", "red"), req.get("aiAgent", AGENT_NAMES[-1]),
                        varied=bool(req.get("vary")),
                    )
                elif action == "move":
                    result = human_move(
                        req["sessionId"], int(req["fr"]), int(req["fc"]),
                        int(req["tr"]), int(req["tc"]),
                        reply=req.get("reply", True) is not False,
                    )
                elif action == "reply":
                    result = ai_reply(req["sessionId"])
                elif action == "undo":
                    result = undo_move(req["sessionId"])
                elif action == "resign":
                    result = resign_game(req["sessionId"])
                else:
                    raise HumanMoveError(
                        "action must be 'start', 'move', 'reply', 'undo' or 'resign'"
                    )
            self._json(result)
        except HumanMoveError as exc:
            self._json({"error": str(exc)}, code=400)
        except (KeyError, TypeError, ValueError) as exc:
            self._json({"error": f"bad request: {exc}"}, code=400)
        except Exception as exc:  # report the error to the UI instead of 500-crashing
            self._json({"error": str(exc)}, code=400)

    def _handle_compare(self) -> None:
        """Several agents, one position: ``{moves: [...], agents: [...]}``."""
        try:
            req = self._read_json()
            moves = [tuple(int(v) for v in m) for m in req.get("moves", [])]
            names = req.get("agents") or []
            if not names:
                raise HumanMoveError("no agents to compare")
            with _PLAY_LOCK:
                self._json(compare_position(moves, names))
        except HumanMoveError as exc:
            self._json({"error": str(exc)}, code=400)
        except (KeyError, TypeError, ValueError) as exc:
            self._json({"error": f"bad request: {exc}"}, code=400)
        except Exception as exc:  # report the error to the UI instead of 500-crashing
            self._json({"error": str(exc)}, code=400)

    def log_message(self, *args) -> None:  # quieter console
        return


def main() -> None:
    port = int(os.environ.get("PORT", "8502"))
    # HOST=0.0.0.0 lets a phone on the same Wi-Fi reach the server (the
    # Android client); the default stays local-only, as the demo always was.
    host = os.environ.get("HOST", "127.0.0.1")
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"XiangqiMaster demo on http://{host}:{port}  (agents: {len(AGENT_NAMES)})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()
