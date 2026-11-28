"""Turn generated walker images into loading-screen sprites.

Reads the raw generator output for one or more characters -- ``<src>/<name>_a.png``
and ``<src>/<name>_b.png`` -- and writes keyed, trimmed, pixel-exact sprites to
``<out>/<name>_a.png`` and ``<name>_b.png``.

Three things here are not obvious, and each was measured on real generator
output rather than assumed. See ``webapp/assets/walkers/PROMPTS.md``.

1. The background is not #ff00ff. Across sixteen generated files it ranged from
   #e910cb to #fb08f2 and varied within each image. A literal test left between
   2,400 and 44,000 background pixels behind -- a magenta fringe around every
   sprite. This tests the shape of the colour instead.

2. The generator draws a cast shadow and a ground line even though the prompt
   forbids both. Left in, the feet float above the backdrop's pavement by the
   height of the shadow, which breaks the one contract the backdrop has.

3. The two frames must share one crop box and one scale factor. Resizing each
   frame to a fixed height independently rescales the character whenever the
   bounding boxes differ -- and in this walk cycle they differ by design,
   because the body rides higher in the passing frame. Done separately, the
   character grows and shrinks twice a second.

Usage::

    <venv-python> -m scripts.make_walker_sprites --src <generated-dir> \
        --out webapp/assets/walkers
"""
from __future__ import annotations

import argparse
import os

import numpy as np
from PIL import Image

NAMES = ("boy", "girl", "teen", "twenties", "thirties",
         "forties", "grandpa", "grandma")


def key_magenta(path: str):
    """Chroma-key the magenta backdrop; returns RGBA and a solid-pixel mask."""
    a = np.asarray(Image.open(path).convert("RGBA")).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    bg = (r > 140) & (b > 140) & (g < 0.55 * np.minimum(r, b))
    a = a.copy()
    a[bg, 3] = 0
    return a, ~bg


def ground_row(solid, rgba):
    """First row of the drawn ground line / cast shadow, or None.

    Two signals together, because neither alone is reliable: the shadow is far
    WIDER than the body (measured 1.8x to 5x), and it is almost entirely
    near-black, while the shoes just above carry white highlights. Width alone
    misses the boy, whose shadow is only 1.85x the body; darkness alone eats a
    dark shoe. The bottom-most row is often slightly narrower than the rest of
    the shadow, so this scans the whole bottom band rather than walking up from
    the last row -- doing the latter stops immediately and finds nothing.
    """
    counts = solid.sum(axis=1)
    ys = np.where(counts > 0)[0]
    if len(ys) < 20:
        return None
    body = np.median(counts[ys])
    lum = rgba[..., :3].mean(axis=2)
    hits = [y for y in ys[int(len(ys) * 0.8):]
            if counts[y] > 1.6 * body
            and (solid[y] & (lum[y] < 70)).sum() > 0.7 * counts[y]]
    if not hits:
        return None
    cut = min(hits)
    # The topmost shadow row is anti-aliased: still far too wide, but no longer
    # dark enough to match above. Without this the sprite keeps one full-width
    # black line under the feet, which is the whole defect in miniature.
    while cut - 1 >= ys.min() and counts[cut - 1] > 1.6 * body:
        cut -= 1
    return cut


def convert_pair(path_a: str, path_b: str, out_a: str, out_b: str,
                 height: int = 96, colors: int = 0):
    frames = []
    for path in (path_a, path_b):
        rgba, solid = key_magenta(path)
        cut = ground_row(solid, rgba)
        if cut is not None:
            rgba[cut:, 3] = 0
            solid = solid.copy()
            solid[cut:] = False
        ys = np.where(solid.any(axis=1))[0]
        xs = np.where(solid.any(axis=0))[0]
        frames.append((rgba, ys.min(), ys.max(), xs.min(), xs.max()))

    h = max(bot - top for _, top, bot, _, _ in frames) + 1
    w = max(x1 - x0 for _, _, _, x0, x1 in frames) + 1
    out_w = max(1, round(w * height / h))

    for (rgba, _top, bot, x0, _x1), out in zip(frames, (out_a, out_b)):
        # Bottom-aligned, so the standing foot lands on the sprite's last row
        # in both frames -- what the backdrop's pavement line relies on.
        im = Image.fromarray(rgba.astype(np.uint8), "RGBA").crop(
            (x0, bot + 1 - h, x0 + w, bot + 1))
        # BOX keeps the pixel blocks square; LANCZOS blurs them and the sprite
        # stops looking like pixel art.
        im = im.resize((out_w, height), Image.BOX)
        if colors:
            im = im.quantize(colors=colors).convert("RGBA")
        im.save(out, optimize=True)
    return out_w, height


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="directory of generated frames")
    ap.add_argument("--out", default="webapp/assets/walkers")
    ap.add_argument("--height", type=int, default=96)
    ap.add_argument("--colors", type=int, default=0,
                    help="palette-quantise to N colours (0 = leave as is)")
    ap.add_argument("--names", default=",".join(NAMES))
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    for name in [n for n in args.names.split(",") if n.strip()]:
        a = os.path.join(args.src, f"{name}_a.png")
        b = os.path.join(args.src, f"{name}_b.png")
        if not (os.path.isfile(a) and os.path.isfile(b)):
            print(f"{name:<10} SKIPPED (need {name}_a.png and {name}_b.png)")
            continue
        size = convert_pair(a, b, os.path.join(args.out, f"{name}_a.png"),
                            os.path.join(args.out, f"{name}_b.png"),
                            height=args.height, colors=args.colors)
        # Report the bottom row's width: two feet is a small number, a shadow
        # left behind is nearly the full sprite width.
        chk = []
        for fr in "ab":
            vis = np.asarray(Image.open(
                os.path.join(args.out, f"{name}_{fr}.png")).convert("RGBA"))[..., 3] > 0
            chk.append(int(vis[-1].sum()))
        flag = "  <-- check for a leftover shadow" if max(chk) > size[0] * 0.6 else ""
        print(f"{name:<10} {size[0]}x{size[1]}  bottom row {chk[0]}/{chk[1]} "
              f"of {size[0]} cols{flag}")


if __name__ == "__main__":
    main()
