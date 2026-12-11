# 16-0 화산동굴 보정 설계(세계 쓰기 0). 입력: w보정_판독.npz(B=지금 정본, A=동굴 전), w필드.npz(yf·rp·fallm), w설계.npz(FEAT·WF)
# 1) 못가 아래 턱: 걷는 바닥보다 1칸 낮게(서는 높이 yf), 턱 폭 0–5칸 구간마다 다르게, 턱 묶음마다 가장자리 턱(1칸 돌)에 1–2곳 틈(오름길)
# 2) 못 윤곽: 만·곶(±4–7칸), 작은 굴곡, 바위섬 3개, 못 벽은 아래로 갈수록 파고드는 층층 들쭉날쭉(선반 없이)
# 3) 폭포 47열 → 4줄기(2×2·1×2·5칸·1×2). 나머지 열은 분화구 바닥 구멍을 바위로 메우고 밑 매달린 용암은 공기
# 출력: w보정_T.npz(T=보정 뒤 상자), w보정_칸목록.json(전=지금 정본, 후), w보정_설계수치.json
import sys, json, math, collections, time
import numpy as np
from scipy import ndimage as ndi
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import w보정_검사 as Q
T0 = time.time()
def log(*a): print(f'[{time.time()-T0:6.1f}s]', *a, flush=True)
D = np.load(HERE/'w보정_판독.npz'); B = D['B']; A = D['A']; X0, Z0, Y0 = [int(v) for v in D['origin']]
K = json.load(open(HERE/'w보정_판독_표.json', encoding='utf8'))['keys']
IDX = {k: i for i, k in enumerate(K)}
def gid(key):
    if not key.startswith('minecraft:'): key = 'minecraft:'+key
    if key not in IDX: IDX[key] = len(K); K.append(key)
    return IDX[key]
FD = np.load(HERE/'w필드.npz'); yf = FD['yf'].astype(int); rp = FD['rp'].astype(float); ro = FD['ro'].astype(float); fallm = FD['fallm']
WD = np.load(HERE/'w설계.npz'); FEAT = WD['FEAT']
NY, NZ, NX = B.shape
AIR = gid('air'); LAVA_S = gid('lava[level=0]'); LAVA_F = gid('lava[level=8]')
def C_(): return Q.cls(K)
C = C_()
POOL = 130
ZZ, XX = np.mgrid[0:NZ, 0:NX]; ZZ = ZZ+Z0; XX = XX+X0
OX, OZ = 1070, 1102
RR = np.hypot(XX-OX, ZZ-OZ); TH = np.arctan2(ZZ-OZ, XX-OX); THD = np.degrees(TH)
def yi(y): return y-Y0
T = B.copy()
ST = {}
# ---------------------------------------------------------------- 각도 함수(0.5° 칸, 원형)
NB = 720
ang = np.arange(NB)*0.5-180
def circ_noise(sig_deg, seed):
    f = ndi.gaussian_filter1d(np.random.default_rng(seed).standard_normal(NB), sig_deg/0.5, mode='wrap'); return f/(f.std()+1e-9)
def adiff(a, b): return (a-b+180) % 360-180
def bump(c, amp, wid): return amp*np.exp(-0.5*(adiff(ang, c)/wid)**2)
# 만(+)·곶(−): 간격·크기 고르지 않게
BUMPS = [(-158, -6.5, 15), (-124, 5.5, 13), (-66, -5.0, 10), (-14, 6.5, 14), (24, -7.0, 15), (60, 4.5, 11), (134, -6.0, 17), (172, 6.5, 11)]
dk = np.zeros(NB)
for c, a, w in BUMPS: dk += bump(c, a, w)
dk += 1.3*circ_noise(3.5, 11)                       # 작은 굴곡(버팀 바위·홈)
def taper(c, z0, z1):
    d = np.abs(adiff(ang, c)); return np.clip((d-z0)/(z1-z0), 0, 1)
