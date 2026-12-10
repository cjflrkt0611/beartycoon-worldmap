"""검토4 공용 읽기 도우미(읽기만). 백업 리전과 지금 정본 리전을 같은 방식으로 읽는다.
before = 두 구역 모두 쓰기 전: r.5.x·r.6.x·r.7.x 는 가운데빈1_전, r.3.x·r.4.x(+r.5.3) 는 가운데빈2_전, 없으면 정본(바뀌지 않은 리전).
mid    = 못바닥 고치기 전(r.6.4만 가운데빈1_못바닥_전, 나머지는 after와 같음).
after  = 지금 정본."""
import os, sys
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io
import b94_lib as L
HERE = Path(os.path.dirname(os.path.abspath(__file__)))
BK = WS/'백업/15-2'
B1 = BK/'가운데빈1_전/region'; B2 = BK/'가운데빈2_전/region'; BP = BK/'가운데빈1_못바닥_전/region'
AR = L.AR
BOX1 = (3000, 1780, 3960, 2730); BOX2 = (1900, 1780, 2680, 2600)


def region_path(rx, rz, state):
    n = f'r.{rx}.{rz}.mca'
    if state == 'before':
        if rx >= 5 and (B1/n).exists(): return B1/n
        if (B2/n).exists(): return B2/n
        return AR/n
    if state == 'mid':
        if (BP/n).exists(): return BP/n
        return AR/n
    return AR/n


_cache = {}
def raw(path):
    k = str(path)
    if k not in _cache:
        if len(_cache) > 24: _cache.pop(next(iter(_cache)))
        _cache[k] = Path(path).read_bytes() if Path(path).exists() else None
    return _cache[k]


def read_box(x0, z0, x1, z1, state='after'):
    X0, Z0 = x0//16*16, z0//16*16; X1, Z1 = x1//16*16+16, z1//16*16+16
    V = np.full((384, Z1-Z0, X1-X0), io.AIR, np.int32)
    for Z in range(Z0, Z1, 16):
        for X in range(X0, X1, 16):
            b = raw(region_path(X//512, Z//512, state))
            if b is None: continue
            p = io.payload(b, (Z % 512//16)*32+X % 512//16)
            if p: V[:, Z-Z0:Z-Z0+16, X-X0:X-X0+16] = io.chunk_volume(io.parse(p)[1])
    return V, (X0, Z0)


def short(n): return n.split('[')[0].replace('minecraft:', '')


NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud',
       'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'diorite', 'calcite', 'sandstone'}
SOFT = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass', 'tall_dry_grass',
        'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'white_tulip', 'pink_tulip',
        'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'snow', 'sweet_berry_bush', 'pale_moss_carpet', 'pale_hanging_moss', 'closed_eyeblossom', 'open_eyeblossom',
        'torchflower', 'peony', 'rose_bush', 'lilac', 'sunflower', 'lily_pad'}
WOODFENCE = {'oak_fence', 'dark_oak_fence', 'spruce_fence', 'jungle_fence', 'acacia_fence', 'mangrove_fence', 'cherry_fence', 'pale_oak_fence'}
COVER = SOFT - {'air', 'cave_air', 'snow', 'lily_pad'}


def luts():
    """읽을 때마다 다시 만든다(이름표가 늘어남)."""
    nm = [short(n) for n in io.REG.names]
    soft = np.array([n in SOFT or n.endswith('_sapling') for n in nm])
    leaf = np.array([n.endswith('_leaves') for n in nm])
    log = np.array([(n.endswith(('_log', '_wood')) and 'stripped' not in n) or n == 'mushroom_stem' for n in nm])
    tp = leaf | log | np.array([n in WOODFENCE or n in ('vine', 'cocoa', 'bee_nest', 'glowstone', 'red_mushroom_block', 'brown_mushroom_block', 'mushroom_stem') or n.endswith(('_stained_glass', '_planks')) for n in nm])
    nat = np.array([n in NAT or n.endswith('_ore') for n in nm])
    wat = np.array([n in ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column') for n in nm])
    art = ~(soft | tp | nat | wat | np.array([n in ('lava', 'glow_lichen', 'hanging_roots', 'mud_brick_slab', 'cave_vines', 'cave_vines_plant') for n in nm]))
    air = np.array([n in ('air', 'cave_air', 'void_air') for n in nm])
    return dict(nm=np.array(nm), soft=soft, leaf=leaf, log=log, tp=tp, nat=nat, wat=wat, art=art, air=air)
