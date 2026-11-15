"""04-1E 설계: 고원② 이어진 방형 폭포 동굴을 04-1B 설계(04-1B_설계_동굴2.py) 그대로 '가로 2배·천장 1.5배'로 다시 만든다. 월드 쓰기 없음.
- 시작: 백업/04-1E → 옛 동굴(04-1B 편집 칸, E5·E2 복구 tag 9 제외) 메움 → 새 동굴. 검토 흠 ①(S1 곧은 곁굴)은 메움으로 없어지고 새 S1은 굽은 굴, ②(입구 굴·문 통로 곧음)는 굽은 노이즈 굴, ③(E5 동쪽 절벽 그늘 막힌 틈)은 그늘 밑 공기를 둘레 암반으로 메움
- 배율: 가로 SC=2, 좌표는 04-1B 입구 굴 안쪽 끝 A=(5370,2234) 기준 2배 후 북쪽 12칸(남쪽 절벽 두께 8칸 때문)
- 세로: 방 높이 1.5배, 수면 R1 81 R2 111 R3 139 R4 173 R5 193(문간 80) — 위·아래 방 사이 5칸을 지키려고 R2·R3·R4 +2, R5 −2
- 껍질 잠금: 바깥 공기까지 수평 8칸(+0–2 노이즈), 정상 지면까지 5칸, SE 위성 부지(+2칸, 지면−12 위), 길·인공 블록. 방끼리 5칸(방을 팔 때만)
출력: Editing/04-1E_편집_동굴2.npz, Editing/04-1E_동굴2_meta.json, QA/04-1E_설계_동굴2.json
실행: python -I Source/04-1E_설계_동굴2.py"""
import sys, json, time, math
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41e import *

t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
SEED = 42201
SC = 2.0; VS = 1.5
A = (5370, 2234); SH = (0, -12)
def T(x, z): return (A[0]+SC*(x-A[0])+SH[0], A[1]+SC*(z-A[1])+SH[1])
def Ti(x, z): a, c = T(x, z); return int(round(a)), int(round(c))
KN = [(64, 64), (80, 80), (81, 81), (109, 111), (137, 139), (171, 173), (195, 193), (226, 226), (240, 240)]
def ym(y): return float(np.interp(y, [k[0] for k in KN], [k[1] for k in KN]))
def TP(p): a, c = T(p[0], p[1]); return (a, c, ym(p[2]))
SITE = (5405, 2105, 5453, 2153)
b = Box('동굴2', 5262, 2076, 5602, 2302, 64, 240, src=BKE)
OUT = dict(배율=dict(가로=SC, 세로=VS), 기준=A, 이동=SH, 변경점=[])
YS = dict(R1=81, R2=111, R3=139, R4=173, R5=193, 문간=80)

# ================================================================ 옛 동굴 메움 + 흠 ③
OUT['옛동굴메움'], oldm = fill_old_cave(b, '동굴2', SEED+900)
log('옛 동굴 메움', OUT['옛동굴메움'])
P = props()
Yg, Zg, Xg = b.grids()
f3 = (Xg >= 5562) & (Xg <= 5581) & (Zg >= 2164) & (Zg <= 2188) & (Yg >= 108) & (Yg <= 123)
sol = P['solid'][b.V] & ~P['plant'][b.V]
above = np.flip(np.maximum.accumulate(np.flip(sol, 0), 0), 0)       # 위에 고체가 있는 칸
roof = np.zeros_like(above); roof[:-1] = above[1:]
fill3 = f3 & P['air'][b.V] & roof
RM = rock_noise(b, SEED+903)
b.V[fill3] = RM[fill3]; b.tag[fill3] = 9
OUT['흠3_메움'] = int(fill3.sum())
log('흠3 메움', int(fill3.sum()))

cv = Cave(b, SEED)
P = props()
gorig = ground(b)
lockS, dcl, _g = shell(b, cliff=8.0, roof=5.0, seed=SEED)
site = np.zeros((b.nz, b.nx), bool)
site[SITE[1]-2-b.z0:SITE[3]+3-b.z0, SITE[0]-2-b.x0:SITE[2]+3-b.x0] = True
lock_site = site[None] & (Yg >= gorig[None]-12)
prot = protect_mask(b)
b.lock |= lockS | lock_site | prot
def unlock(m3): b.lock &= ~(m3 & ~prot & ~lock_site)

# ================================================================ 방
SEP = np.zeros(b.V.shape, bool)
def room(name, c, rx, rz, ang, ys, H, seed, amp=(0.16, 0.08, 0.04), dome=3.0, extra=None, ymax=None):
    pad = int(max(rx, rz)*1.5)+6
    xs = np.arange(int(c[0])-pad, int(c[0])+pad+1); zs = np.arange(int(c[1])-pad, int(c[1])+pad+1); ys_ = np.arange(ys+1, ys+int(H*1.3)+8)
    Yv, Zv, Xv = np.meshgrid(ys_, zs, xs, indexing='ij')
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    u = (Xv-c[0])*ca+(Zv-c[1])*sa; v = -(Xv-c[0])*sa+(Zv-c[1])*ca
    n = 1+amp[0]*noise3(xs, ys_, zs, 32, seed, sy=18)+amp[1]*noise3(xs, ys_, zs, 12, seed+1, sy=13)+amp[2]*noise3(xs, ys_, zs, 3.0, seed+2)
    r = np.hypot(u/rx, v/rz)/n
    t = (Yv-ys-1)/H
    hcap = 1+0.25*noise3(xs, [0.0], zs, 18, seed+3)[0][None]
    prof = np.clip(1-np.clip(t/hcap, 0, 9)**dome, 0, 1)**0.5
    m = (r <= np.maximum(prof, 0.0)) & (t >= 0)
    if extra is not None: m |= extra(Xv, Yv, Zv)
    if ymax is not None: m &= Yv <= ymax
    M = np.zeros(b.V.shape, bool)
    xi0, zi0, yi0 = xs[0]-b.x0, zs[0]-b.z0, ys_[0]-b.y0
    sl = (slice(max(yi0, 0), yi0+len(ys_)), slice(max(zi0, 0), zi0+len(zs)), slice(max(xi0, 0), xi0+len(xs)))
    M[sl] = m[max(-yi0, 0):, max(-zi0, 0):, max(-xi0, 0):][:M[sl].shape[0], :M[sl].shape[1], :M[sl].shape[2]]
    M0 = M.copy()
    M &= ~b.lock & ~SEP
    cv.carve(M)
    floor2 = M[ys+1-b.y0]
    for y in range(ys-3, ys+1):
        mm = floor2 & ~P['solid'][b.V[y-b.y0]] & ~b.lock[y-b.y0]
        b.V[y-b.y0][mm] = ST['stone']
    for z, x in zip(*np.nonzero(floor2)):
        cv.walk.append((int(x+b.x0), ys+1, int(z+b.z0), name))
    return M, floor2, int((M0 & ~M).sum())

