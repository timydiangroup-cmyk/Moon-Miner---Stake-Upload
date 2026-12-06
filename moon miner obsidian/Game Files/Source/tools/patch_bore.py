# One-off: the drill really bores down the reel (spinning Remotion auger sprite), and characters blend into actions.
#   python patch_bore.py <src/game.js> <src/index.html> <build_front.py>
import sys
G, H, B = sys.argv[1:4]
def patch(path, pairs):
    s = open(path, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:90]); s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)

s = open(G, encoding='utf-8').read()
a = s.index('  // A drill drops into the reel, bores into the cell with sparks and rock, and pulls back out.')
b = s.index('  function callout(text, c, r, color) {')
s = s[:a] + r'''  // The drill bores down the reel: the auger spins (Remotion sprite), it grinds through every symbol above the
  // target (each shakes, cracks and throws rock), drills hard into the target, the symbol bursts, it rips back out.
  function makeDrill(c) {
    const d = document.createElement('div'); d.className = 'drill'; board.appendChild(d);
    d.style.left = ((c + .5) / COLS * 100) + '%'; return d;
  }
  function crack(c, r) {
    const k = document.createElement('div'); k.className = 'crack'; Object.assign(k.style, pct(c, r)); board.appendChild(k);
    gsap.fromTo(k, { opacity: 1, scale: .6 }, { scale: 1, duration: .12, ease: 'power2.out' });
    gsap.to(k, { opacity: 0, duration: .5, delay: .5, onComplete: () => k.remove() });
  }
  function rubble(x, y, n) { burst('rock', n, x, y, 420, -90, 220, 900, .8); burst('spark', n, x, y, 380, -90, 180, 600, .45); burst('puff', 2, x, y + 3, 150, -90, 140, 260, .7); }
  function drillInto(c, r, big) {
    if (state.skip) return;
    const d = makeDrill(c), x = (c + .5) / COLS * 100, cell = board.clientHeight / ROWS, h = d.offsetHeight;
    const tipAt = row => (row + .55) * cell - h * .985;          // top offset that puts the bit's point at a row
    const s = syms[c] && syms[c][r];
    sfx('sfx_rumble', .7);
    const tl = gsap.timeline({ onComplete: () => d.remove() });
    const jit = gsap.to(d, { x: '+=2.5', duration: .028, repeat: -1, yoyo: true, ease: 'none' });
    tl.fromTo(d, { xPercent: -50, y: -h }, { y: tipAt(-0.4), duration: .16, ease: 'power2.in' });
    for (let row = 0; row <= r; row++) {                        // chew down through each cell on the way
      tl.to(d, { y: tipAt(row), duration: row === r ? .14 : .11, ease: 'none' })
        .call(() => {
          const t = syms[c] && syms[c][row]; crack(c, row); rubble(x, (row + .5) / ROWS * 100, row === r ? 6 : 3);
          sfx(row === r ? 'sfx_ore_crack' : 'sfx_cascade', row === r ? .9 : .35);
          if (t && row !== r) gsap.fromTo(t.el, { x: -4, scaleX: .88 }, { x: 0, scaleX: 1, duration: .25, ease: 'elastic.out(1,.4)' });
        });
    }
    const hold = big ? .7 : .5;                                  // drill hard into the target
    tl.call(() => { shake(big ? 1.5 : 1); if (s) gsap.fromTo(s.el, { x: -3 }, { x: 3, duration: .035, repeat: Math.round(hold / .035), yoyo: true, clearProps: 'x' }); })
      .to(d, { y: '+=' + cell * .1, duration: .07, repeat: Math.round(hold / .07) - 1, yoyo: true, ease: 'sine.inOut' });
    for (let i = 0; i < 6; i++) tl.call(() => rubble(x, (r + .55) / ROWS * 100, 3), null, `<${(i * hold / 6).toFixed(2)}`);
    tl.call(() => {                                              // the symbol bursts open
      jit.kill(); sfx('sfx_multiplier_explosion_b', .8); shake(big ? 1.8 : 1.2);
      burst('spark', 18, x, (r + .5) / ROWS * 100, 520, -90, 360, 400, .7);
      if (s) gsap.fromTo(s.el, { scale: 1.45, filter: 'brightness(2)' }, { scale: 1, filter: 'brightness(1)', duration: .45, ease: 'back.out(3)', clearProps: 'filter' });
    }).to(d, { y: -h * 1.1, duration: .22, ease: 'power3.in' });
    return tl;
  }
  // Anticipation: a spinning drill grinds into the top of the slowing reel until it stops.
  function grind(c) {
    const d = makeDrill(c), x = (c + .5) / COLS * 100, h = d.offsetHeight, cell = board.clientHeight / ROWS;
    const tl = gsap.timeline();
    tl.fromTo(d, { xPercent: -50, y: -h }, { y: cell * .45 - h, duration: .25, ease: 'power3.in' })
      .to(d, { x: '+=2.5', duration: .028, repeat: -1, yoyo: true, ease: 'none' });
    const sp = setInterval(() => rubble(x, 8, 2), 110);
    return () => { clearInterval(sp); tl.kill(); gsap.to(d, { y: -h * 1.1, duration: .2, ease: 'power2.in', onComplete: () => d.remove() }); };
  }
''' + s[b:]
# several drills at once overlap a little; wait for the longest
s = s.replace("if (hits.length && !state.skip) { hits.forEach(([c, r, big], i) => gsap.delayedCall(i * .18, () => drillInto(c, r, big))); await wait(.75 + hits.length * .18); }",
              "if (hits.length && !state.skip) { hits.forEach(([c, r, big], i) => gsap.delayedCall(i * .3, () => drillInto(c, r, big))); await wait(1.25 + Math.max(...hits.map(h => h[1])) * .11 + hits.length * .3); }")
