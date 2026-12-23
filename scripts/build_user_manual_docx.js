// Builds research/30_user_manual.docx, the XiangqiMaster software user manual.
//
//   node scripts/build_user_manual_docx.js [out.docx]
//
// Run from the repo root. The screenshots come first, from
//   C:/Python314/python.exe scripts/shoot_manual_screens.py
// which writes research/figures/user_manual/{en,zh}/NN_name.jpg.
//
// The manual follows the course's Software User Manual template (A4, Times New
// Roman 12 pt, 1.5 line spacing, first-line indent, numbered headings typed into
// the heading text, tables with a grey header row and the caption above, steps
// numbered by hand). Its structure is the template's, section for section; where
// a template section does not apply (accounts, database) it says so rather than
// being dropped, because a reader checking against the template looks for it.
//
// The .docx is GENERATED. Edit this file and rebuild; never edit the .docx.
//
// House rules, asked for by the author: no em dash and no en dash anywhere,
// British spelling, no serial comma, no exclamation marks.
//
// ELO: read straight from results/league_with_bots/elo_random1500.csv, the one
// fit of all sixteen agents (the league's 55 pairs and the 65 bot pairs). The
// strength level is derived from the same number with the demo's bands, and the
// build fails if the cast's level disagrees, so the manual cannot drift from
// the cards (tests/test_webapp checks the cards against the same CSV).

const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, ImageRun, Table, TableRow,
  TableCell, WidthType, ShadingType, AlignmentType, LevelFormat, BorderStyle,
  Footer, PageNumber, TableOfContents, VerticalAlign, TabStopType, TabStopPosition,
} = require('docx');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const OUT = process.argv[2] || path.join(ROOT, 'research', '30_user_manual.docx');
const SHOTS = path.join(ROOT, 'research', 'figures', 'user_manual');

const LEAGUE_CSV = path.join(ROOT, 'results', 'league_with_bots', 'elo_random1500.csv');
const FITTED = Object.fromEntries(fs.readFileSync(LEAGUE_CSV, 'utf8').trim().split(/\r?\n/).slice(1)
  .map((l) => l.split(',')).map(([agent, , elo, ci, , games]) => [agent, { elo: +elo, ci: +ci, games: +games }]));
// demo card -> league agent, and the mark the card carries where the demo plays
// it differently from the league ("~" fewer simulations, "+" deeper search)
const LEAGUE_OF = {
  'Random': ['random', ''], 'Minimax d1': ['minimax_d1', ''], 'Minimax d2': ['minimax_d2', ''],
  'Minimax d3': ['minimax_d3', ''], 'IL (human)': ['il_human', ''], 'MCTS v2': ['mcts_v2', '~'],
  'Distill (Pikafish)': ['distill_small', ''], 'Pikafish MAX': ['pikafish_d8', '+'],
  'IL + search': ['search_full', ''], 'IL + search, top move only': ['search_top1', ''],
  'IL + search, no move list': ['search_uniform', ''], 'IL + search, no judgement': ['search_value_zero', ''],
  'IL + search, random judgement': ['search_value_noise', ''],
};
function eloCell(agent) {
  const [league, mark] = LEAGUE_OF[agent];
  const f = FITTED[league];
  if (!f) throw new Error('no fitted rating for ' + league);
  if (league === 'random') return '1500 (anchor)';
  const r = Math.round(f.elo);
  return (mark === '~' ? '~' : '') + r + (mark === '+' ? '+' : '') + ' \u00b1 ' + Math.round(f.ci);
}
const ratingOf = (agent) => FITTED[LEAGUE_OF[agent][0]].elo;
function bandOf(agent) {
  const [league] = LEAGUE_OF[agent]; const e = FITTED[league].elo;
  return league === 'pikafish_d8' ? 5 : e < 1600 ? 1 : e < 1700 ? 2 : e < 1800 ? 3 : 4;
}

// ── page and type, measured from the template ──────────────────────────────
const PAGE_W = 11906, PAGE_H = 16838, MARGIN = 1417;
const CONTENT = PAGE_W - 2 * MARGIN;                 // 9072 dxa
const FONT = { ascii: 'Times New Roman', hAnsi: 'Times New Roman', cs: 'Times New Roman', eastAsia: 'SimSun' };
const BODY = 24, SMALL = 21;                         // half-points: 12 pt, 10.5 pt

// ── text helpers ───────────────────────────────────────────────────────────
// Inline markup: **bold**, `mono`. Nothing else, so nothing surprising.
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const t = m[0];
    if (t.startsWith('**')) out.push(new TextRun({ text: t.slice(2, -2), bold: true, ...base }));
    else if (t.startsWith('*')) out.push(new TextRun({ text: t.slice(1, -1), italics: true, ...base }));
    else out.push(new TextRun({ text: t.slice(1, -1), font: { ascii: 'Consolas', hAnsi: 'Consolas', eastAsia: 'SimSun' }, ...base, size: (base.size || BODY) - 2 }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}
const P = (text, opts = {}) => new Paragraph({ children: runs(text), ...opts });
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const H3 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(t)] });
const LABEL = (t) => new Paragraph({ children: [new TextRun({ text: t, bold: true })], indent: { firstLine: 0 }, keepNext: true });
// The template numbers its steps by hand, indented 420 with no hanging indent.
const STEPS = (items) => items.map((s, i) => new Paragraph({
  children: runs(`${i + 1}. ${s}`), indent: { left: 420, firstLine: 0 }, keepLines: true, alignment: AlignmentType.LEFT,
}));
const BULLETS = (items) => items.map((s) => new Paragraph({
  children: runs(s), numbering: { reference: 'bullets', level: 0 }, alignment: AlignmentType.LEFT,
}));
// Function / Steps / Expected result, the template's pattern for every function.
function fn(what, steps, expected) {
  return [
    P(`**Function:** ${what}`, { indent: { firstLine: 0 } }),
    LABEL('Steps:'),
    ...STEPS(steps),
    P(`**Expected result:** ${expected}`, { indent: { firstLine: 0 } }),
  ];
}

