# Stamped-metal recolour for lettering and small UI art: charcoal outline, three flat tones per area
# (faded mustard for warm parts, off-white for the rest, rust for reds/gems). No gradients, no glow.
import numpy as np
from PIL import Image
def hx(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
RAMPS = {'mustard': [hx('#6e5a2c'), hx('#a8873e'), hx('#d0b25c')],
         'white':   [hx('#77726a'), hx('#ada79a'), hx('#dbd5c7')],
         'rust':    [hx('#5a372a'), hx('#7c4a34'), hx('#9b6248')]}
CHAR = hx('#26262a')
def stamp(img, gem_red=False):
    a = np.asarray(img.convert('RGBA')).astype(np.float32) / 255; rgb = a[..., :3]
    mx, mn = rgb.max(-1), rgb.min(-1); d = np.maximum(mx - mn, 1e-6); s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    L = rgb @ np.array([.3, .59, .11], np.float32)
    warm = (s > .25) & (((h >= 12) & (h < 70)))
    red = (s > .35) & ((h >= 340) | (h < 12))
    band = np.where(L > .66, 2, np.where(L > .42, 1, 0))
    out = np.zeros_like(rgb)
    gem = bool(gem_red)
    for name, m in (('white', ~warm & ~red), ('mustard', warm | (red & (not gem))), ('rust', red & gem)):
        for k in range(3): out[m & (band == k)] = RAMPS[name][k]
    out[mx < .26] = CHAR
    return Image.fromarray((np.concatenate([out, a[..., 3:]], -1) * 255).round().astype(np.uint8), 'RGBA')
