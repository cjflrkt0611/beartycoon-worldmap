# 바다 섬 해역 높이·물 판독 요약 + 높이 그림(읽기만: 판독_전체.npz)
import sys, numpy as np
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
D = np.load(HERE/'판독_전체.npz'); X0, Z0 = int(D['box'][0]), int(D['box'][1])
G = D['ground']; F = D['fluid']; T = D['top']; names = [str(s) for s in D['names']]; bnames = [str(s) for s in D['biomes']]
def crop(A, x0, z0, x1, z1): return A[z0-Z0:z1-Z0, x0-X0:x1-X0]
x0, z0, x1, z1 = 2600, 3950, 4300, 5550
g = crop(G, x0, z0, x1, z1).astype(int); f = crop(F, x0, z0, x1, z1).astype(int)
print('지반 높이 분포(해역)', np.percentile(g, [1, 5, 25, 50, 75, 95, 99]))
h, e = np.histogram(g, bins=range(-64, 200, 4)); print([(int(a), int(b)) for a, b in zip(e[:-1], h) if b])
water = f > g
print('물 위 칸 비율', water.mean(), '물 표면 Y 분포', np.unique(f[water], return_counts=True))
# 높이 그림: 0.5배
im = np.clip((g-20)*3, 0, 255).astype(np.uint8)
rgb = np.stack([im, im, im], -1)
rgb[(g >= 63)] = np.stack([np.clip((g[g >= 63]-63)*4+60, 0, 255)]*3, -1)*np.array([0.6, 1, 0.5])
rgb[(g < 63)] = (np.stack([np.zeros_like(g[g < 63]), np.clip((g[g < 63]-20)*5, 0, 255), np.clip((g[g < 63]-20)*5+60, 0, 255)], -1)).clip(0, 255)
Image.fromarray(rgb.astype(np.uint8)).resize(((x1-x0)//2, (z1-z0)//2)).save(HERE/'_섬해역_높이.png')
# 해저 바닥(물 아래 지반) 단면: z=4450 과 z=5080 줄
for zz in (4450, 5080):
    row = G[zz-Z0, 2600-X0:4300-X0]
    print('z', zz, '단면(20칸마다)', [int(v) for v in row[::20]])
for xx in (3070, 3720, 3100, 3810):
    col = G[3950-Z0:5550-Z0, xx-X0]
    print('x', xx, '단면(20칸마다)', [int(v) for v in col[::20]])
