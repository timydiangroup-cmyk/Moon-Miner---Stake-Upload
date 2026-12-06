# One-off performance pass (measured 0.7 fps): the hidden 4K background and the blur over it, symbol loops that
# repainted every step, and oversized character sheets.
#   python patch_perf.py <src/game.js> <src/index.html> <build_front.py>
import sys
G, H, B = sys.argv[1:4]
def patch(path, pairs):
    s = open(path, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:90]); s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)

patch(H, [
    # the bonus scene is only rendered while it is showing (fades in, then the base layer drops out)
    ("#bg2{position:fixed;inset:0;background:#0d0820 center/cover no-repeat;opacity:0;transition:opacity .8s}\nbody.bonus #bg2{opacity:1}",
     "#bg2{position:fixed;inset:0;background:#0d0820 center/cover no-repeat;opacity:0;visibility:hidden;transition:opacity .8s,visibility 0s .8s}\n"
     "body.bonus #bg2{opacity:1;visibility:visible;transition:opacity .8s,visibility 0s}\n"
     "body.bonus #bg{visibility:hidden;transition:visibility 0s .8s}"),
    ("-webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px);overflow:hidden;cursor:pointer}", "overflow:hidden;cursor:pointer;contain:layout paint}"),
    ("border-image:url(assets/frame_base.webp) 177 116 115 116 stretch;filter:drop-shadow(0 10px 18px rgba(0,0,0,.55))}",
     "border-image:url(assets/frame_base.webp) 177 116 115 116 stretch;box-shadow:0 14px 30px rgba(0,0,0,.45)}"),
    # symbol loops: a wide strip slid by transform in steps, which the compositor does without repainting
    (".sym .sp{position:absolute;left:-15%;top:-15%;width:130%;height:130%;background:0 0/3600% 100% no-repeat;animation:symidle 1.5s steps(36,jump-none) infinite;filter:drop-shadow(0 4px 2px rgba(0,0,0,.45))}\n"
     "@keyframes symidle{from{background-position:0 0}to{background-position:100% 0}}\n"
     ".sym.win .sp{filter:drop-shadow(0 0 10px #fff6a8) drop-shadow(0 0 4px #ffd54f)}",
     ".sym .sp{position:absolute;left:-15%;top:-15%;width:130%;height:130%;overflow:hidden}\n"
     ".sym .sp u{position:absolute;left:0;top:0;width:3600%;height:100%;background:0 0/100% 100% no-repeat;will-change:transform;animation:symidle 1.5s steps(35,jump-none) infinite}\n"
     "@keyframes symidle{from{transform:translateX(0)}to{transform:translateX(-97.2222%)}}\n"
     ".sym.win .sp{filter:drop-shadow(0 0 8px #fff6a8)}\n"
     "body.spinning .sym .sp u{animation-play-state:paused}"),
    ("@media (prefers-reduced-motion:reduce){.sym .sp,#glow{animation:none}}", "@media (prefers-reduced-motion:reduce){.sym .sp u,#glow{animation:none}}"),
    # the neon glow layer: plain opacity, no full-screen blend
    ("#glow{position:fixed;inset:0;pointer-events:none;mix-blend-mode:screen;", "#glow{position:fixed;inset:0;pointer-events:none;will-change:opacity;"),
])
patch(G, [
    ("<span class=\"sp\" style=\"background-image:url(assets/anim_${FILE[k]}.webp);animation-delay:-${(Math.random() * 1.5).toFixed(2)}s\"></span>",
     "<span class=\"sp\"><u style=\"background-image:url(assets/anim_${FILE[k]}.webp);animation-delay:-${(Math.random() * 1.5).toFixed(2)}s\"></u></span>"),
    ("s.el.querySelector('.sp').style.backgroundImage = `url(assets/anim_${FILE[k]}.webp)`;", "s.el.querySelector('.sp u').style.backgroundImage = `url(assets/anim_${FILE[k]}.webp)`;"),
    # backgrounds: 1920 px unless the screen really needs 4K
    ("    const port = innerHeight > innerWidth;",
     "    const port = innerHeight > innerWidth, px = Math.max(innerWidth, innerHeight) * (devicePixelRatio || 1), q = px > 2400 ? '' : '_hd';"),
    ("    $('#bg').style.backgroundImage = `url(assets/bg_base_${port ? 'port' : 'land'}.webp)`;\n    $('#bg2').style.backgroundImage = `url(assets/bg_bonus_${port ? 'port' : 'land'}.webp)`;",
     "    $('#bg').style.backgroundImage = `url(assets/bg_base_${port ? 'port' : 'land'}${q}.webp)`;\n    $('#bg2').style.backgroundImage = `url(assets/bg_bonus_${port ? 'port' : 'land'}${q}.webp)`;"),
    # character sheets come in pages of at most 4096 px so each fits a GPU texture
    ("    for (const [name, s] of Object.entries(all)) { if (name[0] === '_') continue; const im = new Image(); im.src = s.src; sheets[name] = Object.assign({ im }, s); }",
     "    for (const [name, s] of Object.entries(all)) { if (name[0] === '_') continue; sheets[name] = Object.assign({ ims: s.pages.map(src => { const im = new Image(); im.src = src; return im; }) }, s); }"),
    ("    const draw = (s, f, a) => { cx.globalAlpha = a; cx.drawImage(s.im, (f % s.cols) * s.fw, Math.floor(f / s.cols) * s.fh, s.fw, s.fh, dx, dy, dw, dh); };",
     "    const draw = (s, f, a) => { const im = s.ims[Math.floor(f / s.per)], g = f % s.per; if (!im || !im.complete) return; cx.globalAlpha = a;\n"
     "      cx.drawImage(im, (g % s.cols) * s.fw, Math.floor(g / s.cols) * s.fh, s.fw, s.fh, dx, dy, dw, dh); };"),
    ("      const s = sheets[P.cur]; if (!s || !s.im.complete) return;", "      const s = sheets[P.cur]; if (!s || !s.ims[0].complete) return;"),
])
s = open(G, encoding='utf-8').read()
# pause the symbol loops while reels spin (they are covered by the strips anyway)
a = "  async function spinReels(cols) {\n"
assert s.count(a) == 1
s = s.replace(a, a + "    document.body.classList.add('spinning');\n")
a = "    tint();\n    const hits = [];"
assert s.count(a) == 1
s = s.replace(a, "    tint(); document.body.classList.remove('spinning');\n    const hits = [];")
open(G, 'w', encoding='utf-8').write(s)

