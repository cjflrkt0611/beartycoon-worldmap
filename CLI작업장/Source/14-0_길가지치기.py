"""14-0 수정(12/03 게임 확인 1·5번): 경유지(옛 왕국: 거석 고리·여행자 야영지·길가 우물 20·18번·폐허 아치 문)와 물가 집(탑 본채 3296,3161)으로 가는 길 가지를 지운다.
다시 계산하지 않고 원래 길 가운데선(길_재현.npz CEN, 고치기 전 세계에서 같은 결과로 재현됨)을 따라, 남길 목적지 → 중앙 고리 구간만 남김(남는 길 모양 그대로).
출력: Editing/14-0/길_남김.npz (KEEP, REMOVE), Preview/14-0/수정_길가지치기.png"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
WS = Path(__file__).resolve().parents[1]
R0 = np.load(WS/'Editing/14-0/길_재현.npz'); RS = np.load(WS/'Editing/14-0/길.npz')
X0, Z0 = [int(v) for v in R0['origin']]
CEN, RING, ROADS = R0['CEN'], R0['RING'], RS['ROAD']
EX = {'탑 본채', '길가 우물 정면', '거석 고리 빈터', '폐허 아치 문', '여행자 야영지', '18번 우물'}
D = json.load(open(WS/'QA/14-0/길_설계.json', encoding='utf8'))['목적지']
G_ = CEN | RING
SZ, SX = G_.shape
# 고리에서 가운데선 따라 BFS(8방) → 부모
par = -np.ones((SZ, SX, 2), np.int32); seen = RING.copy(); q = collections.deque(map(tuple, np.argwhere(RING)))
while q:
    i, j = q.popleft()
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            a, b = i+di, j+dj
            if 0 <= a < SZ and 0 <= b < SX and G_[a, b] and not seen[a, b]: seen[a, b] = True; par[a, b] = (i, j); q.append((a, b))
cz, cx = np.nonzero(CEN)
REQ = RING.copy(); st = collections.Counter()
for d in D:
    if d['name'] in EX: continue
    k = np.argmin((cx + X0 - d['x'])**2 + (cz + Z0 - d['z'])**2); i, j = int(cz[k]), int(cx[k])
    if not seen[i, j]: st['못닿음'] += 1; continue
    while par[i, j, 0] >= 0: REQ[i, j] = True; i, j = par[i, j]
    st['남긴목적지'] += 1
REQ = RING | (G_ & nd.binary_dilation(REQ, iterations=2))                 # 굵은 가운데선의 옆 칸도
_, (ni, nj) = nd.distance_transform_edt(~G_, return_indices=True)
near_req = REQ[ni, nj]
KEEP = ROADS & near_req
# 보정2로 이은 칸(가운데선 없음): 남긴 길과 닿아 있으면 남김
extra = ROADS & ~(CEN | RING) & (nd.distance_transform_edt(~G_) > 3)
KEEP |= extra & nd.binary_dilation(KEEP, iterations=3)
lab, n = nd.label(KEEP, np.ones((3, 3))); ring_ids = np.unique(lab[RING & KEEP]); KEEP = np.isin(lab, ring_ids[ring_ids > 0])   # 중앙과 이어진 덩어리만
REMOVE = ROADS & ~KEEP
st['남김칸'] = int(KEEP.sum()); st['지울칸'] = int(REMOVE.sum())
np.savez_compressed(WS/'Editing/14-0/길_남김.npz', KEEP=KEEP, REMOVE=REMOVE, origin=np.array([X0, Z0]))
img = np.zeros((SZ, SX, 3), np.uint8) + 40; img[KEEP] = (240, 230, 200); img[REMOVE] = (230, 60, 60)
Image.fromarray(img).save(WS/'Preview/14-0/수정_길가지치기.png')
print(dict(st))
