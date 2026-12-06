# One-off: updates v12/src/game.js for the Ganja-style modes, gem tiles, MAX veins and volume sliders.
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)

# symbols and gem tiles
rep("const FILE = { a: 'l1', b: 'l2', c: 'l3', d: 'l4', e: 'l5', E: 'h5', D: 'h4', C: 'h3', B: 'h2', A: 'h1', W: 'w', S: 's', M: 'm' };",
    "const FILE = { a: 'l1', b: 'l2', c: 'l3', d: 'l4', e: 'l5', E: 'h5', D: 'h4', C: 'h3', B: 'h2', A: 'h1', W: 'w', S: 's', K: 'k' };")
rep("const TINT = { a: '#7a2a6e', b: '#4f2c86', c: '#7a5a12', d: '#7a3c12', e: '#1f5a78', E: '#5a2a7a', D: '#245a3a', C: '#6b5310', B: '#6e2230', A: '#3a3f5c', W: '#8a5a00', S: '#1c5f5f', M: '#7a1830' };",
    "const TILE = { a: 'pink', b: 'violet', c: 'gold', d: 'orange', e: 'cyan', E: 'violet', D: 'green', C: 'gold', B: 'red', A: 'teal', W: 'orange', S: 'teal', K: 'red' };\n"
    "  const tileBg = k => k ? `url(assets/tile_${TILE[k]}.webp)` : 'url(assets/tile_purple.webp)';")
rep("tileAt(c, r).firstChild.style.background = TINT[k];", "tileAt(c, r).firstChild.style.backgroundImage = tileBg(k);")
rep("function tint() { for (let c = 0; c < COLS; c++) for (let r = 0; r < ROWS; r++) { const s = syms[c] && syms[c][r]; tileAt(c, r).firstChild.style.background = s ? TINT[s.k] : ''; } }",
    "function tint() { for (let c = 0; c < COLS; c++) for (let r = 0; r < ROWS; r++) { const s = syms[c] && syms[c][r]; tileAt(c, r).firstChild.style.backgroundImage = tileBg(s && s.k); } }")
rep("tileAt(c, r).firstChild.style.background = TINT[e.symbol];", "tileAt(c, r).firstChild.style.backgroundImage = tileBg(e.symbol);")

# MAX veins on the crater layer
rep("d.classList.toggle('on', v >= 1); d.classList.toggle('mult', v >= 2); d.querySelector('b').textContent = v >= 2 ? '×' + v : '';",
    "d.classList.toggle('on', v >= 1); d.classList.toggle('mult', v >= 2); d.querySelector('b').textContent = v === M.VEIN ? 'MAX' : v >= 2 ? '×' + v : '';")

# volume: music and sound effects sliders
rep("const SND = {}, music = { cur: null };", "const SND = {}, music = { cur: null }, vol = { music: .6, sfx: .8 };")
rep("try { const a = (SND[name] = SND[name] || new Audio(`assets/snd/${name}.mp3`)).cloneNode(); a.volume = vol; a.play().catch(() => {}); } catch (e) {}",
    "try { const a = (SND[name] = SND[name] || new Audio(`assets/snd/${name}.mp3`)).cloneNode(); a.volume = Math.min(1, v * vol.sfx); if (a.volume > 0) a.play().catch(() => {}); } catch (e) {}")
rep("function sfx(name, vol = .7) {", "function sfx(name, v = .7) {")
rep("if (state.sound) { a.play().catch(() => {}); gsap.to(a, { volume: .35, duration: .8 }); }",
    "if (state.sound) { a.play().catch(() => {}); gsap.to(a, { volume: .6 * vol.music, duration: .8 }); }")
rep("function save() { if (LIVE) return; try { localStorage.setItem(STORE, JSON.stringify({ balance: state.balance, betIdx: state.betIdx, turbo: state.turbo, sound: state.sound })); } catch (e) {} }",
    "function save() { try { localStorage.setItem(STORE, JSON.stringify({ balance: LIVE ? undefined : state.balance, betIdx: state.betIdx, turbo: state.turbo, sound: state.sound, vol })); } catch (e) {} }")
