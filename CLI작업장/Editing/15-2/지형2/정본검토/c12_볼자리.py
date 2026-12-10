"""15-2 엘프 고리 정본 검토 12 (읽기만): 시야가 트인 투어 자리 찾기 — 고리 안 들→북동 테, 폭포 못가→318° 안부."""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
H = Path(__file__).parent
D = np.load(WS/'Editing/15-2/지형2/엘프/설계.npz'); G = D['G']; BX0, BZ0 = [int(v) for v in D['origin']]; SZ, SX = G.shape
S = np.load(H/'c6_겉면.npz'); SY1, SI1 = S['SY1'].astype(int), S['SI1']; NM = [str(n).split(':')[-1] for n in S['names']]
C1 = np.load(H/'c1_열.npz'); TA = C1['TA']; RX0, RZ0 = [int(v) for v in C1['origin']]
GA = G.copy(); ox = RX0-BX0; GA[:, ox:ox+1024] = TA[BZ0-RZ0:BZ0-RZ0+SZ]
CX, CZ = 960, 2880
ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]; RR = np.hypot(XX-CX, ZZ-CZ); TH = np.degrees(np.arctan2(ZZ-CZ, XX-CX)) % 360
isw = np.array([n == 'water' for n in NM])[SI1]; isleaf = np.array([n.endswith('_leaves') for n in NM])[SI1]
def vis(p, q, eyeh=1.6):
    (x0, y0, z0), (x1, y1, z1) = p, q; n = int(math.hypot(x1-x0, z1-z0)/1.0)
    for i in range(2, n-2):
        t = i/n; x, z, y = x0+(x1-x0)*t, z0+(z1-z0)*t, y0+eyeh+(y1+1-(y0+eyeh))*t
        if SY1[int(z)-BZ0, int(x)-BX0] >= y: return False
    return True
def crest(a):
    r = np.radians(a); rs = np.arange(150, 421); xs = (CX+rs*np.cos(r)).astype(int); zs = (CZ+rs*np.sin(r)).astype(int)
    h = nd.median_filter(GA, 5)[zs-BZ0, xs-BX0]; i = int(np.argmax(h)); return int(xs[i]), int(h[i]), int(zs[i])
NE = [crest(a) for a in range(296, 346, 4)]
open_ = (SY1 == GA) & ~isw & ~isleaf
best = []
cand = open_ & (RR < 230) & (RR > 40)
zs, xs = np.nonzero(cand); rng = np.random.default_rng(0); idx = rng.choice(len(zs), min(6000, len(zs)), replace=False)
for i in idx:
    x, z = int(xs[i]+BX0), int(zs[i]+BZ0); y = int(GA[z-BZ0, x-BX0])+1
    sc = sum(vis((x+.5, y, z+.5), (cx+.5, cy, cz+.5)) for cx, cy, cz in NE)
    best.append((sc, -abs(RR[z-BZ0, x-BX0]-150), x, y, z))
best.sort(reverse=True)
out = dict(북동마루점=NE, 고리안_후보=[dict(보임=b[0], 전체=len(NE), x=b[2], y=b[3], z=b[4], r=round(float(RR[b[4]-BZ0, b[2]-BX0]), 1), 각=round(float(TH[b[4]-BZ0, b[2]-BX0]), 1)) for b in best[:6]])
# 폭포 윗못 물(겉면 물, Y128–135, 폭포 상자) 가에서 318° 안부 마루 보기
sad = crest(318)
pw = isw & (SY1 >= 128) & (SY1 <= 135) & (XX >= 1271) & (XX <= 1350) & (ZZ >= 2791) & (ZZ <= 2854)
bank = open_ & nd.binary_dilation(pw, np.ones((5, 5), bool)) & ~pw & (GA >= 134)
zs, xs = np.nonzero(bank); bb = []
for z_, x_ in zip(zs, xs):
    x, z = int(x_+BX0), int(z_+BZ0); y = int(GA[z_, x_])+1
    v = vis((x+.5, y, z+.5), (sad[0]+.5, sad[1], sad[2]+.5))
    bb.append((v, -math.hypot(x-sad[0], z-sad[2]), x, y, z))
bb.sort(reverse=True)
out['안부318_마루'] = sad; out['못물_겉면칸'] = int(pw.sum()); out['못물_높이'] = sorted(set(SY1[pw].tolist()))
out['못가_후보'] = [dict(안부보임=b[0], 거리=round(-b[1], 1), x=b[2], y=b[3], z=b[4]) for b in bb[:5]]
for c in out['고리안_후보'][:1]+out['못가_후보'][:1]:
    x, y, z = c['x'], c['y'], c['z']
    V, (X0, Z0) = L.read_box(x, z, x, z); col = V[:, z-Z0, x-X0]
    c['발밑'] = io.REG.names[col[y-1+64]]; c['위2칸'] = [io.REG.names[col[y+64]], io.REG.names[col[y+65]]]
    raw = (L.AR/f'r.{x//512}.{z//512}.mca').read_bytes(); root = io.parse(io.payload(raw, (z % 512//16)*32+x % 512//16))[1]
    b = io.chunk_biomes(root); c['바이옴'] = io.BIO.names[b[(y+64)//16, ((y % 16)//4 << 4) | ((z % 16)//4 << 2) | ((x % 16)//4)]]
c = out['고리안_후보'][0]; tx, ty, tz = crest(318)
c['yaw'] = round(math.degrees(math.atan2(-(tx-c['x']), tz-c['z'])), 1)
m = out['못가_후보'][0]; m['yaw'] = round(math.degrees(math.atan2(-(sad[0]-m['x']), sad[2]-m['z'])), 1)
m['pitch'] = round(math.degrees(math.atan2(m['y']+1.6-sad[1], math.hypot(sad[0]-m['x'], sad[2]-m['z']))), 1)
json.dump(out, open(H/'c12_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
