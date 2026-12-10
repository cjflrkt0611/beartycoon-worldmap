"""16-0 나무섬흙 14: 쌍둥이 산 판독(읽기만). 지면 높이(나무·풀 뺌)·윗면 블록·물·벚꽃·길·인공 블록 지도를 만든다.
python -I -X utf8 d1_쌍둥이판독.py → d1_쌍둥이.npz, 화면 요약"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); HERE = Path(__file__).parent
import b94_lib as L, b31_io as io
x0, z0, x1, z1 = 1540, 3540, 2079, 4079
V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
NY, SZ, SX = V.shape
names = io.REG.names
SKIP = L.lut(lambda i, n: n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'snow', 'pink_petals', 'vine', 'leaf_litter', 'wildflowers', 'bush', 'firefly_bush',
                               'dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'lily_of_the_valley', 'sweet_berry_bush', 'moss_carpet', 'torchflower')
              or n.endswith('_leaves') or n.endswith('_log') or n.endswith('_wood') or n.endswith('_tulip') or n.endswith('_sapling') or n == 'water')
WAT = L.lut(lambda i, n: n == 'water')
S = ~SKIP[V]
H = NY-1-np.argmax(S[::-1], axis=0); H[~S.any(0)] = 0
zz, xx = np.indices(H.shape)
TOP = V[H, zz, xx]
Wt = WAT[V]
WH = np.where(Wt.any(0), NY-1-np.argmax(Wt[::-1], axis=0), -1)
water = (WH > H)
CH_L = L.lut(lambda i, n: n in ('cherry_log', 'cherry_wood')); CH_F = L.lut(lambda i, n: n == 'cherry_leaves')
PET = L.lut(lambda i, n: n == 'pink_petals')
chl = CH_L[V]; chf = CH_F[V]
cherry_col = chl.any(0) | chf.any(0)
PATH = L.lut(lambda i, n: n in ('dirt_path',)); path = PATH[V[H, zz, xx]]
LOGM = L.lut(lambda i, n: n.endswith('_log') or n.endswith('_wood')); LEAF = L.lut(lambda i, n: n.endswith('_leaves'))
tree_col = LOGM[V].any(0) | LEAF[V].any(0)
NAT = ('grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'sand', 'tuff', 'calcite', 'deepslate', 'cobblestone',
       'mossy_cobblestone', 'moss_block', 'mud', 'clay', 'snow_block', 'powder_snow', 'packed_ice', 'ice', 'dirt_path', 'smooth_basalt', 'dripstone_block', 'water', 'coal_ore', 'iron_ore', 'copper_ore')
art_top = np.array([names[i] not in NAT for i in range(len(names))])[TOP]
c_top = collections.Counter(names[i] for i in TOP.ravel()); print('윗면 블록', c_top.most_common(25))
print('벚꽃 원목 칸', int(chl.sum()), '벚꽃 잎 칸', int(chf.sum()), '꽃잎 칸', int(PET[V].sum()))
# 벚꽃 그루(원목 연결 덩어리)
lab, n = nd.label(chl, np.ones((3, 3, 3)))
trees = []
for k in range(1, n+1):
    yy_, zz_, xx_ = np.nonzero(lab == k)
    trees.append(dict(x=int(np.median(xx_)+X0), z=int(np.median(zz_)+Z0), 밑=int(yy_.min()-64), 꼭대기=int(yy_.max()-64), 원목=len(yy_)))
print('벚꽃 그루', len(trees)); [print('  ', t) for t in trees[:40]]
# 높이 지도 요약
for name_, (px, pz) in (('서봉', (1749, 3775)), ('동봉', (1838, 3787)), ('연못 분기', (1844, 3865)), ('보스 중심', (1785, 3800))):
    print(name_, 'H', int(H[pz-Z0, px-X0])-64, '윗면', names[TOP[pz-Z0, px-X0]], '물', int(WH[pz-Z0, px-X0])-64 if water[pz-Z0, px-X0] else '-')
print('최고 지면', int(H.max())-64, '위치', np.unravel_index(H.argmax(), H.shape)[1]+X0, np.unravel_index(H.argmax(), H.shape)[0]+Z0)
# 인공 윗면 덩어리
lab2, n2 = nd.label(art_top & ~water)
sz = nd.sum(art_top, lab2, range(1, n2+1)); o = np.argsort(-sz)[:15]
for k in o:
    m = lab2 == k+1; z_, x_ = np.nonzero(m)
    print('인공 윗면', int(sz[k]), 'x', x_.min()+X0, x_.max()+X0, 'z', z_.min()+Z0, z_.max()+Z0, collections.Counter(names[i] for i in TOP[m]).most_common(3))
np.savez_compressed(HERE/'d1_쌍둥이.npz', H=(H-64).astype(np.int16), TOP=np.array([io.REG.keys[i] for i in TOP.ravel()]).reshape(TOP.shape), WH=(WH-64).astype(np.int16), water=water,
                    cherry=cherry_col, path=path, tree=tree_col, origin=np.array([X0, Z0]))
json.dump(trees, open(HERE/'d1_벚꽃그루.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