rep("state.turbo = !!d.turbo; if (typeof d.sound === 'boolean') state.sound = d.sound;",
    "state.turbo = !!d.turbo; if (typeof d.sound === 'boolean') state.sound = d.sound;\n      if (d.vol && typeof d.vol.music === 'number') { vol.music = d.vol.music; vol.sfx = d.vol.sfx; }")
rep("$('#sound').onclick = () => { state.sound = !state.sound; if (music.cur) { if (state.sound) music.cur.a.play().catch(() => {}); else music.cur.a.pause(); } updateUI(); save(); };",
    "$('#sound').onclick = () => { $('#volume').hidden = !$('#volume').hidden; };\n"
    "  function setVol(kind, v) {\n"
    "    vol[kind] = v / 100; $(kind === 'music' ? '#volMusicV' : '#volSfxV').textContent = v;\n"
    "    state.sound = vol.music > 0 || vol.sfx > 0;\n"
    "    if (music.cur) { music.cur.a.volume = .6 * vol.music; if (vol.music > 0 && state.sound && music.cur.a.paused) music.cur.a.play().catch(() => {}); }\n"
    "    updateUI(); save();\n  }\n"
    "  $('#volMusic').oninput = e => setVol('music', +e.target.value);\n"
    "  $('#volSfx').oninput = e => setVol('sfx', +e.target.value);\n"
    "  document.addEventListener('click', e => { if (!$('#volume').hidden && !e.target.closest('#volume, #sound')) $('#volume').hidden = true; });")
rep("load(); setBg();", "load(); setBg();\n    $('#volMusic').value = Math.round(vol.music * 100); $('#volMusicV').textContent = Math.round(vol.music * 100);\n    $('#volSfx').value = Math.round(vol.sfx * 100); $('#volSfxV').textContent = Math.round(vol.sfx * 100);")

# HUD: new modes and prices
rep("const mode = () => state.ante ? 'max_mode' : 'base';", "const mode = () => state.ante ? 'core_chance' : 'base';")
rep("$('#bet').textContent = money(b * (state.ante && !B ? MODES.max_mode.cost : 1));", "$('#bet').textContent = money(b * (state.ante && !B ? MODES.core_chance.cost : 1));")
rep("$('#priceCavern').textContent = money(b * MODES.cavern.cost); $('#priceMother').textContent = money(b * MODES.mother.cost); $('#priceWheel').textContent = money(b * MODES.wheel.cost);",
    "for (const [id, k] of [['#priceCrater', 'crater'], ['#priceCore', 'core'], ['#priceOverdrive', 'overdrive'], ['#priceWheel', 'wheel'], ['#priceAll', 'allornothing']]) $(id).textContent = money(b * MODES[k].cost);")
rep("if (B) { $('#stName').textContent = B.kind === 'mother' ? 'Motherlode' : 'Crystal Cavern';", "if (B) { $('#stName').textContent = B.kind === 'core' ? 'Deep Core Bonus' : 'Crater Bonus';")
rep("const BUYNAME = { cavern: 'Crystal Cavern', mother: 'Motherlode', wheel: 'Vault Wheel' };",
    "const BUYNAME = { crater: 'Crater Bonus', core: 'Deep Core Bonus', overdrive: 'Overdrive Spin', wheel: 'Vault Wheel', allornothing: 'All or Nothing' };")
rep("for (const k of ['A', 'B', 'C', 'D', 'E', 'e', 'd', 'c', 'b', 'a'])", "for (const k of ['A', 'B', 'C', 'D', 'E', 'e', 'd', 'c', 'b', 'a'])")

