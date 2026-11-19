"""몬스터 야영지 4차(11/19 사용자 "몬스터 야영지도 자연스럽게 수정하자").

지금까지(ruins4·ruins5)의 부자연스러운 점과 고친 것
- 목책이 컴퍼스로 그린 원 → 둥글되 들쭉날쭉한 곡선, 말뚝 높이 제각각, 군데군데 빈틈·쓰러진 말뚝(나무·해골 거점).
  망루 거점은 안쪽 걷는 통로와 맞물려 선은 그대로, 높이 들쭉날쭉·쓰러진 말뚝만.
- 맨 평지 → 풀밭 + 모닥불·입구 쪽 밟힌 흙과 길, 풀·고사리·덤불, 이끼 낀 바위 무리, 쓰러진 통나무, 입구 둘레 뼈.
- 나무 거점: 공 모양 수관(막대사탕) → 가지 끝 여러 잎 덩어리(가장자리 노이즈) + 늘어진 잎.
- 해골 거점: 블록마다 점박이 섞임 → 뼈 바탕 + 방해석 얼룩 덩어리 + 윗면 이끼, 밑동을 흙 둔덕에 반쯤 묻음.
"""
import math
from kit2 import st, stairs, slab, log, name_of, FULL
import ruins3, ruins4, ruins5
from ruins3 import nz, SKULL, LEAF
from ruins8 import blob_leaves
from leakcheck import repair_half_gaps
import schemlib as _sl
_sl.COL.update({'dirt_path': (148, 122, 65), 'coarse_dirt': (119, 85, 59), 'moss_block': (89, 109, 45), 'short_grass': (90, 140, 60),
                'fern': (70, 120, 50), 'azalea': (100, 130, 50), 'rooted_dirt': (144, 104, 76), 'bone_block': (229, 225, 207)})

_ctx = {}


def natural_spikes(b, pts, h=4, keep_line=False):
    """원 위 점들 → 들쭉날쭉한 목책. keep_line=True면 자리는 그대로 두고 높이·빈틈·쓰러짐만."""
    rng = b.rng
    cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
    R = sum(math.hypot(p[0] - cx, p[1] - cz) for p in pts) / len(pts)
    angs = sorted(math.atan2(p[1] - cz, p[0] - cx) for p in pts)
    gaps = [(angs[(i + 1) % len(angs)] - angs[i]) % (2 * math.pi) for i in range(len(angs))]
    gi = max(range(len(gaps)), key=lambda i: gaps[i])
    g0, g1 = angs[gi], angs[(gi + 1) % len(angs)]                  # 문 자리(가장 큰 빈 각)
    _ctx['camp'] = (cx, cz, R, (g0 + ((g1 - g0) % (2 * math.pi)) / 2))
    ph = [rng.uniform(0, 6.28) for _ in range(3)]
    if keep_line:
        cells = list(pts)
    else:
        cells = []
        n = int(2 * math.pi * R * 1.6)
        for i in range(n):
            a = g1 + ((g0 - g1) % (2 * math.pi)) * i / n
            r = R * (1 + 0.07 * math.sin(2 * a + ph[0]) + 0.04 * math.sin(3 * a + ph[1])) + 1.5 * nz(b, math.cos(a) * 9, math.sin(a) * 9, 4, 50)
            q = (int(round(cx + math.cos(a) * r)), int(round(cz + math.sin(a) * r)))
            if not cells or cells[-1] != q:
                cells.append(q)
    fallen = 0
    for i, (x, z) in enumerate(cells):
        gapn = nz(b, x * 1.0, z * 1.0, 5, 51)
        if gapn > 0.62:                                            # 무너진 자리: 빈틈 + 가끔 쓰러진 말뚝
            if fallen < 6 and rng.random() < 0.25:
                a = math.atan2(z - cz, x - cx)
                ox, oz = (1 if math.cos(a) > 0 else -1, 0) if abs(math.cos(a)) > abs(math.sin(a)) else (0, 1 if math.sin(a) > 0 else -1)
                for k in range(1, h):
                    b.set(x + ox * k, 0, z + oz * k, log('stripped_spruce_log', 'x' if ox else 'z'))
                fallen += 1
            continue
        hh = h + rng.choice((-1, 0, 0, 1)) + (1 if i % 7 == 0 else 0)
        for y in range(0, hh):
            b.set(x, y, z, log('stripped_spruce_log'))
        b.set(x, hh, z, 'spruce_fence')
        if rng.random() < 0.08:
            b.set(x, hh + 1, z, SKULL)
        if i % 9 == 4 and not keep_line:                           # 안쪽 버팀목
            a = math.atan2(z - cz, x - cx)
            ix, iz = int(round(x - math.cos(a) * 1.4)), int(round(z - math.sin(a) * 1.4))
            if (ix, 0, iz) not in b.b:
                b.set(ix, 0, iz, log('stripped_spruce_log'))
                b.set(ix, 1, iz, 'spruce_fence')


