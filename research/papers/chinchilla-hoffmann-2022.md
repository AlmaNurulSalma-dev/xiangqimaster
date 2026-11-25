# Chinchilla — full breakdown

**arXiv title:** Training Compute-Optimal Large Language Models
**NeurIPS title:** *An Empirical Analysis of Compute-Optimal Large Language Model Training*
**Authors:** Jordan Hoffmann\*, Sebastian Borgeaud\*, Arthur Mensch\*, Elena Buchatskaya,
Trevor Cai, Eliza Rutherford, Diego de Las Casas, Lisa Anne Hendricks, Johannes Welbl,
Aidan Clark, Tom Hennigan, Eric Noland, Katie Millican, George van den Driessche, Bogdan Damoc,
Aurelia Guy, Simon Osindero, Karen Simonyan, Erich Elsen, Jack W. Rae, Oriol Vinyals,
Laurent Sifre\* — DeepMind (\*equal contribution)
**Venue: NeurIPS 2022.** ⚠ **The paper appears in the proceedings under a different title**
from the arXiv preprint. Cite the NeurIPS title for the conference version.
**arXiv:** 2203.15556, v1 only, 29 March 2022

> **Why this paper is in your folder.** Your RQ3 concludes that the binding constraint is
> "model capacity in combination with the volume of training signal" — and your consultation
> report cites this paper for the claim that model size and data must scale **together**. This
> is where that claim comes from, and knowing it precisely tells you how far you may lean on it.

---

## Part I — The claim

### 1. One sentence

For a fixed compute budget, **model size and training tokens should be scaled in equal
proportion**. Double the parameters, double the data.

### 2. Why it mattered

The prevailing recommendation, from Kaplan et al. (2020), was that model size should grow much
faster than data. The field followed it, and the result was a generation of models that this
paper calls **"significantly undertrained"**:

| Model | Parameters | Training tokens |
|---|---|---|
| LaMDA | 137B | 168B |
| GPT-3 | 175B | 300B |
| Jurassic-1 | 178B | 300B |
| Gopher | 280B | 300B |
| MT-NLG | 530B | 270B |
| **Chinchilla** | **70B** | **1.4T** |

Everything above Chinchilla in that table is trained on roughly the same amount of data while
growing the model by up to 7×. The paper's argument is that this is the wrong allocation of a
fixed budget.

### 3. The evidence base

Over **400 models**, 70M to >16B parameters, trained on 5B to 500B tokens. Compute is
approximated throughout as **FLOPs(N, D) ≈ 6ND**.

---

## Part II — Three independent estimates

The paper's rhetorical strategy is worth studying on its own: it answers the same question
three ways, with different assumptions, and shows the answers agree.

### 4. Approach 1 — fix model sizes, vary training length

Train a family (70M to >10B) for **4 different numbers of training sequences each**, with the
learning rate decaying 10× over a horizon that varies by 16×. Smooth and interpolate each
training-loss curve to get a FLOP→loss mapping. At each of 1,500 log-spaced FLOP values, take
the run with the lowest loss; that gives the efficient (N, D). Fit power laws.

**Result: a = 0.50, b = 0.50.**

### 5. Approach 2 — IsoFLOP profiles

Choose **9 FLOP budgets** from 6×10¹⁸ to 3×10²¹. For each, vary model size (up to 16B) and set
the token count so total FLOPs stay fixed, with the cosine schedule length matched to the token
count. Plot final loss against parameter count and **fit a parabola**; its minimum is the
optimal N for that budget.

**Result: a = 0.49, b = 0.51.**

### 6. Approach 3 — fit a parametric loss surface

$$\hat{L}(N, D) = E + \frac{A}{N^{\alpha}} + \frac{B}{D^{\beta}}$$

Three interpretable terms: **E** the irreducible entropy of the text, **A/N^α** the penalty for
finite model size, **B/D^β** the penalty for finite training. Fit by minimising a Huber loss
(δ = 10⁻³) on log-residuals with L-BFGS from a grid of initialisations.

