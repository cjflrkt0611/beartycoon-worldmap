"""06-3 조사(읽기만): 항목 자리 높이 음영 + 인공/통나무/뼈 겹침 + 수치.
출력: Preview/06-3_조사_*.png, QA/06-3_조사.json
실행: python -I Source/06-3_조사.py"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import importlib.util
_spec = importlib.util.spec_from_file_location('sh', WS/'Source/06-1_음영.py'); SH = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(SH)
from b61 import straight_cliffs, stamp_edges, coast_offset, coast_periodicity
ED = WS/'Editing'; PV = WS/'Preview'; QA = WS/'QA'
X0, Z0 = 3072, 0
A = np.load(ED/'06-3_전판독.npz'); NM = json.loads((ED/'06-3_전이름.json').read_text(encoding='utf8'))
L = np.load(ED/'06-3_잠금.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
water = (fl > g) & ~A['flv']; land = ~water & (g > -64)
gname = np.array(NM['블록'])[A['gid']]
def crop(nm, x0, z0, x1, z1, sc=1.0, over=True):
    sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    rgb = SH.shade(g[sl], water[sl])
    if over:
        rgb = rgb.copy()
        rgb[L['art'][sl]] = (255, 0, 0); rgb[L['hlog'][sl]] = (255, 160, 0); rgb[L['bone'][sl]] = (255, 255, 255)
        rgb[gname[sl] == 'dirt_path'] = (200, 0, 200)
    im = Image.fromarray(rgb)
    if sc != 1: im = im.resize((int((x1-x0)*sc), int((z1-z0)*sc)), Image.NEAREST if sc > 1 else Image.BILINEAR)
    d = ImageDraw.Draw(im); f = SH.font(14)
    d.text((4, 4), f'{nm} X{x0}–{x1} Z{z0}–{z1}', fill=(255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
    step = 50 if (x1-x0) <= 800 else 250
    for k in range((x0//step+1)*step, x1, step): d.line([((k-x0)*sc, 0), ((k-x0)*sc, 8)], fill=(255, 255, 0)); d.text(((k-x0)*sc+2, 10), str(k), fill=(255, 255, 0), font=SH.font(10))
    for k in range((z0//step+1)*step, z1, step): d.line([(0, (k-z0)*sc), (8, (k-z0)*sc)], fill=(255, 255, 0)); d.text((10, (k-z0)*sc-6), str(k), fill=(255, 255, 0), font=SH.font(10))
    im.save(PV/f'06-3_조사_{nm}.png')
crop('전체', 3072, 0, 6144, 4608, 0.33)
crop('T2c_툰드라북해안', 3450, 40, 4800, 320, 1.0)
crop('T6_바람북동', 4900, 850, 5450, 1200, 2.0)
crop('T6_산맥동면', 4650, 250, 5150, 1350, 0.8)
crop('T7_툰드라', 3550, 450, 4350, 1200, 1.0)
crop('T9_사막동쪽', 5200, 3080, 5700, 3400, 2.0)
OUT = {}
# T2c 해안선(열마다 가장 북쪽 땅)
sub = land[0:400, 3450-X0:4800-X0]
c = coast_offset(sub, 'N')
OUT['T2c_해안z_20칸'] = [None if np.isnan(v) else int(v) for v in c[::20]]
OUT['T2c_주기성'] = coast_periodicity(c, minlag=20, detrend=300)
# 해안 절벽 윗면: 열마다 해안에서 남쪽 40칸 안 최고 높이
tops = []
for i in range(sub.shape[1]):
    if np.isnan(c[i]): tops.append(np.nan); continue
    z = int(c[i]); tops.append(g[z:z+40, 3450-X0+i].max())
tops = np.array(tops, float)
OUT['T2c_윗면최고_20칸'] = [None if np.isnan(v) else int(v) for v in tops[::20]]
OUT['T2c_윗면주기성'] = coast_periodicity(tops, minlag=20, detrend=300)
# T9 높이 단면
sl = (slice(3080, 3400), slice(5200-X0, 5700-X0))
OUT['T9_블록종류'] = {k: int(v) for k, v in zip(*np.unique(gname[sl], return_counts=True)) if v > 200}
for zz in (3150, 3200, 3250, 3300, 3330):
    OUT[f'T9_단면Z{zz}'] = [int(v) for v in g[zz, 5450-X0:5700-X0:10]]
for xx in (5600, 5615, 5620, 5625, 5640):
    OUT[f'T9_단면X{xx}'] = [int(v) for v in g[3120:3360:10, xx-X0]]
(QA/'06-3_조사.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
print(json.dumps(OUT, ensure_ascii=False)[:3000])