tp_bal = taper(-90, 7, 18); tp_ter = taper(95, 17, 28)
dk *= tp_bal*tp_ter
fis = np.abs(adiff(ang, -40)) < 24; dk[fis] = np.minimum(dk[fis], 0)   # 균열 다리 쪽은 바깥으로 넓히지 않음
# 턱 폭 0–5
wn = circ_noise(11, 23)
wl = np.clip(np.round(2.9+2.2*wn), 0, 5)
wl = np.where(tp_bal*tp_ter < 1, np.minimum(wl, 3), wl)
kw = np.where(circ_noise(5, 31) > 0.3, 2, 1)
# 파고드는 정도(아래쪽) 0–3
Uu = np.clip(1.6+1.3*circ_noise(4, 41), 0, 3.4)
# 보호 칸(바꾸지 않음): 발판·낮은 턱·균열·옆방·기둥·굴·길 + 둘레 1칸, 빛 틈 용암 열 + 1칸
prot = np.isin(FEAT, [1, 5]); prot = ndi.binary_dilation(prot, iterations=1)
prot2 = np.isin(FEAT, [2, 3, 4, 7, 8]); prot2 = ndi.binary_dilation(prot2, iterations=2)
crack = (C['LAVA'][B] & ~C['LAVA'][A] & (np.arange(NY)[:, None, None]+Y0 > 131)).any(0) & ~fallm & (RR > 12)
prot3 = ndi.binary_dilation(crack, iterations=1)
# 각도별로 바깥 보호 칸(균열·기둥 등)까지의 여유를 보고 만 깊이를 줄임
bi = np.clip(np.round((THD+180)/0.5).astype(int) % NB, 0, NB-1)
lim = np.full(NB, 99.0)
pz, px = np.nonzero((prot2 | prot3) & (RR < 60))
for a, b in zip(pz, px):
    k_ = bi[a, b]; lim[k_] = min(lim[k_], RR[a, b]-rp[a, b])
lim = ndi.minimum_filter1d(lim, 9, mode='wrap')
dk = np.minimum(dk, lim-3-kw-1.0)          # 바깥 가장자리 턱 끝이 보호 칸보다 1칸 안쪽
ST['각도함수'] = dict(만곶_최소=round(float(dk.min()), 1), 만곶_최대=round(float(dk.max()), 1), 턱폭분포=dict(collections.Counter(wl.astype(int).tolist())))
# 칸별 값
# 못가(턱 바깥 끝)와 가장자리 턱 선을 각도로 매끈하게(뾰족한 별 모양 팔 없게)
kin_o = ndi.gaussian_filter1d(3+dk, 3/0.5, mode='wrap')
pe_o = ndi.gaussian_filter1d(3+dk-wl, 5/0.5, mode='wrap')
pe_o = np.clip(pe_o, kin_o-5, kin_o)
wl = kin_o-pe_o
ST['턱폭(각도, 매끈하게 한 뒤)'] = dict(collections.Counter(np.round(wl).astype(int).tolist()))
DK = (kin_o-3)[bi]; KW = kw[bi]; UU = Uu[bi]
KIN = rp+kin_o[bi]; E = rp+pe_o[bi]; WL = KIN-E; KOUT = KIN+KW
ZONE = (RR < 48) & ~prot & ~fallm
ST['보호칸'] = dict(발판낮은턱=int(prot.sum()), 바깥볼거리=int(prot2.sum()), 빛틈열=int(prot3.sum()))
# ---------------------------------------------------------------- 실제 걷는 바닥 높이(필드 yf가 아니라 지금 정본에서 읽음)
C = C_()
SUPB = C['SUP'][B]
floorA = np.full((NZ, NX), -1)
zz_, xx_ = np.nonzero(RR < 50)
for a, b in zip(zz_, xx_):
    for y in range(int(yf[a, b])+5, 126, -1):
        if SUPB[yi(y), a, b]:
            floorA[a, b] = y if not C['LAVA'][B[yi(y), a, b]] else -1; break
