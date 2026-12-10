"""독립 검토 1: 설계.npz·판독.npz만으로 지킬 곳·물·높이차·곧은 턱·모양을 직접 잰다(세계 읽기·쓰기 0)."""
import json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); E = WS/'Editing/15-2/지형2/엘프'; OUT = WS/'Editing/15-2/지형2/검토'
d = np.load(E/'판독.npz'); s = np.load(E/'설계.npz'); BX0, BZ0 = s['origin']
G, NEW, PROT = s['G'].astype(int), s['NEW'].astype(int), s['PROT']
WAT, WTOP, ART, TREE, TOPN, names = d['WAT'], d['WTOP'], d['ART'], d['TREE'], d['TOPN'], d['names']
SZ, SX = G.shape; ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]
CX, CZ = 960, 2880; R = np.hypot(XX-CX, ZZ-CZ); TH = np.degrees(np.arctan2(ZZ-CZ, XX-CX)) % 360
D = NEW-G; CHG = D != 0
res = {}
edt = lambda m: nd.distance_transform_edt(~m)
def mind(m):
    return round(float(edt(m)[CHG].min()), 1) if m.any() else None
# 1. 지킬 곳 (사용자 정의 그대로, 설계자 여유 없이)
FALLS_U = (XX >= 1271) & (XX <= 1350) & (ZZ >= 2791) & (ZZ <= 2854)
ROAD = np.load(WS/'Editing/15-2/길지도.npz')['SRC'][BZ0:BZ0+SZ, BX0:BX0+SX] > 0
tn = names[TOPN]
PATHB = np.isin(tn, ['dirt_path'])
boxes = json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8'))
BOXR = np.zeros(G.shape, bool); near_boxes = []
for b in boxes:
    x1, z1, x2, z2 = b['box'][:4]; xa, xb, za, zb = min(x1, x2), max(x1, x2), min(z1, z2), max(z1, z2)
    if xb < BX0 or xa >= BX0+SX or zb < BZ0 or za >= BZ0+SZ: continue
    m = (XX >= xa) & (XX <= xb) & (ZZ >= za) & (ZZ <= zb); BOXR |= m
    dd = edt(m)
    ring = (dd > 0) & (dd <= 30)
    near_boxes.append(dict(이름=b.get('label'), n=b.get('n'), 상자=[xa, za, xb, zb], 바뀐칸_최소거리=round(float(dd[CHG].min()), 1) if CHG.any() else None,
                           둘레10칸_바뀐양최대=int(np.abs(D[(dd > 0) & (dd <= 10)]).max()) if ((dd > 0) & (dd <= 10)).any() else 0,
                           둘레30칸_바뀐양최대=int(np.abs(D[ring]).max()) if ring.any() else 0))
res['1_지킬곳'] = dict(
    물_바뀐열=int((CHG & WAT).sum()), 물까지_최소거리=mind(WAT),
    길지도_바뀐열=int((CHG & ROAD).sum()), 길지도까지_최소거리=mind(ROAD),
    흙길블록_바뀐열=int((CHG & PATHB).sum()), 흙길블록까지_최소거리=mind(PATHB),
    인공_바뀐열=int((CHG & ART).sum()), 인공까지_최소거리=mind(ART),
    건물상자_바뀐열=int((CHG & BOXR).sum()), 건물상자까지_최소거리=mind(BOXR),
    폭포상자_사용자정의_바뀐열=int((CHG & FALLS_U).sum()), 폭포상자까지_최소거리=mind(FALLS_U),
    야영지중심에서_바뀐칸_최소거리=round(float(np.hypot(XX-707, ZZ-3005)[CHG].min()), 1),
    고목원중심에서_바뀐칸_최소거리=round(float(np.hypot(XX-1040, ZZ-2880)[CHG].min()), 1),
    PROT인데_바뀐열=int((CHG & PROT).sum()),
    상자근처=[b for b in near_boxes if b['바뀐칸_최소거리'] is not None and b['바뀐칸_최소거리'] < 60])
# 바뀐 칸 맨 위 블록 종류(길처럼 보이는 것 섞였나)
res['1_바뀐칸_원래윗블록'] = dict(collections.Counter(tn[CHG].tolist()).most_common(14))
# 2. 물
leak4 = leak8 = 0
for dz_ in (-1, 0, 1):
    for dx_ in (-1, 0, 1):
        if dz_ == dx_ == 0: continue
        wl = np.roll(np.roll(np.where(WAT, WTOP, -999), dz_, 0), dx_, 1)
        k = int((~WAT & (wl > -999) & (NEW < wl) & (G >= wl)).sum())
        leak8 += k; leak4 += k if (dz_ == 0 or dx_ == 0) else 0
