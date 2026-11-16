"""06-9 설계 ②: 쌍둥이산 보스 공간 벽면 자연스럽게 + 두 산 사이 틈을 V/U자로.
지금(06-8 결과, 백업/06-9)에서 출발.
 1) 틈 V/U: 협곡 흙길 띠(06-8 gap)에서 떨어진 거리 dG 에 따라 높이 상한
      cap = 70 + (정상높이−70)·(dG/Dp)^p · fz + 들쭉 노이즈 (서·동 쪽마다 p·fz 다름 → 비대칭)
    위 칸을 걷는다(정상 14칸 안·물 옆·인공·흙길 띠 그대로). 남·북 협곡 모두.
 2) 안쪽 벽면: 위로 갈수록 바닥 쪽으로 더 나오는(아래로 줄지 않는) 불규칙 돌출 D(x,z,y) = 위로 누적 최대(3D 노이즈 4·9·16칸).
    → 돌출·홈(옆 칸과의 차이)·구간마다 다른 처마 깊이·시작 높이. 위로 갈수록 나오므로 새 디딤 턱이 생기지 않는다.
 3) 재질: 안쪽 벽 겉 2칸을 비스듬한 지층 띠(돌·안산암·응회암, 띠 두께 3–8 노이즈) + 이끼 돌 무리. 덩굴은 처마 밑에 조금.
 4) 벽 밑 마른 땅(해자 밖 가장자리)에 무너진 바위 더미(높이 1–3).
 5) 딜각 검사(b68) → 높은 칸이 많으면 06-8 방식 요구 높이 채움(상한 = V 상한·정상 상한) 되풀이.
 6) 새 맨 위 칠하기, 묻히거나 뜬 나무 걷기, 떠 있는 덩어리 걷기.
월드 쓰기 없음 → Editing/06-9_편집_쌍둥이.npz, QA/06-9_쌍둥이산_설계.json
실행: python -I Source/06-9_설계_쌍둥이.py"""
import sys, json, time, os
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b68 import C, FLOOR, FEET, X0, Z0, X1, Z1, Y0, Y1, HIGH, occ_from_V, stand_from_V, floor_points, outside_points, visibility
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
ED = WS/'Editing'; QA = WS/'QA'
PEAKS = [(1748, 3792, 248), (1841, 3789, 235)]
PRM = dict(pw=float(os.environ.get('B69_PW', '0.6')), pe=float(os.environ.get('B69_PE', '0.7')), fw=float(os.environ.get('B69_FW', '1.0')), fe=float(os.environ.get('B69_FE', '0.92')),
           jag=float(os.environ.get('B69_JAG', '7')), dmax=float(os.environ.get('B69_DMAX', '8')), block_iter=int(os.environ.get('B69_BLK', '0')), vstep=int(os.environ.get('B69_VSTEP', '4')))
b = Box('쌍둥이', X0, Z0, X1, Z1, Y0, Y1, src=WS/'백업/06-9')
P = props()
OUT = dict(바닥중심=C, 바닥높이=FLOOR, 매개=PRM)
X2, Z2 = np.meshgrid(b.X+0.5, b.Z+0.5)
r = np.hypot(X2-C[0], Z2-C[1])
Yc = b.Y[:, None, None]
nm = np.array(REG.names)
G8 = np.load(ED/'06-8_편집_쌍둥이.npz', allow_pickle=True)
gap = G8['gap']; allowed8 = G8['allowed']
water3 = P['water'][b.V]; water2 = water3.any(0)
art3 = P['art'][b.V] | np.isin(nm[b.V], ['dirt_path', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'chiseled_stone_bricks', 'smooth_stone'])
art2 = art3.any(0)
artD = nd.binary_dilation(art2, iterations=2)
dpk = np.min([np.hypot(X2-px, Z2-pz) for px, pz, _ in PEAKS], axis=0)
near_water3 = nd.binary_dilation(water3, structure=nd.generate_binary_structure(3, 1), iterations=1)
def topH(V):
    P = props()
    t = P['solid'][V] & ~P['plant'][V]
    return np.where(t.any(0), b.ny-1-np.argmax(t[::-1], 0), -1)+b.y0
H0 = topH(b.V0)
ROCKN = dict(stone=S('stone'), andesite=S('andesite'), tuff=S('tuff'), cobble=S('cobblestone'), mcob=S('mossy_cobblestone'), gravel=S('gravel'), moss=S('moss_block'),
             grass=S('grass_block', snowy='false'), dirt=S('dirt'), sg=S('short_grass'))
