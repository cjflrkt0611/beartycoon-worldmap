"""04-1E 설계: 고원① 열린 수직 홀형 폭포 동굴을 04-1B 설계(04-1B_설계_동굴1.py) 그대로 '가로 2배'로 다시 만든다. 월드 쓰기 없음.
- 시작: 백업/04-1E(= 04-1B 적용 상태) → 옛 동굴(04-1B 편집 칸, 복구 tag 9 제외) 메움 → 새 동굴
- 배율: 가로(평면 반지름·선반·굴 폭) SC=2, 좌표는 옛 홀 중심 (4415,1960) 기준 SC배 + 새 중심 (4407,1960)(W 위성 부지에서 떨어뜨리려고 서쪽 8칸)
- 세로: 홀은 이미 바닥(Y73)부터 정상 아래(Y213)까지라 1배. 단 수면 Y는 04-1B 그대로(P1 77 P2 101 P3 126 P4 154 P5 187 P6 206)
- 껍질 잠금: 같은 높이 단면 바깥 공기까지 수평 8칸(+0–2 노이즈), 정상 지면까지 5칸, W 위성 부지(+2칸, 지면−12 위), 길·인공 블록, X≥4608(r.9.3)
  여는 곳만 풀어 줌: 입구 M1, 채광창 W1, 정상 균열, S6 사다리 출구
출력: Editing/04-1E_편집_동굴1.npz, Editing/04-1E_동굴1_meta.json, Editing/04-1E_동굴1_carved.npy, QA/04-1E_설계_동굴1.json
실행: python -I Source/04-1E_설계_동굴1.py"""
import sys, json, time, math
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41e import *

t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
SEED = 41101
SC = 2.0
C0 = (4415, 1960); C1 = (4407, 1960)
def T(x, z): return (C1[0]+SC*(x-C0[0]), C1[1]+SC*(z-C0[1]))
def Ti(x, z): a, c = T(x, z); return int(round(a)), int(round(c))
SITE = (4465, 1920, 4513, 1968)
b = Box('동굴1', 4268, 1852, 4540, 2064, 64, 236, src=BKE)
OUT = dict(배율=SC, 중심=dict(옛=C0, 새=C1), 변경점=[])

# ================================================================ 옛 동굴 메움
OUT['옛동굴메움'], oldm = fill_old_cave(b, '동굴1', SEED+900)
log('옛 동굴 메움', OUT['옛동굴메움'])
cv = Cave(b, SEED)
P = props()
gorig = ground(b)
lockS, dcl, _g = shell(b, cliff=8.0, roof=5.0, seed=SEED)
Yg, Zg, Xg = b.grids()
site = np.zeros((b.nz, b.nx), bool)
site[SITE[1]-2-b.z0:SITE[3]+3-b.z0, SITE[0]-2-b.x0:SITE[2]+3-b.x0] = True
lock_site = site[None] & (Yg >= gorig[None]-12)
prot = protect_mask(b)
LOCK0 = lockS | lock_site | prot | (Xg >= 4608)
b.lock |= LOCK0
OUT['잠금'] = dict(껍질=int(lockS.sum()), 부지=int(lock_site.sum()), 길인공=int(prot.sum()))

def unlock(m3):
    b.lock &= ~(m3 & ~prot & ~lock_site)

