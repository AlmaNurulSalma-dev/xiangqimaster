// Rebuilds research/papers/implementable-ideas.docx from this file.
//
//   node scripts/build_implementable_docx.js [out.docx]
//
// Defaults to research/papers/implementable-ideas.docx. Run from the repo root so
// that require('docx') resolves. Edit THIS file, never the .docx: the document is
// generated, the same way the figures are.
//
// Typography follows .claude/skills/thesis-documents/references/typography.md
// (the Word column). After building, render it and read every page — the page
// count, table row heights and heading spacing are not visible in the source.
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, PageBreak,
  Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType,
  BorderStyle, LevelFormat, convertInchesToTwip,
} = require('docx');
const fs = require('fs');

const DARK = '1F3864';
const MID = '2E5496';
const HDR_FILL = 'E8EEF4';
const CONTENT_W = 9360; // Letter, 1in margins

// --- inline markup: **bold**, *italic*, `code` ---------------------------
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) out.push(new TextRun({ ...base, text: text.slice(last, m.index) }));
    const t = m[0];
    if (t.startsWith('**')) out.push(new TextRun({ ...base, text: t.slice(2, -2), bold: true }));
    else if (t.startsWith('`')) out.push(new TextRun({ ...base, text: t.slice(1, -1), font: 'Consolas', size: 20 }));
    else out.push(new TextRun({ ...base, text: t.slice(1, -1), italics: true }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ ...base, text: text.slice(last) }));
  return out;
}

const P = (text, opts = {}) => new Paragraph({
  children: runs(text), spacing: { after: 160, line: 276 }, ...opts,
});
const H1 = (text) => new Paragraph({ text, heading: HeadingLevel.HEADING_1 });
const H2 = (text) => new Paragraph({ text, heading: HeadingLevel.HEADING_2 });
const BULLET = (text) => new Paragraph({
  children: runs(text), numbering: { reference: 'bullets', level: 0 },
  spacing: { after: 100, line: 276 },
});
const GAP = () => new Paragraph({ text: '', spacing: { after: 80 } });
const BREAK = () => new Paragraph({ children: [new PageBreak()] });

function cell(text, { bold = false, fill = null, width } = {}) {
  return new TableCell({
    width: { size: width, type: WidthType.DXA },
    shading: fill ? { type: ShadingType.CLEAR, fill, color: 'auto' } : undefined,
    margins: { top: 60, bottom: 60, left: 90, right: 90 },
    children: [new Paragraph({
      children: runs(text, { size: 19, bold }),
      spacing: { after: 0, line: 240 },
    })],
  });
}

function table(header, rows, widths) {
  return new Table({
    width: { size: CONTENT_W, type: WidthType.DXA },
    columnWidths: widths,
    rows: [
      new TableRow({
        tableHeader: true,
        children: header.map((h, i) => cell(h, { bold: true, fill: HDR_FILL, width: widths[i] })),
      }),
      ...rows.map(r => new TableRow({
        children: r.map((c, i) => cell(c, { width: widths[i] })),
      })),
    ],
  });
}

const CAP = (text) => new Paragraph({
  children: runs(text, { size: 18, italics: true }),
  spacing: { before: 80, after: 240, line: 240 },
});

// --- content -------------------------------------------------------------
const body = [];

// Title block
body.push(new Paragraph({
  children: [new TextRun({ text: 'What We Can Implement from the JiangJun and Tsinghua Papers', bold: true, size: 40, color: DARK, font: 'Calibri' })],
  spacing: { after: 100, line: 276 },
}));
body.push(new Paragraph({
  children: [new TextRun({ text: 'A practical assessment for the Xiangqi paradigm-comparison project', italics: true, size: 24, color: MID })],
  spacing: { after: 100, line: 276 },
}));
body.push(new Paragraph({
  children: [new TextRun({ text: 'Alma Nurul Salma (L25020007) · Nanjing Xiaozhuang University · Revised 25 November 2026', size: 20 })],
  spacing: { after: 320, line: 276 },
}));

