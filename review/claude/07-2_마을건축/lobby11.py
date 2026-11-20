"""로비 11차: 광장 분수 — 콰트로 피우미 + 판테온 분수, 판타지(11/20 사용자).

2차 수정(11/20 "판테온 분수 특징도 섞고, 화강암·구리 야자수 빼고, 판타지 컨셉, 크기는 지금이 적당, 디테일 전부는 무리하지 말 것"):
판테온 분수(3단 계단 위 꽃잎 물받이, 오벨리스크 받침 네 귀 돌고래, 물 뿜는 가면) + 흰 대리석 오벨리스크의 자수정 문양,
빛나는 수정 꼭대기, 바위 틈 자수정 송이. 화강암·청동 야자수 없음.


사용자 11/20: "분수대를 더 화려하고 크게(지금의 두 배)" → 처음 만든 바로크 3단 분수는 "폐기하고 콰트로 피우미 분수를 모티브로",
"크기는 현재 분수의 두 배". 지금 분수(lobby.fountain) = 바깥 포장 반지름 17·높이 14 → 새 분수 = 포장 반지름 34·높이 약 32.
원작 조각을 옮기지 않고 구성만 가져옴:
- 낮은 턱의 길쭉한 큰 물받이(타원, 반축 28×20, 깊이 2, 걸터앉는 턱, 물속 빛)
- 가운데 거친 석회암(트래버틴) 바위산: 네 방향으로 뚫린 동굴 아치, 바위 곳곳에서 물이 흘러내림
- 바위 위 오벨리스크(받침 + 화강암 기둥 + 상형문자 띠 + 금빛 비둘기)
- 바위 네 귀에 앉은 대리석 강의 신 넷(자세가 모두 다름: 팔을 들어 막음 / 천을 두른 머리 / 노를 든 / 몸을 젖혀 위를 봄)
- 동굴에서 나오는 사자와 말, 청동(산화 구리) 야자수, 바다 괴물, 교황 문장(금)
- 둘레: 트래버틴 포장 무늬, 등 기둥 8, 긴 의자 8
시가지 11차 = 로비 시가지 10차 + 이 분수(광장 안 옛 노점 4·종탑은 분수와 겹쳐 뺌).
"""
import math
from kit2 import Build, st, stairs, slab, lantern, M, disk, ring, name_of
from ruins3 import nz
from hero_statue import capsule, ellipsoid
import lobby5 as L5
import lobby10 as L10
import schemlib as _sl
_sl.COL.update({'sea_lantern': (172, 200, 190), 'calcite': (226, 226, 220), 'polished_diorite': (200, 200, 200),
                'quartz_block': (236, 230, 222), 'quartz_pillar': (236, 230, 222), 'smooth_quartz': (236, 230, 222),
                'gold_block': (240, 200, 50), 'polished_granite': (154, 106, 89), 'granite': (149, 103, 85),
                'oxidized_copper': (82, 162, 132), 'oxidized_cut_copper': (82, 162, 132), 'weathered_copper': (108, 153, 110),
                'smooth_sandstone': (222, 206, 160), 'tuff': (110, 110, 100), 'dripstone_block': (134, 107, 92),
                'amethyst_block': (154, 92, 198), 'amethyst_cluster': (180, 120, 220), 'pearlescent_froglight': (240, 220, 235),
                'end_rod': (240, 236, 230), 'prismarine_bricks': (99, 171, 158), 'dark_prismarine': (51, 91, 75), 'prismarine_brick_stairs': (99, 171, 158)})
WATER = st('water', level=0)
TRAV = {'calcite': 4, 'smooth_stone': 2, 'diorite': 2, 'tuff': 1, 'dripstone_block': 1}      # 거친 트래버틴 바위
MARBLE = {'smooth_quartz': 4, 'calcite': 2, 'quartz_block': 1}                                  # 조각상


