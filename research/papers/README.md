# Reference papers

Deep breakdowns of the five papers this project stands on. Each is written to be read **instead
of** the PDF for most purposes, and each ends with what it means for this project specifically.

| Document | Paper | Venue |
|---|---|---|
| [`jiangjun-breakdown.md`](jiangjun-breakdown.md) | JiangJun: Mastering Xiangqi by Tackling Non-Transitivity | **TMLR**, July 2023 |
| [`tsinghua-passk-study-guide.md`](tsinghua-passk-study-guide.md) | Does RL Really Incentivize Reasoning Capacity in LLMs Beyond the Base Model? | **NeurIPS 2025 Oral** |
| [`psro-lanctot-2017.md`](psro-lanctot-2017.md) | A Unified Game-Theoretic Approach to Multiagent RL (PSRO) | **NIPS 2017** |
| [`spinning-tops-czarnecki-2020.md`](spinning-tops-czarnecki-2020.md) | Real World Games Look Like Spinning Tops | **NeurIPS 2020** |
| [`chinchilla-hoffmann-2022.md`](chinchilla-hoffmann-2022.md) | Training Compute-Optimal LLMs (Chinchilla) | **NeurIPS 2022** |

PDFs sit beside these files but are **gitignored** — each document carries the arXiv id, so
they can be re-downloaded.

## How they connect

```
        Spinning Tops (NeurIPS 2020)        PSRO (NIPS 2017)
        the geometry: why populations       the algorithm: how to
        are needed, Nash clustering         train against a population
                        \                   /
                         \                 /
                          JiangJun (TMLR 2023)
                          applies both to Xiangqi
                                   |
                                   | structure and writing style
                                   v
                          YOUR CoG PAPER
                                   ^
                                   | the genre your supervisor wants
                                   |
        Tsinghua pass@k (NeurIPS 2025)      Chinchilla (NeurIPS 2022)
        analyse a method rather than        what "capacity and data must
        propose one                         scale together" actually says
```

- **JiangJun's §4** (spinning top, Nash clustering, RPS cycles) is Czarnecki's apparatus
  applied to Xiangqi. **JiangJun's §5** (Populationer, Nash-weighted opponent sampling) is PSRO
  with MCTS as the oracle. Reading those two first makes JiangJun's contribution legible — and
  smaller than its abstract suggests.
- **Tsinghua** and **Spinning Tops** are the same *genre*: measure a structural property,
  propose no new method, land at NeurIPS. That genre is what Prof. Wu is pointing at.
- **Chinchilla** is where the "capacity and data must scale together" claim in your RQ3 comes
  from. The breakdown says precisely how far you may lean on it — and why your capacity
  ablation did not actually test it.

## Three venue corrections worth knowing

Each of these was checked against the source rather than assumed, and each was wrong in an
earlier draft:

1. **JiangJun is TMLR, not CoG 2023.** Page 1 of the PDF carries the TMLR running head. That
   is also why it is single-column Latin Modern — the TMLR template. **Do not copy its physical
   layout for an IEEE submission.**
2. **Chinchilla appears at NeurIPS 2022 under a different title** from its arXiv preprint:
   *An Empirical Analysis of Compute-Optimal Large Language Model Training*. Cite the
   conference title for the conference version.
3. **PSRO is NIPS 2017**, not NeurIPS — the conference was renamed in 2018.

## Things these documents flag in the papers themselves

Checked by hand, because the repo's rule is that a number you have not verified does not go in:

- **JiangJun's headline non-transitivity example is internally inconsistent as written.** §4.2
  says black beats red (0.62) *and* red beats black (0.63) — the same pair, both directions.
  The figure shows a proper 3-cycle, so the prose mislabels an edge. Cite the figure.
- **The Tsinghua ΔSE figures do not both reconcile.** GRPO's 43.9 checks out against their
  Table 3; the "RLOO's best 42.6" does not — RLOO's gap computes to 41.0, and 42.6 is DAPO's.
  The claim that RLOO is best, and that all gaps exceed 40, both hold.
- **Chinchilla's text and Table 3 disagree** on projected tokens and FLOPs for 175B and 280B
  models; MMLU is 67.5% in the abstract and 67.6% in Table 6.
- **Spinning Tops was a borderline accept.** The NeurIPS meta-review says so; it was taken
  because the perspective might spark new ideas. It is an influential hypothesis, not a settled
  result.

None of these undermine the papers. They are here so that if you quote a number, you quote one
that survives checking.
