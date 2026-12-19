# Portraits for the opponent roster — the park bench, not the imperial court

Eight opponents, one pixel bust each.

Xiangqi does not live in a palace. It lives on the pavement, in the park, under
a tree, surrounded by people telling you what you should have played. That is
the register for all eight portraits: **ordinary people at a street board, in
China, today.** A delivery rider with his helmet still on reads instantly; a
Three Kingdoms military advisor in a bagua cloak needs you to have read the
novel first.

Each agent carries three labels, and the card prints all three:

- **name** — who they are at the board (`The Retiree`). This is what the player
  picks and what the status line says: "The Retiree is thinking…".
- **nick** — what the park would call them (`Cold Tea`). Every street player has
  one. It is the plate under the portrait on the matchup card.
- **blurb** — that person in one sentence, printed under the portrait.
- **persona** — the paradigm (`Classical search`), printed in the pixel font
  as a category. It is deliberately NOT a "The X" label any more: two of those
  on one card compete to be read as the name.
- **agent** — what the thesis measured (`Minimax d3`). Never replaced.

| Agent | Name | Nick | File | Elo |
|---|---|---|---|---|
| `Random` | The Nephew | Flip-Flops | `nephew.png` ✔ | ~1300 |
| `Minimax d1` | The Courier | Quick Hand | `courier.png` ✔ | ~1460 |
| `Minimax d2` | The Shopkeeper | Second Thoughts | `shopkeeper.png` ✔ | ~1460 |
| `Minimax d3` | The Retiree | Cold Tea | `retiree.png` | ~1460 |
| `IL (human)` | The Copyist | The Notebook | `copyist.png` | ~1600 |
| `MCTS v2` | The Seer | Crouching Dragon | `seer.png` | ~1690 |
| `Distill (Pikafish)` | The Understudy | The Shadow | `understudy.png` | ~1500–1570 |
| `Pikafish MAX` | The Old Man | The Statue | `oldman.png` | 2000+ |

**Why these three for Minimax.** Search depth, translated into a human, is
*how much time your life allows you to think*. A courier has seconds; a
shopkeeper has a minute between customers; a retiree has the whole afternoon.
Read the names top to bottom and the ladder is already there — no numbers, no
jargon, and for the first time the three cards that share one paradigm
("Classical search") tell three different stories.

**Two anchors keep the roster from flattening into eight uncles.** The Seer
sells fortunes at a folding table — the one person at a street board whose job
is literally to say what happens next, which is what a search tree does. The
Statue is the undefeated old man nobody can remember the name of; he keeps the
"no face" idea from the earlier concept, only he has come down from the museum
and sat on a park bench.

---

## How to use these prompts

1. Paste **the style block** first, then one character block. One image per
   request — never a sheet of eight, the palette drifts.
2. Image models do not produce a true 32×32 grid. Ask for the *look* of pixel
   art at large size (these prompts do), then downscale to 32×32 with
   nearest-neighbour yourself. `scripts/make_piece_sprites.py` already has the
   Pillow pipeline — add a resize with `Image.NEAREST` and quantise to the
   palette below.
3. Never ask for text or Chinese characters inside the image. Models render
   them as plausible-looking nonsense, which in a defence is worse than
   nothing. Signage is requested as abstract coloured blocks only.
4. Draw **The Nephew** and **The Seer** first. They are the two extremes; if
   those two read as "has no idea" and "knows what you will do" with no caption
   at all, the system is proven and the other six just follow it.

### What the first three taught us (Nephew, Courier, Shopkeeper — drawn)

They work, and they are recognisably one family. Three things drifted, and they
are worth locking before the remaining five are drawn, because a roster is seen
as a grid of eight at once and the eye catches inconsistency before it reads
any single picture:

1. **Background.** The Nephew got flat cream and the Courier flat grey — right.
   The Shopkeeper came back with a fully drawn shop interior (shelves, awning,
   boxes), which pulls the eye off his face and makes his card look busier than
   the rest. Rule: **flat background, no scenery, for all of them except The
   Seer**, whose floating fortune slips are the whole point of his portrait.
   Say "completely flat single-colour background, no objects, no scenery, no
   furniture" explicitly — the model fills space if you let it.
2. **Crop.** The Shopkeeper is drawn much closer than the Nephew: his head
   fills nearly half the frame while the Nephew's fills a third. In a grid that
   reads as a mistake. Rule: **eyes on the horizontal line about 40% down from
   the top, head about one third of the frame width**, shoulders cut by the
   bottom edge. State it in the prompt. Note the two sizes these are actually
   seen at: **63px** in the roster tile and **112px** in the matchup card.
   The matchup card draws it at **168px** while you choose, which is where the
   detail pays off; the roster tile is 63px, and anything smaller than a hand
   has to be bold and high-contrast to survive that — the Courier's helmet reads, the phone clipped to his chest does
   not. Put the storytelling prop where it is big: in the hand, on the chest,
   or beside the head.
3. **Border.** All three came back different (red keyline, dark grey, light
   grey) and the strength ladder never showed. Honest recommendation: **drop
   the ladder idea and give all eight the same plain thin border**. The ladder
   was a nice idea on paper, but eight different frames fight the portraits,
   and strength is already said twice on the card — persona and Elo. Let the
   person in the picture carry the rank.

