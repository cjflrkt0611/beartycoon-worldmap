"""늪 개선 투어 대표 자리 4곳 /tp 판독(읽기만, 지금 정본). 발밑 단단, 머리 위 2칸 공기·풀."""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
HERE = Path(__file__).resolve().parent
P = json.load(open(HERE/'늪숲_그루.json', encoding='utf8'))
XY = np.array([[p['x'], p['z']] for p in P], float); tr = cKDTree(XY)
cnt = np.array([len(tr.query_ball_point(q, 16)) for q in XY])
fi = int(np.argmax(cnt)); fx, fz = int(XY[fi, 0]), int(XY[fi, 1])
mg = [p for p in P if p['kind'] == '맹그로브']
# 맹그로브: 둘레 16칸 맹그로브가 가장 많은 것
mXY = np.array([[p['x'], p['z']] for p in mg], float); mtr = cKDTree(mXY)
mc = np.array([len(mtr.query_ball_point(q, 16)) for q in mXY]); mi = int(np.argmax(mc)); mx, mz = int(mXY[mi, 0]), int(mXY[mi, 1])
N = io.REG.names
PASS = lambda n: n in ('air', 'cave_air', 'short_grass', 'fern', 'moss_carpet', 'leaf_litter', 'firefly_bush', 'blue_orchid', 'pink_petals', 'wildflowers')
BAD = lambda n: n in ('air', 'cave_air', 'water', 'lava') or n.endswith(('_leaves', '_log', '_wood', '_fence')) or n in ('mangrove_roots', 'lily_pad', 'short_grass', 'fern', 'large_fern', 'moss_carpet', 'bush', 'firefly_bush', 'blue_orchid', 'vine', 'leaf_litter', 'sugar_cane')
def stand(x0, z0, r=12, prefer=None):
    V, (OX, OZ) = L.read_box(x0-r, z0-r, x0+r, z0+r); best = None
    for dz in range(-r, r+1):
        for dx in range(-r, r+1):
            x, z = x0+dx, z0+dz; col = V[:, z-OZ, x-OX]
            for y in range(V.shape[0]-3, 60+64, -1):
                if not BAD(N[col[y]]):
                    if PASS(N[col[y+1]]) and PASS(N[col[y+2]]) and all(N[col[yy]] in ('air', 'cave_air') for yy in range(y+3, min(y+8, V.shape[0]))):
                        d = math.hypot(dx, dz) if prefer is None else abs(math.hypot(dx, dz)-prefer)
                        if best is None or d < best[0]: best = (d, x, y-64, z, N[col[y]])
                    break
    return best
out = {}
for name, (x, z, pref, face) in {'새물길_눈6': (1655, 4110, None, 'F3 -165(북쪽)'), '숲무리': (fx, fz, 7, '둘레'),
                                 '맹그로브': (mx, mz, 6, '맹그로브 쪽'), '지느러미': (1320, 4426, None, 'F3 0(남쪽)')}.items():
    b = stand(x, z, prefer=pref)
    out[name] = dict(기준=(x, z), tp=f'/tp @s {b[1]} {b[2]+1} {b[3]}', 발밑=b[4], 볼곳=face, 메모=(f'둘레 16칸 그루 {int(cnt[fi])}' if name == '숲무리' else (f'둘레 16칸 맹그로브 {int(mc[mi])}' if name == '맹그로브' else '')))
    if name in ('숲무리', '맹그로브'):
        ang = (math.degrees(math.atan2(z-b[3], x-b[1]))-90+180) % 360-180
        out[name]['볼곳'] = f'F3 {ang:.0f}(밑동 {x},{z} 쪽)'
    print(name, out[name], flush=True)
json.dump(out, open(HERE/'늪_투어4곳.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
