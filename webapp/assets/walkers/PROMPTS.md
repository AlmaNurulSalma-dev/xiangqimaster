# Walkers — the loading screen parade

Eight people on their way to the board, walking left to right across the
loading screen while the bar fills. One appears every 12.5% of progress, so the
crowd arriving **is** the progress bar; by the time the app is ready, all eight
are on screen.

These are **not** the roster portraits. Those are 128×128 busts with no legs,
seen while you choose an opponent. These are full-body side-view walk sprites,
a different crop and a different job: they are nobody in particular, just the
park filling up. Keep them anonymous — if one reads as "that's The Retiree",
the roster loses its surprise two seconds later.

## What has to be generated

Eight characters × **2 frames** = 16 images.

The two frames are the **contact** pose and the **passing** pose, alternating
about every 180 ms. Frame A has the legs open in a scissor, both feet down,
the body at its lowest. Frame B has the legs close together, one heel lifted,
the body at its highest. The step reads as a step, and the slight hitch is
correct for 16-bit pixel art — a smooth gait would look wrong next to the rest
of the app. If you want it smoother later, add the two mirrored contact poses
and play contact-passing-contact-passing; do not bother unless the two-frame
version looks stiff on screen.

> **This was not the first design, and the first one failed.** Frame B
> originally asked for the mirrored contact pose — right leg forward instead of
> left. In a strict side profile that is very nearly the SAME PICTURE: the two
> legs trade places but the silhouette barely moves, and because every
> character's props are pinned to named hands, the arm swing cannot change
> either. All eight generated B frames came back as pixel-for-pixel duplicates
> of their A frames — identical bounding boxes, identical foot spread, under
> 0.1% of pixels differing by more than compression noise. The model was not
> disobeying; the prompt was asking for something unobservable. Contact against
> passing is the fix, and it has the side benefit that left and right never
> enter into it.

Everything else about the two frames must be **identical**: same character,
same clothes, same colours, same props in the same hands, same distance from
the bottom edge. Only the legs and the height of the body change. Generate
frame A first, then paste frame A's own prompt again with the frame-B pose
block swapped in, and attach frame A as a reference image if the tool allows
it.

---

## The style block — prepend to EVERY request, unchanged

> Pixel art walking character sprite in the style of a 16-bit side-scrolling
> game. Rendered as if drawn on a 48×48 pixel grid and then upscaled with
> nearest-neighbour: hard square pixels clearly visible, absolutely no
> anti-aliasing, no gradients, no blur, no soft shadows, no outline glow.
> **Full body, head to feet, strict side view in profile, facing to the
> viewer's RIGHT, walking.** True profile, as flat as a silhouette: exactly
> ONE eye and ONE ear visible, the nose in outline against the background, the
> far shoulder completely hidden behind the near one, the far arm hidden behind
> the torso except where it swings past it, and the chest NOT facing the
> viewer. Never a three-quarter view, never any part of the far side of the
> body showing past the near side. The figure stands on an invisible ground line at
> the very bottom of the image, both feet at or just above that line, and fills
> about 85% of the image height with a small even margin of empty space above
> the head and on both sides. Flat lighting from the front, no cast shadow on
> the ground.
>
> Strictly limited palette — use only these colours: ink black #1b1b2b,
> obsidian #12121c, rice-paper cream #f4ecd8, cinnabar red #e23b2e, deep blue
> #3b5bdb, jade green #2f9e6b, brass #c08a3e, gold #e8c25a, straw #d9b96a,
> copper #b06a3b, white #ffffff.
>
> The background must be **one completely flat solid magenta #ff00ff**, filling
> every pixel that is not the character. No scenery, no ground, no objects, no
> furniture, no shadow, no texture, no border, no frame, no vignette. Magenta
> must appear nowhere on the character itself.
>
> No lettering, no numbers, no Chinese characters, no signage, no logos, no
> signature, no watermark anywhere in the image. Any pattern on clothing or
> objects must be abstract geometry only.
>
> Setting and register: an ordinary Chinese city park or pavement, present day.
> Ordinary people, warm and affectionate, never a caricature and never a
> costume — no imperial robes, no kung-fu outfits, no conical hats.
>
> ABSOLUTELY NOT IN THIS IMAGE: no cast shadow, no shadow ellipse, blob or
> smear under or behind the feet, no horizontal ground line, no floor, no
> pavement, no platform, no horizon. The area underneath the feet and all
> around them must be exactly the same flat magenta as the rest of the
> background, right up to the soles of the shoes. Exactly ONE complete figure
> in the image: one head, two arms, two legs, and nothing else — no second
> figure, no spare or detached pair of legs, no extra limb, no duplicate of
> any body part anywhere in the picture, however small or far from the
> character. This is ONE SINGLE PICTURE of ONE character, not a sprite sheet,
> not a strip, not a row of poses, not an animation sequence, not a
> before-and-after comparison.

