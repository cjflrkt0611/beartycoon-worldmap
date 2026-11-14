import os, sys, numpy as np
from multiprocessing import Pool
B = r"C:\Users\처리\Desktop\베어타이쿤 월드맵"
sys.path.insert(0, os.path.join(B, "CLI작업장", "Source"))
import b31_io as io
WS = os.path.join(B, "CLI작업장", "월드", "BearTycoon_W07_6000", "dimensions", "minecraft", "overworld", "region")
OR = os.path.join(B, "통합월드_W07", "Minecraft", "BearTycoon_W07_6000", "dimensions", "minecraft", "overworld", "region")
D = os.path.dirname(os.path.abspath(__file__))
# (base temperature, has_precipitation)
T = {'snowy_plains': (0.0, 1), 'ice_spikes': (0.0, 1), 'snowy_taiga': (-0.5, 1), 'snowy_slopes': (-0.3, 1), 'frozen_peaks': (-0.7, 1),
     'jagged_peaks': (-0.7, 1), 'grove': (-0.2, 1), 'frozen_river': (0.0, 1), 'snowy_beach': (0.05, 1), 'frozen_ocean': (0.0, 1),
     'deep_frozen_ocean': (0.5, 1), 'taiga': (0.25, 1), 'old_growth_pine_taiga': (0.3, 1), 'old_growth_spruce_taiga': (0.25, 1),
     'windswept_hills': (0.2, 1), 'windswept_gravelly_hills': (0.2, 1), 'windswept_forest': (0.2, 1), 'stony_shore': (0.2, 1),
     'meadow': (0.5, 1), 'cherry_grove': (0.5, 1), 'forest': (0.7, 1), 'birch_forest': (0.6, 1), 'old_growth_birch_forest': (0.6, 1),
     'dark_forest': (0.7, 1), 'pale_garden': (0.7, 1), 'flower_forest': (0.7, 1), 'plains': (0.8, 1), 'sunflower_plains': (0.8, 1),
     'swamp': (0.8, 1), 'mangrove_swamp': (0.8, 1), 'river': (0.5, 1), 'beach': (0.8, 1), 'ocean': (0.5, 1), 'deep_ocean': (0.5, 1),
     'cold_ocean': (0.5, 1), 'deep_cold_ocean': (0.5, 1), 'lukewarm_ocean': (0.5, 1), 'deep_lukewarm_ocean': (0.5, 1), 'warm_ocean': (0.5, 1),
     'desert': (2.0, 0), 'badlands': (2.0, 0), 'eroded_badlands': (2.0, 0), 'wooded_badlands': (2.0, 0), 'savanna': (2.0, 0),
     'savanna_plateau': (2.0, 0), 'windswept_savanna': (2.0, 0), 'jungle': (0.95, 1), 'sparse_jungle': (0.95, 1), 'bamboo_jungle': (0.95, 1),
     'stony_peaks': (1.0, 1), 'dripstone_caves': (0.8, 1), 'lush_caves': (0.5, 1), 'deep_dark': (0.8, 1), 'mushroom_fields': (0.9, 1),
     'maple': (0.7, 1), 'copper': (0.7, 1), 'amber': (0.7, 1), 'russet': (0.7, 1), 'olive': (0.7, 1), 'old_lakebed': (0.7, 1)}
SNOW = {'snow', 'snow_block', 'powder_snow'}
ICE = {'ice', 'packed_ice', 'blue_ice'}
AIR = {'air', 'cave_air', 'void_air'}
unknown = set()
def tinfo(bname):
    n = bname.split(':')[-1]
    if n not in T: unknown.add(n); return (0.5, 1)
    return T[n]
def precip(base, has, y, margin):
    # returns 0 none, 1 rain, 2 snow; margin shifts y for the +-8 block temperature noise
    if not has: return 0
    t = base - max(0, y + margin - 80) * 0.05 / 40 if y + margin > 80 else base
    return 2 if t < 0.15 else 1
def work(args):
    base, rx, rz = args
    f = os.path.join(base, f"r.{rx}.{rz}.mca")
    out = np.zeros((512, 512), np.uint8)  # 1 snow-surface under rain(sure) 2 snow under rain(edge) 3 exposed ground under snow 4 water under snow(freezes) 5 snow surface under snow(ok)
    if not os.path.exists(f): return rx, rz, out, set()
    raw = open(f, 'rb').read()
    for i in range(1024):
        try: _, r = io.parse(io.payload(raw, i))
        except Exception: continue
        v = io.chunk_volume(r); bio = io.chunk_biomes(r)
        u = np.unique(v); nm = {k: io.REG.names[k] for k in u}
        isair = np.isin(v, [k for k in u if nm[k] in AIR])
        has = ~isair; top = 383 - np.argmax(has[::-1], 0)
        cx, cz = i % 32, i // 32
        for lz in range(16):
            for lx in range(16):
                if not has[:, lz, lx].any(): continue
                y = top[lz, lx]; n = nm[v[y, lz, lx]]
                if 'leaves' in n or n.endswith('_log'): continue
                ys = y + 1 - 64  # world y of the air block above
                sec = (y + 1) // 16; cell = (((y + 1) % 16) // 4 << 4) | (lz // 4 << 2) | (lx // 4)
                if sec > 23: sec, cell = 23, (3 << 4) | (lz // 4 << 2) | (lx // 4)
                b = bio[sec, cell]
                if b < 0: continue
                bt, hp = tinfo(io.BIO.names[b])
                p_lo, p_hi = precip(bt, hp, ys, -8), precip(bt, hp, ys, 8)
                o = 0
                if n in SNOW:
                    if p_lo == 1 and p_hi == 1: o = 1
                    elif 1 in (p_lo, p_hi): o = 2
                    elif p_lo == 2: o = 5
                elif n == 'water':
                    if p_lo == 2 and p_hi == 2: o = 4
                elif n not in ICE and p_lo == 2 and p_hi == 2 and n in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite', 'gravel', 'cobblestone', 'moss_block', 'mud', 'sand', 'rooted_dirt', 'dirt_path', 'short_grass', 'fern', 'tall_grass', 'large_fern'):
                    o = 3
                out[cz*16 + lz, cx*16 + lx] = o
    return rx, rz, out, unknown
if __name__ == '__main__':
    tag = sys.argv[1]; base = WS if tag == 'ws' else OR
    regs = [(base, x, z) for x in range(12) for z in range(5)]
    M = np.zeros((2560, 6144), np.uint8); unk = set()
    with Pool(8) as p:
        for rx, rz, o, u in p.imap_unordered(work, regs):
            M[rz*512:rz*512+512, rx*512:rx*512+512] = o; unk |= u
    np.save(os.path.join(D, f'snowrain_{tag}.npy'), M)
    print(tag, {k: int((M == k).sum()) for k in range(1, 6)}, 'unknown biomes', unk)
