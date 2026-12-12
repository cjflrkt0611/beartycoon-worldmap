# 16-0 화산동굴2 설계(세계 쓰기 0).
# 출발 = 지금 정본(화산동굴/w보정_T.npz: 보정 쓰기 11,567칸 다시읽기 불일치 0 → 지금 정본과 같다고 봄)
# 1) 진입 굴 두 곳 넓히기(같은 중심선·같은 바닥 기울기, 폭·높이 약 2배, 방·좁은 목·옆 움푹·굽이 트임)
# 2) 고리 방 탐험 요소: 가 벽 속 오름 굴 → 높은 전망 굴(옛 관측 발판 흔적) / 나 굳은 용암 둑길 → 가운데 바위섬 / 다 숨은 결정 굴
# 3) 빛 0 칸 0(벽 발치 용암 틈·자수정 송이), 뜬 블록 0
# 출력: c2_F.npz(F=설계 뒤 상자), c2_표.json(keys), c2_수치.json, c2_상자.json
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
A = np.load(OLD/'w보정_판독.npz')['A']            # 동굴 쓰기 전
K = json.load(open(OLD/'w보정_T_표.json', encoding='utf8'))['keys']
IDX = {k: i for i, k in enumerate(K)}
def gid(key):
    if not key.startswith('minecraft:'): key = 'minecraft:'+key
    if key not in IDX: IDX[key] = len(K); K.append(key)
    return IDX[key]
FD = np.load(OLD/'w필드.npz'); ro = FD['ro'].astype(float); rp = FD['rp'].astype(float); fallm = FD['fallm']
FEAT = np.load(OLD/'w설계.npz')['FEAT']
NY, NZ, NX = T.shape
OX, OZ = 1070, 1102
ZZ, XX = np.mgrid[0:NZ, 0:NX]; ZZ = ZZ+Z0; XX = XX+X0
RR = np.hypot(XX-OX, ZZ-OZ)
def yi(y): return y-Y0
def zi(z): return z-Z0
def xi(x): return x-X0
AIR = gid('air'); LAVA_S = gid('lava[level=0]')
STONE = gid('stone'); TUFF = gid('tuff'); BAS = gid('basalt[axis=y]'); SBAS = gid('smooth_basalt'); BLK = gid('blackstone'); OBS = gid('obsidian')
PBAS = gid('polished_basalt[axis=y]'); MAG = gid('magma_block'); AMB = gid('amethyst_block'); CAL = gid('calcite')
def NMarr(): return np.array([k.split('[')[0].split(':')[-1] for k in K])
NM = NMarr()
isnat = np.isin(NM, list(NATURAL)) & ~np.isin(NM, ['lava', 'water'])
NAT0 = isnat[T]                         # 지금 자연 고체(팔 수 있는 칸)
C0 = Q.cls(K)
ISAIR0 = C0['AIR'][T]; ISLAVA0 = C0['LAVA'][T]; ISWATER0 = C0['WATER'][T]
F = T.copy()
ST = {}
rng = np.random.default_rng(20261212)
def sm2(sig, seed):
    f = ndi.gaussian_filter(np.random.default_rng(seed).standard_normal((NZ, NX)), sig); return f/(f.std()+1e-9)
def sm1(n, sig, seed):
    f = ndi.gaussian_filter1d(np.random.default_rng(seed).standard_normal(n), sig, mode='nearest'); return f/(f.std()+1e-9)
