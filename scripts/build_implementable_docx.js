// Rebuilds research/papers/implementable-ideas.docx from this file.
//
//   node scripts/build_implementable_docx.js [out.docx]
//
// Defaults to research/papers/implementable-ideas.docx. Run from the repo root so
// that require('docx') resolves. Edit THIS file, never the .docx: the document is
// generated, the same way the figures are.
//
// DELIBERATE CHOICES, asked for by the author. Do not "fix" these back:
//   * Times New Roman throughout, not the Calibri in references/typography.md.
//   * All text black. No coloured headings.
//   * NO EM DASH and NO EN DASH anywhere, including in table cells. Use a comma,
//     a colon, a semicolon, parentheses, "to" in a range, or two sentences.
//   * Headings are noun phrases. No questions, no "What ...", no "From the ...".
//   * Detailed and self-contained, because the supervisor may read it with an AI
//     assistant: every term is defined at first use and every number names the
//     file it came from. A 4-page short version is in git history at 6207dff.
//
// After building, render it and read every page. Note that Word's PDF export
// hangs on this machine; see references/docx.md for what works instead.

const {
  Document, Packer, Paragraph, TextRun, HeadingLevel,
  Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType,
  LevelFormat, convertInchesToTwip, ExternalHyperlink,
} = require('docx');
const fs = require('fs');

const SERIF = 'Times New Roman';
const HDR_FILL = 'F2F2F2';
const CONTENT_W = 9360;

// --- inline markup: **bold**, *italic* -----------------------------------
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*)/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) out.push(new TextRun({ ...base, text: text.slice(last, m.index) }));
    const t = m[0];
    if (t.startsWith('**')) out.push(new TextRun({ ...base, text: t.slice(2, -2), bold: true }));
    else out.push(new TextRun({ ...base, text: t.slice(1, -1), italics: true }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ ...base, text: text.slice(last) }));
  return out;
}

const P = (text) => new Paragraph({
  children: runs(text), spacing: { after: 140, line: 264 },
});
const H1 = (text) => new Paragraph({ text, heading: HeadingLevel.HEADING_1 });
const H2 = (text) => new Paragraph({ text, heading: HeadingLevel.HEADING_2 });
const BULLET = (text) => new Paragraph({
  children: runs(text), numbering: { reference: 'bullets', level: 0 },
  spacing: { after: 90, line: 264 },
});
const LINK = (label, url) => new Paragraph({
  children: [
    ...runs(label + ' '),
    new ExternalHyperlink({
      children: [new TextRun({ text: url, style: 'Hyperlink', color: '000000', underline: {} })],
      link: url,
    }),
  ],
  spacing: { after: 90, line: 264 },
});