def skull_material(b, R=22, cy=20):
    """해골 바위: 점박이 → 뼈 바탕 + 방해석 얼룩 덩어리 + 윗면 이끼 + 아래 흙 둔덕."""
    SKM = {'bone_block', 'calcite', 'smooth_stone', 'diorite', 'mossy_cobblestone'}
    for (x, y, z), s in list(b.b.items()):
        if name_of(s) not in SKM or math.hypot(x, (y - cy) * 1.0, z * 0.85) > R + 8:
            continue
        n = nz(b, x * 1.0 + y * 0.4, z * 1.0 - y * 0.3, 7, 52)
        up = (x, y + 1, z) not in b.b
        if up and nz(b, x * 1.0, z * 1.0, 5, 53) > 0.42 and y > 4:
            b.set(x, y, z, 'moss_block')
        elif n > 0.38:
            b.set(x, y, z, 'calcite')
        elif n < -0.55:
            b.set(x, y, z, 'smooth_stone')
        else:
            b.set(x, y, z, 'bone_block[axis=y]')
    # 밑동 흙 둔덕: 해골 껍질 바깥 아랫부분에 바짝 붙여 7칸까지 묻고, 바깥으로 갈수록 낮아짐(입 앞은 비움)
    for x in range(-R - 10, R + 11):
        for z in range(-R - 10, R + 14):
            d = math.hypot(x / (R + 1.0), z / (R + 5.0))
            if d > 1.4 or (abs(x) <= 13 and z > R - 9):
                continue
            hmax = 7 if d <= 1.0 else int(round(7 * (1 - (d - 1.0) / 0.4)))
            hmax += int(round(nz(b, x * 1.0, z * 1.0, 6, 54)))
            for y in range(0, max(0, hmax)):
                e = (x / R) ** 2 + ((y - cy) / (R * 0.95)) ** 2 + (z / (R + 4)) ** 2
                if e < 1.0 or (x, y, z) in b.b:
                    continue
                top_ = y == hmax - 1 or (x, y + 1, z) in b.b
                b.set(x, y, z, 'grass_block[snowy=false]' if top_ else 'dirt')


