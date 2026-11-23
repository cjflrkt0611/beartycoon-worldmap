"""09-4 로비마을 1번: 우물 동굴 잇기 + 사용자 동굴 다듬기 (건축배치 세계, 작업 상자 x 3104–3567, z 3056–3343)
사용자 것(11/23 세계에서 읽음):
  A 우물 동굴 = 20번 길가 우물(3228,205,3231, 길드 회관 안뜰) 밑 물기둥 → 언덕 속 큰 빈 방(y172–195) + 동쪽 등불 굴(입구 3279,3208) + 남쪽 내리막(→ y148)
  B 동굴 = 광장 분수 남동쪽 입구(3140,171,3261)에서 남동으로 곧게 판 굴 + 끝의 빈 방들(3170–3207, 3284–3321)
  C 동굴 = A 남쪽 내리막 옆 빈 방(3228–3267, 3266–3309) → A와 짧은 굴로 이음(자연스럽게 이어짐)
새로 만드는 것: A 동쪽 굴 → 굽은 내리막 → ① 빛 우물 방(고리 언덕 분지 밑, 천장 틈 빛 + 작은 못) → ② 능선 밑 큰 방(돌고드름·지하 못,
  옆 출구 굴 → 능선 서쪽 비탈 입구) → 좁은 틈 → ③ 18번 우물(3533,171,3086) 밑 방: 우물 바닥에 구멍 → 물줄기가 떨어지는 못.
  20번 우물 물줄기 떨어지는 곳에도 못(바닥에 퍼진 흐르는 물 걷음).
다듬기: 기존 빈칸을 둥글게(가우스 0.9) 넓히고, B 곧은 굴은 같은 두 끝을 잇는 굽은 굴로 바꿈(옛 곧은 부분 중 새 굴 밖은 돌로 메움).
  동굴 벽·천장의 모래·흙·잔디·자갈 → 돌 무리(안산암·응회암·섬록암 섞음), 바닥 → 돌·자갈·거친 흙·이끼. 떨어지는 블록(모래·자갈) 밑 빈칸 없게.
  빛: 발광 이끼(벽, 무리 지어 듬성듬성), 방마다 조금 더. 사용자 등불은 그대로.
지키는 것: 설치 기록 건물 상자(우물 두 곳의 바닥 한 칸·물기둥만 예외), 지표 3칸 아래만 새로 팜(입구·빛 틈 빼고), 물 칸은 우물·못만.
실행: python -I Source/09-4_동굴.py [plan|write]   → Preview/09-4/동굴_*.png, QA/09-4/동굴_통계.json"""
import sys, os, json, time, gzip, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
QA = WS/'QA/09-4'; QA.mkdir(parents=True, exist_ok=True); PV = WS/'Preview/09-4'; PV.mkdir(parents=True, exist_ok=True)
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
BX0, BZ0, BX1, BZ1 = 3104, 3056, 3567, 3343
V, (X0, Z0) = L.read_box(BX0, BZ0, BX1, BZ1); V0 = V.copy(); SY, SZ, SX = V.shape
log('읽음', V.shape)
N = io.REG.names; P = io.REG.props
S = lambda n, **p: io.REG.get(n, **p)
class lut:
    """이름 → 참/거짓 표. 번호가 새로 생기면(새 블록 상태) 그때 늘림"""
    def __init__(self, f): self.f = f; self.a = np.zeros(0, bool)
    def __getitem__(self, v):
        if len(self.a) < len(N): self.a = np.array([bool(self.f(n)) for n in N])
        return self.a[v]