body.push(H1('1. Purpose of this document'));
body.push(P('This document answers one question: of everything in the two papers, what can we actually build and run on this project at the scale available, and what can we not. Every item is listed with its cost, what it would answer, and its limitations. Where an idea is attractive but not feasible, we say so and give the reason.'));
body.push(P('We use the two papers for different purposes. JiangJun (Li et al., Transactions on Machine Learning Research, July 2023) is the closest prior work in the same game, and it supplies both the structure of the paper and a set of population-level measurements. The Tsinghua paper (Yue et al., NeurIPS 2025 Oral, arXiv 2504.13837) supplies a research style: take a method that is known to work, and measure what it is actually doing rather than trying to improve it.'));
body.push(P('*Technical terms are kept throughout, and each is explained once at first use.*'));
body.push(P('**What changed in this revision.** Experiment A1 was pointed at the wrong pair of checkpoints and has been retargeted; section 5.1 explains why, and it is the more important of these changes. Section 2 now records that the head-to-head matrices which feed experiments B1, B2 and B4 were repaired rather than re-measured, and that the six published Elo tables are separately centred. Section 6 now carries the measured cost of the round-robin that experiment B4 needs, which moves B4 from cheap to expensive. Section 8 is new and records the writing conventions now settled for this project.'));

body.push(H1('2. What the project already has'));
body.push(P('Every experiment proposed in this document uses only the following. None requires new training.'));
body.push(table(
  ['Asset', 'Detail', 'Relevance'],
  [
    ['Trained checkpoints', 'il_agent2_phase1 (imitation); ppo_agent1/2 with and without self-play, saved as SB3 .zip; mcts_agent3, mcts_agent3_v2, mcts_agent3_v2.best; distill_pikafish; distill_big', 'Ten policies, including three MCTS checkpoints from one training run'],
    ['How each was initialised', 'ppo_agent1 from random weights; ppo_agent2 from the imitation checkpoint but **only its shared body**, with fresh policy and value heads; mcts_agent3_v2 from the **whole** imitation network', 'Decides which pairs can be compared as base-and-descendant — see 5.1'],
    ['Pikafish engine', 'Open-source UCI Xiangqi engine, runs on CPU', 'Scores any move to centipawn precision; acts as the verifier'],
    ['Held-out test split', '14,137 games / 1,163,111 positions, disjoint at whole-game level', 'Positions for move-level analysis'],
    ['Head-to-head matrices', 'Six pools, repaired and verified — see the caution below', 'Input to the population-level measurements'],
    ['Evaluation arena', 'Colour-balanced, randomised openings, resumable', 'Runs any new pairing'],
  ],
  [1500, 5300, 2560],
));
body.push(CAP('Table 1. Everything the proposed experiments draw on is already on disk.'));

body.push(P('**A caution about the matrices, which matters for every experiment in section 4.** The head-to-head matrices were *repaired*, not re-measured. The original files mixed win rate and score; the values were recovered by solving against the Elo table\'s score column, and the recovery was verified by refitting Elo and reproducing the published column to within 0.05. That verification is strong, but the matrices remain a reconstruction rather than a fresh measurement, and the paper should say so wherever they are used.'));
body.push(P('A second limitation compounds it: the six published Elo tables are **not comparable with one another**, because each round-robin was re-centred on 1500. The same agent reads 1523.6, 1460.3, 1584.5 and 1473.7 across four pools. Any claim that draws on more than one pool at once needs the joint league first, which is the subject of section 6.'));

body.push(BREAK());
body.push(H1('3. From the Tsinghua paper'));
body.push(P('The paper\'s finding, in one sentence: reinforcement learning makes a language model more likely to sample a good answer, but it does not give the model answers the base model could not already produce. The evidence is pass@k — sample k answers and ask whether any one of them is correct. At k = 1 the trained model wins; at large k the base model catches up and overtakes it.'));
body.push(P('The structure transfers only where the comparison really is a model against the model it was built from, and we have **one** such pair rather than the two we first assumed. Section 5.1 sets out why the PPO checkpoint does not qualify.'));

