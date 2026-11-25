# Rewrite plan: turning the proposal into a conference paper, JiangJun-style

**Target venue:** IEEE CoG 2027 · **Model paper:** JiangJun (**TMLR**, July 2023 -- not CoG; verified from the PDF's running
head, which also explains its single-column layout), broken down in
`research/papers/jiangjun-breakdown.md`
**Current draft:** `research/proposal/main.tex` (= `L25020007_Proposal.pdf`)
**Date:** 2026-11-19 · **Revised:** 2026-11-19 after the supervisor's intent was confirmed

---

## 0. Scope — read this first

The supervisor read the proposal, judged it conference-worthy, and said to use JiangJun as a
guide for rewriting it. That means **structure and writing style only.**

- **The research content stays exactly as it is.** Same four-to-six paradigms, same Elo
  protocol, same experiments. The job is to re-present existing work as a paper, not to add
  to it.
- **JiangJun's analytical apparatus is NOT being adopted.** No Nash clustering, no 3-cycle
  counts, no spinning-top replication, no fitted Bradley–Terry ratings over the human games,
  no RPP, no exploitability. An earlier version of this plan proposed all of that; it was
  based on a broader reading of the instruction and is now out of scope.

What is left is still substantial, because a proposal and a paper are **different genres**,
not the same document with sections moved around. That genre shift is the whole job, and §1
is what it actually involves.

---

## 1. The genre shift (this is the core of the work)

A proposal argues *"this study is worth doing."* A paper argues *"this study was done, and
here is what it found."* Every tense, hedge and promise has to turn over.

| Proposal element | What it becomes in the paper |
|---|---|
| §Proposed Methodology | §Method — past tense, "we trained", not "we will train" |
| §Expected Results and Contributions | split: §Results (what happened) + §Conclusion (what it means) |
| H1–H3 as *hypotheses* | findings, each stated with its number and CI — **including H1, which the data does not support** |
| "Preliminary runs … consistent with all three" | the actual measurements, with their limits stated plainly |
| "the proposed study will formalise with more games" | either the tighter numbers, or an explicit limitation |
| Timeline table (`tab:timeline`) | **delete** — a paper has no schedule |
| "We propose a controlled, head-to-head study" | "We present a controlled, head-to-head study" |
| Contributions as *expected* | contributions as *delivered* |

Two traps specific to your draft:

1. **H1 (MCTS highest) is not supported** — `MCTS_v2` 1690.9 ± 92.1 vs `IL_only` 1597.1 ± 79.8
   overlap. In a proposal "we hypothesise MCTS wins" is fine. In a paper, writing it as a
   result would be a misreport. It must become "no separation between the learned paradigms".
2. **The abstract currently promises.** It says "We propose… We rank… we quantify". A paper's
   abstract reports: problem, what was done, what was found, what it means. Rewrite it last,
   against what the results actually say.

---

## 2. Target section structure

JiangJun's skeleton, with your content in it. Nothing here requires new analysis.

| § | Your section | Source | Work |
|---|---|---|---|
| — | Abstract | rewrite | Report, don't promise. Write last |
| 1 | Introduction | reuse ~70% | Keep the motivation and RQs; drop proposal framing; move headline numbers up front, as JiangJun does |
| 2 | Related Work | reuse, re-axis | **Replace `tab:gap`** with the one-axis taxonomy (§3 below) |
| 3 | Xiangqi: the Game | reuse as is | Figs 1–3 are already strong and already match JiangJun's §3 |
| 4 | Method and apparatus | current §Proposed Methodology | Past tense. 4.1 shared stack, 4.2 the agents, **4.3 evaluation metrics as its own subsection** |
| 5 | Experiments and Results | current §Expected Results + the CSVs | 5.1 the ladder, 5.2 the imitation-vs-RL finding, 5.3 the ablations |
| 6 | Discussion and Limitations | **new, short** | JiangJun has none; writing one is free differentiation |
| 7 | Conclusion | rewrite | Three sentences per claim, no restating the method |

