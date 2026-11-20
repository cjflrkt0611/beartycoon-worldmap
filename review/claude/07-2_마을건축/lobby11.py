"""로비 11차: 광장 분수 — 이끼 낀 오래된 돌 분수탑(로비마을 랜드마크).

11/20 사용자: "분수만 수정. 1 마을 분위기에 맞는 석재 2 여러 색 말고 녹지에 있는 듯한 느낌 3 자수정류 금지
4 로비마을 랜드마크 5 오래된 느낌 6 모티브는 참고일 뿐 디자인은 새롭게". 크기는 지금(지름 약 69) 그대로.
(앞 시안: 바로크 3단 → 콰트로 피우미 → 콰트로 피우미+판테온, 모두 폐기)

설계
- 재질: 로비마을 집과 같은 회색 석재(석벽돌·이끼 낀/금 간 석벽돌·조각 석벽돌·조약돌·안산암) + 짙은 참나무·초록 식물만.
- 바닥: 풀밭 위 닳은 돌 포장(가운데로 갈수록 촘촘), 생울타리 고리(입구 넷), 꽃 덤불, 둘레 큰 참나무 넷.
- 물받이: 12잎 둥근 물받이(반지름 약 23, 깊이 2), 2단 돌 턱 — 군데군데 깨져 나가고 떨어진 돌이 물속에, 수련, 턱 위 이끼 깔개.
- 분수탑(높이 약 36, 랜드마크):
  ① 팔각 받침 + 네 면 아치 벽감(벽감마다 물을 뱉는 돌 주둥이와 작은 물그릇)
  ② 네 버팀돌이 받친 큰 돌 그릇(반지름 8, 물이 넘쳐 아래로)
  ③ 그 위 기둥 넷의 작은 돌 정자(가운데 매단 등, 밤에 멀리서 보임) + 층층 돌 갓 지붕
  ④ 첨탑과 꼭대기 돌 구슬
- 오래된 느낌: 아래쪽·북쪽일수록 이끼(덩어리로), 금 간 돌, 덩굴이 늘어짐, 틈에서 자란 진달래 덤불, 깨진 턱 조각.
시가지 11차 = 로비 시가지 10차 + 이 분수(광장 안 옛 노점 4·종탑은 분수와 겹쳐 뺌).
"""
import math
from kit2 import Build, st, stairs, slab, lantern, chain, M, disk, ring, name_of
from ruins3 import nz
import lobby5 as L5
import lobby10 as L10
import schemlib as _sl
_sl.COL.update({'moss_block': (89, 109, 45), 'moss_carpet': (89, 109, 45), 'lily_pad': (40, 120, 40),
                'azalea': (100, 130, 50), 'flowering_azalea': (120, 120, 80), 'azalea_leaves': (90, 120, 50),
                'oak_leaves': (60, 110, 40), 'vine': (60, 110, 40), 'short_grass': (90, 140, 60), 'fern': (70, 120, 50)})
WATER = st('water', level=0)
FACES = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}


def stone(b, x, y, z, base_moss=0.0):
    """오래된 돌: 아래·북쪽일수록 이끼, 덩어리로 금 간 돌."""
    n = nz(b, x * 1.0 + y * 0.5, z * 1.0, 6, 90)
    moss = n + base_moss + (0.35 if z < 0 else 0.0) - y * 0.03
    if moss > 0.55:
        return 'mossy_stone_bricks'
    if n < -0.5:
        return 'cracked_stone_bricks'
    return 'stone_bricks'


def stone_c(b, x, y, z):
    n = nz(b, x * 1.0, z * 1.0 + y, 5, 91)
    return 'mossy_cobblestone' if n > 0.25 else 'cobblestone' if n > -0.3 else 'andesite'


def octo(h):
    return [(x, z) for x in range(-h, h + 1) for z in range(-h, h + 1) if abs(x) + abs(z) <= int(h * 1.42)]


def outward(x, z):
    return ('east' if x > 0 else 'west') if abs(x) >= abs(z) else ('south' if z > 0 else 'north')


