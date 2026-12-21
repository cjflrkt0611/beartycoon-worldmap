"""설산 능선 확대 그림 + 평평한 자리 후보(11×11 창 높이차 ≤3, 인공·나무 없음)."""
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
from scipy.ndimage import maximum_filter, minimum_filter
H = Path(__file__).resolve().parent
d = np.load(H.parent/'15-1/모자이크_1218.npz', allow_pickle=True)
hg = d['hg'].astype(float); art = d['art']; tree = d['tree']; sf = d['sf']; top = d['top']
X0, X1, Z0, Z1 = 3400, 4700, 100, 560
s = hg[Z0:Z1, X0:X1]
rng = maximum_filter(s, 13) - minimum_filter(s, 13)
bad = maximum_filter((art | tree)[Z0:Z1, X0:X1].astype(np.uint8), 25) > 0
ok = (rng <= 3) & ~bad & (s > 150)
print('평평 칸', ok.sum())
from scipy.ndimage import label, center_of_mass
lab, n = label(ok)
c = []
for i in range(1, n+1):
    m = lab == i; k = m.sum()
    if k < 40: continue
    zz, xx = np.nonzero(m); j = np.argmax(s[m])
    c.append((int(s[m].mean()), k, X0+int(xx.mean()), Z0+int(zz.mean())))
c.sort(reverse=True)
for r in c[:30]: print('후보 Y%d 넓이%d 가운데 %d,%d' % r)
gy, gx = np.gradient(s); sh = np.clip(0.6 + (gx - gy) * 0.1, 0, 1)
v = np.clip((s - 60) / 180, 0, 1)
rgb = np.stack([sh*(90+165*v), sh*(110+145*v), sh*(140+115*v)], -1)
rgb[ok] = rgb[ok]*0.5 + np.array([60, 200, 60])*0.5
rgb[(art)[Z0:Z1, X0:X1]] = [230, 40, 40]
for lv in range(0, 260, 10):
    m = (s // 10 == lv // 10) & (np.roll(s, 1, 0) // 10 != lv // 10); rgb[m] *= 0.8
im = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).resize(((X1-X0)*2, (Z1-Z0)*2), Image.NEAREST); dr = ImageDraw.Draw(im)
for i, (y, k, x, z) in enumerate(c[:30]): dr.text(((x-X0)*2+4, (z-Z0)*2-6), f'{i}:Y{y}', fill=(255, 255, 0))
for gx_ in range(X0, X1, 100): dr.line([(gx_-X0)*2, 0, (gx_-X0)*2, 12], fill=0); dr.text(((gx_-X0)*2+2, 12), str(gx_), fill=(0, 0, 0))
for gz in range(Z0, Z1, 50): dr.text((2, (gz-Z0)*2), str(gz), fill=(0, 0, 0))
im.save(H/'능선_자리.png')
