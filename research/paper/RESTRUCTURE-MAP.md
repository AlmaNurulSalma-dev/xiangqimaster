# What moved where, and what I added

`research/paper/main.tex` is `research/proposal/main.tex` rearranged into the JiangJun
paper's section layout. **No sentence, figure, table, equation or citation was removed** —
verified mechanically, see "Checks" below.

## Section mapping

| JiangJun | This paper | Where its content came from |
|---|---|---|
| 1 Introduction | 1 Introduction | unchanged, **plus** a contributions bullet list (see Additions) |
| 2 Related Work | 2 Related Work | unchanged, incl. `tab:gap` |
| 3 Xiangqi: the Game | 3 Xiangqi: the Game | `fig:board` moved out of the Introduction; **new** descriptive prose |
| 4 Real-World Xiangqi Data Analysis | 4 Xiangqi Game Data | the **Data** paragraph moved out of Methodology; `fig:tensor` moved here; **new** linking prose |
| 5 JiangJun: the Method | 5 The Paradigm League: the Method | the old **Proposed Methodology**, with its run-in headings promoted to subsections: 5.1 Design · 5.2 Shared components · 5.3 The four agents · 5.4 Procedure · 5.5 Evaluation metrics |
| 6 Experiment Results | 6 Experiment Results | the old **Expected Results**: 6.1 Expected outcomes (H1–H3, `fig:elo`) · 6.2 Threats to validity |
| 7 Conclusion | 7 Conclusion | unchanged, **plus** the Contributions paragraph moved here from Expected Results |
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

## Additions — delete these if you want a pure move

Four places needed new words, because JiangJun's layout has sections your proposal had no
text for. Everything else is your own wording, moved verbatim.

1. **§3, one paragraph** describing the board, the cannon, the horse's leg and
   stalemate-is-a-loss. Without it §3 would be a figure with no text. The facts are the ones
   already stated in your Introduction and `fig:board`'s caption.
2. **§4, one paragraph** on the shared tensor encoding, to connect the Data paragraph to
   `fig:tensor` now that both live in §4.
3. **§1, a contributions bullet list.** JiangJun states its contributions in the
   Introduction. Yours are stated in full in §7, so this list is a short forward reference —
   **it does duplicate §7**, which is normal for this layout but is a real duplication. Cut
   it if your supervisor prefers contributions stated once.
4. **§7, the bridging phrase** "In detail, the contributions are:" where the moved
   Contributions paragraph joins the Conclusion.

## Checks run

- `\label`, `\includegraphics`, `\cite` and `\caption` counts: every one present in the
  proposal is present in the paper (7→12 labels, the 5 new ones being section cross-references).
- Word-multiset diff of the whole body, ignoring section names and run-in headings:
  **nothing lost**; the only differences are the four additions above.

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
