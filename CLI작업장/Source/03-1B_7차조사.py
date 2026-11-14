"""03-1B 7차 조사: 6차 높이장의 핵심층 해안·남쪽 가장자리를 본다(월드는 열지 않음).
출력: Preview/03-1B_7차조사_해안.png, 화면 수치"""
from pathlib import Path
import json
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
z = np.load(ED/'03-1A_현황.npz'); g0 = z['ground'].astype(np.int32); sea = z['sea']; dsea = z['dsea']
h6 = np.load(ED/'03-1A_설계높이_6차.npy').astype(np.int32)
pm = np.load(ED/'03-1A_보존마스크3.npz'); pres = pm['preserve']; names = list(pm['names'])
AX = np.load(ED/'03-1A_설계6_보조.npz'); BAND = AX['band_c']; RAMP = AX['ramp']
DONG = json.loads((ED/'03-1A_동선_6차.json').read_text(encoding='utf8'))
print(names)
H, W = g0.shape; print(H, W)
CZ = (slice(500, 1750), slice(4400, 5950))
hs = h6[CZ].astype(float)
STOPS = np.array([[0, 70, 120, 90], [0.12, 105, 145, 88], [0.3, 140, 140, 105], [0.5, 165, 160, 150], [0.68, 215, 215, 222], [1, 252, 252, 255]])
t = np.clip((hs-60)/(250-60), 0, 1)
rgb = np.stack([np.interp(t, STOPS[:, 0], STOPS[:, i]) for i in (1, 2, 3)], -1)
gz, gx = np.gradient(hs); rgb *= np.clip(0.9-0.07*gx-0.09*gz, 0.4, 1.3)[..., None]
for l in range(70, 300, 10):
    e = hs >= l; ed = (e ^ np.roll(e, 1, 0)) | (e ^ np.roll(e, 1, 1)); rgb[ed] *= (0.5 if l % 50 == 0 else 0.75)
rgb[sea[CZ]] = [40, 80, 165]
pmm = (pres & ~sea)[CZ]; rgb[pmm] = rgb[pmm]*0.6+np.array([150, 60, 190])*0.4
chg = (h6 != g0)[CZ]; edge = chg ^ ndi.binary_erosion(chg); rgb[edge] = [255, 0, 0]
im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))); d = ImageDraw.Draw(im)
FS = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 12)
x0, z0 = CZ[1].start, CZ[0].start
for x in range(4400, 5950, 50):
    d.line([(x-x0, 0), (x-x0, 6 if x % 100 else 14)], fill=(0, 0, 0))
    if x % 100 == 0: d.text((x-x0+2, 2), str(x), fill=(0, 0, 0), font=FS)
for zc in range(500, 1750, 50):
    d.line([(0, zc-z0), (6 if zc % 100 else 14, zc-z0)], fill=(0, 0, 0))
    if zc % 100 == 0: d.text((16, zc-z0-7), str(zc), fill=(0, 0, 0), font=FS)
for r, col in zip(DONG['동선'], ((220, 30, 30), (30, 70, 220), (20, 150, 60), (230, 120, 0))):
    d.line([(q[0]-x0, q[1]-z0) for q in r['좌표']], fill=col, width=2)
im.save(PV/'03-1B_7차조사_해안.png'); print(im.size)
# 해안 프로필: 해안 칸에서 내륙으로
coast = ndi.binary_dilation(sea) & ~sea
for nm, (xa, xb, za, zb) in {'대각해안': (4850, 5750, 600, 1100), '동해안': (5600, 5950, 900, 1500), '서북단': (4500, 4850, 500, 900)}.items():
    m = coast.copy(); m[:, :xa] = False; m[:, xb:] = False; m[:za] = False; m[zb:] = False
    print(nm, '해안칸', int(m.sum()), '변경열 닿는 해안칸', int((m & (h6 != g0)).sum()))
    for dd in (2, 5, 10, 15, 20, 30, 40, 60, 80, 120, 160, 200):
        mm = (np.abs(dsea-dd) < 0.7); mm[:, :xa] = False; mm[:, xb:] = False; mm[:za] = False; mm[zb:] = False
        print(f'  d={dd}: h6 중앙 {np.median(h6[mm]):.0f} p10 {np.percentile(h6[mm],10):.0f} p90 {np.percentile(h6[mm],90):.0f}  g0 중앙 {np.median(g0[mm]):.0f}  변경비율 {(h6!=g0)[mm].mean():.2f}')
