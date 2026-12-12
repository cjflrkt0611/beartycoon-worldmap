# -*- coding: utf-8 -*-
"""16-0 평야 12절: 덩어리 1c / 4 합친 안 설계(A 구릉 → B 볼거리 2곳 → C 숲 무리, 트인 들은 굽은 덩어리). 세계를 열지 않음(잠금_<덩어리>.npz = 12/11 21:13 판독).
python -I -X utf8 d3_설계.py 1c|4 [--높이 1.0] [--숲 1.0] [--트인 0.36] [--이름 꼬리]
  --높이 구릉 높이 배율(1.0 = 시안 자리와 같은 세기), --숲 숲 무리 넓이·외톨이 배율, --트인 트인 들 비율
→ 설계_<덩어리><꼬리>.npz, 나무_<덩어리><꼬리>.json, 설계_<덩어리><꼬리>_수치.json"""
import sys, json, math, random, argparse, importlib.util, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; WS = HERE.parents[2]; sys.path.insert(0, str(WS/'Source'))
ap = argparse.ArgumentParser(); ap.add_argument('덩어리', choices=['1c', '4']); ap.add_argument('--높이', type=float, default=1.0)
ap.add_argument('--숲', type=float, default=1.0); ap.add_argument('--트인', type=float, default=0.36); ap.add_argument('--이름', default='')
ar = ap.parse_args(); BL_, KH, KF, KO = ar.덩어리, ar.높이, ar.숲, ar.트인
# 덩어리마다 다른 것: 씨앗, 능선 방향(도, x축에서 z쪽), 물결 길이(긴쪽, 짧은쪽), 볼거리, 숲 짝
CFG = {'1c': dict(S=1300, 방향=38, 물결=(46, 19), 큰물결=70, 볼거리=('꽃우묵지', '표석무리'), 짙은=lambda z: 0.10),
       '4': dict(S=4700, 방향=118, 물결=(38, 24), 큰물결=85, 볼거리=('못사슬', '바위등'), 짙은=lambda z: 0.55-0.45*z)}[BL_]
S0 = CFG['S']
q = np.load(HERE/f'잠금_{BL_}.npz'); NM = [str(n) for n in q['names']]; BX0, BZ0 = [int(v) for v in q['origin']]
M, W, TR, GAP = q['M'], q['W'].astype(np.int32), q['TR'], q['GAP']; G = q['G'].astype(np.int32).copy(); GB = q['GB'].copy()
SZ, SX = G.shape; ii, jj = np.mgrid[0:SZ, 0:SX].astype(np.float32)
PLANT = {'blue_orchid', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'lily_pad', 'sugar_cane'}
pl = np.isin(GB, [i for i, n in enumerate(NM) if n in PLANT]); G[pl] -= 1; GB[pl] = q['BL'][pl]          # 판독이 꽃을 땅으로 센 열 바로잡음
SOILN = {'grass_block', 'podzol', 'coarse_dirt', 'dirt', 'moss_block', 'mud', 'rooted_dirt'}
soil = np.isin(GB, [i for i, n in enumerate(NM) if n in SOILN])
wet = (W > -999) & (W >= G)
other = ~soil & ~wet; _l, _ = nd.label(other, np.ones((3, 3))); _z = np.bincount(_l.ravel()); big = other & (_z >= 25)[_l]    # 모래·자갈·바위 판은 지킴, 낱칸은 그냥 둠
NATN = ('sand', 'gravel', 'stone', 'andesite', 'tuff', 'granite', 'diorite', 'calcite', 'clay', 'cobblestone', 'mossy_cobblestone', 'deepslate', 'terracotta', 'sandstone')
art = other & ~np.isin(GB, [i for i, n in enumerate(NM) if n in NATN])
cd = np.isin(GB, [i for i, n in enumerate(NM) if n in ('coarse_dirt', 'dirt_path')])                     # 흙길 흔적(끊긴 조각): 4칸 안으로 이어지는 무리가 40칸 넘으면 지킴
_l, _ = nd.label(nd.binary_dilation(cd, np.ones((3, 3)), iterations=4)); _z = np.bincount(_l[cd], minlength=_l.max()+1); trace = cd & (_z >= 40)[_l]
prot = trace | wet | TR | q['ROAD'] | q['VM'] | q['BOX'] | q['USED'] | GAP | big | art
def noise(sig, seed):
    r = np.random.default_rng(S0+seed).standard_normal((SZ+120, SX+120)).astype(np.float32); n = nd.gaussian_filter(r, sig, truncate=3)[60:-60, 60:-60]; return n/n.std()
