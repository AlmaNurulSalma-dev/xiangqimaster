# Figure prompts for `implementable-ideas.docx`

Four schematic diagrams, to be generated with an image model (Gemini), plus two
figures that **must not** be generated that way. Table 9 of the document lists
where each one goes.

---

## The rule that decides which route a figure takes

A **schematic** shows a structure: boxes, arrows, a relationship. It reports no
measurement, so drawing it by hand or with an image model is honest.

A **chart** shows data. An image model will invent plausible-looking curves, and
a reader cannot tell an invented curve from a measured one. This project's whole
argument is that results get reported as stronger than their evidence supports,
so a drawn curve presented as data would undermine the argument it illustrates.
F5 and F6 are charts. They get plotted from files, or they do not get made.

---

## Why every prompt forbids text

Image models still garble lettering: labels come out as near-words, and numbers
are unreliable. Every prompt below therefore ends by forbidding text, and the
labels are listed separately for you to add in Word with a text box. That is
also better for the document, because the label font then matches the body text.

Practical settings: ask for a **white background** and **16:9**, then crop in
Word. If the first result is cluttered, add "simpler, fewer elements" rather
than describing more detail.

---

## F1. The shared apparatus

Goes in section 4. Carries the claim that the method is the only variable.

```
A clean, minimal schematic diagram in the style of a technical figure in a
machine-learning conference paper. Flat vector illustration, pure white
background, thin black outlines, light grey fills only. No gradients, no
drop shadows, no 3D, no glossy highlights, no icons, no clip art, no
decorative elements.

Layout, left to right in three columns:

Left column: a single tall rectangle, light grey, occupying the full height.

Middle column: four small identical rectangles stacked vertically with even
gaps between them, all the same size, all white with black outlines.

Right column: a single tall rectangle, light grey, the same height as the
left one.

Arrows: one horizontal arrow from the left rectangle to each of the four
middle rectangles, so four arrows fanning out. Then one horizontal arrow
from each of the four middle rectangles to the right rectangle, so four
arrows converging. All arrows thin, black, with simple triangular heads.

Above the four middle rectangles leave a clear empty band of white space.
Below them leave another clear empty band. Generous margins on all sides.

Do not render any text, letters, numbers, labels or captions anywhere in
the image. Aspect ratio 16:9.
```

**Labels to add in Word.** Left rectangle: `Shared environment` with
`board representation · action space · network architecture` beneath it in
smaller type. The four middle rectangles, top to bottom: `Adversarial search`,
`Imitation of human play`, `Self-play reinforcement learning`,
`Search guided by a learned network`. Right rectangle: `Shared evaluation league`
with `colour-balanced · randomised openings` beneath. In the empty band above,
`Random player (floor)`; in the band below, `Pikafish engine (ceiling)`.

**Caption.** *Figure 1. All four paradigms are implemented over one shared
environment and evaluated in one league, so the decision function is the only
component that changes between arms.*

---

## F2. What transferred from what

Goes in section 9.1. This is the most valuable of the four: the confusion it
removes has already produced one wrong claim in this project.

```
A clean, minimal schematic diagram in the style of a technical figure in a
machine-learning conference paper. Flat vector illustration, pure white
background, thin black outlines. No gradients, no shadows, no 3D, no icons.

Three tall rectangles, each divided by a horizontal line into two stacked
compartments. The lower compartment of each is about twice the height of the
upper one.

Rectangle A, on the left, standing alone. Its lower compartment is filled
medium grey; its upper compartment is filled dark grey.

Rectangle B, upper right. Its lower compartment is filled medium grey,
exactly matching Rectangle A's lower compartment. Its upper compartment is
plain white and empty.

Rectangle C, lower right. Its lower compartment is medium grey and its upper
compartment is dark grey, both exactly matching Rectangle A.

Arrows, thick and black with triangular heads:
- One arrow from the lower compartment of Rectangle A to the lower
  compartment of Rectangle B. It must clearly start and end at the lower
  compartments only.
- One arrow from Rectangle A to Rectangle C that is drawn as a broad band
  spanning the full height of both rectangles, so it visually connects both
  compartments at once.

Leave wide empty margins around every rectangle so that labels can be added
later.

Do not render any text, letters, numbers, labels or captions anywhere in the
image. Aspect ratio 16:9.
```

