# -*- coding: utf-8 -*-
"""16-0 평야 13절: 남은 들(2 사막 북쪽 / 3·5·6 화산 둘레 / 1·7·8 가운데 들) 합친 안 설계. 세계를 열지 않음(잠금3_<들>.npz = 사본 12/12 22:22 판독).
python -I -X utf8 e2_설계.py <들> [--높이 1.0] [--숲 1.0] [--트인 0.36] [--앞 8,7]   --앞 = 먼저 설계한 들(그 들이 바꾼 열은 안 건드리고 높이만 이어 붙임)
→ 설계3_<들>.npz, 나무3_<들>.json, 설계3_<들>_수치.json"""
import sys, json, math, random, argparse, importlib.util, collections, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parent; WS = HERE.parents[2]; sys.path.insert(0, str(WS/'Source')); T0 = time.time()
ap = argparse.ArgumentParser(); ap.add_argument('들'); ap.add_argument('--높이', type=float, default=1.0); ap.add_argument('--숲', type=float, default=1.0); ap.add_argument('--트인', type=float, default=0.36); ap.add_argument('--앞', default='')
ar = ap.parse_args(); assert ar.들 != '2', '2번 들은 주 세션이 쓰는 중'; F_, KH, KF, KO = ar.들, ar.높이, ar.숲, ar.트인
# 방향 = 능선이 뻗는 쪽(도, 0 동서, 90 남북), 물결 = (긴쪽, 짧은쪽), 숲 = 숲 무리 넓이 비율·나무 간격·계열
CFG = {'2': dict(S=8200, 방향=18, 물결=(60, 27), 큰=95, 볼=('메사', '마른못'), 숲=0.80, 간격=(8.6, 13.5), 계열=dict(oak=.78, dark=.22), 우산=1),
       '3': dict(S=9300, 방향=68, 물결=(46, 22), 큰=80, 볼=('기둥무리', '응회암등', '용암혀', '검은표석'), 숲=0.13, 간격=(5.5, 9.0), 계열=dict(oak=.35, dark=.35, dead=.30), 우산=0),
       '5': dict(S=9500, 방향=150, 물결=(36, 20), 큰=60, 볼=('용암혀', '응회암언덕'), 숲=0.12, 간격=(5.5, 9.0), 계열=dict(oak=.3, dark=.3, dead=.4), 우산=0),
       '6': dict(S=9600, 방향=5, 물결=(54, 18), 큰=75, 볼=('기둥무리', '검은표석'), 숲=0.14, 간격=(5.5, 9.0), 계열=dict(oak=.45, dark=.3, dead=.25), 우산=0),
       '8': dict(S=1800, 방향=100, 물결=(34, 21), 큰=60, 볼=('고사리골',), 숲=0.42, 간격=(5.0, 7.4), 계열=dict(oak=.6, dark=.4), 우산=0),
       '7': dict(S=1700, 방향=130, 물결=(42, 17), 큰=65, 볼=('화강암표석',), 숲=0.38, 간격=(5.0, 7.4), 계열=dict(oak=.95, dark=.05), 우산=0),
       '1': dict(S=1100, 방향=75, 물결=(64, 24), 큰=90, 볼=('섬못', '해바라기들', '석회턱', '찔레둔덕'), 숲=0.42, 간격=(5.0, 7.4), 계열=dict(oak=.85, dark=.15), 우산=0)}[F_]
S0 = CFG['S']; q = np.load(HERE/f'잠금3_{F_}.npz'); NM = [str(n) for n in q['names']]; BX0, BZ0 = [int(v) for v in q['origin']]
M, G, W, TR, GB, HARD, SOFT = q['M'], q['G'].astype(np.int32), q['W'].astype(np.int32), q['TR'], q['GB'], q['HARD'].copy(), q['SOFT'].copy(); SZ, SX = G.shape
for p in [t for t in ar.앞.split(',') if t]:                  # 먼저 설계한 들의 바뀐 열 = 이어 붙일 땅(높이도 그 값으로)
    r = np.load(HERE/f'설계3_{p}.npz'); ox, oz = [int(v) for v in r['origin']]; a0, a1, b0, b1 = max(BZ0, oz), min(BZ0+SZ, oz+r['G'].shape[0]), max(BX0, ox), min(BX0+SX, ox+r['G'].shape[1])
    if a0 >= a1 or b0 >= b1: continue
    s1, s2 = (slice(a0-BZ0, a1-BZ0), slice(b0-BX0, b1-BX0)), (slice(a0-oz, a1-oz), slice(b0-ox, b1-ox)); c = nd.binary_dilation((r['H'] != r['G']) | (r['TB'] != 0) | r['CAN'] | (r['BU'] > 0) | (r['FL'] > 0), iterations=2)[s2]; SOFT[s1] |= c; G[s1] = np.where(c, r['H'][s2], G[s1])
