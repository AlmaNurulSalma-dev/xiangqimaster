"""Draw the six move-quality badges as exact 32x32 pixel art.

Three flat colours each: fill, outline (#1b1714) and the symbol. Everything
outside the disc is true alpha zero. The shapes follow the generated
reference art; this just renders them on a real pixel grid so all six share
one circle and one stroke weight.
"""
import os
from PIL import Image

N = 32
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)))
INK = (27, 23, 20, 255)
WHITE = (255, 255, 255, 255)
CLEAR = (0, 0, 0, 0)

def disc(r):
    c = (N - 1) / 2.0
    return {(x, y) for y in range(N) for x in range(N)
            if (x - c) ** 2 + (y - c) ** 2 <= r * r}

OUTER = disc(15.6)
INNER = disc(13.6)          # 2px ring of outline all the way round
RING = OUTER - INNER

def rect(x, y, w, h):
    return {(a, b) for b in range(y, y + h) for a in range(x, x + w)}

def bang(x, top):
    """An exclamation mark: 4x14 bar, 3px gap, 4x4 dot."""
    return rect(x, top, 4, 14) | rect(x, top + 17, 4, 4)

def query(x, top, w):
    """A blocky question mark, open on the left, w pixels wide."""
    s = rect(x, top, w, 4)                       # top bar
    s |= rect(x + w - 4, top + 4, 4, 4)          # down the right edge
    s |= rect(x + w - 6, top + 8, 6, 4)          # turn back left
    s |= rect(x + w - 6, top + 12, 4, 4)         # stem
    s |= rect(x + w - 6, top + 17, 4, 4)         # dot
    return s


def tick():
    """A checkmark as a stepped diagonal: a short arm down, a long arm up.

    chess.com marks this tier with a tick. The old CSS badge used "+" only
    because Press Start 2P has no tick glyph — as a sprite there is nothing
    stopping us, and "+" means check in chess notation, which this is not.
    """
    s = set()
    for i, (x, y) in enumerate([(8, 14), (10, 16), (12, 18)]):   # down-right
        s |= rect(x, y, 4, 4)
    for (x, y) in [(14, 16), (16, 14), (18, 12), (20, 10)]:      # up-right
        s |= rect(x, y, 4, 4)
    return s

SYMBOLS = {
    "brilliant": ("#17a2a2", WHITE, bang(10, 6) | bang(18, 6)),
    "best":      ("#2ea043", WHITE, bang(14, 6)),
    "good":      ("#6a9b3f", WHITE, tick()),
    "inaccuracy":("#c9a227", INK,   query(9, 6, 8) | bang(20, 6)),
    "mistake":   ("#e08b2e", WHITE, query(10, 6, 12)),
    "blunder":   ("#e23b2e", WHITE, query(7, 6, 8) | query(18, 6, 8)),
}

def rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

os.makedirs(OUT, exist_ok=True)
for name, (hexfill, sym_col, sym) in SYMBOLS.items():
    stray = sym - INNER
    assert not stray, f"{name}: symbol touches the outline at {sorted(stray)[:6]}"
    fill = rgb(hexfill)
    im = Image.new("RGBA", (N, N), CLEAR)
    px = im.load()
    for (x, y) in INNER:
        px[x, y] = fill
    for (x, y) in RING:
        px[x, y] = INK
    for (x, y) in sym:
        px[x, y] = sym_col
    im.save(os.path.join(OUT, name + ".png"))
    seen = {c[1] for c in im.getcolors(4096) if c[1][3]}
    assert len(seen) <= 3, f"{name}: {len(seen)} opaque colours"
    # ascii proof
    print(name)
    for y in range(N):
        print("".join("#" if (x, y) in sym else "." if (x, y) in RING
                      else "o" if (x, y) in INNER else " " for x in range(N)))
print("ok ->", OUT)
