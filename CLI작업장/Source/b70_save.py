"""07-0A 공통(읽기 전용): 세이브 리전·엔티티·POI 읽기, 블록 분류.
파일은 열기만 한다. 쓰기 함수 없음.
"""
from pathlib import Path
import struct, zlib, gzip
import numpy as np

WS = Path(__file__).resolve().parents[1]
SAVE = {'마술학원': WS/'입력/건축세이브_20261117/마술학원', '바람': WS/'입력/건축세이브_20261117/바람의 수도원'}
WORLD = WS/'월드/BearTycoon_W07_6000'
def dim(p, kind='region'): return p/'dimensions/minecraft/overworld'/kind

# ---------------- NBT(값만) ----------------
def _nbt(b, p, t):
    if t == 1: return struct.unpack_from('>b', b, p)[0], p+1
    if t == 2: return struct.unpack_from('>h', b, p)[0], p+2
    if t == 3: return struct.unpack_from('>i', b, p)[0], p+4
    if t == 4: return struct.unpack_from('>q', b, p)[0], p+8
    if t == 5: return struct.unpack_from('>f', b, p)[0], p+4
    if t == 6: return struct.unpack_from('>d', b, p)[0], p+8
    if t == 7:
        n = struct.unpack_from('>i', b, p)[0]; p += 4; return bytes(b[p:p+n]), p+n
    if t == 8:
        n = struct.unpack_from('>H', b, p)[0]; p += 2; return bytes(b[p:p+n]).decode('utf-8', 'replace'), p+n
    if t == 9:
        et = b[p]; n = struct.unpack_from('>i', b, p+1)[0]; p += 5; out = []
        for _ in range(n):
            v, p = _nbt(b, p, et); out.append(v)
        return out, p
    if t == 10:
        d = {}
        while True:
            tt = b[p]; p += 1
            if tt == 0: return d, p
            n = struct.unpack_from('>H', b, p)[0]; p += 2
            k = bytes(b[p:p+n]).decode('utf-8', 'replace'); p += n
            d[k], p = _nbt(b, p, tt)
    if t == 11:
        n = struct.unpack_from('>i', b, p)[0]; p += 4
        return np.frombuffer(b, '>i4', n, p).astype(np.int64), p+4*n
    if t == 12:
        n = struct.unpack_from('>i', b, p)[0]; p += 4
        return np.frombuffer(b, '>u8', n, p).astype(np.uint64), p+8*n
    raise ValueError(t)

def parse(b):
    assert b[0] == 10
    n = struct.unpack_from('>H', b, 1)[0]
    return _nbt(b, 3+n, 10)[0]

def chunks(path):
    raw = path.read_bytes()
    for i in range(1024):
        loc = int.from_bytes(raw[i*4:i*4+4], 'big')
        if not loc: continue
        pos = (loc >> 8)*4096
        size = int.from_bytes(raw[pos:pos+4], 'big'); comp = raw[pos+4]
        data = raw[pos+5:pos+4+size]
        if comp == 2: data = zlib.decompress(data)
        elif comp == 1: data = gzip.decompress(data)
        elif comp == 3: pass
        else: raise ValueError(('압축', comp))
        yield i, parse(data)

def unpack(data, n):
    bits = max(4, int(np.ceil(np.log2(n))))
    per = 64//bits; idx = np.arange(4096)
    return ((data[idx//per] >> ((idx % per)*bits).astype(np.uint64)) & np.uint64((1 << bits)-1)).astype(np.int32)

def state_key(p):
    nm = p['Name']
    if ':' not in nm: nm = 'minecraft:'+nm
    pr = p.get('Properties')
    return nm if not pr else nm+'['+','.join(f'{k}={v}' for k, v in sorted(pr.items()))+']'

def short(key): return key.split('[')[0].split(':', 1)[-1]

# ---------------- 분류 ----------------
# 0 공기, 1 자연 지반(돌·흙·모래·광석·얼음), 2 물·용암, 3 자연 식생(풀·꽃·나무 줄기·자연 잎), 9 인공
GROUND = {'stone', 'deepslate', 'dirt', 'grass_block', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mud', 'mycelium', 'sand', 'red_sand',
          'gravel', 'clay', 'bedrock', 'granite', 'diorite', 'andesite', 'tuff', 'calcite', 'smooth_basalt', 'dripstone_block',
          'amethyst_block', 'budding_amethyst', 'moss_block', 'snow_block', 'powder_snow', 'ice', 'packed_ice', 'blue_ice',
          'sandstone', 'red_sandstone', 'terracotta', 'obsidian', 'magma_block', 'sculk', 'suspicious_sand', 'suspicious_gravel',
          'pale_moss_block', 'infested_stone', 'infested_deepslate', 'soul_sand', 'netherrack', 'basalt', 'blackstone'}
FLUID = {'water', 'lava', 'bubble_column'}
PLANT_EXACT = {'short_grass', 'tall_grass', 'grass', 'fern', 'large_fern', 'snow', 'dead_bush', 'cobweb', 'seagrass', 'tall_seagrass',
               'kelp', 'kelp_plant', 'sugar_cane', 'lily_pad', 'vine', 'cave_vines', 'cave_vines_plant', 'sweet_berry_bush', 'bamboo',
               'cactus', 'brown_mushroom', 'red_mushroom', 'brown_mushroom_block', 'red_mushroom_block', 'mushroom_stem',
               'hanging_roots', 'spore_blossom', 'azalea', 'flowering_azalea', 'big_dripleaf', 'big_dripleaf_stem', 'small_dripleaf',
               'mangrove_roots', 'muddy_mangrove_roots', 'bee_nest', 'cocoa', 'pumpkin', 'melon', 'glow_lichen', 'sculk_vein',
               'pointed_dripstone', 'moss_carpet', 'amethyst_cluster', 'large_amethyst_bud', 'medium_amethyst_bud',
               'small_amethyst_bud', 'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'red_tulip', 'orange_tulip',
               'white_tulip', 'pink_tulip', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'sunflower', 'lilac', 'rose_bush',
               'peony', 'pink_petals', 'bush', 'firefly_bush', 'leaf_litter', 'short_dry_grass', 'tall_dry_grass', 'wildflowers',
               'pale_hanging_moss', 'pale_moss_carpet', 'open_eyeblossom', 'closed_eyeblossom', 'frogspawn', 'sea_pickle',
               'torchflower', 'pitcher_plant', 'cactus_flower', 'mangrove_propagule'}

_cache = {}
def cat(key):
    """state key → 분류 번호"""
    r = _cache.get(key)
    if r is not None: return r
    n = short(key); ns = key.split(':', 1)[0] if ':' in key else 'minecraft'
    if ns != 'minecraft': r = 9
    elif n.endswith('air'): r = 0
    elif n in FLUID: r = 2
    elif n in GROUND or n.endswith('_ore') or n.startswith('raw_') and n.endswith('_block') or n.endswith('_terracotta') and 'glazed' not in n: r = 1
    elif n.endswith('_leaves'): r = 9 if 'persistent=true' in key else 3
    elif (n.endswith('_log') or n.endswith('_stem')) and not n.startswith('stripped'): r = 3
    elif n in PLANT_EXACT or n.endswith('coral') or n.endswith('coral_fan') or n.endswith('coral_block') or n.endswith('_sapling'): r = 3
    else: r = 9
    _cache[key] = r
    return r