ii, jj = np.mgrid[0:SZ, 0:SX].astype(np.float32)
SOILN = ('grass_block', 'podzol', 'coarse_dirt', 'dirt', 'moss_block', 'mud', 'rooted_dirt', 'sand', 'red_sand', 'terracotta', 'packed_mud', 'gravel', 'tuff', 'basalt', 'smooth_basalt', 'andesite', 'stone', 'blackstone')
soil = np.isin(GB, [i for i, n in enumerate(NM) if n in SOILN]); grass = GB == NM.index('grass_block')
wet = (W > -999) & (W >= G); cd = np.isin(GB, [i for i, n in enumerate(NM) if n in ('coarse_dirt', 'dirt_path')])
_l, _ = nd.label(nd.binary_dilation(cd, np.ones((3, 3)), iterations=4)); _z = np.bincount(_l[cd], minlength=_l.max()+1); trace = cd & (_z >= 40)[_l]        # 흙길 흔적
prot = HARD | trace | wet | TR
def noise(sig, seed):
    r = np.random.default_rng(S0+seed).standard_normal((SZ+120, SX+120)).astype(np.float32); n = nd.gaussian_filter(r, sig, truncate=3)[60:-60, 60:-60]; return n/n.std()
def aniso(sl, ss, deg, seed):
    R = int(math.hypot(SZ, SX))//2+8; r = np.random.default_rng(S0+seed).standard_normal((2*R, 2*R)).astype(np.float32); n = nd.gaussian_filter(r, (ss, sl), truncate=3)
    t = math.radians(deg); dx, dz = jj-SX/2, ii-SZ/2; n = nd.map_coordinates(n, [-dx*math.sin(t)+dz*math.cos(t)+R, dx*math.cos(t)+dz*math.sin(t)+R], order=1); return n/n.std()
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
def runs(e):
    """곧게 16칸 이어진 자리(가로·세로)"""
    c = e.astype(np.int16); out = np.zeros(e.shape, bool)
    for ax in (0, 1):
        s = np.cumsum(c, axis=ax, dtype=np.int32); s = np.moveaxis(s, ax, 0); p = np.concatenate([np.zeros((1,)+s.shape[1:], np.int32), s]); k = (p[16:]-p[:-16]) >= 16; m = np.zeros(s.shape, bool); m[8:8+len(k)] = k[:len(s)-8]; out |= np.moveaxis(m, 0, ax)
    return out
def edge_(m, inside=None):
    e = m & ~nd.binary_erosion(m); return e if inside is None else e & inside
def st16(m, inside=None): return int(runs(edge_(m, inside)).sum())
def near_(k, r): return nd.distance_transform_edt(~k) <= r if k.any() else k
def run16(m, inside=None): return near_(runs(edge_(m, inside)), 12)
def unrun(m, seed, lim, lo):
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
# 범위: 흐려 굽은 테두리. 이미 쓴 들(SOFT)과 맞닿은 쪽은 그 사이 맨 띠까지 넣어 이어 붙임
ms = nd.gaussian_filter(M.astype(np.float32), 14); join = (nd.gaussian_filter((M | SOFT).astype(np.float32), 20) > 0.45) & near_(M, 60) & near_(SOFT, 60) if SOFT.any() else np.zeros((SZ, SX), bool)
Mf = ((ms+0.10*noise(22, 901)+0.05*noise(8, 902) > 0.42) | join) & ~SOFT
dprot = nd.distance_transform_edt(~prot); inn = Mf | SOFT; inn[[0, -1]] = False; inn[:, [0, -1]] = False; dedge = nd.distance_transform_edt(inn); dsoft = nd.distance_transform_edt(~SOFT) if SOFT.any() else np.full((SZ, SX), 999.)
n9 = noise(9, 991); WT = sstep(np.minimum(dprot+6*n9-10, dedge+10*n9+6*noise(20, 992)-12)/34.0)*sstep((dsoft+2*noise(5, 993)-1)/12)*(soil & Mf & (dprot > 10)); WT = WT.astype(np.float32)
Gf = G.astype(np.float32); base = WT > 0.5
o = warp(noise(34, 201), 24, 42, 202)+0.15*noise(7, 204); OPEN = (o > np.quantile(o[base], 1-KO)) & (WT > 0.3)
def tidy(m, lo, s, seed, lim, cmax=0.85):
    m = ((nd.gaussian_filter(m.astype(np.float32), s)+0.2*noise(2.5, seed)) > 0.5) & lim
    _l, _n = nd.label(m); z = np.bincount(_l.ravel()); m = m & (z >= lo)[_l]; _l, _n = nd.label(~m); z = np.bincount(_l.ravel()); m |= ~m & (z < 60)[_l] & lim
    lb, c = circs(m, lo)
    for j, v in c.items():
        if v >= cmax: m[lb == j] = False
    return m
OPEN = unrun(tidy(OPEN, 500, 4, 205, WT > 0.3), 600, WT > 0.3, 500); OPS = nd.gaussian_filter(OPEN.astype(np.float32), 8)
# ---------------- A 구릉
a, b = CFG['물결']; ridge = 1-np.abs(warp(aniso(a, b, CFG['방향'], 11), 16, 44, 12)); ridge = (ridge-ridge.mean())/ridge.std(); amp = 1+0.35*np.clip(noise(CFG['큰'], 13), -1.6, 1.6)
BAS = amp*(2.9*warp(aniso(a*0.7, b*0.95, CFG['방향']+25, 21), 14, 35, 22)+1.9*ridge+0.9*noise(55, 24)+0.9*noise(8, 23))
def land(DA, s=2.0):
    H = np.round(Gf+nd.gaussian_filter(DA, s)*(WT > 0)); H = np.maximum(H, np.minimum(G, 64)); return limit_step(np.where(WT > 0, H, G), WT > 0)