def river_god(b, cx, cz, base_y, face_x, face_z, pose, s=1.0):
    """앉은 강의 신(대리석). face = 바깥(물받이 쪽) 방향 단위벡터. pose 0–3 자세."""
    m = lambda: M(b, MARBLE)()
    fx, fz = face_x, face_z
    sx, sz = -fz, fx                                     # 옆 방향
    P = lambda a, up, side: (cx + fx * a + sx * side, base_y + up, cz + fz * a + sz * side)
    ellipsoid(b, P(0, 1.5, 0), 3.2 * s, 1.6 * s, 3.2 * s, m)          # 앉은 엉덩이·허벅지
    capsule(b, P(1, 1.5, -1.5), P(4.5, 0.5, -1.8), 1.3 * s, m)         # 다리(바깥으로 뻗음)
    capsule(b, P(1, 2, 1.5), P(3.5, 3.5, 2.2), 1.3 * s, m)             # 굽힌 다리
    capsule(b, P(-0.5, 2.5, 0), P(-1.2, 8, 0), 2.0 * s, m)            # 몸통(뒤로 조금 젖힘)
    head = P(-1.0, 10, 0)
    ellipsoid(b, head, 1.4 * s, 1.6 * s, 1.4 * s, m)
    sh_l, sh_r = P(-1.2, 7.5, -2.2), P(-1.2, 7.5, 2.2)
    if pose == 0:                                        # 팔을 들어 위를 막음
        capsule(b, sh_l, P(1.0, 11, -2.5), 1.0 * s, m); capsule(b, sh_r, P(1.5, 4, 3), 1.0 * s, m)
    elif pose == 1:                                      # 천을 두른 머리(두건)
        ellipsoid(b, P(-1.0, 10.5, 0), 1.9 * s, 1.6 * s, 1.9 * s, lambda: 'calcite')
        capsule(b, sh_l, P(1.5, 5, -3), 1.0 * s, m); capsule(b, sh_r, P(1.0, 4, 3.5), 1.0 * s, m)
    elif pose == 2:                                      # 노를 든 손
        capsule(b, sh_r, P(1.5, 6, 3.2), 1.0 * s, m); capsule(b, sh_l, P(0.5, 5, -3), 1.0 * s, m)
        capsule(b, P(1.5, 1, 3.2), P(2.5, 12, 3.4), 0.5, lambda: 'stripped_spruce_log[axis=y]')
    else:                                                # 몸을 젖혀 위를 보며 팔을 뻗음
        capsule(b, sh_r, P(0.5, 12, 3.5), 1.0 * s, m); capsule(b, sh_l, P(1.0, 5, -3), 1.0 * s, m)
    # 몸에 걸친 천 자락(방해석)
    capsule(b, P(0.5, 2.5, -2.5), P(2.5, 1.0, -3.5), 0.9, lambda: 'calcite')


