# One-off: Ganja-style big moments. A full-screen celebration (rotating rays, carved title slab, tiered count-up
# with slams, gem shower, character reactions) for big wins, bonus intros/outros and max win.
#   python patch_celebrate.py <src/game.js> <src/index.html>
import sys
G, H = sys.argv[1:3]
def patch(path, pairs):
    s = open(path, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:90]); s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)

patch(H, [
    ('<div id="overlay" hidden><div id="ov"></div></div>',
     '<div id="overlay" hidden><div id="ov"></div></div>\n'
     '<div id="cel" hidden><div class="rays"></div><div class="halo"></div><div class="shower"></div>'
     '<div class="stage"><img class="icon" alt=""><div class="plate"><span class="ttl"></span></div><div class="amt"></div><div class="sub"></div><button type="button">Collect</button></div></div>\n'
     '<div id="flash" hidden></div>'),
    ('#overlay{position:fixed;',
     '#cel{position:fixed;inset:0;z-index:26;display:grid;place-items:center;overflow:hidden;cursor:pointer;background:radial-gradient(circle at 50% 45%,rgba(40,14,80,.55),rgba(6,2,18,.9) 70%)}\n'
     '#cel .rays{position:absolute;left:50%;top:45%;width:170vmax;aspect-ratio:1;translate:-50% -50%;opacity:.4;will-change:transform;animation:rays 14s linear infinite;'
     'background:repeating-conic-gradient(from 0deg,var(--r1,#ffd54f) 0 6deg,transparent 6deg 18deg);-webkit-mask:radial-gradient(circle,#000 0 20%,transparent 62%);mask:radial-gradient(circle,#000 0 20%,transparent 62%)}\n'
     '#cel.t1 .rays{--r1:#ff9ad8;opacity:.5}#cel.t2 .rays{--r1:#8ff7ff;opacity:.55;animation-duration:9s}#cel.t3 .rays{--r1:#fff3a0;opacity:.65;animation-duration:6s}\n'
     '@keyframes rays{to{rotate:360deg}}\n'
     '#cel .halo{position:absolute;left:50%;top:45%;width:70vmin;aspect-ratio:1;translate:-50% -50%;border-radius:50%;background:radial-gradient(circle,rgba(255,220,120,.55),transparent 65%);animation:halo 1.6s ease-in-out infinite;will-change:transform,opacity}\n'
     '@keyframes halo{50%{scale:1.12;opacity:.7}}\n'
     '#cel .shower{position:absolute;inset:0;pointer-events:none}\n'
     '#cel .shower img{position:absolute;width:clamp(36px,5vmin,64px);will-change:transform}\n'
     '#cel .stage{position:relative;display:flex;flex-direction:column;align-items:center;gap:clamp(4px,1vh,12px);text-align:center;padding:16px}\n'
     '#cel .icon{width:clamp(110px,22vmin,220px);filter:drop-shadow(0 10px 18px rgba(0,0,0,.5))}\n'
     '#cel .plate{width:min(86vw,680px);aspect-ratio:1344/640;background:url(assets/ui_slab.webp) center/100% 100% no-repeat;display:grid;place-items:center;filter:drop-shadow(0 14px 22px rgba(0,0,0,.55))}\n'
     '#cel .ttl{font-size:clamp(30px,6.4vmin,76px);color:#ffd54f;-webkit-text-stroke:6px #1a0f2c;paint-order:stroke fill;text-shadow:0 7px 0 #1a0f2c;padding:0 9%;line-height:1.05}\n'
     '#cel.t1 .ttl{color:#ff9ad8}#cel.t2 .ttl{color:#8ff7ff}#cel.t3 .ttl{color:#fff3a0}\n'
     '#cel .amt{font-size:clamp(34px,8vmin,92px);color:#fff;-webkit-text-stroke:7px #1a0f2c;paint-order:stroke fill;text-shadow:0 7px 0 #1a0f2c;font-variant-numeric:tabular-nums;min-height:1.1em}\n'
     '#cel .sub{font-size:clamp(16px,2.4vmin,24px);color:#e9dcff;-webkit-text-stroke:3px #1a0f2c;paint-order:stroke fill}\n'
     '#cel button{font-size:clamp(16px,2vmin,22px);padding:10px 28px}\n'
     '#flash{position:fixed;inset:0;z-index:27;background:#fff;pointer-events:none}\n'
     '#overlay{position:fixed;'),
])