**Labels to add in Word.** Rectangle A: `il_agent2_phase1` above it; inside,
lower compartment `shared body (conv + residual tower)`, upper compartment
`policy and value heads`. Rectangle B: `ppo_agent2`; its white compartment
`fresh heads`. Rectangle C: `mcts_agent3_v2`. On the thin arrow: `body only`.
On the broad arrow: `whole network`.

**Caption.** *Figure 2. Warm-starting PPO transfers only the shared body, so its
policy head was never the imitation policy. MCTS training loads the whole
network, which is why it is the only base-and-descendant pair available.*

---

## F3. A three-cycle

Goes in section 7.2.

```
A clean, minimal schematic diagram in the style of a technical figure in a
machine-learning paper. Flat vector illustration, pure white background, thin
black outlines, light grey fills. No gradients, no shadows, no 3D, no icons.

Three identical circles arranged at the corners of an equilateral triangle,
with generous space between them. Three curved arrows, thin and black with
triangular heads, each running from one circle to the next, all travelling in
the same rotational direction so that the three arrows form a closed loop.

Each circle is light grey with a thin black outline and is empty inside.
Leave wide white margins around the whole arrangement.

Do not render any text, letters, numbers, labels or captions anywhere in the
image. Aspect ratio 1:1.
```

**Labels to add in Word.** The three circles: `A`, `B`, `C`. Beside any one
arrow, `beats`.

**Caption.** *Figure 3. A non-transitive cycle. A beats B, B beats C and C beats
A, so no ordering of the three by strength exists. The diagonal of the cubed
binarised payoff matrix counts cycles of this form.*

---

## F4. The spinning top

Goes in section 7, where the strategy-space shape is introduced.

```
A clean, minimal schematic diagram in the style of a technical figure in a
machine-learning paper. Flat vector illustration, pure white background, thin
black outlines, light grey fill. No gradients, no shadows, no 3D rendering, no
texture, no icons.

A single symmetrical two-dimensional silhouette shaped like a spinning top:
narrow at the very bottom, widening smoothly to its widest point at about the
vertical middle, then tapering smoothly to a narrow point at the top. Filled
light grey with a thin black outline. Centred, standing upright.

To the left of the shape, a thin vertical arrow pointing upwards, well
separated from the shape. Below the shape, a thin horizontal arrow with heads
at both ends, spanning the width of the shape's widest part.

Wide white margins on all sides.

Do not render any text, letters, numbers, labels or captions anywhere in the
image. Aspect ratio 4:5.
```

**Labels to add in Word.** Beside the vertical arrow, rotated:
`transitive strength`. Below the horizontal double arrow:
`extent of non-transitivity`. Optionally mark the widest point
`intermediate skill`.

**Caption.** *Figure 4. The shape Czarnecki et al. (NeurIPS 2020) report for
real games: non-transitive cycles are widest at intermediate strength and narrow
at both extremes. An agent trained only against its own latest checkpoint can
circulate inside the wide region instead of climbing.*

---

## F5. Fitted ratings with intervals

**Do not generate this.** It reports measurements.

Source: `results/exp1_agent3_v2/exp1_elo.csv`, five agents, 80 games each.
Plot each agent as a point at its Elo with a horizontal bar spanning
± its `elo_ci95`, ordered by rating. The point of the figure is that the top two
bars overlap, so it must be drawn to scale and the axis must be labelled `Elo`.
State `80 games per agent` in the caption, and say that ratings are centred on
1500 within this pool and are not comparable with other pools.

Build it with the project's own figure scripts in `scripts/`, so that it is
regenerated from the file rather than edited as an image.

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