NAT = np.array([n in ('stone', 'andesite', 'tuff', 'diorite', 'cobblestone', 'gravel', 'granite', 'mossy_cobblestone', 'deepslate', 'calcite', 'dirt', 'coarse_dirt', 'grass_block', 'moss_block')
                for n in REG.names] + [False]*4096)
# ================================================================ 1) 틈 V/U
gz_idx = np.arange(b.nz)
cxz = np.full(b.nz, np.nan)
for zi in range(b.nz):
    xs = np.nonzero(gap[zi])[0]
    if len(xs): cxz[zi] = xs.mean()
ok = ~np.isnan(cxz)
cxz = np.interp(gz_idx, gz_idx[ok], cxz[ok])
cxz = nd.gaussian_filter1d(cxz, 6)
east = np.arange(b.nx)[None, :] > cxz[:, None]
dG = nd.distance_transform_edt(~gap)
pk_d = {}
for (px, pz, ph), nm_ in zip(PEAKS, ('서', '동')):
    pk_d[nm_] = float(dG[pz-Z0, px-X0])
OUT['정상_틈거리'] = pk_d
nz1 = noise2(b.X, b.Z, 40, 6901); nz2 = noise2(b.X, b.Z, 40, 6902)
jagN = noise2(b.X, b.Z, 11, 6903)*PRM['jag']+noise2(b.X, b.Z, 5, 6904)*PRM['jag']*0.45+noise2(b.X, b.Z, 2.5, 6905)*1.5
Dp = np.where(east, pk_d['동'], pk_d['서']); ph_ = np.where(east, PEAKS[1][2], PEAKS[0][2]).astype(float)
pp = np.where(east, PRM['pe'], PRM['pw']); fz = np.where(east, PRM['fe']*(1+0.14*nz2), PRM['fw']*(1+0.14*nz1))
# 엇갈린 산줄기(spur): 협곡을 따라(z) 서·동이 번갈아 비탈이 협곡 쪽으로 튀어나온다 → 바닥에서 보면 앞 산줄기가 뒤 골을 가림
SPA = float(os.environ.get('B69_SPUR', '1.0'))
spur = np.zeros((b.nz, b.nx))
if SPA > 0:
    rs = np.random.default_rng(69077)
    for side, off in ((0, 0.0), (1, 0.5)):
        zc = Z0-20+off*34
        while zc < Z1+20:
            w = rs.uniform(5, 9); a = SPA*rs.uniform(0.6, 1.2)
            bump = a*np.exp(-0.5*((b.Z[:, None]+0.5-zc+0.35*(dG))/w)**2)      # 산줄기는 협곡 쪽으로 갈수록 비스듬히(아래쪽으로 내려감)
            m_side = east if side else ~east
            spur = np.where(m_side, np.maximum(spur, bump), spur)
            zc += rs.uniform(26, 42)
