# The Tsinghua pass@k paper — full study guide

**Title:** Does Reinforcement Learning Really Incentivize Reasoning Capacity in LLMs Beyond the
Base Model?
**Authors:** Yang Yue¹\*†, Zhiqi Chen¹\*, Rui Lu¹, Andrew Zhao¹, Zhaokai Wang², Yang Yue¹,
Shiji Song¹, Gao Huang¹✉ — ¹LeapLab, Tsinghua University · ²Shanghai Jiao Tong University
(\*equal contribution · †project lead · ✉corresponding)
**"Yang Yue" genuinely appears twice** — two different people. Verified in the PDF, not a
metadata glitch.
**Venue: NeurIPS 2025 Oral**; also ICML 2025 AI4MATH workshop best paper.
**arXiv:** 2504.13837 · v1 Apr 2025 → v5 Nov 2025 (the PDF here is dated 25 Nov 2025) ·
31 pages, 27 figures · Project page: limit-of-RLVR.github.io
**Local copy:** `tsinghua-2504.13837.pdf`

> **Why your supervisor sent you this.** Not for the LLMs. For the **shape of the paper**: take
> a method everyone agrees works, do not improve it, design a measurement that asks *what it is
> actually doing*, and report the answer even when it deflates the method. It won a NeurIPS
> Oral proposing nothing new.
>
> Read **§2.2 and §3's evaluation protocol** closely. That is the part you will mirror.

---

## Part I — The argument

### 1. The setup

**RLVR** — reinforcement learning with verifiable rewards — trains an LLM on problems whose
answers can be checked automatically (maths, code, geometry), rewarding correct ones.

Everyone observed: RLVR models beat their base models. The assumed explanation: RL teaches new
reasoning.

### 2. The move

Ask *how you would tell*. If you sample **one** answer, a model that is better at **picking**
the right answer is indistinguishable from a model that **knows more**. To separate them, let
the base model try many times:

- **pass@1** — sample once. Right? → **reliability**.
- **pass@k** — sample k times. Did **any** succeed? → **reach**: is the solution anywhere in
  what this model can produce?

### 3. The finding

At small k the RL model wins. **At large k the base model catches up and overtakes.**

So RL did not add solutions beyond the base model's reach — it **concentrated probability** on
solutions the base model could already produce, but rarely. In the paper's words, the current
setup "does not elicit fundamentally new reasoning patterns", and RLVR reasoning "originates
from and is bounded by the base model."

And there is a cost: the base model solves problems the RL model no longer solves **at all**.
**RL trades reach for reliability.**

---

## Part II — The instrument

### 4. Definition

Sample k outputs for a problem; pass@k = 1 if **at least one** passes verification, else 0;
average over the dataset. Borrowed from code generation (Chen et al., 2021) and extended to all
verifiable-reward tasks.

### 5. Why not Best-of-N or majority voting

Both need a **selector** — a reward model or a vote. If the selector picks wrong, a correct
answer that *was generated* gets discarded, and the model is scored as having failed when it
had not.

pass@k deliberately removes the selector. **To measure a boundary, remove everything that could
hide it.** This is the single design instinct most worth stealing.

### 6. The low-variance estimator (Appendix A.2, Eq. 2) — verified in the PDF

Sampling exactly k outputs and checking gives a high-variance estimate. Instead generate n ≥ k
samples, count cᵢ correct for problem i, and compute

$$\mathrm{pass@}k := \mathbb{E}_{x_i \sim D}\left[\, 1 - \frac{\binom{n - c_i}{k}}{\binom{n}{k}} \,\right]$$

In words: **one minus the probability that all k drawn samples land among the wrong ones.** One
expensive sampling run of n gives you the **entire curve** for every k ≤ n. Learn this trick;
you will want it.

### 7. Settings

- **n** = the largest k plotted, "typically 128, 256, or 1024". n = 128 for MATH500, Minerva,
  GSM8K; n = 1024 for AMC23 and AIME24; Olympiad uses 128 for Qwen and 1024 for LLaMA-3.1-8B
  "due to its relatively lower base model capacity".
- **Temperature 0.6, top-p 0.95**, max 16,384 generated tokens — identical for base and RL
  model.
- Base models evaluated **zero-shot**, with the same prompt as RL training, so no in-context
  advantage.
- RL training (for their own runs): VeRL, prompt batch 128, 8 responses per prompt, 8,192-token
  rollouts, temperature 1.0, **KL term removed** (following DAPO and Oat-Zero); 32k response
  length for coding.
- **Temperature sweep:** base performance drops above T = 1.0; RL performance stays stable.

---

## Part III — Answering the obvious objection

A reviewer's first reaction: *at k = 1024 the base model is just guessing.* Three answers, and
this is the most instructive section in the paper.

