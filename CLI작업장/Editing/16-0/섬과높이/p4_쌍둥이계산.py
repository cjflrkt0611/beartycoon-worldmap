# (가) 포니·버려진 섬 쌍둥이 배치 계산(읽기만, 계산만).
# 안T1 남북으로 모으기(둘 다 가운데로, 방향 그대로) / 안T2 남북 모으기 + 버려진 섬 방향 바꿈(해협 쪽 해안이 나란하게) / 안T3 동서로 나란히(버려진 섬을 포니 동쪽, 지금 멜레멜레 자리로)
import sys, json, numpy as np
from pathlib import Path
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import importlib; P = importlib.import_module('p0_공통')
D = P.data(); X0, Z0 = D['X0'], D['Z0']; G = D['ground'].astype(np.int16)
IS = P.isl_masks()
W = 48            # 목표 해협 폭(땅↔땅 최소 거리)
BX0, BZ0, BX1, BZ1 = 2400, 3800, 4400, 5800
def land_of(name, k, tx, tz):
    isl = IS[name]; m = isl['mask']; zz, xx = np.nonzero(m)
    gl = G[zz+isl['z0']-Z0, xx+isl['x0']-X0] >= 63
    X, Z = P.fwd(k, tx, tz, xx+isl['x0'], zz+isl['z0'])
    body = np.zeros((BZ1-BZ0, BX1-BX0), bool); land = body.copy()
    ok = (X >= BX0) & (X < BX1) & (Z >= BZ0) & (Z < BZ1)
    body[Z[ok]-BZ0, X[ok]-BX0] = True; land[Z[ok & gl]-BZ0, X[ok & gl]-BX0] = True
    return body, land
def place(name, k, dx, dz):
    isl = IS[name]; cx, cz = P.center(isl); tx, tz = P.solve_t(k, cx, cz, dx, dz); return tx, tz
base = {}
for nm in ('부유기지', '아칼라', '멜레멜레'):
    base[nm] = land_of(nm, 0, 0, 0)[0]
def measure(kb, dxb, dzb, kp, dxp, dzp):
    txb, tzb = place('버려진', kb, dxb, dzb); txp, tzp = place('포니', kp, dxp, dzp)
    bb, lb = land_of('버려진', kb, txb, tzb); bp, lp = land_of('포니', kp, txp, tzp)
    dP = nd.distance_transform_edt(~lp)
    gap = float(dP[lb].min())
    # 해협 길이: 버려진 땅 가장자리 중 포니 땅까지 W+24 안인 칸 수(가장자리 칸 = 해안선 길이 근사)
    edge = lb & ~nd.binary_erosion(lb)
    strait = int((edge & (dP <= W+24)).sum())
    hit = {nm: int((m & (bb | bp)).sum()) for nm, m in base.items()}
    return dict(버려진=dict(k=kb, dx=dxb, dz=dzb, tx=txb, tz=tzb), 포니=dict(k=kp, dx=dxp, dz=dzp, tx=txp, tz=tzp), 땅사이최소=round(gap, 1), 해협해안길이=strait, 겹침=hit)
def approach(kb, dxb, kp=0, dxp=0, split=0.5, vertical=True):
    """두 섬을 마주 보게 다가가게 해서 땅 사이 최소 거리가 W 가 되는 자리"""
    lo, hi = 0, 400; best = None
    for _ in range(12):
        mid = (lo+hi)/2
        a = int(round(mid*split/4))*4; b = int(round(mid*(1-split)/4))*4
        r = measure(kb, dxb, a if vertical else 0, kp, dxp, -b if vertical else 0) if vertical else None
        if r['땅사이최소'] >= W: lo = mid; best = r
        else: hi = mid
    return best
out = {}
# 지금
out['지금'] = measure(0, 0, 0, 0, 0, 0)
print('지금', out['지금'])
# T1: 방향 그대로, x 맞춤을 바꿔 가며
c1 = []
for dxb in range(-96, 97, 16):
    r = approach(0, dxb); c1.append(r)
c1.sort(key=lambda r: (sum(r['겹침'].values()) > 0, -r['해협해안길이']))
out['T1'] = c1[:3]; print('T1', c1[0])
# T2: 버려진 섬 방향 바꿈
c2 = []
for kb in (1, 2, 3):
    for dxb in range(-96, 97, 16):
        r = approach(kb, dxb); c2.append(r)
c2.sort(key=lambda r: (sum(r['겹침'].values()) > 0, -r['해협해안길이']))
out['T2'] = c2[:3]; print('T2', c2[0])
# T3: 동서 — 포니는 그대로, 버려진 섬을 포니 동쪽으로(z 를 포니에 맞추고 x 로 다가감)
c3 = []
cxb, czb = P.center(IS['버려진']); cxp, czp = P.center(IS['포니'])
for kb in range(4):
    for dzoff in range(-96, 97, 16):
        lo, hi = 300, 1100; best = None
        for _ in range(12):
            mid = (lo+hi)/2; dx = int(round(mid/4))*4
            r = measure(kb, dx, int(round((czp-czb+dzoff)/4))*4, 0, 0, 0)
            if r['땅사이최소'] >= W: hi = mid; best = r
            else: lo = mid
        if best: c3.append(best)
c3.sort(key=lambda r: (r['겹침'].get('부유기지', 0) > 0, -r['해협해안길이']))
out['T3'] = c3[:3]; print('T3', c3[0])
json.dump(out, open(HERE/'쌍둥이배치_계산.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
