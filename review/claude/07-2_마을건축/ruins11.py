"""평야 성터 11차 시안 — '유적지' 방식(12/01 사용자: 옛 성터는 터만 남은 느낌, 길에 나무 제거, 다른 설계 방식).

지금(9·10차)처럼 완성된 성을 만든 뒤 허무는 대신, 처음부터 발굴 유적처럼 설계한다. 참고: 올드 세럼(타원 토성 안 본성 둔덕·
성당 기초가 땅 높이로 드러남), 코프·케닐워스(일부러 허문 본성 — 한 모서리만 높게), 디나스 브란(언덕 위 몇 칸 남은 벽).
- 바깥 토성: 타원(동서 420·남북 360) 흙 둔덕(높이 6–9, 폭 약 18, 풀·흙) + 바깥 해자 자리(땅 높이) + 바깥 낮은 둑(높이 2–3). 동·서 문 틈.
  (땅을 파는 해자는 설치 때 공기가 놓이지 않아 생기지 않으므로, 둑을 쌓아 해자처럼 보이게 함)
  둔덕 마루에 드문드문 드러난 돌 심(1–3칸).
- 본성 둔덕(동쪽 가운데, 반지름 42, 높이 12) + 둘레 고리 해자. 위에 본성 기초(22×22 네모 선) — 남서 모서리 한 덩이만 높이
  16–22로 남은 허물어진 본성 벽(화살 구멍), 둔덕 비탈에 굴러 떨어진 탑 덩어리. 둔덕 가장자리 안뜰 벽 기초선.
- 북서쪽 성당 기초: 십자형(본당 70×22, 양 날개, 반원 제단부) 돌 기초선 1–2칸 + 기둥 밑동 + 바닥 판 조각 + 뾰족 아치 한 조각(높이 11).
- 길: 서문 → 본성 둔덕 → 동문, 성당으로 갈래. 자갈·거친 흙·포장 조각. **길 위(폭 ±3)에는 나무·잔해를 두지 않는다.**
- 성 안 마을 집터: 길가 네모 기초선(1칸) 30여 채. 서문 양옆 둥근 문탑 밑동(높이 4–6).
- 나무는 길에서 8칸 넘게 떨어진 토성 안쪽 구석에만 몇 그루.
원점 = 유적 가운데 땅 위(y=0 발 칸, y=-1 땅 윗면).
"""
import math
from kit2 import Build, stairs, slab, st  # noqa: F401

STONE = {'cobblestone': 3, 'mossy_cobblestone': 3, 'stone_bricks': 2, 'mossy_stone_bricks': 2, 'cracked_stone_bricks': 1, 'andesite': 1}
GRASS = 'grass_block[snowy=false]'


def _n(x, z, s, k=0):
    return math.sin(x / s * 1.7 + z / s * 0.9 + k) * 0.5 + math.sin(x / s * 0.6 - z / s * 1.3 + 2 * k) * 0.5


