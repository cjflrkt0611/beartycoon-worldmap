"""유적 2차(11/19 피드백): 툰드라 성 = 로데일식 다단 성벽 도시 + 조각식 얼어붙은 용, 평야 성터 = 성채 60% 유지·불규칙한 해자·복잡한 안쪽,
몬스터 야영지 = 2배 크기·디테일.

조사(웹): 마인크래프트 로데일 재현(manofdutch1, Lerfing의 틈새의 땅 지도)과 로데일 모형들의 공통점
 - 언덕 위에 성벽 단이 여러 겹(위로 갈수록 좁아짐), 단마다 높은 옹벽·아치 회랑·버팀벽
 - 남쪽 거대한 정문(아주 높은 아치 + 양옆 큰 탑), 정문에서 꼭대기까지 곧게 오르는 큰 계단
 - 단 위에 빽빽한 높은 고딕 건물(아치 창·돌림띠), 금빛 둥근 지붕과 뾰족탑이 섞인 지붕선
 - 꼭대기 대성당(큰 돔 + 둘레 탑) → 도시 실루엣의 중심
드래곤(조각식 생물 건축 원칙): 뼈대(곡선 척추) → 살(곡선을 따라 굵기가 변하는 몸) → 겉(등·옆·배 재질을 나누고 여러 블록을 섞어 비늘 느낌),
 등·머리 가시, 벌린 턱·이빨·뿔, 다리·발톱, 뼈 손가락 사이에 처진 날개막(군데군데 찢김).
"""
import math
from kit2 import Build, st, stairs, slab, log, lantern, name_of, FULL, fill, column, disk, ring, M
import schemlib as _sl
from ruins3 import (done, nz, sq_r, ruined_wall, tower, tree, overgrow, LEAF, RUIN, TRIM, RUBBLE, SKULL, spikes)

_sl.COL.update({'deepslate_tiles': (58, 58, 62), 'cobbled_deepslate': (78, 78, 82), 'polished_deepslate': (72, 72, 76),
                'deepslate_bricks': (70, 70, 74), 'packed_ice': (140, 170, 230), 'blue_ice': (110, 150, 230), 'ice': (160, 190, 240),
                'bone_block': (220, 214, 190), 'calcite': (222, 222, 214), 'waxed_cut_copper': (200, 110, 70),
                'smooth_stone': (160, 160, 160), 'chiseled_stone_bricks': (120, 120, 118), 'polished_andesite': (132, 134, 133),
                'sugar_cane': (140, 190, 90), 'lily_pad': (40, 120, 40), 'grass_block': (100, 140, 60), 'dirt': (120, 86, 58),
                'mud': (60, 56, 60), 'pointed_dripstone': (130, 100, 80), 'iron_bars': (120, 120, 120)})

CAP = {'stone_bricks': 5, 'cracked_stone_bricks': 2, 'polished_andesite': 2, 'andesite': 1, 'stone': 1}   # 로데일 석재
TRIMC = {'polished_andesite': 2, 'smooth_stone': 2, 'chiseled_stone_bricks': 1}
DOME = {'waxed_cut_copper': 5, 'gold_block': 1}


