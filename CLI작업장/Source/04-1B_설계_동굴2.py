"""04-1B 설계: 고원② 이어진 방형 폭포 동굴 + E5(옛 진입 B) 메움 + E2(남동 사다리) 제거·벽면 다듬기. 같은 상자에서 E5 → E2 → 동굴. 월드 쓰기 없음.
방(웅덩이 수면 Y / 서는 높이 = +1):
- R1 물안개 입구 방 81 — 낮고 넓은 동서로 긴 방(천장 낮음), 동쪽 웅덩이에 F1(R2→R1, 천장 틈)
- R2 바람 창 방 109 — 남북으로 길고 높은 방, 남쪽 채광창 W2, 북쪽 웅덩이에 F2(R3→R2, 북벽 틈)
- R3 커튼 회랑 137 — 동서로 긴 회랑, 북쪽 긴 웅덩이, 동쪽 끝 F3 커튼(R4→R3) 뒤 낮은 턱 밑 물굴 → 기포 굴뚝(어두운 바위 속 34칸)
- R4 굴뚝 폭포 방 171 — 서북서–동남동 비스듬한 방, 서쪽 웅덩이로 기포 굴뚝 솟음, 북벽 F4(R5→R4)
- R5 운석 방 195 — 천장 운석 구멍(지름 9) 빛, 비대칭으로 박힌 운석 덩어리·깨진 조각·틈 수정, 구멍 아래 충돌 웅덩이
오르기: T1 R1 남벽 선반+경사 굴, T2 북쪽 굴+덩굴 굴뚝, T3 기포 굴뚝 / 커튼 뒤 사다리+경사 굴, T4 동벽 선반+사다리, T5 덩굴 굴뚝(정상)
지름길: R5 남서 곁굴 → 마른 수직굴(196→80) → 문간 웅덩이(깊이 5) → 철문(문간 쪽 돌 버튼만) → 입구 굴
출력: Editing/04-1B_편집_동굴2.npz, Editing/04-1B_동굴2_meta.json, QA/04-1B_설계_동굴2.json
실행: python -I Source/04-1B_설계_동굴2.py"""
import sys, json, time, math
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41_restore import *
from b41_cave import *

t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
SEED = 42201
A = arrays()
b = Box('동굴2', 5262, 2100, 5598, 2302, 64, 240)
OUT = dict(변경점=[])
gorig = ground(b)

# ================================================================ E5 메움 (B1 몸체)
rE5 = rect(b, 5268, 2108, 5592, 2292) & ~rect(b, 5340, 2244, 5362, 2262)
tgt = crop2(A['g_after'], b); b1 = crop2(A['b1'], b)
n_art5 = remove_art(b, rE5, ymin=70)
gnow = ground(b)
body = b1 >= 150
fill = rE5 & body & (tgt-gnow >= 2)
n_fill = fill_body(b, fill, tgt, 4501)
n_gal = fill_galleries(b, rE5 & nd.binary_dilation(body, iterations=2), ymin=95)
g2 = ground(b)
low = nd.minimum_filter(g2, size=17); top = nd.maximum_filter(np.where(fill, tgt, g2), size=9)
Y1 = b.Y[:, None, None]
zone = nd.binary_dilation(fill, iterations=5)[None] & (Y1 >= low[None]+3) & (Y1 <= top[None]-2) & rE5[None]
n_add, n_cut = roughen(b, zone, 4502, amp=1.0, add_ok=nd.binary_dilation(fill, iterations=3) & rE5, cut_ok=fill)
face2d = (ground(b) >= 150) & nd.binary_dilation(fill, iterations=4)
n_tal = talus(b, face2d, rE5 & ~face2d & (ground(b) < 140), 4503)
P = props()
chg = (b.V != b.V0) & P['solid'][b.V]
paint(b, chg, 4504, donor_top=donor_top_blocks(b, fill), grass_min=np.where(nd.binary_dilation(fill, iterations=2), nd.maximum_filter(np.where(fill, tgt, 0), size=7)-4, 9999))
OUT['E5'] = dict(방식='B1 몸체 메움 + 절벽면 노이즈 + 속 굴 메움 + 낙석 산록', 메운열=int(fill.sum()), 메움칸=n_fill, 속굴메움=n_gal, 거칠게=[n_add, n_cut], 산록칸=n_tal, 인공블록제거=n_art5)
log('E5', OUT['E5'])

# ================================================================ E2 사다리 제거 + 벽면 돌출·홈
r2 = rect(b, 5340, 2244, 5362, 2262)
n_art2 = remove_art(b, r2, ymin=70)
wallzone2 = rect(b, 5332, 2238, 5372, 2264)
Y1 = b.Y[:, None, None]
z2 = wallzone2[None] & (Y1 >= 86) & (Y1 <= 218)
a2, c2 = roughen(b, z2, 4511, amp=0.9, add_ok=wallzone2, cut_ok=wallzone2)
chg2 = (b.V != b.V0) & props()['solid'][b.V] & wallzone2[None]
paint(b, chg2, 4512, donor_top=None)
OUT['E2'] = dict(방식='사다리·휴식참·울타리 제거 + 평평한 벽면에 돌출·홈(±3)', 인공블록제거=n_art2, 거칠게=[a2, c2])
log('E2', OUT['E2'])
g_after_restore = ground(b)

