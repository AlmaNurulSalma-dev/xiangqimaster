# XiangqiMaster Android — Requirements & Preparation

> End-of-term Android assignment (not thesis). This file is the spec to hand to Claude Code.
> Build in **Android Studio**, language **Java** (the course material uses Java), min SDK 24, target latest.

## 1. Assignment constraints (from lecturer)

- Personal-interest **online** app that applies: **data storage, dynamic interfaces, network access, multi-threading**.
- Deliverables: full source code · **release APK** · **4 screenshots** · report **10–20 pages** (design ideas, implementation, issues summary).
- Report: key code only; code must be **< 1/3 of the report**.

## 2. Feasibility verdict

**Yes, XiangqiMaster fits**, as long as it has a real online part (not only offline vs-AI).
Every course topic has a natural place in a chess app (mapping below). The game AI also gives a strong,
concrete multi-threading case (AI search must not block the UI thread).

## 3. Course material → feature mapping

| Course material | Concepts taught | Where it is used in XiangqiMaster |
|---|---|---|
| Java Ch1–Ch2, Development Basics | Activity lifecycle, layouts (Linear/Constraint), Toast, SeekBar, Adapter | All screens; SeekBar for AI difficulty / volume in Settings |
| 讲义（二） | Intent, Bundle, SharedPreferences, AlertDialog | Pass game mode/side via Intent+Bundle; settings & login token in SharedPreferences; dialogs for resign/draw/game over |
| 讲义（三）阶段一 | Intent, RecyclerView, BaseAdapter/ListView, SharedPreferences | Match history list, online room list, puzzle list |
| Fragment 页面联动 | Fragment, ViewPager2, TabLayout, FragmentStateAdapter, Bundle args | Main screen: tabs **Play / Puzzles / History / Leaderboard / Profile** |
| Data Storage and Sharing | SQLite (SQLiteOpenHelper), Room, ContentProvider/ContentResolver | Room DB: games, moves, puzzles cache; optional ContentProvider exposing match history |
| Handler / Thread / Looper lab | Thread, Handler, Looper, Message | AI engine on worker thread → result via Handler; game clock ticking via Handler; network calls off the UI thread |
| 本地音乐播放器 | MediaPlayer, SeekBar, Service, ContentResolver | Background music + move/capture sounds; volume control |
| (Network — required by brief, not in handouts) | HttpURLConnection + JSON (org.json) | Online play, puzzle download, leaderboard |

Rule for Claude Code: **use exactly these APIs where possible** (Handler/Thread rather than coroutines/RxJava; HttpURLConnection or OkHttp only if needed; Room or SQLiteOpenHelper). The point is to demonstrate course material.

## 4. Feature scope

### Must-have (MVP)
1. **Board & rules engine** — 9×10 board drawn with a custom `View` (Canvas), tap to select/move, full legal-move validation (incl. flying general, check, checkmate, stalemate).
2. **Game modes**
   - Local 2-player (pass-and-play)
   - vs AI — pick one of 4 agents (Minimax, PPO, IL+RL, MCTS) from the web version's roster; runs on a **worker Thread**, result via **Handler**
   - **Online 1v1** — create/join room by 6-digit code, moves synced through Firestore listeners
   - **Online AI** — play against agents running on the PC server (`webapp/server.py`) over HTTP
3. **Game clock** per side, updated by Handler `postDelayed`.
4. **Match history** saved in Room/SQLite (mode, opponent, result, date, move list) → RecyclerView list → tap to **replay** the game move by move.
5. **Online puzzles** (残局) — downloaded as JSON from server, cached in DB for offline use.
6. **Leaderboard** — fetched from server, shown in RecyclerView.
7. **Settings** (SharedPreferences): username, AI level (SeekBar), sound on/off, music volume, board theme.
8. **Sound** — MediaPlayer/SoundPool for moves, captures, check; optional background music.
9. **Dialogs** — resign, offer draw, game-over result (AlertDialog), Toast for errors.

### Nice-to-have
- Simple login/register (username + password hash on server).
- ContentProvider exposing match history (shows "data sharing" chapter).
- Export a game as text (WXF/ICCS notation) via share Intent.
- Undo move (offline modes only).

### Out of scope
- ELO matchmaking, Pikafish move review on-device (needs native engine — use the server instead if wanted).