patch(B, [
    ("    bg4k(os.path.join(BG2, k + '.png'), f'bg_{k}.webp', size)",
     "    bg4k(os.path.join(BG2, k + '.png'), f'bg_{k}.webp', size)\n"
     "    bg4k(os.path.join(BG2, k + '.png'), f'bg_{k}_hd.webp', (size[0] // 2, size[1] // 2))"),
    ("    fw, fh = round((box[2] - box[0]) * SC), round((box[3] - box[1]) * SC); cols = max(1, min(12, 15000 // fw))",
     "    fw, fh = round((box[2] - box[0]) * SC), round((box[3] - box[1]) * SC); cols = max(1, 4096 // fw); per = cols * max(1, 4096 // fh)"),
    ("""        rows = (len(fr) + cols - 1) // cols; sh = Image.new('RGBA', (fw * cols, fh * rows))
        for i, f in enumerate(fr):
            sh.paste(Image.open(os.path.join(d0, name, f)).crop(box).resize((fw, fh), Image.LANCZOS), ((i % cols) * fw, (i // cols) * fh))
        fn = f'{who}_{name}.webp'; sh.save(os.path.join(A, fn), 'WEBP', quality=88, method=4)
        sheets[who][name] = {'src': 'assets/' + fn, 'n': len(fr), 'cols': cols, 'fw': fw, 'fh': fh, 'fps': 30 if name == 'idle' else 24}""",
     """        pages = []
        for p0 in range(0, len(fr), per):
            chunk = fr[p0:p0 + per]; rows = (len(chunk) + cols - 1) // cols; sh = Image.new('RGBA', (fw * min(cols, len(chunk)), fh * rows))
            for i, f in enumerate(chunk):
                sh.paste(Image.open(os.path.join(d0, name, f)).crop(box).resize((fw, fh), Image.LANCZOS), ((i % cols) * fw, (i // cols) * fh))
            fn = f'{who}_{name}_{len(pages)}.webp'; sh.save(os.path.join(A, fn), 'WEBP', quality=88, method=4); pages.append('assets/' + fn)
        sheets[who][name] = {'pages': pages, 'per': per, 'n': len(fr), 'cols': cols, 'fw': fw, 'fh': fh, 'fps': 30 if name == 'idle' else 24}"""),
])
print('patched')
