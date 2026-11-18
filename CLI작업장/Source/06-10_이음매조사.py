"""06-10 이음매 조사(읽기만): Editing/06-10_전판독.npz(맵 전체 지면 g, 물 fl) → 곧은 단차선 목록.
곧은 단차선 = X(또는 Z) 축 한 경계에서만 지면이 2칸↑ 같은 방향으로 바뀌고(바로 옆 경계는 ±1 이하), 그런 칸이 24칸↑ 이어진 줄.
 - 짧게 끊긴 칸(3칸 이하)은 이어 본다. 바다·물 칸, 단차 17칸↑(의도한 절벽·몸체)는 뺀다.
출력: QA/06-10_이음매조사.json(줄 목록), Editing/06-10_이음매.npz(줄 칸 표시), Preview/06-10_조사_이음매_q*.png(4분면)
실행: python -I Source/06-10_이음매조사.py [후]"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
tag = '후' if '후' in sys.argv else '전'
A = np.load(ED/f'06-10_{tag}판독.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
water = (fl > g) & ~A['flv']
land = (~water) & (g > -64)
H, W = g.shape
MINLEN, GAP, MAXSTEP = 24, 3, 16

def lines(axis):
    """axis=1: X 경계(x|x+1), 줄은 Z 방향으로 이어짐. axis=0: Z 경계, 줄은 X 방향."""
    d = np.diff(g, axis=axis)                       # (H,W-1) or (H-1,W)
    lnd = land[:, 1:] & land[:, :-1] if axis == 1 else land[1:, :] & land[:-1, :]
    ad = np.abs(d)
    if axis == 1:
        prev = np.pad(ad, ((0, 0), (1, 0)), constant_values=0)[:, :-1]; nxt = np.pad(ad, ((0, 0), (0, 1)), constant_values=0)[:, 1:]
    else:
        prev = np.pad(ad, ((1, 0), (0, 0)), constant_values=0)[:-1, :]; nxt = np.pad(ad, ((0, 1), (0, 0)), constant_values=0)[1:, :]
    cand = lnd & (ad >= 2) & (ad <= MAXSTEP) & (prev <= 1) & (nxt <= 1)
    sgn = np.sign(d)
    out = []
    pos = cand & (sgn > 0); neg = cand & (sgn < 0)
    for m, s in ((pos, 1), (neg, -1)):
        # 줄 방향으로 GAP 이하 틈을 메워 이음
        st = np.zeros((GAP*2+1, 1), bool) if axis == 1 else np.zeros((1, GAP*2+1), bool)
        st[:] = True
        mm = nd.binary_closing(m, structure=st) | m
        lab, n = nd.label(mm, structure=(np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]]) if axis == 1 else np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]])))
        if n == 0: continue
        objs = nd.find_objects(lab)
        for k, sl in enumerate(objs):
            if sl is None: continue
            zs, xs = sl
            L = (zs.stop-zs.start) if axis == 1 else (xs.stop-xs.start)
            if L < MINLEN: continue
            sub = lab[sl] == k+1
            real = m[sl] & sub
            if real.sum() < 0.6*L: continue
            dd = np.abs(d[sl][real])
            if axis == 1:
                x = xs.start; out.append(dict(축='X', x=int(x), z0=int(zs.start), z1=int(zs.stop-1), 길이=int(L), 단차_중앙=float(np.median(dd)), 단차_최대=int(dd.max()), 방향=int(s)))
            else:
                z = zs.start; out.append(dict(축='Z', z=int(z), x0=int(xs.start), x1=int(xs.stop-1), 길이=int(L), 단차_중앙=float(np.median(dd)), 단차_최대=int(dd.max()), 방향=int(s)))
    return out

LX = lines(1); LZ = lines(0)
ALL = LX+LZ
for e in ALL:
    if e['축'] == 'X': e['512경계'] = (e['x']+1) % 512 == 0; e['16경계'] = (e['x']+1) % 16 == 0
    else: e['512경계'] = (e['z']+1) % 512 == 0; e['16경계'] = (e['z']+1) % 16 == 0
ALL.sort(key=lambda e: -e['길이']*e['단차_중앙'])
M = np.zeros((H, W), bool)
for e in ALL:
    if e['축'] == 'X': M[e['z0']:e['z1']+1, e['x']:e['x']+2] = True
    else: M[e['z']:e['z']+2, e['x0']:e['x1']+1] = True
np.savez_compressed(ED/f'06-10_이음매_{tag}.npz', M=M)
summ = dict(줄수=len(ALL), 총길이=int(sum(e['길이'] for e in ALL)), X축=len(LX), Z축=len(LZ),
            경계512=sum(e['512경계'] for e in ALL), 경계16=sum(e['16경계'] for e in ALL),
            단차분포={str(k): sum(1 for e in ALL if int(round(e['단차_중앙'])) == k) for k in range(2, 17)})
(QA/f'06-10_이음매조사_{tag}.json').write_text(json.dumps(dict(요약=summ, 줄=ALL), ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(summ, ensure_ascii=False))
# 그림: 4분면 높이 음영 + 이음매 빨강
try:
    from PIL import Image
    gf = g.astype(np.float32)
    gy, gx = np.gradient(nd.gaussian_filter(gf, 1.0))
    sh = np.clip(0.55+(-gx-gy)*0.18, 0, 1)
    t = np.clip((gf-40)/200, 0, 1)
    base = np.dstack([sh*0.75+t*0.25]*3)
    base[water] = base[water]*0.4+np.array([0.15, 0.3, 0.6])*0.6
    Mb = nd.binary_dilation(M, iterations=3)
    base[Mb] = [1.0, 0.1, 0.1]
    img = (base*255).astype(np.uint8)
    for qi, (z0, x0) in enumerate([(0, 0), (0, 3072), (3072, 0), (3072, 3072)]):
        Image.fromarray(img[z0:z0+3072, x0:x0+3072]).resize((1536, 1536), Image.LANCZOS).save(PV/f'06-10_조사_이음매_{tag}_q{qi}.png')
except Exception as ex:
    print('그림 실패', ex)