ROOMS = {}; CLIP = {}; RCEN = {}
def lobe(cx, cz, rx, rz, ylo=None, yhi=None):
    X_, Z_ = T(cx, cz)
    def f(Xv, Yv, Zv):
        m = np.hypot((Xv-X_)/(rx*SC), (Zv-Z_)/(rz*SC)) <= 1
        if ylo is not None: m &= Yv >= ylo
        if yhi is not None: m &= Yv <= yhi
        return m
    return f
def add_room(name, c0, rx, rz, ang, H0, seed, amp, dome, extra=None, ymax=None):
    c = T(*c0); RCEN[name] = c
    M, f2, nclip = room(name, c, rx*SC, rz*SC, ang, YS[name], H0*VS, seed, amp, dome, extra, ymax)
    ROOMS[name] = (M, f2); CLIP[name] = nclip
    SEP[:] |= nd.binary_dilation(M, iterations=5) & ~M
    return M
add_room('R1', (5381, 2230), 16, 9, -12, 14, SEED+11, (0.18, 0.09, 0.04), 2.2, extra=lobe(5398, 2230, 3.5, 3.2, yhi=82+13), ymax=102)
def r2x(Xv, Yv, Zv):
    return lobe(5396, 2224, 4.5, 6.0, 120, 136)(Xv, Yv, Zv) | lobe(5409, 2233, 3.5, 3.0, 124, 142)(Xv, Yv, Zv)
add_room('R2', (5404, 2226), 8, 12.5, 12, 27, SEED+12, (0.20, 0.12, 0.05), 4.0, extra=r2x, ymax=160)
add_room('R3', (5398, 2199), 21, 6.2, 4, 17, SEED+13, (0.12, 0.10, 0.05), 6.0, ymax=164)
def r4x(Xv, Yv, Zv):     # 서쪽 덧방(기포 굴뚝 출구) + 윗단면이 둥글어지지 않게 북동 감실
    return lobe(5418, 2195.5, 6.2, 4.6, yhi=174+21)(Xv, Yv, Zv) | lobe(5446, 2184, 4.0, 3.2, 186, 197)(Xv, Yv, Zv)
add_room('R4', (5436, 2191), 16, 9.5, -20, 19, SEED+14, (0.17, 0.08, 0.06), 2.6, extra=r4x, ymax=205)
add_room('R5', (5434, 2218), 12.5, 10.5, 30, 17, SEED+15, (0.15, 0.09, 0.05), 1.8, ymax=218)
for k, (M, f2) in ROOMS.items(): log(k, '공기', int(M.sum()), '바닥', int(f2.sum()), '잘림', CLIP[k])
OUT['방_잘림칸'] = CLIP

# ================================================================ 웅덩이
def blob(cx, cz, rx, rz, seed, amp=0.18):
    X_, Z_ = T(cx, cz)
    return np.hypot((b.X[None, :]-X_)/(rx*SC), (b.Z[:, None]-Z_)/(rz*SC))*(1+amp*noise2(b.X, b.Z, 8, seed)) <= 1
POOLS = {}
def make_pool(name, m2, ys, depth=3):
    m2 = m2 & ROOMS[name][1] if name in ROOMS else m2
    cv.pool(m2, ys, depth=depth, light_rate=0.12)
    POOLS[name] = (m2, ys)
    return m2
make_pool('R1', blob(5392, 2230, 6.5, 4.5, SEED+21) | blob(5397, 2230, 2.4, 2.2, SEED+22, 0.05), YS['R1'])
make_pool('R2', blob(5401, 2218, 5.5, 4.2, SEED+23), YS['R2'])
make_pool('R3', blob(5399, 2195.5, 15, 2.6, SEED+24, 0.10) | blob(5416, 2196, 2.5, 3.6, SEED+25, 0.05), YS['R3'])
make_pool('R4', blob(5422, 2197, 4.5, 3.4, SEED+26) | blob(5430, 2198, 4.0, 2.8, SEED+27), YS['R4'])
make_pool('R5', blob(5432, 2214, 4.2, 3.6, SEED+28, 0.12), YS['R5'])
for k, (m2, ys) in POOLS.items(): log('웅덩이', k, int(m2.sum()))

# ================================================================ 기포 굴뚝(R3 동쪽 끝 물굴 → R4 서쪽 웅덩이), 4칸
ys1, ys2, ys3, ys4, ys5 = YS['R1'], YS['R2'], YS['R3'], YS['R4'], YS['R5']
BX, BZ = Ti(5420, 2196)
COL = [(BX, BZ-1), (BX, BZ), (BX, BZ+1), (BX, BZ+2)]
LX0 = Ti(5417, 0)[0]; LX1 = Ti(5421, 0)[0]; LXr = Ti(5418, 0)[0]
LZ0 = Ti(0, 2193)[1]; LZ1 = Ti(0, 2200)[1]
for x in range(LX0, LX1+1):
    for z in range(LZ0, LZ1+1):
        for y in range(ys3-3, ys3+8):
            if x >= LXr and y >= ys3+1:
                b.put(x, y, z, ST['stone'], tag=6, force=True); b.lock[y-b.y0, z-b.z0, x-b.x0] = True
