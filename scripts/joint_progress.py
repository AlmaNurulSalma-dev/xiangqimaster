"""Show how far a joint round-robin has got, while it is still running.

    python scripts/joint_progress.py results/joint_v1

Reads only the files the runner appends to, so it is safe to run against a live
run: it never opens anything the runner writes to in place.
"""
import io
import json
import os
import sys
import time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

out_dir = sys.argv[1] if len(sys.argv) > 1 else "results/joint_v1"
pairs_path = os.path.join(out_dir, "pairs.jsonl")
manifest_path = os.path.join(out_dir, "manifest.json")

if not os.path.isdir(out_dir):
    sys.exit(f"{out_dir} does not exist yet")

total = None
n_games = None
if os.path.exists(manifest_path):
    try:
        m = json.load(open(manifest_path, encoding="utf-8"))
        agents = m.get("agent_order") or []
        total = len(agents) * (len(agents) - 1) // 2
        n_games = m.get("n_games_per_pair")
        print(f"{len(agents)} agents, {n_games} games per pair")
    except (json.JSONDecodeError, OSError):
        pass  # being written right now

records = []
if os.path.exists(pairs_path):
    with open(pairs_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    pass  # last line may be half-written

if not records:
    print("no pairs finished yet - the first one appears when its games are done")
    sys.exit(0)

done = len(records)
secs = sum(r.get("seconds", 0) for r in records)
per = secs / done
line = f"{done} pair(s) done"
if total:
    line += f" of {total}  ({done / total * 100:.0f}%)"
print("\n" + line)
print(f"  {secs / 60:.0f} min of play so far, {per:.0f}s per pair on average")
if total and done < total:
    left = (total - done) * per
    eta = time.strftime("%H:%M", time.localtime(time.time() + left))
    print(f"  about {left / 3600:.1f} h remaining, finishing around {eta}")

print("\nlast finished:")
for r in records[-5:]:
    a, b = r["pair"]
    print(f"  {a} vs {b}: score {r['score_a']:.3f} "
          f"({r.get('wins_a', '?')}W/{r.get('draws', '?')}D/{r.get('losses_a', '?')}L)"
          f"  {r.get('seconds', 0):.0f}s")

seen = sorted({n for r in records for n in r["pair"]})
print(f"\nagents seen so far ({len(seen)}): {', '.join(seen)}")
