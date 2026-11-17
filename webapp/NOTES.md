# webapp — state of the demo

Handoff notes for the interactive demo (`webapp/`). Written so a new session can
pick the work up without re-reading the whole repository. Everything here was
true on **17 Nov 2026**; check `git log` and `git status` before trusting the
status section.

For the research context see `docs/13-WORKLOG.md` and
`research/13_advisor_consultation.md`. For *this* directory, read on.

---

## What it is

A single-page demo of the thesis: four AI paradigms playing Xiangqi, meant to be
shown live at the defense. Two modes — **Watch AI vs AI** and **Play vs AI** —
plus a **Compare** screen that asks several agents the same position.

Deliberately dependency-free: `http.server` on the Python side, one hand-written
HTML file on the browser side. No framework, no build step, no CDN at runtime
except Google Fonts. It has to run on a laptop with no network in a exam room.

## Run it

```bash
C:/Python314/python.exe webapp/server.py      # http://localhost:8502
```

`PORT=8503` picks another port. The CUDA venv
(`C:\Users\kinet\xiangqi-venv\Scripts\python.exe`) also works and is faster for
the MCTS agent, but is not required.

Tests: `C:/Python314/python.exe -m pytest tests/test_webapp tests/test_dashboard -q`
(43 tests, ~20 s, no engine or checkpoints needed).

## The two files

**`webapp/server.py`** — stdlib HTTP server.

| route | what it does |
|---|---|
| `GET /` | the page |
| `GET /api/agents` | roster + character metadata + opening position |
| `GET /api/play/stream` | **SSE, one frame per ply as it is played** |
| `POST /api/play` | the same game, computed whole. Fallback only |
| `POST /api/move` | human-vs-AI, one move at a time. Replies carry `legal` |
| `POST /api/compare` | several agents' answers to ONE position |
| `GET /assets/…` | the piece sprites |

Key pieces: `PieceTracker` (stable id per piece so the browser can animate),
`_status()` (check / checkmate / stalemate — **stalemate is a loss in Xiangqi**),
`_frame_for()` (one playback frame), `compare_position()`,
`_legal_for_human()` (every legal move the human may play now — the browser
draws the move hints from it, so picking a piece up costs no round trip).

**`webapp/index.html`** — everything else. Sections are signposted with comment
banners; search for `───────` to jump between them.

## Things that will bite you

- **One `/api/move` request carries TWO plies** — the human's and the AI's
  reply. Rendering only when it resolves made the board sit still, say
  "thinking", then move both pieces at once, which reads as the AI moving
  first. The human's ply is now played from a frame the browser builds itself
  (`provisionalFrame()`), the server's own frame replaces it when the reply
  lands, and a refusal rolls both the frame and the move-list row back.
- **An old server process still holding the port looks like a front-end bug.**
  `index.html` is re-read from disk per request, so the page updates while the
  Python in memory does not; the symptom was no move hints and every move
  refused. The client now only enforces the hint list when it actually has
  one, and says so in the status line when a session starts without it.
- **The media queries sit ABOVE the base `.boardcol` rule in the sheet**, so a
  `--boardw` override inside one needs `.wrap .boardcol` to win on
  specificity. Without it the board collapsed to a few pixels below 1060px.
- **A canvas is a replaced element.** `position:absolute; inset:0` does *not*
  size it — with `width:auto` it follows its width *attribute*, so a resize
  handler that writes that attribute drives an infinite growth loop. Give every
  canvas an explicit `width`/`height` in CSS.
- **The board is sized by JavaScript** (`sizeBoard()`), not by CSS alone. A
  constant cannot predict how tall the status line and the curve panel are once
  the font has loaded and the legend has wrapped — that was wrong three times
  before it was measured instead. The CSS value is only a first-paint fallback.
- **The playing field must be exactly 8:9** or the SVG scales non-uniformly and
  horizontal and vertical board lines come out different thicknesses.
- **Pikafish keeps a transposition table between calls**, so the same position
  searched twice can score a few centipawns apart. Score each distinct move once
  per request.
- Press Start 2P is an 8px-grid font: use it **only** at 8px and 16px.
- Noto Serif SC is subsetted to the eight characters the page renders
  (將帥棋楚河漢界象). Add a character to the page → add it to the `text=`
  parameter in `<head>`, or it falls back to a system CJK face.

## Status — 17 Nov 2026

Pushed through `9af8498`.

**Committed, not yet pushed (2):**
- `20ca603` streaming + roster + move list
- `c3b9076` compare mode + landing token

**Uncommitted, all working and verified in the browser:**
- `scripts/make_piece_sprites.py` + `webapp/assets/` — the 14 piece sprites,
  generated and served as one SVG of `<symbol>`s. **Not written by Claude.**
- `tests/test_webapp/` — 28 tests for the server's game logic
- `webapp/index.html`, `webapp/server.py` — the earlier layout overhaul
  (vertical eval strip, rail that scrolls internally, no page scroll during
  play) plus a routing fix: `/` with a query string used to 404