spur *= np.clip((r-55)/8, 0, 1)
MOUTH = float(os.environ.get('B69_MOUTH', '4')); MR = float(os.environ.get('B69_MR', '95'))
mouthf = 1+MOUTH*np.clip((MR-r)/(MR-52), 0, 1)**1.3*(1+0.25*noise2(b.X, b.Z, 9, 6931))*(Z2 < C[1]-20)      # 북쪽(두 정상 사이) 협곡 입구만 덜 벌림(뒤 V 비탈을 가림)
tt = np.clip(dG*(1+spur)*mouthf/Dp, 0, 1.6)
VCAP = 70+(ph_-70)*tt**pp*fz+jagN
A65 = np.load(ED/'06-5_전판독_서.npz'); _x0, _z0 = int(A65['창'][0]), int(A65['창'][1])
Hpre = A65['g'].astype(np.int32)[Z0-_z0:Z1-_z0, X0-_x0:X1-_x0]          # 06-5 전 지면(자연 V자 틈)
CAPMODE = os.environ.get('B69_CAPMODE', 'formula')
OUT['상한방식'] = CAPMODE
if CAPMODE == 'pre': VCAP = Hpre+1+0.35*jagN
elif CAPMODE == 'max': VCAP = np.maximum(VCAP, Hpre+1+0.35*jagN)
road2 = np.isin(b.V, [REG.get('dirt_path')])[:FLOOR+3-Y0].any(0)
droad = nd.distance_transform_edt(~road2)
GAPCAP = 69+float(os.environ.get('B69_GS', '6'))*droad+0.3*jagN                         # 흙길 띠 안쪽(길 노면 제외): 길에서 멀어질수록 조금씩 높게(옛 협곡 바닥 둔덕)
VCAP = np.where(dG <= 1.5, np.where(droad <= 1.5, 9999, np.minimum(GAPCAP, VCAP+40)), VCAP)
cutzone = (r >= 52) & (dpk > 8) & ~road2
blend = np.clip((dpk-8)/8, 0, 1)                       # 정상 8–16칸: 서서히(정상 8칸 안은 그대로)
VCAPb = np.where(cutzone, VCAP+(1-blend)*120, 9999.0)
# 걷기: 맨 위에서 VCAP 위 칸(고체·풀·나무). 물 칸·물 옆·인공 칸은 그대로
art3d = nd.binary_dilation(art3, structure=np.ones((3, 3, 3), bool), iterations=2)
cutm = (Yc > VCAPb[None]) & ~P['air'][b.V] & ~water3 & ~near_water3 & ~art3d
if os.environ.get('B69_NOCUT'): cutm[:] = False
OUT['틈_걷은칸'] = int(cutm.sum()); OUT['틈_걷은열'] = int(cutm.any(0).sum())
# 걷는 칸에 나무가 걸리면 통째로
def remove_trees(zone2, tag):
    LG = P['log'][b.V] & zone2[None]
    if not LG.any(): return 0
    lab3, _ = nd.label(P['log'][b.V], structure=np.ones((3, 3, 3), bool))
    ids = np.unique(lab3[LG]); ids = ids[ids > 0]
    comp = np.isin(lab3, ids)
    dd = nd.distance_transform_edt(~comp)
    lf = P['leaf'][b.V] & (dd <= 6)
    b.V[comp | lf] = AIR
    OUT.setdefault('걷은나무', []).append(dict(단계=tag, 나무=int(len(ids)), 통나무=int(comp.sum()), 잎=int(lf.sum())))
    return len(ids)
remove_trees(nd.binary_dilation(cutm.any(0), iterations=2), '틈')
b.V[cutm & ~P['air'][b.V]] = AIR
b.tag[cutm] = 3
log('틈 V/U 걷음', OUT['틈_걷은칸'], '열', OUT['틈_걷은열'])
# ================================================================ 2) 안쪽 벽면 돌출(위로 누적)
YS = FLOOR+14
ring = (r >= 49.5) & (r <= 80) & (dpk > 6) & ~nd.binary_dilation(gap, iterations=4) & ~artD
# 비스듬한 지층(깨진 높이 y_k)마다 조각(4–16칸)으로 0–3칸씩 바닥 쪽으로 나옴. 위 지층일수록 더해지므로(아래로 줄지 않음) 새 디딤 턱이 생기지 않는다.
rs_ = np.random.default_rng(6914)
brk = []; yb = FLOOR+14+rs_.uniform(0, 8)
while yb < Y1-4:
    brk.append(yb); yb += rs_.uniform(6, 17)
D3 = np.zeros(b.V.shape, np.float32); BAND = np.zeros(b.V.shape, np.int16)
for k, yb in enumerate(brk):
    ph_k = rs_.uniform(0, 2*np.pi); tilt = rs_.uniform(0.12, 0.32)
    yk = yb+tilt*((X2-C[0])*np.cos(ph_k)+(Z2-C[1])*np.sin(ph_k))+4.0*noise2(b.X, b.Z, 22, 6940+k)/0.5
    nzk = noise2(b.X, b.Z, rs_.uniform(7, 13), 6960+k)/0.5
    ak = np.clip(np.round(0.7+2.0*nzk), 0, 3)
    above_k = Yc > yk[None]
    D3 += (ak[None]*above_k).astype(np.float32); BAND += above_k
OUT['지층수'] = len(brk)
D3 = np.minimum(D3, PRM['dmax'])
taper = np.clip((dpk-6)/8, 0, 1)*np.clip((nd.distance_transform_edt(~nd.binary_dilation(gap, iterations=4))-1)/6, 0, 1)
D3 *= taper[None]
D3[:YS-Y0] = 0
sol = P['solid'][b.V] & ~P['plant'][b.V]
grow = np.zeros(b.V.shape, bool)
for iy in range(YS-Y0, b.ny):
    s2 = sol[iy]
    if not s2.any(): break
    dist, (iz_, ix_) = nd.distance_transform_edt(~s2, return_indices=True)
    rn_ = r[iz_, ix_]
    g = (dist <= D3[iy]) & (dist > 0) & ring & (rn_ > r+0.3) & (rn_ <= 90) & P['air'][b.V[iy]]
    grow[iy] = g
