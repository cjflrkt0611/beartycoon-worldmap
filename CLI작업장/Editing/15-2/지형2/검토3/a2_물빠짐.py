"""독립 검토 a2: 물 빠짐(우선순위 채우기 + 빠지는 곳 이름표), 새 닫힌 웅덩이, 골 따라 단면, 골 끝-구멍 테두리. 읽기만."""
import os, sys, json, heapq, numpy as np
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
out = {}

def pflood(H, seedmask, seedlab):
    """우선순위 채우기: 물이 빠지는 높이(F)와 빠지는 곳 이름표(LB)."""
    SZ, SX = H.shape; F = np.full(H.shape, np.inf); LB = np.zeros(H.shape, np.int8); done = np.zeros(H.shape, bool)
    hp = []
    zs, xs = np.nonzero(seedmask)
    for z, x in zip(zs.tolist(), xs.tolist()):
        F[z, x] = H[z, x]; LB[z, x] = seedlab[z, x]; done[z, x] = True; heapq.heappush(hp, (H[z, x], z, x))
    Hl = H.tolist(); Fl = F;
    while hp:
        h, z, x = heapq.heappop(hp)
        lb = LB[z, x]
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            zz, xx = z+dz, x+dx
            if 0 <= zz < SZ and 0 <= xx < SX and not done[zz, xx]:
                done[zz, xx] = True; v = max(Hl[zz][xx], h); F[zz, xx] = v; LB[zz, xx] = lb; heapq.heappush(hp, (v, zz, xx))
    return F, LB

