"""16-0 화산 공용(읽기 도우미). 세계는 읽기만 한다.
상자 = 화산 판독 상자(청크 정렬). 블록 분류표는 REG가 늘어날 때마다 다시 만든다."""
import sys, os
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'
sys.path.insert(0, str(WS/'Source'))
import b94_lib as L
import b31_io as io
HERE = Path(__file__).resolve().parent
PV = WS/'Preview'/'16-0'
# 판독 상자 (x0,z0 포함, x1,z1 제외) — 설정집 실측 [256,227,1940,2010] 둘레를 넉넉히
BX0, BZ0, BX1, BZ1 = 192, 128, 2048, 2112

def nm(i): return io.REG.names[i]

WATER_PLANTS = {'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column', 'sea_pickle', 'lily_pad'}
# 자연 지면 블록(지형). 장식 암석 포함(LESSONS C11)
NATURAL = {
    'stone', 'andesite', 'diorite', 'granite', 'tuff', 'basalt', 'smooth_basalt', 'blackstone', 'deepslate', 'calcite',
    'dripstone_block', 'gravel', 'sand', 'red_sand', 'sandstone', 'red_sandstone', 'dirt', 'grass_block', 'coarse_dirt', 'podzol', 'rooted_dirt',
    'mud', 'clay', 'magma_block', 'obsidian', 'crying_obsidian', 'netherrack', 'sulfur', 'bedrock', 'mycelium', 'moss_block',
    'pale_moss_block', 'snow_block', 'powder_snow', 'ice', 'packed_ice', 'blue_ice', 'terracotta', 'white_terracotta', 'orange_terracotta',
    'yellow_terracotta', 'brown_terracotta', 'red_terracotta', 'light_gray_terracotta', 'gray_terracotta', 'black_terracotta',
    'coal_ore', 'iron_ore', 'copper_ore', 'gold_ore', 'deepslate_coal_ore', 'deepslate_iron_ore', 'deepslate_copper_ore', 'deepslate_gold_ore',
    'redstone_ore', 'deepslate_redstone_ore', 'lapis_ore', 'deepslate_lapis_ore', 'diamond_ore', 'deepslate_diamond_ore', 'emerald_ore',
    'deepslate_emerald_ore', 'amethyst_block', 'budding_amethyst', 'soul_sand', 'soul_soil', 'infested_stone', 'infested_deepslate',
    'cinnabar', 'sulfur_ore', 'raw_iron_block', 'raw_copper_block', 'muddy_mangrove_roots', 'suspicious_sand', 'suspicious_gravel',
}

class Cat:
    """REG 번호 → 분류 표. refresh() 로 늘어난 번호까지 채운다."""
    def __init__(self):
        self.n = 0; self.t = {}
    def refresh(self):
        n = len(io.REG.names)
        if n == self.n: return self
        names = io.REG.names; props = io.REG.props
        def arr(f): return np.array([bool(f(names[i], props[i])) for i in range(n)])
        self.air = arr(lambda a, p: a in ('air', 'cave_air', 'void_air'))
        self.water = arr(lambda a, p: a in ('water', 'bubble_column'))
        self.lava = arr(lambda a, p: a == 'lava')
        self.wplant = arr(lambda a, p: a in WATER_PLANTS and a != 'lily_pad')
        self.wlog = arr(lambda a, p: p.get('waterlogged') == 'true')
        self.lily = arr(lambda a, p: a == 'lily_pad')
        self.natural = arr(lambda a, p: a in NATURAL)
        self.tree = arr(lambda a, p: a.endswith('_log') or a.endswith('_leaves') or a.endswith('_wood') or a in ('mangrove_roots', 'bamboo', 'vine', 'cave_vines', 'cave_vines_plant', 'red_mushroom_block', 'brown_mushroom_block', 'mushroom_stem', 'pale_hanging_moss'))
        plants = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'snow', 'moss_carpet', 'pale_moss_carpet', 'short_dry_grass', 'tall_dry_grass',
                  'bush', 'firefly_bush', 'leaf_litter', 'wildflowers', 'pink_petals', 'sweet_berry_bush', 'glow_lichen', 'sugar_cane', 'cactus', 'brown_mushroom', 'red_mushroom',
                  'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'oxeye_daisy', 'cornflower',
                  'lily_of_the_valley', 'sunflower', 'lilac', 'rose_bush', 'peony', 'torchflower', 'pitcher_plant', 'closed_eyeblossom', 'open_eyeblossom', 'cactus_flower',
                  'crimson_roots', 'warped_roots', 'nether_sprouts', 'crimson_fungus', 'warped_fungus', 'hanging_roots', 'spore_blossom', 'small_dripleaf', 'big_dripleaf', 'big_dripleaf_stem',
                  'pointed_dripstone', 'azalea', 'flowering_azalea', 'sculk_vein', 'fire', 'soul_fire', 'cobweb', 'dried_ghast', 'lily_pad')
        self.plant = arr(lambda a, p: a in plants or a.endswith('_sapling'))
        self.fluid = self.water | self.lava
        self.art = ~(self.air | self.fluid | self.wplant | self.natural | self.tree | self.plant)
        self.ground = self.natural.copy()
        self.n = n
        return self