cv = Cave(b, SEED)
P = props()

# ================================================================ 방 (여러 크기 노이즈, 방마다 길쭉함·천장·각도 다르게)
def room(name, c, rx, rz, ang, ys, H, seed, amp=(0.16, 0.08, 0.04), dome=3.0, extra=None):
    """c=(x,z), 서는 높이 ys+1 부터 위로. 단면은 회전 타원 × (1 + 노이즈 16·6·2), 천장은 방마다 다른 지붕 모양."""
    pad = int(max(rx, rz)*1.5)+4
    xs = np.arange(int(c[0])-pad, int(c[0])+pad+1); zs = np.arange(int(c[1])-pad, int(c[1])+pad+1); ys_ = np.arange(ys+1, ys+H+8)
    Yv, Zv, Xv = np.meshgrid(ys_, zs, xs, indexing='ij')
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    u = (Xv-c[0])*ca+(Zv-c[1])*sa; v = -(Xv-c[0])*sa+(Zv-c[1])*ca
    n = 1+amp[0]*noise3(xs, ys_, zs, 16, seed, sy=12)+amp[1]*noise3(xs, ys_, zs, 6, seed+1, sy=9)+amp[2]*noise3(xs, ys_, zs, 2.2, seed+2)
    r = np.hypot(u/rx, v/rz)/n
    t = (Yv-ys-1)/H
    hcap = 1+0.25*noise3(xs, [0.0], zs, 9, seed+3)[0][None]       # 천장 높낮이
    prof = np.clip(1-np.clip(t/hcap, 0, 9)**dome, 0, 1)**0.5
    m = (r <= np.maximum(prof, 0.0)) & (t >= 0)
    if extra is not None: m |= extra(Xv, Yv, Zv)
    # 상자 좌표로
    M = np.zeros(b.V.shape, bool)
    xi0, zi0, yi0 = xs[0]-b.x0, zs[0]-b.z0, ys_[0]-b.y0
    sl = (slice(max(yi0, 0), yi0+len(ys_)), slice(max(zi0, 0), zi0+len(zs)), slice(max(xi0, 0), xi0+len(xs)))
    M[sl] = m[max(-yi0, 0):, max(-zi0, 0):, max(-xi0, 0):][:M[sl].shape[0], :M[sl].shape[1], :M[sl].shape[2]]
    cv.carve(M)
    floor2 = M[ys+1-b.y0]
    # 바닥: 방 바닥 칸 아래(ys) 고체로(빈 굴과 만나면 메움)
    for y in range(ys-3, ys+1):
        mm = floor2 & ~P['solid'][b.V[y-b.y0]] & ~b.lock[y-b.y0]
        b.V[y-b.y0][mm] = ST['stone']
    for z, x in zip(*np.nonzero(floor2)):
        cv.walk.append((int(x+b.x0), ys+1, int(z+b.z0), name))
    return M, floor2

ROOMS = {}
# R1: 낮고 넓게, 동서로 길게(서남서–동북동 기움 -12°), 동쪽 끝 R2 밑으로 작은 덧방
def r1x(Xv, Yv, Zv):
    return (np.hypot((Xv-5398)/3.5, (Zv-2230)/3.2) <= 1) & (Yv <= 82+9)
ROOMS['R1'] = room('R1', (5381, 2230), 16, 9, -12, 81, 14, SEED+11, amp=(0.18, 0.09, 0.04), dome=2.2, extra=r1x)
def r2x(Xv, Yv, Zv):    # 서쪽 중간 높이 감실(높은 방 윗단면이 둥근 타원이 되지 않게)
    return ((np.hypot((Xv-5396)/4.5, (Zv-2224)/6.0) <= 1) & (Yv >= 118) & (Yv <= 129)) |            ((np.hypot((Xv-5409)/3.5, (Zv-2233)/3.0) <= 1) & (Yv >= 121) & (Yv <= 134))
ROOMS['R2'] = room('R2', (5404, 2226), 8, 12.5, 12, 109, 27, SEED+12, amp=(0.20, 0.12, 0.05), dome=4.0, extra=r2x)
ROOMS['R3'] = room('R3', (5398, 2199), 21, 6.2, 4, 137, 17, SEED+13, amp=(0.12, 0.10, 0.05), dome=6.0)
def r4x(Xv, Yv, Zv):    # 서쪽 덧방(기포 굴뚝 출구 웅덩이 위, R3 로 떨어지는 구멍 자리까지)
    return (np.hypot((Xv-5418)/6.2, (Zv-2195.5)/4.6) <= 1) & (Yv <= 172+10)
ROOMS['R4'] = room('R4', (5436, 2191), 16, 9.5, -20, 171, 19, SEED+14, amp=(0.17, 0.08, 0.04), dome=2.6, extra=r4x)
ROOMS['R5'] = room('R5', (5434, 2218), 12.5, 10.5, 30, 195, 17, SEED+15, amp=(0.15, 0.09, 0.05), dome=1.8)
for k, (M, f2) in ROOMS.items(): log(k, '공기', int(M.sum()), '바닥', int(f2.sum()))

# ================================================================ 웅덩이
def blob(cx, cz, rx, rz, seed, amp=0.18):
    return np.hypot((b.X[None, :]-cx)/rx, (b.Z[:, None]-cz)/rz)*(1+amp*noise2(b.X, b.Z, 4, seed)) <= 1
