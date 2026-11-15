"""04-1E 동굴 검사(설계 편집 또는 저장된 작업장 월드): 04-1B 검사 전부(물·기포·낙하·뛰어내리기·빛·걷기·하강·모양) +
옛 동굴 흔적, 벽 두께(수평 8·지붕 5·3D), 부지 거리, 방끼리 5칸, 잠금(길·인공·r.9.3), 배율표(전/후 폭·높이·바닥 면적).
실행: python -I Source/04-1E_동굴검사.py 동굴1|동굴2 [world]"""
import sys, json, time, math
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41_lib import *
from b41_check import *
from b41_restore import ground
from b41_vol import clear_cache
from b41e import protect_mask

name = sys.argv[1]; WORLD = 'world' in sys.argv
ED = WS/'Editing'; QA = WS/'QA'; BKE = WS/'백업/04-1E'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
meta = json.loads((ED/f'04-1E_{name}_meta.json').read_text(encoding='utf8'))
m0 = json.loads((ED/f'04-1B_{name}_meta.json').read_text(encoding='utf8'))
e, old, Z = load_edits(ED/f'04-1E_편집_{name}.npz')
x0, z0, x1, z1, y0, y1 = map(int, Z['box'])
V0 = load_box(x0, z0, x1, z1, y0, y1, src=BKE)
if WORLD:
    clear_cache(); V = load_box(x0, z0, x1, z1, y0, y1, src=REGION)
    d = V != V0
    yy, zz, xx = np.nonzero(d)
    E = {(int(a), int(b_), int(c)): int(v) for a, b_, c, v in e}
    mism = sum(1 for y, z, x in zip(yy, zz, xx) if E.get((int(x+x0), int(y+y0), int(z+z0))) != int(V[y, z, x]))
    log('저장 대조: 바뀐 칸', int(d.sum()), '편집', len(E), '불일치', mism)
else:
    V = V0.copy(); V[e[:, 1]-y0, e[:, 2]-z0, e[:, 0]-x0] = e[:, 3]; mism = None
origin = (x0, y0, z0)
P = props()
class _B: pass
bb = _B(); bb.V = V0; bb.y0 = y0; bb.ny = V0.shape[0]
g0 = ground(bb)
R = dict(이름=name, 저장대조_불일치=mism, 바뀐칸=len(e))
carved = np.unpackbits(np.load(ED/f'04-1E_{name}_carved.npy'))[:V.size].reshape(V.shape).astype(bool)
oldfill = np.unpackbits(np.load(ED/f'04-1E_{name}_oldfill.npy'))[:V.size].reshape(V.shape).astype(bool)
bb.V = np.where(oldfill, S('stone'), V0); g0 = ground(bb)      # 옛 동굴을 메운 지면(옛 균열·구멍 자리 포함)
cave = nd.binary_dilation(carved, iterations=1)
Yg = (np.arange(V.shape[0])+y0)[:, None, None]
region = cave & (Yg <= g0[None]-1)
# ---------------- 물·기포·낙하
R['물'] = water_checks(V, origin); log('물', R['물'])
chg = V != V0
R['물_동굴밖새물'] = int((chg & P['water'][V] & ~cave).sum())
R['원래물_바뀜'] = int((chg & P['water'][V0] & ~oldfill).sum())
bub = meta['bubble']
R['기포'] = bubble_check(V, origin, [tuple(c) for c in bub['cells']], bub['y0'], bub['y1']); log('기포', R['기포'])
if 'crack' in meta:
    col = [(int(x+x0), int(z+z0)) for z, x in meta['crack']['col']]
    R['균열낙하기둥'] = column_clear(V, origin, col, 79, 205)
if 'drop' in meta:
    R['수직굴'] = column_clear(V, origin, [tuple(c) for c in meta['drop']['col']], meta['drop']['y0'], meta['drop']['y1'])
