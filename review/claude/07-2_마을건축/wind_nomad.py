"""14-2(12/04 사용자 "바람마을 건축물 중에 몽골 거주 문화 같은 천막집을 추가. 겉 고원들을 옮겨 다니며 유목 생활을 하는 부족민 느낌"):
유목 천막집(게르 꼴) 샘플 3종.

형태만 빌림(둥근 격자 벽에 흰 펠트, 낮은 원뿔 지붕, 지붕 꼭대기 둥근 창(천창), 가운데 기둥 둘·난로, 남쪽 한 짝 칠한 나무 문).
바람마을과 잇는 것: 직조 공방 색실(하늘·주황·노랑·빨강·흰) 띠, 라마(짐 싣는 짐승).
앞(문) = 남쪽(+z), 앞 끝 z = -1, 바닥 y = 0(마루), 땅 = y -1.
"""
import math
from kit2 import Build, stairs, slab, st, door

FELT = 'white_wool'
BAND = ('light_blue_wool', 'orange_wool')


def ger(b, cx, cz, R, y0=0, door_wood='acacia', inside=True, band=BAND, wall=3, slope=0.62):
    """둥근 천막 하나. 가운데 (cx,cz), 벽 반지름 R, 마루 높이 y0. 벽 wall칸, 낮은 원뿔 지붕, 꼭대기 천창. 문은 남쪽(+z).
    14-2(12/04 사용자 "유목천막의 크기를 2배정도"): 반지름 2배·벽 5칸으로 다시 지음(블록을 늘리지 않음 → 문·침대는 사람 크기)."""
    W1 = y0 + wall + 1                                                  # 지붕 시작 높이
    CR = 1.6 if R < 8 else 2.6                                          # 천창 반지름
    top = W1 + int(round((R + 1.2 - CR) * slope))                       # 천창 높이
    zd = cz + R                                                         # 문 자리 z
    for x in range(cx - R - 1, cx + R + 2):
        for z in range(cz - R - 1, cz + R + 2):
            r = math.hypot(x - cx, z - cz)
            if r <= R + 0.5:
                b.set(x, y0, z, 'spruce_planks')                                # 마루
            if R - 0.5 < r <= R + 0.5:                                  # 벽(아래 둘레 나무 깔판 띠 + 흰 펠트 + 밧줄 띠)
                b.set(x, y0 + 1, z, 'light_gray_wool')                    # 아래 둘레 깔개
                for yy in range(y0 + 2, y0 + wall + 1):
                    b.set(x, yy, z, FELT)
                if wall >= 5:
                    b.set(x, y0 + 3, z, 'light_gray_wool' if (x + z) % 2 else FELT)   # 밧줄 띠
            if r <= R + 1.2:                                            # 지붕(처마 반 칸 내밈)
                h = W1 + (R + 1.2 - r) * slope
                hy = int(round(h))
                if hy >= top:
                    if r > CR - 0.1:
                        b.set(x, top, z, 'stripped_spruce_log')             # 천창 나무 테(지붕과 이어짐)
                    continue
                m = band[0] if r > R + 0.2 else (band[1] if hy == top - 1 and (x - cx) * (z - cz) == 0 else FELT)   # 처마 끝 하늘색 띠, 천창 둘레 네 방위 주황 끈
                b.set(x, hy, z, m)
                lo = min(hy, int(round(h - slope)))                           # 지붕 밑 틈 메움(한 칸 바깥 높이까지 → 면으로 이어짐)
                if R - 0.5 < r <= R + 0.5:
                    lo = min(lo, W1)                                        # 벽 위 칸은 벽 꼭대기까지
                for yy in range(lo, hy):
                    b.set(x, yy, z, FELT)
    for x in range(cx - 3, cx + 4):                                     # 천창(나무 테 + 격자 덮개)
        for z in range(cz - 3, cz + 4):
            if math.hypot(x - cx, z - cz) <= CR - 0.1:
                b.set(x, top, z, st('spruce_trapdoor', facing='north', half='bottom', open=False, powered=False, waterlogged=False))
    # 문(남쪽): 문틀 위 주황 테라코타
    for y in (y0 + 1, y0 + 2):
        b.set(cx, y, zd, None)
    door(b, cx, y0 + 1, zd, 'south', door_wood)
    b.set(cx, y0 + 3, zd, 'orange_terracotta')
    if wall >= 5:                                                       # 큰 천막: 칠한 문틀(양옆 기둥 + 상인방)
        for y in range(y0 + 1, y0 + 4):
            b.set(cx - 1, y, zd, 'orange_terracotta'); b.set(cx + 1, y, zd, 'orange_terracotta')
        for x in range(cx - 1, cx + 2):
            b.set(x, y0 + 4, zd, 'light_blue_terracotta')
    if not inside:
        return top
    # 안: 기둥 둘(천창을 받침), 난로 + 연통, 침상, 궤짝, 깔개, 등
    for x in (cx - 1, cx + 1):
        for y in range(y0 + 1, top):
            b.set(x, y, cz - 1, 'stripped_spruce_log')
    b.set(cx, y0 + 1, cz - 1, st('smoker', facing='south', lit=False))
    for y in range(y0 + 2, top):
        b.set(cx, y, cz - 1, st('iron_chain', axis='y', waterlogged=False))
    for x in range(cx - R + 2, cx + R - 1):
        for z in range(cz, cz + R - 1):
            if math.hypot(x - cx, z - cz) < R - 1.6 and x != cx:
                b.set(x, y0 + 1, z, 'orange_carpet' if (x + z) % 2 else 'light_blue_carpet')
    beds = [-1] if R < 8 else [-3, -1, 1]
    for s in (-1, 1):                                                   # 침상(동·서 벽가, 머리 북쪽)
        for k, dz0 in enumerate(beds):
            x = cx + s * (R - 1 - (abs(dz0) // 2 if R >= 8 else 0))
            col = ('red_bed', 'orange_bed', 'light_blue_bed', 'yellow_bed')[(k + (s > 0) * 2) % 4]
            if R >= 4:
                b.set(x, y0 + 1, cz + dz0, st(col, facing='north', occupied=False, part='head'))
                b.set(x, y0 + 1, cz + dz0 + 1, st(col, facing='north', occupied=False, part='foot'))
    zb = cz - R + 1                                                     # 북쪽 벽가: 궤짝·베틀·통(가운데 상석)
    if R >= 4:
        b.set(cx - 1, y0 + 1, zb, st('chest', facing='south', type='single', waterlogged=False))
        b.set(cx + 1, y0 + 1, zb, st('barrel', facing='up', open=False))
        b.set(cx, y0 + 1, zb, st('loom', facing='south'))
    if R >= 8:
        for x in (cx - 3, cx + 3):
            b.set(x, y0 + 1, zb + 1, st('chest', facing='south', type='single', waterlogged=False))
        b.set(cx - 2, y0 + 1, zb, 'bookshelf'); b.set(cx + 2, y0 + 1, zb, 'bookshelf')
        b.set(cx + 4, y0 + 1, cz + R - 3, st('crafting_table')); b.set(cx - 4, y0 + 1, cz + R - 3, st('cauldron'))
    b.set(cx, top - 1, cz, st('lantern', hanging=True, waterlogged=False))
    return top


def _llama_post(b, x, z):
    b.set(x, 0, z, 'spruce_fence'); b.set(x, 1, z, 'spruce_fence'); b.set(x, 2, z, slab('spruce'))


def _woodpile(b, x0, z0, n=3):
    for i in range(n):
        b.set(x0 + i, 0, z0, st('spruce_log', axis='x'))
        if i < n - 1:
            b.set(x0 + i, 1, z0, st('spruce_log', axis='x'))


def _rack(b, x0, z0, L=4):
    """색실·펠트 말리는 시렁: 기둥 둘 + 가로대 + 매단 색 양털."""
    for x in (x0, x0 + L + 1):
        for y in range(0, 3):
            b.set(x, y, z0, 'spruce_fence')
    for x in range(x0 + 1, x0 + L + 1):
        b.set(x, 2, z0, 'spruce_fence')
        b.set(x, 1, z0, ('light_blue_wool', 'orange_wool', 'yellow_wool', 'red_wool', 'white_wool')[(x - x0) % 5])


# A 큰 가족 천막(2배): 반지름 12 천막 하나 + 문 앞 나무 깔판, 라마 말뚝 넷, 장작더미, 색실 시렁 둘
def nm_family(seed=1601):
    b = Build('유목 큰 천막', seed)
    R = 12; cz = -1 - R - 5
    ger(b, 0, cz, R, wall=5, slope=0.5)
    for x in range(-1, 2):                                              # 문 앞 깔판
        for z in range(cz + R + 1, 0):
            b.set(x, 0, z, slab('spruce'))
    for x in (-9, -6, 6, 9):
        _llama_post(b, x, -3)
    _woodpile(b, R + 3, cz - 4, 4); _woodpile(b, R + 3, cz - 2, 3)
    _rack(b, -R - 9, cz - 2, 5); _rack(b, -R - 9, cz + 3, 5)
    return b


# B 유목 야영지(2배): 크기가 다른 천막 셋이 둥글게 + 가운데 화덕 + 짐 궤짝 + 라마 우리(울타리)
def nm_camp(seed=1602):
    b = Build('유목 야영지', seed)
    oz = -28
    ger(b, -16, oz - 6, 10, wall=5, slope=0.5)
    ger(b, 16, oz - 2, 8, wall=5, slope=0.5)
    ger(b, 2, oz - 24, 8, wall=5, slope=0.5)
    for x in range(-4, 5):                                              # 가운데 화덕(돌 테 + 모닥불)
        for z in range(oz + 6, oz + 15):
            r = math.hypot(x, z - oz - 10)
            if r <= 4.3:
                b.set(x, 0, z, 'cobblestone' if r > 2.4 else 'gravel')
    b.set(0, 1, oz + 10, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    for (x, z) in ((-5, oz + 17), (2, oz + 17), (-7, oz + 4), (4, oz + 3)):   # 앉을 통나무
        for d in range(3):
            b.set(x + d, 0, z, st('stripped_spruce_log', axis='x'))
    for i, x in enumerate(range(20, 26)):                               # 짐 궤짝·통
        b.set(x, 0, oz + 12, 'barrel' if i % 2 else st('chest', facing='west', type='single', waterlogged=False))
        if i % 3 == 0:
            b.set(x, 1, oz + 12, 'barrel')
    x0, x1, z0, z1 = -36, -22, oz + 10, oz + 24                         # 라마 우리
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            b.set(x, 0, z, 'spruce_fence')
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            b.set(x, 0, z, 'spruce_fence')
    b.set(x1, 0, z0 + 6, st('spruce_fence_gate', facing='east', in_wall=False, open=False, powered=False))
    for (x, z) in ((x0 + 1, z0 + 1), (x0 + 2, z0 + 1), (x0 + 1, z0 + 2), (x0 + 3, z0 + 1)):
        b.set(x, 0, z, 'hay_block')
    b.set(x0 + 1, 1, z0 + 1, 'hay_block'); b.set(x0 + 2, 1, z0 + 1, 'hay_block')
    b.set(x1 - 2, 0, z1 - 2, 'water_cauldron[level=3]')
    _rack(b, 8, oz + 20, 5); _rack(b, 8, oz + 24, 5)
    return b


def _wheel(b, x, cy, cz, r=2.3):
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for z in range(int(cz - r - 1), int(cz + r + 2)):
            d = math.hypot(y - cy, z - cz)
            if r - 0.7 < d <= r + 0.3:
                b.set(x, y, z, 'spruce_planks')
            elif d < 0.5:
                b.set(x, y, z, st('stripped_dark_oak_log', axis='x'))
            elif d <= r - 0.7 and (abs(y - cy) < 0.5 or abs(z - cz) < 0.5):
                b.set(x, y, z, 'spruce_fence')


# C 수레 천막(2배): 큰 나무 바퀴 넷 위 수레판에 천막을 얹어 통째로 옮김. 앞 툇마루와 오름 계단
def nm_wagon(seed=1603):
    b = Build('유목 수레 천막', seed)
    R = 8; fy = 5
    cz = -1 - (R + 2 + fy + 1)
    for x in range(-R - 1, R + 2):                                      # 수레판
        for z in range(cz - R - 1, cz + R + 3):
            b.set(x, fy, z, 'spruce_planks' if abs(x) < R + 1 else st('stripped_spruce_log', axis='z'))
    for zc in (cz - 5, cz + 5):                                         # 굴대 + 바퀴
        for x in range(-R - 1, R + 2):
            b.set(x, 4, zc, st('stripped_dark_oak_log', axis='x'))
        for s in (-1, 1):
            for dx in (0, s):
                _wheel(b, s * (R + 2) + dx, 4.0, zc, r=4.3)
    ger(b, 0, cz, R, y0=fy, wall=5, slope=0.5)
    for x in range(-R, R + 1):                                          # 툇마루 난간(문 앞 빼고)
        if abs(x) > 1:
            b.set(x, fy + 1, cz + R + 2, 'spruce_fence')
    for i in range(fy + 1):                                             # 오름 계단(툇마루 끝부터)
        y = fy - i
        for x in (-1, 0, 1):
            b.set(x, y, cz + R + 2 + i, stairs('spruce', 'north'))
            for yy in range(0, y):
                b.set(x, yy, cz + R + 2 + i, 'spruce_planks')
    for s in (-1, 1):                                                   # 끌채(땅에 내려놓음)
        for z in range(cz + R + 3, 0):
            b.set(s * 4, 0, z, st('spruce_fence'))
    return b


SAMPLES = [   # 14-2(12/04): 2배 판. 사용자 '유목천막 크기 2배' → 설치 메뉴 바람 묶음에 셋 다 넣음

    ('maya_nomad_na', '유목 큰 천막(반지름 12, 라마 말뚝·장작·색실 시렁)', nm_family),
    ('maya_nomad_nb', '유목 야영지(천막 셋·가운데 화덕·라마 우리)', nm_camp),
    ('maya_nomad_nc', '유목 수레 천막(큰 바퀴 넷 위 천막, 툇마루·계단)', nm_wagon),
]

DESIGNS = list(SAMPLES)
