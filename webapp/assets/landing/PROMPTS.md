# The landing band — one long picture, scrolling

Not a carousel. A carousel has slides, and a slide asks the viewer to wait for
the next one; on a screen with a single button, nobody waits. A continuous pan
has nothing to miss — this is also what an 8-bit game does with a background,
so it is the right idiom for this app.

Two files, two speeds, so the band has depth:

| File | Role | Speed | Opacity |
|---|---|---|---|
| `park.png` | near layer — the pavement itself | 70s per tile | .5 |
| `park-far.png` | far layer — rooftops and trees behind | 150s per tile | .3 |

`park-far.png` is optional; the band works with the near layer alone.

**The near layer is full of people, and they are the point.** The first plan
was an empty pavement, on the theory that a crowd would fight the nine
portraits. That was wrong, and why it was wrong is worth writing down: the
band is not decoration, it is the claim the whole project rests on -
*everybody plays this game.* A delivery rider on his break, office workers
still in their lanyards, a man in a white singlet with three friends telling
him what to play, two kids on a bench, somebody playing online on a laptop.
The roster is cast FROM that crowd - the Courier, the Shopkeeper and the
Retiree are all standing in it - so the band and the portraits say the same
thing at two scales instead of competing.

One table at the end of the strip is empty, two stools pulled up to it. That
is the seat the player is about to take.

At this size the figures are shapes, not portraits: **props carry identity**
(the helmet, the lanyard, the laptop, the shopping bag), never faces. Ask for
faces with no features at all - at 50% opacity behind type a drawn face is
mud, and generators ruin small faces anyway.

## Making them tile

The band is `background-repeat:repeat-x`, so each file has to join itself.
Generators do not do seamless, so do not ask: generate a good picture and let
the mirror join fix it. Mirroring makes the repeat perfectly seamless at the
cost of a symmetry every two tiles, which at 30–50% opacity behind text nobody
reads as a pattern.

```python
from PIL import Image, ImageOps
im = Image.open("generated.webp").convert("RGB")
im = im.crop((0, int(im.height*0.35), im.width, im.height))      # keep the ground
im = im.resize((512, int(512*im.height/im.width)), Image.BOX)     # pixel-safe
strip = Image.new("RGB", (im.width*2, im.height))
strip.paste(im, (0, 0)); strip.paste(ImageOps.mirror(im), (im.width, 0))
strip.quantize(colors=64).save("park.png", optimize=True)         # 1024 wide
```

1024px wide is what the CSS pans by (`@keyframes parkpan`), so keep that width.

---

## 1. `park.png` - the near layer, in two halves

Six scenes do not fit in one generated image without turning to soup.
Generate **two** landscape images - half A and half B - and stitch them into
one strip:

```python
from PIL import Image, ImageOps
ims = [Image.open(f).convert("RGB") for f in ("halfA.webp", "halfB.webp")]
ims = [i.crop((0, int(i.height * 0.30), i.width, i.height)) for i in ims]
w = 512
ims = [i.resize((w, int(i.height * w / i.width)), Image.BOX) for i in ims]
h = min(i.height for i in ims)
ims = [i.crop((0, i.height - h, w, i.height)) for i in ims]
strip = Image.new("RGB", (w * 4, h))
strip.paste(ims[0], (0, 0)); strip.paste(ims[1], (w, 0))
strip.paste(ImageOps.mirror(ims[1]), (w * 2, 0))
strip.paste(ImageOps.mirror(ims[0]), (w * 3, 0))
strip.quantize(colors=64).save("park.png", optimize=True)      # 2048 wide
```

Mirroring the pair is what makes the loop seamless; `@keyframes parkpan` then
pans by the finished width.

## 1a. half A - the park