# characters: per-sheet frame rate, and a short cross-fade from whatever was showing into the new action
s = s.replace("""    const P = { cur: 'idle', t: 0, done: null,
      play(name) { return new Promise(res => { if (!sheets[name]) return res(); if (this.done) this.done(); this.cur = name; this.t = 0; this.done = res; }); } };""",
"""    const P = { cur: 'idle', t: 0, done: null, prev: null, fade: 0,
      play(name) { return new Promise(res => { if (!sheets[name]) return res(); if (this.done) this.done(); this.prev = { s: sheets[this.cur], f: Math.floor(this.t) % (sheets[this.cur] || { n: 1 }).n }; this.fade = 1; this.cur = name; this.t = 0; this.done = res; }); } };
    const draw = (s, f, a) => { cx.globalAlpha = a; cx.drawImage(s.im, (f % s.cols) * s.fw, Math.floor(f / s.cols) * s.fh, s.fw, s.fh, dx, dy, dw, dh); };""")
s = s.replace("      P.t += dt / 1000 * 24 * (state.turbo ? 1.4 : 1); let f = Math.floor(P.t);",
              "      P.t += dt / 1000 * (s.fps || 24) * (state.turbo ? 1.4 : 1); let f = Math.floor(P.t);")
s = s.replace("        else { const d = P.done; P.done = null; P.cur = 'idle'; P.t = 0; f = 0; if (d) d(); return; }",
              "        else { const d = P.done; P.done = null; P.prev = { s, f: s.n - 1 }; P.fade = 1; P.cur = 'idle'; P.t = 0; f = 0; if (d) d(); return; }")
s = s.replace("      cx.drawImage(s.im, (f % s.cols) * s.fw, Math.floor(f / s.cols) * s.fh, s.fw, s.fh, dx, dy, dw, dh);",
              "      if (P.fade > 0 && P.prev && P.prev.s) { P.fade = Math.max(0, P.fade - dt / 140); draw(P.prev.s, P.prev.f, P.fade); draw(s, f, 1 - P.fade * .0); } else draw(s, f, 1);\n      cx.globalAlpha = 1;")
open(G, 'w', encoding='utf-8').write(s)

patch(H, [
    (".drill{position:absolute;z-index:7;pointer-events:none;width:calc(100% / 7 * .95);height:calc(100% / 6 * 2.6);object-fit:contain;transform-origin:50% 100%;filter:drop-shadow(0 6px 6px rgba(0,0,0,.5))}",
     ".drill{position:absolute;top:0;z-index:7;pointer-events:none;width:calc(100% / 7 * .95);aspect-ratio:456/1240;background:url(assets/drill_spin.webp) 0 0/1200% 100% no-repeat;animation:auger .4s steps(12) infinite;filter:drop-shadow(0 6px 6px rgba(0,0,0,.5))}\n"
     "@keyframes auger{to{background-position:-1200% 0}}\n"
     ".rock{width:calc(var(--cell) * .16);aspect-ratio:1;background:#8d819f;border:2px solid #1a0f2c;clip-path:polygon(20% 0,80% 10%,100% 55%,70% 100%,15% 85%,0 35%)}\n"
     ".crack{position:absolute;width:var(--cell);height:var(--cell);z-index:6;pointer-events:none;background:url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Cg fill='none' stroke='%23fff6d0' stroke-width='3' stroke-linecap='round'%3E%3Cpath d='M50 50 L30 20 L22 8M50 50 L78 26 L90 18M50 50 L70 80 L76 94M50 50 L22 70 L8 74M50 50 L52 12'/%3E%3C/g%3E%3C/svg%3E\") center/80% no-repeat;filter:drop-shadow(0 0 4px #ffb84a)}"),
])
patch(B, [
    ("UI2 = os.path.join(ART, 'ui2')",
     "AN = os.path.join(V12, 'anim', 'out')\n"
     "fr = sorted(f for f in os.listdir(os.path.join(AN, 'DrillSpin')) if f.endswith('.png'))\n"
     "strip = Image.new('RGBA', (228 * len(fr), 620))\n"
     "for i, f in enumerate(fr): strip.paste(Image.open(os.path.join(AN, 'DrillSpin', f)).resize((228, 620), Image.LANCZOS), (i * 228, 0))\n"
     "strip.save(os.path.join(A, 'drill_spin.webp'), 'WEBP', quality=90, method=4)\n"
     "UI2 = os.path.join(ART, 'ui2')"),
    ("        sheets[who][name] = {'src': 'assets/' + fn, 'n': len(fr), 'cols': cols, 'fw': fw, 'fh': fh}",
     "        sheets[who][name] = {'src': 'assets/' + fn, 'n': len(fr), 'cols': cols, 'fw': fw, 'fh': fh, 'fps': 30 if name == 'idle' else 24}"),
])
print('patched')