if os.environ.get('B69_NOGROW'): grow[:] = False
# 위로만 이어지게: 아래 칸이 자란 칸이거나 고체 벽에 옆으로 붙은 칸만(떠 있는 판 방지는 아래 떠 있는 덩어리 검사로)
iy, iz, ix = np.nonzero(grow)
b.V[iy, iz, ix] = ROCKN['stone']; b.tag[grow] = 4
OUT['돌출칸'] = int(grow.sum()); OUT['돌출열'] = int(grow.any(0).sum())
log('돌출', OUT['돌출칸'])
# ================================================================ 3) 재질: 비스듬한 지층 + 이끼
sol = P['solid'][b.V] & ~P['plant'][b.V]
air3 = P['air'][b.V] | P['plant'][b.V]
shell = np.zeros(b.V.shape, bool)
a1 = air3.copy()
for k in range(2):
    nb_ = np.zeros_like(a1)
    nb_[:, 1:, :] |= a1[:, :-1, :]; nb_[:, :-1, :] |= a1[:, 1:, :]; nb_[:, :, 1:] |= a1[:, :, :-1]; nb_[:, :, :-1] |= a1[:, :, 1:]
    nb_[1:] |= a1[:-1]; nb_[:-1] |= a1[1:]
    shell |= nb_ & sol
    a1 = a1 | nb_
ringM = (r >= 49.5) & (r <= 85) & ~artD & (dpk > 6) & ~nd.binary_dilation(gap, iterations=1)
shell &= ringM[None] & (Yc >= FLOOR+6) & NAT[b.V] & ~np.isin(b.V, [ROCKN['grass'], ROCKN['dirt']])
# 재질 띠 = 위 지층(BAND) + 띠 안 두께 노이즈
hsh = (BAND.astype(np.int64)*2654435761+east[None].astype(np.int64)*97) % 1000
PAL = np.array([ROCKN['stone'], ROCKN['andesite'], ROCKN['tuff'], ROCKN['stone'], ROCKN['andesite'], ROCKN['cobble'], ROCKN['tuff'], ROCKN['stone']])
mat = PAL[(hsh % len(PAL))]
fine = noise3(b.X, b.Y, b.Z, 3, 6923)
mat = np.where(fine > 0.62, ROCKN['andesite'], mat); mat = np.where(fine < -0.66, ROCKN['tuff'], mat)
mossN = noise3(b.X, b.Y, b.Z, 6, 6924, sy=4)
mossm = (mossN > 0.58) & (Yc < 200)
mat = np.where(mossm, np.where(noise3(b.X, b.Y, b.Z, 2, 6925) > 0.3, ROCKN['moss'], ROCKN['mcob']), mat)
iy, iz, ix = np.nonzero(shell)
OUT['지층칠칸'] = int(shell.sum())
b.V[iy, iz, ix] = mat[iy, iz, ix]
u_, c_ = np.unique(b.V[shell], return_counts=True); OUT['지층재질'] = {REG.names[k]: int(v) for k, v in zip(u_, c_)}
del hsh, mat, fine, mossN
log('지층', OUT['지층칠칸'])
# 덩굴: 처마 밑(위가 고체)이고 옆이 벽인 공기 칸에서 아래로 2–7칸
VINE = {}
for d_, (dz, dx) in (('north', (-1, 0)), ('south', (1, 0)), ('west', (0, -1)), ('east', (0, 1))):
    VINE[d_] = S('vine', east=str(d_ == 'east').lower(), north=str(d_ == 'north').lower(), south=str(d_ == 'south').lower(), up='false', west=str(d_ == 'west').lower())
P = props()
sol = P['solid'][b.V] & ~P['plant'][b.V]
rng = np.random.default_rng(6909)
vn = 0; vseeds = 0
cand = P['air'][b.V] & np.roll(sol, -1, axis=0) & (Yc > FLOOR+12) & ringM[None] & (noise2(b.X, b.Z, 7, 6926) > 0.45)[None]
cy_, cz_, cx_ = np.nonzero(cand)
order = rng.permutation(len(cy_))[:220]
for k in order:
    y, z, x = int(cy_[k]), int(cz_[k]), int(cx_[k])
    for d_, (dz, dx) in (('north', (-1, 0)), ('south', (1, 0)), ('west', (0, -1)), ('east', (0, 1))):
        if 0 <= z+dz < b.nz and 0 <= x+dx < b.nx and sol[y, z+dz, x+dx]:
            n_ = int(rng.integers(2, 8)); vseeds += 1
            for j in range(n_):
                yy = y-j
                if yy < FLOOR+6-Y0 or not P['air'][b.V[yy, z, x]] or not sol[yy, z+dz, x+dx]: break
                b.V[yy, z, x] = VINE[d_]; b.tag[yy, z, x] = 6; vn += 1
            break