oldwalk = (RR >= rp+5) & (RR < rp+12) & ~prot & ~prot2 & ~prot3 & (floorA > 0)
_, (ia, ib) = ndi.distance_transform_edt(~oldwalk, return_indices=True)
HW = floorA[ia, ib]                 # 가장 가까운 옛 걷는 바닥 높이(블록 Y)
HW = np.where(HW > 0, HW, yf)
# ---------------------------------------------------------------- 칸 모양 만들기(층마다)
cls_pool = ZONE & (RR < E); cls_led = ZONE & (RR >= E) & (RR < KIN); cls_kerb = ZONE & (RR >= KIN) & (RR < KOUT)
cls_walk = ZONE & (RR >= KOUT) & (RR < np.maximum(KOUT+4, rp+8)) & ~prot2 & ~prot3
conv = cls_walk & (RR < rp+5)                    # 옛 못·턱·가장자리 턱 자리가 걷는 바닥이 됨(곶)
HWc = np.where(conv | ~cls_walk, HW, np.where(floorA > 0, floorA, HW))   # 걷는 열은 지금 바닥 그대로
# ---------------------------------------------------------------- 턱 덩어리마다 가장자리 턱 틈(오름길)
rngg = np.random.default_rng(57)
gapm = np.zeros((NZ, NX), bool)
lab, nl = ndi.label(cls_led, structure=np.ones((3, 3)))
GAPS = []
kadj = cls_kerb & ndi.binary_dilation(cls_walk | (~ZONE & ~prot & (RR >= KOUT)), iterations=1)
for i in range(1, nl+1):
    m = lab == i; n = int(m.sum())
    cand = np.argwhere(cls_kerb & ndi.binary_dilation(m, iterations=1))
    if not len(cand): continue
    ng = 1+(n > 45)+(n > 100)
    picks = [cand[rngg.integers(len(cand))]]
    for _ in range(ng-1):
        d = np.min([np.hypot(*(cand-p).T) for p in picks], axis=0); picks.append(cand[int(np.argmax(d))])
    for a, b in picks:
        g = float(THD[a, b]); hw = 1.2+0.6*rngg.random()
        gm = cls_kerb & (np.abs(np.radians(adiff(THD, g)))*RR <= hw) & (np.hypot(ZZ-(a+Z0), XX-(b+X0)) < 5)
        gapm |= gm; GAPS.append(dict(자리=[int(b+X0), int(HW[a, b]+1), int(a+Z0)], 턱칸=n, 틈칸=int(gm.sum())))
ST['턱덩어리'] = int(nl); ST['틈'] = GAPS
yL = HW-1                                        # 턱 윗면 블록(서는 높이 = 걷는 바닥 서는 높이 −1)
KTOP = np.where(gapm, HW, HW+1)                  # 가장자리 턱 윗면(틈은 걷는 바닥 높이)
FTOP = np.where(cls_led, yL, np.where(cls_kerb, KTOP, HWc))
# 파고듦 u(y): 위에서 2칸까지는 0, 아래로 갈수록 커짐(아래가 더 들어감 → 선반 없음)
rng3 = np.random.default_rng(71)
ymin, ymax = 126, int(HW[ZONE].max())+3
def u_at(y):
    d = FTOP-y
    n2 = ndi.gaussian_filter(rng3.standard_normal((NZ, NX)), 2.2); n2 = n2/(n2.std()+1e-9)
    return np.clip(np.floor(UU*np.clip((d-1)/7, 0, 1)+0.9*n2*(d > 2)), 0, 3.4)
U = {}
prev = np.zeros((NZ, NX))
for y in range(ymax, 130, -1):
    u = np.maximum(u_at(y), prev); U[y] = u; prev = u
U131 = U[131]
# 재질
NK = ndi.gaussian_filter(np.random.default_rng(7).standard_normal((NZ, NX)), 3); NK /= NK.std()
WN = ndi.gaussian_filter(np.random.default_rng(91).standard_normal((NZ, NX)), 4); WN /= WN.std()
KERB = np.where(NK > 0.35, gid('blackstone'), np.where(NK < -0.6, gid('smooth_basalt'), gid('basalt[axis=y]')))
SMAT = np.array([gid('basalt[axis=y]'), gid('blackstone'), gid('smooth_basalt'), gid('tuff')])
arcall = TH*RR
def strata(y):
    band = np.sin(0.55*y+0.035*arcall+1.4*WN); return SMAT[np.digitize(band, [-0.55, 0.05, 0.6])]
SOLIDTGT = np.zeros(T.shape, bool)      # 새로 고체로 둔 칸(재질은 나중에)
AIRTGT = np.zeros(T.shape, bool)
LAVATGT = np.zeros(T.shape, bool)
anyz = cls_pool | cls_led | cls_kerb | cls_walk
for y in range(127, ymax+1):
    Y = yi(y)
    u = U.get(y, U131) if y >= 131 else U131
    face_in = RR < E+u                       # 못 쪽(공기/용암)
    if y <= POOL:
        lv = anyz & face_in; rk = anyz & ~face_in
        LAVATGT[Y] = lv; SOLIDTGT[Y] = rk
        continue
    air = np.zeros((NZ, NX), bool); sol = np.zeros((NZ, NX), bool)
    air |= cls_pool & (y <= HW+3)
    m = cls_led; air |= m & face_in & (y <= HW+3); sol |= m & ~face_in & (y <= yL); air |= m & (y > yL) & (y <= HW+3)
    m = cls_kerb; air |= m & face_in & (y <= HW+3); sol |= m & ~face_in & (y <= KTOP); air |= m & (y > KTOP) & (y <= HW+3)
    m = cls_walk; air |= m & face_in & (y < HWc-1); sol |= m & ~(face_in & (y < HWc-1)) & (y <= HWc)   # 바닥 밑 옛 홈은 메움
    air |= conv & (y > HWc) & (y <= HWc+3)
    AIRTGT[Y] = air; SOLIDTGT[Y] = sol