Also worth knowing: the palette in the style block is a guide, not a cage — the
first three used oranges and greens outside it and still look like a set. The
quantising step below pulls them together afterwards anyway.

### Turning a generated image into a portrait file

The generator returns roughly 1250×1250. The app wants a small file it can draw
at 42px with `image-rendering:pixelated`, so the art's own pixel grid has to
survive the downscale — `LANCZOS` blurs it, `BOX` (area average) keeps the
blocks square:

```python
from PIL import Image
im = Image.open("generated.webp").convert("RGB")
im.resize((128, 128), Image.BOX).quantize(colors=96).save("webapp/assets/portraits/<slug>.png", optimize=True)
```

About 10 KB each. The file name is the character name without the article,
lowercased: `The Shopkeeper` → `shopkeeper.png`. The front end builds that path
itself and falls back to the 8×8 sigil when the file is missing, so **dropping
a new PNG into this folder is the whole job of adding a portrait** — there is
no list anywhere to keep in sync.

### The style block (prepend to every prompt)

> Pixel art character portrait in the style of a 16-bit JRPG character select
> screen. Rendered as if drawn on a 32×32 pixel grid and then upscaled with
> nearest-neighbour: hard square pixels clearly visible, absolutely no
> anti-aliasing, no gradients, no blur, no soft shadows. Head-and-shoulders
> bust only, facing slightly to the viewer's left, centred, filling most of the
> frame. Strictly limited palette — use only these colours: ink black #1b1b2b,
> obsidian #12121c, rice-paper cream #f4ecd8, cinnabar red #e23b2e, deep blue
> #3b5bdb, jade green #2f9e6b, brass #c08a3e, gold #e8c25a, straw #d9b96a,
> copper #b06a3b, white #ffffff. Flat lighting. Background is a single flat
> colour with no scenery unless the prompt says otherwise. A square decorative
> border frames the portrait; in the bottom-right corner a small solid red
> rectangular stamp with an abstract blocky pattern inside it, suggesting a
> carved seal — abstract geometry only, NOT real characters and NOT readable
> text. No lettering, no numbers, no signature, no watermark anywhere in the
> image. Setting: an ordinary Chinese city park or pavement xiangqi board,
> present day. Warm, affectionate, never a caricature.

**Border = strength.** Keep this ladder consistent, it is how someone reads the
roster before they read a word: plastic stool rim (Nephew) → painted steel
(Courier) → shop aluminium (Shopkeeper) → worn park-bench wood (Retiree) →
notebook cardboard (Copyist) → folding-table red cloth with gold trim (Seer) →
brass with the plating worn through (Shadow) → heavy weathered stone with a
gold inlay (Statue).

---

## 1. The Nephew “Flip-Flops” — `Random` · ~1300

> A bored teenage boy of about fourteen, dragged along by his uncle and seated
> at the board because someone told him to. Cheap oversized t-shirt, mismatched
> plastic flip-flops visible at the bottom edge of the frame where his knee
> comes up, hair flattened on one side. His whole head is turned AWAY from the
> board and down toward a phone he holds in his left hand, its screen casting a
> small flat blue #3b5bdb rectangle of light on his chin — the only cool colour
> on him. His right hand has dropped a round wooden xiangqi piece onto the
> board without looking, and the piece is caught mid-bounce, slightly tilted,
> landing in the wrong place. A half-finished bottle of orange soda beside his
> elbow. Earphone in one ear, the cord swinging. Background: flat pale concrete
> grey-cream. Border: the thin rim of a red plastic stool, cheap and moulded.
> The corner seal stamp is crooked and smudged, as if pressed by someone not
> paying attention. Mood: harmless, uninterested, playing entirely by accident.

## 2. The Courier “Quick Hand” — `Minimax d1` · ~1460

> A food-delivery rider in his late twenties, stopped for exactly one move.
> He still wears his helmet, chin strap undone and dangling, and a bright
> delivery jacket — use cinnabar red #e23b2e for the jacket and straw #d9b96a
> for its reflective bands, with a big insulated square delivery backpack
> rising behind his shoulders, its surface plain with simple abstract coloured
> blocks for a logo, no text and no readable characters. He is already half
> standing, body angled away from the board toward the street, weight on his
> back foot. His right hand is SLAPPING a xiangqi piece down flat and hard, the
> piece shown mid-impact with three or four small motion dashes around it. His
> eyes are on the board but his face says he is leaving in two seconds. A phone
> clipped to his chest strap shows a tiny flat glowing screen. Background: flat
> warm asphalt grey. Border: painted steel, scratched, like a scooter's frame.
> Mood: decisive, instant, no second thought available — he genuinely does not
> have time to look further ahead.

## 3. The Shopkeeper “Second Thoughts” — `Minimax d2` · ~1460

> A shop owner in his forties who has carried a stool out onto the pavement in
> front of his own shop. He wears a plain white sleeveless undershirt and a
> faded apron over it, a pencil behind one ear, a cloth over one shoulder. He
> is caught in the exact moment of doubt: his hand is lifting a xiangqi piece
> off the board and hovering it a few pixels above its square, fingers pinched,
> and a faint ghost outline of the same piece remains on the square below it —
> showing he has already put it back once. His head is turned about twenty
> degrees to the side, one eye flicking toward his shop doorway behind him
> rather than at the board. Behind his shoulder, out of focus and suggested
> with flat blocks of jade green #2f9e6b and brass #c08a3e, the edge of a shop
> entrance and a hanging awning — shapes only, no signage text. Background:
> flat shaded shopfront tone. Border: brushed aluminium shop trim. Mood:
> competent, divided, thinking exactly one move further than he has time for.