> Wide landscape pixel art illustration in the style of a 16-bit side-scrolling
> game background, drawn on a coarse pixel grid and upscaled with
> nearest-neighbour: hard square pixels clearly visible, absolutely no
> anti-aliasing, no gradients, no blur, no soft shadows. A strictly side-on
> elevation view of a Chinese city park pavement, present day, like a 2D
> platformer stage: no perspective, no vanishing point, the ground a level
> horizontal line across the whole width. Three separate groups of people
> playing xiangqi, spaced far apart with large gaps of plain empty pavement
> between them so each group reads on its own. LEFT: four middle-aged men
> around a low concrete xiangqi table, one seated in a white sleeveless vest
> leaning over the board, another opposite him, and two standing behind with
> folded arms watching and clearly about to give advice; an enamel thermos
> stands on the table. MIDDLE: a food delivery rider on his break in a bright
> blue delivery jacket, his large square insulated backpack set down on the
> ground beside him and his helmet still on, playing against an older man
> across a folding table, his scooter parked behind them. RIGHT: two small
> children kneeling on a park bench on either side of a board laid on the
> seat, with a woman standing nearby holding a shopping bag, watching them.
> Behind everything a low dull-red brick wall runs the full width, with three
> plane trees rising above it, their foliage drawn as chunky flat blocks of
> jade green with no detail inside. All figures are drawn as bold, simple,
> flat shapes with a dark outline, seen from the side, their faces left
> completely blank with NO facial features - no eyes, no mouths - because
> identity comes from clothing and props, not faces. Strictly limited palette:
> ink black #1b1b2b, lavender #e6e6fa sky, rice-paper cream #f4ecd8, cinnabar
> red #e23b2e, deep blue #3b5bdb, jade green #2f9e6b, brass #c08a3e, straw
> #d9b96a, copper #b06a3b, grey #5a5a74. The sky is flat lavender #e6e6fa with
> nothing in it - no clouds, no sun, no birds, no gradient. No text, no
> signage, no lettering, no Chinese characters, no numbers, no watermark
> anywhere. Strictly side-on elevation, like a 2D platformer stage, no
> perspective.

## 1b. half B - the pavement outside the shops

> Wide landscape pixel art illustration in the style of a 16-bit side-scrolling
> game background, drawn on a coarse pixel grid and upscaled with
> nearest-neighbour: hard square pixels clearly visible, absolutely no
> anti-aliasing, no gradients, no blur, no soft shadows. A strictly side-on
> elevation view of a Chinese city pavement outside a row of small shops,
> present day, like a 2D platformer stage: no perspective, no vanishing point,
> the ground a level horizontal line across the whole width. Three separate
> groups, spaced far apart with large gaps of plain empty pavement between
> them. LEFT: two office workers in white shirts with lanyards round their
> necks and suit jackets hung over the backs of their stools, playing across a
> folding table, one still holding a takeaway coffee cup, a briefcase on the
> ground. MIDDLE: a young person sitting cross-legged on a low wall with an
> open laptop on their knees, playing online - the laptop screen is a plain
> glowing pale rectangle with a few coloured blocks on it and absolutely no
> readable detail - a phone and a drink can beside them. RIGHT: an empty low
> concrete xiangqi table with a board surface marked on it in thin dark lines
> and two empty red plastic stools pulled up to it, nobody sitting there, one
> enamel thermos standing on the table; this spot is deliberately vacant.
> Behind everything, closed shop shutters and a low wall run the full width,
> with two plane trees and a simple street lamp post. All figures are drawn as
> bold, simple, flat shapes with a dark outline, seen from the side, their
> faces left completely blank with NO facial features - no eyes, no mouths -
> because identity comes from clothing and props, not faces. Strictly limited
> palette: ink black #1b1b2b, lavender #e6e6fa sky, rice-paper cream #f4ecd8,
> cinnabar red #e23b2e, deep blue #3b5bdb, jade green #2f9e6b, brass #c08a3e,
> straw #d9b96a, copper #b06a3b, grey #5a5a74. The sky is flat lavender
> #e6e6fa with nothing in it. The shop shutters and every sign are blank
> coloured rectangles. No text, no signage, no lettering, no Chinese
> characters, no numbers, no watermark anywhere. Strictly side-on elevation,
> like a 2D platformer stage, no perspective.

**Likely failures.** A vanishing-point street scene: repeat "strictly side-on
elevation, no perspective" at the END, since models weight the last sentence
heavily. The three groups merging into one crowd: insist on "large gaps of
plain empty pavement between them". Faces drawn in detail and turning to mush
at this size: insist on "blank faces, no eyes, no mouths". Readable text on the
laptop or the shutters: insist they are "blank coloured rectangles".

## 2. `park-far.png` — the far layer