# 겉 높이(맨 위 비공기)
nonair = ~ISAIR0
gtop = NY-1-np.argmax(nonair[::-1], 0)+Y0
# 기존 굴 빛 틈(FEAT 7 열의 용암) = 새로 다시 놓을 것 → 메움 대상
yv3 = np.arange(NY)[:, None, None]+Y0
OLDGAP = ISLAVA0 & (FEAT == 7)[None] & (yv3 < 160)
ST['옛굴빛틈칸'] = int(OLDGAP.sum())
# 지킬 용암·물 둘레(새 공기 금지): 옛 굴 빛 틈 빼고 모든 용암·물에서 2칸
KEEPL = ndi.binary_dilation((ISLAVA0 & ~OLDGAP) | ISWATER0, structure=ndi.generate_binary_structure(3, 1), iterations=2)
log('준비', ST)
# 보호 2차원: 입구 벽감, 볼거리 ①–⑥ (+2칸)
PROT = np.zeros((NZ, NX), bool)
PROT[(ZZ < 834) & (XX > 1120) & (XX < 1165)] = True
PROT[(ZZ > 1428) & (XX > 985) & (XX < 1025)] = True
FEATP = ndi.binary_dilation(np.isin(FEAT, [1, 2, 3, 4, 5, 6]), iterations=2)
RING = RR < ro-1
# =====================================================================================================
# 1) 진입 굴 넓히기
# =====================================================================================================
CL = np.load(HERE/'c1_굴선.npz')
def tl(k): return {a: CL[f'{k}_{a}'] for a in ('x', 'z', 'y', 'L', 'nx', 'nz', 'w_old', 'h_old')}
N2 = sm2(2.2, 5); N5 = sm2(5.0, 6)     # 벽 거칠기(잔·큰)
NC = sm2(3.0, 9); NC7 = sm2(7.0, 10)   # 천장 높낮이
TUNINFO = {}
FB = {'북': 1.13, '남': 1.46}; HB = {'북': 0.35, '남': 0.5}
def tunnel_profile(k, t, nroom, seed):
    L = t['L']; n = len(L); Lt = L[-1]
    x, z = t['x'], t['z']
    ang = np.unwrap(np.arctan2(np.gradient(z), np.gradient(x)))
    kap = ndi.gaussian_filter1d(np.gradient(ang)/np.maximum(np.gradient(L), 1e-6), 8)
    # 방: 굽이(곡률 큰 곳) 중 서로 70칸↑ 떨어진 곳
    order = np.argsort(-np.abs(kap)); rooms = []
    for i in order:
        if L[i] < 45 or L[i] > Lt-30: continue
        if all(abs(L[i]-L[j]) > 70 for j in rooms): rooms.append(i)
        if len(rooms) >= nroom: break
    rooms.sort()
    # 좁은 목: 방 사이 가운데
    necks = [int(np.argmin(np.abs(L-(L[a]+L[b])/2))) for a, b in zip(rooms[:-1], rooms[1:])]
    if L[rooms[0]] > 90: necks.append(int(np.argmin(np.abs(L-L[rooms[0]]/2-15))))
    # 옆 움푹: 방·목에서 떨어진 곳, 25칸↑ 간격, 좌우 무작위
    r_ = np.random.default_rng(seed); alc = []
    for c in r_.permutation(np.arange(0, n, 6)):
        if L[c] < 30 or L[c] > Lt-20: continue
        if any(abs(L[c]-L[j]) < 22 for j in rooms) or any(abs(L[c]-L[j]) < 12 for j in necks): continue
        if all(abs(L[c]-L[j]) > 26 for j, _, _, _ in alc): alc.append((c, int(r_.choice([-1, 1])), 3.0+1.6*r_.random(), 2.6+1.2*r_.random()))
        if len(alc) >= (4 if k == '북' else 5): break
    f = FB[k]+0.2*sm1(n, 30, seed+1)        # 체크 28-1: 폭 약 1.8배로 덜 넓게
    for j in necks:
        g = np.exp(-0.5*((L-L[j])/6)**2); f = f*(1-g)+1.05*g
    e = np.clip((L-12)/20, 0, 1)                         # 들머리 20칸은 옛 크기에서 서서히
    Wl = t['w_old']*f; Wr = t['w_old']*f
    H = t['h_old']*(1.0+HB[k]*(1+0.25*sm1(n, 25, seed+2)))
    for j in necks:
        g = np.exp(-0.5*((L-L[j])/6)**2); H = H*(1-0.25*g)
    roominfo = []
    for j in rooms:
        g = np.exp(-0.5*((L-L[j])/9.5)**2); inner = np.sign(kap[j]) or 1.0   # +n 쪽이 안쪽(굽는 쪽)
        addin, addout = 4.5, 2.0
        if inner > 0: Wl = Wl+addin*g; Wr = Wr+addout*g
        else: Wr = Wr+addin*g; Wl = Wl+addout*g
        H = H+4.0*g
        roominfo.append(dict(L=round(float(L[j])), x=int(round(x[j])), y=int(t['y'][j])+1, z=int(round(z[j])), 굽는쪽='왼' if inner > 0 else '오른'))
    for c, s, amp, sg in alc:
        g = np.exp(-0.5*((L-L[c])/sg)**2)
        if s > 0: Wl = Wl+amp*g
        else: Wr = Wr+amp*g
        H = H+1.2*g
    Wl = t['w_old']+(Wl-t['w_old'])*e; Wr = t['w_old']+(Wr-t['w_old'])*e; H = t['h_old']+(H-t['h_old'])*e
    TUNINFO[k] = dict(방=roominfo, 좁은목=[dict(L=round(float(L[j])), x=int(round(x[j])), z=int(round(z[j]))) for j in necks],
                      옆움푹=[dict(L=round(float(L[c])), 쪽='왼' if s > 0 else '오른', 깊이=round(amp, 1)) for c, s, amp, sg in alc])
    return Wl, Wr, H
TFL = np.full((NZ, NX), -9999, int); TCE = np.full((NZ, NX), -9999, int); TBD = np.full((NZ, NX), 9.0); TWHO = np.zeros((NZ, NX), np.uint8)
for ti, (k, nroom, seed) in enumerate((('북', 2, 31), ('남', 3, 57))):
    t = tl(k); Wl, Wr, H = tunnel_profile(k, t, nroom, seed)
    for i in range(len(t['L'])):
        wl, wr, h = Wl[i], Wr[i], H[i]; Wc = (wl+wr)/2; sh = (wl-wr)/2
        cx = t['x'][i]+t['nx'][i]*sh; cz = t['z'][i]+t['nz'][i]*sh
        R = int(math.ceil(Wc+2)); a0, b0 = int(round(cz))-R-Z0, int(round(cx))-R-X0
        zs, xs = np.mgrid[a0:a0+2*R+1, b0:b0+2*R+1]
        d = np.hypot(xs+X0-cx, zs+Z0-cz)/Wc+0.12*N2[zs, xs]+0.10*N5[zs, xs]
        ok = d <= 1.0
        hc_ = np.round(h*(0.42+0.58*np.sqrt(np.clip(1-d*d, 0, 1)))+1.5*NC[zs, xs]+1.2*NC7[zs, xs]).astype(int)
        y0 = int(t['y'][i])
        zz_, xx_ = zs[ok], xs[ok]
        better = d[ok] < TBD[zz_, xx_]
        TFL[zz_[better], xx_[better]] = y0; TBD[zz_[better], xx_[better]] = d[ok][better]; TWHO[zz_, xx_] = ti+1
        TCE[zz_, xx_] = np.maximum(TCE[zz_, xx_], y0+hc_[ok])
DOM = (TFL > -9999) & ~PROT & ~RING & ~FEATP
# 옛 굴 열(바닥·천장): FEAT 7 열에서 지금 공기 구간
OLDT = (FEAT == 7) & ~RING & ~PROT
OFL = np.full((NZ, NX), -9999, int); OCE = np.full((NZ, NX), -9999, int)
for a, b in zip(*np.nonzero(OLDT)):
    y0 = TFL[a, b] if TFL[a, b] > -9999 else None
    col_air = ISAIR0[:, a, b] | ISLAVA0[:, a, b]
    if y0 is None: continue
    for yy in range(y0-4, y0+6):
        if col_air[yi(yy)+1] and not col_air[yi(yy)]:
            OFL[a, b] = yy; c = yi(yy)+1
            while col_air[c]: c += 1
            OCE[a, b] = c-1+Y0; break
