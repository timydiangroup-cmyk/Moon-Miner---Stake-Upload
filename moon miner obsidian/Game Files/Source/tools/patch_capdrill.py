# One-off: the captain drills the board himself. Game logic is unchanged; only the presentation moves from a
# lone drill bit to the captain hopping onto the top frame and drilling with his handheld drill.
#   python patch_capdrill.py <src/game.js> <src/index.html> <build_front.py>
import sys
G, H, B = sys.argv[1:4]
def patch(path, pairs):
    s = open(path, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:90]); s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)

CHAIN = "'move', 'plant', 'dloop', 'push', 'pull'"
patch(G, [
    # player: looping action sheets, chained sheets without a cross-fade, chain sheets stay decoded
    ("    const release = name => { const s = sheets[name]; if (!s || name === 'idle' || name === 'win') return;",
     "    const KEEP = new Set(['idle', 'win', " + CHAIN + "]);\n"
     "    const release = name => { const s = sheets[name]; if (!s || KEEP.has(name)) return;"),
    ("    prepare('idle').then(() => { const idle = window.requestIdleCallback || (f => setTimeout(f, 400)); idle(() => prepare('win')); });",
     "    prepare('idle').then(() => { const idle = window.requestIdleCallback || (f => setTimeout(f, 400)); idle(() => { prepare('win'); [" + CHAIN + "].forEach(prepare); }); });"),
    ("""    const P = { cur: 'idle', t: 0, done: null, prev: null, fade: 0, lastKey: null,
      play(name) { return new Promise(r => { if (!sheets[name]) return r(); prepare(name); if (this.done) this.done();
        this.prev = { s: sheets[this.cur], f: Math.floor(this.t) % (sheets[this.cur] || { n: 1 }).n }; this.fade = 1; this.cur = name; this.t = 0; this.done = r; }); } };""",
     """    const P = { cur: 'idle', t: 0, done: null, prev: null, fade: 0, lastKey: null, looping: false, has: n => !!sheets[n],
      // fade: false for sheets that join seamlessly (each one's first frame is the previous one's last)
      play(name, { fade = true } = {}) { return new Promise(r => { if (!sheets[name]) return r(); prepare(name); if (this.done) this.done();
        this.prev = { s: sheets[this.cur], f: Math.floor(this.t) % (sheets[this.cur] || { n: 1 }).n }; this.fade = fade ? 1 : 0; this.looping = false; this.cur = name; this.t = 0; this.done = r; }); },
      loopOn(name) { if (!sheets[name]) return; prepare(name); if (this.done) { const d = this.done; this.done = null; d(); } this.fade = 0; this.looping = true; this.cur = name; this.t = 0; },
      home() { if (this.done) { const d = this.done; this.done = null; d(); } this.fade = 0; this.looping = false; this.cur = 'idle'; this.t = 0; } };"""),
    ("        if (P.cur === 'idle') { P.t %= s.n; f = Math.floor(P.t); }",
     "        if (P.cur === 'idle' || P.looping) { P.t %= s.n; f = Math.floor(P.t); }"),
    ("        else { const d = P.done, was = P.cur; P.done = null; P.prev = { s, f: s.n - 1 }; P.fade = 1; P.cur = 'idle'; P.t = 0; f = 0; setTimeout(() => release(was), 1500); if (d) d(); return; }",
     "        else { const d = P.done, was = P.cur, chained = KEEP.has(was); P.done = null; P.prev = { s, f: s.n - 1 }; P.fade = chained ? 0 : 1; P.cur = 'idle'; P.t = 0; f = 0; setTimeout(() => release(was), 1500); if (d) d(); return; }"),
    # the captain actor: hops to a column on the top frame, drills, comes home
    ("  const side = { play: () => Promise.resolve(), t: 0 };   // the sidekick is removed; her cues do nothing",
     r"""  const side = { play: () => Promise.resolve(), t: 0 };   // the sidekick is removed; her cues do nothing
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
  }"""),
    # bore: hooks for the captain (start pushing at the target, pull out as the bit rises)
    ("  function bore(c, row, { big = false, full = false, label = null } = {}) {",
     "  function bore(c, row, { big = false, full = false, label = null, onHold = null, onOut = null } = {}) {"),
    ("    tl.call(() => { shake(big ? 1.5 : 1); if (s) gsap.fromTo(s.el, { x: -3 }, { x: 3, duration: .035, repeat: Math.round(hold / .035), yoyo: true, clearProps: 'x' }); })",
     "    tl.call(() => { if (onHold) onHold(); shake(big ? 1.5 : 1); if (s) gsap.fromTo(s.el, { x: -3 }, { x: 3, duration: .035, repeat: Math.round(hold / .035), yoyo: true, clearProps: 'x' }); })"),
    ("      clearInterval(dust); jit.kill(); sfx('sfx_multiplier_explosion_b', .8); shake(big ? 1.8 : 1.2);",
     "      clearInterval(dust); jit.kill(); if (onOut) onOut(); sfx('sfx_multiplier_explosion_b', .8); shake(big ? 1.8 : 1.2);"),
    # anticipation: the captain hurries over and grinds into the top of the slowing reel
    ("""  function grind(c) {
    const d = makeDrill(c), x = (c + .5) / COLS * 100, h = d.offsetHeight, cell = board.clientHeight / ROWS;""",
     """  let activeGrind = null;
  function grind(c) {
    if (activeGrind) activeGrind();   // finish the previous reel's grind first, in order
    let stopped = false, fxStop = null; clearTimeout(homeT);
    capQueue(async () => { await capHop(c); if (stopped) return; await cap.play('plant', { fade: false }); if (stopped) return; cap.loopOn('dloop'); fxStop = grindFx(c); });
    const stop = () => { if (stopped) return; stopped = true; if (activeGrind === stop) activeGrind = null;
      capQueue(async () => { if (fxStop) fxStop(); if (capAt === c) await cap.play('pull', { fade: false }); capHomeLater(); }); };
    activeGrind = stop; return stop;
  }
  function grindFx(c) {
    const d = makeDrill(c), x = (c + .5) / COLS * 100, h = d.offsetHeight, cell = board.clientHeight / ROWS;"""),
    # Wild/Core landings: one after another, as quickly as the hops allow, then home
    ("    if (hits.length && !state.skip) { hits.forEach(([c, r, big], i) => gsap.delayedCall(i * .3, () => drillInto(c, r, big))); await wait(1.25 + Math.max(...hits.map(h => h[1])) * .11 + hits.length * .3); }",
     "    if (hits.length && !state.skip) await capQueue(async () => { for (const [c, r, big] of hits) await capDrill(c, r, { big }); await capHop(-1); });\n"
     "    if (state.skip) capSnapHome();"),
    # Deep Core: he bores every column top to bottom himself
    ("            const v = e.columns[c], tl = bore(c, ROWS - 1, { full: true, big: v === 'MAX' || v >= 16, label: v === 'MAX' ? 'MAX VEIN!' : '×' + v });\n            if (tl) await tl;",
     "            const v = e.columns[c];\n            await capQueue(() => capDrill(c, ROWS - 1, { full: true, big: v === 'MAX' || v >= 16, label: v === 'MAX' ? 'MAX VEIN!' : '×' + v }));"),
    ("          await wait(.5);\n          break;\n        }\n        case 'freeSpinStart': {",
     "          await capQueue(() => capHop(-1)); if (state.skip) capSnapHome();\n          await wait(.5);\n          break;\n        }\n        case 'freeSpinStart': {"),
])
patch(B, [
    ("    sheets[who] = {'_box': [box[0] / R, box[1] / R, box[2] / R, box[3] / R], '_res': round(R * SC)}",
     "    sheets[who] = {'_box': [box[0] / R, box[1] / R, box[2] / R, box[3] / R], '_res': round(R * SC)}\n"
     "    if 'idle' in names:   # where his feet are in the frame (bottom centre of the first idle frame): the pivot for hops\n"
     "        im0 = Image.open(os.path.join(d0, 'idle', sorted(os.listdir(os.path.join(d0, 'idle')))[0])); a0 = np.asarray(im0)[..., 3] > 40\n"
     "        ys0 = np.nonzero(a0.any(1))[0]; fy = ys0[-1]; xs0 = np.nonzero(a0[fy - 40:fy + 1].any(0))[0]\n"
     "        sheets[who]['_feet'] = [float((xs0.min() + xs0.max()) / 2 / R), float(fy / R)]"),
    ("import os, sys, shutil, json, hashlib", "import os, sys, shutil, json, hashlib\nimport numpy as np"),
])
print('patched')
