"""쌍둥이산 적용 전 조사: 바뀔 상자 안 열마다 실제 윗면 G, 인공 열, 나무 줄기 열, 물 열을 잼 → Editing/15-0/쌍둥이_조사.npz"""
import sys
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
d = np.load(WS/'Editing/15-0/쌍둥이_Hn.npz', allow_pickle=True)
H = d['H']; Hn = d['Hn']; x0, z0 = [int(v) for v in d['origin']]
SZ, SX = H.shape
G = np.full((SZ, SX), -999, np.int16); ART = np.zeros((SZ, SX), bool); LOG = np.zeros((SZ, SX), bool); WAT = np.zeros((SZ, SX), bool)
for tz in range(z0, z0 + SZ, 256):
    for tx in range(x0, x0 + SX, 256):
        bx1, bz1 = min(tx + 255, x0 + SX - 1), min(tz + 255, z0 + SZ - 1)
        sub = Hn[tz - z0:bz1 - z0 + 1, tx - x0:bx1 - x0 + 1] != H[tz - z0:bz1 - z0 + 1, tx - x0:bx1 - x0 + 1]
        V, (X0, Z0) = L.read_box(tx, tz, bx1, bz1)
        N = io.REG.names; nm = [n.split('[')[0].split(':')[-1] for n in N]
        lut = lambda f: np.array([bool(f(n)) for n in nm])
        nat = lut(lambda n: n in ('grass_block', 'dirt', 'coarse_dirt', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'tuff', 'mud', 'moss_block', 'podzol', 'rooted_dirt', 'cobblestone', 'mossy_cobblestone', 'clay', 'sand', 'deepslate', 'calcite', 'packed_mud', 'snow_block', 'powder_snow') or n.endswith('_ore'))
        air = lut(lambda n: n in ('air', 'cave_air')); wat = lut(lambda n: n in ('water', 'bubble_column'))
        soft = lut(lambda n: n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'moss_carpet', 'wildflowers', 'dandelion', 'poppy', 'snow', 'sweet_berry_bush', 'pink_petals', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'seagrass', 'tall_seagrass', 'vine', 'glow_lichen', 'brown_mushroom', 'red_mushroom', 'pumpkin', 'dead_bush', 'kelp', 'kelp_plant', 'lily_pad', 'sugar_cane') or n.endswith(('tulip', '_sapling', '_leaves')))
        log = lut(lambda n: n.endswith(('_log', '_wood')))
        oz, ox = tz - Z0, tx - X0
        Vs = V[:, oz:oz + bz1 - tz + 1, ox:ox + bx1 - tx + 1]
        S = nat[Vs]; g = (Vs.shape[0] - 1 - np.argmax(S[::-1], 0)).astype(int)
        ok = ~(nat | air | wat | soft | log)[Vs]; ok[:64 + 55] = False
        sl = (slice(tz - z0, bz1 - z0 + 1), slice(tx - x0, bx1 - x0 + 1))
        G[sl] = g - 64; ART[sl] = ok.any(0)
        yy = np.arange(384)[:, None, None]
        LOG[sl] = (log[Vs] & (yy > g[None]) & (yy <= g[None] + 4)).any(0)
        WAT[sl] = wat[Vs][np.clip(g + 1, 0, 383), np.arange(Vs.shape[1])[:, None], np.arange(Vs.shape[2])[None]]
        print('타일', tx, tz, '바뀔열', int(sub.sum()), flush=True)
np.savez_compressed(WS/'Editing/15-0/쌍둥이_조사.npz', G=G, ART=ART, LOG=LOG, WAT=WAT)
ch = Hn != H
print('G=H 비율(바뀔열)', float((G[ch] == H[ch]).mean()), '인공열(바뀔열)', int((ART & ch).sum()), '줄기열(바뀔열)', int((LOG & ch).sum()), '물열(바뀔열)', int((WAT & ch).sum()))
print('G-H 분포', np.unique(np.clip(G[ch] - H[ch], -5, 5), return_counts=True))