**Why magenta.** The generator will not give you clean transparency. A flat
colour that appears nowhere else in the palette keys out perfectly in one line
of Pillow. Say "#ff00ff" literally; "transparent background" produces a white
one about half the time.

---

## The two pose blocks

Paste exactly one of these after the character block.

**FRAME A — contact pose, legs open**

> POSE: mid-stride with the LEFT leg forward and the RIGHT leg trailing behind,
> both feet touching the ground line, legs clearly apart in an open scissor
> shape. The right arm swings forward, the left arm swings back. The body is at
> its lowest point of the walk. Head level, eyes looking ahead to the right.

**FRAME B — passing pose, legs together**

> POSE: the PASSING moment of the same walk, between two steps. The two legs
> OVERLAP each other: seen from the side, the near leg passes directly IN
> FRONT of the far leg and hides almost all of it, so the two legs read as a
> single column with at most a thin sliver of the far leg showing at the
> ankle. No gap of background between them at any height. The back foot is
> flat on the ground line
> carrying the weight, and the other foot is swinging past it with the heel
> lifted and only the toe brushing the ground. This is the opposite of an open
> stride — the legs must look closed, not scissored. The body is at its HIGHEST
> point of the walk, so the head and shoulders sit slightly higher than they
> do when the legs are open, but the standing foot stays on the same ground
> line at the very bottom of the image. Arms hanging close to the body. Head
> level, eyes looking ahead to the right. The character, the clothing, the
> colours, the props and the overall size must match the attached reference
> picture exactly; only the legs and the height of the body differ from it.
> IMPORTANT: the reference picture shows this person mid-stride with the legs
> wide apart. Do NOT copy that stance. Copy the person from it — the face, the
> clothes, the colours, the props, the size — and draw them in the different
> moment described above, with the legs closed and nearly touching. If the
> legs in your picture are as far apart as in the reference, it is wrong.
> TEST before you finish: the widest patch of background between the two legs
> must be narrower than one tenth of the figure's width. Halfway between the
> reference stride and a closed stance is still wrong — if you can see the
> shape of two separate legs with daylight between them, close them further.

If a character carries something in a fixed hand (a birdcage, a stool), say so
again in the pose block: *"the right hand keeps holding the birdcage in both
frames; only the legs and the body height change."* Models drop props between
frames otherwise. Note that this is also why the arms cannot carry the
animation: almost every hand here is already occupied, so the legs are the only
thing left to move, which is exactly why the two poses must differ at the legs
as plainly as possible.

---

## The eight characters

Each block goes **after** the style block and **before** a pose block. Each
person carries two things: one prop from Chinese park life, and one thing that
says they are going to play xiangqi. The second is what ties the parade to the
app; the first is what makes them a person. Both must be large and high
contrast — these are drawn about 56 px tall on screen, so a detail smaller than
a hand will not survive.

### 1. `boy.png` — the boy, about eight

> CHARACTER: a Chinese boy of about eight, small and wiry, walking with the
> bouncy over-eager stride of a child who is ahead of the adult behind him. He
> wears a bright cinnabar red short-sleeved t-shirt, dark blue knee-length
> shorts, white socks pulled up and simple white trainers. His black hair is a
> short blunt bowl cut. A red cloth scarf is knotted at his throat.
> PROPS: in his left hand he holds a skipping rope, its wooden handles clear
> and the slack of the rope hanging in a visible loop below his hand, trailing
> near the ground. Under his right arm he carries a rolled-up cloth xiangqi
> board, rolled into a tube about as long as his forearm, straw-coloured, with
> a red tie around the middle.

### 2. `girl.png` — the girl, about eight

> CHARACTER: a Chinese girl of about eight, the same height as the boy, walking
> briskly with her chin up. She wears a jade green t-shirt, a deep blue pleated
> skirt over dark leggings, and white trainers. Her black hair is in two short
> pigtails tied with gold bands, which lift slightly as she walks.
> PROPS: in her raised right hand she holds a jianzi — the Chinese kicking
> shuttlecock — a small weighted disc with a bold spray of bright feathers on
> top, held up beside her head where it reads clearly. On her left shoulder
> hangs a small drawstring cloth pouch, round and heavy at the bottom with
> xiangqi pieces, its cord crossing her chest.

### 3. `teen.png` — the teenager

