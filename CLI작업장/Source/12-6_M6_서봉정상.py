"""12-6 M6 쌍둥이산 서봉 정상(난간 있는 안) 적용·검사. 설계 = Editing\\12-2\\M6_설계.npz (vol_before≠vol_after 칸만 얹음).
쓰는 곳: 월드\\정본작업본_12-6\\region (정본 백업 20261127_1429 의 r.3.7 사본) 뿐.
사용: 12-6_M6_서봉정상.py [apply|verify]"""
import sys, importlib.util, json, collections, shutil, time
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
sp = importlib.util.spec_from_file_location('c121', str(Path(__file__).with_name('12-1_공통.py'))); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from scipy import ndimage as nd
io = C.io
C.SRC = C.ROOT.parent / 'output/월드정본/BearTycoon_W07_건축배치_정본_20261128_0100/dimensions/minecraft/overworld/region'   # 4차부터 새 기준
C.DST = C.ROOT / '월드/정본작업본_12-6/region'; C.ED = C.ROOT / 'Editing/12-6'; C.PV = C.ROOT / 'Preview/12-6'
for p in (C.DST, C.ED, C.PV): p.mkdir(parents=True, exist_ok=True)
mode = sys.argv[1] if len(sys.argv) > 1 else 'verify'
REGN = 'r.3.7.mca'
DZ = np.load(sys.argv[2] if len(sys.argv) > 2 else C.ROOT / 'Editing/12-2/M6_설계.npz')
print('설계', sys.argv[2] if len(sys.argv) > 2 else '12-2/M6_설계.npz')
OX, OY, OZ = [int(v) for v in DZ['vol_origin_xyz']]
VB, VA = DZ['vol_before'], DZ['vol_after']
NY, NZ, NX = VB.shape


def gid(key):
    name, _, pr = key.partition('[')
    props = dict(kv.split('=') for kv in pr.rstrip(']').split(',')) if pr else {}
    return C.R.get(name, **props)


LUT = np.array([gid(str(k)) for k in DZ['vol_keys']], np.int32)
GB, GA = LUT[VB], LUT[VA]
DIFF = GB != GA

if mode == 'apply':
    d = C.DST / REGN
    shutil.copy2(C.SRC / REGN, d)
    h = C.sha(d); assert h == C.sha(C.SRC / REGN)
    with open(C.QA / '12-6_시작해시.txt', 'a', encoding='utf8') as f: f.write(REGN + chr(9) + h + chr(9) + '원본=사본' + chr(9) + time.strftime('%Y-%m-%d %H:%M:%S') + chr(10))
    B = C.Box(OX, OZ, OX + NX, OZ + NZ, OY, OY + NY)
    same = (B.V == GB)
    print('설계의 "전"과 정본 백업 일치', int(same.sum()), '/', same.size, '· 바꿀 칸', int(DIFF.sum()))
    assert same.all(), '설계 기준과 원본이 다름 → 쓰지 않음'
    B.V[DIFF] = GA[DIFF]
    B.save('M6')
    sys.exit(0)