for r in ('빈1', '빈2'):
    d = np.load(os.path.join(UP, r, '판독.npz')); s = np.load(os.path.join(UP, r, '설계.npz'))
    G = s['G'].astype(float); NEW = s['NEW'].astype(float); WLV = s['WLV']; BED = s['BED']; RK = s['ROCKM']
    BX0, BZ0 = [int(v) for v in s['origin']]; SZ, SX = G.shape
    WAT = d['WAT']; WTOP = d['WTOP']
    ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]
    PW = WLV > -999
    HOLE = np.zeros(G.shape, bool)
    if r == '빈1':
        near = np.hypot(XX-3230, ZZ-2324) < 70
        med = nd.median_filter(G.astype(int), 61); lab, n = nd.label(near & (G < med-20)); HOLE = lab == lab[2324-BZ0, 3230-BX0]
    edge = np.zeros(G.shape, bool); edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = True
    # 이름표: 1 구멍, 2 기존 물, 3 상자 가장자리, 4 새 못
    def run(H, pond):
        seed = HOLE | WAT | edge | pond
        lab = np.where(HOLE, 1, np.where(WAT, 2, np.where(pond, 4, 3))).astype(np.int8)
        Hh = np.where(WAT, np.where(WTOP > -999, WTOP, H), H).astype(float)
        if pond is not None: Hh = np.where(pond, WLV, Hh)
        return pflood(Hh, seed, lab), Hh
    (F0, L0), H0 = run(G, np.zeros(G.shape, bool))
    (F1, L1), H1 = run(NEW, PW)
    P0 = F0-H0; P1 = F1-H1
    CHG = (NEW != G) | PW; CHd = nd.binary_dilation(CHG, np.ones((5, 5), bool))
    newpit = (P1 >= 1) & (P0 < 1) & CHd & ~PW & ~HOLE
    newpit2 = (P1 >= 2) & (P0 < 2) & CHd & ~PW & ~HOLE
    lb, n = nd.label(newpit); sizes = nd.sum(newpit, lb, range(1, n+1)) if n else []
    lb2, n2 = nd.label(newpit2); sizes2 = nd.sum(newpit2, lb2, range(1, n2+1)) if n2 else []
    o = dict(새웅덩이_1칸이상_칸=int(newpit.sum()), 무리=int(n), 무리2칸이상=int((np.array(sizes) >= 2).sum()) if n else 0,
             새웅덩이_2칸이상깊이_칸=int(newpit2.sum()), 무리_깊이2=int(n2), 최대깊이=float(P1[newpit].max()) if newpit.any() else 0)
    # 큰 무리 자리
    big = []
    if n:
        for i in np.argsort(sizes)[::-1][:12]:
            m = lb == i+1; zz_, xx_ = np.nonzero(m)
            big.append(dict(x=int(BX0+xx_.mean()), z=int(BZ0+zz_.mean()), 칸=int(sizes[i]), 깊이=round(float(P1[m].max()), 1), 바닥=int(H1[m].min()), 골바닥=int((m & BED).sum())))
    o['새웅덩이_큰무리'] = big
    # 원래 웅덩이였던 곳 중 더 깊어진 곳
    o['원래웅덩이_더깊어짐_칸'] = int(((P0 >= 1) & (P1 > P0+0.5) & CHd & ~PW).sum())
    # 평평하게 메운 판(설계자 newfill): 바뀐 곳 중 8칸 이상 같은 높이로 이어진 평판 — 원래보다 늘었나
    def flat_patches(H, M):
        mx = nd.maximum_filter(H, 3); mn = nd.minimum_filter(H, 3); fl = (mx == mn) & M
        lbf, nf = nd.label(fl); sz = nd.sum(fl, lbf, range(1, nf+1)) if nf else np.array([])
        return int((sz >= 200).sum()), int(sz.max()) if nf else 0, int(fl.sum())
    o['평판_전(바뀐곳, 3x3 같은높이)'] = flat_patches(G, CHG); o['평판_후'] = flat_patches(NEW, CHG)
    # 골 바닥 칸이 어디로 빠지나
    if r == '빈1':
        bl, nb = nd.label(BED, np.ones((3, 3), bool)); o['골바닥칸'] = int(BED.sum()); o['골바닥_조각수'] = int(nb)
        o['골바닥_빠지는곳'] = {str(k): int(v) for k, v in zip(*np.unique(L1[BED], return_counts=True))}
        o['골바닥_웅덩이속(1칸↑)'] = int((BED & (P1 >= 1)).sum())
        o['골바닥_웅덩이속(2칸↑)'] = int((BED & (P1 >= 2)).sum())
        # 테두리 높이: 각도별(구멍 바로 밖 1–4칸)
        rr = np.hypot(XX-3230, ZZ-2324); th = np.degrees(np.arctan2(ZZ-2324, XX-3230))
        ring = nd.binary_dilation(HOLE, iterations=4) & ~HOLE
        tab = {}
        for a in range(-180, 180, 15):
            m = ring & (th >= a) & (th < a+15)
            if m.any(): tab[a] = [int(G[m].min()), int(np.median(G[m])), int(G[m].max()), round(float(rr[m].mean()), 1)]
        o['테두리_각도별(최소,중앙,최대,반지름)'] = tab
        # 구멍으로 빠지는 땅 넓이: 전/후
        o['구멍으로빠지는칸_전'] = int((L0 == 1).sum()); o['구멍으로빠지는칸_후'] = int((L1 == 1).sum())
        np.savez_compressed(os.path.join(HERE, 'a2_빈1_흐름.npz'), F0=F0, F1=F1, L0=L0, L1=L1, H0=H0, H1=H1, HOLE=HOLE)
    else:
        np.savez_compressed(os.path.join(HERE, 'a2_빈2_흐름.npz'), F0=F0, F1=F1, L0=L0, L1=L1, H0=H0, H1=H1)
    # 못: 물높이 < 둘레 4방 이웃 모두, 못끼리 붙지 않음, 못 아래 블록
    if PW.any():
        pl, npd = nd.label(PW); o['못_수'] = int(npd)
        res = []
        for i in range(1, npd+1):
            m = pl == i; lv = np.unique(WLV[m]); rim = nd.binary_dilation(m) & ~m   # 4방 이웃
            res.append(dict(칸=int(m.sum()), 물높이=lv.tolist(), 테최저=int(NEW[rim].min()), 테가물보다높음=bool((NEW[rim] > lv.max()).all()),
                            테_물높이와같은칸=int((NEW[rim] == lv.max()).sum()), 테_물보다낮은칸=int((NEW[rim] < lv.max()).sum()),
                            바닥최저=int(NEW[m].min()), 깊이최대=int(lv.max()-NEW[m].min()), 물깊이0칸=int((NEW[m] >= lv.max()).sum()),
                            기존물까지=round(float(nd.distance_transform_edt(~WAT)[m].min()), 1), 중심=[int(BX0+np.nonzero(m)[1].mean()), int(BZ0+np.nonzero(m)[0].mean())],
                            테_물높이1칸위비율=round(float((NEW[rim] == lv.max()+1).mean()), 2)))
        o['못'] = res
        if npd > 1:
            dd = nd.distance_transform_edt(pl != 1); o['못사이거리'] = round(float(dd[pl == 2].min()), 1)
    out[r] = o
    print(r, json.dumps(o, ensure_ascii=False))
json.dump(out, open(os.path.join(HERE, 'a2_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
