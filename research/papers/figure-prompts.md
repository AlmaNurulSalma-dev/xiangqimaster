# Figure prompts for `implementable-ideas.docx`

> **Superseded for F1 to F4.** These four are now drawn by
> `scripts/make_figures.py` and appear in `research/papers/implementable-ideas.pdf`.
> The prompts are kept because they record what each figure has to show, and
> because they are the reference for any future illustration that genuinely
> suits an image model. They are no longer how these four get made. The reason
> is recorded in section 10 of the document: the generated F1 came back as five
> empty rectangles, which is what the prompt asked for, because the prompts
> forbid text and a box-and-arrow diagram carries its meaning in its labels.

Four schematic diagrams to be generated with an image model, plus two figures
that **must not** be generated that way. Table 9 of the document records where
each one is placed.

Each prompt below is written to be pasted whole, with nothing added. They are
long on purpose: image models drift toward decoration unless the style, the
geometry and the prohibitions are all stated explicitly. Every prompt has the
same five parts, in the same order, so they can be edited consistently:

1. what kind of picture it is,
2. the canvas and the margins,
3. the geometry, element by element, with positions,
4. the empty areas to reserve for labels,
5. what must not appear, text included.

---

## How to use these

**Generate with no text in the image.** Every prompt forbids lettering, and the
labels are listed separately for you to add in Word with text boxes. Image
models still garble words and numbers, and a label added in Word matches the
body font, which looks better than any generated lettering.

**Expect to run each prompt two or three times** and keep the cleanest result.
If a result is cluttered, append this one line rather than describing more
detail, which makes it worse:

> Simplify. Fewer elements, thinner lines, more white space, no decoration.

If a result adds text anyway, append:

> The image must contain absolutely no characters of any kind. Remove all text.

**Ask for PNG at the largest size offered**, then crop in Word. Do not resize
down before inserting; Word handles that, and a downscaled file cannot be
recovered.

---

## The rule that decides which route a figure takes

A **schematic** shows a structure: boxes, arrows, a relationship. It reports no
measurement, so drawing it with an image model is honest.

A **chart** shows data. An image model will invent plausible-looking curves, and
a reader cannot tell an invented curve from a measured one. This project's
argument is that results get reported as stronger than the evidence supports, so
a drawn curve presented as data would undermine the argument it illustrates. F5
and F6 are charts. They get plotted from files, or they do not get made.

---

## F1. The shared apparatus

Goes in section 4. Carries the claim that the decision function is the only
variable across the four arms.

