"""15-2 엘프 고리 정본 검토 13 (읽기만): 318° 안부와 폭포 윗못을 함께 보는 자리, 고리 안 들에서 북동 테가 많이 보이는 자리(전수)."""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
H = Path(__file__).parent
exec(open(H/'c12_볼자리.py', encoding='utf8').read().split("NE = [crest(a)")[0])
NE = [(a, int(SY1[c-BZ0, a-BX0]), c) for a, b, c in (crest(t) for t in range(296, 346, 4))]
sad = crest(322); sad = (sad[0], int(SY1[sad[2]-BZ0, sad[0]-BX0]), sad[2])
open_ = (SY1 == GA) & ~isw & ~isleaf
pw = isw & (SY1 >= 128) & (SY1 <= 135) & (XX >= 1271) & (XX <= 1350) & (ZZ >= 2791) & (ZZ <= 2854)
pz, px = np.nonzero(pw); sel = np.random.default_rng(1).choice(len(pz), 150, replace=False); PW = [(int(px[i]+BX0), int(SY1[pz[i], px[i]]), int(pz[i]+BZ0)) for i in sel]
cand = open_ & (np.hypot(XX-sad[0], ZZ-sad[2]) < 140) & (GA >= 118)
zs, xs = np.nonzero(cand); res = []
for i in np.random.default_rng(2).choice(len(zs), min(5000, len(zs)), replace=False):
    x, z = int(xs[i]+BX0), int(zs[i]+BZ0); y = int(GA[z-BZ0, x-BX0])+1
    if not vis((x+.5, y, z+.5), (sad[0]+.5, sad[1], sad[2]+.5)): continue
    k = sum(vis((x+.5, y, z+.5), (a+.5, b, c+.5)) for a, b, c in PW)
    if k: res.append((k, x, y, z))
res.sort(reverse=True)
out = dict(안부마루_322=sad, 못_표본=len(PW), 함께보는자리=[dict(못보임=r[0], x=r[1], y=r[2], z=r[3]) for r in res[:6]])
# 고리 안 들(겉면 Y<=90, r<240) 전수: 북동 마루 점 보임 수
cand = open_ & (RR < 240) & (GA <= 95)
zs, xs = np.nonzero(cand); bb = []
for z_, x_ in zip(zs[::3], xs[::3]):
    x, z = int(x_+BX0), int(z_+BZ0); y = int(GA[z_, x_])+1
    k = sum(vis((x+.5, y, z+.5), (a+.5, b, c+.5)) for a, b, c in NE)
    if k >= 3: bb.append((k, x, y, z))
bb.sort(reverse=True)
out['들_후보'] = [dict(보임=b[0], 전체=len(NE), x=b[1], y=b[2], z=b[3], r=round(math.hypot(b[1]-CX, b[3]-CZ)), 각=round(math.degrees(math.atan2(b[3]-CZ, b[1]-CX)) % 360)) for b in bb[:6]]
for c in out['함께보는자리'][:1]+out['들_후보'][:1]:
    x, y, z = c['x'], c['y'], c['z']
    V, (X0, Z0) = L.read_box(x, z, x, z); col = V[:, z-Z0, x-X0]
    c['발밑'] = io.REG.names[col[y-1+64]]; c['위2칸'] = [io.REG.names[col[y+64]], io.REG.names[col[y+65]]]
    raw = (L.AR/f'r.{x//512}.{z//512}.mca').read_bytes(); root = io.parse(io.payload(raw, (z % 512//16)*32+x % 512//16))[1]
    b = io.chunk_biomes(root); c['바이옴'] = io.BIO.names[b[(y+64)//16, ((y % 16)//4 << 4) | ((z % 16)//4 << 2) | ((x % 16)//4)]]
if out['함께보는자리']:
    c = out['함께보는자리'][0]; mx, mz = np.mean([p[0] for p in PW]), np.mean([p[2] for p in PW])
    c['yaw_안부'] = round(math.degrees(math.atan2(-(sad[0]-c['x']), sad[2]-c['z'])), 1); c['yaw_못'] = round(math.degrees(math.atan2(-(mx-c['x']), mz-c['z'])), 1)
if out['들_후보']:
    c = out['들_후보'][0]; t = NE[6]; c['yaw'] = round(math.degrees(math.atan2(-(t[0]-c['x']), t[2]-c['z'])), 1)
json.dump(out, open(H/'c13_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
