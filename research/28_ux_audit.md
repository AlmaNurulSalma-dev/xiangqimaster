# XiangqiMaster web demo: UX audit

**Date:** 17 December 2026 · **Scope:** `webapp/index.html` and `webapp/server.py`, as running at
<http://localhost:8502> · **Report only:** nothing was changed.

## How this was audited

I walked through every screen in the built-in browser:
- the landing screen, the loading screen and the opponent roster;
- a game against the Nephew, the move verdicts and the "who is ahead" bar;
- the Compare dialog and AI vs AI mode.

I did this at three widths: about 800 px (a laptop browser window), 1440 px (full screen) and
375 px (a phone). Then I read the code behind each thing I saw, so that every finding below
names the line responsible.

**Not checked in this pass:**
- the game-over screen and the post-game review (I did not finish a game; both were seen
  working in the 14 December screenshots);
- sound, by ear;
- a screen reader;
- touch on a real phone;
- two people using the demo at once.

Each finding gives what I saw, why it matters and what to change. Severity:
- **High** means a visitor is likely to misunderstand the result or the screen;
- **Medium** means friction or a missing feature most visitors will notice;
- **Low** means polish.

---

## The short version

| # | Finding | Severity | Effort |
|---|---|---|---|
| 1 | The move badges (`!!`, `!`, `?!`, `??`) are chess notation with no legend, and cannot be hovered | High | Small |
| 2 | One position is called a "slight advantage" in the header and "winning" in the note below the board | High | Small |
| 3 | The loading screen is a fixed eight-second timer that claims to load the networks and Pikafish; it loads nothing | High | Small |
| 4 | Your own tile ("You") looks clickable but does nothing; you cannot set a name or a picture | Medium | Medium |
| 5 | At narrower widths the page jumps away from the board after every move | Medium | Small |
| 6 | Switching between "You vs AI" and "AI vs AI" throws away a game in progress without asking | Medium | Small |
| 7 | Compare always uses the same four agents, and none of the five search-experiment bots | Medium | Medium |
| 8 | Sound cannot be turned off | Medium | Small |
| 9 | There is no help screen: nothing explains the bar, the badges or the strength labels in one place | Medium | Medium |
| 10 | Move notation differs between screens, and `+` means "good" here but "check" to anyone who knows chess | Medium | Small |
| 11 | Pieces are shown only as Chinese characters, with no English name on hover | Low | Small |
| 12 | Short roster names break mid-word in the side rail ("Schola / r", "Underst / udy") | Low | Small |
| 13 | Compare uses research words ("network agreed (87%)", "Red +1.1") without saying what they mean | Low | Small |
| 14 | One thing has five names: agent, model, bot, player, opponent | Low | Small |
| 15 | The landing footer is small and low contrast | Low | Small |

The first three are the ones I would fix before showing the demo to anyone again. Number 1 is
the one Prof. Wu ran into; numbers 2 and 3 matter for the same reason this thesis exists, which
is honest measurement: the demo should not say two different things about one position, and it
should not claim to load something it does not load.

---

## 1. The move badges need a legend (High)

**What I saw.** After every move a small round badge appears at the top-right corner of the
piece that moved. It is one of six marks:

| Mark | Colour | Means |
|---|---|---|
| `!!` | teal | brilliant |
| `!` | green | best |
| `✓` | olive | good |
| `?!` | amber | inaccuracy |
| `?` | orange | mistake |
| `??` | red | blunder |

These are the standard chess annotation marks (`GRADES`, `index.html:1997`). Nothing on the
screen explains them:
- there is no key;
- the badge has `pointer-events:none` (`index.html:383`), so hovering or clicking it shows
  nothing;
- the word ("BLUNDER") appears only in the note under the board, which is a long way from the
  piece and easy to miss.

**Why it matters.** Anyone who does not play chess, Prof. Wu included, sees a coloured dot with
punctuation in it and has to guess. Two of the marks actively mislead a non-chess reader:
- a green `!` reads as a warning, when it means the best move;
- `?!` reads as a typo.

**What to change.** In order of value:
1. **A one-line key under the board**, always visible during a game, showing the six marks with
   their words: `!! brilliant · ! best · ✓ good · ?! inaccuracy · ? mistake · ?? blunder`. This
   alone would have answered Prof. Wu.
2. **Make the badge hoverable and tappable.** Remove `pointer-events:none` and give it a tooltip
   with the word and the note's sentence ("Blunder: this hands Red about 3.4 pawns").
3. **Spell the word inside the badge the first time each mark appears in a game** ("?? BLUNDER"),
   then shrink to the mark alone. People learn the code by seeing it once with its meaning.
4. **Link the badge to the note.** Highlight the note when the badge appears, or draw the
   note's coloured label in the same shape as the badge, so the eye connects the two.

## 2. "Slight advantage" and "winning" for the same position (High)

**What I saw.** After the Nephew's first move, the board header said **"Red: slight advantage"**
while the note directly under the board said **"BLUNDER: This hands Red about 3.4 pawns. Red is
winning now."**

