"""04-1B 설계: 고원① 열린 수직 홀형 폭포 동굴 + E6(서벽 옛 다리 홈) 복구. 같은 상자에서 E6 → 동굴 순서. 월드 쓰기 없음.
설계 기준(04-1A 설계·검토 반영, B에서 바꾼 점은 QA json '변경점'):
- 홀 중심 (4415,·,1960) 바닥 Y72, 위로 갈수록 좁아짐(Y170 위), 천장 균열은 홀 가운데 (4420,1958) 18×6 — 낙하 기둥이 선반과 겹치지 않게 A의 (4429,1957)에서 9칸 서쪽
- 단: P1 77(바닥 웅덩이 깊이 5) · P2 101 · P3 126 · P4 154 · P5 187 · P6 206(북북서 벽 속 샘 방)
- 폭포: F1 P2→P1, F2 P3→P2, F3 P4→P3, F4 P5→P4(서벽, 바위 기둥 앞면 홈에 기포 기둥 2칸 + 앞 커튼 7칸), F5 P6→P5
- 오르기: S1 북벽 선반(1:3.3)+덩굴 8, S2 덩굴 굴뚝(쉼턱), S3 벽 속 경사 굴(채광창 W1), S4 기포 기둥 / 커튼 뒤 사다리(쉼턱 2), S5 덩굴 굴뚝, S6 균열 선반+짧은 사다리
출력: Editing/04-1B_편집_동굴1.npz, Editing/04-1B_동굴1_meta.json, QA/04-1B_설계_동굴1.json
실행: python -I Source/04-1B_설계_동굴1.py"""
import sys, json, time, math
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41_restore import *
from b41_cave import *

t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
SEED = 41101
A = arrays()
b = Box('동굴1', 4296, 1862, 4492, 2014, 64, 234)
OUT = dict(변경점=[])
gorig = ground(b)                     # 백업(작업 전) 지면

# ================================================================ E6 복구 (B3 되돌림)
r6 = rect(b, 4335, 1866, 4440, 1950)
ws, b3 = crop2(A['ws'], b), crop2(A['b3'], b)
n_art6 = remove_art(b, r6, ymin=150)
m6 = r6 & (np.abs(ws-b3) >= 2)
m6 |= r6 & (np.abs(ground(b)-b3) >= 2)
n_rev6 = revert_b3(b, m6)
OUT['E6'] = dict(방식='B3 되돌림 + 석재 계단 등 인공 블록 제거', 인공블록제거=n_art6, 되돌린열=int(m6.sum()), 바뀐칸=int((b.V != b.V0).sum()))
log('E6', OUT['E6'])
g_after_e6 = ground(b)

cv = Cave(b, SEED)
P = props()
Yg, Zg, Xg = b.grids()