# ============================== verify ==============================
out = {}
names_all = lambda: np.array(io.REG.names)
# 1) 설계 일치율
B = C.Box(OX, OZ, OX + NX, OZ + NZ, OY, OY + NY)
names, kind = C.tables()
out['설계 일치'] = [int((B.V == GA).sum()), int(GA.size)]
print('설계와 블록 일치', out['설계 일치'], '바뀌어야 할 칸 중 일치', int((B.V[DIFF] == GA[DIFF]).sum()), '/', int(DIFF.sum()))
# 2) 리전 전체 비교
raw0 = (C.SRC / REGN).read_bytes(); raw1 = (C.DST / REGN).read_bytes()
st = collections.Counter(); X, Y, Z, A, Bf = [], [], [], [], []
for i in range(1024):
    p0, p1 = io.payload(raw0, i), io.payload(raw1, i)
    st['청크0'] += p0 is not None; st['청크1'] += p1 is not None
    if p0 is None or p0 == p1: continue
    _, r0 = io.parse(p0); _, r1 = io.parse(p1)
    v0, v1 = io.chunk_volume(r0), io.chunk_volume(r1); d = v0 != v1
    be0 = len(r0['block_entities'][1][1]) if 'block_entities' in r0 else 0; be1 = len(r1['block_entities'][1][1]) if 'block_entities' in r1 else 0
    st['블록 엔티티 수 다른 청크'] += be0 != be1
    if not d.any(): st['칸 변화 없이 다시 쓴 청크'] += 1; continue
    st['바뀐 청크'] += 1
    names = np.array(io.REG.names); kind = np.array([C.kind_of(n) for n in io.REG.names], np.int8)
    ys, zs, xs = np.nonzero(d); cx, cz = 3 * 32 + (i & 31), 7 * 32 + (i >> 5)
    wx, wz, wy = xs + cx * 16, zs + cz * 16, ys - 64
    X.append(wx); Y.append(wy); Z.append(wz); A.append(v0[d]); Bf.append(v1[d])
    inb = (wx >= OX) & (wx < OX + NX) & (wz >= OZ) & (wz < OZ + NZ) & (wy >= OY) & (wy < OY + NY)
    st['설계 상자 밖 변경'] += int((~inb).sum())
    k0, k1 = kind[v0], kind[v1]
    st['물·용암 칸 변경'] += int((d & (k0 == 1)).sum()); st['새 유체'] += int((d & (k1 == 1)).sum())
    st['나무 칸 변경'] += int((d & ((k0 == 3) | (k1 == 3))).sum())
    st['전에 인공이던 칸 변경'] += int((d & (k0 == 5)).sum())
    st['새 인공 블록(계단·반블록)'] += int((d & (k1 == 5)).sum())
    st['덮개(풀·눈 층) 칸 변경'] += int((d & (k0 == 2)).sum())
    ba1 = np.zeros_like(d); ba1[1:] = (k1[:-1] == 0)
    st['새 고체 칸 밑이 공기'] += int((d & (k1 >= 4) & ba1).sum())
    up = np.zeros_like(d); up[:-1] = d[1:]            # 바뀐 칸의 바로 아래
    st['새로 뜬 덮개·중력 블록'] += int(((k1 == 2) | np.isin(names[v1], ['sand', 'gravel', 'red_sand'])).__and__(ba1).__and__(d | np.roll(d, 1, 0)).sum())
print(dict(st))
keys = np.array(io.REG.keys)
x_, y_, z_ = np.concatenate(X), np.concatenate(Y), np.concatenate(Z); a_, b_ = np.concatenate(A), np.concatenate(Bf)
np.savez_compressed(C.ED / '바뀐칸_r.3.7.npz', x=x_.astype(np.int32), y=y_.astype(np.int16), z=z_.astype(np.int32), 전=keys[a_].astype(str), 후=keys[b_].astype(str))
names = np.array(io.REG.names)
print('바뀐 칸', len(x_), 'x', x_.min(), x_.max(), 'y', y_.min(), y_.max(), 'z', z_.min(), z_.max())
pr = collections.Counter(zip(names[a_].tolist(), names[b_].tolist())); print('전→후', pr.most_common(20))
out['리전'] = {k: int(v) for k, v in st.items()}; out['바뀐칸'] = int(len(x_)); out['전후'] = [(a, b, c) for (a, b), c in pr.most_common(30)]
(C.ROOT / '산출물/12-6_변경리전.txt').write_text(REGN + chr(10), encoding='utf8')
(C.QA / '12-6_저장해시.txt').write_text(REGN + chr(9) + C.sha(C.DST / REGN) + chr(9) + '바뀜' + chr(9) + time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((C.DST / REGN).stat().st_mtime)) + chr(10), encoding='utf8')