```
Create a clean, minimal schematic diagram in the visual style of a technical
figure from a machine learning conference paper such as NeurIPS or ICML.
Flat two-dimensional vector illustration. Pure white background. All outlines
thin, uniform in weight, and pure black. Fills restricted to white and a
single light grey. The overall impression should be austere and diagrammatic,
like a figure drawn in Illustrator by a researcher, not an infographic and
not a marketing graphic.

Canvas: landscape, aspect ratio 16:9, with generous empty white margins on
all four sides, at least one tenth of the image width on the left and right
and one eighth of the image height at the top and bottom. Nothing may touch
or approach the edge of the image.

Composition: three columns, read left to right, vertically centred as a group.

Left column, occupying roughly the leftmost fifth of the usable width: one
single tall rectangle with square corners, filled light grey with a thin
black outline. Its height spans about half of the usable image height. It is
vertically centred.

Middle column, in the horizontal centre of the image: four small rectangles
of identical size, with square corners, stacked in a single vertical line
with even gaps between them. Each is filled plain white with a thin black
outline. Each is roughly one quarter as tall as the tall rectangle on the
left and about one and a half times wider than it is tall. The gaps between
consecutive rectangles are equal and are about one third of the height of a
single rectangle. The stack as a whole is vertically centred and its total
height is about the same as the height of the tall left rectangle.

Right column, occupying roughly the rightmost fifth of the usable width: one
single tall rectangle, identical in size, fill and outline to the left one,
also vertically centred.

Connectors: eight arrows in total, all thin, pure black, straight, with small
simple triangular heads and no tails, no curves and no elbows.

Four arrows fan out from the right-hand edge of the left tall rectangle, one
to the left-hand edge of each of the four middle rectangles. They all start
from points on the left rectangle's right edge and spread outward, so they
form a symmetrical fan. The topmost and bottommost arrows are therefore
slightly diagonal; the two inner arrows are close to horizontal.

Four arrows converge from the right-hand edge of each of the four middle
rectangles to the left-hand edge of the right tall rectangle, mirroring the
fan on the left so that the whole figure is left to right symmetric.

Reserved empty space: leave a clear, completely empty horizontal band of
white space directly above the stack of four rectangles, at least as tall as
one of those rectangles, spanning the full width of the middle column. Leave
an identical empty band directly below the stack. These bands must contain
nothing at all. Also leave empty white space directly beneath the left
rectangle and beneath the right rectangle, about one third of their height.

Do not include: any text, letters, numerals, labels, captions, legends,
titles, axis marks or watermarks anywhere in the image. No gradients, no drop
shadows, no glow, no three dimensional extrusion, no perspective, no
isometric projection, no rounded corners, no colour other than black, white
and one light grey, no icons, no pictograms, no chess pieces, no chess board,
no human figures, no computer or server illustrations, no brain or neural
network imagery, no clip art, no textures, no paper or canvas effect, no
border or frame around the image, no grid lines and no background pattern.
```

**Labels to add in Word.** Left rectangle: `Shared environment`, with
`board representation · action space · network architecture` beneath it in
smaller type. The four middle rectangles, top to bottom: `Adversarial search`,
`Imitation of human play`, `Self-play reinforcement learning`,
`Search guided by a learned network`. Right rectangle: `Shared evaluation
league`, with `colour-balanced · randomised openings` beneath. In the empty band
above the stack, `Random player (floor)`. In the empty band below,
`Pikafish engine (ceiling)`.

**Caption.** *Figure 1. All four paradigms are implemented over one shared
environment and evaluated in one league, so the decision function is the only
component that changes between arms.*

---

## F2. What transferred from what

Goes in section 9.1. The most valuable of the four, because the confusion it
removes has already produced one wrong claim in this project.

```
Create a clean, minimal schematic diagram in the visual style of a technical
figure from a machine learning conference paper. Flat two-dimensional vector
illustration. Pure white background. All outlines thin, uniform and pure
black. Fills restricted to white, a medium grey and a darker grey. Austere
and diagrammatic, not an infographic.

Canvas: landscape, aspect ratio 16:9, with generous empty white margins on
all four sides, at least one tenth of the image width on the left and right.

Three rectangles, all identical in size and shape, all with square corners.
Each rectangle is taller than it is wide, roughly two units wide by three
units tall. Each is divided by one thin horizontal black line into two
stacked compartments: a lower compartment occupying the bottom two thirds of
the rectangle, and an upper compartment occupying the top third.

Placement: Rectangle A stands alone on the left, vertically centred in the
image. Rectangle B is in the upper right quadrant. Rectangle C is in the
lower right quadrant, directly below B, with a clear vertical gap between
them about half the height of a rectangle. B and C share the same left edge
position. The horizontal gap between A and the B and C pair is wide, about
twice the width of a rectangle.

Fills, which are the point of the figure and must be exact:

Rectangle A: lower compartment filled medium grey. Upper compartment filled
dark grey.

Rectangle B: lower compartment filled medium grey, visually identical to
Rectangle A's lower compartment. Upper compartment filled pure white and
completely empty.

Rectangle C: lower compartment filled medium grey and upper compartment
filled dark grey, both visually identical to Rectangle A, so that Rectangle C
is an exact copy of Rectangle A.

Connectors, two only, both pure black:

First, a thin straight arrow with a small triangular head running from the
right edge of Rectangle A's lower compartment to the left edge of Rectangle
B's lower compartment. It must visibly begin and end within the lower
compartments only, well below each rectangle's dividing line, and must not
cross or touch either upper compartment.

Second, a broad tapering band, like a wide flat arrow, running from the right
edge of Rectangle A to the left edge of Rectangle C. This band is as tall as
the full height of a rectangle where it leaves A, so it visibly spans both of
A's compartments at once, and it narrows slightly as it approaches C, ending
in a single wide triangular head against C's left edge. It is filled light
grey with a thin black outline. It must clearly read as connecting the
entirety of A to the entirety of C, in contrast with the thin arrow above it
which connects only the lower parts.

Reserved empty space: leave at least one third of a rectangle's height of
completely empty white space directly above each of the three rectangles, and
the same below each of them. Leave empty white space in the middle of the
figure above the thin arrow and below the broad band so that short labels can
be placed on each connector without overlapping anything.

Do not include: any text, letters, numerals, labels, captions, legends,
titles or watermarks anywhere in the image. No gradients, no drop shadows, no
glow, no three dimensional extrusion, no perspective, no isometric
projection, no rounded corners, no colour other than black, white and greys,
no icons, no pictograms, no neural network diagrams with nodes and edges, no
layer stacks, no chess imagery, no clip art, no textures, no border or frame
around the image and no background pattern.
```