// ── tables ─────────────────────────────────────────────────────────────────
let tableNo = 0;
const border = { style: BorderStyle.SINGLE, size: 4, color: '000000' };
const borders = { top: border, bottom: border, left: border, right: border, insideHorizontal: border, insideVertical: border };
function cell(text, width, header, keep) {
  return new TableCell({
    width: { size: width, type: WidthType.DXA },
    verticalAlign: VerticalAlign.CENTER,
    shading: header ? { type: ShadingType.CLEAR, color: 'auto', fill: 'D9D9D9' } : undefined,
    margins: { top: 28, bottom: 28, left: 85, right: 85 },
    children: [new Paragraph({
      children: runs(text, { size: SMALL, bold: header || undefined }),
      alignment: header ? AlignmentType.CENTER : AlignmentType.LEFT,
      spacing: { line: 240 }, indent: { firstLine: 0 }, keepNext: keep || undefined,
    })],
  });
}
// Tables are cited before they appear (a paragraph introduces the table under
// it), so their numbers are fixed here, in document order, and table() checks
// that each table is built in that order.
const TABLE_ORDER = ['funcs', 'terms', 'machine', 'software', 'files', 'roles', 'storage', 'cast', 'verdicts', 'faults', 'keys'];
const T = (key) => { const i = TABLE_ORDER.indexOf(key); if (i < 0) throw new Error('no such table: ' + key); return `Table ${i + 1}`; };
function table(key, title, widths, header, rows) {
  tableNo += 1;
  if (TABLE_ORDER[tableNo - 1] !== key) throw new Error(`table ${key} built as Table ${tableNo}, expected ${TABLE_ORDER[tableNo - 1]}`);
  const sum = widths.reduce((a, b) => a + b, 0);
  if (sum !== CONTENT) throw new Error(`table "${title}" widths sum to ${sum}, not ${CONTENT}`);
  return [
    new Paragraph({
      children: [new TextRun({ text: `Table ${tableNo}  ${title}`, size: SMALL })],
      alignment: AlignmentType.CENTER, keepNext: true,
      spacing: { before: 120, after: 80 }, indent: { firstLine: 0 },
    }),
    new Table({
      width: { size: CONTENT, type: WidthType.DXA }, columnWidths: widths, borders,
      alignment: AlignmentType.CENTER,
      rows: [
        new TableRow({ tableHeader: true, cantSplit: true, children: header.map((h, i) => cell(h, widths[i], true, true)) }),
        ...rows.map((r, k) => new TableRow({ cantSplit: true,
          children: r.map((c, i) => cell(c, widths[i], false, rows.length <= 10 && k < rows.length - 1)) })),
      ],
    }),
    new Paragraph({ children: [], spacing: { after: 60 } }),
  ];
}

// ── figures: every screen in both editions ─────────────────────────────────
let figNo = 0;
const figRef = {};
const PX = (dxa) => Math.round(dxa / 1440 * 96);
// Width and height from the JPEG's frame header, since the cropped screens
// (one dialog or one panel) each have their own shape.
function jpegSize(buf) {
  for (let i = 2; i < buf.length - 9;) {
    if (buf[i] !== 0xff) { i += 1; continue; }
    const m = buf[i + 1];
    if (m >= 0xc0 && m <= 0xc3) return { h: buf.readUInt16BE(i + 5), w: buf.readUInt16BE(i + 7) };
    i += 2 + buf.readUInt16BE(i + 2);
  }
  throw new Error('no JPEG frame header');
}
function img(lang, name, wDxa, maxHDxa) {
  const file = path.join(SHOTS, lang, name + '.jpg');
  if (!fs.existsSync(file)) throw new Error('missing screenshot ' + file);
  const data = fs.readFileSync(file), sz = jpegSize(data);
  let w = PX(wDxa), h = Math.round(w * sz.h / sz.w);
  if (maxHDxa && h > PX(maxHDxa)) { h = PX(maxHDxa); w = Math.round(h * sz.w / sz.h); }
  return new ImageRun({ type: 'jpg', data, transformation: { width: w, height: h } });
}
function caption(text) {
  return new Paragraph({
    children: [new TextRun({ text, size: SMALL })], alignment: AlignmentType.CENTER,
    spacing: { before: 60, after: 160 }, indent: { firstLine: 0 },
  });
}
// A main screen: English above Chinese, each at full width.
function figStacked(key, name, title) {
  figNo += 1; figRef[key] = figNo;
  const pic = (lang) => new Paragraph({ children: [img(lang, name, CONTENT - 200)], alignment: AlignmentType.CENTER, keepNext: true, indent: { firstLine: 0 }, spacing: { before: 80 } });
  return [pic('en'), pic('zh'), caption(`Figure ${figNo}  ${title} (top: English edition; bottom: Chinese edition).`)];
}
// A lesser screen: the two editions side by side.
function figSide(key, name, title) {
  figNo += 1; figRef[key] = figNo;
  const half = CONTENT / 2;
  const none = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
  const nb = { top: none, bottom: none, left: none, right: none, insideHorizontal: none, insideVertical: none };
  const c = (lang) => new TableCell({
    width: { size: half, type: WidthType.DXA }, borders: nb,
    margins: { top: 40, bottom: 40, left: 40, right: 40 },
    children: [new Paragraph({ children: [img(lang, name, half - 140, 5400)], alignment: AlignmentType.CENTER, indent: { firstLine: 0 } })],
  });
  return [
    new Table({ width: { size: CONTENT, type: WidthType.DXA }, columnWidths: [half, half], borders: nb,
      rows: [new TableRow({ cantSplit: true, children: [c('en'), c('zh')] })] }),
    caption(`Figure ${figNo}  ${title} (left: English edition; right: Chinese edition).`),
  ];
}
// Figures are numbered as they are built, so the prose that cites one is built
// after it: F() looks the number up and fails loudly if the figure is missing.
const F = (key) => { if (!figRef[key]) throw new Error('figure not yet defined: ' + key); return `Figure ${figRef[key]}`; };

// ── the cast, from webapp/server.py _CHARACTERS and webapp_zh/server.py _ZH ─
const LEVEL = { 1: '1 LEARNING', 2: '2 STEADY', 3: '3 SHARP', 4: '4 STRONG', 5: '5 MASTER' };
const CAST = [
  ['Random', 'The Nephew', '外甥', 'a legal move chosen at random', 1],
  ['Minimax d1', 'The Courier', '快递员', 'classical search one move deep, no network', 2],
  ['Minimax d2', 'The Shopkeeper', '店主', 'classical search two moves deep', 3],
  ['Minimax d3', 'The Retiree', '退休老人', 'classical search three moves deep', 4],
  ['IL (human)', 'The Copyist', '抄谱人', 'the network trained to imitate human master games; plays its first choice', 4],
  ['MCTS v2', 'The Seer', '先知', 'Monte Carlo tree search with a network started from the Copyist\'s and trained further; 48 simulations a move in the demo', 4],
  ['Distill (Pikafish)', 'The Understudy', '替身', 'the network trained to copy the Pikafish engine', 3],
  ['Pikafish MAX', 'The Old Man', '老爷子', 'the Pikafish engine itself, searching 12 plies deep', 5],
  ['IL + search', 'The Scholar', '书生', 'search experiment: a frozen imitation network with the full search', 4],
  ['IL + search, top move only', 'The Stubborn One', '犟人', 'search experiment: the search may consider only the network\'s first choice', 4],
  ['IL + search, no move list', 'The Wanderer', '游荡者', 'search experiment: the network\'s list of likely moves is replaced by a flat one', 2],
  ['IL + search, no judgement', 'The Dreamer', '梦想家', 'search experiment: the network\'s judgement of who is winning is set to zero', 4],
  ['IL + search, random judgement', 'The Gambler', '赌徒', 'search experiment: the network\'s judgement of who is winning is replaced by noise', 4],
];

