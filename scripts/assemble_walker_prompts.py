"""Assemble the walker prompts in PROMPTS.md into paste-ready blocks.

PROMPTS.md keeps the style block, the eight character blocks and the two pose
blocks apart, because that is how they are maintained: one style block, edited
once. A person feeding them to an image generator needs the opposite -- one
flat block per image, nothing to splice by hand. This script does the splicing,
reading the source rather than restating it, so the two files cannot drift.
"""
import re, sys, pathlib

SRC = pathlib.Path("webapp/assets/walkers/PROMPTS.md")
OUT = pathlib.Path("webapp/assets/walkers/PROMPTS-READY.md")

text = SRC.read_text(encoding="utf-8")


def unquote(block: str) -> str:
    """A markdown blockquote -> flat paragraphs, line wrapping undone.

    The source is wrapped at 79 columns for reading; a generator wants the
    paragraph on one line, or it treats the wrap points as structure.
    """
    lines = [re.sub(r"^> ?", "", ln) for ln in block.strip().splitlines()]
    paras, cur = [], []
    for ln in lines:
        if not ln.strip():
            if cur:
                paras.append(" ".join(cur))
                cur = []
            continue
        # A line opening a labelled section (PROPS:, POSE:, a dash item) starts
        # its own paragraph; otherwise it continues the previous line.
        if cur and (re.match(r"^(CHARACTER|PROPS|POSE|SCENE|COMPOSITION|FURNITURE|MOOD)", ln)
                    or ln.startswith("—")):
            paras.append(" ".join(cur))
            cur = [ln]
        else:
            cur.append(ln)
    if cur:
        paras.append(" ".join(cur))
    out = "\n\n".join(paras)
    out = re.sub(r"\*\*(.+?)\*\*", r"\1", out, flags=re.S)   # bold is for humans
    return re.sub(r"[ \t]+", " ", out).strip()


def section(heading: str) -> str:
    """The first blockquote after a heading."""
    i = text.index(heading)
    m = re.search(r"^> .*?(?=\n\n(?!> )|\n#)", text[i:], re.S | re.M)
    if not m:
        sys.exit(f"no blockquote under {heading!r}")
    return unquote(m.group(0))


style = section("## The style block")
pose_a = section("**FRAME A")
pose_b = section("**FRAME B")

# Each character's blockquote, keyed by the file stem in its heading.
chars = {}
for m in re.finditer(r"^### \d+\. `(\w+)\.png`.*?\n\n((?:> .*\n)+)", text, re.M):
    chars[m.group(1)] = unquote(m.group(2))

# Frame B drops props between frames unless told not to: models re-decide what
# the hands are doing. One continuity sentence per character, naming the prop
# and the hand, is what stops the birdcage swapping sides mid-stride.
CONTINUITY = {
    "boy": "The left hand keeps holding the skipping rope and the right arm keeps the rolled cloth board clamped under it exactly as in the reference picture; only the legs and the height of the body change.",
    "girl": "The right hand keeps holding the jianzi up beside her head and the pouch stays on her left shoulder exactly as in the reference picture; only the legs and the height of the body change.",
    # "in front of his chest" is what forced the three-quarter view that
    # teen_a had to be regenerated to fix. The props block was corrected to
    # "beside his chin, seen edge-on"; this sentence was not, so every B block
    # ended by contradicting it. It also said the left hand where the props
    # block says the near one.
    "teen": "The near hand keeps holding the phone up beside his chin and seen edge-on from the side, never in front of his chest, the headphones stay around his neck and the folding board stays clamped under his right arm exactly as in the reference picture; only the legs and the height of the body change.",
    "twenties": "The right hand keeps holding the milk tea cup and the tote stays on her left shoulder with the board corner standing out of it exactly as in the reference picture; only the legs and the height of the body change.",
    # The stool's ANGLE drifted between the two frames -- the pair read as two
    # different stools rather than one stool at two moments. Pinning the hand
    # and the shoulder was not enough; the orientation had to be pinned too,
    # the same lesson as the grandmother's fan.
    "thirties": "The red stool stays on his right shoulder held by his right hand, at the same angle and with its legs pointing the same way as in the reference picture — it must not rotate, tip or change which face of it the viewer sees — and the thermos stays in his left hand at his side exactly as in the reference picture; only the legs and the height of the body change.",
    "forties": "The left hand keeps the wooden tray held flat and level at hip height, the pieces stay in it, and the rolled newspaper stays in her right hand exactly as in the reference picture; the tray must not tilt, and only the legs and the height of the body change.",
    "grandpa": "The right hand keeps carrying the birdcage out to the side at hip height and the flat board stays under his left arm exactly as in the reference picture; the cage must not change hands or shape, and it stays at the same height above the ground.",
    "grandma": "The open circular fan is raised BEHIND her, on the trailing side, level with the back of her head and clearly behind it — it must NOT be in front of her face, not beside her cheek and not across her chest; her forearm is bent back over her shoulder to hold it there. The fan is the same size, the same red with a gold rim, and open to the same width as in the reference picture, and the loudspeaker is the same small box in the same colours clipped at her left hip. Only the legs and the height of the body change.",
}

