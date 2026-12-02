"""평야 성터 13차 — S4 '허물어진 본성' 0.5배(12/02 사용자: S4 선택, "크기가 너무 커", 권장안 0.5배 + 지형 따라 앉히기).

크기 약 250×190(9차 493×373의 0.5배). 평평한 바닥(y=-1 땅) 기준으로 만들고, 설치는 `CLI작업장/Source/13-2_성터앉히기.py`가
칸마다 실제 땅 높이에 맞춰 얹는다(본성 둘레만 평평한 받침).
- 바깥 성벽: 굽은 타원(반지름 동서 118·남북 88) 돌 성벽, 땅 위 1–4칸 밑동(드물게 5–7 토막), 탑 9개 밑동, 남쪽 정문 문탑 밑동 2.
- 해자: 성벽 안쪽 둘레 굽은 물길(폭 5–9, 깊이 1–3) — 지형 따라 앉힐 때 땅을 파서 넣음.
- 본성(북동 치우침): 36×32 큰 본성(4층, 높이 34) + 모서리 탑 4. 남북으로 들쭉날쭉 갈라 **서쪽 반만 높게**, 동쪽 반은 2–5칸 밑동,
  무너진 동쪽 반 덩어리가 동쪽 땅에 기울어 누움. 높게 남은 반쪽 안에는 층 바닥 조각·창 구멍. 가는 기둥·막대만 혼자 선 것은 없앰.
- 안뜰: 본성 둘레 안쪽 성벽 밑동, 큰 건물 기초 6, 성당 기초 1. 아랫마을: 집터 기초선 24.
- 길: 정문 → 본성 앞(자갈·거친 흙·포장 조각). 길 위(±3)엔 잔해·나무 없음. 나무 없음.
원점 = 성터 가운데 땅 위.
"""
import math
from kit2 import Build, st, stairs, slab  # noqa: F401

STONE = {'stone_bricks': 4, 'mossy_stone_bricks': 2, 'cracked_stone_bricks': 2, 'cobblestone': 1, 'andesite': 1}
RUB = ['cobblestone', 'mossy_cobblestone', 'cracked_stone_bricks', 'mossy_stone_bricks',
       'stone_brick_slab[type=bottom,waterlogged=false]', 'cobblestone_slab[type=bottom,waterlogged=false]']
GRASS = 'grass_block[snowy=false]'
RX, RZ = 118, 88
KX, KZ, KW, KL, KH = 38, -24, 18, 16, 34        # 본성 가운데·반폭·반길이·높이


def nz(x, z, s, k=0):
    return 0.5 + 0.25 * math.sin(x / s * 1.9 + z / s * 0.7 + k) + 0.25 * math.sin(x / s * 0.8 - z / s * 1.5 + 2 * k)


def blob(x, z, rx, rz, k=0):
    a = math.atan2(z / rz, x / rx)
    rr = 1 + 0.07 * math.sin(3 * a + k) + 0.05 * math.sin(5 * a + 2 * k)
    return math.hypot(x / rx, z / rz) / rr


