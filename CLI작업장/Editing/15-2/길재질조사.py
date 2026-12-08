"""15-2 길 재질 조사(읽기만). 길 기록 셋(14-0 로비 KEEP, 14-2, 15-0 + 15-1 R4끝)을 합친 전역 지도를 만들고,
정본에서 길 칸 윗면 블록과 그 자리 바이옴을 센다. 출력 Editing/15-2/길지도.npz, QA/15-2/길재질조사.json"""
import sys, json, collections
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
OUT = WS/'Editing/15-2'; OUT.mkdir(exist_ok=True); (WS/'QA/15-2').mkdir(exist_ok=True)
N = 6000
SRC = np.zeros((N, N), np.uint8)      # [z,x] 0 없음, 1 로비14-0, 2 바람14-2, 3 큰길15-0, 4 R4끝15-1
RH = np.full((N, N), -999, np.int32)
def put(mask, rh, ox, oz, k):
    zz, xx = np.nonzero(mask)
    X, Z = xx+ox, zz+oz; ok = (X >= 0) & (X < N) & (Z >= 0) & (Z < N)
    SRC[Z[ok], X[ok]] = k
    if rh is not None: RH[Z[ok], X[ok]] = rh[zz[ok], xx[ok]]
a = np.load(WS/'Editing/14-0/길_남김.npz'); b = np.load(WS/'Editing/14-0/길_v2.npz')
ox, oz = a['origin']; put(a['KEEP'], b['RH'], ox, oz, 1)
a = np.load(WS/'Editing/14-2/길칸.npz'); ox, oz = a['origin']; put(a['ROAD'], a['RH'], ox, oz, 2)
a = np.load(WS/'Editing/15-0/길/길칸.npz'); ox, oz = a['origin']; put(a['ROAD'], a['RH'], ox, oz, 3)
TOWN = np.zeros((N, N), np.uint8); zz, xx = np.nonzero(a['TOWN']); TOWN[zz+oz, xx+ox] = a['TOWN'][zz, xx]
a = np.load(WS/'Editing/15-1/R4끝_길칸.npz'); ox, oz = a['origin']; put(a['ROAD'], a['RH'], ox, oz, 4)
print('길 칸', {k: int((SRC == k).sum()) for k in (1, 2, 3, 4)})
SKIP = {'air', 'cave_air', 'void_air', 'snow', 'lantern', 'torch', 'wall_torch'}
def biome_box(X0, Z0, SX, SZ):
    B = np.full((24, SZ//4, SX//4, 4, 4), -1, np.int32)  # 섹션, z4, x4 칸 → (y4,z4,x4) 가 64
    out = np.full((96, SZ//4, SX//4), -1, np.int32)
    for Z in range(Z0, Z0+SZ, 16):
        for X in range(X0, X0+SX, 16):
            f = L.AR/f'r.{X//512}.{Z//512}.mca'; raw = cache.setdefault(f, f.read_bytes())
            p = io.payload(raw, (Z % 512//16)*32+X % 512//16)
            if not p: continue
            cb = io.chunk_biomes(io.parse(p)[1]).reshape(24, 4, 4, 4)   # sec, y4, z4, x4
            out[:, (Z-Z0)//4:(Z-Z0)//4+4, (X-X0)//4:(X-X0)//4+4] = cb.reshape(96, 4, 4)
    return out
cache = {}
stat = collections.Counter(); per_src = collections.Counter(); bio_c = collections.Counter()
TOP = np.full((N, N), -1, np.int32); TY = np.full((N, N), -999, np.int32); BIO = np.full((N, N), -1, np.int16)
T = 128
zs, xs = np.nonzero(SRC)
tiles = sorted({(z//T, x//T) for z, x in zip(zs[::7], xs[::7])} | {(z//T, x//T) for z, x in zip(zs[-1:], xs[-1:])})
tiles = sorted({(z//T, x//T) for z, x in zip(zs, xs)})
for n, (tz, tx) in enumerate(tiles):
    x0, z0 = tx*T, tz*T
    V, (X0, Z0) = L.read_box(x0, z0, x0+T-1, z0+T-1)
    Bm = biome_box(X0, Z0, V.shape[2], V.shape[1])
    nm = io.REG.names
    sk = np.array([n_ in SKIP or n_.endswith(('_leaves', 'grass', 'fern', 'flower', 'tulip', 'poppy', 'dandelion', 'bush', 'carpet')) or n_ in ('short_grass', 'tall_grass', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass', 'tall_dry_grass') for n_ in nm])
    sub = SRC[z0:z0+T, x0:x0+T]
    for z, x in zip(*np.nonzero(sub)):
        Z, X = z0+z, x0+x; c = V[:, Z-Z0, X-X0]; rh = RH[Z, X]
        lo, hi = (max(rh-6, -63), min(rh+8, 318)) if rh > -900 else (-63, 318)
        y = None
        for yy in range(hi, lo-1, -1):
            if not sk[c[yy+64]]: y = yy; break
        if y is None: stat['못찾음'] += 1; continue
        TOP[Z, X] = c[y+64]; TY[Z, X] = y
        bi = Bm[(y+64)//4, (Z-Z0)//4, (X-X0)//4]; BIO[Z, X] = bi
        name = nm[c[y+64]]; bn = io.BIO.names[bi] if bi >= 0 else '?'
        stat[name] += 1; per_src[(int(SRC[Z, X]), name)] += 1; bio_c[bn] += 1
    if n % 50 == 0: print(n, len(tiles), flush=True)
np.savez_compressed(OUT/'길지도.npz', SRC=SRC, RH=RH, TOP=TOP, TY=TY, BIO=BIO, TOWN=TOWN)
json.dump(dict(재질=stat.most_common(), 바이옴=bio_c.most_common(), 묶음별=[[k[0], k[1], v] for k, v in per_src.most_common()],
               블록이름=io.REG.keys, 바이옴이름=io.BIO.names), open(WS/'QA/15-2/길재질조사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print(stat.most_common(40)); print(bio_c.most_common(40))