# 바닥 맞추기(한 칸 단): 굴 밖 이웃(고리 방·입구 벽감) 실제 서는 높이를 고정값으로
SUP0 = C0['SUP'][T]; PASS0 = C0['PASS'][T]
def stand_floor_near(a, b, y0):
    for dy in (0, 1, -1, 2, -2, 3, -3, 4, -4):
        yy = y0+dy
        if SUP0[yi(yy), a, b] and PASS0[yi(yy)+1, a, b] and PASS0[yi(yy)+2, a, b]: return yy
    return None
FIX = np.full((NZ, NX), np.nan)
def relax(DOMm, FL):
    FL = FL.astype(float).copy()
    ring_nb = ndi.binary_dilation(DOMm, iterations=1) & ~DOMm
    for a, b in zip(*np.nonzero(ring_nb)):
        if not np.isnan(FIX[a, b]): continue
        nb = [FL[a+da, b+db] for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)) if DOMm[a+da, b+db]]
        if not nb: continue
        s = stand_floor_near(a, b, int(round(np.mean(nb))))
        FIX[a, b] = s if s is not None else np.nan
    for it in range(400):
        V = np.where(DOMm, FL, FIX)
        mx = np.full(FL.shape, -np.inf); mn = np.full(FL.shape, np.inf)
        for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            Vn = np.roll(np.roll(V, da, 0), db, 1)
            mx = np.where(np.isnan(Vn), mx, np.maximum(mx, Vn)); mn = np.where(np.isnan(Vn), mn, np.minimum(mn, Vn))
        hi = DOMm & (FL > mn+1); lo = DOMm & (FL < mx-1) & ~hi
        if not hi.any() and not lo.any(): break
        FL = np.where(hi, mn+1, FL); FL = np.where(lo, mx-1, FL)
    return FL.astype(int), it
FL = TFL.copy()
for rnd in range(4):
    CE = np.where(OLDT & DOM & (OCE > -9999), np.maximum(TCE, OCE), TCE)
    CE = np.minimum(CE, gtop-6)
    DOM = DOM & (CE-FL >= 3)
    FL, nit = relax(DOM, FL)
    CE = np.where(OLDT & DOM & (OCE > -9999), np.maximum(TCE, OCE), TCE); CE = np.minimum(CE, gtop-6)
    if (DOM & (CE-FL < 3)).sum() == 0: break
log('굴 바닥 맞춤', '돌림', rnd, '반복', nit, '굴 열', int(DOM.sum()))
TUNDOM = DOM.copy(); TUNFL = FL.copy(); TUNCE = CE.copy()
nblock = collections.Counter()
def carve_cell(yy, a, b, what):
    """자연 고체만 공기로. 지킬 용암 둘레·인공 블록은 건너뜀."""
    c = F[yi(yy), a, b]
    if c == AIR: return
    if KEEPL[yi(yy), a, b]: nblock['용암둘레라 안 팜'] += 1; return
    if NAT0[yi(yy), a, b] or OLDGAP[yi(yy), a, b] or c in (AIR,):
        F[yi(yy), a, b] = AIR
    elif not ISAIR0[yi(yy), a, b]:
        nblock['인공·기타라 안 팜:'+K[c]] += 1
def isL(c): return c >= 0 and K[c].startswith('minecraft:lava')
for a, b in zip(*np.nonzero(TUNDOM)):
    fl, ce = int(TUNFL[a, b]), int(TUNCE[a, b])
    for yy in range(fl-3, fl+1):                       # 바닥(옛 공기·옛 빛 틈이면 메움)
        c = F[yi(yy), a, b]
        if ISAIR0[yi(yy), a, b] or OLDGAP[yi(yy), a, b]: F[yi(yy), a, b] = STONE if yy < fl else (TUFF if N2[a, b] > 1.2 else STONE)
    for yy in range(fl+1, ce+1): carve_cell(yy, a, b, 'tun')
# 옛 빛 틈 중 새 굴 밖(벽감·고리 쪽)에 남은 것은 그대로
ST['굴 팜 막힘'] = dict(nblock)
log('굴 팜', dict(nblock))
# 방 벽 지층 무늬(B2) + 마그마 줄(벽 속, 밟을 수 없는 자리만)
CAVE_T = (F == AIR) & ~ISAIR0
nb_air = np.zeros(F.shape, bool)
for ax_, sh_ in ((1, 1), (1, -1), (2, 1), (2, -1)):
    nb_air |= np.roll(CAVE_T, sh_, ax_)
TDX = ndi.binary_dilation(TUNDOM, iterations=2)
WFACE = nb_air & NAT0 & (F != AIR) & TDX[None]  # 굴 벽 겉칸(옆으로 새 공기)
TFLX = ndi.grey_dilation(np.where(TUNDOM, TUNFL, -9999), size=5)
yy3 = np.arange(NY)[:, None, None]+Y0
roomw = np.zeros((NZ, NX))
for k, info in TUNINFO.items():
    for r_ in info['방']:
        roomw = np.maximum(roomw, np.exp(-0.5*(np.hypot(XX-r_['x'], ZZ-r_['z'])/11)**2))
