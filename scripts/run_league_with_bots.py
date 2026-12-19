"""One league of sixteen: the eleven league agents plus the five search-experiment bots.

The demo's five experiment bots (the Scholar, the Stubborn One, the Wanderer, the
Dreamer and the Gambler) were never played in the joint league, so their cards
said "Elo not rated". This puts them in one pool with the eleven league agents
and refits every rating together, anchored on random = 1500 as the league is.

What is played and what is reused
---------------------------------
* The 55 pairs among the eleven league agents are **reused, not replayed**: they
  are read (read-only) from ``results/league/pairs.jsonl``, 100 games each.
  They were played under the same protocol as the new pairs (six random opening
  plies, the same agents and checkpoints), so replaying them would cost about a
  day and add nothing but sample size. ``--replay-league`` replays them instead,
  at ``--games`` each, if that is ever wanted.
* The 65 new pairs (each bot against the eleven, and the bots against each
  other) are played at ``--games`` per pair, 50 by default.
* Mixing 100-game and 50-game pairs in one fit is fine for Bradley-Terry, which
  weights each pair by its games; the league runner refuses it only because it
  resumes a single run. Every pair records its own ``n_games``.

Nothing is written to ``results/league/``. Results go to ``--out``
(``results/league_with_bots/`` by default): ``pairs.jsonl`` (new pairs only),
``elo_random1500.csv``, ``head_to_head.csv`` and ``manifest.json``.

The bots
--------
Each is ``ExperimentSearchAgent`` over the frozen ``il_dedup_phase1.pt``, the
network the mechanism experiments used, at **48 simulations**, the setting the
demo plays (the experiments used 400; at 400 this run would take over 200 hours).
So the ratings describe the bots a visitor meets in the demo, not the
experiments' arms at 400 simulations. Note too that the league's ``il_human`` is
``il_agent2_phase1.pt``, not the deduplicated network the bots search over.

A check before anything is played
---------------------------------
The eleven league ratings are refitted from the reused pairs alone and compared
with ``results/league/elo_random1500.csv``; the run stops if any differs by more
than 0.1. That proves the fit here is the league's fit before it is trusted with
new data.

Run it in its own window and stop it with Ctrl+C (closing the window leaves it
running detached). Run the same command again to resume::

    C:/Users/kinet/xiangqi-venv/Scripts/python.exe -m scripts.run_league_with_bots

Smoke test (two games per pair, three opponents, a scratch directory)::

    python -m scripts.run_league_with_bots --games 2 --only random,minimax_d1 \\
        --bots full,value_zero --out results/league_with_bots_smoke --fresh
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time

LEAGUE_DIR = "results/league"
BOT_CKPT = "results/checkpoints/il_dedup_phase1.pt"
ANCHOR, ANCHOR_RATING = "random", 1500.0
OPENING_PLIES = 6
#: Pair seeds for the new pairs start here, well clear of the league's (1000 to 55000).
SEED_BASE = 500_000

#: arm -> (pool name, demo character)
BOTS = {
    "full": ("search_full", "The Scholar"),
    "top1": ("search_top1", "The Stubborn One"),
    "uniform": ("search_uniform", "The Wanderer"),
    "value_zero": ("search_value_zero", "The Dreamer"),
    "value_noise": ("search_value_noise", "The Gambler"),
}


def pair_key(a: str, b: str) -> tuple[str, str]:
    return (a, b) if a <= b else (b, a)


def load_pairs(path: str) -> dict[tuple[str, str], dict]:
    out: dict[tuple[str, str], dict] = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                rec = json.loads(line)
                out[tuple(rec["pair"])] = rec
    return out


def fit(pairs: dict[tuple[str, str], dict]) -> dict[str, float]:
    from experiments.joint_round_robin import anchor_ratings
    from src.evaluation import elo

    pairwise = [(a, b, r["score_a"], r["n_games"]) for (a, b), r in sorted(pairs.items())]
    return anchor_ratings(elo.fit_ratings(pairwise), anchor=ANCHOR, anchor_rating=ANCHOR_RATING)


def aggregate(name: str, pairs) -> tuple[float, int]:
    total, n = 0.0, 0
    for (a, b), r in pairs.items():
        g = r["n_games"]
        if a == name:
            total, n = total + r["score_a"] * g, n + g
        elif b == name:
            total, n = total + (1 - r["score_a"]) * g, n + g
    return (total / n if n else 0.0), n


def check_league_refit(league_pairs) -> None:
    """Refit the league from its own pairs and compare with the published table."""
    published = {}
    with open(os.path.join(LEAGUE_DIR, "elo_random1500.csv"), newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            published[row["agent"]] = float(row["elo"])
    mine = fit(league_pairs)
    worst = max(abs(mine[k] - published[k]) for k in published)
    print(f"check: league refit against elo_random1500.csv, largest difference {worst:.2f} Elo")
    if worst > 0.1:
        raise SystemExit("the refit does not reproduce the published league; not playing anything")


def build_bot(arm: str, sims: int, device: str):
    from dashboard.components.experiment_agents import ExperimentSearchAgent
    from src.training.imitation import load_network

    # load_network, as the demo does: this checkpoint is saved in a format the
    # league's shape-reading helper does not parse, and it is the standard size.
    net = load_network(BOT_CKPT, device=device)
    net.to(device).eval()
    name = BOTS[arm][0]
    return ExperimentSearchAgent(net, arm=arm, n_simulations=sims,
                                 name=name, seed=0)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--games", type=int, default=50, help="games per new pair")
    ap.add_argument("--out", default="results/league_with_bots")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--bot-simulations", type=int, default=48)
    ap.add_argument("--bots", default=",".join(BOTS), help="comma-separated arms")
    ap.add_argument("--only", default="", help="comma-separated subset of league agents")
    ap.add_argument("--replay-league", action="store_true",
                    help="replay the 55 league pairs instead of reusing them")
    ap.add_argument("--fresh", action="store_true",
                    help="delete <out>/pairs.jsonl first instead of resuming")
    args = ap.parse_args(argv)

    from experiments.joint_round_robin import AgentSpec
    from scripts.run_joint_round_robin import build_pool
    from src.evaluation.metrics import summarize
    from src.evaluation.tournament import play_match

    # The league pool, built exactly as the league built it.
    league_args = argparse.Namespace(
        minimax_depths=[1, 2, 3], mcts_simulations=100, device=args.device,
        engine_exe="engines/pikafish/extracted/Pikafish-Windows-x86-64-universal.exe",
        engine_depth=8, no_engine=False, only=args.only)
    specs = build_pool(league_args)
    league_names = [s.name for s in specs]

    arms = [a.strip() for a in args.bots.split(",") if a.strip()]
    unknown = set(arms) - set(BOTS)
    if unknown:
        raise SystemExit(f"unknown bot arms: {sorted(unknown)}")
    for arm in arms:
        specs.append(AgentSpec(BOTS[arm][0], "search_experiment",
                               lambda arm=arm: build_bot(arm, args.bot_simulations, args.device),
                               meta={"arm": arm, "character": BOTS[arm][1],
                                     "checkpoint": BOT_CKPT,
                                     "n_simulations": args.bot_simulations}))
    names = [s.name for s in specs]
    by_name = {s.name: s for s in specs}

    # Pairs reused from the league.
    league_all = load_pairs(os.path.join(LEAGUE_DIR, "pairs.jsonl"))
    if not args.only:
        check_league_refit(league_all)
    reused = {} if args.replay_league else {
        k: dict(v, source=LEAGUE_DIR) for k, v in league_all.items()
        if k[0] in league_names and k[1] in league_names}
    for rec in reused.values():
        assert rec["opening_random_plies"] == OPENING_PLIES, rec

    os.makedirs(args.out, exist_ok=True)
    pairs_path = os.path.join(args.out, "pairs.jsonl")
    if args.fresh and os.path.exists(pairs_path):
        os.remove(pairs_path)
    done = load_pairs(pairs_path)
    stale = {k for k, v in done.items() if v["n_games"] != args.games
             or v["opening_random_plies"] != OPENING_PLIES}
    if stale:
        raise SystemExit(f"{pairs_path} holds pairs played under another setting "
                         f"({sorted(stale)[:3]} ...); use a new --out")

    todo = sorted({pair_key(a, b) for i, a in enumerate(names) for b in names[i + 1:]}
                  - set(reused))
    manifest = {
        "agents": names,
        "paradigms": {s.name: s.paradigm for s in specs},
        "meta": {s.name: s.meta for s in specs},
        "games_per_new_pair": args.games,
        "league_pairs": "replayed" if args.replay_league else f"reused from {LEAGUE_DIR}/pairs.jsonl",
        "opening_random_plies": OPENING_PLIES,
        "anchor": ANCHOR, "anchor_rating": ANCHOR_RATING,
        "written_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    with open(os.path.join(args.out, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)

    left = [p for p in todo if p not in done]
    print(f"{len(names)} agents; {len(reused)} league pairs reused; {len(todo)} pairs to play "
          f"at {args.games} games, {len(todo) - len(left)} already done, {len(left)} left", flush=True)

    built = {}

    def agent(n):
        if n not in built:
            built[n] = by_name[n].build()
        return built[n]

    for index, (a, b) in enumerate(todo):
        if (a, b) in done:
            continue
        seed = SEED_BASE + 1000 * (index + 1)
        t0 = time.time()
        stats = summarize(play_match(agent(a), agent(b), args.games, seed=seed,
                                     opening_random_plies=OPENING_PLIES))
        rec = {"pair": [a, b], "n_games": args.games, "score_a": stats.score,
               "wins_a": stats.wins, "draws": stats.draws, "losses_a": stats.losses,
               "avg_plies": stats.avg_game_length, "seed": seed,
               "opening_random_plies": OPENING_PLIES, "seconds": round(time.time() - t0, 1)}
        with open(pairs_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
        done[(a, b)] = rec
        print(f"[{len(done)}/{len(todo)}] {a} vs {b}: score {stats.score:.3f} "
              f"({stats.wins}W/{stats.draws}D/{stats.losses}L) in {rec['seconds']}s "
              f"at {time.strftime('%H:%M')}", flush=True)

    # Fit everything together.
    from src.evaluation import elo

    allpairs = {**reused, **done}
    ratings = fit(allpairs)
    rows = []
    for n, r in sorted(ratings.items(), key=lambda kv: -kv[1]):
        score, g = aggregate(n, allpairs)
        rows.append([n, by_name[n].paradigm, round(r, 1),
                     round(elo.elo_confidence_interval(score, g), 1), round(score, 3), g])
    with open(os.path.join(args.out, "elo_random1500.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["agent", "paradigm", "elo", "elo_ci95", "score", "games"])
        w.writerows(rows)
    cell = {}
    for (a, b), r in allpairs.items():
        cell[(a, b)], cell[(b, a)] = r["score_a"], 1 - r["score_a"]
    ordered = sorted(ratings)
    with open(os.path.join(args.out, "head_to_head.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["score (win=1, draw=0.5) \\ opponent", *ordered])
        for a in ordered:
            w.writerow([a] + ["" if a == b else round(cell[(a, b)], 3) for b in ordered])

    print(f"\nwrote {args.out}/elo_random1500.csv (random = 1500)")
    for n, _, r, ci, s, g in rows:
        print(f"  {n:<20} {r:8.1f} +/- {ci:5.1f}   score {s:.3f} over {g} games")
    return 0


if __name__ == "__main__":
    sys.exit(main())
