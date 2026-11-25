# Voice

The target is formal academic English that a professor reads without friction and
a reviewer cannot dismiss. Everything here is derived from the project's own
documents, principally `research/13_advisor_consultation.md`, which is the voice
to match.

## Contents

1. The register
2. Sentence construction
3. Words and phrases to avoid, and why
4. Structural tells that read as machine-written
5. Before and after
6. Hedging: how to be uncertain precisely
7. Terminology
8. Person, tense and spelling

---

## 1. The register

Formal, plain, unhurried, and confident about what is known. The reader is a
professor or a reviewer: assume intelligence, assume impatience, assume they will
check.

Three things characterise this project's prose, and they are worth protecting:

**It admits things.** "The author first attempted to build a web scraper. That
attempt was abandoned: the browser-automation driver assets could not be
provisioned reliably." A generic draft would never mention a failed approach. This
one explains why the failure is itself a methodological decision worth recording.

**It states limits in its own voice.** "It is important to state what this does
*not* claim: it does not claim that Xiangqi has an intrinsic 1690 ceiling, only
that this scale does."

**It refuses the comfortable framing.** "The scale used is therefore reported as a
parameter of the study rather than apologised for as a weakness."

If a paragraph you have written contains none of those moves and makes a claim,
ask whether it is actually saying anything.

---

## 2. Sentence construction

**Lead with the thing.** The subject of the sentence should be the thing the
sentence is about.

- Weak: *It is worth noting that the results of the experiment indicate that
  imitation learning performed strongly.*
- Strong: *Imitation learning alone rates 1688.9.*

**Prefer verbs to nominalisations.** *We measured*, not *measurement was
performed*. *The network predicts*, not *prediction is carried out by the
network*. Nominalisation is the main reason academic prose becomes unreadable,
and it is also what makes a draft feel generated.

**One idea per sentence; vary the length.** A short sentence after two long ones
does the work of an exclamation mark without being one. Three medium sentences in
a row flatten everything.

**Subordinate the known, foreground the new.** *Because the agents are
deterministic, a hundred-game match contains two distinct games.* The reason goes
first when it is already established; the finding goes last.

**Put the number in the sentence that makes the claim.** Not "performance
improved considerably (see Table 3)" but "pass@1 rose from 10.2 to 28.3 while
pass@256 fell from 69.1 to 63.9."

---

## 3. Words and phrases to avoid

These are not forbidden by taste. Readers have learned to treat them as a
signature of unedited machine output, so using them costs credibility that the
content has earned.

| Avoid | Use instead |
|---|---|
| delve into | examine, study, analyse |
| leverage | use |
| robust (unless statistically robust) | reliable, stable — or give the number |
| comprehensive | say what it covers |
| seamless, seamlessly | cut |
| it's worth noting that | cut, and state the thing |
| it is important to note | cut |
| in today's landscape / in the modern era | cut |
| plays a crucial role in | say what it does |
| a testament to | cut |
| navigate the complexities of | say which complexity |
| underscores, highlights (as a verb for evidence) | shows, demonstrates — or state what follows |
| cutting-edge, state-of-the-art | name the system and year |
| significant (when not statistical) | large, substantial — or the number |
| various, numerous | say how many |
| aims to, seeks to, strives to | does |

**Three of these the author has explicitly re-allowed** (November 2026), after being shown a
draft containing them and asked: **`leverage`**, **`robust evidence`** and **`underscore`**,
together with `Moreover`, `cornerstone`, `promising avenues for future work` and
`not merely X but also Y`. Do not strip those from a draft and do not reinstate the ban; the
author's own decision is recorded in their personal `my-writing-style` skill, which is the
authority when it and this file disagree. The rest of the table stands.

Two further cautions specific to this project:

- **"significant" is a statistical word here.** The project reports confidence
  intervals. Using it loosely invites exactly the misreading the paper warns
  against. If intervals overlap, the word is *not* available.
- **"robust"** appears in the reinforcement-learning literature with a technical
  meaning (robust counter-strategy, robust RL). Do not spend it on prose.

---

## 4. Structural tells

Word choice is the smaller half. These patterns are what make a document feel
generated even when every word is fine.

**The tricolon on every line.** Three parallel items, over and over. Natural
prose uses two, or four, or one. Vary it.

**The symmetric paragraph.** Every paragraph the same length, each opening with a
topic sentence and closing with a summary of itself. Real paragraphs are uneven;
some are two sentences long because that is all the point needed.

