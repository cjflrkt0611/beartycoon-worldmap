"""06-5 동굴 검사(읽기만): 전(백업/06-5)·후(편집 얹음 또는 저장 월드) — 입구→정상 걷기 시간, 계단 막힘·머리 높이, 벽 두께, 눈높이 그림.
실행: python -I Source/06-5_동굴검사.py 1|2 [world]"""
import sys, json, math, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_vol import load_box, clear_cache
from b41_render import render, label, grid
from b41_restore import ground
from b65_ramp import near_stand
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
part = sys.argv[1]; WORLD = 'world' in sys.argv
ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'; BK = WS/'백업/06-5'
D = json.loads((QA/f'06-5_동굴{part}_설계.json').read_text(encoding='utf8'))
CF = {'1': dict(box=(4280, 1860, 4540, 2070, 60, 250), mouth=(4314, 73, 1977), old_top=(4422, 217, 1952)),
      '2': dict(box=(5280, 2060, 5640, 2320, 60, 250), mouth=(5350, 81, 2252), old_top=(5476, 224, 2171))}[part]
box = CF['box']; x0, z0, x1, z1, y0, y1 = box
V0 = load_box(*box, src=BK)
E, old, Z = load_edits(ED/f'06-5_편집_동굴{part}.npz')
if WORLD:
    clear_cache(); V1 = load_box(*box, src=WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region', fallback=None)
else:
    V1 = V0.copy(); V1[E[:, 1]-y0, E[:, 2]-z0, E[:, 0]-x0] = E[:, 3]
R = dict(방식='저장 월드' if WORLD else '설계 편집 얹음')
if WORLD:
    Vd = V0.copy(); Vd[E[:, 1]-y0, E[:, 2]-z0, E[:, 0]-x0] = E[:, 3]
    R['저장월드_설계와다른칸'] = int((Vd != V1).sum())
P = props()
class Bx: pass
bx = Bx(); bx.x0, bx.z0, bx.y0, bx.nx, bx.nz, bx.ny = x0, z0, y0, x1-x0, z1-z0, y1-y0
mx, my, mz = CF['mouth']
starts = [(mx-4, my, mz), (mx-6, my, mz), (mx, my, mz), (mx-2, my, mz+2)] if part == '1' else [(mx-4, my, mz+4), (mx-6, my, mz+6), (mx, my, mz), (mx-2, my, mz+2)]
ex = D['출구']['끝']
top_old = near_stand(V0, bx, CF['old_top'], r=4, dy=3)
top_new = near_stand(V1, bx, (ex[0], ex[1], ex[2]), r=4, dy=2)
R['정상점'] = dict(전=top_old, 후=top_new)
def walk(V, goals):
    P = props()
    out, _ = walk_graph(V, y0, [(x-x0, y, z-z0) for x, y, z in starts], [(x-x0, y, z-z0) for x, y, z in goals], speed=4.3)
    return out
T = {}
o = walk(V0, [top_old]); T['전_입구→정상(옛 사다리 위)'] = o.get(0, {}).get('시간')
o = walk(V1, [top_new]); T['후_입구→정상(새 계단 출구)'] = o.get(0, {}).get('시간'); path1 = o.get(0, {}).get('점', [])
T['후_경로가_새계단을_지남'] = sum(1 for p in path1 if (p[0]+x0, p[2]+z0) in {(int(c[0]), int(c[1])) for c in D['출구']['중심선']})
R['걷기시간_초'] = T
log('시간', T)
# 계단 막힘·머리 높이: 걷는 칸(중심 쪽) 발 칸 위 3칸 지나갈 수 있나
W = Z['walk']
pas = P['passable'][V1] | P['climb'][V1]
bad = []; nwalk = 0
for (x, y, z) in W:
    if not (x0 <= x < x1 and z0 <= z < z1): continue
    nwalk += 1
    iy, iz, ix = y-y0, z-z0, x-x0
    st_ = P['stairs'][V1[iy, iz, ix]] or P['slab_b'][V1[iy, iz, ix]]
    ys = range(iy+1, iy+4) if st_ else range(iy, iy+3)
    if not all(pas[k, iz, ix] for k in ys): bad.append([int(x), int(y), int(z)])
    if not st_ and not P['full'][V1[iy-1, iz, ix]]: bad.append([int(x), int(y), int(z), '바닥'])
R['계단칸'] = dict(검사칸=nwalk, 머리3칸또는바닥_막힘=len(bad), 예=bad[:10])
# 구간별 걷기(계단 시작→끝)
c = D['출구']['중심선']
o = walk_graph(V1, y0, [(int(c[0][0])-x0, int(c[0][2]), int(c[0][1])-z0)], [(int(c[-1][0])-x0, int(math.floor(c[-1][2])), int(c[-1][1])-z0)], speed=4.3)[0]
R['출구계단_시작→끝_걷기'] = o.get(0, {}).get('시간')
for s_ in D['사다리']:
    if '중심선' in s_:
        c2 = s_['중심선']
        o = walk_graph(V1, y0, [(int(c2[0][0])-x0, int(math.floor(c2[0][2])), int(c2[0][1])-z0)], [(int(c2[-1][0])-x0, int(math.floor(c2[-1][2])), int(c2[-1][1])-z0)], speed=4.3)[0]
        s_['걷기_시작→끝'] = o.get(0, {}).get('시간')
R['사다리'] = [{k: v for k, v in s_.items() if k != '중심선'} for s_ in D['사다리']]
log('계단', R['계단칸'], R['출구계단_시작→끝_걷기'], [s.get('걷기_시작→끝') for s in R['사다리']])
# 벽 두께(새로 판 칸): 바깥 절벽 하늘(지면 6칸 넘게 아래) 같은 높이 수평, 다른 동굴 공기 3D
class B2: pass
b2 = B2(); b2.V = V0; b2.y0 = y0; b2.ny = y1-y0
g0 = ground(b2)
Y = np.arange(y0, y1)[:, None, None]
emp0 = ~(P['solid'][V0] & ~P['plant'][V0]) & ~P['water'][V0]
sky0 = emp0 & (Y > g0[None]+6)
new = (V1 != V0) & ~(P['solid'][V1] & ~P['plant'][V1])
ds = np.full(V0.shape, 999.0, np.float32)
for iy in np.nonzero(new.any((1, 2)))[0]:
    if sky0[iy].any(): ds[iy] = nd.distance_transform_edt(~sky0[iy])
covered = new & (Y <= g0[None]-1)
R['벽두께'] = dict(새빈칸=int(new.sum()), 바깥절벽까지_수평최소_덮인칸=round(float(ds[covered].min()), 1) if covered.any() else None,
                바깥절벽까지_수평최소_전체=round(float(ds[new].min()), 1) if new.any() else None)
wat0 = P['water'][V0]; wat1 = P['water'][V1]
R['물'] = dict(물칸바뀜=int((wat0 != wat1).sum()), 새빈칸옆물=int((nd.binary_dilation(new, iterations=1) & wat1).sum()))
log('벽', R['벽두께'], R['물'])
# 03-1 핵심층·인공 블록
art0 = P['art'][V0] & ~np.isin(V0, [S('ladder')])
R['원래인공블록바뀜'] = int((art0 & (V0 != V1)).sum())
# 눈높이 그림: 큰 상자(경치)
L = 230
ex_x, ex_y, ex_z = top_new
vb = (ex_x-L, ex_z-L, ex_x+L, ex_z+L, 60, 260)
clear_cache()
VB0 = load_box(*vb, src=BK)
VB1 = VB0.copy()
m = (E[:, 0] >= vb[0]) & (E[:, 0] < vb[2]) & (E[:, 2] >= vb[1]) & (E[:, 2] < vb[3])
VB1[E[m, 1]-60, E[m, 2]-vb[1], E[m, 0]-vb[0]] = E[m, 3]
az = math.radians(D['출구']['바라보는방향']['방위각'])
fx, fz = math.sin(az), -math.cos(az)
c_ = D['출구']['중심선']
mid = c_[max(0, len(c_)-14)]
cams = [
    ('출구 위(눈높이) → 고원 경치 쪽', (ex_x+0.5, ex_y+1.62, ex_z+0.5), (ex_x+0.5+fx*100, ex_y-4, ex_z+0.5+fz*100)),
    ('출구 위 → 정상(뒤, 계단 쪽)', (ex_x+0.5, ex_y+1.62, ex_z+0.5), (ex_x+0.5-fx*60, ex_y-2, ex_z+0.5-fz*60)),
    ('계단 위에서 오르며 출구 쪽', (mid[0], mid[2]+1.62, mid[1]), (ex_x+0.5+fx*40, ex_y+3, ex_z+0.5+fz*40)),
]
ims = []
from b65_img import patch_colors
patch_colors()
for t, cam, look in cams:
    for nm_, VV in (('전', VB0), ('후', VB1)):
        ims.append(label(render(VV, (vb[0], 60, vb[1]), cam, look, W=560, H=330, fov=80, maxd=320, step=0.35), f'{nm_}: {t}'))
grid(ims, 2).save(PV/f'06-5_동굴{part}_출구_눈높이{"" if WORLD else "_설계"}.png')
# 위에서(출구 둘레 80칸)
from b65_img import panel, grid_of
def topimg(V):
    T_ = P['solid'][V] & ~P['plant'][V]
    h = V.shape[0]-1-np.argmax(T_[::-1], 0)+y0
    return h
pz0, px0 = ex_z-z0-70, ex_x-x0-70
crop = (slice(max(pz0, 0), pz0+140), slice(max(px0, 0), px0+140))
from b65_img import shade
h0 = topimg(V0)[crop]; h1 = topimg(V1)[crop]
lo, hi = min(h0.min(), h1.min()), max(h0.max(), h1.max())
cl = np.array(c_)
mk = [(int(p[0]), int(p[1]), '', (255, 0, 0)) for p in cl[::4]]
pan = [panel(shade(h0, lo, hi), f'동굴{part} 출구 둘레 전(위에서)', 4, (x0+crop[1].start, z0+crop[0].start), [], 20),
       panel(shade(h1, lo, hi), f'후: 빨강 = 계단 중심선(4칸마다), 끝 = 출구', 4, (x0+crop[1].start, z0+crop[0].start), mk, 20)]
grid_of(pan, 2).save(PV/f'06-5_동굴{part}_출구_위{"" if WORLD else "_설계"}.png')
(QA/f'06-5_동굴{part}_검사{"_저장후" if WORLD else ""}.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝')