body.push(H2('3.1 Experiment A1 — Policy entropy of the imitation network and the MCTS network trained from it'));
body.push(P('**Cost:** minutes. One inference pass over held-out positions.'));
body.push(P('**The pair.** mcts_agent3_v2 was initialised from the *whole* imitation network and then trained further by self-play, so its policy head is a continued version of the imitation policy head. That is the Tsinghua structure: a base model and a model trained on top of it.'));
body.push(P('**What it would answer:** whether further self-play training sharpened the policy distribution it inherited. Entropy here means the Shannon entropy of the policy head\'s probability distribution over legal moves, so a low value means the network concentrates its probability on a few moves. The Tsinghua paper shows that RL training sharpens the distribution. If the MCTS network has markedly lower entropy than the imitation network it started from, we have a mechanism rather than a restatement — and we can ask whether that sharpening helped or hurt.'));
body.push(P('**What it can no longer answer, and this is a correction.** An earlier version of this document used A1 to explain why reinforcement learning "degraded the imitation policy by about 245 Elo". The figure itself is sound: in the same pool, IL_only rates 1688.9 ± 47.2 and the IL-initialised PPO agent with a self-play opponent rates 1444.2 ± 39.9, a gap of 244.7 whose intervals do not overlap. But that gap is not a degradation *of the imitation policy*, because the PPO policy head was never the imitation policy. See 5.1.'));
body.push(P('**Limitation:** entropy alone does not prove causation. The Tsinghua authors anticipated exactly this objection, which is why experiment A2 exists.'));

body.push(H2('3.2 Experiment A2 — The entropy-matched control'));
body.push(P('**Cost:** hours.'));
body.push(P('**What it would answer:** whether reduced entropy is the explanation or merely a symptom. We raise the temperature of the sharpened policy until its entropy matches the imitation policy\'s, then re-run the evaluation. If the entropy-matched agent recovers its strength, entropy collapse is the mechanism. If it does not, something else is responsible, and the paper must say so. This runs on whichever pair A1 shows a sharpening in.'));
body.push(P('**Why it matters methodologically:** this is the move that makes the Tsinghua paper credible. It names the most plausible alternative explanation for its own result, builds the experiment that would have supported it, runs it, and reports that it does not hold. A finding that survives its own best counter-test is far stronger than one that was never tested.'));

body.push(H2('3.3 Experiment A3 — Move-level pass@k'));
body.push(P('**Cost:** hours to a day, depending on how many positions we sample.'));
body.push(P('The translation of pass@k into Xiangqi:'));
body.push(BULLET('Take a held-out position and the imitation network\'s policy over legal moves.'));
body.push(BULLET('Take its top-k moves for k = 1, 3, 5, 10, 20, 50.'));
body.push(BULLET('Ask Pikafish to score every legal move. A move passes if it is within a chosen margin — for example 50 centipawns — of the engine\'s best.'));
body.push(BULLET('pass@k is then the fraction of positions where at least one of the network\'s top-k moves passes.'));
body.push(BULLET('Then ask the question that matters: is the move the search agent actually plays inside the network\'s top-k, and for which k?'));
body.push(GAP());
body.push(P('**What it would answer:** whether search adds skill the network lacks, or only selects better among moves the network already ranks highly. If the search agent\'s move is almost always inside the network\'s top few, then search is reweighting rather than discovering — the Xiangqi analogue of the Tsinghua finding.'));
body.push(P('**Advantage over the original paper:** the Tsinghua authors had to defend their verifier at length, because grading mathematics by final answer lets a model guess its way to a correct result, and their filter for guessed answers is described in the paper as heuristic. We have an engine that scores every move numerically. The objection that cost them a subsection barely applies here, and this genuine methodological advantage is worth stating plainly.'));
body.push(P('**Limitation:** the centipawn margin is a free parameter. A generous margin makes almost everything pass; a strict one makes almost nothing pass. We should report the result as a curve across several margins rather than at one chosen value.'));

body.push(H2('3.4 Experiment A4 — The perplexity analogue'));
body.push(P('**Cost:** included in A3.'));
body.push(P('**What it would answer:** the Tsinghua authors measured the perplexity of RL-generated answers under the base model and found them sitting in the region the base model was already likely to produce. The Xiangqi version is simpler. We record the probability the imitation policy assigns to the move the search agent chose; if that probability is consistently high, search is selecting from inside the prior rather than escaping it.'));