BANDN = sm2(4, 77)
SM = np.array([BAS, BLK, SBAS, TUFF])
wy, wz, wx = np.nonzero(WFACE)
sel = (roomw[wz, wx] > 0.35) & (wy+Y0 > TFLX[wz, wx]+1)
wy, wz, wx = wy[sel], wz[sel], wx[sel]
band = np.sin(0.6*(wy+Y0)+0.08*((wx+X0)+0.6*(wz+Z0))+1.3*BANDN[wz, wx])
F[wy, wz, wx] = SM[np.digitize(band, [-0.6, 0.0, 0.55])]
ST['방 벽 지층 칸'] = int(len(wy))
# 마그마 줄: 굴 벽 겉칸 중 위 칸도 고체(밟을 수 없는 자리), 서는 높이+2 위, 띠 무늬로 드문드문
MN = sm2(1.6, 55)
wy, wz, wx = np.nonzero(WFACE)
ab = F[np.minimum(wy+1, NY-1), wz, wx]
be = F[np.maximum(wy-1, 0), wz, wx]
sel = (ab != AIR) & (be != AIR) & ~np.array([isL(c) for c in ab]) & (wy+Y0 >= TFLX[wz, wx]+2) & (wy+Y0 <= TFLX[wz, wx]+5) & (np.sin(0.9*(wy+Y0)+0.25*((wx+X0)-(wz+Z0))+2.0*MN[wz, wx]) > 0.85) & (MN[wz, wx] > 0.35) & (F[wy, wz, wx] != AIR)
F[wy[sel], wz[sel], wx[sel]] = MAG
ST['굴 벽 마그마'] = int(sel.sum())
RB = sm2(1.4, 88); nrub = 0
for a, b in zip(*np.nonzero(TUNDOM & (TBD > 0.66) & (RB > 0.75))):
    fl, ce = int(TUNFL[a, b]), int(TUNCE[a, b])
    if ce-fl < 5 or F[yi(fl+1), a, b] != AIR or F[yi(fl), a, b] == AIR: continue
    if any(TUNDOM[a+da, b+db] and TUNFL[a+da, b+db] < fl for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1))): continue
    F[yi(fl+1), a, b] = [STONE, TUFF, STONE, BAS][int(abs(RB[a, b])*3) % 4]; nrub += 1
ST['굴 바닥 돌무더기'] = nrub
log('굴 꾸밈', ST['방 벽 지층 칸'], ST['굴 벽 마그마'], nrub)
# =====================================================================================================
# 2) 탐험 요소(길 래스터: 점 목록 (x,z,바닥Y) → 열마다 바닥·천장, 한 높이)
# =====================================================================================================
def polar(th, r): return (OX+r*math.cos(math.radians(th)), OZ+r*math.sin(math.radians(th)))
def path_cols(pts, hw, step=0.25):
    pts = np.array(pts, float); seg = np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1])); s = np.concatenate([[0], np.cumsum(seg)])
    tt = np.arange(0, s[-1]+1e-6, step); x = np.interp(tt, s, pts[:, 0]); z = np.interp(tt, s, pts[:, 1]); y = np.interp(tt, s, pts[:, 2])
    hwv = hw(tt/s[-1]) if callable(hw) else np.full(len(tt), hw)
    best = {}; cover = {}
    for i in range(len(tt)):
        R = int(math.ceil(hwv[i]))+1
        for a in range(int(round(z[i]))-R, int(round(z[i]))+R+1):
            for b in range(int(round(x[i]))-R, int(round(x[i]))+R+1):
                d = math.hypot(b-x[i], a-z[i])
                if d <= hwv[i]:
                    k_ = (a-Z0, b-X0)
                    if k_ not in best or d < best[k_][0]: best[k_] = (d, int(round(y[i])), tt[i]/s[-1])
    return best, (x, z, y)
def relax_dict(cols, fixed=None, it=200):
    """열 사전 바닥을 이웃 1칸 차로(낮추기 우선)."""
    fl = {k: v[1] for k, v in cols.items()}
    for _ in range(it):
        ch = 0
        for (a, b), v in list(fl.items()):
            nb = [fl[(a+da, b+db)] for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (a+da, b+db) in fl]
            if fixed: nb += [fixed[(a+da, b+db)] for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (a+da, b+db) in fixed]
            if not nb: continue
            if v > min(nb)+1: fl[(a, b)] = min(nb)+1; ch += 1
            elif v < max(nb)-1: fl[(a, b)] = max(nb)-1; ch += 1
        if not ch: break
    return fl
ELEM = np.zeros((NZ, NX), np.uint8)     # 1 가 오름 굴, 2 나 둑길·섬, 3 다 결정 굴
CHESTS = []; RAILS = []
SUPMAT = [BAS, BAS, SBAS, BLK, PBAS, BAS]
# ---------------------------------------------------------------- 가: 기둥 계단 → 벽 속 오름 굴 → 높은 전망 굴
def ro_at(th, r=50):
    x, z = polar(th, r); return float(ro[int(round(z))-Z0, int(round(x))-X0])
def floor_at(x, z, yhint):
    a, b = int(round(z))-Z0, int(round(x))-X0
    s = stand_floor_near(a, b, yhint); return s
pA = []
for th in (-108, -113, -118, -123):
    r = ro_at(th)-4.5; x, z = polar(th, r); pA.append((x, z, None))
f0 = floor_at(pA[0][0], pA[0][1], 150)
pA[0] = (pA[0][0], pA[0][1], f0)
pA[1] = (pA[1][0], pA[1][1], f0+1.6); pA[2] = (pA[2][0], pA[2][1], f0+3.2); pA[3] = (pA[3][0], pA[3][1], f0+4.8)
x4, z4 = polar(-127, ro_at(-127)+1.5); pA.append((x4, z4, f0+6.5))
for th, r, dy in ((-133, 68, 9.5), (-142, 70, 13), (-150, 68, 16.5), (-155, 62, 19.5), (-155, 52, 23), (-152, 41, 26), (-150, 32, 27.5)):
    x, z = polar(th, r); pA.append((x, z, f0+dy))
