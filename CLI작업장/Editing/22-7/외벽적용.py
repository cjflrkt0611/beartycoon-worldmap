"""22-7 고원 외벽(4판, 우링위안 꼴) — 고칠 칸 목록 + 전후 그림(세계에는 15-1_고침으로 씀).
벽은 깎기만 하고 밖으로 내밀지 않는다: 깎는 깊이가 위로 갈수록 커지기만 하므로 처마처럼 튀어나온 곳이 생기지 않음.
바위 기둥(보로노이 칸)마다 물러서는 높이·깊이를 따로 뽑고, 칸 사이는 세로 틈, 바깥 기둥 일부는 고원보다 낮게 끊음. 밑에는 틈 아래로 크게 쌓인 돌비탈.
보호: 건물 8칸·물 5칸·나무 4칸 안. 갇힌 구덩이·뜬 덩어리·덮인 잔디·눈 밑 잔디를 스스로 고치고 검사함.
python -X utf8 반복.py <구간> <쓰기 전 백업 리전>  → QA/22-7/<구간>.json, Editing/22-7/<구간>_전후.png"""
import sys, json, math, importlib.util, collections, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
spec = importlib.util.spec_from_file_location('C', WS/'Source/12-13_공통.py'); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
import b94_lib as L, b31_io as io
CFG = {'바람가운데_북': dict(box=(4640, 5400, 1300, 1860), c=(5000, 1800), ang=-90, half=38, fade=22, Y=(-10, 205), seed=7,
                          cams=[((5000, 1360), (5000, 1640), 45), ((4900, 1440), (5060, 1600), 40), ((5250, 1420), (5100, 1620), 40)])}