body.push(H2('3.5 Experiment A5 — The distillation contrast'));
body.push(P('**Cost:** included in A3. The checkpoint already exists.'));
body.push(P('**What it would answer:** the Tsinghua paper\'s most important structural device is its contrast case. Reinforcement learning is bounded by the base model, but distillation from a stronger teacher is not, and the distilled model\'s pass@k curve sits above its base model everywhere. Without that contrast the finding reads as "RL disappoints". With it, the finding becomes something larger: the boundary is set by where the knowledge comes from, not by how hard you optimise.'));
body.push(P('**Why this applies here:** we already have distill_pikafish, a network trained on engine-generated games, which is exactly the same positive control. Running its pass@k curve against the human-imitation network costs nothing extra.'));
body.push(P('**Expected complication, stated honestly:** the existing results suggest the engine-taught network was not stronger than the human-taught one. If the distillation curve does not rise above the imitation curve, the contrast case does not fire and the finding becomes harder to frame positively. That would itself be a result worth reporting, but we should anticipate it rather than discover it late.'));

body.push(BREAK());
body.push(H1('4. From the JiangJun paper'));
body.push(P('JiangJun\'s central observation is that a game\'s strategy space has a transitive axis, where stronger beats weaker, wrapped in non-transitive cycles, where A beats B, B beats C, and C beats A. Those cycles are widest at intermediate skill. An agent trained only against its own most recent checkpoint can therefore cycle rather than improve.'));
body.push(P('The measurements JiangJun uses for this are cheap, and we already hold their inputs — subject to the caution in section 2 about what those inputs are.'));

body.push(H2('4.1 Experiment B1 — Nash clustering over our own agent pool'));
body.push(P('**Cost:** about an hour. The head-to-head matrices exist and the computation is one linear program.'));
body.push(P('Nash clustering, taken from Czarnecki et al. (NeurIPS 2020) and reused by JiangJun, works by finding the Nash equilibrium of the payoff matrix, taking the set of strategies it puts weight on as the first cluster, removing them, and repeating. The index of a cluster measures transitive strength; the size of a cluster measures how much non-transitivity exists at that strength.'));
body.push(P('**What it would answer:** something sharper than our current wording. At present we report that the confidence intervals overlap. Nash clustering could instead tell us whether the paradigms occupy the same cluster — that is, whether they are one layer of the strategy space rather than a ladder. That is a structural claim about the game rather than a statement about our measurement precision.'));
body.push(P('**Limitation, and it is a real one:** Czarnecki et al. generated roughly a thousand agents per game by sweeping search depth and simulation count, deliberately covering the skill range, and they even included agents that try to lose. We have six paradigms plus a floor and an engine. Nash cluster sizes computed over a pool that small describe the pool, not Xiangqi, and we must phrase the claim as a statement about the agents compared.'));

body.push(H2('4.2 Experiment B2 — Counting three-cycles'));
body.push(P('**Cost:** minutes.'));
body.push(P('Measuring the longest cycle in a strategy space is NP-hard, so JiangJun counts cycles of length three instead. Binarise the payoff matrix so that an entry is 1 where the row agent beats the column agent, and the diagonal of the matrix cubed then counts the three-cycles through each agent. This is exact and takes one line of code.'));
body.push(P('**Limitation:** with a pool of around ten agents the number of possible three-cycles is small, so the measurement is coarse. It can show that cycles exist; it cannot support a claim about how non-transitivity varies with skill.'));

body.push(H2('4.3 Experiment B3 — Do our own MCTS checkpoints form a cycle?'));
body.push(P('**Cost:** a few hours of self-play between three existing checkpoints.'));
body.push(P('This is the most interesting item in the document. JiangJun\'s headline motivating result is that three successive AlphaZero checkpoints from a single self-play run beat each other in a cycle, which is what turns non-transitivity from a theoretical worry into a demonstrated failure of the baseline method. We hold three MCTS checkpoints from our own training run: mcts_agent3, mcts_agent3_v2 and mcts_agent3_v2.best.'));
body.push(P('**What it would answer:** whether our own self-play training exhibits the same cycling. If it does, that is an independent replication of JiangJun\'s motivating observation, on a different system and at a far smaller scale — a finding in its own right.'));
body.push(P('**Caution:** three checkpoints give only one possible three-cycle, so the result would be a single observation rather than a measurement. It needs enough games per pairing to be more than noise, and the checkpoints differ in training length, which is a confound: a cycle among them could reflect the stage of training rather than genuine non-transitivity.'));