> CHARACTER: a Chinese teenager of about sixteen, lanky, shoulders a little
> slouched, walking with an unhurried scuff. He wears the classic school
> tracksuit: a loose white and deep blue zip jacket with a straight colour-block
> stripe down each sleeve, matching tracksuit trousers, and white slide sandals
> worn over white socks.
> PROPS: in his near hand, held up beside his chin and seen edge-on from the
> side, is a flat black rectangular smartphone he is glancing down at — his
> shoulders stay square to the side, he only lowers his eyes, with large over-ear headphones
> pushed down around his neck, the band clear in profile. Under his right arm,
> clamped against his ribs, is a folding wooden xiangqi board closed like a
> briefcase, its hinge line visible down the middle.

### 4. `twenties.png` — the one in their twenties

> CHARACTER: a Chinese woman in her mid-twenties on her way home from an office,
> walking quickly and upright. She wears a plain white short-sleeved blouse, a
> deep blue A-line skirt to the knee, and flat cream canvas shoes. Her black
> hair is tied in a high ponytail that swings behind her.
> PROPS: in her right hand she carries a tall clear-sided milk tea cup with a
> domed lid, a fat straw standing up out of it and round tapioca pearls as a
> dark band in the bottom third of the cup. Over her left shoulder is a large
> flat canvas tote bag, and standing proud out of the top of the tote is the
> corner of a folding xiangqi board.

### 5. `thirties.png` — the one in their thirties

> CHARACTER: a Chinese man in his mid-thirties, solid and relaxed, the classic
> summer-evening neighbourhood uncle, walking with an easy roll. He wears a
> white ribbed sleeveless vest, the singlet known as a wife-beater, over loose
> dark blue knee-length shorts, with brown plastic slide sandals on bare feet.
> He is slightly sunburnt on the shoulders.
> PROPS: balanced on his right shoulder, held steady by his right hand, is a
> folded red plastic park stool, its four legs clear against the sky. In his
> left hand, down at his side, he carries a battered brass-coloured vacuum
> thermos with a strap. A single unlit cigarette is tucked behind his right ear.

### 6. `forties.png` — the one in their forties

> CHARACTER: a Chinese woman in her forties, broad-shouldered and purposeful,
> a shopkeeper who has stepped out from behind the counter, walking with a
> determined forward lean. She wears a copper-brown work apron over a jade
> green short-sleeved shirt, the apron ties visible at her waist, dark blue
> trousers rolled once at the ankle, and flat dark shoes. Her black hair is cut
> short and practical.
> PROPS: in her left hand she carries a shallow open wooden tray, held out to
> her side at hip height and tilted towards the viewer just enough to show the
> xiangqi pieces lying in it as a layer of round discs, red and black, clearly
> circular. The tray is beside her, not across her body, and it must not force
> her torso to turn towards the viewer. Her right hand holds a folded
> newspaper rolled into a tube, tucked against her side.

### 7. `grandpa.png` — the grandfather

> CHARACTER: a Chinese man in his seventies, thin and straight-backed, walking
> slowly and evenly with small steps. He wears a loose pale cream short-sleeved
> buttoned shirt tucked into high dark blue trousers belted above the waist,
> and flat brown cloth shoes. He is bald on top with short white hair at the
> sides and wears small round spectacles.
> PROPS: in his right hand, carried out to the side at hip height, is a round
> domed bamboo birdcage with clearly drawn vertical bars, a hook handle on top
> and a small dark bird on the perch inside — this is the silhouette that must
> read first. Under his left arm he carries a flat wooden xiangqi board like a
> tray.

### 8. `grandma.png` — the grandmother

> CHARACTER: a Chinese woman in her seventies, short and sturdy, walking with a
> brisk confident bounce, mid-conversation with someone off-screen. She wears a
> bright cinnabar red short-sleeved dance top with a straight gold trim band at
> the hem, loose black trousers, and white trainers. Her grey hair is pinned up
> in a neat bun.
> PROPS: in her raised right hand she holds a large open circular folding dance
> fan, the kind used in public square dancing, bright red with a gold rim, open
> wide and held up beside her shoulder where it is the biggest shape in the
> sprite. Clipped at her left hip is a small rectangular portable loudspeaker
> with a short aerial and a round grille.

---

## Turning the generated images into sprites

Use the script; it carries three corrections that were measured on real
generator output, and all three are easy to get wrong by hand:

```powershell
C:\Users\kinet\xiangqi-venv\Scripts\python.exe -m scripts.make_walker_sprites --src <folder-of-generated-frames> --out webapp/assets/walkers
```

It expects `<src>/<name>_a.png` and `<src>/<name>_b.png` for the eight names in
the headings above, and writes sprites 96 px tall to `--out`.

