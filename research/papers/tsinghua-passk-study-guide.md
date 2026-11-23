# Study guide: the Tsinghua pass@k paper

**Paper:** "Does Reinforcement Learning Really Incentivize Reasoning Capacity in LLMs Beyond
the Base Model?"
**Authors:** Yang Yue¹*†, Zhiqi Chen¹*, Rui Lu¹, Andrew Zhao¹, Zhaokai Wang², Yang Yue¹,
Shiji Song¹, Gao Huang¹ — ¹LeapLab, Tsinghua University · ²Shanghai Jiao Tong University
(*equal contribution, †project lead. **"Yang Yue" really does appear twice** — two different
people, verified in the PDF, not a metadata glitch.)
**arXiv:** 2504.13837 · v1 Apr 2025 → v5 Nov 2025 · 31 pages, 27 figures
**Published:** NeurIPS 2025 **Oral**; ICML 2025 AI4MATH workshop best paper
**Local copy:** `research/papers/tsinghua-2504.13837.pdf`

> Written in English to match `jiangjun-breakdown.md` and because the vocabulary is the
> vocabulary you will use in your own paper. Facts below were checked against the PDF where
> the source mattered; two places where I could not reproduce a number are flagged.

---

## 0. Why your supervisor sent you this

Prof. Wu is not asking you to work on LLMs. He is pointing at the **shape of the paper**:

> Take a method everyone agrees works. Do not improve it. Design a measurement that asks
> *what it is actually doing*. Report the answer even when it deflates the method.

That is a different genre from your current draft, which ranks four paradigms. This one
**interrogates** a result. It got a NeurIPS Oral without proposing anything new — the
contribution is the question and the instrument.

Read it for **Section 2.2 and Section 3's evaluation protocol**. That is the part you will
mirror. The LLM details are incidental.

---

## 1. The one idea, in plain terms

RLVR means "reinforcement learning with verifiable rewards": train an LLM on problems where
you can automatically check the answer (maths, code), rewarding correct ones.

Everyone observed: **RLVR models beat their base models.** The assumed explanation: RL teaches
new reasoning.

The paper's move is to ask *how you would tell*. If you only ever sample **one** answer, a
model that is better at picking the right answer looks identical to a model that knows more.
To separate them, let the base model try **many times**:

- **pass@1** — sample once. Did it get it right? → measures *reliability*.
- **pass@k** — sample k times. Did **any** of them get it right? → measures *reach*: is the
  solution anywhere in what this model can produce?

Result: at small k the RL model wins. **At large k the base model catches up and overtakes.**

So RL did not add solutions the base model could not reach. It **concentrated probability**
on solutions the base model could already produce, but rarely. Their phrasing: the current
setup "does not elicit fundamentally new reasoning patterns," and RLVR reasoning "originates
from and is bounded by the base model."

And there is a cost. The base model solves problems the RL model no longer solves at all.
**RL trades reach for reliability.**

---

## 2. pass@k: the instrument

### Definition
For one problem, sample k outputs. pass@k = 1 if **at least one** passes verification, else 0.
Average over the dataset. Borrowed from code generation (Chen et al., 2021) and extended to
every verifiable-reward task.

### Why not Best-of-N or majority voting
Both need a *selector* — a reward model or a vote. If the selector picks wrong, a correct
answer that was generated gets thrown away, and you would score the model as having failed
when it had not. pass@k deliberately removes the selector, so it measures what the model can
**produce**, not what a picker can **find**.

This is the key design instinct to steal: **to measure a boundary, remove everything that
could hide it.**

### The estimator (Appendix A.2, Eq. 2) — verified in the PDF
Sampling exactly k outputs and checking gives a high-variance estimate. Instead generate
n ≥ k samples, count c_i correct for problem i, and compute

$$\mathrm{pass@}k := \mathbb{E}_{x_i \sim D}\left[\, 1 - \frac{\binom{n - c_i}{k}}{\binom{n}{k}} \,\right]$$