**The summary that restates rather than concludes.** A closing paragraph should
say something the body did not. If it only repeats, cut it.

**Claims without numbers.** "The results demonstrate strong performance." Which
results, how strong, against what, over how many games?

**Praise of the method by the method's author.** "This elegant approach
efficiently addresses the problem." Report what it does and let the reader judge.

**Perfect balance.** Every advantage followed by a matching disadvantage, every
limitation neutralised by a mitigation. Sometimes a limitation just stands.

**No failures anywhere.** The single strongest tell. A real research document
contains abandoned approaches, defects found late, and predictions that did not
hold.

---

## 5. Before and after

**Introducing a result**

- Generated: *Our comprehensive evaluation demonstrates that the MCTS agent
  achieves superior performance, underscoring the efficacy of search-based
  approaches in this domain.*
- This project: *Monte Carlo tree search over the learned network is the
  strongest paradigm at 1691 Elo, ahead of imitation learning at 1597 — though
  the two confidence intervals overlap, so this is not a separation.*

**Introducing a limitation**

- Generated: *While our approach shows promise, it is important to note that
  certain limitations exist which future work may seek to address.*
- This project: *Every result in this paper was produced on a single consumer
  laptop GPU. None of it has yet been run on the larger server now available.*

**Describing a method**

- Generated: *We leverage a state-of-the-art neural architecture to seamlessly
  integrate policy and value estimation within a unified framework.*
- This project: *Imitation learning, self-play reinforcement learning and Monte
  Carlo tree search all use the same policy–value network: an input convolution,
  a tower of ten residual blocks of width sixty-four, and two heads. Using one
  architecture for three paradigms is deliberate — any measured difference
  between them cannot be attributed to the network.*

**Reporting an inconvenient result**

- Generated: *Interestingly, the self-play variant exhibited somewhat different
  characteristics, suggesting avenues for further investigation.*
- This project: *Self-play at the scale used here did not improve on imitation;
  in the self-play-opponent configuration it actively degraded it.*

---

## 6. Hedging precisely

Uncertainty is not weakness, but vague uncertainty is. Hedge about the specific
thing that is uncertain, and say why.

- Vague: *The results may suggest that search could potentially be beneficial.*
- Precise: *The search agent rates 94 Elo above the imitation network, but the
  intervals overlap at this sample size, so the ranking is not established.*

Useful constructions, all used in this project's documents:

- *The honest conclusion at this stage is therefore not "X" but "Y".*
- *This establishes the absence of a large effect rather than the absence of any
  effect.*
- *Differences are called significant only when confidence intervals do not
  overlap.*
- *Read as corroboration, not proof at every scale.*
- *What this does not claim is …*

---

## 7. Terminology

Keep the technical vocabulary. The audience is a supervisor and reviewers, and
plain-English paraphrase loses precision. Explain each term once, at first use,
in the sentence itself:

> *Entropy here means the Shannon entropy of the policy head's distribution over
> legal moves: a low value means the network concentrates its probability on a
> few moves.*

Terms that belong to this project and should be used consistently:
non-transitivity, transitive axis, Nash clustering, relative population
performance, exploitability, pass@k, centipawn, policy–value network, legal
masking, ply, round-robin, confidence interval, anchored Elo, pool-relative.

Use an en dash in *policy–value network* (it joins two equal things). Use a
hyphen in *self-play*, *two-player*, *zero-sum*, *held-out*, *colour-balanced*.

---

## 8. Person, tense and spelling

- **Person.** "The author" or the passive in formal documents; "we" is acceptable
  in the paper and is what the current draft uses. Be consistent within a
  document. "To the author's knowledge" is correct and standard for a
  single-author paper; do not change it to "our knowledge" on impulse.
- **Tense.** A paper reports completed work in the past tense: *we trained*, *the
  agent reached*. A proposal promises in the future. Mixing them is the clearest
  sign a proposal was converted to a paper carelessly — check for *will*,
  *is scheduled*, *expected*, *so far*.
- **Spelling.** British: *characterised, analysed, apologised, recognise,
  behaviour, colour, modelling, labelled*. Keep it consistent, including in
  figure captions and table headers.
- **Numbers.** Use digits for measurements and counts over ten; write out small
  numbers in prose. Thousands separators in tables (141,356). Keep the precision
  the source gives: 1690.9, not "about 1691", unless rounding is the point.