def hyrule_site(seed=1101):
    b = Build('평야 성터 11차(유적지)', seed)
    rng = b.rng
    B = b.b
    RX, RZ = 210, 180
    road = set()

    def ell(x, z):
        return math.hypot(x / RX, z / RZ)

    # 1. 바깥 토성 + 마른 해자
    for x in range(-RX - 30, RX + 31):
        for z in range(-RZ - 30, RZ + 31):
            e = ell(x, z)
            d = (e - 1.0) * min(RX, RZ)                                   # 토성 중심선에서 거리(칸, 바깥 +)
            gate = abs(z) < 9 and abs(x) > RX - 40
            h = 0
            if -10 <= d <= 10 and not gate:
                h = int((7 + 2 * _n(x, z, 40)) * math.cos(d / 10 * math.pi / 2) ** 1.2)
            if 24 < d < 32 and not gate:                                  # 해자 바깥 둑(땅을 파지 않고 둑을 쌓아 해자를 만듦: 설치 때 공기는 놓이지 않음)
                h = int(2.5 * math.sin((d - 24) / 8 * math.pi) + 0.5)
            for y in range(0, h):
                B[(x, y, z)] = 'dirt'
            if h:
                B[(x, h - 1, z)] = GRASS
                if abs(d) < 2 and rng.random() < 0.04:                    # 드러난 돌 심
                    for y in range(h - 1, h + rng.randint(0, 2)):
                        B[(x, y, z)] = b.pick(STONE)
    # 2. 길(서문 → 본성 → 동문, 성당 갈래) — 자갈·거친 흙·포장 조각
    MX, MZ, MR = 70, 10, 42

    def lay(path, w=3):
        for (x, z) in path:
            for dx in range(-w, w + 1):
                for dz in range(-w, w + 1):
                    if dx * dx + dz * dz <= w * w + 1:
                        road.add((x + dx, z + dz))

    pts = []
    for t in range(0, 101):
        x = -RX - 25 + (RX + 25 + MX - MR - 6) * t / 100
        pts.append((round(x), round(6 * math.sin(t / 15))))
    for t in range(0, 101):
        x = MX + MR + 6 + (RX + 25 - MR - 6 - MX) * t / 100
        pts.append((round(x), round(MZ * (1 - t / 100) + 4 * math.sin(t / 12))))
    lay(pts)
    CX, CZ = -95, -85                                                     # 성당 가운데
    br = [(round(-120 + 25 * t / 60), round(5 - (90 - 5) * t / 60)) for t in range(0, 61)]
    lay(br, 2)
    # 3. 본성 둔덕 + 고리 해자
    for x in range(MX - MR - 14, MX + MR + 15):
        for z in range(MZ - MR - 14, MZ + MR + 15):
            r = math.hypot(x - MX, z - MZ)
            if r <= MR:
                h = int(12 * min(1.0, (MR - r) / 16) + 0.5)
                for y in range(0, h):
                    B[(x, y, z)] = 'dirt'
                if h:
                    B[(x, h - 1, z)] = GRASS
            elif MR + 9 < r <= MR + 14 and not (abs(z - MZ) < 5 and x < MX):  # 고리 해자 바깥 둑(서쪽 둑길 남김)
                h = int(2.5 * math.sin((r - MR - 9) / 5 * math.pi) + 0.5)
                for y in range(0, h):
                    B[(x, y, z)] = 'dirt'
                if h:
                    B[(x, h - 1, z)] = GRASS
    # 둔덕 오르는 길(서쪽 비스듬한 오르막)
    for k in range(16):
        x = MX - MR - 6 + k * 2
        for dz in range(-3, 4):
            y = min(11, int(k * 0.8))
            for xx in (x, x + 1):
                for yy in range(0, y):
                    B[(xx, yy, MZ + dz)] = 'dirt'
                B[(xx, y - 1 if y else -1, MZ + dz)] = 'coarse_dirt'
                road.add((xx, MZ + dz))
    top = 11
    # 본성 기초 22×22 + 남서 모서리 높은 벽 조각
    kx0, kz0 = MX - 11, MZ - 11
    for x in range(kx0, kx0 + 22):
        for z in range(kz0, kz0 + 22):
            edge = x in (kx0, kx0 + 21) or z in (kz0, kz0 + 21)
            if edge:
                h = 1 + (1 if rng.random() < 0.5 else 0)
                if x <= kx0 + 7 and z >= kz0 + 14:                       # 남서 모서리 덩이
                    h = int(16 + 6 * _n(x, z, 3, 1))
                for y in range(top, top + h):
                    slit = (y - top) % 6 == 3 and (x == kx0 + 3 or z == kz0 + 18)
                    B[(x, y, z)] = 'air_' if slit else b.pick(STONE)
            elif rng.random() < 0.08:
                B[(x, top - 1, z)] = 'polished_andesite'
    for k in range(6):                                                    # 비탈에 굴러 떨어진 탑 덩어리(기운 원통 조각)
        cx_, cz_ = MX + 30 + k, MZ + 28 + k // 2
        for dx in range(-2, 3):
            for dy in range(0, 4):
                if dx * dx + (dy - 1.5) ** 2 <= 5:
                    B[(cx_ + dx, 2 + dy - k // 2, cz_)] = b.pick(STONE)
    for a in range(0, 360, 2):                                             # 안뜰 벽 기초선(둔덕 가장자리)
        x, z = MX + round((MR - 6) * math.cos(math.radians(a))), MZ + round((MR - 6) * math.sin(math.radians(a)))
        if rng.random() < 0.8 and not (abs(z - MZ) < 4 and x < MX):
            y = 0
            while (x, y, z) in B:
                y += 1
            B[(x, y, z)] = b.pick(STONE)
            if rng.random() < 0.3:
                B[(x, y + 1, z)] = b.pick(STONE)
    # 4. 성당 기초(십자형) + 기둥 밑동 + 뾰족 아치 한 조각
    def wall_line(x0, z0, x1, z1, h=(1, 2)):
        n = max(abs(x1 - x0), abs(z1 - z0))
        for t in range(n + 1):
            x = x0 + (x1 - x0) * t // max(n, 1); z = z0 + (z1 - z0) * t // max(n, 1)
            for y in range(0, rng.choice(h)):
                B[(x, y, z)] = b.pick(STONE)
    nx0, nx1, nz0, nz1 = CX - 11, CX + 11, CZ - 35, CZ + 35
    wall_line(nx0, nz0, nx0, nz1); wall_line(nx1, nz0, nx1, nz1); wall_line(nx0, nz1, nx1, nz1)
    wall_line(nx0 - 18, CZ - 22, nx0, CZ - 22); wall_line(nx0 - 18, CZ - 10, nx0, CZ - 10); wall_line(nx0 - 18, CZ - 22, nx0 - 18, CZ - 10)
    wall_line(nx1, CZ - 22, nx1 + 18, CZ - 22); wall_line(nx1, CZ - 10, nx1 + 18, CZ - 10); wall_line(nx1 + 18, CZ - 22, nx1 + 18, CZ - 10)
    for a in range(0, 181, 5):                                             # 반원 제단부(북)
        x, z = CX + round(11 * math.cos(math.radians(a))), nz0 - round(11 * math.sin(math.radians(a)))
        for y in range(0, rng.choice((1, 2))):
            B[(x, y, z)] = b.pick(STONE)
    for z in range(nz0 + 6, nz1 - 2, 7):                                   # 기둥 밑동
        for x in (CX - 5, CX + 4):
            for dx in (0, 1):
                for dz in (0, 1):
                    for y in range(0, rng.choice((1, 2, 3))):
                        B[(x + dx, y, z + dz)] = 'stone_bricks'
    for _ in range(120):                                                   # 바닥 판 조각
        x, z = rng.randint(nx0 + 1, nx1 - 1), rng.randint(nz0 + 1, nz1 - 1)
        B[(x, -1, z)] = rng.choice(['polished_andesite', 'smooth_stone', 'stone_bricks'])
    az = nz1                                                               # 서쪽 정문 자리에 뾰족 아치 한 조각
    for x in range(CX - 5, CX + 6):
        for y in range(0, 12):
            inner = abs(x - CX) <= 3 and y < 7 + (3 - abs(x - CX)) // 1
            if not inner and (abs(x - CX) >= 4 or y >= 7):
                if not (x > CX + 2 and y > 6):                             # 오른쪽 위는 무너짐
                    B[(x, y, az)] = 'stone_bricks' if y % 4 else 'chiseled_stone_bricks'
    # 5. 마을 집터(길가 네모 기초선)
    n_house = 0
    for _ in range(4000):
        if n_house >= 36:
            break
        x, z = rng.randint(-RX + 30, RX - 30), rng.randint(-RZ + 30, RZ - 30)
        if ell(x, z) > 0.82 or math.hypot(x - MX, z - MZ) < MR + 16 or (abs(x - CX) < 40 and abs(z - CZ) < 55):
            continue
        w, l = rng.randint(7, 12), rng.randint(6, 10)
        cells = [(xx, zz) for xx in range(x, x + w) for zz in range(z, z + l)]
        if any(c in road for c in cells) or not any((xx, zz) in road for xx in range(x - 14, x + w + 14, 2) for zz in range(z - 14, z + l + 14, 2)):
            continue
        for (xx, zz) in cells:
            if xx in (x, x + w - 1) or zz in (z, z + l - 1):
                if rng.random() < 0.85:
                    B[(xx, 0, zz)] = b.pick(STONE)
                    if rng.random() < 0.15:
                        B[(xx, 1, zz)] = b.pick(STONE)
        n_house += 1
    # 6. 서문 둥근 문탑 밑동
    for side in (-1, 1):
        cx_, cz_ = -RX + 2, side * 12
        for x in range(cx_ - 5, cx_ + 6):
            for z in range(cz_ - 5, cz_ + 6):
                r = math.hypot(x - cx_, z - cz_)
                if 3.5 <= r <= 5.2:
                    for y in range(0, int(4 + 2 * _n(x, z, 2, side))):
                        B[(x, y, z)] = b.pick(STONE)
    # 7. 길 칸: 토성·둔덕 위가 아니면 땅 윗면을 길 재질로, 길 위 블록(돌 조각 등) 치움
    for (x, z) in road:
        y = 0
        while (x, y, z) in B and B[(x, y, z)] in ('dirt', GRASS, 'coarse_dirt'):
            y += 1
        for yy in range(y, y + 6):
            if (x, yy, z) in B and B[(x, yy, z)] not in ('dirt', GRASS, 'coarse_dirt'):
                del B[(x, yy, z)]
        B[(x, y - 1, z)] = rng.choice(['gravel', 'coarse_dirt', 'coarse_dirt', 'packed_mud', 'stone_bricks']) if (x, y - 1, z) in B or y == 0 else B.get((x, y - 1, z))
    # 8. 나무: 길에서 8칸 넘게 떨어진 토성 안 구석에만
    trees = 0
    for _ in range(300):
        if trees >= 9:
            break
        x, z = rng.randint(-RX + 25, RX - 25), rng.randint(-RZ + 25, RZ - 25)
        if ell(x, z) > 0.85 or any((x + dx, z + dz) in road for dx in range(-8, 9) for dz in range(-8, 9)):
            continue
        if math.hypot(x - MX, z - MZ) < MR + 12 or (abs(x - CX) < 30 and abs(z - CZ) < 45):
            continue
        h = rng.randint(6, 9)
        for y in range(0, h):
            B[(x, y, z)] = 'oak_log[axis=y]'
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                for dy in range(-2, 2):
                    if dx * dx + dz * dz + dy * dy * 2 <= 10 and (x + dx, h + dy, z + dz) not in B:
                        B[(x + dx, h + dy, z + dz)] = 'oak_leaves[distance=7,persistent=true,waterlogged=false]'
        trees += 1
    # 정리: 화살 구멍 표시 칸 비움, 이끼 카펫 조금
    for p in [p for p, v in B.items() if v == 'air_']:
        del B[p]
    for (x, y, z), v in list(B.items()):
        if v in STONE and (x, y + 1, z) not in B and rng.random() < 0.12:
            B[(x, y + 1, z)] = 'moss_carpet'
    b.name = '평야 성터 11차(유적지)'
    return b


DESIGNS = [('ruin5_hyrule', '평야 성터 11차(유적지: 토성 고리·본성 둔덕·성당 기초·집터, 길 위 나무 없음)', hyrule_site)]
