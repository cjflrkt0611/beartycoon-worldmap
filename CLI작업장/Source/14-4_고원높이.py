"""14-4 바람 고원 둘레 땅 높이 지도(읽기만): x4192–5807, z1200–2415 열마다
 H 맨 위 땅 높이(나무·풀·건물 블록 뺌), T 그 블록 번호, ART 땅-6…땅+30 안 인공 블록 있음, CAV 땅 밑 1–8칸에 빈칸·물 있음, TRUNK 땅 바로 위가 줄기.
결과 Editing/14-4/높이.npz. 실행: python -I -X utf8 Source/14-4_고원높이.py [base=리전] [out=파일]"""
import sys, numpy as np
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
BASE = Path(ARG['base']) if 'base' in ARG else L.AR
OUT = Path(ARG.get('out', WS/'Editing/14-4/높이.npz'))
X0, X1, Z0, Z1 = 4192, 5807, 1200, 2415
NAT = ('stone', 'dirt', 'grass_block', 'andesite', 'diorite', 'granite', 'tuff', 'gravel', 'coarse_dirt', 'calcite', 'podzol', 'rooted_dirt', 'deepslate',
       'snow_block', 'moss_block', 'clay', 'sand', 'mud', 'dirt_path', 'packed_mud', 'red_sand', 'sandstone', 'terracotta', 'mycelium', 'farmland', 'cobblestone', 'mossy_cobblestone', 'water',
       'powder_snow', 'ice', 'packed_ice', 'copper_ore', 'coal_ore', 'iron_ore', 'smooth_basalt', 'dripstone_block', 'cobbled_deepslate')
SOFT = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'snow', 'leaf_litter', 'wildflowers', 'firefly_bush', 'dandelion', 'poppy', 'cornflower',
        'oxeye_daisy', 'azure_bluet', 'allium', 'pink_petals', 'moss_carpet', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'vine', 'glow_lichen',
        'lily_of_the_valley', 'blue_orchid', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'brown_mushroom', 'red_mushroom', 'cactus_flower', 'open_eyeblossom', 'closed_eyeblossom', 'pale_moss_carpet')
def is_tree(n): return n.endswith(('_log', '_leaves', '_wood')) or n in ('mangrove_roots', 'bee_nest', 'cocoa')
H = np.full((Z1 - Z0 + 1, X1 - X0 + 1), -999, np.int16); T = np.zeros_like(H, np.int32)
ART = np.zeros(H.shape, bool); CAV = np.zeros(H.shape, bool); TRUNK = np.zeros(H.shape, bool)
for z0 in range(Z0, Z1 + 1, 64):
    z1 = min(z0 + 63, Z1)
    V, (vx, vz) = L.read_box(X0, z0, X1, z1, base=BASE)
    names = [n.split('[')[0] for n in io.REG.names]
    nat = np.array([n in NAT for n in names]); soft = np.array([n in SOFT for n in names]); tree = np.array([is_tree(n) for n in names])
    art = ~(nat | soft | tree); hole = np.array([n in ('air', 'cave_air', 'water') for n in names])
    zz = slice(z0 - vz, z1 - vz + 1); xx = slice(X0 - vx, X1 - vx + 1)
    V = V[:, zz, xx]
    m = nat[V]; top = 383 - np.argmax(m[::-1], axis=0); has = m.any(axis=0)
    t = np.take_along_axis(V, top[None], 0)[0]
    yy = np.arange(384)[:, None, None]
    rel = yy - top[None]
    ART[z0 - Z0:z1 - Z0 + 1] = (art[V] & (rel >= -6) & (rel <= 30)).any(0)
    CAV[z0 - Z0:z1 - Z0 + 1] = (hole[V] & (rel >= -8) & (rel <= -1)).any(0)
    TRUNK[z0 - Z0:z1 - Z0 + 1] = np.array([n.endswith(('_log', '_wood')) for n in names])[np.take_along_axis(V, np.minimum(top + 1, 383)[None], 0)[0]]
    H[z0 - Z0:z1 - Z0 + 1] = np.where(has, top - 64, -999); T[z0 - Z0:z1 - Z0 + 1] = t
    print(z0, flush=True)
OUT.parent.mkdir(parents=True, exist_ok=True)
np.savez_compressed(OUT, H=H, T=T, ART=ART, CAV=CAV, TRUNK=TRUNK, names=np.array(io.REG.names, dtype=object), X0=X0, Z0=Z0)
print('저장', OUT, '인공열', int(ART.sum()), '밑빈열', int(CAV.sum()), '줄기열', int(TRUNK.sum()))
