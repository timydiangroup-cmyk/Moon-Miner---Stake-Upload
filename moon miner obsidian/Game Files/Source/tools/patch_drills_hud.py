# One-off: craters sit behind the symbols, a HUD that never overlaps, and drills that bore into the reels
# (wild/core landings and anticipation reels) in place of the text callouts.
#   python patch_drills_hud.py <src/game.js> <src/index.html>
import sys
G, H = sys.argv[1:3]
def patch(path, pairs):
    s = open(path, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:90]); s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)

patch(H, [
    # craters: the hole is the floor of the cell, behind the symbol; only the multiplier badge is on top
    (".crater{position:absolute;width:var(--cell);height:var(--cell);pointer-events:none;z-index:3;display:flex;align-items:flex-end;justify-content:center}",
     ".crater{position:absolute;width:var(--cell);height:var(--cell);pointer-events:none}"),
    (".crater .ring{position:absolute;left:12%;right:12%;bottom:6%;height:30%;border-radius:50%;background:radial-gradient(ellipse at 50% 40%,#2a1c48 0 45%,#4a3a72 55%,transparent 72%);opacity:0}",
     ".crater .ring{position:absolute;inset:6%;z-index:1;border-radius:22%;background:radial-gradient(circle at 50% 55%,rgba(8,3,20,.85) 0 30%,rgba(60,40,100,.55) 48%,rgba(150,120,200,.25) 60%,transparent 70%);opacity:0;transition:opacity .2s}"),
    (".crater b{position:absolute;top:0;right:2%;font-size:calc(var(--cell) * .36);z-index:4;",
     ".crater b{position:absolute;top:2%;right:2%;z-index:5;font-size:calc(var(--cell) * .3);padding:0 .25em;border-radius:.5em;background:rgba(26,15,44,.75);"),
    (".crater.mult .ring{background:radial-gradient(ellipse at 50% 40%,#ff9a2e 0 30%,#7a3b10 50%,#4a3a72 60%,transparent 74%)}",
     ".crater.mult .ring{background:radial-gradient(circle at 50% 55%,rgba(255,170,60,.9) 0 22%,rgba(200,80,20,.6) 42%,rgba(255,140,40,.25) 60%,transparent 72%)}"),
    (".sym{position:absolute;width:var(--cell);height:var(--cell);will-change:transform}",
     ".sym{position:absolute;width:var(--cell);height:var(--cell);will-change:transform;z-index:2}"),
    # HUD: three groups spread across the bar, sizes shrink with the screen instead of overlapping
    ("#hud{position:fixed;left:0;right:0;bottom:0;padding:8px max(12px,env(safe-area-inset-right)) calc(8px + env(safe-area-inset-bottom)) max(12px,env(safe-area-inset-left));display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:10px;",
     "#hud{--b:clamp(32px,3.3vw,46px);position:fixed;left:0;right:0;bottom:0;z-index:10;padding:8px max(12px,env(safe-area-inset-right)) calc(8px + env(safe-area-inset-bottom)) max(12px,env(safe-area-inset-left));display:flex;justify-content:space-between;align-items:center;gap:clamp(6px,1.2vw,18px);"),
    (".grp{display:flex;align-items:center;gap:10px;min-width:0}", ".grp{display:flex;align-items:center;gap:clamp(4px,.8vw,10px);min-width:0;flex:none}"),
    ("button.ic{width:46px;height:46px;", "button.ic{width:var(--b);height:var(--b);"),
    ("#auto{width:46px;height:46px;", "#auto{width:var(--b);height:var(--b);"),
    ("#buyOpen{border:0;background:url(assets/ui_btn_buy.webp) center/100% 100% no-repeat;box-shadow:none;width:130px;height:58px;padding-left:44px;color:#fff;font-size:18px;",
     "#buyOpen{border:0;background:url(assets/ui_btn_buy.webp) center/100% 100% no-repeat;box-shadow:none;width:clamp(92px,9.5vw,130px);height:clamp(42px,4.2vw,58px);padding-left:clamp(30px,3.2vw,44px);color:#fff;font-size:clamp(14px,1.3vw,18px);"),
    (".plaque{background:url(assets/ui_plaque.webp) center/100% 100% no-repeat;padding:10px 26px 12px;text-align:center;min-width:150px}",
     ".plaque{background:url(assets/ui_plaque.webp) center/100% 100% no-repeat;padding:clamp(6px,.7vw,10px) clamp(16px,1.8vw,26px) clamp(8px,.8vw,12px);text-align:center;min-width:clamp(104px,11vw,150px)}"),
    (".val{font-size:19px;", ".val{font-size:clamp(14px,1.4vw,19px);"),
    ("#spin{width:92px;height:92px;", "#spin{width:clamp(62px,6.6vw,92px);height:clamp(62px,6.6vw,92px);"),
    ("@media (max-aspect-ratio:1/1){",
     "@media (max-width:1250px){#maxmode .t{display:none}}\n"
     ".drill{position:absolute;z-index:7;pointer-events:none;width:calc(100% / 7 * .95);height:calc(100% / 6 * 2.6);object-fit:contain;transform-origin:50% 100%;filter:drop-shadow(0 6px 6px rgba(0,0,0,.5))}\n"
     "@media (max-aspect-ratio:1/1){"),
])
s = open(H, encoding='utf-8').read()
a = s.index('<div id="hud">'); b = s.index('<div id="volume"')
s = s[:a] + '''<div id="hud">
  <div class="grp l">
    <button class="ic" id="info" type="button" aria-label="Game rules and paytable">i</button>
    <button class="ic" id="sound" type="button" aria-label="Music and sound volume" aria-pressed="true">♪</button>
    <div class="box plaque"><span class="lbl">Balance</span><span class="val" id="balance">0</span></div>
  </div>
  <div class="grp c">
    <button id="betDown" class="ic" type="button" aria-label="Lower bet">−</button>
    <div class="box" style="align-items:center"><span class="lbl">Bet</span><span class="val" id="bet">0</span></div>
    <button id="betUp" class="ic" type="button" aria-label="Raise bet">+</button>
    <button id="spin" type="button" aria-label="Spin">SPIN</button>
    <button id="auto" type="button">AUTO</button>
    <button id="turbo" class="ic" type="button" aria-label="Turbo" aria-pressed="false">⚡</button>
  </div>
  <div class="grp r">
    <label id="maxmode" title="Core Chance: Core symbols land more often (1.25× bet)"><input type="checkbox" id="ante"><img src="assets/sym_k.webp" alt=""><span class="t">CORE CHANCE</span></label>
    <button id="buyOpen" type="button">BUY</button>
    <div class="box plaque"><span class="lbl">Win</span><span class="val" id="win">0</span></div>
  </div>
</div>
''' + s[b:]
open(H, 'w', encoding='utf-8').write(s)

