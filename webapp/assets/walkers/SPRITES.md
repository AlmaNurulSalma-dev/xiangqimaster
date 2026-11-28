# The sixteen sprites, and which pairs are actually usable

Built by `scripts/make_walker_sprites.py` from `raw/`. All sixteen exist at
96px tall. **Six of the eight pairs are not animation-ready**, and the reason
is worth writing down because the earlier record said all of them were fine.

Look at `PAIR-CHECK.png`: every pair at 3x, A beside B. That picture is what
this file is reporting; it was made because no number caught this.

| pair | verdict |
|---|---|
| **teen** | good — clear stride in A, closed stance in B, same size, props identical |
| **forties** | good — same |
| grandma | borderline — B's pose is right, but the figure is a few percent smaller than A |
| boy | B is drawn larger than A and is still mid-stride |
| girl | A and B are nearly the same picture; B never became a passing pose |
| twenties | B still mid-stride; the board sits differently in the tote |
| thirties | B is drawn larger, and the stool is held at a different angle |
| grandpa | B is drawn larger; the birdcage and the board both move |

## How the earlier record got this wrong

Every frame was judged **on its own**, and on its own every one of them is a
decent picture. A walk cycle is not a property of a frame; it is a property of
the pair. Nothing compared them until they were converted and set side by side,
which is why six bad pairs sat in the notes as "accepted" for a whole session.

The frames that pass are the recent ones. `teen_b`, `forties_b` and
`grandma_b` were generated after the prompt gained the leg-overlap rule and the
"match the reference picture exactly" wording; `boy_b`, `girl_b`,
`twenties_b`, `thirties_b` and `grandpa_b` all predate it. The pattern is the
prompt's history, not the generator being unreliable.

## What is left

Regenerate the B frame only, for boy, girl, twenties, thirties and grandpa,
from the current `PROMPTS-READY.md`, attaching that character's accepted A
frame as the reference image. The A frames are all fine and must not be
touched.

grandma is a judgement call: the pose is right and only the scale is slightly
off. Converting bottom-aligned hides most of it. Regenerate it only if the
parade looks wrong once it is moving.

## A caution about the numbers

An automated audit was run first -- leg gap as a fraction of figure width, and
a blob count for stray figures. The blob count is sound. **The leg-gap
threshold and the raw height ratio are not**: the thresholds were invented,
and the height ratio is contaminated by props, because grandma's raised fan
and thirties' shouldered stool are inside the bounding box. The verdicts above
come from looking at `PAIR-CHECK.png`, not from those numbers.