**The background is not `#ff00ff`.** Measured across sixteen generated files it
ran from `#e910cb` to `#fb08f2`, and varied within each image. A literal test
for `#ff00ff` (`r>200, g<70, b>200`) left between 2,400 and 44,000 background
pixels behind — a magenta fringe around every sprite, worst on `grandpa_b`. The
script tests the shape of the colour instead: red and blue both high, green far
below both. That leaves under 15 stray pixels per sprite.

**The generator draws a shadow and a ground line anyway.** Every frame in the
first batch had one, despite the prompt forbidding it — which is why the style
block now carries an explicit ABSOLUTELY NOT list as well. Left in, the feet
float above the backdrop's pavement by the height of the shadow, breaking the
one contract the backdrop has. The script detects it by two signals together,
because neither alone works: the shadow is 1.8x to 5x wider than the body, and
it is almost entirely near-black while the shoes above it carry white
highlights.

**Both frames need one crop box and one scale factor.** Converting each frame
alone and resizing it to a fixed height rescales the character whenever the two
bounding boxes differ — and here they differ by design, because the body rides
higher in the passing frame. Done separately, the character grows and shrinks
twice a second.

File names are `<character>_a.png` and `<character>_b.png` — `boy_a.png`,
`boy_b.png`, and so on.

### Check the pair before accepting it

Open frame A and frame B at the same size and flip between them.

**First, confirm they are different pictures at all.** In the first batch all
eight B frames came back as duplicates of their A frames — identical bounding
boxes, identical foot spread, under 0.1% of pixels differing by more than
compression noise. It is not obvious by eye, because the two frames of a walk
cycle are meant to look similar. Compare numbers, not thumbnails: if the
figure's bounding box is identical to the pixel in both frames, frame B was
never drawn.

Then: the head must not jump, the props must not move hands or change shape,
and the colours must not drift. The legs and the height of the body are the
only things allowed to differ. The script prints the width of each sprite's
bottom row — two feet is a small number; a number near the full sprite width
means a shadow survived.

## The street they walk along

**Superseded.** `street.png` and `loadscene.png` are gone: one picture replaced
both (see *One picture instead of two*, below). This section is kept because it
is where the scale lesson is recorded, and because the scene style block it
defines is still used.

Eight people walking in a void looks like a sprite sheet, not a place. They
need a pavement under them and something behind it.

This is **one wide strip**, in the same shape as the existing
`webapp/assets/landing/park.png` (3074×378, roughly 8:1). That shape is not
decoration: the loader is a wide band across the middle of the screen, the
walkers cross it left to right, and a tall image would be cropped to this
anyway.

### The three rules that matter more than the art

**1. Scale is the contract, and it is the one that was got wrong.** The first
version of this prompt asked for a whole street in one strip — pavement, hedge,
a row of plane trees, four-storey buildings and sky — and said nothing about how
big a person would be in it. What came back was a good picture at the wrong
scale: measured against its own street lamp, a person standing on that pavement
would have been about 16% of the image height, while the walkers render at 85%
of the strip. Composited, the walkers stood taller than the buildings. Nothing
about the picture was wrong except that it was drawn from five times too far
away, and no crop fixes that — cropping to the walkers' scale left a band of
paving and a green smear, because at that scale nothing else in the scene fits.

So the prompt must state the scale in the only terms that can be checked:
**an adult standing on the pavement would be about 80% of the image height.**
That decides the rest of the composition by itself. The street lamp runs off
the top of the frame. The trees are trunks, their canopies cut off. The
buildings are not in the picture at all. What is left is the eye-level band a
walking figure actually passes: paving, a kerb, a hedge, the back of a bench.

**2. The ground line.** One dead-level horizontal pavement, its top edge — the
line the feet touch — at **70% of the way down the image**, so the bottom 30%
is paving for the walkers to stand on. (An earlier draft said 62%. That number
was written before anything was generated and before the walkers' own height in
the strip was fixed; it was not measured against either.) If the generated
scene puts the line somewhere else, crop the top to move it, never scale.

**3. It must be quiet.** This is the backdrop to a loading bar, a title and
eight moving figures. Everything the eye should catch is in front of it. A
scene with strong colour, busy detail or hard contrast will fight all of them
and win. Ask for muted and low contrast on purpose — if it looks slightly too
plain on its own, it is correct in place.

### The style block for the scene

The walkers' style block cannot be reused whole: most of it is about a figure
in profile with one eye showing, and its background rule asks for flat magenta,
which would give you a magenta sky. What carries over is the rendering, the
palette and the ban on lettering. This is that much of it, and nothing else.