def aniso(sl, ss, deg, seed):
    R = int(math.hypot(SZ, SX))//2+8; r = np.random.default_rng(S0+seed).standard_normal((2*R, 2*R)).astype(np.float32); n = nd.gaussian_filter(r, (ss, sl), truncate=3)
    t = math.radians(deg); dx, dz = jj-SX/2, ii-SZ/2; u = dx*math.cos(t)+dz*math.sin(t); v = -dx*math.sin(t)+dz*math.cos(t)
    n = nd.map_coordinates(n, [v+R, u+R], order=1); return n/n.std()
def warp(f, amp, sig, seed): return nd.map_coordinates(f, [np.clip(ii+noise(sig, seed)*amp, 0, SZ-1), np.clip(jj+noise(sig, seed+1)*amp, 0, SX-1)], order=1, mode='nearest')
def sstep(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
CROSS = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])
def limit_step(H, m, it=90):
    H = H.astype(np.float32).copy()
    for _ in range(it):
        mx = nd.maximum_filter(H, footprint=CROSS); mn = nd.minimum_filter(H, footprint=CROSS); hi = m & (H < mx-1); lo = m & (H > mn+1)
        if not (hi.any() or lo.any()): break
        H[hi] = mx[hi]-1; H[lo] = mn[lo]+1
    return H.astype(np.int32)
def st16(m, inside=None):
    e = m & ~nd.binary_erosion(m)
    if inside is not None: e &= inside
    e = e.astype(np.int16); n = 0
    for k in (np.ones((1, 16), np.int16), np.ones((16, 1), np.int16)): n += int((nd.correlate(e, k, mode='constant') >= 16).sum())
    return n
def run16(m, inside=None):
    """곧은 16칸 테두리가 있는 자리(둘레 10칸까지)"""
    e = m & ~nd.binary_erosion(m)
    if inside is not None: e &= inside
    e = e.astype(np.int16); k = (nd.correlate(e, np.ones((1, 16), np.int16), mode='constant') >= 16) | (nd.correlate(e, np.ones((16, 1), np.int16), mode='constant') >= 16)
    return nd.binary_dilation(k, np.ones((3, 3)), iterations=12)
def unrun(m, seed, lim, lo):
    """곧은 변이 남은 자리만 굵은 잡음으로 다시 자름"""
    for t in range(14):
        k = run16(m)
        if not k.any(): break
        w_ = nd.gaussian_filter(k.astype(np.float32), 4); f = nd.gaussian_filter(m.astype(np.float32), 2.0)+w_*0.55*noise(2.6, seed+t); m = np.where(k, f > 0.5, m) & lim
        _l, _n = nd.label(m); z = np.bincount(_l.ravel()); m = m & (z >= lo)[_l]; _l, _n = nd.label(~m); z = np.bincount(_l.ravel()); m = m | (~m & (z < 40)[_l] & lim)
    return m
def circs(m, amin):
    lb, n = nd.label(m); out = {}
    for j, sl in enumerate(nd.find_objects(lb), 1):
        mm = np.pad(lb[sl] == j, 1); A = int(mm.sum())
        if A < amin: continue
        E = (mm[1:] != mm[:-1]).sum()+(mm[:, 1:] != mm[:, :-1]).sum(); out[j] = 4*math.pi*A/((E*math.pi/4)**2)
    return lb, out
