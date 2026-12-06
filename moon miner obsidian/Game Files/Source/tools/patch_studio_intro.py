# One-off: the Lifted Games studio intro from V11 (same layers, same timing curves), shown over the game while it loads.
#   python patch_studio_intro.py <v12 folder>
import sys, os
V = sys.argv[1]
def patch(path, pairs):
    s = open(path, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:90]); s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)

patch(os.path.join(V, 'build_front.py'), [
    ("UI = os.path.join(ART, 'ui')\n",
     "# Lifted Games studio intro layers (taken from the V11 build; brand colours, so no mute pass)\n"
     "for f in os.listdir(os.path.join(ART, 'studio')):\n"
     "    Image.open(os.path.join(ART, 'studio', f)).save(os.path.join(A, f[:-4] + '.webp'), 'WEBP', quality=92, method=4)\n"
     "UI = os.path.join(ART, 'ui')\n"),
    ("not f.startswith(('sym_', 'anim_', 'tframe_', 'ttl_', 'dig_', 'ui_wheel_ptr'))",
     "not f.startswith(('sym_', 'anim_', 'tframe_', 'ttl_', 'dig_', 'ui_wheel_ptr', 'studio_'))"),
])

patch(os.path.join(V, 'src', 'index.html'), [
    ("#cel{position:fixed;",
     "#studio{position:fixed;inset:0;z-index:100;background:#000;overflow:hidden;cursor:pointer}\n"
     "#studio .st{position:absolute;left:50%;top:50%;width:1024px;height:1024px;transform-origin:0 0}\n"
     "#studio .st>*{position:absolute;pointer-events:none}\n"
     "#studio .glow{border-radius:50%;background:radial-gradient(closest-side,rgba(255,255,255,1),rgba(255,255,255,.45) 40%,rgba(255,255,255,0));mix-blend-mode:screen}\n"
     "#studio .ring{border-radius:50%;border-style:solid;border-color:#fff3d0;box-sizing:border-box}\n"
     "#studio .shn{-webkit-mask:center/100% 100% no-repeat;mask:center/100% 100% no-repeat;overflow:hidden}\n"
     "#studio .shn i{position:absolute;width:150px;height:320px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,255,255,1),rgba(255,255,255,.45) 40%,rgba(255,255,255,0));mix-blend-mode:screen}\n"
     "#cel{position:fixed;"),
])

patch(os.path.join(V, 'src', 'game.js'), [
    ("  start();\n})();",
     r"""  // ---- Lifted Games studio intro (V11's layers and timing curves), over the game while it loads ----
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
    const st = document.createElement('div'); st.className = 'st'; root.appendChild(st);
    const box = (cls, x, y, w, h, tag = 'div') => { const e = document.createElement(tag); e.className = cls; Object.assign(e.style, { left: x + 'px', top: y + 'px', width: w + 'px', height: h + 'px' }); st.appendChild(e); return e; };
    const halo = box('glow', 82, -90, 860, 860); halo.style.filter = 'sepia(1) saturate(4) hue-rotate(-12deg)';   // warm amber glow
    const ring = box('ring', 520, 340, 0, 0);
    const imgs = LAYERS.map(([id, x, y, w, h, px, py]) => { const e = box('', x, y, w, h, 'img'); e.alt = ''; e.src = `assets/studio_${id}.webp`; e.style.transformOrigin = `${px - x}px ${py - y}px`; e.style.opacity = 0; return e; });
    const shn = box('shn', 277, 680, 470, 112); shn.style.webkitMaskImage = shn.style.maskImage = 'url(assets/studio_lifted.webp)';
    const sh = document.createElement('i'); shn.appendChild(sh);
    const flash = box('glow', 90, -90, 860, 860); flash.style.filter = 'sepia(.5) saturate(2)';
    document.body.appendChild(root);
    let t = 0, last = 0, done = false, out = false, waited = 0;
    const ready = Promise.all(imgs.map(e => e.decode().catch(() => {})));
    let loaded = false; ready.then(() => { loaded = true; });
    const finish = () => { if (out) return; out = true; done = true; gsap.ticker.remove(tick); gsap.to(root, { opacity: 0, duration: .35, ease: 'none', onComplete: () => root.remove() }); };
    root.addEventListener('pointerdown', finish);
    function tick(time) {
      const dt = Math.min(.05, last ? time - last : 0); last = time;
      if (!loaded) { waited += dt; if (waited > 8) finish(); return; }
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
})();"""),
])
print('patched')