yB = int(round(f0+27.5))
# 전망 발판(바깥으로 내민 곳): 굴 끝에서 같은 방향으로 6칸 더
xb, zb = polar(-150, 25.5); pA.append((xb, zb, yB))
ST['가 점'] = [[round(p[0], 1), round(p[1], 1), round(p[2], 1)] for p in pA]
colsA, lineA = path_cols(pA, lambda u: np.where(u < 0.17, 2.3, np.where(u > 0.93, 2.6, 1.7)))
flA = relax_dict(colsA)
# 방 안(아래가 방 공기) 칸 = 기둥으로 받침, 굴(바위 속) 칸 = 파냄
yA = np.array(list(flA.values()))
nA = collections.Counter()
Nn = sm2(1.0, 101)
for (a, b), fl in flA.items():
    u = colsA[(a, b)][2]
    ELEM[a, b] = 1
    # 바닥 아래: 공기면 기둥 재질로 받침(아래 단단한 칸까지)
    dep = 0
    while dep < 60 and F[yi(fl-dep), a, b] == AIR: dep += 1
    if dep > 8:          # 깊은 빈 곳 위(전망 발판): 두께 2 내민 판
        for yy in (fl, fl-1):
            if F[yi(yy), a, b] == AIR: F[yi(yy), a, b] = SUPMAT[int((a*7+b*13) % len(SUPMAT))]; nA['내민판'] += 1
    else:
        yy = fl
        while F[yi(yy), a, b] == AIR:
            F[yi(yy), a, b] = SUPMAT[int((a*7+b*13+yy//3) % len(SUPMAT))]; nA['받침'] += 1; yy -= 1
    # 바닥 위: 4칸(끝 전망 발판은 3칸) 공기
    h = 4 if u < 0.93 else 3
    h += 1 if Nn[a, b] > 1.0 else 0
    for yy in range(fl+1, fl+h+1):
        if F[yi(yy), a, b] != AIR:
            if NAT0[yi(yy), a, b] or F[yi(yy), a, b] in SUPMAT: F[yi(yy), a, b] = AIR; nA['팜'] += 1
            else: nA['안팜:'+K[F[yi(yy), a, b]]] += 1
# 가장자리 난간: 바깥(가 칸 아님) 이웃 열의 그 높이가 공기이고 그 아래로 3칸↑ 떨어지면
def drop_below(a, b, y):
    d = 0
    while d < 60 and (F[yi(y-d), a, b] == AIR): d += 1
    return d, isL(F[yi(y-d), a, b])
BARS = set(); KERBS = set()
for (a, b), fl in flA.items():
    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n_ = (a+da, b+db)
        if n_ in flA: continue
        if F[yi(fl+1), n_[0], n_[1]] != AIR: continue
        d, lav = drop_below(n_[0], n_[1], fl)
        if d >= 4 or lav:
            u = colsA[(a, b)][2]
            if u > 0.88 or lav or d >= 10: BARS.add((a, b))
            else: KERBS.add((a, b))
for a, b in KERBS:
    F[yi(flA[(a, b)]+1), a, b] = BLK if (a+b) % 3 else BAS
for a, b in BARS:
    F[yi(flA[(a, b)]+1), a, b] = -1; F[yi(flA[(a, b)]+2), a, b] = -1      # 쇠창살 2칸(나중에 이어짐 계산)
ST['가 난간'] = dict(돌턱=len(KERBS), 쇠창살열=len(BARS))
# 옛 관측 발판 흔적: 발판 바닥 일부를 금 간 흑암 벽돌, 모서리 담 조각 둘
PBB = gid('polished_blackstone_bricks'); CPBB = gid('cracked_polished_blackstone_bricks')
balc = [(a, b) for (a, b), v in colsA.items() if v[2] > 0.9 and (a, b) not in BARS]
bn = sm2(1.2, 303)
nru = 0
for a, b in balc:
    if bn[a, b] > -0.2: F[yi(flA[(a, b)]), a, b] = CPBB if bn[a, b] > 0.7 else PBB; nru += 1
# 담 조각: 발판 뒤쪽(굴 쪽) 가장자리 두 곳
edge_back = sorted([(a, b) for a, b in balc if colsA[(a, b)][2] < 0.95 and any((a+da, b+db) not in flA for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)))], key=lambda p: p[0]*1000+p[1])
WALLS = []
for p in edge_back[:1]+edge_back[-1:]:
    WALLS.append(p)
for a, b in WALLS:
    F[yi(flA[(a, b)]+1), a, b] = gid('polished_blackstone_brick_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]')
# 상자: 굴이 발판으로 나오기 직전 벽 쪽 칸
cand = sorted([(abs(colsA[(a, b)][2]-0.87), a, b) for (a, b) in flA if 0.82 < colsA[(a, b)][2] < 0.9 and (a, b) not in BARS and (a, b) not in WALLS
               and sum((a+da, b+db) in flA for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1))) == 3])
_, ca, cb = cand[0]
# 열린 쪽(굴 안쪽 이웃)을 봄
for da, db, fc in ((1, 0, 'south'), (-1, 0, 'north'), (0, 1, 'east'), (0, -1, 'west')):
    if (ca+da, cb+db) in flA and (ca-da, cb-db) not in flA: face = fc
CHESTS.append(dict(곳='가 높은 전망 굴(옛 관측 발판)', x=int(cb+X0), y=int(flA[(ca, cb)]+1), z=int(ca+Z0), 상태=f'chest[facing={face},type=single,waterlogged=false]',
                   Items=[('minecraft:spyglass', 1), ('minecraft:gold_nugget', 7), ('minecraft:cooked_porkchop', 3)]))
F[yi(flA[(ca, cb)]+1), ca, cb] = gid(CHESTS[-1]['상태'])
ST['가'] = dict(열=len(flA), 바닥Y=[int(yA.min()), int(yA.max())], 받침칸=nA['받침'], 내민판=nA['내민판'], 판칸=nA['팜'], 흔적칸=nru, 담조각=len(WALLS), 막힘={k: v for k, v in nA.items() if k.startswith('안팜')},
               발판바닥Y=yB, 전망발판가운데=[int(round(xb)), yB+1, int(round(zb))])