# 범위: 덩어리(4칸 격자 테두리)를 흐려 굽은 테두리로. 1c 북쪽 z3500 은 내가 자른 선이라 ±30칸 출렁이게
Mf = nd.gaussian_filter(M.astype(np.float32), 14)+0.10*noise(22, 901)+0.05*noise(8, 902) > 0.42
dprot = nd.distance_transform_edt(~prot); dedge = nd.distance_transform_edt(np.pad(Mf, 1))[1:-1, 1:-1]
n9 = noise(9, 991); WT = sstep(np.minimum(dprot+6*n9-10, dedge+10*n9+6*noise(20, 992)-12)/34.0)*(soil & Mf & (dprot > 10))
WT = np.where(nd.binary_dilation(WT > 0, iterations=1), WT, 0)
Gf = G.astype(np.float32); base = WT > 0.5
# ---------------- 트인 들
o = warp(noise(34, 201), 24, 42, 202)+0.15*noise(7, 204); OPEN = (o > np.quantile(o[base], 1-KO)) & (WT > 0.3)
def tidy(m, lo, s, seed, lim, cmax=0.85):
    m = ((nd.gaussian_filter(m.astype(np.float32), s)+0.2*noise(2.5, seed)) > 0.5) & lim
    _l, _n = nd.label(m); z = np.bincount(_l.ravel()); m = m & (z >= lo)[_l]; inv = ~m; _l, _n = nd.label(inv); z = np.bincount(_l.ravel()); m |= inv & (z < 60)[_l] & lim
    lb, c = circs(m, lo)
    for j, v in c.items():
        if v >= cmax: m[lb == j] = False
    return m
OPEN = unrun(tidy(OPEN, 500, 4, 205, WT > 0.3), 600, WT > 0.3, 500); OPS = nd.gaussian_filter(OPEN.astype(np.float32), 8)
# ---------------- A 구릉
a, b = CFG['물결']; ridge = 1-np.abs(warp(aniso(a, b, CFG['방향'], 11), 16, 44, 12)); ridge = (ridge-ridge.mean())/ridge.std()
amp = 1+0.35*np.clip(noise(CFG['큰물결'], 13), -1.6, 1.6)                          # 자리마다 세기가 다름(고른 물결 막기)
roll = warp(aniso(a*0.7, b*0.95, CFG['방향']+25, 21), 14, 35, 22); swell = noise(55, 24)
best = None
for SD in range(26, 46):
    DA = KH*amp*(2.9*roll+1.9*ridge+0.9*swell+0.9*noise(8, 23)+0.6*noise(3, SD))
    DA = np.clip(DA, -4.5*KH, 7.6*KH)*WT*(1-0.6*OPS)
    H = np.round(Gf+nd.gaussian_filter(DA, 2.0)*(WT > 0)); H = np.maximum(H, np.minimum(G, 64)); H = np.where(WT > 0, H, G); H = limit_step(H, WT > 0)
    s = sum(st16((H-G) >= l) for l in (2, 3, 4, 6))
    if best is None or s < best[0]: best = (s, SD, H)
    if s == 0: break
_, SEED, H = best; DA = KH*amp*(2.9*roll+1.9*ridge+0.9*swell+0.9*noise(8, 23)+0.6*noise(3, SEED)); DA = np.clip(DA, -4.5*KH, 7.6*KH)*WT*(1-0.6*OPS)
for t in range(16):
    D_ = H-G; bad = np.zeros((SZ, SX), bool)
    for l in (2, 3, 4, 6): bad |= run16(D_ >= l) | run16(D_ <= -l)
    for l in (3, -3):
        mm = D_ >= l if l > 0 else D_ <= l; lb, c = circs(mm, 150)
        for j, v in c.items():
            if v >= 0.83: bad |= nd.binary_dilation(lb == j, iterations=6)
    if not bad.any(): break
    DA = DA+nd.gaussian_filter(bad.astype(np.float32), 5)*(1.5*noise(4, 700+t)+0.8*noise(2.2, 730+t))*sstep(WT*4)
    H = np.round(Gf+nd.gaussian_filter(DA, 1.6)*(WT > 0)); H = np.maximum(H, np.minimum(G, 64)); H = np.where(WT > 0, H, G); H = limit_step(H, WT > 0)