CAT = Cat()

def iter_chunks(x0, z0, x1, z1, biomes=False, base=None):
    """상자(청크 정렬로 넓힘) 안 청크마다 (X, Z, vol[384,16,16], bio[24,64] 또는 None, root)."""
    base = Path(base) if base else L.AR
    X0, Z0 = x0//16*16, z0//16*16; X1, Z1 = (x1-1)//16*16+16, (z1-1)//16*16+16
    for rz in range(Z0//512, (Z1-1)//512+1):
        for rx in range(X0//512, (X1-1)//512+1):
            f = base/f'r.{rx}.{rz}.mca'
            if not f.exists(): continue
            raw = f.read_bytes()
            for Z in range(max(Z0, rz*512), min(Z1, rz*512+512), 16):
                for X in range(max(X0, rx*512), min(X1, rx*512+512), 16):
                    p = io.payload(raw, (Z % 512//16)*32+X % 512//16)
                    if not p: continue
                    root = io.parse(p)[1]
                    vol = io.chunk_volume(root)
                    bio = io.chunk_biomes(root) if biomes else None
                    yield X, Z, vol, bio, root

COL = {'grass_block': (105, 128, 95), 'dirt': (134, 96, 67), 'coarse_dirt': (119, 85, 59), 'podzol': (106, 75, 40), 'rooted_dirt': (140, 100, 70), 'mud': (60, 56, 58),
       'moss_block': (90, 110, 45), 'sand': (219, 207, 160), 'red_sand': (190, 103, 33), 'gravel': (130, 126, 124), 'clay': (160, 166, 179), 'sandstone': (216, 203, 155),
       'stone': (125, 125, 125), 'andesite': (136, 136, 137), 'diorite': (188, 188, 188), 'granite': (149, 103, 85), 'tuff': (108, 109, 102),
       'deepslate': (80, 80, 82), 'calcite': (223, 224, 220), 'snow_block': (240, 245, 250), 'powder_snow': (245, 248, 252), 'ice': (145, 183, 253), 'packed_ice': (141, 180, 250),
       'basalt': (80, 80, 86), 'smooth_basalt': (72, 72, 78), 'blackstone': (42, 36, 41), 'magma_block': (142, 63, 31), 'obsidian': (20, 18, 30),
       'terracotta': (152, 94, 67), 'red_terracotta': (143, 61, 46), 'dirt_path': (148, 121, 65), 'cobblestone': (120, 120, 120), 'mossy_cobblestone': (105, 120, 95),
       'snow': (240, 245, 250), 'sulfur': (200, 190, 80), 'potent_sulfur': (215, 200, 60), 'water': (63, 118, 228), 'lava': (230, 100, 20),
       'polished_tuff': (97, 104, 99), 'tuff_bricks': (98, 102, 95), 'polished_blackstone': (53, 48, 56), 'polished_blackstone_bricks': (48, 42, 49),
       'polished_basalt': (99, 98, 100), 'cobbled_deepslate': (77, 77, 80), 'polished_deepslate': (72, 72, 73), 'deepslate_tiles': (54, 54, 55),
       'polished_andesite': (132, 135, 134), 'stone_bricks': (122, 121, 122), 'cracked_stone_bricks': (118, 117, 118), 'packed_mud': (142, 106, 79), 'mud_bricks': (137, 104, 79),
       'short_grass': (105, 128, 95), 'fern': (95, 120, 88), 'large_fern': (95, 120, 88), 'bush': (95, 120, 88), 'short_dry_grass': (170, 160, 90), 'tall_dry_grass': (170, 160, 90),
       'dead_bush': (130, 100, 60), 'leaf_litter': (150, 110, 60), 'oak_leaves': (75, 100, 60), 'dark_oak_leaves': (60, 90, 45), 'spruce_leaves': (62, 98, 62)}
def color_of(n):
    c = COL.get(n)
    if c is None:
        if 'terracotta' in n: c = (150, 95, 70)
        elif 'planks' in n or 'log' in n or 'wood' in n or 'fence' in n: c = (150, 110, 60)
        elif 'leaves' in n: c = (60, 95, 50)
        elif 'tuff' in n: c = (100, 104, 98)
        elif 'blackstone' in n: c = (50, 44, 52)
        elif 'deepslate' in n: c = (70, 70, 72)
        elif 'brick' in n or 'stone' in n or 'andesite' in n: c = (130, 125, 120)
        elif 'glass' in n: c = (180, 200, 210)
        else: c = (170, 150, 170)
    return c

def top_index(mask):
    """mask[y,z,x] → 가장 높은 참 칸의 y 번호(없으면 -1)."""
    any_ = mask.any(0)
    t = 383-np.argmax(mask[::-1], axis=0)
    t[~any_] = -1
    return t

def bottom_index(mask):
    any_ = mask.any(0)
    b = np.argmax(mask, axis=0)
    b[~any_] = -1
    return b