const REFS = [
  "Bradley, R. A. and Terry, M. E. (1952). Rank analysis of incomplete block designs: I. The method of paired comparisons. *Biometrika*, 39(3/4), 324-345.",
  "Browne, C. B., Powley, E., Whitehouse, D., Lucas, S. M., Cowling, P. I., Rohlfshagen, P., Tavener, S., Perez, D., Samothrakis, S. and Colton, S. (2012). A survey of Monte Carlo tree search methods. *IEEE Transactions on Computational Intelligence and AI in Games*, 4(1), 1-43.",
  "Chen, M. et al. (2021). Evaluating large language models trained on code. arXiv:2107.03374.",
  "Chen, Y., Liu, S., Lyu, Y., Zhang, C., Shi, J. and Xu, T. (2025). Xiangqi-R1: Enhancing spatial strategic reasoning in LLMs for Chinese chess via reinforcement learning. arXiv:2507.12215.",
  "Coulom, R. (2006). Efficient selectivity and backup operators in Monte-Carlo tree search. *Computers and Games*, LNCS 4630, 72-83.",
  "Elo, A. E. (1978). *The Rating of Chessplayers, Past and Present.* New York: Arco.",
  "Goodfellow, I., Bengio, Y. and Courville, A. (2016). *Deep Learning.* Cambridge, MA: MIT Press.",
  "He, K., Zhang, X., Ren, S. and Sun, J. (2016). Deep residual learning for image recognition. *Proceedings of CVPR*, 770-778.",
  "Henderson, P., Islam, R., Bachman, P., Pineau, J., Precup, D. and Meger, D. (2018). Deep reinforcement learning that matters. *Proceedings of AAAI*, 32(1).",
  "Hinton, G., Vinyals, O. and Dean, J. (2015). Distilling the knowledge in a neural network. arXiv:1503.02531.",
  "Knuth, D. E. and Moore, R. W. (1975). An analysis of alpha-beta pruning. *Artificial Intelligence*, 6(4), 293-326.",
  "Kocsis, L. and Szepesvári, C. (2006). Bandit based Monte-Carlo planning. *ECML*, LNCS 4212, 282-293.",
  "Kulal, S., Pasupat, P., Chandra, K., Lee, M., Padon, O., Aiken, A. and Liang, P. (2019). SPoC: Search-based pseudocode to code. *Advances in Neural Information Processing Systems*.",
  "Li, Y., Xiong, K., Zhang, Y., Zhu, J., McAleer, S., Pan, W., Wang, J., Dai, Z. and Yang, Y. (2023). Mastering Xiangqi by tackling non-transitivity in two-player zero-sum games. *Transactions on Machine Learning Research*. arXiv:2308.04719.",
  "McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika*, 12(2), 153-157.",
  "Pomerleau, D. A. (1989). ALVINN: An autonomous land vehicle in a neural network. *Advances in Neural Information Processing Systems 1*, 305-313.",
  "Rosin, C. D. (2011). Multi-armed bandits with episode context. *Annals of Mathematics and Artificial Intelligence*, 61(3), 203-230.",
  "Russell, S. and Norvig, P. (2020). *Artificial Intelligence: A Modern Approach*, 4th edition. Hoboken: Pearson.",
  "Schulman, J., Wolski, F., Dhariwal, P., Radford, A. and Klimov, O. (2017). Proximal policy optimization algorithms. arXiv:1707.06347.",
  "Shannon, C. E. (1950). Programming a computer for playing chess. *Philosophical Magazine*, 41(314), 256-275.",
  "Silver, D. et al. (2016). Mastering the game of Go with deep neural networks and tree search. *Nature*, 529, 484-489.",
  "Silver, D. et al. (2017). Mastering the game of Go without human knowledge. *Nature*, 550, 354-359.",
  "Silver, D. et al. (2018). A general reinforcement learning algorithm that masters chess, shogi and Go through self-play. *Science*, 362, 1140-1144.",
  "Sutton, R. S. and Barto, A. G. (2018). *Reinforcement Learning: An Introduction*, 2nd edition. Cambridge, MA: MIT Press.",
  "Vinyals, O. et al. (2019). Grandmaster level in StarCraft II using multi-agent reinforcement learning. *Nature*, 575, 350-354.",
  "Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association*, 22(158), 209-212.",
  "Yilmaz, B., Hu, J. and Liu, J. (2025). Deep reinforcement learning Xiangqi player with Monte Carlo tree search. arXiv:2506.15880.",
  "Yue, Y., Chen, Z., Lu, R., Zhao, A., Wang, Z., Yue, Y., Song, S. and Huang, G. (2025). Does reinforcement learning really incentivize reasoning capacity in LLMs beyond the base model? *Advances in Neural Information Processing Systems*. arXiv:2504.13837."
];

// ═══════════════════════════════════════════════════════════════════════════
// CONTENT
// ═══════════════════════════════════════════════════════════════════════════
const body = [];
const add = (...xs) => xs.flat().forEach((x) => body.push(x));

// ── 1 Introduction ─────────────────────────────────────────────────────────
add(
  H1('1  Introduction'),
  H2('1.1  Purpose'),
  P('This manual explains how to install, start and use XiangqiMaster, the playable demonstration of my master\'s thesis on Xiangqi (象棋, Chinese chess). It is written for three readers: an examiner or supervisor who wants to play against the agents described in the thesis, a presenter who runs the demonstration in front of an audience, and a maintainer who has to start it on a new machine. Every screen is shown in both of the demonstration\'s editions, English and Chinese, at the same step of the same scripted session.'),
  P('The manual describes the software as it stood on 23 December 2026. The strength rating on each opponent comes from one league of sixteen agents, finished on 19 December 2026: the eleven agents of the thesis and the five search experiments, each pair played over 50 or 100 games and every rating fitted together, with the random player fixed at 1500.'),
  H2('1.2  Software overview'),
  P('XiangqiMaster is a web page served by a small Python program on the same computer. The page draws the board, the pieces and the panels; the Python server holds the rules of the game, runs the opponents and asks the Pikafish engine to judge every position. Nothing is installed in the browser and no account is needed: the server is started, the address is opened, and a game can begin.'),
  P('The opponents are the agents built and measured in the thesis. They range from a player that moves at random, through classical search at three depths, to three agents built on the same neural network design (one that imitates human masters, one that adds tree search and further training on top and one that copies a superhuman engine), the Pikafish engine itself and five search experiments that each remove one part of the search to show what it needs. Each is presented as a character with a portrait, a name and a short story, so that an audience that does not play chess can still follow who is playing.'),
  P('There are two editions. The English edition is served on port 8502 and the Chinese edition on port 8503. They share the same server code and the same opponents; the Chinese page is generated from the English one by a translation script, so that a change made to the English page reaches the Chinese one when the script is run again (Section 3.2).'),
  H2('1.3  Functional summary'),
  P(T('funcs') + ' lists what the demonstration does and where in Section 5 each function is described.'),
  ...table('funcs', 'The functions of the demonstration and where each is described', [2400, 4972, 1700],
    ['Function', 'What it does', 'Section'], [
      ['Landing page', 'Introduces the demonstration with a recorded game replaying behind the title', '5.1'],
      ['Choosing an opponent', 'Thirteen opponents, each with a portrait, a strength rating and a story', '5.2'],
      ['Your name and picture', 'Ten drawn pictures or one of your own, and a name, kept in the browser', '5.3'],
      ['Playing against the computer', 'You play one side; the opponent replies after your move has been judged', '5.4'],
      ['Move verdicts', 'Every move is marked from Brilliant to Blunder and explained in a sentence', '5.5'],
      ['Who is ahead', 'A bar beside the board and a curve of the lead after every move', '5.6'],
      ['Take back and resign', 'Undo your last move, or give the game up', '5.7'],
      ['Watching two computers', 'Any two opponents play each other at a chosen speed', '5.8'],
      ['Engine review', 'At the end of a game the engine reads it again and counts each side\'s verdicts', '5.9'],
      ['Comparing agents', 'Several opponents answer the same position, and the engine judges each answer', '5.10'],
      ['Help and keyboard', 'The rules, the marks and every key, in one dialog', '5.11'],
      ['Two editions', 'The same demonstration in English and in Chinese', '5.12'],
    ]),
  H2('1.4  Terms and abbreviations'),
  P(T('terms') + ' explains the terms this manual uses, most of which come from the thesis.'),
  ...table('terms', 'Terms and abbreviations', [2000, 2400, 4672], ['Term', 'Full form', 'Meaning in this manual'], [
    ['Xiangqi', '象棋', 'Chinese chess, the game the demonstration plays'],
    ['Ply', 'half-move', 'one move by one side; a full move is two plies'],
    ['Agent', 'game-playing agent', 'a program that chooses a move; each opponent is one agent'],
    ['IL', 'imitation learning', 'training a network to predict the move a human master played'],
    ['MCTS', 'Monte Carlo tree search', 'a search that tries moves ahead, guided by the network'],
    ['Minimax', 'minimax search', 'classical search that assumes both sides play their best'],
    ['Distillation', 'policy distillation', 'training a network to copy a stronger player, here Pikafish'],
    ['Pikafish', 'Pikafish engine', 'an open-source Xiangqi engine far stronger than any human; it judges every move'],
    ['Elo', 'Elo rating', 'a strength rating; a 200-point gap means the stronger player scores about 76%'],
    ['Soldier', 'unit of advantage', 'the lead is counted in soldiers: "+1.0" is about one soldier\'s worth'],
    ['Vary play', 'stochastic tie-breaking', 'a switch that lets the agents choose by chance among their likely moves'],
    ['SSE', 'Server-Sent Events', 'how the server streams a game to the page one move at a time'],
    ['localStorage', 'browser local storage', 'where the page keeps your name, picture and sound setting'],
  ]),
);