> Wide landscape pixel art illustration in the style of a 16-bit side-scrolling
> game BACKGROUND layer, drawn on a coarse pixel grid, hard square pixels, no
> anti-aliasing, no gradients, no blur. A distant skyline of an old Chinese
> city seen from far away and straight on: a row of low tiled roofs with
> upturned eaves, a pagoda tower a little taller than the rest, two plain
> apartment blocks, and a scattering of distant tree tops between them. Drawn
> almost entirely as FLAT SILHOUETTES in two tones of muted blue-grey
> (#5a5a74 and a lighter #8a8aa0) against a single flat lavender #e6e6fa sky,
> with almost no interior detail — this is a far background, it must read as
> shapes, not as architecture. The silhouette line sits low, in the bottom
> third of the image; the top two thirds are empty lavender sky with nothing
> in it at all. No people, no vehicles, no birds, no clouds, no sun. No text,
> no signage, no lettering, no Chinese characters, no numbers, no watermark.

---

The band is already wired: `#parkBand` stays hidden until these files load, so
dropping them into `webapp/assets/landing/` is the whole job.


---

## Redraw of half B — so the two halves join without a seam

The first pair worked as pictures and failed as a strip, for two reasons worth
keeping:

1. **Mirroring is not a join.** Laying A B mirror(B) mirror(A) makes the loop
   mathematically seamless, but mirror(B) replays B's last scene first — the
   laptop player left the screen and was back a second later, facing the other
   way. The strip is now A then B, once each, cut hard.
2. **A hard cut only works where both pictures are quiet**, and a cross-fade
   over anything else leaves ghosts: two half-transparent people standing
   inside each other. So the two edges that meet have to be plain wall and
   plain pavement, and the wall has to be THE SAME WALL.

Half A is the reference. Half B is redrawn to match it: the same low dull-red
brick wall at the same height, the same pavement, and nothing within about
120px of either edge.

> Wide landscape pixel art illustration in the style of a 16-bit side-scrolling
> game background, drawn on a coarse pixel grid and upscaled with
> nearest-neighbour: hard square pixels clearly visible, absolutely no
> anti-aliasing, no gradients, no blur, no soft shadows. A strictly side-on
> elevation view of a Chinese city pavement, present day, like a 2D platformer
> stage: no perspective, no vanishing point, the ground a level horizontal
> line across the whole width. Running the full width of the image, at exactly
> the same height from the ground along its whole length, is a LOW DULL-RED
> BRICK WALL about chest height on a seated person, drawn with visible
> rectangular brick courses — this wall must touch both the left and the right
> edge of the image and must not change height or material anywhere. Behind
> the wall, a row of small shopfronts with closed metal roller shutters and
> plain striped awnings, and two plane trees rising above the wall with
> foliage drawn as chunky flat blocks of jade green. In front of the wall, on
> the pavement, three groups spaced far apart: LEFT-OF-CENTRE, two office
> workers in white shirts with lanyards and suit jackets over the backs of
> their stools playing xiangqi across a small folding table, a briefcase on
> the ground; CENTRE-RIGHT, a young person sitting cross-legged on the ground
> against the wall with an open laptop on their knees, the screen a plain pale
> rectangle with a few coloured blocks and no readable detail, a drink can
> beside them; RIGHT-OF-CENTRE, a low concrete xiangqi table with a board
> marked on it and two empty red plastic stools, nobody sitting there, one
> enamel thermos on the table. IMPORTANT: the far left 120 pixels and the far
> right 120 pixels of the image contain nothing but the brick wall, the
> pavement and the sky — no people, no furniture, no trees, no lamp posts, no
> objects of any kind in those margins. Strictly limited palette: ink black
> #1b1b2b, lavender #e6e6fa sky, rice-paper cream #f4ecd8, cinnabar red
> #e23b2e, deep blue #3b5bdb, jade green #2f9e6b, brass #c08a3e, straw
> #d9b96a, copper #b06a3b, grey #5a5a74. The sky is flat lavender #e6e6fa with
> nothing in it. All figures are bold flat shapes with a dark outline, seen
> from the side, faces completely blank with no eyes and no mouths. No text,
> no signage, no lettering, no Chinese characters, no numbers, no watermark.
> Strictly side-on elevation, like a 2D platformer stage, no perspective.

If half A is ever redrawn too, give it the same two clauses: the wall runs the
full width at one height, and the outer 120px of both edges are empty.


---

## Halves C and D — because the strip is still shorter than the screen

The join is fixed, but on a wide screen the loop is still visible, and the
arithmetic says why. The strip is 2048x379, so its aspect is 5.4:1. The band
is 34vh tall - about 306px on a 900px screen - so the strip is *drawn* only
1654px wide. A 1920px screen is wider than that, so the strip repeats within
a single screenful: the men in the singlets are at the left edge AND the right
edge at the same time. No amount of smoothing fixes that; the strip simply has
to be longer than the screen.

| Halves | Strip | Drawn width at a 306px band | Verdict on a 1920 screen |
|---|---|---|---|
| A + B | 2048 | 1654 | repeat visible on screen |
| A + B + C | 3072 | 2480 | fixed |
| A + B + C + D | 4096 | 3307 | comfortable |

So **one more picture fixes it** and two make it comfortable. Both follow half
B exactly: the same low dull-red brick wall running the full width at one
height, touching both edges, and the outer 120px of each edge empty.

### Half C

> Wide landscape pixel art illustration in the style of a 16-bit
> side-scrolling game background, drawn on a coarse pixel grid and upscaled
> with nearest-neighbour: hard square pixels clearly visible, absolutely no
> anti-aliasing, no gradients, no blur, no soft shadows. A strictly side-on
> elevation view of a Chinese city pavement, present day, like a 2D platformer
> stage: no perspective, no vanishing point, the ground a level horizontal
> line across the whole width. Running the full width of the image, at exactly
> the same height from the ground along its whole length, is a LOW DULL-RED
> BRICK WALL about chest height on a seated person, drawn with visible
> rectangular brick courses - the wall touches both the left and the right
> edge and never changes height or material. Behind the wall, two plane trees
> with foliage drawn as chunky flat blocks of jade green, and a plain low
> building with closed roller shutters. In front of the wall, on the pavement,
> three groups spaced far apart with plain empty pavement between them:
> LEFT-OF-CENTRE, an elderly man in a loose shirt playing xiangqi across a
> stone table against a young woman in a denim jacket, with a round domed
> bamboo BIRDCAGE hanging from the tree branch above them. CENTRE, a street
> food cart with a striped canopy standing idle, its vendor in an apron
> sitting on a crate playing a board balanced on an upturned box against a
> customer still holding a paper cup. RIGHT-OF-CENTRE, a board set on the top
> of the low wall with four people standing around it - two playing, two
> leaning in to watch, one of them crouching to see better. IMPORTANT: the far
> left 120 pixels and the far right 120 pixels contain nothing but the brick
> wall, the pavement and the sky - no people, no furniture, no trees, no
> objects at all in those margins. Strictly limited palette: ink black
> #1b1b2b, lavender #e6e6fa sky, rice-paper cream #f4ecd8, cinnabar red
> #e23b2e, deep blue #3b5bdb, jade green #2f9e6b, brass #c08a3e, straw
> #d9b96a, copper #b06a3b, grey #5a5a74. The sky is flat lavender #e6e6fa with
> nothing in it. All figures are bold flat shapes with a dark outline, seen
> from the side, faces completely blank with no eyes and no mouths. No text,
> no signage, no lettering, no Chinese characters, no numbers, no watermark.
> Strictly side-on elevation, like a 2D platformer stage, no perspective.

### Half D

> Wide landscape pixel art illustration in the style of a 16-bit
> side-scrolling game background, drawn on a coarse pixel grid and upscaled
> with nearest-neighbour: hard square pixels clearly visible, absolutely no
> anti-aliasing, no gradients, no blur, no soft shadows. A strictly side-on
> elevation view of a Chinese city pavement, present day, like a 2D platformer
> stage: no perspective, no vanishing point, the ground a level horizontal
> line across the whole width. Running the full width of the image, at exactly
> the same height from the ground along its whole length, is a LOW DULL-RED
> BRICK WALL about chest height on a seated person, drawn with visible
> rectangular brick courses - the wall touches both the left and the right
> edge and never changes height or material. Behind the wall, three plane
> trees with foliage drawn as chunky flat blocks of jade green and a long
> hedge. In front of the wall, on the pavement, three groups spaced far apart
> with plain empty pavement between them: LEFT-OF-CENTRE, a school child in a
> white and blue tracksuit uniform with a backpack still on, sitting on a red
> plastic stool playing xiangqi against a white-haired man across a stone
> table. CENTRE, a street sweeper in a high-visibility orange vest resting
> beside his handcart and broom, playing a board laid on the cart's lid
> against a man in a flat cap. RIGHT-OF-CENTRE, a grandmother on a folding
> chair playing against two small children who share the stool opposite her
> and are both leaning over the board. IMPORTANT: the far left 120 pixels and
> the far right 120 pixels contain nothing but the brick wall, the pavement
> and the sky - no people, no furniture, no trees, no objects at all in those
> margins. Strictly limited palette: ink black #1b1b2b, lavender #e6e6fa sky,
> rice-paper cream #f4ecd8, cinnabar red #e23b2e, deep blue #3b5bdb, jade
> green #2f9e6b, brass #c08a3e, straw #d9b96a, copper #b06a3b, grey #5a5a74.
> The sky is flat lavender #e6e6fa with nothing in it. All figures are bold
> flat shapes with a dark outline, seen from the side, faces completely blank
> with no eyes and no mouths. No text, no signage, no lettering, no Chinese
> characters, no numbers, no watermark. Strictly side-on elevation, like a 2D
> platformer stage, no perspective.
