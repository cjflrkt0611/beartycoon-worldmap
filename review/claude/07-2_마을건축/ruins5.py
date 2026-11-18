"""유적 3차(11/19 피드백): ruins4를 바탕으로 덧대고 고친다.

조사(웹)
- 로데일 그란삭스의 용 시체: 도시를 가로질러 누운 말라붙은 시체, **날개를 타고 달려 올라가** 등으로 오른다, 몸에 거대한 창(번개 창)이 박힘.
- 로데일 황금나무 성당: 넓은 회중석·제단, 옆문(구불한 뿌리)으로 들어감.
- 하이랄 성 마인크래프트 재현(Team Kyo 2019 몰락 전 하이랄 성 — 겉과 속, ZainnCraft 3년 작업 — 첨탑·절벽·어두운 속·지하 통로):
  성벽 위 통로, 가늘고 높은 첨탑(청색 원뿔 지붕), 옥좌실·서고·식당 같은 방, 큰 계단.
고친 것
1. 툰드라 성: 용 → 그란삭스식 시체(날카로운 가시·긴 뿔·긴 발톱, 등 가운데는 걸을 수 있는 길, 땅에 닿은 날개가 오르막, 드러난 갈비뼈,
   몸에 박힌 거대한 번개 창). 건물: 층마다 바닥·천장(닫힌 지붕), 층 사이 사다리, 안에 가구(책장·탁자·의자·촛대·침대), 길 쪽 아치 문.
   단 윗면 바닥 무늬(돌림 줄·격자). 대성당 속: 회중석 기둥 두 줄·긴 의자 줄·제단(금·촛불)·샹들리에·노란 색유리 창·궁륭 천장,
   큰 돔 아래 옥좌 단.
2. 평야 성터: 성벽 위 통로(반블록 길·성가퀴), 청색 원뿔 첨탑 6, 본성 속 방(옥좌실·서고·식당), 큰 탑 꼭대기 성소(기둥·옥좌), 본성 앞 큰 계단.
3. 몬스터 야영지: 셋을 같은 묶음으로(확인 세계에서 한자리), 망루 거점 디테일(목책 위 통로, 해골 아치 문루, 두목 천막, 화톳불 셋, 말리는 걸이, 약탈품 더미, 바위).
"""
import math
from kit2 import Build, st, stairs, slab, log, lantern, name_of, FULL, fill, column, disk, ring, M
import schemlib as _sl
import ruins3, ruins4
from ruins3 import nz, sq_r, ruined_wall, tower, tree, overgrow, RUIN, TRIM, RUBBLE, SKULL, spikes
from ruins4 import tube, spline, CAP, TRIMC, DOME, SCALE_D, SCALE_S, SCALE_V

_sl.COL.update({'yellow_stained_glass_pane': (240, 210, 50), 'orange_stained_glass_pane': (230, 130, 40), 'dark_oak_planks': (66, 44, 26),
                'blackstone': (40, 36, 40), 'polished_blackstone': (54, 48, 56), 'red_carpet': (170, 40, 40), 'bookshelf': (140, 100, 60)})
IDN = lambda b: b