**Why.** Two different scales read the same score:
- the header label comes from `dashboard/components/advantage.py:18-20`, where anything under
  800 centipawns is a "slight" advantage;
- the note comes from `gradeWhy` (`index.html:~2102`), which converts the score to a win chance
  and calls anything above 75% "winning".

At +340 centipawns the first says slight and the second says winning.

**Why it matters.** A visitor reads two verdicts on one position and cannot tell which to
believe. The thesis argues for reporting a number in one consistent way; the demo should too.

**What to change.** Use one scale for both, with one set of words, for example:

| Win chance | Words |
|---|---|
| 45 to 55% | level |
| 55 to 75% | a little better |
| 75 to 95% | winning |
| above 95% | decisive |

Derive both the header and the note from it. The simplest fix is to compute the header label in
the page from `winChance`, as the note already does, rather than taking the server's label.

## 3. The loading screen pretends to load (High)

**What I saw.** After "Game on", a loading screen runs for about eight seconds while messages
cycle: "Loading the neural nets...", "Warming up Pikafish...", "Reticulating splines...". The bar
is a timer (`runLoading`, `index.html:3205`): it fills at random steps every 260 ms, and nothing
is loaded. The real loading happens later, invisibly, on the first move: the first Compare took
40 seconds because the networks were read from disk then.

**Why it matters.** There are two problems:
- **The wait is in the wrong place.** The visitor waits once for nothing, then waits again,
  without explanation, on the first real move.
- **The messages are claims that are not true.** In a thesis about honest measurement, that is
  the wrong thing for an examiner to find in the code.

**What to change.** Either:
- **make it real:** have the loading screen call the server to load the networks and start
  Pikafish, and let the bar follow that; or
- **make it short:** cut it to one or two seconds, keep the street and the dragon, and drop the
  messages that name things.

Either way, let a click or a key skip it.

## 4. You cannot be you (Medium)

**What I saw.** The red "You" tile in the matchup card has `role="button"` and a pointer cursor,
but clicking it does nothing (`pickFor`, `index.html:2737`: `if(humanSide===side) return;`).

You cannot:
- set your name;
- pick a picture;
- change your side from the tile (it is a separate dropdown in the right rail).

Nothing is remembered between visits: the page stores nothing in `localStorage`.

**Why it matters.** It looks like a control and is not one, which teaches the visitor that tiles
do not respond. A visitor who wants to play under their own name cannot.

**What to change.**
- **Clicking "You" opens a small dialog:** a name field, a choice of four or five pictures (the
  lion-dance head plus a few more drawn in the same style), and Red or Black.