## 4. The Retiree “Cold Tea” — `Minimax d3` · ~1460

> A retired man of about seventy-five with absolutely nowhere else to be. Thin
> white sleeveless undershirt, a towel folded over one shoulder, sparse white
> hair, deep squint lines, a hand fan resting unused in his lap. He has not
> moved in a long time: both hands are flat on his knees, shoulders completely
> still, mouth closed, eyes narrowed to two horizontal lines and fixed on the
> board with total patience. The storytelling detail, and it must be clearly
> readable: a large glass tea thermos stands beside the board with tea leaves
> settled at the bottom and NO steam rising from it at all — it has gone
> completely cold while he thought. A single moth or small fly sits on the rim
> of the thermos, undisturbed. One xiangqi piece is held loosely between his
> fingers but not placed. Background: flat dappled park-shade green-grey.
> Border: worn park-bench wood, grain visible, paint flaking at the corners.
> Mood: immovable, unhurried, quietly exhausting to play against — he will
> still be thinking when you have given up.

## 5. The Copyist “The Notebook” — `IL (human)` · ~1600

> A thin, studious young man of about twenty-four who comes to the park to
> record other people's games rather than to play his own. Plain buttoned shirt
> with the sleeves rolled, cheap glasses, hair that has not been thought about.
> He holds a battered spiral notebook open against his forearm, its cover
> softened and furred at the corners from years of use, its visible page filled
> with neat hand-drawn grids and tally dots — abstract marks only, no readable
> characters and no digits. Three or four more identical worn notebooks are
> stacked beside him, held together with a rubber band. A cheap ballpoint pen
> is clipped to the notebook and a second one is tucked behind his ear. The key
> detail: he is not looking at his own board — his eyes are turned sharply to
> the side, watching a game happening off-frame, and his pen hand is already
> writing while he watches. Ink smudge on the side of his writing hand.
> Background: flat ink black #1b1b2b so the cream notebook pages glow. Border:
> grey cardboard, like a notebook cover, with one strip of cloth tape along the
> spine edge. Mood: attentive, second-hand, excellent at playing the move
> someone else would have played.

## 6. The Seer “Crouching Dragon” — `MCTS v2` · ~1690

> A street fortune teller of about fifty-five who has set up a folding table
> beside the xiangqi boards and plays between customers. A long dark robe-like
> coat worn over ordinary modern clothes, a thin moustache, a folding paper fan
> held half open beside his cheek — the fan is the hero prop, large, clean, with
> individually visible pixel ribs, jade green #2f9e6b with a gold #e8c25a edge.
> His eyes are CLOSED and his brows are relaxed: he is not reading the board,
> he is reading what comes next. This is the one portrait with scenery: behind
> and above him, against a flat dark obsidian #12121c background, roughly a
> dozen small glowing gold #e8c25a rectangles float upward and outward — paper
> fortune slips caught in the air, arranged so they branch from one slip at his
> shoulder into many near the top edge, like a tree of possibilities spreading.
> One slip, the highest and most central, is distinctly larger and brighter
> white than all the others. Faint gold rim light on his cheekbone and fan.
> On the table edge at the bottom of the frame, a small stack of bamboo fortune
> sticks in a cup. Border: red folding-table cloth with a gold trim and small
> gold corner motifs. Mood: calm, amused, already knows what you will play.

## 7. The Understudy “The Shadow” — `Distill (Pikafish)` · ~1500–1570

> A young man of about nineteen who has sat behind the same undefeated old
> master every single day for two years and learned the game entirely from
> watching him. Plain dark t-shirt, close-cropped hair, a canvas bag strap
> across his chest. He sits on a low stool and is leaning forward intently, and
> the storytelling comes from what is around him: an enormous grey-black stone
> shoulder and upper arm — clearly the same weathered stone figure as The
> Statue — occupies the left third of the frame, towering over him, cropped so
> its head is above the top edge and never visible. The old master's huge stone
> hand reaches down and rests on the young man's wrist, correcting the angle of
> the move he is making. The young man's own posture copies the stone figure's
> exactly: same shoulder line, same tilt of the head, which should be readable
> at a glance. Copper #b06a3b and dull gold #e8c25a dominate his half of the
> palette, borrowed from the stone. His expression is tense, determined, trying
> very hard. Background: flat dark copper-brown. Border: brass with the gold
> plating visibly worn through to bare metal along the bottom edge. Mood:
> obedient, improving quickly, not yet his own player — taught by something
> that is not a person.

## 8. The Old Man “The Statue” — `Pikafish MAX` · 2000+

