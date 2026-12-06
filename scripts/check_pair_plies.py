"""Replay selected league pairs, recording per-game ply counts.

The league summarised plies away into avg_plies. Two pairs against `random`
averaged ~250 plies against a next-highest of 107.86, with MAX_PLIES = 300,
so a large share of their draws may be games that hit the cap and were scored
0.5 rather than games that were actually drawn.

This replays the identical games -- play_match is deterministic given the pair
seed stored in pairs.jsonl -- and reports the ply distribution. The replay is
only trustworthy if it reproduces the stored score, W/D/L and avg_plies
exactly; that equality is asserted, not assumed.
"""
import argparse, json, os, sys, time, collections

sys.path.insert(0, os.path.abspath("."))
from src.evaluation.tournament import play_match
from src.evaluation.metrics import summarize, DRAW, WIN, LOSS
from src.utils.config import MAX_PLIES

PAIRS = {
    "il_then_ppo-random": ("il_then_ppo", "random"),
    "ppo_scratch-random": ("ppo_scratch", "random"),
    "il_human-random":    ("il_human", "random"),
}


def build(name, device="cpu"):
    if name == "random":
        from src.agents.random_agent import RandomAgent
        return RandomAgent(seed=0, name="random")
    if name == "il_human":
        from src.agents.neural_agent import NeuralAgent
        sys.argv = ["x"]
        from scripts.run_joint_round_robin import _network
        return NeuralAgent(_network("results/checkpoints/il_agent2_phase1.pt", device),
                           name="il_human", device=device)
    from src.training.ppo_train import load_ppo_agent
    f = {"ppo_scratch": "ppo_agent1_selfplay.zip",
         "il_then_ppo": "ppo_agent2_selfplay.zip"}[name]
    return load_ppo_agent(os.path.join("results/checkpoints", f), device=device, name=name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/league_plycheck")
    ap.add_argument("--pairs", default=",".join(PAIRS))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    stored = {}
    for line in open("results/league/pairs.jsonl", encoding="utf-8"):
        d = json.loads(line)
        stored[tuple(d["pair"])] = d

    print("MAX_PLIES = %d" % MAX_PLIES, flush=True)
    out = []
    for key in args.pairs.split(","):
        a, b = PAIRS[key]
        rec = stored[(a, b)]
        print("\n=== %s vs %s  (replaying seed %s)" % (a, b, rec["seed"]), flush=True)
        t0 = time.time()
        outcomes = play_match(build(a), build(b), rec["n_games"],
                              seed=rec["seed"], opening_random_plies=rec["opening_random_plies"])
        st = summarize(outcomes)
        same = (abs(st.score - rec["score_a"]) < 1e-9 and st.wins == rec["wins_a"]
                and st.draws == rec["draws"] and st.losses == rec["losses_a"]
                and abs(st.avg_game_length - rec["avg_plies"]) < 1e-6)
        print("  reproduces the stored record: %s" % ("YES" if same else "NO"), flush=True)
        if not same:
            print("   stored : score %.4f  %dW/%dD/%dL  avg %.2f"
                  % (rec["score_a"], rec["wins_a"], rec["draws"], rec["losses_a"], rec["avg_plies"]))
            print("   replay : score %.4f  %dW/%dD/%dL  avg %.2f"
                  % (st.score, st.wins, st.draws, st.losses, st.avg_game_length))

        plies = [o.plies for o in outcomes]
        capped = [o for o in outcomes if o.plies >= MAX_PLIES]
        draws = [o for o in outcomes if o.result == DRAW]
        capped_draws = [o for o in draws if o.plies >= MAX_PLIES]
        print("  plies: min %d  median %d  max %d" % (min(plies), sorted(plies)[len(plies)//2], max(plies)))
        print("  games at or above the cap: %d of %d" % (len(capped), len(outcomes)))
        print("  draws: %d total, %d of them at the cap (%.0f%%)"
              % (len(draws), len(capped_draws), 100*len(capped_draws)/max(len(draws), 1)))
        print("  score with capped games removed: %.4f over %d games"
              % ((sum({WIN: 1.0, DRAW: 0.5, LOSS: 0.0}[o.result] for o in outcomes if o.plies < MAX_PLIES)
                  / max(len(outcomes) - len(capped), 1)), len(outcomes) - len(capped)))
        hist = collections.Counter(min(p // 25 * 25, 300) for p in plies)
        print("  histogram (25-ply bins): " + "  ".join(
            "%d:%d" % (k, hist[k]) for k in sorted(hist)))
        print("  took %.0fs" % (time.time() - t0), flush=True)

        out.append({"pair": [a, b], "seed": rec["seed"], "max_plies": MAX_PLIES,
                    "reproduces_stored_record": same,
                    "plies": plies,
                    "results": [o.result for o in outcomes],
                    "a_color": [int(o.a_color) for o in outcomes]})

    p = os.path.join(args.out, "per_game.json")
    json.dump(out, open(p, "w", encoding="utf-8"), indent=1)
    print("\nwrote %s" % p)


if __name__ == "__main__":
    main()