for x in range(LX0, BX):
    for z in range(BZ-2, BZ+4):
        for y in range(ys3-2, ys3+1): b.put(x, y, z, ST['src'], tag=2, force=True)
        b.put(x, ys3-3, z, ST['stone'], tag=2, force=True)
cv.bubble(COL, ys3-3, ys4)
for (x, z) in COL:
    for dx in (-2, -1, 0, 1, 2):
        for dz in (-2, -1, 0, 1, 2):
            for y in range(ys4-2, ys4+1):
                if not b.lock[y-b.y0, z+dz-b.z0, x+dx-b.x0]: b.put(x+dx, y, z+dz, ST['src'], tag=2)
            b.put(x+dx, ys4+1, z+dz, ST['cave_air'], tag=1); b.put(x+dx, ys4+2, z+dz, ST['cave_air'], tag=1)
cv.marks.append(('기포', LX0, ys3+1, BZ, f'기포 굴뚝(4칸): R3 동쪽 커튼 뒤로 헤엄쳐 낮은 턱 밑 물굴로 들어가면 어두운 바위 굴뚝 {ys4-ys3}칸을 솟아 R4 웅덩이(Y{ys4})로'))

# ================================================================ 폭포(위 웅덩이 → 바위 속 원천 물길 → 아래 방 틈), 폭 2배
def conduit(path3, width_axis=None, width=1):
    cells = []
    for (a, c) in zip(path3[:-1], path3[1:]):
        n = max(abs(c[0]-a[0]), abs(c[1]-a[1]), abs(c[2]-a[2]))
        for s in range(n+1):
            cells.append((int(round(a[0]+(c[0]-a[0])*s/max(n, 1))), int(round(a[1]+(c[1]-a[1])*s/max(n, 1))), int(round(a[2]+(c[2]-a[2])*s/max(n, 1)))))
    for (x, y, z) in cells:
        for w in range(-(width//2), width-width//2):
            xx, zz = (x+w, z) if width_axis == 'x' else (x, z+w)
            b.put(xx, y, zz, ST['src'], tag=2, force=True)
    return cells
def ceil_at(M, x, z, ylo):
    col = M[:, z-b.z0, x-b.x0]; ys_ = np.nonzero(col)[0]
    return int(ys_.max()+b.y0) if len(ys_) else ylo
falls = {}
# F1 R2 → R1: 천장 틈 폭 6
cR1 = ROOMS['R1'][0]
f1x, f1z = Ti(5393, 2230)
yc1 = ceil_at(cR1, f1x, f1z, 95)
p2x, p2z = Ti(5400, 2219)
conduit([(p2x, ys2-3, p2z), (p2x, yc1+3, p2z), (f1x, yc1+3, p2z), (f1x, yc1+3, f1z), (f1x, yc1+1, f1z)], width_axis='z', width=1)
lips1 = [(f1x, z) for z in range(f1z-3, f1z+3)]
for (x, z) in lips1:
    b.put(x, yc1+1, z, ST['src'], tag=2, force=True)
    for y in range(yc1+1, yc1+1): pass
falls['F1 R2→R1'] = cv.fall(lips1, yc1)
for (x, z) in lips1: b.put(x, yc1, z, ST['fall'], tag=3, force=True)
# F2 R3 → R2: R3 웅덩이 → 아래 → 남쪽 → R2 북벽 틈 폭 6
y_f2 = int(round(ym(131)))
f2x, f2z0 = Ti(5399, 2196)
_, f2z1 = Ti(0, 2212)
conduit([(f2x, ys3-3, f2z0), (f2x, y_f2, f2z0), (f2x, y_f2, f2z1)], width=1)
zz_ = f2z1+1
while not ROOMS['R2'][0][y_f2-b.y0, zz_-b.z0, f2x-b.x0] and zz_ < f2z1+40:
    for w in range(-3, 3): b.put(f2x+w, y_f2, zz_, ST['src'], tag=2, force=True)
    zz_ += 1
lips2 = [(f2x+w, zz_) for w in range(-3, 3)]
falls['F2 R3→R2'] = cv.fall(lips2, y_f2)
# F3 R4 → R3: 천장 틈 한 줄 커튼(폭 14)
cR3 = ROOMS['R3'][0]
CUX = Ti(5416, 0)[0]
curt = [(CUX, z) for z in range(Ti(0, 2194)[1], Ti(0, 2194)[1]+14)]
yc3 = min(max(ceil_at(cR3, CUX, z, ys3+12) for (_, z) in curt), ys4-5)
p4x, p4z = Ti(5422, 2199)
conduit([(p4x, ys4-3, p4z), (p4x, yc3+2, p4z), (CUX, yc3+2, p4z), (CUX, yc3+1, p4z)], width=1)
for (x, z) in curt:
    b.put(x, yc3+1, z, ST['src'], tag=2, force=True)
    for y in range(ys3+1, yc3+1):
        if P['solid'][b.get(x, y, z)] and not b.lock[y-b.y0, z-b.z0, x-b.x0]: b.put(x, y, z, ST['cave_air'], tag=1)
falls['F3 R4→R3'] = cv.fall(curt, yc3)
for (x, z) in curt: b.put(x, yc3, z, ST['fall'], tag=3, force=True)
# F4 R5 → R4: R5 웅덩이 → 남쪽 → R4 북벽 틈 폭 6
y_f4 = int(round(ym(187)))
f4x, f4z0 = Ti(5432, 2211)
_, f4z1 = Ti(0, 2204)
conduit([(f4x, ys5-3, f4z0), (f4x, y_f4, f4z0), (f4x, y_f4, f4z1)], width=1)
zz_ = f4z1-1
while not ROOMS['R4'][0][y_f4-b.y0, zz_-b.z0, f4x-b.x0] and zz_ > f4z1-40:
    for w in range(-3, 3): b.put(f4x+w, y_f4, zz_, ST['src'], tag=2, force=True)
    zz_ -= 1
lips4 = [(f4x+w, zz_) for w in range(-3, 3)]
falls['F4 R5→R4'] = cv.fall(lips4, y_f4)
def ensure_landing(fname, ys_low, lips, ys_top):
    for it in range(5):
        ends = falls[fname]; bad = [e for e in ends if e[3] != 'water']
        if not bad: return it
        for (x, y, z, nm_) in bad:
            if y <= ys_low:
                for dx in (-2, -1, 0, 1, 2):
                    for dz in (-2, -1, 0, 1, 2):
                        for yy in range(ys_low-2, ys_low+1): b.put(x+dx, yy, z+dz, ST['src'], tag=2, force=True)
                        b.put(x+dx, ys_low-3, z+dz, ST['stone'], tag=2, force=True)
            else:
                for yy in range(ys_low+1, y+1):
                    if not b.lock[yy-b.y0, z-b.z0, x-b.x0]: b.put(x, yy, z, ST['cave_air'], tag=1)
        falls[fname] = cv.fall(lips, ys_top)
    return 9
OUT['폭포보정'] = dict(F2=ensure_landing('F2 R3→R2', ys2, lips2, y_f2), F3=ensure_landing('F3 R4→R3', ys3, curt, yc3),
                      F1=ensure_landing('F1 R2→R1', ys1, lips1, yc1), F4=ensure_landing('F4 R5→R4', ys4, lips4, y_f4))
for (x, z) in curt: b.put(x, yc3, z, ST['fall'], tag=3, force=True)
for (x, z) in lips1: b.put(x, yc1, z, ST['fall'], tag=3, force=True)
OUT['폭포'] = {k: [(int(a), int(c), int(d), e) for (a, c, d, e) in v] for k, v in falls.items()}
log('폭포 끝', {k: sorted(set(e[3] for e in v)) for k, v in falls.items()})
cv.marks.append(('샘', int(RCEN['R5'][0]), ys5, int(RCEN['R5'][1]), '물 근원: R5 운석 구멍으로 스민 빗물이 모인 충돌 웅덩이 → 바위 속 물길 → R4'))

# ================================================================ 길
MX, MZ = 5350, 2252
mg = int(gorig[2256-b.z0, 5346-b.x0])
ent_pts = meander([(5342, 2260, mg+1.0), (5350, 2252, 81.0), (5355, 2242, 81.0), (5359, 2232, 81.5), (5363, 2223, 82.0), (5368, 2218, 82.0)], 3.0, SEED+131, step=5)
tube = np.zeros((b.nz, b.nx), bool)
for (x, z, h) in ent_pts: tube |= np.hypot(b.X[None, :]-x, b.Z[:, None]-z) <= 9
unlock((np.hypot(Xg-MX, Zg-MZ) <= 22) & (Yg <= 100) | tube[None] & (Yg <= 100))
ent = cv.tunnel(ent_pts, w=6.5*SC, h=6*SC, name='입구 굴', seed=31)
L_ent = sum(math.dist(a[:2], c[:2]) for a, c in zip(ent_pts[1:-1], ent_pts[2:]))
cv.marks.append(('입구', MX, 81, MZ, '입구 M2: 옛 남동 사다리 자리 남서벽 발치 젖은 바위 아치(폭 약 13·높이 12) — R10 흙길 끝과 바로 이어짐'))
OUT['입구'] = dict(M2=(MX, 81, MZ), 굴길이_M2부터=round(L_ent, 1), 굴길이_04_1B=24.6)
def TPs(pts, need=17.0):
    """2배 좌표 + 절벽에 가까우면 안쪽으로(굴 폭 반 + 굽이 + 껍질 8)"""
    return fit_inside(b, dcl, [TP(p) for p in pts], need)
t1a = cv.shelf(meander(TPs([(5369, 2236.5, 82.0), (5376, 2238, 84.0), (5384, 2238.5, 87.0), (5392, 2238.5, 90.0), (5396, 2239.5, 92.0)]), 2.0, SEED+132), width=(4*SC, 5.5*SC), name='T1 선반', clear=6)
t1b = cv.tunnel(meander(TPs([(5396, 2239.5, 92.0), (5404, 2245, 94.5), (5414, 2245, 97.5), (5421, 2238, 100.5), (5421, 2228, 104.0), (5416, 2220, 107.0), (5409, 2221, 110.0)]), 2.5, SEED+133),
                w=5.5*SC, h=7.5, name='T1 굴', seed=32)
# W2 채광창: R2 남쪽 → 남벽 바깥까지
w_pts = TPs([(5405, 2236, 110.0), (5406, 2243, 111.5), (5407, 2250, 113.0)])
wx_, wz_ = w_pts[-1][0], w_pts[-1][1]
while wz_ < b.z1-6 and gorig[int(wz_)-b.z0, int(wx_)-b.x0] >= w_pts[-1][2]-6: wz_ += 3; w_pts.append((wx_+1.2*math.sin(wz_/7), wz_, w_pts[-1][2]))
w_pts.append((wx_, wz_+4, w_pts[-1][2]))
wt = np.zeros((b.nz, b.nx), bool)
for (x, z, h) in w_pts[2:]: wt |= np.hypot(b.X[None, :]-x, b.Z[:, None]-z) <= 7
unlock(wt[None] & (Yg >= w_pts[-1][2]-3) & (Yg <= w_pts[-1][2]+12))
wins = cv.tunnel(w_pts, w=5*SC, h=8, name='W2 곁굴', seed=33)
wy = int(math.floor(w_pts[-1][2]))
for z in range(int(w_pts[2][1]), b.z1-2):
    xr = int(round(wx_))
    if gorig[z-b.z0, xr-b.x0] < wy:
        for x in range(xr-6, xr+7):
            if P['air'][b.get(x, wy, z-1)] and P['full'][b.get(x, wy-1, z-1)]: b.put(x, wy, z-1, ST['mcobble'], tag=13)
        cv.marks.append(('창', xr, wy+1, z, f'채광창 W2(Y{wy+1}, 남벽, 폭 약 10): S 고원·다리 6·남쪽 저지 조망, 턱 1칸')); OUT['W2'] = (xr, wy+1, z)
        break
climbs = {}
t2a = cv.tunnel(TPs([(5406, 2216, 110.0), (5407, 2211, 110.0), (5407, 2208.5, 110.0)]), w=3.5*SC, h=6, name='T2 굴', seed=34)
c2 = Ti(5407, 2207)
climbs['T2 덩굴'] = cv.climb(c2[0], c2[1], ys2+1, ys3+1, 'S', kind='vine', name='T2 덩굴', arrive='N')
cv.connect(c2[0], c2[1], ys3+1, 'N', maxn=16)
t3a = cv.tunnel(TPs([(5412, 2203, 138.0), (5418, 2204, 138.0), (5421, 2204.5, 138.0)]), w=3.5*SC, h=6, name='T3 감실', seed=35)
c3 = Ti(5422, 2204)
ytop3 = int(round(ym(161)))
climbs['T3 사다리'] = cv.climb(c3[0]+1, c3[1], ys3+1, ytop3, 'E', kind='ladder', name='T3 사다리', arrive='N')
t3b = cv.tunnel(meander([(c3[0]+1, c3[1]-1, float(ytop3))]+TPs([(5424, 2198, 162.0), (5430, 2194, 164.0), (5437, 2191, 167.0), (5440, 2186, 170.0), (5438, 2183, 172.0)]), 2.0, SEED+134),
                w=4.5*SC, h=6.5, name='T3 굴', seed=36)
t4a = cv.shelf(meander(TPs([(5444, 2185, 172.0), (5449, 2189, 174.0), (5451, 2194, 177.0), (5450, 2199, 180.0), (5447, 2202, 182.0), (5446, 2204, 184.0)]), 2.0, SEED+135), width=(4*SC, 5.5*SC), name='T4 선반', clear=6)
c4 = Ti(5446, 2207)
y4b = int(round(ym(184)))
t4b = cv.tunnel([TP((5446, 2204, 184.0)), (c4[0], c4[1]-1.5, float(y4b))], w=3*SC, h=5, name='T4 굴', seed=37)
climbs['T4 사다리'] = cv.climb(c4[0], c4[1], y4b, ys5+1, 'E', kind='ladder', name='T4 사다리', arrive='S')
cv.connect(c4[0], c4[1], ys5+1, 'S', maxn=16)
c5 = Ti(5423, 2209)
gs = int(gorig[c5[1]-b.z0, c5[0]-b.x0])
t5a = cv.tunnel([TP((5427, 2212, 196.0)), (c5[0]+1.5, c5[1]+0.5, float(ys5+1))], w=3*SC, h=5, name='T5 굴', seed=38)
unlock((np.abs(Xg-c5[0]) <= 2) & (np.abs(Zg-c5[1]) <= 2) & (Yg >= ys5))
climbs['T5 덩굴'] = cv.climb(c5[0], c5[1], ys5+1, gs+1, 'W', kind='vine', name='T5 덩굴', arrive='E')
SUMMIT = climbs['T5 덩굴'][1]
cv.marks.append(('입구', c5[0], gs+1, c5[1], 'T5 덩굴 굴뚝 정상 출구'))
# 곁굴(굽은 노이즈 굴): S1 이끼 샘(R1 서쪽), S2 옛 바람 사원 흔적(R3 서쪽), S3 수정 균열(R4 북동)
s1 = cv.tunnel(meander(TPs([(5368, 2226, 82.0), (5359, 2219, 82.0), (5353, 2213, 82.5)]), 3.5, SEED+141), w=4*SC, h=6, name='곁굴 S1', seed=41)
s2 = cv.tunnel(meander(TPs([(5378, 2199, 138.0), (5371, 2193, 138.0), (5366, 2187, 138.5)]), 3.5, SEED+142), w=4*SC, h=6.5, name='곁굴 S2', seed=42)
s3 = cv.tunnel(meander(TPs([(5449, 2184, 172.0), (5456, 2178, 172.0), (5460, 2173, 172.5)]), 3.5, SEED+143), w=4*SC, h=6.5, name='곁굴 S3', seed=43)
e1 = Ti(5353, 2213); e2 = Ti(5366, 2187); e3 = Ti(5460, 2173)
cv.marks.append(('곁굴', e1[0], 83, e1[1], '곁굴 S1 이끼 샘: 발광 이끼·작은 보상(굽은 굴)'))
cv.marks.append(('곁굴', e2[0], ys3+2, e2[1], '곁굴 S2 옛 바람 사원 흔적: 무너진 석벽'))
cv.marks.append(('곁굴', e3[0], ys4+2, e3[1], '곁굴 S3 수정 균열: 자수정·방해석'))
for (x, y, z) in ((5365, 139, 2186), (5366, 139, 2185), (5365, 140, 2186), (5368, 139, 2185), (5364, 139, 2188)):
    tx, tz = Ti(x, z); ty = int(round(ym(y)))
    for dz in (0, 1):
        if P['air'][b.get(tx, ty, tz+dz)] or P['solid'][b.get(tx, ty, tz+dz)]:
            b.put(tx, ty, tz+dz, S('mossy_stone_bricks') if (tx+ty+dz) % 2 else S('cracked_stone_bricks'), tag=12)
_, zs3 = Ti(0, 2176)
for (x, z), H in s3.items():
    if z <= zs3:
        y = int(math.floor(H)); h_ = (x*31+z*17) % 5
        if h_ == 0: b.put(x, y-1, z, ST['calcite'], tag=12); b.put(x, y, z, S('amethyst_cluster', facing='up', waterlogged='false'), tag=12)
        elif h_ == 1: b.put(x, y-1, z, S('amethyst_block'), tag=12); b.put(x, y, z, S('large_amethyst_bud', facing='up', waterlogged='false'), tag=12)
_, zs1 = Ti(0, 2216)
for (x, z), H in s1.items():
    if z <= zs1 and (x+z) % 3 == 0: b.put(x, int(math.floor(H))-1, z, ST['moss'], tag=12)

# ================================================================ 지름길: R5 남서 곁굴 → 마른 수직굴 → 문간 웅덩이 → 철문 → 입구 굴
SX, SZ = 5410, 2238          # 04-1B (5388,2246)의 2배 자리는 남쪽 절벽 8칸 안이라 북동으로
sc_pts = meander(TPs([(5424, 2224, 196.0), (5412, 2233, 196.0)])+[(SX+5, SZ-2, float(ys5+1)), (SX+1, SZ, float(ys5+1))], 3.0, SEED+144)
sc = cv.tunnel(sc_pts, w=4*SC, h=6, name='지름길 곁굴', seed=44)
shaft = np.hypot(b.X[None, :]-SX, b.Z[:, None]-SZ) <= 2.1*SC
for y in range(81, ys5+2):
    m = shaft & ~b.lock[y-b.y0]
    b.V[y-b.y0][m] = ST['cave_air']; b.tag[y-b.y0][m] = 1; cv.carved[y-b.y0] |= m
DRX, DRZ = 5398, 2240
door_room = np.hypot((b.X[None, :]-DRX)/13.0, (b.Z[:, None]-DRZ)/8.0)*(1+0.12*noise2(b.X, b.Z, 8, SEED+51)) <= 1
door_room &= ~nd.binary_dilation(ROOMS['R1'][0][82-b.y0], iterations=5)
for y in range(81, 91):
    m = door_room & ~b.lock[y-b.y0]
    if y >= 88: m &= nd.binary_erosion(door_room, iterations=y-87)
    b.V[y-b.y0][m] = ST['cave_air']; b.tag[y-b.y0][m] = 1; cv.carved[y-b.y0] |= m
for y in range(76, 81):
    b.V[y-b.y0][door_room] = ST['stone']
landing = np.hypot(b.X[None, :]-SX, b.Z[:, None]-SZ) <= 3.3*SC
cv.pool(landing & door_room | shaft, 80, depth=5, light_rate=0.2)
for z, x in zip(*np.nonzero(door_room & ~landing)): cv.walk.append((int(x+b.x0), 81, int(z+b.z0), '문간'))
DX, DZ = 5372, 2239
dp = cv.tunnel(meander([(DRX-11, DRZ, 81.0), (DX+4, DZ, 81.0), (DX, DZ, 81.0), (DX-4, DZ, 81.0), (5360, 2236, 81.0)], 1.5, SEED+152, step=4), w=3*SC, h=5, name='문 통로', seed=52)
for z in (DZ-3, DZ-2, DZ-1, DZ+1, DZ+2, DZ+3):
    for y in range(80, 87): b.put(DX, y, z, ST['stone'], tag=11, force=True); b.lock[y-b.y0, z-b.z0, DX-b.x0] = True
for y in (83, 84, 85, 86): b.put(DX, y, DZ, ST['stone'], tag=11, force=True)
b.put(DX, 80, DZ, ST['stone'], tag=11, force=True)
b.put(DX, 81, DZ, S('iron_door', facing='east', half='lower', hinge='left', open='false', powered='false'), tag=11, force=True)
b.put(DX, 82, DZ, S('iron_door', facing='east', half='upper', hinge='left', open='false', powered='false'), tag=11, force=True)
b.lock[81-b.y0, DZ-b.z0, DX-b.x0] = True; b.lock[82-b.y0, DZ-b.z0, DX-b.x0] = True
for dx in (-1, 1):
    if not P['full'][b.get(DX+dx, 80, DZ)]: b.put(DX+dx, 80, DZ, ST['stone'], tag=11, force=True)
b.put(DX+1, 82, DZ+1, S('stone_button', face='wall', facing='east', powered='false'), tag=11, force=True)
b.lock[82-b.y0, DZ+1-b.z0, DX+1-b.x0] = True
cv.marks.append(('문', DX, 81, DZ, '철문(Y81): 문간 방 쪽(동쪽)에만 돌 버튼 → 입구 굴로 나옴. 입구 쪽에서는 열 수 없음'))
cv.marks.append(('낙하', SX, ys5+1, SZ, f'한 방향 낙하로: R5 남서 곁굴 끝 → 마른 수직굴 {ys5+1-80}칸 → 문간 웅덩이(깊이 5) → 철문 → 입구'))

# ================================================================ 방마다 마른 낙하 구멍(4×4)
drops = {}
def drop_hole(name, x, z, y_top_floor, low_pool_ys, size=4):
    cells = [(x+i, z+j) for i in range(size) for j in range(size)]
    for (xx, zz) in cells:
        for y in range(low_pool_ys+1, y_top_floor+3):
            if not b.lock[y-b.y0, zz-b.z0, xx-b.x0] and not P['water'][b.get(xx, y, zz)]:
                b.put(xx, y, zz, ST['cave_air'], tag=1); cv.carved[y-b.y0, zz-b.z0, xx-b.x0] = True
        for y in range(low_pool_ys-2, low_pool_ys+1): b.put(xx, y, zz, ST['src'], tag=2, force=True)
        b.put(xx, low_pool_ys-3, zz, ST['stone'], tag=2, force=True)
    for (xx, zz) in cells:
        for y in range(low_pool_ys+1, y_top_floor+2):
            if P['air'][b.get(xx, y, zz)]: b.lock[y-b.y0, zz-b.z0, xx-b.x0] = True
    drops[name] = dict(칸=cells, 위=y_top_floor, 아래수면=low_pool_ys)
    cv.marks.append(('낙하', x, y_top_floor+1, z, f'마른 낙하 구멍 {name}: {y_top_floor-low_pool_ys}칸 → 웅덩이 깊이 3'))
d = Ti(5396, 2229); drop_hole('R2→R1', d[0], d[1], ys2, ys1)
cv.tunnel(TPs([(5404, 2206, 138.0), (5404, 2217, 138.0)]), w=3.5*SC, h=6, name='R3 남쪽 감실', seed=53)
d = Ti(5404, 2215); drop_hole('R3→R2', d[0], d[1], ys3, ys2)
d = Ti(5413, 2195); drop_hole('R4→R3', d[0], d[1], ys4, ys3)
cv.tunnel(TPs([(5428, 2209, 196.0), (5428, 2200, 196.0)]), w=3.5*SC, h=6, name='R5 남쪽 감실', seed=54)
d = Ti(5428, 2200); drop_hole('R5→R4', d[0], d[1], ys5, ys4)

# ================================================================ R5 운석 + 정상 구멍(지름 18)
HX, HZ = Ti(5436, 2216)
hole = np.hypot(b.X[None, :]-HX, b.Z[:, None]-HZ)*(1+0.15*noise2(b.X, b.Z, 5, SEED+61)) <= 4.6*SC
unlock(hole[None] & (Yg >= ys5))
for y in range(ys5+1, b.y1):
    m = hole & ~b.lock[y-b.y0]
    b.V[y-b.y0][m] = ST['cave_air'] if y < 214 else AIR; b.tag[y-b.y0][m] = 1; cv.carved[y-b.y0] |= m
S('basalt', axis='y')
rngm = np.random.default_rng(SEED+62)
mx0, mz0 = T(5439.5, 2219.5); my0 = ys5+2.0
met = []
for x in range(int(mx0)-14, int(mx0)+15):
    for z in range(int(mz0)-14, int(mz0)+15):
        for y in range(ys5-3, ys5+11):
            u = (x-mx0)*0.85+(z-mz0)*0.5; v = -(x-mx0)*0.5+(z-mz0)*0.85; w = (y-my0)-0.35*u/SC*1.5
            r = (u/(4.6*SC))**2+(v/(3.1*SC))**2+(w/(2.6*VS))**2
            r *= 1+0.35*noise3([x], [y], [z], 4.0, SEED+63)[0, 0, 0]
            if r <= 1: met.append((x, y, z))
for (x, y, z) in met:
    h = (x*7+y*13+z*5) % 9
    b.put(x, y, z, S('blackstone') if h < 4 else (S('basalt', axis='y') if h < 6 else (S('smooth_basalt') if h < 8 else S('crying_obsidian'))), tag=12, force=True)
for x in range(int(mx0)-16, int(mx0)+17):
    for z in range(int(mz0)-16, int(mz0)+17):
        dd = math.hypot(x-mx0, z-mz0)
        if 9 < dd < 14 and P['air'][b.get(x, ys5+1, z)] and not P['water'][b.get(x, ys5, z)] and P['solid'][b.get(x, ys5, z)]:
            b.put(x, ys5, z, ST['gravel'] if (x+z) % 3 else ST['tuff'], tag=12)
for i in range(18):
    ang = rngm.uniform(0, 2*math.pi); rr = rngm.uniform(12, 20)
    x, z = int(mx0+rr*math.cos(ang)), int(mz0+rr*math.sin(ang))
    if 0 <= z-b.z0 < b.nz and 0 <= x-b.x0 < b.nx and ROOMS['R5'][1][z-b.z0, x-b.x0] and not P['water'][b.get(x, ys5, z)]:
        b.put(x, ys5+1, z, S('blackstone') if i % 2 else S('smooth_basalt'), tag=12)
        if i % 3 == 0: b.put(x+1, ys5+1, z, S('blackstone'), tag=12)
metset = set(met); ncry = 0
for (x, y, z) in met:
    if (x, y+1, z) not in metset and P['air'][b.get(x, y+1, z)] and ((x*3+z*5+y) % 4 == 0):
        b.put(x, y+1, z, S('amethyst_cluster', facing='up', waterlogged='false') if (x+z) % 2 else S('large_amethyst_bud', facing='up', waterlogged='false'), tag=12); ncry += 1
    if (x, y, z+1) not in metset and P['air'][b.get(x, y, z+1)] and ((x+y) % 5 == 0):
        b.put(x, y, z+1, S('amethyst_cluster', facing='south', waterlogged='false'), tag=12); ncry += 1
OUT['운석'] = dict(덩어리칸=len(met), 수정=ncry)
cv.marks.append(('구멍', HX, 227, HZ, '운석 천장 구멍(지름 약 18, 정상 Y226): 빛줄기가 운석 위로 — 구멍 북서쪽으로 뛰어들면 충돌 웅덩이(깊이 3)'))
cv.marks.append(('운석', int(mx0), ys5+2, int(mz0), '운석: 비스듬히 박힌 흑암·현무암 덩어리, 깨진 조각, 틈에서 자란 자수정'))
gnow = ground(b)
ringc = nd.binary_dilation(hole, iterations=2) & ~nd.binary_dilation(hole, iterations=1)
nlip = 0
for z, x in zip(*np.nonzero(ringc)):
    X_, Z_ = x+b.x0, z+b.z0
    ang = math.degrees(math.atan2(X_-HX, -(Z_-HZ))) % 360
    if 285 <= ang <= 345: continue
    if (X_*7+Z_*3) % 5 == 0: continue
    gy = gnow[z, x]
    if gy < 215 or prot[gy+1-b.y0, z, x]: continue
    for kk in range(1, 2+int((X_+Z_) % 4 == 0)):
        if P['air'][b.V[gy+kk-b.y0, z, x]] or P['plant'][b.V[gy+kk-b.y0, z, x]]:
            b.V[gy+kk-b.y0, z, x] = ST['mcobble'] if (X_+kk) % 3 == 0 else ST['andesite']; b.tag[gy+kk-b.y0, z, x] = 13; nlip += 1
OUT['구멍둘레턱'] = nlip
JUMP_SUMMIT = []
for z, x in zip(*np.nonzero(hole)):
    X_, Z_ = x+b.x0, z+b.z0
    ang = math.degrees(math.atan2(X_-HX, -(Z_-HZ))) % 360
    if 285 <= ang <= 345 and POOLS['R5'][0][z, x]: JUMP_SUMMIT.append((int(X_), int(Z_)))
OUT['정상뛰어들기칸'] = len(JUMP_SUMMIT)

# ================================================================ 방마다 바닥 턱·무너진 바위
FEAT = {}
rngf = np.random.default_rng(SEED+81)
P = props()
for k_, (M, f2) in ROOMS.items():
    ys = YS[k_]
    sl = b.tag[max(ys-3-b.y0, 0):ys+5-b.y0]
    forb = np.isin(sl, (2, 3, 4, 5, 7, 11, 12, 13)).any(0) | b.lock[ys+1-b.y0] | b.lock[ys+2-b.y0]
    forb = nd.binary_dilation(forb, iterations=4)
    floor_now = f2 & P['air'][b.V[ys+1-b.y0]] & P['solid'][b.V[ys-b.y0]]
    dw = nd.distance_transform_edt(floor_now)
    cand = floor_now & (dw <= 4.0) & ~forb
    nn = noise2(b.X, b.Z, 14, SEED+82+ys)
    bench = cand & (dw <= 2.5) & (nn > 0.25)
    for z, x in zip(*np.nonzero(bench)):
        h = 1+int(nn[z, x] > 0.55)+int(nn[z, x] > 0.8)
        for kk in range(h):
            b.V[ys+1+kk-b.y0, z, x] = ST['stone'] if (x+z+kk) % 4 else ST['mcobble']; b.tag[ys+1+kk-b.y0, z, x] = 6
    cz, cx = np.nonzero(cand & ~bench)
    nb_ = 0; seeds = []
    for i in rngf.permutation(len(cz)):
        if nb_ >= 5+len(k_) % 3: break
        z, x = cz[i], cx[i]
        if any(abs(z-a)+abs(x-c) < 12 for a, c in seeds): continue
        seeds.append((z, x)); nb_ += 1
        rx_, rz_, hh = rngf.uniform(2.0, 4.2), rngf.uniform(1.8, 3.8), rngf.uniform(2.4, 4.8)
        for dz in range(-5, 6):
            for dx in range(-5, 6):
                zz2, xx2 = z+dz, x+dx
                if not (0 <= zz2 < b.nz and 0 <= xx2 < b.nx) or not floor_now[zz2, xx2] or forb[zz2, xx2]: continue
                hcol = hh*(1-(dx/rx_)**2-(dz/rz_)**2)
                for kk in range(int(max(0, hcol))+1 if hcol > 0 else 0):
                    if P['air'][b.V[ys+1+kk-b.y0, zz2, xx2]]:
                        b.V[ys+1+kk-b.y0, zz2, xx2] = (ST['andesite'], ST['stone'], ST['mcobble'], ST['tuff'])[(xx2*3+zz2+kk) % 4]; b.tag[ys+1+kk-b.y0, zz2, xx2] = 6
    FEAT[k_] = dict(바닥턱칸=int(bench.sum()), 무너진바위=nb_)
OUT['방장식'] = FEAT
log('방 장식', FEAT)

# ================================================================ 물 봉인·젖은 바위·빛
P = props()
OUT['옛흔적정리'] = cleanup_old(b, oldm, cv.carved, gorig, SEED+905)
OUT['닫힌빈틈메움'] = fill_enclosed(b, cv.carved, nd.binary_dilation(oldm, iterations=3), SEED+907)
n_seal = cv.seal()
region = nd.binary_dilation(cv.carved, iterations=1) & (Yg <= gorig[None]-1)
wr = cv.wet_rock(region, SEED+71)
n_seal2 = cv.seal()
main = np.zeros(b.V.shape, bool)
for (x, y, z, nm_) in cv.walk:
    if nm_ in ('R1', 'R2', 'R3', 'R4', 'R5', '입구 굴', 'T1 선반', 'T1 굴', 'T2 굴', 'T3 굴', 'T4 선반', '문간', '문 통로'):
        main[y-b.y0, z-b.z0, x-b.x0] = True
added, lit, Lt = cv.auto_light(region, need=1, want=8, main=main)
n_seal3 = cv.seal()
log('봉인', n_seal, n_seal2, n_seal3, '빛', added, lit)
OUT['봉인'] = [n_seal, n_seal2, n_seal3]; OUT['젖은바위'] = wr; OUT['빛'] = dict(배치=added, 결과=lit)

# ================================================================ 저장
OUT['오르기'] = {k: [list(map(int, v[0])), list(map(int, v[1]))] for k, v in climbs.items()}
OUT['marks'] = cv.marks; OUT['낙하구멍'] = drops
meta = dict(walk=[(int(a), int(c), int(d), e) for (a, c, d, e) in cv.walk], marks=cv.marks, box=[b.x0, b.z0, b.x1, b.z1, b.y0, b.y1],
            climbs=OUT['오르기'], falls=OUT['폭포'], jumps={k: [[c[0], c[1], c[0], c[1]] for c in v['칸'][:1]] for k, v in drops.items()},
            bubble=dict(cells=COL, y0=ys3-3, y1=ys4), mouth=[5344, mg+1, 2258], summit_goal=list(map(int, SUMMIT)),
            drop=dict(col=[(int(x+b.x0), int(z+b.z0)) for z, x in zip(*np.nonzero(shaft))], y0=86, y1=ys5-1),
            shape_ys=[86, 92, 116, 128, 144, 152, 180, 190, 198, 206], rooms={k: [int(v[1].sum())] for k, v in ROOMS.items()},
            rooms_c={k: [float(v[0]), float(v[1])] for k, v in RCEN.items()}, ys=YS, curtain=[CUX, curt[len(curt)//2][1]], meteor=[mx0, mz0], hole=[HX, HZ],
            door=[DX, 81, DZ], button=[DX+1, 82, DZ+1], drops=drops, site=SITE, scale=SC, f3=OUT['흠3_메움'])
np.save(ED/'04-1E_동굴2_carved.npy', np.packbits(cv.carved))
np.save(ED/'04-1E_동굴2_oldfill.npy', np.packbits(oldm))
rm = {k: np.packbits(v[0]) for k, v in ROOMS.items()}
np.savez_compressed(ED/'04-1E_동굴2_rooms.npz', **rm)
(ED/'04-1E_동굴2_meta.json').write_text(json.dumps(meta, ensure_ascii=False, default=float), encoding='utf8')
n = save_edits(b, ED/'04-1E_편집_동굴2.npz')
OUT['바뀐칸'] = n
(QA/'04-1E_설계_동굴2.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)), encoding='utf8')
log('끝', n)
