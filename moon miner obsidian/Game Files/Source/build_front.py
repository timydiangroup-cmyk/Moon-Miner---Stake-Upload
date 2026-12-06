# Builds the V12 Stake front-end upload (v12/front) from v12/src, the math file and the art:
# symbols, backgrounds, character frame sheets (Blender renders), GSAP, Moon Miner's MP3 sound set.
#   python build_front.py <flux work dir with v12/anim_* frames> [mock]
# With "mock" the demo stays as it is (no extra files are needed: demo rounds come from game-math.js).
import os, sys, shutil, json, hashlib
import numpy as np
from PIL import Image
V12 = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(V12)
W = sys.argv[1]; OUT = os.path.join(V12, 'front'); A = os.path.join(OUT, 'assets')
ART = os.path.join(ROOT, 'art', 'flux')
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(os.path.join(A, 'snd'), exist_ok=True)

def symwebp(src, dst):
    # trim the transparent margin so the symbol fills its cell, then square it with a small margin
    im = Image.open(src).convert('RGBA'); im = im.crop(im.getbbox()); w, h = im.size; n = int(max(w, h) * 1.06)
    sq = Image.new('RGBA', (n, n)); sq.alpha_composite(im, ((n - w) // 2, (n - h) // 2))
    sq.resize((512, 512), Image.LANCZOS).save(os.path.join(A, dst), 'WEBP', quality=92, method=4)
def bg4k(src, dst, size):
    from PIL import ImageFilter
    im = Image.open(src).convert('RGB').resize(size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
    im.save(os.path.join(A, dst), 'WEBP', quality=88, method=4)
def webp(src, dst, size=None, q=86, rgb=False):
    im = Image.open(src); im = im.convert('RGB') if rgb else im.convert('RGBA')
    if size: im.thumbnail(size, Image.LANCZOS)
    im.save(os.path.join(A, dst), 'WEBP', quality=q, method=4)

# symbols (cut out), 300 px is crisp up to large desktop cells
SV2 = os.path.join(ART, 'symbols_v2', 'art')   # v2 symbol set: art only, square with its own margin (already muted)
for k in 'l1 l2 l3 l4 l5 h1 h2 h3 h4 h5 w s k'.split():
    Image.open(os.path.join(SV2, k + '.png')).resize((512, 512), Image.LANCZOS).save(os.path.join(A, f'sym_{k}.webp'), 'WEBP', quality=92, method=4)
for k in ('low', 'high', 'special'):
    Image.open(os.path.join(SV2, f'frame_{k}.png')).resize((220, 220), Image.LANCZOS).save(os.path.join(A, f'tframe_{k}.webp'), 'WEBP', quality=90, method=4)
# Lifted Games studio intro layers (taken from the V11 build; brand colours, so no mute pass)
for f in os.listdir(os.path.join(ART, 'studio')):
    Image.open(os.path.join(ART, 'studio', f)).save(os.path.join(A, f[:-4] + '.webp'), 'WEBP', quality=92, method=4)
UI = os.path.join(ART, 'ui')
for n, size in [('logo_1', (900, 900)), ('spin', (240, 240)), ('spin_alt', (240, 240)), ('btn_plus', (120, 120)), ('btn_minus', (120, 120)), ('btn_turbo', (120, 120)),
                ('btn_info', (120, 120)), ('btn_sound', (120, 120)), ('btn_auto', (120, 120)), ('btn_buy', (360, 180)), ('plaque', (520, 200)),
                ('wheel', (700, 700)), ('wheel_ptr', (160, 160))]:
    webp(os.path.join(UI, n + '.png'), 'ui_' + n.replace('logo_1', 'logo') + '.webp', size, 88)
# All or Nothing buy card: the captain with his handheld drill
_cd = Image.open(os.path.join(W, 'pc_drill2.png')).convert('RGBA'); _cd = _cd.crop(_cd.getbbox()); _cd.thumbnail((360, 360), Image.LANCZOS); _cd.save(os.path.join(A, 'ui_capdrill.webp'), 'WEBP', quality=88, method=4)
# backgrounds
BG2 = os.path.join(ART, 'bg2')
for k, size in (('base_land', (3840, 2160)), ('bonus_land', (3840, 2160)), ('base_port', (2160, 3840)), ('bonus_port', (2160, 3840))):
    bg4k(os.path.join(BG2, k + '.png'), f'bg_{k}.webp', size)
    bg4k(os.path.join(BG2, k + '.png'), f'bg_{k}_hd.webp', (size[0] // 2, size[1] // 2))
SA = os.path.join(ART, 'symanim')
for f in os.listdir(SA):
    if f.startswith('sym_') and f.endswith('.png'):
        st = Image.open(os.path.join(SA, f)); st = st.resize((st.width * 144 // 256, 144), Image.LANCZOS)   # shown at ~110 px: paint less
        st.save(os.path.join(A, 'anim_' + f[4:-4] + '.webp'), 'WEBP', quality=90, method=4)
AN = os.environ.get('MM_ANIM_OUT', 'C:/Users/werty/moon-miner-anim/out')   # the Remotion project lives outside OneDrive
fr = sorted(f for f in os.listdir(os.path.join(AN, 'TwistDrill')) if f.endswith('.png'))   # Blender 3D twist drill, 24 frames per turn
strip = Image.new('RGBA', (160 * len(fr), 1000))
for i, f in enumerate(fr): strip.paste(Image.open(os.path.join(AN, 'TwistDrill', f)).resize((160, 1000), Image.LANCZOS), (i * 160, 0))
strip.save(os.path.join(A, 'auger_spin.webp'), 'WEBP', quality=90, method=4)
LT = os.path.join(ART, 'letters')
for f in os.listdir(LT):
    if f.endswith('.png'):
        im = Image.open(os.path.join(LT, f)); im.thumbnail((900, 600) if f.startswith('ttl_') else (220, 220), Image.LANCZOS)
        im.save(os.path.join(A, f[:-4] + '.webp'), 'WEBP', quality=90, method=4)
UI2 = os.path.join(ART, 'ui2')
for k in ('frame_base', 'frame_bonus'): webp(os.path.join(UI2, k + '.png'), k + '.webp', None, 90)
# Sprocket rolling across a row for the Sweep (his cheer pose, trimmed)
im = Image.open(os.path.join(ART, 'symbols_v2', 'art', 'h2.png'))   # Rover Sweep: the Mining Rover rolls the row
im = im.crop(im.getbbox()); im.thumbnail((260, 260), Image.LANCZOS); im.save(os.path.join(A, 'sprocket_roll.webp'), 'WEBP', quality=88)

# character frame sheets: crop every frame to the area the character ever uses (union over all its animations),
# keep 85% of the 1024 px Blender render, and record where the crop sits so the game draws it in place.
SC = 0.85; sheets = {}
for who in ('cap',):   # the sidekick was removed
    d0 = os.path.join(W, 'v12', 'anim_' + who); names = sorted(os.listdir(d0)); box = None; R = None
    for name in names:
        for f in sorted(os.listdir(os.path.join(d0, name))):
            if not f.endswith('.png'): continue
            im = Image.open(os.path.join(d0, name, f)); R = im.size[0]; bb = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
            if bb: box = bb if box is None else (min(box[0], bb[0]), min(box[1], bb[1]), max(box[2], bb[2]), max(box[3], bb[3]))
    box = (max(0, box[0] - 4), max(0, box[1] - 4), min(R, box[2] + 4), min(R, box[3] + 4))
    fw, fh = round((box[2] - box[0]) * SC), round((box[3] - box[1]) * SC); cols = max(1, 4096 // fw); per = cols * max(1, 4096 // fh)
    sheets[who] = {'_box': [box[0] / R, box[1] / R, box[2] / R, box[3] / R], '_res': round(R * SC)}
    if 'idle' in names:   # where his feet are in the frame (bottom centre of the first idle frame): the pivot for hops
        im0 = Image.open(os.path.join(d0, 'idle', sorted(os.listdir(os.path.join(d0, 'idle')))[0])); a0 = np.asarray(im0)[..., 3] > 40
        ys0 = np.nonzero(a0.any(1))[0]; fy = ys0[-1]; xs0 = np.nonzero(a0[fy - 40:fy + 1].any(0))[0]
        sheets[who]['_feet'] = [float((xs0.min() + xs0.max()) / 2 / R), float(fy / R)]
    for name in names:
        fr = sorted(f for f in os.listdir(os.path.join(d0, name)) if f.endswith('.png'))
        pages = []
        for p0 in range(0, len(fr), per):
            chunk = fr[p0:p0 + per]; rows = (len(chunk) + cols - 1) // cols; sh = Image.new('RGBA', (fw * min(cols, len(chunk)), fh * rows))
            for i, f in enumerate(chunk):
                sh.paste(Image.open(os.path.join(d0, name, f)).crop(box).resize((fw, fh), Image.LANCZOS), ((i % cols) * fw, (i // cols) * fh))
            fn = f'{who}_{name}_{len(pages)}.webp'; sh.save(os.path.join(A, fn), 'WEBP', quality=88, method=4); pages.append('assets/' + fn)
        sheets[who][name] = {'pages': pages, 'per': per, 'n': len(fr), 'cols': cols, 'fw': fw, 'fh': fh, 'fps': 30 if name == 'idle' else 24}
    print(who, 'crop', box, 'frame', fw, 'x', fh, flush=True)

# RTP per mode from the book report (if the books are built)
rtp = {}
rep = os.path.join(V12, 'math-build', 'report.json')
if os.path.exists(rep):
    for r in json.load(open(rep))['reports']: rtp[r['mode']] = f"{r['rtp'] * 100:.2f}%"
with open(os.path.join(OUT, 'sheets.js'), 'w', encoding='utf-8') as f:
    f.write('window.MM_SHEETS = ' + json.dumps(sheets) + ';\nwindow.MM_RTP = ' + json.dumps(rtp) + ';\n')

# code, libraries, sound
shutil.copy(os.path.join(V12, 'src', 'game.js'), OUT)
shutil.copy(os.path.join(V12, 'math', 'mm12-math.js'), os.path.join(OUT, 'game-math.js'))
G = os.path.join(ROOT, 'vendor', 'gsap-3.15.1')
for f in ('gsap.min.js', 'CustomEase.min.js', 'CustomWiggle.min.js', 'Physics2DPlugin.min.js'): shutil.copy(os.path.join(G, f), A)
SND = os.path.join(ROOT, 'front', 'assets3', 'snd')
for f in os.listdir(SND):
    if f.endswith('.mp3'): shutil.copy(os.path.join(SND, f), os.path.join(A, 'snd', f))
shutil.copy(os.path.join(ROOT, 'front', 'stake-engine-loader.gif'), OUT)

# index.html: version script URLs by content so Stake's cache never serves an old file
html = open(os.path.join(V12, 'src', 'index.html'), encoding='utf-8').read()
html = html.replace('<script src="game-math.js"></script>', '<script src="sheets.js"></script>\n<script src="game-math.js"></script>')
for js in ('game.js', 'game-math.js', 'sheets.js'):
    h = hashlib.sha256(open(os.path.join(OUT, js), 'rb').read()).hexdigest()[:8]
    html = html.replace(f'src="{js}"', f'src="{js}?v={h}"')
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
# muted moon-mining palette over every image (tools/mute_assets.py)
sys.path.insert(0, os.path.join(V12, 'tools')); import mute_assets
for f in sorted(os.listdir(A)):
    if f.endswith('.webp') and not f.startswith(('sym_', 'anim_', 'tframe_', 'ttl_', 'dig_', 'ui_wheel_ptr', 'studio_')):   # v2 symbols are already muted; lettering is stamped below
        p = os.path.join(A, f); im = Image.open(p); opaque = im.mode == 'RGB' or f.startswith('bg_')
        r = mute_assets.mute(im, flat=0.3 if opaque else 0.5); (r.convert('RGB') if opaque else r).save(p, 'WEBP', quality=88, method=4)
# lettering, numbers and the wheel arrow: stamped-metal recolour (tools/stamp_metal.py)
import stamp_metal
for f in sorted(os.listdir(A)):
    if f.startswith(('ttl_', 'dig_', 'ui_wheel_ptr')) and f.endswith('.webp'):
        p = os.path.join(A, f); stamp_metal.stamp(Image.open(p), gem_red=f.startswith('ui_wheel_ptr')).save(p, 'WEBP', quality=90, method=4)
# cache busting: the art folder is named after a hash of its contents, so a browser can never show stale art
hh = hashlib.sha256()
for dp, _, fs in sorted(os.walk(A)):
    for f in sorted(fs): hh.update(f.encode()); hh.update(open(os.path.join(dp, f), 'rb').read())
AV = 'assets_' + hh.hexdigest()[:8]; os.rename(A, os.path.join(OUT, AV))
import re as _re
for fn in ('index.html', 'game.js', 'sheets.js'):
    p = os.path.join(OUT, fn); t = open(p, encoding='utf-8').read().replace('assets/', AV + '/'); open(p, 'w', encoding='utf-8').write(t)
html = open(os.path.join(OUT, 'index.html'), encoding='utf-8').read()
for js in ('game.js', 'game-math.js', 'sheets.js'):
    h = hashlib.sha256(open(os.path.join(OUT, js), 'rb').read()).hexdigest()[:8]
    html = _re.sub(r'src="' + _re.escape(js) + r'\?v=[0-9a-f]+"', f'src="{js}?v={h}"', html)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html); print('art folder:', AV)
total = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(OUT) for f in fs)
print('front built:', OUT, round(total / 2**20, 1), 'MB', sum(len(fs) for _, _, fs in os.walk(OUT)), 'files')