OUT['덩굴칸'] = vn; OUT['덩굴줄'] = vseeds
# ================================================================ 4) 무너진 바위 더미
H1 = topH(b.V)
tall_nb = nd.maximum_filter(H1, size=7) >= H1+15
footz = (dpk > 6) & (r >= 50) & (r <= 66) & ~water2 & ~nd.binary_dilation(water2, iterations=1) & ~nd.binary_dilation(gap, iterations=2) & ~artD & (H1 >= FLOOR) & (H1 <= FLOOR+5) & tall_nb
fz_, fx_ = np.nonzero(footz)
piles = []
RUB = np.array([ROCKN['cobble'], ROCKN['stone'], ROCKN['andesite'], ROCKN['tuff'], ROCKN['gravel'], ROCKN['mcob'], ROCKN['stone']])
for k in rng.permutation(len(fz_)):
    z, x = int(fz_[k]), int(fx_[k])
    if any((z-pz)**2+(x-px)**2 < 18**2 for pz, px, _ in piles): continue
    rad = rng.uniform(2.0, 4.2); hmax = int(rng.integers(1, 4)); ang = rng.uniform(0, 6.3)
    nput = 0
    for dz in range(-5, 6):
        for dx in range(-5, 6):
            zz, xx = z+dz, x+dx
            if not (0 <= zz < b.nz and 0 <= xx < b.nx) or not footz[zz, xx]: continue
            d_ = np.hypot(dz, dx)/(rad*(1+0.3*np.cos(np.arctan2(dz, dx)*2+ang)))
            if d_ > 1: continue
            hh = int(round(hmax*(1-d_**1.5)+rng.uniform(-0.4, 0.4)))
            for j in range(1, hh+1):
                yy = int(H1[zz, xx])+j-Y0
                if P['air'][b.V[yy, zz, xx]] or P['plant'][b.V[yy, zz, xx]] and not P['log'][b.V[yy, zz, xx]]:
                    b.V[yy, zz, xx] = RUB[rng.integers(0, len(RUB))]; b.tag[yy, zz, xx] = 7; nput += 1
    if nput: piles.append((z, x, nput))
    if len(piles) >= 14: break
OUT['바위더미'] = [dict(자리=[int(x+X0), int(z+Z0)], 칸=int(n)) for z, x, n in piles]
log('바위 더미', len(piles))
# ================================================================ 5) 딜각 → 보강
PKCAP = np.full(H0.shape, 9999.0)
pkn = noise2(b.X, b.Z, 7, 6811)
for px, pz, ph in PEAKS:
    dd_ = np.hypot(X2-px, Z2-pz)
    cap_ = ph-10-1.3*np.maximum(0, 14-dd_)+5*pkn
    PKCAP = np.where(dd_ <= 22, np.minimum(PKCAP, cap_), PKCAP)
CAP = np.minimum(VCAPb, PKCAP)
allowed = allowed8 & (CAP > H0+0)
FILLMODE = os.environ.get('B69_FILLMODE', 'wall')
OUT['보강방식'] = FILLMODE
if FILLMODE == 'crag':
    # V 비탈 위 바위 턱: 깎은 V 구역(협곡에서 3칸↑, 바닥 중심 60↑) 칸에 V 상한 + 최대 6칸까지 세움 → 바닥에서 비스듬히 보이는 뒤쪽 턱을 가림
    cragz = (VCAPb < 900) & (dG > 2.5) & (r >= 60) & (dpk > 10) & ~artD & ~road2
    CAP = np.where(cragz, np.minimum(VCAPb+6+2*noise2(b.X, b.Z, 5, 6981), PKCAP), CAP)
    allowed = (allowed8 | cragz) & (CAP > H0-200)
