# webapp — state of the demo

Handoff notes for the interactive demo (`webapp/`). Written so a new session can
pick the work up without re-reading the whole repository. Everything here was
true on **18 Nov 2026**, at commit `73a099b`; check `git log` and `git status`
before trusting the status section.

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
(46 tests, ~25 s, no engine or checkpoints needed).

---

## Where it stands (18 Nov 2026)

Nothing is in flight: the working tree is clean at `73a099b` and every test
passes. The demo is feature-complete for the defence as far as anyone has
asked. The sections below are in the order the work happened; the newest ones
are at the END of this file, and these are the ones a new session is most
likely to need:

* **Move grading and the post-game review** — every ply gets a verdict
  (BRILLIANT / BEST / GOOD / INACCURACY / MISTAKE / BLUNDER) as a badge on the
  landing square, a mark in the move list and a sentence under the board. At
  game over Pikafish reads the whole game back at depth 10 and the verdicts
  are re-argued against the move it would have played.
* **The landing screen** — a real recorded game replaying behind the title,
  and a scrolling pavement full of players along the foot.
* **The cast** — nine pixel portraits (eight opponents and the player), each
  with a name, a nickname and a two-sentence story. Adding one is dropping a
  PNG into `webapp/assets/portraits/`; the prompts that drew them are in
  `PROMPTS.md` beside them.
* **"Vary play"** — a toggle that lets the agents break ties by chance, so a
  rematch is a different game. Off by default.

Known gaps, none of them asked for yet:

* `webapp/assets/landing/park-far.png` (the far parallax layer) was never
  drawn; the band works without it. The prompt is in
  `assets/landing/PROMPTS.md`.
* The four source images behind `park.png` are NOT in the repository — only
  `park_cropped.png`, which is what the current strip was built from. A finer
  rebuild would need them again.
* The review needs Pikafish. Without it the app says so and leaves the
  first-pass verdicts (from the advantage curve) alone.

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
| `POST /api/review` | a finished game, judged move by move by Pikafish |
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

## The matchup card: strength you can see

