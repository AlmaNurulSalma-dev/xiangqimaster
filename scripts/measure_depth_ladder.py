"""How far is Pikafish at depth 8 from Pikafish at full search?

The league assigns depth 8 the rating 2,600 by fiat. Nothing measured that.
This measures the one thing that can be measured locally: the Elo gap between
depth 8 and deeper settings of the same engine, so that any external rating
claimed for the engine can be carried down to depth 8 by a known amount instead
of by assumption.

Each match builds BOTH engines fresh, because a reused engine process carries
state across games (status.md, 2026-12-06).
"""
import json, os, sys, time, math
sys.path.insert(0, os.path.abspath("."))
from src.agents.engine_agent import EngineAgent
from src.environment.elephanteye import ElephantEyeEngine
from src.evaluation.tournament import play_match
from src.evaluation.metrics import summarize
from src.evaluation import elo

EXE = os.path.abspath("engines/pikafish/extracted/Pikafish-Windows-x86-64-universal.exe")

def eng(depth):
    e = ElephantEyeEngine([EXE], depth=depth, protocol="uci",
                          cwd=os.path.dirname(EXE)).start()
    return EngineAgent(e, depth=depth, name="pikafish_d%d" % depth)

def main():
    games = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    pairs = [(8, 10), (8, 12), (8, 16), (8, 4)]
    out = []
    for a, b in pairs:
        t0 = time.time()
        st = summarize(play_match(eng(a), eng(b), games, seed=7000 + a * 100 + b,
                                  opening_random_plies=6))
        # Elo of a relative to b, from a's score
        gap = elo.estimate_rating_from_score(st.score, 0.0, )  if False else None
        s = min(max(st.score, 1e-4), 1 - 1e-4)
        delta = 400.0 * math.log10(s / (1 - s))
        ci = elo.elo_confidence_interval(st.score, games)
        print("d%-2d vs d%-2d : score %.3f  %dW/%dD/%dL  avg %.1f plies  "
              "delta %+.0f +/- %.0f Elo  (%.0fs)"
              % (a, b, st.score, st.wins, st.draws, st.losses,
                 st.avg_game_length, delta, ci, time.time() - t0), flush=True)
        out.append({"a": a, "b": b, "games": games, "score_a": st.score,
                    "wins_a": st.wins, "draws": st.draws, "losses_a": st.losses,
                    "avg_plies": st.avg_game_length, "delta_elo_a_minus_b": delta,
                    "ci95": ci, "seconds": time.time() - t0})
    os.makedirs("results/anchor_depth", exist_ok=True)
    json.dump(out, open("results/anchor_depth/depth_ladder.json", "w"), indent=1)
    print("wrote results/anchor_depth/depth_ladder.json")

if __name__ == "__main__":
    main()
