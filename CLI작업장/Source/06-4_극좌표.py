"""06-4 조사(읽기만): 화산 중심(분화구 용암호 1072,1104)에서 본 극좌표 펼친 그림. 가로 θ(0=동, 90=남, 시계 방향) 세로 반지름 200–1000.
높이 색 + 잠금(길·구조물·물+16·보존 m0·미니화산·언덕 동굴) 겹침. Preview/06-4_조사_극좌표.png
실행: python -I Source/06-4_극좌표.py"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
A = np.load(ED/'06-4_전판독.npz')
g = A['g'].astype(np.float32); lava = (A['fl'] > A['g']) & A['flv']; water = (A['fl'] > A['g']) & ~A['flv']
H, W = g.shape
F = np.load(ED/'06-1_고정잠금.npz')
ROAD = F['ROAD'][:H, :W]; ART6 = F['ART6'][:H, :W]
pm = np.load(ED/'03-1A_보존마스크3.npz'); m0 = np.zeros((H, W), bool); m0[:2048] = pm['m0'][:, :W]
CX, CZ = 1072, 1104
th = np.arange(0, 360, 0.5); rr = np.arange(200, 1000, 2)
T, R = np.meshgrid(np.deg2rad(th), rr)
X = np.clip((CX+R*np.cos(T)).round().astype(int), 0, W-1); Z = np.clip((CZ+R*np.sin(T)).round().astype(int), 0, H-1)
G = g[Z, X]
t = np.clip((G-50)/80, 0, 1)
rgb = np.stack([0.2+0.8*t, 0.5+0.3*t, 0.2+0.2*t], -1)
band = (np.floor(G/5) % 2 == 0); rgb[band] *= 0.85
wd = nd.distance_transform_edt(~water)
rgb[wd[Z, X] <= 16] = (0.5, 0.6, 1.0); rgb[water[Z, X]] = (0.1, 0.2, 0.9)
rgb[lava[Z, X]] = (1, 0.35, 0)
rgb[m0[Z, X]] *= 0.55
rgb[nd.binary_dilation(ROAD, iterations=2)[Z, X]] = (1, 1, 0.3)
rgb[ART6[Z, X]] = (1, 0, 1)
img = Image.fromarray((np.clip(rgb, 0, 1)*255).astype(np.uint8)).resize((len(th)*2, len(rr)*2), Image.NEAREST)
d = ImageDraw.Draw(img)
for a in range(0, 360, 30):
    d.line([(a*4, 0), (a*4, img.height)], fill=(0, 0, 0)); d.text((a*4+2, 2), f'{a}', fill=(0, 0, 0))
for r in range(200, 1000, 100):
    y = (r-200); d.line([(0, y), (img.width, y)], fill=(60, 60, 60)); d.text((2, y+2), f'r{r}', fill=(0, 0, 0))
img.save(PV/'06-4_조사_극좌표.png')
# 반지름별 평균 높이(방향마다 m0 바깥 첫 반지름)
for a in range(0, 360, 15):
    j = int(a*2); col = m0[Z[:, j], X[:, j]]
    r_out = rr[np.nonzero(col)[0].max()+1] if col.any() else None
    gg = G[:, j]
    print(a, 'm0끝 r', r_out, ' 높이 r400/500/600/700/800:', [int(gg[(r-200)//2]) for r in (400, 500, 600, 700, 800)])