# 2-1) 처마(밑이 빈 새 고체)와 떨어진 덩어리
kd_ = np.array([C.kind_of(n) for n in io.REG.names])
Bw = C.Box(OX - 8, OZ - 8, OX + NX + 8, OZ + NZ + 8, OY - 40, OY + NY)
sol = kd_[Bw.V] >= 4
lab, n = nd.label(sol); szs = nd.sum(sol, lab, np.arange(1, n + 1)); main = int(np.argmax(szs)) + 1
newsol = np.zeros_like(sol); newsol[40:, 8:-8, 8:-8] = DIFF & (kd_[GA] >= 4)
print('새 고체 칸', int(newsol.sum()), '중 큰 땅덩어리에 붙지 않은(떨어진) 칸', int((newsol & (lab != main)).sum()), '· 떨어진 덩어리 수(상자 전체, 전부터 있던 것 포함)', n - 1)
out['떨어진새고체'] = int((newsol & (lab != main)).sum())
# 2-2) 처마·재질 덩어리
A_ = kd_[B.V] >= 4; B0_ = kd_[GB] >= 4; new_ = A_ & ~B0_
ba_ = np.zeros_like(A_); ba_[1:] = ~A_[:-1]
ov_ = new_ & ba_
nb_ = np.zeros_like(A_)
for dz_ in (-1, 0, 1):
    for dx_ in (-1, 0, 1):
        if dz_ or dx_: nb_ |= np.roll(np.roll(A_, dz_, 1), dx_, 2)
nbl_ = np.zeros_like(A_); nbl_[1:] = nb_[:-1]
nb4_ = np.zeros_like(A_)
for ax_, sh_ in ((1, 1), (1, -1), (2, 1), (2, -1)): nb4_ |= np.roll(A_, sh_, ax_)
nb4l_ = np.zeros_like(A_); nb4l_[1:] = nb4_[:-1]
print('처마(밑이 빈 새 고체)', int(ov_.sum()), '· 2칸 이상 내민 처마', int((ov_ & ~nbl_).sum()), '· 대각으로만 받쳐진 처마(밑 층 4방 이웃이 모두 빔)', int((ov_ & ~nb4l_).sum()))
out['대각처마'] = int((ov_ & ~nb4l_).sum())
# 5×5 민면(새 블록이 절반 넘게 낀 드러난 수직면)
faces_ = []
for ax_, sh_, nm_ in ((2, 1, '동'), (2, -1, '서'), (1, 1, '남'), (1, -1, '북')):
    ex_ = A_ & ~np.roll(A_, -sh_, ax_)
    for i_ in range(1, A_.shape[ax_] - 1):
        pa_ = ex_[:, :, i_] if ax_ == 2 else ex_[:, i_, :]
        if pa_.sum() < 25: continue
        pn_ = (new_[:, :, i_] if ax_ == 2 else new_[:, i_, :]) & pa_
        full_ = nd.uniform_filter(pa_.astype(np.float32), 5, mode='constant') > 0.999
        cn_ = nd.uniform_filter(pn_.astype(np.float32), 5, mode='constant') * 25
        if (full_ & (cn_ >= 13)).any(): faces_.append((nm_, int(i_ + (OX if ax_ == 2 else OZ))))