**Labels to add in Word.** Above Rectangle A: `il_agent2_phase1`. Inside A,
lower compartment `shared body (conv + residual tower)`, upper compartment
`policy and value heads`. Above Rectangle B: `ppo_agent2`; in its white
compartment, `fresh heads`. Above Rectangle C: `mcts_agent3_v2`. On the thin
arrow, `body only`. On the broad band, `whole network`.

**Caption.** *Figure 2. Warm-starting PPO transfers only the shared body, so its
policy head was never the imitation policy. MCTS training loads the whole
network, which is why it is the only base-and-descendant pair available.*

---

## F3. A three-cycle

Goes in section 7.2. This one is simple enough to draw by hand in Word with
three ovals and three curved arrows, which will look cleaner than a generated
image. The prompt is here in case you prefer to generate it.

```
Create a clean, minimal schematic diagram in the visual style of a technical
figure from a machine learning paper. Flat two-dimensional vector
illustration. Pure white background. Thin, uniform, pure black outlines. The
only fill is one light grey. Austere and diagrammatic.

Canvas: square, aspect ratio 1:1, with wide empty white margins on all four
sides, at least one eighth of the image width.

Three circles of identical diameter, each filled light grey with a thin black
outline and completely empty inside. They are placed at the three corners of
an upright equilateral triangle: one circle at the top centre, one at the
bottom left, one at the bottom right. The spacing between circles is generous,
with the gap between any two circles at least twice a circle's diameter, so
the arrangement reads as open rather than crowded.

Three arrows, thin, pure black, each gently curved with a shallow outward bow
and each ending in a small simple triangular head. One arrow runs from the top
circle to the bottom right circle, one from the bottom right circle to the
bottom left circle, and one from the bottom left circle back to the top
circle, so that all three travel in the same rotational direction and together
form a single closed clockwise loop. Each arrow starts and ends just clear of
the circle outlines, not touching them, and the arrows do not cross one
another.

Reserved empty space: leave the inside of all three circles entirely empty.
Leave clear white space on the outer side of each curved arrow, enough for a
short label beside any one of them.

Do not include: any text, letters, numerals, labels, captions or watermarks
anywhere in the image. No gradients, no drop shadows, no three dimensional
spheres or balls, no perspective, no colour other than black, white and one
light grey, no icons, no faces, no avatars, no chess pieces, no clip art, no
textures, no border or frame and no background pattern.
```

**Labels to add in Word.** The three circles: `A`, `B`, `C`. Beside any one
arrow, `beats`.

**Caption.** *Figure 3. A non-transitive cycle. A beats B, B beats C and C beats
A, so no ordering of the three by strength exists. The diagonal of the cubed
binarised payoff matrix counts cycles of this form.*