# ---------------------------------------------------------------- 곡선 도구
def spline(pts, n_per=8):
    """Catmull-Rom 곡선 표본점 목록."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        seg = max(2, int(n_per * math.dist(p1, p2) / 4))
        for k in range(seg):
            t = k / seg; t2 = t * t; t3 = t2 * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 +
                                   (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(3)))
    out.append(tuple(pts[-1]))
    return out


def tube(b, pts, r0, r1, mats, flat=1.0, n_per=8, skip=None):
    """곡선을 따라 굵기 r0→r1 로 변하는 몸통(구를 이어 붙임). mats = (등, 옆, 배) 재질 묶음. flat<1 이면 위아래로 납작."""
    S = spline(pts, n_per)
    n = len(S)
    cells = {}
    for i, (x, y, z) in enumerate(S):
        t = i / max(1, n - 1)
        r = r0 + (r1 - r0) * t
        R = int(math.ceil(r)) + 1
        for dx in range(-R, R + 1):
            for dy in range(-R, R + 1):
                for dz in range(-R, R + 1):
                    if dx * dx + (dy / flat) ** 2 + dz * dz <= r * r + 0.3:
                        p = (int(round(x + dx)), int(round(y + dy)), int(round(z + dz)))
                        rel = dy / max(r * flat, 0.5)
                        cells[p] = max(cells.get(p, -9), rel)
    dorsal, side, ventral = (M(b, m) for m in mats)
    for p, rel in cells.items():
        if skip and skip(p):
            continue
        b.set(*p, dorsal() if rel > 0.35 else ventral() if rel < -0.45 else side())
    return S


def spike_row(b, S, every, h0, h1, start=0.0, end=1.0, up=(0, 1, 0), r_of=None):
    """등줄기 가시: 곡선 위쪽에 every 표본마다, 높이 h0→h1."""
    n = len(S)
    for i in range(int(start * n), int(end * n), every):
        x, y, z = S[i]
        t = i / max(1, n - 1)
        h = int(round(h0 + (h1 - h0) * t))
        base = (r_of(t) if r_of else 0)
        for k in range(h):
            yy = int(round(y + base + k))
            b.set(int(round(x)), yy, int(round(z)), 'bone_block[axis=y]' if k < h - 1 else 'pointed_dripstone[thickness=tip,vertical_direction=up,waterlogged=false]')


SCALE_D = {'deepslate_tiles': 4, 'cobbled_deepslate': 2, 'polished_deepslate': 2, 'deepslate_bricks': 1, 'blue_ice': 1}
SCALE_S = {'deepslate_bricks': 3, 'polished_deepslate': 2, 'packed_ice': 2, 'tuff': 1}
SCALE_V = {'packed_ice': 3, 'calcite': 2, 'polished_diorite': 1, 'blue_ice': 1}


def dragon(b, ox, oy, oz, face=1):
    """조각식 얼어붙은 용. (ox,oy,oz) = 가슴 위치. 몸은 남(+z, face=1)을 향해 머리를 숙이고 포효."""
    R = lambda p: (ox + p[0], oy + p[1], oz + face * p[2])
    # 척추 곡선: 꼬리 끝(북) → 엉덩이 → 가슴 → 목 → 머리
    tail = [(-22, -14, -70), (-12, -6, -58), (6, -2, -48), (10, 2, -34), (4, 5, -20)]
    body = [(4, 5, -20), (2, 7, -8), (0, 6, 4)]
    neck = [(0, 6, 4), (0, 11, 14), (2, 13, 24), (4, 8, 33), (5, 0, 40), (5, -6, 46)]
    tube(b, [R(p) for p in tail], 2.2, 7.5, (SCALE_D, SCALE_S, SCALE_V))       # 꼬리(가늘다 → 굵다)
    Sb = tube(b, [R(p) for p in body], 8.5, 9.5, (SCALE_D, SCALE_S, SCALE_V), flat=0.85)
    Sn = tube(b, [R(p) for p in neck], 5.5, 3.5, (SCALE_D, SCALE_S, SCALE_V))
    St = spline([R(p) for p in tail])
    spike_row(b, St[::-1], 3, 1, 4, 0.0, 1.0, r_of=lambda t: 2 + 5 * t)
    spike_row(b, Sb, 2, 5, 6, 0, 1, r_of=lambda t: 8)
    spike_row(b, Sn, 3, 4, 2, 0, 0.9, r_of=lambda t: 5 - 2 * t)
    # 머리: 두개골(뒤 굵고 앞 가늘게) + 벌린 아래턱 + 이빨 + 뿔 + 눈
    hx, hy, hz = R((5, -6, 46))
    skull = [(hx, hy, hz), (hx, hy - 1, hz + face * 6), (hx, hy - 3, hz + face * 12)]
    Sk = tube(b, skull, 4.2, 2.0, (SCALE_D, SCALE_S, SCALE_D), flat=0.8)
    jaw = [(hx, hy - 4, hz + face * 1), (hx, hy - 8, hz + face * 6), (hx, hy - 11, hz + face * 11)]
    tube(b, jaw, 2.6, 1.4, (SCALE_S, SCALE_V, SCALE_V), flat=0.7)
    for k in range(2, 12, 2):                 # 위·아래 이빨
        t = k / 12
        ux, uy, uz = hx, hy - 1 - 2.2 * t - 2, hz + face * 12 * t
        for sx in (-2, 2):
            b.set(int(round(ux + sx * (1 - t))), int(round(uy)), int(round(uz)), 'pointed_dripstone[thickness=tip,vertical_direction=down,waterlogged=false]')
            b.set(int(round(ux + sx * (1 - t))), int(round(hy - 5 - 6 * t)), int(round(hz + face * 10 * t)), 'pointed_dripstone[thickness=tip,vertical_direction=up,waterlogged=false]')
    for sx in (-1, 1):
        b.set(hx + sx * 3, hy + 1, hz + face * 4, 'blue_ice'); b.set(hx + sx * 3, hy + 1, hz + face * 5, 'sea_lantern')   # 눈(푸른 빛)
        for (a, c, rr) in (((sx * 3, 3, -1), (sx * 7, 8, -9), 1.6), ((sx * 4, 1, 0), (sx * 10, 2, -8), 1.2)):   # 뿔 둘씩
            p0 = (hx + a[0], hy + a[1], hz + face * a[2]); p1 = (hx + c[0], hy + c[1], hz + face * c[2])
            mid = ((p0[0] + p1[0]) / 2 + sx * 1, (p0[1] + p1[1]) / 2 + 3, (p0[2] + p1[2]) / 2)
            tube(b, [p0, mid, p1], rr, 0.5, ({'bone_block[axis=y]': 3, 'calcite': 1},) * 3)
        tube(b, [(hx + sx * 2, hy + 2, hz + face * 2), (hx + sx * 3, hy + 2, hz + face * 7)], 1.0, 0.6, (SCALE_D,) * 3)   # 눈썹뼈
    # 다리 넷(앞다리는 앞쪽 구조물을 움켜쥠)
    for (sx, zf, front) in ((-1, 0, True), (1, 0, True), (-1, -20, False), (1, -20, False)):
        sh = R((sx * 8, 2, zf))
        kn = R((sx * 13, -7, zf + (8 if front else -4)))
        ft = R((sx * 12, -16, zf + (14 if front else 2)))
        tube(b, [sh, kn], 4.0 if not front else 3.4, 2.6, (SCALE_D, SCALE_S, SCALE_V))
        tube(b, [kn, ft], 2.6, 2.0, (SCALE_S, SCALE_S, SCALE_V))
        for cl in (-2, 0, 2):                  # 발톱
            p = ft; q = (ft[0] + cl, ft[1] - 3, ft[2] + face * 5)
            tube(b, [p, q], 1.2, 0.5, ({'bone_block[axis=y]': 2, 'calcite': 1},) * 3)
    # 날개 둘: 위팔 → 아래팔(굵은 뼈) → 손가락 넷, 손가락 사이 처진 막(얼음, 찢김)
    for sx in (-1, 1):
        sh = R((sx * 7, 10, -4))
        el = R((sx * 26, 30, -10))
        wr = R((sx * 44, 38, -2))
        tube(b, [sh, el], 2.8, 2.0, (SCALE_D, SCALE_S, SCALE_S))
        tube(b, [el, wr], 2.0, 1.6, (SCALE_D, SCALE_S, SCALE_S))
        tips = [R((sx * 78, 30, 2)), R((sx * 80, 10, -14)), R((sx * 68, -4, -28)), R((sx * 46, -6, -34))]
        fing = []
        for tp in tips:
            mid = ((wr[0] + tp[0]) / 2, (wr[1] + tp[1]) / 2 + 4, (wr[2] + tp[2]) / 2)
            fing.append(tube(b, [wr, mid, tp], 1.4, 0.5, ({'bone_block[axis=x]': 3, 'deepslate_tiles': 1},) * 3, n_per=6))
        edges = [spline([sh, el, wr])] + fing + [spline([wr, R((sx * 20, -2, -30)), R((sx * 8, 4, -26))])]
        for a, c in zip(edges, edges[1:]):
            na, nc = len(a), len(c)
            for i in range(0, 40):
                u = i / 39
                pa = a[min(na - 1, int(u * (na - 1)))]; pc = c[min(nc - 1, int(u * (nc - 1)))]
                L = int(math.dist(pa, pc)) + 1
                for j in range(L + 1):
                    v = j / L
                    sag = -4.0 * v * (1 - v) * (0.3 + u)          # 막이 아래로 처짐
                    x = pa[0] + (pc[0] - pa[0]) * v; y = pa[1] + (pc[1] - pa[1]) * v + sag; z = pa[2] + (pc[2] - pa[2]) * v
                    p = (int(round(x)), int(round(y)), int(round(z)))
                    if p in b.b:
                        continue
                    hole = nz(b, p[0], p[2] + p[1], 6, 11) > 0.62 and u > 0.35
                    if not hole:
                        b.set(*p, 'ice' if (p[0] + p[1] + p[2]) % 5 else 'packed_ice')
    # 얼음 결정 덩어리(발치·날개 밑)
    for _ in range(26):
        x, y, z = R((b.rng.randint(-20, 20), -16, b.rng.randint(-30, 20)))
        h = b.rng.randint(3, 9)
        for k in range(h):
            for (dx, dz) in ((0, 0), (1, 0), (0, 1)) if k < h - 2 else ((0, 0),):
                b.set(x + dx, y + k, z + dz, 'blue_ice' if k % 3 == 0 else 'packed_ice')


# ---------------------------------------------------------------- 로데일식 건물
def arch_windows(b, x0, z0, x1, z1, y0, h, step=4):
    for y in range(y0 + 3, y0 + h - 3, 7):
        for x in range(x0 + 2, x1 - 1, step):
            for z in (z0, z1):
                for dy in range(3):
                    b.set(x, y + dy, z, None)
                b.set(x, y + 3, z, 'chiseled_stone_bricks')
        for z in range(z0 + 2, z1 - 1, step):
            for x in (x0, x1):
                for dy in range(3):
                    b.set(x, y + dy, z, None)
                b.set(x, y + 3, z, 'chiseled_stone_bricks')


def gothic_house(b, x0, z0, w, l, y0, h, roof, ruin=0.0):
    x1, z1 = x0 + w - 1, z0 + l - 1
    m = M(b, CAP)
    for y in range(y0, y0 + h):
        for x in range(x0, x1 + 1):
            for z in (z0, z1):
                b.set(x, y, z, m() if (y - y0) % 8 else M(b, TRIMC)())
        for z in range(z0, z1 + 1):
            for x in (x0, x1):
                b.set(x, y, z, m() if (y - y0) % 8 else M(b, TRIMC)())
    for (x, z) in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):      # 모서리 버팀 기둥
        for y in range(y0, y0 + h + 2):
            b.set(x, y, z, 'polished_andesite')
    arch_windows(b, x0, z0, x1, z1, y0, h)
    yt = y0 + h
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    if roof == 'dome':
        r = min(w, l) / 2 - 0.5
        for (x, z) in disk(cx, cz, r):
            b.set(int(x), yt, int(z), 'smooth_stone')
        for dy in range(int(r) + 1):
            rr = math.sqrt(max(0, (r + 0.3) ** 2 - dy * dy)); inr = math.sqrt(max(0, (r - 1.2) ** 2 - dy * dy))
            for (x, z) in disk(cx, cz, rr):
                if math.hypot(x - cx, z - cz) >= inr - 0.5:
                    b.set(int(x), yt + 1 + dy, int(z), M(b, DOME)())
        b.set(int(cx), yt + int(r) + 2, int(cz), 'gold_block'); b.set(int(cx), yt + int(r) + 3, int(cz), 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    elif roof == 'spire':
        hw = min(w, l) // 2
        for k in range(hw + 1):
            for x in range(x0 + k, x1 - k + 1):
                for z in range(z0 + k, z1 - k + 1):
                    if x in (x0 + k, x1 - k) or z in (z0 + k, z1 - k):
                        b.set(x, yt + 2 * k, z, 'deepslate_tiles'); b.set(x, yt + 2 * k + 1, z, 'deepslate_tiles')
        b.set(int(cx), yt + 2 * hw + 2, int(cz), 'gold_block')
    else:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    b.set(x, yt, z, 'stone_brick_wall' if (x + z) % 2 else 'polished_andesite')
    if ruin > 0:     # 위가 들쭉날쭉 무너짐
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                cut = yt + 12 - int((ruin * 1.6) * (0.7 + nz(b, x * 2, z * 2, 5, 3)) * (h + 12))
                for y in range(max(y0 + 3, cut), yt + 30):
                    b.b.pop((x, y, z), None)


def terrace(b, R, y0, y1, p=3.0, k=0, gaps=()):
    """둥근 네모 단: 옹벽(아치 벽감·버팀벽·성가퀴) + 윗면 2겹(속은 비움). gaps: 옹벽을 비울 (x 범위, z 부호) — 큰 계단 자리."""
    for x in range(-R - 2, R + 3):
        for z in range(-R - 2, R + 3):
            d = sq_r(x, z, R, p) * R
            if d > R:
                continue
            if any(g(x, z) for g in gaps):
                continue
            edge = d > R - 2
            if edge:
                for y in range(y0, y1 + 1):
                    niche = (y - y0) % 10 in (3, 4, 5, 6) and ((x * 7 + z * 13) % 9 in (0, 1)) and y1 - y > 3
                    b.set(x, y, z, None if niche else M(b, CAP)())
                if (x + z) % 2 == 0:
                    b.set(x, y1 + 1, z, M(b, CAP)())
            else:
                b.set(x, y1, z, M(b, {'stone_bricks': 3, 'polished_andesite': 1, 'smooth_stone': 1})())
                b.set(x, y1 - 1, z, 'stone')
    # 옹벽 버팀벽(바깥으로 계단형)
    for i in range(int(R * 0.9)):
        a = i * 2 * math.pi / int(R * 0.9)
        c, s_ = math.cos(a), math.sin(a)
        t = (abs(c) ** p + abs(s_) ** p) ** (-1 / p)
        x, z = c * t * (R + 1), s_ * t * (R + 1)
        if any(g(int(x), int(z)) for g in gaps):
            continue
        for kk in range(4):
            for y in range(y0, y1 - kk * 3):
                b.set(int(round(x + c * kk)), y, int(round(z + s_ * kk)), M(b, CAP)())


def ring_city(b, Rin, Rout, y0, n, seed_k, rng, axis_gap=14):
    """단 위(반지름 Rin–Rout 띠)에 빽빽한 고딕 건물. 남북 큰 계단 축은 비움."""
    placed = []
    for _ in range(n * 6):
        if len(placed) >= n:
            break
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(Rin + 4, Rout - 10)
        c, s_ = math.cos(a), math.sin(a)
        t = (abs(c) ** 3 + abs(s_) ** 3) ** (-1 / 3)
        x, z = int(c * t * rr), int(s_ * t * rr)
        w, l = rng.randint(9, 17), rng.randint(9, 17)
        if abs(x + w / 2) < axis_gap and abs(z) > Rin - 4:
            continue
        box = (x - 2, z - 2, x + w + 2, z + l + 2)
        if any(not (box[2] < p[0] or p[2] < box[0] or box[3] < p[1] or p[3] < box[1]) for p in placed):
            continue
        if sq_r(x + w, z + l, Rout, 3.0) > 0.97 or sq_r(x, z, Rout, 3.0) > 0.97 or sq_r(x + w / 2, z + l / 2, Rin, 3.0) < 1.08:
            continue
        placed.append(box)
        h = rng.choice([14, 18, 22, 26, 30, 34])
        roof = rng.choice(['dome', 'spire', 'flat', 'dome', 'spire'])
        gothic_house(b, x, z, w, l, y0, h, roof, ruin=rng.choice([0, 0, 0.25, 0.45]))
    return placed


def frozen_capital(seed=922):
    """툰드라 버려진 성(로데일식 다단 성벽 도시) 약 330×330, 꼭대기 대성당 큰 돔 위에 얼어붙은 용."""
    b = Build('툰드라 버려진 성(로데일식)', seed)
    rng = b.rng
    RO = 162
    stairgap = lambda w: (lambda x, z: abs(x) <= w and z > 0)
    # 바깥 성벽(높이 30, 두께 6, 성가퀴, 탑 14) — 70% 남음
    cells = [(x, z) for x in range(-RO, RO + 1) for z in range(-RO, RO + 1) if RO - 6 <= sq_r(x, z, RO, 3.0) * RO <= RO and not (abs(x) <= 9 and z > 0)]
    ruined_wall(b, cells, 30, mat=CAP, k=1, low=-0.3)
    for i in range(14):
        a = i * 2 * math.pi / 14 + 0.2
        c, s_ = math.cos(a), math.sin(a)
        t = (abs(c) ** 3 + abs(s_) ** 3) ** (-1 / 3)
        tx, tz = int(c * t * (RO - 3)), int(s_ * t * (RO - 3))
        if abs(tx) < 30 and tz > 0:
            continue
        tp = tower(b, tx, tz, 8, 48, broken=rng.uniform(0.0, 0.4), mat=CAP)
        if tp > 40:
            for dy in range(9):
                rr = math.sqrt(max(0, 81.4 - dy * dy))
                for (x, z) in ring(tx, tz, int(rr)):
                    b.set(x, tp + dy, z, M(b, DOME)())
    # 남쪽 큰 정문: 탑 둘(20×20, 높이 70, 돔) + 높은 아치(폭 18, 높이 36)
    for sx in (-20, 20):
        x0, z0 = sx - 10, RO - 14
        gothic_house(b, x0, z0, 21, 21, 0, 62, 'dome' if sx < 0 else 'spire', ruin=0.0 if sx < 0 else 0.15)
    for x in range(-10, 11):
        for z in range(RO - 12, RO + 2):
            for y in range(36, 48):
                b.set(x, y, z, M(b, CAP)() if y > 37 or abs(x) > 7 else 'chiseled_stone_bricks')
        b.set(x, 47, RO + 2, 'gold_block' if x % 3 == 0 else 'polished_andesite')
    for x in range(-9, 10):                          # 내린 쇠창살 문(반쯤)
        for y in range(20, 36):
            b.set(x, y, RO - 6, 'iron_bars')
    # 단 셋 + 꼭대기
    terrace(b, 112, 0, 18, gaps=(stairgap(13),))
    terrace(b, 74, 19, 36, gaps=(stairgap(11),))
    terrace(b, 42, 37, 54, gaps=(stairgap(9),))
    # 큰 계단(남 → 꼭대기, 폭 22 → 18)
    for (zs, ze, ya, yb, hw) in ((112 + 18, 112 - 2, 0, 18, 12), (74 + 18, 74 - 2, 19, 36, 10), (42 + 18, 42 - 2, 37, 54, 8)):
        for z in range(ze, zs + 1):
            y = ya + int((zs - z) * (yb - ya) / (zs - ze))
            for x in range(-hw - 1, hw + 2):
                b.set(x, y, z, stairs('stone_brick', 'north') if abs(x) <= hw else M(b, CAP)())
                if abs(x) == hw + 1:
                    b.set(x, y + 1, z, 'stone_brick_wall')
                for yy in range(max(ya - 1, 0), y):
                    if abs(x) == hw + 1 or yy >= y - 2:
                        b.set(x, yy, z, 'stone')
            if (z - ze) % 9 == 0:                       # 계단 옆 석상 받침 기둥
                for sx in (-hw - 2, hw + 2):
                    for yy in range(y, y + 7):
                        b.set(sx, yy, z, 'polished_andesite' if yy < y + 6 else 'chiseled_stone_bricks')
    # 도시(단마다 빽빽한 고딕 건물)
    ring_city(b, 112, RO - 8, 0, 70, 1, rng)
    ring_city(b, 74, 110, 19, 46, 2, rng)
    ring_city(b, 42, 72, 37, 24, 3, rng)
    # 꼭대기 대성당: 십자형 몸 + 큰 돔(반지름 22, 드럼 위) + 네 모서리 탑
    Y = 55
    for (x0, z0, w, l) in ((-12, -38, 25, 76), (-36, -12, 73, 25)):
        gothic_house(b, x0, z0, w, l, Y, 30, 'flat')
    for (tx, tz) in ((-26, -26), (26, -26), (-26, 26), (26, 26)):
        gothic_house(b, tx - 5, tz - 5, 11, 11, Y, 52, 'spire')
    cx, cz, Rd = 0, 0, 22
    for y in range(Y + 30, Y + 44):                     # 드럼(아치 창)
        for (x, z) in ring(cx, cz, Rd):
            hole = (y - Y - 30) in range(4, 10) and (int(math.degrees(math.atan2(z - cz, x - cx))) % 20) < 6
            b.set(x, y, z, None if hole else ('gold_block' if y == Y + 43 else M(b, CAP)()))
    for (x, z) in disk(cx, cz, Rd - 1):
        b.set(x, Y + 30, z, 'smooth_stone')
    for dy in range(Rd + 1):
        rr = math.sqrt(max(0, (Rd + 0.4) ** 2 - dy * dy)); inr = math.sqrt(max(0, (Rd - 1.4) ** 2 - dy * dy))
        for (x, z) in disk(cx, cz, rr):
            dd = math.hypot(x - cx, z - cz)
            if dd >= inr - 0.5:
                rib = int(math.degrees(math.atan2(z - cz, x - cx)) + 360) % 30 < 3
                broken = nz(b, x * 2, z * 2 + dy, 7, 5) > 0.5 and (x - cx) > 2     # 동쪽이 깨짐(용이 내려앉은 자리)
                if not broken:
                    b.set(x, Y + 44 + dy, z, 'gold_block' if rib else M(b, DOME)())
    # 떨어진 돌덩이·무너진 잔해
    for _ in range(400):
        a = rng.uniform(0, 6.28); d = rng.uniform(30, RO - 10)
        x, z = int(math.cos(a) * d), int(math.sin(a) * d)
        for y in range(0, 60):
            if (x, y, z) not in b.b:
                if y > 0 and (x, y - 1, z) in b.b and name_of(b.b[(x, y - 1, z)]) in FULL:
                    b.set(x, y, z, rng.choice(RUBBLE))
                break
    # 얼어붙은 용: 큰 돔 위에 앉아(가슴 = 돔 남동 위), 목이 큰 계단 쪽(남)으로 내려와 포효, 꼬리는 북쪽 탑을 감음
    dragon(b, 10, Y + 66, 2, face=1)
    return done(b)


# ---------------------------------------------------------------- 평야 성터 2차
def hyrule_ruin(seed=931):
    """평야 성터 2차: 성채 약 60% 유지(성벽 대부분 제 높이·성가퀴·통로, 무너진 틈은 군데군데), 불규칙한 해자(폭·선이 굽음, 갈대·수련·돌무더기),
    안쪽 복잡하게(안쪽 성벽 안 다시 본성 담·문, 성 아랫마을 골목 격자 + 2층 집 껍데기, 안뜰 큰 건물 25, 본성 홀 위층 회랑·계단)."""
    b = Build('평야 성터 2차', seed)
    rng = b.rng
    RO, RI = 196, 108
    # 바깥 성벽(높이 26, 대부분 남음) + 성벽 위 통로
    outer = [(x, z) for x in range(-RO - 1, RO + 2) for z in range(-RO - 1, RO + 2) if RO - 6 <= sq_r(x, z, RO) * RO <= RO]
    outer = [(x, z) for (x, z) in outer if not (abs(x) <= 7 and z > 0)]
    ruined_wall(b, outer, 26, k=0, low=-0.3)
    for i in range(16):
        a = i * math.pi / 8 + 0.13
        c, s_ = math.cos(a), math.sin(a)
        t = (abs(c) ** 4 + abs(s_) ** 4) ** -0.25
        tower(b, int(c * t * (RO - 3)), int(s_ * t * (RO - 3)), 8, 46, broken=rng.uniform(0.0, 0.5), roof='blue')
    for sx in (-15, 15):
        tower(b, sx, RO - 2, 9, 54, broken=0.05 if sx < 0 else 0.35, roof='blue')
    for x in range(-8, 9):
        for z in range(RO - 6, RO + 1):
            for y in range(16, 24):
                b.set(x, y, z, M(b, RUIN)())
            for y in range(0, 16):
                if abs(x) >= 7:
                    b.set(x, y, z, M(b, RUIN)())
    # 불규칙한 해자: 가운데선이 굽고(±7) 폭이 바뀜(7–15), 둑은 흙·풀·진흙, 갈대(사탕수수)·수련·돌무더기
    water = set()
    for x in range(-RO + 4, RO - 3):
        for z in range(-RO + 4, RO - 3):
            d = sq_r(x, z, RO) * RO
            mid = RO - 18 + 6 * nz(b, x, z, 40, 2) + 2 * nz(b, x, z, 11, 8)
            half = 5.5 + 3.5 * (nz(b, x, z, 30, 4) + 0.6)
            if abs(d - mid) <= half and not (abs(x) <= 4 and z > 0):
                depth = 1 + int(2.5 * (1 - abs(d - mid) / half))
                for y in range(-depth, 0):
                    b.set(x, y, z, st('water', level=0))
                b.set(x, -depth - 1, z, rng.choice(['mud', 'mud', 'gravel', 'clay']))
                water.add((x, z))
    for (x, z) in list(water):
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, z + dz)
            if q in water or (q[0], -1, q[1]) in b.b:
                continue
            b.set(q[0], -1, q[1], rng.choice(['grass_block[snowy=false]', 'grass_block[snowy=false]', 'dirt', 'mud']))
            b.set(q[0], -2, q[1], 'dirt')
            r = rng.random()
            if r < 0.22 and name_of(b.b[(q[0], -1, q[1])]) in ('grass_block', 'dirt'):
                for y in range(0, rng.randint(1, 3)):
                    b.set(q[0], y, q[1], 'sugar_cane[age=0]')
            elif r < 0.27:
                b.set(q[0], 0, q[1], rng.choice(RUBBLE))
    for (x, z) in water:
        if rng.random() < 0.03 and (x, 0, z) not in b.b:
            b.set(x, 0, z, 'lily_pad')
    for z in range(RO - 34, RO - 4):               # 남쪽 돌다리(가운데 한쪽 무너짐)
        for x in range(-4, 5):
            if not (abs(z - (RO - 18)) <= 1 and x < 0):
                b.set(x, 0, z, 'stone_bricks')
                for y in range(-3, 0):
                    b.set(x, y, z, 'stone_bricks')
                if abs(x) == 4 and z % 2 == 0:
                    b.set(x, 1, z, 'stone_brick_wall')
    # 성 아랫마을: 골목 격자(12칸) + 2층 집 껍데기, 큰길 열주
    for gx in range(-RO + 40, RO - 40, 13):
        for gz in range(-RO + 40, RO - 40, 13):
            d = sq_r(gx, gz, RO) * RO
            if not (RI + 14 < d < RO - 36) or min(abs(gx), abs(gz)) < 10 or rng.random() < 0.18:
                continue
            w, l = rng.randint(8, 11), rng.randint(8, 11)
            hmax = rng.choice([6, 9, 12, 12, 14])
            cells = [(x, z) for x in range(gx, gx + w) for z in range(gz, gz + l) if x in (gx, gx + w - 1) or z in (gz, gz + l - 1)]
            cells = [(x, z) for (x, z) in cells if not (z == gz + l - 1 and x == gx + w // 2)]
            ruined_wall(b, cells, hmax, k=rng.randint(0, 11), low=-0.1, cren=False)
            if hmax >= 9:
                for x in range(gx + 1, gx + w - 1):
                    for z in range(gz + 1, gz + l - 1):
                        if rng.random() < 0.6:
                            b.set(x, 5, z, 'spruce_planks' if rng.random() < 0.3 else 'stone_bricks')
            if rng.random() < 0.25:
                tree(b, gx + w // 2, gz + l // 2, kind=rng.choice(['oak', 'birch']))
    for ax in range(4):
        for t in range(RI + 8, RO - 30):
            for w in range(-5, 6):
                x, z = [(w, t), (w, -t), (t, w), (-t, w)][ax]
                if (x, 0, z) not in b.b:
                    b.set(x, -1, z, rng.choice(['stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'andesite']))
            if t % 10 == 0:
                for side in (-7, 7):
                    x, z = [(side, t), (side, -t), (t, side), (-t, side)][ax]
                    for y in range(0, 14):
                        b.set(x, y, z, M(b, TRIM)() if y not in (0, 13) else 'chiseled_stone_bricks')
                for w in range(-7, 8):
                    x2, z2 = [(w, t), (w, -t), (t, w), (-t, w)][ax]
                    if rng.random() < 0.8:
                        b.set(x2, 14 + (1 if abs(w) < 4 else 0), z2, M(b, RUIN)())
    # 안쪽 성벽(높이 34) + 탑 10
    inner = [(x, z) for x in range(-RI - 1, RI + 2) for z in range(-RI - 1, RI + 2) if RI - 6 <= sq_r(x, z, RI) * RI <= RI]
    inner = [(x, z) for (x, z) in inner if not (abs(x) <= 6 and z > 0)]
    ruined_wall(b, inner, 34, k=3, low=-0.35)
    for i in range(10):
        a = i * math.pi / 5 + math.pi / 10
        c, s_ = math.cos(a), math.sin(a)
        t = (abs(c) ** 4 + abs(s_) ** 4) ** -0.25
        tower(b, int(c * t * (RI - 3)), int(s_ * t * (RI - 3)), 9, 58, broken=rng.uniform(0.0, 0.45), roof='blue')
    # 안뜰 큰 건물 25(지붕 일부 남음)
    hx0, hx1, hz0, hz1 = -34, 34, -8, 42
    used = [(hx0 - 14, -60, hx1 + 14, hz1 + 14)]
    for _ in range(25):
        for _try in range(40):
            w, l = rng.randint(14, 24), rng.randint(12, 20)
            cx, cz = rng.randint(-RI + 12, RI - 12 - w), rng.randint(-RI + 12, RI - 12 - l)
            box = (cx - 3, cz - 3, cx + w + 3, cz + l + 3)
            if sq_r(cx, cz, RI) > 0.9 or sq_r(cx + w, cz + l, RI) > 0.9:
                continue
            if all(box[2] < u[0] or u[2] < box[0] or box[3] < u[1] or u[3] < box[1] for u in used) and abs(cx + w / 2) > 8:
                used.append(box)
                break
        else:
            continue
        hh = rng.choice([12, 16, 20, 22])
        cells = [(x, z) for x in range(cx, cx + w) for z in range(cz, cz + l) if x in (cx, cx + w - 1) or z in (cz, cz + l - 1)]
        cells = [(x, z) for (x, z) in cells if not (z == cz + l - 1 and abs(x - (cx + w // 2)) <= 1)]
        ruined_wall(b, cells, hh, k=rng.randint(0, 11), low=-0.2, cren=False)
        for x in range(cx + 1, cx + w - 1):                       # 2층 바닥 일부
            for z in range(cz + 1, cz + l - 1):
                if nz(b, x, z, 6, 3) > -0.1:
                    b.set(x, hh // 2, z, 'stone_bricks')
        if rng.random() < 0.5:                                     # 박공 지붕 조각(청색)
            for k in range(min(w, l) // 2):
                for x in range(cx, cx + w):
                    if rng.random() < 0.7:
                        b.set(x, hh + k, cz + k, 'dark_prismarine_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]')
    # 본성 담(문 있음) + 홀(위층 회랑·계단) + 큰 탑(안에 층) + 모서리 탑
    cit = [(x, z) for x in range(-52, 53) for z in range(-62, 58) if (x in (-52, 52) or z in (-62, 57)) and not (abs(x) <= 4 and z == 57)]
    ruined_wall(b, cit, 22, k=7, low=-0.3)
    for sx in (-7, 7):
        tower(b, sx, 57, 4, 30, broken=0.1, roof='blue')
    hall = [(x, z) for x in range(hx0, hx1 + 1) for z in range(hz0, hz1 + 1) if x in (hx0, hx1) or z in (hz0, hz1)]
    hall = [(x, z) for (x, z) in hall if not (z == hz1 and abs(x) <= 5)]
    ruined_wall(b, hall, 36, mat=RUIN, cren=False, k=6, low=-0.35)
    for x in range(hx0 + 1, hx1):
        for z in range(hz0 + 1, hz1):
            b.set(x, -1, z, rng.choice(['polished_andesite', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks']))
            if (x <= hx0 + 6 or x >= hx1 - 6) and nz(b, x, z, 8, 2) > -0.3:      # 양옆 2층 회랑
                b.set(x, 14, z, 'stone_bricks')
    for x in (-20, -10, 10, 20):
        for z in range(0, 40, 8):
            column(b, x, z, 0, 30, TRIM, base='chiseled_stone_bricks', cap='chiseled_stone_bricks')
    for i in range(15):                                   # 회랑 계단
        b.set(hx0 + 2, i, hz1 - 2 - i, stairs('stone_brick', 'north'))
        b.set(hx1 - 2, i, hz1 - 2 - i, stairs('stone_brick', 'north'))
    T, tcx, tcz = 11, 0, -26
    for y in range(0, 100):
        hw = T if y < 62 else T - 2 if y < 84 else T - 4
        for x in range(tcx - hw, tcx + hw + 1):
            for z in range(tcz - hw, tcz + hw + 1):
                if x in (tcx - hw, tcx + hw) or z in (tcz - hw, tcz + hw):
                    if y > 86 and nz(b, x * 2, z * 2 + y, 5, 9) > 0.4 - (99 - y) * 0.02:
                        continue
                    b.set(x, y, z, 'polished_andesite' if (x in (tcx - hw, tcx + hw) and z in (tcz - hw, tcz + hw)) else M(b, RUIN)())
                elif y % 14 == 13 and y < 84 and not (x == tcx + hw - 2 and z == tcz):
                    b.set(x, y, z, 'stone_bricks')
        if y in (61, 83):
            for x in range(tcx - hw - 1, tcx + hw + 2):
                for z in range(tcz - hw - 1, tcz + hw + 2):
                    if x in (tcx - hw - 1, tcx + hw + 1) or z in (tcz - hw - 1, tcz + hw + 1):
                        b.set(x, y, z, 'dark_prismarine_slab[type=top,waterlogged=false]')
        if y % 12 == 6:
            for (x, z) in ((tcx, tcz - hw), (tcx, tcz + hw), (tcx - hw, tcz), (tcx + hw, tcz)):
                for dy in range(4):
                    b.set(x, y + dy, z, None)
    for y in range(0, 84):
        b.set(tcx + T - 2, y, tcz, st('ladder', facing='west', waterlogged=False)) if (tcx + T - 1, y, tcz) in b.b else None
    for (x, z) in ((hx0, hz0), (hx1, hz0), (hx0, hz1), (hx1, hz1)):
        tower(b, x, z, 6, 66, broken=rng.uniform(0.0, 0.4), roof='blue')
    for _ in range(90):
        x, z = rng.randint(-RO + 10, RO - 10), rng.randint(-RO + 10, RO - 10)
        if any((x + dx, y, z + dz) in b.b for dx in (-2, 0, 2) for dz in (-2, 0, 2) for y in (-1, 0, 3, 6)):
            continue
        tree(b, x, z, kind=rng.choice(['oak', 'oak', 'birch', 'dark_oak']))
    overgrow(b, moss=0.4, vines=0.06, leafy=0.03, carpet=0.4)
    return done(b)


# ---------------------------------------------------------------- 몬스터 야영지 2배
def camp_tree(seed=941):
    """나무 거점 2배(약 76×46): 큰 고목(5×5 줄기, 높이 44) 세 층 마루·오두막 셋·망대, 옆 고목 둘과 밧줄 다리, 사다리,
    밑 모닥불·고기 굽는 꼬챙이·무기 걸이·상자 더미·해골 장대·뾰족 말뚝."""
    b = Build('몬스터 나무 거점 2배', seed)
    trees = ((0, 0, 44, 15, 2), (40, 10, 30, 9, 1), (-34, 14, 28, 8, 1))
    for (cx, cz, H, R, th) in trees:
        for y in range(0, H):
            r = th + (1 if y < 6 else 0)
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if dx * dx + dz * dz <= r * r + 1:
                        b.set(cx + dx, y, cz + dz, log('oak_log'))
        for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1)):      # 뿌리
            for k in range(th + 1, th + 5):
                b.set(cx + dx * k, max(0, 2 - (k - th)), cz + dz * k, log('oak_log', 'x' if dx else 'z'))
        for dy in range(-4, 7):
            rr = R - abs(dy - 1)
            for (x, z) in disk(cx, cz, rr):
                if b.rng.random() < 0.85 and (x, H + dy, z) not in b.b:
                    b.set(x, H + dy, z, LEAF('oak'))
        for k in range(3):                                   # 굵은 가지
            a = k * 2.1 + 0.4
            for d in range(2, R - 2):
                b.set(int(cx + math.cos(a) * d), H - 4 + d // 3, int(cz + math.sin(a) * d), log('oak_log', 'x'))
    for (y, r) in ((10, 12), (22, 10), (34, 8)):             # 큰 나무 마루 셋
        for (x, z) in disk(0, 0, r):
            if (x, y, z) not in b.b:
                b.set(x, y, z, 'spruce_planks' if (x + z) % 5 else 'stripped_spruce_log[axis=x]')
        for (x, z) in ring(0, 0, r + 1):
            b.set(x, y, z, slab('spruce', 'top'))
            b.set(x, y + 1, z, 'spruce_fence' if (x + z) % 7 else log('spruce_log'))
        for (x, z) in ((r, 0), (-r, 0), (0, r), (0, -r)):    # 받침 버팀(대각 통나무)
            for k in range(1, 6):
                sx_ = 1 if x > 0 else -1 if x < 0 else 0; sz_ = 1 if z > 0 else -1 if z < 0 else 0
                b.set(x - sx_ * k, y - k, z - sz_ * k, log('spruce_log'))
    for (hx, hz, y) in ((5, -8, 11), (-8, 3, 11), (4, 5, 23)):  # 오두막
        for x in range(hx, hx + 6):
            for z in range(hz, hz + 5):
                for yy in range(y, y + 4):
                    if x in (hx, hx + 5) or z in (hz, hz + 4):
                        if not (z == hz + 4 and x == hx + 2 and yy < y + 2):
                            b.set(x, yy, z, 'spruce_planks' if yy < y + 3 else 'stripped_spruce_log[axis=x]')
                b.set(x, y + 4, z, 'brown_wool' if (x + z) % 3 else 'red_wool')
        b.set(hx + 1, y, hz + 1, 'hay_block[axis=y]'); b.set(hx + 4, y, hz + 1, 'chest[facing=south,type=single,waterlogged=false]')
        b.set(hx + 3, y, hz + 1, SKULL)
    b.set(0, 36, 6, 'bell[attachment=floor,facing=north,powered=false]')
    for (x, z) in ((3, -7), (-6, 6)):                         # 해골 깃대(꼭대기 마루)
        for y in range(35, 41):
            b.set(x, y, z, 'spruce_fence')
        b.set(x, 41, z, SKULL)
    for y in range(0, 35):                                    # 사다리(줄기 남쪽 면 + 둘째 사다리)
        if (0, y, 4) not in b.b or y in (10, 22):
            b.set(0, y, 4, st('ladder', facing='south', waterlogged=False)) if (0, y, 3) in b.b else None
    for (y, tx, tz) in ((12, 40, 10), (12, -34, 14)):         # 밧줄 다리 + 옆 나무 마루
        for (x, z) in disk(tx, tz, 5):
            if (x, y, z) not in b.b:
                b.set(x, y, z, 'spruce_planks')
        for (x, z) in ring(tx, tz, 6):
            b.set(x, y + 1, z, 'spruce_fence')
        n = int(math.dist((0, 0), (tx, tz)))
        for i in range(13, n - 6):
            t = i / n
            x, z = int(tx * t), int(tz * t)
            sag = int(2.5 * math.sin(math.pi * (i - 13) / max(1, n - 19)))
            b.set(x, y - 2 - sag + 1, z, slab('spruce', 'top'))
            for s in (-1, 1):
                b.set(x + (s if abs(tz) > abs(tx) else 0), y - sag, z + (s if abs(tx) >= abs(tz) else 0), 'spruce_fence')
    # 땅: 모닥불·꼬챙이·무기 걸이·상자 더미·말뚝 울타리
    b.set(-16, 0, -14, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    for x in (-18, -14):
        for y in (0, 1, 2):
            b.set(x, y, -14, 'spruce_fence')
    for x in range(-18, -13):
        b.set(x, 3, -14, 'spruce_fence')
    b.set(-16, 2, -14, 'hay_block[axis=x]')
    for z in range(-22, -16):
        b.set(-24, 0, z, 'spruce_fence'); b.set(-24, 1, z, 'iron_bars' if z % 2 else 'spruce_fence')
    for (x, z) in ((-20, -20), (-21, -20), (-20, -19), (-12, -20), (-11, -20)):
        b.set(x, 0, z, 'barrel[facing=up,open=true]' if (x + z) % 2 else 'chest[facing=south,type=single,waterlogged=false]')
    pts = [(x, z) for (x, z) in ring(4, 6, 46) if (x + z) % 2 == 0 and not (z > 40 and abs(x - 4) < 6)]
    spikes(b, pts, 4)
    for (x, z) in ((-6, 50), (14, 50)):
        for y in range(0, 7):
            b.set(x, y, z, log('spruce_log'))
        b.set(x, 7, z, SKULL)
    return done(b)


def camp_skull(seed=942):
    """해골 거점 2배(약 74×72): 큰 해골 바위(반지름 22, 눈썹뼈·광대뼈·벌어진 턱, 금), 속 두 층(모닥불·잠자리·창고), 정수리 망대,
    눈구멍 발판, 둘레 말뚝 고리·해골 장대·뼈 더미·말뚝 문."""
    b = Build('몬스터 해골 거점 2배', seed)
    R = 22; cy = 20
    SK = {'bone_block[axis=y]': 4, 'calcite': 3, 'smooth_stone': 1, 'diorite': 1, 'mossy_cobblestone': 1}
    m = M(b, SK)
    for x in range(-R, R + 1):
        for y in range(-R, R + 1):
            for z in range(-R, R + 5):
                e = (x / R) ** 2 + (y / (R * 0.95)) ** 2 + (z / (R + 4)) ** 2
                crack = nz(b, x * 3, z * 3 + y, 6, 2) > 0.7
                if 0.84 <= e <= 1.0 and cy + y >= 0 and not crack:
                    b.set(x, cy + y, z, m())
    for sx in (-1, 1):                                     # 눈썹뼈·광대뼈
        for x in range(sx * 4, sx * 16, sx):
            b.set(x, cy + 10, R + 2, m()); b.set(x, cy + 11, R + 1, m())
            b.set(x, cy - 1, R + 3, m())
    for ex in (-9, 9):                                     # 눈구멍(깊고 둥글게)
        for (x, y) in disk(ex, cy + 4, 5):
            for z in range(R - 6, R + 6):
                b.set(x, y, z, None)
    for (x, y) in ((0, cy - 4), (-1, cy - 4), (1, cy - 4), (0, cy - 3), (-1, cy - 5), (1, cy - 5)):   # 코 구멍
        for z in range(R - 4, R + 6):
            b.set(x, y, z, None)
    for x in range(-12, 13):                               # 입(문) + 윗니·아랫턱
        for y in range(0, cy - 8):
            for z in range(R - 8, R + 6):
                b.set(x, y, z, None)
    for x in range(-12, 13, 2):
        for k in range(3):
            b.set(x, cy - 8 - k, R + 2, 'bone_block[axis=y]' if k < 2 else 'pointed_dripstone[thickness=tip,vertical_direction=down,waterlogged=false]')
    for x in range(-14, 15):                               # 아랫턱(땅에 놓인 뼈 띠)
        for z in range(R + 2, R + 8):
            if abs(x) > 12 or z == R + 7:
                b.set(x, 0, z, 'bone_block[axis=x]')
                if abs(x) <= 12 and x % 2 == 0:
                    b.set(x, 1, z, 'bone_block[axis=y]'); b.set(x, 2, z, 'pointed_dripstone[thickness=tip,vertical_direction=up,waterlogged=false]')
    for (x, z) in disk(0, 0, R - 2):                       # 1층 바닥·2층 마루
        b.set(x, -1, z, 'coarse_dirt')
        if math.hypot(x, z) < R - 4 and not (abs(x) < 3 and z > 6):
            b.set(x, 14, z, 'spruce_planks')
    b.set(0, 0, -4, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False)); b.set(0, 1, -4, 'cauldron')
    for (x, z) in ((-12, -6), (-11, -8), (12, -6), (11, -8), (-10, 6), (10, 6)):
        b.set(x, 0, z, 'hay_block[axis=y]')
    for (x, z) in ((-6, -14), (-5, -14), (5, -14), (6, -14), (0, -15)):
        b.set(x, 0, z, 'chest[facing=south,type=single,waterlogged=false]' if x % 2 else 'barrel[facing=up,open=true]')
    for (x, z) in ((-8, -10), (8, -10), (0, 10)):
        b.set(x, 15, z, 'hay_block[axis=y]'); b.set(x + 1, 15, z, SKULL)
    for y in range(0, cy + R + 1):                         # 사다리(뒤 안벽 기둥) → 2층 → 정수리
        b.set(0, y, -R + 4, st('ladder', facing='south', waterlogged=False))
        b.set(0, y, -R + 3, 'bone_block[axis=y]')
    for (x, z) in disk(0, -4, 6):                          # 정수리 망대
        b.set(x, cy + R, z, 'spruce_planks')
    for (x, z) in ring(0, -4, 7):
        b.set(x, cy + R, z, slab('spruce', 'top')); b.set(x, cy + R + 1, z, 'spruce_fence')
    for (x, z) in ((5, -4), (-5, -4)):
        for y in range(cy + R + 1, cy + R + 7):
            b.set(x, y, z, 'spruce_fence')
        b.set(x, cy + R + 7, z, SKULL)
    pts = [(x, z) for (x, z) in ring(0, 6, R + 14) if not (z > R + 8 and abs(x) < 8) and (x + z) % 2 == 0]
    spikes(b, pts, 5)
    for (x, z) in ((-10, R + 18), (10, R + 18), (-R - 10, -8), (R + 10, -8), (-R - 6, 20), (R + 6, 20)):
        for y in range(0, 8):
            b.set(x, y, z, 'spruce_fence')
        b.set(x, 8, z, SKULL)
    for _ in range(40):                                    # 뼈 더미
        x, z = b.rng.randint(-R - 8, R + 8), b.rng.randint(-R - 8, R + 14)
        if math.hypot(x, z) > R + 2 and (x, 0, z) not in b.b:
            b.set(x, 0, z, b.rng.choice(['bone_block[axis=x]', 'bone_block[axis=z]', SKULL, 'mossy_cobblestone']))
    return done(b)


def camp_tower(seed=943):
    """망루 거점 2배(약 72×72): 목책 고리(반지름 34, 문루), 망루 셋(높이 22, 망대·지붕·종)과 망루 사이 걸침 다리, 큰 가죽 천막 다섯,
    가운데 큰 화톳불·고기 냄비, 우리(철창), 말리는 걸이, 해골 토템, 무기 걸이."""
    b = Build('몬스터 망루 거점 2배', seed)
    R = 34
    pts = [(x, z) for (x, z) in ring(0, 0, R) if not (z > 0 and abs(x) <= 4)]
    spikes(b, pts, 6)
    for sx in (-6, 6):                                     # 문루
        for y in range(0, 12):
            b.set(sx, y, R, log('spruce_log'))
    for x in range(-6, 7):
        b.set(x, 12, R, log('spruce_log', 'x')); b.set(x, 13, R, 'spruce_fence' if x % 2 else SKULL)
    towers = ((-18, -18), (20, -14), (0, 20))
    for (tx, tz) in towers:
        for (x, z) in ((tx - 3, tz - 3), (tx + 3, tz - 3), (tx - 3, tz + 3), (tx + 3, tz + 3)):
            for y in range(0, 22):
                b.set(x, y, z, log('spruce_log'))
        for y in range(4, 22, 6):                          # 엇갈림 버팀
            for k in range(6):
                b.set(tx - 3 + k, y + k // 2, tz - 3, 'spruce_fence'); b.set(tx - 3 + k, y + k // 2, tz + 3, 'spruce_fence')
        for x in range(tx - 5, tx + 6):
            for z in range(tz - 5, tz + 6):
                b.set(x, 22, z, 'spruce_planks')
                if x in (tx - 5, tx + 5) or z in (tz - 5, tz + 5):
                    b.set(x, 23, z, 'spruce_fence')
        for (x, z) in ((tx - 5, tz - 5), (tx + 5, tz - 5), (tx - 5, tz + 5), (tx + 5, tz + 5)):
            for y in range(23, 27):
                b.set(x, y, z, 'spruce_fence')
        for k in range(4):
            for x in range(tx - 5 + k, tx + 6 - k):
                for z in range(tz - 5 + k, tz + 6 - k):
                    if x in (tx - 5 + k, tx + 5 - k) or z in (tz - 5 + k, tz + 5 - k):
                        b.set(x, 27 + k, z, 'brown_wool' if (x + z) % 4 else 'red_wool')
        for y in range(1, 22):
            b.set(tx - 2, y, tz - 3, st('ladder', facing='south', waterlogged=False))
        b.set(tx + 2, 23, tz + 2, 'bell[attachment=floor,facing=north,powered=false]')
    for (a, c) in ((towers[0], towers[1]), (towers[1], towers[2])):   # 걸침 다리
        n = int(math.dist(a, c))
        for i in range(n + 1):
            t = i / n
            x, z = int(round(a[0] + (c[0] - a[0]) * t)), int(round(a[1] + (c[1] - a[1]) * t))
            sag = int(2 * math.sin(math.pi * t))
            if (x, 22, z) in b.b and name_of(b.b[(x, 22, z)]) == 'spruce_planks' and sag == 0:
                continue
            b.set(x, 22 - sag, z, slab('spruce', 'top'))
            b.set(x, 23 - sag, z + 1, 'spruce_fence'); b.set(x, 23 - sag, z - 1, 'spruce_fence')
    for (cx, cz, c) in ((14, 8, 'brown'), (-20, 6, 'brown'), (-6, -24, 'red'), (16, -28, 'brown'), (-26, -4, 'red')):   # 큰 천막
        for z in range(cz - 5, cz + 6):
            for x in range(cx - 5, cx + 6):
                hh = 6 - abs(x - cx)
                if hh >= 1 and abs(z - cz) < 5:
                    b.set(x, hh - 1, z, f'{c}_wool' if (x + z) % 3 else 'brown_wool')
        for x in range(cx - 4, cx + 5):
            hh = 6 - abs(x - cx)
            for y in range(0, hh - 1):
                b.set(x, y, cz - 5, f'{c}_wool')
        for y in range(0, 6):
            b.set(cx, y, cz - 5 if y > 4 else cz - 6, 'spruce_fence') if False else None
        b.set(cx, 0, cz, 'hay_block[axis=y]'); b.set(cx + 2, 0, cz + 2, 'chest[facing=south,type=single,waterlogged=false]')
    for (x, z) in disk(0, 0, 3):                          # 큰 화톳불
        b.set(x, -1, z, 'cobblestone')
    for (x, z) in ((0, 0), (1, 0), (0, 1), (1, 1)):
        b.set(x, 0, z, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    b.set(-3, 0, 0, 'cauldron'); b.set(-3, 1, 0, 'spruce_fence')
    for (cx, cz) in ((24, 18), (-24, 20)):                # 우리
        for x in range(cx - 3, cx + 4):
            for z in range(cz - 3, cz + 4):
                if x in (cx - 3, cx + 3) or z in (cz - 3, cz + 3):
                    for y in range(0, 4):
                        b.set(x, y, z, log('spruce_log') if (x in (cx - 3, cx + 3) and z in (cz - 3, cz + 3)) else 'iron_bars')
                b.set(x, 4, z, 'spruce_planks')
    for (x, z) in ((10, -6), (-10, 14), (6, 28), (-14, -14)):     # 해골 토템
        for y in range(0, 6):
            b.set(x, y, z, log('stripped_spruce_log'))
        b.set(x, 6, z, SKULL); b.set(x + 1, 4, z, 'bone_block[axis=x]'); b.set(x - 1, 4, z, 'bone_block[axis=x]')
    for x in range(-30, -22):                             # 말리는 걸이·무기 걸이
        b.set(x, 0, -16, 'spruce_fence'); b.set(x, 1, -16, 'spruce_fence'); b.set(x, 2, -16, 'spruce_fence' if x % 2 else 'hay_block[axis=x]')
    for z in range(-12, -4):
        b.set(28, 0, z, 'spruce_fence'); b.set(28, 1, z, 'iron_bars' if z % 2 else 'spruce_fence')
    return done(b)


DESIGNS = [
    ('ruin_hyrule', '평야 성터 2차(성채 60%·불규칙 해자·복잡한 안쪽)', hyrule_ruin),
    ('ruin_frozen_capital', '툰드라 버려진 성 2차(로데일식 다단 도시) + 조각식 얼어붙은 용', frozen_capital),
    ('camp_tree', '몬스터 야영지 1. 나무 거점(2배)', camp_tree),
    ('camp_skull', '몬스터 야영지 2. 해골 거점(2배)', camp_skull),
    ('camp_tower', '몬스터 야영지 3. 망루 거점(2배)', camp_tower),
]