function cell(text, { bold = false, fill = null, width } = {}) {
  return new TableCell({
    width: { size: width, type: WidthType.DXA },
    shading: fill ? { type: ShadingType.CLEAR, fill, color: 'auto' } : undefined,
    margins: { top: 50, bottom: 50, left: 90, right: 90 },
    children: [new Paragraph({
      children: runs(text, { size: 19, bold, color: '000000' }),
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
      ...rows.map(r => new TableRow({ children: r.map((c, i) => cell(c, { width: widths[i] })) })),
    ],
  });
}

const CAP = (text) => new Paragraph({
  children: runs(text, { size: 18, italics: true, color: '000000' }),
  spacing: { before: 70, after: 220, line: 240 },
});

// --- content -------------------------------------------------------------
const body = [];

body.push(new Paragraph({
  children: [new TextRun({ text: 'JiangJun and Tsinghua Methods: A Detailed Implementation Assessment',
    bold: true, size: 32, color: '000000', font: SERIF })],
  spacing: { after: 90, line: 264 },
}));
body.push(new Paragraph({
  children: [new TextRun({ text: 'Xiangqi paradigm-comparison project · Alma Nurul Salma (L25020007) · 26 November 2026',
    size: 20, color: '000000' })],
  spacing: { after: 280, line: 264 },
}));

body.push(H1('1. Scope and reading notes'));
body.push(P('This document sets out which methods from two recommended papers can be run on this project, what each would cost, what each would establish, and what the results could not be claimed to show. It is written to be self-contained. Every technical term is defined where it first appears, and every number states the file it was read from, so that a reader can check any claim against the repository without asking the author.'));
body.push(P('Section 2 identifies the two papers and where to obtain them. Section 3 defines the vocabulary. Section 4 describes the project and the hardware. Section 5 reports the measurements that already exist, with their sources, and says plainly which of them support a claim and which do not. Sections 6 and 7 set out the proposed experiments from each paper. Section 8 lists what is out of reach and why. Section 9 collects the limitations that apply to everything above. Section 10 lists figures that would help and is addressed to the author rather than to the reader.'));
body.push(P('One convention is used throughout and is worth stating once. Where a rating or a score is given, its 95 per cent confidence interval and the number of games behind it are given with it. Where two intervals overlap, the document says the comparison is not established rather than reporting the larger number as a result. This project\'s methodological argument is about results that look stronger than their evidence, so applying that standard to its own numbers is not optional.'));

body.push(H1('2. The two source papers'));
body.push(P('Both papers were recommended by the supervisor. Both are freely available, and local copies are kept in the repository under research/papers/.'));
body.push(table(
  ['Field', 'JiangJun', 'Tsinghua paper'],
  [
    ['Title', 'JiangJun: Mastering Xiangqi by Tackling Non-Transitivity in Two-Player Zero-Sum Games', 'Does Reinforcement Learning Really Incentivize Reasoning Capacity in LLMs Beyond the Base Model?'],
    ['First author', 'Yang Li et al.', 'Yang Yue et al.'],
    ['Venue', 'Transactions on Machine Learning Research (TMLR), July 2023. Reviewed on OpenReview, forum id MMsyqXIJuk. It is not a conference paper, which is why it is set in one column.', 'NeurIPS 2025, accepted as an Oral. Also best paper at the ICML 2025 AI4MATH workshop.'],
    ['arXiv', '2308.04719, 28 pages', '2504.13837, v1 April 2025 through v5 November 2025'],
    ['Local copy', 'research/papers/jiangjun-2308.04719.pdf', 'research/papers/tsinghua-2504.13837.pdf'],
    ['Local breakdown', 'research/papers/jiangjun-breakdown.md', 'research/papers/tsinghua-passk-study-guide.md'],
  ],
  [1100, 4130, 4130],
));
body.push(CAP('Table 1. The two recommended papers. The venue of the first is often misreported; it is TMLR, not a conference.'));
body.push(LINK('JiangJun, abstract and PDF:', 'https://arxiv.org/abs/2308.04719'));
body.push(LINK('JiangJun, direct PDF:', 'https://arxiv.org/pdf/2308.04719'));
body.push(LINK('JiangJun, OpenReview record with the reviews:', 'https://openreview.net/forum?id=MMsyqXIJuk'));
body.push(LINK('Tsinghua paper, abstract and PDF:', 'https://arxiv.org/abs/2504.13837'));
body.push(LINK('Tsinghua paper, direct PDF:', 'https://arxiv.org/pdf/2504.13837'));
body.push(P('Three further papers are referred to below because the two above build on them. They are listed here so that no reference in this document is unexplained.'));
body.push(table(
  ['Paper', 'Identity', 'Why it appears here'],
  [
    ['Czarnecki et al., Real World Games Look Like Spinning Tops', 'NeurIPS 2020, arXiv:2004.09468', 'The source of Nash clustering and of the spinning-top picture of a strategy space, both reused by JiangJun'],
    ['Lanctot et al., A Unified Game-Theoretic Approach to Multiagent Reinforcement Learning', 'NIPS 2017, arXiv:1711.00832', 'Introduces PSRO, the population training method JiangJun builds on'],
    ['Hoffmann et al., Training Compute-Optimal Large Language Models', 'NeurIPS 2022, arXiv:2203.15556. The proceedings title differs from the arXiv title', 'The model of a paper that measures rather than improves, which is the style the Tsinghua paper follows'],
  ],
  [3000, 2700, 3660],
));
body.push(CAP('Table 2. Supporting references, with verified venues.'));

body.push(H1('3. Vocabulary'));
body.push(P('These terms are used repeatedly below. They are collected here so that the body text does not have to stop and define them twice.'));
body.push(table(
  ['Term', 'Meaning as used in this document'],
  [
    ['Paradigm', 'A family of methods for deciding a move: adversarial search, imitation of human play, self-play reinforcement learning, or search guided by a learned network. The object of comparison in this project.'],
    ['Elo', 'A rating fitted so that the difference between two ratings predicts the expected score between them. Fitted here by maximum likelihood over all games in one pool, then centred on 1500.'],
    ['Score', 'Points per game, counting a win as 1, a draw as 0.5 and a loss as 0. A score of 0.50 means the two agents are level, not that one lost.'],
    ['Pool', 'One round-robin tournament. Ratings are fitted within a pool and centred inside it, so a rating from one pool cannot be compared with a rating from another.'],
    ['Policy head', 'The output layer of the network that produces a probability for each legal move.'],
    ['Policy entropy', 'The Shannon entropy of that probability distribution. A low value means the network puts most of its probability on a few moves, which is called a sharp or concentrated policy.'],
    ['pass@k', 'Sample k candidate answers and record whether at least one is correct. Reported as the fraction of problems where that happens, as a curve over k.'],
    ['Centipawn', 'One hundredth of a pawn, the unit a chess or Xiangqi engine uses to score a position.'],
    ['Transitive', 'If A beats B and B beats C then A beats C. A ladder of strength.'],
    ['Non-transitive', 'A beats B, B beats C, and C beats A. A cycle, so no single ordering by strength exists.'],
    ['Nash equilibrium', 'A mixture over strategies that no player can profitably deviate from. Used here as a way to summarise a payoff matrix.'],
    ['Warm start', 'Initialising a new model from the weights of an existing one instead of from random values. Whether all of the weights transfer or only some of them matters a great deal, and is the subject of section 9.'],
  ],
  [1700, 7660],
));
body.push(CAP('Table 3. Terms used in this document.'));

body.push(H1('4. The project and its hardware'));
body.push(P('The project compares four ways of deciding a Xiangqi move on one shared implementation, so that the method is the only thing that differs. One board representation, one action space, one network architecture and one evaluation tournament are shared across all four. A random player sets the floor and the open-source engine Pikafish sets the ceiling. The question is not which agent is strongest in absolute terms, which is already known, but how much each paradigm contributes when everything around it is held constant.'));
body.push(P('Every proposed experiment in this document uses assets that already exist. None requires training a new model from scratch.'));
body.push(table(
  ['Asset', 'Detail', 'Role in the proposed work'],
  [
    ['Trained checkpoints', 'il_agent2_phase1 (imitation); ppo_agent1 and ppo_agent2, each with and without self-play, stored as Stable-Baselines3 .zip files; mcts_agent3, mcts_agent3_v2 and mcts_agent3_v2.best; distill_pikafish; distill_big. All under results/checkpoints/', 'Ten policies, including three successive MCTS checkpoints from a single training run'],
    ['Initialisation of each', 'ppo_agent1 from random weights. ppo_agent2 from the imitation checkpoint, but transferring **only the shared body**, with fresh policy and value heads. mcts_agent3_v2 from the **whole** imitation network. Verified in src/training/ppo_train.py and src/training/mcts_train.py', 'Decides which pairs may be compared as a base model and its descendant. See section 9.1'],
    ['Pikafish engine', 'Open-source UCI Xiangqi engine, run on CPU', 'Scores any move to centipawn precision, so it acts as the verifier for section 6'],
    ['Held-out test split', '14,137 games and 1,163,111 positions, disjoint from training at whole-game level', 'Positions for move-level analysis'],
    ['Head-to-head matrices', 'Six pools, repaired and verified. See section 9.2 before using them', 'Input to the population-level measurements in section 7'],
    ['Evaluation arena', 'Colour-balanced, randomised openings, resumable after interruption', 'Runs any new pairing'],
    ['Hardware, used', 'One NVIDIA GeForce RTX 4060 Laptop GPU, 8 GB, roughly 100 GPU-hours in total', 'Produced every number in this document'],
    ['Hardware, available', 'A server provided by the supervisor with two NVIDIA RTX 5880 Ada Generation GPUs, 48 GB each', 'Not yet used for any result. See section 9.6'],
  ],
  [1700, 4860, 2800],
));
body.push(CAP('Table 4. Project assets. Nothing in sections 6 and 7 requires anything beyond this list.'));

body.push(H1('5. Existing measurements and what they support'));
body.push(P('The tables below are the measurements the proposed work would build on. They are reported per pool, because ratings fitted in different pools are centred separately and must not be read across. The same classical search agent appears at 1523.6, 1460.3, 1584.5 and 1473.7 in four different pools, which is a property of the fitting and not of the agent.'));
body.push(table(
  ['Agent', 'Elo', '95% CI', 'Score', 'Games'],
  [
    ['IL_only (imitation)', '1688.9', '± 47.2', '0.777', '300'],
    ['ILPPO_rand', '1525.7', '± 39.5', '0.543', '300'],
    ['Minimax_d2', '1523.6', '± 39.4', '0.540', '300'],
    ['PPO_s_self', '1481.4', '± 39.4', '0.473', '300'],
    ['PPO_s_rand', '1453.8', '± 39.7', '0.430', '300'],
    ['ILPPO_self', '1444.2', '± 39.9', '0.415', '300'],
    ['Random', '1382.4', '± 42.1', '0.322', '300'],
  ],
  [3360, 1600, 1600, 1400, 1400],
));
body.push(CAP('Table 5. Pool one, from results/exp1/exp1_elo.csv. The gap between imitation and the PPO agent initialised from it is 244.7 Elo, and the two intervals do not overlap, so this difference is established. Section 9.1 explains why it must not be described as reinforcement learning degrading the imitation policy.'));
body.push(table(
  ['Agent', 'Elo', '95% CI', 'Score', 'Games'],
  [
    ['MCTS_v2', '1690.9', '± 92.1', '0.781', '80'],
    ['IL_only', '1597.1', '± 79.8', '0.650', '80'],
    ['Minimax_d2', '1460.3', '± 76.7', '0.438', '80'],
    ['ILPPO_rand', '1452.3', '± 77.0', '0.425', '80'],
    ['Random', '1299.5', '± 94.1', '0.206', '80'],
  ],
  [3360, 1600, 1600, 1400, 1400],
));
body.push(CAP('Table 6. Pool two, from results/exp1_agent3_v2/exp1_elo.csv. The search agent leads imitation by 93.8 Elo, but the intervals overlap by a wide margin at 80 games per agent. The project\'s first hypothesis, that search would rate highest, is therefore **not established**. The repaired head-to-head matrix agrees: the search agent scores 0.50 against imitation, which is level.'));
body.push(table(
  ['Agent', 'Elo', '95% CI', 'Score', 'Games'],
  [
    ['Pikafish_d8 (engine)', '2061.8', '± 218.1', '0.975', '100'],
    ['Distill_pika', '1501.5', '± 68.4', '0.545', '100'],
    ['IL_human', '1489.5', '± 68.2', '0.530', '100'],
    ['Minimax_d2', '1473.7', '± 68.1', '0.510', '100'],
    ['ILPPO_rand', '1300.7', '± 75.0', '0.290', '100'],
    ['Random', '1172.8', '± 95.4', '0.150', '100'],
  ],
  [3360, 1600, 1600, 1400, 1400],
));
body.push(CAP('Table 7. Pool three, from results/exp_distill/exp1_elo.csv. The engine\'s own interval is ± 218.1 because it scored 0.975 and almost never lost, which leaves its rating poorly constrained. The network distilled from the engine and the network trained on human games are 12.0 Elo apart with intervals of ± 68, so they are indistinguishable here. This matters for experiment A5 in section 6.'));
body.push(P('One further existing result should be read as a negative. An ablation over the number of search simulations, in results/exp5_mcts_v2/exp5_mcts_ablation.csv, used only 20 games per setting and is non-monotonic: the fitted rating at 100 simulations and at 800 simulations is identical at 1597.1. That is noise rather than a trend, and no claim rests on it.'));

body.push(H1('6. Tsinghua methods: policy sharpening and pass@k'));
body.push(P('The paper asks whether reinforcement learning gives a language model reasoning it did not have, or only makes it more likely to produce reasoning it could already have produced. The answer it reports is the second. Sampling many candidate answers from the base model and from the trained model, the trained model is better when only one sample is allowed, but the base model catches up and overtakes it when many samples are allowed. The conclusion is that the trained model is sampling more efficiently from a set of behaviours the base model already contained.'));
body.push(P('The structure transfers to this project wherever a model was built on top of another model, so the comparison is a base and its descendant. We have **one** such pair rather than the two we first believed, and section 9.1 explains why.'));

body.push(H2('6.1 A1, policy entropy of a base network and its descendant'));
body.push(P('**Cost:** minutes, for one inference pass over held-out positions. **Status:** runnable today.'));
body.push(P('**The pair.** mcts_agent3_v2 was initialised from the whole imitation network and then trained further by self-play, so its policy head is a continuation of the imitation policy head. That is the relationship the Tsinghua comparison needs.'));
body.push(P('**Method.** Take positions from the held-out split. For each, read the policy head of both networks, mask out illegal moves, renormalise, and compute the Shannon entropy of each distribution. Report the distribution of entropies rather than a single mean, since a mean would hide whether the effect is uniform across positions or concentrated in some of them.'));
body.push(P('**What it would establish.** Whether further self-play training concentrated the probability mass it inherited. If it did, we have a candidate mechanism rather than a restatement, and we can then ask whether that concentration helped or hurt.'));
body.push(P('**Limitation.** Entropy alone does not prove causation, which is why A2 exists. Note also that because the agents are deterministic in play, entropy here describes the distribution the network outputs and not the moves it actually makes.'));

body.push(H2('6.2 A2, the entropy-matched control'));
body.push(P('**Cost:** hours. **Status:** runnable, and only worth running if A1 finds a difference.'));
body.push(P('**Method.** Raise the sampling temperature of the sharpened policy until its entropy matches the base policy\'s, then replay the evaluation at that temperature. Temperature here is a divisor applied to the network\'s output before the probabilities are formed; a higher value flattens the distribution.'));
body.push(P('**What it would establish.** Whether reduced entropy is the cause of a strength difference or merely a symptom of it. If the entropy-matched agent recovers the lost strength, concentration is the mechanism. If it does not, something else is responsible and the paper should say so.'));
body.push(P('**Why it matters beyond this project.** This is the move that makes the Tsinghua paper credible. The authors name the most plausible alternative explanation for their own result, build the experiment that would have supported it, run it, and report that it does not hold. A finding that survives its own best counter-test is far stronger than one that was never tested, and that is the habit worth copying.'));

body.push(H2('6.3 A3, move-level pass@k'));
body.push(P('**Cost:** hours to a day, depending on how many positions are sampled. **Status:** runnable, and the largest single piece of analysis proposed here.'));
body.push(P('**Method.** For each held-out position, take the network\'s k highest-probability legal moves for k in 1, 3, 5, 10, 20 and 50. Ask Pikafish to score every legal move in the position. A move passes if its score is within a chosen margin, for example 50 centipawns, of the engine\'s best move. pass@k is the fraction of positions where at least one of the network\'s top k moves passes. Then ask the question the project actually cares about: whether the move the search agent plays is inside the network\'s top k, and for which k.'));
body.push(P('**What it would establish.** Whether search contributes skill the network does not have, or only selects better among moves the network already ranks highly. If the search agent\'s move is almost always inside the network\'s top few, then search is reweighting rather than discovering, which is the Xiangqi analogue of the Tsinghua finding.'));
body.push(P('**An advantage over the original paper, worth stating.** The Tsinghua authors had to defend their verifier at length, because grading mathematics by its final answer allows a model to arrive at the right number by a wrong route, and their filter for that is described in the paper as heuristic. An engine scores every move numerically, so the objection that cost them a subsection barely applies here.'));
body.push(P('**Limitation.** The centipawn margin is a free parameter. A generous margin passes almost everything and a strict one passes almost nothing, so the result must be reported as a curve across several margins rather than at a single chosen value.'));

body.push(H2('6.4 A4, the probability of the chosen move under the base policy'));
body.push(P('**Cost:** included in A3. **Status:** runnable.'));
body.push(P('**Method and purpose.** The Tsinghua authors measured the perplexity of answers produced after training under the untrained model, and found them in the region the untrained model was already likely to produce. The equivalent here is simpler. Record the probability the imitation policy assigns to the move the search agent chose. If that probability is consistently high, search is selecting from inside the prior rather than escaping it.'));

body.push(H2('6.5 A5, the distillation contrast'));
body.push(P('**Cost:** included in A3, since the checkpoint exists. **Status:** runnable, with a complication noted below.'));
body.push(P('**Method and purpose.** Reinforcement learning is bounded by what the base model can already produce, but distillation from a stronger teacher is not, so a distilled model\'s pass@k curve should sit above its base model everywhere. This contrast is the structural device that turns the Tsinghua result from "reinforcement learning disappoints" into something larger: the boundary is set by where the knowledge comes from. We hold distill_pikafish, a network trained on engine-generated games, which is exactly that positive control.'));
body.push(P('**A complication to anticipate rather than discover late.** Table 7 shows the engine-taught network at 1501.5 ± 68.4 and the human-taught network at 1489.5 ± 68.2 in the same pool, a difference of 12.0 Elo against intervals of ± 68. On playing strength they are indistinguishable. If the distillation curve also fails to rise above the imitation curve, the contrast does not fire and the finding becomes harder to frame. That would itself be a reportable result, but it should be expected.'));

body.push(H1('7. JiangJun methods: non-transitivity measurements'));
body.push(P('JiangJun observes that a game\'s space of strategies has a transitive axis, along which stronger beats weaker, wrapped in non-transitive cycles where A beats B, B beats C and C beats A. Those cycles are widest at intermediate skill and narrow at the top and the bottom, which is the shape the spinning-top picture refers to. The practical consequence is that an agent trained only against its own most recent version can go round a cycle instead of improving, while appearing to win.'));
body.push(P('The measurements are cheap and their inputs already exist, subject to section 9.2.'));

body.push(H2('7.1 B1, Nash clustering over the existing agent pool'));
body.push(P('**Cost:** about an hour, since the matrices exist and the computation is a small linear program. **Status:** runnable.'));
body.push(P('**Method.** Find the Nash equilibrium of the payoff matrix. The strategies it places weight on form the first cluster. Remove them and repeat on what remains. The index of a cluster measures transitive strength, and the size of a cluster measures how much non-transitivity exists at that strength.'));
body.push(P('**What it would establish.** Something sharper than the present wording. At the moment the result is reported as overlapping confidence intervals, which is a statement about measurement precision. Nash clustering would instead say whether the paradigms occupy one layer of the strategy space rather than a ladder, which is a structural claim about the game.'));
body.push(P('**Limitation, and it is a real one.** Czarnecki et al. generated roughly a thousand agents per game by sweeping search depth and simulation count in order to cover the skill range deliberately, and they included agents that try to lose. We have six paradigms plus a floor and an engine. Cluster sizes computed over a pool that small describe the pool, not Xiangqi, so the claim must be phrased as a statement about the agents compared.'));

body.push(H2('7.2 B2, counting three-cycles'));
body.push(P('**Cost:** minutes. **Status:** runnable.'));
body.push(P('**Method.** Finding the longest cycle in a strategy space is NP-hard, which means no efficient exact algorithm is known, so JiangJun counts cycles of length three instead. Binarise the payoff matrix so an entry is 1 where the row agent beats the column agent and 0 otherwise. The diagonal of that matrix cubed then counts the three-cycles passing through each agent. The result is exact and the implementation is one line.'));
body.push(P('**Limitation.** With around ten agents the number of possible three-cycles is small, so the measurement is coarse. It can show that cycles exist. It cannot support a claim about how non-transitivity varies with skill.'));

body.push(H2('7.3 B3, cycling among the project\'s own MCTS checkpoints'));
body.push(P('**Cost:** a few hours of play between three existing checkpoints. **Status:** runnable.'));
body.push(P('**Method and purpose.** JiangJun\'s motivating result is that three successive AlphaZero-style checkpoints from a single self-play run beat each other in a cycle, which is what turns non-transitivity from a theoretical worry into a demonstrated failure of the standard method. We hold three checkpoints from our own self-play run: mcts_agent3, mcts_agent3_v2 and mcts_agent3_v2.best. Playing them against one another with randomised openings and enough games per pairing would show whether the same cycling appears here.'));
body.push(P('**What it would establish.** If they cycle, that is an independent replication of JiangJun\'s motivating observation on a different system at a far smaller scale, which is a finding in its own right. If they do not, that is also worth reporting, since it bounds when the problem appears.'));
body.push(P('**Caution.** Three checkpoints admit only one possible three-cycle, so the outcome is a single observation rather than a measurement. The checkpoints also differ in training length, which is a confound: a cycle among them could reflect the stage of training rather than non-transitivity in the game.'));

body.push(H2('7.4 B4, relative population performance'));
body.push(P('**Cost:** a round-robin, which section 9.6 prices at 44 to 74 hours on the laptop, followed by one Nash computation. **Status:** the most expensive item proposed, and the only one that needs a scope decision first.'));
body.push(P('**Method.** Relative population performance, written v(A,B), compares two populations rather than two agents. It is the value of the Nash equilibrium of the matrix of outcomes between them. A positive value means population A genuinely improved on population B rather than cycling around it.'));
body.push(P('**What it would establish.** The strongest objection to a four-paradigm comparison is that it compares individual trained artifacts rather than the paradigms themselves: a different seed or a different stopping point might have given a different ranking. Treating each paradigm\'s checkpoints as a population and comparing populations addresses that objection directly, with one equation.'));
body.push(P('**Limitation.** We have at most two or three checkpoints per paradigm, and they were not saved with this use in mind. Populations of that size make the measure noisy, and the result would have to be presented with that stated.'));

body.push(H1('8. Infeasible methods'));
body.push(P('These remain out of reach even with the server described in section 9.6. Two GPUs against the 90 used by JiangJun is a factor of forty-five in device count, so hardware of this kind narrows the gap without closing it.'));
body.push(table(
  ['Method', 'What the original required', 'Position here'],
  [
    ['Training the JiangJun algorithm itself', '90 V100 GPUs, 78 of them dedicated to generating self-play games', 'One epoch of that exceeds this project\'s entire compute budget to date. Not attempted.'],
    ['Exploitability as JiangJun computes it', 'An approximate best response trained per agent, roughly 150,000 steps on 40 V100 GPUs', 'Exploitability measures how badly a strategy loses to an opponent trained specifically to beat it, so it requires training that opponent. A cheaper substitute is to use Pikafish at a fixed depth as a probe opponent, but Pikafish is a strong general opponent rather than a tailored one. It must therefore be named a probe-opponent worst-case score and described as a lower bound, never as exploitability.'],
    ['The spinning-top profile over human play', 'Over ten thousand human games binned by their published Elo ratings', 'Our corpus of human games carries no rating tags, so there is nothing to bin by. Ratings could be fitted from the graph of results first, which is possible and arguably methodologically stronger, but it is a separate piece of work. See section 9.5.'],
  ],
  [2100, 2600, 4660],
));
body.push(CAP('Table 8. What is not attempted, and the figure that decides it in each case.'));

body.push(H1('9. Constraints on the results'));

body.push(H2('9.1 Two confounds about what was warm-started from what'));
body.push(P('Both of these are the same mistake made twice: assuming a warm start was complete when it was partial. Each reached a document before anyone read the training code, so both are recorded here explicitly.'));
body.push(P('**The PPO agent is not a fine-tuned imitation policy.** Warm-starting PPO from the imitation checkpoint transfers only the shared body of the network, that is the input convolution and the residual tower. The policy and value heads belong to the reinforcement-learning library and begin from fresh weights. The two networks therefore share a feature extractor and nothing else. The consequence is a matter of interpretation rather than of arithmetic: the 244.7 Elo gap in Table 5 is real and its intervals do not overlap, but it is not reinforcement learning degrading the imitation policy, because that policy was never carried across. Only an imitation representation was. Any sentence of the form "reinforcement learning made the imitation policy worse" has to go, here and in the paper. The agent is named ILPPO in the results files, and that name is what carried the assumption.'));
body.push(P('**The MCTS agent is not the imitation network with search added to it.** It is warm-started from the imitation checkpoint and then trained further, so its weights are not the imitation network\'s. This was checked by comparing the two checkpoints, whose first convolutional layer differs in both checksum and mean. The convenient description "the same network, with and without search" is false of that agent and a reviewer would see it at once. The fix costs nothing, because the search agent takes a network as an argument: run the analysis with search over the frozen imitation checkpoint, and keep the trained agent as a separate arm answering a different question, namely how much of its strength comes from search and how much from the extra training.'));
body.push(P('One consequence for section 6 is worth repeating. Only mcts_agent3_v2 is a true continuation of the imitation network, because MCTS training loads the whole network. Experiments A1, A2 and A4 depend on that relationship and use that pair. A3 and A5 do not depend on it, since they compare a network\'s own move ranking against the engine or against the move the search agent chose.'));

body.push(H2('9.2 The head-to-head matrices were repaired, not re-measured'));
body.push(P('The original files mixed two different statistics: one half of each matrix held win rate and the other held score. The effect was that an agent which drew often read as losing every game. The values were recovered by solving against the score column of the corresponding Elo table, and the recovery was accepted only after refitting Elo from the recovered matrix reproduced the published column to within 0.05. That is a strong check, because it uses a constraint that was not used to produce the answer. The matrices are nonetheless a reconstruction, and any use of them should say so.'));

body.push(H2('9.3 Ratings from different pools are not comparable'));
body.push(P('Each round-robin was fitted and then centred on 1500 independently, so ratings may be compared only within a single pool. Tables 5, 6 and 7 are therefore presented separately and never read across. The clearest illustration is the classical search agent, which appears at 1523.6, 1460.3, 1584.5 and 1473.7 in four pools without changing at all. The joint league described in section 9.6 exists to remove this limitation.'));

body.push(H2('9.4 The leading hypothesis is not established'));
body.push(P('The project proposed that search guided by a learned network would rate highest. Table 6 gives it at 1690.9 ± 92.1 against imitation at 1597.1 ± 79.8, from 80 games per agent, and those intervals overlap substantially. The repaired head-to-head matrix agrees, with the search agent scoring 0.50 against imitation, which is level. The hypothesis is therefore not supported by the present evidence. The analysis proposed in section 6 does not require that gap to be significant, but the paper must not describe it as though it were.'));

body.push(H2('9.5 The corpus is limited by rating tags rather than by size'));
body.push(P('This is the one place where the project is constrained by data rather than by computation. The human-game corpus carries no player ratings, which is what blocks the spinning-top profile in Table 8. The requirement is a *rated* corpus rather than simply a larger one, because ratings are what allow human play to be grouped by strength. Collecting or fitting them is the next piece of data work planned. Whether a larger corpus would also raise the imitation baseline has not been tested, so no benefit is claimed for it here.'));

body.push(H2('9.6 Scale, hardware and the cost of the round-robin'));
body.push(P('Every result reported above was produced on one consumer laptop GPU, an RTX 4060 Laptop with 8 GB of memory, on the order of 100 GPU-hours in total. Sustained training caused thermal throttling, which was managed by running in cooled bursts with reduced batch sizes. Conclusions are therefore indexed to that scale, and the document says so rather than implying generality. The Tsinghua authors are careful in the same way, leaving open whether scaling reinforcement learning further would eventually break the boundary they identify.'));
body.push(P('Since those runs the supervisor has provided a server with two NVIDIA RTX 5880 Ada Generation GPUs, 48 GB each. Nothing in this document has been run on it, so it is reported as a resource and not as a result.'));
body.push(P('The round-robin that experiment B4 needs is priced as follows. The joint league is stopped at 6 of 55 pairs; it stopped on 21 November and nothing is running. At the observed rate the full pool is roughly 74 hours, and the classical search agent at depth 3 accounts for about 30 of those: at depth 3 it took over 10,000 seconds against a single opponent where depth 2 took 2,809. Dropping the depth-3 agent removes about 30 hours and costs no claim, because in the project\'s own taxonomy search depth is a lever within the classical-search row rather than a paradigm of its own. The six finished pairs remain valid either way. On the server the pairings are independent of one another and can be split across the two devices, and the memory headroom removes the reduced batch sizes, but no speed-up is quoted because none has been measured.'));

body.push(H2('9.7 Determinism'));
body.push(P('The neural agents play deterministically. This has already distorted a result once: before opening randomisation was added, a hundred-game match between two of them consisted of two distinct games repeated fifty times each, and the confidence interval computed from 100 games was overstated by roughly a factor of seven. Every new experiment must randomise openings, and results obtained with and without randomisation must not be pooled.'));

body.push(H1('10. Figures that would strengthen this document'));
body.push(P('This section is addressed to the author rather than to the reader. None of these figures exists yet. Each is listed with the claim it would carry and where it belongs. The prompts for generating the four schematic diagrams are kept alongside this document in research/papers/figure-prompts.md.'));
body.push(table(
  ['Figure', 'Placement', 'What it must show', 'How to make it'],
  [
    ['F1. The shared apparatus', 'Section 4', 'One board representation, one action space and one network architecture feeding four interchangeable decision functions, with a random floor and the engine as ceiling. Shows that the method is the only variable.', 'Schematic, no data. Gemini prompt 1.'],
    ['F2. What transferred from what', 'Section 9.1', 'The imitation network split into body and head; only the body reaching the PPO agent, the whole network reaching the MCTS agent. This is the figure that would have prevented the error section 9.1 records.', 'Schematic, no data. Gemini prompt 2.'],
    ['F3. A three-cycle', 'Section 7.2', 'Three agents in a ring, each arrow pointing from winner to loser, so that no ordering by strength exists.', 'Schematic, no data. Gemini prompt 3.'],
    ['F4. The spinning top', 'Section 7', 'A strategy space whose non-transitive width is greatest at intermediate strength and narrow at both extremes.', 'Schematic, no data. Gemini prompt 4.'],
    ['F5. Fitted ratings with intervals', 'Section 5', 'The ratings of Table 6 as points with their 95 per cent intervals drawn, so that the overlap between the top two is visible rather than asserted.', '**Real data. Do not generate this with an image model.** Plot it from results/exp1_agent3_v2/exp1_elo.csv with the project\'s own figure scripts.'],
    ['F6. pass@k curves', 'Section 6.3, once A3 has run', 'The project\'s own pass@k curves for the base and descendant networks, with the sample size and the centipawn margin stated.', '**Real data, and the data does not exist yet.** Must not be drawn speculatively.'],
  ],
  [1700, 1200, 3760, 2700],
));
body.push(CAP('Table 9. Proposed figures. The division matters: a schematic may be drawn by hand or by an image model, but a figure that appears to report measurements must be plotted from the measurements.'));
body.push(P('The reason for that division is the same standard applied to the numbers in this document. A chart produced by an image model looks like a measurement and is not one. In a project whose argument is that results are often reported as stronger than their evidence, a drawn curve presented as data would undermine the argument it was meant to illustrate.'));

// --- document ------------------------------------------------------------
const doc = new Document({
  creator: 'Alma Nurul Salma',
  title: 'JiangJun and Tsinghua Methods: A Detailed Implementation Assessment',
  styles: {
    default: {
      document: {
        run: { font: SERIF, size: 22, color: '000000' },
        paragraph: { spacing: { line: 264 } },
      },
      heading1: {
        run: { font: SERIF, size: 26, bold: true, color: '000000' },
        paragraph: { spacing: { before: 280, after: 120, line: 264 }, keepNext: true },
      },
      heading2: {
        run: { font: SERIF, size: 23, bold: true, color: '000000' },
        paragraph: { spacing: { before: 200, after: 90, line: 264 }, keepNext: true },
      },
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
  if (r.status === 0) process.stdout.write(r.stdout);
  else {
    console.error('WARNING: could not strip ZIP folder entries.');
    console.error(r.stderr || r.error);
    process.exitCode = 1;
  }
});
