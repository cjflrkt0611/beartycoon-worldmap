"""재검토-1: 상자 경계 네 줄의 걸을 면 높이차(안 맨끝 칸 ↔ 바깥 첫 칸), 전·후. 2↑ 칸 수와 최대."""
import json
from pathlib import Path
import numpy as np
OUT = Path(__file__).parent
d = np.load(OUT/'d8_지면.npz'); ox, oz = d['origin']
res = {}
for tag in ('전', '후'):
    S = d[f'S_{tag}'].astype(int); r = {}
    for nm, (a, b) in {'서 x1639|1640': ((slice(1800-oz, 2440-oz), 1639-ox), (slice(1800-oz, 2440-oz), 1640-ox)),
                       '동 x3279|3280': ((slice(1800-oz, 2440-oz), 3279-ox), (slice(1800-oz, 2440-oz), 3280-ox)),
                       '북 z1799|1800': ((1799-oz, slice(1640-ox, 3280-ox)), (1800-oz, slice(1640-ox, 3280-ox))),
                       '남 z2439|2440': ((2439-oz, slice(1640-ox, 3280-ox)), (2440-oz, slice(1640-ox, 3280-ox)))}.items():
        dd = np.abs(S[a]-S[b]); r[nm] = dict(높이차2이상=int((dd >= 2).sum()), 높이차3이상=int((dd >= 3).sum()), 최대=int(dd.max()))
    res[tag] = r
# 경계 띠 40칸 안: 후-전 높이 변화량의 최대(경계 거리별)
G0, G1 = d['G_전'].astype(int), d['G_후'].astype(int); Zn, Xn = G0.shape
zz, xx = np.mgrid[oz:oz+Zn, ox:ox+Xn]
dist = np.minimum.reduce([xx-1640, 3279-xx, zz-1800, 2439-zz])
band = {}
for lo, hi in ((0, 2), (2, 5), (5, 10), (10, 20), (20, 40)):
    m = (dist >= lo) & (dist < hi); dg = np.abs(G1-G0)[m]
    band[f'{lo}-{hi}칸'] = dict(바뀐열=int((dg > 0).sum()), 최대변화=int(dg.max()))
res['경계띠_높이변화'] = band
json.dump(res, open(OUT/'r1_경계.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