// ── 2 Operating environment ────────────────────────────────────────────────
add(
  H1('2  Operating Environment'),
  H2('2.1  Hardware environment'),
  H3('2.1.1  Server machine'),
  P(`The server and the browser run on the same computer. The demonstration has been run on one machine only, the laptop on which the thesis was done, so ${T('machine')} describes that machine rather than a measured minimum. A graphics card is not required: the default Python in Section 2.2 runs the networks on the processor, and only the Seer (the tree-search agent) is noticeably slower for it.`),
  ...table('machine', 'The machine the demonstration was run on', [2600, 6472], ['Component', 'Specification'], [
    ['Processor', 'Intel Core i7-13700HX, 24 logical processors'],
    ['Memory', '32 GB (31.7 GB usable)'],
    ['Graphics', 'NVIDIA GeForce RTX 4060 Laptop GPU, 8 GB; optional'],
    ['Disk', 'about 2 GB for the source, the network checkpoints and the engine'],
    ['Operating system', 'Windows 11 Home, version 10.0.26300, 64-bit'],
  ]),
  H3('2.1.2  Client'),
  P('Any current desktop browser on the same machine. The layout was checked in Chromium at a window of 1440 by 900 pixels and at 1366 by 700 pixels, the smallest size at which every panel fits without the page scrolling. A projector at 1366 by 768 or larger is therefore enough for a presentation. Phones and tablets have not been tested.'),
  H2('2.2  Software environment'),
  ...table('software', 'Software the demonstration uses', [2700, 2100, 4272], ['Component', 'Version', 'Role'], [
    ['Python', '3.14.0', 'runs the server; installed at C:\\Python314'],
    ['PyTorch', '2.14.0 (CPU build)', 'runs the neural network agents'],
    ['NumPy', '2.4.1', 'board encoding and the agents\' arithmetic'],
    ['Pikafish', 'release of 6 September 2026', 'the engine opponent and the judge of every move'],
    ['Network checkpoints', 'files ending .pt', `the trained agents; listed in ${T('files')}`],
    ['Browser', 'any current Chromium, Edge or Firefox', 'shows the page'],
    ['Python 3.12 environment (optional)', 'PyTorch 2.14.1 with CUDA 12.6', 'the same server, with the network on the graphics card'],
    ['Playwright (optional)', '1.55.0', 'only to retake this manual\'s screenshots'],
    ['Node.js and docx (optional)', '24.11.0 and 9.7.1', 'only to rebuild this manual'],
  ]),
  P('The server itself uses only the Python standard library (`http.server`); there is no web framework, no database and no build step for the page. Everything else it needs is what the thesis code already needs to play a game.'),
  H2('2.3  Network and third-party services'),
  P('By default the server listens on `127.0.0.1` only, so it can be reached from the same computer and from nowhere else. The English server can be opened to other devices on the same network by setting `HOST` to `0.0.0.0` before starting it; there is no sign-in, so anyone on that network could then use it. The Chinese server has no such setting. Pikafish runs as a local program started by the server. The one request that leaves the computer is for the page\'s typefaces, which come from Google Fonts; without a network the page still works, in the browser\'s own fonts. A picture you upload as your profile is cut to a small square in the browser and kept there; it is never sent to the server.'),
);

