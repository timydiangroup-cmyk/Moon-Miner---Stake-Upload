// Moon Miner V12 front end. Plays back round "books" event by event with GSAP animation.
// Live mode (Stake Engine): launched with ?sessionID=…&rgs_url=…, every result comes from the RGS.
// Demo mode (no session): rounds come from game-math.js in the browser, with free credits.
// Replay mode: ?replay=true&game=…&version=…&mode=…&event=…&rgs_url=… plays one stored round.
(function () {
  const M = window.MoonMiner12, SHEETS = window.MM_SHEETS || {};
  const { COLS, ROWS, PAY, BANDS, MODES, NAMES } = M;
  const $ = s => document.querySelector(s);
  gsap.registerPlugin(CustomEase, CustomWiggle, Physics2DPlugin);
  const FILE = { a: 'l1', b: 'l2', c: 'l3', d: 'l4', e: 'l5', E: 'h5', D: 'h4', C: 'h3', B: 'h2', A: 'h1', W: 'w', S: 's', K: 'k' };
  // tier frames: thin stone for low symbols, riveted brass for high symbols, hazard-striped iron for specials
  const TIER = k => 'abcde'.includes(k) ? 'low' : 'ABCDE'.includes(k) ? 'high' : 'special';
  const TILE = { a: 1, b: 1, c: 1, d: 1, e: 1, A: 1, B: 1, C: 1, D: 1, E: 1, W: 1, S: 1, K: 1 };
  const tileBg = k => k ? `url(assets_26a5af74/tframe_${TIER(k)}.webp)` : 'none';
  const img = k => `assets_26a5af74/sym_${FILE[k]}.webp`;

  const qs = new URLSearchParams(location.search);
  const REPLAY = qs.get('replay') === 'true';
  const LIVE = !REPLAY && !!(qs.get('sessionID') && qs.get('rgs_url'));
  const LANG = /^[a-z]{2}$/i.test(qs.get('lang') || '') ? qs.get('lang').toLowerCase() : 'en';
  const UNIT = 1000000;
  const DEMO_BETS = [0.1, 0.2, 0.4, 0.6, 0.8, 1, 2, 4, 5, 10, 20, 50, 100];
  const STORE = 'moonminer12:v1';
  const state = { balance: 1000, currency: '', bets: DEMO_BETS.slice(), betIdx: 5, ante: false, turbo: false, busy: false, auto: 0,
    bonus: null, sound: true, skip: false, social: qs.get('social') === 'true', noTurbo: false, blocked: false };
  const bet = () => state.bonus ? state.bonus.bet : state.bets[state.betIdx];
  const mode = () => state.ante ? 'core_chance' : 'base';
  const T = s => state.skip ? 0 : state.turbo ? s * .45 : s;           // seconds, after turbo and skip
  const wait = s => new Promise(r => { const d = T(s); if (d <= 0) return r(); gsap.delayedCall(d, r); });

  /* ---------- money and wording ---------- */
  const DIGITS = { minimumFractionDigits: 2, maximumFractionDigits: 6 };
  function money(n) {
    const c = state.currency; n = Math.round(n * UNIT) / UNIT; const plain = n.toLocaleString(undefined, DIGITS);
    if (!c) return plain;
    if (c === 'XGC' || c === 'GC') return plain + ' GC';
    if (c === 'XSC' || c === 'SC') return plain + ' SC';
    try { return new Intl.NumberFormat(undefined, Object.assign({ style: 'currency', currency: c }, DIGITS)).format(n); } catch (e) { return plain + ' ' + c; }
  }
  const SOCIAL_WORDS = [[/\bBETS\b/g, 'PLAYS'], [/\bBET\b/g, 'PLAY'], [/\bBets\b/g, 'Plays'], [/\bBet\b/g, 'Play'], [/\bbets\b/g, 'plays'], [/\bbet\b/g, 'play'],
    [/\bBUY\b/g, 'GET'], [/\bBuy\b/g, 'Get'], [/\bbuy(s|ing)?\b/g, 'get$1'], [/\bPurchase\b/g, 'Get'], [/\bpurchase\b/g, 'get'],
    [/\bPayouts\b/g, 'Wins'], [/\bpayouts?\b/g, 'win'], [/\bPays\b/g, 'Wins'], [/\bpays\b/g, 'wins'], [/\bpay\b/g, 'win'], [/\bPAYS\b/g, 'WINS'],
    [/\bmoney\b/g, 'coins'], [/\bcredits\b/g, 'coins'], [/\bCash\b/g, 'Coin'], [/\bcash\b/g, 'coin']];
  function sw(s) { if (!state.social) return s; for (const [re, to] of SOCIAL_WORDS) s = s.replace(re, to); return s; }
  const x100 = (v, b) => v / 100 * b;

  /* ---------- backends (same protocol as The Hunt) ---------- */
  function save() { try { localStorage.setItem(STORE, JSON.stringify({ balance: LIVE ? undefined : state.balance, betIdx: state.betIdx, turbo: state.turbo, sound: state.sound, vol })); } catch (e) {} }
  function load() {
    try {
      const d = JSON.parse(localStorage.getItem(STORE) || 'null'); if (!d) return;
      if (!LIVE && typeof d.balance === 'number' && isFinite(d.balance)) state.balance = d.balance;
      if (!LIVE && state.bets[d.betIdx] != null) state.betIdx = d.betIdx;
      state.turbo = !!d.turbo; if (typeof d.sound === 'boolean') state.sound = d.sound;
      if (d.vol && typeof d.vol.music === 'number') { vol.music = d.vol.music; vol.sfx = d.vol.sfx; }
    } catch (e) {}
  }
  function roundFrom(r) {
    const events = (r && (r.state || r.events || (r.book && r.book.events))) || [];
    const fin = events.find(e => e.type === 'finalWin');
    return { events, payout: fin ? fin.amount : (r && r.payoutMultiplier) || 0, active: !!(r && r.active), amount: r && r.amount };
  }
  const demo = {
    async init() {},
    async play(m, b) {
      const cost = b * MODES[m].cost;
      if (cost > state.balance + 1e-9) throw Object.assign(new Error('balance'), { code: 'ERR_IPB' });
      state.balance -= cost; const book = M.playBook(Math.random, m);
      return { events: book.events, payout: book.payoutMultiplier, active: book.payoutMultiplier > 0 };
    },
    async end(round, b) { state.balance += x100(round.payout, b); save(); },
  };
  const live = {
    base() { const u = qs.get('rgs_url'); return (u.startsWith('http') ? u : 'https://' + u).replace(/\/+$/, ''); },
    async call(path, body) {
      const res = await fetch(live.base() + path, { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(Object.assign({ sessionID: qs.get('sessionID') }, body || {})) });
      let j = {}; try { j = await res.json(); } catch (e) {}
      if (!res.ok || j.error) throw Object.assign(new Error(j.message || j.error || 'HTTP ' + res.status), { code: j.code || j.error });
      return j;
    },
    setBalance(b) { if (b && typeof b.amount === 'number') { state.balance = b.amount / UNIT; if (b.currency) state.currency = b.currency; } },
    async init() {
      const r = await live.call('/wallet/authenticate', { language: LANG });
      live.setBalance(r.balance);
      const cfg = r.config || {};
      let levels = (cfg.betLevels || []).map(v => v / UNIT).filter(v => v > 0);
      if (!levels.length && cfg.minBet) {
        levels = DEMO_BETS.filter(v => v * UNIT >= cfg.minBet && v * UNIT <= cfg.maxBet && (!cfg.stepBet || (v * UNIT) % cfg.stepBet === 0));
        if (!levels.length) levels = [cfg.minBet / UNIT];
      }
      if (levels.length) state.bets = levels;
      const def = cfg.defaultBetLevel ? state.bets.indexOf(cfg.defaultBetLevel / UNIT) : -1;
      state.betIdx = def >= 0 ? def : Math.min(state.bets.length - 1, Math.max(0, state.bets.indexOf(1)));
      if (state.betIdx < 0) state.betIdx = 0;
      const j = cfg.jurisdiction || {};
      state.social = state.social || !!j.socialCasino; state.noTurbo = !!j.disabledTurbo; if (state.noTurbo) state.turbo = false;
      return r.round && r.round.active ? r.round : null;
    },
    async play(m, b) { const r = await live.call('/wallet/play', { amount: Math.round(b * UNIT), currency: state.currency, mode: m }); live.setBalance(r.balance); return roundFrom(r.round); },
    async end(round) { if (!round.active || !round.payout) return; const r = await live.call('/wallet/end-round', {}); live.setBalance(r.balance); },
  };
  async function fetchReplay() {
    const need = ['game', 'version', 'mode', 'event'];
    if (need.some(k => !qs.get(k)) || !qs.get('rgs_url')) throw Object.assign(new Error('missing replay parameters'), { code: 'ERR_REPLAY' });
    const res = await fetch(live.base() + '/bet/replay/' + need.map(k => encodeURIComponent(qs.get(k))).join('/'));
    let j = {}; try { j = await res.json(); } catch (e) {}
    if (!res.ok || j.error) throw Object.assign(new Error(j.error || 'HTTP ' + res.status), { code: 'ERR_REPLAY' });
    return j.round || j;
  }
  const backend = LIVE ? live : demo;
  function errorText(e) {
    switch (e && e.code) {
      case 'ERR_IPB': return 'Not enough balance for this bet.';
      case 'ERR_IS': case 'ERR_ATE': return 'Your session has expired. Reload the game to keep playing.';
      case 'ERR_GLE': return 'You have reached a gambling limit set on your account.';
      case 'ERR_LOC': return 'This game is not available in your location.';
      case 'ERR_MAINTENANCE': return 'The game is down for maintenance. Try again shortly.';
      case 'ERR_REPLAY': return 'This replay could not be loaded. Check the link and try again.';
      default: return 'Could not reach the game server. Check your connection and try again.';
    }
  }

  /* ---------- sound (Moon Miner's own MP3 set) ---------- */
  const SND = {}, music = { cur: null }, vol = { music: .6, sfx: .8 };
  function sfx(name, v = .7, rate = 1) {
    if (!state.sound || state.skip) return;
    try { const a = (SND[name] = SND[name] || new Audio(`assets_26a5af74/snd/${name}.mp3`)).cloneNode(); a.volume = Math.min(1, v * vol.sfx); a.playbackRate = rate; a.preservesPitch = false; if (a.volume > 0) a.play().catch(() => {}); } catch (e) {}
  }
  function bgm(name) {
    if (music.cur && music.cur.name === name) { if (state.sound && music.cur.a.paused) music.cur.a.play().catch(() => {}); return; }
    if (music.cur) { const old = music.cur.a; gsap.to(old, { volume: 0, duration: .6, onComplete: () => old.pause() }); }
    if (!name) { music.cur = null; return; }
    const a = new Audio(`assets_26a5af74/snd/${name}.mp3`); a.loop = true; a.volume = 0; music.cur = { name, a };
    if (state.sound) { a.play().catch(() => {}); gsap.to(a, { volume: .6 * vol.music, duration: .8 }); }
  }

  /* ---------- characters: Blender frame sheets played at 24 fps ---------- */
  // Characters: every frame is decoded once into a GPU-ready bitmap at exactly the size it shows on this screen,
  // so drawing is a plain copy. The idle loop stays cached; action loops are prepared in spare time and on demand.
  function player(id, who) {
    const cv = document.getElementById(id), cx = cv.getContext('2d'), sheets = {}, all = SHEETS[who] || {};
    const box = all._box || [0, 0, 1, 1];
    let res = 0, dx = 0, dy = 0, dw = 0, dh = 0;
    const fit = () => {
      const px = Math.max(64, Math.round(cv.clientWidth * Math.min(2, devicePixelRatio || 1)));
      if (px === res) return false;
      res = px; cv.width = cv.height = res;
      dx = box[0] * res; dy = box[1] * res; dw = (box[2] - box[0]) * res; dh = (box[3] - box[1]) * res; return true;
    };
    fit();
    for (const [name, s] of Object.entries(all)) {
      if (name[0] === '_') continue;
      sheets[name] = Object.assign({ ims: s.pages.map(src => { const im = new Image(); im.src = src; return im; }), bm: [], job: null, size: 0 }, s);
    }
    const prepare = name => {                          // decode a whole animation into bitmaps at the current size
      const s = sheets[name]; if (!s || (s.job && s.size === res)) return s && s.job;
      const size = res, w = Math.round(dw), h = Math.round(dh); s.size = size; s.bm.forEach(b => b && b.close && b.close()); s.bm = [];
      s.job = (async () => {
        for (let p = 0; p < s.ims.length; p++) {
          const im = s.ims[p]; let page;
          try { await im.decode(); page = await createImageBitmap(im); } catch (e) { return; }   // decode the page once
          const n = Math.min(s.per, s.n - p * s.per);
          for (let g = 0; g < n; g++) {
            if (s.size !== size) { page.close(); return; }
            s.bm[p * s.per + g] = await createImageBitmap(page, (g % s.cols) * s.fw, Math.floor(g / s.cols) * s.fh, s.fw, s.fh, { resizeWidth: w, resizeHeight: h, resizeQuality: 'medium' });
          }
          page.close();
        }
      })();
      return s.job;
    };
    const KEEP = new Set(['idle', 'win', 'move', 'plant', 'dloop', 'push', 'pull']);
    const release = name => { const s = sheets[name]; if (!s || KEEP.has(name)) return; s.bm.forEach(b => b && b.close && b.close()); s.bm = []; s.job = null; s.size = 0; };
    prepare('idle').then(() => { const idle = window.requestIdleCallback || (f => setTimeout(f, 400)); idle(() => { prepare('win'); ['move', 'plant', 'dloop', 'push', 'pull'].forEach(prepare); }); });
    addEventListener('resize', () => { if (fit()) { Object.keys(sheets).forEach(n => { if (sheets[n].job) { sheets[n].job = null; prepare(n); } }); P.lastKey = null; } });
    const P = { cur: 'idle', t: 0, done: null, prev: null, fade: 0, lastKey: null, looping: false, has: n => !!sheets[n],
      // fade: false for sheets that join seamlessly (each one's first frame is the previous one's last)
      play(name, { fade = true } = {}) { return new Promise(r => { if (!sheets[name]) return r(); prepare(name); if (this.done) this.done();
        this.prev = { s: sheets[this.cur], f: Math.floor(this.t) % (sheets[this.cur] || { n: 1 }).n }; this.fade = fade ? 1 : 0; this.looping = false; this.cur = name; this.t = 0; this.done = r; }); },
      loopOn(name) { if (!sheets[name]) return; prepare(name); if (this.done) { const d = this.done; this.done = null; d(); } this.fade = 0; this.looping = true; this.cur = name; this.t = 0; },
      home() { if (this.done) { const d = this.done; this.done = null; d(); } this.fade = 0; this.looping = false; this.cur = 'idle'; this.t = 0; } };
    const draw = (s, f, a) => {
      cx.globalAlpha = a; const b = s.bm[f];
      if (b) { cx.drawImage(b, dx, dy); return; }
      const im = s.ims[Math.floor(f / s.per)], g = f % s.per;   // not prepared yet: draw straight from the sheet
      if (im && im.complete) cx.drawImage(im, (g % s.cols) * s.fw, Math.floor(g / s.cols) * s.fh, s.fw, s.fh, dx, dy, dw, dh);
    };
    gsap.ticker.add((time, dt) => {
      const s = sheets[P.cur]; if (!s || !s.ims[0].complete) return;
      P.t += dt / 1000 * (s.fps || 24) * (state.turbo ? 1.4 : 1); let f = Math.floor(P.t);
      if (f >= s.n) {
        if (P.cur === 'idle' || P.looping) { P.t %= s.n; f = Math.floor(P.t); }
        else { const d = P.done, was = P.cur, chained = KEEP.has(was); P.done = null; P.prev = { s, f: s.n - 1 }; P.fade = chained ? 0 : 1; P.cur = 'idle'; P.t = 0; f = 0; setTimeout(() => release(was), 1500); if (d) d(); return; }
      }
      const key = P.cur + f; if (key === P.lastKey && !(P.fade > 0)) return; P.lastKey = key;
      cx.clearRect(0, 0, cv.width, cv.height);
      if (P.fade > 0 && P.prev && P.prev.s) { P.fade = Math.max(0, P.fade - dt / 140); draw(s, f, 1 - P.fade * .6); draw(P.prev.s, P.prev.f, P.fade); } else draw(s, f, 1);
      cx.globalAlpha = 1;
    });
    return P;
  }
  const cap = player('cap', 'cap');
  const side = { play: () => Promise.resolve(), t: 0 };   // the sidekick is removed; her cues do nothing
  // ---- the captain on the board: every move goes through one queue so his actions never overlap ----
  const capEl = $('#cap'), FEET = (SHEETS.cap && SHEETS.cap._feet) || [.5, .95], CBOX = (SHEETS.cap && SHEETS.cap._box) || [0, 0, 1, 1];
  let capJob = Promise.resolve(), capAt = -1, homeT = 0;
  const capQueue = fn => (capJob = capJob.then(fn, fn));
  gsap.set(capEl, { transformOrigin: `${FEET[0] * 100}% ${FEET[1] * 100}%` });
  function capTarget(c) {   // transform that puts his feet on the top frame above column c, about 2.4 cells tall
    const x0 = gsap.getProperty(capEl, 'x'), y0 = gsap.getProperty(capEl, 'y'), s0 = gsap.getProperty(capEl, 'scale');
    gsap.set(capEl, { x: 0, y: 0, scale: 1 }); const r = capEl.getBoundingClientRect(), b = board.getBoundingClientRect(); gsap.set(capEl, { x: x0, y: y0, scale: s0 });
    const hx = r.left + FEET[0] * r.width, hy = r.top + FEET[1] * r.height, tall = (CBOX[3] - CBOX[1]) * r.height, cell = b.height / ROWS;
    return { x: b.left + (c + .5) / COLS * b.width - hx, y: b.top - cell * .12 - hy, scale: cell * 2.4 / tall };
  }
  function capHop(to) {     // to: a column, or -1 for his spot beside the board
    if (to === capAt) return Promise.resolve();
    const t = to < 0 ? { x: 0, y: 0, scale: 1 } : capTarget(to), d = T(8 / 24), lift = -(to < 0 ? 60 : 90);
    capAt = to; capEl.style.zIndex = to < 0 ? '' : '12';
    sfx('sfx_btn_general', .35);
    const tl = gsap.timeline();
    tl.to(capEl, { x: t.x, scale: t.scale, duration: d, ease: 'power1.inOut' }, 0)
      .to(capEl, { y: (gsap.getProperty(capEl, 'y') + t.y) / 2 + lift, duration: d / 2, ease: 'power1.out' }, 0)
      .to(capEl, { y: t.y, duration: d / 2, ease: 'power1.in' }, d / 2);
    return Promise.all([state.skip ? null : cap.play('move', { fade: false }), tl]);
  }
  function capHomeLater() { clearTimeout(homeT); homeT = setTimeout(() => capQueue(() => capHop(-1)), 140); }
  function capSnapHome() { clearTimeout(homeT); gsap.killTweensOf(capEl); gsap.set(capEl, { x: 0, y: 0, scale: 1 }); capEl.style.zIndex = ''; capAt = -1; cap.home(); }
  // drill one column down to `row` (Wild/Core target, or the bottom for Deep Core)
  async function capDrill(c, row, opts = {}) {
    if (state.skip) return;
    clearTimeout(homeT);
    await capHop(c);
    await cap.play('plant', { fade: false });
    cap.loopOn('dloop');
    const tl = bore(c, row, Object.assign({}, opts, { onHold: () => cap.loopOn('push'), onOut: () => cap.play('pull', { fade: false }) }));
    if (tl) await tl;
  }

  /* ---------- board ---------- */
  const board = $('#board'), cells = [], craterEl = [];
  let syms = [];                                     // syms[c][r] = { k, el }
  const pct = (c, r) => ({ left: (c * 100 / COLS) + '%', top: (r * 100 / ROWS) + '%' });
  for (let c = 0; c < COLS; c++) for (let r = 0; r < ROWS; r++) {
    const t = document.createElement('div'); t.className = 'tile'; Object.assign(t.style, pct(c, r)); t.innerHTML = '<i></i>'; board.appendChild(t); cells.push(t);
  }
  for (let c = 0; c < COLS; c++) for (let r = 0; r < ROWS; r++) {
    const d = document.createElement('div'); d.className = 'crater'; Object.assign(d.style, pct(c, r)); d.innerHTML = '<span class="ring"></span><b></b>'; board.appendChild(d); craterEl.push(d);
  }
  const tileAt = (c, r) => cells[c * ROWS + r];
  function makeSym(k, c, r) {
    const el = document.createElement('div'); el.className = 'sym'; Object.assign(el.style, pct(c, r));
    el.innerHTML = `<i class="b"><span class="sp"><u style="background-image:url(assets_26a5af74/anim_${FILE[k]}.webp)"></u></span><img src="${img(k)}" alt="${NAMES[k]}"><span class="gl"></span></i>`; board.appendChild(el);
    setMask(el, k); el.u = el.querySelector('.sp u'); el.ph = Math.floor(Math.random() * 36);
    tileAt(c, r).firstChild.style.backgroundImage = tileBg(k);
    return { k, el };
  }
  function setMask(el, k) { const g = el.querySelector('.gl'); g.style.webkitMaskImage = g.style.maskImage = `url(${img(k)})`; }
  function setSymImg(s, k) { s.k = k; s.el.querySelector('img').src = img(k); s.el.querySelector('.sp u').style.backgroundImage = `url(assets_26a5af74/anim_${FILE[k]}.webp)`; setMask(s.el, k); }
  function tint() { for (let c = 0; c < COLS; c++) for (let r = 0; r < ROWS; r++) { const s = syms[c] && syms[c][r]; tileAt(c, r).firstChild.style.backgroundImage = tileBg(s && s.k); } }
  let craters = new Array(COLS * ROWS).fill(0);
  function setCraters(list, pop) {
    list.forEach((v, i) => {
      const old = craters[i], d = craterEl[i]; craters[i] = v;
      d.classList.toggle('on', v >= 1); d.classList.toggle('mult', v >= 2); d.querySelector('b').textContent = v === M.VEIN ? 'MAX' : v >= 2 ? '×' + v : '';
      if (pop && v !== old && v > 0 && !state.skip) {
        gsap.fromTo(d.querySelector(v >= 2 ? 'b' : '.ring'), { scale: 2.2, rotation: -12 }, { scale: 1, rotation: 0, duration: T(.45), ease: 'back.out(3)' });
      }
    });
  }
  const center = list => { let x = 0, y = 0; for (const [c, r] of list) { x += c + .5; y += r + .5; } return [x / list.length / COLS * 100, y / list.length / ROWS * 100]; };
  function burst(cls, n, xPct, yPct, vel, ang, spread, grav, life, src) {
    if (state.skip) return;
    for (let i = 0; i < n; i++) {
      const d = document.createElement(src ? 'img' : 'i'); d.className = 'p ' + cls; if (src) d.src = src; d.style.left = xPct + '%'; d.style.top = yPct + '%'; board.appendChild(d);
      gsap.timeline({ onComplete: () => d.remove() }).set(d, { opacity: 1, scale: .5 + Math.random() * .8, xPercent: -50, yPercent: -50 })
        .to(d, { duration: life, physics2D: { velocity: vel * (.6 + Math.random() * .6), angle: ang + (Math.random() - .5) * spread, gravity: grav }, rotation: Math.random() * 360, ease: 'none' }, 0)
        .to(d, { opacity: 0, duration: life * .4 }, life * .6);
    }
  }
  function floatText(text, xPct, yPct, big) {
    if (state.skip) return;
    const d = document.createElement('div'); d.className = 'float'; d.textContent = text; d.style.left = xPct + '%'; d.style.top = yPct + '%';
    if (big) d.style.fontSize = 'calc(var(--cell) * .6)'; board.appendChild(d);
    gsap.timeline({ onComplete: () => d.remove() }).fromTo(d, { xPercent: -50, yPercent: -50, scale: .4, opacity: 0 }, { scale: 1, opacity: 1, duration: .25, ease: 'back.out(3)' })
      .to(d, { yPercent: -160, opacity: 0, duration: .9, ease: 'power1.in' }, '+=.5');
  }
  const OC = { a: '#8a5c55', b: '#3f4a5c', c: '#9c8650', d: '#a35f36', e: '#87929a', E: '#5d5a73', D: '#6a6a46', C: '#9c8650', B: '#7c4a34', A: '#6f7f78' };
  // glowing outline traced around the union of a cluster's cells
  function outline(cells, color) {
    const set = new Set(cells.map(([c, r]) => c + ',' + r)), segs = [];
    for (const [c, r] of cells) {
      if (!set.has(c + ',' + (r - 1))) segs.push(`M${c} ${r}H${c + 1}`);
      if (!set.has(c + ',' + (r + 1))) segs.push(`M${c} ${r + 1}H${c + 1}`);
      if (!set.has((c - 1) + ',' + r)) segs.push(`M${c} ${r}V${r + 1}`);
      if (!set.has((c + 1) + ',' + r)) segs.push(`M${c + 1} ${r}V${r + 1}`);
    }
    const d = segs.join(''), svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('class', 'outline'); svg.setAttribute('viewBox', `0 0 ${COLS} ${ROWS}`); svg.setAttribute('preserveAspectRatio', 'none'); svg.style.setProperty('--oc', color);
    svg.innerHTML = `<path class="base" d="${d}"/><path class="run" d="${d}"/>`; board.appendChild(svg);
    gsap.fromTo(svg, { opacity: 0 }, { opacity: 1, duration: T(.15) }); return svg;
  }
  // a winner breaks into four spinning shards
  function shatter(s, c, r) {
    if (state.skip) return;
    for (let q = 0; q < 4; q++) {
      const qx = q % 2, qy = q >> 1, d = document.createElement('div'); d.className = 'shard';
      d.style.backgroundImage = `url(${img(s.k)})`; d.style.backgroundPosition = `${qx * 100}% ${qy * 100}%`;
      d.style.left = ((c + qx * .5) / COLS * 100) + '%'; d.style.top = ((r + qy * .5) / ROWS * 100) + '%'; board.appendChild(d);
      gsap.to(d, { duration: .75, physics2D: { velocity: 260 + Math.random() * 180, angle: (qx ? -40 : -140) + (qy ? 60 : 0) + (Math.random() - .5) * 30, gravity: 1100 }, rotation: (qx ? 1 : -1) * (180 + Math.random() * 200), opacity: 0, ease: 'none', onComplete: () => d.remove() });
    }
  }
  let cascade = 0;
  function shake(power = 1) { if (state.skip) return; gsap.fromTo('#frame', { x: 0, y: 0 }, { x: 7 * power, y: 3 * power, duration: .45, ease: CustomWiggle.create('sh' + power, { wiggles: 9, type: 'easeOut' }) }); }

  // drop a full board in: survivors fall, new symbols come from above, with a squash on landing
  async function dropIn(strCols, keepMap) {
    const tl = gsap.timeline(); const next = [];
    for (let c = 0; c < COLS; c++) {
      next.push([]);
      for (let r = 0; r < ROWS; r++) {
        const k = strCols[c][r]; let s = keepMap && keepMap[c][r];
        if (s) { const from = s.r; s = s.sym; Object.assign(s.el.style, pct(c, r)); if (from !== r) tl.fromTo(s.el, { yPercent: (from - r) * 100 }, { yPercent: 0, duration: T(.32), ease: 'power2.in' }, T(c * .03)); }
        else {
          s = makeSym(k, c, r);
          const delay = T(c * .05 + (ROWS - r) * .025);
          if (keepMap) tl.call(() => burst('puff', 2, (c + .5) / COLS * 100, (r + .95) / ROWS * 100, 90, -90, 160, 120, .45), null, delay + T(.38));
          tl.fromTo(s.el, { yPercent: -(ROWS + 1) * 100 }, { yPercent: 0, duration: T(.38), ease: 'power2.in' }, delay)
            .fromTo(s.el, { scaleY: .78, scaleX: 1.15, transformOrigin: '50% 100%' }, { scaleY: 1, scaleX: 1, duration: T(.3), ease: 'elastic.out(1,.45)' }, delay + T(.38));
          if (k === 'S') tl.call(() => sfx('sfx_scatter_stop_' + Math.min(5, 1 + countOn(next, 'S')), .8), null, delay + T(.38));
        }
        next[c].push(s);
      }
      tl.call(() => sfx('sfx_reel_stop_1', .35), null, T(c * .05 + .4));
    }
    syms = next; tint();
    if (state.skip) tl.progress(1); else await tl;
  }
  const countOn = (b, k) => b.flat().filter(s => s && s.k === k).length;
  const CALL = { W: 1, S: 1, K: 1 };
  // The drill bores down the reel: the auger spins (Remotion sprite), it grinds through every symbol above the
  // target (each shakes, cracks and throws rock), drills hard into the target, the symbol bursts, it rips back out.
  function makeDrill(c) {           // the reel-wide auger, clipped by the board so it comes out of the top edge
    const d = document.createElement('div'); d.className = 'auger'; board.appendChild(d);
    d.style.left = (c * 100 / COLS) + '%'; return d;
  }
  function makeBore(c) { const g = document.createElement('div'); g.className = 'bore'; g.style.left = (c * 100 / COLS) + '%'; board.appendChild(g); return g; }
  function crack(c, r) {
    const k = document.createElement('div'); k.className = 'crack'; Object.assign(k.style, pct(c, r)); board.appendChild(k);
    gsap.fromTo(k, { opacity: 1, scale: .6 }, { scale: 1, duration: .12, ease: 'power2.out' });
    gsap.to(k, { opacity: 0, duration: .5, delay: .5, onComplete: () => k.remove() });
  }
  function rubble(x, y, n) { burst('rock', n, x, y, 420, -90, 220, 900, .8); burst('spark', n, x, y, 380, -90, 180, 600, .45); burst('puff', 2, x, y + 3, 150, -90, 140, 260, .7); }
  // Bore a column down to `row`: the auger spins in from the top, churns each symbol it passes, drills the
  // target hard, then rips back out. `full` bores to the bottom (Deep Core) and keeps the glowing shaft.
  // ---- Wild burst ----
  const WCRACKS = ['M50 6 L47 22 L54 34 L49 50', 'M47 22 L33 30 L26 44', 'M54 34 L68 40 L74 56', 'M49 50 L40 62 L38 78', 'M49 50 L60 64 L64 82', 'M33 30 L22 28', 'M68 40 L80 36', 'M40 62 L28 70', 'M60 64 L72 72'];
  function wildCracks(c, r, dur) {   // cracks spreading from the drill tip at the top of the cell
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); svg.setAttribute('class', 'wcrack'); svg.setAttribute('viewBox', '0 0 100 100');
    Object.assign(svg.style, pct(c, r)); svg.innerHTML = WCRACKS.map(d => `<path d="${d}"/>`).join(''); board.appendChild(svg);
    [...svg.children].forEach((p, i) => { const L = p.getTotalLength(); p.style.strokeDasharray = L; gsap.fromTo(p, { strokeDashoffset: L }, { strokeDashoffset: 0, duration: dur * .55, delay: dur * .45 * i / WCRACKS.length, ease: 'power1.out' }); });
    return svg;
  }
  function wildBurst(s, c, r, crackEl) {
    const x = (c + .5) / COLS * 100, y = (r + .5) / ROWS * 100, k = state.turbo ? .65 : 1, src = s.el.querySelector('img').src;
    s.el.style.visibility = 'hidden'; if (crackEl) crackEl.remove();
    // the shell splits from the centre into seven chunky wedges of the Wild's own art
    const N = 7, a0 = Math.random() * 360;
    for (let i = 0; i < N; i++) {
      const A = (a0 + i * 360 / N) * Math.PI / 180, B = (a0 + (i + 1) * 360 / N) * Math.PI / 180, M = (A + B) / 2, R = 80;
      const pt = a => `${50 + Math.cos(a) * R}% ${50 + Math.sin(a) * R}%`;
      const p = document.createElement('div'); p.className = 'wpiece'; Object.assign(p.style, pct(c, r));
      p.style.backgroundImage = `url(${src})`; p.style.clipPath = `polygon(50% 50%, ${pt(A)}, ${pt(M)}, ${pt(B)})`; board.appendChild(p);
      gsap.timeline({ onComplete: () => p.remove() })
        .to(p, { duration: .55 * k, physics2D: { velocity: 330 + Math.random() * 120, angle: M * 180 / Math.PI, gravity: 1100 }, rotation: (Math.random() < .5 ? -1 : 1) * (120 + Math.random() * 140), ease: 'none' }, 0)
        .to(p, { opacity: 0, duration: .2 * k }, .35 * k);
    }
    burst('rock', 9, x, y, 380, -90, 360, 900, .55 * k); burst('puff', 6, x, y + 2, 120, -90, 360, 160, .6 * k);
    shake(1.7); sfx('sfx_ore_crack', 1); sfx('sfx_multiplier_explosion_b', .55);
    // treasure inside: a dark rock core with faded-mustard ore veins
    const core = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); core.setAttribute('class', 'wcore'); core.setAttribute('viewBox', '0 0 100 100'); Object.assign(core.style, pct(c, r));
    core.innerHTML = '<ellipse cx="50" cy="54" rx="30" ry="24" fill="#3a3734" stroke="#26262a" stroke-width="4"/><path d="M28 52 L40 46 L50 56 L62 44 L72 50" fill="none" stroke="#c9a64a" stroke-width="6" stroke-linejoin="round"/><path d="M38 64 L48 60 L58 66" fill="none" stroke="#9c8650" stroke-width="4"/><circle cx="44" cy="48" r="4" fill="#d0b25c"/><circle cx="60" cy="60" r="3" fill="#d0b25c"/>';
    board.appendChild(core);
    gsap.timeline({ onComplete: () => core.remove() })
      .fromTo(core, { scale: .3, opacity: 0 }, { scale: 1, opacity: 1, duration: .12 * k, ease: 'back.out(2.5)' })
      .to(core, { opacity: 0, scale: .85, duration: .15 * k }, `+=${.16 * k}`);
    // the Wild settles back into its clean cell (it still counts for wins)
    gsap.delayedCall(.42 * k, () => { s.el.style.visibility = ''; gsap.fromTo(s.el, { scale: .55, opacity: 0 }, { scale: 1, opacity: 1, duration: .22 * k, ease: 'back.out(2.2)', clearProps: 'opacity' }); });
  }
  function bore(c, row, { big = false, full = false, label = null, onHold = null, onOut = null, wild = false } = {}) {
    if (state.skip) return null;
    const d = makeDrill(c), g = makeBore(c), x = (c + .5) / COLS * 100, cell = board.clientHeight / ROWS, h = d.offsetHeight;
    const tipAt = r => (r + .62) * cell - h * .99;
    const s = syms[c] && syms[c][row];
    sfx('sfx_rumble', .75);
    const tl = gsap.timeline({ onComplete: () => d.remove() });
    const jit = { kill() {} };
    let side = 1;   // chips thrown out alternately left and right from the tip, the way a real bit ejects them
    const dust = setInterval(() => { side = -side; const ty = Math.max(2, (gsap.getProperty(d, 'y') + h * .985) / board.clientHeight * 100);
      burst('rock', 2, x, ty, 340, -90 + side * 55, 30, 900, .65); burst('spark', 1, x, ty, 300, -90 - side * 40, 50, 500, .35); }, 55);
    tl.fromTo(d, { y: -h }, { y: tipAt(-0.5), duration: .16, ease: 'power2.in' });
    for (let r = 0; r <= row; r++) {
      tl.to(d, { y: tipAt(r), duration: r === row && !full ? .16 : .12, ease: 'none', onUpdate: () => { g.style.height = Math.max(0, gsap.getProperty(d, 'y') + h * .97) + 'px'; } })
        .call(() => {
          const t = syms[c] && syms[c][r]; crack(c, r); rubble(x, (r + .5) / ROWS * 100, r === row ? 6 : 3);
          sfx(r === row ? 'sfx_ore_crack' : 'sfx_cascade', r === row ? .9 : .35, 1 + r * .05);
          if (t) gsap.fromTo(t.el.querySelector('i.b'), { rotation: -12, scale: .86 }, { rotation: 0, scale: 1, duration: .35, ease: 'elastic.out(1,.4)' });
        });
    }
    const hold = big ? .7 : .5;
    let cracks = null;
    tl.call(() => { if (onHold) onHold(); shake(big ? 1.5 : 1);
      if (s && wild) {   // build-up: cracks spread and the shake grows harder until it bursts
        cracks = wildCracks(c, row, hold);
        const sh = { a: 1 }; gsap.to(sh, { a: 6, duration: hold, ease: 'power2.in', onUpdate: () => gsap.set(s.el, { x: (Math.random() * 2 - 1) * sh.a, rotation: (Math.random() * 2 - 1) * sh.a * .6 }), onComplete: () => gsap.set(s.el, { x: 0, rotation: 0 }) });
      } else if (s) gsap.fromTo(s.el, { x: -3 }, { x: 3, duration: .035, repeat: Math.round(hold / .035), yoyo: true, clearProps: 'x' }); })
      .to(d, { y: '+=' + cell * .14, duration: hold, ease: 'power1.inOut' });
    tl.call(() => {
      clearInterval(dust); jit.kill(); if (onOut) onOut(); sfx('sfx_multiplier_explosion_b', .8); shake(big ? 1.8 : 1.2);
      if (s && wild && !full) wildBurst(s, c, row, cracks);
      else { burst('spark', 18, x, (row + .5) / ROWS * 100, 520, -90, 360, 400, .7);
        if (s && !full) gsap.fromTo(s.el, { scale: 1.45, filter: 'brightness(2)' }, { scale: 1, filter: 'brightness(1)', duration: .45, ease: 'back.out(3)', clearProps: 'filter' }); }
      if (label) {
        const m = document.createElement('div'); m.className = 'boremult'; m.textContent = label; m.style.left = x + '%'; m.style.top = '8%'; board.appendChild(m);
        gsap.timeline({ onComplete: () => m.remove() }).fromTo(m, { xPercent: -50, scale: 0, rotation: -15 }, { scale: 1, rotation: 0, duration: .35, ease: 'back.out(3)' }).to(m, { opacity: 0, y: -20, duration: .4 }, '+=.9');
      }
    }).to(d, { y: -h * 1.02, duration: .24, ease: 'power3.in', onUpdate: () => { g.style.height = Math.max(0, gsap.getProperty(d, 'y') + h * .97) + 'px'; } })
      .call(() => gsap.to(g, { opacity: 0, duration: full ? .9 : .3, delay: full ? .35 : 0, onComplete: () => g.remove() }), null, '<');   // fades on its own; he moves on
    return tl;
  }
  function drillInto(c, r, big) { return bore(c, r, { big }); }
  // Anticipation: the auger spins in at the top of the slowing reel and grinds until it stops.
  let activeGrind = null;
  function grind(c) {
    if (activeGrind) activeGrind();   // finish the previous reel's grind first, in order
    let stopped = false, fxStop = null; clearTimeout(homeT);
    capQueue(async () => { await capHop(c); if (stopped) return; await cap.play('plant', { fade: false }); if (stopped) return; cap.loopOn('dloop'); fxStop = grindFx(c); });
    const stop = () => { if (stopped) return; stopped = true; if (activeGrind === stop) activeGrind = null;
      capQueue(async () => { if (fxStop) fxStop(); if (capAt === c) await cap.play('pull', { fade: false }); capHomeLater(); }); };
    activeGrind = stop; return stop;
  }
  function grindFx(c) {
    const d = makeDrill(c), x = (c + .5) / COLS * 100, h = d.offsetHeight, cell = board.clientHeight / ROWS;
    const tl = gsap.timeline();
    tl.fromTo(d, { y: -h }, { y: cell * .5 - h, duration: .25, ease: 'power3.in' })
      .to(d, { y: '+=' + cell * .12, duration: 1.2, ease: 'sine.inOut', yoyo: true, repeat: -1 });
    const sp = setInterval(() => rubble(x, 8, 2), 110);
    return () => { clearInterval(sp); tl.kill(); gsap.to(d, { y: -h * 1.02, duration: .2, ease: 'power2.in', onComplete: () => d.remove() }); };
  }
  function callout(text, c, r, color) {
    if (state.skip) return;
    const d = document.createElement('div'); d.className = 'callout'; d.style.left = ((c + .5) / COLS * 100) + '%'; d.style.top = ((r + .15) / ROWS * 100) + '%';
    d.innerHTML = `<i style="background:${color}"></i><b>${text}</b>`; board.appendChild(d);
    gsap.timeline({ onComplete: () => d.remove() })
      .fromTo(d, { xPercent: -50, yPercent: -50, scale: 0, rotation: -20 }, { scale: 1, rotation: -6, duration: .28, ease: 'back.out(3)' })
      .to(d.firstChild, { rotation: 25, duration: .9, ease: 'none' }, 0)
      .to(d, { scale: 1.12, duration: .12, yoyo: true, repeat: 1 }, .3)
      .to(d, { scale: .4, opacity: 0, yPercent: -120, duration: .3, ease: 'power2.in' }, .95);
  }
  // Reels: every column becomes a blurred strip (new symbols on top, filler, old symbols at the bottom)
  // that spins down and stops left to right with a bounce. Two vaults or two cores showing slow the rest down.
  const FILL = ['a', 'b', 'c', 'd', 'e', 'E', 'D', 'C', 'B', 'A'];
  async function spinReels(cols) {
    document.body.classList.add('spinning');
    cols = cols.map(col => Array.from(col));      // book columns are strings like 'aabSc'
    board.querySelectorAll('.strip').forEach(x => x.remove());
    const old = syms; syms = [];
    if (state.skip) { old.flat().forEach(x => x && x.el.remove()); tint(); return dropIn(cols); }
    const cell = board.clientHeight / ROWS, strips = [], tl = gsap.timeline();
    let t = .62, vaults = 0, cores = 0, hot = false;
    sfx('sfx_btn_spin', .4);
    CustomEase.create('reelStop', 'M0,0 C0.333,0.666 0.6,1.055 0.76,1.045 0.88,1.035 0.94,1 1,1');  // starts at full speed, overshoots, settles
    const SPEED = 26, TA = .2, TD = .5, KICK = .1;     // cells/s at full speed, spin-up, slow-down, pull-back (s)
    for (let c = 0; c < COLS; c++) {
      if (hot) t += .9;                                 // anticipation: this reel keeps spinning
      const anticip = hot, dur = t - c * .05;
      const v = SPEED * cell, run = Math.max(.05, dur - KICK - TA - TD), N = Math.max(6, Math.round((v * (TA / 2 + run + TD / 2)) / cell) - ROWS), st = document.createElement('div'); st.className = 'strip'; st.style.left = (c * 100 / COLS) + '%';
      const oldCol = (old[c] || []).map(x => x ? x.k : 'a');
      const ks = [...cols[c], ...Array.from({ length: N }, () => FILL[Math.floor(Math.random() * FILL.length)]), ...(oldCol.length ? oldCol : cols[c])];
      st.innerHTML = ks.map((k, i) => `<img src="${img(k)}" alt=""${i >= ROWS && i < ROWS + N ? ' class="bl"' : ''}>`).join('');
      board.appendChild(st); strips.push(st);
      (old[c] || []).forEach(x => x && x.el.remove());
      const start = -(ROWS + N) * cell;
      const D = -start - cell * .25, d1 = v * TA / 2, d3 = v * TD / 2, d2 = Math.max(0, D - d1 - d3), t0 = c * .05;
      tl.set(st, { y: start, force3D: true }, 0)
        .to(st, { y: start - cell * .25, duration: KICK, ease: 'power1.out' }, t0)
        .to(st, { y: start - cell * .25 + d1, duration: TA, ease: 'power2.in' }, t0 + KICK)
        .to(st, { y: -d3, duration: d2 / v, ease: 'none' }, t0 + KICK + TA)
        .to(st, { y: 0, duration: TD, ease: 'reelStop' }, t0 + KICK + TA + d2 / v)
      const land = t0 + KICK + TA + d2 / v + TD * .42;
      tl.call(() => { st.querySelectorAll('.bl').forEach(i => i.classList.remove('bl')); sfx('sfx_reel_stop_1', .45); st.classList.remove('hot'); }, null, land - .06)
        .fromTo(st, { scaleY: 1 }, { scaleY: .965, transformOrigin: '50% 100%', duration: .07, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, land);
      let stopGrind = null;
      if (anticip) tl.call(() => { st.classList.add('hot'); sfx('sfx_anticipation', .5); stopGrind = grind(c); }, null, Math.max(0, land - 1.1));
      if (anticip) tl.call(() => { if (stopGrind) stopGrind(); }, null, land);
      vaults += cols[c].filter(k => k === 'S').length; cores += cols[c].filter(k => k === 'K').length;
      for (let r = 0; r < ROWS; r++) { const k = cols[c][r]; if (CALL[k]) tl.call(() => {
        sfx(k === 'S' ? 'sfx_scatter_stop_' + Math.min(5, vaults) : 'sfx_multiplier_landing', .75);
        if (k === 'S') { const im = st.children[r]; gsap.fromTo(im, { scale: 1.45 }, { scale: 1, duration: .45, ease: 'elastic.out(1,.4)' }); burst('spark', 14, (c + .5) / COLS * 100, (r + .5) / ROWS * 100, 380, -90, 360, 300, .7); }
      }, null, land); }
      hot = c < COLS - 1 && (vaults >= 3 || cores >= 2);
      t += .14;
    }
    await tl;
    strips.forEach(st => st.remove());
    for (let c = 0; c < COLS; c++) { syms.push([]); for (let r = 0; r < ROWS; r++) syms[c].push(makeSym(cols[c][r], c, r)); }
    tint(); document.body.classList.remove('spinning');
    const hits = []; cols.forEach((col, c) => col.forEach((k, r) => { if (k === 'W' || k === 'K') hits.push([c, r, k === 'K']); }));
    if (hits.length && !state.skip) await capQueue(async () => { for (const [c, r, big] of hits) await capDrill(c, r, { big, wild: !big }); await capHop(-1); });
    if (state.skip) capSnapHome();
  }
  // Idle life on the board: random glints across symbols and the odd wiggle or hop
  const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
  setInterval(() => {
    if (REDUCED || document.hidden || state.skip || !syms.length) return;
    for (let n = 0; n < 2; n++) {
      const c = Math.floor(Math.random() * COLS), r = Math.floor(Math.random() * ROWS), x = syms[c] && syms[c][r];
      if (!x || !x.el.isConnected) continue;
      const roll = Math.random(), special = 'WSKAB'.includes(x.k);
      if (roll < (special ? .8 : .55)) gsap.fromTo(x.el.querySelector('.gl'), { backgroundPosition: '160% 0' }, { backgroundPosition: '-60% 0', duration: .75, ease: 'power1.inOut' });
      else if (roll < .8) gsap.fromTo(x.el.querySelector('i.b'), { rotation: 0 }, { rotation: 7, duration: .7, ease: CustomWiggle.create('idleW', { wiggles: 5, type: 'easeOut' }) });
      else gsap.fromTo(x.el.querySelector('i.b'), { y: 0 }, { y: -cellPx() * .12, duration: .18, yoyo: true, repeat: 1, ease: 'power2.out' });
    }
  }, 650);
  const cellPx = () => board.clientHeight / ROWS;
  // Symbol idle loops (Blender strips, 36 frames): stepped from the game clock at 24 fps to exact whole frames.
  let symT = 0, symF = -1;
  gsap.ticker.add((t, dt) => {
    if (REDUCED || document.body.classList.contains('spinning')) return;
    symT += dt / 1000 * 24; const f = Math.floor(symT) % 36; if (f === symF) return; symF = f;
    for (const col of syms) for (const x of col || []) if (x && x.el.u) x.el.u.style.transform = `translateX(${-((f + x.el.ph) % 36) * 100 / 36}%)`;
  });
  async function clearBoard() {
    const all = syms.flat().filter(Boolean); syms = []; tint();
    if (!all.length) return;
    if (state.skip) { all.forEach(s => s.el.remove()); return; }
    await gsap.to(all.map(s => s.el), { yPercent: (ROWS + 1) * 100, duration: T(.3), ease: 'power2.in', stagger: { each: T(.006), from: 'end' }, onComplete: () => all.forEach(s => s.el.remove()) });
  }

  /* ---------- HUD ---------- */
  let winShown = 0;
  let winTw = null, winShownLive = 0;
  function setWin(v, roll) {
    const el = $('#win');
    if (!roll || state.skip) { if (winTw) winTw.kill(); winShown = winShownLive = v; el.textContent = money(v); return; }
    if (winTw) winTw.kill();
    const o = { v: winShownLive }; if (v > winShown) gsap.fromTo(el, { scale: 1.3 }, { scale: 1, duration: T(.35), ease: 'back.out(3)' }); winShown = v;
    winTw = gsap.to(o, { v, duration: T(.5), ease: 'power1.out', onUpdate: () => { winShownLive = o.v; el.textContent = money(Math.round(o.v * 100) / 100); }, onComplete: () => { winShownLive = v; el.textContent = money(v); } });
  }
  let toastT;
  function toast(msg) { const t = $('#toast'); t.textContent = sw(msg); t.hidden = false; clearTimeout(toastT); toastT = setTimeout(() => t.hidden = true, 3200); }
  function updateUI() {
    const b = bet(), B = state.bonus;
    $('#balance').textContent = REPLAY ? '–' : money(state.balance);
    $('#bet').textContent = money(b * (state.ante && !B ? MODES.core_chance.cost : 1));
    for (const [id, k] of [['#priceCrater', 'crater'], ['#priceCore', 'core'], ['#priceOverdrive', 'overdrive'], ['#priceWheel', 'wheel'], ['#priceAll', 'allornothing']]) $(id).textContent = money(b * MODES[k].cost);
    const locked = state.busy || !!B || state.blocked || REPLAY;
    $('#betDown').disabled = locked || state.betIdx === 0; $('#betUp').disabled = locked || state.betIdx === state.bets.length - 1;
    $('#spin').disabled = state.blocked || REPLAY; $('#spin').classList.toggle('go', state.busy);
    $('#spin').textContent = state.busy ? 'SKIP' : 'SPIN'; $('#spin').setAttribute('aria-label', state.busy ? 'Skip animations' : 'Spin');
    $('#ante').checked = state.ante; $('#ante').disabled = locked;
    $('#buyOpen').disabled = locked || state.ante;
    document.querySelectorAll('[data-buy]').forEach(btn => btn.disabled = state.balance < b * MODES[btn.dataset.buy].cost);
    $('#turbo').classList.toggle('on', state.turbo); $('#turbo').setAttribute('aria-pressed', state.turbo);
    $('#sound').classList.toggle('on', state.sound); $('#sound').setAttribute('aria-pressed', state.sound);
    const a = $('#auto'); a.classList.toggle('on', state.auto > 0); a.textContent = state.auto > 0 ? `STOP ${state.auto}` : 'AUTO';
    a.disabled = (!!B && state.auto === 0) || state.blocked || REPLAY;
    $('#status').hidden = !B;
    if (B) { $('#stName').textContent = B.kind === 'core' ? 'Deep Core Bonus' : 'Crater Bonus'; $('#stLeft').textContent = B.left; $('#stTotal').textContent = money(x100(B.total, B.bet)); }
    document.body.classList.toggle('bonus', !!B);
  }
  function applyWording() {
    if (state.social) {
      const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let n = walk.nextNode(); n; n = walk.nextNode()) { if (n.parentElement && n.parentElement.closest('script, style')) continue; const t = sw(n.nodeValue); if (t !== n.nodeValue) n.nodeValue = t; }
      document.querySelectorAll('[aria-label],[title]').forEach(el => { ['aria-label', 'title'].forEach(a => { if (el.hasAttribute(a)) el.setAttribute(a, sw(el.getAttribute(a))); }); });
    }
    $('#turbo').hidden = state.noTurbo; $('#demoNote').hidden = LIVE || REPLAY;
  }
  function buildInfo() {
    const b = bet(), heads = ['5', '6', '7', '8', '9', '10', '11', '12-14', '15+'];
    const rows = [`<thead><tr><th>Symbol</th>${heads.map(h => `<th>${h}</th>`).join('')}</tr></thead><tbody>`];
    for (const k of ['A', 'B', 'C', 'D', 'E', 'e', 'd', 'c', 'b', 'a'])
      rows.push(`<tr><td><span class="who"><img src="${img(k)}" alt="">${NAMES[k]}</span></td>${PAY[k].map(p => `<td>${money(x100(Math.round(p * M.TUNE.payScale), b))}</td>`).join('')}</tr>`);
    $('#paytable').innerHTML = rows.join('') + '</tbody>';
    $('#modeTable').innerHTML = Object.entries(MODES).map(([k, m]) => `<tr><td>${sw(m.label)}</td><td>${m.cost}×</td><td>${money(b * m.cost)}</td><td>${(window.MM_RTP && window.MM_RTP[k]) || '96.1%'}</td></tr>`).join('');
  }

  /* ---------- overlays ---------- */
  function overlay({ title, amt = '', text = '', imgSrc = '', btn = 'Continue', auto = 0 }) {
    title = sw(title); text = sw(text); btn = sw(btn);
    if ((REPLAY || state.skip || state.auto) && !auto) auto = state.skip ? 400 : 2500;
    return new Promise(resolve => {
      const ov = $('#overlay');
      $('#ov').innerHTML = (imgSrc ? `<img src="${imgSrc}" alt="">` : '') + `<div class="big">${title}</div>` + (amt ? `<div class="amt">${amt}</div>` : '') + (text ? `<p>${text}</p>` : '') + `<button type="button">${btn}</button>`;
      ov.hidden = false; gsap.fromTo('#ov', { scale: .6, opacity: 0 }, { scale: 1, opacity: 1, duration: .35, ease: 'back.out(2)' });
      $('#ov button').focus({ preventScroll: true });
      let done = false, t;
      const finish = () => { if (done) return; done = true; clearTimeout(t); ov.hidden = true; ov.onclick = null; resolve(); };
      ov.onclick = finish; if (auto) t = setTimeout(finish, auto);
    });
  }
  async function countUp(amount, opts) {
    const p = overlay(Object.assign({ amt: money(0) }, opts)), el = $('#ov .amt'), o = { v: 0 };
    const tw = gsap.to(o, { v: amount, duration: state.skip ? 0 : Math.min(6, 1.5 + amount / bet() / 40), ease: 'power2.out', onUpdate: () => { el.textContent = money(Math.round(o.v * 100) / 100); }, onComplete: () => { el.textContent = money(amount); } });
    $('#overlay').addEventListener('click', () => tw.progress(1), { once: true });
    await p; tw.progress(1);
  }
  const TIERS = [[20, 'BIG STRIKE'], [50, 'MEGA STRIKE'], [100, 'EPIC HAUL'], [250, 'LEGENDARY LODE']];
  const TTL = { 'BIG STRIKE': 'big', 'MEGA STRIKE': 'mega', 'EPIC HAUL': 'epic', 'LEGENDARY LODE': 'legend', 'TOTAL HAUL': 'total', 'MAX WIN': 'max', 'CRATER BONUS': 'crater', 'DEEP CORE BONUS': 'core', 'NO WIN': 'nowin' };
  function setTitle(el, art, title) { const k = TTL[title]; art.hidden = !k; el.hidden = !!k; if (k) { art.src = `assets_26a5af74/ttl_${k}.webp`; art.alt = title; } el.textContent = sw(title); }
  // amounts drawn with the gold glyph images (digits, point, comma); anything else falls back to text
  const GLY = { '.': 'dot', ',': 'comma' };
  // Win amounts drawn with the gold glyph images. Each character keeps its own slot (digits share one fixed
  // width, the point and comma a narrow one), and only changed characters are swapped, so the number never
  // jitters or flashes while it counts.
  function glyphs(el, str) {
    const chars = [...str];
    while (el.children.length > chars.length) el.lastChild.remove();
    chars.forEach((ch, i) => {
      const kind = /[0-9]/.test(ch) ? 'gd' : GLY[ch] ? 'gp' : 'gt';   // unique class names (plain .p is the particle class)
      let k = el.children[i];
      if (!k || k.dataset.kind !== kind) {
        const n = document.createElement(kind === 'gt' ? 'span' : 'img'); n.dataset.kind = kind; n.className = kind; if (kind !== 'gt') n.alt = '';
        if (k) el.replaceChild(n, k); else el.appendChild(n); k = n;
      }
      if (k.dataset.ch === ch) return;
      k.dataset.ch = ch;
      if (kind === 'gt') k.textContent = ch; else k.src = `assets_26a5af74/dig_${kind === 'gd' ? ch : GLY[ch]}.webp`;
    });
    el.setAttribute('aria-label', str);
  }
  function winTitle(x) { let t = TIERS[0][1]; for (const [m, n] of TIERS) if (x >= m) t = n; return t; }
  // Full-screen celebration. Tap once to jump to the end, again to collect.
  function celebrate({ title, amount = null, sub = '', icon = '', btn = 'Collect', tiers = false, auto = 0, rain = 1, rows = null }) {
    const c = $('#cel'), b = bet(), stage = c.querySelector('.stage'), ttl = c.querySelector('.ttl'), art = c.querySelector('.ttlart'), amt = c.querySelector('.amt'), shower = c.querySelector('.shower');
    if ((REPLAY || state.skip || state.auto) && !auto) auto = state.skip ? 400 : 3200;
    c.className = ''; c.hidden = false; shower.innerHTML = '';
    const ic = c.querySelector('.icon'); ic.hidden = !icon; if (icon) ic.src = icon;
    setTitle(ttl, art, title); c.querySelector('.sub').textContent = sw(sub); c.querySelector('button').textContent = sw(btn); c.querySelector('.tap').textContent = sw(btn === 'Collect' ? 'TAP TO CONTINUE' : 'TAP TO ' + btn.toUpperCase());
    amt.hidden = amount === null && !rows; if (amount !== null) glyphs(amt, money(0)); else if (rows) glyphs(amt, `0/${rows.total}`); else { amt.innerHTML = ''; amt.removeAttribute('aria-label'); }
    const tl = gsap.timeline();
    tl.fromTo(c, { opacity: 0 }, { opacity: 1, duration: .25 })
      .fromTo(c.querySelector('.plate'), { scale: 2.4, rotation: -8, opacity: 0 }, { scale: 1, rotation: 0, opacity: 1, duration: .45, ease: 'back.out(2.2)' }, .05)
      .call(() => { shake(1.6); sfx('sfx_multiplier_explosion_b', .9); }, null, .38);
    if (icon) tl.fromTo(ic, { scale: 0, rotation: -200 }, { scale: 1, rotation: 0, duration: .7, ease: 'back.out(1.8)' }, .1).to(ic, { y: -8, duration: .9, yoyo: true, repeat: -1, ease: 'sine.inOut' });
    // gems and coins rain down for as long as the screen is up
    const kinds = ['E', 'C', 'a', 'b', 'e', 'A', 'D'], drop = () => {
      if (shower.childElementCount > 70 * rain) return;
      const g = document.createElement('img'); g.src = img(kinds[Math.floor(Math.random() * kinds.length)]); shower.appendChild(g);
      const x0 = 50 + (Math.random() - .5) * 30;
      gsap.fromTo(g, { left: x0 + '%', top: '42%', xPercent: -50, scale: .4 + Math.random() * .6, rotation: Math.random() * 360 },
        { duration: 2.2 + Math.random() * .8, physics2D: { velocity: 700 + Math.random() * 500, angle: -90 + (Math.random() - .5) * 110, gravity: 1300 }, rotation: '+=' + (Math.random() * 720 - 360), ease: 'none', onComplete: () => g.remove() });
    };
    const rainT = setInterval(() => { for (let i = 0; i < 3 * rain; i++) drop(); }, 110);
    let count = null, tier = -1;
    if (rows) {
      tl.fromTo(c.querySelector('.plate'), { rotation: -9 }, { rotation: 0, duration: 1, ease: CustomWiggle.create('lossW', { wiggles: 6, type: 'easeOut' }) }, .5);
      const o = { n: 0 }; let shown = 0;
      count = gsap.to(o, { n: rows.got, duration: state.skip ? 0 : .3 + rows.got * .32, ease: 'none', delay: .8,
        onUpdate: () => { const n = Math.floor(o.n); if (n !== shown) { shown = n; glyphs(amt, `${n}/${rows.total}`); gsap.fromTo(amt, { scale: 1.18 }, { scale: 1, duration: .22, ease: 'back.out(3)' }); sfx('sfx_cascade', .45, 1 + n * .08); } },
        onComplete: () => { glyphs(amt, `${rows.got}/${rows.total}`); sfx('sfx_ore_crack', .9); shake(1.4);
          gsap.fromTo(amt, { x: -10, rotation: -4 }, { x: 0, rotation: 0, duration: .6, ease: CustomWiggle.create('crackW', { wiggles: 7, type: 'easeOut' }) }); } });
    }
    const setTier = i => {
      if (i <= tier) return; tier = i; c.className = 't' + i; setTitle(ttl, art, TIERS[i][1]);
      gsap.fromTo(c.querySelector('.plate'), { scale: 1.9, rotation: -6 }, { scale: 1, rotation: 0, duration: .45, ease: 'back.out(3)' }); if (i) gsap.fromTo(amt, { scale: 1.12 }, { scale: 1, duration: .3, ease: 'back.out(2)' }); shake(1 + i * .4);
      sfx('sfx_multiplier_landing', .9); for (let k = 0; k < 14; k++) drop(); if (i) side.play('win');
    };
    if (amount !== null) {
      const x = amount / b, reach = tiers ? TIERS.filter(([m]) => x >= m).length : 1;
      const o = { v: 0 }, dur = state.skip ? 0 : Math.min(9, 1.6 + reach * 1.9); let lastTick = 0;
      if (tiers) setTier(0);
      count = gsap.to(o, { v: amount, duration: dur, ease: 'power1.inOut', delay: .35,
        onUpdate: () => { const t = money(Math.round(o.v * 100) / 100); if (t !== amt.getAttribute('aria-label')) glyphs(amt, t);
          const now = performance.now(); if (!state.skip && now - lastTick > 70) { lastTick = now; sfx('sfx_btn_general', .16, 1 + o.v / amount * .5); } if (tiers) TIERS.forEach(([m], i) => { if (o.v / b >= m) setTier(i); });
        },
        onComplete: () => { glyphs(amt, money(amount)); gsap.fromTo(amt, { scale: 1.25 }, { scale: 1, duration: .45, ease: 'back.out(3)' }); sfx('sfx_scatter_win_v2', .8); } });
    }
    return new Promise(resolve => {
      let done = false, t;
      const finish = () => {
        if (done) return;
        if (count && count.progress() < 1) { count.progress(1); return; }          // first tap: skip to the total
        done = true; clearTimeout(t); clearInterval(rainT); c.onclick = null;
        gsap.to(c, { opacity: 0, duration: .25, onComplete: () => { c.hidden = true; gsap.killTweensOf(ic); shower.innerHTML = ''; resolve(); } });
      };
      c.onclick = finish; c.querySelector('button').focus({ preventScroll: true });
      if (auto) t = setTimeout(() => { if (count) count.progress(1); finish(); }, auto + (count ? count.duration() * 1000 : 0));
    });
  }
  function flash() { const f = $('#flash'); f.hidden = false; gsap.fromTo(f, { opacity: .4 }, { opacity: 0, duration: .5, ease: 'power2.out', onComplete: () => f.hidden = true }); }
  async function bigWin(total, b) {
    sfx('bgm_win', .6); sfx('sfx_bigwin_coinloop', .6);
    cap.play('bigwin'); side.play('wow');
    await celebrate({ title: winTitle(total / b), amount: total, sub: `${Math.round(total / b * 10) / 10}× your bet`, tiers: true });
  }
  async function wheelSpin(prize) {
    // the wheel art: slices of 36°, clockwise from the top: none, crater, crater, none, core, none, crater, none, none, none (as drawn)
    const SL = { none: [0, 3, 5, 7, 8, 9], crater: [1, 2, 6], core: [4] };
    const pick = SL[prize][Math.floor(Math.random() * SL[prize].length)];
    const label = { none: 'NO BONUS', crater: 'CRATER BONUS', core: 'DEEP CORE BONUS' }[prize];
    const p = overlay({ title: 'VAULT WHEEL', text: 'The wheel is spinning…', btn: 'Continue', auto: state.skip ? 300 : 0 });
    $('#ov .big').insertAdjacentHTML('afterend', '<div id="wheelBox"><img class="ptr" src="assets_26a5af74/ui_wheel_ptr.webp" alt=""><img class="wh" src="assets_26a5af74/ui_wheel.webp" alt="Vault Wheel"></div>');
    const wh = $('#wheelBox .wh'), end = 360 * 6 - (pick * 36 + 18) + (Math.random() - .5) * 20;
    sfx('sfx_anticipation', .6);
    await gsap.fromTo(wh, { rotation: 0 }, { rotation: end, duration: state.skip ? 0 : 4.2, ease: 'power3.out' });
    $('#ov p').textContent = prize === 'none' ? 'No bonus this time.' : 'You won the ' + label.toLowerCase().replace(/(^|\s)\w/g, m => m.toUpperCase()) + '!';
    sfx(prize === 'none' ? 'sfx_btn_general' : 'sfx_scatter_win_v2', .8);
    await p;
  }
  async function giantDrill(e) {
    // All or Nothing: the captain drills every column to the depth this round reaches. Through all 6 rows pays
    // 10,000x; anything less hits bedrock and pays nothing. (Outcome comes from the book; this only shows it.)
    const rows = e.covered ? ROWS : e.stopRow;
    const lose = () => celebrate({ title: 'NO WIN', rows: { got: rows, total: ROWS }, sub: 'Bedrock reached · drill all 6 rows to win 10,000×', btn: 'Continue', rain: 0 });
    if (state.skip) { capSnapHome(); if (!e.covered) await lose(); return; }
    sfx('sfx_rumble', .9);
    await capQueue(async () => {
      for (let c = 0; c < COLS; c++) {
        if (rows > 0) await capDrill(c, rows - 1, { full: rows >= ROWS, big: c === COLS - 1 && e.covered });
        else { await capHop(c); await cap.play('plant', { fade: false }); cap.loopOn('dloop'); const stop = grindFx(c); await wait(.7); stop(); await cap.play('pull', { fade: false }); }
        if (!e.covered && c === COLS - 1) { sfx('sfx_btn_general', .6); shake(.8); }
      }
      await capHop(-1);
    });
    if (e.covered) { sfx('sfx_thunder', 1); shake(2.5); burst('gem', 30, 50, 50, 600, -90, 300, 700, 1.8, img('E')); await wait(.8); }
    else await lose();
  }

  /* ---------- round playback ---------- */
  async function playRound(events, b) {
    let spinWin = 0, reacted = false;
    for (const e of events) {
      const B = state.bonus;
      switch (e.type) {
        case 'reveal': {
          reacted = false; spinWin = 0; cascade = 0;
          if (e.gameType === 'basegame') setCraters(e.craters, false);
          await spinReels(e.board);
          break;
        }
        case 'sweep': {
          sfx('sfx_cart', .8);
          const r = e.row, roll = document.createElement('img'); roll.className = 'p'; roll.src = 'assets_26a5af74/sprocket_roll.webp';
          Object.assign(roll.style, { width: (100 / COLS * 1.25) + '%', top: ((r - .15) * 100 / ROWS) + '%', left: '-20%', opacity: 1 }); board.appendChild(roll);
          if (!state.skip) {
            side.play('win');
            await gsap.to(roll, { left: '105%', rotation: 0, duration: T(1.1), ease: 'none', onUpdate() {
              const x = parseFloat(roll.style.left) / 100 * COLS + .3;
              for (const [c] of e.positions) { const s = syms[c][r]; if (s && s.k !== e.symbol && x > c) { setSymImg(s, e.symbol); tileAt(c, r).firstChild.style.backgroundImage = tileBg(e.symbol); gsap.fromTo(s.el, { scale: 1.4 }, { scale: 1, duration: .3, ease: 'back.out(3)' }); } }
            } });
          }
          roll.remove();
          for (const [c] of e.positions) { const s = syms[c][r]; setSymImg(s, e.symbol); }
          tint();
          break;
        }
        case 'wildSmash': {
          if (!state.skip) { cap.play('smash'); await wait(14 / 24); }
          sfx('sfx_ore_crack', .9); sfx('sfx_rumble', .6); shake(1.2);
          for (const [c, r] of e.wilds) { const s = syms[c][r]; if (s) gsap.fromTo(s.el, { scale: 1.5 }, { scale: 1, duration: T(.4), ease: 'back.out(3)' }); }
          for (const [c, r] of e.positions) burst('puff', 3, (c + .5) / COLS * 100, (r + .8) / ROWS * 100, 120, -90, 140, 260, .7);
          setCraters(e.craters, true); sfx('sfx_upgrade', .5);
          await wait(.5);
          break;
        }
        case 'win': {
          const winCells = [], lines = [], plaques = [];
          for (const w of e.wins) for (const [c, r] of w.positions) { const s = syms[c][r]; if (s && !winCells.includes(s)) winCells.push(s); }
          winCells.forEach(s => s && s.el.classList.add('win'));
          cascade++; const pitch = Math.min(1.6, 1 + (cascade - 1) * .09);
          sfx('sfx_multiplier_win', .55, pitch);
          for (const w of e.wins) {
            const col = OC[w.symbol] || '#9c8650', [x, y] = center(w.positions);
            if (!state.skip) {
              lines.push(outline(w.positions, col));
              // ripple out from the cluster centre, each winner flashing its shine
              w.positions.forEach(([c, r]) => {
                const s = syms[c][r]; if (!s) return; const dd = Math.hypot(c + .5 - x / 100 * COLS, r + .5 - y / 100 * ROWS);
                gsap.fromTo(s.el.querySelector('i.b'), { scale: 1 }, { scale: 1.22, duration: T(.16), yoyo: true, repeat: 1, delay: T(dd * .06), ease: 'sine.out' });
                gsap.fromTo(s.el.querySelector('.gl'), { backgroundPosition: '160% 0' }, { backgroundPosition: '-60% 0', duration: T(.5), delay: T(dd * .06) });
              });
            }
            // the plaque: icon + amount; multiplier craters under the cluster fly into it and step the amount up
            const pl = document.createElement('div'); pl.className = 'wplq' + (w.mult === 'MAX' ? ' vein' : ''); pl.style.setProperty('--oc', col);
            pl.style.left = x + '%'; pl.style.top = y + '%'; board.appendChild(pl); plaques.push(pl);
            if (w.mult === 'MAX') { pl.innerHTML = 'MAX VEIN!'; sfx('sfx_thunder', 1); shake(2); }
            else {
              pl.innerHTML = `<img src="${img(w.symbol)}" alt=""><b>${money(x100(w.base, b))}</b>`;
              const mults = w.positions.filter(([c, r]) => craters[c * ROWS + r] >= 2).map(([c, r]) => [c, r, craters[c * ROWS + r]]);
              let run = 0;
              mults.forEach(([c, r, v], i) => {
                if (state.skip) return;
                const tk = document.createElement('div'); tk.className = 'tok'; tk.textContent = '×' + v; tk.style.left = ((c + .5) / COLS * 100) + '%'; tk.style.top = ((r + .3) / ROWS * 100) + '%'; board.appendChild(tk);
                gsap.timeline({ delay: T(.35 + i * .14), onComplete: () => tk.remove() })
                  .fromTo(tk, { xPercent: -50, yPercent: -50, scale: .6 }, { scale: 1.3, duration: T(.12) })
                  .to(tk, { left: x + '%', top: y + '%', scale: .7, duration: T(.32), ease: 'power2.in' })
                  .call(() => { run += v; pl.querySelector('b').textContent = money(x100(w.base * run, b)); gsap.fromTo(pl, { scale: 1.35 }, { scale: 1, duration: T(.3), ease: 'back.out(3)' }); sfx('sfx_multiplier_landing', .6, 1 + i * .12); });
              });
              if (state.skip || !mults.length) pl.querySelector('b').textContent = money(x100(w.amount, b));
            }
            gsap.fromTo(pl, { xPercent: -50, yPercent: -50, scale: 0 }, { scale: 1, duration: T(.28), ease: 'back.out(2.5)' });
          }
          spinWin = e.spinWin;
          setWin(x100(B ? B.total + spinWin : spinWin, b), true);
          if (!reacted && x100(spinWin, b) >= b * 3) { reacted = true; cap.play('win'); side.play('win'); }
          else if (!state.skip && Math.random() < .5) side.play('win');
          const maxMults = Math.max(0, ...e.wins.map(w => w.mult === 'MAX' ? 0 : w.positions.filter(([c, r]) => craters[c * ROWS + r] >= 2).length));
          await wait(.75 + maxMults * .14);
          // shatter: winners crack apart into shards, leaving their craters
          sfx('sfx_cascade', .5, pitch);
          lines.forEach(l => gsap.to(l, { opacity: 0, duration: T(.2), onComplete: () => l.remove() }));
          plaques.forEach(p => gsap.to(p, { yPercent: -150, opacity: 0, duration: T(.6), delay: T(.25), ease: 'power1.in', onComplete: () => p.remove() }));
          for (const w of e.wins) for (const [c, r] of w.positions) { const s = syms[c][r]; if (s) shatter(s, c, r); }
          for (const w of e.wins) { const [x, y] = center(w.positions); burst('spark', Math.min(14, w.size + 4), x, y, 380, -90, 360, 500, .6); }
          winCells.forEach(s => s && s.el.remove());
          for (const w of e.wins) for (const [c, r] of w.positions) syms[c][r] = null;
          setCraters(e.craters, true);
          if (e.craters.some((v, i) => v >= 2 && v !== 0)) sfx('sfx_upgrade', .4, pitch);
          await wait(.18);
          break;
        }
        case 'tumble': {
          // survivors keep their order and fall; the column's new symbols come in on top
          const keep = [];
          for (let c = 0; c < COLS; c++) {
            const alive = []; for (let r = 0; r < ROWS; r++) if (syms[c][r]) alive.push({ sym: syms[c][r], r });
            const n = e.fill[c].length, col = [];
            for (let r = 0; r < ROWS; r++) col.push(r < n ? null : alive[r - n]);
            keep.push(col);
          }
          await dropIn(e.board, keep);
          await wait(.1);
          break;
        }
        case 'maxHit': {
          sfx('sfx_thunder', 1); shake(2);
          for (const [c, r] of e.positions) { const s = syms[c][r]; if (s) gsap.to(s.el, { scale: 1.3, duration: T(.25), yoyo: true, repeat: 5 }); }
          await wait(1.6);
          break;
        }
        case 'setWin': case 'setTotalWin': { if (!B) setWin(x100(e.amount, b), true); break; }
        case 'freeSpinTrigger': {
          sfx('sfx_scatter_win_v2', .9); shake(1);
          for (const [c, r] of e.positions) { const s = syms[c][r]; if (s) gsap.to(s.el, { scale: 1.35, duration: T(.3), yoyo: true, repeat: 3 }); }
          cap.play('win'); side.play('wow');
          await wait(1.2);
          break;
        }
        case 'wheel': { await wheelSpin(e.prize); break; }
        case 'giantDrill': { await giantDrill(e); break; }
        case 'overdrive': {
          sfx('sfx_superfreespin', .8); cap.play('smash'); await wait(14 / 24); shake(1.5);
          setCraters(e.craters, true); burst('spark', 30, 50, 50, 420, -90, 360, 400, 1.2);
          toast('Overdrive: every cell starts with a multiplier'); await wait(1);
          break;
        }
        case 'drills': {
          // Deep Core: an auger bores each column top to bottom, left to right, and sets its multiplier
          for (let c = 0; c < COLS; c++) {
            const v = e.columns[c];
            await capQueue(() => capDrill(c, ROWS - 1, { full: true, big: v === 'MAX' || v >= 16, label: v === 'MAX' ? 'MAX VEIN!' : '×' + v }));
            const cur = craters.slice(); e.craters.slice(c * ROWS, c * ROWS + ROWS).forEach((val, r) => cur[c * ROWS + r] = val); setCraters(cur, true);
            if (v === 'MAX') { sfx('sfx_thunder', 1); shake(2); }
          }
          await capQueue(() => capHop(-1)); if (state.skip) capSnapHome();
          await wait(.5);
          break;
        }
        case 'freeSpinStart': {
          state.bonus = { kind: e.kind, left: e.spins, total: 0, bet: b };
          updateUI(); bgm(null); sfx('jng_intro_fs', .8);
          cap.play('win'); side.play('wow');
          await celebrate({ title: e.kind === 'core' ? 'DEEP CORE BONUS' : 'CRATER BONUS', icon: img(e.kind === 'core' ? 'K' : 'S'), rain: .5,
            sub: e.kind === 'core' ? `${e.spins} FREE SPINS · 7 drills bore a multiplier into every column` : `${e.spins} FREE SPINS · craters stay all bonus`, btn: 'Start mining' });
          flash(); bgm('bgm_freespin');
          setCraters(new Array(COLS * ROWS).fill(0), false);
          break;
        }
        case 'freeSpin': { B.left = e.left; updateUI(); break; }
        case 'retrigger': { B.left = e.left; updateUI(); sfx('sfx_superfreespin', .8); toast(`+${e.add} free spins`); await wait(.9); break; }
        case 'freeSpinWin': { B.total = e.bonusWin; updateUI(); await wait(e.spinWin ? .4 : .25); break; }
        case 'freeSpinEnd': {
          B.total = e.bonusWin; updateUI(); bgm('bgm_main');
          const won = x100(e.bonusWin, b);
          if (won >= b * 20) { cap.play('bigwin'); side.play('wow'); sfx('sfx_bigwin_coinloop', .6); }
          await celebrate({ title: won > 0 ? 'TOTAL HAUL' : 'THE VEIN RAN DRY', amount: won, sub: won > 0 ? 'won during free spins' : 'no win this bonus', tiers: false, rain: won >= b * 20 ? 1 : won > 0 ? .4 : 0 });
          flash();
          state.bonus = null; setCraters(new Array(COLS * ROWS).fill(0), false); updateUI();
          break;
        }
        case 'maxWin': { toast(`Max win reached: ${(e.amount / 100).toLocaleString()}× your bet`); break; }
        case 'finalWin': {
          const total = x100(e.amount, b); setWin(total);
          const hadBonus = events.some(x => x.type === 'freeSpinStart');
          if (e.amount >= M.MAX_WIN) { cap.play('bigwin'); side.play('wow'); await celebrate({ title: 'MAX WIN', amount: total, sub: '10,000× your bet', rain: 1.6 }); }
          else if (!hadBonus && total >= b * 20) await bigWin(total, b);
          break;
        }
      }
    }
  }

  async function round(m) {
    if (state.busy) { state.skip = true; gsap.globalTimeline.getChildren(true, true, false).forEach(t => { if (t.data !== 'keep') t.progress(1); }); return; }
    if (state.bonus || state.blocked || REPLAY) return;
    const b = bet(), cost = b * MODES[m].cost;
    if (cost > state.balance + 1e-9) {
      state.auto = 0; updateUI();
      if (!LIVE && state.balance < state.bets[0]) { state.balance = 1000; save(); updateUI(); toast('Out of demo credits. Reloaded 1,000.'); }
      else toast(errorText({ code: 'ERR_IPB' }));
      return;
    }
    if (!music.cur) bgm('bgm_main');
    sfx('sfx_btn_spin', .5);
    state.busy = true; state.skip = false; setWin(0); updateUI();
    let r;
    try { r = await backend.play(m, b); } catch (e) { state.busy = false; state.auto = 0; updateUI(); toast(errorText(e)); return; }
    updateUI();
    try { await playRound(r.events, b); } catch (e) { console.error(e); }
    try { await backend.end(r, b); } catch (e) { state.auto = 0; toast(errorText(e)); }
    state.busy = false; state.skip = false; updateUI();
    if (state.auto > 0) { state.auto--; updateUI(); if (state.auto > 0) setTimeout(() => { if (state.auto > 0) round(mode()); }, T(.3) * 1000 + 50); }
  }

  /* ---------- modals and wiring ---------- */
  let pendingBuy = null;
  function openModal(id) { $(id).hidden = false; const c = $(id).querySelector('[data-close]'); if (c) c.focus({ preventScroll: true }); }
  function closeModals() { document.querySelectorAll('.modal').forEach(m => m.hidden = true); $('#buyConfirm').hidden = true; pendingBuy = null; }
  document.querySelectorAll('[data-close]').forEach(b => b.onclick = closeModals);
  document.querySelectorAll('.modal').forEach(m => m.addEventListener('click', e => { if (e.target === m) closeModals(); }));
  const BUYNAME = { crater: 'Crater Bonus', core: 'Deep Core Bonus', overdrive: 'Overdrive Spin', wheel: 'Vault Wheel', allornothing: 'All or Nothing' };
  document.querySelectorAll('[data-buy]').forEach(btn => btn.onclick = () => {
    pendingBuy = btn.dataset.buy; $('#buyQ').textContent = sw(`Buy ${BUYNAME[pendingBuy]} for ${money(bet() * MODES[pendingBuy].cost)}?`);
    $('#buyConfirm').hidden = false; $('#buyYes').focus({ preventScroll: true });
  });
  $('#buyNo').onclick = () => { $('#buyConfirm').hidden = true; pendingBuy = null; };
  $('#buyYes').onclick = () => { const k = pendingBuy; closeModals(); if (k) round(k); };
  $('#buyOpen').onclick = () => { updateUI(); openModal('#buyModal'); };
  $('#info').onclick = () => { buildInfo(); openModal('#infoModal'); };
  let autoPick = 25;
  const autoText = () => { $('#autoQ').textContent = sw(`${autoPick} rounds at ${money(bet() * MODES[mode()].cost)} each`); };
  document.querySelectorAll('#autoOpts button').forEach(btn => btn.onclick = () => { autoPick = +btn.dataset.n; document.querySelectorAll('#autoOpts button').forEach(o => o.setAttribute('aria-pressed', o === btn)); autoText(); });
  $('#autoYes').onclick = () => { closeModals(); state.auto = autoPick; updateUI(); if (!state.busy) round(mode()); };
  $('#spin').onclick = () => round(mode());
  board.onclick = () => { if (state.busy) round(mode()); };
  $('#betDown').onclick = () => { state.betIdx = Math.max(0, state.betIdx - 1); sfx('sfx_btn_general', .4); updateUI(); save(); };
  $('#betUp').onclick = () => { state.betIdx = Math.min(state.bets.length - 1, state.betIdx + 1); sfx('sfx_btn_general', .4); updateUI(); save(); };
  $('#ante').onchange = e => { state.ante = e.target.checked; updateUI(); };
  $('#turbo').onclick = () => { state.turbo = !state.turbo; updateUI(); save(); };
  $('#sound').onclick = () => { $('#volume').hidden = !$('#volume').hidden; };
  function setVol(kind, v) {
    vol[kind] = v / 100; $(kind === 'music' ? '#volMusicV' : '#volSfxV').textContent = v;
    state.sound = vol.music > 0 || vol.sfx > 0;
    if (music.cur) { music.cur.a.volume = .6 * vol.music; if (vol.music > 0 && state.sound && music.cur.a.paused) music.cur.a.play().catch(() => {}); }
    updateUI(); save();
  }
  $('#volMusic').oninput = e => setVol('music', +e.target.value);
  $('#volSfx').oninput = e => setVol('sfx', +e.target.value);
  document.addEventListener('click', e => { if (!$('#volume').hidden && !e.target.closest('#volume, #sound')) $('#volume').hidden = true; });
  $('#auto').onclick = () => { if (state.auto > 0) { state.auto = 0; updateUI(); return; } autoText(); openModal('#autoModal'); };
  const modalOpen = () => [...document.querySelectorAll('.modal')].some(m => !m.hidden);
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') { closeModals(); return; }
    if (e.code !== 'Space' || modalOpen()) return;
    e.preventDefault(); if (e.repeat) return;
    if (!$('#cel').hidden) { $('#cel').click(); return; }
    if (!$('#overlay').hidden) { $('#overlay').click(); return; }
    round(mode());
  });
  document.addEventListener('keyup', e => { if (e.code === 'Space' && !modalOpen()) e.preventDefault(); });
  function setBg() {
    const port = innerHeight > innerWidth, px = Math.max(innerWidth, innerHeight) * (devicePixelRatio || 1), q = px > 2400 ? '' : '_hd';
    $('#bg').style.backgroundImage = `url(assets_26a5af74/bg_base_${port ? 'port' : 'land'}${q}.webp)`;
    $('#bg2').style.backgroundImage = `url(assets_26a5af74/bg_bonus_${port ? 'port' : 'land'}${q}.webp)`;
  }
  addEventListener('resize', setBg);
  // Faulty work lamp in the base scene: mostly on, with irregular quick stutters and the odd short blackout.
  (function lamp() {
    const L = $('#lamp'), glow = L.querySelector('.glow'), dark = L.querySelector('.dark'), IW = 2048, IH = 1152, BULB = [555, 640];
    const place = () => {
      const W = innerWidth, H = innerHeight, port = H > W; L.hidden = port;   // only the landscape workshop has this lamp
      const s = Math.max(W / IW, H / IH), x = (W - IW * s) / 2 + BULB[0] * s, y = (H - IH * s) / 2 + BULB[1] * s;
      L.style.setProperty('--lg', (260 * s) + 'px');
      for (const el of [glow, dark]) { el.style.left = x + 'px'; el.style.top = (y + 60 * s) + 'px'; }
    };
    place(); addEventListener('resize', place);
    const set = on => { glow.style.opacity = on ? 1 : 0; dark.style.opacity = on ? 0 : 1; };
    const wait = ms => new Promise(r => setTimeout(r, ms));
    (async () => {
      for (;;) {
        set(true); await wait(2200 + Math.random() * 5200);
        if (document.hidden) continue;
        const n = 2 + Math.floor(Math.random() * 3);
        for (let i = 0; i < n; i++) { set(false); await wait(35 + Math.random() * 70); set(true); await wait(40 + Math.random() * 120); }
        if (Math.random() < .3) { set(false); await wait(280 + Math.random() * 520); set(true); await wait(60); set(false); await wait(60); }
      }
    })();
  })();
  (function shine() {
    if (REDUCED) return;
    const box = $('#shine'), R = Math.random;
    for (let i = 0; i < 26; i++) {
      const t = document.createElement('i'); t.className = 'tw' + (i % 3 ? '' : ' c2');
      Object.assign(t.style, { left: (R() * 100) + '%', top: (R() * 92) + '%', animationDelay: (-R() * 4).toFixed(2) + 's', animationDuration: (2.2 + R() * 2.6).toFixed(2) + 's', '--s': (.5 + R() * .9).toFixed(2) });
      box.appendChild(t);
    }
    for (let i = 0; i < 14; i++) {
      const d = document.createElement('b'); d.className = 'dust';
      Object.assign(d.style, { left: (R() * 100) + '%', animationDelay: (-R() * 14).toFixed(2) + 's', animationDuration: (10 + R() * 8).toFixed(1) + 's' });
      box.appendChild(d);
    }
    const sw = document.createElement('u'); sw.className = 'sweep'; box.appendChild(sw);
  })();

  async function start() {
    load(); setBg();
    $('#volMusic').value = Math.round(vol.music * 100); $('#volMusicV').textContent = Math.round(vol.music * 100);
    $('#volSfx').value = Math.round(vol.sfx * 100); $('#volSfxV').textContent = Math.round(vol.sfx * 100);
    Object.keys(FILE).forEach(k => { const i = new Image(); i.src = img(k); });
    [...'0123456789', 'dot', 'comma'].forEach(g => { const i = new Image(); i.src = `assets_26a5af74/dig_${g}.webp`; });
    ['low', 'high', 'special'].forEach(t => { const i = new Image(); i.src = `assets_26a5af74/tframe_${t}.webp`; });
    let first;
    for (let t = 0; t < 200; t++) { const bk = M.playBook(Math.random, 'base'); if (bk.payoutMultiplier === 0 && !bk.events.some(e => e.type === 'freeSpinTrigger' || e.type === 'sweep')) { first = bk.events[0].board; break; } }
    state.skip = true; if (first) await dropIn(first); state.skip = false;
    applyWording(); updateUI();
    if (REPLAY) { await startReplay(); return; }
    let resume = null;
    try { resume = await backend.init(); }
    catch (e) { state.blocked = true; updateUI(); await overlay({ title: "CAN'T CONNECT", text: errorText(e), btn: 'Reload' }); location.reload(); return; }
    applyWording(); updateUI();
    if (resume) {
      const r = roundFrom(resume), b = (r.amount || 0) / UNIT || bet();
      let i = state.bets.findIndex(v => Math.abs(v - b) < 1e-9);
      if (i < 0) { state.bets.push(b); state.bets.sort((x, y) => x - y); i = state.bets.indexOf(b); }
      state.betIdx = i; state.busy = true; updateUI(); toast('Finishing your last round');
      await playRound(r.events, b);
      try { await backend.end(r, b); } catch (e) { toast(errorText(e)); }
      state.busy = false; updateUI();
    }
  }
  async function startReplay() {
    if (qs.get('currency')) state.currency = qs.get('currency');
    $('#replayBar').hidden = false;
    let rd; try { rd = await fetchReplay(); } catch (e) { await overlay({ title: 'REPLAY UNAVAILABLE', text: errorText(e), btn: 'Close' }); return; }
    const r = roundFrom(rd), m = qs.get('mode'), cost = (MODES[m] && MODES[m].cost) || +rd.costMultiplier || 1;
    const amt = +qs.get('amount') || +rd.amount || 0, b = amt && Number.isInteger(amt) && amt >= 10000 ? amt / UNIT : (amt || 1);
    state.bets = [b]; state.betIdx = 0;
    $('#rpBet').textContent = money(b); $('#rpMode').textContent = sw(MODES[m] ? MODES[m].label : m);
    $('#rpCost').textContent = `${money(b * cost)} (${cost}×)`; $('#rpMult').textContent = `${(r.payout / 100).toLocaleString(undefined, { maximumFractionDigits: 2 })}× · ${money(b * r.payout / 100)}`;
    applyWording(); updateUI();
    const play = async () => { $('#rpAgain').hidden = true; state.bonus = null; setWin(0); updateUI(); state.busy = true; await playRound(r.events, b); state.busy = false; state.skip = false; updateUI(); $('#rpAgain').hidden = false; };
    $('#rpAgain').onclick = play; await play();
  }
  // ---- Lifted Games studio intro (V11's layers and timing curves), over the game while it loads ----
  function studioIntro() {
    if (REPLAY) return;
    const LEN = 2.9, W = .62, LAYERS = [['wing_l', 249, 114, 217, 372, 418, 335], ['wing_r', 516, 100, 257, 386, 622, 335], ['die_small', 378, 158, 194, 143, 470, 230],
      ['die_big', 349, 216, 358, 295, 545, 375], ['sparks', 347, 487, 344, 186, 516, 487], ['lifted', 277, 680, 470, 112, 512, 736], ['games', 353, 836, 318, 64, 512, 868]];
    const cl = v => v < 0 ? 0 : v > 1 ? 1 : v, oc = v => 1 - (1 - v) ** 3, ob = (v, e = 1.7) => 1 + (e + 1) * (v - 1) ** 3 + e * (v - 1) ** 2, rg = (t, a, b) => cl((t - a) / (b - a));
    function pose(t) {   // same curves as V11
      const drop = (a, rot, y) => { const f = rg(t, a, W), u = ob(f, 1.25); return [0, y * (1 - u), rot * (1 - oc(f)), .5 + .5 * u, cl(f * 7)]; };
      const wing = d => { const a = rg(t, W - .08, W + .26), o = ob(a, 2.1), f = Math.max(0, t - (W + .26)), u = .1 * Math.sin(f * 8.5) * Math.exp(-f * 1.3); return [0, 0, d * (-1.25 * (1 - o) + u), .18 + .82 * o, cl(a * 6)]; };
      const rise = (a, y, s) => { const f = rg(t, a, a + .3), u = ob(f, 1.6); return [0, y * (1 - u), 0, 1 + s * (1 - u), cl(f * 5)]; };
      const n = rg(t, W, W + .26), i = t - W;
      return { L: { wing_l: wing(1), wing_r: wing(-1), die_small: drop(.08, 3.1, 780), die_big: drop(0, -2.5, 900), sparks: [0, 0, 0, .25 + .75 * ob(n, 1.4), cl(n * 4)], lifted: rise(.92, 70, .3), games: rise(1.14, 40, 0) },
        all: 1 - rg(t, LEN - .42, LEN - .04), lift: t > W ? -10 * Math.sin((t - W) * 1.5) : 0, flash: i < 0 ? 0 : Math.exp(-i / .13), ring: i < 0 ? 0 : cl(i / .5),
        halo: rg(t, W, W + .3) * (.9 + .1 * Math.sin(t * 3)), shine: rg(t, 1.42, 2) };
    }
    const root = document.createElement('div'); root.id = 'studio'; root.setAttribute('aria-label', 'Lifted Games');
    const st = document.createElement('div'); st.className = 'st'; st.style.opacity = 0; root.appendChild(st);   // hidden until the first frame is placed
    const box = (cls, x, y, w, h, tag = 'div') => { const e = document.createElement(tag); e.className = cls; Object.assign(e.style, { left: x + 'px', top: y + 'px', width: w + 'px', height: h + 'px' }); st.appendChild(e); return e; };
    const halo = box('glow', 82, -90, 860, 860); halo.style.filter = 'sepia(1) saturate(4) hue-rotate(-12deg)';   // warm amber glow
    const ring = box('ring', 520, 340, 0, 0);
    const imgs = LAYERS.map(([id, x, y, w, h, px, py]) => { const e = box('', x, y, w, h, 'img'); e.alt = ''; e.src = `assets_26a5af74/studio_${id}.webp`; e.style.transformOrigin = `${px - x}px ${py - y}px`; e.style.opacity = 0; return e; });
    const shn = box('shn', 277, 680, 470, 112); shn.style.webkitMaskImage = shn.style.maskImage = 'url(assets_26a5af74/studio_lifted.webp)';
    const sh = document.createElement('i'); shn.appendChild(sh);
    const flash = box('glow', 90, -90, 860, 860); flash.style.filter = 'sepia(.5) saturate(2)';
    document.body.appendChild(root);
    let t = 0, last = 0, done = false, out = false;
    const ready = Promise.all(imgs.map(e => e.decode().catch(() => {})));
    let loaded = false; ready.then(() => { loaded = true; });
    // never blocks the game: the fade-out and removal use plain timers (animation frames can stop in a hidden or embedded page)
    const finish = () => { if (out) return; out = true; done = true; gsap.ticker.remove(tick); root.style.transition = 'opacity .35s linear'; root.style.opacity = 0; root.style.pointerEvents = 'none'; setTimeout(() => root.remove(), 400); };
    setTimeout(finish, (LEN + 3) * 1000);   // hard limit: the intro is gone after about 6 s whatever happens
    root.addEventListener('pointerdown', finish);
    function tick(time) {
      const dt = Math.min(.25, last ? time - last : 0); last = time;   // real time, so a slow device doesn't stretch the intro
      if (!loaded) return;
      t += dt; if (t >= LEN) return finish();
      const p = pose(t), k = Math.min(innerWidth, innerHeight) * .86 / 1024;
      st.style.opacity = p.all;
      st.style.transform = `translate(${-512 * k}px, ${(-512 + p.lift) * k}px) scale(${k})`;
      LAYERS.forEach(([id], j) => { const [x, y, r, s, a] = p.L[id]; imgs[j].style.transform = `translate(${x}px, ${y}px) rotate(${r}rad) scale(${s})`; imgs[j].style.opacity = a; });
      halo.style.opacity = p.halo * .38; flash.style.opacity = p.flash > .01 ? p.flash : 0;
      if (p.ring > 0 && p.ring < 1) { const R = 60 + 560 * (1 - (1 - p.ring) ** 3); Object.assign(ring.style, { left: 520 - R + 'px', top: 340 - R + 'px', width: 2 * R + 'px', height: 2 * R + 'px', borderWidth: Math.max(.5, 16 * (1 - p.ring)) + 'px', opacity: 1 - p.ring }); }
      else ring.style.opacity = 0;
      if (p.shine > 0 && p.shine < 1) { sh.style.opacity = .95 * Math.sin(p.shine * Math.PI); sh.style.transform = `translate(${190 + p.shine * 660 - 277 - 75}px, ${736 - 680 - 160}px) rotate(.4rad)`; }
      else sh.style.opacity = 0;
    }
    gsap.ticker.add(tick);
  }
  studioIntro();
  start();
})();