ORDER = ["boy", "girl", "teen", "twenties", "thirties", "forties", "grandpa", "grandma"]
missing = [c for c in ORDER if c not in chars]
if missing:
    sys.exit(f"character block(s) not found in PROMPTS.md: {missing}")

parts = ["""# Walkers — paste-ready prompts

GENERATED by `scripts/assemble_walker_prompts.py` from
[`PROMPTS.md`](PROMPTS.md). Do not edit this file: edit `PROMPTS.md` — which
carries the reasoning, the palette and the conversion code — and rebuild.

Sixteen blocks, one per image: frame A and frame B for each of the eight
characters. Each block is complete on its own — copy one whole fenced block
into the generator, nothing to splice.

Generate frame A first. For frame B, attach the accepted frame A as a
reference image if the tool allows it; the last sentence of every B block
names the props and the hand that must not change, which is the failure a
two-frame cycle cannot hide.

Filenames to save as are in each heading. The street backdrop prompt, and the
Pillow code that turns these into sprites, are in `PROMPTS.md`.
"""]

for name in ORDER:
    for frame, pose in (("a", pose_a), ("b", pose_b)):
        body = "\n\n".join([style, chars[name], pose]
                           + ([CONTINUITY[name]] if frame == "b" else []))
        parts.append(f"## `{name}_{frame}.png`\n\n```\n{body}\n```\n")


# The backdrop is a seventeenth block. It takes the SCENE style block, not
# the walkers' one: that asks for a figure in profile against flat magenta,
# which on a background image gives you a magenta sky.
scene_style = section("### The style block for the scene")
scene = section("### The prompt — prepend the style block above")
parts.append("## `street.png` — the backdrop\n\n"
             "Generated once, not per character. The pavement's top edge\n"
             "must land at 70% of the image height, and an adult would be about\n"
             "80% of it; see PROMPTS.md for both checks and for the resize.\n\n"
             f"```\n{scene_style}\n\n{scene}\n```\n")


# ...and an eighteenth: the picture behind the whole loading screen. It shares
# the scene style block with the street, but not its composition -- the text
# sits across this one's middle, so its middle has to stay empty.
loadscene = section("### The prompt — prepend the scene style block")
parts.append("## `loadscene.png` — behind the whole screen\n\n"
             "Generated once. The middle band must stay empty sky: the bar\n"
             "and the status line are drawn across it, and `cover` crops the\n"
             "top on a tall window.\n\n"
             f"```\n{scene_style}\n\n{loadscene}\n```\n")


# ...and a nineteenth: the dragon that crosses the sky while the bar fills.
# It is complete on its own -- see PROMPTS.md for why the walkers' style
# block is not prepended to it.
dragon = section("#### The prompt — complete on its own")
parts.append("## `dragon.png` — crosses the sky once\n\n"
             "One frame, not two, and a wide image: the body is long and\n"
             "nearly horizontal. Keyed out of magenta like the walkers.\n\n"
             f"```\n{dragon}\n```\n")


# ...and a twentieth: the single full-screen street meant to replace both
# the scene and the street band, drawn at the walkers' own scale.
loadstreet = section("### The street prompt — prepend the scene style block")
parts.append("## `loadstreet.png` — one picture instead of two\n\n"
             "A CLOSE view: two or three shopfronts across the width, an\n"
             "adult a fifth of the image height, bottom 22% empty pavement.\n\n"
             f"```\n{scene_style}\n\n{loadstreet}\n```\n")

OUT.write_text("\n".join(parts), encoding="utf-8")
print(f"wrote {OUT} -- {len(ORDER)*2 + 4} blocks, {len(OUT.read_text(encoding='utf-8')):,} chars")
