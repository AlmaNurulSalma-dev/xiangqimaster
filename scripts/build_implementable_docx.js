// Rebuilds research/papers/implementable-ideas.docx from this file.
//
//   node scripts/build_implementable_docx.js [out.docx]
//
// Defaults to research/papers/implementable-ideas.docx. Run from the repo root so
// that require('docx') resolves. Edit THIS file, never the .docx: the document is
// generated, the same way the figures are.
//
// DELIBERATE DEVIATIONS from references/typography.md, asked for by the author
// because the supervisor is short of time. Do not "fix" these back:
//   * Times New Roman throughout, not Calibri.
//   * All text black. No coloured headings.
//   * Short. Purpose, Questions for the Supervisor and Writing Conventions were
//     all cut. The questions are asked in chat instead,, which is where that
//     conversation actually happens.
// The long version, with those sections and the methodological asides, is in git
// history at commit d8bd818.
//
// After building, render it and read every page. Note that Word's PDF export
// hangs on this machine; see references/docx.md for what works instead.

const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, PageBreak,
  Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType,
  LevelFormat, convertInchesToTwip,
} = require('docx');
const fs = require('fs');

const SERIF = 'Times New Roman';
const HDR_FILL = 'F2F2F2';   // neutral grey; the only non-white fill
const CONTENT_W = 9360;      // Letter, 1in margins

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
const BULLET = (text) => new Paragraph({
  children: runs(text), numbering: { reference: 'bullets', level: 0 },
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
      ...rows.map(r => new TableRow({
        children: r.map((c, i) => cell(c, { width: widths[i] })),
      })),
    ],
  });
}

const CAP = (text) => new Paragraph({
  children: runs(text, { size: 18, italics: true, color: '000000' }),
  spacing: { before: 70, after: 200, line: 240 },
});

// --- content -------------------------------------------------------------
const body = [];

body.push(new Paragraph({
  children: [new TextRun({ text: 'JiangJun and Tsinghua Methods: An Implementation Assessment',
    bold: true, size: 32, color: '000000', font: SERIF })],
  spacing: { after: 90, line: 264 },
}));
body.push(new Paragraph({
  children: [new TextRun({ text: 'Xiangqi paradigm-comparison project · Alma Nurul Salma (L25020007) · 26 November 2026',
    size: 20, color: '000000' })],
  spacing: { after: 280, line: 264 },
}));

body.push(H1('1. Proposed experiments and their cost'));
body.push(P('Everything below uses checkpoints, data and tools already on disk. None of it requires new training. The two papers serve different purposes: JiangJun supplies population-level measurements, and the Tsinghua paper supplies a way of asking what a method is actually doing rather than trying to improve it.'));
body.push(table(
  ['Order', 'Experiment', 'Cost', 'Contribution'],
  [
    ['1', 'A1: policy entropy, imitation vs the MCTS network trained from it', 'minutes', 'Whether further training sharpened the inherited policy'],
    ['2', 'B1 + B2: Nash clustering and three-cycles', '~1 hour', 'A structural claim, replacing "the intervals overlap"'],
    ['3', 'A3 + A4 + A5: pass@k, prior probability, distillation contrast', 'hours to a day', 'The pass@k direction, in full'],
    ['4', 'A2: entropy-matched control', 'hours', 'Rules out the best alternative explanation'],
    ['5', 'B3: cycle among our own MCTS checkpoints', 'a few hours', 'Possible replication of JiangJun\'s motivating result'],
    ['6', 'B4: relative population performance', '44 to 74 hours', 'Answers the "artifacts, not paradigms" objection'],
  ],
  [760, 3700, 1300, 3600],
));
body.push(CAP('Items 1 to 5 together cost about a day. Item 6 costs two to three days of continuous running.'));