print('5×5 민면(새 블록 13칸↑ 낀 것)', len(faces_), faces_)
out['민면5x5'] = faces_
# 낙하: 걷는 칸(마루·계단)에서 4방 이웃으로 4칸 넘게 떨어지는 변
if 'pfeet' in DZ.files:
    walk_ = np.full(DZ['plateau'].shape, -999); walk_[DZ['plateau']] = 248; walk_[DZ['pm']] = DZ['pfeet'][DZ['pm']]
    drops_ = []; dmax_ = 0
    for a_, b_ in zip(*np.nonzero(walk_ > -999)):
        f_ = int(walk_[a_, b_])
        for dz_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            col_ = A_[:, a_ + dz_, b_ + dx_]
            if col_[f_ - OY] or col_[f_ + 1 - OY]: continue
            bl_ = np.nonzero(col_[:f_ - OY])[0]; d_ = f_ - (int(bl_.max()) + OY + 1) if len(bl_) else 99
            dmax_ = max(dmax_, d_)
            if d_ > 4: drops_.append((int(b_ + OX), f_, int(a_ + OZ), d_))
    st_ = [d for d in drops_ if d[1] < 248]; pl_d = [d for d in drops_ if d[1] >= 248]
    print('걷는 칸', int((walk_ > -999).sum()), '· 계단 구간에서 4칸 넘게 떨어지는 변', len(st_), st_[:5], '· 마루 가장자리에서 4칸 넘게 떨어지는 변(허용)', len(pl_d), '가장 큰', max([d[3] for d in pl_d] + [0]))
    out['낙하'] = dict(계단변=len(st_), 마루변=len(pl_d), 마루최대=max([d[3] for d in pl_d] + [0]))
    if 'curb' in DZ.files:
        print('턱: 마루 가장자리 1칸', int(DZ['curb'].sum()), '· 계단 서쪽 1칸', int(DZ['west'].sum()), '· 계단 옆 높은(2–3칸)', int(DZ['tall'].sum()))
        out['턱'] = dict(마루1칸=int(DZ['curb'].sum()), 계단서쪽1칸=int(DZ['west'].sum()), 계단옆높은=int(DZ['tall'].sum()))
    # 전망: 마루 칸마다 눈높이 수평선(북서 90°, 2° 간격 46개)이 24칸 안에 막히지 않는 비율
    PLv = DZ['plateau']; zs_v, xs_v = np.nonzero(PLv); th_ = np.radians(np.arange(180, 271, 2)); vals_ = []
    Bv = C.Box(OX - 30, OZ - 30, OX + NX + 30, OZ + NZ + 30, OY, OY + NY); Sv = kd_[Bv.V] >= 4
    for a_, b_ in zip(zs_v, xs_v):
        ex_, ey_, ez_ = b_ + OX + .5, 248 + 1.62, a_ + OZ + .5; op_ = np.ones(len(th_), bool)
        for t_ in np.arange(0.3, 24.0, 0.25):
            ix_ = np.floor(ex_ + np.cos(th_) * t_).astype(int) - (OX - 30); iz_ = np.floor(ez_ + np.sin(th_) * t_).astype(int) - (OZ - 30)
            op_ &= ~Sv[int(ey_) - OY, iz_, ix_]
        vals_.append(op_.mean())
    vals_ = np.array(vals_); c_ = int(np.argmin(np.hypot(zs_v - zs_v.mean(), xs_v - xs_v.mean())))
    print('전망(북서 90° 수평선이 24칸 안에 안 막히는 비율): 마루 평균', round(float(vals_.mean()), 2), '가운데 칸', round(float(vals_[c_]), 2), '최소', round(float(vals_.min()), 2), '· 60%↑인 마루 칸', int((vals_ >= 0.6).sum()), '/', len(vals_))
    out['전망'] = dict(평균=round(float(vals_.mean()), 2), 가운데=round(float(vals_[c_]), 2), 최소=round(float(vals_.min()), 2), 칸60=int((vals_ >= 0.6).sum()))
out['처마'] = [int(ov_.sum()), int((ov_ & ~nbl_).sum())]
for nm_ in ('cobblestone', 'mossy_cobblestone'):
    m3 = DIFF & (names[GA] == nm_); m2 = m3.any(0); lab2, n2_ = nd.label(m2)
    print('  새', nm_, int(m3.sum()), '칸, 위에서 본 덩어리(기둥)', sorted(nd.sum(m2, lab2, np.arange(1, n2_ + 1)).astype(int).tolist(), reverse=True) if n2_ else [], '3차원 덩어리', sorted(np.bincount(nd.label(m3)[0].ravel())[1:].tolist(), reverse=True))