log('가', ST['가'])
# ---------------------------------------------------------------- 나: 굳은 용암 둑길 → 가운데 바위섬
FALLCOL = np.zeros((NZ, NX), bool)
fk = np.array(['level=8' in k for k in K])
FALLCOL = (fk[T] & (yv3 > 140) & (yv3 < 200)).any(0)
dfall = ndi.distance_transform_edt(~FALLCOL)
xs0, zs0 = 1090, 1119
fs0 = floor_at(xs0, zs0, 137)
isl_c = (1079.5, 1109.5)
pB = [(xs0, zs0, fs0), (1088, 1117.5, fs0-0.5), (1085.5, 1114.5, fs0-1.8), (1083.5, 1112.5, fs0-3.0), isl_c+(132,)]
radB = lambda u: 2.3+0.55*np.sin(u*9.0+1.0)+0.25*np.sin(u*23.0)
colsB, lineB = path_cols(pB, radB)
# 섬: 찌그러진 덩어리(반지름 3.6–5)
for a in range(int(isl_c[1])-7-Z0, int(isl_c[1])+8-Z0):
    for b in range(int(isl_c[0])-7-X0, int(isl_c[0])+8-X0):
        dx_, dz_ = b+X0-isl_c[0], a+Z0-isl_c[1]; th = math.atan2(dz_, dx_)
        rr = 4.3+0.8*math.sin(2*th+0.7)+0.5*math.sin(3*th+2.1)
        if math.hypot(dx_, dz_) <= rr and dfall[a, b] >= 3.0:
            if (a, b) not in colsB: colsB[(a, b)] = (math.hypot(dx_, dz_), 132, 1.0)
            else: colsB[(a, b)] = (0, 132, 1.0)
colsB = {k: v for k, v in colsB.items() if dfall[k] >= 3.0 and not FEATP[k] or (k in colsB and colsB[k][2] < 0.08)}
# 보정 때 만든 섬 조각(윗면 Y131–133)이 새 섬 옆에 남으면 갇히는 칸이 되므로 새 섬에 넣어 같은 높이로
for a in range(int(isl_c[1])-8-Z0, int(isl_c[1])+9-Z0):
    for b in range(int(isl_c[0])-8-X0, int(isl_c[0])+9-X0):
        if (a, b) in colsB: continue
        col = T[yi(126):yi(136), a, b]
        top = [yy for yy in range(126, 136) if not ISAIR0[yi(yy), a, b] and not ISLAVA0[yi(yy), a, b]]
        if top and max(top) >= 131 and ISLAVA0[yi(130), a, b] is not None and any(((a+da, b+db) in colsB) for da in (-2, -1, 0, 1, 2) for db in (-2, -1, 0, 1, 2)):
            colsB[(a, b)] = (5.0, 132, 1.0)
fixB = {}
for (a, b) in list(colsB):
    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n_ = (a+da, b+db)
        if n_ in colsB or n_ in fixB: continue
        s = stand_floor_near(n_[0], n_[1], colsB[(a, b)][1])
        if s is not None and s > 131: fixB[n_] = s
flB = relax_dict(colsB, fixB)
nB = collections.Counter()
BMAT_TOP = [SBAS, BLK, OBS, BAS]; bnn = sm2(1.3, 404)
for (a, b), fl in flB.items():
    ELEM[a, b] = 2
    yy = fl
    while yy >= 126:
        c = F[yi(yy), a, b]
        if c == AIR or isL(c):
            F[yi(yy), a, b] = (BMAT_TOP[int(abs(bnn[a, b])*2.2) % 4] if yy == fl else (OBS if (yy+a+b) % 5 else BLK)); nB['메움'] += 1
        elif yy < fl-1: break
        yy -= 1
    for yy in range(fl+1, fl+4):
        c = F[yi(yy), a, b]
        if c != AIR and NAT0[yi(yy), a, b]: F[yi(yy), a, b] = AIR; nB['팜'] += 1
# 섬 위 바위 무더기(동남쪽 반) + 그 안 작은 굴(상자 자리)
mound = []
for (a, b), fl in flB.items():
    dx_, dz_ = b+X0-isl_c[0], a+Z0-isl_c[1]; th = math.degrees(math.atan2(dz_, dx_))
    d = math.hypot(dx_, dz_)
    if colsB[(a, b)][2] >= 0.99 and -95 < th < 5 and d > 1.6:
        hgt = int(round(1+3.2*min(1, (d-1.6)/2.2)*(0.75+0.25*math.cos(math.radians(th+45)))))
        mound.append((a, b, hgt))
moundset = {(a, b) for a, b, _ in mound}
for a, b, hgt in mound:
    for yy in range(flB[(a, b)]+1, flB[(a, b)]+1+hgt):
        F[yi(yy), a, b] = [BAS, BLK, OBS, SBAS][(yy+2*a+b) % 4]
# 상자 굴: 무더기에서 섬 가운데에 가장 가까운 무더기 칸 하나를 비우고 상자(가운데 쪽을 봄)
mm = sorted(mound, key=lambda m: math.hypot(m[1]+X0-isl_c[0]-0.5, m[0]+Z0-isl_c[1]-0.5))
ca, cb, _ = next(m for m in mm if m[2] >= 2)
dx_, dz_ = isl_c[0]-(cb+X0), isl_c[1]-(ca+Z0)
face = ('east' if dx_ > 0 else 'west') if abs(dx_) >= abs(dz_) else ('south' if dz_ > 0 else 'north')
CHESTS.append(dict(곳='나 가운데 바위섬(무더기 밑)', x=int(cb+X0), y=int(flB[(ca, cb)]+1), z=int(ca+Z0), 상태=f'chest[facing={face},type=single,waterlogged=false]',
                   Items=[('minecraft:fire_charge', 3), ('minecraft:magma_cream', 2), ('minecraft:gold_ingot', 2)]))
