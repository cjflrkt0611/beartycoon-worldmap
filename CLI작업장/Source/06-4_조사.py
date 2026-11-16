"""06-4 조사(읽기만): 화산 창 높이 음영 + 용암·물·길·구조물·보존층·언덕 동굴을 겹친 그림. Preview/06-4_조사_*.png
실행: python -I Source/06-4_조사.py"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
A = np.load(ED/'06-4_전판독.npz'); NM = json.loads((ED/'06-4_전이름.json').read_text(encoding='utf8'))
g = A['g'].astype(np.float32); fl = A['fl']; lava = (fl > A['g']) & A['flv']; water = (fl > A['g']) & ~A['flv']
gname = np.array(NM['블록'])[A['gid']]
H, W = g.shape
F = np.load(ED/'06-1_고정잠금.npz')
VOLC = F['VOLC'][:H, :W]; ROAD = F['ROAD'][:H, :W]; ART6 = F['ART6'][:H, :W]; SNOW31 = F['SNOW31'][:H, :W]
pm = np.load(ED/'03-1A_보존마스크3.npz')
m0 = np.zeros((H, W), bool); m1 = m0.copy(); m0[:2048] = pm['m0'][:, :W]; m1[:2048] = pm['m1'][:, :W]
CV = np.load(ED/'06-1_T1동굴.npz')['CAVE'][:H, :W]
def shade(h):
    gy, gx = np.gradient(h)
    s = np.clip(0.6+(-gx-gy)*0.35, 0.15, 1.2)
    t = np.clip((h-40)/220, 0, 1)
    rgb = np.stack([0.35+0.55*t, 0.45+0.35*t, 0.3+0.5*t], -1)*s[..., None]
    return np.clip(rgb*255, 0, 255).astype(np.uint8)
img = shade(g)
img[water] = (40, 90, 200); img[lava] = (255, 90, 0)
img[ROAD] = (240, 240, 120); img[ART6 & ~nd.binary_erosion(ART6, iterations=1)] = (255, 0, 255)
for m, c in ((m0 & ~nd.binary_erosion(m0, iterations=2), (255, 255, 255)), (m1 & ~nd.binary_erosion(m1, iterations=2), (0, 255, 255)), (CV, (0, 255, 0))):
    img[m] = c
im = Image.fromarray(img)
d = ImageDraw.Draw(im)
for x in range(0, W, 256):
    d.line([(x, 0), (x, H)], fill=(80, 80, 80)); d.text((x+2, 2), str(x), fill=(255, 255, 255))
for z in range(0, H, 256):
    d.line([(0, z), (W, z)], fill=(80, 80, 80)); d.text((2, z+2), str(z), fill=(255, 255, 255))
im.save(PV/'06-4_조사_화산창.png')
im.crop((200, 200, 1960, 2040)).resize((880, 920)).save(PV/'06-4_조사_화산창_작게.png')
lab, n = nd.label(lava)
sz = nd.sum(lava, lab, range(1, n+1)); cm = nd.center_of_mass(lava, lab, range(1, n+1))
fy = nd.maximum(np.where(lava, fl, -999), lab, range(1, n+1)); fmin = nd.minimum(np.where(lava, fl, 999), lab, range(1, n+1))
print('용암 칸', int(lava.sum()), '덩어리', n)
for i in np.argsort(-sz)[:25]:
    print(f'  {int(sz[i]):6d}칸 중심 X{cm[i][1]:.0f} Z{cm[i][0]:.0f}  용암면 Y{int(fmin[i])}–{int(fy[i])}')
print('물 칸', int(water.sum()), '보존 m0', int(m0.sum()), 'm1', int(m1.sum()))
print('창 높이 최고', int(g.max()), np.unravel_index(np.argmax(g), g.shape))
