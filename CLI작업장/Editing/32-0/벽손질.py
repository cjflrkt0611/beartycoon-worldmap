"""22-7 고원 외벽(4판, 우링위안 꼴) — 고칠 칸 목록 + 전후 그림(세계에는 15-1_고침으로 씀).
벽은 깎기만 하고 밖으로 내밀지 않는다: 깎는 깊이가 위로 갈수록 커지기만 하므로 처마처럼 튀어나온 곳이 생기지 않음.
바위 기둥(보로노이 칸)마다 물러서는 높이·깊이를 따로 뽑고, 칸 사이는 세로 틈, 바깥 기둥 일부는 고원보다 낮게 끊음. 밑에는 틈 아래로 크게 쌓인 돌비탈.
보호: 건물 8칸·물 5칸·나무 4칸 안. 갇힌 구덩이·뜬 덩어리·덮인 잔디·눈 밑 잔디를 스스로 고치고 검사함.
python -X utf8 반복.py <구간> <쓰기 전 백업 리전>  → QA/22-7/<구간>.json, Editing/22-7/<구간>_전후.png"""
import sys, json, math, importlib.util, collections, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[2]; OUT = Path(__file__).resolve().parent; import time; t00 = time.time(); tick = lambda q: print(f'[{time.time()-t00:.0f}s]', q, flush=True); sys.path.insert(0, str(WS/'Source'))
spec = importlib.util.spec_from_file_location('C', WS/'Source/12-13_공통.py'); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
import b94_lib as L, b31_io as io
def cf(x0, x1, z0, z1, cx, cz, seed, sp, after=()): return dict(after=after, box=(x0, x1, z0, z1), c=(cx, cz), Y=(-30, 205), seed=seed, sp=sp)
CFG = {'바람서': cf(4200, 4760, 1720, 2170, 4480, 1950, 11, 16), '바람북서': cf(4520, 4880, 1280, 1700, 4690, 1480, 12, 13), '바람북동': cf(5220, 5620, 1300, 1740, 5420, 1500, 13, 17),
       '바람남': cf(4830, 5300, 2040, 2460, 5060, 2230, 14, 14), '바람남동': cf(5170, 5680, 1910, 2340, 5430, 2130, 15, 18, ('바람남',)), '바람가운데': cf(4640, 5480, 1480, 2080, 5060, 1780, 16, 15, ('바람서', '바람북서', '바람북동', '바람남', '바람남동'))}
