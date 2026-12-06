# One-off: Ganja-style cluster wins. Glowing outline around the cluster, a ripple through the winners with a
# shine, a win plaque that multipliers fly into, winners shatter into shards, dust on landing, rising pitch per
# cascade, and a punch on the HUD win counter.
#   python patch_wins.py <src/game.js> <src/index.html>
import sys
G, H = sys.argv[1:3]
def patch(path, pairs):
    s = open(path, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:90]); s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)

patch(H, [
    ("#fx{position:absolute;",
     ".outline{position:absolute;inset:0;width:100%;height:100%;z-index:4;pointer-events:none;overflow:visible;filter:drop-shadow(0 0 6px var(--oc)) drop-shadow(0 0 2px #fff)}\n"
     ".outline path{fill:none;stroke-linejoin:round;stroke-linecap:round;vector-effect:non-scaling-stroke}\n"
     ".outline .base{stroke:var(--oc);stroke-width:5}.outline .run{stroke:#fff;stroke-width:3;stroke-dasharray:.6 2.4;animation:run .9s linear infinite}\n"
     "@keyframes run{to{stroke-dashoffset:-3}}\n"
     ".wplq{position:absolute;z-index:9;pointer-events:none;display:flex;align-items:center;gap:.2em;padding:.12em .5em .12em .2em;border-radius:999px;white-space:nowrap;"
     "font-size:calc(var(--cell) * .36);color:#fff;-webkit-text-stroke:4px #1a0f2c;paint-order:stroke fill;background:linear-gradient(#5b3b9a,#2b1a52);border:3px solid #1a0f2c;box-shadow:0 0 0 2px var(--oc) inset,0 6px 0 rgba(0,0,0,.35)}\n"
     ".wplq img{width:1.3em;height:1.3em;object-fit:contain}.wplq.vein{background:linear-gradient(#ff5a76,#8a1030);font-size:calc(var(--cell) * .44)}\n"
     ".tok{position:absolute;z-index:10;pointer-events:none;font-size:calc(var(--cell) * .34);color:#ffd54f;-webkit-text-stroke:4px #1a0f2c;paint-order:stroke fill;white-space:nowrap}\n"
     ".shard{position:absolute;width:calc(var(--cell) / 2);height:calc(var(--cell) / 2);z-index:5;pointer-events:none;background-size:200% 200%;background-repeat:no-repeat}\n"
     "#fx{position:absolute;"),
])

s = open(G, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:90]; s = s.replace(a, b)

# sound with pitch
rep("  function sfx(name, v = .7) {\n    if (!state.sound || state.skip) return;\n    try { const a = (SND[name] = SND[name] || new Audio(`assets/snd/${name}.mp3`)).cloneNode(); a.volume = Math.min(1, v * vol.sfx); if (a.volume > 0) a.play().catch(() => {}); } catch (e) {}",
    "  function sfx(name, v = .7, rate = 1) {\n    if (!state.sound || state.skip) return;\n    try { const a = (SND[name] = SND[name] || new Audio(`assets/snd/${name}.mp3`)).cloneNode(); a.volume = Math.min(1, v * vol.sfx); a.playbackRate = rate; a.preservesPitch = false; if (a.volume > 0) a.play().catch(() => {}); } catch (e) {}")
# HUD win counter punches when it grows
rep("    const o = { v: winShown }; winShown = v;",
    "    const o = { v: winShown }; if (v > winShown) gsap.fromTo(el, { scale: 1.3 }, { scale: 1, duration: T(.35), ease: 'back.out(3)' }); winShown = v;")
# helpers
rep("  function shake(power = 1) {",
    r"""  const OC = { a: '#ff5ec4', b: '#a870ff', c: '#ffd54f', d: '#ff9a3c', e: '#5fe4ff', E: '#c77dff', D: '#6dff8a', C: '#ffd54f', B: '#ff5a6a', A: '#3fe0c8' };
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
  function shake(power = 1) {""")

# the win step
a = s.index("        case 'win': {"); b = s.index("        case 'tumble': {")
s = s[:a] + r"""        case 'win': {
          const winCells = [], lines = [], plaques = [];
          for (const w of e.wins) for (const [c, r] of w.positions) { const s = syms[c][r]; if (s && !winCells.includes(s)) winCells.push(s); }
          winCells.forEach(s => s && s.el.classList.add('win'));
          cascade++; const pitch = Math.min(1.6, 1 + (cascade - 1) * .09);
          sfx('sfx_multiplier_win', .55, pitch);
          for (const w of e.wins) {
            const col = OC[w.symbol] || '#ffd54f', [x, y] = center(w.positions);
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
""" + s[b:]
# a new spin resets the cascade pitch
rep("          reacted = false; spinWin = 0;", "          reacted = false; spinWin = 0; cascade = 0;")
# dust where new symbols land in a tumble
rep("          tl.fromTo(s.el, { yPercent: -(ROWS + 1) * 100 }, { yPercent: 0, duration: T(.38), ease: 'power2.in' }, delay)",
    "          if (keepMap) tl.call(() => burst('puff', 2, (c + .5) / COLS * 100, (r + .95) / ROWS * 100, 90, -90, 160, 120, .45), null, delay + T(.38));\n"
    "          tl.fromTo(s.el, { yPercent: -(ROWS + 1) * 100 }, { yPercent: 0, duration: T(.38), ease: 'power2.in' }, delay)")
open(G, 'w', encoding='utf-8').write(s)
print('patched')