---

## F4. The spinning top

Goes in section 7, where the shape of the strategy space is introduced.

```
Create a clean, minimal schematic diagram in the visual style of a technical
figure from a machine learning paper. Flat two-dimensional vector
illustration. Pure white background. Thin, uniform, pure black outline. One
light grey fill only. Austere and diagrammatic, with no rendering and no
shading of any kind.

Canvas: portrait, aspect ratio 4:5, with wide empty white margins on all four
sides.

A single symmetrical two-dimensional silhouette, centred horizontally and
standing upright, shaped like a child's spinning top seen from the side. Its
profile, read from bottom to top: it begins at a narrow point or a very short
flat base at the bottom, flares outward in a smooth convex curve, reaches its
widest point at about the vertical middle of the shape, then tapers inward
again in a smooth concave curve and converges to a narrow point at the very
top. The silhouette is perfectly symmetric about its vertical centreline. At
its widest it is about three fifths as wide as it is tall. It is filled a
single flat light grey and outlined in thin black. It is one solid closed
shape, not segmented, not layered, not divided by any internal lines.

To the left of the shape, well separated from it with clear white space in
between, a thin straight vertical black arrow with a single small triangular
head at its top, pointing upwards. Its length is about the full height of the
silhouette and it is aligned with it vertically.

Below the shape, with clear white space in between, a thin straight
horizontal black line with a small triangular head at each end, spanning
exactly the width of the silhouette at its widest point and horizontally
centred beneath it.

Reserved empty space: leave a wide empty vertical strip of white between the
vertical arrow and the silhouette, wide enough for a rotated label. Leave
empty white space beneath the horizontal double-headed arrow for a label, and
clear white space to the right of the silhouette's widest point for a short
label.

Do not include: any text, letters, numerals, labels, captions, tick marks,
axis numbers or watermarks anywhere in the image. No gradients, no drop
shadows, no glow, no three dimensional rendering, no reflections, no spinning
motion lines, no actual toy, no wood or metal texture, no perspective, no
colour other than black, white and one light grey, no internal contour lines,
no cross hatching, no icons, no clip art, no border or frame and no background
pattern.
```

**Labels to add in Word.** Beside the vertical arrow, rotated ninety degrees,
`transitive strength`. Beneath the horizontal double-headed arrow,
`extent of non-transitivity`. Beside the widest point of the shape,
`intermediate skill`.

**Caption.** *Figure 4. The shape Czarnecki et al. (NeurIPS 2020) report for
real games: non-transitive cycles are widest at intermediate strength and narrow
at both extremes. An agent trained only against its own latest checkpoint can
circulate inside the wide region instead of climbing.*

---

## F5. Fitted ratings with intervals

**Do not generate this.** It reports measurements.

Source: `results/exp1_agent3_v2/exp1_elo.csv`, five agents, 80 games each. Plot
each agent as a point at its Elo with a horizontal bar spanning plus and minus
its `elo_ci95`, ordered by rating. The point of the figure is that the top two
bars overlap, so it must be drawn to scale and the axis must be labelled `Elo`.
State `80 games per agent` in the caption, and say that ratings are centred on
1500 within this pool and are not comparable with other pools.

An image model asked for this would produce tidy, evenly spaced bars that do not
overlap, which is the opposite of what the figure exists to show. Build it with
the project's own figure scripts in `scripts/`, so that it is regenerated from
the file rather than edited as an image.

---

## F6. pass@k curves

**Do not generate this, and do not draw it yet.** The data does not exist: it is
the output of experiment A3, which has not been run. Drawing a plausible
crossover before measuring one would be inventing the project's main result.

Once A3 has run, plot pass@k against k on a logarithmic k axis for the base and
the descendant network, one line each, and state in the caption the number of
positions sampled and the centipawn margin used. Because the margin is a free
parameter, show several margins as separate panels or separate line styles
rather than picking one.