# 3) 계단 방향
DIRV = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
bad = []; nst = 0
props = io.REG.props
for y, z, x in zip(*np.nonzero(DIFF)):
    b = B.V[y, z, x]
    if not names[b].endswith('_stairs'): continue
    nst += 1; dx, dz = DIRV[props[b]['facing']]
    def at(yy, zz, xx):
        return B.V[yy, zz, xx] if (0 <= yy < NY and 0 <= zz < NZ and 0 <= xx < NX) else C.AIR
    kd = np.array([C.kind_of(n) for n in io.REG.names])
    fwd, fwd_up, fwd_up2 = at(y, z + dz, x + dx), at(y + 1, z + dz, x + dx), at(y + 2, z + dz, x + dx)
    back, back_dn = at(y, z - dz, x - dx), at(y - 1, z - dz, x - dx)
    ok_f = (names[fwd_up].endswith('_stairs') and props[fwd_up].get('facing') == props[b]['facing']) or (kd[fwd] >= 4 and kd[fwd_up] < 4) or (kd[fwd_up] >= 4 and kd[fwd_up2] < 4)
    ok_b = kd[back] < 4 and kd[back_dn] >= 4
    ok_p = props[b].get('half') == 'bottom' and props[b].get('shape') == 'straight' and props[b].get('waterlogged') == 'false'
    if not (ok_f and ok_b and ok_p): bad.append((int(x + OX), int(y + OY), int(z + OZ), props[b]['facing'], bool(ok_f), bool(ok_b), bool(ok_p)))
print('계단', nst, '방향·모양 어긋남', len(bad), bad[:6])
slabs = [(int(x + OX), int(y + OY), int(z + OZ), props[B.V[y, z, x]]) for y, z, x in zip(*np.nonzero(DIFF)) if names[B.V[y, z, x]].endswith('_slab')]
print('반블록', len(slabs), collections.Counter(json.dumps(s[3], sort_keys=True) for s in slabs))
out['계단'] = dict(개수=nst, 어긋남=len(bad), 반블록=len(slabs))

# 4) 걷기·딜각 (시안 검사 코드 m6lib 를 저장된 리전에 다시 돌림)
sys.path.insert(0, str(C.ROOT / 'Editing/12-2'))
import m6lib as M
import M6 as M6s
def volume(src):
    b = C.Box(M.X0, M.Z0, M.X1, M.Z1, M.Y0, M.Y1, src=src)
    return b.V
V1 = volume(False); V0 = volume(True)
keysl = list(io.REG.keys)
nm, solid, climb, water = M.classify(keysl)
fpts, nfloor = M.floor_points(V0, nm)
_S0 = solid[V0]; _gy = (V0.shape[0] - 1 - np.argmax(_S0[::-1], 0)) + M.Y0
_zz, _xx = np.mgrid[M.Z0:M.Z1, M.X0:M.X1]
_gm = (_xx >= 1760) & (_xx <= 1800) & (_zz < 3804) & (_zz >= 3720) & (_gy == 64) & (_xx % 2 == 0) & (_zz % 2 == 0)
_p = np.stack([_xx[_gm] + .5, np.full(int(_gm.sum()), 65.0), _zz[_gm] + .5], 1)
fpts = np.concatenate([fpts, (_p + [0, 1.5, 0]).astype(np.float32), (_p + [0, 3.0, 0]).astype(np.float32)])
print('보스 바닥 칸', nfloor, '+ 북쪽 골 바닥', int(_gm.sum()), '열 · 검사 점', len(fpts))
SUM, FL, BOX, SEED = M6s.SUM, M6s.FL, M6s.BOX, M6s.SEED
PL = DZ['plateau']