CFG['새벽녘'] = dict(cf(2400, 3860, 2640, 3760, 3050, 3300, 21, 24), Y=(-20, 135), 비탈=True, 빼기=[(2970, 3160, 3560, 3760)])      # 시작의 대지: 비탈을 살린 넓은 바위 갈비 + 풀 턱, 남쪽 꽃 계단은 그대로
DONE = np.load(WS/'Editing/22-7/끝난칸.npy')      # 사용자가 확정한 북벽 열: 손대지 않음
name = sys.argv[1]; G = CFG[name]; x0, x1, z0, z1 = G['box']; Y0, Y1 = G['Y']; cx, cz = G['c']
SRC = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(L.AR)      # 다시 만들 때는 쓰기 전 백업 리전
V = C.load_box(SRC, x0, x1, z0, z1, Y0, Y1); tick('읽음'); R = io.REG; T = C.tables(); K = R.keys; NM = R.names
NAT = np.array([n in ('stone', 'andesite', 'diorite', 'granite', 'tuff', 'dirt', 'coarse_dirt', 'grass_block', 'cobblestone', 'mossy_cobblestone', 'calcite', 'deepslate', 'moss_block', 'podzol', 'rooted_dirt', 'cobbled_deepslate', 'smooth_basalt', 'dripstone_block', 'mud', 'clay', 'snow_block', 'gravel') or n.endswith('_ore') for n in NM]+[False])
solid = ~(T['air'][V] | T['plant'][V] | T['fluid'][V] | T['tree'][V])
ART = T['art'].copy(); ART[:len(NM)] &= ~np.array([n.endswith('_ore') for n in NM]); SLP = G.get('비탈', False); artc = (ART if SLP else T['art'])[V].any(0); flc = T['fluid'][V].any(0); trc = T['tree'][V]
sc = solid & ~T['art'][V]; vo = ~solid; rf = np.logical_or.accumulate(solid[::-1], 0)[::-1]; cave = ((vo & rf & ~T['tree'][V]).sum(0) >= 4); del vo, rf; cave = ndi.binary_opening(cave, iterations=3)
done = np.zeros(cave.shape, bool); q_ = DONE[(DONE[:, 0] >= x0) & (DONE[:, 0] < x1) & (DONE[:, 1] >= z0) & (DONE[:, 1] < z1)]; done[q_[:, 1]-z0, q_[:, 0]-x0] = True
ND_low = lambda V_: (np.arange(V_.shape[0])[:, None, None]+Y0 < 40)
hg = np.where(sc.any(0), sc.shape[0]-1-np.argmax(sc[::-1], 0), 0) + Y0
# 고원: 가운데 점과 이어진 높은 땅
hi = hg > np.percentile(hg[max(cz-z0-40, 0):cz-z0+40, cx-x0-40:cx-x0+40], 50) - 60
# 고원끼리 다리로 이어져 한 덩어리로 잡히던 것(1판 잘못)을 막음: 가는 다리를 떼고 고원을 갈라 가운데 것만
hi = ndi.binary_opening(hi, iterations=12)
lab, nl = ndi.label(hi); me = lab[cz-z0, cx-x0]; Pm = lab == me; assert me
oth = hi & ~Pm; do = ndi.distance_transform_edt(~oth) if oth.any() else np.full(hi.shape, 999.); mine = np.clip((do-ndi.distance_transform_edt(~Pm)-6)/14, 0, 1)
def smooth(m, sg): k_ = ndi.gaussian_filter(m.astype(np.float32), sg); return ndi.gaussian_filter(np.where(m, hg, 0).astype(np.float32), sg)/np.maximum(k_, 1e-6), k_
top, _ = smooth(Pm & ~artc & ~done, 12); lowm = ~ndi.binary_dilation(hi, iterations=6) & ~artc; bot, k1 = smooth(lowm, 12); b2, _ = smooth(lowm, 40); bot = np.where(k1 > 1e-3, bot, b2); h = np.maximum(top-bot, 10)
d2 = np.where(Pm, ndi.distance_transform_edt(Pm), -ndi.distance_transform_edt(~Pm)).astype(np.float32)
Z, X = np.mgrid[z0:z1, x0:x1]
dn = ndi.distance_transform_edt(~done) if done.any() else np.full(hi.shape, 999.)
RW = 44 if SLP else 26; w = np.clip((dn-1)/6, 0, 1)*np.clip((h-35)/25, 0, 1)*np.clip((d2+RW)/8, 0, 1)*np.clip((RW-d2)/8, 0, 1)
if SLP: gy_, gx_ = np.gradient(ndi.gaussian_filter(hg.astype(np.float32), 5)); w *= np.clip((np.hypot(gy_, gx_)-.65)/.4, 0, 1)
for a_, b_, c_, e_ in G.get('빼기', ()): m_ = np.zeros(w.shape, bool); m_[c_-z0:e_-z0, a_-x0:b_-x0] = True; r_ = np.random.default_rng(5); w *= np.clip((ndi.distance_transform_edt(~m_)-22+ndi.gaussian_filter(r_.standard_normal(w.shape), 9)*9*1.9*14)/26, 0, 1)*~m_      # 네모 경계가 직선으로 보이지 않게 굽혀 흐림
ed = lambda m: ndi.distance_transform_edt(~m) if m.any() else np.full(m.shape, 999.)
topb = np.take_along_axis(V, (hg-Y0)[None], 0)[0]; CAL = topb == R.get('calcite'); lowf_ = flc & (hg < bot+35); calc = (CAL & (hg < bot+35)) | (lowf_ & (ed(CAL) < 8))      # 발치 석회 계단 연못
gyy, gxx = np.gradient(ndi.gaussian_filter(hg.astype(np.float32), 2)); PN = np.array([n in ('gravel', 'dirt_path', 'coarse_dirt', 'cobblestone', 'mossy_cobblestone', 'stone_bricks', 'packed_mud', 'andesite') for n in NM]+[False])
path = PN[topb] & (hg > top-14) & (np.hypot(gyy, gxx) < (.8 if SLP else 1.2)) & (d2 > 0); lb_, n_ = ndi.label(ndi.binary_dilation(path, np.ones((3, 3)))); sz_ = np.bincount(lb_.ravel()); path &= (sz_ >= 40)[lb_]; print('길 열', int(path.sum()))
for p_ in G.get('after', ()): q_ = np.unique(np.load(WS/f'QA/22-7/{p_}.npz')['c'][:, [0, 2]], axis=0); q_ = q_[(q_[:, 0] >= x0) & (q_[:, 0] < x1) & (q_[:, 1] >= z0) & (q_[:, 1] < z1)]; m_ = np.zeros(hi.shape, bool); m_[q_[:, 1]-z0, q_[:, 0]-x0] = True; calc |= ndi.binary_dilation(m_, iterations=2)
TOPF = ndi.binary_opening((hg > top-14) & (np.hypot(gy_, gx_) < .8) if SLP else (hg > top-12), iterations=2)      # 고원 윗면 발자국: 이 안의 낮은 둔덕을 벽으로 보고 깎던 것(1차 잘못)을 막음
yy_ = np.arange(V.shape[0])[:, None, None]; sf = (T['fluid'][V] & (yy_ > hg-Y0-9)).any(0); wt_ = sf & (hg > bot+4)      # 땅속 깊은 물은 층마다 따로 지킴
old_ = np.zeros(hi.shape, bool)
for f_ in sorted((WS/'QA/22-7').glob('바람*.npz')):
    q_ = np.unique(np.load(f_)['c'][:, [0, 2]], axis=0) if 'c' in np.load(f_).files else np.zeros((0, 2), int); q_ = q_[(q_[:, 0] >= x0) & (q_[:, 0] < x1) & (q_[:, 1] >= z0) & (q_[:, 1] < z1)]; old_[q_[:, 1]-z0, q_[:, 0]-x0] = True