print('고친 차례', t, '남은 자리칸', int(bad.sum())); print('잔물결 씨앗', SEED, '곧은 16칸 합', best[0], flush=True)
TB = np.zeros((SZ, SX), np.int8); WL = np.full((SZ, SX), -999, np.int32); ROCK = np.zeros((SZ, SX), np.int32); FL = np.zeros((SZ, SX), np.int8)
rel = H.astype(np.float32)-nd.uniform_filter(H.astype(np.float32), 45); INFO = {}; used_pt = []
RNG = nd.maximum_filter(H, 35)-nd.minimum_filter(H, 35)
def spot(lowhigh, mind, seed, flat=0.0):
    """WT 안쪽 깊은 곳 중 낮은(−1)·높은(+1) 자리. 먼저 쓴 볼거리에서 180칸 넘게"""
    ok = (WT > 0.97) & (dedge > mind) & (dprot > mind*0.7)
    for pz, px in used_pt: ok &= np.hypot(ii-pz, jj-px) > 180
    f = np.where(ok, lowhigh*nd.gaussian_filter(rel, 5)+0.25*noise(30, seed)-flat*RNG, -99); z, x = np.unravel_index(int(f.argmax()), f.shape); used_pt.append((z, x)); return int(z), int(x)
def ell(z, x, rz, rx, deg=0):
    t = math.radians(deg); u = (jj-x)*math.cos(t)+(ii-z)*math.sin(t); v = -(jj-x)*math.sin(t)+(ii-z)*math.cos(t); return (u/rx)**2+(v/rz)**2
def one(m):
    lb, n = nd.label(m); return lb == (np.bincount(lb.ravel())[1:].argmax()+1) if n else m