# ---------------------------------------------------------------- 바위섬 3개
ISL = []
rng4 = np.random.default_rng(83)
pool_now = cls_pool & (RR < E+U131)
dpe = ndi.distance_transform_edt(pool_now)
cands = [(1058, 1093), (1080, 1107), (1063, 1112)]   # 못가 서는 칸에서 가로 6칸 넘게(뛰어 건너 갇히지 않게)
for k, (cx, cz) in enumerate(cands):
    a, b = cz-Z0, cx-X0
    r0 = [2.6, 1.9, 1.7][k]; h0 = [3, 2, 2][k]
    th_ = np.arctan2(ZZ-cz, XX-cx)
    rr_ = np.hypot(XX-cx, ZZ-cz)/(r0*(1+0.28*np.sin(2*th_+k)+0.18*np.sin(3*th_+2*k)))
    m = (rr_ < 1) & pool_now & (dpe >= 4) & (np.hypot(XX-OX, ZZ-OZ) > 9)
    hgt = np.where(m, np.round(POOL+h0*(1-rr_**2)+0.4), 0).astype(int)
    for y in range(127, POOL+h0+1):
        mm = m & (y <= hgt); LAVATGT[yi(y)] &= ~mm; SOLIDTGT[yi(y)] |= mm; AIRTGT[yi(y)] &= ~mm
    ISL.append(dict(가운데=[cx, POOL+h0+1, cz], 칸=int(m.sum()), 윗면Y=int(hgt[m].max()) if m.any() else None))
ST['바위섬'] = ISL
# ---------------------------------------------------------------- 칸 적용
nat = Q.cls(K)['NM']
NATSET = {'stone', 'andesite', 'diorite', 'granite', 'tuff', 'basalt', 'smooth_basalt', 'blackstone', 'deepslate', 'calcite', 'gravel', 'dirt', 'obsidian', 'magma_block',
          'polished_basalt', 'iron_ore', 'copper_ore', 'gold_ore', 'coal_ore', 'cobblestone'}
C = C_()
okchg = np.isin(C['NM'], list(NATSET)) | C['AIR'] | C['LAVA']   # 바꿔도 되는 지금 칸(자연 바위·공기·용암)
okchg[[i for i, k in enumerate(K) if 'iron_bars' in k]] = False
nbad = 0
for y in range(127, ymax+1):
    Y = yi(y); s = T[Y]; ok = okchg[s]
    nbad += int(((AIRTGT[Y] | SOLIDTGT[Y] | LAVATGT[Y]) & ~ok).sum())
    m = AIRTGT[Y] & ok & ~C['AIR'][s]; s[m] = AIR
    m = LAVATGT[Y] & ok; s[m] = LAVA_S
    m = SOLIDTGT[Y] & ok & ~C['SUP'][s]; s[m] = -1          # 자리표시(재질 나중)
ST['못바꾸는칸(인공)'] = nbad
# 재질: 새 고체 칸 → 윗면은 가장자리 턱 재질, 겉칸은 지층 재질, 속은 동굴 전 바위
T2 = np.where(T == -1, 0, T)
C = C_()
solid = ~(C['AIR'][T2] | C['LAVA'][T2]) | (T == -1)
for y in range(127, ymax+1):
    Y = yi(y); s = T[Y]; m = s == -1
    if not m.any(): continue
    up = ~solid[Y+1]
    side = np.zeros((NZ, NX), bool)
    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)): side |= np.roll(np.roll(~solid[Y], da, 0), db, 1)
    side |= ~solid[Y-1]
    a0 = A[Y]; anat = np.isin(C['NM'][a0], list(NATSET - {'polished_basalt'})) & ~C['AIR'][a0]
    isl = np.zeros((NZ, NX), bool)
    for it in ISL:
        cx, _, cz = it['가운데']; isl |= np.hypot(XX-cx, ZZ-cz) < 5
    top_mat = KERB
    sm = strata(y)
    islmat = np.where((XX*7+ZZ*3+y) % 5 < 3, gid('obsidian'), np.where(NK < 0, gid('basalt[axis=y]'), gid('blackstone')))   # 흑요석 주, 굳은 용암(현무암·흑암) 섞음
    v = np.where(up & ~isl, top_mat, np.where(side | up, sm, np.where(anat, a0, gid('basalt[axis=y]'))))
    v = np.where(isl, islmat, v)
    s[m] = v[m]
