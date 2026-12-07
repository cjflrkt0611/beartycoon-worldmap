"""랜턴 기둥 35개, 엘프 폭포·북동 고개 쪽 길 흔적, 가운데 들 18곳 거리, 바람 고원 길 여부(읽기만)."""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); OUT = WS/'Editing/15-1/검토_길'
BK = WS/'백업/15-0/길_전/region'
C = np.load(WS/'Editing/15-0/길/길칸.npz'); OX, OZ = [int(v) for v in C['origin']]; ROAD = C['ROAD']; RH = C['RH']
res = {}
# 1) 랜턴
LT = []
for x, z, tk in C['LANT'].tolist():
    V, (vx, vz) = L.read_box(x-3, z-3, x+3, z+3); N = io.REG.names
    col = [N[v] for v in V[:, z-vz, x-vx]]
    ly = [y-64 for y, n in enumerate(col) if n == 'lantern']
    ent = dict(x=x, z=z, 마을=tk, 랜턴Y=ly)
    if ly:
        y = ly[-1]+64; ent['밑'] = [col[y-k] for k in (1, 2, 3)]; ent['위'] = col[y+1]
        ent['뜸'] = not (col[y-1].endswith(('fence', 'wall')))
        ent['기둥밑단단'] = col[y-3] not in ('air', 'cave_air', 'water', 'short_grass')
    # 가장 가까운 길 칸과 높이
    i, j = z-OZ, x-OX; win = ROAD[i-4:i+5, j-4:j+5]
    if win.any():
        zz, xx = np.nonzero(win); d = np.hypot(zz-4, xx-4); k = int(np.argmin(d)); ent['길거리'] = round(float(d[k]), 2)
        ent['길높이'] = int(RH[i-4+zz[k], j-4+xx[k]])
    ent['길칸위'] = bool(ROAD[i, j])
    LT.append(ent)
res['랜턴'] = LT
# 2) 엘프 폭포(x1271–1350, z2791–2854)·북동 고개(1214,2666→1338,2745) 둘레: 길 칸, 정본·백업 dirt_path/랜턴 수
x0, z0, x1, z1 = 1150, 2600, 1420, 2900
r = ROAD[z0-OZ:z1-OZ, x0-OX:x1-OX]; res['폭포고개_길칸'] = int(r.sum())
cnt = {}
for tag, base in (('정본', None), ('백업', BK)):
    V, _ = L.read_box(x0, z0, x1, z1, base=base); N = io.REG.names
    ids = np.unique(V); m = {i: N[i] for i in ids}
    cnt[tag] = {n: int((V == i).sum()) for i, n in m.items() if n in ('dirt_path', 'lantern', 'dark_oak_fence', 'mossy_cobblestone_slab')}
    del V
res['폭포고개_블록수'] = cnt
# 폭포 둘레에서 가장 가까운 길 칸
zz, xx = np.nonzero(ROAD); gx, gz = xx+OX, zz+OZ
dx = np.clip(1271-gx, 0, None)+np.clip(gx-1350, 0, None); dz = np.clip(2791-gz, 0, None)+np.clip(gz-2854, 0, None)
d = np.hypot(dx, dz); k = int(np.argmin(d)); res['폭포상자_가장가까운길'] = dict(거리=round(float(d[k]), 1), x=int(gx[k]), z=int(gz[k]))
# 3) 가운데 들 18곳
S = json.load(open(WS/'QA/15-0/가운데들설치.json', encoding='utf8'))['자리']
cen = []
for s in S:
    d = np.hypot(gx-s['x'], gz-s['z']); k = int(np.argmin(d))
    cen.append(dict(자리=s['자리'], x=s['x'], z=s['z'], 가장가까운길=round(float(d[k]), 1), 길x=int(gx[k]), 길z=int(gz[k]), 반경40안길칸=int((d <= 40).sum())))
res['가운데들'] = cen
# 4) 바람 고원(x>=4500, z<2700) 길 칸·높이
m = (gx >= 4500) & (gz < 2700); res['바람고원쪽_길칸'] = int(m.sum())
if m.any(): res['바람고원쪽_길높이최대'] = int(RH[zz[m], xx[m]].max())
res['길높이_전체최대'] = int(RH[ROAD].max()); k = int(np.argmax(np.where(ROAD, RH, -999))); res['최고칸'] = [int(k % ROAD.shape[1]+OX), int(k//ROAD.shape[1]+OZ)]
json.dump(res, open(OUT/'랜턴_구역.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if k != '랜턴'}, ensure_ascii=False)[:3000])
bad = [e for e in LT if not e['랜턴Y'] or e.get('뜸') or e['길칸위'] or not e.get('기둥밑단단', True)]
print('랜턴 이상', len(bad), bad[:10])
print(LT[:3])