# ---------------------------------------------------------------- 1. 건물(바닥·천장·속)
def gothic_house2(b, x0, z0, w, l, y0, h, roof, ruin=0.0):
    x1, z1 = x0 + w - 1, z0 + l - 1
    m = M(b, CAP)
    for y in range(y0, y0 + h):
        for x in range(x0, x1 + 1):
            for z in (z0, z1):
                b.set(x, y, z, m() if (y - y0) % 8 else M(b, TRIMC)())
        for z in range(z0, z1 + 1):
            for x in (x0, x1):
                b.set(x, y, z, m() if (y - y0) % 8 else M(b, TRIMC)())
    for (x, z) in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        for y in range(y0, y0 + h + 2):
            b.set(x, y, z, 'polished_andesite')
    ruins4.arch_windows(b, x0, z0, x1, z1, y0, h)
    # 바닥·층·천장
    floors = list(range(y0 - 1, y0 + h, 8))
    for fy in floors:
        for x in range(x0 + 1, x1):
            for z in range(z0 + 1, z1):
                b.set(x, fy, z, 'polished_andesite' if fy == y0 - 1 and (x + z) % 4 == 0 else
                      'stone_bricks' if fy == y0 - 1 else ('dark_oak_planks' if (x + z) % 7 else 'stripped_dark_oak_log[axis=x]'))
    for x in range(x0 + 1, x1):          # 천장 = 지붕 바닥(닫힘)
        for z in range(z0 + 1, z1):
            b.set(x, y0 + h - 1, z, 'smooth_stone')
    # 층 사이 사다리(안 북서 모서리), 층마다 가구
    for y in range(y0, y0 + h - 1):
        b.set(x0 + 1, y, z0 + 1, st('ladder', facing='south', waterlogged=False)) if (x0 + 1, y, z0) in b.b else None
    for fy in floors:
        y = fy + 1
        if y + 2 >= y0 + h - 1:
            continue
        r = b.rng.random()
        for x in range(x0 + 2, x1 - 1):                       # 북벽 책장 또는 통
            if (x, y, z0 + 1) not in b.b and x != x0 + 1:
                b.set(x, y, z0 + 1, 'bookshelf' if r < 0.5 else 'barrel[facing=up,open=false]' if x % 3 == 0 else None)
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        b.set(cx, y, cz, 'dark_oak_fence'); b.set(cx, y + 1, cz, slab('dark_oak', 'top')) if False else None
        b.set(cx, y, cz, slab('dark_oak', 'top'))
        b.set(cx + 1, y, cz, slab('dark_oak', 'top'))
        b.set(cx - 1, y, cz, stairs('dark_oak', 'east')); b.set(cx + 2, y, cz, stairs('dark_oak', 'west'))
        b.set(cx, y + 1, cz, st('candle', candles=3, lit=False, waterlogged=False))
        if r > 0.6 and x1 - x0 > 7:
            b.set(x1 - 2, y, z1 - 2, st('red_bed', facing='north', occupied=False, part='foot'))
            b.set(x1 - 2, y, z1 - 3, st('red_bed', facing='north', occupied=False, part='head'))
        if fy + 8 < y0 + h:                                      # 매단 등(천장 = 다음 층 바닥)
            b.set(cx, fy + 7, cz, lantern(True))
    # 길 쪽(남) 아치 문
    dx = (x0 + x1) // 2
    for y in range(y0, y0 + 4):
        for xx in (dx, dx + 1):
            b.set(xx, y, z1, None)
    b.set(dx, y0 + 4, z1, 'chiseled_stone_bricks'); b.set(dx + 1, y0 + 4, z1, 'chiseled_stone_bricks')
    yt = y0 + h
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    if roof == 'dome':
        r = min(w, l) / 2 - 0.5
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                b.set(x, yt, z, 'smooth_stone')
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
                else:
                    b.set(x, yt - 1, z, 'smooth_stone')
    if ruin > 0:   # 위 몇 층만 무너짐(아래 바닥·벽은 남음)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                cut = yt + 12 - int((ruin * 1.2) * (0.7 + nz(b, x * 2, z * 2, 5, 3)) * (h + 12))
                cut = max(cut, y0 + 9)
                for y in range(cut, yt + 30):
                    b.b.pop((x, y, z), None)


def pave(b, R, y, p=3.0, step=6):
    """단 윗면 바닥 무늬: 격자 줄(광택 안산암)·교차점(조각 석재 벽돌)·사이(석재 벽돌, 금 간 것 조금)."""
    for x in range(-R, R + 1):
        for z in range(-R, R + 1):
            if (x, y, z) not in b.b or sq_r(x, z, R, p) * R > R - 2:
                continue
            if name_of(b.b[(x, y, z)]) not in ('stone_bricks', 'polished_andesite', 'smooth_stone', 'cracked_stone_bricks'):
                continue
            on_x, on_z = x % step == 0, z % step == 0
            b.b[(x, y, z)] = 'chiseled_stone_bricks' if on_x and on_z else 'polished_andesite' if on_x or on_z else \
                ('cracked_stone_bricks' if b.rng.random() < 0.12 else 'stone_bricks')


