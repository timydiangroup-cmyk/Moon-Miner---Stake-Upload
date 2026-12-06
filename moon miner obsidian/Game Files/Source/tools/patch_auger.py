# One-off: the reel-wide auger (Remotion) takes over the reel, the way the reference game's feature takes a column:
# it bores down out of the top edge, churning every symbol in its path, drills the target hard, and pulls out.
# Deep Core: it bores each column top to bottom and leaves a glowing shaft with the column's ×multiplier.
#   python patch_auger.py <src/game.js> <src/index.html> <build_front.py>
import sys
G, H, B = sys.argv[1:4]
def patch(path, pairs):
    s = open(path, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:90]); s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)

patch(H, [
    ("#fx{position:absolute;",
     ".auger{position:absolute;top:0;z-index:7;pointer-events:none;width:calc(100% / 7);aspect-ratio:240/1500;background:url(assets/auger_spin.webp) 0 0/1200% 100% no-repeat;animation:auger .32s steps(12) infinite;filter:drop-shadow(0 0 10px rgba(255,200,90,.55))}\n"
     ".bore{position:absolute;top:0;z-index:3;pointer-events:none;width:calc(100% / 7);height:0;background:linear-gradient(90deg,rgba(255,170,50,0),rgba(255,190,70,.38) 30%,rgba(255,240,180,.55) 50%,rgba(255,190,70,.38) 70%,rgba(255,170,50,0));box-shadow:0 0 18px rgba(255,180,60,.6)}\n"
     ".boremult{position:absolute;z-index:9;pointer-events:none;font-size:calc(var(--cell) * .62);color:#ffd54f;-webkit-text-stroke:6px #1a0f2c;paint-order:stroke fill;text-shadow:0 6px 0 #1a0f2c;white-space:nowrap}\n"
     "#fx{position:absolute;"),
])

s = open(G, encoding='utf-8').read()
a = s.index("  function makeDrill(c) {")
b = s.index("  function callout(text, c, r, color) {")
s = s[:a] + r"""  function makeDrill(c) {           // the reel-wide auger, clipped by the board so it comes out of the top edge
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
  function bore(c, row, { big = false, full = false, label = null } = {}) {
    if (state.skip) return null;
    const d = makeDrill(c), g = makeBore(c), x = (c + .5) / COLS * 100, cell = board.clientHeight / ROWS, h = d.offsetHeight;
    const tipAt = r => (r + .62) * cell - h * .99;
    const s = syms[c] && syms[c][row];
    sfx('sfx_rumble', .75);
    const tl = gsap.timeline({ onComplete: () => d.remove() });
    const jit = gsap.to(d, { x: '+=2', duration: .03, repeat: -1, yoyo: true, ease: 'none' });
    const dust = setInterval(() => burst('rock', 1, x, Math.max(2, (gsap.getProperty(d, 'y') + h) / board.clientHeight * 100), 300, -90, 200, 800, .6), 70);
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
    tl.call(() => { shake(big ? 1.5 : 1); if (s) gsap.fromTo(s.el, { x: -3 }, { x: 3, duration: .035, repeat: Math.round(hold / .035), yoyo: true, clearProps: 'x' }); })
      .to(d, { y: '+=' + cell * .08, duration: .06, repeat: Math.round(hold / .06) - 1, yoyo: true, ease: 'sine.inOut' });
    tl.call(() => {
      clearInterval(dust); jit.kill(); sfx('sfx_multiplier_explosion_b', .8); shake(big ? 1.8 : 1.2);
      burst('spark', 18, x, (row + .5) / ROWS * 100, 520, -90, 360, 400, .7);
      if (s && !full) gsap.fromTo(s.el, { scale: 1.45, filter: 'brightness(2)' }, { scale: 1, filter: 'brightness(1)', duration: .45, ease: 'back.out(3)', clearProps: 'filter' });
      if (label) {
        const m = document.createElement('div'); m.className = 'boremult'; m.textContent = label; m.style.left = x + '%'; m.style.top = '8%'; board.appendChild(m);
        gsap.timeline({ onComplete: () => m.remove() }).fromTo(m, { xPercent: -50, scale: 0, rotation: -15 }, { scale: 1, rotation: 0, duration: .35, ease: 'back.out(3)' }).to(m, { opacity: 0, y: -20, duration: .4 }, '+=.9');
      }
    }).to(d, { y: -h * 1.02, duration: .24, ease: 'power3.in', onUpdate: () => { g.style.height = Math.max(0, gsap.getProperty(d, 'y') + h * .97) + 'px'; } })
      .to(g, { opacity: 0, duration: full ? .9 : .3, onComplete: () => g.remove() }, full ? '+=.5' : '<');
    return tl;
  }
  function drillInto(c, r, big) { return bore(c, r, { big }); }
  // Anticipation: the auger spins in at the top of the slowing reel and grinds until it stops.
  function grind(c) {
    const d = makeDrill(c), x = (c + .5) / COLS * 100, h = d.offsetHeight, cell = board.clientHeight / ROWS;
    const tl = gsap.timeline();
    tl.fromTo(d, { y: -h }, { y: cell * .5 - h, duration: .25, ease: 'power3.in' })
      .to(d, { x: '+=2', duration: .03, repeat: -1, yoyo: true, ease: 'none' });
    const sp = setInterval(() => rubble(x, 8, 2), 110);
    return () => { clearInterval(sp); tl.kill(); gsap.to(d, { y: -h * 1.02, duration: .2, ease: 'power2.in', onComplete: () => d.remove() }); };
  }
""" + s[b:]
a = s.index("        case 'drills': {"); b = s.index("        case 'freeSpinStart': {")
s = s[:a] + r"""        case 'drills': {
          // Deep Core: an auger bores each column top to bottom, left to right, and sets its multiplier
          for (let c = 0; c < COLS; c++) {
            const v = e.columns[c], tl = bore(c, ROWS - 1, { full: true, big: v === 'MAX' || v >= 16, label: v === 'MAX' ? 'MAX VEIN!' : '×' + v });
            if (tl) await new Promise(r => tl.eventCallback('onComplete', () => { tl.eventCallback('onComplete', null); r(); setTimeout(() => {}, 0); }) || r);
            const cur = craters.slice(); e.craters.slice(c * ROWS, c * ROWS + ROWS).forEach((val, r) => cur[c * ROWS + r] = val); setCraters(cur, true);
            if (v === 'MAX') { sfx('sfx_thunder', 1); shake(2); }
          }
          await wait(.5);
          break;
        }
""" + s[b:]
open(G, 'w', encoding='utf-8').write(s)

patch(B, [
    ("strip.save(os.path.join(A, 'drill_spin.webp'), 'WEBP', quality=90, method=4)",
     "strip.save(os.path.join(A, 'drill_spin.webp'), 'WEBP', quality=90, method=4)\n"
     "fr = sorted(f for f in os.listdir(os.path.join(AN, 'AugerBit')) if f.endswith('.png'))\n"
     "strip = Image.new('RGBA', (160 * len(fr), 1000))\n"
     "for i, f in enumerate(fr): strip.paste(Image.open(os.path.join(AN, 'AugerBit', f)).resize((160, 1000), Image.LANCZOS), (i * 160, 0))\n"
     "strip.save(os.path.join(A, 'auger_spin.webp'), 'WEBP', quality=90, method=4)"),
])
print('patched')