// ── 3 Deployment and startup ───────────────────────────────────────────────
add(
  H1('3  Deployment and Startup'),
  H2('3.1  Obtaining the source code'),
  P('The source code is in the project repository. The trained networks and the engine are large binary files and are deliberately not kept in the repository, so a fresh copy needs them added before the full cast appears.'),
  ...STEPS([
    'Copy the repository: `git clone https://github.com/AlmaNurulSalma-dev/xiangqimaster.git`.',
    'Copy the network checkpoints from the thesis archive into `results/checkpoints/` (' + T('files') + ').',
    'Put the Pikafish release into `engines/pikafish/extracted/`, so that the file `Pikafish-Windows-x86-64-universal.exe` sits in that folder.',
    'Install the Python packages the thesis uses: `C:\\Python314\\python.exe -m pip install -r requirements.txt`.',
  ]),
  P('Without the checkpoints and the engine the demonstration still starts, with the four opponents that need neither: the Nephew, the Courier, the Shopkeeper and the Retiree. Each missing file removes the opponents that depend on it, and nothing else.'),
  H2('3.2  Configuration'),
  P('There is no configuration file. The servers read the environment variable `PORT`, the English one also reads `HOST` (Section 2.3), and everything else is found by its place in the repository. ' + T('files') + ' lists all thirteen opponents and what each needs: the four classical players are part of the source code, the other nine each need a network checkpoint or the engine, and the five search experiments share one checkpoint.'),
  ...table('files', 'What each opponent needs, and where the server looks for it', [3300, 5772], ['Opponent', 'What it needs, relative to the repository'], [
    ['The Nephew (Random)', 'nothing: built into the source, `src/agents/random_agent.py`'],
    ['The Courier (Minimax d1)', 'nothing: built into the source, `src/agents/minimax_agent.py`'],
    ['The Shopkeeper (Minimax d2)', 'nothing: built into the source, `src/agents/minimax_agent.py`'],
    ['The Retiree (Minimax d3)', 'nothing: built into the source, `src/agents/minimax_agent.py`'],
    ['The Copyist (IL human)', '`results/checkpoints/il_agent2_phase1.pt`'],
    ['The Seer (MCTS v2)', '`results/checkpoints/mcts_agent3_v2.best.pt`'],
    ['The Understudy (Distill Pikafish)', '`results/checkpoints/distill_pikafish.pt`'],
    ['The Old Man (Pikafish MAX)', '`engines/pikafish/extracted/Pikafish-Windows-x86-64-universal.exe`'],
    ['The Scholar (IL + search)', '`results/checkpoints/il_dedup_phase1.pt`'],
    ['The Stubborn One (top move only)', '`results/checkpoints/il_dedup_phase1.pt`'],
    ['The Wanderer (no move list)', '`results/checkpoints/il_dedup_phase1.pt`'],
    ['The Dreamer (no judgement)', '`results/checkpoints/il_dedup_phase1.pt`'],
    ['The Gambler (random judgement)', '`results/checkpoints/il_dedup_phase1.pt`'],
    ['Every move verdict and the review', 'the Pikafish engine, at the same path as the Old Man'],
  ]),
  P('The Chinese page, `webapp_zh/index.html`, is generated from the English page. After any change to `webapp/index.html`, regenerate it with `C:\\Python314\\python.exe webapp_zh/build_zh.py`. The script applies each translation exactly and refuses to write the page if any English text it expects has changed, so a translation is never silently lost.'),
  H2('3.3  Server startup'),
  P('Open a terminal in the repository folder and start the edition you want. Both can run at the same time.'),
  ...STEPS([
    'English: `C:\\Python314\\python.exe webapp/server.py`.',
    'Chinese: `C:\\Python314\\python.exe webapp_zh/server.py`.',
    'Another port, if 8502 or 8503 is taken: in PowerShell, `$env:PORT = "8600"` before the command.',
    'To stop a server, press Ctrl+C in its window. Closing the window without it can leave the server running unseen (Section 7).',
  ]),
  P('The console reports the address and the number of opponents it found, for example `XiangqiMaster demo on http://127.0.0.1:8502  (agents: 13)`. No error and no stack trace follows.'),
  H2('3.4  Client startup'),
  P('Open `http://127.0.0.1:8502/` for the English edition or `http://127.0.0.1:8503/` for the Chinese one. Press F11 for a full-screen presentation.'),
  H2('3.5  Verifying the deployment'),
  ...BULLETS([
    'The console line above shows `agents: 13`. A smaller number means a checkpoint or the engine is missing (' + T('files') + ').',
    'The landing page shows a game replaying behind the title, and the opponent picker shows thirteen cards.',
    'A move played against any opponent receives a verdict within a second or two, which shows that the engine is running.',
    'The automated tests pass: `C:\\Python314\\python.exe -m pytest tests/test_webapp -q` reports 72 passed.',
  ]),
);

// ── 4 User roles ───────────────────────────────────────────────────────────
add(
  H1('4  User Roles and Permissions'),
  H2('4.1  Roles and permissions'),
  P(`The demonstration has no sign-in and no permission system: whoever can open the page can use all of it. The roles in ${T('roles')} describe how people use it, not what the software allows.`),
  ...table('roles', 'Roles', [1900, 2900, 4272], ['Role', 'Who', 'What they do'], [
    ['Player', 'an examiner, a visitor, anyone', 'plays against an opponent, watches games, compares agents'],
    ['Presenter', 'the author at the defence', 'drives the page from the keyboard in front of an audience (Appendix C)'],
    ['Maintainer', 'whoever installs it', 'adds checkpoints and the engine, regenerates the Chinese page, runs the tests'],
  ]),
  H2('4.2  Demonstration accounts'),
  P(`There are no accounts, so there are no demonstration credentials. What the page remembers between visits is kept in the browser that is used and is listed in ${T('storage')}; clearing the browser's site data resets it.`),
  ...table('storage', 'What the page keeps in the browser', [2000, 3400, 3672], ['Key', 'Holds', 'When it changes'], [
    ['`xqm.me`', 'your name and the picture you chose, or your own picture as a small image', 'when you save the profile dialog (Section 5.3)'],
    ['`xqm.muted`', 'whether sound is off', 'when you press M or the sound button'],
  ]),
);

// ── 5 Functional operation guide ───────────────────────────────────────────
add(H1('5  Functional Operation Guide'));

add(H2('5.1  The landing page'), figSide('landing', '01_landing', 'The landing page'));
add(
  ...fn('introduces the demonstration. A real recorded game replays behind the title, and a row of walking figures crosses the foot of the page.',
    ['Open the address from Section 3.4.', 'Press the button under the title ("Oh yeah? Game on" in English, the same button in Chinese).'],
    `the opponent picker opens over the main screen (Section 5.2). ${F('landing')} shows the page in both editions.`),
);

add(H2('5.2  Choosing an opponent'), figStacked('roster', '02_choose_opponent', 'The opponent picker'));
add(
  ...fn('chooses who you play. Each card shows a portrait, a name, a short story, five blocks with a word for strength and the Elo rating. The cards run from the weakest opponent to the strongest.',
    ['Scroll down to see all thirteen cards.', 'Click a card to choose that opponent.', 'To change the opponent later, click the opponent\'s tile in the matchup panel, or press Esc and choose again.'],
    `the picker closes and the matchup panel shows you against the chosen opponent. ${F('roster')} shows the picker in both editions, with the first eight cards in full. The controls on the right then show the chosen opponent's nickname, its story and how it was made.`),
  P(`${T('cast')} lists the cast in the order of the picker, weakest first. The strength blocks run from 1 (LEARNING) to 5 (MASTER) and are set from each agent's rating: below 1600 is 1, the 1600s are 2, the 1700s are 3, 1800 and above is 4, and only the engine is 5.`),
  ...table('cast', 'The thirteen opponents', [1800, 1050, 3322, 1500, 1400], ['Card', '中文', 'How it decides', 'Strength', 'Elo \u00b1 95% CI'],
    [...CAST].sort((a, b) => ratingOf(a[0]) - ratingOf(b[0])).map(([agent, en, zh, how, lvl]) => {
      if (bandOf(agent) !== lvl) throw new Error(`cast level ${lvl} for ${agent} disagrees with its rating's band ${bandOf(agent)}`);
      return [en, zh, how, LEVEL[lvl], eloCell(agent)];
    })),
  P('The ratings come from `results/league_with_bots/elo_random1500.csv`. The 55 pairs among the thesis\'s eleven agents were played over 100 games each and are reused from the thesis league; the 65 pairs that involve a search experiment were played over 50 games each, every game opening with six random moves so that no pairing replays one game. Each rating carries its 95% confidence interval, so two opponents whose intervals overlap should not be read as different in strength. The Nephew is fixed at 1500 by construction. The Seer\'s "~" and the Old Man\'s "+" mark the two opponents the demonstration plays differently from the league (Section 8); the five search experiments were rated at the 48 simulations the demonstration uses.'),
  P('One result in this table is not what the thesis\'s mechanism experiments would lead a reader to expect. The Dreamer, whose search ignores the network\'s judgement of who is winning, rates higher than the Scholar, whose search uses it, and their intervals do not overlap. The gap comes from draws rather than losses: head to head the Scholar is slightly ahead (5 wins, 43 draws and 2 losses in 50 games), but against weaker opponents it often fails to finish a won game. In 20 replayed games against the Nephew it drew 9, each by threefold repetition while far ahead on material, and played a mate in one on 11 of the 96 occasions it had one; the Dreamer played 17 of 25. Once the network judges a position as won, every move looks equally winning to the Scholar\'s search, so a checkmate earns no extra credit; with the judgement set to zero, a checkmate found in the search stands out, and the Dreamer takes it. The experiments did not show this because they scored single moves from human games rather than the results of whole games.'),
);