## 4b. Reference: existing web version (`C:\Users\kinet\OneDrive\Documents\xiangqimaster`)

The Android app is a **mobile client of the existing XiangqiMaster project**. Claude Code should read these first and mirror them, not reinvent:

| Web/Python source | What to reuse in Android |
|---|---|
| `src/environment/board.py`, `pieces.py`, `rules.py`, `move_generator.py` | Port to Java `engine/` 1:1 (same piece codes: +Red/−Black, types 1..7). Port the tests in `tests/test_environment/` as JUnit tests. |
| `src/environment/encoder.py` | Java `Encoder`: 14×10×9 float planes, player-relative, **rotate 180° when Black to move**. Must match Python exactly. |
| `src/environment/action_space.py` | Java `ActionSpace`: identical 2086-move index ↔ move mapping (generate the table from Python and ship it as a JSON asset to avoid drift). |
| `src/agents/minimax_agent.py`, `mcts.py` | Port Minimax and MCTS search logic to Java. |
| `src/models/network.py` + `results/checkpoints/*.pt` | Export to **ONNX** (one script, `scripts/export_onnx.py`), run with **ONNX Runtime Android** (Java API). |
| `webapp/server.py` (`/api/agents`, `/api/move`, `/api/compare`, `/api/review`) | The Android app can call this server as **"Online AI / Review"** mode → doubles as the network-access requirement. |
| `webapp/index.html`, `webapp/assets/` (piece sprites, 9 character portraits + stories) | Visual design, agent roster (name, nickname, story), move-grade badges (BRILLIANT…BLUNDER). |
| `webapp/NOTES.md` "Things that will bite you" | Same pitfalls apply: stalemate = loss in Xiangqi; board aspect 8:9; render the human ply immediately before the AI reply arrives. |

### AI agents — ALL bots, every one playable on-device AND over the network

Hard requirement from the owner: **every agent model is used**, and **every agent can play through the network** as well.

**Full roster** (names/nicknames/stories from `webapp/server.py`, plus the two PPO agents):

| # | Bot (web key) | Character | Model / engine | On-device | Via network |
|---|---|---|---|---|---|
| 1 | Random | The Nephew | — | Java | ✓ |
| 2–4 | Minimax d1/d2/d3 | The Courier / The Shopkeeper / The Retiree | — | Java | ✓ |
| 5 | IL (human) | The Copyist | `il_agent2_phase1.pt` (+ `il_dedup_phase1.pt` variant) | ONNX | ✓ |
| 6 | MCTS v2 | The Seer | v2 = `mcts_agent3_v2.best.pt`, v1 = `mcts_agent3.pt` (not `mcts_agent3_v2.pt`, see below) | ONNX + Java MCTS | ✓ |
| 7 | Distill (Pikafish) | The Understudy | `distill_pikafish.pt` (+ `distill_big.pt` variant) | ONNX | ✓ |
| 8 | Pikafish MAX | The Old Man | Pikafish engine (C++/NNUE) | NDK build (stretch goal) | ✓ (always) |
| 9–13 | IL + search (5 variants) | The Scholar / Stubborn One / Wanderer / Dreamer / Gambler | IL net + Java search configs | ONNX + Java | ✓ |
| 14–15 | PPO agent 1 / 2 (+ self-play versions) | new characters (write in the same style) | `ppo_agent1*.zip`, `ppo_agent2*.zip` (stable-baselines3) | ONNX (extract policy net) | ✓ |

**Exactly 10 checkpoints are exported** — the 6 `.pt` files and 4 PPO `.zip` files named in the table above:
`il_agent2_phase1.pt`, `il_dedup_phase1.pt`, `mcts_agent3.pt` (Seer v1), `mcts_agent3_v2.best.pt` (Seer v2),
`distill_pikafish.pt`, `distill_big.pt`, `ppo_agent1.zip`, `ppo_agent1_selfplay.zip`, `ppo_agent2.zip`, `ppo_agent2_selfplay.zip`.

`results/checkpoints/` holds an 11th, `mcts_agent3_v2.pt`. It is **not exported**: it is the training-resume
snapshot at the last iteration (it has the `.buffer.pkl` and `.meta.json` next to it), and the selected model is
`mcts_agent3_v2.best.pt`, which is what the web demo, the league and the user manual all use.

