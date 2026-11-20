"""Convert 21_cog_paper.md into an IEEEtran LaTeX paper.

The four equations are written in HTML in the Markdown source, so they are
translated by hand below rather than by rule: getting a formula subtly wrong is
the one error a reader would not forgive.

Usage: md2tex.py <in.md> <out.tex> [--anonymous]
"""
import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SRC, DST = sys.argv[1], sys.argv[2]
ANON = "--anonymous" in sys.argv[3:]

# --- equations, translated by hand -----------------------------------------
EQUATIONS = {
    "minimax": r"V_d(s) = \max_{a \in A(s)} \bigl[ -V_{d-1}(T(s, a)) \bigr],"
               r"\qquad V_0(s) = h(s)",
    "ilos": r"\mathcal{L}(\theta) = -\log p_\theta(a^{\mathrm{h}} \mid s)"
            r" + \bigl( v_\theta(s) - z \bigr)^{2}",
    "puct": r"a^{*} = \arg\max_{a} \left[ Q(s,a) + c_{\mathrm{puct}}\, P(s,a)\,"
            r"\frac{\sqrt{\sum_{b} N(s,b)}}{1 + N(s,a)} \right]",
    "elo": r"E_{A} = \frac{1}{1 + 10^{(R_{B} - R_{A})/400}}",
}

# Tables that are too wide for one column.
SPAN_TABLES = {"gap", "axes"}

#: IEEEtran sets section headings in small caps, so a stray capital on a short
#: word shows up as a full-size letter among small ones. Title-case properly.
LOWER = {"a", "an", "and", "as", "at", "but", "by", "for", "from", "in", "nor",
         "of", "on", "or", "so", "the", "to", "up", "via", "with", "yet"}


def title_case(s):
    words = s.split()
    out = []
    for i, w in enumerate(words):
        lw = w.lower()
        if i and i != len(words) - 1 and lw in LOWER and not w.endswith(":"):
            out.append(lw)
        else:
            out.append(lw[:1].upper() + lw[1:])
    return " ".join(out)

text = open(SRC, encoding="utf-8").read()

# ---------------------------------------------------------------- inline ---
CJK = re.compile(r"([\u3400-\u9fff\uf900-\ufaff]+)")


def esc(s):
    """Escape LaTeX specials in running text (markup is applied after)."""
    s = s.replace("\\", r"\textbackslash{}")
    for ch in "&%$#_{}":
        s = s.replace(ch, "\\" + ch)
    s = s.replace("~", r"\textasciitilde{}").replace("^", r"\textasciicircum{}")
    return s


def inline(s):
    # Anything whose LaTeX form contains braces or a caret has to be lifted out
    # BEFORE escaping, or esc() turns {{f:x}} into \{\{f:x\}\} and 10^150 into
    # 10\textasciicircum{}150, and the later rules can no longer see them.
    held = []

    def hold(latex):
        held.append(latex)
        return "\ue000%d\ue001" % (len(held) - 1)

    s = re.sub(r"\{\{f:([a-z0-9]+)\}\}",
               lambda m: hold(r"Fig.~\ref{fig:%s}" % m.group(1)), s)
    s = re.sub(r"\{\{t:([a-z0-9]+)\}\}",
               lambda m: hold(r"Table~\ref{tab:%s}" % m.group(1)), s)
    s = re.sub(r"\b(\d+)\^(-?\d+)\b",
               lambda m: hold(r"$%s^{%s}$" % (m.group(1), m.group(2))), s)

    s = esc(s)
    # markdown emphasis -> LaTeX, longest delimiters first
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s, flags=re.S)
    s = re.sub(r"(?<!\*)\*([^*\n]+?)\*", r"\\emph{\1}", s)
    s = re.sub(r"`([^`]+?)`", r"\\texttt{\1}", s)
    # citations [12], [13] -> \cite{ref12,ref13}
    s = re.sub(r"(\[\d+\](?:,\s*\[\d+\])*)",
               lambda m: r"\cite{" + ",".join(
                   "ref" + n for n in re.findall(r"\d+", m.group(1))) + "}", s)
    # IEEEtran renders a reference to a subsection as "VII-D" on its own, so
    # point at the subsection label rather than gluing a letter on the section.
    s = re.sub(r"Section~?\s+([IVX]+)-([A-Z])\b", r"Section~\\ref{sec:\1\2}", s)
    s = re.sub(r"Section\s+([IVX]+)\b", r"Section~\\ref{sec:\1}", s)
    # punctuation
    s = s.replace("—", "---").replace("–", "--")
    s = s.replace("“", "``").replace("”", "''")
    s = s.replace("’", "'").replace("‘", "`")
    s = s.replace("·", r"$\cdot$").replace("×", r"$\times$")
    # A straight " sets as a vertical typewriter quote in XeLaTeX. Pair them
    # off into ``...'' instead; an odd count means the paragraph is unbalanced,
    # which would flip every quote after it, so say so rather than guess.
    if s.count('"') % 2:
        print(f"  warning: odd number of quotes in: {s[:70]}...", file=sys.stderr)
    out_, open_ = [], True
    for ch in s:
        if ch == '"':
            out_.append("``" if open_ else "''")
            open_ = not open_
        else:
            out_.append(ch)
    s = "".join(out_)
    s = CJK.sub(r"\\zh{\1}", s)
    # put the held LaTeX back, now that nothing else will escape it
    s = re.sub("\ue000(\\d+)\ue001", lambda m: held[int(m.group(1))], s)
    if "\ue000" in s or "{{" in s:
        raise SystemExit("a placeholder or marker survived conversion: " + s[:120])
    return s