### 8. Lead with the domain where it cannot apply

**Code is self-verifying.** Passing every unit test by luck is essentially impossible, so the
code results need no defence at all.

### 9. Read the reasoning by hand

For the hardest solved problems — average accuracy strictly between 0% and 5% — they manually
inspect chains of thought:

| Benchmark | Base | RL |
|---|---|---|
| GSM8K | 24 of 25 valid | 23 of 25 valid |
| AIME24 | 5 of 6 valid | 4 of 6 valid |
| Visual reasoning | 7 of 8 hardest had a correct CoT, for both models | |

### 10. Filter the guessable away — and call the filter weak

Qwen2.5-7B-Base sometimes answers AIME24 **directly, without a chain of thought**. Problems
answered correctly with low but non-zero probability are removed, keeping **18 of 30**
questions. The paper calls this filter **"heuristic"** itself.

**Lesson:** the anticipated objection is answered with evidence *inside* the paper, and the
weakest guard is labelled as weak. That honesty is part of why it was taken seriously.

---

## Part IV — Scope and results

### 11. Three domains, many models, six algorithms

| | |
|---|---|
| **Maths** | Qwen2.5-7B/14B/32B base, LLaMA-3.1-8B; RLVR checkpoints from SimpleRLZoo (GRPO), Oat-Zero-7B, DAPO-32B. GSM8K, MATH500, Minerva, OlympiadBench, AIME24, AMC23, Omni-MATH-Rule (2,000 train / 821 in-domain test; MATH500 out-of-domain) |
| **Code** | Qwen2.5-7B-Instruct-1M vs CodeR1-Zero (12K LeetCode+TACO, 832 steps); DeepSeek-R1-Distill-Qwen-14B vs DeepCoder-14B. LiveCodeBench v5 (279 problems), HumanEval+, MBPP+ |
| **Vision** | Qwen2.5-VL-7B via EasyR1 on Geometry3K; MathVista, MathVision (multiple-choice removed) |
| **Algorithms** | **PPO, GRPO, Reinforce++, RLOO, ReMax, DAPO** — re-implemented in one framework so the comparison is controlled |

### 12. The scissors — the clearest table in the paper

Qwen2.5-7B base with GRPO, pass@1 / pass@256:

| | Omni-Train | Omni-Test | MATH500 |
|---|---|---|---|
| **Base model** | 9.9 / **67.2** | 10.2 / **69.1** | 34.5 / **96.2** |
| RL step 150 | 26.1 / 66.3 | 25.1 / 68.3 | 74.4 / 97.2 |
| RL step 300 | 33.6 / 65.3 | 27.1 / 66.6 | 75.4 / 96.0 |
| RL step 450 | **42.5** / 64.3 | **28.3** / 63.9 | **76.3** / 95.4 |

**pass@1 more than quadruples on Omni-Train; pass@256 falls steadily.** The longer you train,
the more reliable and the narrower the model becomes. One number up and one down, from the same
runs, in six rows.

### 13. Other anchors

- **Minerva, 32B:** the base model beats the RL model by about **9%** at k = 128.
- **AIME24**, Oat-Zero-7B and DAPO-32B: RL starts nearly **30% higher** at small k, then is
  overtaken.
- **Coverage, AIME24:** base solves **23** of 30; SimpleRL solves **19** — and every problem
  the RL model solves, the base model also solves. **A strict subset.**
- **Coverage, LiveCodeBench:** base 23, Coder-R1 20, with **one** exception (index 430). The
  subset relation is nearly, not perfectly, exact — and they report the exception rather than
  rounding it away.

### 14. Algorithm comparison (Table 3) and the sampling-efficiency gap

ΔSE is defined in the paper as the difference between **an RL model's pass@1** and the **base
model's pass@256** (k = 256 as a proxy for the upper bound). Omni-MATH-Test:

| Model | pass@1 | pass@256 | ΔSE computed as 69.1 − pass@1 |
|---|---|---|---|
| Qwen2.5-7B (base) | 10.2 | **69.1** | — |
| GRPO | 25.1 | 68.3 | **44.0** |
| PPO | 26.8 | 69.2 | 42.3 |
| ReMax | 23.8 | 67.5 | 45.3 |
| **RLOO** | **28.1** | 69.2 | **41.0** |
| Reinforce++ | 28.0 | 69.7 | 41.1 |
| DAPO | 26.5 | 67.0 | **42.6** |

The paper writes that ΔSE ranges "from GRPO's 43.9 to RLOO's best 42.6 on the in-domain test
set", and that it "remains consistently above 40 points".

