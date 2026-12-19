# Recovered generator output

These are the raw Gemini frames for the loading-screen walkers, as generated.
They were never saved anywhere: they existed only as attachments in one Claude
Code session. This folder was recovered on 2026-11-28 by decoding the base64
image blocks out of that session's own transcript, after the conversation had
already been compacted once.

32 unique images, full resolution, all readable. The transcript held each one
twice (the compaction re-attached them); the duplicates are byte-identical and
only one copy of each is here.

Do not delete these. `scripts/make_walker_sprites.py` consumes them, and the
generator will not reproduce them -- every one took several attempts against a
prompt that was being repaired at the same time.

## Which file is which

Numbered in the order they arrived. **The certainty of each label differs, and
it matters**: some were stated outright, some were read off the picture.

| files | labels | how the label was established |
|---|---|---|
| `00`-`15` | boy_a, boy_b, girl_a, girl_b, teen_a, teen_b, twenties_a, twenties_b, thirties_a, thirties_b, forties_a, forties_b, grandpa_a, grandpa_b, grandma_a, grandma_b | stated: "berurutan dari boy A sampai grandma B". **All eight B frames in this batch are duplicates of their A frame** and are superseded. |
| `16` | boy_b | stated |
| `17`-`19` | girl_b, teen_b, twenties_b | stated, in that order |
| `20`-`24` | teen_b, thirties_b, forties_b, grandpa_b, grandma_b | **inferred from the pictures**, not stated. `22`, `23` and `24` carry stray figures; `24` is a three-pose strip. |
| `25`-`27` | forties_b, grandpa_b, grandma_b | **inferred**. `27`'s fan has drifted in front of the face. |
| `28`-`30` | teen_a, forties_a, grandma_b | stated, in that order |
| `31` | teen_a | stated |

Where a label repeats, the higher number is the later attempt and supersedes
the earlier one.

## What is actually usable

Verified by looking at the images in this folder, not from notes:

* `29` is **forties_a** and it is a true profile -- one eye, the nose in
  outline against the backdrop, the far shoulder hidden. It is good. An
  earlier note in this project said forties_a had never been generated; that
  note was wrong, and this is the correction.
* `30` is **grandma_b** with the fan pinned behind the head, which was the
  defect `27` had.
* `28` and `31` are both teen_a and are NOT the same file -- they differ by one
  row of pixels in the bounding box. Which one is wanted is unresolved.

Still missing, as far as the pictures show: **teen_b** and **forties_b** in a
form that matches the corrected A frames. Every attempt at those two predates
the profile fix, so none of them matches its A frame any more.

## Later arrivals

| file | verdict | measured |
|---|---|---|
| `33_forties_b_OK.png` | accepted | widest leg gap 11.6% of figure width, median 12px -- against `30` (grandma_b, accepted) at 16.1% / 13px. Height ratio to `29` is 1.000. |
| `32_teen_b_REJECTED.png` | rejected | widest leg gap 27.8%, median 53px. Its own A frame is 47.2% / 106px, so it moved halfway and stopped. Height ratio 1.002, which is fine -- only the stance is wrong. |

The measurement that decides this is the widest run of background between the
legs in the bottom 22% of the figure, as a fraction of the figure's width. An
accepted passing frame sits near 12-16%; a contact frame sits near 50%.
`scripts/make_walker_sprites.py` does not check this -- it was done by hand in
the session that accepted these.

`34_teen_b_OK.png` — accepted. Leg gap 21.0% of figure width, median 28px,
against 27.8% / 53px for the rejected `32`. That is still above the one-tenth
figure in the prompt, and the frame was accepted anyway: **that number is a
lever to push the generator, not an acceptance standard.** What decides it is
the converted sprite. At 51x96 the stride in A and the closed stance in B are
plainly different, which is the whole job of a two-frame cycle, and the pair
shares one scale factor so nothing pulses.

With this, all sixteen frames exist. The accepted file for each:

| character | A | B |
|---|---|---|
| boy | `00` | `16` |
| girl | `02` | `17` |
| teen | `31` | `34` |
| twenties | `06` | `19` |
| thirties | `08` | `21` (label inferred) |
| forties | `29` | `33` |
| grandpa | `12` | `26` (label inferred) |
| grandma | `14` | `30` |

The two inferred labels have not been confirmed against the pictures and must
be before the set is converted.
