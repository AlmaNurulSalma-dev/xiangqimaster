"""Show how far a joint round-robin has got, while it is still running.

    python scripts/joint_progress.py results/joint_v1

Safe against a live run: it only reads the files the runner appends to, and
tolerates a half-written last line or a manifest being written as it looks.

The time estimate is not a flat average. Pairs differ enormously in cost -- two
networks with no search finish in minutes, anything with MCTS at 100
simulations per move or the engine takes far longer -- so once there are enough
finished pairs this fits a per-agent cost by least squares and prices the
remaining pairs with it. Until then it says so rather than quoting a number it
does not believe.
"""
import io
import json
import os
import sys
import time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

CKPT = "results/checkpoints"
ENGINE = "engines/pikafish/extracted/Pikafish-Windows-x86-64-universal.exe"


def expected_pool(root):
    """The agent names the runner would build, without loading anything.

    Mirrors scripts/run_joint_round_robin.build_pool. Only used when the run
    has not written its manifest yet; the manifest wins whenever it exists.
    """
    names = ["random"] + [f"minimax_d{d}" for d in (1, 2, 3)]
    optional = [
        ("il_human", "il_agent2_phase1.pt"),
        ("ppo_scratch", "ppo_agent1_selfplay.zip"),
        ("il_then_ppo", "ppo_agent2_selfplay.zip"),
        ("mcts_v2", "mcts_agent3_v2.best.pt"),
        ("distill_small", "distill_pikafish.pt"),
        ("distill_big", "distill_big.pt"),
    ]
    for name, fname in optional:
        if os.path.exists(os.path.join(root, CKPT, fname)):
            names.append(name)
    if os.path.exists(os.path.join(root, ENGINE)):
        names.append("pikafish_d8")
    return names


def runner_status():
    """(alive, started_at): True/False if we could tell, None if we could not look.

    Without this the report reads 'now playing X (started 41h ago)' for a run
    that died hours earlier, which is worse than saying nothing.

    started_at is when the live runner process itself started, as a unix time,
    or None. It is needed because the only other clock available here is the
    last write to pairs.jsonl, and that answers a different question: a pair
    is written when it FINISHES, so the gap since the last write is how long
    the file has been quiet, not how long the current pair has been playing.
    The two coincide only while the runner has never been restarted. After a
    restart the quiet time keeps counting from the old write and overstates
    the current pair, which once made a pair two minutes old read as 13h 14m.
    """
    script = (
        "$p = Get-CimInstance Win32_Process -Filter \"Name like '%python%'\" |"
        " Where-Object { $_.CommandLine -like '*run_joint_round_robin*' };"
        " if (-not $p) { 'none' } else {"
        " ($p | Sort-Object CreationDate | Select-Object -First 1)"
        ".CreationDate.ToString('o') }"
    )
    try:
        import subprocess
        out = subprocess.run(
            ["powershell", "-NoProfile", "-Command", script],
            capture_output=True, text=True, timeout=25, check=False)
        if out.returncode != 0:
            return None, None
        text = out.stdout.strip()
        if text == "none":
            return False, None
        if not text:
            return None, None
        from datetime import datetime
        try:
            return True, datetime.fromisoformat(text).timestamp()
        except ValueError:
            # Alive, but the timestamp did not parse. Say so rather than
            # inventing a start time: a wrong clock is worse than no clock.
            return True, None
    except Exception:
        return None, None