`ELO ~1690` is a number chess players read and nobody else does. Every tile
now carries a five-block meter (lit blocks in the side's own colour), a tier
word — LEARNING / STEADY / SHARP / STRONG / MASTER — and the figure
underneath for whoever wants it. `strengthHtml()` parses the first number out
of the Elo string, so "~1500-1570" and "2000+" both land in a tier.

In play the card folds, but it no longer folds to a stamp: the portrait is
72px (was 34), the nickname survives, and the paradigm line does not — mid
game you want to know WHO you are playing, and "Classical search" is already
on the setup card and in the roster.

The model's own name — "Minimax d2", "MCTS v2", "Random" — is gone from every
card a player looks at. It is a label for the thesis, so it stays in Compare
mode and in the write-up; the matchup card and the roster say who the
character is and how strong they are instead. The Watch-mode picker was still
leading with the paradigm as if it were a name: it now carries the portrait,
the name, the nickname, the story and the same strength meter.

The paradigm line ("Self-play + search") is gone from the matchup card and
the roster line as well — Compare mode is the only place it is still printed,
which is the only place it is the point. The advantage curve is now
`position:sticky; bottom:0` inside the rail: it used to scroll away with the
controls, which is backwards — the controls are read once, the curve is read
after every move.

## "Vary play" — why two runs used to be the same game

Every agent here is a function of the position: same position in, same move
out. Minimax keeps the first of equally-scored moves, the networks take the
argmax of their policy, MCTS the argmax of its visit counts. So the same
pairing replays the same game. That is correct — it is what makes the Elo
table reproducible — but in a live demo it reads as a recording.

The toggle in the control column passes `vary=1` (`/api/play/stream`) or
`"vary": true` (`/api/move` start) and `make_agent(..., varied=True)` then
lets each agent use the choice it already has: `deterministic=False` on the
neural and MCTS agents (sample from the policy / the visit counts), and a new
optional `rng=` on `MinimaxAgent`, which tosses a coin between moves its
search scored *exactly* equal. Strength is unchanged — the alternatives
scored the same — only the tie-break moves.

`MinimaxAgent` without an rng is byte-for-byte what it was: evaluation never
passes one, so no measured number changes. With one, the root window opens by
1e-6 so a move that merely failed low cannot be mistaken for a tie (fail-soft
would otherwise hand back a bound). Cost at depth 3: ~14%.

Off by default. A demo should repeat unless you ask it not to.

The control column folds once a game is on: the side select, the opponent
roster, the story line and the vary toggle all go, because `lockSetup()`
already made them unusable — nobody swaps opponent mid-game. That, not the
sticky rule, is what keeps the advantage curve on screen: the rail stops
scrolling entirely (measured 173px of scroll before, 0 in play at 1600x900),
so the curve no longer has to cover the controls to stay visible.

The keyboard hints are down to the keys that have no button on screen:
"← → to step". Take back, Resign, Compare and leaving all have buttons, so
advertising U / C / Esc was asking a Xiangqi player to learn a shortcut for
something they can already click. The keys still work.

And the other half: `#app:not(.inplay) .rail .graphpanel{display:none}`. Before
a game the curve panel was a box saying "the advantage curve draws here" —
a third of the column spent on a promise. Now the two swap: picker while you
choose, curve while you play, and New game swaps them back. Verified: curve
hidden / picker shown before, reversed in play, reversed again after New game,
and the canvas still draws (it is only shown at the moment the game starts).

Sound effects, retro motion and CRT scanlines are no longer switches. Stepped
motion and sound ARE the look, so they are simply on; scanlines are gone
altogether (the `body.crt` rule too) because they read as an effect on a
laptop and as noise on a projector. `snd()` is now `volume()>0`, so the slider
at zero is how you mute, and `moveEase()` is a constant. The folded block is
just "Volume" now — the one setting a real room needs changed.

Both remaining hint lines under the Play controls are gone: the arrow-key line
and "…or just click one of your pieces on the board." The board already says
it — the status line under it tells you whose turn it is and what to do — and
`lockSetup()` no longer has a hint to hide.

## Redundancy pass, and a legibility fix

Removed, each because the screen already said it: the story under the matchup
(`#vsBlurb` — the same two sentences as under the roster, both visible at
once), the Elo under the roster (it is on the tile's meter), `#setupLock`
(it explained controls that now fold away), the curve legend's title and
colour swatches (only `eval: …` survives), `#pickHint`, the Watch-mode
`Red plays` / `Black plays` dropdowns (now sr-only — the tiles open the
picker, and three ways to choose one thing is two too many), the live move
count in the status line (it is above the board and in the list), and
"Space to pause" (Pause is a button).

Kept on purpose: the eval strip beside the board. Its value matches the last
point of the curve, but it is live and attached to the board, which the curve
is not.

Legibility: `.oppcard .nm` was 10px with **-0.2px** tracking — in a pixel face
that closes the gap in a C and it reads as a D, which is exactly what
happened ("Copyist" read as "Dopyist"). Now 13px, +0.3px, wrapping instead of
an ellipsis so "Understudy" is not clipped. Nicknames went 11/12px to 13px.
No negative letter-spacing is left anywhere in the file.

The volume slider is gone too — a laptop has a volume key. `volume()` is a
constant 0.7, `snd()` is `true`, and the sound localStorage key went with it.
`fighterHtml()` now points the player's own tile at `assets/portraits/you.png`
with the red silhouette as the fallback, so the player's portrait is added the
same way the eight were: drop the file in. The prompt for it (a lion dance
head worn like a hood, face visible underneath) is section 9 of PROMPTS.md.

`you.png` is drawn — the player's tile is a portrait now, not a silhouette.
All nine portraits are in the folder.

## The landing screen plays a real game

The spinning octagon is gone. A pixel UI cannot do a smooth 3D rotation
without looking cheap, and the token said "pixel art" and nothing else.

Behind the title there is now a 9x10 board replaying a real recorded game —
Minimax d1 against itself, 44 plies — one move a second, looping, drawn on a
canvas at 20% opacity. The move list is baked into `HERO_MOVES` as four
digits per move (fr fc tr tc), so there is no fetch, no wait and no network:
it is playing before the page has finished settling, and it is still a game
that was actually played rather than an animation. Pieces are drawn as discs
without their characters — at that opacity a glyph is mud, the shapes are
not. The last square played is ringed in gold.

`heroStart()` / `heroStop()` run it only while the landing is up (and the
back button restarts it), and `prefers-reduced-motion` gets the board as a
still.

The landing's empty sides carry the cast now: two 124px rails, 40px in from
each edge, holding the nine portraits twice over and drifting in opposite
directions (48s, `steps(96)`, so the motion is stepped like everything else),
masked to fade out top and bottom. 326px of clear space either side of the
text at 1600px, and the rails are hidden below 1240px.

A carousel was the obvious alternative and the wrong one: a slide show on a
screen with one button asks the reader to WAIT, and interrupts the sentence
they are reading to do it. A drift has nothing to miss.

Watch out for `#landing > :not(#heroBoard){position:relative}` — it unpositions
anything absolute added to the landing. The rails are excluded by name.

A scrolling band is wired at the foot of the landing (`#parkBand`): two layers
of one long picture, `background-repeat:repeat-x`, panning 1024px per cycle at
70s (near) and 150s (far) for parallax. It stays `hidden` until
`assets/landing/park.png` loads, so nothing breaks while the art does not
exist. Prompts for both files are in `assets/landing/PROMPTS.md`, including the
mirror-join trick that makes any generated picture tile seamlessly.

The band's near layer is the ecosystem, not an empty pavement: a delivery
rider, office workers with lanyards, men in singlets with onlookers, kids on a
bench, somebody playing online on a laptop — and one empty table with two
stools, which is the seat the player is about to take. The roster is cast from
that crowd, so the band and the portraits say the same thing at two scales.
Two generated halves, stitched and mirrored into a 2048px strip; the prompts
and the stitching script are in assets/landing/PROMPTS.md.

`park.png` is in: the two generated halves, downscaled to 1024 wide each and
laid out A B mirror(B) mirror(A) — 4096x339, 307 KB, 64 colours — so the loop
is seamless by construction. The pan distance cannot be a constant, because
the strip is drawn at the band's height and its width follows from that: JS
measures it and writes `--panw`, which the keyframe uses.

The cast rails came out when the band went in. Three moving things — the
board, nine drifting faces and a scrolling park — stopped the screen being one
picture. It is now sky (a real game, faint) over ground (the park, scrolling).

Twice now, `#landing > :not(...)` has flattened something absolutely
positioned into the centre column (the rails, then the band: width 0 at
x=800). The rule now names the four text elements it lifts instead.

The strip is A then B, once each, cut hard — no mirror, no cross-fade.
Mirroring made the loop seamless but replayed each scene backwards a second
after it left (the laptop player came straight back), and a cross-fade over
anything but plain wall leaves two half-transparent people standing inside
each other. 2048x379, 171 KB. The join is still visible where A's low brick
wall meets B's block parapet: that difference is in the art, and neither
scaling nor shifting fixes it, so PROMPTS.md now carries a redraw of half B
with A's wall and 120px of empty margin at both edges.

Half B was redrawn with A's wall and empty margins, and the strip is now
genuinely continuous: measured at the columns either side of both joins, the
brick wall's top row is 249-250px in all four places — a 1px difference, which
is nothing. 2048x379, 157 KB, no mirror, no cross-fade, no ghosts.

The game-over headline is white on both outcomes. The banner's background is
the WINNER's colour, so slate-on-blue ("YOU LOSE" over the winner's blue) was
nearly unreadable, and green-on-red was no better.

The landing strip is still shorter than a wide screen: 2048x379 is 5.4:1, so
at a 306px band it is drawn 1654px wide and a 1920px screen shows the repeat
within one screenful. One more half takes it to 2480px drawn, two to 3307.
Prompts for halves C and D are in assets/landing/PROMPTS.md.

Halves C and D are in: the strip is four pictures, 4096x379 (10.8:1), 327 KB,
hard cuts, no mirror. At a 306px band it draws 4098px wide, so on a 1920px
screen the repeat is now off-screen entirely — which was the real complaint,
not smoothness. The four pictures put the wall top on rows 249/248/253/252;
the stitcher nudges each one onto the same row and fills the few pixels it
exposes by repeating the edge row. The pan is 190s, double the duration for
double the width, so the apparent speed is unchanged.

park.png is now built from `park_cropped.png` — the strip with the park half
cut off and the three pavement scenes kept, 3074x378 (8.1:1). It still draws
2765px wide at a 1920 screen, so the repeat stays off-screen. Flattened onto
the lavender background (the source is RGBA), quantised to 64 colours: 736 KB
to 243 KB. The pan is 145s, scaled from 190s for the shorter strip so the
apparent speed does not change. Keep `park_cropped.png` — it is the editable
source; park.png is the downscaled, quantised copy the page loads.

## Move grading, chess.com style

Every ply now carries a verdict: BRILLIANT / BEST / GOOD / INACCURACY /
MISTAKE / BLUNDER, as a coloured badge on the square the piece landed on
(top-right, tucked inside on the far file), the same mark in the move list,
and a sentence under the board saying what it cost.

It is graded the way chess.com grades now — not by centipawns lost but by
WINNING CHANCE lost, which is the honest measure: 100 centipawns given away
in a level game can lose it, and the same 100 given away while two pieces up
costs nothing. `winChance(cp) = 1/(1+10^(-cp/400))`, and the bands are
chess.com's expected-points ones: 0 BEST, .02 EXCELLENT (folded into GOOD
here), .05 GOOD, .10 INACCURACY, .20 MISTAKE, above that BLUNDER.

