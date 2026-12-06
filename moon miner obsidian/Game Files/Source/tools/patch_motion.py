# One-off: reel spins, callout bubbles, symbol idle motion and a shining background.
#   python patch_motion.py <src/game.js> <src/index.html>
import sys
G, H = sys.argv[1], sys.argv[2]

s = open(G, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)

# symbols: inner wrapper (breathing) + image (wiggles) + glint masked to the symbol's own shape
rep("    el.innerHTML = `<img src=\"${img(k)}\" alt=\"${NAMES[k]}\">`; board.appendChild(el);",
    "    el.innerHTML = `<i class=\"b\" style=\"animation-delay:-${(Math.random() * 3).toFixed(2)}s\"><img src=\"${img(k)}\" alt=\"${NAMES[k]}\"><span class=\"gl\"></span></i>`; board.appendChild(el);\n"
    "    setMask(el, k);")
rep("  function tint() {",
    "  function setMask(el, k) { const g = el.querySelector('.gl'); g.style.webkitMaskImage = g.style.maskImage = `url(${img(k)})`; }\n"
    "  function setSymImg(s, k) { s.k = k; s.el.querySelector('img').src = img(k); setMask(s.el, k); }\n"
    "  function tint() {")
rep("s.k = e.symbol; s.el.firstChild.src = img(e.symbol); tileAt(c, r)", "setSymImg(s, e.symbol); tileAt(c, r)")
rep("const s = syms[c][r]; s.k = e.symbol; s.el.firstChild.src = img(e.symbol); }", "const s = syms[c][r]; setSymImg(s, e.symbol); }")

# reel spin for every fresh board (base and free spins); tumbles keep the drop-in
rep("          await clearBoard();\n          await dropIn(e.board);\n          break;",
    "          await spinReels(e.board);\n          break;")
rep("  const countOn = (b, k) => b.flat().filter(s => s && s.k === k).length;",
    r"""  const countOn = (b, k) => b.flat().filter(s => s && s.k === k).length;
  const CALL = { W: ['DRILL!', '#ffb02e'], S: ['VAULT!', '#3ee0d0'], K: ['CORE!', '#ff4fa0'] };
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
    const old = syms; syms = [];
    if (state.skip) { old.flat().forEach(x => x && x.el.remove()); tint(); return dropIn(cols); }
    const cell = board.clientHeight / ROWS, strips = [], tl = gsap.timeline();
    let t = .5, vaults = 0, cores = 0, hot = false;
    sfx('sfx_btn_spin', .4);
    for (let c = 0; c < COLS; c++) {
      const N = 10 + c * 2, st = document.createElement('div'); st.className = 'strip'; st.style.left = (c * 100 / COLS) + '%';
      const oldCol = (old[c] || []).map(x => x ? x.k : 'a');
      const ks = [...cols[c], ...Array.from({ length: N }, () => FILL[Math.floor(Math.random() * FILL.length)]), ...(oldCol.length ? oldCol : cols[c])];
      st.innerHTML = ks.map((k, i) => `<img src="${img(k)}" alt=""${i >= ROWS && i < ROWS + N ? ' class="bl"' : ''}>`).join('');
      board.appendChild(st); strips.push(st);
      (old[c] || []).forEach(x => x && x.el.remove());
      const start = -(ROWS + N) * cell;
      if (hot) t += .75;                               // anticipation: this reel spins longer
      const anticip = hot;
      tl.set(st, { y: start }, 0)
        .to(st, { y: start - cell * .22, duration: .12, ease: 'power1.out' }, c * .04)
        .to(st, { y: 0, duration: t - c * .04 - .12, ease: 'back.out(1.25)' }, c * .04 + .12)
        .call(() => {
          st.querySelectorAll('.bl').forEach(i => i.classList.remove('bl'));
          sfx('sfx_reel_stop_1', .45);
          if (anticip) { st.classList.remove('hot'); }
        }, null, t - .12);
      if (anticip) tl.call(() => { st.classList.add('hot'); sfx('sfx_anticipation', .5); }, null, Math.max(0, t - 1));
      vaults += cols[c].filter(k => k === 'S').length; cores += cols[c].filter(k => k === 'K').length;
      for (let r = 0; r < ROWS; r++) { const k = cols[c][r]; if (CALL[k]) tl.call(() => { callout(CALL[k][0], c, r, CALL[k][1]); sfx(k === 'S' ? 'sfx_scatter_stop_' + Math.min(5, vaults) : 'sfx_multiplier_landing', .75); }, null, t - .1); }
      hot = c < COLS - 1 && (vaults >= 3 || cores >= 2);
      t += .13;
    }
    await tl;
    strips.forEach(st => st.remove());
    for (let c = 0; c < COLS; c++) { syms.push([]); for (let r = 0; r < ROWS; r++) syms[c].push(makeSym(cols[c][r], c, r)); }
    tint();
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
      else if (roll < .8) gsap.fromTo(x.el.querySelector('img'), { rotation: 0 }, { rotation: 7, duration: .7, ease: CustomWiggle.create('idleW', { wiggles: 5, type: 'easeOut' }) });
      else gsap.fromTo(x.el.querySelector('img'), { y: 0 }, { y: -cellPx() * .12, duration: .18, yoyo: true, repeat: 1, ease: 'power2.out' });
    }
  }, 650);
  const cellPx = () => board.clientHeight / ROWS;""")