def tree_canopies(b, trees):
    """공 모양 수관 → 가지 끝 여러 잎 덩어리 + 늘어진 잎."""
    rng = b.rng
    leafset = {'oak_leaves'}
    for (cx, cz, H, R) in trees:
        for (x, y, z) in [k for k, s in b.b.items() if name_of(s) in leafset and abs(k[0] - cx) <= R + 1
                          and abs(k[2] - cz) <= R + 1 and H - 5 <= k[1] <= H + 7]:
            b.b.pop((x, y, z))
        blob_leaves(b, cx, H + 2, cz, R * 0.55)
        for k in range(6):
            a = k * math.pi / 3 + rng.uniform(-0.3, 0.3)
            d = R * rng.uniform(0.45, 0.7)
            bx, bz = cx + math.cos(a) * d, cz + math.sin(a) * d
            by = H - 1 + rng.randint(-2, 3)
            for i in range(1, int(d)):                             # 가지
                px, pz = int(round(cx + math.cos(a) * i)), int(round(cz + math.sin(a) * i))
                b.set(px, H - 4 + i // 2, pz, log('oak_log', 'x' if abs(math.cos(a)) > 0.7 else 'z'))
            blob_leaves(b, bx, by, bz, R * rng.uniform(0.38, 0.5))
        under = [(x, y, z) for (x, y, z), s in b.b.items() if name_of(s) == 'oak_leaves' and abs(x - cx) <= R + 4
                 and abs(z - cz) <= R + 4 and (x, y - 1, z) not in b.b]
        rng.shuffle(under)
        for (x, y, z) in under[:R * 4]:
            for k in range(1, rng.randint(2, 5)):
                if (x, y - k, z) in b.b:
                    break
                b.set(x, y - k, z, LEAF('oak'))


def ground(b, cx, cz, R, gate_a):
    """둘레 풀밭 + 밟힌 흙·길 + 풀·고사리·덤불 + 이끼 바위 + 쓰러진 통나무 + 입구 뼈."""
    rng = b.rng
    gx, gz = cx + math.cos(gate_a) * (R + 4), cz + math.sin(gate_a) * (R + 4)
    for x in range(int(cx - R - 10), int(cx + R + 11)):
        for z in range(int(cz - R - 10), int(cz + R + 11)):
            d = math.hypot(x - cx, z - cz)
            if d > R + 9 + 2 * nz(b, x * 1.0, z * 1.0, 8, 55):
                continue
            if (x, -1, z) in b.b:
                continue
            # 문 → 가운데 길까지의 거리
            t = max(0.0, min(1.0, ((x - gx) * (cx - gx) + (z - gz) * (cz - gz)) / max(1, (cx - gx) ** 2 + (cz - gz) ** 2)))
            dp = math.hypot(x - (gx + (cx - gx) * t), z - (gz + (cz - gz) * t))
            n = nz(b, x * 1.0, z * 1.0, 6, 56)
            if dp < 2.2 + n:
                s = 'dirt_path'
            elif d < R * 0.45 + 3 * n:
                s = 'coarse_dirt' if n > -0.2 else 'dirt'
            elif n > 0.55:
                s = 'coarse_dirt'
            else:
                s = 'grass_block[snowy=false]'
            b.set(x, -1, z, s); b.set(x, -2, z, 'dirt')
            if s.startswith('grass') and (x, 0, z) not in b.b:
                r = rng.random()
                if r < 0.10:
                    b.set(x, 0, z, 'short_grass')
                elif r < 0.13:
                    b.set(x, 0, z, 'fern')
                elif r < 0.137:
                    b.set(x, 0, z, 'azalea')
                elif r < 0.143:
                    b.set(x, 0, z, rng.choice(['poppy', 'dandelion', 'cornflower']))
    for _ in range(7):                                             # 이끼 낀 바위 무리
        a = rng.uniform(0, 6.28); r = rng.uniform(R * 0.6, R + 6)
        bx, bz = int(cx + math.cos(a) * r), int(cz + math.sin(a) * r)
        if abs(((a - gate_a + math.pi) % (2 * math.pi)) - math.pi) < 0.35:
            continue
        for _k in range(rng.randint(4, 9)):
            x, z = bx + rng.randint(-2, 2), bz + rng.randint(-2, 2)
            y = 0
            while (x, y, z) in b.b and y < 2:
                y += 1
            if y < 2 and (x, y - 1, z) in b.b:
                b.set(x, y, z, rng.choice(['mossy_cobblestone', 'cobblestone', 'andesite', 'mossy_cobblestone', 'stone']))
    for _ in range(3):                                             # 쓰러진 통나무
        a = rng.uniform(0, 6.28); r = rng.uniform(R * 0.7, R + 5)
        x0, z0 = int(cx + math.cos(a) * r), int(cz + math.sin(a) * r)
        ax = rng.random() < 0.5
        L = rng.randint(4, 7)
        if all((x0 + (k if ax else 0), 0, z0 + (0 if ax else k)) not in b.b for k in range(L)):
            for k in range(L):
                b.set(x0 + (k if ax else 0), 0, z0 + (0 if ax else k), log('oak_log', 'x' if ax else 'z'))
            b.set(x0 + (1 if ax else 0), 1, z0 + (0 if ax else 1), 'moss_carpet')
    for _ in range(14):                                            # 입구 둘레 뼈·해골
        x, z = int(gx + rng.uniform(-6, 6)), int(gz + rng.uniform(-6, 6))
        if (x, 0, z) not in b.b and (x, -1, z) in b.b:
            b.set(x, 0, z, rng.choice(['bone_block[axis=x]', 'bone_block[axis=z]', SKULL, slab('mossy_cobblestone')]))


def _wrap(fn, kind):
    def g(*a, **k):
        _ctx.clear()
        olds = (ruins4.spikes, ruins4.done, ruins3.done)
        keep = kind == 'tower'
        ruins4.spikes = lambda b, pts, h=4: natural_spikes(b, pts, h, keep_line=keep)

        def fin(b):
            if kind == 'tree':
                tree_canopies(b, ((0, 0, 44, 15), (40, 10, 30, 9), (-34, 14, 28, 8)))
            if kind == 'skull':
                skull_material(b)
            if 'camp' in _ctx:
                cx, cz, R, ga = _ctx['camp']
                ground(b, cx, cz, R, ga)
            repair_half_gaps(b)
            return olds[2](b)
        if kind == 'tower':
            ruins3.done = fin
        else:
            ruins4.done = fin
        try:
            return fn(*a, **k)
        finally:
            ruins4.spikes, ruins4.done, ruins3.done = olds
    return g


DESIGNS = [
    ('camp4_tree', '몬스터 야영지 1. 나무 거점 4차(자연스러운 수관·목책·바닥)', _wrap(ruins4.camp_tree, 'tree')),
    ('camp4_skull', '몬스터 야영지 2. 해골 거점 4차(뼈·이끼 얼룩, 흙 둔덕, 자연스러운 목책)', _wrap(ruins4.camp_skull, 'skull')),
    ('camp4_tower', '몬스터 야영지 3. 망루 거점 4차(들쭉날쭉 목책·쓰러진 말뚝·자연 바닥)', _wrap(ruins5.camp_tower, 'tower')),
]