> SCENE STYLE: Pixel art in the style of a 16-bit side-scrolling game.
> Rendered as if drawn on a coarse pixel grid and then upscaled with
> nearest-neighbour: hard square pixels clearly visible, absolutely no
> anti-aliasing, no gradients, no blur, no soft shadows, no outline glow.
>
> Strictly limited palette — use only these colours: ink black #1b1b2b,
> obsidian #12121c, rice-paper cream #f4ecd8, cinnabar red #e23b2e, deep blue
> #3b5bdb, jade green #2f9e6b, brass #c08a3e, gold #e8c25a, straw #d9b96a,
> copper #b06a3b, white #ffffff. Use the muted end of it: the cream, the
> straw, the jade and the ink. The cinnabar red and the gold are the walkers'
> colours and must barely appear here, if at all.
>
> No lettering, no numbers, no Chinese characters, no signage, no logos, no
> signature, no watermark anywhere in the image. Any pattern must be abstract
> geometry only.
>
> This image IS the background and is not keyed out afterwards, so there is no
> flat magenta anywhere in it, and no transparency: every pixel is scenery.

### The prompt — prepend the style block above, then this

This image is the background, so unlike the walkers it is NOT keyed out: there
is no magenta anywhere in it.

> SCENE, not a character, and NOT a wide view of a street. A very wide
> horizontal panoramic strip, aspect ratio 8:1, showing a close, eye-level
> slice of the pavement beside a small public park in an ordinary Chinese city,
> present day, seen straight on from the side like the backdrop of a
> side-scrolling game. Flat side-on elevation, no perspective vanishing point,
> no camera tilt, no horizon curvature.
>
> SCALE, the most important instruction here: the view is CLOSE. An adult
> person standing on this pavement would be about 80% of the image height. Draw
> everything at that scale. This means most of the scenery does not fit in the
> frame and must be cut off by the top edge, which is correct and intended.
>
> COMPOSITION IN HORIZONTAL BANDS, from the bottom of the image upward:
> — The bottom 30% is a flat paved footpath in pale warm grey, drawn as large
> square paving slabs with simple darker grout lines, perfectly level, running
> the full width with no steps, no slopes and no obstacles.
> — The line where that pavement begins, its top edge, must sit at exactly 70%
> of the image height measured from the top. This line must be perfectly
> horizontal and unbroken from the left edge to the right edge.
> — Above the pavement, a low kerb and then a neat clipped hedge in muted jade
> green, its top reaching roughly halfway up the image.
> — Behind the hedge, only the lower TRUNKS of plane trees, straight and bare,
> rising out of the frame: their canopies are above the top edge of the image
> and are not drawn at all. Between the trunks, a plain muted wall or a flat
> band of distant foliage, with no detail.
> — There is NO sky in this image, NO buildings, NO rooftops and NO horizon.
> The frame is filled from edge to edge by the pavement, the hedge and what is
> directly behind it. If you can see sky, the view is too far away.
>
> FURNITURE, sparse and spread far apart so the middle of the strip stays open,
> all drawn at the scale stated above: one or two plain park benches seen
> side-on, their seats at about knee height for a standing adult; one low
> concrete stone table with a flat top of the kind people play board games on;
> one or two large terracotta plant pots, each about shin height; and the
> BASE of one street lamp whose post runs straight off the top of the frame.
> Everything sits ON the pavement or just behind the kerb, and nothing stands
> in the centre of the image.
>
> MOOD AND CONTRAST: deliberately muted, low contrast, calm, slightly washed
> out, like a quiet weekday morning. This is a background that figures and text
> are drawn on top of, so no element should be bright, saturated or
> attention-grabbing. The pavement is the lightest area and must stay clean and
> uncluttered.
>
> ABSOLUTELY NOT IN THIS IMAGE: no people, no figures, no animals, no vehicles,
> no bicycles, no text, no numbers, no Chinese characters, no shop signs, no
> banners, no posters, no logos, no watermark, no border, no frame, no vignette,
> no foreground objects in front of the pavement, no rain, no snow, no fog.
>
> The strip must be seamless if repeated horizontally: the content at the far
> left edge continues naturally into the content at the far right edge, with no
> object cut in half at either edge and the pavement, kerb and hedge all meeting
> at exactly the same heights on both edges.
>
> Once more, because it decides everything else: this is a CLOSE eye-level
> view at human scale, not a view of a whole street. A standing adult would
> fill about 80% of the image height.

### Why no people in it

The walkers are the people. A background with painted figures in it makes the
parade read as part of the wallpaper, and the whole point is that the street
fills up while the app loads. It also drifts: generated background people come
out at a different size and style from the sprites and the mismatch is obvious
once they stand next to each other.

### Turning it into the backdrop file