def fmt_hms(seconds):
    seconds = int(max(0, seconds))
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}h {m:02d}m" if h else f"{m}m {s:02d}s"


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "results/joint_v1"
    if not os.path.isdir(out_dir):
        sys.exit(f"{out_dir} does not exist yet "
                 f"(run from the project root, or give the full path)")

    pairs_path = os.path.join(out_dir, "pairs.jsonl")
    manifest_path = os.path.join(out_dir, "manifest.json")

    agents, n_games, anchor, source = None, None, None, ""
    if os.path.exists(manifest_path):
        try:
            m = json.load(open(manifest_path, encoding="utf-8"))
            agents = m.get("agent_order")
            n_games = m.get("n_games_per_pair")
            anchor = m.get("anchor")
            source = "manifest"
        except (json.JSONDecodeError, OSError):
            pass
    if not agents:
        # Walk up from the output directory to the project root.
        root = os.path.abspath(out_dir)
        while root != os.path.dirname(root) and not os.path.isdir(
                os.path.join(root, CKPT)):
            root = os.path.dirname(root)
        agents = expected_pool(root)
        source = "inferred (this run has not written its manifest yet)"

    alive, runner_started = runner_status()

    records = []
    if os.path.exists(pairs_path):
        with open(pairs_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        records.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass  # the runner may be mid-write
    if records and n_games is None:
        n_games = records[0].get("n_games")

    names = sorted(agents)
    all_pairs = [(a, b) for i, a in enumerate(names) for b in names[i + 1:]]
    all_pairs.sort()
    done_keys = {tuple(r["pair"]) for r in records}
    pending = [p for p in all_pairs if p not in done_keys]
    total, done = len(all_pairs), len(done_keys)

    print(f"{out_dir}")
    print(f"  {len(agents)} agents, {n_games or '?'} games per pair, "
          f"{total} pairs  [pool from {source}]")
    if anchor:
        print(f"  anchored on {anchor}")

    pct = done / total * 100 if total else 0
    filled = int(pct / 100 * 40)
    print(f"\n  [{'#' * filled}{'.' * (40 - filled)}] {pct:5.1f}%"
          f"   {done}/{total} pairs")
    if n_games:
        print(f"  {done * n_games:,} of {total * n_games:,} games played")

    if not records:
        print("\nNo pair has finished yet. The first result appears only when all "
              f"{n_games or '?'} of its games are done.")
        return

    secs = sum(r.get("seconds", 0) for r in records)
    print(f"  {fmt_hms(secs)} of play recorded, "
          f"{secs / done:.0f}s per pair on average")

    # --- what is happening now ---------------------------------------------
    if pending:
        a, b = pending[0]
        last_mtime = os.path.getmtime(pairs_path)
        quiet = time.time() - last_mtime
        if alive is False:
            print(f"\nNOT RUNNING. No round-robin process is alive, and nothing "
                  f"has been written for {fmt_hms(quiet)}.")
            print(f"  it stopped during : {a} vs {b}  (that pair's games are lost)")
            print("  resume with the same command; finished pairs are skipped")
        elif alive and runner_started is not None:
            # The pair began at whichever came last: the runner starting, or
            # the previous pair being written. Both are measured, not assumed.
            began = max(runner_started, last_mtime)
            since = ("the runner started" if began == runner_started
                     else "the previous pair finished")
            print(f"\nnow playing : {a} vs {b}   "
                  f"({fmt_hms(time.time() - began)} so far, since {since})")
        elif alive:
            print(f"\nnow playing : {a} vs {b}")
            print("  a runner is alive, but its start time could not be read, so "
                  "how long this pair has been playing is unknown")
            print(f"  nothing has been written for {fmt_hms(quiet)}")
        else:
            print(f"\nprobably playing : {a} vs {b}")
            print("  could not check whether a runner is alive")
            print(f"  nothing has been written for {fmt_hms(quiet)} "
                  f"(which is NOT how long this pair has been playing)")
        nxt = ", ".join(f"{x} vs {y}" for x, y in pending[1:4])
        if nxt:
            print(f"then        : {nxt}")

    # --- estimate ------------------------------------------------------------
    if pending:
        est = None
        if done >= len(names):
            try:
                import numpy as np
                idx = {n: i for i, n in enumerate(names)}
                A = np.zeros((done, len(names)))
                t = np.zeros(done)
                for i, r in enumerate(records):
                    A[i, idx[r["pair"][0]]] = 1
                    A[i, idx[r["pair"][1]]] = 1
                    t[i] = r.get("seconds", 0)
                cost = np.clip(np.linalg.lstsq(A, t, rcond=None)[0], 0, None)
                est = sum(cost[idx[a]] + cost[idx[b]] for a, b in pending)
            except Exception:
                est = None
        if est is None:
            est = len(pending) * (secs / done)
            note = ("flat average -- unreliable while the slow agents "
                    "(MCTS, the engine) have barely played")
        else:
            note = "per-agent cost fitted from the pairs finished so far"
        print(f"\nremaining   : {len(pending)} pairs, about {fmt_hms(est)}")
        print(f"              finishing around "
              f"{time.strftime('%a %H:%M', time.localtime(time.time() + est))}")
        print(f"              ({note})")
    else:
        print("\nAll pairs are finished.")

    # --- provisional standings ----------------------------------------------
    score, games, draws = {}, {}, 0
    for r in records:
        a, b = r["pair"]
        g = r.get("n_games", 0)
        score[a] = score.get(a, 0) + r["score_a"] * g
        score[b] = score.get(b, 0) + (1 - r["score_a"]) * g
        games[a] = games.get(a, 0) + g
        games[b] = games.get(b, 0) + g
        draws += r.get("draws", 0)
    print("\nprovisional standings (score per game, NOT Elo, incomplete):")
    for nm in sorted(score, key=lambda n: -score[n] / max(1, games[n])):
        opp = sum(1 for r in records if nm in r["pair"])
        print(f"  {nm:<16} {score[nm] / games[nm]:.3f}  "
              f"over {games[nm]:>4} games vs {opp} opponent(s)")
    total_games = sum(games.values()) // 2
    if total_games:
        print(f"\ndraw rate so far: {draws / total_games * 100:.1f}% "
              f"of {total_games:,} games")

    print("\nlast finished:")
    for r in records[-5:]:
        a, b = r["pair"]
        print(f"  {a} vs {b}: score {r['score_a']:.3f} "
              f"({r.get('wins_a', '?')}W/{r.get('draws', '?')}D/"
              f"{r.get('losses_a', '?')}L)  {r.get('seconds', 0):.0f}s")

    if pending:
        print(f"\nnot started yet ({len(pending)}):")
        shown = ", ".join(f"{a}-{b}" for a, b in pending[:10])
        print(f"  {shown}{' ...' if len(pending) > 10 else ''}")


if __name__ == "__main__":
    main()