pond = np.zeros((SZ, SX), bool); mR = np.zeros((SZ, SX), bool); dell = np.zeros((SZ, SX), bool); levels = []
def P(z, x): return [int(x+BX0), int(z+BZ0)]
for kind in CFG['볼거리']:
    if kind == '못사슬':                                    # 크기 다른 못 셋이 굽은 골을 따라(물은 따로 갇힘, 서로 잇지 않음)
        z, x = spot(-1, 70, 5, 0.6); near_pt = [(z, x)]
        for k, (rz, rx, dg) in enumerate([(12, 19, 25), (8, 11, 70), (7, 13, -15)]):
            if k:                                              # 둘째·셋째 못: 첫 못에서 32–75칸, 서로 34칸 넘게, 낮고 평평한 자리
                ok = (WT > 0.97) & (np.hypot(ii-z, jj-x) > 32) & (np.hypot(ii-z, jj-x) < 75)
                for a_, b_ in near_pt: ok &= np.hypot(ii-a_, jj-b_) > 34
                f = np.where(ok, -nd.gaussian_filter(rel, 3)-0.5*RNG+0.3*noise(8, 90+k), -999); a_, b_ = np.unravel_index(int(f.argmax()), f.shape); near_pt.append((int(a_), int(b_)))
            dz, dx = near_pt[k][0]-z, near_pt[k][1]-x
            e_ = np.exp(-ell(z+dz, x+dx, rz, rx, dg)); p = one((warp(e_+0.17*noise(3, 31+k), 6, 7, 41+2*k) > 0.42) & (WT > 0.7) & (ell(z+dz, x+dx, rz*2.2, rx*2.2, dg) < 1))
            rim = nd.binary_dilation(p, iterations=3) & ~p; wl = int(H[rim].min())-1; pond |= p; WL[p] = wl
            dep = np.clip(1+np.round(nd.distance_transform_edt(p)/3.5), 1, 3).astype(int); H[p] = np.minimum(H[p], wl-dep[p]); TB[p] = 5; levels.append((p, wl))
            near = nd.binary_dilation(p, iterations=4) & ~p & (WT > 0) & ~pond; H[near] = np.clip(H[near], wl+1, np.maximum(wl+1, (H[near]+wl+1)//2))
        INFO[kind] = dict(가운데=P(z, x), 못=[dict(칸=int(p.sum()), 물높이=w) for p, w in levels])
    if kind == '꽃우묵지':                                  # 물 없는 얕은 우묵지 + 들꽃
        z, x = spot(-1, 70, 6); e_ = np.maximum(np.exp(-ell(z, x, 16, 27, 40)), 0.85*np.exp(-ell(z+17, x-20, 10, 15, 80)))
        dell = one((warp(e_+0.15*noise(4, 35), 8, 9, 45) > 0.40) & (WT > 0.7)); dp = np.round(2.6*sstep(nd.distance_transform_edt(dell)/11)).astype(int)
        H = np.where(dell, H-dp, H); INFO[kind] = dict(가운데=P(z, x), 칸=int(dell.sum()), 깊이=int(dp.max()), 원형도=round(max(circs(dell, 50)[1].values()), 3))
        f1, f2 = noise(5, 36), noise(7, 37); dens = 0.06+0.34*sstep(nd.distance_transform_edt(dell)/8); r = np.random.default_rng(S0+38).random((SZ, SX))
        FL[dell & (r < dens*(0.6+0.5*(f1 > 0)))] = 1; FL[(FL > 0)] = np.where(f2 > 0.7, 1, np.where(f2 > -0.2, 2, np.where(f1 > 0.3, 3, 4)))[FL > 0]
    if kind == '표석무리':                                  # 크기 다른 표석이 언덕 등을 따라 흩어짐(고리·줄 아님)
        z, x = spot(1, 60, 7); rs = np.random.default_rng(S0+51); pts = [(z, x, 4.6)]
        for _ in range(400):
            if len(pts) >= 11: break
            a_ = rs.normal(0, 22); b_ = rs.normal(0, 10); t = math.radians(CFG['방향']); zz, xx = int(z+a_*math.sin(t)+b_*math.cos(t)), int(x+a_*math.cos(t)-b_*math.sin(t)); rr = float(rs.choice([1.5, 1.9, 2.4, 3.1, 3.8], p=[.28, .27, .22, .15, .08]))
            if WT[zz, xx] > 0.8 and all(math.hypot(zz-p[0], xx-p[1]) > rr+p[2]+2.5 for p in pts): pts.append((zz, xx, rr))
        for k, (zz, xx, rr) in enumerate(pts):
            m = one((ell(zz, xx, rr*0.8, rr*1.25, rs.random()*180)+0.35*noise(1.6, 60+k) < 1) & (np.hypot(ii-zz, jj-xx) < rr*2.2)); e_ = nd.distance_transform_edt(m)
            h_ = np.clip(np.round(e_*1.0+0.5*noise(1.5, 80)), 1, max(1, round(rr*0.95))).astype(int); ROCK[m] = h_[m]; mR |= m
        INFO[kind] = dict(가운데=P(z, x), 표석=len(pts), 칸=int(mR.sum()), 높이최대=int(ROCK.max()))
    if kind == '바위등':                                    # 능선 따라 끊겼다 이어지는 낮은 돌 등줄기
        z, x = spot(1, 60, 8); t = math.radians(CFG['방향']-18); u = (jj-x)*math.cos(t)+(ii-z)*math.sin(t); v = -(jj-x)*math.sin(t)+(ii-z)*math.cos(t)
        v2 = v+9*np.sin(u/23+0.6)+3.5*noise(9, 52); wd = 3.4+1.8*noise(8, 53)-(np.abs(u)/46)**4*4
        m = (np.abs(v2) < wd) & (np.abs(u) < 60) & (noise(6, 54) > -0.75) & (WT > 0.7); _l, _n = nd.label(m); zc = np.bincount(_l.ravel()); m &= (zc >= 12)[_l]; m = unrun(m, 670, WT > 0.7, 12); mR |= m
        ROCK[m] = np.clip(np.round(nd.distance_transform_edt(m)*0.75+0.8*noise(3, 55)), 1, 4).astype(int)[m]; INFO[kind] = dict(가운데=P(z, x), 칸=int(m.sum()), 토막=int(nd.label(m)[1]), 높이최대=int(ROCK.max()))
nz = noise(2.2, 70)
if BL_ == '4': TB[mR] = np.where(nz[mR] > 0.9, 6, np.where(nz[mR] < -1.1, 8, 2))
else: TB[mR] = np.where(nz[mR] > 1.5, 6, np.where(nz[mR] < -0.9, 7, 2))
near = np.zeros((SZ, SX), np.int32)-999
for p, wl in levels: k = nd.binary_dilation(p, iterations=5) & ~pond; near[k] = np.maximum(near[k], wl+1)
for _ in range(3):
    H = np.maximum(H, near); H = np.where(pond, H, limit_step(H, (WT > 0) & ~pond))
H = np.where(pond, H, np.maximum(H, near))
Hland = H.copy(); H = H+ROCK; leak = int(sum((nd.binary_dilation(p) & ~pond & (H <= wl)).sum() for p, wl in levels))
# ---------------- C 숲
spec = importlib.util.spec_from_file_location('s3', WS/'Editing/15-2/나무/s3_배정.py'); s3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s3); s3.load_lib(); LIB = s3.LIB
POOL = collections.defaultdict(list)
for tn, dl in LIB.items():
    if dl['fam'] in ('oak', 'dark') and not dl['special'] and dl['cls'] in ('소', '중') and 6 <= dl['h'] <= 16: POOL[(dl['fam'], dl['cls'])].append(tn)
gzz, _ = np.gradient(nd.gaussian_filter(Hland.astype(np.float32), 6)); valley = sstep(-(Hland-nd.uniform_filter(Hland.astype(np.float32), 31))/3)
def around(m, r, seed): return (nd.distance_transform_edt(~m) < r+0.35*r*noise(6, seed)) if m.any() else m
glade = np.abs(warp(noise(26, 106), 10, 18, 107)) < 0.20                              # 숲을 끊는 굽은 빈터(긴 띠로 이어지지 않게)
keep = OPEN | around(pond, 9, 108) | around(mR, 13, 110) | around(dell, 7, 112) | glade
sc = warp(noise(17, 100), 14, 30, 101)+0.45*noise(45, 103)+0.8*sstep(gzz*4)+0.5*valley
can = base & ~keep; GR = (sc > np.quantile(sc[can], 1-min(0.95, 0.42*KF))) & ~keep & (WT > 0.4); GR = unrun(tidy(GR, 150, 2.2, 104, ~keep & (WT > 0.4)), 640, ~keep & (WT > 0.4), 150)
g2 = np.random.default_rng(S0+102); occ = np.zeros((SZ, SX), bool); trees = []
def mark(z, x, r):
    R = int(r)+1; a0, a1, b0, b1 = max(z-R, 0), min(z+R+1, SZ), max(x-R, 0), min(x+R+1, SX); occ[a0:a1, b0:b1] |= (np.hypot(ii[a0:a1, b0:b1]-z, jj[a0:a1, b0:b1]-x) < r)
core = sstep(nd.distance_transform_edt(GR)/10); cz, cx = np.nonzero(GR)
for i in g2.permutation(len(cz)):
    z, x = int(cz[i]), int(cx[i])
    if occ[z, x] or g2.random() > 0.10*(0.4+core[z, x]): continue
    mark(z, x, 5.0+2.4*g2.random()); trees.append((z, x, 1))
fz, fx = np.nonzero((WT > 0.6) & ~keep & ~nd.binary_dilation(GR, iterations=6)); nl = 0; LIM = int(base.sum()/4200*KF); occ2 = occ.copy()
for i in g2.permutation(len(fz)):
    if nl >= LIM: break
    z, x = int(fz[i]), int(fx[i])
    if occ2[z, x] or occ[z, x]: continue
    R = 22; occ2[max(z-R, 0):z+R+1, max(x-R, 0):x+R+1] |= (np.hypot(ii[max(z-R, 0):z+R+1, max(x-R, 0):x+R+1]-z, jj[max(z-R, 0):z+R+1, max(x-R, 0):x+R+1]-x) < R); mark(z, x, 9); trees.append((z, x, 0)); nl += 1
r3 = random.Random(S0+103); USE = collections.Counter(); TL = []; CAN = np.zeros((SZ, SX), bool); CANH = np.zeros((SZ, SX), np.int32)
for z, x, ing in trees:
    fam = 'dark' if r3.random() < CFG['짙은'](z/SZ)*(1 if ing else 0.4) else 'oak'; cls = '소' if r3.random() < (0.35 if ing else 0.6) else '중'
    cands = sorted(POOL.get((fam, cls)) or POOL[('oak', '중')], key=lambda t_: (USE[t_], r3.random()))[:5]; tn = r3.choice(cands); USE[tn] += 1; rot = r3.randrange(4)
    vx, vz, vb = s3.variant(tn, rot); a_, b_ = vz+z, vx+x; ok = (a_ >= 0) & (a_ < SZ) & (b_ >= 0) & (b_ < SX)
    if prot[a_[ok], b_[ok]].any(): continue                                      # 수관이 지킬 곳 위로 나가면 안 심음
    CAN[a_[ok], b_[ok]] = True; np.maximum.at(CANH, (a_[ok], b_[ok]), H[z, x]+1+LIB[tn]['y'][ok]); TL.append(dict(x=int(x+BX0), z=int(z+BZ0), t=tn, rot=rot, fam=fam, 무리=ing))
BU = np.zeros((SZ, SX), np.int8); edge = (nd.binary_dilation(GR, iterations=7) & ~nd.binary_erosion(GR)) | (nd.binary_dilation(OPEN, iterations=4) & ~OPEN)
okb = (WT > 0.5) & ~CAN & ~nd.binary_dilation(pond, iterations=2) & ~mR & ~dell & ~OPEN & soil; bz, bx = np.nonzero(okb & edge)
for i in g2.permutation(len(bz))[:int(base.sum()*0.0065*KF)]:
    z, x = int(bz[i]), int(bx[i]); hgt = 1+int(g2.random() < 0.4); cl = [(z, x)]
    for _ in range(1+int(g2.random()*5)):
        c = cl[int(g2.random()*len(cl))]; d_ = [(0, 1), (1, 0), (0, -1), (-1, 0), (1, 1)][int(g2.random()*5)]; cl.append((c[0]+d_[0], c[1]+d_[1]))
    for c in cl:
        if okb[c]: BU[c] = hgt
FL[(BU > 0) | CAN] = 0
# ---------------- 수치
chg = (H != G) | (TB != 0); land = chg & ~mR & ~nd.binary_dilation(pond)
def steps(Hh, m): return int(((np.abs(np.diff(Hh, axis=0)) > 1) & (m[1:] | m[:-1])).sum()+((np.abs(np.diff(Hh, axis=1)) > 1) & (m[:, 1:] | m[:, :-1])).sum())
def newsteps(Hh, Gg, m):
    n = 0
    for ax in (0, 1):
        a_, b_ = np.abs(np.diff(Hh, axis=ax)), np.abs(np.diff(Gg, axis=ax)); k = (m[1:] | m[:-1]) if ax == 0 else (m[:, 1:] | m[:, :-1]); n += int(((a_ > 1) & (a_ > b_) & k).sum())
    return n
def wstd(h): h = h.astype(np.float64); u = nd.uniform_filter(h, 64); return np.sqrt(np.maximum(nd.uniform_filter(h*h, 64)-u*u, 0))
def plain(h, tree):
    gz, gx = np.gradient(nd.uniform_filter(h.astype(np.float64), 3)); return (wstd(h) <= 2.5) & (np.hypot(gz, gx) < 0.2) & ~tree & (nd.uniform_filter(tree.astype(np.float64), 64) < 0.08)
gr = GB == NM.index('grass_block'); s0, s1 = wstd(G), wstd(H); core64 = M & (dedge > 24); INNER = nd.binary_erosion(WT > 0.4, iterations=3)
P0 = plain(G, TR) & gr & ~wet; P1 = plain(H, TR | CAN | (BU > 0)) & gr & ~wet & ~pond & ~mR
def cm(m, a): c = circs(m, a)[1]; return round(max(c.values()), 3) if c else 0
D_ = H-G
ST = dict(덩어리=BL_, 세기=dict(높이=KH, 숲=KF, 트인=KO), 판독='길지우기/판독.npz 2026-12-11 21:13(정본 지금 상태 아님)', 범위=[BX0, BZ0, BX0+SX-1, BZ0+SZ-1], 덩어리칸=int(M.sum()), 바꿀수있는열=int((WT > 0).sum()), 잔물결씨앗=SEED,
          트인들=dict(비율_바꿀곳=round(float(OPEN[base].mean()), 3), 덩어리=int(nd.label(OPEN)[1]), 원형도최대=cm(OPEN, 400), 곧은16_안쪽=st16(OPEN, INNER)),
          땅=dict(바뀐열=int(chg.sum()), 올림최대=int(D_[~mR].max()), 깎음최대=int(-D_.min()), 등고곧은16={l: st16(Hland-G >= l) for l in (2, 3, 4, 6)}, 깎음곧은16={l: st16((D_ <= -l) & ~pond) for l in (2, 3)}, 등고3원형도최대=cm((D_ >= 3) & ~mR, 150),
                 새로생긴턱_땅=newsteps(np.where(pond, G, Hland), G, (WT > 0) & ~nd.binary_dilation(pond)), 바위가장자리턱=newsteps(H, Hland, mR)), 볼거리=INFO, 못물샘=leak, 못원형도=cm(pond, 60), 바위곧은16=st16(mR), 흙길흔적_지킴=int(trace.sum()), 꽃=int((FL > 0).sum()),
          숲=dict(설계나무=len(TL), 무리나무=sum(t['무리'] for t in TL), 외톨이=sum(1-t['무리'] for t in TL), 계열=dict(collections.Counter(t['fam'] for t in TL)), 나무종류=len(USE), 숲무리=int(nd.label(GR)[1]), 가장큰무리비율=round(float(np.bincount(nd.label(GR)[0].ravel())[1:].max()/max(GR.sum(), 1)), 3), 수관덮개=round(float(CAN[WT > 0].mean()), 3), 수관_트인들안=round(float(CAN[OPEN].mean()), 3),
                 덤불열=int((BU > 0).sum()), 무리원형도최대=cm(GR, 150), 무리곧은16_안쪽=st16(GR, INNER)),
          평야=dict(창64표준편차중앙=[round(float(np.median(s[core64])), 2) for s in (s0, s1)], 평야판정창=[round(float((s[core64] <= 2.5).mean()), 3) for s in (s0, s1)], 평야칸=[round(float(p[core64].mean()), 3) for p in (P0, P1)]),
          지킬곳바뀐열=int((chg & prot).sum()), 지킬곳나무덤불꽃=int(((CAN | (BU > 0) | (FL > 0)) & prot).sum()), 최저땅=int(H[chg & ~pond].min()), 최고땅=int(H[chg].max()))
t = BL_+ar.이름
np.savez_compressed(HERE/f'설계_{t}.npz', G=G, GBI=GB, H=H, TB=TB, WL=WL, ROCK=ROCK, FL=FL, CAN=CAN, CANH=CANH, BU=BU, OPEN=OPEN, GR=GR, WT=WT.astype(np.float32), PROT=prot, M=M, TR=TR, W=W, names=np.array(NM), origin=np.array([BX0, BZ0]))
json.dump(TL, open(HERE/f'나무_{t}.json', 'w', encoding='utf8'), ensure_ascii=False); json.dump(ST, open(HERE/f'설계_{t}_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(ST, ensure_ascii=False))
