# One-off: natural reel roll. Same speed on every reel (filler length follows spin time), one custom ease:
# pull back, spin up, steady spin, decelerate into a small overshoot, settle; a soft squash on landing.
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
a = s.index("    for (let c = 0; c < COLS; c++) {\n      const N = 10 + c * 2")
b = s.index("      t += .13;\n    }", a) + len("      t += .13;\n    }")
new = r"""    CustomEase.create('reelRoll', 'M0,0 C0.05,-0.035 0.1,-0.04 0.15,-0.01 0.22,0.04 0.28,0.12 0.36,0.24 0.58,0.58 0.74,0.86 0.84,0.985 0.89,1.04 0.94,1.012 1,1');
    const SPEED = 24;                                   // cells per second at full speed
    for (let c = 0; c < COLS; c++) {
      if (hot) t += .9;                                 // anticipation: this reel keeps spinning
      const anticip = hot, dur = t - c * .05;
      const N = Math.max(8, Math.round(dur * SPEED * .62)), st = document.createElement('div'); st.className = 'strip'; st.style.left = (c * 100 / COLS) + '%';
      const oldCol = (old[c] || []).map(x => x ? x.k : 'a');
      const ks = [...cols[c], ...Array.from({ length: N }, () => FILL[Math.floor(Math.random() * FILL.length)]), ...(oldCol.length ? oldCol : cols[c])];
      st.innerHTML = ks.map((k, i) => `<img src="${img(k)}" alt=""${i >= ROWS && i < ROWS + N ? ' class="bl"' : ''}>`).join('');
      board.appendChild(st); strips.push(st);
      (old[c] || []).forEach(x => x && x.el.remove());
      const start = -(ROWS + N) * cell;
      tl.set(st, { y: start, force3D: true }, 0)
        .to(st, { y: 0, duration: dur, ease: 'reelRoll' }, c * .05)
        .call(() => { st.querySelectorAll('.bl').forEach(i => i.classList.remove('bl')); sfx('sfx_reel_stop_1', .45); st.classList.remove('hot'); }, null, t - .1)
        .fromTo(st, { scaleY: 1 }, { scaleY: .965, transformOrigin: '50% 100%', duration: .07, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, t - .08);
      if (anticip) tl.call(() => { st.classList.add('hot'); sfx('sfx_anticipation', .5); }, null, Math.max(0, t - 1.1));
      vaults += cols[c].filter(k => k === 'S').length; cores += cols[c].filter(k => k === 'K').length;
      for (let r = 0; r < ROWS; r++) { const k = cols[c][r]; if (CALL[k]) tl.call(() => { callout(CALL[k][0], c, r, CALL[k][1]); sfx(k === 'S' ? 'sfx_scatter_stop_' + Math.min(5, vaults) : 'sfx_multiplier_landing', .75); }, null, t - .05); }
      hot = c < COLS - 1 && (vaults >= 3 || cores >= 2);
      t += .14;
    }"""
s = s[:a] + new + s[b:]
s = s.replace("let t = .5, vaults = 0, cores = 0, hot = false;", "let t = .62, vaults = 0, cores = 0, hot = false;")
open(p, 'w', encoding='utf-8').write(s); print('ok')