In words: **one minus the probability that all k drawn samples come from the wrong ones.**
This gives a low-variance estimate for every k ≤ n from a single pool of n samples, so one
expensive sampling run yields the whole curve. Learn this trick — it is cheap and you will
want it.

### Settings
- n = the largest k on the curve: **128, 256, or 1024**. (n=128 for MATH500/Minerva/GSM8K;
  n=1024 for AMC23/AIME24.)
- Temperature **0.6**, top-p **0.95**, max 16,384 tokens, identical for base and RL model.
- Base models evaluated **zero-shot**, same prompt as RL training, so no in-context advantage.

---

## 3. Guarding against the obvious objection

The first thing a reviewer says: *at k=1024 the base model is just guessing.*

They answer it three ways, and this is the most instructive part of the paper:

1. **Code is self-verifying.** Passing every unit test by luck is essentially impossible, so
   the code results need no defence. They lead with the domain where the objection does not
   apply.
2. **They read the reasoning by hand.** For the hardest solved problems (average accuracy
   between 0% and 5%), they manually inspect the chains of thought. On GSM8K, 24 of 25 base
   and 23 of 25 RL cases had a genuinely valid chain. On AIME24, 5 of 6 base and 4 of 6 RL.
3. **They filter the guessable away.** Qwen2.5-7B-Base sometimes answers AIME24 directly
   without reasoning; problems answered correctly with low but non-zero probability are
   removed, keeping 18 of 30 questions. They call this filter **"heuristic"** themselves.

**Lesson:** the anticipated objection is addressed with evidence *inside* the paper, and the
weakest guard is labelled as weak. That honesty is part of why it was taken seriously.

---

## 4. Scope of the experiments

| | |
|---|---|
| **Maths** | Qwen2.5-7B/14B/32B base, LLaMA-3.1-8B; RLVR checkpoints from SimpleRLZoo (GRPO), Oat-Zero-7B, DAPO-32B. Benchmarks: GSM8K, MATH500, Minerva, OlympiadBench, AIME24, AMC23, Omni-MATH-Rule |
| **Code** | Qwen2.5-7B-Instruct-1M vs CodeR1-Zero; DeepSeek-R1-Distill-Qwen-14B vs DeepCoder-14B. LiveCodeBench v5, HumanEval+, MBPP+ |
| **Vision** | Qwen2.5-VL-7B on Geometry3K; MathVista, MathVision |
| **Algorithms** | **PPO, GRPO, Reinforce++, RLOO, ReMax, DAPO** — six, re-implemented in one framework (VeRL) so the comparison is controlled |

Three domains, several model families, six algorithms. The claim is not "we found one odd
case" but "this is what RLVR does."

---

## 5. The results worth remembering

**Training dynamics** (Qwen2.5-7B base, GRPO) — the single clearest table in the paper:

| | pass@1 | pass@256 |
|---|---|---|
| Base model | 10.2 | **69.1** |
| RL step 150 | 25.1 | 68.3 |
| RL step 300 | 27.1 | 66.6 |
| RL step 450 | **28.3** | 63.9 |

Read it as a scissors. **pass@1 nearly triples; pass@256 falls steadily.** The longer you
train, the more reliable and the narrower the model becomes. One number going up and the other
going down, from the same runs, is the whole paper in six rows.

**Other anchors**
- Minerva, 32B: the base model beats the RL model by about **9%** at k=128.
- AIME24, Oat-Zero-7B and DAPO-32B: RL starts nearly **30% higher** at small k, then is
  overtaken.
- **Coverage, AIME24:** base solves 23 of 30 problems; SimpleRL solves 19 — and **every
  problem the RL model solves, the base model also solves.** A strict subset.
- **Coverage, LiveCodeBench:** base 23, Coder-R1 20, with **one** exception (index 430) that
  the RL model solves and the base does not. The subset relation is nearly, not perfectly,
  exact — and they report the exception rather than rounding it away.
