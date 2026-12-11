"""16-0 숲과빈들: 정본 판독(읽기만). 15-2 f1_가운데들설계.py 판독을 옮긴 것 + 흙길·잎·설치상자.
python -I -X utf8 t0_판독.py <이름> x0 z0 x1 z1   → 이 폴더 판독_<이름>.npz
G 자연 땅 맨 위 Y, TOPN 그 블록 번호, ART 인공(땅 위 12칸 안), TREE 땅 위 나무 부품, WAT 물(땅-1 이상), WTOP 물 맨 위, PATH 땅 맨 위 흙길,
LEAFLO 땅 위 가장 낮은 잎·원목 Y(없으면 9999), SNOW 땅 위 눈 한 겹"""
import sys, subprocess, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지 않음')
NM_ = sys.argv[1]; BX0, BZ0, BX1, BZ1 = [int(v) for v in sys.argv[2:6]]
T = 128
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud',
       'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock',
       'diorite', 'calcite', 'sandstone', 'powder_snow', 'packed_ice', 'ice', 'terracotta', 'red_sandstone', 'smooth_basalt', 'basalt', 'blackstone'}
SOFT = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass', 'tall_dry_grass',
        'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'white_tulip', 'pink_tulip',
        'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'snow', 'sweet_berry_bush', 'pale_moss_carpet', 'pale_hanging_moss', 'closed_eyeblossom', 'open_eyeblossom',
        'torchflower', 'peony', 'rose_bush', 'lilac', 'sunflower', 'lily_pad', 'sugar_cane'}
WOODFENCE = {'oak_fence', 'dark_oak_fence', 'spruce_fence', 'jungle_fence', 'acacia_fence', 'mangrove_fence', 'cherry_fence', 'pale_oak_fence'}
def luts():
    nm = io.REG.names
    soft = np.array([n in SOFT or n.endswith('_sapling') for n in nm])
    leaf = np.array([n.endswith('_leaves') for n in nm]); log = np.array([(n.endswith(('_log', '_wood')) and 'stripped' not in n) or n == 'mushroom_stem' for n in nm])
    tp = leaf | log | np.array([n in WOODFENCE or n in ('vine', 'cocoa', 'bee_nest', 'glowstone', 'red_mushroom_block', 'brown_mushroom_block', 'mushroom_stem') or n.endswith(('_stained_glass', '_planks')) for n in nm])
    nat = np.array([n in NAT or n.endswith('_ore') or n.endswith('terracotta') for n in nm]); wat = np.array([n in ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column') for n in nm])
    art = ~(soft | tp | nat | wat | np.array([n in ('lava', 'glow_lichen', 'hanging_roots', 'cave_vines', 'cave_vines_plant') for n in nm]))
    return nm, soft, leaf, log, tp, nat, wat, art
SX, SZ = BX1-BX0, BZ1-BZ0
G = np.zeros((SZ, SX), np.int16); ART = np.zeros((SZ, SX), bool); TREE = np.zeros((SZ, SX), bool); WAT = np.zeros((SZ, SX), bool)
WTOP = np.full((SZ, SX), -999, np.int16); TOPN = np.zeros((SZ, SX), np.int32); PATH = np.zeros((SZ, SX), bool); LEAFLO = np.full((SZ, SX), 9999, np.int16)
SNOW = np.zeros((SZ, SX), bool); t0 = time.time()
for z0 in range(BZ0, BZ1, T):
    for x0 in range(BX0, BX1, T):
        x1, z1 = min(x0+T, BX1)-1, min(z0+T, BZ1)-1
        V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
        nm, soft, leaf, log, tp, nat, wat, art = luts()
        sx, sz = x1-x0+1, z1-z0+1
        v = V[:, z0-Z0:z0-Z0+sz, x0-X0:x0-X0+sx]
        gy = 383-np.argmax(nat[v][::-1], 0)
        sl = (slice(z0-BZ0, z0-BZ0+sz), slice(x0-BX0, x0-BX0+sx))
        G[sl] = gy-64; top = np.take_along_axis(v, gy[None], 0)[0]; TOPN[sl] = top
        yy = np.arange(384)[:, None, None]
        plank = np.array([q.endswith('_planks') for q in nm]); near = nd.binary_dilation((leaf | log)[v], np.ones((3, 3, 3), bool), iterations=2)
        ART[sl] = ((art[v] | (plank[v] & ~near)) & (yy > gy[None]-12)).any(0)
        tm = tp[v] & (yy > gy[None]); TREE[sl] = tm.any(0)
        LEAFLO[sl] = np.where(tm.any(0), np.argmax(tm, 0)-64, 9999)
        wv = wat[v] & (yy >= gy[None]-1); WAT[sl] = wv.any(0)
        WTOP[sl] = np.where(wv.any(0), 383-np.argmax(wv[::-1], 0)-64, -999)
        PATH[sl] = np.array([n == 'dirt_path' for n in nm])[top]
        a1 = np.take_along_axis(v, np.clip(gy+1, 0, 383)[None], 0)[0]; SNOW[sl] = np.array([n == 'snow' for n in nm])[a1] | np.array([n in ('snow_block', 'powder_snow') for n in nm])[top]
        print('판독', x0, z0, f'{time.time()-t0:.0f}s', flush=True)
np.savez_compressed(HERE/f'판독_{NM_}.npz', G=G, ART=ART, TREE=TREE, WAT=WAT, WTOP=WTOP, TOPN=TOPN, PATH=PATH, LEAFLO=LEAFLO, SNOW=SNOW,
                    names=np.array(io.REG.names), origin=np.array([BX0, BZ0]), when=np.array(time.strftime('%m-%d %H:%M')))
print('끝', NM_, f'{time.time()-t0:.0f}s')
