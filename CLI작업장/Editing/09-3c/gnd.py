"""지면 칸 검사: gnd.py <전 사본> <후 사본> <설계도 stem> <표지 x y z> <R> <m>
설계도 지면 칸(생성기 ground_mask와 같은 규칙)의 세계 자리를 구해 전·후·설계도 블록을 비교한다.
빼기 판정: 지면 칸 자리 전≠후 = 0 이어야 함. 넣기 판정: 후 == 설계도 블록(이름) 비율."""
import sys, os, gzip, struct
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); import b31_io as io
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\09-3c_시험'); import blk
from collections import Counter
Q = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\09-3c'
SCH = Path(os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics'))
A, B, stem = sys.argv[1], sys.argv[2], sys.argv[3]; Ax, Ay, Az, R, m = map(int, sys.argv[4:9])
def varints(b):
    a = np.frombuffer(b, np.uint8); end = (a & 0x80) == 0
    gid = np.r_[0, np.cumsum(end)[:-1]]; start = np.r_[0, np.nonzero(end)[0][:-1] + 1]; posin = np.arange(len(a)) - start[gid]
    return np.bincount(gid, weights=((a & 0x7f).astype(np.float64) * (2.0 ** (7 * posin))), minlength=int(end.sum())).astype(np.int64)
_, r = io.parse(gzip.decompress((SCH / f'{stem}.schem').read_bytes()))
if 'Schematic' in r: r = r['Schematic'][1]
W, H, L = io.gint(r, 'Width'), io.gint(r, 'Height'), io.gint(r, 'Length'); off = struct.unpack('>3i', r['Offset'][1])
pal = {io.gint(r['Palette'][1], k): k for k in r['Palette'][1]}; keys = [pal[i] for i in range(max(pal) + 1)]
V = varints(r['BlockData'][1])[:W * H * L].reshape(H, L, W).astype(np.int32)
ax, ay, az = -off[0], -off[1], L - 1
NATG = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mycelium', 'moss_block', 'pale_moss_block', 'sand', 'red_sand', 'gravel', 'clay', 'mud',
        'muddy_mangrove_roots', 'stone', 'andesite', 'diorite', 'granite', 'tuff', 'deepslate', 'calcite', 'water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant',
        'snow_block', 'powder_snow', 'suspicious_sand', 'suspicious_gravel'}
GPLANT = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'bush', 'firefly_bush', 'short_dry_grass', 'tall_dry_grass', 'leaf_litter', 'snow', 'lily_pad',
          'sugar_cane', 'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'oxeye_daisy', 'cornflower',
          'lily_of_the_valley', 'sunflower', 'lilac', 'rose_bush', 'peony', 'pink_petals', 'wildflowers', 'moss_carpet', 'sweet_berry_bush'}
base = np.array([k.split('[')[0].replace('minecraft:', '') for k in keys])
nat = np.isin(base, list(NATG))[V]; pl = np.isin(base, list(GPLANT))[V]
yy = np.arange(H)[:, None, None]; cand = nat & (yy <= ay - 1)
lab, nl = nd.label(cand)
ids = set(np.unique(np.r_[lab[0].ravel(), lab[:, 0, :].ravel(), lab[:, -1, :].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()]).tolist()) - {0}
Gm = np.isin(lab, list(ids)); above = np.zeros_like(Gm); above[1:] = Gm[:-1]; Gm = Gm | (pl & above)
def rot(x, z, R): return [(x, z), (-z, x), (-x, -z), (z, -x)][R % 4]
ys, zs, xs = np.nonzero(Gm)
wx, wz = [], []
for x, z in zip(xs, zs):
    p = rot(-(x - ax) if m else (x - ax), z - az, R); wx.append(Ax + p[0]); wz.append(Az + p[1])
wx = np.array(wx); wz = np.array(wz); wy = ys - ay + Ay
X1, X2, Z1, Z2, Y1, Y2 = wx.min(), wx.max(), wz.min(), wz.max(), wy.min(), wy.max()
a = blk.box(os.path.join(Q, A, 'r.6.6.mca'), X1, Y1, Z1, X2, Y2, Z2); b = blk.box(os.path.join(Q, B, 'r.6.6.mca'), X1, Y1, Z1, X2, Y2, Z2)
va = a[wy - Y1, wz - Z1, wx - X1]; vb = b[wy - Y1, wz - Z1, wx - X1]
nm = lambda i: blk.name(int(i)).split('[')[0]
print(f'지면 칸 {len(xs)}, 세계 범위 x{X1}..{X2} y{Y1}..{Y2} z{Z1}..{Z2}')
ch = va != vb
print('지면 칸 자리 전≠후:', int(ch.sum()), Counter((nm(p), nm(q)) for p, q in zip(va[ch], vb[ch])).most_common(8))
sch = base[V[ys, zs, xs]]
same = np.array([nm(q) == s for q, s in zip(vb, sch)])
print('후 == 설계도 지면 블록 이름:', int(same.sum()), '/', len(sch), Counter((s, nm(q)) for q, s, ok in zip(vb, sch, same) if not ok).most_common(6))
print('설계도 지면 재질:', Counter(sch.tolist()).most_common(6))
bad = [(int(wx[i]), int(wy[i]), int(wz[i]), sch[i], nm(vb[i]), nm(va[i])) for i in range(len(sch)) if not same[i]]
print('안 맞은 칸 y 분포:', Counter(b_[1] for b_ in bad).most_common(5), '예:', bad[:6])
# 설계도에서 그 칸 위·아래
lk = {(int(wx[i]), int(wy[i]), int(wz[i])): i for i in range(len(sch))}
und = Counter()
for (x, y, z, s, q, p) in bad:
    j = lk.get((x, y - 1, z)); und[('아래 설계도', sch[j] if j is not None else '지면 아님')] += 1
print(und.most_common(5))