POOLS = {}
def make_pool(name, m2, ys, depth=3):
    m2 = m2 & ROOMS[name][1] if name in ROOMS else m2
    cv.pool(m2, ys, depth=depth, light_rate=0.12)
    POOLS[name] = (m2, ys)
    return m2
p1 = make_pool('R1', blob(5392, 2230, 6.5, 4.5, SEED+21) | blob(5397, 2230, 2.4, 2.2, SEED+22, 0.05), 81)
p2 = make_pool('R2', blob(5401, 2218, 5.5, 4.2, SEED+23), 109)
p3 = make_pool('R3', blob(5399, 2195.5, 15, 2.6, SEED+24, 0.10) | blob(5416, 2196, 2.5, 3.6, SEED+25, 0.05), 137)
p4 = make_pool('R4', blob(5422, 2197, 4.5, 3.4, SEED+26) | blob(5430, 2198, 4.0, 2.8, SEED+27), 171)
p5 = make_pool('R5', blob(5432, 2214, 4.2, 3.6, SEED+28, 0.12), 195)
for k, (m2, ys) in POOLS.items(): log('웅덩이', k, int(m2.sum()))

# ================================================================ 기포 굴뚝 (R3 동쪽 끝 물굴 → R4 서쪽 웅덩이)
ys3, ys4, ys5 = 137, 171, 195
COL = [(5420, 2196), (5420, 2197)]
# R3 동쪽 끝 낮은 턱(천장이 물에 닿음) + 턱 밑 물굴(x5418–5420)
for x in range(5417, 5422):
    for z in range(2193, 2201):
        for y in range(ys3-3, ys3+6):
            iy = y-b.y0
            if x >= 5418 and y >= ys3+1:
                b.put(x, y, z, ST['stone'], tag=6, force=True); b.lock[iy, z-b.z0, x-b.x0] = True
for x in range(5417, 5420):
    for z in range(2195, 2199):
        for y in range(ys3-2, ys3+1): b.put(x, y, z, ST['src'], tag=2, force=True)
        b.put(x, ys3-3, z, ST['stone'], tag=2, force=True)
cv.bubble(COL, ys3-3, ys4)
# R4 웅덩이를 굴뚝 꼭대기까지
for (x, z) in COL:
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for y in range(ys4-2, ys4+1):
                if not b.lock[y-b.y0, z+dz-b.z0, x+dx-b.x0]: b.put(x+dx, y, z+dz, ST['src'], tag=2)
            b.put(x+dx, ys4+1, z+dz, ST['cave_air'], tag=1); b.put(x+dx, ys4+2, z+dz, ST['cave_air'], tag=1)
cv.marks.append(('기포', 5417, ys3+1, 2197, f'기포 굴뚝: R3 동쪽 커튼 뒤로 헤엄쳐 낮은 턱 밑(물굴 2칸)으로 들어가면 어두운 바위 굴뚝 34칸을 솟아 R4 웅덩이(Y{ys4})로'))

