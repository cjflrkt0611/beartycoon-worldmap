"""도적 캠프 3차(11/19): 2차 캠프 5종은 그대로 두고, 그것들을 붉은 협곡 바닥에 앉힌 '협곡 은신처' 한 벌을 더한다.

참고(review/claude/07-4_참고자료/참고자료_학습노트.md): 겔드 협곡 아치 밑 기지, 야숨 보코블린 거점(망루·나무 발판),
서부극 협곡 은신처(벽에 붙은 나무 발판·사다리·밧줄 다리·도르래).
- 협곡: 길이 약 170, 바닥 폭 30–46, 벽 높이 약 36. 벽은 가로 띠(테라코타·붉은 사암 층) + 들쭉날쭉한 면 + 바깥은 메사 비탈.
- 천연 바위 아치: 협곡 위를 건너는 아치, 그 위 망대(천 지붕·깃발·종).
- 벽 발판: 양쪽 벽 두 층(높이 10·21) 나무 발판 + 난간 + 아래 받침, 층 사이 사다리, 벽을 판 굴방(잠자리·궤짝·등).
- 밧줄 다리 둘: 2층 발판끼리 협곡을 건넘(가운데가 처짐), 끝 기둥.
- 도르래: 2층 발판에서 내민 들보 + 사슬 + 매달린 통.
- 바닥: 2차 캠프 5종(목책 관문·천막 숙소·망루·약탈품 창고·두목 천막) + 화톳불, 마른 덤불·선인장.
"""
import math
from kit2 import Build, st, stairs, slab, log, lantern, chain, name_of, FULL, paste, M
from ruins3 import nz
import desert2 as D2
import schemlib as _sl

_sl.COL.update({'red_sandstone': (186, 100, 40), 'smooth_red_sandstone': (182, 98, 38), 'cut_red_sandstone': (180, 96, 38),
                'terracotta': (152, 94, 67), 'orange_terracotta': (162, 84, 38), 'white_terracotta': (210, 178, 161),
                'yellow_terracotta': (186, 133, 35), 'brown_terracotta': (77, 51, 36), 'light_gray_terracotta': (135, 107, 98),
                'red_terracotta': (143, 61, 47), 'spruce_slab': (114, 84, 48), 'cactus': (90, 140, 50),
                'red_sand': (190, 102, 33), 'coarse_dirt': (119, 85, 59), 'dead_bush': (140, 110, 60), 'hay_block': (190, 160, 40)})

STRATA = ['orange_terracotta', 'terracotta', 'red_sandstone', 'white_terracotta', 'orange_terracotta', 'yellow_terracotta',
          'terracotta', 'red_terracotta', 'smooth_red_sandstone', 'light_gray_terracotta', 'orange_terracotta', 'brown_terracotta']
FLOOR = {'sand': 4, 'red_sand': 2, 'coarse_dirt': 2}
Z0, Z1 = -95, 82
H = 36
L1, L2 = 10, 21                      # 발판 높이


def hw_at(b, z):
    """바닥 반폭(협곡 굽이)."""
    w = 21 + 5 * nz(b, 0.0, z * 1.0, 40, 30) + 2 * math.sin(z * 0.045)
    if -18 <= z <= -2:
        w -= 4 * math.sin((z + 18) / 16 * math.pi)          # 아치 자리는 좁게
    return w


def face(b, z, y, s):
    """y 높이 벽면의 |x| (안쪽 경계). 띠마다 들쭉날쭉, 위로 갈수록 살짝 벌어짐."""
    w = hw_at(b, z) + y * 0.12
    w += 1.4 * math.sin(y * 0.55 + z * 0.07 + s) + 1.1 * nz(b, z * 1.0 + s * 50, y * 1.0, 6, 31)
    if y % 6 in (0, 1):                                     # 단단한 띠는 살짝 튀어나옴
        w -= 0.8
    return w


