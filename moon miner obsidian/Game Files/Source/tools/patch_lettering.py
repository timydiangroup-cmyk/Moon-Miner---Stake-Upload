# One-off: the celebration screen built from art, Ganja-style: hand-lettered title art (FLUX), an amount drawn
# with gold glyph images, a white subtitle and "TAP TO CONTINUE", over the dimmed scene (no slab, no panel).
#   python patch_lettering.py <src/game.js> <src/index.html> <build_front.py>
import sys
G, H, B = sys.argv[1:4]
def patch(path, pairs):
    s = open(path, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:90]); s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)

patch(H, [
    ('<div class="stage"><img class="icon" alt=""><div class="plate"><span class="ttl"></span></div><div class="amt"></div><div class="sub"></div><button type="button">Collect</button></div>',
     '<div class="stage"><img class="icon" alt=""><div class="plate"><img class="ttlart" alt=""><span class="ttl"></span></div><div class="sub"></div><div class="amt"></div><div class="tap">TAP TO CONTINUE</div><button type="button" class="vh">Collect</button></div>'),
    ("#cel .plate{width:min(86vw,680px);aspect-ratio:1344/640;background:url(assets/ui_slab.webp) center/100% 100% no-repeat;display:grid;place-items:center;filter:drop-shadow(0 14px 22px rgba(0,0,0,.55))}",
     "#cel .plate{display:grid;place-items:center;filter:drop-shadow(0 12px 18px rgba(0,0,0,.5))}\n"
     "#cel .ttlart{width:min(78vw,660px);max-height:42vh;object-fit:contain;animation:bob 2.2s ease-in-out infinite;transform-origin:50% 80%}\n"
     "@keyframes bob{50%{transform:translateY(-6px) rotate(-1.2deg) scale(1.02)}}\n"
     "#cel .amt{display:flex;align-items:flex-end;justify-content:center;height:clamp(64px,13vmin,150px);font-size:0}\n"
     "#cel .amt img{height:100%;margin:0 -.04em;filter:drop-shadow(0 6px 0 rgba(26,15,44,.6))}\n"
     "#cel .amt span{font-size:clamp(40px,9vmin,100px);color:#ffd54f;-webkit-text-stroke:6px #1a0f2c;paint-order:stroke fill;align-self:center}\n"
     "#cel .tap{margin-top:1vh;font-size:clamp(13px,1.6vmin,18px);letter-spacing:.14em;color:#fff;-webkit-text-stroke:3px #1a0f2c;paint-order:stroke fill;animation:tap 1.2s ease-in-out infinite}\n"
     "@keyframes tap{50%{opacity:.35}}\n"
     ".vh{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);padding:0!important;border:0!important}"),
    ("#cel .sub{font-size:clamp(16px,2.4vmin,24px);color:#e9dcff;-webkit-text-stroke:3px #1a0f2c;paint-order:stroke fill}",
     "#cel .sub{font-size:clamp(18px,3vmin,34px);color:#f4f0ff;-webkit-text-stroke:5px #1a0f2c;paint-order:stroke fill;letter-spacing:.04em;text-transform:uppercase;margin-top:-1vh}"),
    # the scene stays visible behind: lighter dim, softer rays
    ("background:radial-gradient(circle at 50% 45%,rgba(40,14,80,.55),rgba(6,2,18,.9) 70%)}\n#cel .rays",
     "background:radial-gradient(circle at 50% 45%,rgba(30,10,60,.35),rgba(6,2,18,.72) 75%)}\n#cel .rays"),
    ("translate:-50% -50%;opacity:.3;will-change", "translate:-50% -50%;opacity:.16;will-change"),
])

s = open(G, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:90]; s = s.replace(a, b)
rep("  const TIERS = [[20, 'BIG STRIKE'], [50, 'MEGA STRIKE'], [100, 'EPIC HAUL'], [250, 'LEGENDARY LODE']];",
    "  const TIERS = [[20, 'BIG STRIKE'], [50, 'MEGA STRIKE'], [100, 'EPIC HAUL'], [250, 'LEGENDARY LODE']];\n"
    "  const TTL = { 'BIG STRIKE': 'big', 'MEGA STRIKE': 'mega', 'EPIC HAUL': 'epic', 'LEGENDARY LODE': 'legend', 'TOTAL HAUL': 'total', 'MAX WIN': 'max', 'CRATER BONUS': 'crater', 'DEEP CORE BONUS': 'core' };\n"
    "  function setTitle(el, art, title) { const k = TTL[title]; art.hidden = !k; el.hidden = !!k; if (k) { art.src = `assets/ttl_${k}.webp`; art.alt = title; } el.textContent = sw(title); }\n"
    "  // amounts drawn with the gold glyph images (digits, point, comma); anything else falls back to text\n"
    "  const GLY = { '.': 'dot', ',': 'comma' };\n"
    "  function glyphs(el, str) { el.innerHTML = [...str].map(ch => /[0-9]/.test(ch) ? `<img src=\"assets/dig_${ch}.webp\" alt=\"${ch}\">` : GLY[ch] ? `<img src=\"assets/dig_${GLY[ch]}.webp\" alt=\"${ch}\">` : `<span>${ch}</span>`).join(''); el.setAttribute('aria-label', str); }")
