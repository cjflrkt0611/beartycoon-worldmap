"""22-0 겨울잠 설원 설산: 12/18 모자이크로 높이 그림·봉우리 찾기(세계 읽지 않음)."""
import numpy as np, json, sys
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent
d = np.load(H.parent/'15-1/모자이크_1218.npz', allow_pickle=True)
hg = d['hg'].astype(float); art = d['art']; tree = d['tree']
X0, X1, Z0, Z1 = 2800, 6000, 0, 1700
s = hg[Z0:Z1, X0:X1]
print('최고', s.max(), np.unravel_index(s.argmax(), s.shape))
# 봉우리: 64칸 창 최대
from scipy.ndimage import maximum_filter
mf = maximum_filter(s, 81)
pk = np.argwhere((s == mf) & (s > 120))
pk = sorted({(int(z), int(x)) for z, x in pk}, key=lambda p: -s[p])
seen = []
for z, x in pk:
    if all(abs(z-a)+abs(x-b) > 60 for a, b in seen): seen.append((z, x))
for z, x in seen[:25]: print('봉', X0+x, Z0+z, int(s[z, x]))
gy, gx = np.gradient(s); sh = np.clip(0.6 + (gx - gy) * 0.08, 0, 1)
v = np.clip((s - (-10)) / 250, 0, 1)
rgb = np.stack([sh*(120+135*v), sh*(130+125*v), sh*(150+105*v)], -1)
rgb[art[Z0:Z1, X0:X1]] = [230, 40, 40]
rgb[tree[Z0:Z1, X0:X1]] *= [0.6, 0.8, 0.6]
for lv in range(0, 260, 20):
    m = (s // 20 == lv // 20) & (np.roll(s, 1, 0) // 20 != lv // 20); rgb[m] *= 0.75
im = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
for z, x in seen[:25]: dr.ellipse([x-6, z-6, x+6, z+6], outline=(255, 255, 0), width=2); dr.text((x+8, z-6), f'{X0+x},{Z0+z} Y{int(s[z,x])}', fill=(0, 0, 0))
for gx_ in range(X0, X1, 200): dr.line([gx_-X0, 0, gx_-X0, 8], fill=0); dr.text((gx_-X0+2, 10), str(gx_), fill=0)
for gz in range(Z0, Z1, 200): dr.text((2, gz-Z0), str(gz), fill=0)
im.save(H/'설산_높이.png')
