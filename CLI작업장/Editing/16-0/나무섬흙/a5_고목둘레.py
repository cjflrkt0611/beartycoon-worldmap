"""16-0 나무섬흙 1: 고목 원목 8칸 안에 있는 '나무·지면이 아닌' 블록(건물·길·소품)과 설치 상자를 센다(읽기만).
python -I -X utf8 a5_고목둘레.py"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
OUT = Path(__file__).parent
d = np.load(OUT/'a3_고목.npz'); M = d['M']; X0, Z0 = [int(v) for v in d['origin']]
SZ, SX = M.shape[1], M.shape[2]
V, (RX0, RZ0) = L.read_box(X0, Z0, X0+SX-1, Z0+SZ-1); assert (RX0, RZ0) == (X0, Z0)
NAT = ('air', 'cave_air', 'water', 'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'sand',
       'moss_block', 'moss_carpet', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'vine', 'cave_vines', 'cave_vines_plant', 'glow_lichen', 'mud', 'clay',
       'dirt_path', 'deepslate', 'tuff', 'cobblestone', 'mossy_cobblestone', 'leaf_litter', 'bush', 'firefly_bush', 'pink_petals', 'wildflowers')
nat = L.lut(lambda i, n: n in NAT or n.endswith('_leaves') or n.endswith('_log') or n.endswith('_wood') or n.endswith('_flower') or n in ('poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'allium', 'red_tulip', 'white_tulip', 'pink_tulip', 'orange_tulip', 'brown_mushroom', 'red_mushroom', 'sweet_berry_bush', 'hanging_roots', 'spore_blossom', 'big_dripleaf', 'small_dripleaf', 'big_dripleaf_stem', 'azalea', 'flowering_azalea', 'mushroom_stem', 'brown_mushroom_block', 'red_mushroom_block', 'glowstone') or n.endswith('stained_glass'))
near = nd.binary_dilation(M, iterations=8)
art = ~nat[V] & near
c = collections.Counter(io.REG.names[i] for i in V[art])
print('고목 8칸 안 인공 블록', int(art.sum()), c.most_common(30))
yy, zz, xx = np.nonzero(art)
if len(yy):
    lab, n = nd.label(art, np.ones((3, 3, 3)))
    sz = nd.sum(art, lab, range(1, n+1)); o = np.argsort(-sz)[:25]
    for k in o:
        m = lab == k+1; y_, z_, x_ = np.nonzero(m)
        print(int(sz[k]), 'x', x_.min()+X0, x_.max()+X0, 'z', z_.min()+Z0, z_.max()+Z0, 'y', y_.min()-64, y_.max()-64, collections.Counter(io.REG.names[i] for i in V[m]).most_common(4))
np.savez_compressed(OUT/'a5_인공.npz', A=art, origin=np.array([X0, Z0]))
bx = json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8'))
print('설치상자 형식', type(bx), (list(bx.items())[:2] if isinstance(bx, dict) else bx[:2]))
