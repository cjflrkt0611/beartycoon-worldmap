"""14-3(12/05 사용자 "바람마을 건축물들을 유목민 천막 스타일로 교체해줘", 답 "바로 24종 전부"): 바람 마을 설계도를 유목 천막 양식으로.

같은 키(maya_house_s …)로 바꿔 넣어 설치 메뉴 번호는 그대로. 석상 자리(maya_condor)는 14-3 석상 시안을 고른 뒤 바꿈(여기 없음).
양식(14-2 유목 천막 샘플과 같음): 둥근 격자 벽 흰 펠트, 낮은 원뿔 지붕, 꼭대기 천창, 남쪽 칠한 나무 문, 직조 공방 색실 띠(하늘·주황·노랑·빨강),
가문비 나무 기둥·깔판, 돌무지(오보)와 기도 깃발 줄. 1.7배로 키우지 않음(문·침대는 사람 크기) → pipe09 SCALE에서 뺌.
앞(문) = 남쪽(+z), 앞 끝 z = -1, 바닥 y = 0(마루), 땅 = y -1.
"""
import math
from kit2 import Build, stairs, slab, st, door, forge, smith_tools, alchemy_table, cook_spot, ladder_up, lantern
from wind_nomad import ger, _llama_post, _woodpile, _rack, BAND

FLAGS = ('light_blue_wool', 'white_wool', 'red_wool', 'green_wool', 'yellow_wool')


def _front(fn):
    """다 지은 뒤 앞 끝을 z = -1로 맞춤(설치팩 기준점 규칙).
    14-3 검토: 남쪽 문 앞 발 칸이 비어 있으면 가문비 반블록 깔판(규칙이 돌벽돌 한 칸을 넣어 뛰어야 들어가던 것)."""
    def wrap(*a, **k):
        b = fn(*a, **k)
        for (x, y, z), v in list(b.b.items()):
            if isinstance(v, str) and '_door[' in v and 'half=lower' in v and 'facing=south' in v:
                if (x, y - 1, z + 1) not in b.b and b.b.get((x, y, z + 1)) in (None, 'air'):
                    b.set(x, y - 1, z + 1, slab('spruce'))
        mz = max(z for (_, _, z) in b.b)
        if mz != -1:
            b.b = {(x, y, z - mz - 1): v for (x, y, z), v in b.b.items()}
        return b
    wrap.__name__ = fn.__name__
    return wrap


def room(b, cx, cz, R, band=BAND, wall=5, slope=0.5, y0=0, wood='acacia'):
    """살림 없는 천막: 기둥 둘·매단 등·깔개만(공방·창고·회관용). 천창 높이 돌려줌."""
    top = ger(b, cx, cz, R, y0=y0, door_wood=wood, inside=False, band=band, wall=wall, slope=slope)
    for x in (cx - 1, cx + 1):
        for y in range(y0 + 1, top):
            b.set(x, y, cz, 'stripped_spruce_log')
    for x in range(cx - R + 2, cx + R - 1):
        for z in range(cz + 1, cz + R - 1):
            if math.hypot(x - cx, z - cz) < R - 1.6 and abs(x - cx) > 1:
                b.set(x, y0 + 1, z, 'orange_carpet' if (x + z) % 2 else 'light_blue_carpet')
    b.set(cx, top - 1, cz, lantern(True))
    return top


def _lamps(b, cx, cz, R, y0=0, n=8, fr=0.62):
    """큰 천막 바닥 등(14-3 검토: 밤에 빛 0 맨바닥) — 반지름 fr·R 둘레 n개, 문 쪽(남) 길목 빼고 빈 칸에만."""
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        x = cx + round(fr * R * math.cos(a)); z = cz + round(fr * R * math.sin(a))
        if abs(x - cx) <= 1 and z > cz:
            continue
        if b.b.get((x, y0 + 1, z)) in (None, 'air') or str(b.b.get((x, y0 + 1, z))).endswith('_carpet'):
            b.set(x, y0 + 1, z, st('lantern', hanging=False, waterlogged=False))


def _deck(b, x0, x1, z0, z1, y=0):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, y, z, slab('spruce'))


def _pole(b, x, z, h, top='light_blue_wool', y0=0):
    for y in range(y0, y0 + h):
        b.set(x, y, z, 'spruce_fence')
    if top:
        b.set(x, y0 + h, z, top)


def _flagline(b, p, q, y):
    """두 기둥 꼭대기(p,q: (x,z)) 사이 색 깃발 줄: 줄 높이 y에 양털 깃(색 돌아가며). 한 칸씩 x 또는 z로만 옮겨 면으로 이어짐(대각선 틈 없음)."""
    x, z = p
    i = 0
    while (x, z) != tuple(q):
        dx, dz = q[0] - x, q[1] - z
        if abs(dx) * abs(q[1] - p[1]) >= abs(dz) * abs(q[0] - p[0]) and dx:
            x += 1 if dx > 0 else -1
        else:
            z += 1 if dz > 0 else -1
        if (x, z) != tuple(q):
            b.set(x, y, z, FLAGS[i % len(FLAGS)]); i += 1