add(H2('5.3  Your name and picture'), figSide('profile', '04_profile', 'The profile dialog'));
add(
  ...fn('sets the name and picture shown on your side of the matchup. There are ten drawn pictures, with the cat as the default, and you may upload your own.',
    ['Click your own tile in the matchup panel, the one marked with a small gold pencil and the plate "Edit name & picture".',
     'Type a name of up to 20 characters, or leave the field empty to be called "You".',
     'Click one of the ten pictures, or press "Upload your own picture" and choose an image file.',
     'Press Save. Press Cancel or Esc to leave without changing anything.'],
    `your tile shows the new name and picture at once, and keeps them on the next visit. An uploaded image is cut to its centre square and reduced to 128 pixels in the browser. A file that is not a picture is refused with a message. ${F('profile')} shows the dialog.`),
);

add(H2('5.4  Playing against the computer'), figSide('setup', '03_play_setup', 'The controls before a game: your side, the opponent and the start button'));
add(figStacked('playing', '05_playing', 'A game in progress, after two moves each'));
add(
  ...fn('plays a game against the chosen opponent. You play Red and move first unless you choose Black.',
    ['Make sure the "You vs AI" tab at the top is selected.',
     'Under "Your side", keep Red or choose Black.',
     'Press the start button. It carries the name of the chosen opponent, for example PLAY COPYIST.',
     'Click one of your pieces. Its legal moves appear as dots.',
     'Click a dot to move there. Click another of your pieces to change your mind.'],
    `your move lands and is judged at once, in the Last move box on the right; the opponent then thinks and replies, and its move is judged below yours. ${F('setup')} shows the controls before the game starts and ${F('playing')} a game in progress.`),
);
add(
  P(`The screen in ${F('playing')} has four parts. On the left are the matchup and the move list, in which each move carries its mark. In the middle is the board, with the bar beside it showing who is ahead. On the right are the game buttons, the Last move box and the curve of the lead. The Last move box keeps both the last move and the one before it, so your own verdict stays on screen while the opponent replies.`),
);

add(
  H2('5.5  Reading the move verdicts'),
  P(`Pikafish judges every move against the best move it can find in the position, and the page marks it with one of six badges (${T('verdicts')}). The mark appears on the square the piece moved to, beside the move in the move list and in the Last move box, where a sentence says in words what the move did.`),
  ...table('verdicts', 'The six verdicts', [1700, 1000, 6372], ['Verdict', 'Mark', 'Meaning'], [
    ['BRILLIANT', '!!', 'gives material away and it works; confirmed only once the engine has seen the reply'],
    ['BEST', '!', 'the move the engine would play'],
    ['GOOD', 'tick', 'close to the best move'],
    ['INACCURACY', '?!', 'playable, but gives a little away'],
    ['MISTAKE', '?', 'gives a clear amount away'],
    ['BLUNDER', '??', 'throws the position away'],
  ]),
  P('Hover over or tap a mark on the board to read its sentence again. At the end of the game the engine reads the whole game again more deeply and may revise a verdict (Section 5.9).'),
  H2('5.6  Who is ahead'),
  P(`The bar beside the board is Pikafish's reading of the position: red fills from the bottom as Red takes over, blue from the top as Black does. The line above the board says the same thing in words, such as "The game is level" or "Red is decisive". The curve on the right shows the lead after every move. The lead is counted in soldiers, so "Red +1.0" means Red is about one soldier better. Click a point on the curve to go back to that moment of the game. All three are visible in ${F('playing')}.`),
);

add(H2('5.7  Taking a move back and resigning'), figSide('resigned', '06_resigned', 'The game-over card after resigning'));
add(
  ...fn('undoes your last move, or ends the game.',
    ['To take back, press "Take back" (or U). Your last move and the opponent\'s reply are both undone.',
     'To resign, press "Resign". The page asks you to press it again; press it a second time to give the game up.',
     'To leave a game in progress, press "menu" or Esc and confirm in the dialog that asks whether to leave this game.'],
    `after a resignation the game-over card names the winner and offers a rematch or a review of the game (${F('resigned')}). Take back restores the position before your move, with your side to play again.`),
);

add(H2('5.8  Watching two computers play'), figSide('watch', '07_watch_setup', 'The AI vs AI controls: play, pause, speed and Vary play'));
add(
  ...fn('plays any two opponents against each other, so the audience can watch a game without anyone having to play.',
    ['Select the "AI vs AI" tab at the top.',
     'Click the Red tile in the matchup panel and choose a player, then the same for Black.',
     'Set the speed with the slider; its word runs from Slow through Steady, Brisk and Fast to Skip ahead.',
     'Tick "Vary play" if each run should be a different game.',
     'Press PLAY GAME. Pause, resume or restart it with the buttons under it (or Space and R).'],
    `the moves stream in one at a time, each marked as in Section 5.5. At the end the game-over card appears. ${F('watch')} shows these controls.`),
  P('Without Vary play, every agent except the engine always takes its first-choice move, so the same pairing replays the same game (Pikafish can choose differently from one run to the next, so games with the Old Man vary): correct, and the reason the league can be reproduced, but to an audience it can look like a recording. With Vary play the network players choose among their likely moves in proportion to how much they favour each, and minimax breaks exact ties by chance. The network players can play a little weaker this way, so leave it off for a strength claim.'),
);

add(H2('5.9  The engine review'), figSide('gameover', '08_watch_game_over', 'The game-over card at the end of a watched game'));
add(figStacked('review', '09_review', 'Stepping back through a reviewed game'));
add(
  ...fn('reads a finished game again with Pikafish at depth 10 and counts each side\'s verdicts.',
    ['Finish a game, by playing it out, by resigning or by watching one to the end.',
     'Wait a few seconds while the review runs.',
     'Press "Review the game" to close the card and look at the board.',
     'Step through the game with the arrow keys or by clicking a move in the list.'],
    `the game-over card names the winner (${F('gameover')}), and the engine review table appears in the right-hand column under the Last move box, giving for each side how many moves fell into each of the six verdicts. Stepping through the game moves the board, the mark, the bar and a cursor on the curve together (${F('review')}, where the review table is visible on the right; the two editions show different games because the engine does not always repeat its moves). The review needs Pikafish; without it the page says so and keeps the first verdicts.`),
);