old_ = ndi.binary_closing(old_, iterations=2); wall = (w > .3) & (mine > .3); face_ = np.abs(d2) < 5; M_ = wall & ~old_ & ~done & face_; M_ = ndi.binary_opening(M_, iterations=1); lb_, n_ = ndi.label(M_); sz_ = np.bincount(lb_.ravel()); sz_[0] = 0; M_ = (sz_ >= 180)[lb_]
rs_ = np.random.default_rng(77); M_ = ndi.distance_transform_edt(~M_) < np.where(d2 > 0, 9, 24); ds_ = ndi.distance_transform_edt(M_)+ndi.gaussian_filter(rs_.standard_normal(w.shape), 4)*14
w = w*mine*np.clip(ds_/5, 0, 1)*np.clip(ed(path)/5, 0, 1); w = ndi.gaussian_filter(w, 1.5)*M_; w = np.where(w < .03, 0, w); w[done] = 0
for q_ in range(1, n_+1):
    if sz_[q_] >= 180: k_ = np.argwhere(lb_ == q_); print('손볼 벽', 'x', k_[:, 1].min()+x0, k_[:, 1].max()+x0, 'z', k_[:, 0].min()+z0, k_[:, 0].max()+z0, '열', int(sz_[q_]))
np.savez_compressed(OUT/f'_벽손_{name}_판.npz', w=w, o=(x0, z0)); 
if len(sys.argv) > 3 and sys.argv[3] == '자리': sys.exit()
_g = np.gradient(ndi.gaussian_filter(hg.astype(np.float32), 3)); _s = np.hypot(*_g); rough = ndi.uniform_filter(np.abs(hg-ndi.gaussian_filter(hg.astype(np.float32), 2.5)), 9)
TAL = (mine > .3) & (d2 > -75) & (d2 < 5) & (hg > ndi.minimum_filter(hg, 61)+6) & (hg < top-12) & (_s > .45) & (_s < 2.6) & (ed(artc) > 6) & (ed(path) > 4) & (ed(trc.any(0)) > 3) & (ed(sf) > 6) & (ed(calc) > 8) & (ed(done) > 4) & (ed(cave & (hg > bot+4)) > 0)
TAL = ndi.binary_opening(TAL, iterations=2); TF = np.clip(ndi.distance_transform_edt(TAL)/5, 0, 1)*np.clip((3.2-rough)/1.2, .25, 1); print('비탈 결 열', int(TAL.sum()))
# 바뀌는 구역 + 60칸만 계산
FV, fx, fz, fhg = V, x0, z0, hg; q_ = np.nonzero((w > 0) | TAL); a0_, a1_ = max(q_[0].min()-60, 0), q_[0].max()+61; b0_, b1_ = max(q_[1].min()-60, 0), q_[1].max()+61; CR = np.s_[a0_:a1_, b0_:b1_]
V = V[:, a0_:a1_, b0_:b1_].copy(); solid = solid[:, a0_:a1_, b0_:b1_]; TOPF, path, TAL, TF = TOPF[CR], path[CR], TAL[CR], TF[CR]; top, bot, h = top[CR], bot[CR], h[CR]; w, d2, Z, X, flc = w[CR], d2[CR], Z[CR], X[CR], flc[CR]; x0, z0 = x0+int(b0_), z0+int(a0_); x1, z1 = x0+V.shape[2], z0+V.shape[1]
BLK = OUT/f'_벽손_{name}_막힘.npy'; blk = np.load(BLK) if BLK.exists() else np.zeros(Z.shape, bool)
for ax_, az_, bx_, bz_, r_ in ((4316, 1976, 4284, 1984, 16), (4320, 1958, 4306, 1958, 14), (5346, 2256, 5334, 2290, 17), (5438, 2268, 5438, 2292, 15)):      # 폭포 동굴 입구·출구 앞에는 쌓지 않음
    tt_ = np.clip(((X-ax_)*(bx_-ax_)+(Z-az_)*(bz_-az_))/((bx_-ax_)**2+(bz_-az_)**2), 0, 1); blk = blk | (np.hypot(X-ax_-tt_*(bx_-ax_), Z-az_-tt_*(bz_-az_)) < r_)      # 골짜기·틈을 막는 자리: 돌비탈을 쌓지 않음
YA, YB = int(bot[w > 0].min()), int(top[w > 0].max()); print(name, '마루', YB, '밑', YA, '벽 높이', np.percentile(h[w > .5], [5, 50, 95]).round())
def grow(m, r): 
    m = m.astype(np.uint8)
    for a_ in range(3): m = ndi.maximum_filter1d(m, 2*r+1, axis=a_)
    return m.astype(bool)