> No visible face anywhere in this image — that rule overrides everything else
> in this prompt. An enormous old man seated at a park board, shown from behind
> and slightly to one side, filling the frame: broad motionless shoulders, a
> plain dark jacket whose folds are rendered as hard carved planes so that the
> man and the stone bench he sits on read as one single weathered grey-black
> mass, with pale mineral staining and shallow moss-green in the creases. He
> has been there so long he has become furniture. Where his head turns just far
> enough to suggest a profile there is no face at all — only smooth unworked
> stone, with two small cinnabar red #e23b2e glowing points where the eyes
> would be, seen almost edge-on. One enormous hand, reaching in from the lower
> left, holds a single round xiangqi piece between two fingers: small,
> polished, perfectly intact, the one clean smooth object in the picture.
> Dead leaves have gathered on his shoulder and nobody has brushed them off.
> Thin shafts of dim gold #e8c25a late-afternoon light rake across him from the
> upper right. Background: obsidian #12121c, nearly black. Border: the heaviest
> of the set — thick weathered grey stone with a continuous gold #e8c25a inlaid
> scroll motif running all the way around, rendered as chunky repeating pixel
> curls. The corner seal is not a stamped red rectangle here but a deep carved
> recess cut into the stone frame itself, cinnabar red pigment sunk into the
> cuts. Mood: silent, immovable, not really a participant — the ceiling of the
> project, and not one of its four paradigms.

---

## If a ninth is ever added

The `The Gambler` sigil already exists in `index.html` and is unused. The park
has an obvious candidate: **The Hustler** — a cheerful man of about fifty with
one gold tooth, cap pushed back, fanning three xiangqi pieces like playing
cards, a leaning stack of coins at his elbow and a cricket gourd hanging at his
hip, one eye squinting at your wallet rather than at your position.

---

## 9. You — the player's own tile · `you.png`

The one tile that is not an opponent. It sits on the matchup card for the whole
game opposite whichever of the eight you picked, so it has to belong to the
same family — same crop, same palette, same seal — while being instantly *not*
one of them. A lion dance head does that in one move: it is the most
recognisably Chinese-festival image there is, it is bright cinnabar and gold
where the eight are muted browns and greys, and it is the only face on the
screen that is a costume rather than a person. The player is the one who came
to the park to have fun; the eight are there every day.

The head is pushed back so the person's own face shows under the lion's jaw.
That matters: a lion head alone is a mask, and a mask cannot be *you*. With a
face under it, the tile reads "a person playing", which is exactly the claim
the card makes.

Drawn at 136px on the matchup card — the largest portrait in the app — so the
teeth, the pom-poms and the mirror on the forehead all survive.

**Prompt** (style block first, then this):

> The subject is a cheerful young person at a street xiangqi board wearing a
> Chinese lion dance head (barongsai) pushed back off their forehead like a
> hood, so the lion's open mouth frames their face from above and their own
> face is clearly visible underneath — bright eyes, a wide grin, slightly
> messy black hair falling over the brow. The lion head is the dominant shape:
> a big rounded cinnabar-red muzzle with a wide grinning mouth, large white
> blocky teeth, a gold-rimmed round mirror disc on the forehead, a short
> stubby horn above it, enormous round eyes with gold lids and white
> highlights sitting above the person's own eyes, and a mane of chunky
> square-cut fur in gold, white and jade green framing the whole silhouette in
> thick pixel tufts. Two small pom-poms hang at the sides. The person wears a
> plain cinnabar-red sleeveless training top; a white towel is slung over one
> shoulder. One hand is raised near the chin holding a single round wooden
> xiangqi disc between thumb and forefinger, the disc plain wood with a solid
> red blob on it — no readable character. Their expression is delighted and a
> little mischievous, mid-laugh, as if they have just played a move they are
> pleased with. Completely flat single-colour background in deep ink blue-grey
> #2a2a3e, no scenery, no objects, no furniture, no confetti, no pattern. The
> eyes of the PERSON sit on a horizontal line about 40% down from the top of
> the frame; the whole lion-head-plus-person shape fills about two thirds of
> the frame width; shoulders are cut off by the bottom edge. Thin plain
> rectangular border in gold #e8c25a, one colour, no ornament, no second
> frame. Red cinnabar is the loudest colour in the image and the mane carries
> the gold — this portrait should be the brightest of the set when placed
> beside eight muted ones. Hard square pixels throughout, no anti-aliasing, no
> gradient, no glow. No lettering anywhere.

Then:

```python
from PIL import Image
im = Image.open("generated.webp").convert("RGB")
im.resize((128, 128), Image.BOX).quantize(colors=96).save("you.png", optimize=True)
```

**Drawn** (`you.png`). It came back with glasses and a peace sign instead of
the xiangqi disc, and that is better than what was asked for: the eight
opponents are all *at* the board, and the player is the only one mugging at
the camera. It is also by some distance the brightest card in the set, which
was the point.

`fighterHtml()` already points your tile at `assets/portraits/you.png` and
falls back to the red silhouette while the file is missing, so dropping it in
this folder is the whole job.

**If it comes back wrong**, two failures are likely and both have the same
cause — the model wants to draw a parade, not a portrait:

1. *A full lion with a body, or two dancers.* Add "bust only, one person,
   no body of the lion, no second dancer, no parade" and say "the lion head is
   worn like a hood, not held up on poles".
2. *The person's face hidden inside the mouth.* Add "the lion's mouth is open
   and empty, positioned above and behind the human face, not covering it;
   the human face is unobstructed and is the focus".