# ================================================================ 폭포(물길: 위 웅덩이 → 바위 속 원천 물길 → 아래 방 틈)
def conduit(path3, width_axis=None, width=1):
    """path3: [(x,y,z)] 꺾은선(축 방향 이동). 원천으로 채움. width: 마지막 수직 구간 폭(width_axis 방향)."""
    cells = []
    for (a, c) in zip(path3[:-1], path3[1:]):
        n = max(abs(c[0]-a[0]), abs(c[1]-a[1]), abs(c[2]-a[2]))
        for s in range(n+1):
            cells.append((int(round(a[0]+(c[0]-a[0])*s/max(n, 1))), int(round(a[1]+(c[1]-a[1])*s/max(n, 1))), int(round(a[2]+(c[2]-a[2])*s/max(n, 1)))))
    for (x, y, z) in cells:
        for w in range(-(width//2), width//2+1):
            xx, zz = (x+w, z) if width_axis == 'x' else (x, z+w)
            b.put(xx, y, zz, ST['src'], tag=2, force=True)
    return cells

falls = {}
# F1 R2 → R1: R2 웅덩이 바닥(5400,106,2219) → 수평 Y104 → (5394,104,2230) → 아래로 R1 천장까지, 폭 3 천장 틈
ys1, ys2 = 81, 109
cR1 = ROOMS['R1'][0]
def ceil_at(M, x, z, ylo):
    col = M[:, z-b.z0, x-b.x0]; ys_ = np.nonzero(col)[0]
    return int(ys_.max()+b.y0) if len(ys_) else ylo
yc1 = ceil_at(cR1, 5393, 2230, 95)
conduit([(5400, ys2-3, 2219), (5400, 104, 2219), (5393, 104, 2219), (5393, 104, 2230), (5393, yc1+1, 2230)], width_axis='z', width=3)
lips1 = [(5393, 2229), (5393, 2230), (5393, 2231)]
for (x, z) in lips1: b.put(x, yc1+1, z, ST['src'], tag=2, force=True)
falls['F1 R2→R1'] = cv.fall(lips1, yc1)
# 넘침칸: 천장 틈 바로 아래 칸은 fall 이 level=1 로 두었으므로 level=8 로(떨어지는 물)
for (x, z) in lips1: b.put(x, yc1, z, ST['fall'], tag=3, force=True)
# F2 R3 → R2: R3 웅덩이(5399,134,2196) → 아래 Y131 → 남쪽 (5399,131,2213) → R2 북벽 틈(5399,131,2214..)
y_f2 = 131
conduit([(5399, ys3-3, 2196), (5399, y_f2, 2196), (5399, y_f2, 2212)], width=1)
# 북벽 쪽으로 R2 공기를 만날 때까지
zz_ = 2213
while not ROOMS['R2'][0][y_f2-b.y0, zz_-b.z0, 5399-b.x0] and zz_ < 2226:
    for w in (-1, 0, 1): b.put(5399+w, y_f2, zz_, ST['src'], tag=2, force=True)
    zz_ += 1
lips2 = [(5398, zz_), (5399, zz_), (5400, zz_)]
falls['F2 R3→R2'] = cv.fall(lips2, y_f2)
# F3 R4 → R3: R4 웅덩이(5422,168,2197) → 물길 → R3 천장 틈 한 줄(x5416, z2194–2200) 커튼
yc3 = 154
conduit([(5422, ys4-3, 2199), (5422, 160, 2199), (5416, 160, 2199), (5416, yc3+1, 2199)], width=1)
curt = [(5416, z) for z in range(2194, 2201)]
for (x, z) in curt:
    b.put(x, yc3+1, z, ST['src'], tag=2, force=True)
    for y in range(ys3+1, yc3+1):
        if P['solid'][b.get(x, y, z)] and not b.lock[y-b.y0, z-b.z0, x-b.x0]: b.put(x, y, z, ST['cave_air'], tag=1)
falls['F3 R4→R3'] = cv.fall(curt, yc3)
for (x, z) in curt: b.put(x, yc3, z, ST['fall'], tag=3, force=True)
# F4 R5 → R4: R5 웅덩이(5432,192,2212) → 남쪽 Y187 → R4 북벽 틈
y_f4 = 187
conduit([(5432, ys5-3, 2211), (5432, y_f4, 2211), (5432, y_f4, 2204)], width=1)
zz_ = 2203
while not ROOMS['R4'][0][y_f4-b.y0, zz_-b.z0, 5432-b.x0] and zz_ > 2190:
    for w in (-1, 0, 1): b.put(5432+w, y_f4, zz_, ST['src'], tag=2, force=True)
    zz_ -= 1
lips4 = [(5431, zz_), (5432, zz_), (5433, zz_)]
falls['F4 R5→R4'] = cv.fall(lips4, y_f4)
# 샘: R5 북쪽 벽 원천 3칸
for (x, z) in ((5430, 2209), (5431, 2209), (5432, 2209)):
    pass
def ensure_landing(fname, ys_low, lips, ys_top):
    """폭포가 아래 방 바닥(물 아님)에 떨어지면 그 둘레를 웅덩이로, 벽 돌출에 걸리면 깎고 다시 떨어뜨림"""
    for it in range(4):
        ends = falls[fname]; bad = [e for e in ends if e[3] != 'water']
        if not bad: return it
        for (x, y, z, nm_) in bad:
            if y <= ys_low:
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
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
cv.marks.append(('샘', 5436, ys5, 2210, '물 근원: R5 운석 구멍으로 스민 빗물이 모인 충돌 웅덩이 → 바위 속 물길 → R4'))

# ================================================================ 길
# 입구 M2 → R1
mg = int(gorig[2256-b.z0, 5346-b.x0])
ent = cv.tunnel([(5342, 2259, mg+1.0), (5350, 2252, 81.0), (5358, 2245, 81.0), (5365, 2239, 81.5), (5370, 2234, 82.0)], w=6.5, h=6, name='입구 굴', seed=31)
cv.marks.append(('입구', 5350, 81, 2252, '입구 M2: 옛 남동 사다리 자리 남서벽 발치 젖은 바위 아치 — R10 흙길 끝과 바로 이어짐'))
# T1: R1 남벽 선반(82→92) → 경사 굴(92→110) → R2 동쪽
t1a = cv.shelf([(5369, 2236.5, 82.0), (5376, 2238, 84.0), (5384, 2238.5, 87.0), (5392, 2238.5, 90.0), (5396, 2239.5, 92.0)], width=(4, 5.5), name='T1 선반')
t1b = cv.tunnel([(5396, 2239.5, 92.0), (5404, 2245, 94.5), (5414, 2245, 97.5), (5421, 2238, 100.5), (5421, 2228, 104.0), (5416, 2220, 107.0), (5409, 2221, 110.0)],
                w=5.5, h=5, name='T1 굴', seed=32)
# W2 채광창: R2 남쪽 → 남벽
wins = cv.tunnel([(5405, 2236, 110.0), (5406, 2243, 111.5), (5407, 2250, 113.0), (5407, 2262, 113.0)], w=5, h=5, name='W2 곁굴', seed=33)
for z in range(2244, 2264):
    if gorig[z-b.z0, 5407-b.x0] < 113:
        for x in range(5404, 5411):
            if P['air'][b.get(x, 113, z-1)]: b.put(x, 113, z-1, ST['mcobble'], tag=13)
        cv.marks.append(('창', 5407, 114, z, '채광창 W2(Y114, 남벽): S 고원·다리 6·남쪽 저지 조망, 턱 1칸')); OUT['W2'] = (5407, 114, z)
        break
# T2: R2 북쪽 좁은 굴 → 덩굴 굴뚝(110→138) → R3 남쪽
t2a = cv.tunnel([(5406, 2216, 110.0), (5407, 2211, 110.0), (5407, 2208.5, 110.0)], w=3.5, h=4, name='T2 굴', seed=34)
climbs = {}
climbs['T2 덩굴'] = cv.climb(5407, 2208, 110, 138, 'S', kind='vine', name='T2 덩굴', arrive='N')
cv.connect(5407, 2208, 138, 'N')
# T3 걷는 길: R3 남동 모서리(커튼 줄 뒤) 감실 → 사다리(138→161) → 경사 굴(161→172) → R4
t3a = cv.tunnel([(5412, 2203, 138.0), (5418, 2204, 138.0), (5421, 2204.5, 138.0)], w=3.5, h=4, name='T3 감실', seed=35)
climbs['T3 사다리'] = cv.climb(5422, 2204, 138, 161, 'E', kind='ladder', name='T3 사다리', arrive='N')
t3b = cv.tunnel([(5422, 2203, 161.0), (5424, 2198, 162.0), (5430, 2194, 164.0), (5437, 2191, 167.0), (5440, 2186, 170.0), (5438, 2183, 172.0)], w=4.5, h=4.5, name='T3 굴', seed=36)
# T4: R4 동벽 선반(172→184) → 짧은 굴 → 사다리(184→196) → R5 남동
t4a = cv.shelf([(5444, 2185, 172.0), (5449, 2189, 174.0), (5451, 2194, 177.0), (5450, 2199, 180.0), (5447, 2202, 182.0), (5446, 2204, 184.0)], width=(4, 5.5), name='T4 선반')
t4b = cv.tunnel([(5446, 2204, 184.0), (5446, 2206.5, 184.0)], w=3, h=3.5, name='T4 굴', seed=37)
climbs['T4 사다리'] = cv.climb(5446, 2207, 184, 196, 'E', kind='ladder', name='T4 사다리', arrive='S')
cv.connect(5446, 2207, 196, 'S')
# T5: R5 서쪽 덩굴 굴뚝(196→226) → 정상
gs = int(gorig[2209-b.z0, 5423-b.x0])
t5a = cv.tunnel([(5427, 2212, 196.0), (5424, 2210, 196.0)], w=3, h=3.5, name='T5 굴', seed=38)
climbs['T5 덩굴'] = cv.climb(5423, 2209, 196, gs+1, 'W', kind='vine', name='T5 덩굴', arrive='E')
SUMMIT = climbs['T5 덩굴'][1]
cv.marks.append(('입구', 5423, gs+1, 2209, 'T5 덩굴 굴뚝 정상 출구'))
# 곁굴: S1 이끼 샘(R1 서쪽), S2 옛 바람 사원 흔적(R3 서쪽), S3 수정 균열(R4 북동)
s1 = cv.tunnel([(5368, 2226, 82.0), (5359, 2219, 82.0), (5353, 2213, 82.5)], w=4, h=4, name='곁굴 S1', seed=41)
s2 = cv.tunnel([(5378, 2199, 138.0), (5371, 2193, 138.0), (5366, 2187, 138.5)], w=4, h=4.5, name='곁굴 S2', seed=42)
s3 = cv.tunnel([(5449, 2184, 172.0), (5456, 2178, 172.0), (5460, 2173, 172.5)], w=4, h=4.5, name='곁굴 S3', seed=43)
cv.marks.append(('곁굴', 5354, 83, 2214, '곁굴 S1 이끼 샘: 발광 이끼·작은 보상'))
cv.marks.append(('곁굴', 5367, 139, 2188, '곁굴 S2 옛 바람 사원 흔적: 무너진 석벽·바람 구멍'))
cv.marks.append(('곁굴', 5459, 173, 2174, '곁굴 S3 수정 균열: 자수정·방해석'))
for (x, y, z) in ((5365, 139, 2186), (5366, 139, 2185), (5365, 140, 2186), (5368, 139, 2185), (5364, 139, 2188)):
    b.put(x, y, z, S('mossy_stone_bricks') if (x+y) % 2 else S('cracked_stone_bricks'), tag=12)
for (x, z), H in s3.items():
    if z <= 2176:
        y = int(math.floor(H)); h_ = (x*31+z*17) % 5
        if h_ == 0: b.put(x, y-1, z, ST['calcite'], tag=12); b.put(x, y, z, S('amethyst_cluster', facing='up', waterlogged='false'), tag=12)
        elif h_ == 1: b.put(x, y-1, z, S('amethyst_block'), tag=12); b.put(x, y, z, S('large_amethyst_bud', facing='up', waterlogged='false'), tag=12)
for (x, z), H in s1.items():
    if z <= 2216 and (x+z) % 3 == 0: b.put(x, int(math.floor(H))-1, z, ST['moss'], tag=12)

# ================================================================ 지름길: R5 남서 곁굴 → 마른 수직굴 → 문간 웅덩이 → 철문 → 입구 굴
SX, SZ = 5388, 2246
sc = cv.tunnel([(5424, 2224, 196.0), (5412, 2233, 196.0), (5399, 2241, 196.0), (5391, 2245, 196.0)], w=4, h=4, name='지름길 곁굴', seed=44)
shaft = np.hypot(b.X[None, :]-SX, b.Z[:, None]-SZ) <= 2.1
for y in range(84, 197):
    m = shaft & ~b.lock[y-b.y0]
    b.V[y-b.y0][m] = ST['cave_air']; b.tag[y-b.y0][m] = 1; cv.carved[y-b.y0] |= m
# 문간 방(서는 81) + 웅덩이(수면 80, 깊이 5)
door_room = np.hypot((b.X[None, :]-5384)/7.0, (b.Z[:, None]-2246)/4.5)*(1+0.12*noise2(b.X, b.Z, 4, SEED+51)) <= 1
for y in range(81, 88):
    m = door_room & ~b.lock[y-b.y0] & (y <= 86 + 0)
    b.V[y-b.y0][m] = ST['cave_air']; b.tag[y-b.y0][m] = 1; cv.carved[y-b.y0] |= m
for y in range(76, 81):
    b.V[y-b.y0][door_room] = ST['stone']
landing = np.hypot(b.X[None, :]-SX, b.Z[:, None]-SZ) <= 3.3
cv.pool(landing & door_room, 80, depth=5, light_rate=0.2)
for z, x in zip(*np.nonzero(door_room & ~landing)): cv.walk.append((int(x+b.x0), 81, int(z+b.z0), '문간'))
# 문간 → 철문(x5375) → 통로 → 입구 굴
dp = cv.tunnel([(5377, 2246, 81.0), (5370, 2246, 81.0), (5363, 2246, 81.0)], w=3, h=3, name='문 통로', seed=52)
DX, DZ = 5375, 2246
for z in (DZ-1, DZ+1):
    for y in (81, 82, 83): b.put(DX, y, z, ST['stone'], tag=11, force=True); b.lock[y-b.y0, z-b.z0, DX-b.x0] = True
for y in (83, 84): b.put(DX, y, DZ, ST['stone'], tag=11, force=True)
b.put(DX, 80, DZ, ST['stone'], tag=11, force=True)
b.put(DX, 81, DZ, S('iron_door', facing='east', half='lower', hinge='left', open='false', powered='false'), tag=11, force=True)
b.put(DX, 82, DZ, S('iron_door', facing='east', half='upper', hinge='left', open='false', powered='false'), tag=11, force=True)
b.lock[81-b.y0, DZ-b.z0, DX-b.x0] = True; b.lock[82-b.y0, DZ-b.z0, DX-b.x0] = True
# 돌 버튼: 문간 쪽(동쪽) 문 옆 벽(x5375, z2247)의 동쪽 면
b.put(DX+1, 82, DZ+1, S('stone_button', face='wall', facing='east', powered='false'), tag=11, force=True)
b.lock[82-b.y0, DZ+1-b.z0, DX+1-b.x0] = True
cv.marks.append(('문', DX, 81, DZ, '철문(Y81): 문간 방 쪽(동쪽)에만 돌 버튼 → 입구 굴로 나옴. 입구 쪽에서는 열 수 없음'))
cv.marks.append(('낙하', SX, 196, SZ, '한 방향 낙하로: R5 남서 곁굴 끝 → 마른 수직굴 116칸 → 문간 웅덩이(깊이 5) → 철문 → 입구'))

# ================================================================ 방마다 마른 낙하 구멍(위 방 바닥 → 아래 방 웅덩이)
drops = {}
def drop_hole(name, x, z, y_top_floor, low_pool_ys, size=2):
    cells = [(x+i, z+j) for i in range(size) for j in range(size)]
    for (xx, zz) in cells:
        for y in range(low_pool_ys+1, y_top_floor+3):
            if not b.lock[y-b.y0, zz-b.z0, xx-b.x0] and not P['water'][b.get(xx, y, zz)]:
                b.put(xx, y, zz, ST['cave_air'], tag=1); cv.carved[y-b.y0, zz-b.z0, xx-b.x0] = True
        # 아래 웅덩이 확실히(깊이 3)
        for y in range(low_pool_ys-2, low_pool_ys+1): b.put(xx, y, zz, ST['src'], tag=2, force=True)
        b.put(xx, low_pool_ys-3, zz, ST['stone'], tag=2, force=True)
    for (xx, zz) in cells:
        for y in range(low_pool_ys+1, y_top_floor+2):
            if P['air'][b.get(xx, y, zz)]: b.lock[y-b.y0, zz-b.z0, xx-b.x0] = True
    drops[name] = dict(칸=cells, 위=y_top_floor, 아래수면=low_pool_ys)
    cv.marks.append(('낙하', x, y_top_floor+1, z, f'마른 낙하 구멍 {name}: {y_top_floor-low_pool_ys}칸 → 웅덩이 깊이 3'))
drop_hole('R2→R1', 5396, 2229, ys2, ys1)
cv.tunnel([(5404, 2206, 138.0), (5404, 2217, 138.0)], w=3.5, h=4, name='R3 남쪽 감실', seed=53)
drop_hole('R3→R2', 5404, 2215, ys3, ys2)
drop_hole('R4→R3', 5413, 2195, ys4, ys3)
cv.tunnel([(5428, 2209, 196.0), (5428, 2200, 196.0)], w=3.5, h=4, name='R5 남쪽 감실', seed=54)
drop_hole('R5→R4', 5428, 2200, ys5, ys4)

# ================================================================ R5 운석 + 정상 구멍
HX, HZ = 5436, 2216
hole = np.hypot(b.X[None, :]-HX, b.Z[:, None]-HZ)*(1+0.15*noise2(b.X, b.Z, 2.5, SEED+61)) <= 4.6
for y in range(ys5+1, b.y1):
    m = hole & ~b.lock[y-b.y0]
    b.V[y-b.y0][m] = ST['cave_air'] if y < 214 else AIR; b.tag[y-b.y0][m] = 1; cv.carved[y-b.y0] |= m
# 운석: 구멍 남동쪽 아래 비스듬히 박힌 덩어리(축 기울임 + 노이즈) + 깨진 조각 + 틈 수정
S('basalt', axis='y')
rngm = np.random.default_rng(SEED+62)
mx0, my0, mz0 = 5439.5, ys5+1.5, 2219.5
met = []
for x in range(5432, 5448):
    for z in range(2212, 2228):
        for y in range(ys5-2, ys5+8):
            u = (x-mx0)*0.85+(z-mz0)*0.5; v = -(x-mx0)*0.5+(z-mz0)*0.85; w = (y-my0)-0.35*u
            r = (u/4.6)**2+(v/3.1)**2+(w/2.6)**2
            r *= 1+0.35*noise3([x], [y], [z], 2.5, SEED+63)[0, 0, 0]
            if r <= 1: met.append((x, y, z))
for (x, y, z) in met:
    h = (x*7+y*13+z*5) % 9
    b.put(x, y, z, S('blackstone') if h < 4 else (S('basalt', axis='y') if h < 6 else (S('smooth_basalt') if h < 8 else S('crying_obsidian'))), tag=12, force=True)
# 둘레 땅 패임(충돌 자국): 운석 둘레 바닥 한 칸 낮추고 자갈·응회암
for (x, z) in [(x, z) for x in range(5430, 5450) for z in range(2210, 2230)]:
    d = math.hypot(x-mx0, z-mz0)
    if 4.5 < d < 7 and P['air'][b.get(x, ys5+1, z)] and not P['water'][b.get(x, ys5, z)]:
        b.put(x, ys5, z, ST['gravel'] if (x+z) % 3 else ST['tuff'], tag=12)
# 깨진 조각(바닥에 흩어짐) + 틈에서 자란 수정(운석 표면 빈칸 중 위가 열린 곳 일부)
for i in range(9):
    ang = rngm.uniform(0, 2*math.pi); rr = rngm.uniform(6, 10)
    x, z = int(mx0+rr*math.cos(ang)), int(mz0+rr*math.sin(ang))
    if ROOMS['R5'][1][z-b.z0, x-b.x0] and not P['water'][b.get(x, ys5, z)]:
        b.put(x, ys5+1, z, S('blackstone') if i % 2 else S('smooth_basalt'), tag=12)
        if i % 3 == 0: b.put(x+1, ys5+1, z, S('blackstone'), tag=12)
metset = set(met)
ncry = 0
for (x, y, z) in met:
    if (x, y+1, z) not in metset and P['air'][b.get(x, y+1, z)] and ((x*3+z*5+y) % 4 == 0):
        b.put(x, y+1, z, S('amethyst_cluster', facing='up', waterlogged='false') if (x+z) % 2 else S('large_amethyst_bud', facing='up', waterlogged='false'), tag=12); ncry += 1
    if (x, y, z+1) not in metset and P['air'][b.get(x, y, z+1)] and ((x+y) % 5 == 0):
        b.put(x, y, z+1, S('amethyst_cluster', facing='south', waterlogged='false'), tag=12); ncry += 1
OUT['운석'] = dict(덩어리칸=len(met), 수정=ncry)
cv.marks.append(('구멍', HX, 227, HZ, '운석 천장 구멍(지름 9, 정상 Y226): 빛줄기가 운석 조각 위로 — 구멍 북서쪽으로 뛰어들면 충돌 웅덩이(깊이 3)'))
cv.marks.append(('운석', int(mx0), ys5+2, int(mz0), '운석: 비스듬히 박힌 흑암·현무암 덩어리, 깨진 조각, 틈에서 자란 자수정'))
# 정상 구멍 둘레 끊긴 바위 턱(뛰어들 자리 = 북서쪽 1곳)
gnow = ground(b)
ringc = nd.binary_dilation(hole, iterations=2) & ~nd.binary_dilation(hole, iterations=1)
nlip = 0
for z, x in zip(*np.nonzero(ringc)):
    X_, Z_ = x+b.x0, z+b.z0
    ang = math.degrees(math.atan2(X_-HX, -(Z_-HZ))) % 360
    if 285 <= ang <= 345: continue      # 뛰어들 자리(북서) — 아래 충돌 웅덩이
    if (X_*7+Z_*3) % 5 == 0: continue
    gy = gnow[z, x]
    if gy < 215: continue
    for kk in range(1, 2+int((X_+Z_) % 4 == 0)):
        if P['air'][b.V[gy+kk-b.y0, z, x]] or P['plant'][b.V[gy+kk-b.y0, z, x]]:
            b.V[gy+kk-b.y0, z, x] = ST['mcobble'] if (X_+kk) % 3 == 0 else ST['andesite']; b.tag[gy+kk-b.y0, z, x] = 13; nlip += 1
OUT['구멍둘레턱'] = nlip
# 정상 → R5 뛰어들기: 구멍 북서쪽 칸 아래 웅덩이 확인용
JUMP_SUMMIT = []
for z, x in zip(*np.nonzero(hole)):
    X_, Z_ = x+b.x0, z+b.z0
    ang = math.degrees(math.atan2(X_-HX, -(Z_-HZ))) % 360
    if 285 <= ang <= 345 and POOLS['R5'][0][z, x]: JUMP_SUMMIT.append((int(X_), int(Z_)))
OUT['정상뛰어들기칸'] = len(JUMP_SUMMIT)

# ================================================================ 방마다 바닥 턱(벽 따라 1–2칸 바위 턱)·무너진 바위(벽 밑 큰 돌 덩어리) — 길·물·오르기 칸에서 4칸 넘게 떨어진 벽 밑에만
FEAT = {}
rngf = np.random.default_rng(SEED+81)
P = props()
for k_, (M, f2) in ROOMS.items():
    ys = POOLS[k_][1] if k_ in POOLS else {'R1': 81, 'R2': 109, 'R3': 137, 'R4': 171, 'R5': 195}[k_]
    sl = b.tag[max(ys-3-b.y0, 0):ys+5-b.y0]
    forb = np.isin(sl, (2, 3, 4, 5, 7, 11, 12, 13)).any(0) | b.lock[ys+1-b.y0] | b.lock[ys+2-b.y0]
    forb = nd.binary_dilation(forb, iterations=4)
    floor_now = f2 & P['air'][b.V[ys+1-b.y0]] & P['solid'][b.V[ys-b.y0]]
    dw = nd.distance_transform_edt(floor_now)
    cand = floor_now & (dw <= 2.5) & ~forb
    # 바닥 턱: 벽 따라 노이즈가 높은 곳 1칸(드물게 2칸)
    nn = noise2(b.X, b.Z, 7, SEED+82+ys)
    bench = cand & (dw <= 1.5) & (nn > 0.25)
    for z, x in zip(*np.nonzero(bench)):
        h = 1+int(nn[z, x] > 0.6)
        for kk in range(h):
            b.V[ys+1+kk-b.y0, z, x] = ST['stone'] if (x+z+kk) % 4 else ST['mcobble']; b.tag[ys+1+kk-b.y0, z, x] = 6
    # 무너진 바위: 3–5 덩어리
    cz, cx = np.nonzero(cand & ~bench)
    nb_ = 0; seeds = []
    for i in rngf.permutation(len(cz)):
        if nb_ >= 3+len(k_) % 3: break
        z, x = cz[i], cx[i]
        if any(abs(z-a)+abs(x-c) < 7 for a, c in seeds): continue
        seeds.append((z, x)); nb_ += 1
        rx_, rz_, hh = rngf.uniform(1.3, 2.6), rngf.uniform(1.2, 2.4), rngf.uniform(1.6, 3.2)
        for dz in range(-3, 4):
            for dx in range(-3, 4):
                zz2, xx2 = z+dz, x+dx
                if not (0 <= zz2 < b.nz and 0 <= xx2 < b.nx) or not floor_now[zz2, xx2] or forb[zz2, xx2]: continue
                hcol = hh*(1-(dx/rx_)**2-(dz/rz_)**2)
                for kk in range(int(max(0, hcol))+1 if hcol > 0 else 0):
                    if P['air'][b.V[ys+1+kk-b.y0, zz2, xx2]]:
                        b.V[ys+1+kk-b.y0, zz2, xx2] = (ST['andesite'], ST['stone'], ST['mcobble'], ST['tuff'])[(xx2*3+zz2+kk) % 4]; b.tag[ys+1+kk-b.y0, zz2, xx2] = 6
    FEAT[k_] = dict(바닥턱칸=int(bench.sum()), 무너진바위=nb_)
OUT['방장식'] = FEAT
log('방 바닥 턱·무너진 바위', FEAT)

# ================================================================ 물 봉인·젖은 바위·빛
P = props()
n_seal = cv.seal()
_sl = np.array(cv.sealed) if getattr(cv, 'sealed', None) else np.zeros((0, 3), int)
Yg = b.Y[:, None, None]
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
            drop=dict(col=[(int(x+b.x0), int(z+b.z0)) for z, x in zip(*np.nonzero(shaft))], y0=86, y1=195),
            shape_ys=[86, 92, 114, 125, 142, 150, 176, 184, 200, 206], rooms={k: [int(v[1].sum())] for k, v in ROOMS.items()},
            door=[DX, 81, DZ], button=[DX+1, 82, DZ+1], drops=drops)
np.save(ED/'04-1B_동굴2_carved.npy', np.packbits(cv.carved))
(ED/'04-1B_동굴2_meta.json').write_text(json.dumps(meta, ensure_ascii=False), encoding='utf8')
n = save_edits(b, ED/'04-1B_편집_동굴2.npz')
OUT['바뀐칸'] = n
(QA/'04-1B_설계_동굴2.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)), encoding='utf8')
log('끝', n)