BRILLIANT needs the next ply to exist, because a sacrifice is only proved by
the capture that answers it: material lost over the pair of plies >= 2 points
while the winning chance holds. That is why `moveListAdd()` re-grades ply k-1
as well as k.

Nothing extra is searched: it all comes from the engine score each frame
already carries and the pieces on the board, with this project's own piece
values. Provisional frames are never graded — they carry the PREVIOUS
position's score, so every human move would come back "BEST" the instant it
was played.

## The post-game review: verdicts the engine can argue

The quick grading stays as a first pass, but when a game ends the app now
sends the move list to `POST /api/review` and Pikafish reads the whole game
back at depth 10 — about 0.07s a ply, so a 140-ply game takes ten seconds.

Two things change once it lands:

1. **The grade is measured against the best move, not against the last
   position.** `ElephantEyeEngine.analyse()` (new) returns score AND best move
   from one search, so the review costs one search per position. The score of
   a position is what it is worth to the side to move, so the move's loss is
   simply `cp_before + cp_after` — what the engine's own line was worth minus
   what the move actually got. A move can hold the score steady and still have
   thrown a win away; this catches that and the curve-based pass cannot.

2. **The reasons are positional.** Material never appears, because material is
   the consequence and the question was why. The server returns, per ply: can
   the piece that moved be taken with nothing covering the square (engine's
   reply lands there and no recapture exists), does it give check, how many
   replies the other side has before and after, how many squares their General
   has left, how many moves the mover has left, and what the engine would have
   played. The sentence under the board is built from those.

At game over both sides also get a tally — how many BEST, GOOD, INACCURACY,
MISTAKE, BLUNDER each played — under the move list. That is the per-player
verdict on the whole game, from the strongest evaluator on the machine.

Without Pikafish the review says so and leaves the first-pass verdicts alone.

Two things the first cut got wrong, both of which flattered a random agent:
BRILLIANT now also requires the engine to agree the move was its own choice
and the position to still be live, and NOTHING is graded once the game is
decided (win chance outside 5-95%). In a lost position every move loses
nothing, so Random was collecting columns of BEST for shuffling about.