```python
from PIL import Image
im = Image.open("generated_scene.png").convert("RGB")
w = round(im.width * 378 / im.height)
im.resize((w, 378), Image.BOX).quantize(colors=64).save(
    "webapp/assets/walkers/street.png", optimize=True)
```

Then check the contract: open `street.png`, measure where the pavement's top
edge actually falls, and confirm it is 70% of 378 ≈ **265 px** from the top. If
it is not, crop the TOP rather than scaling the whole strip — scaling moves the
walkers' feet off the paving and the parade starts floating.

Then check the scale, which is the failure that actually happened: composite one
walker sprite onto the strip at the height the CSS gives it
(`clamp(76px,15vh,132px)` against a strip of `clamp(96px,21vh,156px)`, so about
85% of the strip) and look at it beside the bench. If the walker is taller than
the bench's back by more than about three times, the scene is drawn from too far
away and no crop will save it.

---

## The scene behind the whole screen

**Superseded** by *One picture instead of two*, below. Kept for the composition
reasoning, which the replacement inherits.

The street strip alone left the top two thirds of the loading screen as flat
background colour. This is the picture that fills it: one image, behind the
bar and the text, with the street band drawn over its bottom edge.

It is a different job from the street, and two measurements decide its whole
composition.

**Where the text goes.** The title, the bar and the status line sit across the
centre, so the middle has to be close to empty sky. A scene with its subject in
the middle will fight the bar and lose.

**Where the street band is.** The band covers the bottom 21% of the screen, and
up to 25% on a short window. The first version of this prompt said "every shape
sits in the bottom third" and got exactly that — and in place **83% of its
content was hidden behind the street band.** Only the tip of the pagoda and the
crests of the hills were ever visible, which is why it looked like an empty
cream field. The picture was not the problem; it was drawn into the one strip
of the screen that is covered.

So the horizon belongs at about **55% of the image height**, and nothing that
matters goes below **75%** — that lower quarter is paid for by the street.

**And it is allowed to be red.** The first prompt said very muted, washed out,
nothing saturated, paler with distance, and the result contained *zero* warm
pixels, measured. That is a cream field with grey-blue shapes on it, and it
reads as cold and empty. One warm accent fixes it without costing the text:
a large pale red sun low in the sky and off to one side, and red walls on the
distant temple. Red is the app's own colour — it belongs here, as long as it
stays out of the centre band where the type is.

It is also seen from far away, which is why it can carry the things the street
cannot: the Great Wall running over hills, a pagoda, a temple roof. Those are
distant shapes here, not detail — and because they are distant, the scale
problem that sank the first street does not arise.

**It is cropped by `background-size:cover`**, so it must survive losing either
the sides or the top depending on the window. Nothing important goes near an
edge, and the horizon stays in the lower half so that what gets cropped is sky.

### The prompt — prepend the scene style block, then this

> SCENE, a distant landscape seen from far away. A wide landscape image, aspect
> ratio 16:9, of the Chinese countryside outside an old walled city, early
> morning, seen straight on with no perspective tilt, like the far background of
> a side-scrolling game.
>
> COMPOSITION, which matters more than the subject. Measured from the top of the
> image:
> — The top 45% is EMPTY SKY and nothing else.
> — The horizon — the line where the furthest hills meet the sky — sits at about
> 55% of the image height.
> — Between 55% and 75% is where EVERY shape in this picture lives: the hills,
> the wall, the pagoda, the roofs, the trees.
> — The bottom 25% is plain unbroken ground, one flat tone, with nothing drawn
> on it at all. Nothing of interest may appear in that bottom quarter — it is
> covered over in use, and anything put there is thrown away.
>
> IN THE BAND BETWEEN 55% AND 75%, from far to near, drawn as FLAT SILHOUETTES
> with almost no interior detail, reading as shapes and not as architecture:
> — Rolling hills, low and rounded, running the full width.
> — The Great Wall following the ridgeline of those hills, drawn as a simple
> crenellated line with two or three square watchtowers along it.
> — One pagoda tower, seven tiers, clearly the tallest thing in the picture,
> standing well off to one side and never in the middle.
> — A small walled temple compound with upturned eaves, its WALLS in muted
> cinnabar red — this is the one warm accent in the landscape and it belongs
> low and to one side.
> — A scattering of distant treetops as plain rounded blobs in muted jade.
>
> THE SUN: one large pale disc in soft cinnabar red, low in the sky, clearly off
> to one side and never in the middle, partly behind the hills. It is flat
> colour with no glow, no rays and no gradient, and it is pale enough to sit
> quietly behind text.
>
> MOOD AND CONTRAST: calm and hazy with distance, warm rather than cold — the
> sky is a warm cream that lifts towards the sun, not a grey wash. The far
> shapes are paler than the near ones. Keep the contrast low, because a loading
> bar and a line of text are drawn across the middle of this picture, but do NOT
> drain the colour out of it: the red sun and the red temple wall must be
> clearly red.
>
> ABSOLUTELY NOT IN THIS IMAGE: no people, no figures, no animals, no dragons,
> no vehicles, no pavement, no road, no street furniture, no foreground objects
> of any kind, no clouds, no birds, no text, no numbers, no Chinese characters,
> no signage, no banners, no logos, no watermark, no border, no frame, no
> vignette.
>
> Once more, because it decides everything else: the top 45% is EMPTY SKY, every
> shape sits between 55% and 75% of the image height, and the bottom quarter is
> plain empty ground.

