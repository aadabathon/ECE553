// build.js -- ECE553 Part 2 report (shebani.docx), 2 pages, US Letter
const fs = require('fs');
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell,
  WidthType, ShadingType, AlignmentType, BorderStyle, LevelFormat, VerticalAlign,
} = require('docx');

const FONT = 'Calibri';
const BODY = 21;   // half-points: 10.5 pt
const p = (runs, opts = {}) => new Paragraph({ spacing: { after: 80, line: 252 }, ...opts,
  children: (Array.isArray(runs) ? runs : [runs]).map(r => typeof r === 'string' ? new TextRun(r) : r) });
const b = t => new TextRun({ text: t, bold: true });
const i = t => new TextRun({ text: t, italics: true });
const c = t => new TextRun({ text: t, font: 'Consolas', size: 19 });
const h = (t, brk = false) => new Paragraph({ heading: 'Heading1', pageBreakBefore: brk, children: [new TextRun(t)] });
const bullet = runs => new Paragraph({ numbering: { reference: 'dots', level: 0 }, spacing: { after: 40, line: 252 },
  children: (Array.isArray(runs) ? runs : [runs]).map(r => typeof r === 'string' ? new TextRun(r) : r) });

// ---- results table -----------------------------------------------------------
const cols = [
  // [header, scan set, ATPG, TC, A, N, #scan, M]
  ['Full scan', 'all 215', 'basic scan', '99.80', '14233.83', '479', '215', '100.0'],
  ['Partial 1', 'FVS top 112', 'basic scan', '4.23', '13887.16', '2', '112', '1040.5*'],
  ['Partial 2', 'FVS top 161', 'basic scan', '87.03', '14051.57', '469', '161', '90.2'],
  ['Partial 3', 'FVS top 112', 'CC=4', '77.39', '13887.16', '227', '112', '167.7'],
  ['Partial 4', 'FO top 33', 'CC=4', '51.10', '13622.10', '176', '33', '145.6'],
  ['Partial 5', 'FO top 8', 'CC=8', '66.85', '13542.37', '152', '8', '221.9'],
  ['Partial 6', 'FO top 2', 'CC=10', '68.24', '13526.92', '144', '2', '239.3'],
  ['Partial 7', 'reg0_reg_0', 'CC=10', '78.07', '13524.37', '179', '1', '220.3'],
  ['Partial 8', 'state_reg', 'CC=10', '63.76', '13524.49', '115', '1', '280.1'],
  ['Partial 9\n(best)', 'state_reg', 'CC=10\nabort 1000', '73.26', '13524.49', '125', '1', '296.1'],
];
const LABELW = 1080, COLW = 900;                  // 1080 + 10*900 = 10080 = 7.0"
const BEST = cols.length - 1;
const border = { style: BorderStyle.SINGLE, size: 4, color: 'A6A6A6' };
const borders = { top: border, bottom: border, left: border, right: border };
function cell(text, w, { bold = false, fill, size = 17, italics = false } = {}) {
  return new TableCell({
    width: { size: w, type: WidthType.DXA }, borders, verticalAlign: VerticalAlign.CENTER,
    margins: { top: 30, bottom: 30, left: 50, right: 50 },
    shading: fill ? { type: ShadingType.CLEAR, color: 'auto', fill } : undefined,
    children: text.split('\n').map(line => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 },
      children: [new TextRun({ text: line, bold, size, italics })] })),
  });
}
const rowDefs = [
  ['', 0, true], ['Scan set', 1, false], ['ATPG', 2, false], ['TC (%)', 3, false], ['A', 4, false],
  ['N', 5, false], ['#Scan FFs', 6, false], ['M', 7, true],
];
const table = new Table({
  width: { size: LABELW + COLW * cols.length, type: WidthType.DXA },
  columnWidths: [LABELW, ...cols.map(() => COLW)],
  rows: rowDefs.map(([label, idx, bold], r) => new TableRow({ cantSplit: true, children: [
    cell(label, LABELW, { bold: true, fill: 'F2F2F2' }),
    ...cols.map((col, j) => cell(col[idx], COLW, {
      bold: bold || j === BEST,
      size: (idx === 1 || idx === 2) ? 15 : 17,
      fill: j === BEST ? 'FFFF00' : (r === 0 ? 'F2F2F2' : undefined),
    })),
  ] })),
});