# 새로 드러난 옛 바위 겉칸(못 쪽 공기/용암에 맞닿음) → 지층 재질
C = C_()
nexp = 0
for y in range(127, ymax+1):
    Y = yi(y); s = T[Y]
    nowair = C['AIR'][s] | C['LAVA'][s]; wasair = C['AIR'][B[Y]] | C['LAVA'][B[Y]]
    newopen = nowair & ~wasair
    adj = np.zeros((NZ, NX), bool)
    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)): adj |= np.roll(np.roll(newopen, da, 0), db, 1)
    if y+1 < ymax+2: adj |= (C['AIR'][T[Y+1]] & ~C['AIR'][B[Y+1]])
    m = adj & (s == B[Y]) & np.isin(C['NM'][s], ['stone', 'andesite', 'diorite', 'granite', 'deepslate', 'gravel', 'dirt', 'cobblestone']) & anyz
    s[m] = strata(y)[m]; nexp += int(m.sum())
ST['새로드러난겉칸재질'] = nexp
# ---------------------------------------------------------------- 3) 폭포 4줄기
STREAMS = {'가 2×2': [(1066, 1100), (1067, 1100), (1066, 1101), (1067, 1101)], '나 1×2': [(1070, 1099), (1070, 1100)],
           '다 5칸': [(1073, 1102), (1074, 1102), (1072, 1103), (1073, 1103), (1074, 1103)], '라 1×2': [(1070, 1104), (1070, 1105)]}
keep = set(c for v in STREAMS.values() for c in v)
C = C_()
fz, fx = np.nonzero(fallm); nfill = 0; nclear = 0; ceil_info = []
yv = np.arange(NY)+Y0
# 폭포 밖 열의 천장 밑면(Y190↑ 고체 맨 아래) → 가장 가까운 폭포 밖 열 값을 씀
outer = ~fallm & ndi.binary_dilation(fallm, iterations=3)
cbo = np.full((NZ, NX), -1)
for a, b in zip(*np.nonzero(outer)):
    c2 = B[:, a, b]; so = np.nonzero(~C['AIR'][c2] & ~C['LAVA'][c2] & (yv > 190))[0]
    if len(so): cbo[a, b] = int(so.min())
_, (ia, ib) = ndi.distance_transform_edt(cbo < 0, return_indices=True)
for a, b in zip(fz, fx):
    if (b+X0, a+Z0) in keep: continue
    # 동굴 전 분화구 못 바닥(A의 Y200↑ 용암 맨 아래) — 그 위(분화구 못 안) 칸은 손대지 않음
    la = np.nonzero(C['LAVA'][A[:, a, b]] & (yv > 200))[0]; lb = int(la.min())
    oz_, ox_ = np.nonzero(cbo[a-5:a+6, b-5:b+6] >= 0); dd = np.hypot(oz_-5, ox_-5); vv = cbo[a-5:a+6, b-5:b+6][oz_, ox_]
    near = vv[dd <= max(3.5, dd.min()+1)]
    cbm = int(round(float(np.median(near))))       # 둘레 천장 밑면 가운값(외톨이 고드름 없게)
    ceil_info.append(cbm+Y0)
    for Y in range(yi(131), lb):
        if not C['LAVA'][T[Y, a, b]]: continue
        if Y >= cbm: T[Y, a, b] = gid('basalt[axis=y]') if (a+b+Y) % 3 else gid('blackstone'); nfill += 1
        else: T[Y, a, b] = AIR; nclear += 1
ST['폭포'] = dict(줄기={k: len(v) for k, v in STREAMS.items()}, 남긴열=len(keep), 메운열=int(fallm.sum())-len(keep), 메운칸=nfill, 비운칸=nclear,
                천장밑면Y=[min(ceil_info), max(ceil_info)])