F[yi(flB[(ca, cb)]+1), ca, cb] = gid(CHESTS[-1]['상태']); F[yi(flB[(ca, cb)]+2), ca, cb] = AIR
# 섬·둑길 가장자리 턱(용암 쪽): 걷는 칸이 아닌 가장자리 칸 위 1칸
KB = set()
for (a, b), fl in flB.items():
    if (a, b) in moundset: continue
    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n_ = (a+da, b+db)
        if n_ in flB or n_ in fixB: continue
        c = F[yi(fl), n_[0], n_[1]]
        if c == AIR or isL(c) or F[yi(fl-1), n_[0], n_[1]] == AIR or isL(F[yi(fl-1), n_[0], n_[1]]): KB.add((a, b)); break
for a, b in KB:
    if F[yi(flB[(a, b)]+1), a, b] == AIR: F[yi(flB[(a, b)]+1), a, b] = BLK if bnn[a, b] > 0 else BAS
ST['나'] = dict(열=len(flB), 바닥Y=[int(min(flB.values())), int(max(flB.values()))], 메움=nB['메움'], 팜=nB['팜'], 턱=len(KB), 무더기열=len(mound),
               폭포까지최소=round(float(min(dfall[k] for k in flB)), 1), 시작=[xs0, fs0+1, zs0])
log('나', ST['나'])
# ---------------------------------------------------------------- 다: 숨은 결정 굴(48° 벽)
rw = ro_at(47, 40)
xs, zs = polar(47, rw-2.0); fsC = floor_at(xs, zs, 139)
pC = [(xs, zs, fsC)]
for th, r, dy in ((48, rw+1.5, 0), (51, 45, 0.5), (55, 48.5, 1), (58, 52, 1.5)):
    x, z = polar(th, r); pC.append((x, z, fsC+dy))
colsC, lineC = path_cols(pC, lambda u: np.where(u < 0.35, 1.05, 1.45))
roomc = polar(59, 57.5); yC = int(round(fsC+1.5))
for a in range(int(roomc[1])-7-Z0, int(roomc[1])+8-Z0):
    for b in range(int(roomc[0])-7-X0, int(roomc[0])+8-X0):
        dx_, dz_ = b+X0-roomc[0], a+Z0-roomc[1]; th = math.atan2(dz_, dx_)
        u_ = dx_*0.53+dz_*0.85; v_ = -dx_*0.85+dz_*0.53
        if (u_/5.2)**2+(v_/3.9)**2 < 1+0.15*math.sin(3*th+0.4):
            colsC[(a, b)] = (0, yC, 1.0)
colsC = {k: v for k, v in colsC.items() if not RING[k]}
fixC = {}
for (a, b) in list(colsC):
    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n_ = (a+da, b+db)
        if n_ in colsC or not RING[n_]: continue
        s_ = stand_floor_near(n_[0], n_[1], colsC[(a, b)][1])
        if s_ is not None: fixC[n_] = s_
flC = relax_dict(colsC, fixC)
nC = collections.Counter()
for (a, b), fl in flC.items():
    ELEM[a, b] = 3
    u = colsC[(a, b)][2]
    if u >= 1.0:
        dx_, dz_ = b+X0-roomc[0], a+Z0-roomc[1]; u_ = dx_*0.53+dz_*0.85; v_ = -dx_*0.85+dz_*0.53
        dd = (u_/5.2)**2+(v_/3.9)**2; h = int(round(2+3.6*math.sqrt(max(0, 1-dd))))
        h = max(h, 3)
    else:
        h = 3 if u < 0.35 else 3+int(Nn[a, b] > 0.6)
    for yy in range(fl-2, fl+1):
        if F[yi(yy), a, b] == AIR: F[yi(yy), a, b] = STONE
    for yy in range(fl+1, fl+h+1):
        c = F[yi(yy), a, b]
        if c != AIR:
            if NAT0[yi(yy), a, b] and not KEEPL[yi(yy), a, b]: F[yi(yy), a, b] = AIR; nC['팜'] += 1
            else: nC['안팜'] += 1
# 결정 굴 벽: 방 둘레 겉칸 → 자수정 덩어리·방해석·마그마(밟는 바닥 제외), 송이는 벽·천장에
CAVEC = np.zeros(F.shape, bool)
for (a, b), fl in flC.items():
    CAVEC[yi(fl+1):yi(fl+8), a, b] = (F[yi(fl+1):yi(fl+8), a, b] == AIR)
shell = ndi.binary_dilation(CAVEC, structure=ndi.generate_binary_structure(3, 1)) & ~CAVEC & (F != AIR)
gz, gx = np.nonzero(ELEM == 3)
roomcells = {(a, b) for (a, b), v in colsC.items() if v[2] >= 1.0}
cn = sm2(1.0, 505)
namb = collections.Counter()
for y_, a, b in zip(*np.nonzero(shell)):
    if not NAT0[y_, a, b] or RING[a, b]: continue
    inroom = any((a+da, b+db) in roomcells for da in (-1, 0, 1) for db in (-1, 0, 1))
    isfloor = (a, b) in flC and y_+Y0 <= flC[(a, b)]
    if isfloor:
        if inroom and cn[a, b] > 1.1: F[y_, a, b] = CAL; namb['바닥방해석'] += 1
        continue
    if inroom:
        v = (cn[a, b]+0.4*math.sin(y_*1.7))
        F[y_, a, b] = AMB if v > -0.5 else (CAL if v > -1.3 else MAG); namb['방벽'] += 1
    else:
        if cn[a, b] > 1.0 and colsC.get((a, b), (0, 0, 0))[2] > 0.55: F[y_, a, b] = AMB; namb['굴벽'] += 1