def _ovoo(b, x, z, r=2.3, h=4, y0=0):
    """돌무지(오보): 둥근 돌 더미 + 가운데 장대에 하늘색 깃."""
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            d = math.hypot(dx, dz)
            hh = int(round((r - d) / r * h)) if d <= r else -1
            for y in range(y0, y0 + hh + 1):
                b.set(x + dx, y, z + dz, ('cobblestone', 'mossy_cobblestone', 'andesite', 'stone')[(dx * 7 + dz * 3 + y) % 4])
    top = y0 + h + 1
    _pole(b, x, z, 4, 'light_blue_wool', y0=top)
    b.set(x, top + 3, z + 1, 'white_wool'); b.set(x, top + 2, z - 1, 'yellow_wool')
    return top + 4


def _awning(b, x0, x1, z0, z1, h=4, cols=('orange_wool', 'white_wool')):
    """장터 차양: 네 모서리 기둥 + 줄무늬 양털 천장(앞쪽이 한 칸 낮게)."""
    for (x, z) in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        for y in range(0, h):
            b.set(x, y, z, 'spruce_fence')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, h if z < z1 else h - 1, z, cols[(x - x0) % len(cols)])
    for x in (x0, x1):
        b.set(x, h - 1, z1, 'spruce_fence')


def _stall(b, x0, z0, w=5, d=4, cols=('orange_wool', 'white_wool'), goods=('barrel', 'composter', 'hay_block')):
    _awning(b, x0, x0 + w - 1, z0, z0 + d - 1, 4, cols)
    for x in range(x0 + 1, x0 + w - 1):                                # 판매대(반 블록 + 통)
        b.set(x, 0, z0 + d - 2, slab('spruce', 'top'))
        b.set(x, 1, z0 + d - 2, goods[(x - x0) % len(goods)] if (x - x0) % 2 else 'flower_pot')
    b.set(x0 + 1, 0, z0 + 1, st('barrel', facing='up', open=False))


def _pen(b, x0, x1, z0, z1, gate=('south', None)):
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            b.set(x, 0, z, 'spruce_fence')
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            b.set(x, 0, z, 'spruce_fence')
    gx = (x0 + x1) // 2
    b.set(gx, 0, z1, st('spruce_fence_gate', facing='south', in_wall=False, open=False, powered=False))


def _tripod(b, x, z):
    """세 다리 솥걸이(울타리) + 모닥불 위 가마솥."""
    for (dx, dz) in ((-1, -1), (1, -1), (0, 1)):
        b.set(x + dx, 0, z + dz, 'spruce_fence'); b.set(x + dx, 1, z + dz, 'spruce_fence')
    b.set(x - 1, 2, z - 1, 'spruce_fence'); b.set(x, 2, z - 1, 'spruce_fence'); b.set(x + 1, 2, z - 1, 'spruce_fence')
    b.set(x, 2, z, 'spruce_fence'); b.set(x, 2, z + 1, 'spruce_fence')
    cook_spot(b, x, 0, z)


# ---------------------------------------------------------------- 살림집 셋
@_front
def t_house_s(seed=1701):
    b = Build('유목 작은 천막집', seed)
    ger(b, 0, -9, 6, wall=4, slope=0.55)
    _deck(b, -1, 1, -2, -2)
    _woodpile(b, 8, -10, 3); _llama_post(b, -8, -4)
    return b


@_front
def t_house_m(seed=1702):
    b = Build('유목 중간 천막집', seed)
    ger(b, 0, -11, 8, wall=5, slope=0.5)
    room(b, 13, -9, 4, wall=4, slope=0.55)                              # 곳간 천막
    _deck(b, -1, 1, -2, -2)
    _rack(b, -16, -12, 4); _llama_post(b, -6, -2); _llama_post(b, 6, -2)
    return b


@_front
def t_house_l(seed=1703):
    b = Build('유목 큰 천막집', seed)
    cz = -16
    ger(b, 0, cz, 11, wall=5, slope=0.5)
    _lamps(b, 0, cz, 11)
    room(b, -17, cz + 4, 5, wall=4, slope=0.55, band=('orange_wool', 'light_blue_wool'))
    room(b, 17, cz + 4, 5, wall=4, slope=0.55, band=('orange_wool', 'light_blue_wool'))
    _pen(b, -24, 24, cz - 14, cz + 14)                                  # 마당 울
    for z in range(cz + 12, cz + 15):
        b.set(0, 0, z, None); b.set(-1, 0, z, None); b.set(1, 0, z, None)
    b.set(0, 0, cz + 14, st('spruce_fence_gate', facing='south', in_wall=False, open=False, powered=False))
    _deck(b, -1, 1, cz + 12, cz + 13)
    _woodpile(b, 18, cz - 10, 4); _rack(b, -22, cz - 10, 5)
    return b