The efficient frontier is then obtained by minimising L̂ subject to 6ND = C:

$$N_{opt}(C) = G\left(\frac{C}{6}\right)^{a}, \quad D_{opt}(C) = G^{-1}\left(\frac{C}{6}\right)^{b}, \quad G = \left(\frac{\alpha A}{\beta B}\right)^{\frac{1}{\alpha+\beta}}, \quad a = \frac{\beta}{\alpha+\beta},\; b = \frac{\alpha}{\alpha+\beta}$$

**Result: a = 0.46, b = 0.54.**

> **Unverified numbers — check before citing.** The commonly quoted fitted coefficients
> (E ≈ 1.69, A ≈ 406.4, B ≈ 410.7, α ≈ 0.34, β ≈ 0.28) did not come back in the verbatim text
> I could read, and they do not quite reproduce the paper's own exponents: β/(α+β) ≈ 0.45 and
> α/(α+β) ≈ 0.55 against the reported 0.46 and 0.54. Treat them as approximate until you see
> Appendix D.2 in the PDF.

### 7. The three answers side by side (Table 2)

| | a (for N_opt) | b (for D_opt) |
|---|---|---|
| Approach 1 | 0.50 | 0.50 |
| Approach 2 | 0.49 | 0.51 |
| Approach 3 | 0.46 | 0.54 |
| **Kaplan et al. (2020)** | **0.73** | **0.27** |

Three methods cluster near 0.5/0.5; the prior consensus sat at 0.73/0.27. **That gap is the
paper.**

### 8. The "20 tokens per parameter" rule

Widely quoted, and it is a *derivation*, not a sentence in the paper: Chinchilla's
1.4T tokens ÷ 70B parameters = **20**. Use it as a rule of thumb and say where it comes from.

---

## Part III — Why Kaplan et al. got a different answer

This is the most instructive part of the paper for your purposes, because it is a
methodological critique, not a scaling result.

Kaplan et al. used a **fixed learning-rate schedule and token count for all models**. This
paper argues that cannot model how those hyperparameters affect loss — when the schedule is
matched to the actual token count, the best final loss is reached regardless of model size.

Concretely: Kaplan's intermediate losses come from a schedule set for 130B tokens, so for runs
with fewer tokens the reported loss is **overestimated**. Training on less data looks worse
than it is, which biases the conclusion towards "grow the model, not the data".

Add that Kaplan's models were mostly **under 100M parameters**, while this paper goes to 16B
and observes slight curvature in the FLOP–loss frontier.

**The lesson that transfers to any empirical study:** a hyperparameter held fixed "for
fairness" across conditions can silently handicap some of them. The fair-looking choice was the
confound.

> **This is directly relevant to your RQ3.** Your conditions do not share a training budget in
> units of compute — matched self-play steps for the RL agents, a fixed corpus for imitation,
> nothing for minimax. If a lever looks flat, ask whether the protocol handicapped it, exactly
> as the fixed schedule handicapped Kaplan's short runs.

---

## Part IV — Chinchilla itself

### 9. The model

70B parameters, **1.4 trillion tokens** of MassiveText, at the **same compute budget as Gopher**
(5.76×10²³ FLOPs) which used 280B parameters and 300B tokens.

| | Gopher 280B | Chinchilla 70B |
|---|---|---|
| Layers | 80 | 80 |
| Heads | 128 | 64 |
| Key/value size | 128 | 128 |
| d_model | 16,384 | 8,192 |
| Max LR | 4×10⁻⁵ | 1×10⁻⁴ |
| Batch | 3M–6M tokens | 1.5M–3M tokens |