# ---------------------------------------------------------------- 1. 그란삭스식 용 시체
def sharp_spike(b, x, y, z, h, lean=(0, 0)):
    """날카로운 가시: 뼈 → 뾰족 석순(굵은 몸·가운데·끝)으로 가늘어짐, 기울기."""
    for k in range(h):
        xx = x + round(lean[0] * k / max(1, h)); zz = z + round(lean[1] * k / max(1, h))
        if k < h // 3:
            s = 'bone_block[axis=y]'
        elif k == h - 1:
            s = 'pointed_dripstone[thickness=tip,vertical_direction=up,waterlogged=false]'
        elif k == h - 2:
            s = 'pointed_dripstone[thickness=frustum,vertical_direction=up,waterlogged=false]'
        else:
            s = 'polished_blackstone' if k < h // 2 else 'pointed_dripstone[thickness=middle,vertical_direction=up,waterlogged=false]' if False else 'blackstone'
        b.set(xx, y + k, zz, s)


def corpse_dragon(b):
    """도시를 가로질러 누운 용 시체(그란삭스 모티브). 꼬리 끝이 아래 단 땅(동쪽)에 닿고, 몸이 단 셋의 옹벽을 넘어 꼭대기 단까지 오른다.
    등 가운데 2칸은 걸을 수 있는 길(가시는 양옆 두 줄). 남쪽 날개는 땅까지 펼쳐져 오르막(막 위로 걸어 오름), 북쪽 날개는 꺾여 하늘로.
    남쪽 옆구리 일부는 살이 떨어져 갈비뼈가 드러남. 등에 거대한 번개 창이 박힘. 머리는 꼭대기 단 북동에 떨어져 놓임(턱 벌림)."""
    DRIED = ({'blackstone': 3, 'deepslate_tiles': 3, 'cobbled_deepslate': 2, 'polished_blackstone': 1, 'blue_ice': 1},
             {'deepslate_bricks': 3, 'polished_deepslate': 2, 'tuff': 1, 'packed_ice': 1},
             {'calcite': 2, 'bone_block[axis=y]': 2, 'packed_ice': 1, 'smooth_stone': 1})
    spine = [(158, 2, 46), (140, 5, 36), (124, 12, 26), (108, 24, 16), (92, 30, 6), (78, 40, -4), (66, 46, -14), (56, 56, -24), (48, 61, -34)]
    S = tube(b, spine, 2.5, 8.5, DRIED, flat=0.8, n_per=10)
    # 등 가운데 길(평평하게 2칸) + 양옆 가시 두 줄
    for i, (x, y, z) in enumerate(S):
        t = i / (len(S) - 1); r = 2.5 + 6.0 * t
        top = int(round(y + r * 0.8))
        for k in range(i + 1, min(i + 3, len(S))):
            pass
        for d in (-1, 0, 1):
            dxn, dzn = -0.55, 0.83            # 길에 수직(대략)
            px, pz = int(round(x + d * dxn)), int(round(z + d * dzn))
            b.set(px, top, pz, 'polished_blackstone' if d == 0 else 'deepslate_tiles')
            b.b.pop((px, top + 1, pz), None)
        if i % 4 == 0 and t > 0.1:
            for side in (-1, 1):
                ox, oz = side * 3 * 0.55 * (1 + t), side * -3 * 0.83 * (1 + t)
                sharp_spike(b, int(round(x + ox)), top, int(round(z + oz)), int(3 + 7 * t), lean=(side * 2, -side * 1))
    # 드러난 갈비뼈(남쪽 옆구리, 몸통 가운데)
    for i in range(int(len(S) * 0.45), int(len(S) * 0.8), 3):
        x, y, z = S[i]
        r = 2.5 + 6.0 * i / (len(S) - 1)
        for a in range(-60, 70, 12):
            ang = math.radians(a)
            px = int(round(x + 0.55 * r * math.cos(ang) * 0)); py = int(round(y + r * math.sin(ang) * 0.8))
            pz = int(round(z + r * math.cos(ang) + 1))
            for k in range(2):
                b.set(px + k, py, pz, 'bone_block[axis=y]')
        for dz in range(1, int(r) + 1):                     # 그 사이 살 걷음(속이 보임)
            for dy in range(-int(r * 0.6), int(r * 0.6)):
                q = (int(round(x)) + 1, int(round(y)) + dy, int(round(z)) + dz)
                if q in b.b and name_of(b.b[q]) != 'bone_block':
                    b.b.pop(q)
    # 목 + 떨어진 머리(꼭대기 단 북동, Y55)
    neck = [(48, 61, -34), (42, 64, -42), (36, 62, -48), (30, 58, -52)]
    Sn = tube(b, neck, 6.0, 3.6, DRIED, flat=0.85)
    for i in range(0, len(Sn), 3):
        x, y, z = Sn[i]
        sharp_spike(b, int(x), int(y + 4), int(z), 5, lean=(0, -1))
    hx, hy, hz = 26, 58, -56
    Sk = tube(b, [(hx, hy, hz), (hx - 6, hy - 1, hz - 4), (hx - 13, hy - 2, hz - 8)], 4.4, 1.6, DRIED, flat=0.75)
    tube(b, [(hx, hy - 4, hz), (hx - 6, hy - 6, hz - 5), (hx - 12, hy - 8, hz - 10)], 2.4, 1.0, (DRIED[1], DRIED[2], DRIED[2]), flat=0.7)
    for k in range(1, 12):                                  # 이빨(날카롭게 위아래)
        t = k / 12
        for s_ in (-1, 1):
            b.set(int(hx - 12 * t + s_ * 0), int(hy - 3 - 1.5 * t), int(hz - 7 * t + s_ * 2 * (1 - t)), 'pointed_dripstone[thickness=tip,vertical_direction=down,waterlogged=false]')
            b.set(int(hx - 11 * t), int(hy - 6 - 2 * t), int(hz - 9 * t + s_ * 1.5 * (1 - t)), 'pointed_dripstone[thickness=tip,vertical_direction=up,waterlogged=false]')
    for (a, c) in (((hx + 2, hy + 3, hz + 2), (hx + 16, hy + 12, hz + 10)), ((hx + 1, hy + 2, hz - 3), (hx + 15, hy + 8, hz - 12)),
                   ((hx - 1, hy + 4, hz), (hx + 8, hy + 16, hz + 1))):    # 긴 뿔 셋(뒤로 휘어 뻗음)
        mid = ((a[0] + c[0]) / 2 - 1, (a[1] + c[1]) / 2 + 3, (a[2] + c[2]) / 2)
        tube(b, [a, mid, c], 1.6, 0.4, ({'bone_block[axis=y]': 3, 'calcite': 1},) * 3, n_per=10)
    b.set(hx - 5, hy + 1, hz - 6, 'sea_lantern'); b.set(hx - 5, hy + 1, hz - 1, 'sea_lantern')       # 꺼지지 않은 눈빛
    # 다리(옹벽을 움켜쥔 앞발, 긴 발톱)
    for (sh, ft) in (((70, 42, -6), (74, 37, 8)), ((60, 50, -22), (66, 37, -36)), ((104, 22, 14), (110, 19, 26)), ((96, 26, 4), (100, 19, -8))):
        kn = ((sh[0] + ft[0]) / 2 + 2, (sh[1] + ft[1]) / 2 + 4, (sh[2] + ft[2]) / 2)
        tube(b, [sh, kn, ft], 3.4, 2.0, DRIED)
        for cl in (-2, 0, 2):
            q = (ft[0] + cl, ft[1] - 1, ft[2] + 4 * (1 if ft[2] > sh[2] else -1))
            tube(b, [ft, ((ft[0] + q[0]) / 2, ft[1] + 1, (ft[2] + q[2]) / 2), q], 1.2, 0.3, ({'bone_block[axis=y]': 2, 'calcite': 1},) * 3, n_per=10)
    # 남쪽 날개: 땅까지 펼쳐진 오르막(어깨 → 아래 단 바닥). 뼈 손가락 위가 길, 막은 통로 띠만 꽉 채우고 나머지는 찢김
    sh = (60, 52, -18)
    arm = [sh, (66, 46, 6), (70, 34, 30)]
    tube(b, arm, 2.6, 1.8, DRIED)
    wr = (70, 34, 30)
    tips = [(120, 1, 70), (96, 1, 84), (70, 1, 92), (44, 1, 80)]
    fing = [tube(b, [wr, ((wr[0] + t[0]) / 2, (wr[1] + t[1]) / 2 + 3, (wr[2] + t[2]) / 2), t], 1.6, 0.6,
                 ({'bone_block[axis=x]': 3, 'blackstone': 1},) * 3, n_per=6) for t in tips]
    edges = [spline(arm)] + fing
    for ei, (a, c) in enumerate(zip(edges, edges[1:])):
        na, nc = len(a), len(c)
        for i in range(60):
            u = i / 59
            pa = a[min(na - 1, int(u * (na - 1)))]; pc = c[min(nc - 1, int(u * (nc - 1)))]
            L = int(math.dist(pa, pc)) + 1
            for j in range(L + 1):
                v = j / L
                sag = -3.0 * v * (1 - v)
                p = (int(round(pa[0] + (pc[0] - pa[0]) * v)), int(round(pa[1] + (pc[1] - pa[1]) * v + sag)), int(round(pa[2] + (pc[2] - pa[2]) * v)))
                if p in b.b or p[1] < 0:
                    continue
                path = ei == 1 and abs(v - 0.5) < 0.25          # 둘째 칸 막 가운데 = 오르는 길(찢김 없음)
                if path or nz(b, p[0], p[2] + p[1], 6, 11) < 0.45:
                    b.set(*p, 'packed_ice' if path else ('ice' if (p[0] + p[2]) % 4 else 'packed_ice'))
    # 북쪽 날개: 꺾여 하늘로(찢긴 막)
    sh2 = (44, 60, -30); el2 = (52, 88, -52); wr2 = (40, 104, -60)
    tube(b, [sh2, el2], 2.6, 1.8, DRIED); tube(b, [el2, wr2], 1.8, 1.2, DRIED)
    for t in ((70, 118, -64), (58, 96, -84), (34, 80, -80)):
        tube(b, [wr2, ((wr2[0] + t[0]) / 2, (wr2[1] + t[1]) / 2 + 2, (wr2[2] + t[2]) / 2), t], 1.2, 0.4, ({'bone_block[axis=x]': 1},) * 3, n_per=6)
        sharp_spike(b, *t, 4)
    # 거대한 번개 창(등에 비스듬히 박힘)
    a, c = (110, 110, -70), (78, 34, -6)
    n = int(math.dist(a, c))
    for i in range(n + 1):
        t = i / n
        x, y, z = (round(a[j] + (c[j] - a[j]) * t) for j in range(3))
        for (dx, dz) in ((0, 0), (1, 0), (0, 1), (1, 1)):
            b.set(x + dx, y, z + dz, 'gold_block' if i % 9 == 0 else 'polished_blackstone')
    for k in range(14):                                     # 창끝 번개 갈래(금·구리 지그재그)
        b.set(a[0] + (k % 4) - 1, a[1] + k, a[2] - k // 2, 'waxed_cut_copper' if k % 2 else 'gold_block')
        b.set(a[0] + 2 - (k % 3), a[1] + k, a[2] - k // 2 + 2, 'gold_block')


# ---------------------------------------------------------------- 1. 대성당 속
def cathedral_interior(b, Y):
    """십자형 대성당 속(가운데 -12..12 × -38..38, 가로 -36..36 × -12..12): 회중석 기둥 두 줄, 긴 의자, 제단, 샹들리에, 노란 색유리,
    궁륭 천장(거꾸로 계단 줄), 돔 아래 옥좌 단."""
    for x in range(-11, 12):
        for z in range(-37, 38):
            b.set(x, Y - 1, z, 'polished_andesite' if (x + z) % 3 else 'chiseled_stone_bricks')
    for x in range(-35, 36):
        for z in range(-11, 12):
            b.set(x, Y - 1, z, 'polished_andesite' if (x * z) % 5 else 'stone_bricks')
    for z in range(-34, 35, 6):                             # 기둥 두 줄
        for x in (-6, 6):
            column(b, x, z, Y, 28, TRIMC, base='chiseled_stone_bricks', cap='chiseled_stone_bricks')
    for z in range(14, 36, 2):                              # 긴 의자 줄
        for x in list(range(-10, -6)) + list(range(7, 11)):
            b.set(x, Y, z, stairs('dark_oak', 'south'))
    for x in range(-4, 5):                                  # 가운데 붉은 깔개
        for z in range(-30, 37):
            b.set(x, Y, z, 'red_carpet') if (x, Y, z) not in b.b else None
    for x in range(-5, 6):                                  # 제단(북쪽 끝)
        for z in range(-37, -32):
            b.set(x, Y, z, 'polished_andesite'); b.set(x, Y + 1, z, 'gold_block' if abs(x) < 2 and z == -35 else None)
    for x in range(-4, 5, 2):
        b.set(x, Y + 1, -33, st('candle', candles=4, lit=False, waterlogged=False))
    for z in range(-30, 31, 12):                            # 샹들리에
        for k in range(1, 6):
            b.set(0, Y + 29 - k, z, 'iron_chain[axis=y,waterlogged=false]')
        for (dx, dz) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            b.set(dx, Y + 23, z + dz, lantern(True) if (dx or dz) else 'iron_chain[axis=y,waterlogged=false]')
    for y in range(Y + 8, Y + 28):                          # 색유리(창 구멍 메움)
        for z in range(-37, 38):
            for x in (-12, 12):
                if (x, y, z) not in b.b:
                    b.set(x, y, z, 'yellow_stained_glass_pane' if (y + z) % 3 else 'orange_stained_glass_pane')
    for z in range(-37, 38):                                # 궁륭 천장 + 닫힌 지붕
        for x in range(-11, 12):
            b.set(x, Y + 29, z, 'smooth_stone')
        for k in range(4):
            b.set(-11 + k, Y + 28 - k, z, stairs('stone_brick', 'east', 'top')); b.set(11 - k, Y + 28 - k, z, stairs('stone_brick', 'west', 'top'))
    for x in range(-35, 36):
        for z in range(-11, 12):
            b.set(x, Y + 29, z, 'smooth_stone')
    for (x, z) in disk(0, 0, 6):                             # 돔 아래 옥좌 단(돔 바닥 위)
        b.set(x, Y + 30, z, 'gold_block' if math.hypot(x, z) > 5 else 'polished_andesite')
    for k in range(3):
        b.set(0, Y + 31 + k, -2, 'gold_block' if k == 2 else 'chiseled_stone_bricks')
    b.set(0, Y + 31, 0, stairs('stone_brick', 'south'))


def frozen_capital(seed=952):
    old = (ruins4.gothic_house, ruins4.dragon, ruins4.done)
    ruins4.gothic_house, ruins4.done = gothic_house2, IDN
    ruins4.dragon = lambda b, *a, **k: None
    try:
        b = ruins4.frozen_capital(seed)
    finally:
        ruins4.gothic_house, ruins4.dragon, ruins4.done = old
    b.name = '툰드라 버려진 성(로데일식) 3차'
    for (R, y) in ((112, 18), (74, 36), (42, 54)):
        pave(b, R, y)
    cathedral_interior(b, 55)
    corpse_dragon(b)
    return ruins3.done(b)


# ---------------------------------------------------------------- 2. 평야 성터 디테일
def hyrule_ruin(seed=961):
    old = ruins4.done
    ruins4.done = IDN
    try:
        b = ruins4.hyrule_ruin(seed)
    finally:
        ruins4.done = old
    b.name = '평야 성터 3차'
    rng = b.rng
    RO, RI = 196, 108
    # 성벽 위 통로(성가퀴 안쪽 반블록 길)
    for (R, k) in ((RO, 0), (RI, 3)):
        for x in range(-R, R + 1):
            for z in range(-R, R + 1):
                d = sq_r(x, z, R) * R
                if R - 5 <= d <= R - 1:
                    col = [y for y in range(0, 40) if (x, y, z) in b.b]
                    if col and col[-1] >= (20 if R == RO else 28):
                        top = col[-1]
                        if (x, top + 1, z) not in b.b:
                            b.set(x, top + 1, z, slab('stone_brick'))
    # 청색 원뿔 첨탑 6(가늘고 높게: 안쪽 성벽 모서리·본성 둘레)
    for (sx, sz, h) in ((-RI + 8, -RI + 8, 70), (RI - 8, -RI + 8, 64), (-RI + 8, RI - 8, 58), (RI - 8, RI - 8, 72), (-40, -50, 80), (40, -50, 76)):
        for y in range(0, h):
            for (x, z) in ring(sx, sz, 4):
                b.set(x, y, z, M(b, RUIN)())
            if y % 10 == 5:
                for (x, z) in ((sx + 4, sz), (sx, sz + 4)):
                    b.set(x, y, z, None); b.set(x, y + 1, z, None)
        yy = h
        for rr in range(6, 0, -1):
            for _ in range(3):
                for (x, z) in ring(sx, sz, rr):
                    b.set(x, yy, z, 'dark_prismarine')
                yy += 1
        b.set(sx, yy, sz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    # 본성 속 방: 옥좌실(홀 북쪽 끝), 서고(서쪽 회랑 위), 식당(동쪽)
    hx0, hx1, hz0, hz1 = -34, 34, -8, 42
    for x in range(-6, 7):
        for z in range(hz0 + 1, hz0 + 8):
            b.set(x, 0, z, 'polished_andesite')
    for k in range(3):
        for x in range(-4 + k, 5 - k):
            b.set(x, 1 + k, hz0 + 2, 'gold_block' if k == 2 else 'chiseled_stone_bricks')
    b.set(0, 4, hz0 + 2, stairs('stone_brick', 'south'))
    for x in (-8, 8):
        for y in range(4, 14):
            b.set(x, y, hz0 + 1, st('blue_wall_banner', facing='south')) if y == 10 else None
    for z in range(hz0 + 4, hz1 - 4, 2):                     # 서고(서쪽 2층 회랑 위 책장 줄)
        for y in (15, 16, 17):
            b.set(hx0 + 2, y, z, 'bookshelf')
    for z in range(hz0 + 12, hz1 - 6):                       # 식당 긴 탁자(동쪽 1층)
        b.set(hx1 - 9, 0, z, slab('dark_oak', 'top'))
        b.set(hx1 - 10, 0, z, stairs('dark_oak', 'east')) if z % 2 else None
        b.set(hx1 - 8, 0, z, stairs('dark_oak', 'west')) if z % 2 == 0 else None
        if z % 4 == 0:
            b.set(hx1 - 9, 1, z, st('candle', candles=2, lit=False, waterlogged=False))
    # 큰 탑 꼭대기 성소(기둥 넷·옥좌)
    tcx, tcz = 0, -26
    for x in range(tcx - 6, tcx + 7):
        for z in range(tcz - 6, tcz + 7):
            b.set(x, 84, z, 'polished_andesite')
    for (x, z) in ((tcx - 5, tcz - 5), (tcx + 5, tcz - 5), (tcx - 5, tcz + 5), (tcx + 5, tcz + 5)):
        column(b, x, z, 85, 8, TRIM, cap='chiseled_stone_bricks')
    b.set(tcx, 85, tcz - 3, 'gold_block'); b.set(tcx, 86, tcz - 3, stairs('stone_brick', 'south'))
    # 본성 앞 큰 계단(안쪽 문 → 본성 홀 앞 단)
    for i in range(10):
        for x in range(-10, 11):
            b.set(x, i, hz1 + 30 - i * 2, stairs('stone_brick', 'north')); b.set(x, i, hz1 + 29 - i * 2, 'stone_bricks')
            for y in range(0, i):
                b.set(x, y, hz1 + 30 - i * 2, 'stone_bricks'); b.set(x, y, hz1 + 29 - i * 2, 'stone_bricks')
    for x in range(-12, 13):
        for z in range(hz1 + 1, hz1 + 10):
            b.set(x, 9, z, 'polished_andesite' if (x + z) % 3 else 'chiseled_stone_bricks')
            for y in range(0, 9):
                b.set(x, y, z, 'stone_bricks')
    return ruins3.done(b)


# ---------------------------------------------------------------- 3. 망루 거점 디테일
def camp_tower(seed=973):
    old = ruins4.done
    ruins4.done = IDN
    try:
        b = ruins4.camp_tower(seed)
    finally:
        ruins4.done = old
    b.name = '몬스터 망루 거점 3차'
    rng = b.rng
    R = 34
    for (x, z) in ring(0, 0, R - 2):                         # 목책 안쪽 걷는 통로(높이 4)
        if not (z > 0 and abs(x) <= 6):
            b.set(x, 4, z, slab('spruce', 'top'))
            if (x + z) % 6 == 0:
                for y in range(0, 4):
                    b.set(x, y, z, log('spruce_log'))
    for x in range(-7, 8):                                   # 해골 아치 문루
        y = 14 + int(3 * math.cos(x / 7 * math.pi / 2))
        b.set(x, y, R, 'bone_block[axis=x]')
        if x % 3 == 0:
            b.set(x, y + 1, R, SKULL)
    for (x, z) in disk(0, -6, 7):                            # 두목 천막(큰 원형 가죽, 기둥 + 뿔 장식)
        d = math.hypot(x, z + 6)
        b.set(x, int(9 - d), z, 'red_wool' if (x + z) % 3 else 'brown_wool')
    for y in range(0, 11):
        b.set(0, y, -6, log('spruce_log'))
    b.set(0, 11, -6, SKULL); b.set(1, 10, -6, 'bone_block[axis=x]'); b.set(-1, 10, -6, 'bone_block[axis=x]')
    for (x, z) in disk(0, -6, 6):
        b.b.pop((x, 1, z), None) if (x, 1, z) in b.b and name_of(b.b[(x, 1, z)]).endswith('wool') and math.hypot(x, z + 6) > 5 else None
    b.set(-2, 0, -8, 'chest[facing=south,type=single,waterlogged=false]'); b.set(2, 0, -8, 'gold_block'); b.set(3, 0, -8, 'barrel[facing=up,open=true]')
    for (cx, cz) in ((-20, 22), (22, 4), (-14, -26)):        # 화톳불 셋 + 고기 걸이
        for (x, z) in ring(cx, cz, 2):
            b.set(x, 0, z, 'cobblestone')
        b.set(cx, 0, cz, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
        for dx in (-2, 2):
            b.set(cx + dx, 1, cz, 'spruce_fence'); b.set(cx + dx, 2, cz, 'spruce_fence')
        for dx in range(-2, 3):
            b.set(cx + dx, 3, cz, 'spruce_fence')
    for (x0, z0) in ((-28, 8), (24, 24)):                     # 말리는 걸이(가죽·건초)
        for k in range(5):
            b.set(x0 + k, 0, z0, 'spruce_fence'); b.set(x0 + k, 1, z0, 'spruce_fence')
            b.set(x0 + k, 2, z0, 'brown_wool' if k % 2 else 'hay_block[axis=x]')
    for (x, z) in ((6, 24), (7, 24), (6, 25), (-26, -18), (-25, -18)):   # 약탈품 더미
        b.set(x, 0, z, rng.choice(['chest[facing=south,type=single,waterlogged=false]', 'barrel[facing=up,open=true]', 'gold_block', 'iron_block']))
    for (cx, cz, r) in ((26, -24, 3), (-30, 12, 2), (-6, 28, 2)):   # 바위
        for (x, z) in disk(cx, cz, r):
            for y in range(0, r - int(math.hypot(x - cx, z - cz)) + 1):
                b.set(x, y, z, rng.choice(['stone', 'cobblestone', 'mossy_cobblestone', 'andesite']))
    return ruins3.done(b)


DESIGNS = [
    ('ruin_hyrule', '평야 성터 3차(성벽 통로·첨탑·본성 방·성소)', hyrule_ruin),
    ('ruin_frozen_capital', '툰드라 버려진 성 3차(바닥·천장·속, 대성당 속, 용 시체 오르막)', frozen_capital),
    ('camp_tree', '몬스터 야영지 1. 나무 거점', ruins4.camp_tree),
    ('camp_skull', '몬스터 야영지 2. 해골 거점', ruins4.camp_skull),
    ('camp_tower', '몬스터 야영지 3. 망루 거점(디테일)', camp_tower),
]
