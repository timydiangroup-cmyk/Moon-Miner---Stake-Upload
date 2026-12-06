# One-off: a drilled Wild bursts open (visual only): cracks and building shake while the drill holds, the shell
# splits into chunky pieces of the Wild's own art, rock chips and moon dust, an ore vein shows inside, then the
# Wild settles back into its clean cell. Cores keep their own burst.
#   python patch_wildburst.py <src/game.js> <src/index.html>
import sys
G, H = sys.argv[1:3]
def patch(path, pairs):
    s = open(path, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:90]); s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)

patch(G, [
    ("  function bore(c, row, { big = false, full = false, label = null, onHold = null, onOut = null } = {}) {",
     r"""  // ---- Wild burst ----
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
  function bore(c, row, { big = false, full = false, label = null, onHold = null, onOut = null, wild = false } = {}) {"""),
    ("    tl.call(() => { if (onHold) onHold(); shake(big ? 1.5 : 1); if (s) gsap.fromTo(s.el, { x: -3 }, { x: 3, duration: .035, repeat: Math.round(hold / .035), yoyo: true, clearProps: 'x' }); })",
     "    let cracks = null;\n"
     "    tl.call(() => { if (onHold) onHold(); shake(big ? 1.5 : 1);\n"
     "      if (s && wild) {   // build-up: cracks spread and the shake grows harder until it bursts\n"
     "        cracks = wildCracks(c, row, hold);\n"
     "        const sh = { a: 1 }; gsap.to(sh, { a: 6, duration: hold, ease: 'power2.in', onUpdate: () => gsap.set(s.el, { x: (Math.random() * 2 - 1) * sh.a, rotation: (Math.random() * 2 - 1) * sh.a * .6 }), onComplete: () => gsap.set(s.el, { x: 0, rotation: 0 }) });\n"
     "      } else if (s) gsap.fromTo(s.el, { x: -3 }, { x: 3, duration: .035, repeat: Math.round(hold / .035), yoyo: true, clearProps: 'x' }); })"),
    ("      burst('spark', 18, x, (row + .5) / ROWS * 100, 520, -90, 360, 400, .7);\n      if (s && !full) gsap.fromTo(s.el, { scale: 1.45, filter: 'brightness(2)' }, { scale: 1, filter: 'brightness(1)', duration: .45, ease: 'back.out(3)', clearProps: 'filter' });",
     "      if (s && wild && !full) wildBurst(s, c, row, cracks);\n"
     "      else { burst('spark', 18, x, (row + .5) / ROWS * 100, 520, -90, 360, 400, .7);\n"
     "        if (s && !full) gsap.fromTo(s.el, { scale: 1.45, filter: 'brightness(2)' }, { scale: 1, filter: 'brightness(1)', duration: .45, ease: 'back.out(3)', clearProps: 'filter' }); }"),
    ("    if (hits.length && !state.skip) await capQueue(async () => { for (const [c, r, big] of hits) await capDrill(c, r, { big }); await capHop(-1); });",
     "    if (hits.length && !state.skip) await capQueue(async () => { for (const [c, r, big] of hits) await capDrill(c, r, { big, wild: !big }); await capHop(-1); });"),
])
patch(H, [
    ("#fx{position:absolute;",
     ".wcrack{position:absolute;width:var(--cell);height:var(--cell);z-index:6;pointer-events:none;overflow:visible}\n"
     ".wcrack path{fill:none;stroke:#26262a;stroke-width:3.2;stroke-linecap:round;stroke-linejoin:round}\n"
     ".wpiece{position:absolute;width:var(--cell);height:var(--cell);z-index:6;pointer-events:none;background:center/contain no-repeat}\n"
     ".wcore{position:absolute;width:var(--cell);height:var(--cell);z-index:5;pointer-events:none}\n"
     "#fx{position:absolute;"),
])
print('patched')
