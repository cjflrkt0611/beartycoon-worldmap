import numpy as np
from scipy.ndimage import median_filter, maximum_filter, minimum_filter
from PIL import Image, ImageDraw
d = np.load('땅_3450_200.npz', allow_pickle=True); hg = d['hg'].astype(float); X0, Z0 = 3450, 200
med = median_filter(hg, 15)
spike = hg - med > 8
g = np.where(spike, med, hg)
art = maximum_filter(d['art'].astype(np.uint8), 9) > 0
print('자연 땅 최고', g.max(), np.unravel_index(g.argmax(), g.shape))
for w in (19, 11):
    r = maximum_filter(g, w) - minimum_filter(g, w)
    ok = (r <= (4 if w == 19 else 3)) & ~art & ~spike
    zz, xx = np.nonzero(ok)
    print('창', w, '후보 수', ok.sum())
    best = sorted(zip(g[ok], xx, zz), reverse=True)[:400]
    pts = []
    for y, x, z in best:
        if all(abs(x-a)+abs(z-b) > 25 for _, a, b in pts): pts.append((y, x, z))
    for y, x, z in pts[:12]: print('  Y%d  %d,%d  범위%d' % (y, X0+x, Z0+z, r[z, x]))
gy, gx = np.gradient(g); sh = np.clip(0.6 + (gx - gy) * 0.1, 0, 1); v = np.clip((g - 60) / 120, 0, 1)
rgb = np.stack([sh*(90+165*v), sh*(110+145*v), sh*(140+115*v)], -1)
rgb[spike] = [120, 160, 255]; rgb[d['art']] = [255, 40, 40]; rgb[d['tree']] = [40, 120, 40]
for lv in range(0, 260, 5):
    m = (g // 5 == lv // 5) & (np.roll(g, 1, 0) // 5 != lv // 5); rgb[m] *= 0.8
im = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).resize((g.shape[1]*3, g.shape[0]*3), Image.NEAREST); dr = ImageDraw.Draw(im)
for x in range(0, g.shape[1], 50): dr.line([x*3, 0, x*3, 10], fill=0); dr.text((x*3+2, 10), str(X0+x), fill=0)
for z in range(0, g.shape[0], 50): dr.line([0, z*3, 10, z*3], fill=0); dr.text((12, z*3), str(Z0+z), fill=0)
im.save('설산_땅.png'); np.save('자연땅.npy', g)