# ================================================================ 홀
def smooth(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
Yf = b.Y.astype(float)
s_ = smooth((Yf-150)/55)
CX = C1[0]+SC*5*s_; CZ = C1[1]-SC*2*s_
YN = 190
RX = np.where(Yf <= YN, 27+1.5*np.sin(Yf/23), 27+1.5*np.sin(YN/23)+(18-27-1.5*np.sin(YN/23))*np.clip((Yf-YN)/(203-YN), 0, 1))
RZ = np.where(Yf <= YN, 21+1.2*np.cos(Yf/19), 21+1.2*np.cos(YN/19)+(14-21-1.2*np.cos(YN/19))*np.clip((Yf-YN)/(203-YN), 0, 1))
dome = np.sqrt(np.clip(1-((Yf-203)/9.5)**2, 0, 1))
RX = np.where(Yf > 203, 18*dome, RX)*SC; RZ = np.where(Yf > 203, 14*dome, RZ)*SC
cxv, czv = CX[:, None, None], CZ[:, None, None]
k = 1+0.09*noise3(b.X, b.Y, b.Z, 68, SEED+8, sy=50)+0.13*noise3(b.X, b.Y, b.Z, 32, SEED+1, sy=26)+0.065*noise3(b.X, b.Y, b.Z, 10, SEED+2, sy=22)+0.03*noise3(b.X, b.Y, b.Z, 3.0, SEED+3)
bul = noise3(b.X, b.Y, b.Z, 18, SEED+4, sy=13)
k = k-0.12*np.clip((bul-0.45)/0.3, 0, 1)
rr = np.hypot((Xg-cxv)/np.maximum(RX[:, None, None], 0.5), (Zg-czv)/np.maximum(RZ[:, None, None], 0.5))/k
hall0 = (rr <= 1) & (Yg >= 73) & (Yg <= 213) & (RX[:, None, None] > 0.5)
# S3 벽 속 굴 자리: 남서(θ≈240) Y≈141 둘레는 절벽까지 18칸을 더 남김(각도·높이로 부드럽게 줄어듦)
thh = np.degrees(np.arctan2(Xg-cxv, -(Zg-czv))) % 360
w_ang = np.clip(1-np.abs(((thh-238+180) % 360)-180)/70, 0, 1)**0.5
w_y = np.clip(1-np.abs(Yg-141)/24, 0, 1)**0.6
s3keep = dcl < 8+18*w_ang*w_y+1.0+1.0*noise3(b.X, b.Y, b.Z, 7, SEED+9, sy=9)
hall = hall0 & ~b.lock & ~s3keep
OUT['S3자리_홀남김'] = int((hall0 & ~b.lock & s3keep).sum())
cv.carve(hall)
OUT['홀_공기'] = int(hall.sum()); OUT['홀_껍질로잘림'] = int((hall0 & ~hall).sum())
log('홀', int(hall.sum()), '잘림', int((hall0 & ~hall).sum()))

# P1 바닥 웅덩이(수면 77, 깊이 5) + 마른 둘레 바닥(서는 높이 78)
iy76 = 76-b.y0
rr76 = rr[iy76]
p1 = (rr76 <= 0.84+0.05*noise2(b.X, b.Z, 14, SEED+5)) & hall[iy76]
ring = hall[iy76] & ~p1
for y in range(73, 78):
    iy = y-b.y0
    b.V[iy][ring] = ST['stone']; b.tag[iy][ring] = 6
cv.pool(p1, 77, depth=5, light_rate=0.06)

# 천장 균열: 중심 T(4420,1958), 36×12, 지그재그
CRX, CRZ = T(4420, 1958)
zig = 2.0*np.sin((b.X-CRX)/5.2)[None, :]+1.6*noise2(b.X, b.Z, 8, SEED+6)
crack2 = (((b.X[None, :]-CRX)/18.0)**2+((b.Z[:, None]-CRZ-zig)/6.4)**2) <= 1
unlock(crack2[None] & (Yg >= 195))
for y in range(200, b.y1):
    iy = y-b.y0
    m = crack2 & ~P['water'][b.V[iy]]
    b.V[iy][m] = ST['cave_air'] if y < 214 else AIR; b.tag[iy][m] = 1; cv.carved[iy] |= m
# 균열 낙하 받이: 균열(+3칸) 아래는 모두 P1 웅덩이(깊이 5)
extra1 = nd.binary_dilation(crack2, iterations=3) & hall[iy76] & ~p1
cv.pool(extra1, 77, depth=5, light_rate=0.06); p1 = p1 | extra1; ring = ring & ~extra1
OUT['균열받이_웅덩이추가'] = int(extra1.sum())
fallcol = nd.binary_dilation(crack2, iterations=4) | (noise2(b.X, b.Z, 6, SEED+7) > 0.6) & nd.binary_dilation(crack2, iterations=6)
cv.nopath |= fallcol
OUT['균열'] = dict(중심=(CRX, CRZ), 크기='36×12', 낙하기둥_발자국=int(fallcol.sum()), 정상부지까지=int(SITE[0]-(CRX+18)))
cv.marks.append(('구멍', int(CRX), 217, int(CRZ), '천장 균열(정상 Y216, 36×12): 뛰어들면 P1 웅덩이(깊이 5)로 약 139칸 낙하 — 한 방향 지름길'))

# ================================================================ 단 2D 설계
def slice_info(ys):
    iy = ys-b.y0
    air2 = hall[iy].copy()
    dw = nd.distance_transform_edt(air2)
    cx, cz = CX[iy], CZ[iy]
    th = np.degrees(np.arctan2(b.X[None, :]-cx, -(b.Z[:, None]-cz))) % 360
    # 부채꼴 경계가 곧은 방사선이 되지 않게 각도를 굽힘(±14°, 거리마다 다르게)
    th = (th+10*noise2(b.X, b.Z, 14, SEED+ys)+5*noise2(b.X, b.Z, 5, SEED+ys+1)) % 360
    return air2, dw, th, (cx, cz)
def insec(th, a0, a1): return ((th-a0) % 360) <= ((a1-a0) % 360)
def secpos(th, a0, a1): return np.minimum((th-a0) % 360, (a1-th) % 360)

TIERS = [dict(n='P2', ys=101, a0=32, a1=115, d=13), dict(n='P3', ys=126, a0=100, a1=195, d=13),
         dict(n='P4', ys=154, a0=180, a1=285, d=13), dict(n='P5', ys=187, a0=255, a1=350, d=12)]
FALLS = {'P2': 60, 'P3': 108, 'P4': 188, 'P5': 270}
T_ = {t['n']: t for t in TIERS}
for t in TIERS:
    air2, dw, th, c = slice_info(t['ys'])
    sp = secpos(th, t['a0'], t['a1'])
    inside = insec(th, t['a0'], t['a1'])
    prof = SC*(5+(t['d']-5)*np.clip(sp/22, 0, 1)**0.6)
    prof = prof*(1+0.18*noise2(b.X, b.Z, 26, SEED+11+t['ys']))
    t.update(air2=air2, dw=dw, th=th, c=c, prof=prof, inside=inside)

t5 = T_['P5']
iy5 = t5['ys']-b.y0
zc = Ti(0, 1959)[1]
row = t5['air2'][zc-b.z0]
xw5 = b.x0+int(np.argmax(row))
X_RIM5 = xw5+int(6*SC)
COLZ = tuple(range(zc-1, zc+3))            # 기포 기둥 4칸(04-1B 2칸의 2배)
CURZ = range(zc-7, zc+7)                   # 커튼 14칸(7칸의 2배)
log('P5 서벽', xw5, 'rim', X_RIM5)

def need_depth(t_low, cells):
    dws = [t_low['dw'][z-b.z0, x-b.x0] for (x, z) in cells]
    return max(dws)+4.0 if dws else 0

def build_mask(t, boost=None):
    dw, th = t['dw'], t['th']
    prof = t['prof'].copy()
    if boost:
        for (ang, dneed, spread) in boost:
            near = np.clip(1-np.abs(((th-ang+180) % 360)-180)/spread, 0, 1)
            prof = np.maximum(prof, dneed*near**0.5*(t['inside']))
    m = t['air2'] & t['inside'] & (dw <= prof) & ~cv.nopath
    lab, n = nd.label(m)
    if n > 1:
        sz = nd.sum(m, lab, range(1, n+1)); m = lab == (1+int(np.argmax(sz)))
    t['prof2'] = prof
    return m

m5 = build_mask(t5)
for z in range(zc-10, zc+11):
    iz = z-b.z0
    m5[iz, X_RIM5-b.x0+1:] &= False
    m5[iz, xw5-b.x0:X_RIM5-b.x0+1] = True
t5['m'] = m5
lips = {'P5': [(X_RIM5+1, z) for z in CURZ]}
FORCE = {n_: (np.zeros((b.nz, b.nx), bool), np.zeros((b.nz, b.nx), bool)) for n_ in ('P2', 'P3', 'P4', 'P5')}
def force_under(n_low, cells, rpool=1.6*SC, rmask=3.2*SC):
    fm, fp = FORCE[n_low]
    for (x, z) in cells:
        d = np.hypot(b.X[None, :]-x, b.Z[:, None]-z)
        fm |= d <= rmask; fp |= d <= rpool
# P6 샘 방 넘침(미리) → P5 웅덩이 강제
ys6 = 206; rc = Ti(4409, 1941)
X6SPLIT = Ti(4411, 0)[0]
rn6 = noise3(b.X, [float(ys6)], b.Z, 10, SEED+41)[0]
fl6_pre = np.hypot((b.X[None, :]-rc[0])/(7.5*SC), (b.Z[:, None]-rc[1])/(5.5*SC))*(1+0.18*rn6) <= 1
pool6_pre = fl6_pre & (b.X[None, :] >= X6SPLIT)
zz6, xx6 = np.nonzero(pool6_pre)
LIP6 = [(int(x+b.x0), int(zz6.max()+b.z0)+1) for x in xx6[zz6 == zz6.max()]][:8]
force_under('P5', LIP6, rmask=3.6*SC)
t4 = T_['P4']
fm, fp = FORCE['P4']
_n = noise2(b.X, b.Z, 8, SEED+61)
fm |= np.hypot((b.X[None, :]-(X_RIM5-0.5))/(6.5*SC), (b.Z[:, None]-zc+0.5)/(7.0*SC))*(1+0.15*_n) <= 1
fp |= np.hypot((b.X[None, :]-(X_RIM5-0.5))/(4.8*SC), (b.Z[:, None]-zc+0.5)/(5.4*SC))*(1+0.10*_n) <= 1
t4['m'] = build_mask(t4) | fm & t4['air2']
t5['m'] = t5['m'] | FORCE['P5'][0] & t5['air2']
log('P5 lip6', LIP6)

def rim_and_lip(t, ang, width):
    m = t['m']; th = t['th']; dw = t['dw']
    edge = m & ~nd.binary_erosion(m, structure=np.ones((3, 3)))
    outer = edge & (dw >= 0.6*t['prof2'])
    dang = np.abs(((th-ang+180) % 360)-180)
    zz, xx = np.nonzero(outer)
    o = np.argsort(dang[zz, xx])
    cx, cz = t['c']
    sel = []
    for i in o[:max(width*3, 12)]:
        sel.append((int(xx[i]+b.x0), int(zz[i]+b.z0)))
        if len(sel) >= width: break
    lipc = []
    for (x, z) in sel:
        vx, vz = cx-x, cz-z; nrm = math.hypot(vx, vz)
        lx, lz = int(round(x+vx/nrm)), int(round(z+vz/nrm))
        if not m[lz-b.z0, lx-b.x0]: lipc.append((lx, lz))
    return sel, sorted(set(lipc))

W_FALL = int(5*SC)
rim4, lips['P4'] = rim_and_lip(t4, FALLS['P4'], W_FALL)
t3 = T_['P3']
force_under('P3', lips['P4'])
t3['m'] = build_mask(t3, boost=[(FALLS['P4'], need_depth(t3, lips['P4']), 18)]) | FORCE['P3'][0] & t3['air2']
rim3, lips['P3'] = rim_and_lip(t3, FALLS['P3'], W_FALL)
t2 = T_['P2']
force_under('P2', lips['P3'])
t2['m'] = build_mask(t2, boost=[(FALLS['P3'], need_depth(t2, lips['P3']), 18)]) | FORCE['P2'][0] & t2['air2']
rim2, lips['P2'] = rim_and_lip(t2, FALLS['P2'], W_FALL)
for n_ in ('P2', 'P3', 'P4', 'P5'):
    T_[n_]['m'] &= ~cv.nopath | FORCE[n_][0]
rims = {'P4': rim4, 'P3': rim3, 'P2': rim2, 'P5': [(X_RIM5, z) for z in CURZ]}
for n_ in ('P2', 'P3', 'P4', 'P5'):
    OUT.setdefault('단', {})[n_] = dict(수면Y=T_[n_]['ys'], 선반칸=int(T_[n_]['m'].sum()), 넘침칸=lips[n_])

# ================================================================ 단 짓기
walk_top = np.full((b.nz, b.nx), -999)
walk_top[ring] = 78
def build_tier(t):
    m = t['m']; ys = t['ys']; dw = t['dw']; prof = t['prof2']
    wv = SC*(4+3*(0.5+0.5*noise2(b.X, b.Z, 18, SEED+31+ys)))
    poolm = m & (dw > wv+0.5) & (dw <= prof-3.0)
    poolm = nd.binary_opening(poolm, iterations=2)
    poolm |= FORCE[t['n']][1] & nd.binary_erosion(m, iterations=1)
    walkm = m & ~poolm
    under = ys-5-0.8*np.clip(prof-dw, 0, None)+2.5*noise2(b.X, b.Z, 10, SEED+33+ys)
    under = np.maximum(under, walk_top+6)
    zz, xx = np.nonzero(m)
    for z, x in zip(zz, xx):
        u = int(math.floor(under[z, x]))
        for y in range(u, ys+1):
            iy = y-b.y0
            if b.lock[iy, z, x] and not hall[iy, z, x]: continue
            if P['water'][b.V[iy, z, x]]: continue
            b.V[iy, z, x] = ST['stone']; b.tag[iy, z, x] = 6
    cv.pool(poolm, ys, depth=3, light_rate=0.10)
    for z, x in zip(*np.nonzero(walkm)):
        cv.walk.append((int(x+b.x0), ys+1, int(z+b.z0), t['n']))
    walk_top[walkm] = np.maximum(walk_top[walkm], ys+1)
    t['pool'] = poolm; t['walkm'] = walkm
    return poolm, walkm

def wall_path(a0, a1, h0, h1, dw_c=3.0, step=2.0):
    pts = []
    tot = (a1-a0) % 360
    for i in range(0, int(tot/step)+1):
        ang = (a0+i*step) % 360
        frac = i*step/tot
        h = h0+(h1-h0)*frac
        iy = int(math.floor(h))-b.y0
        cx, cz = CX[iy], CZ[iy]
        air2 = hall[iy]
        thr = math.radians(ang)
        rr_ = 1.0
        while rr_ < 120:
            x = cx+rr_*math.sin(thr); z = cz-rr_*math.cos(thr)
            ix, iz = int(math.floor(x))-b.x0, int(math.floor(z))-b.z0
            if not (0 <= ix < b.nx and 0 <= iz < b.nz) or not air2[iz, ix]: break
            rr_ += 0.5
        r_c = rr_-dw_c
        pts.append((cx+r_c*math.sin(thr), cz-r_c*math.cos(thr), h))
    return pts

s1_pts = wall_path(272, 22, 78.0, 91.0, dw_c=3.2*SC, step=1.0)
L1 = sum(math.dist(a[:2], c[:2]) for a, c in zip(s1_pts[:-1], s1_pts[1:]))
f1 = cv.shelf(s1_pts, width=(4*SC, 6.5*SC), name='S1 선반', clear=6)
for (x, z), H in f1.items(): walk_top[z-b.z0, x-b.x0] = max(walk_top[z-b.z0, x-b.x0], int(H))
OUT['S1'] = dict(길이=round(L1, 1), 오름=13, 기울기=f'1:{L1/13:.2f}')
log('S1', OUT['S1'])
pools = {}
for n_ in ('P2', 'P3', 'P4', 'P5'):
    pools[n_] = build_tier(T_[n_])
    log(n_, '선반', int(T_[n_]['m'].sum()), '웅덩이', int(pools[n_][0].sum()))

# ---------------------------------------------------------------- F4 바위 기둥 + 기포 기둥 4칸
ys4, ys5 = T_['P4']['ys'], T_['P5']['ys']
pn = noise3(np.arange(X_RIM5-15, X_RIM5+2), np.arange(ys4-2, ys5-1), np.arange(zc-15, zc+17), 5.0, SEED+71, sy=4.0)
for y in range(ys4-2, ys5-2):
    t_ = (y-(ys4-2))/max(1, (ys5-2)-(ys4-2))
    flare = 1.0+0.9*max(0.0, 0.25-t_)/0.25+0.7*max(0.0, t_-0.8)/0.2
    cxp = X_RIM5-2.8+1.2*math.sin(y/7.0); czp = zc+0.5+1.6*math.sin(y/9.0+1.3)
    for z in range(zc-14, zc+16):
        for x in range(X_RIM5-13, X_RIM5+1):
            nv_ = pn[y-(ys4-2), z-(zc-15), x-(X_RIM5-15)]
            r_ = math.hypot((x-cxp)/(2.3*SC*flare), (z-czp)/(3.3*SC*flare))*(1+0.28*nv_)
            core_ = (x == X_RIM5-1 and zc-2 <= z <= zc+3) or (x == X_RIM5 and z in (zc-2, zc+3))
            if r_ <= 1.0 or core_:
                if x == X_RIM5 and z in COLZ: continue
                b.put(x, y, z, ST['stone'] if (x+y+z) % 5 else ST['mcobble'], tag=6, force=True); b.lock[y-b.y0, z-b.z0, x-b.x0] = True
for z in CURZ:
    for x in range(X_RIM5-4, X_RIM5+1):
        b.lock[ys5-b.y0, z-b.z0, x-b.x0] = False
        for y in range(ys5-2, ys5+1): b.put(x, y, z, ST['src'], tag=2, force=True)
        b.put(x, ys5-3, z, ST['stone'], tag=2, force=True)
cv.bubble([(X_RIM5, z) for z in COLZ], ys4-3, ys5)
cv.marks.append(('기포', X_RIM5, ys4, zc, f'F4 커튼 속 기포 기둥 4칸: P4 웅덩이(Y{ys4}) 기둥 앞쪽으로 헤엄쳐 들어가면 P5(Y{ys5})로 솟음'))

# ---------------------------------------------------------------- 폭포
falls = {}
falls['F4 P5→P4'] = cv.fall(lips['P5'], ys5)
for n_, fname, low in (('P4', 'F3 P4→P3', 'P3'), ('P3', 'F2 P3→P2', 'P2'), ('P2', 'F1 P2→P1', 'P1')):
    t = T_[n_]; ys = t['ys']
    pm = t['pool']
    for (x, z) in rims[n_]:
        zz, xx = np.nonzero(pm)
        if len(zz) == 0: continue
        j = int(np.argmin((xx+b.x0-x)**2+(zz+b.z0-z)**2))
        px, pz = int(xx[j]+b.x0), int(zz[j]+b.z0)
        nstep = max(abs(px-x), abs(pz-z))
        for s in range(nstep+1):
            qx = int(round(x+(px-x)*s/max(nstep, 1))); qz = int(round(z+(pz-z)*s/max(nstep, 1)))
            for y in range(ys-2, ys+1): b.put(qx, y, qz, ST['src'], tag=2)
            b.put(qx, ys-3, qz, ST['stone'], tag=2)
    falls[fname] = cv.fall(lips[n_], ys)
OUT['폭포'] = {k: [(int(a), int(c), int(d), e) for (a, c, d, e) in v] for k, v in falls.items()}
log('폭포 끝', {k: sorted(set(e[3] for e in v)) for k, v in falls.items()})

# ================================================================ 입구 M1 + 진입 굴(굽은 노이즈 굴, 폭·높이 2배, 길이는 늘리지 않음)
MX, MZ = 4314, 1977
mouth_g = int(gorig[MZ-b.z0, MX-b.x0])
iy78 = 78-b.y0
rowz = 1966
xw78 = b.x0+int(np.argmax(hall[iy78, rowz-b.z0]))     # 홀 서벽(Y78, z1966)
ent_pts = [(4302, 1978, mouth_g+1.0), (MX+2, 1977, 73.0), (4330, 1975, 74.0), (xw78-14, 1970, 76.5), (xw78-2, 1967, 78.0), (xw78+8, 1966, 78.0)]
ent_pts = meander(ent_pts, 4.0, SEED+111, step=5)
mz = (np.hypot(Xg-MX, Zg-MZ) <= 26) & (Yg <= mouth_g+18)
tube = np.zeros((b.nz, b.nx), bool)
for (x, z, h) in ent_pts:
    tube |= np.hypot(b.X[None, :]-x, b.Z[:, None]-z) <= 9.5
unlock(mz | tube[None] & (Yg <= 92) & (Xg <= xw78+10))
tun = cv.tunnel(ent_pts, w=7*SC, h=6*SC, name='진입 굴', seed=11)
L_ent = sum(math.dist(a[:2], c[:2]) for a, c in zip(ent_pts[:-1], ent_pts[1:]))
# 물받이 웅덩이: 입구에서 18–25칸 안쪽 남쪽 가장자리(04-1B 3×4의 2배)
catch = np.zeros((b.nz, b.nx), bool)
for (x, z), H in tun.items():
    d0 = math.hypot(x-MX, z-MZ)
    if 18 <= d0 <= 26:
        cz_ = min(ent_pts, key=lambda p: math.hypot(p[0]-x, p[1]-z))[1]
        if z >= cz_+1.5: catch[z-b.z0, x-b.x0] = True
catch = nd.binary_opening(catch, iterations=1)
cz_, cx_ = np.nonzero(catch)
if len(cz_):
    hf = min(int(math.floor(tun[(int(x+b.x0), int(z+b.z0))])) for z, x in zip(cz_, cx_))
    for z, x in zip(cz_, cx_):
        for yy in range(hf-1, hf+3):
            if P['solid'][b.V[yy-b.y0, z, x]] and yy >= hf: b.V[yy-b.y0, z, x] = ST['cave_air']; b.tag[yy-b.y0, z, x] = 1
    cv.pool(catch, hf-1, depth=2, light_rate=0.3)
cv.marks.append(('입구', MX, mouth_g+1, MZ, '입구 M1: 서벽 산록 발치 젖은 바위 틈(폭 약 14·높이 12), 안쪽 물받이 웅덩이'))
OUT['입구'] = dict(M1=(MX, mouth_g+1, MZ), 굴길이=round(L_ent, 1), 굴길이_04_1B=79, 물받이칸=int(catch.sum()))

# ================================================================ 오르기
def wall_cell(t_ys, ang, outward_extra=1):
    iy = t_ys-b.y0; cx, cz = CX[iy], CZ[iy]; air2 = hall[iy]
    thr = math.radians(ang); rr_ = 1.0; last = None
    while rr_ < 120:
        x = cx+rr_*math.sin(thr); z = cz-rr_*math.cos(thr)
        ix, iz = int(math.floor(x))-b.x0, int(math.floor(z))-b.z0
        if not air2[iz, ix]: break
        last = (ix+b.x0, iz+b.z0); rr_ += 0.5
    ax = int(round(ang/90)) % 4
    wall = {0: 'N', 1: 'E', 2: 'S', 3: 'W'}[ax]
    dx, dz = DIRS[wall]
    return (last[0]+dx*outward_extra, last[1]+dz*outward_extra), wall
def connect(px, pz, y, wall, maxn=14):
    return cv.connect(px, pz, y, OPP[wall], maxn=maxn)
def unlock_col(x, z, y0, y1, r=2):
    m = (np.abs(Xg-x) <= r) & (np.abs(Zg-z) <= r) & (Yg >= y0) & (Yg <= y1)
    unlock(m)

climbs = {}
(cx1, cz1), wall1 = wall_cell(91, 26)
unlock_col(cx1, cz1, 88, 106)
climbs['S1 덩굴'] = cv.climb(cx1, cz1, 91, 102, wall1, kind='vine', name='S1 덩굴')
connect(cx1, cz1, 91, wall1); connect(cx1, cz1, 102, wall1)
(cx2, cz2), wall2 = wall_cell(127, 104)
unlock_col(cx2, cz2, 99, 131)
climbs['S2 덩굴'] = cv.climb(cx2, cz2, 102, 127, wall2, kind='vine', name='S2 덩굴')
connect(cx2, cz2, 102, wall2); connect(cx2, cz2, 127, wall2)
(cx4, cz4), wall4 = wall_cell(188, 279)
unlock_col(cx4, cz4, 152, 192)
climbs['S4 사다리'] = cv.climb(cx4, cz4, 155, 188, wall4, kind='ladder', name='S4 사다리')
connect(cx4, cz4, 155, wall4); connect(cx4, cz4, 188, wall4)
log('오르기', climbs)

# S3 벽 속 경사 굴(굽은 노이즈, 폭 11·높이 8): P3 남벽(θ185, Y127) → 남서 → 채광창 W1 → 되돌아 P4(θ250, Y155)
(sx3, sz3), w3 = wall_cell(127, 172, 0)
(ex3, ez3), w3e = wall_cell(155, 272, 0)
def in_wall(x, z, h, off):
    """04-1B 점(옛 홀 중심 기준 각도)을 새 홀 벽 바깥 off 칸 자리로(고원이 좁아 2배 좌표는 절벽 밖이라)"""
    th = math.atan2(x-C0[0], -(z-C0[1]))
    iy = int(math.floor(h))-b.y0; cx, cz = CX[iy], CZ[iy]
    rr_ = 1.0
    while rr_ < 120:
        xx = cx+rr_*math.sin(th); zz = cz-rr_*math.cos(th)
        if not hall[iy, int(math.floor(zz))-b.z0, int(math.floor(xx))-b.x0]: break
        rr_ += 0.5
    # 절벽 쪽 여유(수평 거리 14 이상 남김)
    o = off
    while o > 4:
        xx = cx+(rr_+o)*math.sin(th); zz = cz-(rr_+o)*math.cos(th)
        if dcl[iy, int(zz)-b.z0, int(xx)-b.x0] >= 13: break
        o -= 1
    return (cx+(rr_+o)*math.sin(th), cz-(rr_+o)*math.cos(th), h)
S3W = 9.0      # 04-1B 5.5의 1.64배(남서 벽이 홀과 절벽 사이 약 23칸이라 2배 불가)
# 04-1B는 벽 속에서 남서로 갔다 되돌아왔다(길이를 벌려 1:3). 2배 홀은 둘레가 길어 한 번에 감아 올라도 1:3.4 → 되돌아오는 굽이 없이 θ172→272
mid = []
for th_ in range(180, 266, 7):
    f_ = (th_-172)/(272-172); h_ = 127+28*f_
    xx_ = C0[0]+40*math.sin(math.radians(th_)); zz_ = C0[1]-40*math.cos(math.radians(th_))
    mid.append(in_wall(xx_, zz_, h_, 8))
s3_pts = [(sx3, sz3, 127.0)]+mid+[(ex3, ez3, 155.0)]
s3_pts = meander(s3_pts, 1.5, SEED+113, step=6)
s3 = cv.tunnel(s3_pts, w=S3W, h=8, name='S3 벽 속 굴', seed=23)
OUT['S3_폭'] = {'설계': S3W, '04-1B': 5.5}
OUT['S3'] = dict(시작=(sx3, 127, sz3), 끝=(ex3, 155, ez3), 길이=round(sum(math.dist(a[:2], c[:2]) for a, c in zip(s3_pts[:-1], s3_pts[1:])), 1))
# 채광창 W1: S3 서쪽 굽이(가장 서쪽 칸) → 서쪽 바깥 공기까지
near = min(s3.items(), key=lambda kv: kv[0][0]*1.0-0.3*abs(kv[0][1]-1990))
wx0, wz0 = near[0]
wy = near[1]
w_pts = [(wx0, wz0, wy)]
xg = wx0; zg = wz0+4
while xg > b.x0+4:
    xg -= 4
    w_pts.append((xg, zg+1.5*math.sin(xg/9.0), wy))
    if gorig[int(round(zg))-b.z0, xg-b.x0] < wy-8: break
wtube = np.zeros((b.nz, b.nx), bool)
for (x, z, h) in w_pts: wtube |= np.hypot(b.X[None, :]-x, b.Z[:, None]-z) <= 7.5
unlock(wtube[None] & (Yg >= wy-3) & (Yg <= wy+12) & (Xg <= wx0+2))
win = cv.tunnel(w_pts, w=5*SC, h=8, name='W1 곁굴', seed=24)
wyi = int(math.floor(wy))
for x in range(wx0, b.x0+2, -1):
    zr = int(round(min(w_pts, key=lambda p: abs(p[0]-x))[1]))
    if gorig[zr-b.z0, x-b.x0] < wyi:
        nsill = 0
        for z in range(zr-6, zr+7):
            if P['air'][b.get(x+1, wyi, z)] and P['full'][b.get(x+1, wyi-1, z)]: b.put(x+1, wyi, z, ST['mcobble'], tag=13); nsill += 1
        cv.marks.append(('창', x, wyi+1, zr, f'채광창 W1(Y{wyi+1}, 서벽, 폭 약 10): 서쪽 저지·툰드라·북부 설산 방향 조망, 턱 1칸'))
        OUT['W1'] = (x, wyi+1, zr)
        break

# P2 북벽 곁굴: 수정 굴(30칸, 굽은 노이즈)
(qx, qz), qw = wall_cell(102, 48, 0)
cr_pts = meander([(qx, qz, 102.0), (qx+4, qz-10, 102.0), (qx+2, qz-22, 102.5), (qx-2, qz-30, 103.0)], 2.5, SEED+115, step=5)
crys = cv.tunnel(cr_pts, w=4.5*SC, h=6.5, name='수정 굴', seed=25)
S('amethyst_cluster', facing='up', waterlogged='false'); S('large_amethyst_bud', facing='up', waterlogged='false')
P = props()
for (x, z), H in crys.items():
    if z <= qz-18:
        y = int(math.floor(H))
        h_ = (x*31+z*17) % 6
        if h_ == 0: b.put(x, y-1, z, ST['calcite'], tag=12); b.put(x, y, z, S('amethyst_cluster', facing='up', waterlogged='false'), tag=12)
        elif h_ == 1: b.put(x, y-1, z, S('amethyst_block'), tag=12); b.put(x, y, z, S('large_amethyst_bud', facing='up', waterlogged='false'), tag=12)
        elif h_ == 2: b.put(x, y-1, z, ST['calcite'], tag=12)
cv.marks.append(('곁굴', qx-2, 103, qz-28, '곁굴 S1 수정 굴(P2 북벽, 30칸): 자수정·방해석, 보상 자리'))

# ================================================================ P6 샘 방(북북서 벽 속, 수면 206) + S5 덩굴 + S6 균열 선반
rn = noise3(b.X, b.Y, b.Z, 10, SEED+41)
H6 = 7      # 방 높이(수면 위): 04-1B 6 → 7(정상 지붕 5칸 잠금이 허락하는 만큼, 껍질에서 다시 잘림)
rm = (np.hypot((Xg-rc[0])/(7.5*SC), (Zg-rc[1])/(5.5*SC))*(1+0.18*rn) <= 1) & (Yg >= ys6-2) & (Yg <= ys6+H6)
mx6 = Ti(4412, 0)[0]; mz6 = Ti(0, 1950)[1]
mouth6 = (np.abs(Xg-mx6) <= 3*SC) & (Zg >= rc[1]) & (Zg <= mz6) & (Yg >= ys6+1) & (Yg <= ys6+6)
cv.carve(rm | mouth6)
OUT['P6방높이'] = {'설계': H6+1, '04-1B': 7}
fl6 = rm[ys6-b.y0] & ~b.lock[ys6+1-b.y0]
poolm6 = fl6 & (b.X[None, :] >= X6SPLIT)
walk6 = fl6 & ~poolm6
for y in range(ys6-3, ys6+1):
    b.V[y-b.y0][walk6 | poolm6] = ST['stone']
b.V[ys6-b.y0][walk6] = ST['mcobble']
cv.pool(poolm6, ys6, depth=3, light_rate=0.2)
zz_, xx_ = np.nonzero(poolm6)
order = np.argsort(-((xx_+b.x0-rc[0])+(rc[1]-(zz_+b.z0))))
spr = []
for i in order[:40]:
    x, z = int(xx_[i]+b.x0), int(zz_[i]+b.z0)
    for dx, dz in ((1, 0), (0, -1)):
        if not poolm6[z+dz-b.z0, x+dx-b.x0] and P['solid'][b.get(x+dx, ys6, z+dz)]:
            spr.append((x+dx, z+dz)); break
    if len(spr) >= 4: break
for (x, z) in spr: b.put(x, ys6, z, ST['src'], tag=2)
cv.marks.append(('샘', spr[0][0] if spr else rc[0], ys6, spr[0][1] if spr else rc[1], '물 근원: P6 샘 방 북동 벽 바위 틈(원천 4칸) → P6 → F5 → P5'))
for (x, z) in zip(*np.nonzero(walk6)[::-1]):
    cv.walk.append((int(x+b.x0), ys6+1, int(z+b.z0), 'P6'))
for (x, z) in LIP6: b.put(x, ys6, z, AIR, tag=1, force=True)
falls['F5 P6→P5'] = cv.fall(LIP6, ys6)
for (x, y, z) in ((4402, 207, 1940), (4402, 208, 1940), (4402, 207, 1941), (4403, 207, 1943), (4402, 209, 1939)):
    tx, tz = Ti(x, z)
    for dz in (0, 1):
        b.put(tx, y, tz+dz, S('mossy_stone_bricks') if (tx+y+dz) % 2 else S('cracked_stone_bricks'), tag=12)
cv.marks.append(('곁굴', Ti(4403, 0)[0], 207, Ti(0, 1941)[1], '옛 바람 사원 흔적: P6 샘 방 서쪽 벽의 무너진 이끼 석벽 조각'))
(cx5, cz5), wall5 = wall_cell(188, 320)
unlock_col(cx5, cz5, 185, 211)
climbs['S5 덩굴'] = cv.climb(cx5, cz5, 188, 207, wall5, kind='vine', name='S5 덩굴')
connect(cx5, cz5, 188, wall5)
p6w = Ti(4405, 1942)
cv.tunnel([(cx5+0.5, cz5+0.5, 207.0), (p6w[0], p6w[1], 207.0)], w=3*SC, h=4, name='S5 이음', seed=26)
# S6: 균열 북쪽 가장자리 사다리 자리 계산
LADX = int(round(CRX+5))
colc = np.nonzero(crack2[:, LADX-b.x0])[0]
LADZ = int(colc.min()+b.z0)-2
s6_pts = [(p6w[0], p6w[1]-2, 207.0)]+[Ti(*p[:2])+(p[2],) for p in [(4408, 1946, 207.5), (4413, 1949, 209.0), (4418, 1951, 210.5)]]+[(LADX-2, LADZ, 212.0), (LADX+0.5, LADZ+0.5, 212.0)]
s6_pts = meander(s6_pts, 1.5, SEED+117, step=5)
cfp = nd.binary_dilation(crack2, iterations=2)
def czmin(x):
    c = np.nonzero(cfp[:, int(round(x))-b.x0])[0]
    return c.min()+b.z0 if len(c) else 9999
s6_pts = [(x, min(z, czmin(x)-5.5), h) for (x, z, h) in s6_pts[:-1]]+[(LADX+0.5, LADZ-2.5, 212.0)]       # 균열 낙하 기둥(+2) 밖으로(선반 폭 8의 반 + 1.5)
t6 = np.zeros((b.nz, b.nx), bool)
for (x, z, h) in s6_pts: t6 |= np.hypot(b.X[None, :]-x, b.Z[:, None]-z) <= 5.5
unlock(t6[None] & (Yg >= 205) & (Yg <= gorig[None]-3) & (dcl >= 10))      # 정상 바로 아래 마지막 선반: 지붕 3칸까지 허용
s6 = cv.tunnel(s6_pts, w=4*SC, h=5, name='S6 균열 선반', seed=27)
unlock_col(LADX, LADZ, 210, 222, r=1)
climbs['S6 사다리'] = cv.climb(LADX, LADZ, 212, 217, 'N', kind='ladder', name='S6 사다리', arrive='S')
OUT['P6'] = dict(수면Y=ys6, 방중심=rc)
ncc = 0
for z, x in zip(*np.nonzero(crack2)):
    for y in range(79, 214):
        c = b.V[y-b.y0, z, x]
        if not P['air'][c] and not P['water'][c]:
            b.V[y-b.y0, z, x] = ST['cave_air']; b.tag[y-b.y0, z, x] = 1; ncc += 1
OUT['균열기둥_비움'] = ncc

# ================================================================ 뛰어내리는 자리
def jump_spot(t_up_walk, ys_up, low_pool, ys_low, ang, cxz, avoid, n=2):
    inner = nd.binary_erosion(low_pool, iterations=1)
    m = t_up_walk
    edge = m & ~nd.binary_erosion(m, structure=np.ones((3, 3)))
    best = []
    for z, x in zip(*np.nonzero(edge)):
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            qx, qz = x+dx, z+dz
            if not (0 <= qx < b.nx and 0 <= qz < b.nz) or m[qz, qx] or not inner[qz, qx] or avoid[qz, qx]: continue
            col = b.V[ys_low+1-b.y0:ys_up+2-b.y0, qz, qx]
            if P['solid'][col].any() or P['water'][col].any(): continue
            th = math.degrees(math.atan2(qx+b.x0-cxz[0], -(qz+b.z0-cxz[1]))) % 360
            best.append((abs(((th-ang+180) % 360)-180), int(x+b.x0), int(z+b.z0), int(qx+b.x0), int(qz+b.z0)))
    best.sort()
    return best[:n]
avoid = np.zeros((b.nz, b.nx), bool)
for k_, v in falls.items():
    for (x, y, z, _) in v:
        avoid[max(z-2-b.z0, 0):z+3-b.z0, max(x-2-b.x0, 0):x+3-b.x0] = True
for (x, z) in [(X_RIM5, zz_) for zz_ in COLZ]: avoid[z-3-b.z0:z+4-b.z0, x-3-b.x0:x+4-b.x0] = True
jumps = {}
for up, low, ang in (('P2', 'P1', 75), ('P3', 'P2', 100), ('P4', 'P3', 192), ('P5', 'P4', 262)):
    lp = p1 if low == 'P1' else T_[low]['pool']
    ysl = 77 if low == 'P1' else T_[low]['ys']
    js = jump_spot(T_[up]['walkm'], T_[up]['ys'], lp, ysl, ang, T_[up]['c'], avoid)
    jumps[f'{up}→{low}'] = js
    for (_, x, z, qx, qz) in js:
        for yy in (T_[up]['ys']+1, T_[up]['ys']+2):
            if b.tag[yy-b.y0, qz-b.z0, qx-b.x0] == 13: b.put(qx, yy, qz, ST['cave_air'], tag=1)
    if js: cv.marks.append(('낙하', js[0][3], T_[up]['ys']+1, js[0][4], f'뛰어내리는 자리 {up}→{low}({T_[up]["ys"]-ysl}칸, 받는 웅덩이 깊이 {5 if low == "P1" else 3})'))
OUT['뛰어내리는자리'] = jumps
for js in jumps.values():
    for (_, x, z, qx, qz) in js:
        for yy in range(b.y0, b.y1):
            if P['air'][b.get(qx, yy, qz)]: b.lock[yy-b.y0, qz-b.z0, qx-b.x0] = True
for z, x in zip(*np.nonzero(crack2)):
    col = b.V[:, z, x]; lk = P['air'][col]; lk[:79-b.y0] = False; b.lock[:, z, x] |= lk

skipc = set()
for js in jumps.values():
    for (_, x, z, qx, qz) in js: skipc.add((x, z))
for n_ in ('P2', 'P3', 'P4', 'P5'):
    t = T_[n_]
    feet = {(int(x+b.x0), int(z+b.z0)): float(t['ys']+1) for z, x in zip(*np.nonzero(t['walkm']))}
    cv.parapet(feet, skip=skipc)
# 뛰어내리는 자리 다시 확인(턱·받침이 생긴 뒤): 아래가 끝까지 비고 받는 웅덩이 깊이 3 이상인 칸만
def jvalid(qx, qz, ysu, ysl):
    col = b.V[ysl+1-b.y0:ysu+3-b.y0, qz-b.z0, qx-b.x0]
    if not P['air'][col].all(): return False
    for y in range(ysl+1, ysu+3):          # 옆이 물이면 봉인 때 막힘
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if P['water'][b.get(qx+dx, y, qz+dz)]: return False
    return all(P['water'][b.V[y-b.y0, qz-b.z0, qx-b.x0]] for y in range(ysl-2, ysl+1))
JV = {}
for up, low, ang in (('P2', 'P1', 75), ('P3', 'P2', 100), ('P4', 'P3', 192), ('P5', 'P4', 262)):
    ysl = 77 if low == 'P1' else T_[low]['ys']
    ok = [j for j in jumps[f'{up}→{low}'] if jvalid(j[3], j[4], T_[up]['ys'], ysl)]
    if not ok:
        lp = p1 if low == 'P1' else T_[low]['pool']
        cand = jump_spot(T_[up]['walkm'], T_[up]['ys'], lp, ysl, ang, T_[up]['c'], avoid, n=60)
        ok = [j for j in cand if jvalid(j[3], j[4], T_[up]['ys'], ysl)][:2]
    JV[f'{up}→{low}'] = len(ok)
    jumps[f'{up}→{low}'] = ok
    for (_, x, z, qx, qz) in ok:
        for yy in range(ysl+1, T_[up]['ys']+3):
            if P['air'][b.get(qx, yy, qz)]: b.lock[yy-b.y0, qz-b.z0, qx-b.x0] = True
OUT['뛰어내리는자리_확인'] = JV
gnow = ground(b)
ringc = nd.binary_dilation(crack2, iterations=2) & ~nd.binary_dilation(crack2, iterations=1)
nlip = 0
for z, x in zip(*np.nonzero(ringc)):
    X_, Z_ = x+b.x0, z+b.z0
    if X_ <= CRX-10 or X_ >= CRX+10 or (abs(X_-LADX) <= 2 and Z_ <= LADZ+2): continue
    if (X_*7+Z_*3) % 4 == 0: continue
    gy = gnow[z, x]
    if gy < 210: continue
    if prot[gy+1-b.y0, z, x]: continue
    h = 1+int((X_+Z_) % 5 == 0)
    for kk in range(1, h+1):
        if P['air'][b.V[gy+kk-b.y0, z, x]] or P['plant'][b.V[gy+kk-b.y0, z, x]]:
            b.V[gy+kk-b.y0, z, x] = ST['mcobble'] if (X_+kk) % 3 == 0 else ST['andesite']; b.tag[gy+kk-b.y0, z, x] = 13; nlip += 1
OUT['균열둘레턱'] = nlip

# ================================================================ 물 봉인·젖은 바위·빛
P = props()
OUT['옛흔적정리'] = cleanup_old(b, oldm, cv.carved, gorig, SEED+905)
OUT['닫힌빈틈메움'] = fill_enclosed(b, cv.carved, nd.binary_dilation(oldm, iterations=3), SEED+907)
n_seal = cv.seal()
region = nd.binary_dilation(cv.carved, iterations=1) & (Yg <= gorig[None]-1)
wr = cv.wet_rock(region, SEED+51)
n_seal2 = cv.seal()
main = np.zeros(b.V.shape, bool)
for (x, y, z, nm_) in cv.walk:
    if nm_ in ('S1 선반', 'P2', 'P3', 'P4', 'P5', 'P6', '진입 굴', 'S3 벽 속 굴'):
        main[y-b.y0, z-b.z0, x-b.x0] = True
added, lit, Lt = cv.auto_light(region, need=1, want=8, main=main)
log('빛', added, lit)
n_seal3 = cv.seal()
OUT['봉인'] = [n_seal, n_seal2, n_seal3]; OUT['젖은바위'] = wr; OUT['빛'] = dict(배치=added, 결과=lit)

# ================================================================ 저장
OUT['오르기'] = {k: [list(map(int, v[0])), list(map(int, v[1]))] for k, v in climbs.items()}
OUT['marks'] = cv.marks
meta = dict(walk=[(int(a), int(c), int(d), e) for (a, c, d, e) in cv.walk], marks=cv.marks, box=[b.x0, b.z0, b.x1, b.z1, b.y0, b.y1],
            climbs=OUT['오르기'], falls=OUT['폭포'], jumps={k: [list(map(int, j[1:])) for j in v] for k, v in jumps.items()},
            bubble=dict(cells=[(X_RIM5, zz_) for zz_ in COLZ], y0=ys4-3, y1=ys5), tiers={n_: T_[n_]['ys'] for n_ in T_}, mouth=OUT['입구']['M1'],
            crack=dict(c=(CRX, CRZ), col=np.argwhere(crack2).tolist()), summit_goal=list(map(int, climbs['S6 사다리'][1])),
            shape_ys=[85, 95, 110, 120, 135, 145, 165, 175, 195], site=SITE, scale=SC, center=C1)
np.save(ED/'04-1E_동굴1_carved.npy', np.packbits(cv.carved))
np.save(ED/'04-1E_동굴1_oldfill.npy', np.packbits(oldm))
(ED/'04-1E_동굴1_meta.json').write_text(json.dumps(meta, ensure_ascii=False), encoding='utf8')
n = save_edits(b, ED/'04-1E_편집_동굴1.npz')
OUT['바뀐칸'] = n
(QA/'04-1E_설계_동굴1.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)), encoding='utf8')
log('끝', n)