POOL = WAT & (WTOP >= 128) & (XX > 1150) & (XX < 1450) & (ZZ > 2700) & (ZZ < 2950)
pz, px = np.nonzero(POOL)
dp = edt(POOL); cut = D < 0
TH318 = np.abs((TH-318+180) % 360-180) < 30
res['2_물'] = dict(물샘_4방향=leak4, 물샘_8방향=leak8,
                  윗못_칸=int(POOL.sum()), 윗못_범위=[int(XX[pz, px].min()), int(ZZ[pz, px].min()), int(XX[pz, px].max()), int(ZZ[pz, px].max())],
                  윗못_물높이=sorted(set(WTOP[POOL].tolist())),
                  윗못에서_가장가까운_바뀐칸=round(float(dp[CHG].min()), 1), 윗못에서_가장가까운_깎인칸=round(float(dp[cut].min()), 1),
                  윗못에서_가장가까운_318깎인칸=round(float(dp[cut & TH318].min()), 1) if (cut & TH318).any() else None,
                  윗못30칸안_128밑으로깎인칸=int((cut & (dp < 30) & (NEW < 128) & (G >= 128)).sum()),
                  윗못60칸안_128밑으로깎인칸=int((cut & (dp < 60) & (NEW < 128) & (G >= 128)).sum()))
# 윗못 둑(못 밖 1~6칸) 높이: 그대로인가
ring6 = (dp > 0) & (dp <= 6)
res['2_물']['윗못둑6칸_바뀐칸'] = int((ring6 & CHG).sum()); res['2_물']['윗못둑_최저높이'] = int(G[ring6 & ~WAT].min())
# 윗못과 318 안부 깎인 칸 사이 땅: 그 사이 가장 낮은 마루(물이 넘을 수 있는 높이) = 못에서 318 깎인 칸까지 최소 최대높이 길
# (간단히: 못 둘레 거리 d마다 NEW 최소)
prof = []
for r_ in range(1, 31, 2):
    m = (dp > r_-1) & (dp <= r_) & TH318
    if m.any(): prof.append([r_, int(NEW[m].min()), int(G[m].min())])
res['2_물']['윗못에서_318쪽_거리별_최저지면_후전'] = prof
# 4. 최고 높이·높이차
res['4_높이'] = dict(옛최고=int(G.max()), 새최고=int(NEW.max()), 바뀐칸_옛최고=int(G[CHG].max()), 바뀐칸_새최고=int(NEW[CHG].max()),
                   올림최대=int(D.max()), 깎음최대=int(-D.min()), 바뀐열=int(CHG.sum()), 올림열=int((D > 0).sum()), 깎음열=int((D < 0).sum()))
zone = nd.binary_dilation(CHG, np.ones((3, 3), bool))
def nbr(H, m):
    a = np.abs(np.diff(H, axis=0))[(m[1:] | m[:-1])]; b = np.abs(np.diff(H, axis=1))[(m[:, 1:] | m[:, :-1])]
    v = np.r_[a, b]; c = collections.Counter(np.clip(v, 0, 10).tolist())
    return dict(분포={k: c[k] for k in range(11)}, 이상4=int((v >= 4).sum()), 이상6=int((v >= 6).sum()), 이상10=int((v >= 10).sum()), 최대=int(v.max()))
res['4_이웃높이차_바뀐곳'] = dict(전=nbr(G, zone), 후=nbr(NEW, zone))
# 사람이 걷는 기울기(5칸 창 평균 경사) 분포
def slope5(H):
    Hs = nd.uniform_filter(H.astype(float), 5); gz, gx = np.gradient(Hs); return np.hypot(gz, gx)
s0, s1 = slope5(G), slope5(NEW)
res['4_경사5칸평균_바뀐곳'] = {k: [int((s0[CHG] >= t).sum()), int((s1[CHG] >= t).sum())] for k, t in (('≥0.5', .5), ('≥1', 1.), ('≥2', 2.), ('≥3', 3.))}
# 3. 모양: (a) 바뀐 양 0선이 각도 직선인가: 봉우리/안부 사이 0선 칸의 각도 퍼짐
Ds = nd.gaussian_filter(D.astype(float), 1)
zc = np.zeros(G.shape, bool); zc[:, 1:] |= np.sign(Ds[:, 1:]) != np.sign(Ds[:, :-1]); zc[1:] |= np.sign(Ds[1:]) != np.sign(Ds[:-1])
zc &= (np.abs(Ds) < 2) & (R < 450) & nd.binary_erosion(np.abs(Ds) > 0, np.ones((3, 3), bool), border_value=0) | False
zc &= (R > 230)
ang = []
for a0, a1 in ((75, 100), (120, 200), (240, 255), (268, 285), (295, 312), (330, 360), (0, 15), (30, 50)):
    m = zc & (TH >= a0) & (TH < a1) & (np.abs(Ds) < 2)
    if m.sum() > 30:
        t_ = TH[m]; r_ = R[m]
        ang.append(dict(각도범위=[a0, a1], 칸=int(m.sum()), 각도표준편차=round(float(t_.std()), 2), 반지름범위=[int(r_.min()), int(r_.max())]))
