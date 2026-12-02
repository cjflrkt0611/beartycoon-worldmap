"""옛 성터 둘레 땅 위 자갈·석재 찾기(읽기만). 정본 r.5.4, r.6.4 + 성터 전 백업."""
import os, sys, collections
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io
from pathlib import Path
AR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
BK = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\백업\13-2\정본_성터전')
X0, X1, Z0, Z1 = 2560, 3584, 1792, 2624
SX, SZ = X1-X0, Z1-Z0
V = np.zeros((384, SZ, SX), np.int32)
for cz in range(SZ//16):
    for cx in range(SX//16):
        X, Z = X0+cx*16, Z0+cz*16
        f = (BK if (BK/f'r.{X//512}.{Z//512}.mca').exists() else AR)/f'r.{X//512}.{Z//512}.mca'
        raw = f.read_bytes()
        p = io.payload(raw, (Z % 512//16)*32+X % 512//16)
        if p: V[:, cz*16:cz*16+16, cx*16:cx*16+16] = io.chunk_volume(io.parse(p)[1])
N = io.REG.names
OPEN = {'air','short_grass','tall_grass','fern','large_fern','bush','leaf_litter','wildflowers','azure_bluet','poppy','dandelion','oxeye_daisy','cornflower','firefly_bush','short_dry_grass','tall_dry_grass','pink_petals'}
op = np.array([n in OPEN for n in N]+[False]*1000)
sol = ~op[V]
top = 383 - np.argmax(sol[::-1], 0)
T = np.take_along_axis(V, top[None], 0)[0]
c = collections.Counter(N[t] for t in T.ravel())
print(c.most_common(25))
ART = {'gravel','cobblestone','mossy_cobblestone','stone_bricks','mossy_stone_bricks','cracked_stone_bricks','andesite','stone_brick_slab','cobblestone_slab','coarse_dirt','dirt_path','stone','polished_andesite','spruce_planks','moss_carpet','dirt','mud','rooted_dirt','packed_mud'}
for k in sorted(ART):
    m = np.array([N[t]==k for t in T.ravel()]).reshape(T.shape)
    if m.any():
        zz, xx = np.nonzero(m); print(k, int(m.sum()), 'x', xx.min()+X0, xx.max()+X0, 'z', zz.min()+Z0, zz.max()+Z0)
# 자갈 깊이
g = np.array([n=='gravel' for n in N]+[False]*1000)[V]
print('자갈 전체', int(g.sum()), '열', int(g.any(0).sum()), '열당 최대', int(g.sum(0).max()))
from PIL import Image
img = np.zeros((SZ, SX, 3), np.uint8)+[90,140,60]
cols = {'gravel':(140,140,140),'coarse_dirt':(120,85,55),'dirt':(150,100,60),'cobblestone':(60,60,60),'stone':(200,200,200),'dirt_path':(200,170,100),'mossy_cobblestone':(40,80,40),'stone_bricks':(30,30,30)}
for k, cc in cols.items():
    m = np.array([N[t]==k for t in T.ravel()]).reshape(T.shape); img[m] = cc
Image.fromarray(img.astype(np.uint8)).resize((SX*2, SZ*2), Image.NEAREST).save(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\13-4\top_before.png')
np.save(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\13-4\gravel_cols.npy', g.any(0))