# ---------------------------------------------------------------- 신앙·모임
@_front
def t_shrine(seed=1704):
    """하늘 사당 → 돌무지(오보) 둘레 기도 깃발 줄 + 작은 제단 천막."""
    b = Build('유목 하늘 제단', seed)
    cz = -14
    top = _ovoo(b, 0, cz, r=3.2, h=5)
    for (x, z) in ((-9, cz - 9), (9, cz - 9), (-9, cz + 9), (9, cz + 9)):
        _pole(b, x, z, 6, 'white_wool')
        _flagline(b, (0, cz), (x, z), 6)
    for x in range(-10, 11):                                            # 둘레 돌 테
        for z in range(cz - 10, cz + 11):
            d = math.hypot(x, z - cz)
            if 6.5 < d <= 7.5:
                b.set(x, 0, z, 'smooth_stone_slab[type=bottom,waterlogged=false]' if (x + z) % 2 else 'cobblestone_slab[type=bottom,waterlogged=false]')
    room(b, 0, cz - 18, 4, wall=4, slope=0.6, band=('light_blue_wool', 'white_wool'))
    for x in (-1, 1):
        b.set(x, 1, cz - 21, st('candle', candles=3, lit=True, waterlogged=False))
    return b


@_front
def t_hall(seed=1716):
    """장로 회관 → 큰 모임 천막(반지름 14): 안쪽 둘레 걸상, 북쪽 상석, 기둥 넷, 문 셋 칸."""
    b = Build('유목 모임 큰 천막', seed)
    R = 14; cz = -1 - R - 3
    top = ger(b, 0, cz, R, wall=6, slope=0.45, inside=False, band=('red_wool', 'yellow_wool'))
    for (x, y, z), v in list(b.b.items()):                              # 천창 나무 테 밑 펠트 턱(테가 지붕과 면으로 이어지게)
        if y == top and v == 'stripped_spruce_log' and (x, top - 1, z) not in b.b:
            b.set(x, top - 1, z, 'white_wool')
    for x in (-1, 1):                                                  # 문 셋 칸(가운데 문 + 양옆 열린 칸 → 큰 입구)
        for y in (1, 2):
            b.set(x, y, cz + R, None)
    door(b, -1, 1, cz + R, 'south', 'acacia', hinge='right'); door(b, 1, 1, cz + R, 'south', 'acacia', hinge='left')
    for (x, z) in ((-4, cz - 4), (4, cz - 4), (-4, cz + 4), (4, cz + 4)):
        for y in range(1, top):
            b.set(x, y, z, 'stripped_spruce_log')
    for k in range(48):                                                 # 둘레 걸상(문 앞 비움)
        a = 2 * math.pi * k / 48
        x = round((R - 2) * math.cos(a)); z = round((R - 2) * math.sin(a))
        if z > R - 5 and abs(x) < 4:
            continue
        b.set(x, 1, cz + z, stairs('spruce', 'south' if z < 0 else 'north') if abs(z) > abs(x) else stairs('spruce', 'east' if x < 0 else 'west'))
    for x in range(-2, 3):                                              # 상석(북쪽) 단
        b.set(x, 1, cz - R + 3, slab('spruce', 'top'))
    b.set(0, 2, cz - R + 3, stairs('spruce', 'south'))
    for x in (-3, 3):
        b.set(x, 1, cz - R + 3, st('lantern', hanging=False, waterlogged=False))
    for x in range(-6, 7):
        for z in range(cz - 6, cz + 7):
            if math.hypot(x, z - cz) <= 6.2:
                b.set(x, 1, z, 'red_carpet' if math.hypot(x, z - cz) > 4.5 else ('yellow_carpet' if (x + z) % 2 else 'orange_carpet'))
    b.set(0, 1, cz, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    for z in range(cz - 2, cz + 3):
        for x in range(-2, 3):
            if (x, z) != (0, cz) and math.hypot(x, z - cz) < 1.5:
                b.set(x, 1, z, 'cobblestone_slab[type=bottom,waterlogged=false]')
    for (x, z) in ((-8, cz), (8, cz), (0, cz - 8), (0, cz + 8)):
        b.set(x, top - 3, z, lantern(True))
        for y in range(top - 2, top):
            b.set(x, y, z, st('iron_chain', axis='y', waterlogged=False))
    _lamps(b, 0, cz, R, fr=0.62, n=10)
    for s in (-1, 1):                                                   # 문 앞 깃 장대
        _pole(b, s * 4, cz + R + 2, 7, 'red_wool')
    return b


@_front
def t_sunplaza(seed=1723):
    """해 광장 → 둥근 다진 흙 마당, 가운데 돌무지, 둘레 깃 장대 8개와 깃발 줄, 앉을 통나무."""
    b = Build('유목 모임 마당', seed)
    R = 13; cz = -1 - R
    for x in range(-R, R + 1):
        for z in range(cz - R, cz + R + 1):
            d = math.hypot(x, z - cz)
            if d <= R + 0.4:
                b.set(x, -1, z, 'coarse_dirt' if (x * 3 + z) % 5 else 'gravel')
            if R - 1.2 < d <= R + 0.4:
                b.set(x, -1, z, 'cobblestone')
    _ovoo(b, 0, cz, r=2.8, h=4)
    pts = []
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        x = round((R - 2) * math.cos(a)); z = cz + round((R - 2) * math.sin(a))
        _pole(b, x, z, 6, FLAGS[k % 5]); pts.append((x, z))
    for k in range(8):
        _flagline(b, pts[k], pts[(k + 1) % 8], 6)
    for k in range(6):
        a = 2 * math.pi * k / 6
        x = round(7 * math.cos(a)); z = cz + round(7 * math.sin(a))
        ax = 'x' if abs(math.sin(a)) > 0.7 else 'z'
        for d in (-1, 0, 1):
            b.set(x + (d if ax == 'x' else 0), 0, z + (d if ax == 'z' else 0), st('stripped_spruce_log', axis=ax))
    return b


# ---------------------------------------------------------------- 일터
@_front
def t_trade(seed=1705):
    """교역소 → 장터: 줄무늬 차양 판매대 넷 + 뒤 짐 천막, 짐 궤짝·라마 말뚝."""
    b = Build('유목 장터', seed)
    room(b, 0, -22, 7, band=('yellow_wool', 'orange_wool'))
    cols = [('orange_wool', 'white_wool'), ('light_blue_wool', 'white_wool'), ('yellow_wool', 'red_wool'), ('green_wool', 'white_wool')]
    goods = [('barrel', 'hay_block'), ('decorated_pot[cracked=false,facing=south,waterlogged=false]', 'white_wool'), ('melon', 'pumpkin'), ('chest[facing=south,type=single,waterlogged=false]', 'barrel')]
    for i, x0 in enumerate((-17, -9, 5, 13)):
        _stall(b, x0, -8, 5, 4, cols[i], goods[i])
    for x in (-20, 20):
        _llama_post(b, x, -3)
    for i, x in enumerate(range(-3, 4)):
        b.set(x, 0, -5, slab('spruce'))
    return b


@_front
def t_smithy(seed=1706):
    """대장간 → 천막 + 옆 열린 화덕 차양(통나무 기둥 + 펠트 지붕), 화덕·모루·숫돌, 장작·숯 더미."""
    b = Build('유목 대장 천막', seed)
    cz = -12
    room(b, -6, cz, 7, band=('red_wool', 'orange_wool'))
    x0, x1, z0, z1 = 3, 13, cz - 4, cz + 5
    for (x, z) in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        for y in range(0, 5):
            b.set(x, y, z, 'stripped_spruce_log')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, 5, z, 'gray_wool' if (x + z) % 3 else 'light_gray_wool')
            b.set(x, -1, z, 'coarse_dirt' if (x + z) % 2 else 'gravel')
    forge(b, 8, 0, z0 + 2, mat='cobblestone')
    for y in range(1, 6):
        b.set(8, y + 1, z0 + 1, 'cobblestone') if y < 4 else None
    for y in range(5, 9):
        b.set(8, y, z0 + 1, 'cobblestone_wall')
    b.set(8, 5, z0 + 1, 'cobblestone')
    smith_tools(b, 7, 0, z0 + 6, 'south')
    _woodpile(b, x1 + 2, z0, 3); _woodpile(b, x1 + 2, z0 + 2, 3)
    b.set(x1 + 2, 0, z0 + 5, 'coal_block'); b.set(x1 + 3, 0, z0 + 5, 'coal_block')
    return b