---

## The search experiments: five more (added 16 December 2026)

Five bots, one per arm of the mechanism experiments, listed under "The search experiments"
below the eight. All five run the same imitation network with search on top; each arm takes
one part of the search away. Until a PNG is dropped in, each card shows the magnifying-glass
sigil.

| Agent | Name | Nick | File | What the arm does |
|---|---|---|---|---|
| `IL + search` | The Scholar | Second Look | `scholar.png` | full search |
| `IL + search, top move only` | The Stubborn One | One Idea | `stubbornone.png` | prior cut to the top move |
| `IL + search, no move list` | The Wanderer | Every Door | `wanderer.png` | prior flattened to uniform |
| `IL + search, no judgement` | The Dreamer | Can't Tell | `dreamer.png` | value head set to 0 |
| `IL + search, random judgement` | The Gambler | Coin Toss | `gambler.png` | value head random |

**One shared prop ties the five together: the Copyist's notebook.** They all play the same
network the Copyist learned, so each of them carries the same battered spiral notebook with
the furred corners. What each does with it is the experiment: the Scholar reads down its
short list, the Stubborn One has torn out every page but one, the Wanderer has let all its
pages blow loose, the Dreamer has it open in his lap and is not looking, and the Gambler
has a coin resting on it. Seen as a row of five, the notebook is the constant and the
person is the variable, which is the design of the experiment.

Same rules as the eight, learned from the first three: **completely flat single-colour
background, no scenery; eyes on the line about 40% down from the top; head about one third
of the frame width; shoulders cut by the bottom edge; the storytelling prop large, in the
hand or beside the head, because the roster tile is 63px; a thin plain brass #c08a3e border,
one colour, no ornament.** Paste the style block first, then one block below. One image per
request.

## 10. The Scholar "Second Look" (`IL + search`)

> A retired secondary-school mathematics teacher of about sixty, neat and unhurried, in a
> grey knitted cardigan over a white collared shirt, thin wire glasses pushed up on his
> forehead, grey hair combed flat. He holds the battered spiral notebook open in his left
> hand, close to his chest, its cream page showing a short column of exactly five ruled
> lines of abstract tally marks, no readable characters and no digits. His right forefinger
> is pressed on the SECOND line, not the first, and a small jade green #2f9e6b pencil tick
> sits beside that line. His eyes are lifted slightly away from the page, looking a few
> moves ahead into the middle distance, brows gently raised: he is checking an idea before
> he plays it. One round wooden xiangqi piece waits between the fingers of his left hand.
> Completely flat single-colour background in pale rice-paper cream #f4ecd8, no scenery, no
> objects, no furniture. Eyes on a horizontal line about 40% down from the top; head about
> one third of the frame width; shoulders cut off by the bottom edge. Thin plain
> rectangular border in brass #c08a3e, one colour, no ornament. Mood: careful, quietly
> confident, the one who thinks before he moves and is usually right.

## 11. The Stubborn One "One Idea" (`IL + search, top move only`)

> A stocky man of about sixty-five with a buzz cut of grey stubble, a short-sleeved blue
> #3b5bdb work shirt buttoned to the top, jaw set hard, lower lip pushed out. His arms are
> folded tightly across his chest. Pinned flat under one thick forefinger on the board edge
> is a SINGLE page torn out of the spiral notebook, the torn ragged edge clearly visible;
> the notebook itself lies beside it, empty, its spiral holding only shreds. He is staring
> fixedly at that one page with his head lowered like a bull, eyes narrowed, ignoring
> everything else. One round xiangqi piece is pressed down hard under his other thumb.
> Completely flat single-colour background in warm asphalt grey, no scenery, no objects, no
> furniture. Eyes on a horizontal line about 40% down from the top; head about one third of
> the frame width; shoulders cut off by the bottom edge. Thin plain rectangular border in
> brass #c08a3e, one colour, no ornament. Mood: immovable, thinks hard but only ever about
> the move he had in mind from the start.

## 12. The Wanderer "Every Door" (`IL + search, no move list`)

> A flustered young man of about twenty-two with untidy hair standing up, a backpack strap
> over one shoulder, an oversized jade green #2f9e6b hoodie. His head is turned to the
> side mid-glance and his eyes are wide and darting, a single drop of sweat on his temple.
> The storytelling detail, and it must read at a glance: the spiral notebook in his hands
> has come apart, and about ten loose cream pages are floating evenly all around his head
> and shoulders, every one the same size, none bigger or brighter than another, each with
> the same faint abstract scribble, no readable characters. He is reaching for two of them
> at once with both hands and catching neither. Completely flat single-colour background in
> pale concrete grey-cream, no scenery, no furniture; the floating pages are the only
> objects. Eyes on a horizontal line about 40% down from the top; head about one third of
> the frame width; shoulders cut off by the bottom edge. Thin plain rectangular border in
> brass #c08a3e, one colour, no ornament. Mood: earnest, overwhelmed, gives every option
> the same attention and so runs out of time for the good ones.

## 13. The Dreamer "Can't Tell" (`IL + search, no judgement`)

