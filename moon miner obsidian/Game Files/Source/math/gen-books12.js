// Generates every bet mode's Stake Engine math files straight into max-chain/stake/math:
// books_<mode>.jsonl, lookUpTable_<mode>_0.csv, index.json and report.json. Same method as math-gen.html
// (natural books + searched max-win books, one solved weight for books that pay less than they cost),
// but in Node so it runs at full speed in the background.
//   node gen-books.js [target RTP, default 0.905] [mode ...]   (no modes = all; index.json always lists all)
const fs = require('fs'), path = require('path');
require(path.join(__dirname, 'mm12-math.js'));
const M = globalThis.MoonMiner12;
const OUT = path.join(__dirname, '..', 'math-build');
const TARGET = Number(process.argv[2] || 0.961);
const ONLY = process.argv.slice(3);
// [mode, books, seed, max-win search tries, max-win search seed]
// Every mode must contain max-win books, so the base search runs long (a max win is ~1 in 400,000 rounds).
const PLAN = [
  ['base', 100000, 201, 3000000, 400],
  ['core_chance', 100000, 206, 1500000, 405],
  ['crater', 20000, 203, 200000, 402],
  ['core', 20000, 204, 200000, 403],
  ['overdrive', 20000, 207, 300000, 406],
  ['wheel', 20000, 205, 200000, 404],
  ['allornothing', 20000, 208, 20000, 407],
];
fs.mkdirSync(OUT, { recursive: true });

function capSearch(mode, tries, seed) {
  const rng = M.seeded(seed);
  let capped = 0;
  const books = [];
  for (let i = 0; i < tries; i++) {
    const b = M.playBook(rng, mode);
    if (b.payoutMultiplier >= M.MAX_WIN) { capped++; if (books.length < 4) books.push(b); }
  }
  return { capped, tries, p: capped / tries, books };
}

function solveWeights(pay, isCap, capProb, cost, target) {
  const W = 1e9, n = pay.length;
  const nNat = isCap.filter(x => !x).length, nCap = n - nNat;
  const capW = new Array(n).fill(0);
  const capTotal = nCap ? Math.max(nCap, Math.round(capProb * W * nNat / (1 - capProb))) : 0;
  let SH = 0, nH = 0, SL = 0, nL = 0, capSum = 0;
  const line = cost * 100;
  for (let i = 0; i < n; i++) {
    if (isCap[i]) { capW[i] = Math.max(1, Math.round(capTotal / nCap)); capSum += capW[i] * pay[i]; continue; }
    if (pay[i] < line) { SL += pay[i]; nL++; } else { SH += pay[i]; nH++; }
  }
  const capWeight = capW.reduce((a, b) => a + b, 0);
  const x = (W * SH + capSum - target * line * (W * nH + capWeight)) / (target * line * nL - SL);
  if (!(x > 0)) throw new Error('cannot reach target RTP with this sample: x=' + x);
  const weights = pay.map((p, i) => isCap[i] ? capW[i] : (p < line ? Math.round(x) : W));
  let num = 0, den = 0, hits = 0, maxPay = 0;
  weights.forEach((w, i) => { num += w * pay[i]; den += w; if (pay[i] > 0) hits += w; maxPay = Math.max(maxPay, pay[i]); });
  return { weights, rtp: num / den / line, hitRate: hits / den, maxPay };
}

function genMode(mode, N, seed, capList, capProb) {
  const rng = M.seeded(seed);
  const cost = M.MODES[mode].cost;
  const fd = fs.openSync(path.join(OUT, `books_${mode}.jsonl`), 'w');
  const pay = [], isCap = [];
  let rawRtp = 0, chunk = '';
  const write = b => {
    pay.push(b.payoutMultiplier);
    chunk += JSON.stringify({ id: pay.length, events: b.events, payoutMultiplier: b.payoutMultiplier }) + '\n';
    if (chunk.length > 4e6) { fs.writeSync(fd, chunk); chunk = ''; }
  };
  for (let i = 0; i < N; i++) {
    const b = M.playBook(rng, mode);
    write(b);
    // max wins that turn up in the sample share the measured max-win weight
    isCap.push(b.payoutMultiplier >= M.MAX_WIN);
    rawRtp += b.payoutMultiplier;
  }
  for (const b of capList) { write(b); isCap.push(true); }
  fs.writeSync(fd, chunk);
  fs.closeSync(fd);
  const sol = solveWeights(pay, isCap, capProb, cost, TARGET);
  fs.writeFileSync(path.join(OUT, `lookUpTable_${mode}_0.csv`), sol.weights.map((w, i) => `${i + 1},${w},${pay[i]}`).join('\n') + '\n');
  return { mode, cost, books: pay.length, capBooks: capList.length, capProb, rawRtp: rawRtp / N / (cost * 100), rtp: sol.rtp, hitRate: sol.hitRate, maxPay: sol.maxPay };
}

const t0 = Date.now();
const reportFile = path.join(OUT, ONLY.length ? 'report_' + ONLY.join('_') + '.json' : 'report.json');
const old = ONLY.length && fs.existsSync(reportFile) ? JSON.parse(fs.readFileSync(reportFile, 'utf8')).reports : [];
const reports = [], cap = {};
for (const [mode, N, seed, tries, capSeed] of PLAN) {
  if (ONLY.length && !ONLY.includes(mode)) { const o = old.find(r => r.mode === mode); if (o) reports.push(o); continue; }
  // pre-searched max-win books (tools/capsearch.js) are used when present: math-build/cap_<mode>_<seed>.json
  const pre = fs.readdirSync(OUT).filter(f => f.startsWith('cap_' + mode + '_') && /_\d+\.json$/.test(f)).map(f => JSON.parse(fs.readFileSync(path.join(OUT, f), 'utf8')));
  const c = cap[mode] = pre.length ? (() => { const t = pre.reduce((s, x) => s + x.tries, 0), n = pre.reduce((s, x) => s + x.capped, 0); return { capped: n, tries: t, p: n / t, books: pre.flatMap(x => x.books).slice(0, 8) }; })() : capSearch(mode, tries, capSeed);
  if (!c.books.length) console.warn(`WARNING ${mode}: no max-win books found in ${tries} tries`);
  const r = genMode(mode, N, seed, c.books, c.books.length ? c.p : 0);
  reports.push(r);
  console.log(`${mode.padEnd(11)} raw ${(r.rawRtp * 100).toFixed(2)}% -> ${(r.rtp * 100).toFixed(3)}%  hit ${(r.hitRate * 100).toFixed(1)}%  max ${r.maxPay / 100}x  capped ${c.capped}/${c.tries}  (${Math.round((Date.now() - t0) / 1000)}s)`);
}
const index = { modes: PLAN.map(([mode]) => ({ name: mode, cost: M.MODES[mode].cost, events: `books_${mode}.jsonl.zst`, weights: `lookUpTable_${mode}_0.csv` })) };
fs.writeFileSync(path.join(OUT, 'index.json'), JSON.stringify(index, null, 2));
fs.writeFileSync(reportFile, JSON.stringify({ target: TARGET, maxWinX: M.MAX_WIN / 100, reports }, null, 2));
console.log('done');