**Also uncommitted, from the 17 Nov front-end pass** (all measured in the
browser at 1920×1080; 43 tests still pass):
- **Three columns.** `.top` is `320px | 1fr | 362px`: matchup + move list on
  the left, board in the middle, controls + advantage curve on the right. The
  curve moved out from under the board — it was costing ~150px of board height
  while the page had ~400px of empty gutter either side. Board 460 → 815px,
  still no page scroll. Below 1360px it drops to two columns and scrolls;
  below 1060px, one.
- **Move hints.** Click a piece in Play vs AI → a dot on every legal
  destination, a gold ring where that is a capture. Fed by `legal` from the
  server; the client refuses an off-dot move itself.
- **Turn order.** See the first bullet under "Things that will bite you".
- **Feel.** The picked-up piece lifts with a halo, dots arrive in a ripple and
  grow under the cursor, `navigator.vibrate` on pick-up / move / capture /
  refusal (gated on `userActivation`, tied to the Sound toggle), a two-note
  cue when the board comes back to you, and the AI's card beats THINKING…
  while it searches.
- **UX pass.** The loader now hands over to **Play vs AI**, not the AI-vs-AI
  demo. A click on one of your own pieces starts the game AND picks that piece
  up (`beginHumanGame(pick)`), because that is what people reach for; the
  Start button stays for anyone who looks for it. Choosing Black **flips the
  board** so your side is nearest you — one `flipped` flag behind `vcol()` /
  `vrow()`, which every coordinate goes through (`xpct`/`ypct`/`pxOf`/
  `clickToCell`/`buildCoords`), plus the advantage strip. The server still
  speaks in absolute rows, so notation and the API are untouched.
- **Choosing an opponent is a roster, not a dropdown.** `renderOppGrid()`
  draws every agent as a card (sigil, persona, agent name · Elo) with its
  one-line `why` under the grid on hover. The `<select id="oppSel">` is still
  the source of truth every handler reads; it is just visually hidden. Three
  agents share one paradigm, so the card names the agent too.
- **Every agent is a person, not just a paradigm** (`name` in `_CHARACTERS`):
  The Nephew, The Courier, The Shopkeeper, The Retiree, The Copyist, The Seer,
  The Shadow, The Statue. The name leads on the roster card, the versus card,
  the compare rows and the status line ("The Retiree is thinking…"); `persona`
  sits under it, and the AGENT name is still
  printed on every card because that is what the thesis measured. The three
  Minimax depths finally read as three different opponents: search depth as
  how much time a life allows for thinking — a courier has seconds, a
  shopkeeper a minute, a retiree the whole afternoon. No numbers in the names,
  deliberately. An earlier draft used Chinese names (小雀, 卧龙); dropped,
  because a name a player cannot pronounce is not a name they will ever use.
  The culture lives in the portraits instead: `webapp/assets/portraits/` holds
  one 128×128 PNG per character (present-day park and pavement xiangqi, not the
  imperial court). **Three of eight are drawn** — nephew, courier, shopkeeper.
  The card builds the path from the name (`The Shopkeeper` →
  `shopkeeper.png`) and the `<img>` falls back to the 8×8 sigil on error, so
  dropping a PNG into that folder is the whole job of adding one; there is no
  list to keep in sync. `PROMPTS.md` in that folder holds the concept, the
  prompt for each of the eight, what drifted in the first three, and the
  Pillow one-liner that turns a 1250px generation into the 10 KB file.
- **The roster is a wall of faces** (4 across, 2 rows). The portraits were
  drawn with real detail — a delivery jacket, a cold thermos — and at 42px in
  a two-column list none of it could be seen, while persona + agent + Elo
  crammed beside each face turned every card into a paragraph. Now the tile is
  the portrait (63px) with the name under it, and persona / agent / Elo live
  in the one line below the grid, for whichever one you point at. The grid got
  SHORTER doing this (322 → 188px), which went back to the advantage curve.
  No hover pop-up: picking an opponent is one click, and the matchup card is
  where the art is actually looked at.
- **The matchup card keeps its two equal tiles; the picture is what grew.**
  Both sides of a board are the same kind of thing, so both get the same tile:
  picture (46 → 95px), side, name, the nickname the park would use on a gold
  plate (`nick`: Flip-Flops, Quick Hand, Second Thoughts, Cold Tea, The
  Notebook, Crouching Dragon, The Shadow, The Statue), persona · agent, Elo.
  `blurb` is the character's STORY — two sentences of who that person is, and
  the same brief the portrait was drawn from. It goes UNDER both tiles, not
  inside one (a 128px tile has room for about three words), and it is also the
  first thing in the line under the roster, above the paradigm and the
  technical note. Four fields, four jobs: `name` who they are, `nick` what the
  park calls them, `blurb` their story, `persona` which paradigm they belong
  to — only the last one is thesis vocabulary, and it now sits last.
