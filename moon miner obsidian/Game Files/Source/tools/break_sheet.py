# Symbol breaking animation, reusable for any symbol: 8 frames in one row, transparent, symbol centred.
#   1 whole -> 2-5 cracks spread from a drill hit on the right edge (with a slight shake) -> 6-7 the symbol
#   crumbles along those same cracks into chunky pieces with a puff of gray moon dust -> 8 empty, fading dust.
# The cracks are the boundaries of the pieces, so it breaks exactly where it cracked. Flat colours, no blur.
#   python break_sheet.py <symbol.png|webp> <out.png> [cell px, default 384] [seed]
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

src, out = sys.argv[1], sys.argv[2]
CELL = int(sys.argv[3]) if len(sys.argv) > 3 else 384
rnd = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 7)
CRACK = (42, 42, 46, 255); DUST = (154, 151, 143); DUST_EDGE = (98, 96, 90)

sym = Image.open(src).convert('RGBA'); sym = sym.crop(sym.getbbox())
k = CELL * .72 / max(sym.size); sym = sym.resize((round(sym.width * k), round(sym.height * k)), Image.LANCZOS)
base = Image.new('RGBA', (CELL, CELL)); ox, oy = (CELL - sym.width) // 2, (CELL - sym.height) // 2; base.alpha_composite(sym, (ox, oy))
A = np.asarray(base)[..., 3] > 30
ys, xs = np.nonzero(A); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
cy = (y0 + y1) / 2
# drill hit: the rightmost point of the symbol near its vertical middle
row = A[int(cy)]; hx = np.nonzero(row)[0].max() if row.any() else x1; hit = (hx, cy)

# pieces: a few chunky Voronoi cells, with seeds packed slightly toward the hit so it shatters there first
seeds = [(rnd.uniform(x0, x1), rnd.uniform(y0, y1)) for _ in range(6)] + [(hx - (x1 - x0) * .18, cy + rnd.uniform(-20, 20))]
gy, gx = np.mgrid[0:CELL, 0:CELL]
dist = np.stack([(gx - sx) ** 2 + (gy - sy) ** 2 for sx, sy in seeds])
lab = dist.argmin(0)
edge = np.zeros_like(A)
edge[:, :-1] |= lab[:, :-1] != lab[:, 1:]; edge[:-1, :] |= lab[:-1, :] != lab[1:, :]
edge &= A
crackw = np.asarray(Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
crackw &= A
dhit = np.hypot(gx - hit[0], gy - hit[1]); R = dhit[A].max()

def cracked(reach, dx=0):
    f = base.copy(); a = np.asarray(f).copy()
    m = crackw & (dhit <= reach)
    a[m] = CRACK
    # the impact mark where the drill bit hits: a small star of cracks that grows each frame
    st = Image.new('L', (CELL, CELL)); sd = ImageDraw.Draw(st); L = min(reach * .35, 46); hx_, hy_ = hit[0] - 6, hit[1]
    for j, ang in enumerate((180, 145, 215, 120, 240)):
        ll = L * (1 if j < 3 else .6); r_ = math.radians(ang)
        sd.line((hx_, hy_, hx_ + math.cos(r_) * ll, hy_ + math.sin(r_) * ll), fill=255, width=5)
    sm = (np.asarray(st) > 0) & A; a[sm] = CRACK
    im = Image.fromarray(a); fr = Image.new('RGBA', (CELL, CELL)); fr.alpha_composite(im, (dx, 0)); return fr

def dust(fr, t, fade=1.0):
    """A puff of flat gray dust: solid round clouds with a darker rim, growing and drifting out from the centre."""
    d = ImageDraw.Draw(fr); r2 = random.Random(11)
    for i in range(9):
        ang = r2.uniform(0, 2 * math.pi); dd = (20 + r2.uniform(0, 60)) * (0.4 + t)
        x = CELL / 2 + math.cos(ang) * dd * 1.3; y = cy + 20 + math.sin(ang) * dd * .7 - t * 25
        r = (14 + r2.uniform(0, 20)) * (0.55 + t * .9)
        al = int(255 * fade)
        d.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), fill=DUST_EDGE + (al,))
        d.ellipse((x - r, y - r, x + r, y + r), fill=DUST + (al,))

def pieces(t):
    """The symbol in pieces: each cell moves out from the centre, falls with gravity and turns a little."""
    fr = Image.new('RGBA', (CELL, CELL)); a = np.asarray(base)
    ccx, ccy = (x0 + x1) / 2, cy
    for i in range(len(seeds)):
        m = (lab == i) & A
        if not m.any(): continue
        pa = np.zeros_like(a); pa[m] = a[m]; pa[m & crackw] = CRACK
        pyy, pxx = np.nonzero(m); pcx, pcy = pxx.mean(), pyy.mean()
        vx, vy = pcx - ccx, pcy - ccy; n = math.hypot(vx, vy) or 1; vx, vy = vx / n, vy / n
        if pcx > ccx: vx += .6   # pieces near the hit are knocked away from the drill
        dx = vx * 70 * t - (25 * t if pcx > ccx else 0); dy = vy * 30 * t + 150 * t * t
        rot = (i % 2 * 2 - 1) * (25 + 10 * i) * t
        p = Image.fromarray(pa).rotate(rot, center=(pcx, pcy), resample=Image.BICUBIC)
        fr.alpha_composite(p, (int(dx), int(dy))) if int(dx) >= 0 and int(dy) >= 0 else fr.paste(p, (int(dx), int(dy)), p)
    return fr

frames = [base.copy(),
          cracked(R * .32),
          cracked(R * .55, 3),
          cracked(R * .8, -3),
          cracked(R * 1.05, 2)]
f6 = pieces(.22); dust(f6, .15); frames.append(f6)
f7 = pieces(.5); dust(f7, .55); frames.append(f7)
f8 = Image.new('RGBA', (CELL, CELL)); dust(f8, .95, fade=.35); frames.append(f8)
sheet = Image.new('RGBA', (CELL * 8, CELL))
for i, f in enumerate(frames): sheet.alpha_composite(f, (i * CELL, 0))
sheet.save(out); print('sheet', sheet.size)