def ruins_s4_half(seed=1302):
    b = Build('평야 성터 13차', seed)
    B = b.b
    rng = b.rng
    pick = lambda: b.pick(STONE)
    road = set()
    # 길: 정문(남) → 본성 앞
    gx, gz = -10, RZ
    pts = []
    for t in range(0, 101):
        u = t / 100
        x = gx + (KX - 6 - gx) * u + 14 * math.sin(u * math.pi)
        z = gz + (KZ + KL + 8 - gz) * u
        pts.append((round(x), round(z)))
    for (x, z) in pts:
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if dx * dx + dz * dz <= 10:
                    road.add((x + dx, z + dz))
    # 바깥 성벽(밑동) + 탑
    def low_cap(x, z, k=0):
        r = nz(x, z, 9, k)
        c = 1 + int(3.5 * r * r)
        if nz(x, z, 4, k + 3) > 0.92:
            c = 5 + int(2 * nz(x, z, 2, k + 5))
        return c
    for x in range(-RX - 6, RX + 7):
        for z in range(-RZ - 6, RZ + 7):
            d = blob(x, z, RX, RZ)
            if 0.975 <= d <= 1.0 and (x, z) not in road:
                for y in range(0, low_cap(x, z)):
                    B[(x, y, z)] = pick()
    for k in range(9):
        a = 2 * math.pi * k / 9 + 0.3
        tx, tz = round(RX * math.cos(a) * 0.985), round(RZ * math.sin(a) * 0.985)
        if math.hypot(tx - gx, tz - gz) < 20:
            continue
        r = rng.choice((5, 6, 7))
        for x in range(tx - r, tx + r + 1):
            for z in range(tz - r, tz + r + 1):
                if r - 1.6 <= math.hypot(x - tx, z - tz) <= r + 0.4:
                    for y in range(0, low_cap(x, z, k) + 1):
                        B[(x, y, z)] = pick()
    for sx in (-9, 9):                                                    # 정문 문탑 밑동
        tx, tz = gx + sx, gz - 2
        for x in range(tx - 5, tx + 6):
            for z in range(tz - 5, tz + 6):
                if 3.4 <= math.hypot(x - tx, z - tz) <= 5.3:
                    for y in range(0, 3 + int(4 * nz(x, z, 2, sx))):
                        B[(x, y, z)] = pick()
    # 해자(성벽 안쪽 굽은 물길): 땅을 파고 물(설치 스크립트가 공기·물까지 씀)
    water = set()
    for x in range(-RX, RX + 1):
        for z in range(-RZ, RZ + 1):
            d = blob(x, z, RX, RZ) * min(RX, RZ)
            mid = min(RX, RZ) - 12 + 3 * (nz(x, z, 30) - 0.5)
            half = 2.5 + 2.0 * nz(x, z, 18, 4)
            if abs(d - mid) <= half and (x, z) not in road:
                dep = 1 + int(2 * (1 - abs(d - mid) / half))
                for y in range(-dep, 0):
                    B[(x, y, z)] = 'water[level=0]'
                B[(x, -dep - 1, z)] = rng.choice(['mud', 'mud', 'gravel', 'clay'])
                water.add((x, z))
    for (x, z) in road:                                                  # 해자 위 다리(돌)
        if (x, z) in water:
            for y in range(-3, 0):
                B[(x, y, z)] = 'stone_bricks'
    # 안쪽 성벽 밑동(본성 둘레, 반지름 50×40)
    IX, IZ, IRX, IRZ = KX - 4, KZ + 4, 48, 37
    for x in range(IX - IRX - 3, IX + IRX + 4):
        for z in range(IZ - IRZ - 3, IZ + IRZ + 4):
            if 0.97 <= blob(x - IX, z - IZ, IRX, IRZ, 2) <= 1.0 and (x, z) not in road:
                for y in range(0, low_cap(x, z, 7) + 1):
                    B[(x, y, z)] = pick()
    # 본성 36×32: 서쪽 반 높게(층·창 구멍), 동쪽 반 밑동
    x0, x1, z0, z1 = KX - KW, KX + KW, KZ - KL, KZ + KL
    corners = [(x0, z0), (x1, z0), (x0, z1), (x1, z1)]
    for x in range(x0 - 4, x1 + 5):
        for z in range(z0 - 4, z1 + 5):
            on_wall = x in (x0, x0 + 1, x1 - 1, x1) or z in (z0, z0 + 1, z1 - 1, z1)
            in_body = x0 <= x <= x1 and z0 <= z <= z1
            tower = any(math.hypot(x - cx, z - cz) <= 4.6 for cx, cz in corners)
            if not ((on_wall and in_body) or tower):
                continue
            split = KX - 1 + 4 * math.sin(z * 0.27) + 2 * math.sin(z * 0.71)
            if x <= split:
                h = KH + (8 if tower else 0) - int(6 * max(0, nz(x, z, 3, 9) - 0.75) * 4)
            else:
                h = 2 + int(3 * nz(x, z, 3, 2))
            for y in range(0, h):
                jit = (x * 31 + z * 17) // 5 % 3
                hole = (not tower) and x <= split and ((y + jit) % 8) in (4, 5) and ((x + z) % 5 == 0) and y > 2 and nz(x, z, 2, 21) > 0.35
                if not hole:
                    B[(x, y, z)] = rng.choice(['stone_bricks', 'stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks', 'polished_andesite'])
    for fy in (8, 16, 24):                                                # 높게 남은 반쪽 안 층 바닥 조각
        for x in range(x0 + 2, round(KX - 4)):
            for z in range(z0 + 2, z1 - 1):
                if nz(x, z, 4, fy) > 0.62 and (x - x0 < 6 or z - z0 < 5 or z1 - z < 5):
                    B[(x, fy, z)] = 'spruce_planks' if (x + z) % 7 else 'dark_oak_planks'
    for z in range(z0 + 3, z1 - 2):                                       # 정문(남벽) 구멍
        pass
    for dx in (-2, -1, 0, 1, 2):
        for y in range(0, 5):
            B.pop((KX - 10 + dx, y, z1), None); B.pop((KX - 10 + dx, y, z1 - 1), None)
    # 무너진 동쪽 반 덩어리(기울어 누운 벽 조각 + 흩어진 돌, 빈틈 있게)
    for k in range(-10, 11):
        for t in range(28):
            x, z = x1 + 5 + t, KZ + k + t // 7
            r = nz(x, z, 3, 11)
            if r < 0.33 or (abs(k) > 7 and r < 0.6):
                continue
            hh = int((7 - t / 4) * r - abs(k) * 0.25)
            for y in range(0, max(0, hh)):
                B[(x, y, z)] = rng.choice(['stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks', 'cobblestone', 'mossy_cobblestone'])
    # 안뜰 건물 기초 6 + 성당 기초
    used = [(x0 - 8, z0 - 8, x1 + 36, z1 + 8)]
    n = 0
    for _ in range(400):
        if n >= 6:
            break
        w, l = rng.randint(12, 20), rng.randint(10, 16)
        cx, cz = rng.randint(IX - IRX + 6, IX + IRX - w - 6), rng.randint(IZ - IRZ + 6, IZ + IRZ - l - 6)
        box = (cx - 3, cz - 3, cx + w + 3, cz + l + 3)
        if any((x, z) in road for x in range(cx, cx + w + 1) for z in range(cz, cz + l + 1)):
            continue
        if blob(cx - IX, cz - IZ, IRX, IRZ, 2) > 0.85 or blob(cx + w - IX, cz + l - IZ, IRX, IRZ, 2) > 0.85:
            continue
        if not all(box[2] < u[0] or u[2] < box[0] or box[3] < u[1] or u[3] < box[1] for u in used):
            continue
        used.append(box); n += 1
        for x in range(cx, cx + w + 1):
            for z in range(cz, cz + l + 1):
                if (x in (cx, cx + w) or z in (cz, cz + l)) and rng.random() < 0.9:
                    for y in range(0, rng.choice((1, 1, 2, 3))):
                        B[(x, y, z)] = pick()
    CX, CZ = -55, -30                                                     # 성당 기초(본당 + 반원 제단부)
    for x in range(CX - 7, CX + 8):
        for z in range(CZ - 22, CZ + 23):
            if x in (CX - 7, CX + 7) or z == CZ + 22:
                if rng.random() < 0.9 and not (z == CZ + 22 and abs(x - CX) <= 2):
                    for y in range(0, rng.choice((1, 2))):
                        B[(x, y, z)] = pick()
    for a in range(0, 181, 6):
        x, z = CX + round(7 * math.cos(math.radians(a))), CZ - 22 - round(7 * math.sin(math.radians(a)))
        B[(x, 0, z)] = pick()
    for z in range(CZ - 16, CZ + 20, 6):
        for x in (CX - 3, CX + 3):
            for y in range(0, rng.choice((1, 2, 3))):
                B[(x, y, z)] = 'stone_bricks'
    # 아랫마을 집터 24
    n = 0
    for _ in range(3000):
        if n >= 24:
            break
        w, l = rng.randint(6, 11), rng.randint(5, 9)
        x, z = rng.randint(-RX + 18, RX - 18 - w), rng.randint(-RZ + 18, RZ - 18 - l)
        if blob(x, z, RX, RZ) > 0.82 or blob(x - IX, z - IZ, IRX, IRZ, 2) < 1.12 or abs(x - CX) < 16 and abs(z - CZ) < 32:
            continue
        cells = [(xx, zz) for xx in range(x, x + w + 1) for zz in range(z, z + l + 1)]
        if any(c in road or c in water for c in cells):
            continue
        if any((xx, 0, zz) in B for xx in range(x - 3, x + w + 4, 2) for zz in range(z - 3, z + l + 4, 2)):
            continue
        n += 1
        for (xx, zz) in cells:
            if (xx in (x, x + w) or zz in (z, z + l)) and rng.random() < 0.85:
                for y in range(0, rng.choice((1, 1, 2))):
                    B[(xx, y, zz)] = pick()
    # 가는 기둥·막대만 혼자 선 칸 걷기(높이 6↑에서 옆에 붙은 돌이 하나 이하)
    for _ in range(4):
        thin = [p for p in B if p[1] >= 3 and 'water' not in B[p] and
                sum((p[0] + dx, p[1], p[2] + dz) in B for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))) <= 1
                and not (x0 - 5 <= p[0] <= x1 + 5 and z0 - 5 <= p[2] <= z1 + 5 and any(math.hypot(p[0] - cx, p[2] - cz) <= 5 for cx, cz in corners))]
        for p in thin:
            del B[p]
    # 잔해: 성벽·본성 발치, 풀밭 위에만(길·해자 밖)
    stones = [p for p, v in B.items() if p[1] == 0 and 'water' not in v]
    for (x, y, z) in stones[::6]:
        a = rng.uniform(0, 6.283); d = rng.uniform(1.5, 6.5)
        px, pz = round(x + d * math.cos(a)), round(z + d * math.sin(a))
        if (px, pz) in road or (px, pz) in water or (px, 0, pz) in B:
            continue
        B[(px, 0, pz)] = rng.choice(RUB)
    # 길 면(땅 윗면 y=-1)
    for (x, z) in road:
        if (x, z) not in water:
            B[(x, -1, z)] = rng.choice(['gravel', 'coarse_dirt', 'coarse_dirt', 'stone_bricks', 'mossy_stone_bricks'])
            for y in range(0, 8):
                B.pop((x, y, z), None)
    # 해자 둘레 2칸 안 돌·잔해는 걷기(물 위·물가에 성벽이 서지 않게)
    near = {(x + dx, z + dz) for (x, z) in water for dx in range(-2, 3) for dz in range(-2, 3)}
    for p in [p for p, v in B.items() if p[1] >= 0 and (p[0], p[2]) in near and 'water' not in v]:
        del B[p]
    # 이끼 카펫 조금
    for (x, y, z), v in list(B.items()):
        if y >= 0 and 'brick' in v and (x, y + 1, z) not in B and rng.random() < 0.1:
            B[(x, y + 1, z)] = 'moss_carpet'
    for _ in range(3):                                                    # 땅에 이어지지 않은 덩어리 걷기
        for p in b.floating():
            B.pop(p, None)
    b.name = '평야 성터 13차(허물어진 본성 0.5배)'
    b.meta = {'keep_box': (x0 - 6, z0 - 6, x1 + 32, z1 + 12)}            # 설치 때 평평한 받침 자리(본성 + 누운 덩어리)
    return b


DESIGNS = [('ruin5_hyrule', '평야 성터 13차(허물어진 본성 0.5배: 갈라진 큰 본성 + 낮게 허문 성벽·탑·집터, 해자, 나무 없음)', ruins_s4_half)]