AIRL = lut(lambda n: n in ('air', 'cave_air'))
WATER = lut(lambda n: n == 'water')
SOFT = lut(lambda n: n in ('sand', 'red_sand', 'gravel', 'dirt', 'grass_block', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mud', 'clay', 'moss_block', 'dirt_path', 'snow_block', 'sandstone'))
GRAV = lut(lambda n: n in ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel') or n.endswith('concrete_powder'))
PLANT = lut(lambda n: n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'vine', 'snow', 'leaf_litter', 'wildflowers', 'dandelion', 'poppy', 'cornflower',
                            'oxeye_daisy', 'azure_bluet', 'pink_petals', 'sweet_berry_bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'moss_carpet') or n.endswith(('_leaves', 'tulip')))
NATSOLID = lut(lambda n: n in ('stone', 'andesite', 'diorite', 'granite', 'tuff', 'deepslate', 'calcite', 'cobblestone', 'mossy_cobblestone') or n.endswith('_ore') or SOFT.f(n))
Y = lambda y: y + 64                          # 세계 y → 배열 번호
def ix(x, z): return x - X0, z - Z0
# ---------------------------------------------------------------- 설치 기록 상자(지킴)
def read_log():
    name, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
    s = root['data'][1]['contents'][1]['s'][1]
    out = []
    for e in s['log'][1][1]:
        b = {k: io.gint(e['box'][1], k) for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')}
        out.append((e['label'][1], b))
    return out
LOGB = read_log()
PROT = np.zeros(V.shape, bool)
for lab_, b in LOGB:
    x1, x2 = max(b['x1'], X0), min(b['x2'], X0+SX-1); z1, z2 = max(b['z1'], Z0), min(b['z2'], Z0+SZ-1)
    if x1 > x2 or z1 > z2: continue
    PROT[Y(b['y1']):Y(b['y2'])+1, z1-Z0:z2-Z0+1, x1-X0:x2-X0+1] = True
log('지킴 칸', int(PROT.sum()))
# ---------------------------------------------------------------- 지표 높이(첫 단단한 칸 위), 덮개
solid0 = ~AIRL[V] & ~PLANT[V] & ~WATER[V]
TOP = SY - 1 - np.argmax(solid0[::-1], 0)                 # 배열 번호(가장 높은 단단한 칸)
yy = np.arange(SY)[:, None, None]
# ---------------------------------------------------------------- 기존 동굴 칸 (09-4_동굴찾기 덩어리 번호)
CZ = np.load(WS/'Editing/09-4/동굴_지금.npz'); lab = CZ['lab']; OX, OY, OZ = CZ['origin']
def comp(cid):
    m = np.zeros(V.shape, bool)
    ys, zs, xs = np.nonzero(lab == cid)
    xs, ys, zs = xs+OX, ys+OY, zs+OZ
    k = (xs >= X0) & (xs < X0+SX) & (zs >= Z0) & (zs < Z0+SZ)
    m[Y(ys[k]), zs[k]-Z0, xs[k]-X0] = True
    return m
A, B, C = comp(11), comp(69), comp(178)
log('A', int(A.sum()), 'B', int(B.sum()), 'C', int(C.sum()))
# ---------------------------------------------------------------- 잡음
rng = np.random.default_rng(94)
def n3(sig):
    a = nd.gaussian_filter(rng.standard_normal((SY//2+1, SZ//2+1, SX//2+1)).astype(np.float32), sig/2)
    a /= a.std() + 1e-6
    return np.repeat(np.repeat(np.repeat(a, 2, 0), 2, 1), 2, 2)[:SY, :SZ, :SX]
NZ = n3(3.0)                                          # 벽 울퉁불퉁
def n1(seed, n, sig):
    r = np.random.default_rng(seed); a = nd.gaussian_filter(r.standard_normal(n), sig); return a / (a.std() + 1e-6)
# ---------------------------------------------------------------- 굴 파기 도구
CARVE = np.zeros(V.shape, bool)           # 새로 비울 칸
FLOOR_HINT = {}                           # 방 바닥 높이 (못 만들 때)
def spline(pts, step=0.5):
    p = np.array(pts, float); out = []
    P_ = np.vstack([p[0], p, p[-1]])
    for i in range(1, len(P_)-2):
        p0, p1, p2, p3 = P_[i-1], P_[i], P_[i+1], P_[i+2]
        seg = max(2, int(np.linalg.norm(p2[[0, 2]]-p1[[0, 2]]) / step))
        for t in np.linspace(0, 1, seg, endpoint=False):
            t2, t3 = t*t, t*t*t
            out.append(0.5*((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t2 + (-p0+3*p1-3*p2+p3)*t3))
    out.append(p[-1])
    return np.array(out)
def carve_tube(pts, r0=2.4, r1=3.6, h0=3.6, h1=5.5, seed=1, wig=0.0, wig_sig=12):
    """pts: (x, 바닥 y, z) 조종점. 바닥은 평평(걷기), 단면은 아래가 평평한 타원. wig = 옆으로 굽이 진폭"""
    s = spline(pts)
    n = len(s)
    rr = r0 + (r1-r0) * (0.5 + 0.5*np.clip(n1(seed, n, 10), -1, 1))
    hh = h0 + (h1-h0) * (0.5 + 0.5*np.clip(n1(seed+7, n, 14), -1, 1))
    if wig:
        d = np.gradient(s[:, [0, 2]], axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
        off = wig * n1(seed+3, n, wig_sig) * np.sin(np.linspace(0, np.pi, n))**0.7     # 끝점은 제자리(이음매 맞춤)
        s[:, 0] += -d[:, 1]*off; s[:, 2] += d[:, 0]*off
    # 바닥 y 는 한 칸에 1칸 넘게 바뀌지 않게
    fy = s[:, 1].copy()
    for k in range(1, n):
        dist = max(np.hypot(s[k, 0]-s[k-1, 0], s[k, 2]-s[k-1, 2]), 1e-3)
        fy[k] = np.clip(fy[k], fy[k-1]-0.8*dist, fy[k-1]+0.8*dist)
    for k in range(n):
        cx, cz, f, r, h = s[k, 0], s[k, 2], int(round(fy[k])), rr[k], hh[k]
        x1, x2 = int(cx-r-2), int(cx+r+2); z1, z2 = int(cz-r-2), int(cz+r+2)
        X, Zz = np.meshgrid(np.arange(x1, x2+1), np.arange(z1, z2+1))
        dh = np.hypot(X-cx, Zz-cz) / r
        for yv in range(f, f+int(h)+2):
            t = (yv - f) / h
            m = dh**2 + t**2 <= 1.0 + 0.18*NZ[Y(yv), np.clip(Zz-Z0, 0, SZ-1), np.clip(X-X0, 0, SX-1)]
            m &= (X >= X0) & (X < X0+SX) & (Zz >= Z0) & (Zz < Z0+SZ)
            CARVE[Y(yv), Zz[m]-Z0, X[m]-X0] = True
    return s, fy
def carve_room(cx, fy, cz, rx, rz, h, seed=5, ang=0.0):
    """바닥 평평한 반타원체 방(잡음 벽). 반환: 바닥 칸 마스크(2D)"""
    x1, x2 = int(cx-rx-4), int(cx+rx+4); z1, z2 = int(cz-rz-4), int(cz+rz+4)
    X, Zz = np.meshgrid(np.arange(x1, x2+1), np.arange(z1, z2+1))
    ca, sa = np.cos(ang), np.sin(ang)
    u, v = (X-cx)*ca + (Zz-cz)*sa, -(X-cx)*sa + (Zz-cz)*ca
    dh = (u/rx)**2 + (v/rz)**2
    fl = np.zeros((SZ, SX), bool)
    for yv in range(fy, fy+h+2):
        t = (yv-fy)/h
        m = dh + t**2 <= 1.0 + 0.22*NZ[Y(yv), np.clip(Zz-Z0, 0, SZ-1), np.clip(X-X0, 0, SX-1)]
        CARVE[Y(yv), Zz[m]-Z0, X[m]-X0] = True
        if yv == fy: fl[Zz[m]-Z0, X[m]-X0] = True
    return fl
ROOMS = []
# ---------------------------------------------------------------- 1) 기존 동굴 다듬기(둥글게 넓힘)
def smooth(M, sig=0.9, th=0.40):
    return nd.gaussian_filter(M.astype(np.float32), sig) > th
# B 곧은 굴: 선(3140,3261)→(3186,3304) 둘레 4칸 안의 B 칸
bx_, bz_ = np.meshgrid(np.arange(SX)+X0, np.arange(SZ)+Z0)
pa, pb = np.array([3140, 3261.]), np.array([3188, 3305.])
dv = pb - pa; tt = np.clip(((bx_-pa[0])*dv[0] + (bz_-pa[1])*dv[1]) / (dv @ dv), 0, 1)
dline = np.hypot(bx_ - (pa[0]+tt*dv[0]), bz_ - (pa[1]+tt*dv[1]))
CORR2 = (dline <= 4.5) & (tt < 0.97)
BCORR = B & CORR2[None]
EXIST = A | C | (B & ~BCORR)
SM = smooth(EXIST) | EXIST
# 다듬기로 새로 비우는 칸은 지표 3칸 아래, 지킴 상자 밖
SM_new = SM & ~EXIST & (yy <= TOP[None]-3) & ~PROT
CARVE |= SM_new
log('다듬기 넓힘 칸', int(SM_new.sum()))
# B: 같은 두 끝을 잇는 굽은 굴(입구 3140,171,3261 → 끝 방 3190,170,3306)
carve_tube([(3139, 171, 3260), (3150, 170, 3266), (3160, 169, 3283), (3172, 169, 3289), (3181, 169, 3303), (3191, 170, 3307)],
           r0=2.2, r1=3.4, h0=3.4, h1=5.0, seed=11, wig=2.5, wig_sig=8)
# ---------------------------------------------------------------- 2) C ↔ A 남쪽 내리막 잇기 (내리막 3241,169,3267 → C 3249,172,3277)
carve_tube([(3241, 168, 3266), (3245, 170, 3270), (3249, 172, 3277), (3253, 172, 3282)], r0=1.9, r1=2.6, h0=3.2, h1=4.2, seed=21)
# ---------------------------------------------------------------- 3) A 동쪽 굴 → 18번 우물: 굽은 내리막 + 방 3 + 옆 출구
R1 = (3337, 156, 3191); R2 = (3398, 154, 3166); R3 = (3531, 153, 3087)
carve_tube([(3260, 172, 3207), (3272, 170, 3213), (3286, 166, 3220), (3300, 162, 3214), (3312, 159, 3200), (3324, 157, 3193), (R1[0]-6, R1[1], R1[2])],
           r0=2.0, r1=3.2, h0=3.5, h1=5.0, seed=31, wig=1.5)
fl1 = carve_room(R1[0], R1[1], R1[2], 10, 8, 8, ang=0.4); ROOMS.append(('빛 우물 방', R1, fl1))
carve_tube([(R1[0]+7, R1[1], R1[2]-2), (3352, 156, 3184), (3366, 155, 3170), (3380, 155, 3172), (R2[0]-9, R2[1], R2[2])],
           r0=2.0, r1=3.0, h0=3.4, h1=5.0, seed=41, wig=2.0)
fl2 = carve_room(R2[0], R2[1], R2[2], 13, 10, 11, ang=-0.3); ROOMS.append(('능선 밑 큰 방', R2, fl2))
# 옆 출구: 큰 방 북쪽 → 능선 서쪽 비탈 입구(3366,172,3137)
carve_tube([(R2[0]-2, R2[1], R2[2]-9), (3398, 158, 3150), (3393, 162, 3140), (3383, 166, 3134), (3372, 170, 3136), (3364, 172, 3138), (3358, 172, 3139)],
           r0=1.8, r1=2.5, h0=3.2, h1=4.2, seed=51)
# 좁은 틈(높이 3) → 18번 우물 밑 방
carve_tube([(R2[0]+12, R2[1], R2[2]-3), (3424, 155, 3150), (3446, 156, 3130), (3466, 155, 3112)], r0=1.4, r1=2.0, h0=2.6, h1=3.4, seed=61, wig=1.8)
carve_tube([(3466, 155, 3112), (3486, 154, 3100), (3506, 153, 3092), (R3[0]-8, R3[1], R3[2])], r0=2.0, r1=3.0, h0=3.4, h1=5.0, seed=71, wig=1.5)
fl3 = carve_room(R3[0], R3[1], R3[2], 9, 8, 8, ang=0.2); ROOMS.append(('우물 밑 폭포 방', R3, fl3))
# 새 굴은 지킴 상자 안, 지표 3칸 위로는 파지 않음(입구·빛 틈은 아래에서 따로)
CARVE &= ~PROT & (yy <= TOP[None]-3)
# 옆 출구 입구는 지표까지 열기(입구 둘레)
for (mx, mz) in ((3358, 3139), (3362, 3138)):
    i_, k_ = ix(mx, mz)
    for dz in range(-2, 3):
        for dx in range(-2, 3):
            if dx*dx+dz*dz > 5: continue
            t_ = TOP[k_+dz, i_+dx]
            CARVE[Y(172):t_+1, k_+dz, i_+dx] = True
# ---------------------------------------------------------------- 4) 빛 틈(빛 우물 방 천장 → 분지 바닥), 못
sky_x, sky_z = R1[0]+2, R1[2]-1
i_, k_ = ix(sky_x, sky_z)
SKY = np.zeros(V.shape, bool)
for dz in range(-1, 2):
    for dx in range(-1, 2):
        if abs(dx)+abs(dz) > 1 and (dx, dz) != (1, 1): continue
        SKY[Y(R1[1]+4):TOP[k_+dz, i_+dx]+1, k_+dz, i_+dx] = True
CARVE |= SKY
# ---------------------------------------------------------------- 최종 동굴 칸
OLDAIR = AIRL[V] | PLANT[V]
CAVE = (EXIST | CARVE)
CAVE = nd.binary_opening(CAVE, np.ones((1, 2, 2))) | EXIST | SKY      # 1칸짜리 가시 정리
FILLB = BCORR & ~CAVE                        # B 옛 곧은 굴 중 새 굴 밖 → 메움
log('최종 동굴 칸', int(CAVE.sum()), '새로 비움', int((CAVE & ~OLDAIR).sum()), 'B 옛 굴 메움', int(FILLB.sum()))
# ---------------------------------------------------------------- 재질
STONE, AND, TUFF, DIO = S('stone'), S('andesite'), S('tuff'), S('diorite')
GRAVEL, CDIRT, MOSS, COB = S('gravel'), S('coarse_dirt'), S('moss_block'), S('mossy_cobblestone')
AIR, CAVEAIR = S('air'), S('cave_air')
WSRC = S('water', level='0'); WFALL = S('water', level='8')
M1 = n3(4.0); M2 = n3(2.0)
def rockmix(m):
    out = np.full(m.shape, STONE, np.int32)
    out[m > 0.9] = AND; out[m < -1.0] = TUFF; out[(m > 0.35) & (m < 0.5)] = DIO
    return out
st = collections.Counter()
# 메움(B 옛 곧은 굴)
V[FILLB] = rockmix(M1[FILLB]); st['B옛굴_메움'] = int(FILLB.sum())
# 비움: 동굴 칸 → 공기(물·사용자 등불 등 비자연 블록은 그대로)
keep = ~(NATSOLID[V] | PLANT[V] | AIRL[V])                           # 등불·우물 물 등
clear = CAVE & ~keep & ~PROT
V[clear & ~SKY] = CAVEAIR
V[clear & SKY] = AIR
st['비운칸'] = int((clear & ~OLDAIR).sum())
# 둘레 껍질: 동굴 칸과 맞닿은(6이웃) 단단한 칸
CAVE_now = AIRL[V] & (CAVE | EXIST)
shell = nd.binary_dilation(CAVE_now, nd.generate_binary_structure(3, 1)) & ~AIRL[V] & ~WATER[V] & ~PROT
below_air = np.zeros(V.shape, bool); below_air[1:] = CAVE_now[:-1]          # 바로 아래가 동굴 칸 = 천장
above_air = np.zeros(V.shape, bool); above_air[:-1] = CAVE_now[1:]          # 바로 위가 동굴 칸 = 바닥
floor = shell & above_air & ~below_air
wall = shell & ~floor
# 벽·천장의 무른 블록 → 돌 무리
w_ = wall & (SOFT[V] | GRAV[V]) & (yy <= TOP[None]-2)
V[w_] = rockmix(M1[w_]); st['벽_돌로'] = int(w_.sum())
# 바닥: 무른 블록·잔디 → 돌 + 자갈·거친 흙·이끼 무리
f_ = floor & (SOFT[V] | NATSOLID[V]) & (yy <= TOP[None]-2)
fm = np.full(int(f_.sum()), STONE, np.int32); m2 = M2[f_]; m1 = M1[f_]
fm[m2 > 0.8] = GRAVEL; fm[m2 < -0.9] = CDIRT; fm[(m1 > 0.6) & (m2 < 0)] = MOSS; fm[(m1 < -0.8)] = AND
V[f_] = fm; st['바닥_다듬음'] = int(f_.sum())
# 떨어지는 블록 밑에 빈칸 없게(동굴 위 2칸까지)
for dy in (1, 2):
    g = np.zeros(V.shape, bool); g[dy:] = GRAV[V][dy:] & AIRL[V][:-dy]
    g &= ~PROT
    V[g] = rockmix(M1[g]); st['떨어지는블록_굳힘'] += int(g.sum())
# ---------------------------------------------------------------- 못: 방 바닥(평평한 칸)의 가운데쪽, 물 = 바닥-2..바닥-1 (둘레는 땅)
def pool(cx, cz, fy, r, seed):
    X, Zz = np.meshgrid(np.arange(SX)+X0, np.arange(SZ)+Z0)
    nn = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)), 2.0); nn /= nn.std()
    m = np.hypot(X-cx, Zz-cz) <= r * (1 + 0.25*nn)
    m &= AIRL[V][Y(fy)] & ~AIRL[V][Y(fy-1)] & ~PROT[Y(fy)]
    m = nd.binary_erosion(m, iterations=1, border_value=0) if m.sum() > 12 else m
    # 둘레(바닥 높이 -1, -2)가 모두 단단해야 물이 안 샘
    for yv in (fy-2, fy-1):
        ring = nd.binary_dilation(m) & ~m
        ok_ = ~AIRL[V][Y(yv)] & ~WATER[V][Y(yv)]
        m &= ~nd.binary_dilation(ring & ~ok_)
    for yv in (fy-2, fy-1):
        V[Y(yv)][m] = WSRC
    V[Y(fy-3)][m & AIRL[V][Y(fy-3)]] = STONE
    return int(m.sum())
st['못_빛우물방'] = pool(sky_x, sky_z, R1[1], 3.0, 1)
st['못_큰방'] = pool(R2[0]+4, R2[2]+3, R2[1], 4.5, 2)
st['못_우물밑방'] = pool(3533, 3086, R3[1], 3.8, 3)
# ---------------------------------------------------------------- 18번 우물 바닥 구멍 → 물기둥 → 떨어지는 물
wx, wz = 3533, 3086
i_, k_ = ix(wx, wz)
assert N[V[Y(168), k_, i_]] == 'water' and N[V[Y(167), k_, i_]] in ('stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks'), (N[V[Y(168), k_, i_]], N[V[Y(167), k_, i_]])
y = 167
while not AIRL[V[Y(y), k_, i_]] and y > R3[1]:
    V[Y(y), k_, i_] = WSRC; y -= 1
ceil18 = y
while AIRL[V[Y(y), k_, i_]] and y > R3[1]-3:
    V[Y(y), k_, i_] = WFALL; y -= 1
st['18번우물_물기둥_아래끝y'] = ceil18; st['18번우물_떨어지는물_칸'] = ceil18 - y
# ---------------------------------------------------------------- 20번 우물 물줄기: 떨어지는 곳에 못, 바닥에 퍼진 흐르는 물 걷기
wx, wz = 3228, 3231
i_, k_ = ix(wx, wz)
col = [y for y in range(150, 215) if WATER[V[Y(y), k_, i_]]]
land = min(col)
flow_spread = WATER[V] & (yy <= Y(land+1)) & (np.abs(bx_ - wx)[None] + np.abs(bz_ - wz)[None] > 0) & (np.hypot(bx_-wx, bz_-wz)[None] < 14) & ~PROT
lv = np.array([P[i].get('level', '0') != '0' for i in range(len(N))])
spread = flow_spread & lv[V]
V[spread] = CAVEAIR; st['20번우물_퍼진물_걷음'] = int(spread.sum())
st['20번우물_물줄기_아래끝y'] = land
st['못_20번우물밑'] = pool(wx, wz, land, 2.6, 4)
# 떨어지는 물줄기: 원래 바닥까지 이음
y = land - 1
while AIRL[V[Y(y), k_, i_]] and y > land-6:
    V[Y(y), k_, i_] = WFALL; y -= 1
# ---------------------------------------------------------------- 돌고드름(큰 방 천장), 발광 이끼
DS = lambda th, d: S('pointed_dripstone', thickness=th, vertical_direction=d, waterlogged='false')
r_ = np.random.default_rng(7)
cx, fy, cz = R2
cnt = 0
for _ in range(60):
    x = int(cx + r_.uniform(-11, 11)); z = int(cz + r_.uniform(-8, 8)); i_, k_ = ix(x, z)
    col = AIRL[V][:, k_, i_]
    ys_ = np.nonzero(col[Y(fy):Y(fy+14)])[0]
    if not len(ys_): continue
    ytop = Y(fy) + ys_.max()
    if AIRL[V[ytop+1, k_, i_]] or WATER[V[ytop+1, k_, i_]]: continue
    L_ = int(r_.integers(1, 4))
    if ytop - L_ - 2 <= Y(fy): continue
    seq = {1: ['tip'], 2: ['frustum', 'tip'], 3: ['base', 'frustum', 'tip']}[L_]
    for j, th in enumerate(seq): V[ytop-j, k_, i_] = DS(th, 'down')
    V[ytop+1, k_, i_] = S('dripstone_block'); cnt += 1
st['돌고드름'] = cnt
ALL = AIRL[V] & (CAVE | EXIST)
sol = ~AIRL[V] & ~WATER[V] & ~PLANT[V]
faces = {'down': (-1, 0, 0), 'up': (1, 0, 0), 'north': (0, -1, 0), 'south': (0, 1, 0), 'west': (0, 0, -1), 'east': (0, 0, 1)}
def shifted(a, d):
    o = np.zeros_like(a); dy, dz, dx = d
    sl_dst = tuple(slice(max(-k, 0), a.shape[i]-max(k, 0)) for i, k in enumerate((dy, dz, dx)))
    sl_src = tuple(slice(max(k, 0), a.shape[i]-max(-k, 0)) for i, k in enumerate((dy, dz, dx)))
    o[sl_dst] = a[sl_src]; return o
adj = {f: shifted(sol, d) & ALL for f, d in faces.items()}
anyadj = np.zeros(V.shape, bool)
for f in faces: anyadj |= adj[f]
roommask = np.zeros(V.shape, bool)
for _, (cx, fy, cz), fl in ROOMS:
    roommask[Y(fy-1):Y(fy+14)] |= nd.binary_dilation(fl, iterations=4)[None]
dens = np.where(roommask, 0.035, 0.010)
LN = n3(2.5)
pick = anyadj & ~adj['down'] & (LN > 1.1) & (r_.random(V.shape) < dens*8) & ~PROT & (yy <= TOP[None]-2)
# 서 있는 바닥 칸(아래가 단단)은 빼서 걷는 길 막지 않음
pick &= ~(adj['down'] & ~adj['up'])
ys, zs, xs = np.nonzero(pick)
for y_, z_, x_ in zip(ys.tolist(), zs.tolist(), xs.tolist()):
    pr = {f: ('true' if adj[f][y_, z_, x_] else 'false') for f in faces}
    pr['down'] = 'false'
    if all(v == 'false' for v in pr.values()): continue
    pr['waterlogged'] = 'false'
    V[y_, z_, x_] = S('glow_lichen', **pr)
st['발광이끼'] = int(len(ys))
# ---------------------------------------------------------------- 검사
D = V != V0
st['바뀐칸'] = int(D.sum()); st['지킴상자_바뀐칸'] = int((D & PROT).sum())
WATN = WATER[V] & ~WATER[V0]; st['새물칸'] = int(WATN.sum())
# 걷기 이어짐: 20번 우물 밑 → 18번 우물 밑 방, 큰 방 → 옆 출구, C, B 끝
walk = AIRL[V] | WATER[V] | lut(lambda n: n in ('glow_lichen', 'lantern', 'pointed_dripstone'))[V]
labw, nw = nd.label(walk & (CAVE | EXIST) & (yy <= TOP[None]-1), np.ones((3, 3, 3)))   # 하늘 칸 빼고 땅속만
def L_at(x, y, z):
    i_, k_ = ix(x, z); best = 0
    for dy in range(-1, 4):                                   # 그 자리 위아래에서 가장 가까운 동굴 칸
        for dz in range(-2, 3):
            for dx in range(-2, 3):
                v_ = int(labw[Y(y+dy), k_+dz, i_+dx])
                if v_: return v_
    return best
pts = {'20번우물밑': (3228, land+1, 3233), '빛우물방': (R1[0]-3, R1[1]+1, R1[2]+2), '큰방': (R2[0]-4, R2[1]+1, R2[2]), '우물밑방': (R3[0]-4, R3[1]+1, R3[2]+2),
       'C': (3250, 173, 3290), 'B끝': (3196, 171, 3308), 'B입구': (3141, 172, 3261), '옆출구': (3360, 173, 3139)}
st['이어짐'] = {k: L_at(*v) for k, v in pts.items()}
for nm_, seq_ in (('틈', [(3410, 154, 3160), (3424, 155, 3150), (3436, 155, 3140), (3446, 156, 3130), (3456, 155, 3121), (3466, 155, 3112), (3476, 154, 3106), (3486, 154, 3100), (3506, 153, 3092), (3523, 153, 3087)]),):
    print(nm_, [(q[0], L_at(*q)) for q in seq_])
# 걸어서 가기 검사: 설 수 있는 칸(그 칸·위 칸이 빔, 아래가 단단하거나 물) 사이를 한 칸 오르기·3칸 내려가기·물속 오르내리기로
PASS = AIRL[V] | WATER[V] | lut(lambda n: n in ('glow_lichen', 'lantern', 'pointed_dripstone', 'short_grass', 'tall_grass'))[V]
def walk_bfs(start, goals, box_pad=6):
    from collections import deque
    sx, sy, sz = start
    seen = set(); dq = deque()
    def ok(x, y, z):
        i_, k_ = x - X0, z - Z0
        if not (0 <= i_ < SX and 0 <= k_ < SZ): return False
        a, b = Y(y), Y(y)+1
        if not (PASS[a, k_, i_] and PASS[b, k_, i_]): return False
        return (not PASS[a-1, k_, i_]) or bool(WATER[V[a-1, k_, i_]]) or bool(WATER[V[a, k_, i_]])
    for dy in range(-3, 4):
        if ok(sx, sy+dy, sz): dq.append((sx, sy+dy, sz)); seen.add(dq[-1]); break
    gl = {g: False for g in goals}
    while dq:
        x, y, z = dq.popleft()
        for gname, (gx, gy, gz) in goals.items():
            if not gl[gname] and abs(x-gx) <= 2 and abs(z-gz) <= 2 and abs(y-gy) <= 3: gl[gname] = True
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)):
            for dy in ((1, 0, -1, -2, -3) if (dx or dz) else (1, -1)):
                q = (x+dx, y+dy, z+dz)
                if q in seen: continue
                if dy == 1 and not (dx or dz) and not WATER[V[Y(y), z-Z0, x-X0]]: continue
                if ok(*q): seen.add(q); dq.append(q)
    return gl, len(seen)
st['걷기_20번우물밑에서'] = walk_bfs((3226, land+1, 3229), {'빛우물방': (R1[0], R1[1], R1[2]), '큰방': (R2[0], R2[1], R2[2]), '우물밑방': (R3[0]-3, R3[1], R3[2]),
                                                       '옆출구': (3358, 172, 3139), 'A동쪽입구': (3279, 173, 3208), 'C': (3250, 172, 3290), '18번우물안': (3533, 171, 3086)})[0]
st['걷기_B입구에서'] = walk_bfs((3141, 171, 3261), {'B끝방': (3196, 171, 3310)})[0]
log(dict(st))
# ---------------------------------------------------------------- 그림: 위에서(동굴 칸, 깊이 색) 전/후
def plan_img(VV, title):
    cav = (AIRL[VV] | WATER[VV]) & (yy <= TOP[None]-2) & (yy >= Y(140)) & (yy <= Y(200))
    a = cav.any(0)
    lowest = np.where(a, np.argmax(cav, 0) - 64, 0)
    g = np.clip((TOP - 64 - 120) * 2.2, 0, 255).astype(np.uint8)
    img = np.stack([g*0.8, g*0.9, g*0.8], -1).astype(np.uint8)
    c = np.clip((lowest - 145) / 40, 0, 1)
    col = np.stack([255*(1-c), 80+120*c, 255*c], -1)
    img[a] = col[a].astype(np.uint8)
    wt = (WATER[VV] & (yy <= TOP[None]-2) & (yy >= Y(140))).any(0); img[wt] = (40, 230, 255)
    im = Image.fromarray(img).resize((SX*2, SZ*2), Image.NEAREST); dr = ImageDraw.Draw(im)
    for x in range(0, SX, 32): dr.text((x*2+2, 2), str(X0+x), fill=(255, 255, 0))
    for z in range(0, SZ, 32): dr.text((2, z*2+2), str(Z0+z), fill=(255, 255, 0))
    dr.text((8, SZ*2-16), title, fill=(255, 255, 255))
    return im
a_, b_ = plan_img(V0, '전'), plan_img(V, '후')
c_ = Image.new('RGB', (a_.width, a_.height*2+8)); c_.paste(a_, (0, 0)); c_.paste(b_, (0, a_.height+8)); c_.save(PV/f'동굴_위_전후{"" if MODE == "write" else "_시험"}.png')
json.dump(dict(st, 방={n: list(map(int, p)) for n, p, _ in ROOMS}), open(QA/f'동굴_통계{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.save(WS/'Editing/09-4/동굴_바뀐칸.npy', np.stack(np.nonzero(D), 1).astype(np.int32) + np.array([-64, Z0, X0]))
if MODE != 'write': log('시험 끝(쓰지 않음)'); sys.exit()
n = L.write_box(V, V0, (X0, Z0), log=log)
log('끝, 청크', n)
