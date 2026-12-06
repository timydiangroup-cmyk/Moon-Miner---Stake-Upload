# Muted moon-mining palette for every image in the built game (front/assets/*.webp).
# One fixed hue -> palette map per pixel, so outlines, shapes and frame-to-frame consistency are untouched:
# dusty lunar grays, charcoal, faded navy, worn olive, rust brown, dull brass, scuffed off-white, burnt orange,
# faded mustard. Each source hue keeps its own muted tone so symbols stay distinguishable. Shading is softened.
#   python mute_assets.py <assets dir>
import os, sys
import numpy as np
from PIL import Image

def hx(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
PAL = [hx(c) for c in (
    '#2a2a2e',  # 0 outline / near-black -> charcoal
    '#9a978f',  # 1 grays -> dusty lunar gray
    '#d6d0c2',  # 2 whites -> scuffed off-white
    '#7c4a34',  # 3 red -> rust brown
    '#a35f36',  # 4 orange -> burnt orange
    '#c4a07f',  # 5 skin -> weathered skin
    '#9c8650',  # 6 yellow/gold -> dull brass / faded mustard
    '#6a6a46',  # 7 green -> worn olive
    '#87929a',  # 8 cyan/blue -> dusty blue-gray
    '#3f4a5c',  # 9 violet -> faded navy
    '#8a5c55',  # 10 pink/magenta -> dusty rose-rust
    '#5e4535',  # 11 dark orange/brown -> earth brown
)]
PAL = np.stack(PAL)
REF = np.array([.15, .7, .95, .7, .85, .9, .85, .65, .8, .55, .75, .45], np.float32)

def mute(img, flat=0.5):
    """flat: 0 keeps the full original shading, 1 is completely flat."""
    a = np.asarray(img.convert('RGBA')).astype(np.float32) / 255
    rgb, al = a[..., :3], a[..., 3:]
    mx, mn = rgb.max(-1), rgb.min(-1); v = mx; d = np.maximum(mx - mn, 1e-6)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    c = np.full(v.shape, 1, np.int8)
    sat = s >= .18
    c[~sat & (v > .85)] = 2
    c[sat & ((h >= 345) | (h < 12))] = 3
    c[sat & (h >= 12) & (h < 42) & (s >= .5)] = 4
    c[sat & (h >= 8) & (h < 42) & (s < .5) & (v > .55)] = 5
    c[sat & (h >= 12) & (h < 42) & (v < .45)] = 11
    c[sat & (h >= 42) & (h < 68)] = 6
    c[sat & (h >= 68) & (h < 165)] = 7
    c[sat & (h >= 165) & (h < 250)] = 8
    c[sat & (h >= 250) & (h < 292)] = 9
    c[sat & (h >= 292) & (h < 345)] = 10
    c[v < .2] = 0
    rel = np.clip(v / REF[c], 0, 1.35)
    shade = (1 - flat) * rel + flat * (.85 + .15 * np.clip(rel, 0, 1.1))
    shade = np.where(c == 0, 1, shade)
    out = np.clip(PAL[c] * shade[..., None], 0, 1)
    return Image.fromarray((np.concatenate([out, al], -1) * 255).round().astype(np.uint8), 'RGBA')

if __name__ == '__main__':
    A = sys.argv[1]; n = 0
    for f in sorted(os.listdir(A)):
        if not f.endswith('.webp'): continue
        p = os.path.join(A, f); im = Image.open(p); opaque = im.mode == 'RGB' or f.startswith('bg_')
        # backgrounds keep more depth than characters and symbols
        res = mute(im, flat=0.3 if opaque else 0.5)
        (res.convert('RGB') if opaque else res).save(p, 'WEBP', quality=88, method=4); n += 1
    print('muted', n, 'images')
