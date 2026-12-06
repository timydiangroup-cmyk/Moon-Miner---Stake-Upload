# One-off: neon sweep of the remaining CSS/JS colours, the captain drills All or Nothing (no drill machine),
# the old drill CSS and the debug hook go.
#   python patch_sweep.py <src/game.js> <src/index.html>
import sys, re
G, H = sys.argv[1:3]
s = open(H, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:90]; s = s.replace(a, b)
rep("--tile:rgba(34,20,70,.72);--line:#3a2a66;--muted:#cfc4ee;--good:#5dff9a;", "--tile:rgba(40,40,44,.72);--line:#48484c;--muted:#bdb7aa;--good:#8a9a6a;")
# the neon glow layer was already switched off: remove it entirely
s = re.sub(r"#glow\{display:none;[^\n]*\n", "", s); s = re.sub(r"body\.bonus #glow\{[^\n]*\n", "", s)
s = s.replace('<div id="glow" aria-hidden="true"></div>', '')
s = re.sub(r"#cel \.rays\{[^\n]*\n", "", s); s = re.sub(r"#cel\.t1 \.rays\{[^\n]*\n", "", s); s = re.sub(r"#cel \.halo\{[^\n]*\n", "", s)
s = s.replace('<div class="rays"></div><div class="halo"></div>', '')
rep(".boremult{position:absolute;z-index:9;pointer-events:none;font-size:calc(var(--cell) * .62);color:#ffd54f;-webkit-text-stroke:6px #1a0f2c;paint-order:stroke fill;text-shadow:0 6px 0 #1a0f2c;",
    ".boremult{position:absolute;z-index:9;pointer-events:none;font-size:calc(var(--cell) * .62);color:#d0b25c;-webkit-text-stroke:6px #26262a;paint-order:stroke fill;text-shadow:0 5px 0 #26262a;")
rep(".sym.win img{filter:drop-shadow(0 0 10px #fff6a8) drop-shadow(0 0 4px #ffd54f)}", ".sym.win img{filter:brightness(1.12)}")
rep(".sym.win .sp{filter:drop-shadow(0 0 8px #fff6a8)}", ".sym.win .sp{filter:brightness(1.12)}")
rep("#maxmode input{accent-color:#ff7a2a;", "#maxmode input{accent-color:#a35f36;")
rep("#cel .amt span{font-size:clamp(40px,9vmin,100px);color:#ffd54f;-webkit-text-stroke:6px #1a0f2c;", "#cel .amt span{font-size:clamp(40px,9vmin,100px);color:#d0b25c;-webkit-text-stroke:6px #26262a;")
rep("stroke='%23fff6d0' stroke-width='3'", "stroke='%23d6d0c2' stroke-width='3'")
s = s.replace("filter:drop-shadow(0 0 4px #ffb84a)}", "}")
rep(".puff{width:calc(var(--cell) * .28);aspect-ratio:1;border-radius:50%;background:#e2ddf0;", ".puff{width:calc(var(--cell) * .28);aspect-ratio:1;border-radius:50%;background:#9a978f;")
rep(".float{position:absolute;font-size:calc(var(--cell) * .42);color:#fff;", ".float{position:absolute;font-size:calc(var(--cell) * .42);color:#e3ddcf;")
rep("#flash{position:fixed;inset:0;z-index:27;background:#fff;pointer-events:none}", "#flash{position:fixed;inset:0;z-index:27;background:#d6d0c2;pointer-events:none}")
s = re.sub(r"\.drill\{position:absolute;top:0;z-index:7;[^\n]*\n", "", s)
s = re.sub(r"\.callout[^\n]*\n", "", s)
rep('<div class="buy"><img src="assets/ui_giantdrill.webp" alt=""><span>All or Nothing</span><small>One giant drill: 10,000× or nothing</small>',
    '<div class="buy"><img src="assets/ui_capdrill.webp" alt=""><span>All or Nothing</span><small>The captain drills the whole board: 10,000× or nothing</small>')
s = s.replace("a giant drill slides down the board. If it stops covering the whole board the round pays 10,000× the bet, otherwise it pays nothing.",
              "the captain drills every column of the board. If he drills through all 6 rows the round pays 10,000× the bet; if he hits bedrock first it pays nothing.")
open(H, 'w', encoding='utf-8').write(s)

s = open(G, encoding='utf-8').read()
rep("            const col = OC[w.symbol] || '#ffd54f', [x, y] = center(w.positions);", "            const col = OC[w.symbol] || '#9c8650', [x, y] = center(w.positions);")
rep("    if (prize === 'core') burst('spark', 24, 50, 50, 420, -90, 360, 300, 1.4);\n", "")
# flash on screen moments: softer (it is off-white now)
s = s.replace("gsap.fromTo(f, { opacity: .95 }, { opacity: 0, duration: .55,", "gsap.fromTo(f, { opacity: .4 }, { opacity: 0, duration: .5,")
# All or Nothing: the captain drills each column to the depth the round reached; all 6 rows is the max win
a = s.index("  async function giantDrill(e) {"); b = s.index("  /* ---------- round playback ---------- */")
s = s[:a] + r"""  async function giantDrill(e) {
    // All or Nothing: the captain drills every column to the depth this round reaches. Through all 6 rows pays
    // 10,000x; anything less hits bedrock and pays nothing. (Outcome comes from the book; this only shows it.)
    const rows = e.covered ? ROWS : e.stopRow;
    if (state.skip) { capSnapHome(); if (!e.covered) await overlay({ title: 'SO CLOSE', text: `The captain hit bedrock after ${rows} of ${ROWS} rows.`, btn: 'Continue' }); return; }
    sfx('sfx_rumble', .9);
    await capQueue(async () => {
      for (let c = 0; c < COLS; c++) {
        if (rows > 0) await capDrill(c, rows - 1, { full: rows >= ROWS, big: c === COLS - 1 && e.covered });
        else { await capHop(c); await cap.play('plant', { fade: false }); cap.loopOn('dloop'); const stop = grindFx(c); await wait(.7); stop(); await cap.play('pull', { fade: false }); }
        if (!e.covered && c === COLS - 1) { sfx('sfx_btn_general', .6); shake(.8); }
      }
      await capHop(-1);
    });
    if (e.covered) { sfx('sfx_thunder', 1); shake(2.5); burst('gem', 30, 50, 50, 600, -90, 300, 700, 1.8, img('E')); await wait(.8); }
    else await overlay({ title: 'SO CLOSE', text: `The captain hit bedrock after ${rows} of ${ROWS} rows.`, btn: 'Continue' });
  }

""" + s[b:]
s = re.sub(r"  if \(qs\.get\('debug'\) === '1'\) window\.MMDBG = [^\n]*\n", "", s)
open(G, 'w', encoding='utf-8').write(s)
print('patched')
