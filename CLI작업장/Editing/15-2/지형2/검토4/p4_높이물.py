"""검토4 p4: 높이(설계 NEW 일치·최고)·닫힌 웅덩이·물 빠짐(빠지는 곳 이름표)·못(물높이·테·바닥 재질). p2 지도 + 설계.npz. 읽기만.
python -I -X utf8 p4_높이물.py 빈1|빈2"""
import os, sys, json, collections, heapq
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
R = sys.argv[1]
UP = rd.HERE.parent
s = np.load(UP/f'{R}_2판'/'설계.npz'); G = s['G'].astype(int); NEW = s['NEW'].astype(int); WLV = s['WLV'].astype(int); ROCKM = s['ROCKM']; BED = s['BED']; PROT = s['PROT']
BX0, BZ0 = [int(v) for v in s['origin']]; SZ, SX = G.shape
m = np.load(rd.HERE/f'p2_{R}_지도.npz'); MX0, MZ0 = [int(v) for v in m['origin']]; names = m['names']
o_ = (slice(BZ0-MZ0, BZ0-MZ0+SZ), slice(BX0-MX0, BX0-MX0+SX))
GYb, GYa = m['GYb'][o_], m['GYa'][o_]; WTb, WTa = m['WTb'][o_], m['WTa'][o_]; TOPa, TOPb = m['TOPa'][o_], m['TOPb'][o_]; CHGw = m['CHG'][o_] > 0
ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]
out = {}
out['판독G=전세계지면'] = dict(같음=int((GYb == G).sum()), 다름=int((GYb != G).sum()))
CHGd = (NEW != G) | (WLV > -999)
out['바뀐열'] = dict(설계=int(CHGd.sum()), 세계=int(CHGw.sum()), 설계만=int((CHGd & ~CHGw).sum()), 세계만=int((CHGw & ~CHGd).sum()))
if (CHGw & ~CHGd).any():
    zz, xx = np.nonzero(CHGw & ~CHGd); out['세계만_예'] = [[int(xx[i]+BX0), int(zz[i]+BZ0)] for i in range(0, len(zz), max(1, len(zz)//15))][:15]
eq = GYa == NEW
out['후지면=NEW(설계바뀐열)'] = dict(같음=int((eq & CHGd).sum()), 다름=int((~eq & CHGd).sum()), 비율=round(float((eq & CHGd).sum()/CHGd.sum()), 5))
if (~eq & CHGd).any():
    zz, xx = np.nonzero(~eq & CHGd); dd = (GYa-NEW)[~eq & CHGd]
    out['다름_분포'] = {str(k): int(v) for k, v in zip(*np.unique(np.clip(dd, -6, 6), return_counts=True))}
    out['다름_예'] = [[int(xx[i]+BX0), int(zz[i]+BZ0), int(GYa[zz[i], xx[i]]), int(NEW[zz[i], xx[i]]), str(names[TOPa[zz[i], xx[i]]])] for i in range(min(12, len(zz)))]
out['안바뀐열_후지면=전'] = int(((GYa != GYb) & ~CHGd).sum())
out['최고'] = dict(바뀐열_후=int(GYa[CHGd].max()), 바뀐열_전=int(GYb[CHGd].max()), 상자_후=int(GYa.max()), 상자_전=int(GYb.max()), 올림최대=int((GYa-GYb)[CHGd].max()), 깎음최대=int((GYb-GYa)[CHGd].max()))
# 씨앗: 상자 가장자리(1), 기존 물(2), 큰 구멍(3), 새 못(4)
WAT = (WTb > -999) & (WTb >= GYb)
HOLE = np.zeros(G.shape, bool)
if R == '빈1':
    near_ = np.hypot(XX-3230, ZZ-2324) < 70
    hl_, nh_ = nd.label(near_ & (G < nd.median_filter(G, 61)-20)); HOLE = hl_ == hl_[2324-BZ0, 3230-BX0]
out['구멍칸'] = int(HOLE.sum())
PW = WLV > -999


def pflood(H, seeds_lab):
    """우선순위 채우기: 채운 높이와 빠지는 곳 이름표."""
    Hf = H.astype(float); F = np.full(H.shape, np.inf); Lb = np.zeros(H.shape, np.int8); vis = np.zeros(H.shape, bool)
    hp = []
    zs, xs = np.nonzero(seeds_lab > 0)
    for z, x in zip(zs, xs):
        F[z, x] = Hf[z, x]; Lb[z, x] = seeds_lab[z, x]; vis[z, x] = True; hp.append((Hf[z, x], int(z), int(x)))
    heapq.heapify(hp)
    nz, nx = H.shape
    while hp:
        h, z, x = heapq.heappop(hp)
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = z+dz, x+dx
            if 0 <= a < nz and 0 <= b < nx and not vis[a, b]:
                vis[a, b] = True; f = max(Hf[a, b], h); F[a, b] = f; Lb[a, b] = Lb[z, x]; heapq.heappush(hp, (f, a, b))
    return F, Lb


def seeds(with_ponds):
    S_ = np.zeros(G.shape, np.int8); S_[0, :] = S_[-1, :] = S_[:, 0] = S_[:, -1] = 1
    S_[WAT] = 2; S_[HOLE] = 3
    if with_ponds: S_[PW] = 4
    return S_


Hb = GYb.astype(float); Ha = np.where(PW, WLV, GYa).astype(float)
Fb, Lbb = pflood(Hb, seeds(False)); Fa, Lba = pflood(Ha, seeds(True))
pb, pa = Fb-Hb, Fa-Ha
CH5 = nd.binary_dilation(CHGd, np.ones((5, 5), bool))
ex = ~PW & ~HOLE & ~WAT
out['닫힌웅덩이'] = dict(
    새로_2칸이상=int(((pa >= 2) & (pb < 2) & CH5 & ex).sum()),
    새로_1칸이상=int(((pa >= 1) & (pb < 1) & CH5 & ex).sum()),
    깊어짐_1에서2이상=int(((pa >= 2) & (pb >= 1) & (pb < 2) & CH5 & ex).sum()),
    전_2칸이상_바뀐곳둘레=int(((pb >= 2) & CH5 & ex).sum()), 후_2칸이상_바뀐곳둘레=int(((pa >= 2) & CH5 & ex).sum()),
    후_최대깊이=float(pa[CH5 & ex].max()))
nw2 = (pa >= 2) & (pb < 2) & CH5 & ex
if nw2.any():
    lab, k = nd.label(nw2); sz_ = nd.sum(nw2, lab, range(1, k+1)); idx = np.argsort(-sz_)[:10]
    out['새로_2칸이상_무리'] = [[int(XX[lab == i+1].mean()), int(ZZ[lab == i+1].mean()), int(sz_[i]), float(pa[lab == i+1].max())] for i in idx]
nw1 = (pa >= 1) & (pb < 1) & CH5 & ex
if nw1.any():
    lab, k = nd.label(nw1); sz_ = nd.sum(nw1, lab, range(1, k+1)); idx = np.argsort(-sz_)[:8]
    out['새로_1칸이상_무리_큰것'] = [[int(XX[lab == i+1].mean()), int(ZZ[lab == i+1].mean()), int(sz_[i])] for i in idx]
    out['새로_1칸이상_무리수'] = int(k)
# 같은 높이 평판(바뀐 열, 4방 이웃 같은 높이로 이어진 500칸↑)
flat = []
for h in np.unique(GYa[CHGd & ~PW]):
    mm = (GYa == h) & CHGd & ~PW
    lab, k = nd.label(mm)
    if k:
        sz_ = nd.sum(mm, lab, range(1, k+1))
        for i in np.nonzero(sz_ >= 500)[0]: flat.append([int(h), int(sz_[i]), int(XX[lab == i+1].mean()), int(ZZ[lab == i+1].mean()), int((GYb[lab == i+1] == h).mean()*100)])
out['평판500칸이상'] = sorted(flat, key=lambda q: -q[1])[:10]
# 빠지는 곳: 바뀐 땅·골 바닥
nm_ = {1: '상자가장자리', 2: '기존물', 3: '큰구멍', 4: '새못'}
out['빠지는곳_바뀐열_전'] = {nm_[k]: int(v) for k, v in zip(*np.unique(Lbb[CHGd & ~PW], return_counts=True)) if k}
out['빠지는곳_바뀐열_후'] = {nm_[k]: int(v) for k, v in zip(*np.unique(Lba[CHGd & ~PW], return_counts=True)) if k}
if BED.any():
    out['골바닥칸'] = int(BED.sum())
    out['골바닥_빠지는곳'] = {nm_[k]: int(v) for k, v in zip(*np.unique(Lba[BED], return_counts=True)) if k}
    out['골바닥_웅덩이깊이'] = {str(k): int(v) for k, v in zip(*np.unique(np.clip(np.ceil(pa[BED]), 0, 4), return_counts=True))}
# 골 자국(깎음 ≥2) 따라: 골 바닥이 하류로 내려가는지 = 깎은 골 칸 중 닫힌 깊이
GUL = (GYb-GYa >= 2) & ~PW & ~ROCKM
out['깎은2칸이상_칸'] = int(GUL.sum()); out['깎은2칸이상_웅덩이깊이'] = {str(k): int(v) for k, v in zip(*np.unique(np.clip(np.ceil(pa[GUL]), 0, 4), return_counts=True))}
# 못
if PW.any():
    lab, k = nd.label(PW); ponds = []
    for i in range(1, k+1):
        P = lab == i; lv = int(WLV[P].max())
        wt = WTa[P]; fl = GYa[P]
        rim = nd.binary_dilation(P, np.ones((3, 3), bool)) & ~P
        rim4 = nd.binary_dilation(P, np.ones((9, 9), bool)) & ~P
        rim_h = GYa[rim]
        floorm = collections.Counter(names[TOPa[P]].tolist()); rimm = collections.Counter(names[TOPa[rim4]].tolist())
        both = P | rim4; mat = np.where(both, TOPa, -1)
        # 3×3 창 서로 다른 재질 수(못+테 안)
        mats = [q for q in np.unique(mat[both])]
        cnt = np.zeros(G.shape, int)
        for q in mats: cnt += nd.maximum_filter((mat == q).astype(np.uint8), 3).astype(int)
        win = both & nd.binary_erosion(both, np.ones((3, 3), bool))
        tf, tr = sum(floorm.values()), sum(rimm.values())
        ponds.append(dict(x=int(XX[P].mean()), z=int(ZZ[P].mean()), 칸=int(P.sum()), 설계물높이=lv, 세계물맨위=dict(collections.Counter(wt.tolist()).most_common(3)),
                          물없는칸=int((wt == -999).sum()), 바닥최저=int(fl.min()), 깊이최대=int(lv-fl.min()),
                          테높이_최저=int(rim_h.min()), 테가물높이이하칸=int((rim_h <= lv-1).sum()), 테가물높이와같은칸=int((rim_h == lv).sum()),
                          바닥재질={k_: round(v/tf, 3) for k_, v in floorm.most_common(5)}, 테4칸재질={k_: round(v/tr, 3) for k_, v in rimm.most_common(6)},
                          바닥테합_주재질비율=round(max((floorm+rimm).values())/(tf+tr), 3), 주재질=(floorm+rimm).most_common(1)[0][0],
                          창3x3_두재질이상비율=round(float((cnt[win] >= 2).mean()), 3), 창3x3_세재질이상비율=round(float((cnt[win] >= 3).mean()), 3)))
    out['못'] = ponds
out['기존물_물맨위바뀐열(못밖)'] = int(((WTa != WTb) & ~PW).sum())
json.dump(out, open(rd.HERE/f'p4_{R}_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(rd.HERE/f'p4_{R}_흐름.npz', pa=pa, pb=pb, Lba=Lba, Lbb=Lbb, HOLE=HOLE)
print(json.dumps(out, ensure_ascii=False)[:6000])