AR3 = T['art'][V]; ro_ = np.logical_or.accumulate(solid[::-1], 0)[::-1]; cv_ = ~solid & ro_ & ~T['tree'][V] & ~T['fluid'][V]; cv_ = ndi.binary_erosion(cv_, iterations=2); lb3, n3 = ndi.label(cv_); s3 = np.bincount(lb3.ravel()); s3[0] = 0; cv_ = (s3 > 300)[lb3]; del lb3
cv_ = ndi.binary_dilation(cv_, iterations=2); hf = cv_[:cv_.shape[0]//2*2, :cv_.shape[1]//2*2, :cv_.shape[2]//2*2].reshape(cv_.shape[0]//2, 2, cv_.shape[1]//2, 2, cv_.shape[2]//2, 2).any((1, 3, 5)); dc_ = ndi.distance_transform_edt(~hf).astype(np.float32)*2 if hf.any() else np.full(hf.shape, 99., np.float32)
nk_ = ndi.gaussian_filter(np.random.default_rng(5).standard_normal(hf.shape).astype(np.float32), 3); nk_ /= nk_.std(); hf = dc_ < 8.5+nk_*1.8; KC = np.zeros(cv_.shape, bool); u_ = hf.repeat(2, 0).repeat(2, 1).repeat(2, 2); KC[:u_.shape[0], :u_.shape[1], :u_.shape[2]] = u_; del dc_, nk_, u_
KP3 = KC | grow(T['fluid'][V] & ~T['art'][V], 5) | grow(AR3, 4) | grow(T['tree'][V], 2) | grow(np.isin(V, [R.get('calcite')]) & ND_low(V), 4) ; tick('지킴')
rng = np.random.default_rng(G['seed']+900)
def nz2(s, amp): return ndi.gaussian_filter(rng.standard_normal(Z.shape), s)*s*1.9*amp
col = nz2(4, 5.0)+nz2(10, 5.0); warp = nz2(14, 1.0)*7; lm2 = nz2(11, 1.0); lmask = nz2(6, 1.0); gully = np.clip(-nz2(4, 1.0)-.8, 0, None)*5
# 지층: 두께 3~14칸, 턱 깊이 2~8칸(무른 층은 -3~0)을 층마다 따로 뽑음. 기울기는 자리마다 천천히 바뀜
U0 = .18*X+.11*Z+warp+nz2(45, 1.0)*6; umin = float(U0.min())+Y0-20; nb = int((U0.max()+Y1+40-umin)/3)+2
thk = rng.integers(3, 15, nb); edge = umin+np.cumsum(thk); hard = rng.random(nb) < .45; dep = np.where(hard, rng.uniform(2, 8, nb), rng.uniform(-3, 0, nb)); mat = rng.choice(5, nb, p=[.5, .26, .1, .08, .06]); mat[(mat == 2) & (thk > 5)] = 1; brk = nz2(9, 1.0); brk2 = nz2(3, 1.0); mo = nz2(5, 1.0); rub = nz2(4, 1.0)
KP = np.stack([edge-thk*.75, edge-thk*.25], 1).ravel(); KD = np.repeat(dep, 2)
def layer(y):
    u = y+U0; i = np.clip(np.searchsorted(edge, u), 0, nb-1); return i, np.interp(u, KP, KD)      # 층 가운데끼리 비탈로 이음(선반·혹 방지)
def rock(y, i):
    m = np.where((brk+np.sin(i*2.4)*.7) > .1, mat[i], np.where(brk2 > .9, 1, 0)); return MATS[m]
# 바위 기둥
from scipy.spatial import cKDTree
gx_, gz_ = np.meshgrid(np.arange(x0, x1, G['sp']), np.arange(z0, z1, G['sp'])); sd_ = np.stack([gz_.ravel(), gx_.ravel()], 1)+rng.uniform(-7, 7, (gx_.size, 2)); keep = rng.random(len(sd_)) < np.clip(.62+ndi.gaussian_filter(rng.standard_normal(gx_.shape), 2.5).ravel()*2.6, .22, 1); sd_ = sd_[keep]
wz, wx = nz2(5, 1.0)*2.2, nz2(5, 1.0)*2.2; dq, iq = cKDTree(sd_).query(np.stack([(Z+wz).ravel(), (X+wx).ravel()], 1), k=2)
cell = iq[:, 0].reshape(Z.shape); gap = (dq[:, 1]-dq[:, 0]).reshape(Z.shape)      # gap 작을수록 두 기둥 사이 틈
n_ = len(sd_); sdd = d2[np.clip(sd_[:, 0]-z0, 0, Z.shape[0]-1).astype(int), np.clip(sd_[:, 1]-x0, 0, Z.shape[1]-1).astype(int)]
base = rng.uniform(0, 4, n_); nst = 3; sth = np.sort(rng.uniform(.25, .98, (n_, nst)), 1); std = rng.uniform(1.5, 4.5, (n_, nst)); low = (sdd < 14) & (rng.random(n_) < .5); lowt = rng.uniform(.5, .94, n_)
cw = rng.uniform(1.5, 6, n_)[cell]; cd = np.clip(nz2(16, 1.0)*6+13, 4, 22)
tal = np.clip(18+nz2(12, 1.0)*8+ndi.gaussian_filter(np.clip(4-gap, 0, 4)*3, 6), 5, 34); fine = nz2(2.5, 1.0)*.8
tilt = rng.uniform(-.004, .004, (n_, 2)); lz, lx = Z-sd_[cell, 0], X-sd_[cell, 1]
# 턱 높이: 기둥마다 조금 기울고, 잔 울퉁불퉁함, 기둥 가장자리로 갈수록 낮아짐(머리가 둥글게)
bend = np.clip(lz*tilt[cell, 0]+lx*tilt[cell, 1], -.07, .07)+nz2(2.2, 1.0)*.016+nz2(6, 1.0)*.022-.05*np.clip(1-gap/9, 0, 1)**2
tal = tal*(.4 if name == '바람가운데' else .7)
if SLP: std = std*.45; low = low & False; cd = np.clip(cd*.6, 3, 11); cw = cw*1.5; tal = tal*.45; base = base*.5
LOWD = 9 if SLP else 26
def cut(t):          # 깎는 깊이: t(0 밑 ~ 1 마루)가 커질수록 줄지 않음
    c_ = base[cell]*.6+np.clip(fine, 0, 1.5)
    for k_ in range(nst): c_ = c_+std[cell, k_]*np.clip((t-sth[cell, k_]-bend)/.022, 0, 1)
    c_ = c_+cd*np.clip(1-gap/(cw*(.6+.9*t)), 0, 1)
    return c_+np.where(low[cell] & (t > lowt[cell]+bend*1.6), LOWD, 0)
ap = (np.abs(sdd+1) < 11) & (rng.random(n_) < .62); aw = rng.uniform(4, 10, n_); at_ = np.clip(rng.beta(1.6, 1.5, n_)*.8+.14, .16, .93); at_[rng.random(n_) < .18] = .95
def addp(t):
    tc = at_[cell]+bend*1.5; q_ = aw[cell]*(1-.45*np.clip(t/np.maximum(tc, .1), 0, 1))*np.clip((gap-.8)/5, 0, 1); return np.where(ap[cell] & (t < tc), q_, 0)
STONE = [R.get(n) for n in ('stone', 'andesite', 'stone', 'tuff', 'stone', 'andesite', 'stone', 'cobblestone', 'stone', 'andesite', 'tuff', 'stone')]
MATS = np.array([R.get(n) for n in ('stone', 'andesite', 'tuff', 'cobblestone', 'andesite')])
GRS = R.get('grass_block', snowy=True)
GR, MOSS, AIR = R.get('grass_block', snowy=False), R.get('moss_block'), R.get('air')
T = C.tables(); NAT = np.concatenate([NAT[:-1], np.zeros(len(NM)+1-len(NAT), bool)]) if len(NAT) < len(NM)+1 else NAT
new = V.copy(); act = w > 0; zz, xx = np.nonzero(act); print('손대는 열', len(zz))
for y in range(max(YA-14, Y0+1), min(YB+8, Y1-1)):
    iy = y-Y0; t = np.clip((y-bot)/h, 0, 1.05)
    lay = solid[iy]; L0 = lay; lay = lay | (TOPF & (y > top-12)); dl = np.where(lay, ndi.distance_transform_edt(lay), -ndi.distance_transform_edt(~lay))
    li, _ = layer(y); out_t = np.where(blk, 0, np.clip((tal-(y-bot))*1.25, 0, 30))      # 돌비탈(1.25칸 나가고 1칸 오름)
    out_t = np.maximum(out_t, np.where(blk, 0, addp(t))); off = np.where(out_t > 0, out_t, -cut(t)); lay = L0; want = (dl + w*off) > 0; want = np.where(out_t > 0, want, ndi.binary_opening(want, np.ones((5, 5))) | (want & (w < .1)))      # 3칸보다 얇은 조각 걷기
    cur = V[iy]; si = STONE[0]
    add = want & ~lay & act & (out_t > 0) & (T['air'][cur] | T['plant'][cur]) & ~T['tree'][cur] & ~T['art'][cur] & ~T['fluid'][cur] & ~KP3[iy]
    up = V[iy+1]; upok = ~(T['tree'][up] | T['art'][up] | T['fluid'][up] | T['fall'][up])
    nbfl = ndi.binary_dilation(T['fluid'][V[max(iy-1, 0):iy+2]].any(0), iterations=3); rem = ~want & lay & act & NAT[cur] & upok & ~nbfl & ~KP3[iy]
    stid = rock(y, li)
    new[iy][add] = stid[add]; new[iy][rem] = AIR
    pl = rem & T['plant'][up]; new[iy+1][pl] = AIR
import heapq; tick('깎음'); W2 = np.where(TAL, np.maximum(w, .05), w)
def under():          # 새로 생긴 처마: 깎다 만 자리는 원래 돌로 되돌리고, 쌓다 뜬 자리는 아래를 채움
    S, n_ = sol(new), 0; O = S[1:] & ~S[:-1] & ~(SV[1:] & ~SV[:-1]); q_ = np.argwhere(O)
    for y_, iz, ix in q_[np.argsort(-q_[:, 0])]:
        t_ = y_+1
        while t_ < S.shape[0]-2 and S[t_, iz, ix]: t_ += 1
        run = new[y_+1:t_, iz, ix]; ab = new[t_, iz, ix]
        if SV[y_, iz, ix] and W2[iz, ix] > 0 and not S[t_:, iz, ix].any() and NAT[run].all() and not (T['tree'][ab] or T['fluid'][ab] or T['art'][ab]):      # 깎다 남은 윗부분은 위까지 걷음
            new[y_+1:t_, iz, ix] = AIR; S[y_+1:t_, iz, ix] = False; n_ += t_-y_-1
            if T['plant'][ab]: new[t_, iz, ix] = AIR
            continue
        k_ = y_
        while k_ > 0 and not S[k_, iz, ix] and y_-k_ < 150:
            if SV[k_, iz, ix]: new[k_, iz, ix] = V[k_, iz, ix]
            elif new[y_+1, iz, ix] != V[y_+1, iz, ix] and (T['air'][new[k_, iz, ix]] or T['plant'][new[k_, iz, ix]]): new[k_, iz, ix] = MATS[0]
            else: break
            S[k_, iz, ix] = True; n_ += 1; k_ -= 1
    return n_
def sol(A): return ~(T['air'][A] | T['plant'][A] | T['fluid'][A] | T['tree'][A])
def topy(S): return np.where(S.any(0), S.shape[0]-1-np.argmax(S[::-1], 0), 0)
def pitdepth(H):          # 물 채우기(가장자리에서 낮은 순) → 갇힌 깊이
    h_, wd = H.shape; g = H.ravel().tolist(); f = [-1]*len(g); q = []
    for k in set(range(wd)) | set(range((h_-1)*wd, h_*wd)) | set(range(0, h_*wd, wd)) | set(range(wd-1, h_*wd, wd)): f[k] = g[k]; q.append((g[k], k))
    heapq.heapify(q)
    while q:
        l, k = heapq.heappop(q); xk = k % wd
        for n_, ok_ in ((k-1, xk > 0), (k+1, xk < wd-1), (k-wd, k >= wd), (k+wd, k < (h_-1)*wd)):
            if ok_ and f[n_] < 0: f[n_] = v_ = g[n_] if g[n_] > l else l; heapq.heappush(q, (v_, n_))
    return np.array(f).reshape(H.shape)-H
SV = sol(V); pv = pitdepth(topy(SV))
def loose(A):
    S = sol(A); lb, n = ndi.label(S); g = np.unique(np.concatenate([lb[0].ravel(), lb[:, 0].ravel(), lb[:, -1].ravel(), lb[:, :, 0].ravel(), lb[:, :, -1].ravel()])); return S & ~np.isin(lb, g)
def needles(H_): h4 = np.sort(np.stack([np.roll(H_, s_, (0, 1)) for s_ in ((3, 0), (-3, 0), (0, 3), (0, -3), (2, 2), (-2, -2), (2, -2), (-2, 2))]), 0); return H_-h4[6]
def thin():          # 가는 바늘 기둥(3칸 옆 여덟 방향 중 일곱이 6칸 넘게 낮음)은 둘레 높이로 낮춤
    H_ = topy(sol(new)); nd = needles(H_); q_ = np.argwhere((nd > 6) & (needles(topy(SV)) <= 6) & (W2 > 0)); n_ = 0
    for iz, ix in q_:
        a_, b_ = H_[iz, ix]-nd[iz, ix]+1, H_[iz, ix]+1; r_ = new[a_:b_, iz, ix]; ab = new[b_, iz, ix]
        if NAT[r_].all() and not (T['tree'][ab] or T['art'][ab] or T['fluid'][ab]): new[a_:b_, iz, ix] = AIR; n_ += len(r_); new[b_, iz, ix] = AIR if T['plant'][ab] else ab
    return n_
# 돌비탈 결: 흘러내리는 방향으로 물골과 바위 등
def lic(sg, n):
    f_ = ndi.gaussian_filter(rng.standard_normal(Z.shape).astype(np.float32), sg); H0 = ndi.gaussian_filter(topy(sol(new)).astype(np.float32), 5); gz, gx = np.gradient(H0); m_ = np.maximum(np.hypot(gz, gx), 1e-3); gz, gx = gz/m_, gx/m_; acc = f_.copy(); base_ = np.mgrid[:Z.shape[0], :Z.shape[1]].astype(np.float32)
    for sg_ in (1, -1):
        p_ = base_.copy()
        for _ in range(n): vz, vx = ndi.map_coordinates(gz, p_, order=1, mode='nearest'), ndi.map_coordinates(gx, p_, order=1, mode='nearest'); p_ += sg_*1.6*np.stack([vz, vx]); acc += ndi.map_coordinates(f_, p_, order=1, mode='nearest')
    return acc/acc.std()
L_ = lic(1.5, 9)*1.5+lic(4, 14)*2.6+1.2; kd = np.rint(np.clip(L_, 0, 10)*TF).astype(int); S_ = sol(new); Ht = topy(S_); nc = 0
for iz, ix in np.argwhere((kd > 0) & TAL):
    h_ = Ht[iz, ix]; a_ = h_-kd[iz, ix]+1
    if a_ < 2: continue
    r_ = new[a_:h_+1, iz, ix]; ab = new[h_+1, iz, ix]
    if NAT[r_].all() and not (T['tree'][ab] or T['art'][ab] or T['fluid'][ab]) and not KP3[a_:h_+1, iz, ix].any(): new[a_:h_+1, iz, ix] = AIR; nc += kd[iz, ix]; new[h_+1, iz, ix] = AIR if T['plant'][ab] else ab
print('비탈 결로 깎은 칸', int(nc))
lv = loose(V); print('처마 고친 칸', under(), '바늘 낮춘 칸', *[thin() for _ in range(3)])
for it in range(6):          # 갇힌 구덩이 메우기 ↔ 뜬 덩어리 걷기, 더 없을 때까지
    H = topy(sol(new)); e = pitdepth(H)-pv; pc = (e >= 2) & ((H != topy(SV)) | blk); nf = 0
    for iz, ix in np.argwhere(pc):
        a0, b0 = H[iz, ix]+1, int(H[iz, ix]+e[iz, ix])+1; c_ = new[a0:b0, iz, ix]; o_ = V[a0:b0, iz, ix]; m = T['air'][c_] | T['plant'][c_]; c_[m] = np.where(SV[a0:b0, iz, ix], o_, MATS[0])[m]; nf += int(m.sum())
    lo = loose(new) & ~lv; lo &= ~T['art'][new]; new[lo] = AIR; nf += under(); print('구덩이 열', int(pc.sum()), '메운 칸', nf, '뜬 칸 걷음', int(lo.sum()))
    if not nf and not lo.any(): break
# 재질: 새로 놓았거나 새로 드러난 칸에만
def side(S, iy): s = S[iy]; return s & ~(np.roll(s, 1, 0) & np.roll(s, -1, 0) & np.roll(s, 1, 1) & np.roll(s, -1, 1))
S2 = sol(new); DIRT = R.get('dirt'); MCOB = R.get('mossy_cobblestone'); soil = [R.get(n) for n in ('dirt', 'coarse_dirt')]; SNOW = np.array(['snow' == n for n in R.names]); full = S2 & ~T['plant'][new]
for y in range(Y0+1, Y1-1):
    iy = y-Y0; cur = new[iy]; s = S2[iy]; li, _ = layer(y); up_now = s & ~S2[iy+1]; up_old = SV[iy] & ~SV[iy+1]; nw = (cur != V[iy]) & s
    fresh_up = up_now & (nw | ~up_old) & (W2 > 0) & NAT[cur]; sd = side(S2, iy); fresh_sd = sd & (nw | ~side(SV, iy)) & ~up_now & (W2 > 0) & NAT[cur]
    face = fresh_sd & ~np.array([n.endswith('_ore') for n in R.names])[cur]; rk = rock(y, li); cur[face] = rk[face]
    lowf = y < bot+.3*h; snowup = SNOW[new[iy+1]]
    stone_up = fresh_up & np.where(lowf, rub > -.35, (y < top-6) & (rub > .75)); rb = np.where(rub > .9, R.get('cobblestone'), np.where((rub > .45) & (mo > .3), MCOB, np.where(brk2 > .3, R.get('andesite'), MATS[0])))
    cur[stone_up] = rb[stone_up]; flat = ndi.uniform_filter(up_now.astype(np.float32), 3) > .32; stone_up |= fresh_up & ~flat & (y < top-6); cur[stone_up & ~flat] = rk[stone_up & ~flat]; gr = fresh_up & ~stone_up; cur[gr] = np.where((mo > 1.0) & (y < top-6) & ~snowup, MOSS, np.where(snowup, GRS, GR))[gr]
    bur = S2[iy+1] & np.isin(cur, [GR, GRS]) & ((new[iy+1] != V[iy+1]) | (cur != V[iy])); cur[bur] = DIRT      # 덮인 잔디 → 흙
# 받침 잃은 식물 걷기
for iy in range(1, new.shape[0]):
    m = T['plant'][new[iy]] & (new[iy-1] != V[iy-1]) & (T['air'][new[iy-1]]); new[iy][m] = AIR
# 스스로 검사
S2 = sol(new); H = topy(S2); HV = topy(SV); e = pitdepth(H)-pv; lo = loose(new) & ~lv; un = np.zeros_like(S2); un[:-1] = SV[:-1] & ~S2[:-1] & T['tree'][V][1:]
bad_ = (e >= 3) & (H == HV)
if bad_.any(): print('막힌 곳 → 다음 판에서 쌓지 않기', int(bad_.sum()), '쌓은 자리 중', int((blk & bad_).sum())); np.save(BLK, blk | (ndi.distance_transform_edt(~bad_) <= 14)); sys.exit(3 if (~blk[bad_]).any() else 4)
pl_, pn_ = ndi.label(e >= 3)
for k_ in range(1, pn_+1):
    q_ = np.argwhere(pl_ == k_); m_ = pl_ == k_
    if len(q_) > 8 or e[m_].max() > 5: print('  웅덩이', len(q_), '깊이', int(e[m_].max()), 'x', x0+q_[:, 1].min(), x0+q_[:, 1].max(), 'z', z0+q_[:, 0].min(), z0+q_[:, 0].max(), '바닥', int(H[m_].min()+Y0), '물', bool(flc[m_].any()), '바뀐 열', int((H != HV)[m_].sum()))
tsame = np.argwhere(H == HV); ii = H[tsame[:, 0], tsame[:, 1]]; tc = new[ii, tsame[:, 0], tsame[:, 1]] != V[ii, tsame[:, 0], tsame[:, 1]]
nmA = np.array(R.names); gs = np.isin(new, [GR]) & (new != V); snb = gs[:-1] & np.array(['snow' == n for n in nmA])[new[1:]]; bg = np.isin(new[:-1], [GR, GRS]) & S2[1:] & (new[1:] != V[1:])
print('검사: 갇힌 구덩이 3칸↑', int((e >= 3).sum()), '새로 뜬 칸', int(lo.sum()), '나무 밑 파임', int(un.sum()), '높이 그대로인데 재질 바뀐 윗면', int(tc.sum()), '눈 밑 초록 잔디', int(snb.sum()), '덮인 잔디', int(bg.sum()))
tb = np.argwhere((H != HV) & (H+Y0 < bot+.3*h) & (W2 > 0)); print('발치 윗면 재질', collections.Counter(nmA[new[H[a_, b_], a_, b_]] for a_, b_ in tb).most_common(6))
K = R.keys; NM = R.names
# 턱에 풀·덤불
rp = rng.random(new.shape[1:]); clump = nz2(4, 1.0) > -.3
for y in range(YA, Y1-2):
    iy = y-Y0; m = np.isin(new[iy], [GR, MOSS]) & (new[iy] != V[iy]) & (y > bot+.15*h) & (new[iy+1] == AIR) & clump & (rp < .45); new[iy+1][m] = np.where(rp < .3, R.get('short_grass'), np.where(rp < .38, R.get('fern'), R.get('bush')))[m]
K = R.keys; NM = R.names
ch = np.argwhere(new != V); b_, a_ = V[new != V], new[new != V]; ku, inv = np.unique(np.concatenate([b_, a_]), return_inverse=True)
np.savez_compressed(OUT/f'벽손_{name}.npz', c=np.stack([ch[:, 2]+x0, ch[:, 0]+Y0, ch[:, 1]+z0], 1).astype(np.int32), b=inv[:len(b_)].astype(np.int16), a=inv[len(b_):].astype(np.int16), keys=np.array([K[k_] for k_ in ku]))
print('바뀐 칸', len(ch), '인공', int((T['art'][V] & (new != V)).sum()), '물', int((T['fluid'][V] & (new != V)).sum()), '나무', int((T['tree'][V] & (new != V)).sum()), '확정 북벽 열', int((new != V).any(0)[done[CR]].sum()))
tin = ndi.distance_transform_edt(TOPF); chg = H != HV; print('길 바뀐 열', int(((new != V).any(0) & path).sum()), '안쪽 윗면(가장자리 24칸 안) 바뀐 열', int((chg & (tin > 24)).sum()), '윗면 얕게(1~4칸) 낮아진 열', int((TOPF & (HV-H > 0) & (HV-H <= 4)).sum()))
print('남은 바늘 기둥 열', int(((needles(H) > 6) & (needles(HV) <= 6) & (W2 > 0)).sum()), '원래', int(((needles(HV) > 6) & (W2 > 0)).sum()))
ov = lambda S: int((S[1:] & ~S[:-1] & (W2 > 0)).sum()); print('밑이 빈 바위', ov(SV), '→', ov(S2))
# 네 방향 정면 음영
col_ = np.array([C.color_of(n) for n in NM]+[(0, 0, 0)], np.float32); F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s); rows = []
def face(VV, S, k_):
    A_, S_ = (VV, S) if k_ in 'NS' else (VV.transpose(0, 2, 1), S.transpose(0, 2, 1))
    if k_ in 'SE': A_, S_ = A_[:, ::-1], S_[:, ::-1]
    hit = S_.any(1); d = np.where(hit, np.argmax(S_, 1), S_.shape[1]).astype(float); gy, gx = np.gradient(d); sh = np.clip(.78-gx*.1+np.clip(gy, -3, 3)*.1, .3, 1.25)*np.clip(1-(d-ndi.minimum_filter(d, (1, 9)))*.035, .45, 1); yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]
    c_ = col_[A_[yy, np.clip(d, 0, S_.shape[1]-1).astype(int), xx]]*sh[..., None]; c_[~hit] = (150, 190, 235); c_ = c_[::-1]; return Image.fromarray(np.clip(c_[:, ::-1] if k_ in 'NE' else c_, 0, 255).astype(np.uint8)[:YB+30-Y0+200])
ext = np.argwhere(W2 > 0); u0, u1 = ext.min(0)-15, ext.max(0)+16; sl = np.s_[:, max(u0[0], 0):u1[0], max(u0[1], 0):u1[1]]
for k_, t_ in zip('NSWE', ('북', '남', '서', '동')):
    p_, q_ = face(V[sl], SV[sl], k_), face(new[sl], S2[sl], k_); r_ = Image.new('RGB', (p_.width*2+6, p_.height+4), 'white'); r_.paste(p_, (0, 0)); r_.paste(q_, (p_.width+6, 0)); ImageDraw.Draw(r_).text((6, 4), f'{name} {t_}쪽에서  왼쪽 전 / 오른쪽 후', font=F(18), fill='black', stroke_width=3, stroke_fill='white'); rows.append(r_)
im = Image.new('RGB', (max(r_.width for r_ in rows), sum(r_.height for r_ in rows)), 'white'); y_ = 0
for r_ in rows: im.paste(r_, (0, y_)); y_ += r_.height
im.save(WS/f'Preview/32-0/_벽손_{name}.png'); tick('끝')