log('낙하', R.get('균열낙하기둥'), R.get('수직굴'))
jr = {}
if 'drops' in meta:
    for k, v in meta['drops'].items():
        res = []
        for (x, z) in v['칸']:
            y = v['위']+1; yy_ = y
            while yy_ > y0 and P['air'][V[yy_-y0, z-z0, x-x0]]: yy_ -= 1
            depth = 0; y2 = yy_
            while P['water'][V[y2-y0, z-z0, x-x0]]: depth += 1; y2 -= 1
            res.append(dict(자리=(x, y, z), 낙하=y-yy_, 물깊이=depth))
        jr[k] = dict(칸=len(res), 낙하=sorted(set(r['낙하'] for r in res)), 최소물깊이=min(r['물깊이'] for r in res))
else:
    for k, js in meta['jumps'].items():
        res = []
        for (x, z, qx, qz) in js:
            ys_ = [w[1] for w in meta['walk'] if w[0] == x and w[2] == z]
            if not ys_: res.append('길칸없음'); continue
            y = max(ys_); yy_ = y
            while yy_ > y0 and P['air'][V[yy_-y0, qz-z0, qx-x0]]: yy_ -= 1
            depth = 0; y2 = yy_
            while P['water'][V[y2-y0, qz-z0, qx-x0]]: depth += 1; y2 -= 1
            res.append(dict(자리=(qx, y, qz), 낙하=y-yy_, 물깊이=depth))
        jr[k] = res
# 큰 낙하(균열·수직굴)의 받이 깊이
def landing_depth(cols, ytop):
    ds = []
    for (x, z) in cols:
        yy_ = ytop
        while yy_ > y0 and P['air'][V[yy_-y0, z-z0, x-x0]]: yy_ -= 1
        dd = 0; y2 = yy_
        while P['water'][V[y2-y0, z-z0, x-x0]]: dd += 1; y2 -= 1
        ds.append((dd, ytop-yy_))
    return dict(열=len(ds), 최소깊이=min(d_[0] for d_ in ds), 깊이5미만열=sum(1 for d_ in ds if d_[0] < 5), 최대낙하=max(d_[1] for d_ in ds))
if 'crack' in meta:
    cc = [(int(x+x0), int(z+z0)) for z, x in meta['crack']['col']]
    inner = [c for c in cc]
    R['균열받이'] = landing_depth(inner, 214)
if 'drop' in meta:
    R['수직굴받이'] = landing_depth([tuple(c) for c in meta['drop']['col']], meta['drop']['y1'])
R['뛰어내리기'] = jr; log('뛰어내리기', jr, R.get('균열받이'), R.get('수직굴받이'))
# ---------------- 옛 동굴 흔적
air = P['air'][V]
old_void = oldfill & air & ~cave & (Yg <= g0[None]-1)
lab, n = nd.label(~P['solid'][V] & ~P['water'][V])     # 동굴·바깥과 이어지면 닫힌 빈틈이 아님
outside_lab = set(np.unique(lab[-1]).tolist()) | set(np.unique(lab[:, 0]).tolist()) | set(np.unique(lab[:, -1]).tolist()) | set(np.unique(lab[:, :, 0]).tolist()) | set(np.unique(lab[:, :, -1]).tolist())
enclosed_old = old_void & ~np.isin(lab, list(outside_lab))
R['옛흔적'] = dict(옛칸_공기로남음_동굴밖지면아래=int(old_void.sum()), 그중_닫힌빈틈=int(enclosed_old.sum()),
                 떠있는물_동굴밖=int((P['water'][V] & ~cave & oldfill).sum()), 끊긴사다리덩굴_동굴밖=int((P['climb'][V] & ~cave & oldfill).sum()),
                 옛빛블록_동굴밖=int((np.isin(V, [S('shroomlight'), S('sea_lantern')]) & ~cave & oldfill).sum()),
                 예=[(int(x+x0), int(y+y0), int(z+z0)) for y, z, x in np.argwhere(old_void)[:6]])