def mkDA(sd): return np.clip(KH*(BAS+amp*0.6*noise(3, sd)), -4.5*KH, 7.6*KH)*WT*(1-0.6*OPS)
best = None
for SD in range(26, 31):
    H = land(mkDA(SD)); s = sum(st16((H-G) >= l) for l in (2, 3, 4, 6))
    if best is None or s < best[0]: best = (s, SD, H)
    if s == 0: break
_, SEED, H = best; DA = mkDA(SEED)
for t in range(22):
    D_ = H-G; bad = np.zeros((SZ, SX), bool)
    for l in (2, 3, 4, 6): bad |= run16(D_ >= l) | run16(D_ <= -l)
    for l in (3, -3):
        lb, c = circs(D_ >= l if l > 0 else D_ <= l, 150)
        for j, v in c.items():
            if v >= 0.83: bad |= near_(lb == j, 6)
    if not bad.any(): break
    DA = DA+nd.gaussian_filter(bad.astype(np.float32), 5)*(1.5*noise(4, 700+t)+0.8*noise(2.2, 730+t))*sstep(WT*4); H = land(DA, 1.6)
print('잔물결 씨앗', SEED, '고친 차례', t, '남은 자리칸', int(bad.sum()), round(time.time()-T0), '초', flush=True)
TB = np.zeros((SZ, SX), np.int8); WL = np.full((SZ, SX), -999, np.int32); ROCK = np.zeros((SZ, SX), np.int32); FL = np.zeros((SZ, SX), np.int8)
rel = H.astype(np.float32)-nd.uniform_filter(H.astype(np.float32), 45); RNG = nd.maximum_filter(H, 35)-nd.minimum_filter(H, 35); INFO = {}; used_pt = []; levels = []
pond = np.zeros((SZ, SX), bool); mR = pond.copy(); dell = pond.copy(); flw = pond.copy()
def spot(sg, mind, seed, flat=0.0):
    for k_ in (1, .75, .5, .3):
        ok = (WT > 0.95) & (dedge > mind*k_) & (dprot > mind*0.6*k_)
        for pz, px in used_pt: ok &= np.hypot(ii-pz, jj-px) > 190*k_
        if ok.sum() > 400: break
    f = np.where(ok, sg*nd.gaussian_filter(rel, 5)+0.25*noise(30, seed)-flat*RNG, -999); z, x = np.unravel_index(int(f.argmax()), f.shape); used_pt.append((z, x)); return int(z), int(x)
def ell(z, x, rz, rx, deg=0):
    t = math.radians(deg); u = (jj-x)*math.cos(t)+(ii-z)*math.sin(t); v = -(jj-x)*math.sin(t)+(ii-z)*math.cos(t); return (u/rx)**2+(v/rz)**2
def one(m):
    lb, n = nd.label(m); return lb == (np.bincount(lb.ravel())[1:].argmax()+1) if n else m
def P(z, x): return [int(x+BX0), int(z+BZ0)]
def rk(m, h, pal, nsig=2.2, seed=70):
    """바위 얹기: 칸마다 높이 h, 재질 pal = [(코드, 비율)...] 을 잡음 순서로 무리지게"""
    global mR
    m = m & (WT > 0.6) & ~pond; v = noise(nsig, seed); r = np.zeros((SZ, SX), np.float32)
    if not m.any(): return m
    r[m] = np.argsort(np.argsort(v[m]))/m.sum(); acc = 0
    for code, f in pal: k = m & (r >= acc) & (r <= acc+f+1e-6); TB[k] = code; acc += f
    ROCK[m] = np.maximum(h[m], 1).astype(int); mR |= m; return m
def boulders(z, x, pal, n, big, seed):
    rs = np.random.default_rng(S0+seed); pts = [(z, x, big)]; al = pond.copy(); hh = np.zeros((SZ, SX))
    for _ in range(600):
        if len(pts) >= n: break
        a_ = rs.normal(0, 25); b_ = rs.normal(0, 11); t = math.radians(CFG['방향']+rs.normal(0, 14)); zz, xx = int(z+a_*math.sin(t)+b_*math.cos(t)), int(x+a_*math.cos(t)-b_*math.sin(t)); rr = float(rs.choice([1.5, 1.9, 2.4, 3.1, 3.9], p=[.28, .27, .22, .15, .08]))
        if 5 < zz < SZ-5 and 5 < xx < SX-5 and WT[zz, xx] > 0.8 and all(math.hypot(zz-p[0], xx-p[1]) > rr+p[2]+2.5 for p in pts): pts.append((zz, xx, rr))
    for k, (zz, xx, rr) in enumerate(pts):
        m = one((ell(zz, xx, rr*0.8, rr*1.25, rs.random()*180)+0.35*noise(1.6, seed+9+k) < 1) & (np.hypot(ii-zz, jj-xx) < rr*2.2)); e_ = nd.distance_transform_edt(m); hh[m] = np.clip(np.round(e_+0.5*noise(1.5, seed+8)), 1, max(1, round(rr*0.95)))[m]; al |= m
    m = rk(al, hh, pal, seed=seed+7); return dict(가운데=P(z, x), 바위=len(pts), 칸=int(m.sum()), 높이최대=int(ROCK[m].max()))