The ordering change versus your draft is modest: methodology and results stay where they are,
but "Expected Results" splits in two and a limitations section appears. The heavy work is in
the prose, not the scaffolding.

---

## 3. Replace the gap table

`tab:gap` has three checkmark columns (Xiangqi / cross-paradigm / equal-compute) and rows
mixing games, algorithms and methodology papers. It reads as *"we tick more boxes"*, which is
the standard weak gap table. JiangJun's Table 1 instead picks **one axis** and places every
system on it. Yours should be **the source of the learning signal** — the axis your own study
varies:

| Signal source | Representative work | Your agent |
|---|---|---|
| None | — | Random floor |
| Hand-crafted evaluation + search | classical Xiangqi engines | Minimax d1/d2/d3 |
| Human games | AlphaGo SL policy | IL |
| Own experience, no search | PPO | PPO from scratch |
| Human games then own experience | AlphaGo | IL → PPO |
| Own experience + search | AlphaZero, JiangJun | MCTS |
| Engine labels | — | Pikafish distillation |
| Full engine | Pikafish | upper anchor |

The table then *is* the experimental design rather than a scoreboard, and the empty cell in
the "Engine labels" row is a contribution you can point at. Keep the prose paragraph on
Xiangqi-specific work (JiangJun, Yilmaz, Xiangqi-R1) — citing JiangJun for the
non-transitivity framing is still right, you just are not replicating it.

---

## 4. Promote the evaluation metrics to their own subsection

Your metrics currently live in one dense paragraph. JiangJun's §5.3 is half a page and earns
their entire results section. Yours needs one definition, properly stated:

**Def 1 — Anchored Elo.** Colour-balanced round-robin, ratings fitted by maximum likelihood
with 95% CIs via the delta method, **with Pikafish at a fixed reference rating** so the scale
is absolute rather than pool-relative. Spell out: what rating Pikafish is assigned, at what
depth and on what hardware, and that your numbers inherit that scale's uncertainty.

This is just your existing protocol written properly — no new experiment. It is also the one
place where you are **methodologically ahead of JiangJun**, whose RP-ELO is pool-relative and
whose headline 99.41% is anchored to nothing. Say so, in one sentence, in Related Work.

---

## 5. What the lab still owes the paper

Unchanged by the narrowed scope, because these are about reporting your *existing* results
honestly, not about new analysis:

| # | Work | Why |
|---|---|---|
| 1 | **The joint round-robin** (`scripts/run_joint_round_robin.py`, committed) | The six existing tables are separately centred and cannot be compared; some pairs ran 4 games. §5 needs one pool with real statistical power |
| 2 | **Decide Pikafish's assigned rating** | The whole absolute scale hangs off this one number |
| 3 | **Repair the head-to-head CSVs and regenerate `headtohead.png`** | The published figure is wrong; the data is recoverable without replaying games (`results/STALE-HEAD-TO-HEAD.md`) |
| 4 | Drop or re-run the MCTS simulation ablation | Non-monotonic over 20 games per setting — currently noise |

---

## 6. Open questions

1. ~~Which paradigms are final?~~ **DECIDED** — `research/19_paradigm_decision.md`: six
   paradigms on one axis, PPO stays, distillation promoted.
2. **CoG paper, thesis chapters, or both?** CoG is ~8 pages; the thesis is 5 chapters. This
   plan targets the paper. If the university's chapter template is rigid, say so and the plan
   should be written against it directly instead.
3. **What rating is Pikafish assigned, and at what settings?**

---

## 7. Suggested order of writing

1. Settle questions 2 and 3 in §6.
2. Rewrite the **abstract and introduction** into paper voice first — the frame they set
   governs everything else, and it is cheaper to find a wrong frame in two pages than in eight.
3. Build the §3 taxonomy table and the §4.3 metric definition. Neither needs new data.
4. Convert Method to past tense.
5. Run lab items 1–3; write §5 from the joint round-robin's output.
6. Write §6 limitations, then §7 conclusion, then the abstract last.

Steps 2–4 can start **now** — they do not depend on the joint round-robin finishing.