# ------------------------------------------------------------------ parse ---
lines = text.split("\n")
out, i, n = [], 0, len(lines)
title = ""
abstract, keywords = [], ""
meta = []
sec_roman = None
refs = []
para = []


def flush():
    if para:
        out.append(inline(" ".join(para).strip()))
        out.append("")
        para.clear()


while i < n:
    raw = lines[i]
    s = raw.strip()

    if s.startswith("# ") and not s.startswith("##"):
        title = s[2:].strip()
        i += 1
    elif s.startswith("@META "):
        meta.append(s[6:].strip())
        i += 1
    elif s == "@ABSTRACT":
        i += 1
        while i < n and lines[i].strip() and not lines[i].startswith("@"):
            abstract.append(lines[i].strip())
            i += 1
    elif s.startswith("@KEYWORDS "):
        keywords = s[10:].strip()
        i += 1
    elif s.startswith("@FIG "):
        flush()
        parts = [p.strip() for p in s[5:].split("|")]
        _, key, path, cap = parts[0], parts[1], parts[2], "|".join(parts[3:])
        # Paths in the Markdown are repo-relative; the .tex lives in
        # research/paper/, so re-base them from there.
        rel = os.path.relpath(path, os.path.join("research", "paper")
                              ).replace("\\", "/")
        out += [r"\begin{figure}[t]", r"\centering",
                r"\includegraphics[width=\columnwidth]{%s}" % rel,
                r"\caption{%s}" % inline(cap),
                r"\label{fig:%s}" % key, r"\end{figure}", ""]
        i += 1
    elif s.startswith("@EQ "):
        flush()
        # format is "@EQ | key | body", so the key is the second field
        key = s[4:].split("|")[1].strip()
        if key not in EQUATIONS:
            sys.exit(f"no hand-translation for equation {key!r}")
        out += [r"\begin{equation}", r"\label{eq:%s}" % key,
                EQUATIONS[key], r"\end{equation}", ""]
        i += 1
    elif s.startswith("@TABLE "):
        flush()
        head = s[7:]
        key, cap = head.split("|", 1)
        key, cap = key.strip(), cap.strip()
        i += 1
        rows = []
        while i < n and lines[i].strip().startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                rows.append(cells)
            i += 1
        ncol = max(len(r) for r in rows)
        star = "*" if key in SPAN_TABLES else ""
        colspec = "@{}l" + "c" * (ncol - 1) + "@{}"
        # Shrink a table to its container only if it would otherwise stick out:
        # a plain \resizebox would also magnify a narrow one.
        fit = r"\textwidth" if star else r"\columnwidth"
        out += [r"\begin{table%s}[t]" % star, r"\centering",
                r"\caption{%s}" % inline(cap), r"\label{tab:%s}" % key,
                r"\footnotesize",
                r"\resizebox{\ifdim\width>%s %s\else\width\fi}{!}{%%" % (fit, fit),
                r"\begin{tabular}{%s}" % colspec, r"\toprule"]
        for r_i, r in enumerate(rows):
            r = r + [""] * (ncol - len(r))
            out.append(" & ".join(inline(c) for c in r) + r" \\")
            if r_i == 0:
                out.append(r"\midrule")
        out += [r"\bottomrule", r"\end{tabular}", "}",
                r"\end{table%s}" % star, ""]
    elif s.startswith("## REFERENCES"):
        i += 1
        while i < n:
            ls = lines[i].strip()
            m = re.match(r"^\[(\d+)\]\s*(.+)$", ls)
            if m:
                refs.append((m.group(1), m.group(2)))
            i += 1
    elif s.startswith("## "):
        flush()
        head = s[3:].strip()
        m = re.match(r"([IVX]+)\.\s*(.+)", head)
        if m:
            sec_roman = m.group(1)
            out += [r"\section{%s}" % inline(title_case(m.group(2))),
                    r"\label{sec:%s}" % sec_roman, ""]
        else:
            out += [r"\section{%s}" % inline(head), ""]
        i += 1
    elif s.startswith("### "):
        flush()
        head = s[4:].strip()
        m = re.match(r"([A-Z])\.\s*(.+)", head)
        body = m.group(2) if m else head
        out += [r"\subsection{%s}" % inline(body), ""]
        if m and sec_roman:
            out.append(r"\label{sec:%s%s}" % (sec_roman, m.group(1)))
            out.append("")
        i += 1
    elif re.match(r"^\d+\.\s", s):
        flush()
        out.append(r"\begin{enumerate}")
        while i < n and re.match(r"^\d+\.\s", lines[i].strip()):
            out.append(r"\item " + inline(re.sub(r"^\d+\.\s*", "", lines[i].strip())))
            i += 1
        out += [r"\end{enumerate}", ""]
    elif re.match(r"^[-*]\s", s):
        flush()
        out.append(r"\begin{itemize}")
        while i < n and re.match(r"^[-*]\s", lines[i].strip()):
            out.append(r"\item " + inline(re.sub(r"^[-*]\s*", "", lines[i].strip())))
            i += 1
        out += [r"\end{itemize}", ""]
    elif s == "---" or s == "":
        flush()
        i += 1
    else:
        para.append(s)
        i += 1