log('옛흔적', R['옛흔적'])
# ---------------- 두께
openings = np.zeros(V.shape, bool)
for mk in meta['marks']:
    if mk[0] in ('입구', '창', '구멍'):
        x, y, z = int(mk[1]), int(mk[2]), int(mk[3])
        r_ = 24 if mk[0] in ('입구', '창') else 12
        openings[max(y-y0-10, 0):y-y0+14, max(z-z0-r_, 0):z-z0+r_+1, max(x-x0-r_, 0):x-x0+r_+1] = True
if 'crack' in meta:
    for zz_, xx_ in meta['crack']['col']: openings[195-y0:, zz_, xx_] = True
if 'hole' in meta:
    hx, hz = meta['hole']; openings[meta['ys']['R5']-y0:, max(hz-z0-14, 0):hz-z0+15, max(hx-x0-14, 0):hx-x0+15] = True
for c_ in meta['climbs'].values():
    (ax, ay, az), (bx_, by_, bz_) = c_
    if by_ >= g0[bz_-z0, bx_-x0]-6: openings[by_-y0-8:, bz_-z0-3:bz_-z0+4, bx_-x0-3:bx_-x0+4] = True
R['두께3D'] = thickness(V, origin, g0, cave, openings)
outside = (Yg > g0[None]) & ~P['solid'][V] & ~cave | (~P['solid'][V] & ~cave & ~(Yg <= g0[None]))
# 수평: 같은 단면 바깥(동굴 아닌 비고체이고 상자 테두리에 닿는 덩어리)
emp = ~P['solid'][V] & ~cave
lab2, n2 = nd.label(emp)
bl = set(np.unique(lab2[-1]).tolist()) | set(np.unique(lab2[:, 0]).tolist()) | set(np.unique(lab2[:, -1]).tolist()) | set(np.unique(lab2[:, :, 0]).tolist()) | set(np.unique(lab2[:, :, -1]).tolist())
bl.discard(0)
outs = np.isin(lab2, list(bl))
cair = carved & ~P['solid'][V] & ~openings
hmin = 999; nthin = 0; ex = []
for iy in range(V.shape[0]):
    if not cair[iy].any(): continue
    dh = nd.distance_transform_edt(~outs[iy])
    v = dh[cair[iy]]
    hmin = min(hmin, float(v.min()))
    th = cair[iy] & (dh < 8)
    nthin += int(th.sum())
    for z, x in np.argwhere(th)[:2]: ex.append((int(x+x0), int(iy+y0), int(z+z0), round(float(dh[z, x]), 1)))
