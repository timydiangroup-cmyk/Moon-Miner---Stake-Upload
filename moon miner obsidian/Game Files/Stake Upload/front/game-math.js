// MOON MINER V12 math: 7×6 cluster grid with tumbles and crater multipliers. One file shared by the book
// generator (Node) and the front end's demo mode (browser).
//   - A cluster is 5+ orthogonally touching copies of one symbol; WILDs join any cluster.
//   - Winners blast away, the rest fall, new symbols drop in from the top (tumble), repeat until no win.
//   - Craters: a winning cell gets a crater; a later win on it makes it ×2, then it doubles to ×128.
//     A cluster pays base × (sum of the ×-craters under it, or ×1). Base game: craters reset each spin.
//   - MAX veins: a cell marked MAX makes any cluster touching it pay the 10,000× max win.
//   - Jackhammer WILD: when it lands, its cell and the 4 next to it gain one crater step.
//   - Sprocket Sweep (base): after a spin that lands with no win, sometimes one row's crystals turn into one high symbol.
// Bonuses (structure follows the genre's sticky-multiplier cluster games; names and twists are Moon Miner's):
//   - Crater Bonus: 4+ vaults. 10 free spins, craters stay all bonus.
//   - Deep Core Bonus: 3+ Core symbols. 10 free spins, craters stay, and 7 drills bore one per column at the start,
//     each giving its column a crater multiplier; a drill can strike a MAX vein instead.
//   - Core Chance (ante, 1.25×): Core symbols land more often.
//   - Overdrive Spin (buy): one base spin where every cell starts with a crater multiplier; rare MAX veins.
//   - Vault Wheel (buy): no win / Crater Bonus / Deep Core Bonus.
//   - All or Nothing (buy): a giant drill slides down the board; if it covers the whole board it pays the max win.
// Board cells: a-e crystals, A-E highs (A = Sprocket, top), W wild, S vault, K core. Amounts: hundredths of the bet.
(function (root) {
  const COLS = 7, ROWS = 6, MIN_CLUSTER = 5, MAX_WIN = 1000000, CRATER_CAP = 128, VEIN = 9999;
  const LOWS = ['a', 'b', 'c', 'd', 'e'], HIGHS = ['E', 'D', 'C', 'B', 'A'];
  const NAMES = { a: 'Navy Shard', b: 'Olive Pebble', c: 'Rust Block', d: 'Brass Slab', e: 'Bone Diamond',
                  E: 'Oxygen Tank', D: 'Crystal Geode', C: 'Gold Nugget', B: 'Mining Rover', A: 'The Captain', W: 'Wild', S: 'Vault', K: 'Core' };
  const BANDS = [5, 6, 7, 8, 9, 10, 11, 12, 15];
  const PAY = {
    a: [10, 15, 20, 30, 40, 60, 80, 150, 300],      b: [10, 15, 20, 30, 50, 70, 100, 200, 400],
    c: [15, 20, 30, 40, 60, 80, 120, 250, 500],     d: [20, 30, 40, 50, 80, 100, 150, 300, 600],
    e: [25, 35, 50, 70, 100, 150, 200, 400, 800],   E: [30, 50, 70, 100, 150, 200, 300, 600, 1200],
    D: [40, 60, 100, 150, 200, 300, 500, 1000, 2000], C: [50, 80, 120, 200, 300, 500, 800, 1500, 3000],
    B: [80, 120, 200, 300, 500, 800, 1200, 2500, 5000], A: [100, 200, 300, 500, 800, 1200, 2000, 5000, 10000],
  };
  const TUNE = {
    payScale: 3.25, freePayScale: 0.63,
    w:  { a: 36, b: 30, c: 24, d: 18, e: 12, E: 7, D: 5, C: 4, B: 3, A: 2 },
    fw: { a: 40, b: 32, c: 25, d: 18, e: 12, E: 6, D: 4.5, C: 3.5, B: 2.5, A: 1.8 },
    wild: 0.0045, freeWild: 0.012,
    scat: 0.0115, core: 0.0019, coreAnte: 0.0028,
    sweep: 0.10, sweepSym: [['E', 40], ['D', 30], ['C', 18], ['B', 9], ['A', 3]],
    spins: 10, retrigger: 5,
    drill: [[2, 50], [4, 30], [8, 14], [16, 5], [32, 1]], drillVein: 0.00008,
    over: [[2, 20], [4, 30], [8, 25], [16, 15], [32, 7], [64, 3]], overVein: 0.0005,
    wheel: [['none', 60], ['crater', 30], ['core', 10]],
    allWin: 0.1922,                     // chance the giant drill covers the board
  };
  const MODES = {
    base:        { cost: 1,    label: 'Base game' },
    core_chance: { cost: 1.25, label: 'Core Chance: Core symbols land more often', ante: true },
    crater:      { cost: 125,  label: 'Buy Crater Bonus', buy: 'crater' },
    core:        { cost: 790,  label: 'Buy Deep Core Bonus', buy: 'core' },
    overdrive:   { cost: 65,   label: 'Buy Overdrive Spin', buy: 'overdrive' },
    wheel:       { cost: 100,  label: 'Buy Vault Wheel', buy: 'wheel' },
    allornothing:{ cost: 2000, label: 'Buy All or Nothing', buy: 'allornothing' },
  };
  const WIN_LEVELS = [[0, 'none'], [1, 'small'], [10, 'nice'], [25, 'big'], [50, 'mega'], [100, 'epic'], [250, 'legendary'], [10000, 'max']];
  function winLevel(amount) { const x = amount / 100; let l = 'none'; for (const [t, n] of WIN_LEVELS) if (x >= t && amount > 0) l = n; return l; }

  function seeded(seed) {
    let a = 0x9e3779b9, b = 0x243f6a88, c = 0xb7e15162, d = seed | 0;
    const next = () => {
      a |= 0; b |= 0; c |= 0; d |= 0;
      const t = (((a + b) | 0) + d) | 0; d = (d + 1) | 0; a = b ^ (b >>> 9); b = (c + (c << 3)) | 0;
      c = (c << 21) | (c >>> 11); c = (c + t) | 0; return (t >>> 0) / 4294967296;
    };
    for (let i = 0; i < 20; i++) next();
    return next;
  }
  function pickWeighted(rng, list) { let t = 0; for (const [, w] of list) t += w; let r = rng() * t; for (const [v, w] of list) { r -= w; if (r < 0) return v; } return list[list.length - 1][0]; }
  const tableCache = {};
  function symTable(free) { const k = free ? 'f' : 'b'; return tableCache[k] || (tableCache[k] = Object.entries(free ? TUNE.fw : TUNE.w)); }
  function drawCell(rng, ctx) {
    const r = rng();
    const p = ctx.free ? TUNE.freeWild : TUNE.wild; if (r < p) return 'W';
    if (!ctx.noScat) {
      const q = p + TUNE.scat; if (r < q) return 'S';
      const k = q + (ctx.ante ? TUNE.coreAnte : TUNE.core); if (!ctx.free && r < k) return 'K';
    }
    return pickWeighted(rng, symTable(ctx.free));
  }
  const idx = (c, r) => c * ROWS + r;
  function newBoard(rng, ctx) { const b = []; for (let c = 0; c < COLS; c++) { const col = []; for (let r = 0; r < ROWS; r++) col.push(drawCell(rng, ctx)); b.push(col); } return b; }
  const boardStr = b => b.map(col => col.join(''));
  function count(b, s) { let n = 0; for (const col of b) for (const x of col) if (x === s) n++; return n; }
  function cellsOf(b, s) { const o = []; b.forEach((col, c) => col.forEach((x, r) => { if (x === s) o.push([c, r]); })); return o; }
  function findClusters(b) {
    const out = [];
    for (const sym of [...LOWS, ...HIGHS]) {
      const seen = new Uint8Array(COLS * ROWS);
      for (let c = 0; c < COLS; c++) for (let r = 0; r < ROWS; r++) {
        if (b[c][r] !== sym || seen[idx(c, r)]) continue;
        const cells = [], stack = [[c, r]]; seen[idx(c, r)] = 1;
        while (stack.length) {
          const [x, y] = stack.pop(); cells.push([x, y]);
          for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
            const nx = x + dx, ny = y + dy;
            if (nx < 0 || ny < 0 || nx >= COLS || ny >= ROWS || seen[idx(nx, ny)]) continue;
            const v = b[nx][ny]; if (v === sym || v === 'W') { seen[idx(nx, ny)] = 1; stack.push([nx, ny]); }
          }
        }
        if (cells.length >= MIN_CLUSTER) out.push({ sym, cells });
      }
    }
    return out;
  }
  function bandPay(sym, n, free) { let i = 0; for (let k = 0; k < BANDS.length; k++) if (n >= BANDS[k]) i = k; return Math.round(PAY[sym][i] * TUNE.payScale * (free ? TUNE.freePayScale : 1)); }
  const step = v => v === VEIN ? VEIN : v === 0 ? 1 : v === 1 ? 2 : Math.min(CRATER_CAP, v * 2);

  function playSpin(rng, ctx, push, gameType) {
    let b = newBoard(rng, ctx);
    if (ctx.force) {
      const cells = []; for (let c = 0; c < COLS; c++) for (let r = 0; r < ROWS; r++) cells.push([c, r]);
      for (let i = cells.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [cells[i], cells[j]] = [cells[j], cells[i]]; }
      for (const [c, r] of cells) if (b[c][r] === 'S' || b[c][r] === 'K') b[c][r] = 'a';
      for (let i = 0; i < ctx.force.n; i++) { const [c, r] = cells[i]; b[c][r] = ctx.force.sym; }
    }
    const cr = ctx.craters;
    push({ type: 'reveal', board: boardStr(b), gameType, craters: Array.from(cr) });
    let win = 0, tumbles = 0, landed = cellsOf(b, 'W');
    if (ctx.canSweep && !findClusters(b).length && count(b, 'S') < 4 && count(b, 'K') < 3 && rng() < TUNE.sweep) {
      const row = Math.floor(rng() * ROWS), sym = pickWeighted(rng, TUNE.sweepSym), pos = [];
      for (let c = 0; c < COLS; c++) if (LOWS.includes(b[c][row])) { b[c][row] = sym; pos.push([c, row]); }
      if (pos.length) push({ type: 'sweep', row, symbol: sym, positions: pos, board: boardStr(b) });
    }
    for (;;) {
      if (landed.length) {
        const hit = [];
        for (const [c, r] of landed) for (const [dx, dy] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) {
          const x = c + dx, y = r + dy; if (x < 0 || y < 0 || x >= COLS || y >= ROWS) continue;
          cr[idx(x, y)] = step(cr[idx(x, y)]); hit.push([x, y]);
        }
        push({ type: 'wildSmash', wilds: landed, positions: hit, craters: Array.from(cr) });
      }
      const cls = findClusters(b);
      if (!cls.length) break;
      const removed = new Set(); let stepWin = 0; const wins = []; let vein = false;
      for (const cl of cls) {
        let mult = 0, tv = false;
        for (const [c, r] of cl.cells) { const v = cr[idx(c, r)]; if (v === VEIN) tv = true; else if (v >= 2) mult += v; }
        mult = Math.max(1, mult);
        const base = bandPay(cl.sym, cl.cells.length, ctx.free), amount = tv ? MAX_WIN : base * mult;
        if (tv) vein = true;
        stepWin += amount; wins.push({ symbol: cl.sym, positions: cl.cells, size: cl.cells.length, base, mult: tv ? 'MAX' : mult, amount });
        for (const [c, r] of cl.cells) removed.add(idx(c, r));
      }
      for (const k of removed) cr[k] = step(cr[k]);
      win += stepWin;
      push({ type: 'win', wins, amount: stepWin, spinWin: win, vein, craters: Array.from(cr) });
      if (vein || ctx.runTotal + win >= MAX_WIN) return { win, tumbles, capped: true, board: b };
      const fill = [];
      for (let c = 0; c < COLS; c++) {
        const keep = b[c].filter((_, r) => !removed.has(idx(c, r)));
        const n = ROWS - keep.length, add = []; for (let i = 0; i < n; i++) add.push(drawCell(rng, ctx));
        b[c] = [...add, ...keep]; fill.push(add.join(''));
      }
      tumbles++;
      landed = []; b.forEach((col, c) => { for (let r = 0; r < fill[c].length; r++) if (col[r] === 'W') landed.push([c, r]); });
      push({ type: 'tumble', removed: [...removed].map(k => [Math.floor(k / ROWS), k % ROWS]), fill, board: boardStr(b) });
    }
    return { win, tumbles, board: b };
  }

  function freeGame(rng, kind, push, runTotal) {
    const craters = new Int16Array(COLS * ROWS);
    push({ type: 'freeSpinStart', kind, spins: TUNE.spins });
    if (kind === 'core') {
      const drills = [];
      for (let c = 0; c < COLS; c++) {
        const v = rng() < TUNE.drillVein ? VEIN : pickWeighted(rng, TUNE.drill);
        for (let r = 0; r < ROWS; r++) craters[idx(c, r)] = v;
        drills.push(v === VEIN ? 'MAX' : v);
      }
      push({ type: 'drills', columns: drills, craters: Array.from(craters) });
    }
    let total = 0, left = TUNE.spins, n = 0;
    while (left > 0) {
      left--; n++;
      push({ type: 'freeSpin', index: n, left, total: n + left });
      const res = playSpin(rng, { free: true, craters, runTotal: runTotal + total }, push, 'freegame');
      total += res.win;
      if (res.capped || runTotal + total >= MAX_WIN) break;
      if (count(res.board, 'S') >= 3) { left += TUNE.retrigger; push({ type: 'retrigger', add: TUNE.retrigger, left, positions: cellsOf(res.board, 'S') }); }
      push({ type: 'freeSpinWin', spinWin: res.win, bonusWin: total });
    }
    total = Math.min(total, MAX_WIN - runTotal);
    push({ type: 'freeSpinEnd', kind, bonusWin: total, spins: n });
    return { win: total };
  }

  function playBook(rng, mode) {
    const M = MODES[mode], events = [];
    const push = e => { e.index = events.length; events.push(e); };
    let total = 0;
    const finish = () => {
      total = Math.min(total, MAX_WIN);
      if (total >= MAX_WIN) push({ type: 'maxWin', amount: MAX_WIN });
      push({ type: 'finalWin', amount: total, winLevel: winLevel(total) });
      return { events, payoutMultiplier: total };
    };
    if (M.buy === 'allornothing') {
      const covered = rng() < TUNE.allWin;
      push({ type: 'giantDrill', stopRow: covered ? ROWS : Math.floor(rng() * ROWS), covered });
      total = covered ? MAX_WIN : 0; return finish();
    }
    if (M.buy === 'wheel') {
      const prize = pickWeighted(rng, TUNE.wheel);
      push({ type: 'wheel', prize });
      if (prize !== 'none') total = freeGame(rng, prize, push, 0).win;
      push({ type: 'setTotalWin', amount: Math.min(total, MAX_WIN) }); return finish();
    }
    if (M.buy === 'crater' || M.buy === 'core') {
      const ctx = { free: false, craters: new Int16Array(COLS * ROWS), runTotal: 0,
                    force: M.buy === 'crater' ? { sym: 'S', n: pickWeighted(rng, [[4, 85], [5, 12], [6, 3]]) } : { sym: 'K', n: 3 } };
      const res = playSpin(rng, ctx, push, 'basegame'); total = res.win;
      if (total) push({ type: 'setWin', amount: Math.min(total, MAX_WIN), winLevel: winLevel(total) });
      if (total < MAX_WIN) {
        push({ type: 'freeSpinTrigger', kind: M.buy, positions: cellsOf(res.board, M.buy === 'crater' ? 'S' : 'K') });
        total += freeGame(rng, M.buy, push, total).win;
      }
      push({ type: 'setTotalWin', amount: Math.min(total, MAX_WIN) }); return finish();
    }
    const craters = new Int16Array(COLS * ROWS);
    if (M.buy === 'overdrive') {
      for (let k = 0; k < COLS * ROWS; k++) craters[k] = rng() < TUNE.overVein ? VEIN : pickWeighted(rng, TUNE.over);
      push({ type: 'overdrive', craters: Array.from(craters) });
    }
    const ctx = { free: false, ante: !!M.ante, craters, canSweep: !M.buy, runTotal: 0, noScat: M.buy === 'overdrive' };
    const res = playSpin(rng, ctx, push, 'basegame');
    total = res.win;
    if (total > 0) push({ type: 'setWin', amount: Math.min(total, MAX_WIN), winLevel: winLevel(total) });
    push({ type: 'setTotalWin', amount: Math.min(total, MAX_WIN) });
    if (total >= MAX_WIN || M.buy) return finish();
    const kind = count(res.board, 'K') >= 3 ? 'core' : count(res.board, 'S') >= 4 ? 'crater' : null;
    if (kind) {
      push({ type: 'freeSpinTrigger', kind, positions: cellsOf(res.board, kind === 'core' ? 'K' : 'S') });
      total += freeGame(rng, kind, push, total).win;
      push({ type: 'setTotalWin', amount: Math.min(total, MAX_WIN) });
    }
    return finish();
  }

  root.MoonMiner12 = { COLS, ROWS, MIN_CLUSTER, MAX_WIN, CRATER_CAP, VEIN, LOWS, HIGHS, NAMES, BANDS, PAY, TUNE, MODES, WIN_LEVELS,
    winLevel, seeded, pickWeighted, findClusters, playBook };
})(typeof window !== 'undefined' ? window : globalThis);