- **`persona` is the paradigm now, not an archetype.** It used to read "The
  Rookie" / "The Calculator" / "The Grandmaster", which collided with the
  character name: two "The X" labels on one card, one a person and one an
  abstraction, and no way to tell which was the name. It now reads **Random
  play · Classical search · Imitation learning · Self-play + search · Engine
  distillation · Outside engine**, set in the pixel font as a category — which
  is also what the thesis actually compares, so the matchup card says the
  paradigm out loud during a defence. `SIGILS` is keyed on persona, so its
  keys moved with it. In Watch mode the
  sentence follows whichever tile you point at (Red by default); in Play mode
  it is always your opponent's. The card still folds to a 34px line once the
  game starts (`#app.inplay`). Two agents were renamed so name and nick would
  not collide: Distill is **The Understudy** “The Shadow”, Pikafish MAX is
  **The Old Man** “The Statue” (files `understudy.png`, `oldman.png`).
- **The setup is frozen while a game runs** (`lockSetup()`). Changing side
  mid-game used to flip the board and re-letter the cards while the session
  carried on from the old position — the board said one thing and the server
  believed another. Side and opponent are disabled for the duration, START
  GAME becomes ↻ NEW GAME, and a finished game drops the session so the next
  click can start a fresh one.
- **A live game is now something you can only leave on purpose.** Reviewing an
  earlier ply and then grabbing a piece used to build the move from the
  position ON SCREEN rather than the one the server holds — the board clicks
  back to the live position instead. Escape, `1` and the Watch button ask once
  (`okToLeave()`, 4-second window) before abandoning a running game, a click
  while the AI searches says so rather than doing nothing, the result banner
  reads YOU WIN / YOU LOSE in Play mode, and the advantage strip's tooltip
  follows the board when it is flipped.
- **Take back and Resign** (`#humanLiveRow`, shown only while the server holds
  a session; `U` takes back). Undo is a server action — `action: "undo"` on
  `/api/move` rebuilds the board by replaying the session's move list from the
  opening and returns the whole frame list, which the browser swaps in. Replay
  matters: `PieceTracker` assigns ids deterministically from the starting
  board, so the ids the renderer is already diffing against survive. It drops
  both plies (yours and the reply) and refuses when you have not moved yet.
  Resign asks twice (same 4-second arming as `okToLeave()`), drops the session
  server-side and shows YOU LOSE · "you resigned".
- **Compare refuses to run while your opponent is searching** — two heavy
  searches on one CPU and both crawl, which at a defence reads as a hang.
- `drawCurve()` now clamps its index to the frame list. A refit firing with a
  stale index (a game replaced, a move taken back) threw out of a
  ResizeObserver, where nothing catches it.
- **The mode bar reads as one switch**, Play vs AI first (it is the default),
  with a hover state on the half that is not selected.
- **Polish.** Curve capped at 330px and anchored to the foot of the rail;
  matchup card folds to one line per side while a game is on (`#app.inplay`);
  ICCS coordinates a–i / 0–9 around the board; sticky RED/BLACK header and a
  stripe per move pair in the move list; compare is now a 760px overlay with a
  scrim, a close button and Escape, not a 44%-capped panel in the rail.

## What is open

- **Audio is synthesised, not sampled.** Oscillators cannot sound like wood.
  Swapping in an audio sprite (Howler + a file from Kenney/freesound CC0) is a
  drop-in: replace `blip`/`sweep`/`noise`, every cue function above them stays.
- **No background music.** Hook would go on the existing master gain.
- **PixiJS for the board** was considered and rejected: a full rewrite of the
  render layer for no visible gain at 32 sprites. Revisit only if the board ever
  needs hundreds of particles.
- **Haptics are untested on a real phone.** The calls are there and guarded,
  but nobody has felt them.
- Mobile is still barely tested. Below 1060px the layout stacks and the page
  scrolls normally; the board was measured at 368px wide in a 420px viewport,
  but no one has actually played a game that way.
- **The advantage curve is capped at 330px** and the rail's spare height sits
  between the controls and it. If that gap starts to look like dead space,
  the compare overlay's trigger or a per-agent stat block could fill it.

## Layout: the board no longer floats in a moat

The board is sized from the HEIGHT it can have, so on a wide screen the middle
grid track was ~360px wider than the board sitting in it — empty paper on both
sides. `sizeBoard()` now writes `--boardtrack` (board width + the 56px of
coordinate gutters) onto `.top`, and the two side columns are
`minmax(320px,470px)` / `minmax(362px,512px)`, so the slack buys bigger
portraits and a wider move list instead. Measured at 1900x1000: board 743 in a
799 column, roster faces 100px, matchup portraits 136px, no overflow anywhere.

Also fixed: `.row{display:flex}` outranked the UA's `[hidden]` rule, so Take
back / Resign were on screen before the game started; and a character's name
could break mid-word ("The Shopkeepe / r") because `.fighter .persona` carried
`overflow-wrap:anywhere`.

All eight portraits are drawn now (nephew, courier, shopkeeper, retiree,
copyist, seer, understudy, oldman) — 128x128, BOX downscale + 96 colours,
~9-12 KB each. No card falls back to a sigil any more; the fallback stays in
`faceHtml` for a file that goes missing.