log('설계 끝', ST['폭포'])
# ---------------------------------------------------------------- 남은 어두운 칸: 바닥 용암 틈(옛 설계 w4와 같은 방식, 둘레 4칸·밑 단단)
C = C_()
sl = (slice(78-Y0, 262-Y0), slice(815-Z0, 1450-Z0), slice(970-X0, 1185-X0)); oy, oz, ox = 78-Y0, 815-Z0, 970-X0
CR = []
for rd in range(8):
    C = C_(); Ts = T[sl]; As = A[sl]
    Lg = Q.light(Ts, C)
    a_ = C['AIR'][Ts] & ~C['AIR'][As]
    sp = np.zeros(Ts.shape, bool); bok = ~(C['AIR'][Ts] | C['LAVA'][Ts] | C['WATER'][Ts] | C['NONFULL'][Ts])
    sp[1:-1] = a_[1:-1] & C['AIR'][Ts][2:] & bok[:-2]
    dk_ = np.argwhere(sp & (Lg == 0))
    if not len(dk_): break
    done = []
    for y, z, x in dk_:
        if any(abs(y-q[0])+abs(z-q[1])+abs(x-q[2]) < 7 for q in done): continue
        best = None
        for r in range(0, 5):
            for dz in range(-r, r+1):
                for dx in range(-r, r+1):
                    if max(abs(dz), abs(dx)) != r: continue
                    for dy in (0, -1, 1):
                        Y, Z, X = y-1+dy, z+dz, x+dx       # 바닥 블록 자리
                        if not bok[Y, Z, X] or not C['AIR'][Ts[Y+1, Z, X]] or not bok[Y-1, Z, X]: continue
                        if not all(bok[Y, Z+a, X+b] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): continue
                        if not C['AIR'][Ts[Y+2, Z, X]]: continue
                        if (Z+oz, X+ox) and fallm[Z+oz, X+ox]: continue
                        best = (Y, Z, X); break
                    if best: break
                if best: break
            if best: break
        if best:
            Y, Z, X = best; T[Y+oy, Z+oz, X+ox] = LAVA_S; done.append((y, z, x)); CR.append([int(X+ox+X0), int(Y+oy+Y0), int(Z+oz+Z0)])
    if not done: break
ST['빛틈추가'] = CR
# ---------------------------------------------------------------- 남은 못 나오는 칸: 그 칸을 바위로 채워 한 칸씩 올림(반복)
FILL = []
for it in range(10):
    C = C_()
    r_, trap_, _ = Q.traps(A, T, K)
    log('못 나오는 칸', it, r_['못나오는칸'], r_['묶음'][:4])
    if r_['못나오는칸'] == 0: break
    for x, y, z in trap_:
        a, b = z-Z0, x-X0
        if np.isin(FEAT[a, b], [1, 5]): continue
        T[yi(y), a, b] = KERB[a, b]; FILL.append([x, y, z])
ST['못나오는칸_메움'] = dict(칸=len(FILL), 예=FILL[:30])
# ---------------------------------------------------------------- 저장·칸 목록
CHG = T != B
ys, zs, xs = np.nonzero(CHG)
cells = [dict(x=int(x+X0), y=int(y+Y0), z=int(z+Z0), 전=K[B[y, z, x]], 후=K[T[y, z, x]]) for y, z, x in zip(ys, zs, xs)]
regs = sorted({f'r.{(x+X0) >> 9}.{(z+Z0) >> 9}.mca' for x, z in set(zip(xs.tolist(), zs.tolist()))})
after = collections.Counter(C_()['NM'][T[CHG]].tolist()); before = collections.Counter(C_()['NM'][B[CHG]].tolist())
ST['수'] = dict(바꿀칸=len(cells), 리전=regs, Y범위=[int(ys.min()+Y0), int(ys.max()+Y0)], 전=dict(before.most_common()), 후=dict(after.most_common()))
log('수', ST['수'])
np.savez_compressed(HERE/'w보정_T.npz', T=T, origin=np.array([X0, Z0, Y0]), gap=gapm, cls=(cls_pool*1+cls_led*2+cls_kerb*3+cls_walk*4).astype(np.uint8))
json.dump(dict(keys=K), open(HERE/'w보정_T_표.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(cells, open(HERE/'w보정_칸목록.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
json.dump(ST, open(HERE/'w보정_설계수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
log('저장', len(cells))