# ================================================================ 홀
def smooth(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
Yf = b.Y.astype(float)
s_ = smooth((Yf-150)/55)
CX = 4415+5*s_; CZ = 1960-2*s_
YN = 190   # 이 위로 좁아짐(P5 단면이 P4와 비슷해야 F4 기둥이 아래 웅덩이에 선다)
RX = np.where(Yf <= YN, 27+1.5*np.sin(Yf/23), 27+1.5*np.sin(YN/23)+(18-27-1.5*np.sin(YN/23))*np.clip((Yf-YN)/(203-YN), 0, 1))
RZ = np.where(Yf <= YN, 21+1.2*np.cos(Yf/19), 21+1.2*np.cos(YN/19)+(14-21-1.2*np.cos(YN/19))*np.clip((Yf-YN)/(203-YN), 0, 1))
dome = np.sqrt(np.clip(1-((Yf-203)/9.5)**2, 0, 1))
RX = np.where(Yf > 203, 18*dome, RX); RZ = np.where(Yf > 203, 14*dome, RZ)
cxv, czv = CX[:, None, None], CZ[:, None, None]
k = 1+0.09*noise3(b.X, b.Y, b.Z, 34, SEED+8, sy=50)+0.13*noise3(b.X, b.Y, b.Z, 16, SEED+1, sy=26)+0.065*noise3(b.X, b.Y, b.Z, 6, SEED+2, sy=22)+0.03*noise3(b.X, b.Y, b.Z, 2.2, SEED+3)
bul = noise3(b.X, b.Y, b.Z, 10, SEED+4, sy=13)
k = k-0.12*np.clip((bul-0.45)/0.3, 0, 1)          # 돌출 바위
rr = np.hypot((Xg-cxv)/np.maximum(RX[:, None, None], 0.5), (Zg-czv)/np.maximum(RZ[:, None, None], 0.5))/k
hall = (rr <= 1) & (Yg >= 73) & (Yg <= 213) & (RX[:, None, None] > 0.5)
cv.carve(hall)
OUT['홀_공기'] = int(hall.sum())
log('홀', int(hall.sum()))

# P1 바닥 웅덩이(수면 77, 깊이 5) + 마른 둘레 바닥(서는 높이 78)
iy76 = 76-b.y0
rr76 = rr[iy76]
p1 = (rr76 <= 0.84+0.05*noise2(b.X, b.Z, 7, SEED+5)) & hall[iy76]
ring = hall[iy76] & ~p1
for y in range(73, 78):
    iy = y-b.y0
    b.V[iy][ring] = ST['stone']; b.tag[iy][ring] = 6
cv.pool(p1, 77, depth=5, light_rate=0.06)
b.V[72-b.y0][p1 | ring] = np.where(b.V[72-b.y0][p1 | ring] == ST['sea'], ST['sea'], b.V[72-b.y0][p1 | ring])

# 천장 균열(하늘): 중심 (4420,1958) 18×6, 지그재그
zig = 1.0*np.sin((b.X-4420)/2.6)[None, :]+0.8*noise2(b.X, b.Z, 4, SEED+6)
crack2 = (((b.X[None, :]-4420)/9.0)**2+((b.Z[:, None]-1958-zig)/3.2)**2) <= 1
for y in range(200, b.y1):
    iy = y-b.y0
    m = crack2 & ~P['water'][b.V[iy]]
    b.V[iy][m] = ST['cave_air'] if y < 214 else AIR; b.tag[iy][m] = 1; cv.carved[iy] |= m
fallcol = nd.binary_dilation(crack2, iterations=2) | (noise2(b.X, b.Z, 3, SEED+7) > 0.6) & nd.binary_dilation(crack2, iterations=3)
cv.nopath |= fallcol
OUT['균열'] = dict(중심=(4420, 1958), 크기='18×6', 낙하기둥_발자국=int(fallcol.sum()))
cv.marks.append(('구멍', 4420, 217, 1958, '천장 균열(정상 Y216): 뛰어들면 P1 웅덩이(깊이 5)로 139칸 낙하 — 한 방향 지름길'))

# ================================================================ 단(선반+웅덩이) 2D 설계 — 위에서 아래로(아래 단이 위 단 넘침 칸을 받게)
def slice_info(ys):
    iy = ys-b.y0
    air2 = hall[iy].copy()
    dw = nd.distance_transform_edt(air2)
    cx, cz = CX[iy], CZ[iy]
    th = np.degrees(np.arctan2(b.X[None, :]-cx, -(b.Z[:, None]-cz))) % 360
    return air2, dw, th, (cx, cz)

def insec(th, a0, a1): return ((th-a0) % 360) <= ((a1-a0) % 360)
def secpos(th, a0, a1): return np.minimum((th-a0) % 360, (a1-th) % 360)

TIERS = [dict(n='P2', ys=101, a0=32, a1=115, d=13), dict(n='P3', ys=126, a0=100, a1=195, d=13),
         dict(n='P4', ys=154, a0=180, a1=285, d=13), dict(n='P5', ys=187, a0=255, a1=350, d=12)]
FALLS = {'P2': 60, 'P3': 108, 'P4': 188, 'P5': 270}     # 이 단에서 아래 단으로 떨어지는 폭포 방향
T = {t['n']: t for t in TIERS}
for t in TIERS:
    air2, dw, th, c = slice_info(t['ys'])
    sp = secpos(th, t['a0'], t['a1'])
    inside = insec(th, t['a0'], t['a1'])
    prof = 5+(t['d']-5)*np.clip(sp/22, 0, 1)**0.6
    prof = prof*(1+0.18*noise2(b.X, b.Z, 13, SEED+11+t['ys']))
    t.update(air2=air2, dw=dw, th=th, c=c, prof=prof, inside=inside)

def lip_cells(t, theta, width):
    """단 t 의 바깥 가장자리 중 theta 방향 칸들(축 정렬: 가장 가까운 동서남북으로 맞춤) → (rim 칸들, lip 칸들, 바깥 방향)"""
    ax = int(round(theta/90)) % 4    # 0 N(가장자리 바깥=+z 쪽이 홀 안), 1 E, 2 S, 3 W
    inward = {0: (0, 1), 1: (-1, 0), 2: (0, -1), 3: (1, 0)}[ax]
    return ax, inward

# P5 넘침(F4, 기포 기둥): 서벽(θ270) 축 정렬, 바깥 가장자리 x = 서벽 + du
t5 = T['P5']
iy5 = t5['ys']-b.y0
zc = 1959
row = t5['air2'][zc-b.z0]
xw5 = b.x0+int(np.argmax(row))         # 그 줄 첫 홀 칸(서벽 바로 안)
X_RIM5 = xw5+6                          # P5 바깥 가장자리 x (기둥 바깥 면 = 기포 기둥 칸)
COLZ = (zc, zc+1)
CURZ = range(zc-3, zc+4)
log('P5 서벽', xw5, 'rim', X_RIM5)

# 아래 단 깊이 보강: 위 단 lip 칸(아래 단 기준 벽까지 거리)+3 이상
def need_depth(t_low, cells):
    dws = [t_low['dw'][z-b.z0, x-b.x0] for (x, z) in cells]
    return max(dws)+3.0 if dws else 0

# 단 마스크 확정: ledge = 홀칸 & 부채꼴 & 벽거리 ≤ 깊이, 낙하 기둥 제외
def build_mask(t, boost=None):
    dw, th = t['dw'], t['th']
    prof = t['prof'].copy()
    if boost:
        for (ang, dneed, spread) in boost:
            near = np.clip(1-np.abs(((th-ang+180) % 360)-180)/spread, 0, 1)
            prof = np.maximum(prof, dneed*near**0.5*(t['inside']))
    m = t['air2'] & t['inside'] & (dw <= prof) & ~cv.nopath
    # 가장 큰 덩어리만
    lab, n = nd.label(m)
    if n > 1:
        sz = nd.sum(m, lab, range(1, n+1)); m = lab == (1+int(np.argmax(sz)))
    t['prof2'] = prof
    return m

# P5: 넘침 자리 가장자리 곧게(기둥 폭) 맞춤
m5 = build_mask(t5)
for z in range(zc-5, zc+6):
    iz = z-b.z0
    m5[iz, X_RIM5-b.x0+1:] &= False
    m5[iz, xw5-b.x0:X_RIM5-b.x0+1] = True
t5['m'] = m5
lips = {}
lips['P5'] = [(X_RIM5+1, z) for z in CURZ]
FORCE = {n_: (np.zeros((b.nz, b.nx), bool), np.zeros((b.nz, b.nx), bool)) for n_ in ('P2', 'P3', 'P4', 'P5')}   # (선반 추가, 웅덩이 강제)
def force_under(n_low, cells, rpool=1.6, rmask=3.2):
    fm, fp = FORCE[n_low]
    for (x, z) in cells:
        d = np.hypot(b.X[None, :]-x, b.Z[:, None]-z)
        fm |= d <= rmask; fp |= d <= rpool
# P6 샘 방 넘침 칸(미리 계산) → P5 웅덩이 강제
ys6 = 206; rc = (4409, 1941)
rn6 = noise3(b.X, [float(ys6)], b.Z, 5, SEED+41)[0]
fl6_pre = np.hypot((b.X[None, :]-rc[0])/7.5, (b.Z[:, None]-rc[1])/5.5)*(1+0.18*rn6) <= 1
pool6_pre = fl6_pre & (b.X[None, :] >= 4411)
zz6, xx6 = np.nonzero(pool6_pre)
LIP6 = [(int(x+b.x0), int(zz6.max()+b.z0)+1) for x in xx6[zz6 == zz6.max()]][:4]
force_under('P5', LIP6, rmask=3.6)
# P4: F4 받기(기둥·커튼 아래까지)
t4 = T['P4']
fm, fp = FORCE['P4']
_n = noise2(b.X, b.Z, 4, SEED+61)
fm |= np.hypot((b.X[None, :]-(X_RIM5-0.5))/6.5, (b.Z[:, None]-zc-0.5)/7.0)*(1+0.15*_n) <= 1
fp |= np.hypot((b.X[None, :]-(X_RIM5-0.5))/4.8, (b.Z[:, None]-zc-0.5)/5.4)*(1+0.10*_n) <= 1
t4['m'] = build_mask(t4) | fm & t4['air2']
t5['m'] = t5['m'] | FORCE['P5'][0] & t5['air2']
log('P5 lip6', LIP6)

def rim_and_lip(t, ang, width):
    """단 t 의 바깥 가장자리 칸 중 ang 방향에 가장 가까운 width 칸과 그 바깥(lip) 칸"""
    m = t['m']; th = t['th']; dw = t['dw']
    edge = m & ~nd.binary_erosion(m, structure=np.ones((3, 3)))
    # 바깥쪽(홀 가운데 쪽) 가장자리만: 벽 거리가 깊이의 70% 이상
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

# P4 → P3 (F3), P3 → P2 (F2), P2 → P1 (F1)
rim4, lips['P4'] = rim_and_lip(t4, FALLS['P4'], 5)
t3 = T['P3']
force_under('P3', lips['P4'])
t3['m'] = build_mask(t3, boost=[(FALLS['P4'], need_depth(t3, lips['P4']), 18)]) | FORCE['P3'][0] & t3['air2']
rim3, lips['P3'] = rim_and_lip(t3, FALLS['P3'], 5)
t2 = T['P2']
force_under('P2', lips['P3'])
t2['m'] = build_mask(t2, boost=[(FALLS['P3'], need_depth(t2, lips['P3']), 18)]) | FORCE['P2'][0] & t2['air2']
rim2, lips['P2'] = rim_and_lip(t2, FALLS['P2'], 5)
for n_ in ('P2', 'P3', 'P4', 'P5'):
    T[n_]['m'] &= ~cv.nopath | FORCE[n_][0]
rims = {'P4': rim4, 'P3': rim3, 'P2': rim2, 'P5': [(X_RIM5, z) for z in CURZ]}
for n_ in ('P2', 'P3', 'P4', 'P5'):
    OUT.setdefault('단', {})[n_] = dict(수면Y=T[n_]['ys'], 선반칸=int(T[n_]['m'].sum()), 넘침칸=lips[n_])

# ================================================================ 단 짓기(아래에서 위로) — 받침이 아래 길 머리 공간을 막지 않게
walk_top = np.full((b.nz, b.nx), -999)        # 열마다 지금까지 만든 길 발높이(가장 높은 것)
walk_top[ring] = 78
def build_tier(t):
    m = t['m']; ys = t['ys']; dw = t['dw']; prof = t['prof2']
    wv = 4+3*(0.5+0.5*noise2(b.X, b.Z, 9, SEED+31+ys))       # 걷는 길 폭 4–7(벽 쪽)
    poolm = m & (dw > wv+0.5) & (dw <= prof-1.5)
    poolm = nd.binary_opening(poolm, iterations=1)
    poolm |= FORCE[t['n']][1] & m & ~nd.binary_erosion(~m, iterations=1, border_value=1) if False else FORCE[t['n']][1] & nd.binary_erosion(m, iterations=1)
    walkm = m & ~poolm
    under = ys-5-1.2*np.clip(prof-dw, 0, None)+1.5*noise2(b.X, b.Z, 5, SEED+33+ys)
    under = np.maximum(under, walk_top+5)       # 아래 길 머리 공간 4칸 이상
    zz, xx = np.nonzero(m)
    for z, x in zip(zz, xx):
        u = int(math.floor(under[z, x]))
        for y in range(u, ys+1):
            iy = y-b.y0
            if b.lock[iy, z, x]: continue
            if P['water'][b.V[iy, z, x]]: continue
            b.V[iy, z, x] = ST['stone']; b.tag[iy, z, x] = 6
        for y in (ys+1, ys+2, ys+3, ys+4):
            iy = y-b.y0
            if not b.lock[iy, z, x] and P['solid'][b.V[iy, z, x]] and not P['water'][b.V[iy, z, x]] and b.tag[iy, z, x] in (0, 6):
                pass
    cv.pool(poolm, ys, depth=3, light_rate=0.10)
    # 걷는 칸 기록
    for z, x in zip(*np.nonzero(walkm)):
        cv.walk.append((int(x+b.x0), ys+1, int(z+b.z0), t['n']))
    walk_top[walkm] = np.maximum(walk_top[walkm], ys+1)
    t['pool'] = poolm; t['walkm'] = walkm
    return poolm, walkm

# S1 선반(바닥 둘레 → P2 시작 끝 아래): 북벽을 시계 방향으로 감아 오름, 벽에서 3칸
def wall_path(a0, a1, h0, h1, dw_c=3.0, step=2.0):
    pts = []
    n = 0
    a = a0; L = 0
    angs = []
    tot = (a1-a0) % 360
    # 각도를 촘촘히 → 벽 위치
    for i in range(0, int(tot/step)+1):
        ang = (a0+i*step) % 360
        frac = i*step/tot
        h = h0+(h1-h0)*frac
        iy = int(math.floor(h))-b.y0
        cx, cz = CX[iy], CZ[iy]
        air2 = hall[iy]
        thr = math.radians(ang)
        # 중심에서 바깥으로 첫 바위
        rr_ = 1.0
        while rr_ < 60:
            x = cx+rr_*math.sin(thr); z = cz-rr_*math.cos(thr)
            ix, iz = int(math.floor(x))-b.x0, int(math.floor(z))-b.z0
            if not (0 <= ix < b.nx and 0 <= iz < b.nz) or not air2[iz, ix]: break
            rr_ += 0.5
        r_c = rr_-dw_c
        pts.append((cx+r_c*math.sin(thr), cz-r_c*math.cos(thr), h))
    return pts

# 먼저 P2 단(아래 단부터): S1 은 P2 보다 낮으니 S1 먼저
s1_pts = wall_path(272, 22, 78.0, 91.0, dw_c=3.2)
L1 = sum(math.dist(a[:2], c[:2]) for a, c in zip(s1_pts[:-1], s1_pts[1:]))
f1 = cv.shelf(s1_pts, width=(4, 6.5), name='S1 선반')
for (x, z), H in f1.items(): walk_top[z-b.z0, x-b.x0] = max(walk_top[z-b.z0, x-b.x0], int(H))
OUT['S1'] = dict(길이=round(L1, 1), 오름=13, 기울기=f'1:{L1/13:.2f}')
log('S1', OUT['S1'])
pools = {}
for n_ in ('P2', 'P3', 'P4', 'P5'):
    pools[n_] = build_tier(T[n_])
    log(n_, '선반', int(T[n_]['m'].sum()), '웅덩이', int(pools[n_][0].sum()))

# ---------------------------------------------------------------- F4 바위 기둥 + 기포 기둥 (P4 웅덩이 바닥 ~ P5 수면)
ys4, ys5 = T['P4']['ys'], T['P5']['ys']
# 자연 바위 기둥: 높이마다 흔들리는 타원 단면(뒤·옆은 노이즈로 둥글고 울퉁불퉁), 아래(웅덩이)·위(받침)로 갈수록 굵어짐.
# 기포 기둥 두 칸의 옆(z=zc-1, zc+2)·뒤(x=X_RIM5-1) 칸은 늘 바위로 고정.
pn = noise3(np.arange(X_RIM5-7, X_RIM5+2), np.arange(ys4-2, ys5-1), np.arange(zc-7, zc+9), 3.0, SEED+71, sy=4.0)
for y in range(ys4-2, ys5-2):
    t_ = (y-(ys4-2))/max(1, (ys5-2)-(ys4-2))
    flare = 1.0+0.9*max(0.0, 0.25-t_)/0.25+0.7*max(0.0, t_-0.8)/0.2      # 밑동·윗목 굵게
    cxp = X_RIM5-1.4+0.6*math.sin(y/7.0); czp = zc+0.5+0.8*math.sin(y/9.0+1.3)
    for z in range(zc-6, zc+8):
        for x in range(X_RIM5-6, X_RIM5+1):
            nv_ = pn[y-(ys4-2), z-(zc-7), x-(X_RIM5-7)]
            r_ = math.hypot((x-cxp)/(2.3*flare), (z-czp)/(3.3*flare))*(1+0.28*nv_)
            core_ = (x == X_RIM5-1 and zc-1 <= z <= zc+2) or (x == X_RIM5 and z in (zc-1, zc+2))
            if r_ <= 1.0 or core_:
                if x == X_RIM5 and z in COLZ: continue
                b.put(x, y, z, ST['stone'] if (x+y+z) % 5 else ST['mcobble'], tag=6, force=True); b.lock[y-b.y0, z-b.z0, x-b.x0] = True
# P5 넘침 쪽 웅덩이(가장자리까지)
for z in CURZ:
    for x in range(X_RIM5-2, X_RIM5+1):
        b.lock[ys5-b.y0, z-b.z0, x-b.x0] = False
        for y in range(ys5-2, ys5+1): b.put(x, y, z, ST['src'], tag=2, force=True)
        b.put(x, ys5-3, z, ST['stone'], tag=2, force=True)
cv.bubble([(X_RIM5, z) for z in COLZ], ys4-3, ys5)
cv.marks.append(('기포', X_RIM5, ys4, zc, f'F4 커튼 속 기포 기둥 2칸: P4 웅덩이(Y{ys4}) 기둥 앞쪽으로 헤엄쳐 들어가면 P5(Y{ys5})로 솟음'))

# ---------------------------------------------------------------- 폭포
falls = {}
falls['F4 P5→P4'] = cv.fall(lips['P5'], ys5)
# 다른 단 넘침: rim 칸을 원천으로 바꾸고 lip 에 폭포
for n_, fname, low in (('P4', 'F3 P4→P3', 'P3'), ('P3', 'F2 P3→P2', 'P2'), ('P2', 'F1 P2→P1', 'P1')):
    t = T[n_]; ys = t['ys']
    # rim 에서 웅덩이까지 물길(원천) 잇기: rim 칸과 웅덩이 사이 칸
    pm = t['pool']
    for (x, z) in rims[n_]:
        # 웅덩이 가장 가까운 칸까지 직선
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

# ================================================================ 입구 M1 + 진입 굴 (Y72 → 78)
mouth_g = int(gorig[1977-b.z0, 4314-b.x0])
tun = cv.tunnel([(4304, 1978, mouth_g+1.0), (4316, 1977, 73.0), (4332, 1976, 74.0), (4350, 1972, 75.5), (4370, 1968, 77.0), (4386, 1964, 78.0), (4392, 1963, 78.0)],
                w=7, h=6, name='진입 굴', seed=11)
# 입구 바깥쪽 불규칙(위로 갈수록 좁게) — 이미 아치. 바깥 물받이 웅덩이: 입구에서 10칸 안쪽 남쪽 가장자리 3×4(수면 = 바닥 높이)
catch = np.zeros((b.nz, b.nx), bool)
for x in range(4323, 4327):
    for z in range(1979, 1982): catch[z-b.z0, x-b.x0] = True
# 굴 바닥 높이(4316,73.0)–(4332,74.0) 사이 → 서는 높이 73.5, 웅덩이 수면은 바닥 블록보다 1칸 낮게(턱 1칸)
for x in range(4323, 4327):
    for z in range(1979, 1982):
        for yy in (73, 74, 75): 
            if P['solid'][b.get(x, yy, z)] and yy > 72: b.put(x, yy, z, ST['cave_air'], tag=1)
cv.pool(catch, 72, depth=2, light_rate=0.3)
cv.marks.append(('입구', 4314, mouth_g+1, 1977, f'입구 M1: 서벽 산록 발치 젖은 바위 틈, 안쪽 10칸 물받이 웅덩이(바닥 높이와 같은 수면, 턱으로 막힘)'))
OUT['입구'] = dict(M1=(4314, mouth_g+1, 1977), 굴길이=79)

# ================================================================ 오르기 구간
def wall_cell(t_ys, ang, outward_extra=1):
    """Y=t_ys 단면에서 ang 방향 벽 바로 안(홀 칸) → 축 정렬 바깥 방향 한 칸(벽 속) = 굴뚝 칸"""
    iy = t_ys-b.y0; cx, cz = CX[iy], CZ[iy]; air2 = hall[iy]
    thr = math.radians(ang); rr_ = 1.0; last = None
    while rr_ < 60:
        x = cx+rr_*math.sin(thr); z = cz-rr_*math.cos(thr)
        ix, iz = int(math.floor(x))-b.x0, int(math.floor(z))-b.z0
        if not air2[iz, ix]: break
        last = (ix+b.x0, iz+b.z0); rr_ += 0.5
    ax = int(round(ang/90)) % 4
    wall = {0: 'N', 1: 'E', 2: 'S', 3: 'W'}[ax]
    dx, dz = DIRS[wall]
    return (last[0]+dx*outward_extra, last[1]+dz*outward_extra), wall

def connect(px, pz, y, wall, maxn=6):
    return cv.connect(px, pz, y, OPP[wall], maxn=maxn)
def connect_old(px, pz, y, wall, maxn=5):
    """굴뚝 칸(px,pz)에서 홀 쪽(wall 반대)으로 y 높이 빈 길을 홀 공기를 만날 때까지 판다"""
    dx, dz = DIRS[OPP[wall]]
    for i in range(1, maxn+1):
        x, z = px+dx*i, pz+dz*i
        if hall[y-b.y0, z-b.z0, x-b.x0] and not P['solid'][b.get(x, y, z)]: break
        for yy in (y, y+1, y+2):
            if not b.lock[yy-b.y0, z-b.z0, x-b.x0]: b.put(x, yy, z, ST['cave_air'], tag=1)
        if not P['full'][b.get(x, y-1, z)]: b.put(x, y-1, z, ST['stone'], tag=5)
        cv.walk.append((x, y, z, '이음'))

climbs = {}
# S1 끝 덩굴 11칸: S1 끝(91) → P2 시작 끝(102)
(cx1, cz1), wall1 = wall_cell(91, 26)
climbs['S1 덩굴'] = cv.climb(cx1, cz1, 91, 102, wall1, kind='vine', name='S1 덩굴')
connect(cx1, cz1, 91, wall1); connect(cx1, cz1, 102, wall1)
# S2 덩굴 굴뚝: P2(102) → P3(127), P2·P3 겹침(θ104)
(cx2, cz2), wall2 = wall_cell(127, 104)
climbs['S2 덩굴'] = cv.climb(cx2, cz2, 102, 127, wall2, kind='vine', name='S2 덩굴')
connect(cx2, cz2, 102, wall2); connect(cx2, cz2, 127, wall2)
# S4 걷는 길: P4(155) → P5(188) 사다리, 기둥 북쪽 θ279
(cx4, cz4), wall4 = wall_cell(188, 279)
climbs['S4 사다리'] = cv.climb(cx4, cz4, 155, 188, wall4, kind='ladder', name='S4 사다리')
connect(cx4, cz4, 155, wall4); connect(cx4, cz4, 188, wall4)
log('오르기', climbs)

# S3 벽 속 경사 굴: P3 남벽(θ185, Y127) → 남서 → 서벽 채광창 W1 → 되돌아 P4(θ250, Y155)
(sx3, sz3), w3 = wall_cell(127, 185, 0)
(ex3, ez3), w3e = wall_cell(155, 250, 0)
s3 = cv.tunnel([(sx3, sz3, 127.0), (sx3-3, sz3+6, 128.0), (4395, 1993, 132.0), (4380, 1997, 137.0), (4370, 1996, 140.0), (4364, 1993, 142.0),
                (4361, 1988, 143.5), (4364, 1983, 145.0), (4372, 1978, 147.5), (4382, 1973, 151.0), (ex3-3, ez3+1, 154.5), (ex3, ez3, 155.0)], w=5.5, h=5, name='S3 벽 속 굴', seed=23)
L3 = 0
OUT['S3'] = dict(시작=(sx3, 127, sz3), 끝=(ex3, 155, ez3))
# 채광창 W1: (4362,1993,142) 에서 서쪽으로 바깥 공기까지
wx = 4360
s3f = {k: v for k, v in s3.items()}
wy = s3f.get((4369, 1997), s3f.get((4370, 1997), 140.0))
win = cv.tunnel([(4369, 1997, wy), (4360, 1999, wy), (4348, 2000, wy), (4330, 2000, wy)], w=5, h=5, name='W1 곁굴', seed=24)
# 창 턱 1칸: 바깥 공기와 맞닿은 첫 칸 앞에 턱
wyi = int(math.floor(wy))
for x in range(4362, 4328, -1):
    gx = gorig[2000-b.z0, x-b.x0]
    if gx < wyi:   # 바깥
        for z in range(1998, 2003):
            if P['air'][b.get(x+1, wyi, z)]: b.put(x+1, wyi, z, ST['mcobble'], tag=13)
        cv.marks.append(('창', x, wyi+1, 2000, f'채광창 W1(Y{wyi+1}, 서벽): 서쪽 저지·툰드라·북부 설산 방향 조망, 턱 1칸'))
        OUT['W1'] = (x, wyi+1, 2000)
        break

# P2 북벽 곁굴 S1 수정 굴(15칸)
(qx, qz), qw = wall_cell(102, 48, 0)
crys = cv.tunnel([(qx, qz, 102.0), (qx+2, qz-5, 102.0), (qx+1, qz-11, 102.5), (qx-1, qz-15, 103.0)], w=4.5, h=4, name='수정 굴', seed=25)
S('amethyst_cluster', facing='up', waterlogged='false'); S('large_amethyst_bud', facing='up', waterlogged='false')
P = props()
for (x, z), H in crys.items():
    if z <= qz-9:
        y = int(math.floor(H))
        h_ = (x*31+z*17) % 6
        if h_ == 0: b.put(x, y-1, z, ST['calcite'], tag=12); b.put(x, y, z, S('amethyst_cluster', facing='up', waterlogged='false'), tag=12)
        elif h_ == 1: b.put(x, y-1, z, S('amethyst_block'), tag=12); b.put(x, y, z, S('large_amethyst_bud', facing='up', waterlogged='false'), tag=12)
        elif h_ == 2: b.put(x, y-1, z, ST['calcite'], tag=12)
cv.marks.append(('곁굴', qx-1, 103, qz-14, '곁굴 S1 수정 굴(P2 북벽, 15칸): 자수정·방해석, 보상 자리'))

# ================================================================ P6 샘 방(북북서 벽 속, 수면 206) + S5 덩굴 + S6 균열 선반
ys6 = 206
room = np.zeros(b.V.shape, bool)
rc = (4409, 1941)
rn = noise3(b.X, b.Y, b.Z, 5, SEED+41)
rm = (np.hypot((Xg-rc[0])/7.5, (Zg-rc[1])/5.5)*(1+0.18*rn) <= 1) & (Yg >= ys6-2) & (Yg <= ys6+6)
# 방 → 홀 입구(남쪽)
mouth6 = (np.abs(Xg-4412) <= 3) & (Zg >= rc[1]) & (Zg <= 1950) & (Yg >= ys6+1) & (Yg <= ys6+5)
cv.carve(rm | mouth6)
# 방 바닥: 서쪽 반 = 걷는 바닥(서는 207), 동쪽 반 = 웅덩이(수면 206, 깊이 3), 샘 = 북동 벽 원천 3칸
fl6 = rm[ys6-b.y0]
poolm6 = fl6 & (b.X[None, :] >= 4411)
walk6 = fl6 & ~poolm6
for y in range(ys6-3, ys6+1):
    b.V[y-b.y0][walk6 | poolm6] = ST['stone']
b.V[ys6-b.y0][walk6] = ST['mcobble']
cv.pool(poolm6, ys6, depth=3, light_rate=0.2)
for (x, z) in ((4415, 1937), (4416, 1938), (4416, 1939)):
    b.put(x, ys6, z, ST['src'], tag=2)
cv.marks.append(('샘', 4416, ys6, 1938, '물 근원: P6 샘 방 북동 벽 바위 틈(원천 3칸, 정상 균열로 스미는 빗물이 모이는 틈) → P6 → F5 → P5'))
for (x, z) in zip(*np.nonzero(walk6)[::-1]):
    cv.walk.append((int(x+b.x0), ys6+1, int(z+b.z0), 'P6'))
# P6 넘침: 방 입구 쪽 웅덩이 남쪽 끝 → P5
zz6, xx6 = np.nonzero(poolm6)
zs = zz6.max()+b.z0
lip6 = [(int(x+b.x0), zs+1) for x in xx6[zz6 == zz6.max()]][:4]
for (x, z) in LIP6:
    for zz_ in range(zs+1, zs+1):
        pass
    # 넘침 칸 앞 바닥 비움
    b.put(x, ys6, z, AIR, tag=1, force=True)
# P5 가 F5 를 받는지: 깊이 확인은 아래 fall 결과로
falls['F5 P6→P5'] = cv.fall(LIP6, ys6)
# 옛 바람 사원 흔적: 방 서쪽 벽 이끼 석벽 조각
for (x, y, z) in ((4402, 207, 1940), (4402, 208, 1940), (4402, 207, 1941), (4403, 207, 1943), (4402, 209, 1939)):
    if P['solid'][b.get(x-1, y, z)] or True:
        b.put(x, y, z, S('mossy_stone_bricks') if (x+y) % 2 else S('cracked_stone_bricks'), tag=12)
cv.marks.append(('곁굴', 4403, 207, 1941, '옛 바람 사원 흔적: P6 샘 방 서쪽 벽의 무너진 이끼 석벽 조각'))
# S5 덩굴: P5(188) → P6(207), θ328 서북 벽
(cx5, cz5), wall5 = wall_cell(188, 320)
climbs['S5 덩굴'] = cv.climb(cx5, cz5, 188, 207, wall5, kind='vine', name='S5 덩굴')
connect(cx5, cz5, 188, wall5)
# 굴뚝 꼭대기 → P6 방 서쪽 바닥으로
dxa, dza = DIRS[OPP[wall5]]
cv.tunnel([(cx5+0.5, cz5+0.5, 207.0), (4405, 1942, 207.0)], w=3, h=3, name='S5 이음', seed=26)
# S6: P6 방 → 돔 북벽을 따라 동쪽으로 오르는 선반(207→212) → 균열 북쪽 벽 사다리(212→217)
s6 = cv.tunnel([(4405, 1940, 207.0), (4408, 1946, 207.5), (4413, 1949, 209.0), (4418, 1951, 210.5), (4423, 1953, 212.0), (4424.5, 1953.5, 212.0)], w=4, h=4, name='S6 균열 선반', seed=27)
climbs['S6 사다리'] = cv.climb(4424, 1953, 212, 217, 'N', kind='ladder', name='S6 사다리', arrive='S')
OUT['P6'] = dict(수면Y=ys6, 방중심=rc)

# ================================================================ 뛰어내리는 자리(턱 틈) — 위 단 바깥 가장자리 중 아래 단 웅덩이로 떨어지는 칸
def jump_spot(t_up_walk, ys_up, low_pool, ys_low, ang, cxz, avoid):
    """위 단 걷는 칸 가장자리 바깥 칸(공기) 중 수직 아래가 아래 웅덩이(가장자리 1칸 안쪽)이고 사이가 빈 칸 2개"""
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
    return best[:2]
avoid = np.zeros((b.nz, b.nx), bool)
for k_, v in falls.items():
    for (x, y, z, _) in v:
        avoid[max(z-2-b.z0, 0):z+3-b.z0, max(x-2-b.x0, 0):x+3-b.x0] = True
for (x, z) in [(X_RIM5, zz_) for zz_ in COLZ]: avoid[z-3-b.z0:z+4-b.z0, x-3-b.x0:x+4-b.x0] = True
jumps = {}
for up, low, ang in (('P2', 'P1', 75), ('P3', 'P2', 100), ('P4', 'P3', 192), ('P5', 'P4', 262)):
    lp = p1 if low == 'P1' else T[low]['pool']
    ysl = 77 if low == 'P1' else T[low]['ys']
    js = jump_spot(T[up]['walkm'], T[up]['ys'], lp, ysl, ang, T[up]['c'], avoid)
    jumps[f'{up}→{low}'] = js
    # 턱 틈: 해당 걷는 칸 바깥 가장자리 턱(parapet) 이 없게 표시
    for (_, x, z, qx, qz) in js:
        for yy in (T[up]['ys']+1, T[up]['ys']+2):
            if b.tag[yy-b.y0, qz-b.z0, qx-b.x0] == 13: b.put(qx, yy, qz, ST['cave_air'], tag=1)
    if js: cv.marks.append(('낙하', js[0][3], T[up]['ys']+1, js[0][4], f'뛰어내리는 자리 {up}→{low}({T[up]["ys"]-ysl}칸, 받는 웅덩이 깊이 {5 if low == "P1" else 3})'))
OUT['뛰어내리는자리'] = jumps
for js in jumps.values():
    for (_, x, z, qx, qz) in js:
        for yy in range(60, 232):
            if b.y0 <= yy < b.y1 and P['air'][b.get(qx, yy, qz)]: b.lock[yy-b.y0, qz-b.z0, qx-b.x0] = True
for z, x in zip(*np.nonzero(crack2)):
    col = b.V[:, z, x]; lk = P['air'][col]; lk[:79-b.y0] = False; b.lock[:, z, x] |= lk

# 단 가장자리 턱(뛰는 자리·넘침 칸 제외)
skipc = set()
for js in jumps.values():
    for (_, x, z, qx, qz) in js: skipc.add((x, z))
for n_ in ('P2', 'P3', 'P4', 'P5'):
    t = T[n_]
    feet = {(int(x+b.x0), int(z+b.z0)): float(t['ys']+1) for z, x in zip(*np.nonzero(t['walkm']))}
    cv.parapet(feet, skip=skipc)
# 균열 둘레 정상 끊긴 바위 턱(뛰어들 자리 2곳 제외: 서쪽 끝·동쪽 끝)
gnow = ground(b)
ringc = nd.binary_dilation(crack2, iterations=2) & ~nd.binary_dilation(crack2, iterations=1)
nlip = 0
for z, x in zip(*np.nonzero(ringc)):
    X_, Z_ = x+b.x0, z+b.z0
    if X_ <= 4410 or X_ >= 4430 or (4423 <= X_ <= 4427 and Z_ <= 1955): continue   # 뛰어들 자리·S6 사다리 나오는 곳
    if (X_*7+Z_*3) % 4 == 0: continue          # 끊김
    gy = gnow[z, x]
    if gy < 210: continue
    h = 1+int((X_+Z_) % 5 == 0)
    for kk in range(1, h+1):
        if P['air'][b.V[gy+kk-b.y0, z, x]] or P['plant'][b.V[gy+kk-b.y0, z, x]]:
            b.V[gy+kk-b.y0, z, x] = ST['mcobble'] if (X_+kk) % 3 == 0 else ST['andesite']; b.tag[gy+kk-b.y0, z, x] = 13; nlip += 1
OUT['균열둘레턱'] = nlip

# ================================================================ 물 봉인·젖은 바위·빛
P = props()
n_seal = cv.seal()
log('봉인', n_seal)
_sl = np.array(cv.sealed) if getattr(cv, 'sealed', None) else np.zeros((0, 3), int)
OUT['봉인_Y분포'] = {str(k): int(v) for k, v in zip(*np.unique(_sl[:, 1], return_counts=True))} if len(_sl) else {}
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
            bubble=dict(cells=[(X_RIM5, zz_) for zz_ in COLZ], y0=ys4-3, y1=ys5), tiers={n_: T[n_]['ys'] for n_ in T}, mouth=OUT['입구']['M1'],
            crack=dict(c=(4420, 1958), col=np.argwhere(crack2).tolist()), summit_goal=list(map(int, climbs['S6 사다리'][1])),
            shape_ys=[85, 95, 110, 120, 135, 145, 165, 175, 195])
np.save(ED/'04-1B_동굴1_carved.npy', np.packbits(cv.carved))
(ED/'04-1B_동굴1_meta.json').write_text(json.dumps(meta, ensure_ascii=False), encoding='utf8')
n = save_edits(b, ED/'04-1B_편집_동굴1.npz')
OUT['바뀐칸'] = n
(QA/'04-1B_설계_동굴1.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)), encoding='utf8')
log('끝', n)
