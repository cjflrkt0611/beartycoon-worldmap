# 16-0 화산동굴2: 빛 틈 넣기 → 뜬 조각 정리 → 항목별 검사(세계 쓰기 0)
# 입력 c2_F_중간.npz, c2_표.json, c2_수치_중간.json / 출력 c3_F.npz, c3_결과.json, c2_표.json(갱신)
import sys, json, math, collections, time
import numpy as np
from scipy import ndimage as ndi
from pathlib import Path
HERE = Path(__file__).resolve().parent; OLD = HERE.parent/'화산동굴'
sys.path.insert(0, str(OLD)); sys.path.insert(0, str(HERE.parent/'화산'))
import w보정_검사 as Q
from hc import NATURAL
T0 = time.time()
def log(*a): print(f'[{time.time()-T0:6.1f}s]', *a, flush=True)
TD = np.load(OLD/'w보정_T.npz'); T = TD['T']; X0, Z0, Y0 = [int(v) for v in TD['origin']]
A = np.load(OLD/'w보정_판독.npz')['A']
D2 = np.load(HERE/'c2_F_중간.npz'); F = D2['F']; ELEM = D2['ELEM']; TUNDOM = D2['TUNDOM']; TUNFL = D2['TUNFL']
K = json.load(open(HERE/'c2_표.json', encoding='utf8'))['keys']
M2 = json.load(open(HERE/'c2_수치_중간.json', encoding='utf8'))
IDX = {k: i for i, k in enumerate(K)}
def gid(key):
    if not key.startswith('minecraft:'): key = 'minecraft:'+key
    if key not in IDX: IDX[key] = len(K); K.append(key)
    return IDX[key]
LAVA_S = gid('lava[level=0]'); AIR = gid('air')
FEAT = np.load(OLD/'w설계.npz')['FEAT']; fallm = np.load(OLD/'w필드.npz')['fallm']; ro = np.load(OLD/'w필드.npz')['ro']
NY, NZ, NX = T.shape
def tables():
    NM = np.array([k.split('[')[0].split(':')[-1] for k in K])
    C = Q.cls(K)
    NONFULL = C['NONFULL'] | np.isin(NM, ['chest', 'amethyst_cluster', 'polished_blackstone_brick_wall', 'iron_bars'])
    EMIT = np.zeros(len(K), np.int16); EMIT[NM == 'lava'] = 15; EMIT[NM == 'magma_block'] = 3; EMIT[NM == 'amethyst_cluster'] = 5
    TR = C['AIR'] | NONFULL
    FULL = ~(C['AIR'] | C['LAVA'] | C['WATER'] | NONFULL | C['PASS'])
    return NM, C, NONFULL, EMIT, TR, FULL
NM, C, NONFULL, EMIT, TR, FULL = tables()
# 빛 계산 상자
by0, by1, bz0, bz1, bx0, bx1 = 80-Y0, 200-Y0, 815-Z0, 1450-Z0, 970-X0, 1185-X0
def light(Fs):
    Lg = EMIT[Fs].copy(); tr = TR[Fs]
    for _ in range(14):
        m = Lg.copy()
        m[1:] = np.maximum(m[1:], Lg[:-1]); m[:-1] = np.maximum(m[:-1], Lg[1:])
        m[:, 1:] = np.maximum(m[:, 1:], Lg[:, :-1]); m[:, :-1] = np.maximum(m[:, :-1], Lg[:, 1:])
        m[:, :, 1:] = np.maximum(m[:, :, 1:], Lg[:, :, :-1]); m[:, :, :-1] = np.maximum(m[:, :, :-1], Lg[:, :, 1:])
        Lg = np.where(tr, np.maximum(Lg, m-1), Lg)
    return Lg
