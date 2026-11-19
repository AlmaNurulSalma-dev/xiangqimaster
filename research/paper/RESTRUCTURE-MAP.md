# What moved where, and what I added

`research/paper/main.tex` is `research/proposal/main.tex` rearranged into the JiangJun
paper's section layout. **No sentence, figure, table, equation or citation was removed** —
verified mechanically, see "Checks" below.

## Section mapping

| JiangJun | This paper | Where its content came from |
|---|---|---|
| 1 Introduction | 1 Introduction | unchanged |
| 2 Related Work | 2 Related Work | unchanged, incl. `tab:gap` |
| 3 Xiangqi: the Game | 3 Xiangqi: the Game | `fig:board` plus the game-description clause, both moved out of the Introduction |
| 4 Real-World Xiangqi Data Analysis | 4 Xiangqi Game Data | the **Data** paragraph moved out of Methodology; `fig:tensor` moved here |
| 5 JiangJun: the Method | 5 The Paradigm League: the Method | the old **Proposed Methodology**, with its run-in headings promoted to subsections: 5.1 Design · 5.2 Shared components · 5.3 The four agents · 5.4 Procedure · 5.5 Evaluation metrics |
| 6 Experiment Results | 6 Experiment Results | the old **Expected Results**: 6.1 Expected outcomes (H1–H3, `fig:elo`) · 6.2 Threats to validity |
| 7 Conclusion | 7 Conclusion | unchanged, plus the **Contributions** paragraph moved here from Expected Results |
| Appendices | Appendix A: Schedule | the **Timeline** paragraph and `tab:timeline`, which have no JiangJun analogue |

## Everything that had to survive, and did

| Item | Old location | New location |
|---|---|---|
| `fig:board` (board + moves) | Introduction | §3 |
| `fig:tensor` (14×10×9 encoding) | Methodology | §4 |
| `fig:arch` (the apparatus) | Methodology | §5.1 |
| `fig:elo` (Elo bars + head-to-head) | Expected Results | §6.1 |
| `tab:gap` (prior-work gap) | Related Work | §2 |
| `tab:timeline` (schedule) | Expected Results | Appendix A |
| `eq:elo` (expected score) | Methodology | §5.5 |
| all 10 citations | — | unchanged |
| abstract, keywords, title, author | — | unchanged |

## Additions: one word

The four short passages that an earlier version of this file listed have been **deleted**.
The paper is a move, not a rewrite: the word-multiset diff against the proposal reports
`LOST: NONE`, and the only addition is the single word "is", explained below.

The five `\label{sec:*}` anchors are kept. They add no words and produce no output; they are
there so sections can be cross-referenced later. LaTeX does not warn about unused labels.

### Section 3 now carries one of your own sentences

Section 3 was left holding only `fig:board`, which floats to the top of a page, so its
heading would have been followed immediately by section 4's. Fixed by **moving** the
descriptive clause out of the Introduction's "Motivation and problem" sentence:

- Introduction, before: "...are unanswered, especially for *Xiangqi* (象棋, Chinese
  Chess)---a culturally major but academically under-served game with a larger 9x10 board,
  higher branching than chess, a cannon that captures by jumping a screen, and the unusual
  rule that *stalemate is a loss* (Fig. 1)."
- Introduction, after: "...are unanswered, especially for *Xiangqi* (象棋, Chinese Chess)."
- Section 3 now opens with that clause, turned into a standalone sentence.

**Exact cost: one word.** The word diff reports `ADDED: {is, emph, Xiangqi, zh, Chinese,
Chess}` — `emph` and `zh` are LaTeX macros, and `Xiangqi (象棋, Chinese Chess)` is the name
repeated from the sentence the clause was split out of, because a standalone sentence needs
a subject. The only new English word in the whole paper is **"is"**. `LOST` remains `NONE`.

## Checks run

- `\label`, `\includegraphics`, `\cite` and `\caption` counts: every one present in the
  proposal is present in the paper (7→12 labels, the 5 new ones being section cross-references).
- Word-multiset diff of the whole body, ignoring section names and run-in headings:
  **nothing lost**; one word added (see Section 3 above).

## Not done

**The PDF is not built** — no LaTeX toolchain is installed on this machine (`xelatex`,
`latexmk` and `tectonic` are all absent, and there is no MiKTeX or TeX Live in the usual
Windows locations). The file needs XeLaTeX because of `fontspec`. Figures, `NotoSerifSC.ttf`
and `references.bib` are referenced from `../proposal/` rather than copied, so build from
this directory:

```
cd research/paper
xelatex main && bibtex main && xelatex main && xelatex main
```

Overleaf will also work if you upload `research/paper/` and `research/proposal/` together.

## One content note, not acted on

`fig:elo`'s caption says the MCTS agent "dominates its column". In the repaired head-to-head
matrix it scores **0.50 against IL**, so it does not. The caption is carried over unchanged
because you asked for a move, not a rewrite — but it should be corrected before submission.