name = sys.argv[1]; G = CFG[name]; x0, x1, z0, z1 = G['box']; Y0, Y1 = G['Y']; cx, cz = G['c']
SRC = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(L.AR)      # 다시 만들 때는 쓰기 전 백업 리전
V = C.load_box(SRC, x0, x1, z0, z1, Y0, Y1); R = io.REG; T = C.tables(); K = R.keys; NM = R.names
NAT = np.array([n in ('stone', 'andesite', 'diorite', 'granite', 'tuff', 'dirt', 'coarse_dirt', 'grass_block', 'cobblestone', 'mossy_cobblestone', 'calcite', 'deepslate', 'moss_block', 'podzol', 'rooted_dirt', 'cobbled_deepslate', 'smooth_basalt', 'dripstone_block', 'mud', 'clay') or n.endswith('_ore') for n in NM]+[False])
solid = ~(T['air'][V] | T['plant'][V] | T['fluid'][V] | T['tree'][V])
artc = T['art'][V].any(0); flc = T['fluid'][V].any(0); trc = T['tree'][V]
sc = solid.copy(); hg = np.where(sc.any(0), sc.shape[0]-1-np.argmax(sc[::-1], 0), 0) + Y0
# 고원: 가운데 점과 이어진 높은 땅
hi = hg > np.percentile(hg[max(cz-z0-40, 0):cz-z0+40, cx-x0-40:cx-x0+40], 50) - 60
# 고원끼리 다리로 이어져 한 덩어리로 잡히던 것(1판 잘못)을 막음: 가는 다리를 떼고 고원을 갈라 가운데 것만
hi = ndi.binary_opening(hi, iterations=12)
lab, nl = ndi.label(hi); me = lab[cz-z0, cx-x0]; Pm = lab == me; assert me
oth = hi & ~Pm; do = ndi.distance_transform_edt(~oth) if oth.any() else np.full(hi.shape, 999.); mine = np.clip((do-ndi.distance_transform_edt(~Pm)-6)/14, 0, 1)
top = float(np.percentile(hg[Pm], 50)); out_ = ndi.binary_dilation(Pm, iterations=60) & ~ndi.binary_dilation(Pm, iterations=8)
bot = float(np.percentile(hg[out_], 30)); h = top-bot; print('마루', top, '밑', bot)
d2 = np.where(Pm, ndi.distance_transform_edt(Pm), -ndi.distance_transform_edt(~Pm)).astype(np.float32)
Z, X = np.mgrid[z0:z1, x0:x1]
a = np.degrees(np.arctan2(Z-cz, X-cx)); da = np.abs((a-G['ang']+180) % 360-180)
w = np.clip((G['half']+G['fade']-da)/G['fade'], 0, 1)*np.clip((d2+26)/8, 0, 1)*np.clip((26-d2)/8, 0, 1)
prot = ndi.binary_dilation(artc, iterations=8) | ndi.binary_dilation(trc.any(0), iterations=4) | ndi.binary_dilation(flc & (hg > bot+4), iterations=5)
w = w*mine; w = ndi.gaussian_filter(np.where(prot, 0, w), 3); w[mine == 0] = 0; w[prot] = 0; w = np.where(w < .03, 0, w)
# 바뀌는 구역 + 60칸만 계산
FV, fx, fz, fhg = V, x0, z0, hg; q_ = np.nonzero(w); a0_, a1_ = max(q_[0].min()-60, 0), q_[0].max()+61; b0_, b1_ = max(q_[1].min()-60, 0), q_[1].max()+61; CR = np.s_[a0_:a1_, b0_:b1_]
V = V[:, a0_:a1_, b0_:b1_].copy(); solid = solid[:, a0_:a1_, b0_:b1_]; w, d2, Z, X, flc = w[CR], d2[CR], Z[CR], X[CR], flc[CR]; x0, z0 = x0+int(b0_), z0+int(a0_); x1, z1 = x0+V.shape[2], z0+V.shape[1]
BLK = WS/f'Editing/22-7/{name}_막힘.npy'; blk = np.load(BLK) if BLK.exists() else np.zeros(Z.shape, bool)      # 골짜기·틈을 막는 자리: 돌비탈을 쌓지 않음
rng = np.random.default_rng(G['seed'])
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
gx_, gz_ = np.meshgrid(np.arange(x0, x1, 15), np.arange(z0, z1, 15)); sd_ = np.stack([gz_.ravel(), gx_.ravel()], 1)+rng.uniform(-7, 7, (gx_.size, 2)); keep = rng.random(len(sd_)) < np.clip(.62+ndi.gaussian_filter(rng.standard_normal(gx_.shape), 2.5).ravel()*2.6, .22, 1); sd_ = sd_[keep]
wz, wx = nz2(5, 1.0)*2.2, nz2(5, 1.0)*2.2; dq, iq = cKDTree(sd_).query(np.stack([(Z+wz).ravel(), (X+wx).ravel()], 1), k=2)
cell = iq[:, 0].reshape(Z.shape); gap = (dq[:, 1]-dq[:, 0]).reshape(Z.shape)      # gap 작을수록 두 기둥 사이 틈
n_ = len(sd_); sdd = d2[np.clip(sd_[:, 0]-z0, 0, Z.shape[0]-1).astype(int), np.clip(sd_[:, 1]-x0, 0, Z.shape[1]-1).astype(int)]
base = rng.uniform(0, 4, n_); nst = 3; sth = np.sort(rng.uniform(.25, .98, (n_, nst)), 1); std = rng.uniform(1.5, 4.5, (n_, nst)); low = (sdd < 14) & (rng.random(n_) < .5); lowt = rng.uniform(.5, .94, n_)
cw = rng.uniform(1.5, 6, n_)[cell]; cd = np.clip(nz2(16, 1.0)*6+13, 4, 22)
tal = np.clip(18+nz2(12, 1.0)*8+np.clip(4-gap, 0, 4)*2, 5, 34); fine = nz2(2.5, 1.0)*.8
tilt = rng.uniform(-.004, .004, (n_, 2)); lz, lx = Z-sd_[cell, 0], X-sd_[cell, 1]
# 턱 높이: 기둥마다 조금 기울고, 잔 울퉁불퉁함, 기둥 가장자리로 갈수록 낮아짐(머리가 둥글게)
bend = np.clip(lz*tilt[cell, 0]+lx*tilt[cell, 1], -.07, .07)+nz2(2.2, 1.0)*.016+nz2(6, 1.0)*.022-.05*np.clip(1-gap/9, 0, 1)**2
def cut(t):          # 깎는 깊이: t(0 밑 ~ 1 마루)가 커질수록 줄지 않음
    c_ = base[cell]*.6+np.clip(fine, 0, 1.5)
    for k_ in range(nst): c_ = c_+std[cell, k_]*np.clip((t-sth[cell, k_]-bend)/.022, 0, 1)
    c_ = c_+cd*np.clip(1-gap/(cw*(.6+.9*t)), 0, 1)
    return c_+np.where(low[cell] & (t > lowt[cell]+bend*1.6), 26, 0)