# shining background: twinkles, drifting dust and a light sweep on a canvas, plus pulsing neon glow
rep("  addEventListener('resize', setBg);",
    r"""  addEventListener('resize', setBg);
  (function shine() {
    const cv = $('#sparkle'), cx = cv.getContext('2d'); let W = 0, H = 0, dpr = 1;
    const fit = () => { dpr = Math.min(2, devicePixelRatio || 1); W = cv.width = innerWidth * dpr; H = cv.height = innerHeight * dpr; };
    fit(); addEventListener('resize', fit);
    const stars = Array.from({ length: 90 }, () => ({ x: Math.random(), y: Math.random(), s: .6 + Math.random() * 1.6, p: Math.random() * 6.28, v: .6 + Math.random() * 1.8, c: Math.random() }));
    const dust = Array.from({ length: 60 }, () => ({ x: Math.random(), y: Math.random(), s: .5 + Math.random() * 1.5, v: .004 + Math.random() * .012, w: Math.random() * 6.28 }));
    let sweep = -1, next = 3;
    function star(x, y, r, a, col) {
      cx.globalAlpha = a; cx.fillStyle = col; cx.beginPath();
      cx.moveTo(x, y - r * 3); cx.quadraticCurveTo(x, y, x + r * 3, y); cx.quadraticCurveTo(x, y, x, y + r * 3); cx.quadraticCurveTo(x, y, x - r * 3, y); cx.quadraticCurveTo(x, y, x, y - r * 3); cx.fill();
      cx.globalAlpha = a * .5; cx.beginPath(); cx.arc(x, y, r * 1.4, 0, 6.28); cx.fill();
    }
    gsap.ticker.add((time, dt) => {
      if (REDUCED || document.hidden) return;
      cx.clearRect(0, 0, W, H); const bonus = document.body.classList.contains('bonus');
      const pal = bonus ? ['#fff3b0', '#ffd54f', '#8ff7ff', '#ff9ad8'] : ['#ffb3f0', '#8fe3ff', '#e9c8ff', '#ffffff'];
      for (const s of stars) { const a = Math.max(0, Math.sin(time * s.v + s.p)) ** 3; if (a > .02) star(s.x * W, s.y * H, s.s * dpr, a * .9, pal[Math.floor(s.c * pal.length)]); }
      for (const d of dust) {
        d.y -= d.v * dt / 1000 * 3; if (d.y < -.02) { d.y = 1.02; d.x = Math.random(); }
        cx.globalAlpha = .35; cx.fillStyle = pal[0]; cx.beginPath(); cx.arc((d.x + Math.sin(time * .6 + d.w) * .01) * W, d.y * H, d.s * dpr, 0, 6.28); cx.fill();
      }
      next -= dt / 1000; if (next <= 0 && sweep < 0) { sweep = 0; next = 5 + Math.random() * 4; }
      if (sweep >= 0) {
        sweep += dt / 1000 / 1.6; const x = (-0.3 + sweep * 1.6) * W, g = cx.createLinearGradient(x - W * .12, 0, x + W * .12, H * .4);
        g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, 'rgba(255,255,255,.13)'); g.addColorStop(1, 'rgba(255,255,255,0)');
        cx.globalAlpha = 1; cx.fillStyle = g; cx.fillRect(0, 0, W, H); if (sweep >= 1) sweep = -1;
      }
      cx.globalAlpha = 1;
    });
  })();""")