- Six algorithms land within a few points of each other on pass@256, all close to the base
  model's 96.2 on MATH500. **No algorithm escapes the boundary.**

---

## 6. Why does it happen? Three converging analyses

Notice that they do not stop at the curve. They triangulate:

1. **Accuracy distribution.** RLVR raises the frequency of problems solved near-always and
   drains the 10–20% band — but it also **raises the count of problems solved never**. Gains
   come from sharpening problems the base already solved sometimes.
2. **Perplexity.** For RL-generated responses, perplexity *under the base model* sits in the
   lower part of the base model's own distribution — i.e. the RL model's outputs are responses
   the base model was already likely to produce. The RL model is sampling from inside the base
   model's support.
3. **Entropy.** RL lowers output entropy, so maybe the base model only wins because it is more
   random? They test it: raise the RL model's temperature until its entropy **matches** the
   base model's, then re-measure. The entropy-matched RL model still loses at large k.
   **Reduced entropy alone does not explain it.**

That third one is the move to copy: they name the most plausible alternative explanation,
build an experiment that would have supported it, run it, and report that it does not.

Their conceptual framing (Appendix C): the language action space is exponentially larger than
Go or Atari, so a pretrained prior is what makes exploration possible at all — but it is a
"double-edged sword", because policy gradients raise the likelihood of rewarded responses that
are **already in the prior**.

---

## 7. The contrast that sharpens the claim: distillation

If RL is bounded by the base model, what is not? **Distillation from a stronger teacher.**

DeepSeek-R1-Distill-Qwen-7B is compared with its base (Qwen2.5-Math-7B), an RL model, and an
instruct model. The distilled model's pass@k curve sits **consistently and significantly above
the base across all k** — it really does acquire reasoning the base model lacks.

This is what turns a negative result into a positive paper. Without it the finding is "RL
disappoints". With it the finding is "**the boundary is set by where the knowledge comes from,
not by how hard you optimise**" — and RL and distillation land on opposite sides of that line.

**For you, this is the most important structural lesson in the paper.** A deflating result
needs a contrast case that moves, or reviewers read it as a failed experiment.

---

## 8. What they admit, and what is still open

- pass@k measures the **boundary**, not practical utility. A model you sample once is better
  off being the RL one. They are explicit that they do not measure Best-of-N utility.
- Maths grading uses final answers, so "hacking" is possible; the AIME24 filter is heuristic.
- One RL checkpoint per family; k capped at 1024; the rollout ablation stopped at 220 steps
  before pass@1 converged.
- **Open:** whether *scaling* RLVR could eventually break the boundary. They do not claim it
  cannot. They suggest the gap may come from weak exploration in a vast language space, or
  from the absence of multi-turn agent–environment interaction.

Related work they position against: Dang et al. (2025) saw pass@k decline but did not compare
base and RL directly; DeepSeekMath saw similar trends narrowly; Oat-Zero, "Echo chamber"
(Zhao et al.) and Shah et al. argue reflection behaviours already exist in base models.

> One caution: a reported "sampling-efficiency gap" ΔSE — defined in the PDF as the difference
> between an RL model's pass@1 and the base model's pass@256 — is quoted in the text with
> values I could not reproduce from the paper's own Table 2. Check the table yourself before
> citing those specific figures. The **definition** is sound and verified.

---

## 9. How this maps onto your Xiangqi project

This is why the paper matters to you, and your setup is unusually well suited to it.

### Your project already contains the paper's experiment

The Tsinghua comparison is **a model versus the model it was built from**. You have two such
pairs, already trained, already on disk:

| their comparison | your equivalent |
|---|---|
| base LLM vs RLVR model | **IL network (M2) vs IL→PPO (M3b)** |
| base model vs the thing searching over it | **IL network vs MCTS (M4), which searches *the same network*** |

