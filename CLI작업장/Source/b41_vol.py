"""04-1B 공용: 상자 단위 3D 볼륨 읽기(백업·작업장·B3 원본), 블록 이름 표, 편집 목록 쓰기.
V[y-Y0, z-z0, x-x0] = 전역 블록 상태 번호(b31_io.REG). 읽기 전용 함수와 쓰기 함수(write_edits)를 나눈다."""
import sys, json, time, shutil, hashlib
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import *
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
BK41 = WS/'백업/04-1'
B3REG = WS.parent/'바람마을/BearTycoon_B3_Wind/Minecraft/BearTycoon_B3_Wind/dimensions/minecraft/overworld/region'
B3OFF = (4104, 1054)
ALLOW41 = ['r.8.3', 'r.8.4', 'r.9.2', 'r.9.3', 'r.9.4', 'r.10.3', 'r.10.4']
_raw = {}
def raw_of(d, rn):
    k = (str(d), rn)
    if k not in _raw:
        p = Path(d)/rn
        _raw[k] = p.read_bytes() if p.exists() else None
    return _raw[k]
def clear_cache(): _raw.clear()

def load_box(x0, z0, x1, z1, y0, y1, src=BK41, fallback=REGION, off=(0, 0)):
    """[x0,x1) [z0,z1) [y0,y1) 월드 좌표. off: 원본 좌표 = 월드 - off (B3 원본 읽기용)."""
    nx, nz, ny = x1-x0, z1-z0, y1-y0
    V = np.full((ny, nz, nx), AIR, np.int32)
    ox, oz = off
    for cz in range((z0-oz)//16, (z1-1-oz)//16+1):
        for cx in range((x0-ox)//16, (x1-1-ox)//16+1):
            if cx < 0 or cz < 0: continue
            rn = f'r.{cx//32}.{cz//32}.mca'
            raw = raw_of(src, rn)
            if raw is None and fallback is not None: raw = raw_of(fallback, rn)
            if raw is None: continue
            b = payload(raw, 32*(cz % 32)+cx % 32)
            if b is None: continue
            _, root = parse(b)
            v = chunk_volume(root)
            wx0, wz0 = cx*16+ox, cz*16+oz
            ax0, ax1 = max(x0, wx0), min(x1, wx0+16); az0, az1 = max(z0, wz0), min(z1, wz0+16)
            V[:, az0-z0:az1-z0, ax0-x0:ax1-x0] = v[y0+64:y1+64, az0-wz0:az1-wz0, ax0-wx0:ax1-wx0]
    return V

def names_arr():
    return np.array(REG.names, dtype=object)

S = lambda n, **p: REG.get(n, **p)

# 블록 성질 표(전역 번호 → 성질), REG가 늘어나면 다시 부른다
TRANSP_EXACT = {'air', 'cave_air', 'void_air', 'water', 'bubble_column', 'ladder', 'vine', 'glow_lichen', 'light', 'short_grass', 'tall_grass', 'fern',
                'large_fern', 'snow', 'moss_carpet', 'sculk_vein', 'cave_vines', 'cave_vines_plant', 'hanging_roots', 'spore_blossom', 'small_dripleaf',
                'big_dripleaf', 'big_dripleaf_stem', 'pointed_dripstone', 'lantern', 'soul_lantern', 'torch', 'wall_torch', 'iron_bars', 'chain',
                'amethyst_cluster', 'large_amethyst_bud', 'medium_amethyst_bud', 'small_amethyst_bud', 'brown_mushroom', 'red_mushroom', 'dead_bush',
                'stone_button', 'lever', 'kelp', 'kelp_plant', 'seagrass', 'tall_seagrass', 'lily_pad', 'sweet_berry_bush', 'firefly_bush', 'bush',
                'short_dry_grass', 'tall_dry_grass', 'leaf_litter', 'pink_petals', 'wildflowers', 'dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy',
                'cornflower', 'allium', 'blue_orchid', 'lily_of_the_valley', 'iron_door', 'cobweb', 'sugar_cane', 'water_cauldron'}
LIGHT_EMIT = {'sea_lantern': 15, 'glowstone': 15, 'shroomlight': 15, 'lantern': 15, 'soul_lantern': 10, 'ochre_froglight': 15, 'pearlescent_froglight': 15,
              'verdant_froglight': 15, 'glow_lichen': 7, 'torch': 14, 'wall_torch': 14, 'cave_vines': 14, 'cave_vines_plant': 14, 'amethyst_cluster': 5,
              'large_amethyst_bud': 4, 'medium_amethyst_bud': 2, 'small_amethyst_bud': 1, 'magma_block': 3, 'crying_obsidian': 10, 'lava': 15,
              'sea_pickle': 6, 'light': 15, 'end_rod': 14, 'brown_mushroom': 1}
def props_tables():
    nm = REG.names; ks = REG.keys
    n = len(nm)
    transp = np.zeros(n, bool); emit = np.zeros(n, np.int8); solid = np.zeros(n, bool); water = np.zeros(n, bool); climb = np.zeros(n, bool)
    slab_bottom = np.zeros(n, bool); passable = np.zeros(n, bool)
    for i, (a, k) in enumerate(zip(nm, ks)):
        t = (a in TRANSP_EXACT) or a.endswith('_slab') and False or a.endswith('_button') or a.endswith('_carpet') or a.endswith('_pane') \
            or a.endswith('_fence') or a.endswith('_wall') and False or a.endswith('_door') or a.endswith('_trapdoor') or 'leaves' in a or a.endswith('_banner') \
            or a.endswith('_sapling') or a.endswith('_candle') or a == 'candle'
        if a.endswith('_slab') or a.endswith('_stairs'): t = True   # 빛은 통과(반블록·계단은 빛을 막지 않음)
        transp[i] = t
        e = LIGHT_EMIT.get(a, 0)
        if a == 'sea_pickle': e = 6 if 'waterlogged=true' in k else 0
        if a in ('cave_vines', 'cave_vines_plant') and 'berries=true' not in k: e = 0
        emit[i] = e
        water[i] = a in ('water', 'bubble_column') or 'waterlogged=true' in k
        climb[i] = a in ('ladder', 'vine', 'scaffolding', 'cave_vines', 'cave_vines_plant', 'twisting_vines', 'weeping_vines')
        slab_bottom[i] = a.endswith('_slab') and 'type=bottom' in k
        # 발이 들어갈 수 있는 칸(공기·풀·덩굴·사다리·물·작은 장식)
        passable[i] = (a in TRANSP_EXACT and a not in ('iron_bars', 'chain', 'lantern', 'soul_lantern', 'iron_door', 'cobweb', 'big_dripleaf', 'pointed_dripstone',
                                                        'amethyst_cluster', 'large_amethyst_bud', 'sweet_berry_bush', 'water_cauldron')) or a.endswith('_carpet') or a.endswith('_button')
        solid[i] = not (transp[i] or passable[i]) or a.endswith('_slab') or a.endswith('_stairs') or a.endswith('_fence') or a.endswith('_wall')
        if a in ('water', 'bubble_column', 'lava'): solid[i] = False
    return dict(transp=transp, emit=emit, solid=solid, water=water, climb=climb, slab_bottom=slab_bottom, passable=passable)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