rep("    const c = $('#cel'), b = bet(), stage = c.querySelector('.stage'), ttl = c.querySelector('.ttl'), amt = c.querySelector('.amt'), shower = c.querySelector('.shower');",
    "    const c = $('#cel'), b = bet(), stage = c.querySelector('.stage'), ttl = c.querySelector('.ttl'), art = c.querySelector('.ttlart'), amt = c.querySelector('.amt'), shower = c.querySelector('.shower');")
rep("    ttl.textContent = sw(title); c.querySelector('.sub').textContent = sw(sub); c.querySelector('button').textContent = sw(btn);\n    amt.hidden = amount === null; amt.textContent = amount === null ? '' : money(0);",
    "    setTitle(ttl, art, title); c.querySelector('.sub').textContent = sw(sub); c.querySelector('button').textContent = sw(btn); c.querySelector('.tap').textContent = sw(btn === 'Collect' ? 'TAP TO CONTINUE' : 'TAP TO ' + btn.toUpperCase());\n"
    "    amt.hidden = amount === null; if (amount !== null) glyphs(amt, money(0)); else amt.innerHTML = '';")
rep("      if (i <= tier) return; tier = i; c.className = 't' + i; ttl.textContent = sw(TIERS[i][1]);\n      gsap.fromTo(ttl, { scale: 1.9 }, { scale: 1, duration: .45, ease: 'back.out(3)' }); shake(1 + i * .4);",
    "      if (i <= tier) return; tier = i; c.className = 't' + i; setTitle(ttl, art, TIERS[i][1]);\n      gsap.fromTo(c.querySelector('.plate'), { scale: 1.9, rotation: -6 }, { scale: 1, rotation: 0, duration: .45, ease: 'back.out(3)' }); shake(1 + i * .4);")
rep("        onUpdate: () => { amt.textContent = money(Math.round(o.v * 100) / 100); if (tiers)",
    "        onUpdate: () => { const t = money(Math.round(o.v * 100) / 100); if (t !== amt.getAttribute('aria-label')) { glyphs(amt, t); if (Math.random() < .3) gsap.fromTo(amt, { scaleY: 1.12 }, { scaleY: 1, duration: .12 }); } if (tiers)")
rep("        onComplete: () => { amt.textContent = money(amount); gsap.fromTo(amt, { scale: 1.3 }, { scale: 1, duration: .4, ease: 'back.out(3)' });",
    "        onComplete: () => { glyphs(amt, money(amount)); gsap.fromTo(amt, { scale: 1.35 }, { scale: 1, duration: .45, ease: 'back.out(3)' });")
rep("          await celebrate({ title: won > 0 ? 'BONUS COMPLETE' : 'THE VEIN RAN DRY', amount: won, sub: `${Math.round(won / b * 10) / 10}× your bet`, tiers: won >= b * 20, rain: won > 0 ? 1 : 0 });",
    "          await celebrate({ title: won > 0 ? 'TOTAL HAUL' : 'THE VEIN RAN DRY', amount: won, sub: won > 0 ? 'won during free spins' : 'no win this bonus', tiers: false, rain: won >= b * 20 ? 1 : won > 0 ? .4 : 0 });")
open(G, 'w', encoding='utf-8').write(s)

patch(B, [
    ("UI2 = os.path.join(ART, 'ui2')",
     "LT = os.path.join(ART, 'letters')\n"
     "for f in os.listdir(LT):\n"
     "    if f.endswith('.png'):\n"
     "        im = Image.open(os.path.join(LT, f)); im.thumbnail((900, 600) if f.startswith('ttl_') else (220, 220), Image.LANCZOS)\n"
     "        im.save(os.path.join(A, f[:-4] + '.webp'), 'WEBP', quality=90, method=4)\n"
     "UI2 = os.path.join(ART, 'ui2')"),
])
print('patched')
