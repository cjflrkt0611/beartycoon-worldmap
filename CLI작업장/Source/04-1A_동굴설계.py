"""04-1A 층층 폭포 동굴 설계 모형 (설계 시뮬레이션, 월드 쓰기 없음).
바위 = 진입로 복구 후 높이(Editing/04-1A_복구.npz g_after) 아래 전부. 그 안에 동굴 공기·물·선반·사다리·기포 기둥을 블록 단위로 그려
  - 벽 두께 검사(물 둘레 ≥6, 그 밖 ≥4, 의도한 입구·채광창·천장 구멍 제외)
  - 굴착량·선반 보강량·물 블록 수·바뀌는 리전
  - 그림용 배열(Editing/04-1A_동굴①.npz, 04-1A_동굴②.npz)
을 만든다. 실제 B 적용은 이 모형을 기준으로 다시 다듬는다(가장자리 손질·조명·식생은 B에서).
라벨: 0 바위, 1 동굴 공기, 2 고인 물(웅덩이), 3 바깥 공기, 4 사다리·덩굴, 5 기포 기둥, 6 운석 암석, 7 수정, 8 빛(바닥 빛·발광), 9 선반·길 바위, 10 떨어지는 물(폭포), 11 철문, 12 영혼 모래
실행: python -I Source/04-1A_동굴설계.py
"""
import json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'
OX, OZ = 4104, 1054
SEED = 41015
ROCK, AIR, POOL, OUT, LAD, BUB, MET, CRY, LIT, PATH, FALL, DOOR, SOUL = range(13)

def noise_fn(seed, n=6):
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 2*np.pi, (n, 3)); fr = rng.uniform(0.6, 1.0, n)*np.arange(1, n+1)
    am = 1/np.arange(1, n+1)**1.2
    def f(theta, y):
        v = np.zeros(np.broadcast(theta, y).shape)
        for k in range(n):
            v += am[k]*np.sin(fr[k]*theta+ph[k, 0]+0.07*y*fr[k]*0.3+ph[k, 1])*np.cos(0.045*y*(k+1)/2+ph[k, 2])
        return v/am.sum()
    return f

class Model:
    def __init__(self, name, box, g):
        self.name = name; self.x0, self.z0, self.y0, self.x1, self.z1, self.y1 = box
        self.nx, self.nz, self.ny = self.x1-self.x0, self.z1-self.z0, self.y1-self.y0
        gl = g[self.z0-OZ:self.z1-OZ, self.x0-OX:self.x1-OX]
        Y = np.arange(self.y0, self.y1)[:, None, None]
        self.L = np.where(Y <= gl[None], ROCK, OUT).astype(np.int8)   # [y, z, x]
        self.g = gl
        self.carved = np.zeros_like(self.L, bool)
        self.openings = np.zeros_like(self.L, bool)   # 의도한 개구부(두께 검사 제외)
        self.marks = []   # (종류, x, y, z, 글)
        self.path = []    # (x, y, z, 방식) 보행 경로 점
        self.added_rock = 0
    def idx(self, x, y, z): return int(round(y))-self.y0, int(round(z))-self.z0, int(round(x))-self.x0
    def carve(self, m, lab=AIR):
        self.L[m] = lab; self.carved |= m
    def grid(self):
        Y, Z, X = np.meshgrid(np.arange(self.y0, self.y1), np.arange(self.z0, self.z1), np.arange(self.x0, self.x1), indexing='ij')
        return X, Y, Z

    def tube(self, pts, w=6, h=6, lab=AIR, rough=0.6, seed=0):
        """pts: [(x,z,yfloor)...] 바닥 평평한 굴. 폭 w, 높이 h(가운데 높고 가장자리 낮은 아치)."""
        nf = noise_fn(SEED+seed, 4)
        P = []
        for (a, b) in zip(pts[:-1], pts[1:]):
            n = int(max(2, math.dist(a[:2], b[:2])*2))
            for t in np.linspace(0, 1, n, endpoint=False):
                P.append([a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t])
        P.append(list(pts[-1])); P = np.array(P)
        L = np.cumsum(np.r_[0, np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1]))])
        for (x, z, yf), s in zip(P, L):
            ww = w/2*(1+0.18*rough*nf(np.array(s/9.0), np.array(0.0)))
            hh = h*(1+0.15*rough*nf(np.array(s/7.0+3), np.array(0.0)))
            r = int(ww)+2
            xs = np.arange(int(x)-r, int(x)+r+1); zs = np.arange(int(z)-r, int(z)+r+1)
            XX, ZZ = np.meshgrid(xs, zs)
            d = np.hypot(XX-x, ZZ-z)
            ok = d <= ww
            for xx, zz, dd in zip(XX[ok], ZZ[ok], d[ok]):
                top = yf+hh*math.sqrt(max(0.0, 1-(dd/(ww+0.01))**2))+1
                yi0 = int(round(yf))+1; yi1 = int(round(top))+1
                iy0, iz, ix = self.idx(xx, yi0, zz); iy1 = yi1-self.y0
                if 0 <= iz < self.nz and 0 <= ix < self.nx:
                    sl = self.L[max(0, iy0):max(0, iy1), iz, ix]
                    m = sl != OUT
                    sl[m] = lab; self.carved[max(0, iy0):max(0, iy1), iz, ix] |= m
        return P

    def room(self, cx, cz, yf, h, rx, rz, seed=0, rough=0.22, flat_floor=True):
        nf = noise_fn(SEED+seed, 6)
        X, Y, Z = self.grid()
        th = np.arctan2(X-cx, -(Z-cz)); t = (Y-yf)/h
        prof = np.clip(1-np.abs(2*t-1)**3.2, 0, 1)**0.5
        k = 1+rough*nf(th*1.0, Y.astype(float))
        rr = np.hypot((X-cx)/(rx*k), (Z-cz)/(rz*k))
        m = (rr <= np.maximum(prof, 0.55*(t >= 0)*(t <= 0.35))) & (Y > yf) & (Y <= yf+h) & (self.L != OUT)
        self.carve(m)
        return m

