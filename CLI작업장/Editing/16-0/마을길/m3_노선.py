"""16-0 마을길 노선(세계 읽기만). python -I -X utf8 m3_노선.py <마을>
1) 비용 격자: 굽이 잡음 × (건물 1칸 옆·머리 위 잎 벌점) × (옛 길이면 싸게), 높이차 1 = 작은 벌점, 2 = 큰 벌점, 3↑ 못 감.
   막음: 건물 상자+1, 인공 블록, 줄기·뿌리, 물, 지킬 곳(엘프 폭포 등).
2) 마을 중앙(광장·고리) → 바깥 길 들목(큰 길) → 집 입구(가장 가까운 길망에 붙는 순서, 가지 길). 망 위 칸은 싸져서 뒤 길이 앞 길에 합쳐진다.
3) 칸마다 '지나는 집 수'로 폭: 큰 길 3–4, 가지 2–3.
출력 노선_<마을>.npz(중심선·종류·폭·지나는 수·중앙), 노선_<마을>.json(이은 집·길이)"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
import mg_lib as M, route_lib as R
from cfg import CFG
VIL = sys.argv[1]; C = CFG[VIL]; D = M.load(VIL); X0, Z0 = D['X0'], D['Z0']; SZ, SX = D['GN'].shape
HERE = os.path.dirname(os.path.abspath(__file__)); t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.1f}s]', *a, flush=True)
names = D['names']; GN = D['GN'].astype(np.int32); ART = D['ART']; TRK = D['TRK']
WAT = D['FLV'] > D['GN']
recs = {r['i']: r for r in M.records()}
ENT = json.load(open(os.path.join(HERE, f'입구_{VIL}.json'), encoding='utf8'))
isdp = np.array([n == 'dirt_path' for n in names]+[False])[D['GB']]
# 15-2 길 지도(사막처럼 모래로 덮인 옛 길 자리도 앎)
RM = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\길지도.npz')['SRC'][Z0:Z0+SZ, X0:X0+SX] > 0
OLD = isdp | D['STEP'] | (RM if VIL == '사막' else False)   # 사막만: 모래로 덮인 옛 길 자리(서쪽 들목)
def box_mask(x0, z0, x1, z1, pad=0):
    m = np.zeros((SZ, SX), bool); a, b = max(0, z0-pad-Z0), min(SZ, z1+pad+1-Z0); c, d = max(0, x0-pad-X0), min(SX, x1+pad+1-X0)
    if a < b and c < d: m[a:b, c:d] = True
    return m
def P(x, z): return (int(z-Z0), int(x-X0))
# ---------------------------------------------------------------- 막음·비용
# 건물: 인공 블록 + 1칸(ㄱ·ㄷ·ㅗ 꼴 안마당은 열림). 사막은 사암 벽이 '자연'으로 읽혀 설치 상자도 막음
BLD = nd.binary_dilation(ART, iterations=1)
if VIL == '사막':
    for r in M.recs_in(D):
        if r['i'] not in C.get('open_recs', []): BLD |= box_mask(r['x0'], r['z0'], r['x1'], r['z1'], 0)
PROT = np.zeros((SZ, SX), bool)
for (a, b, c, d) in C.get('protect', []): PROT |= box_mask(a, b, c, d)
block = BLD | ART | TRK | WAT | PROT | (GN < -60)
# 울타리 문·문짝은 지나감(천막 울 안 집은 울타리 문으로 나감)
gl = np.array([('fence_gate' in n or n.endswith('_door')) for n in names]+[False])
GATE = gl[np.clip(D['COVER'], 0, len(names))] & ART
block &= ~(GATE | (nd.binary_dilation(GATE, np.ones((3, 3))) & ~ART))
# 다리(바람): 인공 블록 꼭대기가 땅보다 12칸↑ 길쭉한 덩어리 → 지나갈 수 있게, 높이 벌점 없음
BR = np.zeros((SZ, SX), bool)
if VIL == '바람':
    br = (D['ARTH']-D['GN'] > 12) & (D['ARTH'] > 200)
    lab, n = nd.label(br, np.ones((3, 3)))
    for i, s in enumerate(nd.find_objects(lab)):
        hh, ww = s[0].stop-s[0].start, s[1].stop-s[1].start
        if (lab[s] == i+1).sum() >= 150 and max(hh, ww) >= 4*min(hh, ww): BR[s] |= lab[s] == i+1
    # 다리 끝(땅 위에 놓인 판)까지 인공 칸을 따라 14칸 안으로 넓힘
    near = nd.distance_transform_edt(~BR) <= 14
    BR = nd.binary_propagation(BR, mask=(ART | br | ((D['ARTH']-D['GN'] > 2) & (D['ARTH'] > 200))) & near)
    BR = nd.binary_dilation(BR, iterations=1) & (BR | ~ART)
    block &= ~BR
    block |= (GN < 200) & ~BR          # 고원 위만(아래 숲·골짜기로 내려가지 않음)
Hg = np.where(BR, D['ARTH'], GN)
nz1 = R.noise((SZ, SX), C.get('nsig', 10), 1601); nz2 = R.noise((SZ, SX), 4, 1602)
nz3 = R.noise((SZ, SX), 26, 1603)
cost = 1.0+C.get('namp', 1.7)*np.clip(nz1+1.0, 0, None)+0.2*np.clip(nz2, -1, 1)+0.9*np.clip(nz3+1.0, 0, None)
dart = nd.distance_transform_edt(~(ART | BLD))
cost += np.where(dart <= 1.5, 3.0, np.where(dart <= 2.5, 1.2, 0))
cost += 2.5*(D['HEAD'] & ~TRK & ~ART)
cost += 1.5*((D['LEAFH']-GN) <= 4)
dtr = nd.distance_transform_edt(~TRK); cost += np.where(dtr <= 1.5, 1.0, 0)
# 벼랑 끝(4칸 안에 5칸↑ 낭떠러지) 피함
lo = -nd.grey_dilation(-GN, size=(9, 9)); cost += np.where((GN-lo) >= 6, 6.0, 0)
cost = np.where(OLD, cost*0.45, cost)
cost = np.where(BR, 0.6, cost)
# ---------------------------------------------------------------- 중앙
cx, cz = C['center']['pt']
if C['center']['kind'] == 'discs':   # 바람: 십자 돌길 끝 원판 넷 둘레(고원 높이)
    zz, xx = np.mgrid[0:SZ, 0:SX]; near = np.zeros((SZ, SX), bool)
    for (px, pz) in C['center']['discs']: near |= np.hypot(zz+Z0-pz, xx+X0-px) <= C['center']['r']
    SRC = near & ~block & nd.binary_dilation(ART, iterations=3) & ~BR
    PLAZA = np.zeros((SZ, SX), bool)
elif C['center']['kind'] == 'art':
    cm = np.zeros((SZ, SX), bool)
    for bx in C['center']['boxes']: cm |= box_mask(*bx)
    core = nd.binary_dilation(cm & ART, iterations=1) & cm
    ring = nd.binary_dilation(core, iterations=2) & ~core & ~block
    # 광장 둘레 중 걸어서 닿는 칸(높이차 1 안)
    SRC = ring
    PLAZA = np.zeros((SZ, SX), bool)
else:
    r0 = C['center']['r']
    zz, xx = np.mgrid[0:SZ, 0:SX]
    ang = np.arctan2(zz+Z0-cz, xx+X0-cx)
    rr = r0*(1+0.22*np.sin(2*ang+0.7)+0.14*np.sin(3*ang+2.1)+0.08*np.sin(5*ang+0.3))
    PLAZA = (np.hypot(zz+Z0-cz, xx+X0-cx) <= rr) & ~block
    lab, n = nd.label(PLAZA); PLAZA = lab == lab[P(cx, cz)] if lab[P(cx, cz)] else PLAZA
    if 'entrance' in C['center']:
        a, b, c, d = C['center']['entrance']; em = box_mask(a, b+1, c, d+2) & ~block; PLAZA |= em
    SRC = PLAZA.copy()
G = R.Grid(Hg, cost, block, flat=BR)
log('격자', SX, SZ, '막음', int(block.sum()), '다리 칸', int(BR.sum()))
NET = SRC.copy(); PARENT = -np.ones(SZ*SX, np.int64); KIND = np.zeros((SZ, SX), np.uint8)   # 1 큰 길, 2 가지, 3 고리
routes = []
def add_route(path, kind, name):
    """path: 목표 → 망 쪽 칸 목록"""
    for k, (z, x) in enumerate(path):
        i = z*SX+x
        if NET[z, x] and k > 0: break
        if k+1 < len(path):
            z2, x2 = path[k+1]; PARENT[i] = z2*SX+x2
        NET[z, x] = True
        if KIND[z, x] == 0 or kind < KIND[z, x]: KIND[z, x] = kind
    seg = []
    for (z, x) in path:
        seg.append((int(x+X0), int(z+Z0)))
        if NET[z, x] and len(seg) > 1 and (z, x) != path[0]: pass
    routes.append(dict(이름=name, 종류=int(kind), 시작=(int(path[0][1]+X0), int(path[0][0]+Z0)), 길이=len(path), 칸=seg[:k+1] if len(path) else seg))
def refresh():
    G.set_cost(np.where(NET, cost*0.30, cost))
MRNG = np.random.default_rng(2101)
def subroute(a, b, mg=18):
    z0, z1 = max(0, min(a[0], b[0])-mg), min(SZ, max(a[0], b[0])+mg+1); x0, x1 = max(0, min(a[1], b[1])-mg), min(SX, max(a[1], b[1])+mg+1)
    sl = (slice(z0, z1), slice(x0, x1))
    Gs = R.Grid(Hg[sl], cost[sl], G.block[sl], flat=BR[sl])
    Sm = np.zeros((z1-z0, x1-x0), bool); Sm[a[0]-z0, a[1]-x0] = True
    d, pred = Gs.from_sources(Sm)
    if not np.isfinite(d[b[0]-z0, b[1]-x0]): return None
    tr = Gs.trace(pred, b[0]-z0, b[1]-x0)[::-1]
    return [(z+z0, x+x0) for z, x in tr]
def meander(path, amp=(2.0, 5.5), gap=(14, 28)):
    """곧게 뻗은 길을 굽힘: 길을 따라 14–28칸마다 옆으로 2–5.5칸 비낀 점(간격·크기 제각각, 방향은 대개 번갈아)을 지나게 다시 찾음"""
    n = len(path)
    if n < 26: return path
    pts = [path[0]]; i = 0; sg = 1 if MRNG.random() < 0.5 else -1
    while True:
        i += int(MRNG.integers(*gap))
        if i >= n-10: break
        z, x = path[i]; za, xa = path[max(0, i-6)]; zb, xb = path[min(n-1, i+6)]
        tz, tx = zb-za, xb-xa; L = float(np.hypot(tz, tx))
        if L == 0: continue
        pz, px = tx/L, -tz/L
        sg = -sg if MRNG.random() < 0.72 else sg; a = MRNG.uniform(*amp)*sg
        for f in (1.0, 0.66, 0.33):
            zz, xx = int(round(z+pz*a*f)), int(round(x+px*a*f))
            if 0 <= zz < SZ and 0 <= xx < SX and not G.block[zz, xx] and abs(int(Hg[zz, xx])-int(Hg[z, x])) <= 2:
                pts.append((zz, xx)); break
    pts.append(path[-1])
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        sg_ = subroute(a, b)
        if sg_ is None: return path
        out += sg_[1:]
    return out
def route_to_net(targets, kind, name):
    d, pred = G.from_sources(NET)
    best = None
    for (z, x) in targets:
        if 0 <= z < SZ and 0 <= x < SX and np.isfinite(d[z, x]) and (best is None or d[z, x] < best[0]): best = (d[z, x], z, x)
    if best is None: log('못 이음', name); return None
    path = meander(G.trace(pred, best[1], best[2])); add_route(path, kind, name); refresh(); return best
# ---------------------------------------------------------------- 들목(바깥 길이 마을 테두리를 넘는 곳)
hull_pts = []
for e in ENT: hull_pts += [(e['x0'], e['z0']), (e['x1'], e['z1']), (e['x0'], e['z1']), (e['x1'], e['z0'])]
hull_pts += [(cx, cz)]
from scipy.spatial import ConvexHull
hp = np.array(hull_pts, float); hv = hp[ConvexHull(hp).vertices]
zim = Image.new('L', (SX, SZ), 0); ImageDraw.Draw(zim).polygon([(x-X0, z-Z0) for x, z in hv], fill=1)
HULL = np.array(zim, bool)
pad = C.get('zone_pad', 20)
dz_ = nd.distance_transform_edt(~HULL)
ZONE = dz_ <= pad+5*R.noise((SZ, SX), 14, 1611)
if VIL == '바람': ZONE = (GN > 200) & ~nd.binary_dilation(GN < 200, iterations=2) | BR
FLOOR = None
if 'floor' in C:   # 엘프: 고리 능선 안 분지 바닥(길정리 몫과 맞춘 상자 안)
    fo = C['floor']; fl = (GN <= fo['ymax']) | TRK | ART | WAT
    lab, n = nd.label(fl); fl = lab == lab[P(*fo['o'])]
    fl = nd.binary_fill_holes(fl) & box_mask(*fo['box'])
    # 가운데에서 보이는 곳만(능선을 넘지 않음): 방향마다 처음 능선(GN>ridge) 만나는 거리, 틈은 rmax
    ox, oz = fo['o']; rad = np.zeros(720)
    for k in range(720):
        a = k*np.pi/360; r = 0
        while r < fo['rmax']:
            x, z = int(round(ox+r*np.cos(a)))-X0, int(round(oz+r*np.sin(a)))-Z0
            if not (0 <= x < SX and 0 <= z < SZ) or GN[z, x] > fo['ridge']: break
            r += 1
        rad[k] = r
    rad = nd.minimum_filter1d(rad, 9, mode='wrap')
    zz, xx = np.mgrid[0:SZ, 0:SX]; aa = (np.round(np.mod(np.arctan2(zz+Z0-oz, xx+X0-ox), 2*np.pi)*360/np.pi).astype(int)) % 720
    fl &= np.hypot(zz+Z0-oz, xx+X0-ox) <= rad[aa]
    lab, n = nd.label(fl); fl = lab == lab[P(*fo['o'])]
    FLOOR = fl; ZONE = fl.copy()
ENTRY = []
for e in C.get('entries', []): ENTRY.append((e['이름'], [P(e['x'], e['z'])]))
if C.get('auto_entries', True) and VIL != '바람':
    edge = ZONE & ~nd.binary_erosion(ZONE, iterations=3)
    lab, n = nd.label(edge & OLD & ~block, np.ones((3, 3)))
    for i in range(1, n+1):
        zz, xx = np.nonzero(lab == i)
        if len(zz) < 2: continue
        # 테두리 바깥쪽 끝 칸
        k = np.argmin(nd.distance_transform_edt(ZONE)[zz, xx]); ENTRY.append((f'들목 {xx[k]+X0},{zz[k]+Z0}', [(zz[k], xx[k])]))
log('들목', [e[0] for e in ENTRY], '테두리 옛길 칸', int((ZONE & ~nd.binary_erosion(ZONE, iterations=3) & OLD).sum()))
OLDNET = np.zeros((SZ, SX), bool)
if C.get('keep_old'):   # 이미 깔린 마을 안 길(흙길)은 그대로 망으로 두고 재질만 바꾼다
    om = (isdp | D['STEP']) & ZONE & ~block
    lab, n = nd.label(om, np.ones((3, 3))); sz = nd.sum(om, lab, range(1, n+1))
    OLDNET = np.isin(lab, [i+1 for i, v in enumerate(sz) if v >= 15])
    NET |= OLDNET; KIND[OLDNET] = 1; refresh()
    log('옛 길 망', int(OLDNET.sum()))
for nm, tg in ENTRY: route_to_net(tg, 1, nm)
# ---------------------------------------------------------------- 고리(엘프): 경유점 사이를 차례로 잇는 순환로
LOOPPTS = []
if 'loop_auto' in C:
    la = C['loop_auto']; rng = np.random.default_rng(la.get('seed', 7))
    dfl = nd.distance_transform_edt(FLOOR)
    zz, xx = np.mgrid[0:SZ, 0:SX]; ang = np.arctan2(zz+Z0-la['o'][1], xx+X0-la['o'][0])
    K = la.get('n', 14)
    for k in range(K):
        a = -np.pi+k*2*np.pi/K+rng.uniform(-0.1, 0.1); tg = rng.uniform(*la['band'])
        dd = np.abs(np.angle(np.exp(1j*(ang-a))))
        cand = FLOOR & ~block & (dd < 0.06) & (np.abs(dfl-tg) < 2.5) & (GN <= la.get('ymax', 999))
        if not cand.any(): log('고리 경유점 없음', round(float(np.degrees(a))), round(float(tg), 1)); continue
        cz_, cx_ = np.nonzero(cand); j = np.argmin(np.abs(dfl[cz_, cx_]-tg)+0.02*np.hypot(cz_+Z0-la['o'][1], cx_+X0-la['o'][0]))
        LOOPPTS.append((int(cx_[j]+X0), int(cz_[j]+Z0)))
    C.setdefault('loops', []).append(dict(pts=LOOPPTS))
    log('고리 경유점', LOOPPTS)
for loop in C.get('loops', []):
    pts = [P(x, z) for x, z in loop['pts']]
    for a, b in zip(pts, pts[1:]+pts[:1]):
        S = np.zeros((SZ, SX), bool); S[a] = True
        d, pred = G.from_sources(S)
        if not np.isfinite(d[b]): log('고리 끊김', a, b); continue
        path = meander(G.trace(pred, *b), amp=(1.5, 4.5))
        for (z, x) in path: NET[z, x] = True; KIND[z, x] = 3 if KIND[z, x] in (0, 3) else KIND[z, x]
        routes.append(dict(이름='고리', 종류=3, 시작=(int(b[1]+X0), int(b[0]+Z0)), 길이=len(path), 칸=[(int(x+X0), int(z+Z0)) for z, x in path]))
    refresh()
for st_ in C.get('stubs', []):   # 마을 문 밖으로 나가는 짧은 길(망과 따로)
    S = np.zeros((SZ, SX), bool); a = P(*st_['from']); b = P(*st_['to']); block[a] = False; G.block = block; refresh(); S[a] = True
    d, pred = G.from_sources(S)
    if np.isfinite(d[b]):
        path = meander(G.trace(pred, *b))
        for (z, x) in path: NET[z, x] = True; KIND[z, x] = 1 if KIND[z, x] == 0 else KIND[z, x]
        routes.append(dict(이름=st_['이름'], 종류=1, 시작=(int(b[1]+X0), int(b[0]+Z0)), 길이=len(path)))
    else: log('못 이음', st_['이름'])
    refresh()
for sp in C.get('spokes_ang', []):   # 중앙 광장 → 고리(방향별 바큇살). 망 할인 없이 따로 찾음
    G.set_cost(np.where(PLAZA, cost*0.3, cost)); d, pred = G.from_sources(PLAZA)
    lz, lx = np.nonzero(KIND == 3)
    a = np.degrees(np.arctan2(lz+Z0-cz, lx+X0-cx)); dd = np.abs((a-sp+180) % 360-180)
    ok = (dd < 22) & np.isfinite(d[lz, lx])
    if not ok.any(): log('바큇살 못 이음', sp); continue
    j = np.argmin(np.where(ok, d[lz, lx], np.inf)); path = G.trace(pred, lz[j], lx[j])
    m = 0
    while m+1 < len(path) and NET[path[m+1]]: m += 1     # 고리 위를 따라 간 앞부분은 빼고 고리를 떠나는 곳부터
    path = meander(path[m:])
    add_route(path, 1, f'바큇살 {sp}°'); refresh()
    log('바큇살', sp, '길이', len(path), '고리 칸', int(lx[j]+X0), int(lz[j]+Z0))
# ---------------------------------------------------------------- 집: 망에 가장 가까운 집부터
todo = [(e['이름'], [P(f['x'], f['z']) for f in e['입구']], e['i']) for e in ENT if e['입구']]
for e in C.get('targets_extra', []): todo.append((e['이름'], [P(e['x'], e['z'])], -100))
HARD = ART | TRK | WAT | PROT
for nm, tg, i in todo:
    for (z, x) in tg:
        if 0 <= z < SZ and 0 <= x < SX:
            block[z, x] = False
            a, b, c, d = max(0, z-2), min(SZ, z+3), max(0, x-2), min(SX, x+3)
            block[a:b, c:d] &= HARD[a:b, c:d] | (GN[a:b, c:d] < 200 if VIL == '바람' else False)
G.block = block; refresh()
JOINED = {}
while todo:
    d, pred = G.from_sources(NET)
    sc = []
    for k, (nm, tg, i) in enumerate(todo):
        v = min([d[z, x] for z, x in tg if 0 <= z < SZ and 0 <= x < SX] or [np.inf]); sc.append(v)
    k = int(np.argmin(sc))
    nm, tg, i = todo.pop(k)
    if not np.isfinite(sc[k]): log('못 이음', nm); JOINED[f'{i} {nm}'] = None; continue
    z, x = min([(z, x) for z, x in tg if 0 <= z < SZ and 0 <= x < SX], key=lambda p: d[p])
    path = meander(G.trace(pred, z, x)); add_route(path, 2, nm); refresh()
    JOINED[f'{i} {nm}'] = dict(입구=(int(x+X0), int(z+Z0)), 새길이=len(path), 비용=round(float(sc[k]), 1))
    log('집', i, nm, JOINED[f'{i} {nm}'])
# ---------------------------------------------------------------- 지나는 수 → 폭
CNT = np.zeros(SZ*SX, np.int32)
starts = [(r['시작'][1]-Z0)*SX+(r['시작'][0]-X0) for r in routes if r['종류'] in (1, 2)]
for r, s in zip([r for r in routes if r['종류'] in (1, 2)], starts):
    i = s; w = 3 if r['종류'] == 1 else 1; seen = 0
    while i >= 0 and seen < 20000:
        CNT[i] += w; i = PARENT[i]; seen += 1
CNT = CNT.reshape(SZ, SX)
LINE = (NET & ~SRC if C['center']['kind'] in ('art', 'discs') else NET) & ~OLDNET
np.savez_compressed(os.path.join(HERE, f'노선_{VIL}.npz'), LINE=LINE, OLDNET=OLDNET, LOOPPTS=np.array(LOOPPTS).reshape(-1, 2), KIND=KIND, CNT=CNT, PLAZA=PLAZA, SRC=SRC, ZONE=ZONE, BLOCK=block, BR=BR, OLD=OLD, origin=np.array([X0, Z0]))
json.dump(dict(마을=VIL, 중앙=C['center']['label'], 들목=[e[0] for e in ENTRY], 이은집=JOINED, 노선=routes), open(os.path.join(HERE, f'노선_{VIL}.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
log('끝 중심선 칸', int(LINE.sum()))
