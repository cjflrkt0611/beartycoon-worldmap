"""15-2 시안 A(읽기만): 정본·길 전 백업을 타일로 읽어 길 둘레 땅 높이 지도(지금 H, 전 HB), 바뀐 열 CHG, 맨 위 블록 TOPC 를 모은다.
땅 = 풀·물·잎·통나무 뺀 가장 위 블록 (15-1 검토_길 수집.py 와 같은 정의). 세계에 쓰지 않는다.
python -I -X utf8 scan.py"""
import sys, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
OUT = WS/'Editing/15-2/시안'
BK = WS/'백업/15-0/길_전/region'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
def read_box2(x0, z0, x1, z1, base):
    X0, Z0 = x0//16*16, z0//16*16; X1, Z1 = x1//16*16+16, z1//16*16+16
    V = np.full((384, Z1-Z0, X1-X0), io.AIR, np.int32); cache = {}
    for Z in range(Z0, Z1, 16):
        for X in range(X0, X1, 16):
            nm = f'r.{X//512}.{Z//512}.mca'; f = base/nm
            if not f.exists(): f = L.AR/nm
            if f not in cache: cache[f] = f.read_bytes()
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if p: V[:, Z-Z0:Z-Z0+16, X-X0:X-X0+16] = io.chunk_volume(io.parse(p)[1])
    return V, (X0, Z0)
C = np.load(WS/'Editing/15-0/길/길칸.npz')
OX, OZ = [int(v) for v in C['origin']]; ROAD = C['ROAD']; SZ, SX = ROAD.shape
OPEN = set('air cave_air void_air light short_grass tall_grass fern large_fern bush snow leaf_litter wildflowers firefly_bush dandelion poppy cornflower oxeye_daisy azure_bluet '
           'pink_petals short_dry_grass tall_dry_grass sweet_berry_bush dead_bush moss_carpet allium lily_of_the_valley red_mushroom brown_mushroom vine glow_lichen '
           'pale_moss_carpet cactus_flower red_tulip orange_tulip white_tulip pink_tulip blue_orchid sunflower lilac rose_bush peony open_eyeblossom closed_eyeblossom '
           'torchflower torch wall_torch soul_torch redstone_torch hanging_roots spore_blossom cobweb sugar_cane pitcher_plant big_dripleaf_stem small_dripleaf'.split())
FLU = set('water lava bubble_column kelp kelp_plant seagrass tall_seagrass'.split())
def ground(Vx):
    N = io.REG.names
    op = np.array([n in OPEN or n.endswith(('_carpet', '_sapling', '_button', '_pressure_plate')) for n in N])
    fl = np.array([n in FLU for n in N]); lf = np.array([n.endswith('_leaves') for n in N])
    lg = np.array([n.endswith(('_log', '_wood')) and not n.startswith('stripped') for n in N])
    s = ~op[Vx] & ~fl[Vx] & ~lf[Vx] & ~lg[Vx]
    g = 383-np.argmax(s[::-1], 0); g[~s.any(0)] = 0
    return g
dout = nd.distance_transform_edt(~ROAD)
T = 256
need = dout <= 14
TILES = [(x, z) for z in range(OZ, OZ+SZ, T) for x in range(OX, OX+SX, T) if need[z-OZ:z-OZ+T, x-OX:x-OX+T].any()]
log('타일', len(TILES))
H = np.full((SZ, SX), -999, np.int16); HB = np.full((SZ, SX), -999, np.int16); CHG = np.zeros((SZ, SX), bool); TOPC = np.zeros((SZ, SX), np.int32)
for ti, (tx, tz) in enumerate(TILES):
    x1, z1 = min(OX+SX, tx+T)-1, min(OZ+SZ, tz+T)-1
    V, (vx, vz) = L.read_box(tx, tz, x1, z1)
    VB, _ = read_box2(tx, tz, x1, z1, BK)
    g = ground(V); gb = ground(VB)
    a, b = tz-vz, tx-vx; h, w = z1-tz+1, x1-tx+1
    sl = (slice(tz-OZ, tz-OZ+h), slice(tx-OX, tx-OX+w)); ll = (slice(a, a+h), slice(b, b+w))
    H[sl] = (g-64)[ll]; HB[sl] = (gb-64)[ll]; CHG[sl] = (V != VB).any(0)[ll]
    TOPC[sl] = np.take_along_axis(V, g[None], 0)[0][ll]
    del V, VB
    if ti % 10 == 0: log('타일', ti, tx, tz)
np.savez_compressed(OUT/'scan.npz', H=H, HB=HB, CHG=CHG, TOPC=TOPC, keys=np.array(io.REG.keys))
log('끝')