def strata(b, x, y, z):
    k = int((y + 1.5 * nz(b, x * 1.0, z * 1.0, 18, 32)) // 3) % len(STRATA)
    return STRATA[k]


def canyon(b):
    tops = {}
    for z in range(Z0, Z1 + 1):
        for s in (-1, 1):
            base = hw_at(b, z)
            for d in range(-3, 44):
                x = s * int(round(base + d))
                Ht = H + 3 * nz(b, x * 1.0, z * 1.0, 25, 33)
                if d > 12:
                    Ht -= (d - 12) * 1.25 + 2 * nz(b, x * 1.0, z * 1.0, 9, 34)
                Ht = int(Ht)
                if Ht <= 0:
                    break
                for y in range(0, Ht + 1):
                    if abs(x) >= face(b, z, y, s):
                        b.set(x, y, z, strata(b, x, y, z))
                tops[(x, z)] = Ht
        # 바닥
        w = int(hw_at(b, z)) + 6
        for x in range(-w, w + 1):
            b.set(x, -1, z, M(b, FLOOR)()); b.set(x, -2, z, 'sandstone')
    return tops


def arch(b, za=-10):
    """협곡을 건너는 천연 바위 아치 + 위 망대."""
    for z in range(za - 5, za + 6):
        th = 1 - ((z - za) / 6) ** 2
        for x in range(-30, 31):
            hw = hw_at(b, z) + 3
            t = min(1.0, abs(x) / hw)
            under = 20 + 9 * (1 - t * t) + 1.2 * nz(b, x * 1.0, z * 1.0, 5, 35)
            top = 33 + 2 * nz(b, x * 1.0, z * 1.0, 8, 36) - (1 - th) * 4
            for y in range(int(under), int(top) + 1):
                b.set(x, y, z, strata(b, x, y, z))
    # 망대(아치 위 가운데)
    y0 = 34
    for x in range(-4, 5):
        for z in range(za - 3, za + 4):
            b.set(x, y0, z, 'dark_oak_planks')
            if abs(x) == 4 or abs(z - za) == 3:
                b.set(x, y0 + 1, z, 'dark_oak_fence')
    for (x, z) in ((-4, za - 3), (4, za - 3), (-4, za + 3), (4, za + 3)):
        for y in range(y0 + 1, y0 + 5):
            b.set(x, y, z, log('stripped_dark_oak_log'))
    for x in range(-5, 6):
        for z in range(za - 4, za + 5):
            mid = abs(z - za)
            b.set(x, y0 + 5 + (1 if mid < 2 else 0), z, f'{"black" if (x // 2) % 2 else "red"}_wool')
    b.set(0, y0 + 4, za, 'bell[attachment=ceiling,facing=north,powered=false]')
    D2.flagpole(b, 5, za, 8, 'black', y0 + 1)
    D2.flagpole(b, -5, za, 8, 'red', y0 + 1)


def walkway(b, s, z0, z1, y, width=3):
    """s 쪽 벽에 붙은 나무 발판(폭 width): 바닥 판, 바깥 난간, 아래 받침. 벽면이 들쭉날쭉해도 붙음."""
    cells = []
    for z in range(z0, z1 + 1):
        f = face(b, z, y, s)
        inner = int(math.ceil(f)) - 1                       # 벽 바로 앞 빈칸의 |x|
        while (s * (inner + 1), y, z) not in b.b and inner < 60:   # 벽이 더 안쪽이면 붙을 때까지
            inner += 1
        for k in range(width):
            x = s * (inner - k)
            if (x, y, z) in b.b and name_of(b.b[(x, y, z)]) not in ('dark_oak_planks', 'spruce_planks'):
                continue
            b.set(x, y, z, 'spruce_planks' if (z + k) % 5 else 'dark_oak_planks')
            for yy in range(y + 1, y + 4):
                if (x, yy, z) in b.b and name_of(b.b[(x, yy, z)]) in STRATA:
                    b.b.pop((x, yy, z))                     # 발판 위 머리 공간
            cells.append((x, z, k))
        xo = s * (inner - width)
        b.set(xo, y + 1, z, 'spruce_fence') if (xo, y + 1, z) not in b.b else None
        if z % 5 == 0:                                      # 받침: 바깥 끝 아래 거꾸로 계단 + 벽까지 통나무
            b.set(s * (inner - width + 1), y - 1, z, stairs('spruce', 'east' if s > 0 else 'west', 'top'))
            for k in range(0, width - 1):
                b.set(s * (inner - k), y - 1, z, log('stripped_spruce_log', 'x'))
            b.set(xo, y + 2, z, lantern(False)) if z % 15 == 0 else None
    return cells


def ladder_up(b, s, z, y0, y1):
    """벽면에 붙은 사다리(y0 → y1). 울퉁불퉁한 벽을 따라 지그재그로 꺾이면 오를 수 없어서(11/21 통행 검토)
    가장 튀어나온 벽 면에 맞춘 곧은 한 줄로 세우고, 그보다 들어간 벽 틈은 그 높이 벽 블록으로 메워 뒤를 받친다."""
    inners = {}
    for y in range(y0, y1 + 1):
        f = face(b, z, y, s)
        inner = int(math.ceil(f)) - 1
        while (s * (inner + 1), y, z) not in b.b and inner < 60:
            inner += 1
        inners[y] = inner
    col = min(inners.values())
    for y in range(y0, y1 + 1):
        wall = b.b.get((s * (inners[y] + 1), y, z), 'terracotta')
        for k in range(col + 1, inners[y] + 1):
            b.set(s * k, y, z, wall)
        b.set(s * col, y, z, st('ladder', facing='west' if s > 0 else 'east', waterlogged=False))


def cave_room(b, s, z, y):
    """벽을 판 굴방: 입구 3×3, 굴 6, 방 7×7×5, 잠자리·궤짝·등."""
    f = int(math.ceil(face(b, z, y, s)))
    for d in range(0, 6):
        for w in range(-1, 2):
            for yy in range(y, y + 3):
                b.b.pop((s * (f + d), yy, z + w), None)
    for d in range(6, 13):
        for w in range(-3, 4):
            for yy in range(y, y + 5):
                b.b.pop((s * (f + d), yy, z + w), None)
            b.set(s * (f + d), y - 1, z + w, 'spruce_planks')
    b.set(s * (f + 11), y, z - 2, st('red_bed', facing='south', occupied=False, part='foot'))
    b.set(s * (f + 11), y, z - 3, st('red_bed', facing='south', occupied=False, part='head'))
    b.set(s * (f + 12), y, z + 2, st('chest', facing='west' if s > 0 else 'east', type='single', waterlogged=False))
    b.set(s * (f + 12), y, z + 3, 'barrel[facing=up,open=false]')
    b.set(s * (f + 9), y + 4, z, chain()); b.set(s * (f + 9), y + 3, z, lantern(True))
    for d in (3, 7):
        for w in (-1, 1):
            b.set(s * (f + d), y + 2 + (1 if d == 7 else 0), z + w * (1 if d == 3 else 3), log('stripped_spruce_log'))


def rope_bridge(b, z, y, w=3):
    """양쪽 2층 발판을 잇는 밧줄 다리: 가운데가 처지는 가문비 반블록 + 양쪽 난간, 끝 기둥."""
    xl = -int(math.ceil(face(b, z, y, -1))) + 3
    xr = int(math.ceil(face(b, z, y, 1))) - 3
    L = xr - xl
    sag = max(2, L // 9)
    for x in range(xl, xr + 1):
        t = (x - xl) / L
        dy = sag * (1 - (2 * t - 1) ** 2)
        yy = y - int(round(dy))
        half = (dy - int(dy)) > 0.5
        for dz in range(-(w // 2), w // 2 + 1):
            b.set(x, yy, z + dz, slab('spruce', 'bottom') if not half else 'spruce_planks')
        for dz in (-(w // 2) - 1, w // 2 + 1):
            b.set(x, yy, z + dz, 'spruce_fence' if x % 4 else log('stripped_spruce_log'))
            b.set(x, yy + 1, z + dz, 'spruce_fence' if x % 4 == 0 else 'iron_chain[axis=x,waterlogged=false]')
    for x in (xl, xr):
        for dz in (-(w // 2) - 1, w // 2 + 1):
            for yy in range(y, y + 4):
                b.set(x, yy, z + dz, log('stripped_dark_oak_log'))


def pulley(b, s, z, y):
    """2층 발판에서 내민 들보 + 사슬 + 매달린 통."""
    f = int(math.ceil(face(b, z, y, s))) - 1
    for d in range(0, 6):
        b.set(s * (f - d), y + 3, z, log('stripped_dark_oak_log', 'x'))
    b.set(s * (f - 5), y + 2, z, 'dark_oak_fence')
    for yy in range(y - 6, y + 2):
        b.set(s * (f - 5), yy, z, chain())
    b.set(s * (f - 5), y - 7, z, 'barrel[facing=up,open=false]')
    b.set(s * (f - 4), y + 4, z, 'dark_oak_fence'); b.set(s * (f - 1), y + 4, z, 'dark_oak_fence')


def hideout(seed=31):
    b = Build('도적 협곡 은신처', seed)
    canyon(b)
    arch(b)
    # 발판: 양쪽 두 층
    for s, ranges in ((-1, [(-70, -25), (5, 60)]), (1, [(-60, -30), (0, 55)])):
        for (a, c) in ranges:
            walkway(b, s, a, c, L1)
            walkway(b, s, a + 5, c - 5, L2)
            ladder_up(b, s, a + 3, 0, L1 + 1)
            ladder_up(b, s, c - 8, L1 + 1, L2 + 1)
    for (s, z, y) in ((-1, 30, L1 + 1), (1, 20, L1 + 1), (-1, -50, L2 + 1), (1, -40, L1 + 1), (1, 40, L2 + 1)):
        cave_room(b, s, z, y)
    rope_bridge(b, 15, L2)
    rope_bridge(b, -45, L2)
    pulley(b, 1, 48, L2)
    pulley(b, -1, -60, L2)
    # 바닥 캠프(2차 5종) + 화톳불
    for (fn, x, z, k) in ((D2.c3_palisade_gate, 0, 78, 0), (D2.c2_tent_row, -4, 58, 0), (D2.c4_lookout, 9, 30, 0),
                          (D2.c5_loot, -6, 14, 0), (D2.c1_chief_tent, 0, -40, 0)):
        piece = fn()
        paste(b, piece, x, 0, z, k, replace=True)
    for (x, z) in ((6, 44), (-8, -2), (5, -60), (-6, -72)):
        D2.firepit(b, x, z)
        b.set(x, 0, z, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    rng = b.rng
    for _ in range(140):                                    # 바닥 소품: 마른 덤불·선인장·통·짐
        x, z = rng.randint(-24, 24), rng.randint(Z0 + 4, Z1 - 4)
        if (x, 0, z) in b.b or (x, -1, z) not in b.b or abs(x) > hw_at(b, z) - 2:
            continue
        r = rng.random()
        if r < 0.5:
            b.set(x, 0, z, 'dead_bush')
        elif r < 0.65 and all((x + dx, 0, z + dz) not in b.b for dx in (-1, 0, 1) for dz in (-1, 0, 1)):
            for y in range(rng.randint(1, 3)):
                b.set(x, y, z, 'cactus')
        elif r < 0.85:
            b.set(x, 0, z, rng.choice(['barrel[facing=up,open=false]', 'hay_block[axis=y]', 'barrel[facing=up,open=true]']))
        else:
            b.set(x, 0, z, 'decorated_pot[cracked=true,facing=south,waterlogged=false]')
    # 벽에 걸린 깃발·등
    for z in range(Z0 + 10, Z1 - 10, 22):
        for s in (-1, 1):
            y = 15 + (z // 22) % 3
            f = int(math.ceil(face(b, z, y, s))) - 1
            if (s * (f + 1), y, z) in b.b and (s * f, y, z) not in b.b:
                b.set(s * f, y, z, st('black_wall_banner' if (z // 22) % 2 else 'red_wall_banner', facing='east' if s < 0 else 'west'))
    fl = b.floating()
    for p in fl:
        b.b.pop(p, None)
    print('  외톨이 정리', len(fl))
    b.connect()
    (x0, y0, z0), (x1, y1, z1) = b.bounds()
    b.shift(-(x0 + x1) // 2, -z1)
    return b


DESIGNS = [('des3_c_hideout', '도적 협곡 은신처 3차(벽 발판·굴방·밧줄 다리·아치 망대·도르래 + 2차 캠프 5종)', hideout)]
