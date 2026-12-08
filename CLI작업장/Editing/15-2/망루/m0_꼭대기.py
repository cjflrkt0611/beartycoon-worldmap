"""망루 시안 0: 언덕 꼭대기 둘레(정본 5판) 땅 높이·윗면 재질·나무 판독. 세계 읽기만."""
import sys, json, collections
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
sys.path.insert(0, str(WS/'Editing/15-2/검토2/5판'))
import h_read as H
OUT = Path(__file__).parent
x0, z0, x1, z1, y0, y1 = 1900, 2110, 2020, 2235, 100, 200
A = H.read_crop(x0, z0, x1, z1, y0, y1)
K = [k.split('[')[0].replace('minecraft:', '') for k in H.keys()]
PL = {'short_grass','tall_grass','fern','large_fern','bush','leaf_litter','firefly_bush','dandelion','poppy','cornflower','wildflowers','oxeye_daisy','azure_bluet','allium','lily_of_the_valley','sunflower','short_dry_grass','tall_dry_grass','sweet_berry_bush','dead_bush','pink_petals','moss_carpet','air','cave_air','snow'}
soft = np.array([k in PL or 'tulip' in k for k in K])
tree = np.array([('leaves' in k or k.endswith('_log') or k.endswith('_wood') or 'fence' in k or 'vine' in k) for k in K])
ground = ~soft[A] & ~tree[A]
G = np.where(ground.any(0), ground.shape[0]-1-np.argmax(ground[::-1], 0), -1) + y0
T = (tree[A]).any(0)
top = np.unravel_index(np.argmax(G), G.shape); print('최고', G.max(), 'x', top[1]+x0, 'z', top[0]+z0)
c = collections.Counter(K[A[G[z, x]-y0, z, x]] for z in range(G.shape[0]) for x in range(G.shape[1]))
print('윗면', c.most_common(10)); print('나무 열', int(T.sum()))
np.savez_compressed(OUT/'꼭대기.npz', G=G, T=T, A=A, origin=np.array([x0, y0, z0]), keys=np.array(H.keys()))
cx, cz = top[1]+x0, top[0]+z0
for r in (8, 12, 16, 24, 32, 48):
    yy, xx = np.ogrid[:G.shape[0], :G.shape[1]]; m = (xx+x0-cx)**2+(yy+z0-cz)**2 <= r*r
    print('반지름', r, '땅 최저', G[m].min(), '최고', G[m].max(), '나무열', int(T[m].sum()))
for dz in range(-14, 15, 2):
    print(' '.join(f'{G[cz-z0+dz, cx-x0+dx]-130:2d}' for dx in range(-14, 15, 2)))
