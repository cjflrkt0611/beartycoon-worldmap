import os, sys, numpy as np
from PIL import Image, ImageDraw
B = os.path.join(os.path.expanduser('~'), 'Desktop', '베어타이쿤 월드맵'); C = os.path.join(B, 'CLI작업장')
sys.path.insert(0, os.path.join(C, 'Source'))
import b31_io as io
D = os.path.dirname(os.path.abspath(__file__))
BK = os.path.join(C, '백업', '05-0시험')
R = os.path.join(C, '월드', 'BearTycoon_W07_6000', 'dimensions', 'minecraft', 'overworld', 'region')
x0, x1, z0, z1 = map(int, sys.argv[1:5]); tag = sys.argv[5]
def src_for(f, which):
    if which == 'bk' and os.path.exists(os.path.join(BK, f)): return os.path.join(BK, f)
    return os.path.join(R, f)
COL = {'grass_block': (95, 160, 70), 'coarse_dirt': (120, 85, 55), 'dirt': (140, 100, 65), 'podzol': (95, 65, 35), 'rooted_dirt': (150, 110, 80),
       'moss_block': (60, 120, 40), 'sand': (220, 205, 150), 'red_sand': (200, 110, 50), 'gravel': (135, 130, 125), 'stone': (120, 120, 120),
       'andesite': (150, 150, 150), 'snow_block': (245, 248, 255), 'mud': (70, 60, 55), 'mycelium': (120, 100, 120), 'terracotta': (160, 90, 60),
       'packed_mud': (150, 115, 85), 'calcite': (220, 220, 215), 'tuff': (100, 105, 95), 'diorite': (200, 200, 200), 'granite': (160, 110, 90)}
PL = {'short_grass': (40, 200, 40), 'tall_grass': (40, 200, 40), 'fern': (0, 140, 90), 'large_fern': (0, 140, 90), 'bush': (30, 110, 30),
      'short_dry_grass': (200, 180, 90), 'tall_dry_grass': (200, 180, 90), 'leaf_litter': (180, 120, 50), 'pink_petals': (240, 140, 200),
      'wildflowers': (250, 230, 80), 'snow': (255, 255, 255), 'moss_carpet': (60, 140, 40), 'dead_bush': (150, 110, 60)}
def scan(which):
    H, Wd = z1 - z0, x1 - x0
    gnd = np.zeros((H, Wd, 3), np.uint8); pl = np.zeros((H, Wd, 3), np.uint8); names = {}
    bio = np.zeros((H, Wd), np.int32)
    cache = {}
    for cx in range(x0 >> 4, ((x1 - 1) >> 4) + 1):
        for cz in range(z0 >> 4, ((z1 - 1) >> 4) + 1):
            f = f'r.{cx >> 5}.{cz >> 5}.mca'; p = src_for(f, which)
            if p not in cache: cache[p] = open(p, 'rb').read()
            _, r = io.parse(io.payload(cache[p], (cz & 31) * 32 + (cx & 31))); v = io.chunk_volume(r); bb = io.chunk_biomes(r)
            nm = np.array(io.REG.names, object)
            for lz in range(16):
                for lx in range(16):
                    X, Zz = cx * 16 + lx, cz * 16 + lz
                    if not (x0 <= X < x1 and z0 <= Zz < z1): continue
                    col = v[:, lz, lx]
                    ys = np.nonzero(col)[0]
                    plant = None; g = None; gy = 0
                    for y in ys[::-1]:
                        n = nm[col[y]]
                        if n in ('air', 'cave_air') or 'leaves' in n or n.endswith('_log') or n.endswith('_wood') or 'vine' in n: continue
                        if n in PL or 'flower' in n or n in ('poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'lily_of_the_valley'):
                            plant = n; continue
                        g = n; gy = y; break
                    a, b = Zz - z0, X - x0
                    gnd[a, b] = COL.get(g, (255, 0, 255) if g not in ('water',) else (50, 90, 200))
                    names[g] = names.get(g, 0) + 1
                    if plant: pl[a, b] = PL.get(plant, (255, 80, 80))
                    y4 = (gy - 0) >> 2
                    y4 = min(max(y4, 0), 95) >> 2 if False else min(max(gy >> 2, 0), 95)
                    bio[a, b] = bb[min(y4 // 4, 23)][((lz >> 2) << 2) | (lx >> 2)] if False else bb[min(gy // 16, 23), (((gy % 16) >> 2) << 4) | ((lz >> 2) << 2) | (lx >> 2)]
    return gnd, pl, bio, names
A = scan('bk'); Bn = scan('now')
print('before', sorted(A[3].items(), key=lambda t: -t[1])[:10]); print('after', sorted(Bn[3].items(), key=lambda t: -t[1])[:10])
pal = {}
def biocol(b):
    out = np.zeros(b.shape + (3,), np.uint8)
    for k in np.unique(b):
        rng = np.random.RandomState(abs(hash(io.BIO.names[k])) % 2**31); c = rng.randint(40, 255, 3)
        pal[io.BIO.names[k]] = c; out[b == k] = c
    return out
def comb(g, p):
    m = p.any(-1, keepdims=True); return np.where(m, (0.45 * g + 0.55 * p).astype(np.uint8), g)
rows = [(Image.fromarray(A[0]), Image.fromarray(Bn[0])), (Image.fromarray(comb(A[0], A[1])), Image.fromarray(comb(Bn[0], Bn[1]))), (Image.fromarray(biocol(A[2])), Image.fromarray(biocol(Bn[2])))]
w, h = rows[0][0].size; sc = 2 if w < 400 else 1
o = Image.new('RGB', (w * 2 * sc + 6, (h * sc + 6) * 3 + 60), (255, 255, 255))
for i, (a, b) in enumerate(rows):
    o.paste(a.resize((w * sc, h * sc), Image.NEAREST), (0, i * (h * sc + 6))); o.paste(b.resize((w * sc, h * sc), Image.NEAREST), (w * sc + 6, i * (h * sc + 6)))
dr = ImageDraw.Draw(o); dr.text((4, 4), f'BEFORE  X{x0}-{x1} Z{z0}-{z1}', fill=(255, 0, 0)); dr.text((w * sc + 10, 4), 'AFTER 05-0A', fill=(255, 0, 0))
yy = (h * sc + 6) * 3 + 2; xx = 4
for k, c in pal.items():
    dr.rectangle([xx, yy, xx + 10, yy + 10], fill=tuple(int(t) for t in c)); dr.text((xx + 13, yy), k, fill=(0, 0, 0)); xx += 13 + 7 * len(k) + 10
    if xx > o.width - 120: xx = 4; yy += 14
o.save(os.path.join(D, f'b6_ground_{tag}.png'))
def cov(r):
    g, p = r[0], r[1]
    land = ~((g == np.array([50, 90, 200], np.uint8)).all(-1))
    grass = (g == np.array(COL['grass_block'], np.uint8)).all(-1)
    has = p.any(-1)
    return round(100 * (has & land).sum() / land.sum(), 1), int((grass & ~has).sum())
print('덮개%·맨잔디 전', cov(A), '후', cov(Bn))
