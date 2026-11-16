"""06-9 설계 ①: 03-1 설산 A — (4600,1000) 자락에서 A 윗마루(4797,229,1001)까지 큰 턱(6–9칸)으로 막힌 사면을 완만한 언덕 사면으로.
1) 대상: X4588–4818 Z932–1072 안, 잠금(03-1 R31·길·얼음 큰덩어리+12/낱개+1·인공+3·나무+2·물+3) 밖. 가장자리 10칸은 원래 지면으로 풀림.
2) 바탕 면: 지금 지면을 σ7로 흐린 뒤, 잠금 칸(길 등)과 대상 밖을 고정값으로 두고 이완(라플라스) → 큰 턱이 사라진 매끈한 면.
3) 넓은 볼록·오목: 128·48·16칸 노이즈(진폭 4·2.5·1칸), 잠금 칸 가까이(6칸)는 줄임.
4) 길 맞춤: 길(고정) 칸에서 거리 d 인 칸은 길높이 ±d 안(체비셰프) → 길 바로 옆은 ±1, 걸어서 길로 내려설 수 있음.
5) 정수로: 4·2칸 노이즈 디더(등고선 띠가 생기지 않게) → 4이웃 단 ≤1 맞춤(되풀이).
6) 열 다시 쌓기(06-7 방식): 원래 위 4층을 새 높이로 옮기고, 올린 곳 사이는 바위 노이즈, 윗면 눈 블록 + 눈층(추운 바이옴). 따뜻한 바이옴은 눈 블록 → 돌.
월드 쓰기 없음 → Editing/06-9_편집_설산.npz, Editing/06-9_설산_설계.npz, QA/06-9_설산_설계.json
실행: python -I Source/06-9_설계_설산.py"""
import sys, json, math, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b31_io import BIO, payload, parse, chunk_biomes
from b41_vol import raw_of
ED = WS/'Editing'; QA = WS/'QA'; BK = WS/'백업/06-9'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
def ss(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
X0, Z0, X1, Z1, Y0, Y1 = 4540, 900, 4870, 1110, 100, 262
RX0, RZ0, RX1, RZ1 = 4588, 945, 4818, 1033
SEED = 6901
b = Box('설산A', X0, Z0, X1, Z1, Y0, Y1, src=BK)
P = props()
nm = np.array(REG.names, dtype=object)
V = b.V
terr = P['solid'][V] & ~P['plant'][V] & ~P['art'][V]
g = np.where(terr.any(0), b.ny-1-np.argmax(terr[::-1], 0)+Y0, Y0-1).astype(np.int32)
zi, xi = np.mgrid[0:b.nz, 0:b.nx]
top = V[g-Y0, zi, xi]
# 바이옴(지면 위 칸)
COLD = {'snowy_plains', 'snowy_slopes', 'snowy_taiga', 'snowy_beach', 'frozen_peaks', 'jagged_peaks', 'grove', 'ice_spikes', 'frozen_river', 'frozen_ocean', 'deep_frozen_ocean'}
bio = np.empty((b.nz, b.nx), object); cache = {}
for z in range(Z0, Z1):
    for x in range(X0, X1):
        cx, cz = x//16, z//16
        if (cx, cz) not in cache:
            raw = raw_of(BK, f'r.{cx//32}.{cz//32}.mca'); cache[(cx, cz)] = chunk_biomes(parse(payload(raw, 32*(cz % 32)+cx % 32))[1])
        y = int(g[z-Z0, x-X0])+1+64
        bb = cache[(cx, cz)][y//16, ((y % 16)//4)*16+((z % 16)//4)*4+(x % 16)//4]
        bio[z-Z0, x-X0] = BIO.names[bb].replace('minecraft:', '')
cold = np.isin(bio, list(COLD))
# ---------------- 잠금
KF = np.load(ED/'06-6_고정잠금.npz')
def crop6(a): return a[Z0:Z1, X0-2048:X1-2048]
path = (nm[top] == 'dirt_path') | crop6(KF['ROUTES'])
R31 = crop6(KF['R31'])
ice3 = np.isin(nm[V], ['ice', 'packed_ice', 'blue_ice']); ice2 = ice3.any(0)
lab, n = nd.label(ice2, structure=np.ones((3, 3)))
big = np.zeros_like(ice2); small = np.zeros_like(ice2)
for i in range(1, n+1):
    m = lab == i; ys = np.nonzero(ice3[:, m].any(1))[0]
    (big if (m.sum() >= 5 or ys.max()-ys.min() >= 2) else small)[m] = True
def dil(m, r): return nd.distance_transform_edt(~m) <= r if m.any() else m.copy()
art = (P['art'][V] & ~(nm[V] == 'dirt_path')).any(0)
tree = (P['log'][V] | P['leaf'][V]).any(0)
wat = P['water'][V].any(0)
HARD = R31 | dil(big, 12) | dil(small, 1) | dil(art, 3) | dil(tree, 2) | dil(wat, 3)
FIX = HARD | path
rect = (zi+Z0 >= RZ0) & (zi+Z0 < RZ1) & (xi+X0 >= RX0) & (xi+X0 < RX1)
sdist = nd.distance_transform_edt(rect)-nd.distance_transform_edt(~rect)          # 네모 경계까지 부호 거리
_Xa = np.arange(X0, X1, dtype=float); _Za = np.arange(Z0, Z1, dtype=float)
inR = (sdist+9.0*noise2(_Xa, _Za, 26, SEED+11)/0.5+3.0*noise2(_Xa, _Za, 9, SEED+12)/0.5) > 0     # 굽은 경계(곧은 네모 도장 방지)
dEdge = nd.distance_transform_edt(inR)
wR = ss(dEdge/10.0)                                   # 대상 가장자리 10칸 풀림
EDIT = inR & ~FIX
OUT = dict(상자=[X0, Z0, X1, Z1], 대상=[RX0, RZ0, RX1, RZ1], 잠금칸=dict(길=int((path & inR).sum()), R31=int((R31 & inR).sum()), 얼음=int(((dil(big, 12) | dil(small, 1)) & inR).sum()),
                                                          나무=int((dil(tree, 2) & inR).sum()), 인공=int((dil(art, 3) & inR).sum())))
# ---------------- 2) 바탕 면: 넓은 흐림(σ8) — 큰 골짜기·능선은 남고 6–9칸 턱은 사면으로 풀림
SIG = 8.0
T = nd.gaussian_filter(g.astype(float), SIG)
OUT['흐림σ'] = SIG
# ---------------- 3) 노이즈(128·48·16)
Xa = np.arange(X0, X1, dtype=float); Za = np.arange(Z0, Z1, dtype=float)
N = 3.0*noise2(Xa, Za, 128, SEED)/0.5+2.0*noise2(Xa, Za, 48, SEED+1)/0.5+0.9*noise2(Xa, Za, 16, SEED+2)/0.5
dF = nd.distance_transform_edt(~FIX)
nw = ss(dF/6.0)*wR
H = T+N*nw
# 잠금 칸 둘레(6칸)는 원래 지면 쪽으로 이음
H = H*ss(dF/6.0)+g*(1-ss(dF/6.0))
H = np.where(EDIT, g+(H-g)*wR, g)
# ---------------- 4) 길 맞춤: 길에서 체비셰프 1칸 = 길높이 ±1, 2칸 = ±2
U = np.where(path, g, 1e9).astype(float); L_ = np.where(path, g, -1e9).astype(float)
for it in range(2):
    U = np.minimum(U, nd.minimum_filter(U, size=3)+1); L_ = np.maximum(L_, nd.maximum_filter(L_, size=3)-1)
conflict = EDIT & (L_ > U)
OUT['길맞춤_충돌칸'] = int(conflict.sum())
Hc = np.where(conflict, 0.5*(L_+U), np.clip(H, L_, U))
H = np.where(EDIT, Hc, g)
# ---------------- 5) 정수 + 디더 + 단 맞춤
dith = 0.55*noise2(Xa, Za, 7, SEED+5)/0.5+0.35*noise2(Xa, Za, 4, SEED+3)/0.5+0.2*noise2(Xa, Za, 2, SEED+4)/0.5     # 등고선을 굽혀 곧은 단 줄(등고선 띠)을 끊음
Hq = np.where(EDIT, np.floor(H+0.5+dith), g).astype(np.int32)
fp4 = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], bool)
RAISE_MAX = 20
for it in range(600):
    mx = nd.maximum_filter(Hq, footprint=fp4, mode='nearest'); mn = -nd.maximum_filter(-Hq, footprint=fp4, mode='nearest')
    highbad = EDIT & (Hq-mn >= 2)                      # 이웃보다 2↑ 높음 → 먼저 깎음(길 옆 ±1·변화 한도 안)
    lowbad = EDIT & (mx-Hq >= 2)
    if not (lowbad.any() or highbad.any()): break
    if it % 3 != 2:
        Hq = np.where(highbad, np.maximum(np.maximum(mn+1, L_), g-12), Hq)
    else:
        Hq = np.where(lowbad, np.minimum(np.minimum(mx-1, U), g+RAISE_MAX), Hq)
    Hq = np.where(EDIT, np.clip(Hq, np.ceil(L_), np.floor(U)), Hq).astype(np.int32)
