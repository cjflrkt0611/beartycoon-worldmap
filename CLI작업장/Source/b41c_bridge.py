"""04-1C 곡선 다리 도구: 중심선(곡률 매듭 → 적분), 옆모습(양쪽 다른 포물선 꼴 처짐), 반 칸 격자 높이 → 블록(판·반블록·계단),
울타리 줄, 받침, 착지 바위 턱, 검사(걷기 턱·머리·울타리·구멍·곡선 수치). 월드 쓰기 없음."""
import math
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from b41_lib import REG, AIR, props, noise2, noise3
from b41_restore import S

HW = 3.5          # 반폭(폭 7)
EXT = 2.0         # 착지 쪽으로 상판을 땅 위로 더 놓는 길이

# ---------------------------------------------------------------- 중심선
def centerline(P0, a0, ks, N, ds=0.05, ext=6.0, smooth=True):
    """곡률 매듭 ks(0..N 고르게) → (부드럽게) → 방위각 적분. 양 끝은 접선 방향 직선으로 ext 만큼 늘림. 반환 dict(s,x,z,phi,k)"""
    n = int(round(N/ds))+1
    s = np.linspace(0, N, n)
    kn = np.interp(s, np.linspace(0, N, len(ks)), ks)
    if smooth: kn = gaussian_filter1d(kn, n/12, mode='nearest')
    phi = a0+np.r_[0, np.cumsum((kn[1:]+kn[:-1])/2*(N/(n-1)))]
    c, si = np.cos(phi), np.sin(phi); d = N/(n-1)
    x = P0[0]+np.r_[0, np.cumsum((c[1:]+c[:-1])/2*d)]
    z = P0[1]+np.r_[0, np.cumsum((si[1:]+si[:-1])/2*d)]
    m = int(round(ext/ds))
    sw = -np.arange(m, 0, -1)*ds; se = N+np.arange(1, m+1)*ds
    xw = x[0]+sw*math.cos(phi[0]); zw = z[0]+sw*math.sin(phi[0])
    xe = x[-1]+(se-N)*math.cos(phi[-1]); ze = z[-1]+(se-N)*math.sin(phi[-1])
    return dict(s=np.r_[sw, s, se], x=np.r_[xw, x, xe], z=np.r_[zw, z, ze], phi=np.r_[np.full(m, phi[0]), phi, np.full(m, phi[-1])],
                k=np.r_[np.zeros(m), kn, np.zeros(m)], N=N)

def project(C, px, pz):
    """점들 → (s, 옆 거리 d(+는 진행 방향 오른쪽), 방위각)"""
    tr = cKDTree(np.stack([C['x'], C['z']], 1))
    _, i = tr.query(np.stack([px, pz], -1).reshape(-1, 2))
    i = i.reshape(np.shape(px))
    dx, dz = px-C['x'][i], pz-C['z'][i]
    ph = C['phi'][i]
    d = -dx*np.sin(ph)+dz*np.cos(ph)
    return C['s'][i], d, ph

# ---------------------------------------------------------------- 옆모습
def make_profile(N, Tw, Te, f, depth, pw=2.0, pe=2.0):
    s0 = f*N; Hm = Tw-depth
    def h(s):
        s = np.clip(np.asarray(s, float), 0, N)
        uw = np.clip((s0-s)/s0, 0, 1); ue = np.clip((s-s0)/(N-s0), 0, 1)
        return np.where(s <= s0, Hm+depth*uw**pw, Hm+(Te-Hm)*ue**pe)
    return h, s0, Hm

# ---------------------------------------------------------------- 상판(반 칸 격자)
CARD = {'east': (1, 0), 'west': (-1, 0), 'south': (0, 1), 'north': (0, -1)}
def card_of(ph, sign=1):
    a = math.atan2(math.sin(ph), math.cos(ph))
    if sign < 0: a = math.atan2(-math.sin(ph), -math.cos(ph))
    deg = math.degrees(a)
    if -45 <= deg < 45: return 'east'
    if 45 <= deg < 135: return 'south'
    if deg >= 135 or deg < -135: return 'west'
    return 'north'

def sub_heights(rep):
    """칸 표현 → 2×2 반 칸 윗면 [dz][dx]. rep=('u', L) 또는 ('st', T, facing)"""
    if rep[0] == 'u': return np.full((2, 2), rep[1])
    T, f = rep[1], rep[2]
    a = np.full((2, 2), T-0.5)
    if f == 'east': a[:, 1] = T
    elif f == 'west': a[:, 0] = T
    elif f == 'south': a[1, :] = T
    else: a[0, :] = T
    return a

