r"""7호 새 설계 바탕(읽기만): 판독_7.npz(정본 지금) + 옛 7호 칸(던전7호_칸.json '전'으로 되돌린 땅) → 바탕 블록·바탕 땅 높이.
import 해서 씀: cur(지금 정본), base(옛 던전을 땅으로 되돌린 것), G(바탕 땅 윗면 y), OLD{칸: (전, 후)}"""
import os, json
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
_d = np.load(HERE / '판독_7.npz'); V = _d['V']; X0, Z0 = int(_d['X0']), int(_d['Z0'])
KEYS = json.load(open(HERE / 'names_7.json', encoding='utf8'))
OLDF = HERE.parents[1] / '던전7호/던전7호_칸.json'
OLD = {(c['x'], c['y'], c['z']): (c['전'], c['후']) for c in json.load(open(OLDF, encoding='utf8'))['칸']}
def nm(s): return s.split('[')[0].replace('minecraft:', '')
def cur(x, y, z): return KEYS[V[y + 64, z - Z0, x - X0]]
def base(x, y, z):
    o = OLD.get((x, y, z)); return o[0] if o else cur(x, y, z)
def curn(x, y, z): return nm(cur(x, y, z))
def basen(x, y, z): return nm(base(x, y, z))
GK = ('stone', 'deepslate', 'dirt', 'grass_block', 'sand', 'gravel', 'granite', 'diorite', 'andesite', 'tuff', 'calcite', 'mud', 'clay', 'podzol', 'bedrock', 'moss_block', 'sandstone', '_ore')
BU = ('brick', 'planks', 'polished', 'chiseled', 'cut_', 'smooth_', 'stairs', 'slab', 'wall', 'fence', 'door', 'glass', 'lantern', 'chest', 'cobble')
def isground(n): return any(k in n for k in GK) and not any(k in n for k in BU)
_cache = HERE / 'G7_바탕.npy'
if _cache.exists() and _cache.stat().st_mtime > max(OLDF.stat().st_mtime, (HERE / '판독_7.npz').stat().st_mtime): GG = np.load(_cache)
else:
    lut = np.array([isground(nm(k)) for k in KEYS]); g = lut[V]
    for (x, y, z), (a, b) in OLD.items(): g[y + 64, z - Z0, x - X0] = isground(nm(a))
    GG = (383 - np.argmax(g[::-1], axis=0) - 64).astype(np.int16); np.save(_cache, GG)
def G(x, z): return int(GG[z - Z0, x - X0])
NATURAL = {'stone', 'dirt', 'grass_block', 'gravel', 'andesite', 'diorite', 'granite', 'tuff', 'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'gold_ore', 'lapis_ore', 'redstone_ore', 'emerald_ore', 'diamond_ore', 'clay', 'sand', 'calcite', 'dripstone_block', 'moss_block', 'glow_lichen'}
AIRS = ('air', 'cave_air')
PLANT = {'short_grass', 'tall_grass', 'short_dry_grass', 'tall_dry_grass', 'bush', 'dead_bush', 'fern', 'large_fern'}