OUT['단맞춤_되풀이'] = it
# 곧은 단 줄(축 방향 1–3칸 단이 12칸↑ 이어짐) 끊기: 줄 아래쪽 칸을 불규칙 간격으로 1칸 올림(그 칸 4이웃이 모두 옛 높이 이상일 때만 → 단 ≤1 유지)
def _runs(mask, dz, dx, cap=200):
    H_, W_ = mask.shape; R_ = mask.astype(np.int32)
    for _ in range(cap):
        sh = np.zeros_like(R_)
        zs, ze = (dz, H_) if dz >= 0 else (0, H_+dz)
        if dx >= 0: sh[zs:ze, dx:] = R_[zs-dz:ze-dz, :W_-dx]
        else: sh[zs:ze, :W_+dx] = R_[zs-dz:ze-dz, -dx:]
        nR = np.where(mask, sh+1, 0)
        if (nR == R_).all(): break
        R_ = nR
    return R_
hsh = ((xi+X0)*73856093 ^ (zi+Z0)*19349663) & 0xffff
teeth = 0
for it2 in range(14):
    pad = np.pad(Hq, 1, mode='edge'); raised = np.zeros_like(EDIT)
    def nbh(dz, dx): return pad[1+dz:1+dz+Hq.shape[0], 1+dx:1+dx+Hq.shape[1]]
    mn4 = np.minimum.reduce([nbh(1, 0), nbh(-1, 0), nbh(0, 1), nbh(0, -1)])
    for (dz, dx, rz, rx) in ((1, 0, 0, 1), (-1, 0, 0, 1), (0, 1, 1, 0), (0, -1, 1, 0)):
        d_ = Hq-nbh(dz, dx); e_ = (d_ >= 1) & (d_ <= 3) & (np.abs(Hq-nbh(-dz, -dx)) <= 1)
        Rr = np.maximum(_runs(e_, rz, rx), _runs(e_, -rz, -rx))
        # 줄 위 칸 e_ 의 아래쪽 이웃(dz,dx 방향) 칸을 올릴 후보로
        cand_ = np.zeros_like(e_)
        src_ = (Rr >= 8) & ((hsh+it2*7919) % (3+(hsh % 4)) == 0)
        zz_, xx_ = np.nonzero(src_)
        z2_, x2_ = zz_+dz, xx_+dx
        ok_ = (z2_ >= 0) & (z2_ < Hq.shape[0]) & (x2_ >= 0) & (x2_ < Hq.shape[1])
        # 아래쪽 칸에서 내리막으로 최대 5칸 사슬을 함께 1칸 올림(사슬 끝 칸의 이웃이 모두 옛 높이 이상일 때만) → 단 ≤1 유지하며 줄에 톱니
        for z0_, x0_ in zip(z2_[ok_].tolist(), x2_[ok_].tolist()):
            chain = [(z0_, x0_)]; good = False
            for _k in range(5):
                cz_, cx_ = chain[-1]
                if not EDIT[cz_, cx_] or raised[cz_, cx_] or Hq[cz_, cx_]+1 > g[cz_, cx_]+RAISE_MAX or Hq[cz_, cx_]+1 > U[cz_, cx_]: break
                nbs = [(cz_+a, cx_+b_) for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= cz_+a < Hq.shape[0] and 0 <= cx_+b_ < Hq.shape[1] and (cz_+a, cx_+b_) not in chain]
                low = [q for q in nbs if Hq[q] < Hq[cz_, cx_]]
                if not low: good = True; break
                if len(low) > 1: break
                chain.append(low[0])
            if good:
                for q in chain: Hq[q] += 1; raised[q] = True
                teeth += len(chain)