body.push(H1('2. Tsinghua methods: policy sharpening and pass@k'));
body.push(P('The paper finds that reinforcement learning makes a model more likely to sample a good answer, but does not give it answers the base model could not already produce. The evidence is pass@k: sample k answers and ask whether any is correct. At k = 1 the trained model wins; at large k the base model overtakes it.'));
body.push(P('**A1, policy entropy.** mcts_agent3_v2 was initialised from the whole imitation network and then trained further, so its policy head is a continuation of the imitation policy head. We can therefore ask whether that further training sharpened the distribution it inherited, which is what the Tsinghua paper reports for language models. One inference pass over held-out positions answers it, and entropy alone does not prove causation, which is why A2 exists.'));
body.push(P('**A2, the entropy-matched control.** We raise the temperature of the sharpened policy until its entropy matches the imitation policy\'s, then re-run the evaluation. If strength recovers, entropy collapse is the mechanism; if not, something else is, and we would say so. This is the move that makes the Tsinghua paper credible: it builds the experiment that would have supported the obvious alternative explanation, runs it, and reports that it does not hold.'));
body.push(P('**A3, move-level pass@k.** Take the imitation network\'s top-k moves for k = 1, 3, 5, 10, 20, 50; ask Pikafish to score every legal move; a move passes if it is within a chosen margin of the engine\'s best. Then ask whether the move the search agent actually plays sits inside the network\'s top-k, and for which k. If it almost always does, search is reweighting rather than discovering. We have an advantage over the original paper here: it had to defend grading mathematics by final answer, because a model can guess, whereas an engine scores every move numerically. The centipawn margin is a free parameter, so the result should be a curve across several margins rather than one value.'));
body.push(P('**A4, the prior probability.** Record the probability the imitation policy assigns to the move the search agent chose. If it is consistently high, search is selecting from inside the prior rather than escaping it. Included in A3.'));
body.push(P('**A5, the distillation contrast.** Distillation from a stronger teacher is not bounded the way reinforcement learning is, so the distilled model\'s pass@k curve should sit above its base model everywhere. Without that contrast the finding reads as "RL disappoints"; with it, the finding becomes that the boundary is set by where the knowledge comes from. We already have distill_pikafish, trained on engine-generated games, which is exactly that control. One complication is worth anticipating: the existing results suggest the engine-taught network was not stronger than the human-taught one, so the contrast may not fire.'));

body.push(H1('3. JiangJun methods: non-transitivity measurements'));
body.push(P('JiangJun observes that a game\'s strategy space has a transitive axis, where stronger beats weaker, wrapped in non-transitive cycles, where A beats B, B beats C and C beats A. Those cycles are widest at intermediate skill, so an agent trained only against its own latest checkpoint can cycle rather than improve.'));
body.push(P('**B1, Nash clustering.** Find the Nash equilibrium of the payoff matrix, take the strategies it puts weight on as a cluster, remove them and repeat. Cluster index measures transitive strength and cluster size measures how much non-transitivity exists at that strength. This would let us say whether the paradigms occupy one layer of the strategy space rather than a ladder, which is a structural claim rather than a statement about measurement precision. The limitation is real: the original work generated about a thousand agents per game to cover the skill range, and we have six paradigms plus a floor and an engine, so the claim must be about the agents compared rather than about Xiangqi.'));
body.push(P('**B2, three-cycles.** Binarise the payoff matrix and the diagonal of its cube counts the three-cycles through each agent. Exact, and one line of code. With around ten agents it is coarse: it can show cycles exist, not how non-transitivity varies with skill.'));
body.push(P('**B3, cycling among our own MCTS checkpoints.** JiangJun\'s motivating result is that three successive AlphaZero checkpoints from one self-play run beat each other in a cycle. We hold three MCTS checkpoints from our own run. If they cycle, that is an independent replication on a different system at a far smaller scale. Three checkpoints give only one possible cycle, so it would be a single observation, and they differ in training length, which is a confound.'));
body.push(P('**B4, relative population performance.** v(A,B) compares two populations rather than two agents, as the value of the Nash equilibrium of the matrix between them; a positive value means population A genuinely improved on B rather than cycling around it. This addresses the strongest objection to a four-paradigm comparison, that it compares trained artifacts rather than paradigms. It needs the round-robin, which is the 44 to 74 hours in the table, and we have at most two or three checkpoints per paradigm, which makes the measure noisy.'));

