# One-off: symbols play their Blender idle loops (sprite strips) instead of the CSS breathe.
#   python patch_symanim.py <src/game.js> <src/index.html> <build_front.py>
import sys
G, H, B = sys.argv[1:4]
def patch(path, pairs):
    s = open(path, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:80]); s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)

patch(G, [
    ("<i class=\"b\" style=\"animation-delay:-${(Math.random() * 3).toFixed(2)}s\"><img src=\"${img(k)}\" alt=\"${NAMES[k]}\"><span class=\"gl\"></span></i>",
     "<i class=\"b\"><span class=\"sp\" style=\"background-image:url(assets/anim_${FILE[k]}.webp);animation-delay:-${(Math.random() * 1.5).toFixed(2)}s\"></span><img src=\"${img(k)}\" alt=\"${NAMES[k]}\"><span class=\"gl\"></span></i>"),
    ("function setSymImg(s, k) { s.k = k; s.el.querySelector('img').src = img(k); setMask(s.el, k); }",
     "function setSymImg(s, k) { s.k = k; s.el.querySelector('img').src = img(k); s.el.querySelector('.sp').style.backgroundImage = `url(assets/anim_${FILE[k]}.webp)`; setMask(s.el, k); }"),
    ("else if (roll < .8) gsap.fromTo(x.el.querySelector('img'),", "else if (roll < .8) gsap.fromTo(x.el.querySelector('i.b'),"),
    ("else gsap.fromTo(x.el.querySelector('img'), { y: 0 }", "else gsap.fromTo(x.el.querySelector('i.b'), { y: 0 }"),
])
patch(H, [
    (".sym i.b{position:absolute;inset:0;display:block;animation:breathe 2.8s ease-in-out infinite;transform-origin:50% 90%}",
     ".sym i.b{position:absolute;inset:0;display:block;transform-origin:50% 90%}\n"
     ".sym img{visibility:hidden}\n"
     ".sym .sp{position:absolute;left:-15%;top:-15%;width:130%;height:130%;background:0 0/3600% 100% no-repeat;animation:symidle 1.5s steps(36,jump-none) infinite;filter:drop-shadow(0 4px 2px rgba(0,0,0,.45))}\n"
     "@keyframes symidle{from{background-position:0 0}to{background-position:100% 0}}\n"
     ".sym.win .sp{filter:drop-shadow(0 0 10px #fff6a8) drop-shadow(0 0 4px #ffd54f)}"),
    ("@media (prefers-reduced-motion:reduce){.sym i.b,#glow{animation:none}}", "@media (prefers-reduced-motion:reduce){.sym .sp,#glow{animation:none}}"),
])
patch(B, [
    ("UI2 = os.path.join(ART, 'ui2')",
     "SA = os.path.join(ART, 'symanim')\n"
     "for f in os.listdir(SA):\n"
     "    if f.startswith('sym_') and f.endswith('.png'): Image.open(os.path.join(SA, f)).save(os.path.join(A, 'anim_' + f[4:-4] + '.webp'), 'WEBP', quality=90, method=6)\n"
     "UI2 = os.path.join(ART, 'ui2')"),
])
print('patched')