STONE = [R.get(n) for n in ('stone', 'andesite', 'stone', 'tuff', 'stone', 'andesite', 'stone', 'cobblestone', 'stone', 'andesite', 'tuff', 'stone')]
MATS = np.array([R.get(n) for n in ('stone', 'andesite', 'tuff', 'cobblestone', 'andesite')])
GRS = R.get('grass_block', snowy=True)
GR, MOSS, AIR = R.get('grass_block', snowy=False), R.get('moss_block'), R.get('air')
T = C.tables(); NAT = np.concatenate([NAT[:-1], np.zeros(len(NM)+1-len(NAT), bool)]) if len(NAT) < len(NM)+1 else NAT
new = V.copy(); act = w > 0; zz, xx = np.nonzero(act); print('손대는 열', len(zz))
for y in range(int(bot)-2, min(int(top)+8, Y1-1)):
    iy = y-Y0; t = np.clip((y-bot)/h, 0, 1.05)
    lay = solid[iy]; dl = np.where(lay, ndi.distance_transform_edt(lay), -ndi.distance_transform_edt(~lay))
    li, _ = layer(y); out_t = np.where(blk, 0, np.clip((tal-(y-bot))*1.25, 0, 30))      # 돌비탈(1.25칸 나가고 1칸 오름)
    off = np.where(out_t > 0, out_t, -cut(t)); want = (dl + w*off) > 0; want = np.where(out_t > 0, want, ndi.binary_opening(want, np.ones((4, 4))) | (want & (w < .1)))      # 3칸보다 얇은 조각 걷기
    cur = V[iy]; si = STONE[0]
    add = want & ~lay & act & (T['air'][cur] | T['plant'][cur]) & ~T['tree'][cur] & ~T['art'][cur] & ~T['fluid'][cur]
    up = V[iy+1]; upok = ~(T['tree'][up] | T['art'][up] | T['fluid'][up] | T['fall'][up])
    nbfl = ndi.binary_dilation(T['fluid'][cur]); rem = ~want & lay & act & NAT[cur] & upok & ~nbfl
    stid = rock(y, li)
    new[iy][add] = stid[add]; new[iy][rem] = AIR
    pl = rem & T['plant'][up]; new[iy+1][pl] = AIR
import heapq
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
lv = loose(V)
for it in range(6):          # 갇힌 구덩이 메우기 ↔ 뜬 덩어리 걷기, 더 없을 때까지
    H = topy(sol(new)); e = pitdepth(H)-pv; pc = (e >= 2) & ((H != topy(SV)) | blk); nf = 0
    for iz, ix in np.argwhere(pc):
        a0, b0 = H[iz, ix]+1, int(H[iz, ix]+e[iz, ix])+1; c_ = new[a0:b0, iz, ix]; o_ = V[a0:b0, iz, ix]; m = T['air'][c_] | T['plant'][c_]; c_[m] = np.where(SV[a0:b0, iz, ix], o_, MATS[0])[m]; nf += int(m.sum())
    lo = loose(new) & ~lv; lo &= ~T['art'][new]; new[lo] = AIR; print('구덩이 열', int(pc.sum()), '메운 칸', nf, '뜬 칸 걷음', int(lo.sum()))
    if not nf and not lo.any(): break