> **Arithmetic check, done here.** GRPO reconciles: 69.1 − 25.1 = 44.0 ≈ 43.9 (rounding).
> "Above 40 points" holds: the minimum is 41.0. **But 42.6 is DAPO's gap, not RLOO's** — RLOO's
> computes to 41.0, and RLOO *is* the best (smallest gap), so the claim is right and the number
> attached to it belongs to a different row. Check against the PDF before quoting those two
> figures; the **definition** and the **"above 40"** claim are sound.

The substantive point survives intact: **six algorithms, all within a few points, none escaping
the base model's boundary.** On MATH500 every algorithm's pass@256 lands between 96.4 and 97.4,
against the base model's 96.2.

### 15. Rollouts and KL

Raising rollouts n from 8 to 32 gives "slightly" better pass@k, but training was cut to 220
steps so pass@1 had not converged — and the n=32 model is still eventually overtaken by the
base. A KL coefficient of 0.001 gives similar pass@1 but **much lower pass@128**.

---

## Part V — Three converging explanations

They do not stop at the curve. They triangulate, and this is the methodological heart.

### 16. Accuracy distribution

RLVR raises the frequency of problems solved near-always and drains the 10–20% band — **but it
also raises the count of problems solved never**. Average gains come from sharpening problems
the base already solved sometimes.

### 17. Perplexity

$$\mathrm{PPL}_m(Y \mid x) = \exp\left(-\frac{1}{T}\sum_{t=1}^{T} \log P(y_t \mid x, y_{<t})\right)$$

Setup: two random AIME24 problems; 16 responses each from Qwen2.5-7B-Base and
SimpleRL-Qwen2.5-7B; 8 from OpenAI o1. The RL model's responses, scored **under the base
model**, sit in the **lower portion of the base model's own distribution** — i.e. they are
responses the base model was already likely to produce. **The RL model is sampling from inside
the base model's support.**

### 18. Entropy — and the control that makes the paper

RL lowers output entropy. So maybe the base model only wins at large k because it is more
random? They test it directly: **raise the RL model's temperature until its entropy matches the
base model's** at T = 0.6 (on AMC23 the RL model needs T = 0.9 to reach entropy 0.47, against
0.22 at T = 0.6).

The entropy-matched RL model **still loses at large k**. Reduced entropy alone does not account
for it.

> **This is the move to copy.** Name the most plausible alternative explanation for your result,
> build the experiment that would have supported it, run it, and report that it does not. It is
> the difference between a finding and an assertion.

### 19. The framing (Appendix C)

The language action space is "exponentially larger" than Go or Atari, so a pretrained prior is
what makes exploration possible at all — but it is a **"double-edged sword"**: policy gradients
raise the likelihood of rewarded responses **already in the prior**, so the trained policy
"tends to produce responses already present in the prior."

---

## Part VI — The contrast that turns a negative into a paper

### 20. Distillation

If RL is bounded by the base model, what is not? **Distillation from a stronger teacher.**

DeepSeek-R1-Distill-Qwen-7B against its base (Qwen2.5-Math-7B), an RL model, and an instruct
model: the distilled model's pass@k curve is **consistently and significantly above the base
across all k**. It really does acquire reasoning the base lacks.

Without this section the finding is "RL disappoints". With it, the finding is:

> **The boundary is set by where the knowledge comes from, not by how hard you optimise.**

RL and distillation land on opposite sides of that line.

**For you this is the most important structural lesson in the paper.** A deflating result needs
a contrast case that *moves*, or reviewers read it as a failed experiment.

---

## Part VII — Limitations and the state of the debate

### 21. What they concede

- pass@k measures the **boundary**, not practical utility. If you sample once, you want the RL
  model. They explicitly do not measure Best-of-N utility.
- Maths grading uses final answers, so "hacking" is possible; the AIME24 filter is heuristic.
- One RL checkpoint per family; k capped at 1024; the rollout ablation stopped at 220 steps.
- **Open question:** whether *scaling* RLVR could eventually break the boundary. They do not
  claim it cannot. They suggest the gap may come from weak exploration in a vast language
  space, or the absence of multi-turn agent–environment interaction.

### 22. Where it sits in the literature

- **Dang et al. (2025)** saw pass@k decline after RLVR but, the paper says, were "limited in
  scope" and did not compare base and RL models directly.
- **DeepSeekMath** (Shao et al., 2024) saw similar trends in one instruction-tuned model on two
  benchmarks.
- **Oat-Zero**, **"Echo chamber"** (Zhao et al., 2025) and **Shah et al. (2025)** all argue
  reflection behaviours come from the base model.

---

## Part VIII — Mapping it onto your Xiangqi project

### 23. Your project already contains the paper's experiment — with one correction

The Tsinghua comparison is **a model versus the model it was built from**. You have two such
pairs already trained:

| Their comparison | Your equivalent |
|---|---|
| base LLM vs RLVR model | **IL network (M2) vs IL→PPO (M3b)** |
| base model vs the thing searching over it | **IL network vs MCTS (M4)** |

