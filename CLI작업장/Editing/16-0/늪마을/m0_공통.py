"""16-0 늪마을 공통(읽기만): 판독 불러오기, 블록 분류, 땅·물 지도."""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'
PV = WS/'Preview/16-0'
SOFT = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'bush', 'firefly_bush', 'leaf_litter', 'dandelion', 'poppy', 'blue_orchid',
        'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'pink_petals',
        'wildflowers', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'sugar_cane', 'lily_pad', 'vine', 'glow_lichen', 'red_tulip', 'white_tulip',
        'pink_tulip', 'orange_tulip', 'sweet_berry_bush', 'small_dripleaf', 'big_dripleaf', 'big_dripleaf_stem', 'hanging_roots', 'short_dry_grass',
        'tall_dry_grass', 'open_eyeblossom', 'closed_eyeblossom'}
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mycelium', 'moss_block', 'mud', 'muddy_mangrove_roots', 'clay', 'gravel',
       'sand', 'sandstone', 'stone', 'deepslate', 'andesite', 'granite', 'diorite', 'tuff', 'calcite', 'dirt_path', 'cobblestone', 'mossy_cobblestone',
       'packed_mud', 'mangrove_roots', 'coal_ore', 'iron_ore', 'copper_ore', 'gold_ore', 'lapis_ore', 'redstone_ore', 'diamond_ore', 'emerald_ore',
       'deepslate_coal_ore', 'deepslate_iron_ore', 'deepslate_copper_ore', 'smooth_basalt', 'bedrock', 'magma_block', 'obsidian', 'lava'}
def nm(k): return k.split('[')[0].replace('minecraft:', '')
def load():
    d = np.load(HERE/'판독_늪마을.npz')
    keys = [str(k) for k in d['keys']]; X0, Z0, X1, Z1, Y0, Y1 = [int(v) for v in d['box']]
    return d['v'], keys, (X0, Z0, X1, Z1, Y0, Y1)
class World:
    """판독 상자. at(x,y,z) → 블록 상태 글자(minecraft: 뺌)."""
    def __init__(self):
        self.v, keys, (self.X0, self.Z0, self.X1, self.Z1, self.Y0, self.Y1) = load()
        self.keys = [k.replace('minecraft:', '') for k in keys]
        self.names = [nm(k) for k in self.keys]
        N = self.names
        self.isair = np.array([n in ('air', 'cave_air', 'void_air') for n in N])
        self.iswat = np.array([n in ('water', 'bubble_column') for n in N])
        self.issoft = np.array([n in SOFT or n.endswith('_sapling') for n in N])
        self.islf = np.array([n.endswith('_leaves') for n in N])
        self.islog = np.array([n.endswith(('_log', '_wood')) or n in ('mangrove_roots',) for n in N])
        self.isnat = np.array([n in NAT for n in N])
        self.wl = np.array(['waterlogged=true' in k for k in self.keys])
        G = ~(self.isair | self.iswat | self.issoft | self.islf | self.islog)          # 단단한 땅(인공 포함)
        self.issolid = G
        v = self.v; ny = v.shape[0]
        g = G[v]; has = g.any(0); idx = ny-1-np.argmax(g[::-1], 0)
        self.hg = np.where(has, idx+self.Y0, -999)                                     # 땅(단단한) 맨 위 Y
        w = (self.iswat[v] | self.wl[v])
        yy = np.arange(ny)[:, None, None]
        w &= yy > idx[None]
        self.wy = np.where(w.any(0), ny-1-np.argmax(w[::-1], 0)+self.Y0, -999)        # 물 맨 위 Y
        self.wet = self.wy > self.hg
        zi, xi = np.indices(idx.shape)
        self.topname = np.array(N, dtype=object)[v[idx, zi, xi]]
    def i(self, x, y, z): return self.v[y-self.Y0, z-self.Z0, x-self.X0]
    def at(self, x, y, z): return self.keys[self.i(x, y, z)]
    def name(self, x, y, z): return self.names[self.i(x, y, z)]
    def ground(self, x, z): return int(self.hg[z-self.Z0, x-self.X0])
    def water(self, x, z): return int(self.wy[z-self.Z0, x-self.X0]) if self.wet[z-self.Z0, x-self.X0] else None
