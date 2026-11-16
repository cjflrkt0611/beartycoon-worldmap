"""06-4 잠금(읽기만 → Editing/06-4_잠금.npz). 창 X0–2048 Z0–2560(화산).
FB(편집 금지): 화산 원뿔 보존(03-1A m0)+2, 길 노면+6, 구조물·폐레일(인공 블록)+6, 05-0B 랜드마크(미니화산 60·온천 40·언덕 동굴 40·분화구·정상·진입로·구조물·모닥불),
              언덕 동굴(06-1 T1 동굴 칸)+6, 03-1 설산 변경 범위+16(SNOW31), 시험 구역+3, 가로 통나무·큰 버섯+2
WD : 물(바다·강·온천·호수) 거리. 용암은 WD ≥ 17.
그림: Preview/06-4_잠금.png
실행: python -I Source/06-4_잠금.py"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
A = np.load(ED/'06-4_전판독.npz')
g = A['g']; H, W = g.shape
lava = (A['fl'] > g) & A['flv']; water = (A['fl'] > g) & ~A['flv']
F = np.load(ED/'06-1_고정잠금.npz'); L = np.load(ED/'06-1_잠금.npz')
cut = lambda a: a[:H, :W]
pm = np.load(ED/'03-1A_보존마스크3.npz')
m0 = np.zeros((H, W), bool); m0[:2048] = pm['m0'][:, :W]
CV = cut(np.load(ED/'06-1_T1동굴.npz')['CAVE'])
ROAD = cut(F['ROAD']); ART = cut(L['art']) & ~ROAD
lay = dict(m0=nd.binary_dilation(m0, iterations=2), road=nd.binary_dilation(ROAD, iterations=6), art=nd.binary_dilation(ART, iterations=6),
           lmk=cut(F['LMK']), cave=nd.binary_dilation(CV, iterations=6), snow31=cut(F['SNOW31']), tz=cut(F['TZ']), feat=cut(F['FEAT2']))
FB = np.zeros((H, W), bool)
for v in lay.values(): FB |= v
WD = nd.distance_transform_edt(~water).astype(np.float32)
np.savez_compressed(ED/'06-4_잠금.npz', FB=FB, WD=WD, ROAD=ROAD, ART=ART, m0=m0, CAVE=CV, lava0=lava, water0=water, **{'L_'+k: v for k, v in lay.items()})
print({k: int(v.sum()) for k, v in lay.items()}, 'FB', int(FB.sum()))
rgb = np.zeros((H, W, 3), np.uint8); t = np.clip((g.astype(np.float32)-50)/120, 0, 1)
rgb[..., 1] = (60+120*t).astype(np.uint8); rgb[..., 0] = (40+150*t).astype(np.uint8); rgb[..., 2] = 40
cols = dict(m0=(90, 90, 90), road=(230, 230, 60), art=(255, 0, 255), lmk=(150, 0, 150), cave=(0, 255, 0), snow31=(220, 220, 255), tz=(0, 200, 200), feat=(120, 60, 0))
for k, c in cols.items(): rgb[lay[k]] = (np.array(rgb[lay[k]], np.float32)*0.4+np.array(c)*0.6).astype(np.uint8)
rgb[WD < 17] = (90, 120, 255); rgb[water] = (20, 40, 200); rgb[lava] = (255, 90, 0)
Image.fromarray(rgb).crop((200, 200, 2000, 2400)).resize((900, 1100)).save(PV/'06-4_잠금.png')
