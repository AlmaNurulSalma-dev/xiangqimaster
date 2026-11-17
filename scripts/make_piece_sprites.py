"""Generate the 14 Xiangqi piece sprites for the web demo.

Why this exists
---------------
The demo board used to draw each piece as a CSS circle with a serif glyph on
top: an anti-aliased disc and a typeface that both fight the pixel language of
the rest of the interface. Replacing them needs 14 sprites (7 piece types x 2
sides), and there are three ways to get those:

* draw them by hand — several hours, and hard to adjust afterwards;
* ask an image model — tried, and measurably unusable: the output is a smooth
  1254x1254 render whose "pixels" are 39.19px wide, carrying ~26,000 distinct
  colours, so there is no grid to snap back to;
* derive them, which is what this script does.

The token is pure geometry, so it is exact by construction. The glyph is
rendered from Noto Serif SC at 10x and then downsampled and thresholded, which
is how bitmap CJK fonts have always been made — the stroke shapes come from a
real typeface rather than from anyone's guess about how the character looks.

The result is deterministic: same font plus same settings always produces the
same sprites, so the committed PNGs can be regenerated and verified.

Output
------
  <out>/r1_general.png ... b7_soldier.png   14 sprites, 32x32 RGBA
  <out>/pieces.svg                          all 14 as <symbol>s, for the page
  <out>/_contact_sheet.png                  optional, for eyeballing

The SVG matters: on the board a piece renders at roughly 38px, not 32px, so a
raster sprite would be scaled by a non-integer factor and blur. One <rect> per
run of pixels stays crisp at any size.

Font: it must be a SANS (Hei) face, not a serif (Song) one
----------------------------------------------------------
This is not a style preference, it decides whether the sprites are legible at
all. A Song/serif CJK face is built on 横细竖粗 — hairline horizontals against
thick verticals. Scaled to a 22px box those horizontals fall below one pixel
and vanish at any threshold, so 士 came out as a bare vertical over one bar and
read as 上, and 仕 lost strokes the same way. A Hei/sans face has even stroke
weights and survives the downsample intact.

So: Noto Sans SC, variable, rendered at weight 900. It is OFL-licensed, and on
Windows it usually ships with the OS. Noto Serif SC is NOT a valid substitute
even though the repo already carries a copy for the LaTeX build.

Usage
-----
    python scripts/make_piece_sprites.py
    python scripts/make_piece_sprites.py --glyph-box 20 --threshold 140
"""

from __future__ import annotations

import argparse
import os
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

# ─── palette (must match the CSS custom properties in webapp/index.html) ────
INK = (0x1B, 0x1B, 0x2B)     # --line
FILL = (0xFF, 0xFD, 0xF7)    # --disc
SIDES = {
    "r": {"main": (0xE2, 0x3B, 0x2E), "soft": (0xFF, 0x7A, 0x68)},  # --red/--redsoft
    "b": {"main": (0x3B, 0x5B, 0xDB), "soft": (0x6B, 0x8C, 0xFF)},  # --blue/--bluesoft
}

# Piece codes match src/utils/config.py (GENERAL=1 ... SOLDIER=7) and the side
# letters match the ids PieceTracker hands the browser, so the front end can map
# a piece to its sprite without a lookup table.
PIECES = {
    "r": {1: ("general", "帥"), 2: ("advisor", "仕"), 3: ("elephant", "相"),
          4: ("horse", "傌"), 5: ("chariot", "俥"), 6: ("cannon", "炮"),
          7: ("soldier", "兵")},
    "b": {1: ("general", "將"), 2: ("advisor", "士"), 3: ("elephant", "象"),
          4: ("horse", "馬"), 5: ("chariot", "車"), 6: ("cannon", "砲"),
          7: ("soldier", "卒")},
}

DEFAULT_OUT = os.path.join("webapp", "assets", "pieces")

# Searched in order. All are Noto Sans SC / Source Han Sans builds — a sans
# (Hei) face is required, see the module docstring.
FONT_CANDIDATES = (
    os.path.join("webapp", "assets", "NotoSansSC-VF.ttf"),   # repo copy, if added
    r"C:\Windows\Fonts\NotoSansSC-VF.ttf",
    r"C:\Windows\Fonts\NotoSansSC-Regular.otf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansSC-VF.ttf",
    "/Library/Fonts/NotoSansSC-VF.ttf",
)