res['3a_바뀐양0선_각도퍼짐'] = ang
# (b) 고목 원 r210 둘레: 바뀐 양이 원과 같은 거리에서 같이 시작되나(동심 턱) — R_anc 구간별 평균 |D|
RA = np.hypot(XX-1040, ZZ-2880)
res['3b_고목원거리별_평균바뀐양'] = [[r_, round(float(np.abs(D[(RA >= r_) & (RA < r_+5)]).mean()), 2), round(float(np.abs(D[(RA >= r_) & (RA < r_+5) & CHG]).mean()), 2) if ((RA >= r_) & (RA < r_+5) & CHG).any() else 0]
                              for r_ in range(205, 300, 5)]
# 고목 원 둘레 r210–260에서 새 지면의 원주 방향 이웃 높이차(동심 턱)는 반지름 방향보다 작아야 자연. 동심 턱 = 반지름 방향 높이차 3↑ 칸이 같은 반지름(±2)으로 64칸↑ 이어짐
def conc(H, rmin=210, rmax=270):
    gz, gx = np.gradient(H.astype(float)); ur = np.stack([(ZZ-2880)/np.maximum(RA, 1), (XX-1040)/np.maximum(RA, 1)])
    rad = np.abs(gz*ur[0]+gx*ur[1]); m = (RA >= rmin) & (RA < rmax) & (rad >= 3)
    out = 0; seg = []
    for rr in range(rmin, rmax, 2):
        mm = m & (RA >= rr) & (RA < rr+2); th = np.sort(np.round(np.degrees(np.arctan2(ZZ[mm]-2880, XX[mm]-1040)) % 360).astype(int))
        if len(th) == 0: continue
        u = np.unique(th); runs = np.split(u, np.nonzero(np.diff(u) > 1)[0]+1)
        L_ = max(len(r) for r in runs)*np.radians(1)*rr
        if L_ >= 64: out += 1; seg.append([rr, int(L_)])
    return seg
res['3b_고목원_동심턱_반지름(2칸띠)별_이어진길이64이상'] = dict(전=conc(G), 후=conc(NEW))
# (c) 곧은 턱: 이웃보다 2칸↑ 높은 턱 칸이 가로·세로·대각으로 16칸↑ 곧게 이어진 칸 수(바뀐 곳 + 8칸)
def straight(H, m):
    step = np.zeros(H.shape, bool)
    for ax in (0, 1):
        dd = np.abs(np.diff(H, axis=ax)) >= 2
        if ax == 0: step[1:] |= dd; step[:-1] |= dd
        else: step[:, 1:] |= dd; step[:, :-1] |= dd
    step &= m; tot = np.zeros(H.shape, bool)
    for k in (np.ones((1, 16)), np.ones((16, 1)), np.eye(16), np.fliplr(np.eye(16))):
        c = nd.convolve(step.astype(int), k.astype(int), mode='constant') >= 16
        tot |= nd.binary_dilation(c, k.astype(bool)) & step
    return int(tot.sum()), tot
zone8 = nd.binary_dilation(CHG, np.ones((17, 17), bool))
n0, t0 = straight(G, zone8); n1, t1 = straight(NEW, zone8)
res['3c_곧은턱16칸_바뀐곳8칸여유'] = dict(전=n0, 후=n1, 새로생긴곳=int((t1 & ~t0).sum()))
# 새로 생긴 곧은 턱 덩어리 자리
lab, k = nd.label(t1 & ~t0, np.ones((3, 3), bool))
if k:
    sz = nd.sum(np.ones(G.shape), lab, range(1, k+1)); top = np.argsort(sz)[::-1][:8]
    cm = nd.center_of_mass(np.ones(G.shape), lab, [int(i)+1 for i in top])
    res['3c_새곧은턱_큰덩어리'] = [dict(칸=int(sz[i]), x=int(BX0+c[1]), z=int(BZ0+c[0])) for i, c in zip(top, cm)]
# (d) 지킬 곳 둘레 비탈: 지킬 곳에서 거리 d(1..30)별 |바뀐 양| 최대와 새 지면 이웃높이차 4↑ 칸
DP = edt(PROT)
res['3d_지킬곳거리별'] = [[r_, int(np.abs(D[(DP > r_-2) & (DP <= r_)]).max()), int(((DP > r_-2) & (DP <= r_) & CHG).sum())] for r_ in range(2, 42, 2)]
# 건물 상자 둘레 30칸 안 새로 생긴 곧은 턱
near_box30 = (edt(BOXR) <= 30) & ~BOXR
res['3d_건물상자30칸안_곧은턱_전후'] = [int((t0 & near_box30).sum()), int((t1 & near_box30).sum())]
json.dump(res, open(OUT/'r1_재기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(OUT/'r1_곧은턱.npz', t0=t0, t1=t1)
print(json.dumps(res, ensure_ascii=False, indent=1))
