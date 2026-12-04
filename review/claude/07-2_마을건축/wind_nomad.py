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


def ger(b, cx, cz, R, y0=0, door_wood='acacia', inside=True, band=BAND):
    """둥근 천막 하나. 가운데 (cx,cz), 벽 반지름 R, 마루 높이 y0. 벽 3칸, 낮은 원뿔 지붕, 꼭대기 천창. 문은 남쪽(+z)."""
    top = y0 + 4 + int(round((R + 1.2 - 1.6) * 0.62))                                 # 천창 높이
    zd = cz + R                                                         # 문 자리 z
    for x in range(cx - R - 1, cx + R + 2):
        for z in range(cz - R - 1, cz + R + 2):
            r = math.hypot(x - cx, z - cz)
            if r <= R + 0.5:
                b.set(x, y0, z, 'spruce_planks')                                # 마루
            if R - 0.5 < r <= R + 0.5:                                  # 벽(아래 둘레 나무 깔판 띠 + 흰 펠트 + 밧줄 띠)
                b.set(x, y0 + 1, z, 'light_gray_wool')                    # 아래 둘레 깔개
                b.set(x, y0 + 2, z, FELT)
                b.set(x, y0 + 3, z, FELT)
            if r <= R + 1.2:                                            # 지붕(처마 반 칸 내밈)
                h = y0 + 4 + (R + 1.2 - r) * 0.62
                hy = int(round(h))
                if hy >= top:
                    if r > 1.5:
                        b.set(x, top, z, 'stripped_spruce_log')             # 천창 나무 테(지붕과 이어짐)
                    continue
                m = band[0] if r > R + 0.2 else (band[1] if hy == top - 1 and (x - cx) * (z - cz) == 0 else FELT)   # 처마 끝 하늘색 띠, 천창 둘레 네 방위 주황 끈
                b.set(x, hy, z, m)
                lo = min(hy, int(round(h - 0.62)))                           # 지붕 밑 틈 메움(한 칸 바깥 높이까지 → 면으로 이어짐)
                if R - 0.5 < r <= R + 0.5:
                    lo = min(lo, y0 + 4)                                    # 벽 위 칸은 벽 꼭대기까지
                for yy in range(lo, hy):
                    b.set(x, yy, z, FELT)
    for x in range(cx - 1, cx + 2):                                     # 천창(나무 테 + 격자 덮개)
        for z in range(cz - 1, cz + 2):
            b.set(x, top, z, st('spruce_trapdoor', facing='north', half='bottom', open=False, powered=False, waterlogged=False))
    # 문(남쪽): 문틀 위 주황 테라코타
    for y in (y0 + 1, y0 + 2):
        b.set(cx, y, zd, None)
    door(b, cx, y0 + 1, zd, 'south', door_wood)
    b.set(cx, y0 + 3, zd, 'orange_terracotta')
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
    for s in (-1, 1):                                                   # 침상(동·서 벽가, 머리 북쪽)
        x = cx + s * (R - 1)
        if R >= 4:
            b.set(x, y0 + 1, cz - 1, st('red_bed' if s < 0 else 'orange_bed', facing='north', occupied=False, part='head'))
            b.set(x, y0 + 1, cz, st('red_bed' if s < 0 else 'orange_bed', facing='north', occupied=False, part='foot'))
    zb = cz - R + 1                                                     # 북쪽 벽가: 궤짝·베틀·통
    if R >= 4:
        b.set(cx - 1, y0 + 1, zb, st('chest', facing='south', type='single', waterlogged=False))
        b.set(cx + 1, y0 + 1, zb, st('barrel', facing='up', open=False))
        b.set(cx, y0 + 1, zb, st('loom', facing='south'))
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


# A 큰 가족 천막: 반지름 6 천막 하나 + 문 앞 나무 깔판, 라마 말뚝 둘, 장작더미, 색실 시렁
def nm_family(seed=1601):
    b = Build('유목 큰 천막', seed)
    R = 6; cz = -1 - R - 3
    ger(b, 0, cz, R)
    for x in range(-1, 2):                                              # 문 앞 깔판
        for z in range(cz + R + 1, 0):
            b.set(x, 0, z, slab('spruce'))
    _llama_post(b, -5, -2); _llama_post(b, 5, -2)
    _woodpile(b, R + 2, cz - 2, 3)
    _rack(b, -R - 7, cz - 1, 4)
    return b