body.push(H2('4.4 Experiment B4 — Relative population performance'));
body.push(P('**Cost:** a round-robin, then one Nash computation. This is now the most expensive item in the document, and section 6 gives the measured figure.'));
body.push(P('Relative population performance, written v(A,B), compares two populations rather than two agents: it is the value of the Nash equilibrium of the matrix between them. A positive value means population A genuinely improved on population B rather than merely cycling around it.'));
body.push(P('**What it would answer:** the strongest objection to a four-paradigm comparison, which is that it compares individual trained artifacts rather than paradigms. Treating each paradigm\'s checkpoints as a population and comparing populations addresses that objection directly, with one equation.'));
body.push(P('**Limitation:** we have at most two or three checkpoints per paradigm, and they were not saved with this use in mind. Populations of that size make the measure noisy.'));

body.push(H2('4.5 What from JiangJun is not feasible'));
body.push(BULLET('**Training the JiangJun algorithm itself.** Their Populationer and MCTS Actor ran on 90 V100 GPUs, 78 of them dedicated to generating self-play. One epoch of that already exceeds this project\'s entire compute budget.'));
body.push(BULLET('**Exploitability as they compute it.** Their approximate best responses were AlphaZero agents trained for about 150,000 steps on 40 V100 GPUs. A cheaper proxy is possible — use Pikafish at a fixed depth as a probe opponent — but it must not be called exploitability. We should name it a probe-opponent worst-case score and describe it as a lower bound.'));
body.push(BULLET('**The spinning-top profile over human play.** JiangJun binned over ten thousand human games by their published Elo ratings. Our corpus has no rating tags, so ratings would have to be fitted from the result graph first. That is possible, and would arguably be methodologically stronger, but it is a separate piece of work.'));

body.push(BREAK());
body.push(H1('5. Limitations that apply to all of the above'));

body.push(H2('5.1 Two confounds about what was warm-started from what'));
body.push(P('Both of these are about the same mistake, made twice: assuming a warm start was complete when it was partial, or that it was absent when it was not. Each had already reached a document before anyone read the training code.'));
body.push(P('**The MCTS agent is not the imitation network with search bolted on.** It is warm-started from the imitation checkpoint and then trained further, so its weights are not the imitation network\'s. This was verified by comparing the two checkpoints, whose first convolutional layer differs in both checksum and mean. The convenient description "the same network, with and without search" is false of that agent, and a reviewer would identify it immediately. The fix costs nothing: we run the analysis with MCTS searching the frozen imitation checkpoint, since the search agent takes a network as an argument. The trained MCTS agent is then kept as a separate arm, where it answers a different and also useful question — how much of its strength comes from search, and how much from the additional training.'));
body.push(P('**The PPO agent is not a fine-tuned imitation policy at all.** Warm-starting PPO from the imitation checkpoint transfers *only the shared body*, the input convolution and the residual tower. The policy and value heads are the reinforcement-learning library\'s own, and they start from fresh weights. The two networks therefore share a feature extractor and nothing else. The results files name that agent ILPPO, and the name is what carried the assumption.'));
body.push(P('This matters for the analysis rather than for the rating. The 244.7-Elo gap between the imitation agent and the IL-initialised PPO agent is real and its intervals do not overlap. What we cannot say is that reinforcement learning *degraded the imitation policy*, because there was no imitation policy for it to degrade — only an imitation representation, which it kept. Any sentence of the form "RL made the imitation policy worse" has to go, in this document and in the paper.'));
body.push(P('It also removes one of the two base-and-descendant pairs we thought we had. Only mcts_agent3_v2 is a true continuation of the imitation network, because MCTS training loads the whole network rather than its body. Experiments A1, A2 and A4 depend on that relationship and now run on that pair. A3 and A5 do not depend on it, because they compare a network\'s own move ranking against the engine or against the move the search agent chose.'));

body.push(H2('5.2 The premise is not yet established at the strength level'));
body.push(P('The proposed analysis begins from the observation that search was the only intervention that moved playing strength. At present the supporting numbers are MCTS at 1690.9 ± 92.1 against imitation at 1597.1 ± 79.8, and those intervals overlap. The repaired head-to-head matrix agrees with that reading: MCTS scores 0.50 against imitation, which is a draw rather than a win. The hypothesis that MCTS would rate highest is therefore **not supported** by what we have. The pass@k analysis does not depend on that gap being statistically significant, but the paper must not claim that it is.'));