- **Remember the choice** in `localStorage`, and use the name in the status line ("Alma's
  move.") and on the game-over card.
- **If this is not wanted for the defence,** at least remove the button role and the pointer
  from the tile, so it stops looking clickable.

## 5. The page jumps away from the board after a move (Medium)

**What I saw.** At about 800 px wide, where the move list sits below the board, playing a move
scrolled the whole page down to the move list. The board went out of view, and I had to scroll
back up to see the reply.

**Why.** `scrollIntoView` on the current move (`index.html:2236`) scrolls every scrollable
ancestor, the page included, not just the move list.

**What to change.** Scroll the list's own box instead: set `moveList.scrollTop` so the current
row is visible, which leaves the page where it is.

## 6. Changing mode throws away a game (Medium)

**What I saw.** In the middle of a game against the Nephew, I clicked "AI vs AI". The game was
gone without a question, and switching back started fresh.

**What to change.**
- If a game is in progress, ask first: "Leave this game? It will be lost." with Stay and Leave.
- Better still, keep each mode's game, so switching back resumes it.

## 7. Compare does not show the experiments (Medium)

**What I saw.** Compare always asks the same four agents (`COMPARE_PICKS`, `index.html:2245`):
the Shopkeeper, the Copyist, the Seer and the Understudy. The visitor cannot choose who to
compare, and none of the five search-experiment bots can be added.

**Why it matters.** Compare is the screen closest to the mechanism result. Its "network wanted
X, search overruled it" line is exactly the pass@k finding. But it shows that for the Seer,
whose network is not the one the experiments used, and it cannot show the Scholar beside its
own network without search.

**What to change.**
- **Make the agents in Compare selectable** (checkboxes, with a sensible default).
- **Add a "Search experiment" preset:** the Scholar, the Stubborn One, the Dreamer, the Gambler
  and the Wanderer on the same position.
- **For the Scholar,** show the network's own top three moves with their probabilities and
  Pikafish's score, and mark which one search picked. That turns the paper's main idea into one
  picture.

This depends on the deferred decision about which imitation network the Copyist runs
(`status.md`).

## 8. Sound cannot be turned off (Medium)

**What I saw.** Every move, click and capture plays a sound at a fixed volume
(`volume=()=>0.7`, `index.html:1478`). The code comment says "Volume stays", but no volume or
mute control exists on the page.

**Why it matters.** In a supervisor meeting or a defence room on a projector, the beeps are hard
to stop without muting the whole laptop.

**What to change.** A mute button in the header, with `M` as a shortcut, remembered between
visits.

## 9. There is no help (Medium)

**What I saw.** Some things already explain themselves well:
- picking up a piece paints dots on every square it can reach;
- the move notes are in plain language;
- the bar has a hover title.

But four things are never explained in one place:
- what the strength words mean (LEARNING, STEADY, SHARP, STRONG, MASTER), and the five pips;
- what "~1829" and "2485+" mean;
- what the badges mean (see 1);
- what "Vary play" changes.

**What to change.** A `?` button in the header opening one screen with four short parts:
1. how to play (click a piece, click a dot);
2. the bar and the badges;
3. the strength labels and the Elo, including the `~` and `+` marks;
4. what the five search-experiment bots show.

Keep it to what fits on one screen.

## 10. Notation (Medium)

**What I saw.**
- The move list writes moves as `H2-E2`, while the review writes `h2-e2`.
- Neither is Chinese notation (炮二平五), which a Xiangqi player would expect, and neither says
  which piece moved.
- The move list marks a good move with `+`, while the badge for the same move is a tick.

**Why it matters.** `+` is the universal chess sign for check, so a player reads `H2-E2+` as
"cannon gives check". A non-player cannot tell what moved.

**What to change.**
- Write moves with the piece: "Cannon H2 → E2", or the piece's character plus the move.
- Use one case for squares everywhere.
- Show the same tick in the move list as on the badge, not a `+`.

## 11. Piece names (Low)

**What I saw.** Pieces carry only their Chinese characters (車 馬 象 士 將 砲 卒 and the red forms).
This is right for Xiangqi, and Prof. Wu reads them. Examiners or visitors who do not cannot tell
a Chariot from a Horse.

**What to change.** A hover title on each piece ("Chariot (車)"), and in the help screen, a
small table of the seven pieces with how each moves.

## 12. Names break mid-word in the side rail (Low)

**What I saw.** In the opponent column on the right, names wrap inside the word: "Schola / r",
"Gamble / r", and on a phone "Underst / udy", "Shopkee / per".

**What to change.** Keep words whole: drop `overflow-wrap:anywhere` on those names, shorten the
label (no "The"), or shrink the font a step on narrow tiles.

## 13. Compare speaks research language (Low)

**What I saw.** The Compare dialog shows:
- "network agreed (87%)";
- "network wanted H0-G2 (42%), search overruled it";
- "Red +1.1".

Each is correct, but none says what it means.

**What to change.** Say it in plain words:
- "its network's first choice, 87% sure";
- "its network preferred H0-G2 (42%); after searching, it chose differently";
- "+1.1 = Red about one pawn better".

## 14. One thing, five names (Low)

**What I saw.** The same thing is called by different names on different screens:
- "agents" on the roster;
- "models" in AI vs AI ("Pick two models and press Play");
- "players" in the roster subtitle;
- "bots" in the experiment group;
- "opponent" in You vs AI.

**What to change.** Pick one word for the thing on the screen, for example "player" in the
interface, and keep "agent" for the thesis.

## 15. Landing footer (Low)

**What I saw.** "象棋 · a thesis demo: five ways to learn the game, and what search adds" is small
grey monospace over a busy street picture, and on a projector it will not be read.

**What to change.** A step larger and full ink colour, or move it above the street.

---

## What already works well, and should be kept

- **The opponent roster.** Each agent is a person with a story, ordered by league Elo, with the
  experiments in their own group. This is the strongest part of the demo for a non-specialist.
- **Legal-move dots** when a piece is picked up: nobody needs to know how a Cannon moves.
- **The move notes give reasons,** not just numbers ("it cuts Black from 30 replies to 22"),
  and the post-game review argues from the position.
- **The "who is ahead" bar and the curve of the lead** make the engine's reading visible at a
  glance.
- **The mandatory opponent choice** in You vs AI avoids starting against a default nobody
  picked.
- **It works on a phone:** no sideways scrolling at 375 px, and the roster shrinks to two
  columns.

## Suggested order

1. **Before showing the demo again** (small, mostly text and CSS): 1 (key and tooltip), 2 (one
   scale), 3 (short or honest loading), 5 (no jump), 8 (mute), 12 (names).
2. **Next** (medium): 6 (confirm on mode switch), 10 (notation), 13 (Compare wording), 9 (help
   screen).
3. **With the experiment work:** 7 (Compare with the experiment bots and the Scholar's own
   ranking), after the Copyist network decision.
4. **If wanted:** 4 (your own name and picture).

## What was done: 17 December 2026

All except number 3 are fixed, and number 3 was left on purpose. Details, and what was not
checked, are in `status.md` under "The demo's interface, after the UX audit". Three things
surfaced while testing and were fixed too: the line under the board kept asking who you were
playing after you had chosen; a move's piece symbol vanished when the move was restated with
its check mark; and the extra header buttons pushed the menu button onto a row of its own on
a phone.