# B 유목 야영지: 크기가 다른 천막 셋이 둥글게 + 가운데 화덕 + 짐 궤짝 + 라마 우리(울타리)
def nm_camp(seed=1602):
    b = Build('유목 야영지', seed)
    oz = -14
    ger(b, -8, oz - 3, 5)
    ger(b, 8, oz - 1, 4)
    ger(b, 1, oz - 12, 4)
    for x in range(-2, 3):                                              # 가운데 화덕(돌 테 + 모닥불)
        for z in range(oz + 3, oz + 8):
            r = math.hypot(x, z - oz - 5)
            if r <= 2.3:
                b.set(x, 0, z, 'cobblestone' if r > 1.2 else 'gravel')
    b.set(0, 1, oz + 5, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    for (x, z) in ((-2, oz + 9), (2, oz + 9)):                          # 앉을 통나무
        b.set(x, 0, z, st('stripped_spruce_log', axis='x')); b.set(x + 1, 0, z, st('stripped_spruce_log', axis='x'))
    for i, x in enumerate(range(10, 13)):                               # 짐 궤짝·통
        b.set(x, 0, oz + 6, 'barrel' if i % 2 else st('chest', facing='west', type='single', waterlogged=False))
    x0, x1, z0, z1 = -18, -11, oz + 5, oz + 12                          # 라마 우리
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            b.set(x, 0, z, 'spruce_fence')
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            b.set(x, 0, z, 'spruce_fence')
    b.set(x1, 0, z0 + 3, st('spruce_fence_gate', facing='east', in_wall=False, open=False, powered=False))
    b.set(x0 + 1, 0, z0 + 1, 'hay_block'); b.set(x0 + 2, 0, z0 + 1, 'hay_block'); b.set(x0 + 1, 1, z0 + 1, 'hay_block')
    _rack(b, 4, oz + 10, 4)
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


# C 수레 천막: 큰 나무 바퀴 넷 위 수레판에 천막을 얹어 통째로 옮김. 앞 툇마루와 오름 계단
def nm_wagon(seed=1603):
    b = Build('유목 수레 천막', seed)
    R = 4; fy = 3
    cz = -1 - (R + 5)
    for x in range(-R - 1, R + 2):                                      # 수레판
        for z in range(cz - R - 1, cz + R + 3):
            b.set(x, fy, z, 'spruce_planks' if abs(x) < R + 1 else st('stripped_spruce_log', axis='z'))
    for zc in (cz - 2, cz + 3):                                         # 굴대 + 바퀴
        for x in range(-R - 1, R + 2):
            b.set(x, 2, zc, st('stripped_dark_oak_log', axis='x'))
        for s in (-1, 1):
            _wheel(b, s * (R + 2), 2.0, zc)
    ger(b, 0, cz, R, y0=fy)
    for x in range(-R, R + 1):                                          # 툇마루 난간(문 앞 빼고)
        if abs(x) > 1:
            b.set(x, fy + 1, cz + R + 2, 'spruce_fence')
    for i, y in enumerate((3, 2, 1, 0)):                                # 오름 계단(툇마루 끝부터)
        for x in (-1, 0, 1):
            b.set(x, y, cz + R + 2 + i, stairs('spruce', 'north'))
            for yy in range(0, y):
                b.set(x, yy, cz + R + 3 + i, 'spruce_planks')
    for s in (-1, 1):                                                   # 끌채(땅에 내려놓음)
        for z in range(cz + R + 3, 0):
            b.set(s * 3, 0, z, st('spruce_fence'))
    return b


SAMPLES = [
    ('maya_nomad_na', '유목 천막 A — 큰 가족 천막(반지름 6, 라마 말뚝·장작·색실 시렁)', nm_family),
    ('maya_nomad_nb', '유목 천막 B — 야영지(천막 셋·가운데 화덕·라마 우리)', nm_camp),
    ('maya_nomad_nc', '유목 천막 C — 수레 천막(큰 바퀴 넷 위 천막, 툇마루·계단)', nm_wagon),
]
