"""현황 확대 고도도(핵심층 범위) — 설계 전 배치 확인용. python -I Source/03-1A_확대도.py [npy] [out]"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
z = np.load(ED/'03-1A_현황.npz')
h = np.load(sys.argv[1]) if len(sys.argv) > 1 else z['ground']
out = sys.argv[2] if len(sys.argv) > 2 else str(WS/'Preview'/'_tmp_현황확대.png')
sea = z['sea']; pres = z['preserve']
X0, X1, Z0, Z1 = 4450, 5850, 650, 1750
a = h[Z0:Z1, X0:X1].astype(float)
t = np.clip((a-60)/200, 0, 1)
gz, gx = np.gradient(a)
sh = np.clip(0.9-0.08*gx-0.08*gz, 0.4, 1.3)
rgb = np.stack([60+190*t, 120+120*t, 60+190*t], -1)*sh[..., None]
rgb[sea[Z0:Z1, X0:X1]] = [40, 80, 170]
ai = a.astype(int)
for l in range(70, 320, 10):
    e = ai >= l; ed = (e ^ np.roll(e, 1, 0)) | (e ^ np.roll(e, 1, 1))
    rgb[ed] *= 0.5 if l % 50 == 0 else 0.75
pm = pres[Z0:Z1, X0:X1] & ~sea[Z0:Z1, X0:X1]
rgb[pm] = rgb[pm]*0.7+np.array([150, 60, 190])*0.3
im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
d = ImageDraw.Draw(im); F = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 14)
for x in range(4500, X1, 100):
    d.line([(x-X0, 0), (x-X0, 8)], fill=(0, 0, 0)); d.text((x-X0+2, 2), str(x), fill=(0, 0, 0), font=F)
for zz in range(700, Z1, 100):
    d.line([(0, zz-Z0), (8, zz-Z0)], fill=(0, 0, 0)); d.text((10, zz-Z0-8), str(zz), fill=(0, 0, 0), font=F)
im.save(out)