# win floats: MAX vein wins
rep("floatText((w.mult > 1 ? `×${w.mult} ` : '') + money(x100(w.amount, b)), x, y, w.mult > 1);\n            if (w.mult > 1) sfx('sfx_multiplier_landing', .6);",
    "floatText(w.mult === 'MAX' ? 'MAX VEIN!' : (w.mult > 1 ? `×${w.mult} ` : '') + money(x100(w.amount, b)), x, y, w.mult === 'MAX' || w.mult > 1);\n"
    "            if (w.mult === 'MAX') { sfx('sfx_thunder', 1); shake(2); } else if (w.mult > 1) sfx('sfx_multiplier_landing', .6);")

# wheel: real wheel art spinning to its slice (slice centres: 6 none, 3 crater, 1 core, as drawn)
a = s.index('  async function wheelSpin(prize) {'); b = s.index('  /* ---------- round playback ---------- */')
s = s[:a] + '''  async function wheelSpin(prize) {
    // the wheel art: slices of 36°, clockwise from the top: none, crater, crater, none, core, none, crater, none, none, none (as drawn)
    const SL = { none: [0, 3, 5, 7, 8, 9], crater: [1, 2, 6], core: [4] };
    const pick = SL[prize][Math.floor(Math.random() * SL[prize].length)];
    const label = { none: 'NO BONUS', crater: 'CRATER BONUS', core: 'DEEP CORE BONUS' }[prize];
    const p = overlay({ title: 'VAULT WHEEL', text: '', btn: 'Continue', auto: state.skip ? 300 : 0 });
    $('#ov .big').insertAdjacentHTML('afterend', '<div id="wheelBox"><img class="ptr" src="assets/ui_wheel_ptr.webp" alt=""><img class="wh" src="assets/ui_wheel.webp" alt="Vault Wheel"></div>');
    const wh = $('#wheelBox .wh'), end = 360 * 6 - (pick * 36 + 18) + (Math.random() - .5) * 20;
    sfx('sfx_anticipation', .6);
    await gsap.fromTo(wh, { rotation: 0 }, { rotation: end, duration: state.skip ? 0 : 4.2, ease: 'power3.out' });
    $('#ov p').textContent = prize === 'none' ? 'No bonus this time.' : 'You won the ' + label.toLowerCase().replace(/(^|\\s)\\w/g, m => m.toUpperCase()) + '!';
    sfx(prize === 'none' ? 'sfx_btn_general' : 'sfx_scatter_win_v2', .8);
    if (prize === 'core') burst('spark', 24, 50, 50, 420, -90, 360, 300, 1.4);
    await p;
  }
  async function giantDrill(e) {
    // the drill slides down the board in steps; it pays only when it covers all 6 rows
    const d = document.createElement('img'); d.className = 'fx'; d.src = 'assets/ui_giantdrill.webp';
    Object.assign(d.style, { left: '0', width: '100%', height: (ROWS * 100 / ROWS * 1.15) + '%', top: '-120%', objectFit: 'fill' });
    board.appendChild(d); sfx('sfx_rumble', .9);
    const rows = e.covered ? ROWS : e.stopRow;
    for (let r = 1; r <= ROWS; r++) {
      const target = -115 + (r / ROWS) * 115;
      await gsap.to(d, { top: target + '%', duration: T(r <= rows ? .45 : 0), ease: 'power2.in' });
      if (r > rows) break;
      sfx('sfx_ore_crack', .7); shake(.6 + r * .15); burst('puff', 6, 50, r / ROWS * 100, 160, -90, 160, 300, .8);
      await wait(r === ROWS - 1 ? 1.1 : .35);
    }
    if (!e.covered) { await gsap.to(d, { top: '-120%', duration: T(.6), ease: 'power2.in' }); sfx('sfx_btn_general', .5); }
    else { sfx('sfx_thunder', 1); shake(2.5); burst('gem', 30, 50, 50, 600, -90, 300, 700, 1.8, img('E')); }
    await wait(.6); d.remove();
    if (!e.covered) await overlay({ title: 'SO CLOSE', text: `The drill stopped after ${rows} of ${ROWS} rows.`, btn: 'Continue' });
  }

''' + s[b:]

