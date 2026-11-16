"""06-3 고정 잠금(읽기만 → Editing/06-3_고정잠금.npz). 창 X3072–6144 Z0–4608.
KEEP = 손대지 않는 곳:
 - 백업에 없는 리전(B3·섬·r.9.3 등) 전체, r.9.3(X4608–5119 Z1536–2047) + 이웃 8칸
 - 03-1 설산 변경 범위(9차 설계 ≠ 현황)+16 (단 지시서가 이름으로 짚은 T2c·T6 자리는 설계에서 따로 풂)
 - 구조물(인공 블록)+6, 가로 통나무·큰 버섯+2, 길 노면(dirt_path·사암 길)+3
 - 툰드라 구조물: 성채 상자 X4330–4520 Z540–650(+6), T7 조사에서 구조물로 판정한 막대(얼음 조각·돌벽돌)+6
 - 바람 고원 6몸체(Y≥175 덩어리)+24, 폭포 동굴(04-1E 처마 덩어리)+10
 - 사막: 외벽·피라미드(사막 상자 안 Y≥86 땅)+4, 아치(지면 가까운 처마 덩어리)+8, 화석(뼈)+6
 - 내륙 물(호수·강)+6
따로 둔 층: ROAD, ART6, STRUCT, INLAND, OCEAN, SNOW31, PLAT, DES, OHK, NOBK
실행: python -I Source/06-3_고정잠금.py"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'
X0, Z0 = 3072, 0
A = np.load(ED/'06-3_전판독.npz'); NM = json.loads((ED/'06-3_전이름.json').read_text(encoding='utf8'))
L = np.load(ED/'06-3_잠금.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
H, W = g.shape
water = (fl > g) & ~A['flv']; land = ~water & (g > -64)
gname = np.array(NM['블록'])[A['gid']]
XX, ZZ = np.meshgrid(np.arange(X0, X0+W), np.arange(Z0, Z0+H))
def box(x0, z0, x1, z1): return (XX >= x0) & (XX < x1) & (ZZ >= z0) & (ZZ < z1)
# 백업에 있는 리전만 쓸 수 있음
BJ = json.loads((QA/'06-3_백업.json').read_text(encoding='utf8'))['리전']
NOBK = np.ones((H, W), bool)
for rn in BJ:
    _, rx, rz, _ = rn.split('.'); rx, rz = int(rx), int(rz)
    NOBK &= ~box(rx*512, rz*512, rx*512+512, rz*512+512)
NOBK |= box(4608-8, 1536-8, 5120+8, 2048+8)
NOBK |= (XX >= 6000) | (ZZ >= 6000)                 # 월드 경계(6000) 밖
NOBK |= box(4690, 1230, 4820, 1370)                  # 산맥 끝 패드 → NW 고원 연결(NW 다리 X4752, 설정집 확정)
# 03-1
cur = np.load(ED/'03-1A_현황.npz')['ground']; d9 = np.load(ED/'03-1A_설계높이_9차.npy')
ch31 = np.zeros((H, W), bool); ch31[:2048, :6000-X0] = (d9.astype(np.int32) != cur.astype(np.int32))[:, X0:6000]
SNOW31 = nd.binary_dilation(ch31, iterations=16)
road = (gname == 'dirt_path') | np.isin(gname, ['smooth_sandstone', 'sandstone', 'cut_sandstone'])
ROAD3 = nd.binary_dilation(road, iterations=3)
ART6 = nd.binary_dilation(L['art'] & ~(gname == 'dirt_path'), iterations=6)
FEAT2 = nd.binary_dilation(L['hlog'] | L['mush'], iterations=2)
# T7 구조물 막대(조사 결과)
T7 = json.loads((QA/'06-3_T7조사.json').read_text(encoding='utf8'))
STRUCT = box(4330, 540, 4520, 650)
T7S = []
for d in T7:
    if d['처마비율'] >= 0.5 or d['자연재질비율'] < 0.5:
        x0, z0, x1, z1 = d['상자']; STRUCT |= box(x0, z0, x1, z1) & (g > -64); T7S.append(d['중심'])
STRUCT = nd.binary_dilation(STRUCT, iterations=6)
# 처마(지면 가까이 아래가 빈 열): 아치·동굴 입구·얼음 조각 등
gt = L['gapTop'].astype(np.int32)
oh = (gt > -64) & (g-gt >= 2) & (g-gt <= 80) & land
lab, n = nd.label(oh); sz = np.bincount(lab.ravel()); sz[0] = 0
OHK = nd.binary_fill_holes(nd.binary_dilation(np.isin(lab, np.nonzero(sz >= 150)[0]), iterations=8))   # 아치 구멍 바닥도 부지
# 바람 고원
wb = box(4500, 1280, 5800, 2500)
hi = (g >= 175) & wb & land
lab, n = nd.label(hi); sz = np.bincount(lab.ravel()); sz[0] = 0
PLAT = nd.binary_dilation(np.isin(lab, np.nonzero(sz >= 3000)[0]), iterations=24)
# 사막(외벽 상자 안): 외벽·피라미드 Y≥86, 화석
db = box(3950, 2550, 5900, 4300)
DES = nd.binary_dilation((g >= 86) & db & land, iterations=4) | nd.binary_dilation(L['bone'], iterations=6)
# 내륙 물
lab, n = nd.label(water); sz = np.bincount(lab.ravel())
edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist())
ocean = np.isin(lab, [i for i in range(1, n+1) if sz[i] > 200000 or i in edge])
INLAND = water & ~ocean
INL6 = nd.binary_dilation(INLAND, iterations=6)
KEEP = NOBK | SNOW31 | ROAD3 | ART6 | FEAT2 | STRUCT | OHK | PLAT | DES | INL6
np.savez_compressed(ED/'06-3_고정잠금.npz', KEEP=KEEP, ROAD=road, ART6=ART6, FEAT2=FEAT2, STRUCT=STRUCT, OHK=OHK, PLAT=PLAT, DES=DES, INLAND=INLAND, OCEAN=ocean,
                    SNOW31=SNOW31, CH31=ch31, NOBK=NOBK)
print({k: int(v.sum()) for k, v in dict(KEEP=KEEP, NOBK=NOBK, SNOW31=SNOW31, ROAD3=ROAD3, ART6=ART6, STRUCT=STRUCT, OHK=OHK, PLAT=PLAT, DES=DES, INL6=INL6, OCEAN=ocean).items()})
print('T7 구조물 막대', T7S)
from PIL import Image
im = np.zeros((H, W, 3), np.uint8); t = np.clip((g-40)/200, 0, 1); im[...] = (t*180)[..., None].astype(np.uint8)
for m, c in ((NOBK, (60, 60, 60)), (SNOW31, (255, 90, 90)), (PLAT, (200, 120, 255)), (DES, (255, 200, 0)), (OHK, (0, 255, 255)), (STRUCT, (255, 0, 255)), (ART6, (255, 0, 0)), (ROAD3, (255, 255, 255)), (INL6, (0, 100, 255))):
    im[m] = (im[m]*0.3+np.array(c)*0.7).astype(np.uint8)
Image.fromarray(im[::3, ::3]).save(WS/'Preview/06-3_조사_잠금.png')