def fountain_green(seed=234):
    b = Build('로비 광장 분수 11차(이끼 낀 돌 분수탑)', seed)
    rng = b.rng
    RO, RB = 34, 23
    # ---------- 바닥: 풀밭 + 닳은 돌 포장 ----------
    for (x, z) in disk(0, 0, RO):
        d = math.hypot(x, z)
        n = nz(b, x * 1.0, z * 1.0, 5, 92)
        pave = n + (1.0 - d / RO) * 1.2 > 0.35 or d < RB + 6
        if pave:
            s = stone_c(b, x, -1, z) if n > 0.2 else ('stone_bricks' if (x + z) % 5 else 'mossy_stone_bricks')
        else:
            s = 'moss_block' if n < -0.45 else 'grass_block[snowy=false]'
        b.set(x, -2, z, 'dirt'); b.set(x, -1, z, s)
        if not pave:
            r = rng.random()
            if r < 0.22:
                b.set(x, 0, z, 'short_grass')
            elif r < 0.27:
                b.set(x, 0, z, 'fern')
            elif r < 0.30:
                b.set(x, 0, z, rng.choice(['oxeye_daisy', 'azure_bluet', 'lily_of_the_valley', 'cornflower']))
    # ---------- 12잎 물받이 + 2단 깨진 턱 ----------
    def rb(a):
        return RB + 1.6 * math.cos(12 * a)
    for x in range(-RB - 4, RB + 5):
        for z in range(-RB - 4, RB + 5):
            d = math.hypot(x, z); a = math.atan2(z, x); r = rb(a)
            if d <= r - 0.5:
                b.set(x, -3, z, 'stone'); b.set(x, -2, z, WATER); b.set(x, -1, z, WATER)
                b.b.pop((x, 0, z), None)
                if rng.random() < 0.05 and d > 12:
                    b.set(x, 0, z, 'lily_pad')
            elif d <= r + 1.6:
                broken = nz(b, x * 1.0, z * 1.0, 3, 93) > 0.6
                for y in (-3, -2, -1):
                    b.set(x, y, z, stone(b, x, y, z, 0.2))
                b.b.pop((x, 0, z), None)
                if not broken:
                    b.set(x, 0, z, stone(b, x, 0, z, 0.1))
                    b.set(x, 1, z, slab('mossy_stone_brick' if nz(b, x * 1.0, z * 1.0, 4, 94) > 0.2 else 'stone_brick'))
                    if rng.random() < 0.12:
                        b.set(x, 2, z, 'moss_carpet')
                elif rng.random() < 0.5:                     # 깨져 떨어진 돌(물속)
                    ix, iz = int(x * 0.93), int(z * 0.93)
                    b.set(ix, -1, iz, rng.choice(['mossy_cobblestone', 'cracked_stone_bricks', 'cobblestone']))
            elif d <= r + 3.0:                                # 바깥 턱 아래 단
                b.set(x, 0, z, slab('stone_brick') if nz(b, x * 1.0, z * 1.0, 4, 95) < 0.3 else slab('mossy_cobblestone'))
    # ---------- 분수탑 ① 팔각 받침 + 네 아치 벽감 ----------
    for (x, z) in octo(7):
        for y in range(-3, 9):
            b.set(x, y, z, stone(b, x, y, z, 0.15))
    for (x, z) in octo(8):
        if (x, 9, z) not in b.b:
            b.set(x, 9, z, slab('stone_brick'))
    for (x, z) in octo(7):
        b.set(x, 9, z, 'chiseled_stone_bricks' if (abs(x) + abs(z)) % 4 == 0 else 'stone_bricks')
    for f, (dx, dz) in FACES.items():
        sx, sz = (1, 0) if dz else (0, 1)
        for w in range(-2, 3):                                # 아치 벽감(깊이 2, 높이 7, 둥근 머리)
            for y in range(0, 7):
                if (y >= 5 and abs(w) == 2) or (y == 6 and abs(w) >= 1):
                    continue
                for dd in (6, 7, 8):
                    b.b.pop((dx * dd + sx * w, y, dz * dd + sz * w), None)
        for w in (-3, 3):                                     # 벽감 양옆 붙임기둥
            for y in range(0, 8):
                b.set(dx * 8 + sx * w, y, dz * 8 + sz * w, 'stone_brick_wall' if 0 < y < 7 else 'chiseled_stone_bricks')
        b.set(dx * 5, 4, dz * 5, stairs('stone_brick', OPP[f], 'top'))   # 물 뱉는 돌 주둥이
        b.set(dx * 6, 4, dz * 6, WATER)
        for w in range(-1, 2):                                # 받는 작은 물그릇
            b.set(dx * 7 + sx * w, 0, dz * 7 + sz * w, 'water_cauldron[level=3]' if w == 0 else 'cauldron')
    # ---------- ② 네 버팀돌이 받친 큰 돌 그릇 ----------
    for y in range(9, 21):                                    # 가운데 기둥
        for (x, z) in disk(0, 0, 2 if y < 16 else 1):
            b.set(x, y, z, stone(b, x, y, z))
    for (dx, dz) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):     # 버팀돌(바깥으로 휘어 올라감)
        for k in range(0, 6):
            x, z = dx * (3 + k // 2), dz * (3 + k // 2)
            b.set(x, 10 + k, z, stone(b, x, 10 + k, z))
    yb = 16
    for (x, z) in disk(0, 0, 8):
        d = math.hypot(x, z)
        if d > 7.4:
            b.set(x, yb, z, stone(b, x, yb, z)); b.set(x, yb + 1, z, slab('mossy_stone_brick' if (x + z) % 3 == 0 else 'stone_brick'))
            b.set(x, yb - 1, z, stairs('stone_brick', OPP[outward(x, z)], 'top'))
        elif d > 2.4:
            b.set(x, yb - 1, z, stone(b, x, yb - 1, z))
            b.set(x, yb, z, WATER)
    for (x, z) in ((8, 0), (-8, 0), (0, 8), (0, -8)):        # 넘친 물이 떨어지는 자리 4
        b.set(x, yb + 1, z, WATER)
    # ---------- ③ 기둥 넷의 작은 돌 정자 + 매단 등 + 층층 돌 갓 지붕 ----------
    yg = 21
    for (x, z) in octo(3):
        b.set(x, yg - 1, z, 'chiseled_stone_bricks' if (x, z) == (0, 0) else 'stone_bricks')
    for (x, z) in ((2, 2), (2, -2), (-2, 2), (-2, -2)):
        for y in range(yg, yg + 5):
            b.set(x, y, z, 'stone_brick_wall' if 0 < y - yg < 4 else 'chiseled_stone_bricks')
    for k, r in enumerate((4, 3, 2, 1)):
        y = yg + 5 + k
        for (x, z) in octo(r):
            edge = abs(x) + abs(z) >= int(r * 1.42) or max(abs(x), abs(z)) == r
            b.set(x, y, z, stairs('stone_brick', OPP[outward(x, z)]) if edge and r > 1 else stone(b, x, y, z))
    b.set(0, yg + 4, 0, chain()); b.set(0, yg + 3, 0, chain()); b.set(0, yg + 2, 0, lantern(True))
    # ---------- ④ 첨탑 + 돌 구슬 ----------
    for y in range(yg + 9, yg + 13):
        b.set(0, y, 0, 'stone_brick_wall' if y < yg + 12 else 'chiseled_stone_bricks')
    for (dx, dy, dz) in ((1, 13, 0), (-1, 13, 0), (0, 13, 1), (0, 13, -1), (0, 14, 0), (0, 13, 0)):
        b.set(dx, yg + dy, dz, 'polished_andesite')
    # ---------- 오래된 느낌: 덩굴·이끼 깔개·틈의 진달래 ----------
    for (x, y, z), s in list(b.b.items()):
        if y < 2 or name_of(s) not in ('stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks'):
            continue
        for f, (dx, dz) in FACES.items():
            o = (x + dx, y, z + dz)
            if o in b.b or rng.random() > 0.05:
                continue
            props = {d: (d == OPP[f]) for d in FACES}
            for k in range(0, rng.randint(2, 6)):
                q = (o[0], y - k, o[2])
                back = b.b.get((x, y - k, z), '')
                if q in b.b or y - k < 1 or not back or name_of(back).endswith(('_stairs', '_slab', '_wall')):   # 꽉 찬 돌 벽이 뒤에 있는 칸까지만
                    break
                b.b[q] = st('vine', up=False, **props)
    for (x, y, z), s in list(b.b.items()):
        if name_of(s) == 'mossy_stone_bricks' and (x, y + 1, z) not in b.b and rng.random() < 0.25:
            b.set(x, y + 1, z, 'moss_carpet' if rng.random() < 0.7 else rng.choice(['azalea', 'flowering_azalea']))
    # ---------- 둘레: 생울타리 고리(입구 넷) + 큰 참나무 넷 + 돌 등 + 돌 의자 ----------
    for (x, z) in ring(0, 0, 31):
        a = math.degrees(math.atan2(z, x)) % 90
        if 35 < a < 55 or a < 7 or a > 83:                    # 입구(동서남북) + 나무 자리
            continue
        b.set(x, 0, z, 'oak_leaves[distance=1,persistent=true,waterlogged=false]')
        if nz(b, x * 1.0, z * 1.0, 4, 96) > 0.2:
            b.set(x, 1, z, 'azalea_leaves[distance=1,persistent=true,waterlogged=false]')
    for i in range(4):                                        # 큰 참나무 넷(대각선)
        a = i * math.pi / 2 + math.pi / 4
        tx, tz = int(round(31 * math.cos(a))), int(round(31 * math.sin(a)))
        H = 9 + i % 2
        for y in range(0, H):
            b.set(tx, y, tz, 'oak_log[axis=y]')
        for dy in range(-3, 3):
            r = 4 if dy < 1 else 2
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if dx * dx + dz * dz <= r * r + 1 and (tx + dx, H + dy, tz + dz) not in b.b and rng.random() < 0.9:
                        b.set(tx + dx, H + dy, tz + dz, 'oak_leaves[distance=1,persistent=true,waterlogged=false]')
    for i in range(4):                                        # 입구 양옆 돌 등
        a = i * math.pi / 2
        for side in (-1, 1):
            ax = a + side * 0.13
            x, z = int(round(31 * math.cos(ax))), int(round(31 * math.sin(ax)))
            for y in range(0, 3):
                b.set(x, y, z, 'mossy_cobblestone_wall' if y else 'stone_bricks')
            b.set(x, 3, z, lantern(False))
    for i in range(8):                                        # 돌 의자(물받이 바깥, 분수를 봄)
        a = i * math.pi / 4 + math.pi / 8
        bx, bz = int(round(28 * math.cos(a))), int(round(28 * math.sin(a)))
        f = OPP[outward(bx, bz)]
        for w in (-1, 0, 1):
            q = (bx + (w if abs(bz) > abs(bx) else 0), bz + (w if abs(bx) >= abs(bz) else 0))
            b.set(q[0], 0, q[1], stairs('stone_brick', OPP[f]))
    b.connect()
    return b


def town11(seed=506, HALF=128):
    import rules
    olds = (L5.fountain, L5.l20_market, L5.l11_belltower)
    empty = lambda *a, **k: Build('_', 0)
    L5.fountain, L5.l20_market, L5.l11_belltower = fountain_green, empty, empty
    op = rules.per_building_chimneys(L5)                  # 11/20: 시가지에 놓이는 건물마다 굴뚝 0–1개
    try:
        b = L10.town10(seed, HALF)
    finally:
        L5.fountain, L5.l20_market, L5.l11_belltower = olds
        L5.paste = op
    b.name = '로비 시가지 11차(이끼 낀 돌 분수탑)'
    return b


DESIGNS = [
    ('lob11_fountain', '로비 광장 분수 11차(이끼 낀 오래된 돌 분수탑, 랜드마크)', fountain_green),
    ('lob11_town', '로비 시가지 11차(10차 + 돌 분수탑, 광장 노점·종탑 뺌)', town11),
]
