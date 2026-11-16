"""06-7 03-1 A·B 조사(읽기만): 높이 음영·단 높이 지도·잠금·길·탐험 요소 → Preview/06-7_조사_설산{A,B}.png
실행: python -I Source/06-7_설산조사.py [전|후]"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b65_img import panel, grid_of, shade
ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
which = sys.argv[1] if len(sys.argv) > 1 else '전'
A = np.load(ED/f'06-7_설산_{which}.npz'); NM = np.array(json.loads((ED/f'06-7_설산_{which}_이름.json').read_text(encoding='utf8'))['블록'])
X0, Z0, X1, Z1 = [int(v) for v in A['창'][:4]]
g = A['g'].astype(np.int32); gn = NM[A['gid']]
KF = np.load(ED/'06-6_고정잠금.npz')
def crop6(a): return a[Z0-0:Z1, X0-2048:X1-2048]
KEEP = crop6(KF['KEEP']); R31 = crop6(KF['R31']); ROUTE6 = crop6(KF['ROUTE6']); ICE12 = crop6(KF['ICE12']); ROUTES = crop6(KF['ROUTES']); SOFT = crop6(KF['SOFT'])
def nbr(a, dz, dx):
    o = np.roll(a, (dz, dx), (0, 1)); return o
up = np.max(np.stack([nbr(g, dz, dx)-g for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]), 0)
SITES = {'A': (4715, 196, 982, (4620, 880, 4820, 1080)), 'B': (4723, 201, 1212, (4620, 1110, 4840, 1310))}
pans = []
for k, (sx, sy, sz, (x0, z0, x1, z1)) in SITES.items():
    sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    gg = g[sl]
    im = shade(gg, gg.min(), gg.max())
    # 등고선 4칸
    ct = (gg//4) != (np.roll(gg, 1, 1)//4)
    im[ct] = (im[ct]*0.6).astype(np.uint8)
    pans.append(panel(im, f'{k} ({sx},{sy},{sz}) 높이 Y{gg.min()}–{gg.max()} (등고선 4칸)', 3, (x0, z0), [(sx, sz, k, (255, 0, 0))], 20))
    im2 = np.full(gg.shape+(3,), 235, np.uint8)
    u = up[sl]
    im2[u == 1] = (250, 220, 80); im2[u == 2] = (240, 120, 40); im2[u >= 3] = (200, 0, 0)
    lk = KEEP[sl]
    im2[lk] = (im2[lk]*0.55+np.array([90, 90, 255])*0.45).astype(np.uint8)
    im2[R31[sl]] = (im2[R31[sl]]*0.5+np.array([255, 0, 255])*0.5).astype(np.uint8)
    im2[ICE12[sl]] = (im2[ICE12[sl]]*0.5+np.array([0, 200, 200])*0.5).astype(np.uint8)
    im2[gn[sl] == 'dirt_path'] = (120, 70, 30)
    im2[ROUTES[sl]] = (60, 30, 10)
    pans.append(panel(im2, f'{k} 단 높이: 노랑 1 · 주황 2 · 빨강 3↑ / 파랑=06-6 잠금, 보라=03-1 보존, 청록=얼음+12, 갈색=길', 3, (x0, z0), [(sx, sz, k, (0, 0, 0))], 20))
grid_of(pans, 2).save(PV/f'06-7_조사_설산_{which}.png')
print('ok')