s = open(G, encoding='utf-8').read()
a = s.index('  function winTitle(x)'); b = s.index('  async function wheelSpin(prize)')
s = s[:a] + r'''  const TIERS = [[20, 'BIG STRIKE'], [50, 'MEGA STRIKE'], [100, 'EPIC HAUL'], [250, 'LEGENDARY LODE']];
  function winTitle(x) { let t = TIERS[0][1]; for (const [m, n] of TIERS) if (x >= m) t = n; return t; }
  // Full-screen celebration. Tap once to jump to the end, again to collect.
  function celebrate({ title, amount = null, sub = '', icon = '', btn = 'Collect', tiers = false, auto = 0, rain = 1 }) {
    const c = $('#cel'), b = bet(), stage = c.querySelector('.stage'), ttl = c.querySelector('.ttl'), amt = c.querySelector('.amt'), shower = c.querySelector('.shower');
    if ((REPLAY || state.skip || state.auto) && !auto) auto = state.skip ? 400 : 3200;
    c.className = ''; c.hidden = false; shower.innerHTML = '';
    const ic = c.querySelector('.icon'); ic.hidden = !icon; if (icon) ic.src = icon;
    ttl.textContent = sw(title); c.querySelector('.sub').textContent = sw(sub); c.querySelector('button').textContent = sw(btn);
    amt.hidden = amount === null; amt.textContent = amount === null ? '' : money(0);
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
    const setTier = i => {
      if (i <= tier) return; tier = i; c.className = 't' + i; ttl.textContent = sw(TIERS[i][1]);
      gsap.fromTo(ttl, { scale: 1.9 }, { scale: 1, duration: .45, ease: 'back.out(3)' }); shake(1 + i * .4);
      sfx('sfx_multiplier_landing', .9); for (let k = 0; k < 14; k++) drop(); if (i) side.play('win');
    };
    if (amount !== null) {
      const x = amount / b, reach = tiers ? TIERS.filter(([m]) => x >= m).length : 1;
      const o = { v: 0 }, dur = state.skip ? 0 : Math.min(9, 1.6 + reach * 1.9);
      if (tiers) setTier(0);
      count = gsap.to(o, { v: amount, duration: dur, ease: 'power1.inOut', delay: .35,
        onUpdate: () => { amt.textContent = money(Math.round(o.v * 100) / 100); if (tiers) TIERS.forEach(([m], i) => { if (o.v / b >= m) setTier(i); });
          if (!state.skip && Math.random() < .35) sfx('sfx_btn_general', .18); },
        onComplete: () => { amt.textContent = money(amount); gsap.fromTo(amt, { scale: 1.3 }, { scale: 1, duration: .4, ease: 'back.out(3)' }); sfx('sfx_scatter_win_v2', .8); } });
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
  function flash() { const f = $('#flash'); f.hidden = false; gsap.fromTo(f, { opacity: .95 }, { opacity: 0, duration: .55, ease: 'power2.out', onComplete: () => f.hidden = true }); }
  async function bigWin(total, b) {
    sfx('bgm_win', .6); sfx('sfx_bigwin_coinloop', .6);
    cap.play('bigwin'); side.play('wow');
    await celebrate({ title: winTitle(total / b), amount: total, sub: `${Math.round(total / b * 10) / 10}× your bet`, tiers: true });
  }
''' + s[b:]
s = s.replace("""          await overlay({ title: e.kind === 'core' ? 'DEEP CORE BONUS' : 'CRATER BONUS', imgSrc: img(e.kind === 'core' ? 'K' : 'S'),
            text: e.kind === 'core' ? `${e.spins} free spins. 7 drills bore a multiplier into every column, and craters stay all bonus.` : `${e.spins} free spins. Craters stay for the whole bonus.`, btn: 'Start mining' });
          bgm('bgm_freespin');""",
"""          cap.play('win'); side.play('wow');
          await celebrate({ title: e.kind === 'core' ? 'DEEP CORE BONUS' : 'CRATER BONUS', icon: img(e.kind === 'core' ? 'K' : 'S'), rain: .5,
            sub: e.kind === 'core' ? `${e.spins} FREE SPINS · 7 drills bore a multiplier into every column` : `${e.spins} FREE SPINS · craters stay all bonus`, btn: 'Start mining' });
          flash(); bgm('bgm_freespin');""")
s = s.replace("""          if (won >= b * 20) { cap.play('bigwin'); sfx('sfx_bigwin_coinloop', .6); }
          await countUp(won, { title: won > 0 ? 'BONUS COMPLETE' : 'THE VEIN RAN DRY', text: `${Math.round(won / b * 10) / 10}× your bet`, btn: 'Collect', auto: state.auto ? 3500 : 0 });""",
"""          if (won >= b * 20) { cap.play('bigwin'); side.play('wow'); sfx('sfx_bigwin_coinloop', .6); }
          await celebrate({ title: won > 0 ? 'BONUS COMPLETE' : 'THE VEIN RAN DRY', amount: won, sub: `${Math.round(won / b * 10) / 10}× your bet`, tiers: won >= b * 20, rain: won > 0 ? 1 : 0 });
          flash();""")
s = s.replace("          if (e.amount >= M.MAX_WIN) await countUp(total, { title: 'MAX WIN', text: '10,000× your bet', btn: 'Collect' });",
              "          if (e.amount >= M.MAX_WIN) { cap.play('bigwin'); side.play('wow'); await celebrate({ title: 'MAX WIN', amount: total, sub: '10,000× your bet', rain: 1.6 }); }")
for k in ("cap.play('win'); side.play('wow');\n          await celebrate({ title: e.kind", "tiers: won >= b * 20", "await celebrate({ title: 'MAX WIN'"):
    assert k in s, k
open(G, 'w', encoding='utf-8').write(s)
print('patched')