roof = cair & (Yg > g0[None]-5)
R['벽두께'] = dict(바깥절벽까지_수평최소=round(hmin, 1), 수평8미만칸=nthin, 예=ex[:8], 정상지면까지5미만칸=int(roof.sum()))
log('두께', R['두께3D'], R['벽두께'])
# 부지
sx0, sz0, sx1, sz1 = meta['site']
sm = np.zeros(V.shape, bool)
sm[:, max(sz0-z0, 0):sz1-z0+1, max(sx0-x0, 0):sx1-x0+1] = True
sm &= (Yg >= g0[None]-12)
dsite = nd.distance_transform_edt(~sm)
R['부지'] = dict(부지까지_동굴공기_최소=round(float(dsite[carved & ~P['solid'][V]].min()), 1), 부지칸_바뀜=int((chg & sm).sum()))
# 잠금: 길·인공·r.9.3
class _BB: pass
bv = _BB(); bv.V = V0
pm = protect_mask(type('B', (), dict(V=np.where(oldfill, S('stone'), V0)))())
from collections import Counter
pcells = np.argwhere(chg & pm & ~oldfill)
R['잠금_예'] = [(int(x+x0), int(y+y0), int(z+z0), REG.names[V0[y, z, x]], REG.names[V[y, z, x]]) for y, z, x in pcells[:10]]
R['잠금_종류'] = dict(Counter(REG.names[V0[y, z, x]] for y, z, x in pcells))
R['잠금'] = dict(길인공칸_바뀜=int((chg & pm & ~oldfill).sum()), r9_3_편집=int((e[:, 0] >= 4608).sum() if name == '동굴1' else 0),
               편집리전=sorted({f'r.{x//512}.{z//512}.mca' for x, z in set(zip((e[:, 0]//512*512).tolist(), (e[:, 2]//512*512).tolist()))}))
log('부지·잠금', R['부지'], R['잠금'])
# 방끼리
if name == '동굴2':
    RM = np.load(ED/'04-1E_동굴2_rooms.npz')
    rooms = {k: np.unpackbits(RM[k])[:V.size].reshape(V.shape).astype(bool) & ~P['solid'][V] & ~P['water'][V] for k in RM.files}
    sep = {}
    ks = sorted(rooms)
    for i, a in enumerate(ks):
        da = nd.distance_transform_edt(~rooms[a])
        for b_ in ks[i+1:]:
            v = da[rooms[b_]]
            sep[f'{a}-{b_}'] = round(float(v.min()), 1) if v.size else None
    R['방사이_최소거리'] = sep
    log('방사이', sep)
# 빛
R['빛'], Lt = light_check(V, region); log('빛', R['빛'])
sf_, ss_ = stand_cells(V)
dk = np.argwhere((sf_ | ss_) & region & (Lt < 1))
R['빛0_예'] = [(int(x+x0), int(y+y0), int(z+z0), int(g0[z, x])) for y, z, x in dk[:12]]
# 하늘빛이 드는 칸(위로 막힘 없음)은 몹이 낮에 안 생기는 곳이 아니라 '바깥'으로 따로 셈
opq = props()['opaque'][V]
skyc = np.flip(np.cumprod(np.flip(~opq, 0), 0), 0).astype(bool)
R['빛0_덮인곳'] = int(sum(1 for y, z, x in dk if not skyc[y, z, x]))
# 걷기
mx, my, mz = meta['mouth']
starts = [(mx-4, my, mz), (mx-6, my, mz), (mx, my, mz), (mx-2, my, mz+2)]
goals = [tuple(meta['summit_goal'])]
Tm = {}; path = None
for sp, nm_ in ((4.3, '걷기'), (5.6, '달리기')):
    out, _ = walk_graph(V, y0, [(x-x0, y, z-z0) for x, y, z in starts], [(x-x0, y, z-z0) for x, y, z in goals], speed=sp)
    Tm[nm_] = {('정상' if k == 0 else str(k)): v['시간'] for k, v in out.items()}
    if nm_ == '걷기' and out: path = out[0]['점']; Tm['경로칸'] = len(path)
Vn = V.copy()
for (x, z) in bub['cells']:
    Vn[bub['y0']+1-y0:bub['y1']+1-y0, z-z0, x-x0] = S('water', level='0')
for sp, nm_ in ((4.3, '걷는길만_걷기'), (5.6, '걷는길만_달리기')):
    P = props()
    out, _ = walk_graph(Vn, y0, [(x-x0, y, z-z0) for x, y, z in starts], [(x-x0, y, z-z0) for x, y, z in goals], speed=sp)
    Tm[nm_] = {('정상' if k == 0 else str(k)): v['시간'] for k, v in out.items()}
R['시간'] = Tm; log('시간', Tm)
P = props()
out, _ = walk_graph(V, y0, [(x-x0, y, z-z0) for x, y, z in goals], [(x-x0, y, z-z0) for x, y, z in starts], speed=5.6, max_drop=3)
R['하강_달리기'] = {('입구' if k == 0 else str(k)): v['시간'] for k, v in out.items()}
log('하강', R['하강_달리기'])
def fall_s(h):
    """마인크래프트 낙하(틱마다 v=(v-0.08)*0.98) h칸 걸리는 초"""
    v = 0.0; d = 0.0; t = 0
    while d < h: v = (v-0.08)*0.98; d -= v; t += 1
    return round(t/20, 1)
if 'crack' in meta:
    R['균열낙하'] = dict(칸=R['균열받이']['최대낙하'], 초=fall_s(R['균열받이']['최대낙하']))
if 'door' in meta:      # 지름길(철문은 문간 쪽 버튼으로 열림): 문을 연 상태로 R5 곁굴 시작 → 입구, 수직굴 낙하만
    Vd = V.copy(); dx_, dy_, dz_ = meta['door']
    Vd[dy_-y0:dy_+2-y0, dz_-z0, dx_-x0] = AIR
    sc = [w for w in meta['walk'] if w[3] == '지름길 곁굴']
    r5 = meta['rooms_c']['R5']
    st0 = min(sc, key=lambda w: math.hypot(w[0]-r5[0], w[2]-r5[1]))
    P = props()
    out, _ = walk_graph(Vd, y0, [(st0[0]-x0, st0[1], st0[2]-z0)], [(x-x0, y, z-z0) for x, y, z in starts], speed=5.6, max_drop=3)
    out2, _ = walk_graph(Vd, y0, [(x-x0, y, z-z0) for x, y, z in goals], [(x-x0, y, z-z0) for x, y, z in starts], speed=5.6, max_drop=3)
    dr = meta['drop']
    R['지름길_달리기'] = dict(R5곁굴시작_입구=out[0]['시간'] if out else None, 정상_입구=out2[0]['시간'] if out2 else None,
                          수직굴낙하칸=dr['y1']+2-80, 수직굴낙하초=fall_s(dr['y1']+2-80))
    log('지름길', R['지름길_달리기'])
# 모양
cair_all = carved & ~P['solid'][V]
R['단면모양'] = hall_shapes(cair_all, origin, meta.get('shape_ys', []))
log('모양', R['단면모양'])
# 원형도 요약
cs = [v['원형도'] for v in R['단면모양'].values()]
R['원형도_최대'] = max(cs) if cs else None
# ---------------- 배율표(전 = 04-1B 상태 백업, 후 = 지금)
def metrics(Vx, walk, names, carv):
    """이름 길 칸들: 바닥 면적(칸), 평면 폭(주축·부축 길이, 2·2σ), 천장 높이(바닥 위 공기 칸 최대·90%)"""
    cells = [(w[0], w[1], w[2]) for w in walk if w[3] in names]
    if not cells: return None
    S2 = {(x, z): y for x, y, z in cells}
    xs = np.array([k[0] for k in S2], float); zs = np.array([k[1] for k in S2], float)
    cov = np.cov(np.stack([xs-xs.mean(), zs-zs.mean()])) if len(xs) > 2 else np.eye(2)
    w_ = np.sort(np.linalg.eigvalsh(cov))[::-1]
    L = 4*np.sqrt(np.maximum(w_, 0))
    hs = []
    for (x, z), y in S2.items():
        iy, iz, ix = y-y0, z-z0, x-x0
        if not (0 <= iz < Vx.shape[1] and 0 <= ix < Vx.shape[2]): continue
        h = 0
        while iy+h < Vx.shape[0] and not props()['opaque'][Vx[iy+h, iz, ix]]: h += 1
        hs.append(h)
    hs = np.array(hs) if hs else np.array([0])
    return dict(바닥칸=len(S2), 길이=round(float(L[0]), 1), 폭=round(float(L[1]), 1), 천장높이_최대=int(hs.max()), 천장높이_90=int(np.percentile(hs, 90)))
def tunnel_metrics(Vx, walk, names):
    cells = {(w[0], w[2]): w[1] for w in walk if w[3] in names}
    if not cells: return None
    xs = np.array([k[0] for k in cells]); zs = np.array([k[1] for k in cells])
    m = np.zeros((zs.max()-zs.min()+3, xs.max()-xs.min()+3), bool); m[zs-zs.min()+1, xs-xs.min()+1] = True
    dt = nd.distance_transform_edt(m)
    sk = dt[dt > 0]
    wid = 2*np.percentile(dt[m], 95)+1          # 걷는 칸 폭(가운데 기준, 벽 쪽 1칸 뺀 근사)
    hs = []
    for (x, z), y in cells.items():
        iy, iz, ix = y-y0, z-z0, x-x0
        if not (0 <= iz < Vx.shape[1] and 0 <= ix < Vx.shape[2]): continue
        h = 0
        while iy+h < Vx.shape[0] and not props()['opaque'][Vx[iy+h, iz, ix]]: h += 1
        hs.append(h)
    return dict(걷는칸=len(cells), 폭=round(float(wid), 1), 높이_중앙=int(np.median(hs)), 높이_최대=int(np.max(hs)))
if name == '동굴1':
    groups = [('P1 바닥 둘레', ['진입 굴'], 'hall'), ('P2', ['P2'], 'r'), ('P3', ['P3'], 'r'), ('P4', ['P4'], 'r'), ('P5', ['P5'], 'r'), ('P6 샘 방', ['P6'], 'r'),
              ('S1 선반', ['S1 선반'], 't'), ('진입 굴', ['진입 굴'], 't'), ('S3 벽 속 굴', ['S3 벽 속 굴'], 't'), ('W1 곁굴', ['W1 곁굴'], 't'), ('수정 굴', ['수정 굴'], 't'), ('S6 균열 선반', ['S6 균열 선반'], 't')]
else:
    groups = [('R1', ['R1'], 'r'), ('R2', ['R2'], 'r'), ('R3', ['R3'], 'r'), ('R4', ['R4'], 'r'), ('R5', ['R5'], 'r'), ('문간 방', ['문간'], 'r'),
              ('입구 굴', ['입구 굴'], 't'), ('T1 선반', ['T1 선반'], 't'), ('T1 굴', ['T1 굴'], 't'), ('T3 굴', ['T3 굴'], 't'), ('T4 선반', ['T4 선반'], 't'),
              ('문 통로', ['문 통로'], 't'), ('지름길 곁굴', ['지름길 곁굴'], 't'), ('곁굴 S1', ['곁굴 S1'], 't'), ('곁굴 S2', ['곁굴 S2'], 't'), ('곁굴 S3', ['곁굴 S3'], 't'), ('W2 곁굴', ['W2 곁굴'], 't')]
tab = {}
for lab_, names, kind in groups:
    if kind == 'hall': continue
    f = metrics if kind == 'r' else tunnel_metrics
    a = f(V0, m0['walk'], names, None) if kind == 'r' else f(V0, m0['walk'], names)
    c_ = f(V, meta['walk'], names, None) if kind == 'r' else f(V, meta['walk'], names)
    row = dict(전=a, 후=c_)
    if a and c_:
        if kind == 'r':
            row['배율'] = dict(가로=round(math.sqrt(c_['바닥칸']/max(1, a['바닥칸'])), 2), 길이=round(c_['길이']/max(a['길이'], 0.1), 2), 폭=round(c_['폭']/max(a['폭'], 0.1), 2),
                             높이=round(c_['천장높이_90']/max(a['천장높이_90'], 1), 2), 면적=round(c_['바닥칸']/max(1, a['바닥칸']), 2))
        else:
            row['배율'] = dict(폭=round(c_['폭']/max(a['폭'], 0.1), 2), 높이=round(c_['높이_중앙']/max(a['높이_중앙'], 1), 2))
    tab[lab_] = row
# 홀 전체(동굴①): 수평 단면 면적·폭(높이별)
if name == '동굴1':
    c0m = np.unpackbits(np.load(ED/'04-1B_동굴1_carved.npy'))
    ob = m0['box']
    C0 = c0m[:(ob[5]-ob[4])*(ob[3]-ob[1])*(ob[2]-ob[0])].reshape(ob[5]-ob[4], ob[3]-ob[1], ob[2]-ob[0]).astype(bool)
    hall = {}
    for ys in (85, 110, 135, 165, 195):
        a_ = C0[ys-ob[4]]; b2 = carved[ys-y0] & ~P['solid'][V[ys-y0]]
        def dims(m):
            lab3, n3 = nd.label(m)
            if n3 == 0: return (0, 0, 0)
            k = 1+int(np.argmax(nd.sum(m, lab3, range(1, n3+1)))); mm = lab3 == k
            zz_, xx_ = np.nonzero(mm)
            return (int(mm.sum()), int(xx_.max()-xx_.min()+1), int(zz_.max()-zz_.min()+1))
        A0, A1 = dims(a_), dims(b2)
        hall[str(ys)] = dict(전=dict(면적=A0[0], 동서=A0[1], 남북=A0[2]), 후=dict(면적=A1[0], 동서=A1[1], 남북=A1[2]),
                             배율=dict(동서=round(A1[1]/max(A0[1], 1), 2), 남북=round(A1[2]/max(A0[2], 1), 2), 면적=round(A1[0]/max(A0[0], 1), 2)))
    tab['홀 단면(높이별)'] = hall
    hh0 = int(np.nonzero(C0.any((1, 2)))[0].max()+ob[4]); hh1 = int(np.nonzero(carved.any((1, 2)))[0].max()+y0)
    tab['홀 높이'] = dict(전='Y73–213(바닥부터 정상 아래까지)', 후='Y73–213', 배율=1.0, 사유='홀은 이미 고원 바닥부터 정상 지붕 5칸 아래까지 — 고원 안에서 더 키울 수 없음')
# 입구(바깥 틈) 폭·높이: 입구에서 2–8칸 안 굴 단면
def mouth_dims(Vx, cav, mxz, ys_floor):
    mx_, mz_ = mxz; best = (0, 0)
    for r in range(2, 9):
        pts = set()
        for z in range(mz_-20, mz_+21):
            for x in range(mx_-20, mx_+21):
                if abs(math.hypot(x-mx_, z-mz_)-r) < 0.5: pts.add((x, z))
        wcount = 0; hmax = 0
        for (x, z) in pts:
            if not (0 <= z-z0 < Vx.shape[1] and 0 <= x-x0 < Vx.shape[2]): continue
            col = ~props()['solid'][Vx[ys_floor-y0:ys_floor-y0+20, z-z0, x-x0]] & (np.arange(ys_floor, ys_floor+20) <= g0[z-z0, x-x0])
            h = int(col.sum())
            if h >= 2: wcount += 1; hmax = max(hmax, h)
        best = max(best, (wcount, hmax))
    return dict(폭_근사=best[0]//2, 높이=best[1])
if name == '동굴1':
    md0 = mouth_dims(V0, None, (4314, 1977), 73); md1 = mouth_dims(V, None, (4314, 1977), 73)
else:
    md0 = mouth_dims(V0, None, (5350, 2252), 81); md1 = mouth_dims(V, None, (5350, 2252), 81)
tab['입구(바깥 틈)'] = dict(전=md0, 후=md1, 배율=dict(폭=round(md1['폭_근사']/max(md0['폭_근사'], 1), 2), 높이=round(md1['높이']/max(md0['높이'], 1), 2)))
R['배율표'] = tab
log('배율표', json.dumps(tab, ensure_ascii=False)[:1500])
if path: np.save(ED/f'04-1E_{name}_경로.npy', np.array(path))
(QA/f'04-1E_{name}_검사{"_저장후" if WORLD else ""}.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝')
