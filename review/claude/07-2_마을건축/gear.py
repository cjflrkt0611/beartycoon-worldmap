"""스팀펑크 톱니바퀴(09-1, 11/22 사용자 "스팀펑크 컨셉의 중요한 상징인 톱니바퀴 디자인이 없다").

gear_cells(r, teeth=None, spokes=None, phase=0.0) -> {(a, b): 부위}  (a, b = 바퀴 면 안 좌표, 가운데 (0, 0))
  부위: 'tooth' 톱니(테 밖 1칸 튀어나옴, 폭 2칸), 'rim' 바깥 테, 'spoke' 바퀴살, 'hub' 축통, 'axle' 가운데 축
  - 테 반지름 r(3–16), 톱니 수 = 둘레 ÷ (톱니 폭 2 + 골 1–2), 바퀴살 4–8개(크기 따라).
draw(b, center, r, plane, mats, ...) : 건물에 그린다. plane 'x'(동서로 선 면 = 남·북 벽에 붙임: 면 안 좌표 a=x, b=y),
  'z'(남북으로 선 면 = 동·서 벽: a=z, b=y), 'y'(지붕 위에 눕힘: a=x, b=z).
train(b, center, plane, sizes, mats_list, angle0) : 큰 바퀴 + 작은 바퀴 2–3개 맞물린 기어열.
  맞물림: 두 바퀴 중심 거리 = 피치 반지름(테 반지름 + 1) 합, 상대 바퀴는 반 톱니 엇갈려 톱니가 골에 들어감.
재질(한 바퀴는 한 산화 단계만): COPPER(단계), IRON. 축은 금·구리 블록, 축통 테는 짙은 흑암으로 실루엣을 또렷하게.
"""
import math

STAGES = ['', 'exposed_', 'weathered_', 'oxidized_']


def COPPER(stage=0):
    p = STAGES[stage]
    return {'tooth': f'waxed_{p}cut_copper', 'rim': f'waxed_{p}cut_copper', 'spoke': f'waxed_{p}copper_block',
            'hub': 'polished_blackstone', 'axle': 'gold_block', 'edge': 'polished_blackstone_bricks'}


IRON = {'tooth': 'iron_block', 'rim': 'iron_block', 'spoke': 'polished_deepslate', 'hub': 'polished_blackstone',
        'axle': 'waxed_copper_block', 'edge': 'polished_blackstone_bricks'}


def n_teeth(r, gap=None):
    circ = 2 * math.pi * (r + 1)
    if gap is None:
        gap = 1 if r <= 5 else 2
    return max(6, int(round(circ / (2 + gap))))