FH = [FEET+1.5, FEET+3.0]
tmp = ED/'_b69_tmp_d.npz'
fm, F2 = floor_points(b.V0, PRM['vstep'])
filled = (b.V != b.V0) & ~P['air'][b.V]
N1 = noise3(b.X, b.Y, b.Z, 7, 6802); N2 = noise3(b.X, b.Y, b.Z, 3, 6803)
def rock_at(iy, iz, ix):
    v = N1[iy, iz, ix]; w = N2[iy, iz, ix]
    m = np.full(len(iy), ROCKN['stone'])
    m[v > 0.42] = ROCKN['andesite']; m[v < -0.5] = ROCKN['tuff']; m[(w > 0.8) & (v <= 0.42)] = ROCKN['andesite']
    return m
def vis_count(V, Fp):
    occ = occ_from_V(V); st = stand_from_V(V)
    Pq, feet, rr = outside_points(st)
    high = feet > HIGH
    Q = Pq[high]
    res = None
    for hh in FH:
        Fx = np.stack([Fp[:, 0], np.full(len(Fp), hh), Fp[:, 1]], 1)
        v_ = visibility(occ, Fx, Q, tmp)
        res = v_ if res is None else (res | v_)
    return Q, feet[high], res
hist = []
R = np.full(H0.shape, -999.0)
crestN = noise2(b.X, b.Z, 17, 6804); crestN2 = noise2(b.X, b.Z, 6, 6805); kbN = noise2(b.X, b.Z, 23, 6806)
for it in range(PRM['block_iter']+1):
    Q, qfeet, vis = vis_count(b.V, F2)
    vc = vis.any(0)
    dq = np.min([np.hypot(Q[:, 0]-px-0.5, Q[:, 2]-pz-0.5) for px, pz, _ in PEAKS], axis=0)
    hist.append(dict(회=it, 보이는높은칸=int(vc.sum()), 보이는쌍=int(vis.sum()), 정상30칸=int((vc & (dq <= 30)).sum()), 정상30쌍=int(vis[:, dq <= 30].sum())))
    log('딜각', hist[-1])
    if os.environ.get('B69_DUMP'):
        np.savez_compressed(ED/f'_b69_vis_{os.environ["B69_DUMP"]}_{it}.npz', Q=Q, cnt=vis.sum(0), feet=qfeet, H=topH(b.V).astype(np.int16))
    if it == PRM['block_iter']: break
    Hcur = topH(b.V)
    fi, qi = np.nonzero(vis)
    if len(fi) == 0: break
    for s0 in range(0, len(fi), 20000):
        f_ = fi[s0:s0+20000]; q_ = qi[s0:s0+20000]
        hh = FH[1]
        A = F2[f_]; Bq = Q[q_][:, [0, 2]]
        Ln = np.linalg.norm(Bq-A, axis=1); hq = Q[q_, 1]
        ns = int(np.ceil(Ln.max()/0.5))+1
        tq = np.linspace(0, 1, ns)[None, :]
        px_ = A[:, :1]+(Bq[:, :1]-A[:, :1])*tq; pz_ = A[:, 1:]+(Bq[:, 1:]-A[:, 1:])*tq
        ix = np.clip(np.floor(px_-X0).astype(int), 0, b.nx-1); iz = np.clip(np.floor(pz_-Z0).astype(int), 0, b.nz-1)
        okk = allowed[iz, ix] & (tq < 0.999)
        if FILLMODE == 'crag':
            okk &= (tq > 0.55) & ~((ix == ix[:, -1:]) & (iz == iz[:, -1:]))       # Q 가까운 쪽(선의 뒤 45%)에서, Q 자기 열은 빼고
            okr = okk[:, ::-1]; has = okr.any(1); k = ns-1-np.argmax(okr, 1)     # Q 에서 가장 가까운 칸
        else:
            has = okk.any(1); k = np.argmax(okk, 1)
        rows = np.nonzero(has)[0]; kk = k[rows]
        need = np.floor(hh+(hq[rows]-hh)*tq[0, kk])+1
        np.maximum.at(R, (iz[rows, kk], ix[rows, kk]), need)
    if FILLMODE == 'crag':
        Rc = np.where(R > -900, R, -999.0)
        Rc = np.maximum(Rc, nd.grey_dilation(Rc, size=(2, 2))-1)          # 1칸 둘레만 조금(바위 턱 모양)
        T = np.where((Rc > Hcur) & allowed, np.minimum(Rc, CAP), Hcur).astype(int)
        add = (Yc > Hcur[None]) & (Yc <= T[None]) & allowed[None]
        soft = P['air'][b.V] | (P['plant'][b.V] & ~P['log'][b.V] & ~P['leaf'][b.V]); add &= soft
        remove_trees(nd.binary_dilation(add.any(0), iterations=2), f'바위턱{it}')
        soft = P['air'][b.V] | (P['plant'][b.V] & ~P['log'][b.V] & ~P['leaf'][b.V]); add &= soft
        iy, iz, ix = np.nonzero(add); b.V[iy, iz, ix] = rock_at(iy, iz, ix); b.tag[add] = 5; filled |= add
        R[:] = -999.0
        log('바위 턱 채움', int(add.sum()), '열', int(add.any(0).sum()))
        if not add.any(): break
        continue
    Rw = nd.grey_dilation(R, size=(3, 3))
    Rw = np.where(Rw > -900, Rw+np.maximum(0, 2.5+2.5*crestN+1.5*crestN2), -999)
    Rw[~allowed] = -999
    B_ = Rw.copy(); kb = 1.5+0.4*kbN
    for _ in range(40):
        g = nd.grey_dilation(B_, size=(3, 3))-kb
        B_ = np.where(allowed, np.maximum(B_, g), -999)
    T = np.maximum(Hcur, np.floor(B_)).astype(int)
    T = np.minimum(T, Y1-8)
    T = np.where(T > Hcur, np.minimum(T, np.maximum(Hcur, CAP)), T).astype(int)
    add = (Yc > Hcur[None]) & (Yc <= T[None]) & allowed[None]
    remove_trees(nd.binary_dilation(add.any(0), iterations=2), f'보강{it}')
    soft = P['air'][b.V] | (P['plant'][b.V] & ~P['log'][b.V] & ~P['leaf'][b.V])
    add &= soft
    iy, iz, ix = np.nonzero(add)
    b.V[iy, iz, ix] = rock_at(iy, iz, ix); b.tag[add] = 5
    filled |= add
    log('보강 채움', int(add.sum()), '열', int(add.any(0).sum()))
    if not add.any(): break