body.push(H2('5.3 Scale'));
body.push(P('Every result in this project comes from a single consumer laptop GPU, on the order of 100 GPU-hours in total. JiangJun used 90 V100 GPUs. Our conclusions are therefore indexed to this scale and should be stated that way: what holds here may not hold at a larger one. The Tsinghua authors are careful in the same way, and they leave open whether scaling reinforcement learning further could eventually break the boundary they identify.'));

body.push(H2('5.4 Determinism'));
body.push(P('The neural agents are deterministic, and this has already been found to matter. Before opening randomisation was added, a hundred-game match between two of them consisted of two distinct games repeated fifty times each, and the confidence interval computed from n = 100 was overstated roughly sevenfold. Any new experiment must use randomised openings. The same property also means that policy entropy is measured from the distribution the network outputs, not from the moves it actually plays.'));

body.push(H2('5.5 The absolute scale rests on one unmeasured number'));
body.push(P('Pikafish anchors the rating scale, and its assigned rating is currently a placeholder of 2600 at depth 8. Every absolute figure in the project hangs on that number and on the hardware it was measured on, neither of which is settled. This is recoverable after the fact — the league refits from stored results without replaying a game — but until it is fixed, absolute ratings should be presented as provisional and pool-relative comparisons preferred.'));

body.push(H2('5.6 Scope: which paper does this belong to?'));
body.push(P('The CoG paper\'s rewrite was deliberately limited to structure and writing style, with JiangJun\'s analytical apparatus out of scope. The experiments in section 4 of this document are that apparatus. They belong to the separate analysis paper rather than to the conference submission, unless we revisit that decision. This is the main question on which we would value guidance.'));

body.push(BREAK());
body.push(H1('6. Suggested order, and what the round-robin now costs'));
body.push(P('The ordering below is unchanged in its logic, but item 6 has moved from an unpriced "a round-robin" to a measured figure, and that changes the decision. The joint league is **stopped at 6 of 55 pairs**; it died on 21 November and nothing is running. At the observed rate the full pool is roughly **74 hours**, and one agent accounts for about 30 of them: minimax at depth 3 took over 10,000 seconds against a single opponent where depth 2 took 2,809. Dropping the depth-3 agent removes about 30 hours and costs no claim, because in the paper\'s own taxonomy search depth is a lever *within* the classical-search row rather than a paradigm of its own. The six finished pairs stay valid either way.'));
body.push(P('So experiment B4 is not a few hours of compute. It is either a 74-hour run or a 44-hour one, on a laptop that thermally throttles and has died mid-run twice. That is the single largest cost in this document.'));
body.push(table(
  ['Order', 'Experiment', 'Cost', 'What it buys'],
  [
    ['1', 'A1 — policy entropy, imitation vs the MCTS network trained from it', 'minutes', 'Whether further training sharpened the inherited policy'],
    ['2', 'B1 + B2 — Nash clustering and three-cycles', '~1 hour', 'A structural claim replacing "the intervals overlap"'],
    ['3', 'A3 + A4 + A5 — pass@k, prior probability, distillation contrast', 'hours to a day', 'The supervisor\'s requested direction, in full'],
    ['4', 'A2 — entropy-matched control', 'hours', 'Kills the best alternative explanation'],
    ['5', 'B3 — cycle among our own MCTS checkpoints', 'a few hours', 'Possible independent replication of JiangJun\'s motivating result'],
    ['6', 'B4 — relative population performance', '44–74 hours', 'Answers the "artifacts, not paradigms" objection'],
  ],
  [760, 3700, 1300, 3600],
));
body.push(CAP('Table 2. Items 1 to 5 together cost about a day. Item 6 costs between two and three days of continuous running, and needs the scope decision above first.'));
body.push(P('If only one item is attempted, it should be the first. It takes minutes, it runs on the one base-and-descendant pair we actually have, and it is the cheapest way to find out whether the Tsinghua structure says anything about this project at all. If the MCTS network\'s entropy is not lower than the imitation network\'s, the whole A-series needs rethinking, and we would rather learn that in an afternoon than after writing it up.'));