NEWAREA = (TUNDOM | np.isin(ELEM, [1, 3]))      # 새 빛 틈을 둘 수 있는 열
def spawnable(Fs, As):
    a = C['AIR'][Fs] & ~C['AIR'][As]
    sp = np.zeros(Fs.shape, bool); sp[1:-1] = a[1:-1] & C['AIR'][Fs][2:] & FULL[Fs][:-2]
    return sp
NAT = np.isin(NM, list(NATURAL)) & ~np.isin(NM, ['lava', 'water'])
OURFILL = np.isin(NM, ['stone', 'tuff', 'basalt', 'smooth_basalt', 'blackstone', 'obsidian', 'polished_basalt'])
GAPS = []
for rnd in range(30):
    NM, C, NONFULL, EMIT, TR, FULL = tables()
    Fs = F[by0:by1, bz0:bz1, bx0:bx1]; As = A[by0:by1, bz0:bz1, bx0:bx1]
    Lg = light(Fs); sp = spawnable(Fs, As)
    dark = sp & (Lg == 0)
    nd = int(dark.sum()); log('돌림', rnd, '빛0 몹자리', nd, '몹자리', int(sp.sum()))
    if nd == 0: break
    # 후보: 바닥 칸(벽 발치), 네 옆 같은 높이 꽉 참, 밑 꽉 참, 위 2칸 공기
    solid = FULL[Fs] & ~C['LAVA'][Fs]
    cand = np.zeros(Fs.shape, bool)
    cand[1:-2] = (NAT | OURFILL)[Fs[1:-2]] & C['AIR'][Fs[2:-1]] & C['AIR'][Fs[3:]] & solid[:-3]
    for ax_, s_ in ((1, 1), (1, -1), (2, 1), (2, -1)):
        cand &= np.roll(solid, s_, ax_)
    wallc = np.zeros(Fs.shape, np.int8)
    up = np.zeros(Fs.shape, bool); up[:-3] = solid[1:-2] & solid[2:-1] & solid[3:]     # 위 3칸 고체(=벽)
    air1 = np.zeros(Fs.shape, bool); air1[:-1] = C['AIR'][Fs[1:]]
    for ax_, s_ in ((1, 1), (1, -1), (2, 1), (2, -1)):
        cand &= np.roll(air1 | up, s_, ax_)          # 옆은 같은 높이 바닥이거나 벽(한 칸 단 자리 아님)
    for da in (-1, 0, 1):
        for db in (-1, 0, 1):
            if da or db: wallc += np.roll(np.roll(up, da, 1), db, 2)
    cand &= (wallc >= (2 if rnd < 26 else 1))
    cand &= NEWAREA[bz0:bz1, bx0:bx1][None]
    near_bad = ndi.binary_dilation(np.isin(NM, ['chest', 'iron_bars', 'polished_blackstone_brick_wall', 'amethyst_cluster'])[Fs], iterations=2)
    cand &= ~near_bad
    # 이미 놓은 틈에서 3칸 안은 이음(같은 틈 늘이기)만
    lab, n = ndi.label(dark, structure=np.ones((3, 3, 3)))
    cz = np.argwhere(cand)
    if not len(cz): log('후보 없음'); break
    from scipy.spatial import cKDTree
    kd = cKDTree(cz*np.array([2.0, 1, 1]))
    com = ndi.center_of_mass(dark, lab, range(1, n+1))
    used = set(); placed = 0
    for c_ in com:
        dd, j = kd.query(np.array(c_)*np.array([2.0, 1, 1]))
        if dd > (22 if rnd < 26 else 34): continue
        p = tuple(cz[j])
        if p in used: continue
        grp = [p]
        # 벽 따라 1–2칸 더(같은 높이 이웃 후보)
        for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (p[0], p[1]+da, p[2]+db)
            if len(grp) < 1+int(rnd % 3 != 2)+int(rnd % 2) and 0 <= q[1] < cand.shape[1] and 0 <= q[2] < cand.shape[2] and cand[q]: grp.append(q)
        for q in grp:
            used.add(q); F[q[0]+by0, q[1]+bz0, q[2]+bx0] = LAVA_S; placed += 1
        GAPS.append([[int(q[2]+bx0+X0), int(q[0]+by0+Y0), int(q[1]+bz0+Z0)] for q in grp])
    log('  놓은 틈칸', placed)
    if placed == 0: break