OUT['딜각반복'] = hist
# ================================================================ 6) 지면 칠·나무·떠 있는 덩어리
Hn = topH(b.V)
Hs = nd.gaussian_filter(Hn.astype(float), 2)
gz_, gx_ = np.gradient(Hs); slope = np.hypot(gx_, gz_)
chg_cols = ((b.V != b.V0).any(0)) & (Hn != H0)
paint = dict(바위=0, 잔디=0)
for z, x in zip(*np.nonzero(chg_cols)):
    y = int(Hn[z, x])-b.y0
    if y < 0 or not NAT[b.V[y, z, x]] or b.tag[y, z, x] in (6, 7): continue
    if b.V[y, z, x] in (ROCKN['grass'],) and slope[z, x] < 0.9: continue
    if slope[z, x] >= 0.9:
        if b.V[y, z, x] in (ROCKN['grass'], ROCKN['dirt']):
            v = N1[y, z, x]; b.V[y, z, x] = ROCKN['andesite'] if v > 0.35 else (ROCKN['tuff'] if v < -0.45 else ROCKN['stone'])
        paint['바위'] += 1
    else:
        b.V[y, z, x] = ROCKN['grass']
        for k_ in (1, 2):
            if y-k_ >= 0 and NAT[b.V[y-k_, z, x]]: b.V[y-k_, z, x] = ROCKN['dirt']
        if y+1 < b.ny and P['air'][b.V[y+1, z, x]] and ((x*73856093 ^ z*19349663) % 100) < 30: b.V[y+1, z, x] = ROCKN['sg']
        paint['잔디'] += 1
OUT['지면칠'] = paint
# 높이가 바뀐 열 위·둘레의 나무: 줄기 밑이 땅에 닿지 않으면 통째로 걷음
lg = P['log'][b.V]
lab3, nt = nd.label(lg, structure=np.ones((3, 3, 3), bool))
bad_ids = []
sol = P['solid'][b.V] & ~P['plant'][b.V]
for k_, slc in enumerate(nd.find_objects(lab3), start=1):
    if slc is None: continue
    m = lab3[slc] == k_
    yy, zz, xx = np.nonzero(m)
    y0_ = yy.min(); sel = yy == y0_
    gy = y0_+slc[0].start-1; gzs = zz[sel]+slc[1].start; gxs = xx[sel]+slc[2].start
    if gy < 0: continue
    if not (sol[gy, gzs, gxs] & ~lg[gy, gzs, gxs]).any(): bad_ids.append(k_)