def find_font() -> str | None:
    for path in FONT_CANDIDATES:
        if os.path.isfile(path):
            return path
    return None


# ─── the token: geometry, so it is exact ───────────────────────────────────
def token_layers(size: int, cut: int):
    """Classify every pixel of the octagonal token as outline / ring / fill.

    The octagon is a square with each corner cut diagonally across ``cut``
    pixels. ``outline`` is its 1px border, ``ring`` the 1px band inside that,
    and ``fill`` everything else — the area a glyph may occupy.
    """
    n = size - 1
    body = {
        (x, y)
        for y in range(size) for x in range(size)
        if (x + y >= cut and (n - x) + y >= cut
            and x + (n - y) >= cut and (n - x) + (n - y) >= cut)
    }

    def border(region):
        return {
            (x, y) for (x, y) in region
            if any((x + dx, y + dy) not in region
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        }

    outline = border(body)
    ring = border(body - outline)
    return outline, ring, body - outline - ring


# ─── the glyph: from a real typeface, stepped down ─────────────────────────
def glyph_mask(char: str, font_path: str, box: int, threshold: int, weight: int):
    """Return (set of lit pixels, (w, h)) for ``char`` fitted into box x box.

    Rendering at 10x and averaging down preserves far more of a dense CJK
    character than rendering straight at ~20px, where the hinting collapses
    whole strokes. The threshold then turns the greyscale into clean pixels.
    """
    scale = 10
    big = box * scale
    font = ImageFont.truetype(font_path, big)
    try:
        # Noto Serif SC ships as a variable font defaulting to 200 (ExtraLight).
        # At this size light strokes vanish entirely, so ask for Black.
        font.set_variation_by_axes([weight])
    except Exception:
        pass  # a static font build: whatever weight it has is what we get

    canvas = Image.new("L", (big * 2, big * 2), 0)
    ImageDraw.Draw(canvas).text((big, big), char, font=font, fill=255, anchor="mm")
    bbox = canvas.getbbox()
    if bbox is None:
        raise SystemExit(f"the font rendered nothing for {char!r} — wrong font?")
    canvas = canvas.crop(bbox)

    w, h = canvas.size
    k = min(big / w, big / h)                      # fit, preserving proportions
    canvas = canvas.resize((max(1, round(w * k)), max(1, round(h * k))), Image.LANCZOS)
    canvas = canvas.resize((max(1, round(canvas.width / scale)),
                            max(1, round(canvas.height / scale))), Image.BOX)

    lit = {(x, y) for y in range(canvas.height) for x in range(canvas.width)
           if canvas.getpixel((x, y)) >= threshold}
    return lit, canvas.size


def build_sprite(side, char, font_path, size, cut, box, threshold, weight):
    """Compose one sprite. Returns (image, clipped_pixel_count)."""
    outline, ring, fill = token_layers(size, cut)
    main, soft = SIDES[side]["main"], SIDES[side]["soft"]

    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = im.load()
    for (x, y) in fill:
        px[x, y] = FILL + (255,)
    for (x, y) in ring:
        px[x, y] = soft + (255,)
    for (x, y) in outline:
        px[x, y] = INK + (255,)

    lit, (gw, gh) = glyph_mask(char, font_path, box, threshold, weight)
    ox, oy = (size - gw) // 2, (size - gh) // 2
    clipped = 0
    for (x, y) in lit:
        X, Y = x + ox, y + oy
        if (X, Y) in fill:
            px[X, Y] = main + (255,)
        else:
            clipped += 1          # a stroke that would have run into the frame
    return im, clipped


# ─── SVG export: crisp at any board size ───────────────────────────────────
def _rectangles(im: Image.Image):
    """Greedy decomposition of the sprite into maximal same-colour rectangles.

    One <rect> per pixel row of a stroke is wasteful — a 32x32 sprite comes to
    roughly 14KB that way. Growing each rectangle right and then down first
    cuts the count several-fold, which is what keeps the whole sheet small
    enough to inline in the page.
    """
    w, h = im.size
    px = im.load()
    seen = [[False] * w for _ in range(h)]
    out = []
    for y in range(h):
        for x in range(w):
            if seen[y][x]:
                continue
            r, g, b, a = px[x, y]
            if a == 0:
                seen[y][x] = True
                continue
            colour = (r, g, b, a)

            run = x
            while run < w and not seen[y][run] and px[run, y] == colour:
                run += 1
            rect_w = run - x

            rect_h = 1
            while y + rect_h < h and all(
                not seen[y + rect_h][i] and px[i, y + rect_h] == colour
                for i in range(x, x + rect_w)
            ):
                rect_h += 1

            for yy in range(y, y + rect_h):
                for xx in range(x, x + rect_w):
                    seen[yy][xx] = True
            out.append((x, y, rect_w, rect_h, (r, g, b)))
    return out


def svg_symbol(im: Image.Image, symbol_id: str) -> str:
    """One <symbol>: a single <path> per colour, far smaller than one rect each."""
    by_colour: dict[tuple, list[str]] = {}
    for x, y, w, h, rgb in _rectangles(im):
        by_colour.setdefault(rgb, []).append(f"M{x} {y}h{w}v{h}h-{w}z")
    paths = "".join(
        f'<path fill="#{r:02x}{g:02x}{b:02x}" d="{"".join(d)}"/>'
        for (r, g, b), d in by_colour.items()
    )
    return f'<symbol id="{symbol_id}" viewBox="0 0 {im.width} {im.height}">{paths}</symbol>'


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--font", default=None,
                    help="a SANS CJK font; found automatically if omitted")
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--size", type=int, default=32, help="sprite is SIZE x SIZE")
    ap.add_argument("--cut", type=int, default=6, help="corner cut, in pixels")
    ap.add_argument("--glyph-box", type=int, default=22, help="glyph fits in N x N")
    ap.add_argument("--threshold", type=int, default=110,
                    help="0-255; lower keeps more of each stroke")
    ap.add_argument("--weight", type=int, default=900, help="variable-font weight")
    ap.add_argument("--no-contact-sheet", action="store_true")
    args = ap.parse_args()

    args.font = args.font or find_font()
    if not args.font or not os.path.isfile(args.font):
        raise SystemExit(
            "no sans CJK font found. Install Noto Sans SC (OFL, free) or pass "
            "--font <path>. It must be a SANS (Hei) face: a serif/Song face has "
            "hairline horizontals that disappear at this size — see the module "
            "docstring."
        )
    print(f"font: {args.font}\n")
    os.makedirs(args.out, exist_ok=True)

    symbols, total_clipped = [], 0
    sheet = Image.new("RGB", (args.size * 7 * 8, args.size * 2 * 8), (0xFA, 0xF8, 0xF0))

    print(f"{'sprite':<16}{'glyph px':>9}{'clipped':>9}{'colours':>9}")
    for row, side in enumerate(("r", "b")):
        for col, (code, (name, char)) in enumerate(sorted(PIECES[side].items())):
            im, clipped = build_sprite(side, char, args.font, args.size,
                                       args.cut, args.glyph_box,
                                       args.threshold, args.weight)
            total_clipped += clipped
            key = f"{side}{code}"
            im.save(os.path.join(args.out, f"{key}_{name}.png"))
            symbols.append(svg_symbol(im, key))

            opaque = Counter(p[:3] for p in im.getdata() if p[3] == 255)
            glyph_px = opaque[SIDES[side]["main"]]
            flag = "  <-- CLIPPED" if clipped else ""
            print(f"{key}_{name:<13}{glyph_px:>9}{clipped:>9}{len(opaque):>9}{flag}")

            big = im.resize((args.size * 8, args.size * 8), Image.NEAREST)
            sheet.paste(big, (col * args.size * 8, row * args.size * 8), big)

    svg_path = os.path.join(args.out, "pieces.svg")
    with open(svg_path, "w", encoding="utf-8") as fh:
        fh.write('<svg xmlns="http://www.w3.org/2000/svg" '
                 'shape-rendering="crispEdges" style="display:none">'
                 + "".join(symbols) + "</svg>\n")

    if not args.no_contact_sheet:
        sheet.save(os.path.join(args.out, "_contact_sheet.png"))

    print(f"\n14 sprites + {os.path.basename(svg_path)} "
          f"({os.path.getsize(svg_path) / 1024:.1f} KB) -> {args.out}")
    if total_clipped:
        raise SystemExit(
            f"\n{total_clipped} glyph pixels were clipped by the token frame. "
            "Lower --glyph-box until this reads 0."
        )
    print("no glyph pixels clipped by the frame")


if __name__ == "__main__":
    main()