Other differences: **AdamW** instead of Adam; a slightly modified SentencePiece tokenizer
without NFKC normalisation (94.15% token overlap with Gopher's); a float32 copy of the weights
in the optimiser state.

### 10. Results

| Benchmark | Chinchilla | Comparison |
|---|---|---|
| **MMLU** (5-shot) | **67.6%** | Gopher 60.0%, GPT-3 43.9%; random 25.0%, average human rater 34.5%, expert 89.8% |
| WikiText-103 perplexity | 7.16 | Gopher 7.75 |
| The Pile | better on **all** subsets vs Gopher | vs Jurassic-1, better on all but `dm_mathematics` and `ubuntu_irc` |
| LAMBADA | 77.4% | Gopher 74.5%, GPT-3 76.2%, MT-NLG 76.6% |
| RACE-m / RACE-h | 86.8% / 82.3% | both >10 points above Gopher |
| BIG-bench (avg) | 65.1% | Gopher 54.4%; worse on only 4 of 62 tasks |

> **Internal inconsistency to be aware of:** the abstract says MMLU **67.5%**; Table 6 says
> **67.6%**. Minor, but if you quote it, quote the table.

### 11. Limitations the paper states

- Extrapolating many orders of magnitude carries "significant uncertainty"; the projections
  assume a power law that "may want to include potential curvature" at large sizes.
- Approach 3 predicts even smaller optimal models at large budgets; low-compute points have
  larger residuals and are down-weighted by the Huber loss.
- **Benchmark gains may be inflated by train/test leakage**, since Chinchilla saw 4× more data.
  The authors lean on MMLU, BIG-bench and closed-book QA partly for this reason — a nice
  example of an author pre-empting their own strongest objection.
- The analysis assumes the **infinite-data regime** (fewer tokens consumed than the corpus
  holds); all runs are under one epoch.
- Only two large comparable runs at scale.
- Chinchilla still shows bias and toxicity, described as less than Gopher's.

Also note: the paper's **text and Table 3 disagree** on projected tokens and FLOPs for 175B and
280B models (text: >4.2T tokens and 4.41×10²⁴ FLOPs for 175B; table: 3.7T and 3.85×10²⁴).
Report that as an inconsistency, not a settled number.

---

## Part V — What it means for your project

### 12. What you may legitimately claim

Your consultation report says the ceiling is "model capacity in combination with the volume of
training signal — a relationship that has been characterised quantitatively in other domains,
where model size and data must be scaled together for either to help."

That is a **fair** use of this paper: an analogy, explicitly flagged as from another domain.

### 13. What you may not claim

- **Not the exponents.** 0.5/0.5 is fitted on transformer language models trained under one
  epoch on text. Nothing here licenses it for a 1.15M-parameter policy–value network on Xiangqi
  self-play.
- **Not "20 tokens per parameter"** as a target for your network.
- **Not that your ceiling is a scaling-law ceiling.** You quadrupled capacity (1.15M → 4.85M)
  and saw a 43-Elo change inside a ±78 interval. Chinchilla's framework would say: of course —
  **you scaled capacity without scaling data**, which is precisely the allocation it argues
  against. Your experiment did not test the scaling hypothesis; it tested one half of it.

### 14. The experiment this paper actually suggests to you

If you want to make the RQ3 claim properly rather than by analogy, the Chinchilla-shaped
experiment is an **IsoFLOP profile**: fix a GPU-hour budget, and sweep the split between network
size and training data (or self-play games) at that fixed budget. If the resulting curve is flat,
you have evidence that the allocation is not what binds you — and that is a much stronger
statement than "we changed one lever and nothing happened."

It is not cheap, but it is the honest version, and it is a legitimate answer to "how do you know
it is scale and not allocation?"

### 15. What to take from it stylistically

Three things your own writing can borrow directly:

1. **Answer the question three independent ways and show they agree.** Far more convincing than
   one method with tight error bars.
2. **Make the correction of prior work a methodological argument**, not a results table: *this
   is the design choice that produced the wrong answer, and here is why.*
3. **Name the objection to your own headline result before a reviewer does** — as they do with
   train/test leakage — and say which evidence you therefore lean on instead.

---

## Related reading in this folder

- [`tsinghua-passk-study-guide.md`](tsinghua-passk-study-guide.md) — the other "measure what is
  really going on" paper, and the one your supervisor pointed at
- [`jiangjun-breakdown.md`](jiangjun-breakdown.md) — compute scale as a limiting factor, stated
  rather than analysed