def build_deck(cells, C, h, N):
    """cells: [(x,z)] 상판 칸. 반 칸마다 높이 → 반 칸 반올림 → 칸 표현 → 이웃 턱 0.5 넘으면 낮은 쪽을 올림(반복).
    반환: rep dict, s dict, d dict"""
    rep = {}; sd = {}
    for (x, z) in cells:
        px = np.array([[x+0.25, x+0.75], [x+0.25, x+0.75]]); pz = np.array([[z+0.25, z+0.25], [z+0.75, z+0.75]])
        s_, d_, ph = project(C, px, pz)
        q = np.round(h(s_)*2)/2
        sc, dc, phc = project(C, np.array([x+0.5]), np.array([z+0.5]))
        sd[(x, z)] = (float(sc[0]), float(dc[0]), float(phc[0]))
        lo, hi = q.min(), q.max()
        if hi == lo: rep[(x, z)] = ('u', float(lo))
        elif hi-lo == 0.5 and hi == int(hi):
            # 높아지는 쪽(옆모습 기울기 부호) 기본 방향
            g = float(h(sc[0]+0.3)-h(sc[0]-0.3))
            rep[(x, z)] = ('st', float(hi), card_of(phc[0], 1 if g >= 0 else -1))
        elif hi-lo == 0.5:
            rep[(x, z)] = ('u', float(hi if q.mean() >= lo+0.25 else lo))
        else:
            rep[(x, z)] = ('u', float(math.floor(q.mean()*2)/2))
    return rep, sd

def smooth_deck(rep, walk, maxit=200):
    """walk: 걷는 칸 집합(울타리 칸 제외). 4-이웃 반 칸 사이 높이 차 > 0.5 이면 낮은 칸을 한 단계 올린다."""
    for it in range(maxit):
        changed = 0
        H = {c: sub_heights(rep[c]) for c in walk}
        for (x, z) in walk:
            a = H[(x, z)]
            for dx, dz, ea, eb in ((1, 0, (slice(None), 1), (slice(None), 0)), (0, 1, (1, slice(None)), (0, slice(None)))):
                nb = (x+dx, z+dz)
                if nb not in walk: continue
                b = H[nb]
                ea_v = a[ea]; eb_v = b[eb]
                diff = eb_v-ea_v
                if np.abs(diff).max() <= 0.5: continue
                # 낮은 쪽
                low, high, lowc, highdir = ((x, z), nb, a, (dx, dz)) if diff.max() > 0.5 else (nb, (x, z), b, (-dx, -dz))
                r = rep[low]
                if r[0] == 'u':
                    L = r[1]
                    if L+0.5 == int(L+0.5):
                        fac = [k for k, v in CARD.items() if v == highdir][0]
                        rep[low] = ('st', L+0.5, fac)
                    else: rep[low] = ('u', L+0.5)
                else:
                    rep[low] = ('u', r[1])
                changed += 1
                H[low] = sub_heights(rep[low])
        if not changed: return it
    return -1

def top_of(rep):
    return rep[1]

def block_y(rep):
    """상판 블록 Y"""
    if rep[0] == 'st': return int(rep[1])-1
    L = rep[1]
    return int(math.floor(L)) if L != int(L) else int(L)-1

# ---------------------------------------------------------------- 검사
def jump_pairs(rep, walk):
    """4-이웃 걷는 칸 사이 반 칸 경계 높이 차 > 0.5 인 곳 수(=점프 필요)"""
    bad = []
    for (x, z) in walk:
        a = sub_heights(rep[(x, z)])
        for dx, dz in ((1, 0), (0, 1)):
            nb = (x+dx, z+dz)
            if nb not in walk: continue
            b = sub_heights(rep[nb])
            if dx: d = np.abs(b[:, 0]-a[:, 1]).max()
            else: d = np.abs(b[0, :]-a[1, :]).max()
            if d > 0.5+1e-9: bad.append(((x, z), nb, float(d)))
        # 칸 안(계단 두 단) 은 0.5
    return bad

def fence_chain(fences, fy):
    """울타리 칸들의 4-연결 덩어리 수와 이웃 높이 차 2 이상 수"""
    from collections import deque
    seen = set(); comps = 0; big = 0
    for c in fences:
        if c in seen: continue
        comps += 1; q = deque([c]); seen.add(c)
        while q:
            x, z = q.popleft()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = (x+dx, z+dz)
                if nb in fences:
                    if abs(fy[nb]-fy[(x, z)]) >= 2: big += 1
                    if nb not in seen: seen.add(nb); q.append(nb)
    return comps, big//2