body.push(H1('7. Questions for the supervisor'));
body.push(BULLET('Should the pass@k analysis go into the CoG paper, or be held back as the separate analysis paper? The conference paper is already at its eight-page limit, so including it would displace existing material.'));
body.push(BULLET('Is the probe-opponent proxy an acceptable substitute for exploitability at this scale, provided we name it differently and describe it as a lower bound?'));
body.push(BULLET('Is a replication of JiangJun\'s cycling observation on our own checkpoints worth the compute, given that three checkpoints support only one possible cycle?'));
body.push(BULLET('Given that experiment B4 needs between 44 and 74 hours of continuous running, is it worth doing at all for this paper, or should the "artifacts, not paradigms" objection simply be conceded in the limitations?'));

body.push(H1('8. Writing conventions settled for this project'));
body.push(P('These were decided in the course of preparing this document and the conference paper. They are recorded here so that the next draft does not relitigate them.'));
body.push(BULLET('**First person is used in the paper.** "We present a controlled study", not "this paper presents" or "the author". This matches what IEEE conference papers expect and what the current draft already does.'));
body.push(BULLET('**Supervisor-facing prose reads smoothly, and the figures live in the table beside it.** A qualitative claim in the prose is acceptable where the numbers appear in an accompanying table or figure.'));
body.push(BULLET('**In the paper itself, a claim carries its interval.** No figure without its confidence interval, sample size or stated caveat, and no use of "significant" where intervals overlap. Section 5.2 is written to that rule.'));
body.push(BULLET('**Every cut made to reach the page limit is logged** with its justification, so that a cut can be reversed rather than lost.'));
body.push(BULLET('**Figure and table captions state the claim**, not the contents, and every figure defined is referenced in the text.'));
body.push(GAP());
body.push(P('*Every experiment above uses only checkpoints, data and tools already on disk. None requires new training, and none requires hardware beyond what has already been used — though item 6 requires considerably more patience with it.*'));

// --- document ------------------------------------------------------------
const heading = (size, color, before, after) => ({
  run: { font: 'Calibri', size, bold: true, color },
  paragraph: { spacing: { before, after, line: 276 }, keepNext: true },
});

const doc = new Document({
  creator: 'Alma Nurul Salma',
  title: 'What We Can Implement from the JiangJun and Tsinghua Papers',
  styles: {
    default: {
      document: { run: { font: 'Calibri', size: 22 }, paragraph: { spacing: { line: 276 } } },
      heading1: heading(30, DARK, 320, 140),
      heading2: heading(24, MID, 240, 100),
    },
  },
  numbering: {
    config: [{
      reference: 'bullets',
      levels: [{
        level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 360, hanging: 240 } } },
      }],
    }],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 },
        margin: {
          top: convertInchesToTwip(1), bottom: convertInchesToTwip(1),
          left: convertInchesToTwip(1), right: convertInchesToTwip(1),
        },
      },
    },
    children: body,
  }],
});

const OUT = process.argv[2] || 'research/papers/implementable-ideas.docx';

// Word has refused a .docx containing ZIP folder entries when the file is opened
// through a cloud co-editing service, and this project lives in OneDrive. docx-js
// writes them, so rewrite the archive keeping only file entries. Done with python
// rather than a zip library, because no suitable one is installed here and the
// project already depends on python. `zip -d file '*/'` fails silently on Windows.
const STRIP = `
import shutil, sys, zipfile
src = sys.argv[1]
zin = zipfile.ZipFile(src)
names = [n for n in zin.namelist() if not n.endswith('/')]
dropped = len(zin.namelist()) - len(names)
with zipfile.ZipFile(src + '.tmp', 'w', zipfile.ZIP_DEFLATED) as zout:
    for n in names:
        zout.writestr(zin.getinfo(n), zin.read(n))
zin.close()
shutil.move(src + '.tmp', src)
print('stripped %d folder entries, %d parts remain' % (dropped, len(names)))
`;

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(OUT, buf);
  console.log('wrote', OUT, buf.length, 'bytes');
  const r = require('child_process').spawnSync(
    process.env.PYTHON || 'python', ['-c', STRIP, OUT], { encoding: 'utf-8' });
  if (r.status === 0) {
    process.stdout.write(r.stdout);
  } else {
    console.error('WARNING: could not strip ZIP folder entries.');
    console.error('Word may refuse the file when it is opened through OneDrive.');
    console.error(r.stderr || r.error);
    process.exitCode = 1;
  }
  console.log('Now render it and read every page before delivering it.');
});