@_front
def t_kitchen(seed=1707):
    """부엌집 → 천막 + 문 앞 솥걸이 둘, 훈연대, 장작, 물통."""
    b = Build('유목 부엌 천막', seed)
    cz = -13
    room(b, 0, cz, 8, band=('orange_wool', 'yellow_wool'))
    zb = cz - 6
    for x in range(-3, 4):
        if x != 0 and abs(x) != 1:
            b.set(x, 1, zb, st('smoker', facing='south', lit=True) if x % 2 else 'barrel[facing=up,open=false]')
    b.set(-5, 1, cz - 3, 'water_cauldron[level=3]'); b.set(5, 1, cz - 3, st('crafting_table'))
    _tripod(b, -6, -3); _tripod(b, 6, -3)
    _rack(b, 11, cz - 2, 3)
    _woodpile(b, -13, cz, 4)
    return b


@_front
def t_alchemy(seed=1708):
    """약초 연구소 → 쪽빛 띠 천막: 양조대·약초 화분 줄, 바깥 약초 말림 시렁."""
    b = Build('유목 약초 천막', seed)
    cz = -12
    room(b, 0, cz, 7, band=('blue_wool', 'purple_wool'))
    alchemy_table(b, -2, 1, cz - 5, 5)
    for x in (-4, 4):
        b.set(x, 1, cz - 3, 'bookshelf')
    for x0, z0 in ((-14, cz - 3), (9, cz - 3)):
        for x in (x0, x0 + 4):
            for y in range(0, 3):
                b.set(x, y, z0, 'spruce_fence')
        for x in range(x0 + 1, x0 + 4):
            b.set(x, 2, z0, 'spruce_fence')
            b.set(x, 1, z0, ('azalea_leaves[persistent=true,distance=1,waterlogged=false]', 'flowering_azalea_leaves[persistent=true,distance=1,waterlogged=false]')[x % 2])
    for x in (-3, 3):
        b.set(x, 0, -2, 'flower_pot')
    return b