# events for the new modes
rep("        case 'wheel': { await wheelSpin(e.prize); break; }\n        case 'cash': { break; }",
    "        case 'wheel': { await wheelSpin(e.prize); break; }\n"
    "        case 'giantDrill': { await giantDrill(e); break; }\n"
    "        case 'overdrive': {\n"
    "          sfx('sfx_superfreespin', .8); cap.play('smash'); await wait(14 / 24); shake(1.5);\n"
    "          setCraters(e.craters, true); burst('spark', 30, 50, 50, 420, -90, 360, 400, 1.2);\n"
    "          toast('Overdrive: every cell starts with a multiplier'); await wait(1);\n"
    "          break;\n        }\n"
    "        case 'drills': {\n"
    "          // 7 drills bore one column each, left to right\n"
    "          for (let c = 0; c < COLS; c++) {\n"
    "            const dr = document.createElement('img'); dr.className = 'fx'; dr.src = 'assets/ui_giantdrill.webp';\n"
    "            Object.assign(dr.style, { left: (c * 100 / COLS) + '%', width: (100 / COLS) + '%', height: '100%', top: '-100%', objectFit: 'contain' }); board.appendChild(dr);\n"
    "            sfx('sfx_rumble', .5);\n"
    "            await gsap.to(dr, { top: '0%', duration: T(.35), ease: 'power2.in' });\n"
    "            const col = e.craters.slice(c * ROWS, c * ROWS + ROWS); const cur = craters.slice(); col.forEach((v, r) => cur[c * ROWS + r] = v); setCraters(cur, true);\n"
    "            if (e.columns[c] === 'MAX') { sfx('sfx_thunder', 1); shake(2); floatText('MAX VEIN!', (c + .5) / COLS * 100, 40, true); }\n"
    "            else floatText('×' + e.columns[c], (c + .5) / COLS * 100, 45, e.columns[c] >= 16);\n"
    "            burst('puff', 5, (c + .5) / COLS * 100, 96, 140, -90, 140, 280, .7);\n"
    "            gsap.to(dr, { top: '-100%', duration: T(.3), delay: T(.25), ease: 'power2.in', onComplete: () => dr.remove() });\n"
    "            await wait(.3);\n"
    "          }\n"
    "          await wait(.6);\n          break;\n        }")
rep("await overlay({ title: e.kind === 'mother' ? 'MOTHERLODE' : 'CRYSTAL CAVERN', imgSrc: img(e.kind === 'mother' ? 'E' : 'S'),\n"
    "            text: e.kind === 'mother' ? `${e.spins} free spins. The mine opens with ${e.seeded.length} ×2 craters, and craters stay all bonus.` : `${e.spins} free spins. Craters stay for the whole bonus.`, btn: 'Start mining' });",
    "await overlay({ title: e.kind === 'core' ? 'DEEP CORE BONUS' : 'CRATER BONUS', imgSrc: img(e.kind === 'core' ? 'K' : 'S'),\n"
    "            text: e.kind === 'core' ? `${e.spins} free spins. 7 drills bore a multiplier into every column, and craters stay all bonus.` : `${e.spins} free spins. Craters stay for the whole bonus.`, btn: 'Start mining' });")
rep("          setCraters(new Array(COLS * ROWS).fill(0), false);\n          setCraters(e.craters, true);\n          break;",
    "          setCraters(new Array(COLS * ROWS).fill(0), false);\n          break;")
rep("Object.keys(FILE).forEach(k => { const i = new Image(); i.src = img(k); });",
    "Object.keys(FILE).forEach(k => { const i = new Image(); i.src = img(k); });\n    Object.values(TILE).forEach(t => { const i = new Image(); i.src = `assets/tile_${t}.webp`; });")
open(p, 'w', encoding='utf-8').write(s)
print('patched')
