"""15-0 6번 사막 조사(읽기만): 정본에서 열마다 윗면 높이 G, 윗면 블록, 윗면 바이옴, 인공 열, 물 → Editing/15-0/사막_지도.npz
실행: python -I -X utf8 Editing/15-0/사막_지도.py x0 z0 x1 z1"""
import sys
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
x0, z0, x1, z1 = [int(v) // 16 * 16 for v in sys.argv[1:5]]; x1 += 16; z1 += 16
SZ, SX = z1 - z0, x1 - x0
G = np.full((SZ, SX), -999, np.int16); T = np.zeros((SZ, SX), np.int32); B = np.full((SZ, SX), -1, np.int32)
ART = np.zeros((SZ, SX), bool); W = np.zeros((SZ, SX), bool)
NAT = ('grass_block', 'dirt', 'coarse_dirt', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'tuff', 'mud', 'moss_block', 'podzol', 'rooted_dirt', 'cobblestone', 'clay', 'sand', 'red_sand', 'sandstone', 'red_sandstone', 'deepslate', 'calcite', 'packed_mud', 'snow_block', 'dirt_path')
PL = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'dead_bush', 'cactus', 'short_dry_grass', 'tall_dry_grass', 'dandelion', 'poppy', 'wildflowers', 'snow', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'sugar_cane', 'cactus_flower', 'lily_pad')
cache = {}
for Z in range(z0, z1, 16):
    for X in range(x0, x1, 16):
        f = L.AR/f'r.{X // 512}.{Z // 512}.mca'
        if not f.exists(): continue
        if f not in cache: cache.clear(); cache[f] = f.read_bytes()
        p = io.payload(cache[f], (Z % 512 // 16) * 32 + X % 512 // 16)
        if not p: continue
        root = io.parse(p)[1]; v = io.chunk_volume(root); bio = io.chunk_biomes(root)
        nm = [n.split('[')[0].split(':')[-1] for n in io.REG.names]
        nat = np.array([n in NAT or n.endswith(('terracotta', '_ore')) and 'glazed' not in n for n in nm])
        oth = np.array([n in ('air', 'cave_air', 'water', 'lava', 'bubble_column') or n in PL or n.endswith(('_leaves', '_log', '_wood', '_sapling', 'tulip')) for n in nm])
        wat = np.array([n == 'water' for n in nm])
        S = nat[v]; g = 383 - np.argmax(S[::-1], 0)
        sl = (slice(Z - z0, Z - z0 + 16), slice(X - x0, X - x0 + 16))
        G[sl] = g - 64; T[sl] = np.take_along_axis(v, g[None], 0)[0]
        a = ~(nat | oth)[v]; a[:64 + 50] = False; ART[sl] = a.any(0)
        W[sl] = np.take_along_axis(wat[v], np.clip(g + 1, 0, 383)[None], 0)[0]
        zi, xi = np.mgrid[0:16, 0:16]
        B[sl] = bio[g // 16, (((g % 16) // 4) << 4) | ((zi // 4) << 2) | (xi // 4)]
    print('줄', Z, flush=True)
np.savez_compressed(WS/'Editing/15-0/사막_지도.npz', G=G, T=T, B=B, ART=ART, W=W, origin=(x0, z0),
                    keys=np.array(io.REG.names), bkeys=np.array(io.BIO.names))
