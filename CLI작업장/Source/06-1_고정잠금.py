"""06-1 고정 잠금(읽기만 → Editing/06-1_고정잠금.npz). 창 X0–4096 Z0–5120.
KEEP = 손대지 않는 곳:
 화산 원뿔·용암·미니화산(03-1A 보존마스크 m0·m1), 03-1 설산 변경 범위(9차 설계 ≠ 현황)+16, 구조물(인공 블록)+6, 가로 통나무·큰 버섯+2,
 길 노면+2, 05-0B 랜드마크, 시험 구역+3, 엘프 고목 반지름 30, 쌍둥이산 정상 9×9, 내륙 물(0026 호수·강·해자·늪 등)+6
따로 둔 층: ROAD, ART6, INLAND, VOLC, SNOW31, TZ, LMK
실행: python -I Source/06-1_고정잠금.py"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
A = np.load(ED/'06-1_전판독.npz'); NM = json.loads((ED/'06-1_전이름.json').read_text(encoding='utf8'))
L = np.load(ED/'06-1_잠금.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
H, W = g.shape
water = (fl > g) & ~A['flv']
gname = np.array(NM['블록'])[A['gid']]
road = gname == 'dirt_path'
pm = np.load(ED/'03-1A_보존마스크3.npz')
VOLC = np.zeros((H, W), bool); VOLC[:2048, :] = (pm['m0'] | pm['m1'])[:, :W]
cur = np.load(ED/'03-1A_현황.npz')['ground']; d9 = np.load(ED/'03-1A_설계높이_9차.npy')
ch31 = (d9.astype(np.int32) != cur.astype(np.int32))
SNOW31 = np.zeros((H, W), bool); SNOW31[:2048, :] = nd.binary_dilation(ch31, iterations=16)[:, :W]
ART6 = nd.binary_dilation(L['art'] & ~road, iterations=6)
FEAT2 = nd.binary_dilation(L['hlog'] | L['mush'], iterations=2)
ROAD2 = nd.binary_dilation(road, iterations=2)
TZ = nd.binary_dilation(L['B_TZ'], iterations=3)
LMK = L['B_LMK']
XX, ZZ = np.meshgrid(np.arange(W), np.arange(H))
OLD = np.hypot(XX-1125, ZZ-2745) <= 30
SUM = (np.abs(XX-1748) <= 8) & (np.abs(ZZ-3792) <= 8)
lab, n = nd.label(water)
sz = np.bincount(lab.ravel())
big = np.argmax(sz[1:])+1
edge_ids = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
ocean = np.isin(lab, [i for i in range(1, n+1) if sz[i] > 200000 or i in edge_ids])
INLAND = water & ~ocean
INL6 = nd.binary_dilation(INLAND, iterations=6)
KEEP = VOLC | SNOW31 | ART6 | FEAT2 | ROAD2 | TZ | LMK | OLD | SUM | INL6
np.savez_compressed(ED/'06-1_고정잠금.npz', KEEP=KEEP, ROAD=road, ART6=ART6, INLAND=INLAND, OCEAN=ocean, VOLC=VOLC, SNOW31=SNOW31, TZ=TZ, LMK=LMK, FEAT2=FEAT2)
print({k: int(v.sum()) for k, v in dict(KEEP=KEEP, VOLC=VOLC, SNOW31=SNOW31, ART6=ART6, ROAD2=ROAD2, TZ=TZ, LMK=LMK, INL6=INL6, OCEAN=ocean).items()})
for nm_, (x, z) in dict(T1a=(781, 438), T1b=(476, 1120), T1c=(1737, 1287), T1d=(1348, 1729)).items():
    r = 60
    sl = (slice(z-r, z+r), slice(x-r, x+r))
    print(nm_, 'g', g[z, x], 'VOLC', round(VOLC[sl].mean(), 2), 'SNOW31', round(SNOW31[sl].mean(), 2), 'ART6', round(ART6[sl].mean(), 2), 'LMK', round(LMK[sl].mean(), 2), 'TZ', round(TZ[sl].mean(), 2), 'ROAD2', round(ROAD2[sl].mean(), 2), 'PKG', np.bincount(L['B_PKG'][sl].ravel(), minlength=5))