open(G, 'w', encoding='utf-8').write(s)

h = open(H, encoding='utf-8').read()
def hrep(a, b):
    global h
    assert h.count(a) == 1, a[:80]
    h = h.replace(a, b)
hrep('<div id="bg"></div><div id="bg2"></div>', '<div id="bg"></div><div id="bg2"></div><div id="glow" aria-hidden="true"></div><canvas id="sparkle" aria-hidden="true"></canvas>')
hrep('[hidden]{display:none!important}', '''[hidden]{display:none!important}
#glow{position:fixed;inset:0;pointer-events:none;mix-blend-mode:screen;background:radial-gradient(40% 30% at 22% 8%,rgba(255,80,220,.55),transparent 70%),radial-gradient(40% 30% at 78% 8%,rgba(60,230,255,.45),transparent 70%),radial-gradient(30% 40% at 6% 55%,rgba(255,90,220,.25),transparent 70%),radial-gradient(30% 40% at 94% 55%,rgba(80,255,240,.22),transparent 70%);animation:neon 3.2s ease-in-out infinite}
body.bonus #glow{background:radial-gradient(35% 45% at 50% 30%,rgba(255,210,80,.5),transparent 70%),radial-gradient(30% 40% at 12% 40%,rgba(255,80,200,.35),transparent 70%),radial-gradient(30% 40% at 88% 40%,rgba(255,220,90,.35),transparent 70%)}
@keyframes neon{0%,100%{opacity:.45}45%{opacity:.85}52%{opacity:.6}58%{opacity:.9}}
#sparkle{position:fixed;inset:0;width:100%;height:100%;pointer-events:none}
.sym i.b{position:absolute;inset:0;display:block;animation:breathe 2.8s ease-in-out infinite;transform-origin:50% 90%}
@keyframes breathe{0%,100%{transform:scale(1,1)}50%{transform:scale(1.035,.97) translateY(1.5%)}}
.sym .gl{position:absolute;inset:0;background:linear-gradient(110deg,transparent 38%,rgba(255,255,255,.85) 50%,transparent 62%) 160% 0/250% 100% no-repeat;-webkit-mask-size:contain;mask-size:contain;-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat;-webkit-mask-position:center;mask-position:center;mix-blend-mode:screen;pointer-events:none}
.strip{position:absolute;top:0;width:calc(100% / 7);display:flex;flex-direction:column;will-change:transform;z-index:2}
.strip img{width:100%;aspect-ratio:1;object-fit:contain;display:block;filter:drop-shadow(0 4px 2px rgba(0,0,0,.45))}
.strip img.bl{filter:blur(2.5px) brightness(1.15);transform:scaleY(1.18)}
.strip.hot{box-shadow:inset 0 0 0 3px #ffd54f,0 0 24px 6px rgba(255,213,79,.75)}
.callout{position:absolute;z-index:8;pointer-events:none;width:calc(var(--cell) * 1.5);aspect-ratio:1;display:grid;place-items:center}
.callout i{position:absolute;inset:0;clip-path:polygon(50% 0,61% 22%,85% 12%,78% 37%,100% 50%,78% 63%,85% 88%,61% 78%,50% 100%,39% 78%,15% 88%,22% 63%,0 50%,22% 37%,15% 12%,39% 22%);filter:drop-shadow(0 0 0 #1a0f2c)}
.callout b{position:relative;font-size:calc(var(--cell) * .34);color:#fff;-webkit-text-stroke:4px #1a0f2c;paint-order:stroke fill;transform:rotate(-6deg)}
@media (prefers-reduced-motion:reduce){.sym i.b,#glow{animation:none}}''')
open(H, 'w', encoding='utf-8').write(h)
print('patched')