@_front
def t_shop(seed=1709):
    """상점 → 천막 앞에 차양 판매대."""
    b = Build('유목 가게 천막', seed)
    cz = -15
    room(b, 0, cz, 6, band=('light_blue_wool', 'yellow_wool'))
    _stall(b, -7, cz + 8, 5, 4, ('yellow_wool', 'white_wool'), ('barrel', 'composter'))
    _stall(b, 3, cz + 8, 5, 4, ('light_blue_wool', 'white_wool'), ('decorated_pot[cracked=false,facing=south,waterlogged=false]', 'chest[facing=south,type=single,waterlogged=false]'))
    for x in range(-1, 2):
        for z in range(cz + 7, cz + 13):
            b.set(x, 0, z, slab('spruce'))
    return b


@_front
def t_granary(seed=1710):
    """곡물 창고 → 통나무 다리 위에 올린 곳간 천막 둘(쥐·물 피함) + 건초 더미, 오름 계단."""
    b = Build('유목 곳간', seed)
    for i, cx in enumerate((-8, 8)):
        cz = -14; fy = 3; R = 5
        for x in range(cx - R - 1, cx + R + 2):
            for z in range(cz - R - 1, cz + R + 2):
                if math.hypot(x - cx, z - cz) <= R + 1.2:
                    b.set(x, fy, z, 'spruce_planks')
        for (dx, dz) in ((-4, -4), (4, -4), (-4, 4), (4, 4), (0, -5), (0, 5), (-5, 0), (5, 0)):
            for y in range(0, fy):
                b.set(cx + dx, y, cz + dz, 'stripped_spruce_log')
        room(b, cx, cz, R, y0=fy, wall=4, slope=0.6, band=('yellow_wool', 'orange_wool'))
        for x in range(cx - R + 2, cx + R - 1):
            for z in range(cz - 3, cz):
                if abs(x - cx) > 1:
                    b.set(x, fy + 1, z, 'hay_block')
        for k in range(fy):                                             # 문 앞 계단
            for x in (cx - 1, cx, cx + 1):
                b.set(x, fy - 1 - k, cz + R + 2 + k, stairs('spruce', 'north'))
                for y in range(0, fy - 1 - k):
                    b.set(x, y, cz + R + 2 + k, 'spruce_planks')
            for x in (cx - 1, cx, cx + 1):                              # 마지막 단도 계단(14-3 검토: 판자 한 칸 뛰기)
                b.set(x, fy, cz + R + 1, stairs('spruce', 'north'))
    for (x, z) in ((-2, -3), (0, -3), (2, -3), (-1, -4), (0, -4), (1, -4)):
        b.set(x, 0, z, 'hay_block')
    b.set(0, 1, -4, 'hay_block')
    return b


@_front
def t_weaver(seed=1717):
    """직조 공방 → 천막 + 바깥 차양 아래 베틀 셋, 색실 시렁 셋."""
    b = Build('유목 베 짜는 천막', seed)
    cz = -14
    room(b, 0, cz, 8, band=('red_wool', 'light_blue_wool'))
    for x in (-4, 0, 4):
        b.set(x, 1, cz - 6, st('loom', facing='south'))
    _awning(b, 10, 16, cz - 3, cz + 3, 4, ('light_blue_wool', 'orange_wool', 'yellow_wool'))
    for z in (cz - 1, cz + 1):
        for x in (12, 14):
            b.set(x, 0, z, st('loom', facing='west'))
    for k, z0 in enumerate((cz - 6, cz, cz + 6)):
        _rack(b, -18, z0, 4)
    return b