def polar(cx, cz, X, Z): return np.degrees(np.arctan2(X-cx, -(Z-cz))) % 360, np.hypot(X-cx, Z-cz)

# ------------------------------------------------------------------ 동굴 ① 열린 수직 홀형 (고원① = W 고원)
def cave1(g):
    M = Model('①', (4300, 1905, 66, 4485, 2010, 222), g)
    nf = noise_fn(SEED+1, 7)
    X, Y, Z = M.grid()
    # 홀 중심선: 거의 곧게 선 홀 (4415,1960) → 꼭대기 균열 (4429,1957). 균열 바로 아래가 P1 웅덩이(낙하 안전)
    yb, yt = 72, 211
    cxy = lambda y: 4415+(np.clip((y-185)/(yt-185), 0, 1))*14+2.0*np.sin(y/19.0)
    czy = lambda y: 1960-(np.clip((y-185)/(yt-185), 0, 1))*3+1.5*np.cos(y/27.0)
    rxy = lambda y: np.where(y < 190, 27+3*np.sin(y/33.0), 27-(y-190)/(yt-190)*17)
    rzy = lambda y: np.where(y < 190, 21+2*np.cos(y/29.0), 21-(y-190)/(yt-190)*15)
    cxv, czv = cxy(Y), czy(Y)
    th = np.arctan2(X-cxv, -(Z-czv))
    k = 1+0.13*nf(th, Y.astype(float))+0.05*np.sin(5*th+Y/11.0)
    rr = np.hypot((X-cxv)/(rxy(Y)*k), (Z-czv)/(rzy(Y)*k))
    hall = (rr <= 1) & (Y >= yb) & (Y <= yt) & (M.L != OUT)
    M.carve(hall)
    # 천장 균열(하늘 구멍): 정상 Y218까지 길쭉한 틈 (중심 4436,1957, 18×6), 위성 부지(X≥4465)에서 17칸 떨어짐
    crack = (np.hypot((X-4429)/9.0, (Z-1957)/3.2+0.3*np.sin((X-4429)/3.0)) <= 1) & (Y > yt-3) & (M.L != OUT)
    M.carve(crack); M.openings |= crack & (Y >= 214)
    M.marks.append(('구멍', 4429, 218, 1957, '천장 균열(하늘) 18×6, 정상 Y218 — 정상에서 뛰어들면 P1 깊은 웅덩이로 (한 방향 낙하로)'))
    # 진입 굴: 서벽 산록 발치 (4314,1977) Y73 → 홀 서쪽 (4390,1964) Y77
    P = M.tube([(4312, 1978, 72), (4330, 1976, 73), (4350, 1972, 75), (4370, 1968, 76), (4390, 1964, 77)], w=7, h=7, seed=11)
    mouth = (X < 4322) & (np.abs(Z-1977) < 6) & (Y >= 72) & (Y <= 81)
    M.openings |= mouth & M.carved
    M.marks.append(('입구', 4314, 73, 1977, '입구 M1: 서벽 산록 발치, 젖은 바위 틈(7×7), 안쪽 10칸 물받이 웅덩이(바깥으로 흐르지 않음)'))
    for x, z, y in [(4312, 1978, 73), (4390, 1964, 78)]: M.path.append((x, y, z, '걷기'))
    # 단(웅덩이 수면 Y): P1 바닥 홀, P2–P6 벽을 따라 나선형으로 겹치는 계단 폭포(위 단 하류 끝이 아래 단 웅덩이 위)
    tiers = [dict(n='P1', ys=77, a0=0, a1=360, depth=27, pool=(0, 360), fall=None),
             dict(n='P2', ys=101, a0=50, a1=130, depth=15, fall=24),
             dict(n='P3', ys=126, a0=100, a1=200, depth=14, fall=25),
             dict(n='P4', ys=154, a0=20, a1=110, depth=14, fall=28),
             dict(n='P5', ys=187, a0=60, a1=150, depth=13, fall=33),
             dict(n='P6', ys=208, a0=130, a1=200, depth=9, fall=21)]
    th_deg = np.degrees(th) % 360
    R = np.hypot((X-cxv), (Z-czv)); Rw = R/np.maximum(rr, 1e-3)   # 그 방향 벽까지 거리
    dwall = Rw-R
    ledges = {}
    for t in tiers[1:]:
        a0, a1 = t['a0'], t['a1']; ys = t['ys']
        sec = ((th_deg-a0) % 360) <= ((a1-a0) % 360)
        thick = 6
        ledge = hall & sec & (dwall <= t['depth']) & (Y <= ys) & (Y >= ys-thick+np.clip((t['depth']-dwall)/2.5, 0, thick-1).astype(int))
        M.L[ledge] = ROCK; M.added_rock += int(ledge.sum())
        # 웅덩이: 가장자리 2칸(벽 쪽 길) 남기고 깊이 3
        mid = (a0+((a1-a0) % 360)/2) % 360
        pool = ledge & (dwall >= 2.5) & (dwall <= t['depth']-1.5) & (((th_deg-a0) % 360) >= 6) & (((th_deg-a0) % 360) <= ((a1-a0) % 360)-6) & (Y >= ys-3)
        M.L[pool] = POOL
        # 바닥 빛(바다 랜턴) — 웅덩이 바닥
        lit = ledge & (Y == ys-4) & nd.binary_dilation(pool, iterations=1) & ((X+Z) % 5 == 0)
        M.L[lit] = LIT
        ledges[t['n']] = dict(sec=(a0, a1), mid=mid)
    # P1: 홀 바닥 웅덩이 수면 77, 깊이 5(정상 균열 아래 141칸 낙하 받음)
    p1 = hall & (Y <= 77) & (Y >= 72) & (rr <= 0.86)
    M.L[p1] = POOL
    M.L[hall & (Y < 72)] = ROCK
    floor1 = hall & (Y <= 77) & (rr > 0.86)
    M.L[floor1] = ROCK
    M.L[p1 & (Y == 72) & ((X+2*Z) % 6 == 0)] = LIT
    # 폭포: 위 단 웅덩이 끝(하류 끝)에서 아래 단 웅덩이로. 커튼 폭 5(P5→P4는 7, 기포 기둥 2칸 숨김)
    def fall_at(theta_deg, dw, ytop, ybot, width, bubble=False):
        thr = math.radians(theta_deg)
        yy = np.arange(ybot, ytop+1)
        cx_, cz_ = cxy(yy), czy(yy)
        rwall = (rxy(yy)*rzy(yy))/np.hypot(rzy(yy)*math.sin(thr), rxy(yy)*math.cos(thr))
        rad = rwall-dw
        fx = cx_+rad*math.sin(thr); fz = cz_-rad*math.cos(thr)
        tx, tz = math.cos(thr), math.sin(thr)
        for y, x, z in zip(yy, fx, fz):
            for j in range(-(width//2), width//2+1):
                ix, iz = int(round(x+tx*j)), int(round(z+tz*j))
                iy = y-M.y0
                if 0 <= ix-M.x0 < M.nx and 0 <= iz-M.z0 < M.nz and M.L[iy, iz-M.z0, ix-M.x0] == AIR:
                    M.L[iy, iz-M.z0, ix-M.x0] = FALL
            if bubble:
                for j in (0, 1):
                    ix, iz = int(round(x-math.sin(thr)*1.5+tx*j)), int(round(z+math.cos(thr)*1.5+tz*j))
                    if 0 <= ix-M.x0 < M.nx and 0 <= iz-M.z0 < M.nz:
                        M.L[y-M.y0, iz-M.z0, ix-M.x0] = BUB
        return (float(fx[len(fx)//2]), float(fz[len(fz)//2]))
    falls = []
    # (위 단, 아래 단, 각도: 위 단 하류 끝 = 아래 단 웅덩이 위, 벽에서 거리)
    falls.append(('F1 P2→P1', fall_at(60, 15.5, 100, 78, 5), 24))
    falls.append(('F2 P3→P2', fall_at(115, 14.5, 125, 102, 5), 25))
    falls.append(('F3 P4→P3', fall_at(105, 14.5, 153, 127, 5), 28))
    falls.append(('F4 P5→P4 (기포 기둥)', fall_at(85, 13.5, 186, 151, 7, bubble=True), 33))   # P4 웅덩이 바닥(151) 영혼 모래
    falls.append(('F5 P6→P5', fall_at(138, 9.5, 207, 188, 5), 21))
    # 샘(물 근원): P6 남동 벽 갈라진 틈(정상 균열로 스미는 빗물·눈 녹은 물이 모이는 바위 틈)
    M.marks.append(('샘', int(cxy(209)+8), 209, int(czy(209)+10), '물 근원: P6 남동 벽 바위 틈 샘(원천 3칸) → P6 웅덩이'))
    # 오르는 길(선반·커튼 뒤·덩굴/사다리·기포 기둥) — 각도 범위(0=북, 시계방향)와 Y
    segs = [('S1 선반', 'shelf', 270, 440, 78, 101, '홀 북벽을 감아 오름(1:3.3), 끝에서 F1 커튼 뒤로 P2 둘레'),
            ('S2 덩굴·사다리', 'ladder', 128, 128, 101, 126, '젖은 바위 덩굴 12+13, 가운데 3×3 휴식참'),
            ('S3 선반', 'shelf', 190, 400, 126, 154, '남·서·북벽 선반(1:3.3), 서벽 Y141에서 W1 채광창 곁굴'),
            ('S4 기포 기둥/사다리', 'ladder', 105, 105, 154, 187, '빠른 길: F4 커튼 속 기포 기둥 33칸. 걷는 길: F4 커튼 뒤 → 사다리 16+17(휴식참 1)'),
            ('S5 덩굴', 'ladder', 150, 150, 187, 208, '젖은 바위 덩굴 10+11(휴식참 1)'),
            ('S6 균열 선반', 'shelf', 200, 250, 208, 218, '천장 균열 벽 선반으로 정상에 올라섬(10칸)')]
    for name, mode, a0, a1, ya, yb_, note in segs:
        n = max(2, int(abs(a1-a0)/3))
        for i, a in enumerate(np.linspace(a0, a1, n)):
            yy = ya+(yb_-ya)*i/(n-1)
            thr = math.radians(a % 360)
            rw = float((rxy(yy)*rzy(yy))/math.hypot(rzy(yy)*math.sin(thr), rxy(yy)*math.cos(thr)))
            r = rw-1.8
            x = cxy(yy)+r*math.sin(thr); z = czy(yy)-r*math.cos(thr)
            M.path.append((float(x), float(yy), float(z), mode))
            if mode in ('shelf', 'curtain'):
                for dr in (0.6, 1.8, 3.0):
                    xx = cxy(yy)+(rw-dr)*math.sin(thr); zz = czy(yy)-(rw-dr)*math.cos(thr)
                    for dy in (1, 2, 3):
                        iy, iz, ix = M.idx(xx, yy-dy, zz)
                        if 0 <= iy < M.ny and 0 <= iz < M.nz and 0 <= ix < M.nx and M.L[iy, iz, ix] in (AIR, FALL):
                            M.L[iy, iz, ix] = PATH; M.added_rock += 1
            if mode == 'ladder':
                for yy2 in range(int(ya), int(yb_)+1):
                    xx = cxy(yy2)+(rw-0.6)*math.sin(thr); zz = czy(yy2)-(rw-0.6)*math.cos(thr)
                    iy, iz, ix = M.idx(xx, yy2, zz)
                    if 0 <= iy < M.ny and M.L[iy, iz, ix] == AIR: M.L[iy, iz, ix] = LAD
                break
    # 곁굴: S1 수정(P2 북벽), W1 채광창(P4 서벽 → 서쪽 절벽), S3 옛 바람 사원 흔적(P6 동벽 작은 방 + 정상까지 바람 구멍)
    M.tube([(4410, 1941, 101), (4405, 1930, 102), (4400, 1924, 102)], w=5, h=5, seed=21)
    M.marks.append(('곁굴', 4401, 102, 1925, '곁굴 S1 수정 굴(15칸): 자수정·방해석, 보상 상자 자리'))
    W1 = M.tube([(4392, 1968, 140), (4376, 1972, 140), (4360, 1974, 141), (4340, 1977, 141)], w=5, h=5, seed=22)
    win = (X <= 4358) & (np.abs(Z-1976) <= 5) & (Y >= 140) & (Y <= 148)
    M.openings |= win & M.carved
    M.marks.append(('창', 4348, 142, 1976, '채광창 W1(Y142, 서쪽 절벽): 불규칙 5×5, 턱 1칸 — 서쪽 저지·북부 설산 방향 조망'))
    M.room(4440, 1978, 207, 5, 6, 5, seed=23)
    M.tube([(4428, 1972, 207), (4436, 1976, 207)], w=4, h=3, seed=24)
    M.openings |= (np.abs(X-4440) <= 1) & (np.abs(Z-1978) <= 1) & (Y >= 210)
    M.marks.append(('곁굴', 4440, 209, 1978, '곁굴 S3 옛 바람 사원 흔적: 이끼 석벽 조각 + 정상으로 1×1 바람 구멍(바람 소리)'))
    for (x, z) in [(4440, 1978)]:
        iy0 = 215-M.y0; iz, ix = z-M.z0, x-M.x0
        M.L[iy0:, iz, ix][M.L[iy0:, iz, ix] == ROCK] = AIR
    # 빛: 길 둘레 8칸마다 발광(빛 8 이상 권장), 벽 발광 이끼
    pts = np.array([(p[0], p[1], p[2]) for p in M.path])
    for i in range(0, len(pts), 3):
        x, y, z = pts[i]
        iy, iz, ix = M.idx(x, y+3, z)
        if 0 <= iy < M.ny and 0 <= iz < M.nz and 0 <= ix < M.nx and M.L[iy, iz, ix] == AIR: M.L[iy, iz, ix] = LIT
    info = dict(tiers=tiers, falls=falls, segs=[s[:1]+s[2:] for s in segs], center_bottom=(4408, 1962), crack=(4436, 1957), mouth=(4314, 1977, 73))
    return M, info

# ------------------------------------------------------------------ 동굴 ② 이어진 방형 (고원② = SE 고원)
def cave2(g):
    M = Model('②', (5335, 2150, 76, 5485, 2275, 232), g)
    X, Y, Z = M.grid()
    rooms = [dict(n='R1 물안개 입구 방', c=(5377, 2228), yf=81, h=26, r=(13, 10), seed=31, pool=81),
             dict(n='R2 바람 창 방', c=(5410, 2232), yf=109, h=26, r=(13, 10), seed=32, pool=109),
             dict(n='R3 커튼 회랑', c=(5398, 2186), yf=137, h=22, r=(19, 9), seed=33, pool=137),
             dict(n='R4 굴뚝 폭포 방', c=(5452, 2192), yf=171, h=24, r=(14, 12), seed=34, pool=171),
             dict(n='R5 운석 방', c=(5432, 2213), yf=196, h=18, r=(14, 12), seed=35, pool=195)]
    for r in rooms:
        r['mask'] = M.room(r['c'][0], r['c'][1], r['yf'], r['h'], r['r'][0], r['r'][1], seed=r['seed'])
    # 웅덩이: 방 바닥 한쪽(위 방 폭포가 떨어지는 쪽)에 3칸 깊이
    pools = [((5384, 2222), 7, 5), ((5405, 2226), 7, 5), ((5412, 2184), 9, 4), ((5447, 2186), 7, 6), ((5439, 2210), 6, 5)]
    for r, ((px, pz), prx, prz) in zip(rooms, pools):
        ys = r['pool']
        m = (np.hypot((X-px)/prx, (Z-pz)/prz) <= 1) & (Y <= ys) & (Y >= ys-3) & (M.L != OUT)
        M.L[m] = POOL
        M.L[m & (Y == ys-3) & ((X+Z) % 4 == 0)] = LIT
        r['poolc'] = (px, pz)
    # 입구 굴: 옛 남동 사다리 자리(R10 길 끝 바로 앞) 남서벽 발치 (5352,2251) Y80 → R1
    M.tube([(5350, 2255, 80), (5356, 2247, 80), (5364, 2238, 81), (5371, 2232, 81)], w=7, h=7, seed=41)
    mouth = (Z > 2244) & (X < 5360) & (Y >= 80) & (Y <= 89) & M.carved
    M.openings |= mouth
    M.marks.append(('입구', 5352, 80, 2251, '입구 M2: 옛 남동 사다리 자리, 남서벽 발치 젖은 바위 아치(7×7) — R10 길 끝과 바로 이어짐'))
    # 철문 지름길: R5 남서 곁굴 → 마른 수직굴 (5388,2250) Y196→80 → 문간 웅덩이(깊이 5) → 철문 → 입구 굴(R10 길 끝 앞)
    M.tube([(5420, 2220, 196), (5406, 2236, 196), (5391, 2248, 196)], w=4, h=4, seed=43)
    M.carve((np.hypot(X-5388, Z-2250) <= 2.0) & (Y > 80) & (Y <= 199) & (M.L != OUT))
    M.carve((np.hypot((X-5388)/4.0, (Z-2250)/4.0) <= 1) & (Y > 75) & (Y <= 86) & (M.L != OUT))
    M.L[(np.hypot((X-5388)/3.2, (Z-2250)/3.2) <= 1) & (Y <= 80) & (Y >= 76) & M.carved] = POOL
    M.tube([(5385, 2249, 80), (5375, 2246, 80), (5364, 2242, 80)], w=3, h=3, seed=42)
    iy, iz, ix = M.idx(5370, 81, 2244)
    M.L[iy:iy+2, iz, ix] = DOOR
    M.marks.append(('문', 5370, 81, 2244, '철문(Y81): 문간 방 쪽에만 돌 버튼 → 입구 굴로 나옴. 입구 쪽에서는 열 수 없음'))
    M.marks.append(('낙하', 5390, 196, 2248, '한 방향 낙하로: R5 남서 곁굴 → 마른 수직굴 116칸 → 문간 웅덩이(깊이 5) → 철문 → 입구'))
    # 방 사이 굴(오르기): 방향·높이·크기를 바꿈
    links = [('T1 R1→R2 선반+굴', 'shelf', [(5388, 2232, 82), (5392, 2238, 90), (5396, 2242, 98), (5400, 2240, 104), (5404, 2236, 109)], 5, 5, 28, 'R1 동벽을 감는 선반(1:3.3) → 낮은 굴로 R2 바닥에 나옴'),
             ('T2 R2→R3 덩굴 굴뚝', 'ladder', [(5404, 2222, 109), (5402, 2210, 110), (5400, 2198, 110)], 4, 4, 28, '좁은 굴(북쪽) → 덩굴 굴뚝 14+14(휴식참 1) → R3 바닥 구멍으로 불쑥 나옴'),
             ('T3 R3→R4 커튼 뒤+기포 굴뚝', 'curtain', [(5415, 2184, 137), (5428, 2186, 142), (5438, 2189, 150), (5444, 2192, 160), (5447, 2192, 171)], 5, 5, 34, '빠른 길: R3 커튼 안 기포 굴뚝 34칸. 걷는 길: 커튼 뒤 → 사다리 11+12(휴식참 1) → 선반 11'),
             ('T4 R4→R5 선반+사다리', 'shelf', [(5460, 2200, 171), (5460, 2210, 177), (5452, 2222, 183), (5444, 2224, 183)], 6, 6, 24, 'R4 동벽 선반 12칸 → 사다리 12칸으로 R5 운석 방 바닥 가장자리'),
             ('T5 R5→정상 덩굴', 'ladder', [(5424, 2206, 196), (5421, 2202, 196)], 4, 4, 30, '운석 잔해 비탈 → 덩굴 벽 15+15(휴식참 1) → 구멍 옆 바위 틈으로 정상')]
    for name, mode, pts, w, h, rise, note in links:
        M.tube(pts, w=w, h=h, seed=sum(map(ord, name)) % 100)
        if mode == 'ladder':
            x, z, y = pts[-1]
            ch = (np.hypot(X-x, Z-z) <= 1.6) & (Y > y) & (Y <= y+rise+3) & (M.L != OUT)
            M.carve(ch)
            iy, iz, ix = M.idx(x+1, y, z)
            M.L[y+1-M.y0:y+rise+1-M.y0, iz, ix] = LAD
        for (x, z, y) in pts: M.path.append((x, y, z, mode))
    # T4 끝 사다리(183→196)
    M.carve((np.hypot(X-5442, Z-2224) <= 1.6) & (Y > 183) & (Y <= 198) & (M.L != OUT))
    iy, iz, ix = M.idx(5443, 184, 2224); M.L[iy:iy+12, iz, ix] = LAD
    # R5 → 정상: 운석이 뚫은 천장 구멍 (5435,2214) 지름 9, Y214–226 둥글게 부서진 굴뚝
    hole = (np.hypot(X-5435, Z-2214) <= 4.5+0.8*np.sin(np.arctan2(X-5435, Z-2214)*5)) & (Y >= 210) & (M.L != OUT)
    M.carve(hole); M.openings |= hole
    M.marks.append(('구멍', 5435, 226, 2214, '운석 천장 구멍 지름 9: 빛줄기가 운석 조각 위로'))
    ex = (np.hypot(X-5421, Z-2201) <= 1.8) & (Y >= 196) & (M.L != OUT)
    M.carve(ex); M.openings |= ex & (Y >= 220)
    # 운석 조각: R5 바닥 가운데 어두운 암석 덩어리 + 수정
    met = (np.hypot((X-5432)/3.4, (Z-2214)/2.7)+np.abs(Y-197.5)/2.4 <= 1.1) & (Y >= 196)
    M.L[met & (M.L == AIR)] = MET
    shell = nd.binary_dilation(met, iterations=1) & ~met & (M.L == AIR) & (Y >= 197)
    M.L[shell & (((X*7+Z*3+Y*5) % 11) == 0)] = CRY
    # 바닥에 흩어진 작은 운석 조각
    for (x, z) in [(5425, 2208), (5440, 2219), (5437, 2205), (5427, 2221)]:
        iy, iz, ix = M.idx(x, 197, z)
        if M.L[iy, iz, ix] == AIR: M.L[iy, iz, ix] = MET
        if M.L[iy+1, iz, ix] == AIR and (x+z) % 2 == 0: M.L[iy+1, iz, ix] = CRY
    # 폭포(방에서 방으로): 위 방 웅덩이 → 바위 속 물길 → 아래 방 천장 틈에서 떨어짐
    falls = []
    fdef = [('F1 R2→R1', (5386, 2224), 108, 82, 3), ('F2 R3→R2', (5406, 2222), 136, 110, 4), ('F3 R4→R3 (기포 굴뚝)', (5420, 2184), 170, 138, 5), ('F4 R5→R4', (5448, 2196), 194, 172, 3)]
    for name, (fx, fz), yt, yb2, w in fdef:
        for y in range(yb2, yt+1):
            for j in range(-(w//2), w//2+1):
                iy, iz, ix = M.idx(fx+j, y, fz)
                if 0 <= iz < M.nz and 0 <= ix < M.nx:
                    if M.L[iy, iz, ix] == ROCK: M.L[iy, iz, ix] = FALL; M.carved[iy, iz, ix] = True
                    elif M.L[iy, iz, ix] == AIR: M.L[iy, iz, ix] = FALL
        falls.append((name, (fx, fz), yt-yb2+1))
    # 기포 굴뚝: R3 웅덩이 바닥(134) 영혼 모래 → R4 웅덩이(171), 커튼 바로 뒤 2×1
    for y in range(134, 172):
        for j in (0, 1):
            iy, iz, ix = M.idx(5420+j, y, 2186)
            M.L[iy, iz, ix] = BUB; M.carved[iy, iz, ix] = True
    iy, iz, ix = M.idx(5420, 133, 2186); M.L[iy, iz, ix:ix+2] = SOUL
    # 채광창: R2 남쪽 → 남벽 Y113
    M.tube([(5410, 2240, 112), (5410, 2248, 113), (5410, 2258, 113)], w=5, h=5, seed=44)
    M.openings |= (Z >= 2249) & (np.abs(X-5410) <= 4) & (Y >= 113) & (Y <= 120) & M.carved
    M.marks.append(('창', 5410, 114, 2254, '채광창 W2(Y114, 남벽): S 고원·다리 6·남쪽 저지 조망'))
    # 곁굴
    M.tube([(5366, 2222, 81), (5356, 2214, 82), (5350, 2208, 82)], w=4, h=4, seed=45)
    M.marks.append(('곁굴', 5352, 82, 2210, '곁굴 S1 이끼 샘: 발광 이끼·작은 보상'))
    M.tube([(5384, 2180, 137), (5374, 2172, 138), (5368, 2166, 138)], w=4, h=5, seed=46)
    M.marks.append(('곁굴', 5370, 138, 2168, '곁굴 S2 옛 바람 사원 흔적: 무너진 석벽·바람 구멍'))
    M.tube([(5462, 2182, 171), (5470, 2174, 172), (5474, 2168, 172)], w=4, h=5, seed=47)
    M.marks.append(('곁굴', 5472, 172, 2170, '곁굴 S3 수정 균열: 자수정·방해석'))
    M.marks.append(('샘', 5444, 198, 2204, '물 근원: R5 동쪽 벽 샘(원천 3칸) → R5 웅덩이'))
    for (x, y, z, mode) in M.path:
        iy, iz, ix = M.idx(x, y+4, z)
        if 0 <= iy < M.ny and 0 <= iz < M.nz and 0 <= ix < M.nx and M.L[iy, iz, ix] == AIR: M.L[iy, iz, ix] = LIT
    info = dict(rooms=[{k: v for k, v in r.items() if k != 'mask'} for r in rooms], falls=falls, links=[(l[0], l[1], l[5], l[6]) for l in links], mouth=(5352, 2251, 80))
    return M, info

def check(M):
    """두께: 동굴 칸(공기·물)에서 바깥 공기까지 3D 거리(개구부 제외)."""
    cav = np.isin(M.L, (AIR, POOL, LAD, BUB, FALL, PATH, LIT, MET, CRY, DOOR)) & M.carved
    out = (M.L == OUT)
    # 개구부 둘레 4칸은 검사에서 뺌
    near_open = nd.binary_dilation(M.openings, iterations=6)
    d = nd.distance_transform_edt(~out)
    water = np.isin(M.L, (POOL, FALL, BUB))
    bad_w = water & (d < 6) & ~near_open
    bad_a = cav & ~water & (d < 4) & ~near_open
    return dict(cave_cells=int(cav.sum()), water_cells=int(water.sum()), min_thick_water=float(d[water & ~near_open].min()) if (water & ~near_open).any() else None,
                min_thick_air=float(d[cav & ~water & ~near_open].min()) if (cav & ~water & ~near_open).any() else None,
                thin_water_cells=int(bad_w.sum()), thin_air_cells=int(bad_a.sum()),
                thin_where=[(int(x+M.x0), int(y+M.y0), int(z+M.z0)) for y, z, x in np.argwhere(bad_w | bad_a)[::max(1, int((bad_w | bad_a).sum()//8))]][:8],
                excavated=int((M.carved & (M.L != OUT)).sum()), added_rock=int(M.added_rock),
                regions=sorted({f'r.{(x+M.x0)//512}.{(z+M.z0)//512}.mca' for y, z, x in np.argwhere(M.carved)[::50]}))

def main():
    A = np.load(ED/'04-1A_복구.npz'); g = A['g_after'].astype(int)
    G = g
    out = {}
    for fn, key in ((cave1, '①'), (cave2, '②')):
        M, info = fn(G)
        c = check(M)
        out[key] = dict(info=info, check=c, marks=M.marks, box=[M.x0, M.z0, M.y0, M.x1, M.z1, M.y1])
        np.savez_compressed(ED/f'04-1A_동굴{key}.npz', L=M.L, carved=M.carved, openings=M.openings, box=np.array([M.x0, M.z0, M.y0, M.x1, M.z1, M.y1]),
                            path=np.array([(p[0], p[1], p[2]) for p in M.path]), pathmode=np.array([p[3] for p in M.path]))
        print(key, c)
    (QA/'04-1A_동굴설계.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)), encoding='utf8')

if __name__ == '__main__':
    main()