OUT['단줄끊기_올린칸'] = teeth
# 03-1 정상 Y238 유지
Hq = np.where((Hq > 236) & (Hq > g) & EDIT, np.maximum(g, 236), Hq)
new = np.where(EDIT, Hq, g)
MOD = new != g
log('바뀐 열', int(MOD.sum()), '변화', int((new-g)[MOD].min()) if MOD.any() else 0, int((new-g)[MOD].max()) if MOD.any() else 0)
# ---------------- 6) 열 다시 쌓기
M = np.full(V.shape, S('stone'), np.int32)
n1 = noise3(b.X, b.Y, b.Z, 9, SEED+7, sy=7); n2 = noise3(b.X, b.Y, b.Z, 4, SEED+8)
M[n1 > 0.42] = S('andesite'); M[n1 < -0.48] = S('tuff'); M[(n2 > 0.7) & (np.abs(n1) < 0.3)] = S('cobblestone')
SNOWB = S('snow_block'); SNOWL = S('snow', layers='1'); STONE = S('stone'); DIRT = S('dirt')
P = props()
st = dict(올린열=0, 내린열=0, 메운바위칸=0, 걷은칸=0, 눈층=0, 따뜻한바이옴_눈바꿈=0)
for z, x in zip(*np.nonzero(MOD)):
    g0_, h1_ = int(g[z, x]), int(new[z, x])
    col = V[:, z, x].copy(); ncol = col.copy()
    k0 = g0_-Y0; k1 = h1_-Y0
    layers = [col[k0-j] for j in range(4)]
    cover = col[k0+1] if k0+1 < b.ny else AIR
    coverok = P['plant'][cover] and not P['log'][cover] and not P['leaf'][cover]
    for k in range(min(k0, k1)+1, b.ny):
        if k > max(k0, k1)+2 and not P['plant'][ncol[k]]: break
        ncol[k] = AIR
    if k1 > k0:
        st['올린열'] += 1
        for k in range(k0+1, k1-3): ncol[k] = M[k, z, x]; st['메운바위칸'] += 1
    else:
        st['내린열'] += 1; st['걷은칸'] += k0-k1
    for j in range(4):
        if k1-j > 0: ncol[k1-j] = layers[j]
    if k1 > k0:
        for k in range(k0+1, k1-3): ncol[k] = M[k, z, x]
    if cold[z, x]:
        if REG.names[ncol[k1]] in ('stone', 'andesite', 'gravel', 'cobblestone', 'tuff', 'dirt', 'grass_block', 'coarse_dirt'): ncol[k1] = SNOWB
        ncol[k1+1] = SNOWL; st['눈층'] += 1
    else:
        if REG.names[ncol[k1]] == 'snow_block': ncol[k1] = STONE; st['따뜻한바이옴_눈바꿈'] += 1
        if coverok and REG.names[cover] != 'snow': ncol[k1+1] = cover
    V[:, z, x] = ncol