@_front
def t_pottery(seed=1718):
    """도자기 공방 → 천막 + 흙벽돌 가마(둥근 지붕·연기 굴뚝), 항아리 줄."""
    b = Build('유목 그릇 천막', seed)
    cz = -12
    room(b, -5, cz, 7, band=('orange_wool', 'brown_wool'))
    kx, kz = 10, cz
    for x in range(kx - 3, kx + 4):
        for z in range(kz - 3, kz + 4):
            for y in range(0, 5):
                r = math.sqrt((x - kx) ** 2 + (z - kz) ** 2 + max(0, y - 1) ** 2 * 1.6)
                if r <= 3.4:
                    b.set(x, y, z, 'bricks' if r > 2.4 else 'air')
    b.set(kx, 0, kz, 'magma_block'); b.set(kx, 1, kz, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    for y in (1, 2):
        b.set(kx, y, kz + 3, None)
    b.set(kx, 1, kz + 3, st('iron_bars', north=False, south=False, east=True, west=True, waterlogged=False))
    for y in range(4, 7):
        b.set(kx, y, kz - 2, 'bricks')
    b.set(kx, 3, kz - 2, 'bricks')
    for i, x in enumerate(range(3, 16, 2)):
        b.set(x, 0, -3, st('decorated_pot', cracked=False, facing='south', waterlogged=False))
    b.set(-5, 1, cz - 5, st('crafting_table')); b.set(-3, 1, cz - 5, 'clay'); b.set(-7, 1, cz - 5, 'clay')
    return b


@_front
def t_library(seed=1720):
    """바람 서고 → 천막 안 둘레 책장·독서대, 가운데 낮은 상."""
    b = Build('유목 글 천막', seed)
    R = 8; cz = -1 - R - 1
    room(b, 0, cz, R, band=('blue_wool', 'light_blue_wool'))
    for k in range(40):
        a = 2 * math.pi * k / 40
        x = round((R - 1) * math.cos(a)); z = round((R - 1) * math.sin(a))
        if z > R - 4 and abs(x) < 3:
            continue
        b.set(x, 1, cz + z, 'bookshelf'); b.set(x, 2, cz + z, 'chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]' if z > 0 else 'bookshelf')
    for x in (-3, 3):
        b.set(x, 1, cz - 2, st('lectern', facing='south', has_book=False, powered=False))
    b.set(0, 1, cz + 3, slab('spruce', 'top'))
    return b


@_front
def t_inn(seed=1715):
    """여관 → 큰 천막(침상 여럿) + 양옆 작은 객실 천막 둘 + 말뚝."""
    b = Build('유목 손님 천막', seed)
    cz = -17
    ger(b, 0, cz, 12, wall=5, slope=0.5, band=('yellow_wool', 'red_wool'))
    _lamps(b, 0, cz, 12)
    for s in (-1, 1):
        ger(b, s * 19, cz + 5, 5, wall=4, slope=0.55, band=('red_wool', 'yellow_wool'))
    for x in (-8, -5, 5, 8):
        _llama_post(b, x, -3)
    _deck(b, -1, 1, cz + 13, -1)
    _woodpile(b, 15, cz - 8, 4)
    return b


# ---------------------------------------------------------------- 마을 시설
@_front
def t_gate(seed=1711):
    """마을 문 → 통나무 두 기둥 + 가로대 + 펠트 깃 천, 양옆 작은 돌무지."""
    b = Build('유목 마을 어귀', seed)
    z = -4
    for x in (-4, 4):
        for y in range(0, 9):
            b.set(x, y, z, 'stripped_spruce_log')
        b.set(x, 9, z, 'light_blue_wool')
    for x in range(-5, 6):
        b.set(x, 8, z, st('stripped_spruce_log', axis='x'))
        b.set(x, 7, z, st('spruce_trapdoor', facing='south', half='top', open=False, powered=False, waterlogged=False)) if abs(x) < 4 else None
    for x in range(-3, 4):
        b.set(x, 6, z, FLAGS[(x + 3) % 5])
        if abs(x) <= 1:
            b.set(x, 5, z, FLAGS[(x + 4) % 5])
    for s in (-1, 1):
        _ovoo(b, s * 9, z, r=2.0, h=3)
        _flagline(b, (s * 4, z), (s * 9, z), 8)
    return b


@_front
def t_watchtower(seed=1712):
    """바람 망루 → 네 통나무 기둥 높은 망대(사다리), 위 펠트 원뿔 지붕, 깃."""
    b = Build('유목 망대', seed)
    cz = -6; H = 14
    for (x, z) in ((-3, cz - 3), (3, cz - 3), (-3, cz + 3), (3, cz + 3)):
        for y in range(0, H + 1):
            b.set(x, y, z, 'stripped_spruce_log')
    for y in (4, 9):                                                    # 가새 띠
        for x in range(-2, 3):
            b.set(x, y, cz - 3, st('spruce_fence')); b.set(x, y, cz + 3, st('spruce_fence'))
        for z in range(cz - 2, cz + 3):
            b.set(-3, y, z, st('spruce_fence')); b.set(3, y, z, st('spruce_fence'))
    for x in range(-4, 5):                                              # 망대 마루 + 난간
        for z in range(cz - 4, cz + 5):
            b.set(x, H, z, 'spruce_planks')
            if (abs(x) == 4 or abs(z - cz) == 4) and not (x == 0 and z == cz + 4):
                b.set(x, H + 1, z, 'spruce_fence')
    for x in range(-1, 2):
        for z in range(cz + 1, cz + 3):
            b.set(x, H, z, None) if (x, z) == (0, cz + 2) else None
    for y in range(0, H):                                               # 사다리 등받이 기둥(14-3 검토: 사다리 뒤 빈칸)
        b.set(0, y, cz + 1, 'stripped_spruce_log')
    ladder_up(b, 0, cz + 2, 0, H, 'south')
    b.set(0, H, cz + 2, st('spruce_trapdoor', facing='north', half='top', open=True, powered=False, waterlogged=False))
    for (x, z) in ((-3, cz + 3), (3, cz + 3), (-3, cz - 3), (3, cz - 3)):
        for y in range(H + 1, H + 4):
            b.set(x, y, z, 'spruce_fence')
    for x in range(-5, 6):                                              # 원뿔 지붕
        for z in range(cz - 5, cz + 6):
            r = math.hypot(x, z - cz)
            if r <= 5.4:
                y = H + 4 + int(round((5.4 - r) * 0.7))
                b.set(x, y, z, 'light_blue_wool' if r > 4.6 else 'white_wool')
                for yy in range(H + 4, y):
                    if r > 4.4:
                        continue
                    b.set(x, yy, z, 'white_wool')
    _pole(b, 0, cz, 3, 'red_wool', y0=H + 8)
    b.set(0, H + 3, cz, lantern(True))
    return b


@_front
def t_fountain(seed=1713):
    """물길 샘 → 돌 테 우물 + 통나무 도르래 틀·펠트 덮개, 양옆 나무 물통."""
    b = Build('유목 우물', seed)
    cz = -6
    for x in range(-3, 4):
        for z in range(cz - 3, cz + 4):
            d = math.hypot(x, z - cz)
            if d <= 3.3:
                b.set(x, -1, z, 'cobblestone')
                if d > 1.6:
                    b.set(x, 0, z, 'mossy_cobblestone' if (x + z) % 2 else 'cobblestone')
                else:
                    b.set(x, 0, z, 'water'); b.set(x, -1, z, 'water'); b.set(x, -2, z, 'cobblestone')
    for x in (-3, 3):
        for y in range(1, 5):
            b.set(x, y, cz, 'stripped_spruce_log')
    for x in range(-3, 4):
        b.set(x, 5, cz, st('stripped_spruce_log', axis='x'))
    for x in range(-4, 5):
        for z in (cz - 1, cz + 1):
            b.set(x, 5, z, 'white_wool' if abs(x) < 4 else 'light_blue_wool')
    b.set(0, 4, cz, st('iron_chain', axis='y', waterlogged=False)); b.set(0, 3, cz, st('lantern', hanging=True, waterlogged=False))
    for s in (-1, 1):                                                   # 물통(나무 홈통)
        for z in range(cz - 1, cz + 2):
            b.set(s * 6, 0, z, 'spruce_planks'); b.set(s * 7, 0, z, 'spruce_planks')
        b.set(s * 6, 1, cz, 'water_cauldron[level=3]')
    return b


@_front
def t_observatory(seed=1714):
    """달 관측소 → 천막 + 옆 높은 나무 별 보는 단(계단), 단 위 둥근 펠트 차양·망원 장대."""
    b = Build('유목 별 보는 단', seed)
    cz = -12
    room(b, -7, cz, 6, band=('blue_wool', 'white_wool'))
    px, pz, H = 12, cz - 2, 7                                           # 14-3 검토: 단을 동쪽으로(계단 밑단이 천막 벽에 깔림)
    for x in range(px - 3, px + 4):
        for z in range(pz - 3, pz + 4):
            b.set(x, H, z, 'spruce_planks')
            if (abs(x - px) == 3 or abs(z - pz) == 3) and not (x == px - 3 and z == pz + 1) and not (x == px - 3 and z == pz):
                b.set(x, H + 1, z, 'spruce_fence')
    for (dx, dz) in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        for y in range(0, H):
            b.set(px + dx, y, pz + dz, 'stripped_spruce_log')
    for k in range(H + 1):                                              # 서쪽에서 오르는 계단 y0–H(맨 윗단이 단 가장자리 옆)
        x = px - 4 - (H - k)
        b.set(x, k, pz + 1, stairs('spruce', 'east')); b.set(x, k, pz, stairs('spruce', 'east'))
        for y in range(0, k):
            b.set(x, y, pz + 1, 'spruce_planks'); b.set(x, y, pz, 'spruce_planks')
    for y in range(H + 1, H + 4):
        b.set(px + 2, y, pz - 2, 'spruce_fence')
    b.set(px + 2, H + 4, pz - 2, st('lightning_rod', facing='north', powered=False, waterlogged=False))
    b.set(px + 1, H + 1, pz - 1, st('lectern', facing='south', has_book=False, powered=False))
    b.set(px - 2, H + 1, pz - 2, st('lantern', hanging=False, waterlogged=False))
    return b


@_front
def t_llama(seed=1719):
    """라마 우리 → 넓은 울 + 북쪽 펠트 차양 쉼터, 건초·물통, 짐 안장 시렁."""
    b = Build('유목 라마 울', seed)
    x0, x1, z0, z1 = -14, 14, -26, -2
    _pen(b, x0, x1, z0, z1)
    _awning(b, x0 + 1, x0 + 11, z0 + 1, z0 + 5, 4, ('white_wool', 'light_gray_wool'))
    for (x, z) in ((x0 + 2, z0 + 2), (x0 + 3, z0 + 2), (x0 + 2, z0 + 3), (x0 + 5, z0 + 2), (x0 + 6, z0 + 2)):
        b.set(x, 0, z, 'hay_block')
    b.set(x0 + 2, 1, z0 + 2, 'hay_block')
    for x in range(x1 - 6, x1 - 1):
        b.set(x, 0, z0 + 2, 'water_cauldron[level=3]' if x % 2 else 'spruce_planks')
    _rack(b, x1 - 8, z0 + 8, 4)
    for x in (x0 + 4, x1 - 4):
        _pole(b, x, z1 + 1, 4, 'light_blue_wool')
    return b


@_front
def t_glider(seed=1721):
    """활공 발판 → 통나무 다리 위 긴 나무 내리닫이(남쪽 끝이 높음), 오름 계단, 연(펠트 날개 틀) 둘."""
    b = Build('유목 연 날리는 단', seed)
    L, H = 14, 6
    prev = None
    for z in range(-L - 1, 0):                                          # 북쪽 낮은 끝 → 남쪽 높은 끝
        k = (z + L + 1)
        y = 1 + int(k * (H - 1) / L)
        rise = prev is not None and y > prev; prev = y                    # 14-3 검토: 오르는 첫 칸은 계단(뛰지 않고 걸음)
        for x in range(-2, 3):
            b.set(x, y, z, stairs('spruce', 'south') if rise and abs(x) < 2 else 'spruce_planks')
            if abs(x) == 2:
                b.set(x, y + 1, z, 'spruce_fence')
        if k % 4 == 0 or z == -1:
            for x in (-2, 2):
                for yy in range(0, y):
                    b.set(x, yy, z, 'stripped_spruce_log')
    for x in range(-1, 2):                                              # 남쪽 끝 열린 문턱
        b.set(x, H + 1, -1, None)
    for k in range(2):                                                  # 북쪽 끝 오름
        b.set(-1, k, -L - 2 - (1 - k), stairs('spruce', 'south')); b.set(0, k, -L - 2 - (1 - k), stairs('spruce', 'south')); b.set(1, k, -L - 2 - (1 - k), stairs('spruce', 'south'))
    b.set(-1, 0, -L - 2, 'spruce_planks'); b.set(0, 0, -L - 2, 'spruce_planks'); b.set(1, 0, -L - 2, 'spruce_planks')
    for s in (-1, 1):                                                   # 세워 둔 연(펠트 날개)
        x0 = s * 6
        for y in range(0, 6):
            b.set(x0, y, -8, 'spruce_fence')
        for dx in range(-3, 4):
            for y in range(3, 6):
                if abs(dx) <= 6 - y + 1:
                    b.set(x0 + dx, y, -9, ('white_wool', 'light_blue_wool', 'orange_wool')[(abs(dx) + y) % 3])
    return b


@_front
def t_belltower(seed=1724):
    """바람 종탑 → 세 통나무 기둥 틀 꼭대기에 종, 펠트 작은 지붕, 깃 끈."""
    b = Build('유목 종 틀', seed)
    cz = -5; H = 9
    legs = [(-3, cz + 2), (3, cz + 2), (0, cz - 3)]
    for (x, z) in legs:
        for y in range(0, H):
            b.set(x, y, z, 'stripped_spruce_log')
    for x in range(-3, 4):
        b.set(x, H, cz + 2, st('stripped_spruce_log', axis='x'))
    for z in range(cz - 3, cz + 3):
        b.set(0, H, z, st('stripped_spruce_log', axis='z'))
    b.set(0, H - 1, cz, st('bell', attachment='ceiling', facing='south', powered=False))
    for x in range(-4, 5):
        for z in range(cz - 4, cz + 4):
            r = math.hypot(x, z - cz)
            if r <= 4.3:
                yt = H + 1 + int((4.3 - r) * 0.6)
                for yy in range(H + 1, yt + 1):
                    b.set(x, yy, z, 'white_wool' if r < 3.5 or yy < yt else 'light_blue_wool')
    for (x, z) in legs:
        b.set(x, 3, z, FLAGS[(x + z) % 5])
    return b


DESIGNS_BY_KEY = {
    'maya_house_s': ('유목 작은 천막집', t_house_s), 'maya_house_m': ('유목 중간 천막집(곳간 천막)', t_house_m), 'maya_house_l': ('유목 큰 천막집(곁 천막 둘·마당 울)', t_house_l),
    'maya_shrine': ('유목 하늘 제단(돌무지·기도 깃발)', t_shrine), 'maya_trade': ('유목 장터(차양 판매대 넷)', t_trade), 'maya_smithy': ('유목 대장 천막(화덕 차양)', t_smithy),
    'maya_kitchen': ('유목 부엌 천막(솥걸이)', t_kitchen), 'maya_alchemy': ('유목 약초 천막', t_alchemy), 'maya_shop': ('유목 가게 천막', t_shop),
    'maya_granary': ('유목 곳간(다리 위 천막 둘)', t_granary), 'maya_gate': ('유목 마을 어귀(깃 기둥 문)', t_gate), 'maya_watchtower': ('유목 망대', t_watchtower),
    'maya_fountain': ('유목 우물', t_fountain), 'maya_observatory': ('유목 별 보는 단', t_observatory), 'maya_inn': ('유목 손님 천막', t_inn),
    'maya_hall': ('유목 모임 큰 천막', t_hall), 'maya_weaver': ('유목 베 짜는 천막', t_weaver), 'maya_pottery': ('유목 그릇 천막(가마)', t_pottery),
    'maya_llama': ('유목 라마 울', t_llama), 'maya_library': ('유목 글 천막', t_library), 'maya_glider': ('유목 연 날리는 단', t_glider),
    'maya_sunplaza': ('유목 모임 마당', t_sunplaza), 'maya_belltower': ('유목 종 틀', t_belltower),
}