if bad_ids:
    comp = np.isin(lab3, bad_ids); dd = nd.distance_transform_edt(~comp)
    lf = P['leaf'][b.V] & (dd <= 6)
    chg = comp & (b.V != b.V0)
    b.V[comp | lf] = AIR
    OUT.setdefault('걷은나무', []).append(dict(단계='뜬줄기', 나무=len(bad_ids), 통나무=int(comp.sum()), 잎=int(lf.sum())))
def floating(V):
    s_ = P['solid'][V] & ~P['plant'][V] & ~P['water'][V] & ~np.isin(V, [REG.get('lily_pad')])
    lab, n = nd.label(s_)
    keep = np.zeros(n+1, bool); keep[0] = True
    for sl in (lab[0], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): keep[np.unique(sl)] = True
    sz = np.bincount(lab.ravel(), minlength=n+1)
    return lab, ~keep & (np.arange(n+1) > 0), sz
lab, fl, sz = floating(b.V)
ids = np.nonzero(fl)[0]
rmv = np.isin(lab, ids[sz[ids] <= 400])
fl_info = [dict(칸=int(sz[i])) for i in ids]
b.V[rmv] = AIR
OUT['떠있는덩어리'] = dict(찾음=len(ids), 걷은칸=int(rmv.sum()), 큰것남음=int((sz[ids] > 400).sum()))
# 뜬 풀·덩굴(밑/옆 받침 없음)
pl = P['plant'][b.V] & ~P['log'][b.V] & ~P['leaf'][b.V] & ~P['climb'][b.V]
ua = np.zeros_like(pl); ua[1:] = ~(P['solid'][b.V[:-1]] & ~P['plant'][b.V[:-1]])
fp = pl & ua & ~P['water'][b.V] & (b.V != b.V0) | (pl & ua & ~P['water'][b.V] & nd.binary_dilation(b.V != b.V0, iterations=1))
b.V[fp] = AIR
OUT['뜬풀걷음'] = int(fp.sum())
log('떠 있는 덩어리', OUT['떠있는덩어리'])
# ================================================================ 검사 수치
d = b.V != b.V0
Hn = topH(b.V)
OUT['편집칸'] = int(d.sum()); OUT['바뀐열'] = int(d.any(0).sum())
OUT['물칸변경'] = int((d & (P['water'][b.V0] | P['water'][b.V])).sum())
# 물 옆 새 공기(흐름)
wa = P['water'][b.V]
nbw = np.zeros_like(wa)
nbw[:, 1:, :] |= wa[:, :-1, :]; nbw[:, :-1, :] |= wa[:, 1:, :]; nbw[:, :, 1:] |= wa[:, :, :-1]; nbw[:, :, :-1] |= wa[:, :, 1:]; nbw[:-1] |= wa[1:]
OUT['물옆새빈칸'] = int((nbw & P['air'][b.V] & ~P['air'][b.V0]).sum())
OUT['인공·길칸변경'] = int((d & art3).sum())
OUT['정상5칸안_변경칸'] = int((d & (dpk <= 5)[None]).sum())
OUT['정상12칸안_변경칸'] = int((d & (dpk <= 12)[None]).sum())
OUT['바닥반지름46안_변경칸'] = int((d & (r < 46)[None]).sum())
OUT['흙길띠_변경칸'] = int((d & gap[None]).sum())
OUT['정상높이'] = {f'{px},{pz}': dict(전=int(H0[pz-Z0, px-X0]), 후=int(Hn[pz-Z0, px-X0])) for px, pz, _ in PEAKS}
def minimax(G):
    p1, p2 = PEAKS[0], PEAKS[1]
    for thr in range(min(p1[2], p2[2]), 60, -1):
        l2, _ = nd.label(G >= thr)
        a_ = l2[p1[1]-Z0, p1[0]-X0]
        if a_ and a_ == l2[p2[1]-Z0, p2[0]-X0]: return thr
    return None
OUT['안부높이_minimax'] = dict(전=minimax(H0), 후=minimax(Hn))
OUT['바뀐열최고Y'] = int(Hn[d.any(0)].max())
OUT['편집칸_저장'] = save_edits(b, ED/'06-9_편집_쌍둥이.npz', extra=dict(H0=H0.astype(np.int16), H1=Hn.astype(np.int16), gap=gap, VCAP=VCAPb.astype(np.float32)))
(QA/'06-9_쌍둥이산_설계.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
log({k: v for k, v in OUT.items() if k not in ('바위더미',)})
tmp.unlink(missing_ok=True)
