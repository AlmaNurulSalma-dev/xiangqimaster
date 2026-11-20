"""Static checks on a generated .tex: labels, citations, graphics, environments.

Run after scripts/md_to_ieee.py:

    python scripts/check_ieee_tex.py research/paper/cog.tex

The float check exists because a label/ref check alone passes even when the
conversion has dropped every cross-reference: the labels still resolve, and
the markers print literally in the PDF.
"""
import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

path = sys.argv[1]
root = os.path.dirname(os.path.abspath(path))
src = open(path, encoding="utf-8").read()
# Strip comments, but an escaped \% is a literal percent sign, not a comment.
body = re.sub(r"(?m)(?<!\\)%.*$", "", src)
problems = []

labels = set(re.findall(r"\\label\{([^}]+)\}", body))
refs = set(re.findall(r"\\ref\{([^}]+)\}", body))

# A float nobody points at is as much a bug as a reference with no target, and
# it is the one a label/ref check alone will not catch: the conversion can drop
# every cross-reference and still leave all labels resolving.
for kind in ("fig", "tab"):
    defined = {x for x in labels if x.startswith(kind + ":")}
    pointed = {x for x in refs if x.startswith(kind + ":")}
    for x in sorted(defined - pointed):
        problems.append(f"\\label{{{x}}} is never referenced")
    print(f"{kind}: {len(defined)} defined, {len(pointed)} referenced")

# Unexpanded source markers would print literally in the PDF.
for m in set(re.findall(r"\\?\{\\?\{[ft]:[a-z0-9]+\\?\}\\?\}", body)):
    problems.append(f"unconverted source marker left in the text: {m}")
for r in sorted(refs - labels):
    problems.append(f"\\ref{{{r}}} has no \\label")
print(f"labels {len(labels)}  refs {len(refs)}  unresolved: "
      f"{sorted(refs - labels) or 'none'}")

items = set(re.findall(r"\\bibitem\{([^}]+)\}", body))
cites = set(k.strip() for s in re.findall(r"\\cite\{([^}]+)\}", body)
            for k in s.split(","))
for c in sorted(cites - items, key=lambda x: int(x[3:]) if x[3:].isdigit() else 0):
    problems.append(f"\\cite{{{c}}} has no \\bibitem")
unused = sorted(items - cites, key=lambda x: int(x[3:]) if x[3:].isdigit() else 0)
print(f"bibitems {len(items)}  cited {len(cites)}  "
      f"uncited: {unused or 'none'}  undefined: {sorted(cites - items) or 'none'}")

for g in re.findall(r"\\includegraphics\[[^\]]*\]\{([^}]+)\}", body):
    if not os.path.exists(os.path.join(root, g)):
        problems.append(f"missing graphic: {g}")
print(f"graphics referenced: "
      f"{len(re.findall(r'\\\\includegraphics', body))}")

stack = []
for m in re.finditer(r"\\(begin|end)\{([^}]+)\}", body):
    kind, env = m.group(1), m.group(2)
    if kind == "begin":
        stack.append(env)
    elif not stack:
        problems.append(f"\\end{{{env}}} with nothing open")
    elif stack[-1] != env:
        problems.append(f"\\end{{{env}}} closes \\begin{{{stack[-1]}}}")
        stack.pop()
    else:
        stack.pop()
if stack:
    problems.append(f"unclosed environments: {stack}")
print(f"environments balanced: {not stack}")

if body.count("{") != body.count("}"):
    problems.append(f"brace mismatch: {body.count('{')} vs {body.count('}')}")

# Table column counts must match their \begin{tabular} spec.
for m in re.finditer(r"\\begin\{tabular\}\{((?:[^{}]|\{[^{}]*\})*)\}"
                     r"(.*?)\\end\{tabular\}", body, re.S):
    spec, rows = m.group(1), m.group(2)
    ncol = len(re.findall(r"[lcr]|p\{[^}]*\}", re.sub(r"@\{[^}]*\}", "", spec)))
    for line in rows.split(r"\\"):
        line = line.strip()
        if not line or line.startswith("\\"):
            continue
        cells = len(re.split(r"(?<!\\)&", line))
        if cells != ncol:
            problems.append(f"table row has {cells} cells, spec says {ncol}: "
                            f"{line[:60]}")

print()
if problems:
    print(f"{len(problems)} PROBLEM(S):")
    for p in problems[:25]:
        print("  - " + p)
    sys.exit(1)
print("No blocking problems found.")