def analyse(V, radius, ladders=True):
    S = solid[V]; cl = climb[V] if ladders else np.zeros_like(S)
    R, stn = M.reach(S, cl, water[V], SEED, BOX)
    by0, bz0, bx0 = BOX[4], BOX[1], BOX[0]
    yy, zz, xx = np.nonzero(stn); Xw = xx + bx0; Zw = zz + bz0; Yf = yy + by0
    near = np.hypot(Xw + .5 - (SUM[0] + .5), Zw + .5 - (SUM[1] + .5)) <= radius
    return S, R, dict(X=Xw[near], Z=Zw[near], Y=Yf[near], rch=R[yy[near], zz[near], xx[near]])

res = {}
for rad in (16, 40):
    S0, R0, c0 = analyse(V0, rad); S1, R1, c1 = analyse(V1, rad)
    key0 = set(zip(c0['X'][c0['rch']].tolist(), c0['Y'][c0['rch']].tolist(), c0['Z'][c0['rch']].tolist()))
    new = np.array([(x, y, z) not in key0 for x, y, z in zip(c1['X'].tolist(), c1['Y'].tolist(), c1['Z'].tolist())]) & c1['rch']
    pl = np.array([(OX <= x < OX + NX and OZ <= z < OZ + NZ and bool(PL[z - OZ, x - OX]) and y == FL + 1) for x, y, z in zip(c1['X'], c1['Y'], c1['Z'])])
    chk = new | pl | c1['rch']
    eyes = np.stack([c1['X'] + .5, c1['Y'] + 1.62, c1['Z'] + .5], 1).astype(np.float32)
    vis = np.zeros(len(eyes), np.int32); visj = np.zeros(len(eyes), np.int32)
    for ox_, oz_ in ((0, 0), (.45, .45), (.45, -.45), (-.45, .45), (-.45, -.45)):       # 칸 가운데 + 네 귀
        e2_ = eyes[chk] + np.array([ox_, 0, oz_], np.float32)
        vis[chk] += M.sightcheck(S1, e2_, fpts); visj[chk] += M.sightcheck(S1, e2_ + np.array([0, 1.25, 0], np.float32), fpts)
    eyes0 = np.stack([c0['X'] + .5, c0['Y'] + 1.62, c0['Z'] + .5], 1).astype(np.float32)[c0['rch']]
    vis0 = np.zeros(len(eyes0), np.int32)
    for ox_, oz_ in ((0, 0), (.45, .45), (.45, -.45), (-.45, .45), (-.45, -.45)): vis0 += M.sightcheck(S0, eyes0 + np.array([ox_, 0, oz_], np.float32), fpts)
    o = dict(반지름=rad, 설자리=int(len(c1['X'])), 걸어서닿음_전=int(c0['rch'].sum()), 걸어서닿음_후=int(c1['rch'].sum()), 새로닿는칸=int(new.sum()),
             새로닿는칸_바닥보임=int((new & (vis > 0)).sum()), 새로닿는칸_뛰어서_바닥보임=int((new & (visj > 0)).sum()),
             마루칸=int(PL.sum()), 마루칸_닿음=int((pl & c1['rch']).sum()), 마루칸_바닥보임=int((pl & (vis > 0)).sum()), 마루칸_뛰어서_바닥보임=int((pl & (visj > 0)).sum()),
             걸어서닿고_바닥보이는칸_전=int((vis0 > 0).sum()), 걸어서닿고_바닥보이는칸_후=int((c1['rch'] & (vis > 0)).sum()), 보이는쌍_전=int(vis0.sum()), 보이는쌍_후=int(vis[c1['rch']].sum()),
             최고발높이_후=int(c1['Y'][c1['rch']].max()))
    print(o); res[f'반지름{rad}'] = o
