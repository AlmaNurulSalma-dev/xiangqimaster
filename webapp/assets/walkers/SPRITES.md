# The sixteen walker sprites

Built by `scripts/make_walker_sprites.py` from `raw/`. All sixteen are 96px
tall; the two frames of a pair share one width and one scale factor, so the
character cannot grow or shrink between them.

**All eight pairs pass.** `PAIR-CHECK.png` is every pair at 3x, A beside B --
the picture the verdicts were read off, kept so the reasoning does not depend
on anyone's memory.

| pair | source A | source B | sprite |
|---|---|---|---|
| boy | `raw/00` | `raw/35` | 88x96 |
| girl | `raw/02` | `raw/36` | 66x96 |
| teen | `raw/31` | `raw/34` | 51x96 |
| twenties | `raw/06` | `raw/37` | 59x96 |
| thirties | `raw/08` | `raw/38` | 58x96 |
| forties | `raw/29` | `raw/33` | 55x96 |
| grandpa | `raw/12` | `raw/39` | 63x96 |
| grandma | `raw/14` | `raw/30` | 77x96 |

## How this was judged, and why it had to change

An earlier build recorded all sixteen frames as accepted while six pairs were
unusable. Every frame had been judged **on its own**, and on its own each was
a decent picture. A walk cycle is a property of the PAIR. Nothing compared
them until they were converted and set side by side, and then six failures
were obvious at a glance.

So the rule now is: convert, put A next to B, and look. Judging a frame alone
is what produced the wrong record.

## Two measurements that lied, and should not be trusted again

Both were invented during this work and both produced a false verdict. They
are written down because a checker that is wrong is worse than no checker.

1. **Leg gap as a fraction of figure width.** It says `boy_b` is still
   mid-stride -- 34.1% against 33.0% for its A frame, no change at all. The
   frame is fine: the number is measuring the **skipping rope**, whose loop
   hangs in the same bottom band and opens a wide patch of background between
   itself and the legs. Any character carrying something low breaks this
   measurement.

2. **Bounding-box height ratio between frames.** Props are inside the box, so
   grandma's raised fan and thirties' shouldered stool make it a measure of
   the props, not of the character.

The converter's own shadow warning also fires on `thirties_a` -- bottom row 50
of 58 columns. That one is a wide stride in long sandals, checked by eye at
7x. The warning is honest about being a warning; it says to check, and the
check came back clean.

## Still open

`grandma_b` is a few percent smaller than its A frame. Bottom-aligned
conversion hides most of it. Leave it unless the parade looks wrong once it is
moving.