> ⚠ **The correction that matters.** M4 is warm-started from the M2 checkpoint **but is then
> trained further**, so its weights are *not* M2's — verified by comparing the two
> checkpoints, whose first convolution differs in both checksum and mean. "MCTS 1691 vs IL
> 1597" is therefore **not** one network with and without search, and a reviewer would say so
> immediately.
>
> The fix is cheap: run the analysis with MCTS searching the **frozen M2 checkpoint**.
> `MCTSAgent` takes a network as an argument, so this needs **no training at all**. That
> isolates search exactly. Keep the trained `mcts_v2` as a separate arm — it then answers a
> different and also interesting question: **how much of M4's strength is search, and how much
> is the extra training?**

### 24. The question, translated

> Does search **find moves the network would never play**, or does it merely **pick better among
> moves the network already ranks highly**?

If the second, you have the Xiangqi analogue: **search reweights, it does not discover.**

### 25. A concrete design, with each of their analyses translated

| Their analysis | Your version |
|---|---|
| **pass@k curve** | For held-out positions, take the IL policy's top-k moves and ask whether **any** is engine-approved (within ~50 cp of Pikafish's best). Sweep k = 1, 3, 5, 10, 20, 50. Network alone vs network+search. |
| **Coverage** | The set of positions where each finds an approved move. Is the search agent's set a **subset** of the network's, as AIME24 was? |
| **Perplexity** | The probability the IL policy assigns to the move MCTS chose. Consistently high ⇒ search is selecting from the prior, not escaping it. |
| **Entropy control** | Policy entropy of IL vs IL→PPO — and the matching trick: sharpen or flatten one until entropies match, then re-measure. Your RQ2 already shows PPO degrades IL by ~245 Elo; entropy collapse is the obvious mechanism and is one measurement away. |
| **Distillation contrast** | **You already have it.** `distill_pikafish` learns from a stronger teacher — exactly their positive control. Does its curve exceed the human-IL network's, as R1-Distill exceeded its base? |

**Cost: no new training.** IL, IL→PPO, MCTS, both distilled nets and Pikafish are on disk. This
is inference and bookkeeping.

### 26. Where you are stronger than the paper you are mirroring

Their conceded weakness is the verifier: grading maths by final answers invites guessing, and
their filter is "heuristic", costing them a whole subsection of defence.

**You have an engine that scores every move to a few centipawns.** The objection that cost them
a subsection barely applies to you. Say so explicitly when you write this up — it is a genuine
methodological advantage, not a rhetorical one.

### 27. And the caution

Your existing results already point the same way — four levers flat, only search moving the
needle, RL degrading imitation. That is a strength (you are explaining a result you already
have, not fishing) **and** a risk: it is easy to design an analysis that can only confirm what
you expect. Pre-commit to the falsifier in `../../status.md` before you run it.

---

## Part IX — How to read it

1. **§2.2** — pass@k, why not Best-of-N, the guessing problem. *The instrument.*
2. **§3's evaluation protocol** — temperature, n, zero-shot, matched prompts. *The discipline.*
3. **Figure 1 (right) and the training-dynamics table** — *the scissors.*
4. **§4.1** — accuracy distribution and perplexity. *How to argue a mechanism.*
5. **§4.2** — distillation. *How a negative result becomes a positive paper.*
6. **§4.5** — the entropy control. *How to kill your own best alternative explanation.*
7. **Appendix A.2** — the estimator. *You will use this.*

Skip unless curious: the LLM-specific algorithm definitions (A.1), prompt templates (E), most
of Appendix D.

---

## Part X — What to tell Prof. Wu

You promised him regular updates and one or two concrete research questions after the rewrite.
The rewrite is done. The substantive things you can say:

1. You already have the paper's comparison structure — with the honest caveat that the trained
   MCTS agent's weights have moved, so the clean version searches the **frozen** imitation
   checkpoint.
2. **Pikafish gives you a stronger verifier than theirs**, so the guessing objection that cost
   them a subsection barely applies.
3. You already have their **distillation control** trained.

Then ask the one question that decides the scope: **does this analysis go in the CoG paper, or
is it the separate NeurIPS-style paper?** They are different papers, and the answer changes
what you write next.

---

## Related reading in this folder

- [`jiangjun-breakdown.md`](jiangjun-breakdown.md) — the structure your rewrite follows
- [`spinning-tops-czarnecki-2020.md`](spinning-tops-czarnecki-2020.md) — the same genre
  (measure a structural property, propose no method) at NeurIPS 2020
- [`chinchilla-hoffmann-2022.md`](chinchilla-hoffmann-2022.md) — what your RQ3 scaling claim
  leans on, and how far it may lean