## One picture instead of two

The scene and the street are two files in two styles, and it shows: measured,
the scene averages 0.141 saturation at lightness 219, the street 0.191 at 173.
One is pale haze, the other is flat and solid. No amount of tuning the seam
fixes that, because the seam is not the problem — having two pictures is.

This replaces both with a single full-screen scene that contains its own
pavement. The walkers then stand on ground that is part of the same drawing,
there is no join to disguise, and there is only one style because there is only
one picture.

### The number that makes it work

Everything here follows from one measurement. The walkers render at
`clamp(76px,15vh,132px)`. On a 640px-tall window that is 132px, so an adult is
about **21% of the screen height**. The scene must be drawn so that a person
standing on its pavement would be that tall — which means it is a CLOSE view:
two or three shopfronts across the whole width, not a row of twenty.

This is the same lesson as the first street, which was drawn five times too far
away, and it is worth stating why a found picture cannot be rescued by zooming
in. A reference image with people at 6.4% of its height needs 3.3x magnification
to reach 21%. At that zoom a 734px-wide source shows only 224 source pixels
across a 1000px screen — 4.5 screen pixels per source pixel, so the backdrop's
pixels end up four times the size of the walkers' own. The result is not a
stylish backdrop, it is a blurred one standing behind sharp sprites.

### Keeping the walkers readable

Not by fading them. The figures are eight-colour sprites and dimming one turns
it to mud; a character made less visible to make it stand out is backwards.
Instead the backdrop is washed towards the page colour behind them — the scene
at 86% opacity, and a sheet of the page colour at 16% over the street, laid
inside the strip so it covers the backdrop and not the people walking on it.
The sprites themselves are never touched.

### The street prompt — prepend the scene style block, then this

> SCENE, no people in it. A wide image, aspect ratio 16:9, of a street of old
> shophouses in a Chinese city, seen straight on from the side like the
> backdrop of a side-scrolling game. Flat side-on elevation, no perspective
> vanishing point, no vanishing lines, no camera tilt.
>
> SCALE, which decides everything else: this is a CLOSE view. An adult person
> standing on the pavement at the bottom would be about a fifth of the image
> height — roughly as tall as one storey of the buildings. Only TWO OR THREE
> shopfronts fit across the whole width. If you find yourself drawing a long
> row of small buildings, the view is too far away.
>
> COMPOSITION IN HORIZONTAL BANDS, measured from the top:
> — The top 8% is a sliver of plain sky, flat and empty.
> — From 8% to 30% is the upper storey of the shophouses: shuttered wooden
> windows in even rows, plain balcony rails, a tiled eave along the top.
> — From 30% to 55% is open and quiet: plain wall, a band of hanging red
> lanterns strung along the shopfronts, and a cloth awning or two. The loading
> bar and the title are drawn across this band, so keep it calm and free of
> busy detail.
> — From 55% to 78% is the shopfront itself at street level: open doorways as
> plain dark rectangles, a counter, stacked crates, two or three potted plants,
> a bicycle leaning against the wall.
> — The bottom 22% is a flat paved footpath in pale warm grey, large square
> slabs with simple darker grout lines, perfectly level, running the full width
> with no steps and no obstacles. Nothing stands on it — this is where the
> people walk.
>
> COLOUR: the shophouse fronts are muted cinnabar red with brass and straw
> details and ink-black timber; the lanterns are the same red. Keep it warm but
> HELD BACK — this is a background with figures and type in front of it, so no
> element may be brighter or more saturated than a walking figure would be.
>
> ABSOLUTELY NOT IN THIS IMAGE: no people, no figures, no animals, no vehicles,
> no text, no numbers, no Chinese characters, no shop signs, no banners, no
> posters, no brand marks or logos of any kind, no watermark, no border, no
> frame, no vignette. Shop signs must be drawn as BLANK coloured boards with
> nothing written on them.
>
> Once more: a CLOSE view, two or three shopfronts across the whole width, an
> adult would be a fifth of the image height, and the bottom 22% is empty
> pavement.