> A gentle, sleepy man of about thirty-five who works night shifts as a security guard, his
> peaked uniform cap tipped back, a black sleep mask pushed up on his forehead, eyes
> half-closed and gazing upward into empty space, chin propped on one hand. The spiral
> notebook lies open in his lap, its top line underlined once, and he is not looking at it.
> The storytelling prop, large and beside his head: an old brass #c08a3e balance scale with
> two empty pans hanging perfectly level, neither side heavier, nothing on either pan. A
> round xiangqi piece rests in his loose fingers, about to be played without a second
> thought. Completely flat single-colour background in dusky deep blue #3b5bdb, no scenery,
> no furniture; the scale is the only object. Eyes on a horizontal line about 40% down from
> the top; head about one third of the frame width; shoulders cut off by the bottom edge.
> Thin plain rectangular border in brass #c08a3e, one colour, no ornament. Mood: dreamy,
> pleasant, sees the lines far ahead but cannot tell who is winning at the end of them, so
> he plays his first instinct.

## 14. The Gambler "Coin Toss" (`IL + search, random judgement`)

> A cheerful, slightly shady man of about fifty with one gold #e8c25a tooth in a wide grin,
> a flat cap pushed back on his head, a loud cinnabar red #e23b2e short-sleeved shirt open
> at the collar, a toothpick in the corner of his mouth. He has just flicked a large gold
> coin off his thumb and it is spinning in the air beside his head, drawn big and bright,
> with three small motion dashes around it; it is the hero prop. Under his other elbow,
> pinned against his side, is the same battered spiral notebook, closed. His eyes follow
> the coin, not the board. Completely flat single-colour background in ink black #1b1b2b so
> the gold coin glows, no scenery, no furniture. Eyes on a horizontal line about 40% down
> from the top; head about one third of the frame width; shoulders cut off by the bottom
> edge. Thin plain rectangular border in brass #c08a3e, one colour, no ornament. Mood:
> charming, reckless, reads ahead like the Scholar and then lets a coin decide.

Then, as for the eight:

```python
from PIL import Image
im = Image.open("generated.webp").convert("RGB")
im.resize((128, 128), Image.BOX).quantize(colors=96).save("webapp/assets/portraits/scholar.png", optimize=True)
```

The file names are fixed by the front end (name without "The", lowercase, letters only):
`scholar.png`, `stubbornone.png`, `wanderer.png`, `dreamer.png`, `gambler.png`.

---

## Your own picture: six more (added 19 December 2026)

The player can now pick from seven drawn pictures, four plain figures, or upload their own.
The lion dance (`you.png`) stays the default. The six below are the playful ones: each is a
person (or a cat) who has wandered up to a park board, and each is funnier than the
opponents on purpose, because the player is the one who came to have fun.