def spine(z, x, pal, half, wid, hmax, seed, bend=9):
    t = math.radians(CFG['방향']-18); u = (jj-x)*math.cos(t)+(ii-z)*math.sin(t); v = -(jj-x)*math.sin(t)+(ii-z)*math.cos(t); v2 = v+bend*np.sin(u/23+0.6)+3.5*noise(9, seed); wd = wid+0.5*wid*noise(8, seed+1)-(np.abs(u)/(half*0.78))**4*4
    m = (np.abs(v2) < wd) & (np.abs(u) < half) & (noise(6, seed+2) > -0.75) & (WT > 0.7); _l, _n = nd.label(m); zc = np.bincount(_l.ravel()); m &= (zc >= 12)[_l]; m = unrun(m, seed+3, WT > 0.7, 12)
    m = rk(m, np.clip(np.round(nd.distance_transform_edt(m)*0.75+0.8*noise(3, seed+30)), 1, hmax), pal, seed=seed+31); return dict(가운데=P(z, x), 칸=int(m.sum()), 토막=int(nd.label(m)[1]), 높이최대=int(ROCK[m].max()))
def blob(z, x, parts, seed, thr=0.42):
    e = np.zeros((SZ, SX), np.float32)
    for dz, dx, rz, rx, dg in parts: e = np.maximum(e, np.exp(-ell(z+dz, x+dx, rz, rx, dg)))
    m = one((warp(e+0.16*noise(3.5, seed), 7, 8, seed+1) > thr) & (WT > 0.7) & ~pond); return one(unrun(m, seed+60, (WT > 0.7) & ~pond, 20)) if m.any() else m
