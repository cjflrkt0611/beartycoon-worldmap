r"""폭포 자리 찾기(읽기만, 백업 리전): 가운데 고원 가장자리 열마다 바깥 1–8칸 열에서 수면(236)~저지대 땅 사이 바위 칸 수가 가장 적은 곳
→ QA/11-5/폭포자리.json. python -I -X utf8 -B fallfind.py"""
import json, importlib.util, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
spec = importlib.util.spec_from_file_location('gg', WS / 'Source/09-2_그림.py'); gg = importlib.util.module_from_spec(spec); spec.loader.exec_module(gg)
io = gg.io
A = np.load(WS / 'Editing/11-5/wind.npz'); M = np.load(WS / 'Editing/11-5/measure.npz'); D = np.load(WS / 'Editing/11-5/design.npz')
X0, Z0 = 4096, 1024; YW = 236
g = A['g'].astype(int); art = M['art']; lake = D['lake']
body = nd.binary_opening(g >= 205, iterations=6); lab, _ = nd.label(body); C = lab == lab[1790 - Z0, 5045 - X0]
edge = C & ~nd.binary_erosion(C)
ARTD = nd.distance_transform_edt(~art)
LD = nd.distance_transform_edt(~lake)
ez, ex = np.nonzero(edge & (ARTD > 40))
# 바깥 방향: 몸체 거리장의 음의 기울기
dC = nd.distance_transform_edt(C); gz_, gx_ = np.gradient(nd.gaussian_filter(dC, 3))
x1, z1 = int(ex.min() + X0) - 20, int(ez.min() + Z0) - 20; w, h = int(ex.max() - ex.min()) + 40, int(ez.max() - ez.min()) + 40
V, VX, VZ = gg.load(WS / '백업/11-5', x1, z1, w, h, 60, 250)
N = io.REG.names
solid = np.array([not (n.endswith('air') or n in ('water', 'short_grass', 'tall_grass', 'fern', 'vine', 'leaf_litter', 'bush') or 'leaves' in n) for n in N])[V]
res = []
for k in range(0, len(ez), 3):
    zi, xi = ez[k], ex[k]
    nx, nz = -gx_[zi, xi], -gz_[zi, xi]; L = math.hypot(nx, nz)
    if L < 1e-6: continue
    nx, nz = nx / L, nz / L
    lowg = int(g[max(0, zi - 14):zi + 15, max(0, xi - 14):xi + 15].min())
    best = None
    for s in range(1, 9):
        px, pz = int(round(xi + X0 + nx * s)), int(round(zi + Z0 + nz * s))
        vx, vz = px - VX, pz - VZ
        if not (0 <= vx < V.shape[2] and 0 <= vz < V.shape[1]): break
        colm = solid[lowg + 1 - 60:YW + 1 - 60, vz, vx]
        rock = int(colm.sum())
        if best is None or rock < best[0]: best = (rock, s, px, pz)
        if rock == 0: break
    if best is None: continue
    res.append(dict(가장자리=[int(xi + X0), int(zi + Z0)], 떨어지는열=[best[2], best[3]], 바위칸=best[0], 낙차=YW - lowg, 저지대땅=lowg, 호수거리=float(LD[zi, xi]),
                    밖으로=best[1], 방향=round(math.degrees(math.atan2(nz, nx)))))
res.sort(key=lambda r: (r['바위칸'], -r['낙차']))
good = [r for r in res if r['바위칸'] <= 3 and r['낙차'] >= 90 and r['호수거리'] < 120]
pick = []
for r in good:
    if all(math.hypot(r['가장자리'][0] - p['가장자리'][0], r['가장자리'][1] - p['가장자리'][1]) > 250 for p in pick): pick.append(r)
    if len(pick) >= 4: break
out = dict(후보수=len(res), 좋은후보=len(good), 고른것=pick, 상위=res[:15])
(WS / 'QA/11-5/폭포자리.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(dict(후보수=len(res), 좋은후보=len(good), 고른것=pick), ensure_ascii=False, indent=0))
