"""검토2-12: 지형 보정용 칸 목록(읽기만). 결과 고칠칸_지형.json
 - 되돌림(백업 값으로): 돌기둥·문 유적(x2934–2974 z2394–2434), 나선 계단 돌벽돌 2칸, 구멍 테 장식(x3209–3212·3218, Y83–84) — 백업과 다른 칸 전부(전 블록 키 포함)
 - 개울 속 나무(2751,84,1863) 덩어리 칸(걷기 후보)
 - 상자 경계 곧은 턱 자리(동 x3279|3280, 남 z2439|2440, 높이차 2↑) 목록"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, str(Path(__file__).parent))
import h_read as H
OUT = Path(__file__).parent
keys = json.load(open(OUT/'keys.json', encoding='utf8'))
d = np.load(OUT/'diff_지형.npz'); x, y, z, a, b = d['x'], d['y'], d['z'], d['a'], d['b']
res = {}
def pick(m): return [(int(x_), int(y_), int(z_), keys[a_], keys[b_]) for x_, y_, z_, a_, b_ in zip(x[m], y[m], z[m], a[m], b[m])]
res['되돌림_돌기둥유적'] = pick((x >= 2934) & (x <= 2974) & (z >= 2394) & (z <= 2434))
res['되돌림_계단돌벽돌'] = pick((x == 3213) & (z == 2319) & (y >= 63) & (y <= 64))
art = np.array([('cobble' in k or 'brick' in k) for k in keys])
res['되돌림후보_구멍테장식'] = pick(((x >= 3209) & (x <= 3212) & (z >= 2318) & (z <= 2330) | (x == 3218) & (z == 2345)) & (art[a]) & (y >= 83))
# 개울 속 나무
A = H.read_crop(2740, 1852, 2762, 1874, 80, 100); K = H.keys(); nm = np.array([k.split('[')[0].split(':')[1] for k in K])
tp = (np.char.endswith(nm, '_log') | np.char.endswith(nm, '_wood') | np.char.endswith(nm, '_leaves') | np.char.endswith(nm, '_fence'))[A]
lab, n = nd.label(tp, np.ones((3, 3, 3), bool)); c = lab[84-80, 1863-1852, 2751-2740]
res['개울속나무_칸'] = [(int(p[2]+2740), int(p[0]+80), int(p[1]+1852), K[A[tuple(p)]]) for p in np.argwhere(lab == c)] if c else []
# 경계 턱
g = np.load(OUT/'d8_지면.npz'); ox, oz = g['origin']; S1 = g['S_후'].astype(int); S0 = g['S_전'].astype(int)
e = []
for zz in range(1800, 2440):
    a1, b1 = S1[zz-oz, 3279-ox], S1[zz-oz, 3280-ox]
    if abs(a1-b1) >= 2: e.append(('동', 3279, int(zz), int(a1), int(b1), int(S0[zz-oz, 3279-ox])))
for xx in range(1640, 3280):
    a1, b1 = S1[2439-oz, xx-ox], S1[2440-oz, xx-ox]
    if abs(a1-b1) >= 2: e.append(('남', int(xx), 2439, int(a1), int(b1), int(S0[2439-oz, xx-ox])))
res['경계턱_안쪽높이_바깥높이_전높이'] = e
json.dump(res, open(OUT/'고칠칸_지형.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print({k: len(v) for k, v in res.items()})
