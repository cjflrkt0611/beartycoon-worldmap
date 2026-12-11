# 엘프 서쪽 바다·맵 밖(x<0) 판독 요약 + 그림(읽기만: 판독_전체.npz)
import sys, numpy as np
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
D = np.load(HERE/'판독_전체.npz'); X0, Z0 = int(D['box'][0]), int(D['box'][1])
G = D['ground'].astype(int); F = D['fluid'].astype(int); T = D['top'].astype(int); names = [str(s) for s in D['names']]; bn = [str(s) for s in D['biomes']]
gn = D['gname']; bi = D['biome']
def at(A, x, z): return A[z-Z0, x-X0]
print('z | 해안 x(서→동 첫 땅) | x0..해안 바닥 평균·최소 | x−512..−1 지반 최고·평균, 빈칸 비율')
for z in range(2000, 5001, 100):
    row = G[z-Z0, 0-X0:3000-X0]; land = np.nonzero(row >= 63)[0]
    cx = int(land[0]) if len(land) else -1
    sea = row[:max(cx, 1)]
    neg = G[z-Z0, -512-X0:0-X0]; nn = (neg == -64).mean()
    print(z, '|', cx, '|', int(sea.mean()), int(sea.min()), '|', int(neg.max()), int(neg[neg > -64].mean()) if (neg > -64).any() else '-', round(nn, 2))
# 맵 밖 x<0 의 지반 블록 종류·바이옴
m = np.zeros(G.shape, bool); m[:, :512] = True; m &= G > -64
u, c = np.unique(gn[m], return_counts=True); o = np.argsort(-c)[:12]
print('x<0 지반 블록', [(names[u[i]], int(c[i])) for i in o])
u, c = np.unique(bi[m], return_counts=True); o = np.argsort(-c)[:12]
print('x<0 바이옴', [(bn[u[i]] if u[i] >= 0 else '-', int(c[i])) for i in o])
print('x<0 땅(지반≥63) 칸', int((m & (G >= 63)).sum()), '최고', int(G[m].max()))
# 동쪽 맵 밖, 북·남 맵 밖
for nm_, sl in (('북 z<0', (slice(0, 512), slice(512, 6512))), ('남 z≥6000', (slice(6512, 6656), slice(512, 6512))), ('동 x≥6000', (slice(512, 6512), slice(6512, 6656)))):
    a = G[sl]; ok = a > -64
    print(nm_, '읽힌 칸', int(ok.sum()), '땅(≥63)', int((a >= 63).sum()), '최고', int(a.max()))
# 그림: x −512..1600, z 2000..4700 (0.5배)
x0, z0, x1, z1 = -512, 2000, 1600, 4700
g = G[z0-Z0:z1-Z0, x0-X0:x1-X0]
rgb = np.zeros(g.shape+(3,), np.float32)
land = g >= 63
rgb[land] = np.stack([np.clip((g[land]-63)*3+70, 0, 255)*0.6, np.clip((g[land]-63)*3+90, 0, 255), np.clip((g[land]-63)*3+50, 0, 255)*0.5], -1)
sea = ~land & (g > -64)
rgb[sea] = np.stack([np.zeros(sea.sum()), np.clip((g[sea]-10)*4, 0, 255), np.clip((g[sea]-10)*4+70, 0, 255)], -1)
rgb[g == -64] = (40, 0, 40)
for x in range(-500, 1600, 100):
    rgb[:, x-x0] = (255, 255, 255) if x % 500 == 0 else (120, 120, 120)
for z in range(2000, 4700, 100):
    rgb[z-z0, :] = (255, 255, 255) if z % 500 == 0 else (120, 120, 120)
rgb[:, 0-x0] = (255, 0, 0)
Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).resize(((x1-x0)//2, (z1-z0)//2)).save(HERE/'_서쪽_높이.png')