Variants appear as "versions" of the same character (e.g. The Seer v1/v2).

**Delivery tiers.** The full roster is still required, but it is built in two passes so that a
submittable app exists early:
- **Tier 1 (submittable):** Random + Minimax d1–d3 in Java, The Copyist via ONNX, every bot via
  Online AI (HTTP), Firebase 1v1 rooms, leaderboard, history/replay, settings, sounds. Covers all four
  course requirements and the 4 screenshots. Build order steps 1–9.
- **Tier 2 (full roster):** every other on-device model, Java MCTS / IL+search, network modes 2 and 3,
  Pikafish NDK. Build order step 9b.

**How each bot plays over the network (three network modes, all required; mode 1 is Tier 1, modes 2–3 are Tier 2):**
1. **Online AI (HTTP)** — app → `webapp/server.py` on the PC (`/api/agents`, `/api/move`, `/api/compare`, `/api/review`). Every bot including Pikafish MAX is selectable. Add the PPO agents to the server's roster too.
2. **Bot in an online room (Firebase)** — a player creates a Firestore room and seats any bot as the opponent or as a second player; the host device runs the bot on-device and writes its moves to Firestore, so a friend on another phone can watch or play against/with it.
3. **AI vs AI online broadcast** — two bots play on one device (or the server's `/api/play/stream`, SSE), moves are pushed to a Firestore room; other phones spectate live.

**On-device inference:**
- Export: `scripts/export_onnx.py` in the xiangqimaster repo — loads each `.pt` into `PolicyValueNetwork` (and the SB3 `.zip` via `PPO.load(...).policy`, wrap feature extractor + action head into one `nn.Module` with output logits 2086), exports opset 17, optional int8 dynamic quantization. Output to `app/src/main/assets/models/`.
- Runtime: **ONNX Runtime Android** (`com.microsoft.onnxruntime:onnxruntime-android`), one shared `OrtEnvironment`, one session per model, loaded lazily on a background thread.
- Expected speed (mid phone): single-inference agents ~5–20 ms; MCTS / IL+search ~1–3 s at 200 sims (sims = difficulty, plus a hard time cap).
- APK size (measured, `export/android/manifest.json`): fp32 models total **~82 MB** — five 1.15M-param nets at 4.7 MB, `distill_big` 19.5 MB, four PPO policies at 9.7 MB. Ship fp32 for Tier 1 (The Copyist, 4.7 MB) and fetch the rest over HTTP on first use (another network feature).
- **int8 is not a safe default.** Quantizing only the linear layers (the conv layers broke it) keeps 20/20 chosen moves for the four PPO nets and `il_human`, but only 14–18/20 for the other five, and saves little on them (4.7 → 3.5 MB). Results per model in `export/android/verification.json`. Use fp32 unless size forces otherwise.
- Extra bots over HTTP: `/api/agents` returns `extraAgents` + `extraCharacters` (Seer v1, Understudy big, Copyist dedup, The Loner and The Dropout in vs-random / self-play versions). The web roster (`agents`) is unchanged.
- **Pikafish on-device (stretch):** cross-compile Pikafish for `arm64-v8a` with the NDK, run it as a child process talking UCI over stdin/stdout from a worker Thread; the NNUE file is downloaded on first use. If this fails, The Old Man stays network-only — the app must not depend on it.

**Shared rules:**
- Interface `Agent { String id(); Move selectMove(Board b, AgentContext ctx); }`; implementations `LocalJavaAgent`, `OnnxAgent`, `OnnxSearchAgent`, `RemoteAgent` (HTTP), `UciEngineAgent`.
- All on worker Threads, results via Handler; cancel on Activity destroy.
- **Parity test required** for every exported model: ~20 fixed positions, Python vs Java must match on encoder tensor, legal mask, and logits (≤1e-4). Fixtures generated by a Python script.
- A bot whose model fails to load is greyed out in the roster with "available online only" and falls back to `RemoteAgent`.

### Online backend decision
- **Firebase** (Auth + Firestore) for accounts, online 1v1 rooms, leaderboard — works with VPN. Demo phone **must** run VPN; offline modes stay usable without it.
- **Plain HTTP** (HttpURLConnection + JSON) to the existing Python `webapp/server.py` for "Online AI" / post-game review, so the report can show explicit network code.

## 5. Screens (Activities & Fragments)

| Screen | Type | Notes |
|---|---|---|
| SplashActivity | Activity | Loads settings, checks server reachable |
| LoginActivity | Activity | Optional; saves token in SharedPreferences |
| MainActivity | Activity + TabLayout + ViewPager2 | Hosts 5 Fragments |
| PlayFragment | Fragment | Buttons: Local / vs AI / Create room / Join room |
| PuzzleFragment | Fragment | RecyclerView of puzzles |
| HistoryFragment | Fragment | RecyclerView of saved games |
| LeaderboardFragment | Fragment | RecyclerView from server |
| ProfileFragment | Fragment | Stats + settings entry |
| GameActivity | Activity | Board view, clocks, move list, resign/draw; mode via Intent extras |
| ReplayActivity | Activity | Step forward/back through a saved game (SeekBar to scrub) |
| SettingsActivity | Activity | SharedPreferences, SeekBars |

## 6. Architecture

```
app/
 ├─ engine/      Board, Piece, Move, MoveGenerator, RuleChecker, Minimax (pure Java, unit-testable)
 ├─ ui/          Activities, Fragments, BoardView (custom View), adapters
 ├─ data/        Room entities (GameRecord, MoveRecord, Puzzle), DAOs, AppDatabase, optional ContentProvider
 ├─ net/         ApiClient (HttpURLConnection + JSON), RoomApi, PuzzleApi, LeaderboardApi
 ├─ thread/      AiWorker (Thread + Handler), PollingWorker, GameClock
 └─ audio/       SoundManager (MediaPlayer/SoundPool)
```

Threading rule: **nothing heavy on the main thread** — AI search, DB writes, HTTP calls all on worker threads; UI updates only via `Handler(Looper.getMainLooper())` or `runOnUiThread`.

## 7. Backend

- **Firebase**: Auth (email/anonymous), Firestore collections `rooms/{code}` (players, moves[], status), `users/{uid}` (name, wins, losses), `puzzles/`. Leaderboard = query on users ordered by wins. Requires VPN in China.
- **Existing Python server** (`webapp/server.py`, port 8502) reachable on the same Wi-Fi: `/api/agents`, `/api/move`, `/api/review`. Add `android:usesCleartextTraffic` or a network security config for LAN HTTP. Requires `INTERNET` permission.

## 8. Data model (Room)

- `GameRecord(id, mode, opponentName, playerSide, result, startedAt, durationSec, fenStart)`
- `MoveRecord(id, gameId, index, fromX, fromY, toX, toY, notation)`
- `Puzzle(id, title, fen, solution, difficulty, solved, downloadedAt)`

## 9. Preparation checklist (before opening Claude Code)

- [ ] Install/update **Android Studio**, SDK, one emulator (Pixel, API 34) + a real phone with USB debugging
- [ ] Create Firebase project, add Android app, download `google-services.json`
- [ ] Install `onnx` and `onnxruntime` into the project venv (`C:\Users\kinet\xiangqi-venv`) — not installed yet; `torch` and `stable-baselines3` already are
- [ ] Export the 10 checkpoints listed in §4b to ONNX + generate parity fixtures (Python side, in the xiangqimaster repo)
- [ ] Decide: login yes/no; server on LAN or cloud
- [ ] Gather assets: board & piece images (draw yourself or free-licensed), move/capture sounds, optional BGM (royalty-free)
- [ ] Puzzle data: 10–20 endgames in FEN (you have Xiangqi journals — reuse positions you know)
- [ ] Create GitHub repo (e.g. `AlmaNurulSalma-dev/xiangqimaster-android`)
- [ ] Put this file in the repo root (or as `CLAUDE.md`) so Claude Code reads it

## 10. Suggested build order for Claude Code

1. Project skeleton + MainActivity with TabLayout/ViewPager2 and empty Fragments
2. Pure-Java rules engine + unit tests
3. BoardView + local 2-player GameActivity
4. Minimax AI on worker Thread + Handler; game clock
4b. ONNX Runtime + Encoder/ActionSpace parity tests, then **one** ONNX bot end to end (The Copyist, `il_agent2_phase1`) with its parity test passing. The other models come in step 9b — they reuse the same `OnnxAgent` code with a different file.
5. Room DB, save games, History list, ReplayActivity
6. Settings (SharedPreferences) + sounds (MediaPlayer)
7. HTTP ApiClient to webapp/server.py (Online AI / review)
8. Firebase Auth, online rooms, leaderboard, puzzles
9. Polish, signed **release APK** (Build → Generate Signed Bundle/APK; keep the keystore safe)
9b. Extend to the full roster: remaining ONNX bots (each with its parity test), MCTS / IL+search in Java, bot seated in a Firebase room, AI-vs-AI broadcast, Pikafish NDK stretch goal. Rebuild the release APK after.
10. Take the 4 screenshots, then write the report

## 11. The 4 screenshots (plan)

1. Main screen with tabs (dynamic interface / Fragments)
2. Game in progress vs AI (board, clocks, "AI thinking…" = multithreading)
3. Online room (room code + opponent connected = network)
4. Match history / replay (data storage)

## 12. Report outline (10–20 pages, code < 1/3)

1. Introduction & motivation (why Xiangqi) — 1 p
2. Requirements analysis & feature list — 1–2 p
3. System design: architecture diagram, screen flow, DB schema, API design — 3–4 p
4. Implementation of key modules (short snippets only): rules engine, BoardView, AI thread + Handler, Room, HttpURLConnection, Fragments/ViewPager2 — 4–6 p
5. Testing & screenshots — 1–2 p
6. Problems encountered & solutions (e.g. UI freeze from AI on main thread, polling sync bugs, cleartext HTTP blocked) — 1–2 p
7. Summary & future work — 1 p

Keep a running "issues log" while building — it becomes section 6 for free.

## 13. How to run this with Claude Code

### Setup (once)
1. Create the Android project folder, e.g. `C:\Users\kinet\AndroidStudioProjects\XiangqiMasterAndroid`.
2. Copy this file into it and rename it to **`CLAUDE.md`**. Claude Code reads it automatically in every session.
3. Also put a copy in `C:\Users\kinet\OneDrive\Documents\xiangqimaster\docs\XiangqiMaster_Android_Requirements.md`.
4. Install Android Studio and the SDK; create the Firebase project before the Firebase step.

### Session 1 — in the `xiangqimaster` folder (Python prep)
Run `claude` there and send:

```
Read docs/XiangqiMaster_Android_Requirements.md, sections 4b and "AI agents".
Do the Python-side prep for the Android port only. Don't touch the training code; in the webapp,
change only the roster in webapp/server.py (step 5).
0. Install onnx and onnxruntime into C:\Users\kinet\xiangqi-venv.
1. scripts/export_onnx.py: export the 10 checkpoints listed in section 4b to ONNX
   (6 PolicyValueNetwork .pt files plus the 4 SB3 PPO .zip policies; skip mcts_agent3_v2.pt),
   fp32 and int8 versions, output to export/android/models/.
2. Verify each ONNX model against PyTorch on 20 positions (logits within 1e-4).
3. scripts/make_parity_fixtures.py: write JSON fixtures (FEN, encoder tensor, legal mask,
   logits per model) to export/android/fixtures/.
4. Dump the 2086-entry action-space table to export/android/action_space.json.
5. Add the PPO agents to the roster in webapp/server.py. webapp/ has other uncommitted work in it:
   commit only your own hunks, staged by path (see AGENTS.md).
Show me a plan first, then implement, then run the tests.
```

### Session 2 — in the Android project folder
Copy `export/android/` into the project, then run `claude` there and send:

```
Read CLAUDE.md. This is an Android Studio project in Java.
The reference implementation is the Python project at C:\Users\kinet\OneDrive\Documents\xiangqimaster
(read src/environment, src/agents and webapp/NOTES.md when porting).
Models and fixtures are in export/android/.
Follow "Suggested build order" one step at a time. For each step:
plan → implement → build → run tests → stop and tell me what to check on the phone.
Start with step 1.
```

### Working rules
- One build step per session; `/clear` between big steps.
- Commit to git after every step that works.
- Keep `docs/issues-log.md`; append every bug fixed (becomes report section 6).
- Never skip the parity tests in step 4b.