### Turning it into the file

```python
from PIL import Image
im = Image.open("generated_scene.png").convert("RGB")
im = im.resize((1920, round(1920 * im.height / im.width)), Image.BOX)
im.quantize(colors=64).save("webapp/assets/walkers/loadstreet.png", optimize=True)
```

Then check the scale the way the street was checked: composite one walker
sprite at 21% of the image height and stand it on the pavement. If its head
reaches past the first-floor windows, the scene is drawn too close; if it does
not reach the top of the shopfront doorway, too far.

When this file exists the wiring is small: the loading screen stops painting
`street.png` into the strip and points `.loadscene` at this instead, with the
strip left as the invisible lane the sprites walk along.

---

### The dragon### The dragon

A dragon crosses the sky once while the loading bar fills, above the title,
while the walkers cross the pavement below. The two are deliberately not an
either/or: the walkers are the claim this project rests on — *everybody plays
this game* — and the dragon is the spectacle. Put on different depths, one high
and slow, one low and near, they read as one scene with distance in it. A
dragon alone in an empty sky would feel emptier, not grander.

It flies in the band ABOVE the title, enters at 8% of the loading and is gone
by 82% — before the bar finishes, so that the thing which marks "ready" is
still the pavement emptying.

**One frame, not two.** A serpentine body that undulates properly needs several
frames, and keeping a character identical across frames is exactly what cost
this project the most generate attempts: all eight walkers' B frames came back
as duplicates the first time round. At sky distance a single frame carried on a
slow vertical sway reads as flight perfectly well. If it ever looks stiff, the
cheap next step is a second frame that differs ONLY in the wings, nothing else.

It is a sprite, not scenery, so it is keyed out like the walkers: flat magenta
background, nothing else.

#### The prompt — complete on its own

The walkers' style block is not prepended here. Most of it describes a human
figure in strict profile with one eye showing, which would only confuse a
four-legged serpent; what it contributes — the pixel rendering, the palette,
the magenta key and the ban on lettering — is written into the block below
instead.

> A Chinese dragon in flight, seen from the side, facing and moving to the
> viewer's RIGHT. One single long serpentine creature filling a wide image:
> a long snake-like body held in two or three shallow S-curves, four short legs
> with clawed feet tucked up beneath it, a horned deer-like head with whiskers
> trailing back, a mane and a fringe running along its spine, and a tapering
> tail. It is flying level, not rearing, not coiled into a circle, not seen from
> below.
>
> Drawn in flat cinnabar red #e23b2e for the body with gold #e8c25a along the
> mane, the whiskers, the horns and the claws, outlined in ink black #1b1b2b.
> Hard square pixels, no anti-aliasing, no gradients, no glow, no fire, no
> smoke, no clouds and no sparkles anywhere.
>
> The whole creature fits inside the image with a small even margin all round,
> and the image is WIDE — about four times as wide as it is tall — because the
> body is long and nearly horizontal.
>
> The background must be one completely flat solid magenta #ff00ff filling every
> pixel that is not the dragon. No scenery, no ground, no shadow, no texture, no
> border. Magenta must appear nowhere on the dragon itself.
>
> No lettering, no numbers, no Chinese characters, no signature, no watermark.
> Exactly ONE dragon in the picture: one head, one body, one tail, and nothing
> else — not a sprite sheet, not a row of poses, not a pattern.

#### Turning it into the file

The same key-out as the walkers, since the background is the same magenta —
see `scripts/` for the converter, or the snippet in this file. Save it as
`webapp/assets/walkers/dragon.png`. Nothing else has to change: the loading
screen already looks for that path and simply does not draw a dragon when the
file is absent.

### Turning it into the file

```python
from PIL import Image
im = Image.open("generated_scene.png").convert("RGB")
im = im.resize((1920, round(1920 * im.height / im.width)), Image.BOX)
im.quantize(colors=64).save("webapp/assets/walkers/loadscene.png", optimize=True)
```

Then check the three things that decide whether it works, by measuring rather
than by looking:

1. The middle band really is empty, so the type has somewhere to sit.
2. The horizon is near 55%, NOT near 66%. Find the first row that is not sky
   and divide by the height.
3. At least some pixels are warm (`r > g+25 and r > b+25`). The first attempt
   scored exactly zero, which is how a picture ends up reading as a blank field.

And the one that caught the first version out: multiply the height by 0.75 and
ask what fraction of the picture's content falls below that line. If it is more
than about a fifth, the scene is drawn into the strip the street band covers,
and no amount of redrawing the shapes will make it visible.

---