flush()

# ---------------------------------------------------------------- assemble --
author = (r"\author{\IEEEauthorblockN{Anonymous submission}" "\n"
          r"\IEEEauthorblockA{Paper ID to be assigned by the chairs}}"
          if ANON else
          r"\author{\IEEEauthorblockN{Alma Nurul Salma (\zh{诺艾玛})}" "\n"
          r"\IEEEauthorblockA{Nanjing Xiaozhuang University (\zh{南京晓庄学院})\\" "\n"
          r"Student ID: L25020007\\" "\n"
          r"Email: almanurulsalma@gmail.com}}")

PRE = r"""%% ===========================================================================
%% IEEE CoG submission, generated from research/21_cog_paper.md
%% Do not edit by hand: regenerate with scripts/md_to_ieee.py
%%
%% Compile:  xelatex cog -> xelatex cog   (fontspec needs XeLaTeX)
%% ===========================================================================
\documentclass[conference]{IEEEtran}
\IEEEoverridecommandlockouts

\usepackage{fontspec}
\setmainfont{texgyretermes}[
  Extension = .otf,
  UprightFont = *-regular,
  BoldFont = *-bold,
  ItalicFont = *-italic,
  BoldItalicFont = *-bolditalic ]
\newfontfamily\cjkfont{NotoSerifSC}[Path=../proposal/, Extension=.ttf]
\newcommand{\zh}[1]{{\cjkfont #1}}
\usepackage{cite}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage[hidelinks]{hyperref}

\begin{document}

\title{%s}
%s
\maketitle

\begin{abstract}
%s
\end{abstract}

\begin{IEEEkeywords}
%s
\end{IEEEkeywords}

""" % (inline(title), author, inline(" ".join(abstract)), inline(keywords))

POST = ["", r"\begin{thebibliography}{99}"]
for num, body in refs:
    POST.append(r"\bibitem{ref%s} %s" % (num, inline(body)))
POST += [r"\end{thebibliography}", "", r"\end{document}", ""]

open(DST, "w", encoding="utf-8").write(PRE + "\n".join(out) + "\n".join(POST))
print(f"wrote {DST}")
print(f"  sections rendered, {len(refs)} bibliography entries, "
      f"{len(EQUATIONS)} hand-translated equations")