# 사다리 없이(오르기 1칸만) 마루까지
S1, R1n, c1n = analyse(V1, 16, ladders=False)
pln = np.array([(OX <= x < OX + NX and OZ <= z < OZ + NZ and bool(PL[z - OZ, x - OX]) and y == FL + 1) for x, y, z in zip(c1n['X'], c1n['Y'], c1n['Z'])])
print('사다리 없이 걸어서 닿는 마루 칸', int((pln & c1n['rch']).sum()), '/', int(PL.sum()))
res['사다리없이_마루'] = int((pln & c1n['rch']).sum())
# 계단 길 칸마다: 설 자리(발·머리 2칸 빔) + 닿음
by0, bz0, bx0 = BOX[4], BOX[1], BOX[0]
pathbad = []
for x, z, f in DZ['path'].tolist():
    free2 = (not S1[f - M.Y0, z - M.Z0, x - M.X0]) and (not S1[f + 1 - M.Y0, z - M.Z0, x - M.X0])
    sup = bool(S1[f - 1 - M.Y0, z - M.Z0, x - M.X0])
    rc = bool(R1n[f - by0, z - bz0, x - bx0])
    if not (free2 and sup and rc): pathbad.append((x, f, z, free2, sup, rc))
print('길 칸', len(DZ['path']), '머리 2칸·받침·닿음 어긋남', len(pathbad), pathbad[:8])
res['길칸'] = len(DZ['path']); res['길칸_어긋남'] = len(pathbad)
# 마루 머리 공간
plz, plx = np.nonzero(PL); head = [(not S1[FL + 1 - M.Y0, z + OZ - M.Z0, x + OX - M.X0]) and (not S1[FL + 2 - M.Y0, z + OZ - M.Z0, x + OX - M.X0]) and bool(S1[FL - M.Y0, z + OZ - M.Z0, x + OX - M.X0]) for z, x in zip(plz, plx)]
print('마루 칸 머리 2칸 빔·바닥 있음', int(sum(head)), '/', len(head)); res['마루_머리2칸'] = int(sum(head))
out['걷기딜각'] = res

# 5) 인위 모양·재질
import c12
rim = DZ['rim']
print('마루 곧은 변(개수≥16, 최장)', c12.straight_runs(PL, 16), '거울 대칭', c12.mirror_iou(PL[plz.min():plz.max() + 1, plx.min():plx.max() + 1]), '마루 범위', plx.min() + OX, plx.max() + OX, plz.min() + OZ, plz.max() + OZ)
print('바뀐 칸 경계 곧은 변', c12.straight_runs(DIFF.any(0), 16))
top = collections.Counter(names[B.V[FL - OY][PL]].tolist()); print('마루 바닥 재질', top.most_common())
pc = PL[plz.min():plz.max() + 1, plx.min():plx.max() + 1]
per = int((PL[1:] != PL[:-1]).sum() + (PL[:, 1:] != PL[:, :-1]).sum()); print('마루 넓이', int(PL.sum()), '원형도(4πA/P²)', round(float(4 * np.pi * PL.sum() / per ** 2), 2))
if 'rim_h' in DZ.files:
    rh = DZ['rim_h']; worst = 0
    for hv in np.unique(rh[rim]):
        m = rim & (rh == hv); lab, n = nd.label(m, structure=np.ones((3, 3)))
        if n: worst = max(worst, int(nd.sum(m, lab, np.arange(1, n + 1)).max()))
    print('난간 높이 분포', collections.Counter(rh[rim].tolist()), '같은 높이로 이어진 가장 긴 덩이', worst, '뾰족 바위', DZ['spike'].tolist())
    out['난간'] = dict(높이=dict(collections.Counter(int(v) for v in rh[rim])), 같은높이최장=worst)
print('새 안산암 칸', int((names[GA[DIFF]] == 'andesite').sum()))
for nm_ in ('tuff', 'cobblestone', 'mossy_cobblestone'):
    m = (names[B.V[FL - OY]] == nm_) & PL; lab, n = nd.label(m); print('  마루', nm_, '덩어리', n, sorted(nd.sum(m, lab, np.arange(1, n + 1)).astype(int).tolist(), reverse=True)[:8] if n else [])