The second is the stronger one, with one correction that matters. M4 is warm-started from the
M2 checkpoint **but is then trained further**, so its weights are not M2's — verified by
comparing the two checkpoints, whose first convolution differs. "MCTS 1691 vs IL 1597" is
therefore *not* one network with and without search, and a reviewer would say so immediately.

The fix is available and cheap: run the analysis with MCTS searching the **frozen M2
checkpoint**. `MCTSAgent` takes a network as an argument, so this needs no training at all. That
isolates search exactly, which is the comparison the paper's design depends on. Keep the trained
`mcts_v2` as a separate arm — it then answers a different and also interesting question: how much
of M4's strength is search, and how much is the extra training?

### The question, translated

> Does search **find moves the network would never play**, or does it merely pick better among
> moves the network already ranks highly?

If it is the second, you have the Xiangqi analogue of their finding: **search reweights, it
does not discover.**

### A concrete design

**Instrument.** For a held-out set of positions, take the IL policy's top-k moves. Ask whether
the move MCTS eventually plays is inside that top-k, sweeping k = 1, 3, 5, 10, 20, 50. That
curve is your pass@k. Pikafish is the verifier: a move "passes" if it is within some margin of
the engine's best move.

**The analogue of each of their analyses:**
- *pass@k curve* → fraction of positions where **any** of the policy's top-k moves is
  engine-approved, network alone vs network+search.
- *Coverage* → the set of positions where each finds an approved move. Is MCTS's set a
  **subset** of the network's top-k set, as AIME24 was?
- *Perplexity* → the probability the IL policy assigns to the move MCTS chose. If it is
  consistently high, search is selecting from the prior, not escaping it.
- *Entropy* → policy entropy of IL vs IL→PPO. Your RQ2 already shows PPO **degrades** IL by
  about 245 Elo; entropy collapse is the obvious mechanism and is one measurement away.
- *Distillation contrast* → **you already have this.** `distill_pikafish` learns from a
  stronger teacher, exactly their positive control. Does its pass@k curve exceed the human-IL
  network's, the way R1-Distill exceeded its base?

**Cost: no new training.** IL, IL→PPO, MCTS, both distilled nets and Pikafish are all on disk.
This is inference and bookkeeping.

### Why this is a better fit than it first appears

Their paper has a weakness they concede: verifying maths answers invites guessing, and their
filter is heuristic. **You do not have that problem.** A Xiangqi position has an engine that
scores every move to a few centipawns. Your verifier is stronger than theirs — the objection
that cost them a whole subsection barely applies to you.

And your existing results already point the same way: four levers flat, only search moving the
needle, RL degrading imitation. You are not fishing for a result. You are **explaining one you
already have.**

---

## 10. How to read it

1. **Section 2.2** — pass@k, why not Best-of-N, the guessing problem. The instrument.
2. **Section 3's evaluation protocol** — temperature, n, zero-shot, matched prompts. The
   discipline.
3. **Figure 1 (right) and the training-dynamics table** — the scissors.
4. **Section 4.1** — accuracy distribution and perplexity. How to argue a mechanism.
5. **Section 4.2** — distillation. How a negative result becomes a positive paper.
6. **Section 4.5** — the entropy control. How to kill your own best alternative explanation.
7. **Appendix A.2** — the estimator. You will use this.

Skip, unless curious: the LLM-specific algorithm definitions (A.1), the prompt templates (E),
and most of Appendix D.

---

## 11. What to tell Prof. Wu

You have promised him regular updates. The substantive thing you can say, once you have read
it, is that **you already have the paper's comparison built**: MCTS searching the very network
imitation learning produced, so search can be isolated with the network held fixed — and that
Pikafish gives you a verifier stronger than the one that cost them a subsection of defence.

Then ask him the one question that decides the scope: should the analysis go **in the CoG
paper**, or be held back as the separate NeurIPS-style paper he has in mind? They are different
papers, and the answer changes what you write next.