def fountain3(seed=233):
    b = Build('로비 광장 분수 11차(콰트로 피우미 + 판테온, 판타지)', seed)
    RO = 34
    AX, AZ = 30, 22
    # 바닥: 트래버틴 포장(물받이 둘레 띠 + 바깥으로 퍼지는 줄무늬)
    for (x, z) in disk(0, 0, RO):
        e = math.hypot(x / (AX + 4), z / (AZ + 4))
        if e < 1.15:
            s = 'polished_diorite' if int(e * 20) % 3 == 0 else 'smooth_stone'
        elif (x + z) % 6 == 0 or (x - z) % 6 == 0:
            s = 'calcite'
        else:
            s = M(b, {'stone_bricks': 3, 'andesite': 1, 'smooth_stone': 1})()
        b.set(x, -2, z, 'stone'); b.set(x, -1, z, s)
    # 판테온식 꽃잎 물받이(가운데 타원 + 네 면 둥근 잎) — 3단 계단 위에 올라앉음, 물속 빛 고리
    def inside(x, z, grow=0.0):
        if (x / (AX - 4 + grow)) ** 2 + (z / (AZ - 3 + grow)) ** 2 <= 1:
            return True
        for (lx_, lz_, lr) in ((AX - 7, 0, 6), (-(AX - 7), 0, 6), (0, AZ - 5, 6), (0, -(AZ - 5), 6)):
            if math.hypot(x - lx_, z - lz_) <= lr + grow:
                return True
        return False
    for x in range(-AX - 6, AX + 7):
        for z in range(-AZ - 6, AZ + 7):
            if inside(x, z):
                b.set(x, -2, z, 'smooth_stone')
                b.set(x, -1, z, 'sea_lantern' if not inside(x, z, -2.0) and inside(x, z, -1.0) else 'smooth_stone')
                b.set(x, 0, z, WATER); b.set(x, 1, z, WATER)
            elif inside(x, z, 1.6):                          # 물받이 턱(조각 테두리)
                for y in range(-1, 2):
                    b.set(x, y, z, 'quartz_block' if y < 1 else 'chiseled_quartz_block' if (x + z) % 9 == 0 else 'smooth_quartz')
                b.set(x, 2, z, slab('smooth_quartz'))
            elif inside(x, z, 3.2):                          # 계단 2단(위)
                b.set(x, 0, z, 'smooth_stone'); b.set(x, 1, z, slab('smooth_stone'))
            elif inside(x, z, 5.0):                          # 계단 1단(아래)
                b.set(x, 0, z, slab('smooth_stone'))
    # 가운데 바위산(트래버틴): 아래 넓고 위로 좁아짐, 노이즈로 울퉁불퉁
    RX, RZ, RH = 11, 8, 14
    for x in range(-RX - 3, RX + 4):
        for z in range(-RZ - 3, RZ + 4):
            for y in range(-3, RH + 1):
                t = max(0.0, y) / RH
                rx = RX * (1 - 0.72 * t) + 1.6 * nz(b, x * 1.0 + y, z * 1.0, 4, 80)
                rz = RZ * (1 - 0.65 * t) + 1.4 * nz(b, z * 1.0 - y, x * 1.0, 4, 81)
                if (x / max(1, rx)) ** 2 + (z / max(1, rz)) ** 2 <= 1:
                    b.set(x, y, z, M(b, TRAV)())
    # 네 방향으로 뚫린 동굴 아치(긴 축 + 짧은 축)
    for (ax, az) in ((1, 0), (0, 1)):
        for k in range(-RX - 3, RX + 4):
            for w in range(-3, 4):
                for y in range(-1, 9):
                    if (w / 3.5) ** 2 + ((y + 1) / 9.0) ** 2 <= 1:
                        x, z = (k, w) if ax else (w, k)
                        b.b.pop((x, y, z), None)
    for x in range(-AX - 6, AX + 7):                     # 아치를 뚫으며 걷힌 물받이 물·바닥 다시 채움(동굴 바닥도 물)
        for z in range(-AZ - 6, AZ + 7):
            if inside(x, z):
                for y in (0, 1):
                    if (x, y, z) not in b.b:
                        b.set(x, y, z, WATER)
                if (x, -1, z) not in b.b:
                    b.set(x, -1, z, 'smooth_stone')
    # 바위 곳곳 흘러내리는 물(샘) 8곳
    for i in range(8):
        a = i * math.pi / 4 + 0.3
        for rr in range(RX, 2, -1):
            x, z = int(round(math.cos(a) * rr)), int(round(math.sin(a) * rr * RZ / RX))
            tops = [y for y in range(RH, -1, -1) if (x, y, z) in b.b]
            if tops and tops[0] >= 4:
                b.set(x, tops[0] + 1, z, WATER)
                break
    # 판테온식 받침대(바위 꼭대기): 2단, 네 면 가운데 물 뿜는 가면, 네 귀 꼬리를 감은 돌고래
    yb = RH + 1
    for x in range(-3, 4):
        for z in range(-3, 4):
            for y in range(yb - 2, yb + 3):
                edge = abs(x) == 3 or abs(z) == 3
                b.set(x, y, z, 'chiseled_quartz_block' if edge and y == yb + 2 else 'quartz_block' if y < yb + 2 else 'smooth_quartz')
    for (dx, dz, f) in ((0, 4, 'north'), (0, -4, 'south'), (4, 0, 'west'), (-4, 0, 'east')):
        b.set(dx, yb + 1, dz, stairs('quartz', f, 'top'))                # 가면 이마
        b.set(dx, yb, dz, 'chiseled_quartz_block')                      # 가면 얼굴
        ox, oz = (dx > 0) - (dx < 0), (dz > 0) - (dz < 0)
        b.set(dx + ox, yb, dz + oz, WATER)                              # 입에서 물
    for (sx, sz) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):              # 돌고래(머리는 아래, 꼬리는 위로 감김)
        x, z = sx * 4, sz * 4
        b.set(x, yb - 1, z, 'dark_prismarine'); b.set(x, yb, z, 'prismarine_bricks')
        b.set(x, yb + 1, z, 'prismarine_bricks'); b.set(x - sx, yb + 2, z, stairs('prismarine_brick', 'north' if sz > 0 else 'south', 'top'))
        b.set(x, yb + 2, z, 'dark_prismarine')
    # 흰 대리석 오벨리스크 + 자수정 문양 띠(판타지) + 빛나는 수정 꼭대기
    OH = 15
    for y in range(yb + 3, yb + 3 + OH):
        w = 1 if y < yb + 3 + OH - 3 else 0
        for dx in range(-w, w + 1):
            for dz in range(-w, w + 1):
                b.set(dx, y, dz, 'smooth_quartz' if (y - yb) % 5 else 'chiseled_quartz_block')
        if w and (y - yb) % 5 in (2, 3):                                  # 네 면 가운데 자수정 문양
            for (dx, dz) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                b.set(dx, y, dz, 'amethyst_block')
    yt = yb + 3 + OH
    for (dy, s_) in ((0, 'amethyst_block'), (1, 'amethyst_block'), (2, 'pearlescent_froglight[axis=y]'), (3, 'end_rod[facing=up]')):
        b.set(0, yt + dy, 0, s_)
    for (dx, dz, f) in ((1, 0, 'east'), (-1, 0, 'west'), (0, 1, 'south'), (0, -1, 'north')):
        b.set(dx, yt, dz, st('amethyst_cluster', facing=f, waterlogged=False))
    # 교황 문장(금, 바위 남북 면)
    for zz in (1, -1):                                     # 바위 겉면에 박음
        for (dx, dy) in ((0, 10), (-1, 10), (1, 10), (0, 11), (0, 9)):
            zs = [z for z in range(0, zz * (RZ + 3), zz) if (dx, dy, z) in b.b]
            if zs:
                b.set(dx, dy, zs[-1], 'gold_block')
    # 네 귀 강의 신(자세 넷)
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        cx, cz = int(sx * (RX - 3)), int(sz * (RZ - 1))
        n = math.hypot(sx * 1.0, sz * 1.0)
        river_god(b, cx, cz, 4, sx / n, sz / n, i, s=0.9)
    # 동굴에서 나오는 사자(동쪽)·말(서쪽)
    lx = RX - 2
    ellipsoid(b, (lx, 2, 0), 3.0, 1.8, 1.6, lambda: 'smooth_sandstone')        # 사자 몸
    ellipsoid(b, (lx + 3, 3.5, 0), 1.6, 1.6, 1.6, lambda: 'smooth_sandstone')  # 머리
    ellipsoid(b, (lx + 3, 3.5, 0), 2.0, 2.0, 2.0, lambda: 'yellow_terracotta') if False else None
    for (dx, dz) in ((1.5, 1), (1.5, -1)):
        capsule(b, (lx + dx, 1, dz), (lx + dx + 1.5, -0.5, dz), 0.6, lambda: 'smooth_sandstone')
    hx = -(RX - 2)
    for x in range(hx - 6, hx + 4):                        # 말이 딛고 나오는 바위 턱
        for z in range(-3, 4):
            for y in range(-1, 2):
                if (x / (hx - 6.5)) ** 2 * 0 + 1 and abs(z) + max(0, hx - 3 - x) // 2 <= 3:
                    b.set(x, y, z, M(b, TRAV)())
    ellipsoid(b, (hx, 3, 0), 3.2, 1.8, 1.6, lambda: 'polished_diorite')        # 말 몸(앞발 들고)
    capsule(b, (hx - 2.5, 4, 0), (hx - 4.5, 7.5, 0), 1.0, lambda: 'polished_diorite')   # 목
    ellipsoid(b, (hx - 5, 8, 0), 1.6, 1.0, 1.0, lambda: 'polished_diorite')    # 머리
    for dz in (1, -1):
        capsule(b, (hx - 2, 2.5, dz), (hx - 4, 4.5, dz), 0.6, lambda: 'polished_diorite')   # 든 앞발
    # 바위 틈 자수정 송이(빛나는 판타지 광석)
    tops = {}
    for (x, y, z), v in b.b.items():
        if v.split('[')[0] in TRAV and y > tops.get((x, z), -99):
            tops[(x, z)] = y
    for (x, z), y in sorted(tops.items()):
        if y >= 3 and nz(b, x * 1.0, z * 1.0, 3, 82) > 0.62 and (x, y + 1, z) not in b.b:
            b.set(x, y + 1, z, st('amethyst_cluster', facing='up', waterlogged=False))
    # 바다 괴물(물속에서 고개를 든, 남동쪽)
    capsule(b, (14, 0, 9), (17, 2, 10), 1.2, lambda: 'dark_prismarine')
    capsule(b, (17, 2, 10), (18, 5, 9), 0.9, lambda: 'dark_prismarine')
    b.set(18, 6, 9, 'prismarine_bricks'); b.set(19, 5, 9, WATER)
    # 둘레: 등 기둥 8 · 긴 의자 8
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        x, z = int(round(32 * math.cos(a))), int(round(32 * math.sin(a)))
        for y in range(0, 4):
            b.set(x, y, z, 'polished_blackstone_wall' if y else 'polished_blackstone')
        b.set(x, 4, z, 'polished_blackstone')
        for (dx, dz) in ((1, 0), (-1, 0)):
            b.set(x + dx, 4, z + dz, 'iron_bars'); b.set(x + dx, 3, z + dz, lantern(True))
        b.set(x, 5, z, lantern(False))
        a2 = i * math.pi / 4
        bx, bz = int(round(31 * math.cos(a2))), int(round(31 * math.sin(a2)))
        f = ('west' if bx > 0 else 'east') if abs(bx) >= abs(bz) else ('north' if bz > 0 else 'south')
        for w in (-1, 0, 1):
            q = (bx + (w if abs(bz) > abs(bx) else 0), bz + (w if abs(bx) >= abs(bz) else 0))
            if (q[0], 0, q[1]) not in b.b:
                b.set(q[0], 0, q[1], stairs('spruce', {'west': 'east', 'east': 'west', 'north': 'south', 'south': 'north'}[f]))
    b.connect()
    return b


def town11(seed=506, HALF=128):
    import rules
    olds = (L5.fountain, L5.l20_market, L5.l11_belltower)
    empty = lambda *a, **k: Build('_', 0)
    L5.fountain, L5.l20_market, L5.l11_belltower = fountain3, empty, empty
    op = rules.per_building_chimneys(L5)                  # 11/20: 시가지에 놓이는 건물마다 굴뚝 0–1개
    try:
        b = L10.town10(seed, HALF)
    finally:
        L5.fountain, L5.l20_market, L5.l11_belltower = olds
        L5.paste = op
    b.name = '로비 시가지 11차(콰트로 피우미 분수)'
    return b


DESIGNS = [
    ('lob11_fountain', '로비 광장 분수 11차(콰트로 피우미 + 판테온 분수, 판타지)', fountain3),
    ('lob11_town', '로비 시가지 11차(10차 + 새 분수, 광장 노점·종탑 뺌)', town11),
]