# 송이(빛 5): 벽·천장 겉 자수정 덩어리 앞 공기 칸에, 방향 맞춰
CL_ = 'amethyst_cluster[facing={},waterlogged=false]'
ncl = 0; clpos = []
for y_, a, b in zip(*np.nonzero(CAVEC)):
    if F[y_, a, b] != AIR: continue
    fl = flC.get((a, b))
    if fl is None: continue
    yy = y_+Y0
    # 천장 송이: 위가 자수정 덩어리, 아래 2칸 이상 공기 위
    if F[y_+1, a, b] == AMB and yy >= fl+3 and rng.random() < 0.35:
        F[y_, a, b] = gid(CL_.format('down')); ncl += 1; clpos.append((b+X0, yy, a+Z0)); continue
    # 벽 송이: 옆이 자수정 덩어리이고 발밑이 아닌 높이(fl+2 이상), 방 안
    if yy >= fl+2 and (a, b) in roomcells:
        for da, db, fc in ((1, 0, 'north'), (-1, 0, 'south'), (0, 1, 'west'), (0, -1, 'east')):
            if F[y_, a+da, b+db] == AMB and (a+da, b+db) not in flC and rng.random() < 0.3:
                F[y_, a, b] = gid(CL_.format(fc)); ncl += 1; clpos.append((b+X0, yy, a+Z0)); break
# 굴 벽 송이(통로): 통로 칸 중 천장 쪽
for (a, b), fl in flC.items():
    if (a, b) in roomcells: continue
    yy = fl+3
    if F[yi(yy), a, b] == AIR and F[yi(yy+1), a, b] != AIR and rng.random() < 0.18:
        F[yi(yy+1), a, b] = AMB if NAT0[yi(yy+1), a, b] else F[yi(yy+1), a, b]
        if F[yi(yy+1), a, b] == AMB: F[yi(yy), a, b] = gid(CL_.format('down')); ncl += 1; clpos.append((b+X0, yy, a+Z0))
# 상자: 방 가장 안쪽(입구에서 가장 먼) 벽 옆
wallside = [p for p in roomcells if not all((p[0]+da, p[1]+db) in flC for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
ca, cb = max(wallside, key=lambda p: math.hypot(p[1]+X0-xs, p[0]+Z0-zs))
dx_, dz_ = xs-(cb+X0), zs-(ca+Z0)
face = ('east' if dx_ > 0 else 'west') if abs(dx_) >= abs(dz_) else ('south' if dz_ > 0 else 'north')
CHESTS.append(dict(곳='다 숨은 결정 굴(안쪽 벽)', x=int(cb+X0), y=int(flC[(ca, cb)]+1), z=int(ca+Z0), 상태=f'chest[facing={face},type=single,waterlogged=false]',
                   Items=[('minecraft:amethyst_shard', 6), ('minecraft:copper_ingot', 4), ('minecraft:glow_berries', 4)]))
F[yi(flC[(ca, cb)]+1), ca, cb] = gid(CHESTS[-1]['상태'])
ST['다'] = dict(열=len(flC), 방열=len(roomcells), 바닥Y=[int(min(flC.values())), int(max(flC.values()))], 팜=nC['팜'], 안팜=nC['안팜'], 벽=dict(namb), 송이=ncl,
               들머리=[int(round(xs)), fsC+1, int(round(zs))])
log('다', ST['다'])
# 체크 28-4(12/12 사용자): 상자 없이 볼거리만 → 상자 칸(나는 위 틈 칸까지)을 옆 벽 재질로 채움
NOCHEST = True
CHFILL = []
if NOCHEST:
    for c in CHESTS:
        a, b, y_ = c['z']-Z0, c['x']-X0, yi(c['y'])
        cells_ = [y_] + ([y_+1] if c['곳'].startswith('나') and F[y_+1, a, b] == AIR else [])
        for yy in cells_:
            nb = collections.Counter()
            for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                v = int(F[yy, a+da, b+db])
                nm = K[v].split('[')[0].split(':')[-1] if v >= 0 else 'iron_bars'
                if nm not in ('air', 'cave_air', 'lava', 'chest', 'amethyst_cluster', 'iron_bars', 'polished_blackstone_brick_wall'): nb[v] += 1
            fillv = nb.most_common(1)[0][0] if nb else BLK
            F[yy, a, b] = fillv; CHFILL.append([int(c['x']), int(yy+Y0), int(c['z']), K[fillv]])
    ST['상자'] = '없음(체크 28-4), 자리 채움: ' + json.dumps(CHFILL, ensure_ascii=False)
    log('상자 자리 채움', CHFILL)
# =====================================================================================================
# 쇠창살 이어짐 상태
# =====================================================================================================
NM = NMarr()
for y_, a, b in zip(*np.nonzero(F == -1)):
    con = {}
    for nm_, da, db in (('north', -1, 0), ('south', 1, 0), ('west', 0, -1), ('east', 0, 1)):
        c = F[y_, a+da, b+db]
        con[nm_] = 'true' if (c == -1 or (c >= 0 and K[c].split('[')[0].split(':')[-1] not in ('air', 'cave_air', 'lava', 'chest', 'amethyst_cluster'))) else 'false'
    F[y_, a, b] = gid('iron_bars[east=%s,north=%s,south=%s,waterlogged=false,west=%s]' % (con['east'], con['north'], con['south'], con['west']))
NM = NMarr()
ST['굴정보'] = TUNINFO
np.savez_compressed(HERE/'c2_F_중간.npz', F=F, ELEM=ELEM, TUNDOM=TUNDOM, TUNFL=TUNFL, TUNCE=TUNCE, origin=np.array([X0, Z0, Y0]))
json.dump(dict(keys=K), open(HERE/'c2_표.json', 'w', encoding='utf8'), ensure_ascii=False)
KERBTOP = [[int(b+X0), int(flA[(a, b)]+2), int(a+Z0)] for a, b in KERBS]+[[int(b+X0), int(flB[(a, b)]+2), int(a+Z0)] for a, b in KB]
json.dump(dict(ST=ST, 턱위=KERBTOP, 상자=CHESTS, 송이=clpos[:200], 가선=[[round(float(v), 1) for v in p] for p in zip(*lineA)][::8],
               나선=[[round(float(v), 1) for v in p] for p in zip(*lineB)][::8], 다선=[[round(float(v), 1) for v in p] for p in zip(*lineC)][::8]),
          open(HERE/'c2_수치_중간.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
log('중간 저장')
