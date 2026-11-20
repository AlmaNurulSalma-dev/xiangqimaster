"""Check a built PDF against the requirements of double-anonymous review.

    python scripts/check_anonymity.py research/paper/cog.pdf

Checks the page text, the embedded document metadata (the Author field survives
a blanked title page and is the usual way a submission is unmasked), and for
source markers left unconverted.

Matching uses word boundaries on purpose. A substring test reports "Alma" inside
"Philosophical Magazine", because PDF text extraction drops the space and leaves
"...alMagazine...". A checker that cries wolf is worse than none.
"""
import io
import re
import sys

import pdfplumber

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

IDENTIFIERS = [
    "Alma", "Salma", "Nurul", "L25020007", "Nanjing", "Xiaozhuang",
    "almanurulsalma", "gmail", "诺艾玛", "南京",
]
SOFT = ["this thesis", "the supervisor", "subsequent student",
        "thesis defense", "thesis defence", "my supervisor"]

path = sys.argv[1] if len(sys.argv) > 1 else "research/paper/cog.pdf"
with pdfplumber.open(path) as pdf:
    pages = [(pg.extract_text() or "") for pg in pdf.pages]
    meta = pdf.metadata or {}
text = "\n".join(pages)
problems = []

print(f"{path}  ({len(pages)} pages)\n")

for w in IDENTIFIERS:
    pat = re.compile(r"(?i)(?<![A-Za-z0-9])" + re.escape(w) + r"(?![A-Za-z0-9])")
    for n, pg in enumerate(pages, 1):
        if pat.search(pg):
            problems.append(f"{w!r} appears on page {n}")
print("identifying text:", "NONE" if not problems else f"{len(problems)} found")

for field in ("Author", "Creator", "Subject", "Keywords", "Title"):
    v = (meta.get(field) or "").strip()
    flagged = any(
        re.search(r"(?i)(?<![A-Za-z0-9])" + re.escape(w) + r"(?![A-Za-z0-9])", v)
        for w in IDENTIFIERS)
    print(f"  metadata {field:<9}: {v or '(empty)'}" + ("   <-- IDENTIFYING" if flagged else ""))
    if flagged:
        problems.append(f"PDF metadata {field} identifies the author: {v!r}")

markers = re.findall(r"\{\{[^}]{1,30}\}\}", text)
if markers:
    problems.append(f"unconverted source markers printed in the PDF: {markers[:5]}")
unresolved = text.count("??")
if unresolved:
    problems.append(f"{unresolved} unresolved cross-reference(s) printing as '??'")
print(f"\nunconverted markers: {len(markers)}   unresolved refs: {unresolved}")

soft = [f"{w!r} x{text.lower().count(w)}" for w in SOFT if w in text.lower()]
print("\nthesis framing (allowed, but reads oddly at a conference):")
print("  " + ("\n  ".join(soft) if soft else "none"))

print()
if problems:
    print(f"{len(problems)} PROBLEM(S):")
    for p in problems:
        print("  - " + p)
    sys.exit(1)
print("Anonymous: no identifying text or metadata found.")
