"""16 길 둑 후보 찾기(읽기만, 판독 자료 + 옛 길 기록).
 A) 지금 지형: 땅 높이에서 폭 15칸보다 좁게 솟은 띠(오프닝 차, tophat) ≥2 인 길 칸.
 B) 옛 기록: 14-2·15-0 길칸.npz 의 길 높이 RH − 원래 땅 GN ≥2, 메움 FILL.
 길 = 지금 흙길·진흙벽돌 반블록 윗면 ∪ 옛 길 지도(14-0·14-2·15-0·15-1). 다리(인공 블록이 물 위)·다른 작업자 상자·로비 마을 안 뺌.
 출력: ana16.npz(전역 후보 지도), ana16.json(후보 덩어리 표)"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import common as CM
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
D = np.load(HERE/'판독.npz'); OX, OZ = [int(v) for v in D['origin']]
gn = [str(n) for n in D['gnames']]
G = D['G'].astype(np.float32); GB = D['GB']; W = D['W']; ART = D['ART']; TR = D['TR']
NZ, NX = G.shape
dp = np.array([n == 'dirt_path' for n in gn]+[False])[GB]; ms = np.array([n in ('mud_brick_slab',) for n in gn]+[False])[GB]
RNOW = dp | ms
# 옛 길 지도 (전역 6000×6000 → 판독 배열 좌표)
H = np.zeros(G.shape, bool); RHh = np.full(G.shape, -999, np.int16); GNh = np.full(G.shape, -999, np.int16); FILLh = np.zeros(G.shape, bool)
for f in ('Editing/14-2/길칸.npz', 'Editing/15-0/길/길칸.npz'):
    e = np.load(WS/f); ox, oz = [int(v) for v in e['origin']]; r = e['ROAD']; sz, sx = r.shape
    sl = (slice(oz-OZ, oz-OZ+sz), slice(ox-OX, ox-OX+sx))
    H[sl] |= r; RHh[sl] = np.where(r, e['RH'], RHh[sl]); GNh[sl] = np.where(r | e['FILL'], e['GN'], GNh[sl]); FILLh[sl] |= e['FILL']
ra = np.load(WS/'Editing/15-2/조사/road_all.npy'); H[-OZ:-OZ+6000, -OX:-OX+6000] |= ra
src = np.load(WS/'Editing/15-2/길지도.npz')['SRC']; H[-OZ:-OZ+6000, -OX:-OX+6000] |= src > 0
ROAD = RNOW | H
wet = W > G
# 인공(건물·다리)은 둘레 낮은 땅으로 메워서 지형 검사에서 뺌
artd = nd.binary_dilation(ART, iterations=2)
Gm = G.copy(); Gm[G < -900] = np.nan
lowfill = nd.minimum_filter(np.where(np.isnan(Gm), 999, Gm), size=9)
G2 = np.where(artd, lowfill, np.where(wet, W.astype(np.float32), G)); G2[G < -900] = -64
OPEN = nd.grey_opening(G2, size=(15, 15))
TH = G2 - OPEN
OPEN25 = nd.grey_opening(G2, size=(25, 25)); TH25 = G2 - OPEN25
# 다리: 인공 블록이 물 위(또는 물 바로 옆)인 곳 둘레 20칸
bridge = ART & nd.binary_dilation(wet, iterations=3)
bridge_z = nd.binary_dilation(bridge, iterations=20)
# 다른 작업자 상자, 로비 마을 안
other = np.zeros(G.shape, bool)
for nm, a, b, c, d in CM.BOXES: other[max(b-OZ, 0):d-OZ+1, max(a-OX, 0):c-OX+1] = True
LOB = CM.lobby_inside(D['G'], OX, OZ); other |= LOB
roadz = nd.binary_dilation(ROAD, iterations=2)
CAND = roadz & (TH >= 2) & ~artd & ~wet
# 옛 기록: 길 높이가 원래 땅보다 2↑, 메움 칸
REC = ((RHh - GNh) >= 2) & H
REC_FILL = FILLh & ((G - GNh) >= 2)
print('후보(지형) 칸', int(CAND.sum()), '기록 올린 길 칸', int(REC.sum()), '기록 메움(지금도 2↑)', int(REC_FILL.sum()))
ALL = CAND | ((REC | REC_FILL) & (TH >= 1))
lab, n = nd.label(nd.binary_dilation(ALL, iterations=3))
lab = np.where(ALL, lab, 0)
rows = []
objs = nd.find_objects(lab)
for k, s in enumerate(objs, 1):
    if s is None: continue
    m = lab[s] == k; c = int(m.sum())
    if c < 25: continue
    th = TH[s][m]; zz, xx = np.nonzero(m)
    X = xx+s[1].start+OX; Z = zz+s[0].start+OZ
    ex = {'다른상자·마을': float(other[s][m].mean()), '다리둘레': float(bridge_z[s][m].mean())}
    rows.append(dict(번호=k, 칸=c, x0=int(X.min()), x1=int(X.max()), z0=int(Z.min()), z1=int(Z.max()), 가운데=[int(np.median(X)), int(np.median(Z))],
                     솟음_최대=float(th.max()), 솟음_평균=round(float(th.mean()), 2), 솟음25_평균=round(float(TH25[s][m].mean()), 2),
                     기록올림칸=int((REC[s] & m).sum()), 기록메움칸=int((REC_FILL[s] & m).sum()), 길칸=int((ROAD[s] & m).sum()),
                     상자=CM.box_of(int(np.median(X)), int(np.median(Z))) or ('로비 마을 안' if ex['다른상자·마을'] > 0.5 else None), **ex))
rows.sort(key=lambda r: -r['칸']*r['솟음_평균'])
json.dump(rows, open(HERE/'ana16.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
np.savez_compressed(HERE/'ana16.npz', TH=TH.astype(np.float16), TH25=TH25.astype(np.float16), CAND=CAND, REC=REC, REC_FILL=REC_FILL, ROAD=ROAD, bridge_z=bridge_z, other=other, origin=np.array([OX, OZ]))
print('덩어리', len(rows))
for r in rows[:60]:
    print(r['번호'], r['칸'], f"x{r['x0']}-{r['x1']} z{r['z0']}-{r['z1']}", '최대', r['솟음_최대'], '평균', r['솟음_평균'], '25평균', r['솟음25_평균'], '기록', r['기록올림칸'], r['기록메움칸'], '길', r['길칸'], r['상자'], f"다리{r['다리둘레']:.2f}")