def gear_cells(r, teeth=None, spokes=None, phase=0.0):
    n = teeth or n_teeth(r)
    ns = spokes or (4 if r <= 5 else 6 if r <= 10 else 8)
    hub = 1 if r <= 5 else 2 if r <= 10 else 3
    rim_t = 1.0 if r <= 6 else 1.6
    out = {}
    R = r + 2
    for a in range(-R, R + 1):
        for b in range(-R, R + 1):
            rho = math.hypot(a, b)
            th = math.atan2(b, a)
            if rho <= 0.5:
                out[(a, b)] = 'axle'
            elif rho <= hub + 0.45:
                out[(a, b)] = 'hub'
            elif r - rim_t < rho <= r + 0.5:
                out[(a, b)] = 'rim'
            elif r + 0.5 < rho <= r + 1.5:
                k = (th - phase) / (2 * math.pi / n)
                dk = abs(k - round(k)) * (2 * math.pi / n) * (r + 1)      # 톱니 가운데에서 둘레 거리(칸)
                if dk <= 1.0:
                    out[(a, b)] = 'tooth'
            elif hub + 0.45 < rho <= r - rim_t:
                for i in range(ns):
                    sa = phase + math.pi / n + 2 * math.pi * i / ns
                    # 바퀴살 선까지 거리
                    dist = abs(-math.sin(sa) * a + math.cos(sa) * b)
                    along = math.cos(sa) * a + math.sin(sa) * b
                    if along > 0 and dist <= 0.55:
                        out[(a, b)] = 'spoke'
                        break
    # 실루엣: 테 안쪽 가장자리(바퀴살 사이 빈칸과 닿는 테 칸)를 짙은 색으로 — 크기 7↑만
    if r >= 7:
        for (a, b), part in list(out.items()):
            if part == 'rim' and math.hypot(a, b) <= r - rim_t + 1.0:
                if any((a + da, b + db) not in out for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    out[(a, b)] = 'edge'
    return out


def _P(plane, center, a, b, depth=0):
    cx, cy, cz = center
    if plane == 'x':             # 남·북 벽에 선 바퀴(면이 z 에 수직)
        return (cx + a, cy + b, cz + depth)
    if plane == 'z':             # 동·서 벽에 선 바퀴
        return (cx + depth, cy + b, cz + a)
    return (cx + a, cy + depth, cz + b)   # 'y' 눕힘


def draw(b, center, r, plane, mats=None, teeth=None, spokes=None, phase=0.0, axle_back=None, replace=False):
    """바퀴를 그린다. axle_back = 축이 벽으로 들어가는 방향 깊이 부호(+1/-1)·길이: (sign, n) → 축 블록을 벽 쪽으로 n칸.
    반환: 놓은 칸 목록."""
    mats = mats or COPPER(0)
    cells = gear_cells(r, teeth, spokes, phase)
    put = []
    for (a, c), part in cells.items():
        p = _P(plane, center, a, c)
        if not replace and p in b.b:
            continue
        b.b[p] = mats[part]
        put.append(p)
    if axle_back:                                                       # 축: 벽 속으로 박고(벽 칸을 축 블록으로) 앞에 마개 1칸
        sgn, n = axle_back
        for k in range(1, n + 1):
            b.b[_P(plane, center, 0, 0, sgn * k)] = mats['axle']
        cap = _P(plane, center, 0, 0, -sgn)
        if cap not in b.b:
            b.b[cap] = mats['axle']
    return put


def mesh_phase(r1, phase1, r2, ang):
    """바퀴1(반지름 r1, 위상 phase1) 의 ang 방향에 붙는 바퀴2 위상: 바퀴1 톱니가 바퀴2 골에 들어가게."""
    n1, n2 = n_teeth(r1), n_teeth(r2)
    k = round((ang - phase1) / (2 * math.pi / n1))
    tooth_ang = phase1 + k * 2 * math.pi / n1                         # 접점 쪽 바퀴1 톱니
    back = tooth_ang + math.pi                                        # 바퀴2 에서 본 접점
    return back + math.pi / n2                                        # 바퀴2 는 골이 접점에


def train(b, center, plane, sizes, mats_list=None, angle0=-0.6, phase0=0.0, axle_back=None, ok=None):
    """기어열: sizes[0] 큰 바퀴를 center 에, 다음 바퀴들을 이전 바퀴 둘레에 맞물려 붙인다.
    ok(a, b, r) 가 있으면 그 자리(면 안 좌표)가 벽 안쪽일 때만 놓고, 아니면 각도를 바꿔 찾고 끝내 없으면 거기서 멈춘다.
    반환: [(중심, 반지름)]"""
    mats_list = mats_list or [COPPER(0)] * len(sizes)
    out = []
    a0, b0 = 0.0, 0.0
    r_prev, ph_prev = sizes[0], phase0
    draw(b, center, sizes[0], plane, mats_list[0], phase=phase0, axle_back=axle_back)
    out.append((center, sizes[0]))
    ang = angle0
    used = [(0.0, 0.0, sizes[0])]
    for i, r in enumerate(sizes[1:], 1):
        d = (r_prev + 1) + (r + 1)
        pick = None
        for k in [0] + [s_ * t for t in range(1, 10) for s_ in (1, -1)]:
            aa = ang + 0.35 * k
            a1r, b1r = round(a0 + d * math.cos(aa)), round(b0 + d * math.sin(aa))
            if any(math.hypot(a1r - ua, b1r - ub) < (r + ur + 2) - 0.01 and (ua, ub) != (a0, b0) for ua, ub, ur in used):
                continue                                                # 다른 바퀴와 겹침
            if ok is None or ok(a1r, b1r, r):
                pick = (a1r, b1r)
                break
        if pick is None:
            break
        a1r, b1r = pick
        ang_real = math.atan2(b1r - b0, a1r - a0)
        ph = mesh_phase(r_prev, ph_prev, r, ang_real)
        c = _P(plane, center, a1r, b1r)
        draw(b, c, r, plane, mats_list[i % len(mats_list)], phase=ph, axle_back=axle_back)
        out.append((c, r))
        used.append((a1r, b1r, r))
        a0, b0, r_prev, ph_prev = a1r, b1r, r, ph
        ang = ang_real + (1.4 if i % 2 else -2.2)
    return out


def facade(b, f):
    """면 f 의 정면도 {(u, y): (깊이, 블록)} (가장 앞 블록)."""
    from entrycheck import passable
    dx, dz = FACE_D[f]
    F = {}
    for (x, y, z), st in b.b.items():
        if y < 0 or st is None or passable(st):
            continue
        u = x if dz else z
        d = x * dx + z * dz
        if (u, y) not in F or d > F[(u, y)][0]:
            F[(u, y)] = (d, st)
    return F


def backed(F, D, u, y, R, rough=1):
    """중심 (u, y), 반지름 R(톱니 끝 R+1)의 바퀴가 깊이 D 평면에서 모두 벽(바로 뒤 1–2칸)에 기대는지."""
    RR = R + 1
    for a in range(-RR, RR + 1):
        for c in range(-RR, RR + 1):
            if a * a + c * c > (RR + 0.5) ** 2:
                continue
            v = F.get((u + a, y + c))
            if v is None or not (D - 1 - rough <= v[0] <= D - 1) or 'glass' in v[1] or '_door' in v[1] or 'leaves' in v[1]:
                return False
    return True


def toothed_ring(b, center, r, plane, mat, teeth=None, phase=0.0):
    """시계판 테 등 둘레만 톱니(테 + 톱니, 속은 그대로)."""
    cells = gear_cells(r, teeth, 4, phase)
    put = []
    for (a, c), part in cells.items():
        if part in ('rim', 'tooth', 'edge'):
            p = _P(plane, center, a, c)
            b.b[p] = mat
            put.append(p)
    return put


# ------------------------------------------------------------------ 벽 찾기·자동 배치
FACE_D = {'south': (0, 1), 'north': (0, -1), 'east': (1, 0), 'west': (-1, 0)}


def wall_spots(b, R, avoid=None, min_y=1, step=1, rough=1):
    """반지름 R(톱니 포함 R+1) 바퀴를 붙일 바깥벽 자리. 면마다 정면도(가장 앞 블록 깊이)를 만들고, 바퀴 원 안이
    모두 벽(유리·문 아님)이며 앞뒤 깊이 차 1칸 이하인 곳. 바퀴는 가장 앞 블록 바로 앞 평면에 붙는다.
    반환 [(높이, 면, 바퀴 중심, 평면, 면 가운데에서 거리)]."""
    from entrycheck import passable
    B = b.b
    res = []
    RR = R + 1
    disk = [(a, c) for a in range(-RR, RR + 1) for c in range(-RR, RR + 1) if a * a + c * c <= (RR + 0.5) ** 2]
    for f, (dx, dz) in FACE_D.items():
        F = {}
        for (x, y, z), st in B.items():
            if y < 0 or st is None or passable(st):
                continue
            u = x if dz else z
            d = x * dx + z * dz
            if (u, y) not in F or d > F[(u, y)][0]:
                F[(u, y)] = (d, st)
        if not F:
            continue
        us = [k[0] for k in F]
        umid = (min(us) + max(us)) / 2
        plane = 'x' if dz else 'z'
        for (u, y) in F:
            if y < min_y + RR or (u + y) % step:
                continue
            ds = []
            ok = True
            for (a, c) in disk:
                v = F.get((u + a, y + c))
                if v is None or 'glass' in v[1] or '_door' in v[1] or 'leaves' in v[1]:
                    ok = False
                    break
                ds.append(v[0])
            if not ok or max(ds) - min(ds) > rough:
                continue
            D = max(ds) + 1
            if dz:
                cen = (u, y, D * dz)
            else:
                cen = (D * dx, y, u)
            if avoid and any(abs(cen[0] - p[0]) + abs(cen[1] - p[1]) + abs(cen[2] - p[2]) < 2 * RR + 2 for p in avoid):
                continue
            res.append((y, f, cen, plane, abs(u - umid)))
    return res