body.push(H1('4. Infeasible methods'));
body.push(P('These remain out of reach even with the server described in section 5. Two GPUs against the 90 used by JiangJun is a gap of forty-five times in device count, so hardware of this kind narrows it without closing it.'));
body.push(BULLET('**Training the JiangJun algorithm.** Their system ran on 90 V100 GPUs, 78 generating self-play. One epoch exceeds this project\'s entire compute budget.'));
body.push(BULLET('**Exploitability as they compute it.** Their best responses were AlphaZero agents trained for about 150,000 steps on 40 V100 GPUs. A cheaper proxy is possible, using Pikafish at a fixed depth as a probe opponent, but it must be named differently and described as a lower bound.'));
body.push(BULLET('**The spinning-top profile over human play.** They binned over ten thousand human games by published Elo. Our corpus has no rating tags, so ratings would have to be fitted first. That is possible, and arguably stronger, but it is separate work.'));

body.push(H1('5. Constraints on the results'));
body.push(BULLET('**The PPO agent is not a fine-tuned imitation policy.** Warm-starting PPO from the imitation checkpoint transfers only the shared body; the policy and value heads start fresh. So the 244.7-Elo gap between the two is real, at 1688.9 ± 47.2 against 1444.2 ± 39.9 in the same pool with intervals that do not overlap. But it is not reinforcement learning degrading the imitation policy, because that policy was never carried over. Only mcts_agent3_v2 is a true continuation, which is why A1 uses it.'));
body.push(BULLET('**The MCTS agent is not the imitation network with search added.** It is warm-started and then trained further; the two checkpoints\' first convolutional layer differs in checksum and mean. For the analysis we run MCTS over the frozen imitation checkpoint, and keep the trained agent as a separate arm.'));
body.push(BULLET('**The head-to-head matrices were repaired, not re-measured.** The original files mixed win rate and score; values were recovered against the Elo table\'s score column and verified by refitting to within 0.05 Elo. Also, the six Elo tables are each re-centred on 1500, so they cannot be quoted against one another: the same agent reads 1523.6, 1460.3, 1584.5 and 1473.7 across four pools.'));
body.push(BULLET('**The premise is not established at the strength level.** MCTS rates 1690.9 ± 92.1 against imitation at 1597.1 ± 79.8, and those intervals overlap; the repaired matrix agrees, with MCTS scoring 0.50 against imitation. The hypothesis that MCTS would rate highest is not supported. The pass@k analysis does not depend on that gap, and the paper must not claim it is significant.'));
body.push(BULLET('**The absolute scale rests on one unmeasured number.** Pikafish\'s assigned rating is a placeholder of 2600 at depth 8. It can be refitted from stored results without replaying games, but until it is settled, absolute ratings are provisional.'));
body.push(BULLET('**Scale, and the hardware now available.** Every result reported so far was produced on one consumer laptop GPU, an RTX 4060 Laptop with 8 GB of VRAM, on the order of 100 GPU-hours in total. Those conclusions are therefore indexed to that scale. Since those runs, the supervisor has provided a server with two NVIDIA RTX 5880 Ada Generation GPUs, 48 GB each. Nothing here has been run on it yet, so every number above remains a laptop number. It matters most for item 6, whose 44 to 74 hours was measured on the laptop: the pairings are independent and can be split across the two devices, and the memory headroom removes the reduced batch sizes that thermal throttling forced. No speed-up is quoted, because none has been measured.'));
body.push(BULLET('**The human-game corpus carries no rating tags.** This is the one place where the project is limited by data rather than by compute, and it is what blocks the spinning-top profile in section 4. The need is a *rated* corpus rather than simply a larger one: ratings are what let human play be binned by strength. Collecting or fitting them is the next piece of data work planned. Whether a larger corpus would also lift the imitation baseline is untested, so it is not claimed here.'));
body.push(BULLET('**The neural agents are deterministic.** This already mattered once: before opening randomisation was added, a hundred-game match was two distinct games repeated fifty times each, and the confidence interval was overstated roughly sevenfold. Any new experiment must randomise openings.'));

// --- document ------------------------------------------------------------
const doc = new Document({
  creator: 'Alma Nurul Salma',
  title: 'JiangJun and Tsinghua Methods: An Implementation Assessment',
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
});
