"""고목 밑동 방: 바뀐 칸이 '밑에 인공 바닥이 있는 공기'(방 안)와 맞닿는지."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from common import *
p = np.load(HERE/'d1_16-0_고목조명.npz')
x0, x1, z0, z1 = p['x'].min()-6, p['x'].max()+6, p['z'].min()-6, p['z'].max()+6
V, (X0, Z0) = state_box('now', x0, z0, x1, z1)
N = np.array(io.REG.names); nm_ = N[V]
air = np.isin(nm_, AIRS)
art = np.zeros(V.shape, bool)
for s in ('planks', 'brick', 'slab', 'stairs', 'lantern', 'shroomlight', 'carpet', 'fence', 'door', 'torch', 'barrel', 'chest', 'bookshelf', 'table', 'bed', 'polished', 'chiseled', 'smooth_stone'):
    art |= np.char.find(nm_.astype(str), s) >= 0
# 칸 밑 12칸 안에 인공 블록 + 위 12칸 안에 원목(지붕) → 방 안 공기
below_art = np.zeros_like(air); above_wood = np.zeros_like(air)
wood = np.char.endswith(nm_.astype(str), '_wood') | np.char.endswith(nm_.astype(str), '_log')
for d in range(1, 13):
    below_art |= np.roll(art, d, 0); above_wood |= np.roll(wood, -d, 0)
room = air & below_art & above_wood
CH = np.zeros(V.shape, bool); CH[p['y']+64, p['z']-Z0, p['x']-X0] = True
adj = np.zeros_like(CH)
for ax in (0, 1, 2):
    for s in (1, -1): adj |= np.roll(room, s, ax)
hit = CH & adj
yy, zz, xx = np.nonzero(hit)
print('방 안 공기 칸', int(room.sum()), '방 안 공기와 맞닿은 새 칸', int(hit.sum()), collections.Counter(nm_[hit].tolist()))
pts = sorted((int(x+X0), int(y-64), int(z+Z0)) for y, z, x in zip(yy, zz, xx))
print(pts[:40])
# 인공 블록 근처(4칸) 새 칸
from scipy import ndimage as nd
near = nd.binary_dilation(art, iterations=4) & CH
print('인공 블록 4칸 안 새 칸', int(near.sum()))
json.dump(dict(방맞닿음=int(hit.sum()), 자리=pts, 인공4칸안=int(near.sum())), open(HERE/'t3_방.json', 'w', encoding='utf8'), ensure_ascii=False)