add(H2('5.10  Comparing agents on one position'), figStacked('cmppick', '10_compare_pick', 'Choosing which agents to ask'));
add(figStacked('cmpres', '11_compare_result', 'Four agents answer the same position'));
add(
  ...fn('asks several opponents what they would play in the position on the board, and lets the engine judge each answer. This is the screen that shows the thesis\'s argument most directly.',
    ['On any position, press "Compare this position" under the move list (or C).',
     'Tick the agents to ask, or press one of the two sets: "Learning methods" ticks the Shopkeeper, the Copyist, the Seer and the Understudy, one for each way of learning, and "Search experiments" ticks the five search experiments.',
     'Press "Compare this position" in the panel.'],
    `each chosen agent's move appears with the engine's score after it, and the best of them is marked BEST (${F('cmpres')}). For an agent with a network, the panel also shows what the network wanted before any search and how sure it was; for the Seer it lists the network's top three moves and says whether the search chose one of them. ${F('cmppick')} shows the selection. Esc or the cross closes the panel.`),
);

add(H2('5.11  Help and the keyboard'), figSide('help', '12_help', 'The help dialog'));
add(
  ...fn('explains the rules of every piece, the meaning of the bar, the marks, the strength ratings, the search experiments and Vary play.',
    ['Press "? help" at the top right, or the ? key.', 'Press Esc or the cross to close it.'],
    `the dialog opens over the game, which waits underneath (${F('help')}). Every key is listed in Appendix C.`),
);

add(
  H2('5.12  English and Chinese'),
  P('The two editions are the same program in two languages: every label, button, story, verdict sentence and error message is translated, and the move notation, the board and the pieces are shared. Each edition remembers its own profile and sound setting, because the browser keeps them per address. To present in Chinese, start the Chinese server (Section 3.3) and open port 8503; nothing else changes. Every figure in this manual shows the same screen in both editions so that a reader of either can follow it.'),
);

// ── 6 Typical end-to-end workflow ──────────────────────────────────────────
add(
  H1('6  Typical End-to-End Workflow'),
  P('A ten-minute demonstration at the defence, in the order that tells the thesis\'s story.'),
  ...STEPS([
    'Before the session, start the server, open the page, press F11 and check that the console shows `agents: 13`.',
    'On the landing page, press the start button. In the picker, choose the Copyist, the network that learned from human games.',
    'Play a few moves. Point at the Last move box: each move, yours and the opponent\'s, is judged by Pikafish as it is made.',
    'Press C to compare the position. Press "Learning methods" and compare: the main agents answer the same position, and the engine judges each.',
    'Resign (press Resign twice), press "Review the game" and show the engine review table on the right.',
    'Switch to AI vs AI (press 1). Choose the Seer against the Copyist, set the speed to Fast and press PLAY GAME: imitation alone against imitation with search and further training.',
    'Compare a position again with "Search experiments": one frozen network with each part of the search taken away in turn, which isolates what the search needs.',
    'If the audience prefers Chinese, the same steps work on port 8503.',
  ]),
);

// ── 7 Troubleshooting ──────────────────────────────────────────────────────
add(
  H1('7  Common Faults and Troubleshooting'),
  P(`${T('faults')} lists the faults met while building and presenting the demonstration, with the cause of each and what fixed it.`),
  ...table('faults', 'Faults, causes and remedies', [2700, 2900, 3472], ['Symptom', 'Probable cause', 'Remedy'], [
    ['A change does not appear, or the page behaves as it did before', 'an older server is still running on the port, or the browser kept the old page', 'press Ctrl+C in the old server\'s window and start it again; reload with Ctrl+F5'],
    ['The server stops at once with "address already in use"', 'another program holds port 8502 or 8503', 'stop that program, or set another port (Section 3.3)'],
    ['Fewer than thirteen opponents', 'a checkpoint or the engine is missing', `add the file named in ${T('files')}`],
    ['No verdicts, and the review says the engine is unavailable', 'Pikafish is missing or cannot start', `check the engine path in ${T('files')}; run the .exe once to see that Windows allows it`],
    ['The Chinese server stops at once when its output is redirected', 'Windows cannot write Chinese to the redirected output', 'set `PYTHONIOENCODING=utf-8` before starting it'],
    ['The Chinese page lacks a recent change', 'it was not regenerated', 'run `webapp_zh/build_zh.py` (Section 3.2); if it refuses, update the entry it names'],
    ['The Seer is slow to reply', 'its network runs on the processor', `start the server with the CUDA environment of ${T('software')}`],
    ['A second game waits for the first', 'the server plays one game at a time, because one engine judges them all', 'finish or leave the other game'],
    ['"That picture could not be kept in this browser"', 'the browser\'s storage for the page is full', 'choose a smaller picture, or clear the page\'s site data'],
    ['The page looks plain, in ordinary fonts', 'no internet connection, so Google Fonts did not load', 'connect once, or present as it is; nothing else is affected'],
    ['A portrait is missing from the picker', 'its picture file is missing', 'the card falls back to a symbol; restore the PNG in `webapp/assets/portraits/`'],
  ]),
);

// ── 8 Notes and limitations ────────────────────────────────────────────────
add(
  H1('8  Notes and Limitations'),
  ...BULLETS([
    `**The ratings are this league's, not the paper's.** The ratings in ${T('cast')} come from one fit of sixteen agents. The thesis paper reports the eleven-agent league, fitted separately; the two tables differ by up to 15 points for the same agent and should not be quoted against each other.`,
    '**The demonstration plays some agents differently from the league.** The Seer runs 48 simulations a move rather than the league\'s 100, which makes it much faster at almost no cost in strength; its card says "~" before its rating for that reason. The Old Man searches 12 plies deep against the league\'s 8, so its rating is a lower bound and shown with "+". A game stops after 140 plies.',
    `**One machine.** Everything in this manual was done on the laptop in ${T('machine')}. Other machines and other browsers should work and have not been tried.`,
    '**Local by default.** The page opens on this computer only. The English server can be opened to the local network with `HOST` (Section 2.3), but using the page from a phone or a second computer has not been tried.',
    '**Nothing is saved on the server.** A game lives in the server\'s memory and is lost when the server stops. Only your name, picture and sound setting persist, in the browser.',
    '**Vary play makes the network players a little weaker,** because they no longer always take their first choice. Leave it off for any claim about strength.',
    '**Keys 1 and 2 run the opposite way to the tabs:** 1 switches to AI vs AI and 2 to You vs AI, while the tabs show You vs AI first.',
  ]),
);