# ---------------- 검사(설계)
def slopes(hh, m):
    Gs = nd.gaussian_filter(hh.astype(float), 1.0); gy_, gx_ = np.gradient(Gs); s = np.hypot(gx_, gy_)[m]
    return {k: round(float(v), 3) for k, v in zip(('p10', 'p25', 'p50', 'p75', 'p90', 'p99'), np.percentile(s, [10, 25, 50, 75, 90, 99]))}, \
        {f'{a}-{b_}': round(float(((s >= a) & (s < b_)).mean()), 3) for a, b_ in ((0, 0.2), (0.2, 0.45), (0.45, 0.7), (0.7, 1.0), (1.0, 9))}
def stepdist(hh, m):
    out = {}
    for sh, ax in ((1, 0), (1, 1)):
        d_ = np.abs(hh-np.roll(hh, sh, ax)); mm = m & np.roll(m, sh, ax)
        for a, c in zip(*np.unique(np.clip(d_[mm], 0, 9), return_counts=True)): out[int(a)] = out.get(int(a), 0)+int(c)
    return out
core = inR & (dEdge > 3)
OUT['경사_전'], OUT['경사띠_전'] = slopes(g, core & ~FIX)
OUT['경사_후'], OUT['경사띠_후'] = slopes(new, core & ~FIX)
OUT['단분포_전'] = stepdist(g, core & ~FIX); OUT['단분포_후'] = stepdist(new, core & ~FIX)
OUT['큰턱(4↑)칸_전'] = int((core & ~FIX & (np.maximum.reduce([np.abs(g-np.roll(g, s_, a_)) for s_, a_ in ((1, 0), (-1, 0), (1, 1), (-1, 1))]) >= 4)).sum())
OUT['큰턱(4↑)칸_후'] = int((core & ~FIX & (np.maximum.reduce([np.abs(new-np.roll(new, s_, a_)) for s_, a_ in ((1, 0), (-1, 0), (1, 1), (-1, 1))]) >= 4)).sum())
OUT['바뀐열'] = int(MOD.sum()); OUT['높이변화'] = dict(최소=int((new-g)[MOD].min()), 최대=int((new-g)[MOD].max()), 평균절대=round(float(np.abs(new-g)[MOD].mean()), 2))
OUT['고정칸바뀜'] = int((MOD & FIX).sum()); OUT['바뀐열최고Y'] = int(new[MOD].max())
OUT['바뀐열_바이옴'] = {k_: int(v) for k_, v in zip(*np.unique(bio[MOD].astype(str), return_counts=True))}
OUT['쌓기'] = st
OUT['길옆_단'] = int(((nd.binary_dilation(path, structure=np.ones((3, 3))) & ~path & MOD) & (np.abs(new-nd.maximum_filter(np.where(path, g, -999), size=3)) > 1) & (nd.maximum_filter(np.where(path, g, -999), size=3) > -999)).sum())
# 구역별 경사(대상 띠 안): 아래 자락 X<4660 / 갈지자 길 띠 4660–4725 / A 사면 4725–4805
for nm_z, (xa, xb) in (('자락', (4590, 4660)), ('갈지자띠', (4660, 4725)), ('A사면', (4725, 4806))):
    m_ = core & ~FIX & (xi+X0 >= xa) & (xi+X0 < xb)
    OUT[f'경사_{nm_z}'] = dict(전=slopes(g, m_)[1], 후=slopes(new, m_)[1], 큰턱4칸_전=int((m_ & (np.maximum.reduce([np.abs(g-np.roll(g, s_, a_)) for s_, a_ in ((1, 0), (-1, 0), (1, 1), (-1, 1))]) >= 4)).sum()),
                              큰턱4칸_후=int((m_ & (np.maximum.reduce([np.abs(new-np.roll(new, s_, a_)) for s_, a_ in ((1, 0), (-1, 0), (1, 1), (-1, 1))]) >= 4)).sum()))