# 재질: 새로 놓았거나 새로 드러난 칸에만
def side(S, iy): s = S[iy]; return s & ~(np.roll(s, 1, 0) & np.roll(s, -1, 0) & np.roll(s, 1, 1) & np.roll(s, -1, 1))
S2 = sol(new); DIRT = R.get('dirt'); MCOB = R.get('mossy_cobblestone'); soil = [R.get(n) for n in ('dirt', 'coarse_dirt')]; SNOW = np.array(['snow' == n for n in R.names]); full = S2 & ~T['plant'][new]
for y in range(Y0+1, Y1-1):
    iy = y-Y0; cur = new[iy]; s = S2[iy]; li, _ = layer(y); up_now = s & ~S2[iy+1]; up_old = SV[iy] & ~SV[iy+1]; nw = (cur != V[iy]) & s
    fresh_up = up_now & (nw | ~up_old) & (w > 0) & NAT[cur]; sd = side(S2, iy); fresh_sd = sd & (nw | ~side(SV, iy)) & ~up_now & (w > 0) & NAT[cur]
    face = fresh_sd & ~np.array([n.endswith('_ore') for n in R.names])[cur]; rk = rock(y, li); cur[face] = rk[face]
    lowf = y < bot+.3*h; snowup = SNOW[new[iy+1]]
    stone_up = fresh_up & ((rub > -.35) if lowf else (y < top-6) & (rub > .75)); rb = np.where(rub > .9, R.get('cobblestone'), np.where((rub > .45) & (mo > .3), MCOB, np.where(brk2 > .3, R.get('andesite'), MATS[0])))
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
tb = np.argwhere((H != HV) & (H+Y0 < bot+.3*h)); print('발치 윗면 재질', collections.Counter(nmA[new[H[a_, b_], a_, b_]] for a_, b_ in tb).most_common(6))
K = R.keys; NM = R.names
# 턱에 풀·덤불
rp = rng.random(new.shape[1:]); clump = nz2(4, 1.0) > -.3
for y in range(int(bot+.15*h), Y1-2):
    iy = y-Y0; m = np.isin(new[iy], [GR, MOSS]) & (new[iy] != V[iy]) & (new[iy+1] == AIR) & clump & (rp < .45); new[iy+1][m] = np.where(rp < .3, R.get('short_grass'), np.where(rp < .38, R.get('fern'), R.get('bush')))[m]
K = R.keys; NM = R.names
ch = np.argwhere(new != V); out = [dict(x=int(x0+c[2]), y=int(Y0+c[0]), z=int(z0+c[1]), 전=K[V[tuple(c)]], 후=K[new[tuple(c)]]) for c in ch]
(WS/'QA/22-7').mkdir(parents=True, exist_ok=True); json.dump(out, open(WS/f'QA/22-7/{name}.json', 'w', encoding='utf8'), ensure_ascii=False)
cnt = collections.Counter((NM[V[tuple(c)]], NM[new[tuple(c)]]) for c in ch); print('바뀐 칸', len(out), cnt.most_common(8))
print('인공 칸 바뀜', int((T['art'][V] & (new != V)).sum()), '물 칸 바뀜', int((T['fluid'][V] & (new != V)).sum()), '나무 칸 바뀜', int((T['tree'][V] & (new != V)).sum()))
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s); rows = []
FN = FV.copy(); FN[:, z0-fz:z1-fz, x0-fx:x1-fx] = new
for (ex, ez), (tx, tz), up in G['cams']:
    gy = int(fhg[ez-fz, ex-fx]); eye = (ex+.5, gy+1.7+up, ez+.5); look = (tx, (top+bot)/2, tz); ims = []
    for lab_, VV in (('원래', FV), ('다듬은 뒤', FN)):
        im = C.eye_img(VV, (fx, Y0, fz), eye, look, size=(640, 380), fov=80, maxd=320)
        ImageDraw.Draw(im).text((8, 6), f'{lab_}  눈 /tp @s {ex} {gy+up} {ez}', font=F(18), fill='black', stroke_width=3, stroke_fill='white'); ims.append(im)
    r = Image.new('RGB', (1288, 384), 'white'); r.paste(ims[0], (0, 0)); r.paste(ims[1], (648, 0)); rows.append(r)
im = Image.new('RGB', (1288, 384*len(rows)), 'white')
for i, r in enumerate(rows): im.paste(r, (0, 384*i))
im.save(WS/f'Editing/22-7/{name}_전후.png')
mm = Image.fromarray((np.clip(w, 0, 1)*255).astype(np.uint8)); mm.save(WS/f'Editing/22-7/{name}_세기.png')