# 남은 빛 0 자리: 바닥이 아닌 곳(벽 홈·기둥 위)이면 그 칸을 원래 바위로 메움
Fs = F[by0:by1, bz0:bz1, bx0:bx1]; As = A[by0:by1, bz0:bz1, bx0:bx1]
Lg = light(Fs); sp = spawnable(Fs, As); dark = sp & (Lg == 0)
left = [[int(x+bx0+X0), int(y+by0+Y0), int(z+bz0+Z0)] for y, z, x in np.argwhere(dark)]
log('남은 빛0', len(left), left[:10])
# 남은 자리(넓은 방 가운데 등): 둘레 1칸 턱을 두른 작은 용암 샘(1칸)
SPRINGS = []
BLKI = gid('blackstone')
NM, C, NONFULL, EMIT, TR, FULL = tables()
labd, nd_ = ndi.label(dark, structure=np.ones((3, 3, 3)))
for c_ in ndi.center_of_mass(dark, labd, range(1, nd_+1)):
    cy, cz_, cx = [int(round(v)) for v in c_]
    best = None
    for dz in range(-4, 5):
        for dx in range(-4, 5):
            for dy in (-1, 0, 1):
                y, z, x = cy+dy+by0, cz_+dz+bz0, cx+dx+bx0
                fy = y-1                       # 바닥 블록
                if not (C['AIR'][F[y, z, x]] and C['AIR'][F[y+1, z, x]] and FULL[F[fy, z, x]] and FULL[F[fy-1, z, x]]): continue
                ok = all(FULL[F[fy, z+a, x+b]] and not C['LAVA'][F[fy, z+a, x+b]] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                ok = ok and all(C['AIR'][F[y, z+a, x+b]] or FULL[F[y, z+a, x+b]] for a in (-1, 0, 1) for b in (-1, 0, 1))
                if ok and (best is None or abs(dx)+abs(dz) < best[0]): best = (abs(dx)+abs(dz), fy, z, x)
    if best is None: continue
    _, fy, z, x = best
    F[fy, z, x] = LAVA_S; ring = 0
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if (a or b) and C['AIR'][F[fy+1, z+a, x+b]]: F[fy+1, z+a, x+b] = BLKI; ring += 1
    SPRINGS.append([int(x+X0), int(fy+Y0), int(z+Z0), ring])
NM, C, NONFULL, EMIT, TR, FULL = tables()
Fs = F[by0:by1, bz0:bz1, bx0:bx1]
Lg = light(Fs); sp = spawnable(Fs, As); dark = sp & (Lg == 0)
left = [[int(x+bx0+X0), int(y+by0+Y0), int(z+bz0+Z0)] for y, z, x in np.argwhere(dark)]
log('용암 샘', SPRINGS, '뒤 남은 빛0', len(left))
# 그래도 남은 자리: 발밑 블록을 마그마로(빛 3, 불에 안 타는 몹 말고는 나지 않음)
MAGF = []
MAG = gid('magma_block')
for x, y, z in left:
    F[y-1-Y0, z-Z0, x-X0] = MAG; MAGF.append([x, y-1, z])
NM, C, NONFULL, EMIT, TR, FULL = tables()
Fs = F[by0:by1, bz0:bz1, bx0:bx1]
Lg = light(Fs); sp = spawnable(Fs, As); dark = sp & (Lg == 0)
left = [[int(x+bx0+X0), int(y+by0+Y0), int(z+bz0+Z0)] for y, z, x in np.argwhere(dark)]
log('마그마 바닥', MAGF, '뒤 남은 빛0', len(left))
R = dict(빛=dict(용암샘=SPRINGS, 마그마바닥=MAGF, 틈묶음=len(GAPS), 틈칸=sum(len(g) for g in GAPS), 남은빛0=len(left), 남은빛0예=left[:20], 몹자리=int(sp.sum()),
                빛1to7비율=round(float(((Lg >= 1) & (Lg <= 7) & sp).sum()/max(sp.sum(), 1)*100), 1)))
# ------------------------------------------------------------------------- 뜬 조각 정리(바뀐 곳 둘레, 자연 바위만 공기로)
sub = F[by0:by1, bz0:bz1, bx0:bx1]
solidm = ~(C['AIR'][sub] | C['LAVA'][sub] | C['WATER'][sub] | C['PASS'][sub])
lab, n = ndi.label(solidm)
border = np.unique(np.concatenate([lab[0].ravel(), lab[-1].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()]))
chg = sub != T[by0:by1, bz0:bz1, bx0:bx1]
dch = ndi.binary_dilation(chg, iterations=1)
objs = ndi.find_objects(lab); flo = []
bset = set(border.tolist())
for i, sl in enumerate(objs):
    if sl is None or (i+1) in bset: continue
    m = lab[sl] == i+1
    if (dch[sl] & m).any(): flo.append((i+1, sl, int(m.sum())))
nf = 0; flo_ex = []
for i, sl, sz in flo:
    m = lab[sl] == i+1
    p = np.argwhere(m)[0]+[s.start for s in sl]
    flo_ex.append([int(p[2]+bx0+X0), int(p[0]+by0+Y0), int(p[1]+bz0+Z0), sz])
    sub[sl][m & NAT[sub[sl]]] = AIR; nf += int((m & NAT[sub[sl]]).sum())
R['뜬조각정리'] = dict(덩어리=len(flo), 칸=nf, 예=flo_ex[:10])
log('뜬 조각', R['뜬조각정리'])
NM, C, NONFULL, EMIT, TR, FULL = tables()
np.savez_compressed(HERE/'c3_F.npz', F=F, ELEM=ELEM, TUNDOM=TUNDOM, TUNFL=TUNFL, origin=np.array([X0, Z0, Y0]))
json.dump(dict(keys=K), open(HERE/'c2_표.json', 'w', encoding='utf8'), ensure_ascii=False)
# ------------------------------------------------------------------------- 검사
CHG = F != T
R['바뀐칸'] = int(CHG.sum())
R['함정'], trap, walkw = Q.traps(A, F, K)
np.save(HERE/'c3_trap.npy', np.array(trap) if trap else np.zeros((0, 3), int))
log('함정', R['함정']['못나오는칸'], R['함정']['걸어닿는칸'])
R['함정_전(지금)'] = Q.traps(A, T, K)[0]
R['검사'] = Q.full_checks(A, F, T, K, fallm)
R['검사'].pop('빛', None)
R['못'] = Q.pool_shape(A, F, K)[0]; R['못_전'] = Q.pool_shape(A, T, K)[0]
# 닿음
def reach(x, z, ylo, yhi):
    return any((x, y, z) in walkw for y in range(ylo, yhi+1))
ST = M2['ST']
tgt = {}
for c in M2['상자']:
    x, y, z = c['x'], c['y'], c['z']
    tgt[c['곳']] = any(reach(x+dx, z+dz, y-1, y+1) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
bx_, by_, bz_ = ST['가']['전망발판가운데']; tgt['가 전망 발판'] = any(reach(bx_+dx, bz_+dz, by_-1, by_+1) for dx in (-1, 0, 1) for dz in (-1, 0, 1))
tgt['남 입구'] = reach(1006, 1432, 86, 92)
R['걸어닿음'] = tgt
# 지킬 것
art = ~(C['AIR'] | C['LAVA'] | C['WATER'] | np.isin(NM, list(NATURAL)))
R['지킬것'] = dict(인공블록바뀜=int((CHG & art[T]).sum()))
for f, nm in ((1, '① 발판'), (2, '② 균열·다리'), (3, '③ 옆방'), (4, '④ 기둥'), (5, '⑤ 낮은 턱'), (6, '⑥ 광맥')):
    R['지킬것'][nm+' 열 바뀐칸'] = int((CHG & (FEAT == f)[None]).sum())
yv = np.arange(NY)[:, None, None]+Y0
R['지킬것']['분화구못_용암칸바뀜'] = int((CHG & C['LAVA'][A] & (yv > 200)).sum())
R['지킬것']['쇠창살(옛)바뀜'] = int((CHG & np.isin(NM, ['iron_bars'])[T]).sum())
# 하늘 트인 칸
openab = np.zeros(T.shape, bool); openab[-1] = C['AIR'][T[-1]]
for y in range(NY-2, -1, -1): openab[y] = openab[y+1] & C['AIR'][T[y+1]]
R['지킬것']['산겉면(하늘트인칸)바뀜'] = int((CHG & openab).sum())
# 덮개: 새 공기 칸 위 겉까지 최소 두께
newair = C['AIR'][F] & ~C['AIR'][T]
gtop = NY-1-np.argmax((~C['AIR'][T])[::-1], 0)+Y0
ys, zs, xs = np.nonzero(newair)
cov = gtop[zs, xs]-(ys+Y0)
R['덮개최소'] = int(cov.min()) if len(cov) else None
R['새공기칸'] = int(len(ys))
# 떨어지면 죽는 자리(요소 열, 걷는 칸 옆에 10칸↑ 낙차나 용암, 그 옆 칸이 공기·난간 없음)
NMv = NM
kerbtop = {tuple(v) for v in M2['턱위']}
def dangers(G, walkset):
    out = []; gn = set()
    for x, y, z in walkset:
        a, b = z-Z0, x-X0
        if ELEM[a, b] not in (1, 2) or (x, y, z) in kerbtop: continue
        for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if not (C['AIR'][G[y-Y0, a+da, b+db]] and C['AIR'][G[y-Y0+1, a+da, b+db]]): continue
            d = 0
            while d < 80 and C['AIR'][G[y-Y0-1-d, a+da, b+db]]: d += 1
            lav = C['LAVA'][G[y-Y0-1-d, a+da, b+db]]
            if (lav and d >= 3) or d >= 10: out.append((x, y, z, d, bool(lav)))
            elif lav: gn.add((x, y, z))
    return out, gn
dang, gapnb = dangers(F, walkw)
_, _, walk_before = Q.traps(A, T, K)
dang_b, _ = dangers(T, walk_before)
db_set = {(x, y, z) for x, y, z, d, l in dang_b}
dang_new = [v for v in dang if (v[0], v[1], v[2]) not in db_set]
R['낙사자리_전(같은 열, 지금 정본)'] = len(dang_b)
dang = dang_new
R['안전장치없는낙사자리'] = dict(수=len(dang), 예=dang[:20])
R['요소안_빛틈옆걷는칸(1칸깊이용암)'] = len(gapnb)
# 투어 자리(옛 11곳)
tour = json.load(open(OLD/'w투어.json', encoding='utf8')); tp = []
for t in tour:
    x, y, z = [int(v) for v in t['tp'].split()[2:5]]
    ok = bool(C['SUP'][F[y-1-Y0, z-Z0, x-X0]] and C['PASS'][F[y-Y0, z-Z0, x-X0]] and C['PASS'][F[y+1-Y0, z-Z0, x-X0]])
    tp.append(dict(자리=t['자리'], 설수있음=ok))
R['옛투어'] = tp
json.dump(dict(R=R, 틈=GAPS), open(HERE/'c3_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
log(json.dumps({k: v for k, v in R.items() if k not in ('옛투어',)}, ensure_ascii=False, default=str)[:6000])
