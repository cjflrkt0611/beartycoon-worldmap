"""r3 에서 걸린 것 자세히(읽기만) → r4_자세히.json"""
import sys, json, collections
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent; Z = HERE.parent.parent / '구역칠'
R = np.load(HERE / 'k1_판독.npz'); OX, OZ = [int(v) for v in R['origin']]
KEYS = [str(k) for k in R['keys']]; NMA = np.array([k.split('[')[0].split(':')[-1] for k in KEYS])
gy = R['gy'].astype(np.int32); H, W = gy.shape
E = np.load(HERE / 'r3_뒤.npz'); G1, U1, ZP = E['G1'], E['U1'], E['ZP']
G0 = NMA[R['gk']]; U0 = NMA[R['u1']]
wet = R['f_wat']
sl = np.hypot(*np.gradient(nd.uniform_filter(gy.astype(np.float32), 3)))
sl_raw = np.hypot(*np.gradient(gy.astype(np.float32)))
def tp(z, x): return f'/tp @s {int(x + OX)} {int(gy[z, x]) + 1} {int(z + OZ)}'
res = {}
# 1. 600칸↑ 흙 덩어리: 새 칸·옛 칸 몫, 자리
d1 = np.isin(G1, ['coarse_dirt', 'gravel']) & ~wet
new = d1 & (G1 != G0)
lab, n = nd.label(d1, structure=np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0
big = []
for i in np.nonzero(sz >= 600)[0]:
    m = lab == i
    if not (new & m).any(): continue
    zs, xs = np.nonzero(m)
    big.append(dict(칸=int(sz[i]), 새칸=int((new & m).sum()), 옛칸=int((m & ~new).sum()), 경사평균_흐림3=round(float(sl[m].mean()), 2), 경사평균_날것=round(float(sl_raw[m].mean()), 2),
                    구역=collections.Counter(ZP[m].tolist()).most_common(2), 범위=[int(xs.min() + OX), int(zs.min() + OZ), int(xs.max() + OX), int(zs.max() + OZ)], 가운데=tp(int(np.median(zs)), int(np.median(xs)))))
res['흙덩어리600↑(새칸이든것)'] = big
# 새 칸만 덩어리(옛 흙과 붙지 않게 셈)
labn, nn = nd.label(new, structure=np.ones((3, 3))); szn = np.bincount(labn.ravel())[1:]
res['새칸만_덩어리_최대'] = int(szn.max()); res['새칸만_400↑'] = int((szn >= 400).sum())
# 2. 가 거친 흙: 뼈(bone_block) 가까움 vs 길 가까움
bone = np.zeros((H, W), bool)
bone |= (NMA[R['tk']] == 'bone_block') | (G0 == 'bone_block')
bd = nd.distance_transform_edt(~bone); pd_ = nd.distance_transform_edt(~R['f_path'])
cg = new & (ZP == '가') & (G1 == 'coarse_dirt')
grassg = (ZP == '가') & (G0 == 'grass_block') & ~wet
res['가_거친흙_뼈거리'] = {k: round(float(((bd <= a) & (bd > b))[cg].mean()), 3) for k, (a, b) in {'0-30': (30, -1), '30-60': (60, 30), '60-120': (120, 60), '120+': (1e9, 120)}.items()}
res['가_거친흙비율_뼈거리별(잔디중)'] = {k: round(float(cg[grassg & (bd <= a) & (bd > b)].mean()), 3) for k, (a, b) in {'0-30': (30, -1), '30-60': (60, 30), '60-120': (120, 60), '120+': (1e9, 120)}.items()}
res['가_거친흙_길60안·뼈60밖_비율'] = round(float((cg & (pd_ <= 60) & (bd > 60)).sum() / cg.sum()), 3)
# 3. 64창: 이번 변경으로 85% 밑으로 떨어진 창
win = collections.Counter(); exs = []
for a in range(0, H - 63, 32):
    for b in range(0, W - 63, 32):
        mm = ~wet[a:a + 64, b:b + 64]
        if mm.sum() < 2048: continue
        z_ = collections.Counter(ZP[a:a + 64, b:b + 64][mm].tolist()).most_common(1)[0][0]
        if z_ == '' or sl[a:a + 64, b:b + 64][mm].mean() >= 0.3: continue
        g0 = G0[a:a + 64, b:b + 64][mm]; g1 = G1[a:a + 64, b:b + 64][mm]
        if (g0 == g1).all(): continue
        t0 = collections.Counter(g0.tolist()).most_common(1)[0][1] / mm.sum(); t1 = collections.Counter(g1.tolist()).most_common(1)[0][1] / mm.sum()
        win[(z_, '전85↑후85↓' if t0 >= .85 and t1 < .85 else ('전부터85↓' if t0 < .85 else '후도85↑'))] += 1
        if t0 >= .85 and t1 < .85 and len(exs) < 6: exs.append([z_, round(t0, 3), round(t1, 3), tp(a + 32, b + 32)])
res['64창_변경탓'] = {f'{k[0]} {k[1]}': v for k, v in sorted(win.items())}; res['64창_변경탓_예'] = exs
# 4. 가 경계와 개울: 경계 칸마다 물 거리, 같은 거리(±2)로 64칸↑ 이어지는지
watd = nd.distance_transform_edt(~wet)
for z in ('가', '나'):
    m = ZP == z; e = m & ~nd.binary_erosion(m)
    out = {}
    for d0 in range(0, 13, 2):
        band = e & (np.abs(watd - d0) <= 2)
        lab2, n2 = nd.label(band, structure=np.ones((3, 3)))
        if n2:
            s2 = np.bincount(lab2.ravel())[1:]; i = int(np.argmax(s2)); zs, xs = np.nonzero(lab2 == i + 1)
            out[f'물거리{d0}±2'] = [int(s2.max()), tp(zs[len(zs) // 2], xs[len(xs) // 2])]
    res[f'{z}_경계_물나란'] = out
# 물 칸이 구역 경계 안/밖 어느 쪽인지(가: 개울 양쪽이 같은 바이옴인지)
m = ZP == '가'; wv = wet & nd.binary_dilation(m, iterations=8) & ~nd.binary_erosion(m, iterations=8)
res['가_경계8칸안_물칸'] = int(wv.sum())
# 5. ±1칸 곧은 흐린 경계 자리
def runs_tol_where(edge, tol=1):
    best = (0, None)
    for T in (False, True):
        A = edge.T if T else edge
        acc = np.zeros_like(A)
        for dd in range(-tol, tol + 1): acc |= np.roll(A, dd, 0)
        for i, row in enumerate(acc):
            if not row.any(): continue
            d = np.diff(np.r_[0, row.astype(np.int8), 0]); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]; k = int(np.argmax(e - s))
            if e[k] - s[k] > best[0]: best = (int(e[k] - s[k]), (int(s[k] + (e[k] - s[k]) // 2), i) if T else (i, int(s[k] + (e[k] - s[k]) // 2)), '남북' if T else '동서')
    return best
for z in ('가', '나', '다'):
    m = ZP == z; sm = nd.gaussian_filter(m.astype(np.float32), 6) > 0.5; e = sm & ~nd.binary_erosion(sm)
    b = runs_tol_where(e)
    res[f'{z}_흐린경계_곧은줄'] = [b[0], tp(*b[1]) if b[1] else None, b[2] if len(b) > 2 else None]
    # 장식(블록) 경계: 바뀐 칸 밀도 흐림 > 작은 값의 바깥선
    chg = ((G1 != G0) | (U1 != U0)) & (ZP == z) if False else ((G1 != G0) | (U1 != U0))
json.dump(res, open(HERE / 'r4_자세히.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str))