They belong to the player's family, not the opponents', so they follow `you.png` rather than
the fourteen: **a thin plain gold #e8c25a border**, one bright colour carrying the picture,
and the same crop rules as everyone else: **completely flat single-colour background, no
scenery; eyes on a line about 40% down from the top; head about one third of the frame
width (the cat's head a little larger); shoulders cut by the bottom edge.** They are seen at
52px in the picker and 136px on the matchup card, so the joke has to read at 52px: big
shapes, one prop, high contrast.

Paste the style block first, then one block below. One image per request.

| Picture | File | The joke |
|---|---|---|
| Cat | `you-cat.png` | a cat that has climbed onto the board and claims a piece |
| Farmer | `you-farmer.png` | came straight from the field, still holding a cabbage |
| Winter coat | `you-winter.png` | so wrapped up for a northern winter only the eyes show |
| Artist | `you-artist.png` | a painter with a wildly curling moustache |
| Dancing auntie | `you-auntie.png` | the square-dance auntie, fan open, between songs |
| Panda hoodie | `you-panda.png` | a student in a panda hoodie, ears up, very serious |

### 15. Cat (`you-cat.png`)

> A plump orange tabby cat sitting upright behind a street xiangqi board, seen as a
> head-and-shoulders bust like the other portraits, with big round green eyes, chunky
> square-cut stripes in copper #b06a3b and straw #d9b96a, a white chest and white
> whiskers drawn as single bold pixel lines. One front paw is raised and resting firmly on
> top of a single round wooden xiangqi piece, the piece plain wood with a solid red blob
> on it, no readable character; the cat looks straight at the viewer with a smug,
> unbothered expression, as if the piece is now its piece. One ear is slightly bent. A
> tiny cinnabar red #e23b2e collar with a round gold bell. Completely flat single-colour
> background in deep jade green #2f9e6b, no scenery, no objects, no furniture. The cat's
> eyes sit on a horizontal line about 40% down from the top; the head fills a little more
> than one third of the frame width; the body is cut off by the bottom edge. Thin plain
> rectangular border in gold #e8c25a, one colour, no ornament. Hard square pixels, no
> anti-aliasing, no gradient. No lettering anywhere. Mood: proud, funny, the board belongs
> to the cat now.

### 16. Farmer (`you-farmer.png`)

> A sun-browned farmer of about fifty with a wide toothy grin and deep smile lines, wearing
> a big round conical straw hat in straw #d9b96a tipped back on the head, a faded blue
> #3b5bdb work jacket with rolled sleeves and a white towel around the neck. Under one arm
> he carries a huge green cabbage, drawn big and bold so it reads at a glance, a few clods
> of earth still on its roots; in the other hand, raised by his cheek, a single round
> wooden xiangqi piece with a solid red blob on it, no readable character. A smear of mud
> on one cheek. He looks delighted, as if he has run over from the field to play one quick
> game. Completely flat single-colour background in pale rice-paper cream #f4ecd8, no
> scenery, no field, no objects other than the cabbage. Eyes on a horizontal line about 40%
> down from the top; head about one third of the frame width; shoulders cut off by the
> bottom edge. Thin plain rectangular border in gold #e8c25a, one colour, no ornament. Hard
> square pixels, no anti-aliasing, no gradient. No lettering anywhere. Mood: warm,
> cheerful, a little muddy.

### 17. Winter coat (`you-winter.png`)

> A person so bundled up for a northern Chinese winter that almost nothing of them shows:
> an enormous puffy cinnabar red #e23b2e down coat zipped to the nose, a thick knitted
> scarf in gold #e8c25a and white wound three times around the neck, a fur-lined hat with
> big ear flaps tied under the chin, and fogged-up round glasses. Only the eyes are
> visible between the scarf and the hat, squinting happily. Their breath shows as two
> small white pixel puffs in the air. Both hands are in fat mittens, and between the two
> mittens they are clumsily holding a single round wooden xiangqi piece with a solid red
> blob on it, no readable character. A few white snowflakes drawn as single square pixels
> rest on the hat. Completely flat single-colour background in deep blue #3b5bdb, no
> scenery, no snowfall pattern, no objects. Eyes on a horizontal line about 40% down from
> the top; the whole bundled head about one third of the frame width, the coat filling the
> lower half; shoulders cut off by the bottom edge. Thin plain rectangular border in gold
> #e8c25a, one colour, no ornament. Hard square pixels, no anti-aliasing, no gradient. No
> lettering anywhere. Mood: cosy, determined, will not miss the game for any weather.

### 18. Artist (`you-artist.png`)

> A theatrical painter of about forty-five with a magnificent black moustache that curls up
> at both ends into two tight spirals, drawn big and bold so the curls are the first thing
> you see, waxed to a shine with a single white highlight pixel on each curl. A floppy black
> beret tilted to one side, a paint-spattered white smock with dots of cinnabar red, deep
> blue and gold on it, and a bright jade green #2f9e6b neckerchief. One eyebrow is raised
> dramatically. In one hand he holds a paintbrush with a red tip like a conductor's baton;
> balanced on the thumb of the other hand is a wooden painter's palette, and sitting on the
> palette among the paint blobs is a single round wooden xiangqi piece with a solid red blob
> on it, no readable character. Completely flat single-colour background in gold #e8c25a,
> no scenery, no easel, no canvas. Eyes on a horizontal line about 40% down from the top;
> head about one third of the frame width; shoulders cut off by the bottom edge. Thin plain
> rectangular border in ink black #1b1b2b, one colour, no ornament, so it stands out from
> the gold background. Hard square pixels, no anti-aliasing, no gradient. No lettering
> anywhere. Mood: dramatic, vain, very pleased with himself, treats every move as a
> brushstroke.

### 19. Dancing auntie (`you-auntie.png`)

> A lively woman of about sixty, one of the aunties who dance in the park square every
> evening, with a short tight perm of black curls, bright red lipstick, and a sparkly
> cinnabar red #e23b2e blouse with gold sequins drawn as single gold #e8c25a pixels. She
> holds a large red silk dance fan wide open beside her face, its edge trimmed in gold, the
> fan drawn big as the hero prop with simple flat folds and no pattern or writing on it. In
> her other hand, held up proudly between two fingers, a single round wooden xiangqi piece
> with a solid red blob on it, no readable character. She is mid-laugh, eyes squeezed into
> happy crescents, as if she has stepped out of the dance for one game and will be back
> before the next song. Completely flat single-colour background in deep jade green
> #2f9e6b, no scenery, no speaker, no other dancers. Eyes on a horizontal line about 40%
> down from the top; head about one third of the frame width; shoulders cut off by the
> bottom edge. Thin plain rectangular border in gold #e8c25a, one colour, no ornament. Hard
> square pixels, no anti-aliasing, no gradient. No lettering anywhere. Mood: loud, joyful,
> the life of the park.

### 20. Panda hoodie (`you-panda.png`)

> A university student of about nineteen wearing an oversized white and ink black #1b1b2b
> panda onesie hoodie with the hood up, the hood's two round black ears and black eye
> patches clearly drawn above the student's own face, which is fully visible underneath.
> The student's expression is extremely serious, brow furrowed, lips pressed together,
> staring down at an unseen board as if this is the most important game of their life; the
> joke is the gap between the costume and the face. A bubble tea with a fat straw sits
> beside their shoulder, drawn big and simple, with black tapioca pearls as square pixels.
> One hand under the chin holds a single round wooden xiangqi piece with a solid red blob on
> it, no readable character. Completely flat single-colour background in cinnabar red
> #e23b2e, no scenery, no objects other than the bubble tea. The student's eyes sit on a
> horizontal line about 40% down from the top; the hooded head about one third of the frame
> width; shoulders cut off by the bottom edge. Thin plain rectangular border in gold
> #e8c25a, one colour, no ornament. Hard square pixels, no anti-aliasing, no gradient. No
> lettering anywhere. Mood: deadly serious, completely ridiculous.

Then, as for the others:

```python
from PIL import Image
im = Image.open("generated.webp").convert("RGB")
im.resize((128, 128), Image.BOX).quantize(colors=96).save("webapp/assets/portraits/you-cat.png", optimize=True)
```

The file names are fixed by `ME_DRAWN` in `webapp/index.html`: `you-cat.png`,
`you-farmer.png`, `you-winter.png`, `you-artist.png`, `you-auntie.png`, `you-panda.png`.
Until a file is in the folder its button does not appear in the picker, so each one shows up
the moment its PNG is dropped in. The Chinese demo shares this folder.

**If one comes back wrong**, the likely failure is a full scene (a field, a snowy street, an
easel, a crowd of dancers). Add "bust only, one subject, completely flat background, no
scenery" again at the end of the prompt.

### Three more, and the plain figures go (added 19 December 2026)

The four plain coloured figures are gone from the picker, so it is ten drawn pictures in two
rows of five. Three more to make ten, same rules as 15 to 20 (gold #e8c25a border, flat
background, eyes about 40% down, one big prop that reads at 52px).

| Picture | File | The joke |
|---|---|---|
| Bird walker | `you-birdman.png` | the grandpa who walks his songbird to the park; the bird has opinions |
| Pancake cook | `you-cook.png` | the jianbing seller, ladle in hand, playing between customers |
| Dog | `you-dog.png` | a shiba in a tiny flat cap who has sat down at the board |

### 21. Bird walker (`you-birdman.png`)

> A cheerful grandpa of about seventy who brings his songbird to the park every morning, with
> a round bald head, white bushy eyebrows, a wispy white goatee and a traditional white
> short-sleeved button shirt over a plain vest. Raised beside his head in one hand is a round
> bamboo birdcage in brass #c08a3e with a domed top and a hook, drawn big and bold, its
> cloth cover folded back; but the little yellow songbird is NOT inside the cage: it is
> perched on top of his bald head, chest puffed out, beak open mid-song, looking down at the
> board as if telling him which move to play. The grandpa looks up at the bird out of the
> corner of his eye, amused and a little annoyed. In his other hand, held by his chest, a
> single round wooden xiangqi piece with a solid red blob on it, no readable character.
> Completely flat single-colour background in pale rice-paper cream #f4ecd8, no scenery, no
> trees, no objects other than the cage. Eyes on a horizontal line about 40% down from the
> top; head about one third of the frame width; shoulders cut off by the bottom edge. Thin
> plain rectangular border in gold #e8c25a, one colour, no ornament. Hard square pixels, no
> anti-aliasing, no gradient. No lettering anywhere. Mood: gentle, funny, the bird is the
> real player.

### 22. Pancake cook (`you-cook.png`)

> A sturdy street-food cook of about forty-five who sells jianbing pancakes from a cart, with
> a round friendly face, rosy cheeks, a white cook's cap sitting crooked, a white apron
> spattered with sauce over a jade green #2f9e6b T-shirt, and white oversleeves on both
> forearms. In one hand, raised proudly like a sceptre, a big flat metal spatula, drawn bold
> and bright; balanced on the spatula, instead of a pancake, is a single round wooden
> xiangqi piece with a solid red blob on it, no readable character. A golden folded pancake
> wrapped in paper is tucked under his other arm, steam rising from it as three small white
> pixel puffs. He is grinning with his tongue slightly out in concentration, as if he has
> just flipped the piece onto the board. Completely flat single-colour background in
> cinnabar red #e23b2e, no scenery, no cart, no stove. Eyes on a horizontal line about 40%
> down from the top; head about one third of the frame width; shoulders cut off by the bottom
> edge. Thin plain rectangular border in gold #e8c25a, one colour, no ornament. Hard square
> pixels, no anti-aliasing, no gradient. No lettering anywhere, including on the paper
> wrapper. Mood: busy, warm, plays one move between every customer.

### 23. Dog (`you-dog.png`)

> A fluffy shiba inu dog sitting upright behind a street xiangqi board, seen as a
> head-and-shoulders bust like the other portraits, with a cream and copper #b06a3b coat, a
> white muzzle and chest, small triangular ears, and a tiny ink black #1b1b2b flat cap perched
> between the ears at a jaunty angle. The dog has a single round wooden xiangqi piece with a
> solid red blob on it, no readable character, held gently in its mouth like a fetched ball,
> and is looking straight at the viewer with wide, proud, very pleased eyes and its eyebrows
> raised, tail visible as a curled blur behind one shoulder. A small blue #3b5bdb bandana is
> tied around its neck. Completely flat single-colour background in deep blue #3b5bdb a
> shade darker than the bandana, no scenery, no objects. The dog's eyes sit on a horizontal
> line about 40% down from the top; the head fills a little more than one third of the frame
> width; the body is cut off by the bottom edge. Thin plain rectangular border in gold
> #e8c25a, one colour, no ornament. Hard square pixels, no anti-aliasing, no gradient. No
> lettering anywhere. Mood: proud, goofy, has brought you the piece and wants you to throw it.

Convert as before, saving to `you-birdman.png`, `you-cook.png` and `you-dog.png`. Each button
appears in the picker as soon as its file is in this folder.