for nk, kind in enumerate(CFG['볼']):
    sd = 300+40*nk
    if kind == '메사':                                           # 층무늬 낮은 붉은 바위 언덕 셋(크기 다름)
        z, x = spot(1, 80, sd); A_ = []
        for k, (dz, dx, rz, rx, dg, hm) in enumerate([(0, 0, 9, 15, 25, 7), (19, -25, 6, 10, -30, 5), (-16, 28, 4.5, 7, 60, 3)]):
            m = blob(z+dz, x+dx, [(0, 0, rz, rx, dg), (rz*.7, -rx*.6, rz*.6, rx*.5, dg+40)], sd+3*k+1); e = nd.distance_transform_edt(m); h = np.minimum(np.round(e*(1.5+0.5*noise(4, sd+20))), hm+np.round(0.7*noise(5, sd+21))); m = rk(m, h, [(30, 1.0)], seed=sd+22); A_.append(int(m.sum()))
        INFO[kind] = dict(가운데=P(z, x), 칸=A_, 높이최대=int(ROCK.max()))
    elif kind == '마른못':                                       # 물 마른 얕은 우묵지: 가운데 굳은 진흙, 둘레 거친 흙
        z, x = spot(-1, 80, sd, .4); m = blob(z, x, [(0, 0, 13, 24, 15), (12, 20, 9, 13, -40), (-9, -19, 7, 12, 50)], sd+1); e = nd.distance_transform_edt(m); H = np.where(m, H-np.round(2.4*sstep(e/10)).astype(int), H); core = m & (e+1.6*noise(4, sd+3) > 5); TB[m & (e+noise(3, sd+4) > 1.5)] = 4; TB[core] = 19; dell |= m
        rr = np.random.default_rng(S0+sd).random((SZ, SX)); FL[(TB == 4) & m & (rr < 0.05)] = 10; INFO[kind] = dict(가운데=P(z, x), 칸=int(m.sum()), 굳은진흙=int(core.sum()))
    elif kind == '기둥무리':                                     # 현무암 기둥: 잘게 나눈 칸마다 높이가 다름
        z, x = spot(1, 60, sd); m = blob(z, x, [(0, 0, 9, 14, 30), (9, 13, 6, 9, -20), (-8, -13, 5, 8, 70)], sd+1); rs = np.random.default_rng(S0+sd); cz, cx = np.nonzero(m); pt = rs.permutation(len(cz))[:max(len(cz)//6, 5)]; tr_ = cKDTree(np.c_[cz[pt], cx[pt]]); _, id_ = tr_.query(np.c_[cz, cx]); e = nd.distance_transform_edt(m); hp = np.clip(np.round(e[cz[pt], cx[pt]]*0.8+rs.normal(0.6, 1.3, len(pt))), 1, 8)
        h = np.zeros((SZ, SX)); h[cz, cx] = hp[id_]; m = rk(m, h, [(9, .82), (10, .18)], seed=sd+5); INFO[kind] = dict(가운데=P(z, x), 칸=int(m.sum()), 기둥=len(pt), 높이최대=int(ROCK[m].max()))
    elif kind == '용암혀':                                       # 식어 굳은 낮은 용암 흐름(비탈 아래쪽으로 넓어짐), 1–2칸
        z, x = spot(1, 60, sd); gs = nd.gaussian_filter(H.astype(np.float32), 14); gz_, gx_ = np.gradient(gs); pth = []; pz, px = float(z), float(x); dr = None
        for _ in range(95):
            v = np.array([-gz_[int(pz), int(px)], -gx_[int(pz), int(px)]]); v = v/(np.linalg.norm(v)+1e-6); dr = v if dr is None else dr*0.86+v*0.14; dr /= np.linalg.norm(dr)+1e-6; pth.append((pz, px)); pz, px = np.clip(pz+dr[0]*.9, 2, SZ-3), np.clip(px+dr[1]*.9, 2, SX-3)
            if WT[int(pz), int(px)] < 0.75: break
        pth = np.array(pth); ds, id_ = cKDTree(pth).query(np.c_[ii.ravel(), jj.ravel()]); ds = ds.reshape(SZ, SX); pr = (id_/len(pth)).reshape(SZ, SX); m = one((ds+2.0*noise(5, sd+1)+1.0*noise(2.2, sd+2) < 3.0+4.5*pr**1.4) & (WT > 0.7)); m = unrun(m, sd+3, WT > 0.7, 60); e = nd.distance_transform_edt(m)
        m = rk(m, 1+(e > 2.2)*1+((e > 2.2) & (e < 4) & (noise(4, sd+4) > 0.7)), [(11, .28), (10, .44), (9, .28)], nsig=3.2, seed=sd+5); INFO[kind] = dict(가운데=P(int(pth[len(pth)//2, 0]), int(pth[len(pth)//2, 1])), 칸=int(m.sum()), 길이=int(len(pth)*.9))
    elif kind == '응회암언덕': z, x = spot(1, 60, sd); m = blob(z, x, [(0, 0, 10, 16, 120), (11, 9, 7, 11, 20)], sd+1); e = nd.distance_transform_edt(m); m = rk(m, np.clip(np.round(e*.8+1.3*noise(2.4, sd+2)), 1, 6), [(8, .80), (10, .12), (3, .08)], seed=sd+3); INFO[kind] = dict(가운데=P(z, x), 칸=int(m.sum()), 높이최대=int(ROCK[m].max()))
    elif kind == '응회암등': z, x = spot(1, 60, sd); INFO[kind] = spine(z, x, [(8, .74), (2, .14), (10, .12)], 60, 3.6, 4, sd)
    elif kind == '석회턱': z, x = spot(1, 60, sd); INFO[kind] = spine(z, x, [(17, .60), (18, .28), (2, .12)], 46, 2.9, 3, sd, 13)
    elif kind == '검은표석': z, x = spot(1, 60, sd); INFO[kind] = boulders(z, x, [(11, .30), (10, .50), (9, .20)], 12, 4.8, sd)
    elif kind == '화강암표석': z, x = spot(1, 60, sd); INFO[kind] = boulders(z, x, [(16, .88), (2, .12)], 10, 4.9, sd)
    elif kind == '섬못':                                         # 가운데 작은 섬이 있는 굽은 못 하나
        z, x = spot(-1, 80, sd, .6); m = blob(z, x, [(0, 0, 16, 25, 35), (14, -17, 10, 15, -10), (-13, 15, 9, 13, 80)], sd+1); e = nd.distance_transform_edt(m); cz, cx = np.unravel_index(int(np.argmax(e)), e.shape); isl = (ell(cz+2, cx-3, 3.4, 5.2, 60)+0.3*noise(2, sd+2) < 1) & (e > 4); p = m & ~isl
        rim = nd.binary_dilation(m, iterations=3) & ~m; wl = int(H[rim].min())-1; dep = np.clip(1+np.round(np.minimum(nd.distance_transform_edt(p), e)/3.2), 1, 4).astype(int); H[p] = np.minimum(H[p], wl-dep[p]); H[isl] = wl+1+(nd.distance_transform_edt(isl) > 2)[isl]; pond |= p; WL[p] = wl; TB[p] = 5; levels.append((p, wl)); k = nd.binary_dilation(m, iterations=4) & ~m & (WT > 0); H[k] = np.clip(H[k], wl+1, np.maximum(wl+1, (H[k]+wl+1)//2)); INFO[kind] = dict(가운데=P(z, x), 칸=int(p.sum()), 섬칸=int(isl.sum()), 물높이=wl)
    elif kind == '해바라기들':
        ok = OPEN & (WT > .95); z, x = spot(0, 60, sd, .3); z, x = (z, x) if not ok.any() else [int(v) for v in np.unravel_index(int(np.where(ok & (np.min([np.hypot(ii-a_, jj-b_) for a_, b_ in used_pt[:-1]], 0) > 170 if used_pt[:-1] else ok), nd.gaussian_filter(OPEN.astype(np.float32), 18)+.05*noise(20, sd+1), -9).argmax()), OPEN.shape)]; used_pt[-1] = (z, x)
        m = blob(z, x, [(0, 0, 17, 28, 65), (15, 14, 10, 16, 10)], sd+2); r = np.random.default_rng(S0+sd).random((SZ, SX)); FL[m & grass & (r < 0.05+0.22*(noise(4, sd+3) > 0.1)*sstep(nd.distance_transform_edt(m)/7))] = 5; flw |= m; INFO[kind] = dict(가운데=P(z, x), 칸=int(m.sum()), 해바라기=int((FL == 5).sum()))
    elif kind == '찔레둔덕':
        z, x = spot(1, 60, sd); m = blob(z, x, [(0, 0, 14, 21, 10), (-11, 14, 8, 13, 60)], sd+1); H = np.where(m, H+np.round(2.2*sstep(nd.distance_transform_edt(m)/10)).astype(int), H); r = np.random.default_rng(S0+sd).random((SZ, SX)); c = noise(3, sd+2); FL[m & (r < .20) & (c > 0.35)] = 6; FL[m & (r > .90) & (c < -0.5)] = 7; flw |= m; INFO[kind] = dict(가운데=P(z, x), 칸=int(m.sum()), 찔레=int((FL == 6).sum()), 진달래=int((FL == 7).sum()))
    elif kind == '고사리골':
        z, x = spot(-1, 60, sd, .3); m = blob(z, x, [(0, 0, 10, 23, 95), (13, 9, 8, 12, 30)], sd+1); e = nd.distance_transform_edt(m); H = np.where(m, H-np.round(2.5*sstep(e/8)).astype(int), H); c = noise(4, sd+2); TB[m & (e > 2) & (c > 0.45)] = 20; TB[m & (e > 2) & (c < -0.6)] = 21; r = np.random.default_rng(S0+sd).random((SZ, SX)); FL[m & (r < .16)] = 8; FL[m & (r > .72)] = 9; dell |= m; INFO[kind] = dict(가운데=P(z, x), 칸=int(m.sum()), 고사리=int(((FL == 8) | (FL == 9)).sum()))
if F_ in '356':                                              # 화산 둘레: 능선 쪽에 흩어진 작은 현무암·응회암 노두(크기·모양·재질이 저마다 다름)
    rs = np.random.default_rng(S0+880); want = int(base.sum()/6500); cz, cx = np.nonzero((WT > 0.85) & ~mR & (dprot > 16)); pr = np.exp(np.clip(nd.gaussian_filter(rel, 3)[cz, cx], -3, 3)*0.7); pts = []; n0 = int(mR.sum()); big_ = nd.distance_transform_edt(~mR)
    for i in rs.choice(len(cz), 6000, p=pr/pr.sum()):
        if len(pts) >= want: break
        z, x = int(cz[i]), int(cx[i])
        if big_[z, x] < 34 or any(math.hypot(z-a_, x-b_) < 30+rs.random()*45 for a_, b_ in pts): continue
        al = np.zeros((SZ, SX), bool); R = 22; sl = (slice(max(z-R, 0), z+R+1), slice(max(x-R, 0), x+R+1)); f_ = nd.gaussian_filter(rs.standard_normal(ii[sl].shape), 1.8); f_ /= f_.std(); dg = CFG['방향']+rs.normal(0, 28); r0_ = rs.choice([2.2, 3.2, 4.4, 6.0], p=[.32, .34, .22, .12]); e_ = np.full(ii[sl].shape, 9.)
        for k in range(1+int(rs.random()*3)):
            dz, dx = (0, 0) if k == 0 else rs.normal(0, r0_*1.5, 2); rr = r0_*(1 if k == 0 else 0.6); t_ = math.radians(dg); u = (jj[sl]-x-dx)*math.cos(t_)+(ii[sl]-z-dz)*math.sin(t_); v = -(jj[sl]-x-dx)*math.sin(t_)+(ii[sl]-z-dz)*math.cos(t_); e_ = np.minimum(e_, (u/(rr*1.5))**2+(v/(rr*0.8))**2)
        m_ = e_+0.33*f_ < 1; m_ &= ~(nd.uniform_filter(m_.astype(float), 3) < 0.3); al[sl] = m_; hh = np.zeros((SZ, SX)); hh[sl] = np.clip(np.round(nd.distance_transform_edt(m_)*0.9+0.5*f_), 1, 5); rk(al, hh, [(8, .78), (10, .22)] if rs.random() < .45 else [(9, .45), (10, .4), (11, .15)], 1.6, 900+len(pts)); pts.append((z, x))
    INFO['작은노두'] = dict(가운데=P(*pts[0]), 개수=len(pts), 칸=int(mR.sum())-n0)
near = np.zeros((SZ, SX), np.int32)-999
for p, wl in levels: k = nd.binary_dilation(p, iterations=5) & ~pond; near[k] = np.maximum(near[k], wl+1)
for _ in range(3): H = np.maximum(H, near); H = np.where(pond, H, limit_step(H, (WT > 0) & ~pond))
H = np.where(pond, H, np.maximum(H, near)); Hland = H.copy(); ROCK[WT <= 0] = 0; H = H+ROCK; leak = int(sum((nd.binary_dilation(p) & ~pond & (H <= wl)).sum() for p, wl in levels)); print('볼거리', round(time.time()-T0), '초', flush=True)
# ---------------- C 숲
spec = importlib.util.spec_from_file_location('s3', WS/'Editing/15-2/나무/s3_배정.py'); s3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s3); s3.load_lib(); LIB = s3.LIB; POOL = collections.defaultdict(list)
for tn, dl in LIB.items():
    if not dl['special'] and dl['cls'] in ('소', '중') and 5 <= dl['h'] <= 16 and dl['fam'] in ('oak', 'dark', 'dead') and not (dl['fam'] == 'dead' and dl['w'] > 13): POOL[(dl['fam'], dl['cls'])].append(tn)
if CFG['우산']:                                               # 사바나: 높이보다 넓게 퍼진 나무를 먼저
    for k in list(POOL): w_ = sorted(POOL[k], key=lambda t: -LIB[t]['w']/LIB[t]['h']); POOL[k] = w_[:max(8, len(w_)//3)]
print('나무 감', {k: len(v) for k, v in POOL.items()}, flush=True)
gzz, _ = np.gradient(nd.gaussian_filter(Hland.astype(np.float32), 6)); valley = sstep(-(Hland-nd.uniform_filter(Hland.astype(np.float32), 31))/3)
def around(m, r, seed): return (nd.distance_transform_edt(~m) < r+0.35*r*noise(6, seed)) if m.any() else m
glade = np.abs(warp(noise(26, 106), 10, 18, 107)) < (0.14 if CFG['우산'] else 0.20); keep = OPEN | around(pond, 9, 108) | around(mR, 13, 110) | around(dell | flw, 7, 112) | glade
sc = warp(noise(17, 100), 14, 30, 101)+0.45*noise(45, 103)+0.8*sstep(gzz*4)+0.5*valley; can = base & ~keep; GR = (sc > np.quantile(sc[can], 1-min(0.95, CFG['숲']*KF))) & ~keep & (WT > 0.4) & soil; GR = unrun(tidy(GR, 150, 2.2, 104, ~keep & (WT > 0.4)), 640, ~keep & (WT > 0.4), 150)
g2 = np.random.default_rng(S0+102); occ = np.zeros((SZ, SX), bool); trees = []
def mark(a, z, x, r): R = int(r)+1; s = (slice(max(z-R, 0), z+R+1), slice(max(x-R, 0), x+R+1)); a[s] |= (np.hypot(ii[s]-z, jj[s]-x) < r)
core = sstep(nd.distance_transform_edt(GR)/10); cz, cx = np.nonzero(GR); r0, r1 = CFG['간격']; okT = np.isin(GB, [i for i, n in enumerate(NM) if n in ('grass_block', 'podzol', 'coarse_dirt', 'dirt', 'moss_block')])
for i in g2.permutation(len(cz)):
    z, x = int(cz[i]), int(cx[i])
    if occ[z, x] or not okT[z, x] or g2.random() > 0.10*(0.4+core[z, x]): continue
    mark(occ, z, x, r0+(r1-r0)*g2.random()); trees.append((z, x, 1))
fz, fx = np.nonzero((WT > 0.6) & ~keep & ~nd.binary_dilation(GR, iterations=6) & okT); nl = 0; LIM = int(base.sum()/4200*KF); occ2 = occ.copy()
for i in g2.permutation(len(fz)):
    if nl >= LIM: break
    z, x = int(fz[i]), int(fx[i])
    if occ2[z, x] or occ[z, x]: continue
    mark(occ2, z, x, 22); mark(occ, z, x, 9); trees.append((z, x, 0)); nl += 1
r3 = random.Random(S0+103); USE = collections.Counter(); TL = []; CAN = np.zeros((SZ, SX), bool); NOCAN = prot | SOFT | mR | pond; fams, wts = list(CFG['계열']), list(CFG['계열'].values())
for z, x, ing in trees:
    fam = r3.choices(fams, wts)[0]; cls = '소' if r3.random() < (0.35 if ing else 0.6) else '중'; cands = POOL.get((fam, cls)) or POOL.get((fam, '소')) or POOL[('oak', '중')]; tn = r3.choice(sorted(cands, key=lambda t_: (USE[t_], r3.random()))[:5]); rot = r3.randrange(4)
    vx, vz, vb = s3.variant(tn, rot); a_, b_ = vz+z, vx+x
    if a_.min() < 1 or b_.min() < 1 or a_.max() > SZ-2 or b_.max() > SX-2 or NOCAN[a_, b_].any(): continue
    USE[tn] += 1; CAN[a_, b_] = True; TL.append(dict(x=int(x+BX0), z=int(z+BZ0), t=tn, rot=rot, fam=fam, 무리=ing))
BU = np.zeros((SZ, SX), np.int8); edge = (nd.binary_dilation(GR, iterations=7) & ~nd.binary_erosion(GR)) | (nd.binary_dilation(OPEN, iterations=4) & ~OPEN); okb = (WT > 0.5) & ~CAN & ~nd.binary_dilation(pond, iterations=2) & ~mR & ~dell & ~flw & ~OPEN & okT & ~SOFT; bz, bx = np.nonzero(okb & edge)
for i in g2.permutation(len(bz))[:int(base.sum()*0.0065*KF*min(1, CFG['숲']/0.42+0.15)*(0.5 if CFG['우산'] else 1))]:
    z, x = int(bz[i]), int(bx[i]); hgt = 1+int(g2.random() < 0.4); cl = [(z, x)]
    for _ in range(1+int(g2.random()*5)): c = cl[int(g2.random()*len(cl))]; d_ = [(0, 1), (1, 0), (0, -1), (-1, 0), (1, 1)][int(g2.random()*5)]; cl.append((c[0]+d_[0], c[1]+d_[1]))
    for c in cl:
        if okb[c]: BU[c] = hgt
FL[(BU > 0) | CAN | mR | pond | ~soil] = 0
# ---------------- 수치
chg = (H != G) | (TB != 0); OKL = (WT > 0) & ~nd.binary_dilation(pond)
def newsteps(Hh, Gg, m):
    n = 0
    for ax in (0, 1): a_, b_ = np.abs(np.diff(Hh, axis=ax)), np.abs(np.diff(Gg, axis=ax)); k = (m[1:] | m[:-1]) if ax == 0 else (m[:, 1:] | m[:, :-1]); n += int(((a_ > 1) & (a_ > b_) & k).sum())
    return n
def wstd(h): h = h.astype(np.float64); u = nd.uniform_filter(h, 64); return np.sqrt(np.maximum(nd.uniform_filter(h*h, 64)-u*u, 0))
def plain(h, tree): gz, gx = np.gradient(nd.uniform_filter(h.astype(np.float32), 3)); return (wstd(h) <= 2.5) & (np.hypot(gz, gx) < 0.2) & ~tree & (nd.uniform_filter(tree.astype(np.float32), 64) < 0.08)
s0, s1 = wstd(G), wstd(H); c64 = M & (dedge > 24); INNER = nd.binary_erosion(WT > 0.4, iterations=3); P0 = plain(G, TR) & grass & ~wet; P1 = plain(H, TR | CAN | (BU > 0)) & grass & ~wet & ~pond & ~mR & (TB == 0); D_ = Hland-G
def cm(m, a): c = circs(m, a)[1]; return round(max(c.values()), 3) if c else 0
ST = dict(들=F_, 세기=dict(높이=KH, 숲=KF, 트인=KO), 판독='사본 snap_1212d 12/12 22:22', 범위=[BX0, BZ0, BX0+SX-1, BZ0+SZ-1], 방향=CFG['방향'], 덩어리칸=int(M.sum()), 바꿀수있는열=int((WT > 0).sum()), 트인들=dict(비율=round(float(OPEN[base].mean()), 3), 덩어리=int(nd.label(OPEN)[1]), 원형도최대=cm(OPEN, 400), 곧은16=st16(OPEN, INNER)),
          땅=dict(바뀐열=int(chg.sum()), 올림최대=int(D_.max()), 깎음최대=int(-D_.min()), 등고곧은16={l: st16(D_ >= l) for l in (2, 3, 4, 6)}, 깎음곧은16={l: st16((D_ <= -l) & ~pond) for l in (2, 3)}, 등고3원형도=cm(D_ >= 3, 150), 새로생긴턱_땅=newsteps(np.where(pond, G, Hland), G, OKL), 바위턱=newsteps(H, Hland, mR)), 볼거리=INFO, 못물샘=leak, 못원형도=cm(pond, 60), 바위곧은16=st16(mR), 바위칸=int(mR.sum()),
          흙길흔적_지킴=int(trace.sum()), 꽃풀=int((FL > 0).sum()), 숲=dict(설계나무=len(TL), 무리나무=sum(t['무리'] for t in TL), 외톨이=sum(1-t['무리'] for t in TL), 계열=dict(collections.Counter(t['fam'] for t in TL)), 나무종류=len(USE), 숲무리=int(nd.label(GR)[1]), 가장큰무리비율=round(float(np.bincount(nd.label(GR)[0].ravel())[1:].max()/max(GR.sum(), 1)), 3) if GR.any() else 0, 수관덮개_전체=round(float(CAN[WT > 0].mean()), 3), 수관덮개_숲안=round(float(CAN[GR].mean()), 3) if GR.any() else 0, 수관_트인들안=round(float(CAN[OPEN].mean()), 3), 덤불열=int((BU > 0).sum()), 무리원형도=cm(GR, 150), 무리곧은16=st16(GR, INNER)),
          평야=dict(창64표준편차중앙=[round(float(np.median(s[c64])), 2) for s in (s0, s1)], 평야판정창=[round(float((s[c64] <= 2.5).mean()), 3) for s in (s0, s1)], 평야칸=[round(float(p[c64].mean()), 3) for p in (P0, P1)]), 지킬곳바뀐열=int((chg & (prot | SOFT)).sum()), 지킬곳나무덤불꽃=int(((CAN | (BU > 0) | (FL > 0)) & (prot | SOFT)).sum()), 땅Y=[int(H[chg & ~pond].min()), int(H[chg].max())])
np.savez_compressed(HERE/f'설계3_{F_}.npz', G=G, H=H, TB=TB, WL=WL, ROCK=ROCK, FL=FL, CAN=CAN, BU=BU, OPEN=OPEN, GR=GR, WT=WT, PROT=prot | SOFT, M=M, origin=np.array([BX0, BZ0]))
json.dump(TL, open(HERE/f'나무3_{F_}.json', 'w', encoding='utf8'), ensure_ascii=False); json.dump(ST, open(HERE/f'설계3_{F_}_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(json.dumps(ST, ensure_ascii=False)); print(round(time.time()-T0), '초')