// ---- document -----------------------------------------------------------------
const img = fs.readFileSync('m_vs_k.png');
const children = [
  new Paragraph({ spacing: { after: 20 }, children: [new TextRun({ text: 'ECE 553 Project Part 2: Partial Scan Design for b14', bold: true, size: 30 })] }),
  new Paragraph({ spacing: { after: 100 }, border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: 'A6A6A6', space: 4 } },
    children: [new TextRun({ text: 'Adam Shebani  ·  individual submission  ·  Fall 2026', color: '444444' })] }),
  p([b('Result. '), 'One scan chain with a single scan flip-flop (', c('state_reg'), '); the other 214 flops stay plain DFFARX1 cells. Fast-sequential ATPG with up to 10 capture cycles gives ',
     b('TC = 73.26%, A = 13524.49, N = 125, so M = 296.1'), ', about 3x full scan (M = 100).']),

  h('1. How the scan flip-flops were selected'),
  p(['Area barely moves in this metric: a scan flop (SDFFARX1, 9.15) is only 2.03 units larger than a plain one (DFFARX1, 7.12), so unscanning ',
     i('all'), ' 215 flops saves 5% of A. M is therefore about TC x 480 / N, and the goal is flops that keep TC above 40% while ATPG needs very few patterns.']),
  p([b('S-graph extraction. '), 'In Design Vision (', c('sgraph_extract.tcl'), '), after the same ', c('compile -scan'),
     ' as the partial-scan flow, I ran ', c('all_fanin -to <ff>/D -startpoints_only -only_cells'),
     ' for every flop and kept the sequential cells. That gives the S-graph directly: 215 flops, 16,751 flop-to-flop edges, 213 self-loops (hold muxes), and 160 flops in two strongly connected components (SCCs; largest has 128).']),
  p([b('Two rankings '), '(', c('rank_ffs.py'), '). ', b('(a) Cycle breaking (FVS): '),
     'the classic greedy feedback-vertex-set heuristic (Cheng & Agrawal; Lee & Reddy). It trims flops that cannot lie on a cycle, finds SCCs, scans the flop with the largest in-degree x out-degree inside its SCC, and repeats; then it drops redundant picks. Self-loops are ignored. It needs 112 flops, almost all register-file bits (reg0 to reg3). ',
     b('(b) Fan-out first (FO): '), 'rank flops by how many other flops they feed. ', c('state_reg'),
     ' feeds 214 flops, each IR bit about 199, register-file bits 72 to 87, and the output registers (addr, datao, rd, wr) none. This is a structural stand-in for SCOAP controllability: an unscanned control flop with a huge fan-out is an X that blocks most of the datapath.']),
  p([b('Why fan-out won. '), 'With the 112 FVS flops scanned, basic-scan ATPG reached only 4.2% TC. ', c('state'),
     ' and the IR were unscanned, so every datapath mux select was X. Controlling the control path mattered more than breaking datapath loops. At K = 1 I compared nine single flops (state, B, d, an IR bit, rd, wr, an addr bit, a datao bit, a reg0 bit) at 10 capture cycles: ',
     c('state_reg'), ' gave M = 280; every other choice gave 177 to 220.']),

  h('2. How design exploration was conducted'),
  p([c('explore_k.sh'), ' builds one design point per (ranking, K). It writes the top-K flops of the ranking to ', c('scan_ffs.txt'),
     ' and runs ', c('synthesis_pscan.tcl'), ': ', c('compile -scan'), ', then ', c('set_scan_element false'), ' on every other flop, so ', c('insert_dft'),
     ' converts them back to DFFARX1 and stitches one chain test_si to test_so. It then runs ', c('tmax_pscan.tcl'),
     ' once per capture-cycle setting (CC = 0 to 10, abort limit 100 so each run takes about 20 s) and appends TC, A, N and M to ', c('results.csv'),
     '. I explored 57 points (45 with TC of at least 40%): both rankings, K from 1 to 215, and the nine single-flop choices.']),
  p([b('Fast-sequential ATPG is what makes small K work. '), 'Basic-scan ATPG treats unscanned flops as X. With ', c('set_atpg -capture_cycles d'),
     ', each scan load is followed by up to d functional clocks, so plain flops pick up known values and the output registers expose captured values at the pins. TetraMax DRC reported a control depth of 3, so d must be at least 4; deeper d (TetraMax allows at most 10) let each pattern do more work and cut N. More scan flops always raised TC but raised N faster, so M fell steadily as K grew (figure).']),
  p([b('ATPG tuning on the best netlist '), '(K = 1): abort limit 10 to 3000, CC 7 to 10, fill adjacent/random/0, and compression mode. ',
     c('-optimize_patterns'), ' only runs basic-scan ATPG (TC 0.1%), so ', c('-auto_compression'),
     ' is used. Abort 1000 with CC = 10 was best: 10 more patterns raised TC from 63.8% to 73.3%. Runs varied by about ±5% depending on session order, so the submitted files come from a clean run of the submitted scripts. Re-reading ',
     c('b14_pattern_pscan.v'), ' and fault-simulating it (', c('verify_pscan.tcl'), ') gave 0 failing patterns.']),

  h('3. Explored design points', true),
  table,
  p([i('Selected points from results.csv (all 57 are in the file). FVS = cycle-breaking ranking, FO = fan-out ranking, CC = fast-sequential capture cycles; all sweep points used abort limit 100. M = TC / (A/14233 x N/480). * Partial 1 is invalid (TC < 40%). Yellow = submitted design (items 1-3).')],
    { spacing: { before: 60, after: 100, line: 240 } }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 40 },
    children: [new ImageRun({ type: 'png', data: img, transformation: { width: 672, height: 248 } })] }),
  p([i('M versus K for points with TC of at least 40%. Fewer scan flops plus deeper fast-sequential ATPG gives the fewest patterns.')],
    { alignment: AlignmentType.CENTER, spacing: { after: 100 } }),

  h('4. Takeaways'),
  bullet(['N dominates M; area changes by 5% at most. The best designs find many faults per pattern rather than many faults in total.']),
  bullet(['For coverage, controllability of the control path (state, IR) matters far more than breaking datapath loops. With fast-sequential ATPG, scanning one well-chosen control flop is enough for 73% TC.']),
  bullet(['Truncating ATPG early would raise M further (the run reaches 40.6% TC after 16 patterns, M of about 1280). The submitted patterns come from a complete ATPG run instead.']),
];

const doc = new Document({
  styles: {
    default: { document: { run: { font: FONT, size: BODY } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { font: FONT, size: 24, bold: true, color: '1F3864' },
        paragraph: { spacing: { before: 140, after: 60 }, keepNext: true, outlineLevel: 0 } },
    ],
  },
  numbering: { config: [{ reference: 'dots', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•',
    alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 240 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 },
      margin: { top: 1080, bottom: 1080, left: 1080, right: 1080 } } },
    children,
  }],
});
Packer.toBuffer(doc).then(buf => { fs.writeFileSync('shebani.docx', buf); console.log('wrote shebani.docx'); });