# 걷기 시뮬레이션(2D 높이: 오름 1칸·내림 3칸, 대각은 두 직각 칸도 되어야, 물 칸 제외) — 여러 시작 → A 윗마루
import heapq
def walk(hh, starts, goal, rg=3.0):
    best = {}
    gx_, gz_ = goal[0]-X0, goal[1]-Z0
    res = []
    for (sx_, sz_) in starts:
        s0 = (sz_-Z0, sx_-X0); dist = {s0: 0.0}; pq = [(0.0, s0)]; found = None
        while pq:
            d, (z, x) = heapq.heappop(pq)
            if d > dist[(z, x)]: continue
            if math.hypot(x-gx_, z-gz_) <= rg: found = (d, (z, x)); break
            for dx, dz, c in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
                z2, x2 = z+dz, x+dx
                if not (0 <= z2 < b.nz and 0 <= x2 < b.nx) or wat[z2, x2]: continue
                dh = hh[z2, x2]-hh[z, x]
                if dh > 1 or dh < -3: continue
                if c > 1.1 and (hh[z, x2]-hh[z, x] > 1 or hh[z2, x]-hh[z, x] > 1): continue
                nd_ = d+c*(1+0.5*max(dh, 0))
                if nd_ < dist.get((z2, x2), 1e18): dist[(z2, x2)] = nd_; heapq.heappush(pq, (nd_, (z2, x2)))
        res.append(dict(시작=[sx_, int(hh[sz_-Z0, sx_-X0]), sz_], 도착=found is not None, 비용=round(found[0], 1) if found else None))
    return res
