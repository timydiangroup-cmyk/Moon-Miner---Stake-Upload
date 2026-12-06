// MOON MINER V12 math: 7×6 cluster grid with tumbles and crater multipliers. One file shared by the book
// generator (Node) and the front end's demo mode (browser), like The Hunt.
//   - A cluster is 5+ orthogonally touching copies of one symbol; WILDs join any cluster.
//   - Winners blast away, the rest fall, new symbols drop in from the top (tumble), repeat until no win.
//   - Craters: a winning cell gets a crater; a later win on it makes it ×2, then it doubles to ×128. A cluster
//     pays base × (sum of the ×-craters under it, or ×1 if none). Base game: craters reset each spin.
//     Free spins: craters stay for the whole bonus.
//   - Jackhammer WILD: when it lands, its cell and the 4 next to it gain one crater step.
//   - MAX: 3+ MAX symbols on the board pay the 10,000× max win at once.
//   - Sprocket Sweep (base): after a spin that lands with no win, sometimes one row's crystals turn into one high symbol.
//   - Vaults: 3/4/5 start Crystal Cavern (10/12/15 spins), 6+ start Motherlode (12 spins, 8 ×2 craters to start).
//     3+ vaults during a bonus: +5 spins.
// Board cells are one-letter codes: a-e crystals (low), A-E highs (A = Sprocket, top), W wild, S vault, M MAX.
// Amounts are hundredths of the bet (100 = 1×).
(function (root) {
  const COLS = 7, ROWS = 6, MIN_CLUSTER = 5, MAX_WIN = 1000000, CRATER_CAP = 128;
  const LOWS = ['a', 'b', 'c', 'd', 'e'], HIGHS = ['E', 'D', 'C', 'B', 'A'];
  const NAMES = { a: 'Pink Crystal', b: 'Violet Crystal', c: 'Gold Nugget', d: 'Amber Shard', e: 'Ice Crystal',
                  E: 'Diamond', D: 'Power Cell', C: 'Moon Coin', B: 'Rocket', A: 'Sprocket', W: 'Wild', S: 'Vault', M: 'MAX' };
  // cluster-size bands: 5, 6, 7, 8, 9, 10, 11, 12-14, 15+
  const BANDS = [5, 6, 7, 8, 9, 10, 11, 12, 15];
  const PAY = {
    a: [10, 15, 20, 30, 40, 60, 80, 150, 300],      b: [10, 15, 20, 30, 50, 70, 100, 200, 400],
    c: [15, 20, 30, 40, 60, 80, 120, 250, 500],     d: [20, 30, 40, 50, 80, 100, 150, 300, 600],
    e: [25, 35, 50, 70, 100, 150, 200, 400, 800],   E: [30, 50, 70, 100, 150, 200, 300, 600, 1200],
    D: [40, 60, 100, 150, 200, 300, 500, 1000, 2000], C: [50, 80, 120, 200, 300, 500, 800, 1500, 3000],
    B: [80, 120, 200, 300, 500, 800, 1200, 2500, 5000], A: [100, 200, 300, 500, 800, 1200, 2000, 5000, 10000],
  };
  const TUNE = {
    payScale: 3.15, freePayScale: 0.631,
    w:  { a: 36, b: 30, c: 24, d: 18, e: 12, E: 7, D: 5, C: 4, B: 3, A: 2 },         // base weights
    fw: { a: 40, b: 32, c: 25, d: 18, e: 12, E: 6, D: 4.5, C: 3.5, B: 2.5, A: 1.8 }, // free-spin weights
    wild: 0.0045, freeWild: 0.012,
    scat: 0.00686, freeScat: 0.006,
    max: 0.00034, maxMode: 0.0011, freeMax: 0.0002,
    sweep: 0.10,
    sweepSym: [['E', 40], ['D', 30], ['C', 18], ['B', 9], ['A', 3]],
    spins: { 3: 10, 4: 12, 5: 15 }, motherSpins: 12, motherCraters: 17, retrigger: 5,
    wheel: [['cash', 60], ['cavern', 33], ['mother', 7]],
    wheelCash: [[10, 30], [15, 25], [20, 20], [30, 12], [40, 8], [60, 5]],
  };
  const MODES = {
    base:     { cost: 1,    label: 'Base game' },
    max_mode: { cost: 1.25, label: 'MAX MODE: MAX symbols land more often', maxMode: true },
    cavern:   { cost: 100,  label: 'Buy Crystal Cavern', buy: 'cavern' },
    mother:   { cost: 300,  label: 'Buy Motherlode', buy: 'mother' },
    wheel:    { cost: 60,   label: 'Buy Vault Wheel', buy: 'wheel' },
  };
  const WIN_LEVELS = [[0, 'none'], [1, 'small'], [10, 'nice'], [25, 'big'], [50, 'mega'], [100, 'epic'], [250, 'legendary'], [10000, 'max']];
  function winLevel(amount) { const x = amount / 100; let l = 'none'; for (const [t, n] of WIN_LEVELS) if (x >= t && amount > 0) l = n; return l; }

  // ---------------------------------------------------------------- randomness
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
  function pickWeighted(rng, list) {
    let t = 0; for (const [, w] of list) t += w; let r = rng() * t;
    for (const [v, w] of list) { r -= w; if (r < 0) return v; } return list[list.length - 1][0];
  }
  const tableCache = {};
  function symTable(free) { const k = free ? 'f' : 'b'; return tableCache[k] || (tableCache[k] = Object.entries(free ? TUNE.fw : TUNE.w)); }
  function drawCell(rng, ctx) {
    const r = rng();
    let p = ctx.free ? TUNE.freeWild : TUNE.wild; if (r < p) return 'W';
    let q = p + (ctx.free ? TUNE.freeScat : TUNE.scat); if (r < q) return 'S';
    const m = q + (ctx.free ? TUNE.freeMax : ctx.maxMode ? TUNE.maxMode : TUNE.max); if (r < m) return 'M';
    return pickWeighted(rng, symTable(ctx.free));
  }

  // ---------------------------------------------------------------- board helpers (board[c][r], r = 0 at the top)
  const idx = (c, r) => c * ROWS + r;
  function newBoard(rng, ctx) { const b = []; for (let c = 0; c < COLS; c++) { const col = []; for (let r = 0; r < ROWS; r++) col.push(drawCell(rng, ctx)); b.push(col); } return b; }
  const boardStr = b => b.map(col => col.join(''));
  function count(b, s) { let n = 0; for (const col of b) for (const x of col) if (x === s) n++; return n; }
  function cellsOf(b, s) { const o = []; b.forEach((col, c) => col.forEach((x, r) => { if (x === s) o.push([c, r]); })); return o; }

  // clusters: flood fill per paying symbol, wilds count for every symbol they touch
  function findClusters(b) {
    const out = [];
    for (const sym of [...LOWS, ...HIGHS]) {
      const seen = new Uint8Array(COLS * ROWS);
      for (let c = 0; c < COLS; c++) for (let r = 0; r < ROWS; r++) {
        if (b[c][r] !== sym || seen[idx(c, r)]) continue;
        const cells = [], stack = [[c, r]]; seen[idx(c, r)] = 1; let real = 0;
        while (stack.length) {
          const [x, y] = stack.pop(); cells.push([x, y]); if (b[x][y] === sym) real++;
          for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
            const nx = x + dx, ny = y + dy;
            if (nx < 0 || ny < 0 || nx >= COLS || ny >= ROWS || seen[idx(nx, ny)]) continue;
            const v = b[nx][ny]; if (v === sym || v === 'W') { seen[idx(nx, ny)] = 1; stack.push([nx, ny]); }
          }
        }
        if (cells.length >= MIN_CLUSTER && real > 0) out.push({ sym, cells });
      }
    }
    return out;
  }
  function bandPay(sym, n, free) { let i = 0; for (let k = 0; k < BANDS.length; k++) if (n >= BANDS[k]) i = k; return Math.round(PAY[sym][i] * TUNE.payScale * (free ? TUNE.freePayScale : 1)); }

  // crater step: 0 -> crater (1) -> ×2 -> ×4 ... ×128
  const step = v => v === 0 ? 1 : v === 1 ? 2 : Math.min(CRATER_CAP, v * 2);

  // ---------------------------------------------------------------- one spin (initial board + tumbles)
  // ctx: { free, maxMode, craters (Int16Array, kept between free spins), canSweep }
  function playSpin(rng, ctx, push, gameType) {
    let b = newBoard(rng, ctx);
    if (ctx.forceScat) {               // a bought bonus: drop the guaranteed vaults onto random cells
      const cells = []; for (let c = 0; c < COLS; c++) for (let r = 0; r < ROWS; r++) cells.push([c, r]);
      for (let i = cells.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [cells[i], cells[j]] = [cells[j], cells[i]]; }
      for (const [c, r] of cells) if (b[c][r] === 'S' || b[c][r] === 'M') b[c][r] = 'a';
      for (let i = 0; i < ctx.forceScat; i++) { const [c, r] = cells[i]; b[c][r] = 'S'; }
    }
    const cr = ctx.craters;
    push({ type: 'reveal', board: boardStr(b), gameType, craters: Array.from(cr) });
    let win = 0, tumbles = 0, landed = cellsOf(b, 'W');
    // Sprocket Sweep: only in the base game, only when the landed board has no win and nothing special
    if (ctx.canSweep && !findClusters(b).length && count(b, 'M') < 3 && rng() < TUNE.sweep) {
      const row = Math.floor(rng() * ROWS), sym = pickWeighted(rng, TUNE.sweepSym), pos = [];
      for (let c = 0; c < COLS; c++) if (LOWS.includes(b[c][row])) { b[c][row] = sym; pos.push([c, row]); }
      if (pos.length) push({ type: 'sweep', row, symbol: sym, positions: pos, board: boardStr(b) });
    }
    for (;;) {
      if (count(b, 'M') >= 3) return { win, tumbles, max: true, board: b };
      if (landed.length) {             // Jackhammer smash
        const hit = [];
        for (const [c, r] of landed) for (const [dx, dy] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) {
          const x = c + dx, y = r + dy; if (x < 0 || y < 0 || x >= COLS || y >= ROWS) continue;
          cr[idx(x, y)] = step(cr[idx(x, y)]); hit.push([x, y]);
        }
        push({ type: 'wildSmash', wilds: landed, positions: hit, craters: Array.from(cr) });
      }
      const cls = findClusters(b);
      if (!cls.length) break;
      const removed = new Set(); let stepWin = 0; const wins = [];
      for (const cl of cls) {
        let mult = 0; for (const [c, r] of cl.cells) { const v = cr[idx(c, r)]; if (v >= 2) mult += v; }
        mult = Math.max(1, mult);
        const base = bandPay(cl.sym, cl.cells.length, ctx.free), amount = base * mult;
        stepWin += amount; wins.push({ symbol: cl.sym, positions: cl.cells, size: cl.cells.length, base, mult, amount });
        for (const [c, r] of cl.cells) removed.add(idx(c, r));
      }
      for (const k of removed) cr[k] = step(cr[k]);
      win += stepWin;
      push({ type: 'win', wins, amount: stepWin, spinWin: win, craters: Array.from(cr) });
      if (ctx.runTotal + win >= MAX_WIN) return { win, tumbles, capped: true, board: b };
      // tumble: survivors fall, new symbols fill from the top
      const fill = [];
      for (let c = 0; c < COLS; c++) {
        const keep = b[c].filter((_, r) => !removed.has(idx(c, r)));
        const n = ROWS - keep.length, add = []; for (let i = 0; i < n; i++) add.push(drawCell(rng, ctx));
        b[c] = [...add, ...keep]; fill.push(add.join(''));
      }
      tumbles++;
      landed = []; b.forEach((col, c) => { const n = fill[c].length; for (let r = 0; r < n; r++) if (col[r] === 'W') landed.push([c, r]); });
      push({ type: 'tumble', removed: [...removed].map(k => [Math.floor(k / ROWS), k % ROWS]), fill, board: boardStr(b) });
    }
    return { win, tumbles, board: b };
  }

  // ---------------------------------------------------------------- free spins
  function freeGame(rng, kind, spins, push, ctx0) {
    const craters = new Int16Array(COLS * ROWS);
    const seeded = [];
    if (kind === 'mother') {
      const cells = []; for (let k = 0; k < COLS * ROWS; k++) cells.push(k);
      for (let i = 0; i < TUNE.motherCraters; i++) { const j = i + Math.floor(rng() * (cells.length - i)); [cells[i], cells[j]] = [cells[j], cells[i]]; craters[cells[i]] = 2; seeded.push([Math.floor(cells[i] / ROWS), cells[i] % ROWS]); }
    }
    push({ type: 'freeSpinStart', kind, spins, craters: Array.from(craters), seeded });
    let total = 0, left = spins, n = 0, capped = false;
    while (left > 0) {
      left--; n++;
      push({ type: 'freeSpin', index: n, left, total: n + left });
      const ctx = { free: true, craters, runTotal: ctx0.runTotal + total };
      const res = playSpin(rng, ctx, push, 'freegame');
      if (res.max) return { win: MAX_WIN, capped: true, max: true, spins: n };
      total += res.win;
      if (ctx0.runTotal + total >= MAX_WIN) { capped = true; break; }
      const s = count(res.board, 'S');
      if (s >= 3) { left += TUNE.retrigger; push({ type: 'retrigger', add: TUNE.retrigger, left, positions: cellsOf(res.board, 'S') }); }
      push({ type: 'freeSpinWin', spinWin: res.win, bonusWin: total });
    }
    push({ type: 'freeSpinEnd', bonusWin: Math.min(total, MAX_WIN - ctx0.runTotal), spins: n });
    return { win: total, capped, spins: n };
  }

  // ---------------------------------------------------------------- one full round in Stake Engine book form
  function playBook(rng, mode) {
    const M = MODES[mode], events = [];
    const push = e => { e.index = events.length; events.push(e); };
    let total = 0, capped = false;
    const finish = () => {
      if (total >= MAX_WIN) { total = MAX_WIN; capped = true; }
      if (capped) push({ type: 'maxWin', amount: MAX_WIN });
      push({ type: 'finalWin', amount: total, winLevel: winLevel(total) });
      return { events, payoutMultiplier: total };
    };
    if (M.buy === 'wheel') {
      const prize = pickWeighted(rng, TUNE.wheel);
      push({ type: 'wheel', prize });
      if (prize === 'cash') { total = pickWeighted(rng, TUNE.wheelCash) * 100; push({ type: 'cash', amount: total, winLevel: winLevel(total) }); push({ type: 'setTotalWin', amount: total }); return finish(); }
      const f = freeGame(rng, prize, prize === 'mother' ? TUNE.motherSpins : TUNE.spins[3], push, { runTotal: 0 });
      total = f.win; capped = f.capped; push({ type: 'setTotalWin', amount: Math.min(total, MAX_WIN) }); return finish();
    }
    const scatTarget = M.buy === 'cavern' ? pickWeighted(rng, [[3, 80], [4, 15], [5, 5]]) : M.buy === 'mother' ? 6 : 0;
    const ctx = { free: false, maxMode: !!M.maxMode, craters: new Int16Array(COLS * ROWS), canSweep: !M.buy, runTotal: 0, forceScat: scatTarget };
    const res = playSpin(rng, ctx, push, 'basegame');
    if (res.max) { push({ type: 'maxHit', positions: cellsOf(res.board, 'M') }); total = MAX_WIN; capped = true; return finish(); }
    total = res.win;
    if (total > 0) push({ type: 'setWin', amount: Math.min(total, MAX_WIN), winLevel: winLevel(total) });
    push({ type: 'setTotalWin', amount: Math.min(total, MAX_WIN) });
    if (total >= MAX_WIN) return finish();
    const s = count(res.board, 'S');
    if (s >= 3) {
      const kind = M.buy === 'cavern' ? 'cavern' : (M.buy === 'mother' || s >= 6) ? 'mother' : 'cavern', spins = kind === 'mother' ? TUNE.motherSpins : TUNE.spins[Math.min(5, s)];
      push({ type: 'freeSpinTrigger', kind, spins, positions: cellsOf(res.board, 'S') });
      const f = freeGame(rng, kind, spins, push, { runTotal: total });
      total += f.win; capped = capped || f.capped;
      push({ type: 'setTotalWin', amount: Math.min(total, MAX_WIN) });
    }
    return finish();
  }

  root.MoonMiner12 = { COLS, ROWS, MIN_CLUSTER, MAX_WIN, CRATER_CAP, LOWS, HIGHS, NAMES, BANDS, PAY, TUNE, MODES, WIN_LEVELS,
    winLevel, seeded, pickWeighted, findClusters, playBook };
})(typeof window !== 'undefined' ? window : globalThis);