// ── 9 Appendices ───────────────────────────────────────────────────────────
add(
  H1('9  Appendices'),
  H2('Appendix A  Example configuration'),
  P('The demonstration needs no configuration file. For starting it from an editor or from the Claude desktop app, the repository\'s `.claude/launch.json` holds one entry per edition:'),
  ...[
    '{ "name": "webapp",',
    '  "runtimeExecutable": "C:\\\\Python314\\\\python.exe",',
    '  "runtimeArgs": ["webapp/server.py"], "port": 8502 },',
    '{ "name": "webapp-zh",',
    '  "runtimeExecutable": "C:\\\\Python314\\\\python.exe",',
    '  "runtimeArgs": ["webapp_zh/server.py"], "port": 8503 }',
  ].map((l) => new Paragraph({ children: [new TextRun({ text: l, font: { ascii: 'Consolas', hAnsi: 'Consolas' }, size: 19 })], indent: { left: 420, firstLine: 0 }, spacing: { line: 240 }, alignment: AlignmentType.LEFT })),
  H2('Appendix B  Data storage'),
  P('There is no database and nothing to initialise. The server keeps each game in memory while it is played; the browser keeps the two keys of ' + T('storage') + '. The league results behind the ratings are files in `results/`, produced by the thesis\'s evaluation scripts and read by no part of the demonstration while it runs.'),
  H2('Appendix C  Keyboard shortcuts'),
  P(`${T('keys')} lists the keys. They work on the main screen when no dialog or picker is open; Esc works everywhere.`),
  ...table('keys', 'Keyboard shortcuts', [1500, 2700, 4872], ['Key', 'Mode', 'Action'], [
    ['M', 'both', 'sound on or off'],
    ['?', 'both', 'open the help'],
    ['Esc', 'both', 'close the open dialog or picker; with none open, close the game-over card or offer to leave the game'],
    ['Left and Right arrows', 'both', 'step back or forward through the game'],
    ['C', 'both', 'compare the position on the board'],
    ['U', 'You vs AI', 'take back your last move'],
    ['Space', 'AI vs AI', 'play or pause'],
    ['R', 'AI vs AI', 'restart the game'],
    ['1', 'from You vs AI', 'switch to AI vs AI, after confirming'],
    ['2', 'from AI vs AI', 'switch to You vs AI'],
    ['Enter', 'profile dialog', 'save the name'],
  ]),
  H2('Appendix D  References'),
  P('The literature behind the agents and the measurements the demonstration shows: the search and learning methods its opponents use, the engine-style evaluation that judges every move, and the statistics behind its ratings. The list is drawn from the thesis\'s literature review, whose ten entries were verified against publisher and arXiv records, and from the reference list of the project document.'),
  ...REFS.map((r, i) => new Paragraph({ children: runs(`[${i + 1}] ${r}`, { size: SMALL }),
    indent: { left: 567, hanging: 567, firstLine: 0 }, alignment: AlignmentType.LEFT, spacing: { line: 276, after: 60 } })),
);

// ═══════════════════════════════════════════════════════════════════════════
// DOCUMENT
// ═══════════════════════════════════════════════════════════════════════════
const coverLine = (label, value) => new Paragraph({
  children: [new TextRun({ text: label + ': ', bold: true }), new TextRun(value)],
  alignment: AlignmentType.CENTER, spacing: { before: 80 }, indent: { firstLine: 0 },
});
const cover = [
  new Paragraph({ children: [], spacing: { before: 2400 } }),
  new Paragraph({ style: 'Title', children: [new TextRun('XiangqiMaster')] }),
  new Paragraph({ style: 'Subtitle', children: [new TextRun('Software User Manual')] }),
  new Paragraph({ children: [new TextRun({ text: 'Search, Imitation and Engine Distillation in Xiangqi (象棋): A Bilingual Interactive Platform for the Comparative Evaluation of Game-Playing Agents', italics: true })], alignment: AlignmentType.CENTER, indent: { firstLine: 0 }, spacing: { before: 120, after: 1200 } }),
  coverLine('Prepared by', 'L25020007 | Alma Nurul Salma'),
  coverLine('Supervisor', 'Prof 吴海勇'),
  coverLine('Institution', '南京晓庄学院'),
  coverLine('Date', '23 December 2026'),
  coverLine('Version', '1.1, describing the software as of 23 December 2026'),
  new Paragraph({ children: [new TextRun({ text: 'Ratings in this edition are from the league of sixteen agents completed on 19 December 2026.', italics: true, size: SMALL })], indent: { firstLine: 0 }, spacing: { before: 1600 } }),
];
const contents = [
  new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun('Contents')], spacing: { before: 0 } }),
  new TableOfContents('Contents', { hyperlink: true, headingStyleRange: '1-2' }),
];

const heading = (size, before, after) => ({
  run: { font: FONT, size, bold: true, color: '000000' },
  paragraph: { spacing: { before, after, line: 276 }, indent: { firstLine: 0 }, keepNext: true, keepLines: true, alignment: AlignmentType.LEFT },
});

const doc = new Document({
  creator: 'Alma Nurul Salma',
  title: 'XiangqiMaster Software User Manual',
  description: 'User manual for the XiangqiMaster demonstration, English and Chinese editions',
  styles: {
    default: {
      document: { run: { font: FONT, size: BODY, color: '000000' }, paragraph: { spacing: { after: 0, line: 360 }, indent: { firstLine: 420 }, alignment: AlignmentType.JUSTIFIED } },
      heading1: heading(32, 280, 120),
      heading2: heading(28, 220, 100),
      heading3: heading(24, 180, 80),
      title: { run: { font: FONT, size: 52, bold: true, color: '000000' }, paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 0, after: 200 }, indent: { firstLine: 0 } } },
    },
    paragraphStyles: [
      { id: 'Subtitle', name: 'Subtitle', basedOn: 'Normal', run: { font: FONT, size: 32, color: '000000' }, paragraph: { alignment: AlignmentType.CENTER, spacing: { after: 200 }, indent: { firstLine: 0 } } },
    ],
  },
  numbering: { config: [{ reference: 'bullets', levels: [{ level: 0, format: LevelFormat.BULLET, text: '\u2022', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 840, hanging: 420 } } } }] }] },
  sections: [
    { properties: { page: { size: { width: PAGE_W, height: PAGE_H }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN, header: 720, footer: 720 } } },
      children: [...cover, new Paragraph({ children: [], pageBreakBefore: true }), ...contents] },
    { properties: { page: { size: { width: PAGE_W, height: PAGE_H }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN, header: 720, footer: 720 }, pageNumbers: { start: 1 } } },
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, indent: { firstLine: 0 }, children: [new TextRun({ children: [PageNumber.CURRENT], size: SMALL })] })] }) },
      children: body },
  ],
});

// No em or en dash may reach the document, from any string above.
const DASH = /[\u2013\u2014]/;
for (const [agent, en, zh, how] of CAST) if (DASH.test(how + en + zh)) throw new Error('dash in cast: ' + agent);

if (tableNo !== TABLE_ORDER.length) throw new Error('a table in TABLE_ORDER was never built');
Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(OUT, buf);
  console.log(`wrote ${path.relative(ROOT, OUT)}: ${figNo} figures, ${tableNo} tables`);
});