print('난간 칸', int(rim.sum()), '새 블록 종류', collections.Counter(names[GA[DIFF]].tolist()).most_common())
out['모양'] = dict(마루곧은변=c12.straight_runs(PL, 16), 대칭=c12.mirror_iou(PL[plz.min():plz.max() + 1, plx.min():plx.max() + 1]), 마루재질=top.most_common(), 새블록=collections.Counter(names[GA[DIFF]].tolist()).most_common())

# 6) /tp 판독
tps = []
def stand(x, z, y=None):
    col = V1[:, z - M.Z0, x - M.X0]; s = solid[col]
    if y is None: y = int(np.nonzero(s)[0].max()) + M.Y0 + 1
    tps.append(dict(tp=f'/tp @s {x} {y} {z}', 발밑=str(nm[col[y - 1 - M.Y0]]), 설수있음=bool(s[y - 1 - M.Y0] and not s[y - M.Y0] and not s[y + 1 - M.Y0]), 걸어서닿음=bool(R1n[y - by0, z - bz0, x - bx0]))); print(tps[-1])
stand(1733, 3796, 230); stand(1738, 3795); stand(1740, 3794); stand(1740, 3793); stand(1741, 3792); stand(1741, 3789, 237); stand(1740, 3784, 240); stand(1744, 3785, 243); stand(1748, 3784, 246); stand(1748, 3787, 248); stand(1748, 3792, 248); stand(1733, 3799, 230); stand(1748, 3781)
out['tp'] = tps
json.dump(out, open(C.ED / 'M6_검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)

# 7) 그림
x0, z0, x1, z1, y0, y1 = 1680, 3740, 1800, 3850, 150, 262
Sb = C.Box(x0, z0, x1, z1, y0, y1, src=True); Bb = C.Box(x0, z0, x1, z1, y0, y1)
rows = []
a = [C.top_image(b.V[:, 26:76, 38:98], y0, 8) for b in (Sb, Bb)]
rows.append([(a[0], '전 위에서 x1718–1778 z3766–3816'), (a[1], '후 위에서(같은 범위)')])
for eye, look, cap in [((1733, 231.6, 3799), (1748, 246, 3790), '서쪽 능선 출발점에서 올려다봄'), ((1748, 245.6, 3781), (1748, 247, 3792), '북쪽 선반에서 남쪽 정상'), ((1712, 226, 3770), (1748, 244, 3791), '북서쪽 아래에서 본 실루엣'), ((1745.5, 249.62, 3790.5), (1751, 249.5, 3796), '마루 위에서 보스 쪽 난간·뾰족 바위'), ((1738.5, 234.62, 3795.5), (1741, 238, 3789), '입구(계단 아래 평지)에서 계단'), ((1748.5, 249.62, 3787.5), (1740, 247, 3787), '계단 끝에서 서쪽'), ((1748.5, 249.62, 3791.5), (1748.5, 248, 3760), '마루에서 북쪽'), ((1748.5, 249.62, 3791.5), (1715, 248, 3791.5), '마루에서 서쪽'), ((1748.5, 249.62, 3791.5), (1722, 248, 3765), '마루에서 북서쪽'), ((1740.5, 235.62, 3794.5), (1746, 240, 3786), '입구에서 동쪽 계단 밑 벽'), ((1697.5, 222, 3802.5), (1748, 244, 3792), '서쪽 멀리(50칸) 아래에서 본 실루엣'), ((1752.5, 222, 3842.5), (1748, 244, 3792), '남쪽 멀리(50칸) 아래에서 본 실루엣')]:
    im = [C.eye_image(b.V, x0, y0, z0, eye, look, maxd=130) for b in (Sb, Bb)]
    rows.append([(im[0], f'전 {cap} {eye}'), (im[1], '후(같은 시점)')])
C.compose(rows, C.PV / 'M6_전후.png', '12-6 M6 쌍둥이산 서봉 정상 — 난간 있는 안')