patch(G, [
    # drills replace the text callouts
    ("  const CALL = { W: ['DRILL!', '#ffb02e'], S: ['VAULT!', '#3ee0d0'], K: ['CORE!', '#ff4fa0'] };",
     "  const CALL = { W: 1, S: 1, K: 1 };\n"
     "  // A drill drops into the reel, bores into the cell with sparks and rock, and pulls back out.\n"
     "  function drillInto(c, r, big) {\n"
     "    if (state.skip) return;\n"
     "    const d = document.createElement('img'); d.className = 'drill'; d.src = 'assets/ui_giantdrill.webp'; board.appendChild(d);\n"
     "    const x = (c + .5) / COLS * 100, tipY = (r + .55) / ROWS * 100, h = d.offsetHeight / board.clientHeight * 100;\n"
     "    Object.assign(d.style, { left: x + '%', top: (tipY - h) + '%' }); const s = syms[c] && syms[c][r];\n"
     "    sfx('sfx_rumble', .6);\n"
     "    const tl = gsap.timeline({ onComplete: () => d.remove() });\n"
     "    tl.fromTo(d, { xPercent: -50, yPercent: -110 }, { yPercent: 0, duration: .22, ease: 'power3.in' })\n"
     "      .call(() => { sfx('sfx_ore_crack', .9); shake(big ? 1.3 : .8); })\n"
     "      .to(d, { x: '+=3', duration: .03, repeat: big ? 19 : 13, yoyo: true, ease: 'none' })\n"
     "      .to(d, { scaleY: .93, duration: .06, repeat: big ? 9 : 6, yoyo: true, ease: 'sine.inOut' }, '<')\n"
     "      .to(d, { yPercent: -120, duration: .25, ease: 'power2.in' });\n"
     "    const n = big ? 7 : 5;\n"
     "    for (let i = 0; i < n; i++) tl.call(() => { burst('spark', 4, x, tipY, 340, -90, 170, 520, .55); burst('puff', 2, x, tipY + 4, 160, -90, 130, 300, .6); }, null, .24 + i * .085);\n"
     "    if (s) tl.fromTo(s.el, { x: -2 }, { x: 2, duration: .04, repeat: big ? 15 : 11, yoyo: true, clearProps: 'x' }, .24)\n"
     "             .fromTo(s.el, { scale: 1.25 }, { scale: 1, duration: .35, ease: 'back.out(3)' }, big ? .85 : .66);\n"
     "    return tl;\n"
     "  }\n"
     "  // Anticipation: a drill grinds beside the slowing reel until it stops.\n"
     "  function grind(c) {\n"
     "    const d = document.createElement('img'); d.className = 'drill'; d.src = 'assets/ui_giantdrill.webp'; board.appendChild(d);\n"
     "    Object.assign(d.style, { left: ((c + .5) / COLS * 100) + '%', top: '-6%' });\n"
     "    const x = (c + .5) / COLS * 100;\n"
     "    const tl = gsap.timeline();\n"
     "    tl.fromTo(d, { xPercent: -50, yPercent: -100 }, { yPercent: -18, duration: .25, ease: 'power3.in' })\n"
     "      .to(d, { x: '+=3', duration: .03, repeat: -1, yoyo: true, ease: 'none' });\n"
     "    const sp = setInterval(() => burst('spark', 3, x, 22, 300, -90, 200, 500, .5), 90);\n"
     "    return () => { clearInterval(sp); tl.kill(); gsap.to(d, { yPercent: -110, duration: .2, ease: 'power2.in', onComplete: () => d.remove() }); };\n"
     "  }"),
    ("      if (anticip) tl.call(() => { st.classList.add('hot'); sfx('sfx_anticipation', .5); }, null, Math.max(0, t - 1.1));",
     "      let stopGrind = null;\n"
     "      if (anticip) tl.call(() => { st.classList.add('hot'); sfx('sfx_anticipation', .5); stopGrind = grind(c); }, null, Math.max(0, land - 1.1));\n"
     "      if (anticip) tl.call(() => { if (stopGrind) stopGrind(); }, null, land);"),
    ("for (let r = 0; r < ROWS; r++) { const k = cols[c][r]; if (CALL[k]) tl.call(() => { callout(CALL[k][0], c, r, CALL[k][1]); sfx(k === 'S' ? 'sfx_scatter_stop_' + Math.min(5, vaults) : 'sfx_multiplier_landing', .75); }, null, t - .05); }",
     "for (let r = 0; r < ROWS; r++) { const k = cols[c][r]; if (CALL[k]) tl.call(() => {\n"
     "        sfx(k === 'S' ? 'sfx_scatter_stop_' + Math.min(5, vaults) : 'sfx_multiplier_landing', .75);\n"
     "        if (k === 'S') { const im = st.children[r]; gsap.fromTo(im, { scale: 1.45 }, { scale: 1, duration: .45, ease: 'elastic.out(1,.4)' }); burst('spark', 14, (c + .5) / COLS * 100, (r + .5) / ROWS * 100, 380, -90, 360, 300, .7); }\n"
     "      }, null, land); }"),
    # landed specials get drilled once the board is real
    ("    for (let c = 0; c < COLS; c++) { syms.push([]); for (let r = 0; r < ROWS; r++) syms[c].push(makeSym(cols[c][r], c, r)); }\n    tint();\n  }",
     "    for (let c = 0; c < COLS; c++) { syms.push([]); for (let r = 0; r < ROWS; r++) syms[c].push(makeSym(cols[c][r], c, r)); }\n    tint();\n"
     "    const hits = []; cols.forEach((col, c) => col.forEach((k, r) => { if (k === 'W' || k === 'K') hits.push([c, r, k === 'K']); }));\n"
     "    if (hits.length && !state.skip) { hits.forEach(([c, r, big], i) => gsap.delayedCall(i * .18, () => drillInto(c, r, big))); await wait(.75 + hits.length * .18); }\n  }"),
])
print('patched')