STARTS = [(4600, 1000), (4600, 960), (4615, 1025), (4650, 990), (4723, 985), (4735, 1025), (4750, 955)]
OUT['걷기_전'] = walk(g, STARTS, (4797, 1001)); OUT['걷기_후'] = walk(new, STARTS, (4797, 1001))
# 길을 밟지 않고(길 칸 제외) 오르기
def walk_nopath(hh):
    hh2 = hh.astype(np.int64).copy(); hh2[path] = 10**6        # 길 칸은 못 지남
    return walk(hh2, [(4600, 1000), (4650, 990), (4735, 1025), (4750, 955)], (4797, 1001))
OUT['걷기_길안밟고_전'] = walk_nopath(g); OUT['걷기_길안밟고_후'] = walk_nopath(new)
# 모든 방향: 대상 띠 안 칸 중 4이웃 단이 모두 ≤1 인 칸 비율
def alldir(hh):
    m_ = core & ~FIX
    dmax = np.maximum.reduce([np.abs(hh-np.roll(hh, s_, a_)) for s_, a_ in ((1, 0), (-1, 0), (1, 1), (-1, 1))])
    return round(float((dmax[m_] <= 1).mean()), 3)
OUT['4이웃단1이하비율'] = dict(전=alldir(g), 후=alldir(new))
np.savez_compressed(ED/'06-9_설산_설계.npz', 창=np.array([X0, Z0, X1, Z1, Y0, Y1]), g=g, new=new, MOD=MOD, FIX=FIX, path=path, inR=inR, bio=bio.astype(str))
e, old = b.edits()
np.savez_compressed(ED/'06-9_편집_설산.npz', e=e, old=old, tag=np.full(len(e), 16, np.uint8), keys=np.array(REG.keys, dtype=object), box=np.array([X0, Z0, X1, Z1, Y0, Y1]))
OUT['편집칸'] = int(len(e)); OUT['리전'] = sorted({f'r.{x//512}.{z//512}' for x, z in zip(e[:, 0].tolist(), e[:, 2].tolist())})
(QA/'06-9_설산_설계.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log({k: v for k, v in OUT.items()})
