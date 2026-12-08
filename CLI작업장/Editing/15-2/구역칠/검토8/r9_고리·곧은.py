"""(읽기만) 1) 큰 거친 흙 덩어리 '가운데 되돌림'이 만든 테두리 고리: 덩어리 속 구멍 수·테두리 몫
2) 4×4 경계를 ±2칸 안에서 곧게 잰 길이(x·z 방향)와 자리 → r9.json"""
import json, sys
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent
R = np.load(HERE.parent / '검토' / 'r1_판독.npz'); OX, OZ = [int(v) for v in R['origin']]
E = np.load(HERE / 'r3_뒤.npz'); G1, ZP, B0 = E['G1'], E['ZP'], E['B0']
KEYS = [str(k) for k in R['keys']]; NMA = np.array([k.split('[')[0].split(':')[-1] for k in KEYS]); G0 = NMA[R['gk']]
gy = R['gy']
def tp(z, x): return f'/tp @s {int(x + OX)} {int(gy[z, x]) + 1} {int(z + OZ)}'
res = {}
new = (G1 == 'coarse_dirt') & (G0 != 'coarse_dirt')
# 덩어리를 4칸 닫기로 묶어 '한 무리'로 보고, 무리 속 잔디 구멍(1–30칸) 수
grp = nd.binary_closing(new, structure=np.ones((3, 3)), iterations=2)
lab, n = nd.label(grp, structure=np.ones((3, 3))); sz = np.bincount(lab.ravel())[1:]
rings = []
for i in np.nonzero(sz >= 300)[0] + 1:
    sl = nd.find_objects(lab == i)[0] if False else None
objs = nd.find_objects(lab)
for i, s in enumerate(objs):
    if s is None or sz[i] < 300: continue
    m = lab[s] == i + 1; nm_ = new[s] & m
    filled = nd.binary_fill_holes(nm_)
    holes = filled & ~nm_
    hl, hn = nd.label(holes); hs = np.bincount(hl.ravel())[1:] if hn else np.array([])
    small = int(((hs >= 1) & (hs <= 30)).sum()) if hn else 0
    ring_frac = float(holes.sum() / max(1, filled.sum()))
    zs, xs = np.nonzero(m)
    rings.append(dict(칸=int(nm_.sum()), 잔디구멍_1to30칸=small, 구멍몫=round(ring_frac, 3), 자리=tp(int(zs.mean()) + s[0].start, int(xs.mean()) + s[1].start)))
rings.sort(key=lambda r: -r['잔디구멍_1to30칸'])
res['새거친흙_큰무리(300↑)'] = rings[:12]; res['구멍20개넘는무리'] = sum(1 for r in rings if r['잔디구멍_1to30칸'] > 20)
# 2) ±2 곧은 경계
def runs_tol(edge, tol):
    best = []
    for T in (False, True):
        A = edge.T if T else edge
        acc = np.zeros_like(A)
        for dd in range(-tol, tol + 1): acc |= np.roll(A, dd, 0)
        for i, row in enumerate(acc):
            if not row.any(): continue
            d = np.diff(np.r_[0, row.astype(np.int8), 0]); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]
            for a, b in zip(s, e):
                if b - a >= 48: best.append((int(b - a), (int((a + b) // 2), i) if T else (i, int((a + b) // 2)), '남북' if T else '동서'))
    best.sort(key=lambda t: -t[0]); out = []; seen = []
    for L_, (z, x), dr in best:
        if any(abs(z - z2) < 40 and abs(x - x2) < 40 for z2, x2 in seen): continue
        seen.append((z, x)); out.append([L_, dr, tp(z, x)])
    return out[:6]
for z in ('가', '나', '다'):
    m = ZP == z; e = m & ~nd.binary_erosion(m)
    res[f'{z}_4x4경계_pm2곧은줄_48↑'] = runs_tol(e, 2)
    # 기존 바이옴 경계와 겹치는 구역 경계 몫(바깥 이웃의 바이옴이 '칠하지 않는 바이옴'인 곳)
    ring = nd.binary_dilation(m, iterations=1) & ~m
    Bp = np.repeat(np.repeat(B0, 4, 0), 4, 1)[:m.shape[0], :m.shape[1]]
    res[f'{z}_바깥이웃_칠안하는바이옴몫'] = round(float(np.isin(Bp[ring], ['pale_garden', 'windswept_hills', 'taiga', 'meadow', 'river', 'swamp', 'ocean', 'dark_forest']).mean()), 3)
json.dump(res, open(HERE / 'r9.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
