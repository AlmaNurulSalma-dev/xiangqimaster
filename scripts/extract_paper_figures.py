"""Cut the cited figures out of the two source papers at print resolution.

    C:\\Users\\kinet\\xiangqi-venv\\Scripts\\python.exe scripts/extract_paper_figures.py

Writes research/papers/figures/sources/*.png at 300 dpi.

WHY THIS EXISTS. The same figures were first captured as screen grabs. They were
the right figures, but a screen grab is fixed at the screen's resolution: the
smallest came out 185 px wide, about 70 dpi at the width this document sets it,
which is soft on paper. The papers are in the repository, so the figures can be
rendered from the source instead, and these come out between 1000 and 2500 px.

The crop boxes are in PDF points, measured from each caption's position, with
the caption itself excluded: captions are rewritten in the document's own words
and must carry an attribution line, which a cropped-in original would not.

THESE ARE OTHER PEOPLE'S MEASUREMENTS. Every one must appear with its source
named. Reproducing them in a supervisory report is fair use; reproducing them in
a submitted paper needs each paper's licence checked first.
"""
import os

import pdfplumber

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "research", "papers", "figures", "sources")
os.makedirs(OUTDIR, exist_ok=True)

JJ = os.path.join(ROOT, "research", "papers", "jiangjun-2308.04719.pdf")
TS = os.path.join(ROOT, "research", "papers", "tsinghua-2504.13837.pdf")

# name, pdf, 1-based page, crop box (x0, top, x1, bottom) in points
FIGURES = [
    # The two halves carry different claims, the geometry and the measured
    # profile, and split they fit a column each instead of needing a float.
    ("jiangjun-fig3a", JJ,  7, (70, 293, 285, 455)),
    ("jiangjun-fig3b", JJ,  7, (294, 293, 545, 455)),
    ("jiangjun-fig5",  JJ, 11, (70,  90, 545, 245)),
    ("jiangjun-fig6",  JJ, 12, (70, 105, 545, 312)),
    ("jiangjun-fig7",  JJ, 13, (70,  95, 545, 159)),
    ("jiangjun-tab1",  JJ,  3, (70,  80, 545, 205)),
    # Figure 1 is two panels that argue different things, and at full width
    # it had to be a float. Split, each half fits a column and breaks nothing.
    ("tsinghua-fig1a", TS,  2, (48,  79, 386, 215)),
    ("tsinghua-fig1b", TS,  2, (389, 79, 566, 215)),
    ("tsinghua-fig7",  TS,  9, (426, 170, 585, 341)),
    # Two of the six panels, the left-hand column. All six across the page
    # needed a full-width float, and a float on this page stranded the tail
    # of the preceding sentence above it. Two panels fit a column at the
    # size they were printed, and they make the same point.
    ("tsinghua-fig18", TS, 25, (126, 318, 566, 545)),
    ("tsinghua-fig6",  TS,  8, (313, 530, 562, 669)),
]


def main():
    for name, pdf_path, page, box in FIGURES:
        with pdfplumber.open(pdf_path) as pdf:
            im = pdf.pages[page - 1].crop(box).to_image(resolution=300)
            out = os.path.join(OUTDIR, name + ".png")
            im.save(out)
        size = os.path.getsize(out)
        w = int((box[2] - box[0]) * 300 / 72)
        print("wrote %-16s page %-3d %5d px wide %7.1f kB"
              % (name + ".png", page, w, size / 1024))


if __name__ == "__main__":
    main()
