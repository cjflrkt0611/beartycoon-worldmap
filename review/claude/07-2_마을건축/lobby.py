"""로비마을 건물 20종 + 분수(개수 밖) + 골목 구역 시안.

컨셉(사용자 11/18): 목조를 바탕으로 한 중세 성 아래 시가지. 건물이 서로 붙어 있고, 골목길을 탐험하는 느낌. 분수.
모티브는 시간의 오카리나의 성 아래 시내 '분위기'(빽빽한 목조 시가지·광장 분수·좁은 골목)만 참고하고, 배치·건물은 새로 짰다.

공통 규칙
- 앞(남쪽, +Z)이 길. 옆벽은 이웃과 맞붙는 벽이라 창·덧문·처마가 옆으로 나가지 않는다 → 가로로 줄지어 붙일 수 있다.
- 1층: 돌 밑단 + 나무(판자·통나무 뼈대) / 2층부터: 짙은 나무 뼈대 + 회벽, 한 층 올라갈 때마다 길 쪽으로 1칸 내밀기(목조 돌출층).
- 지붕: 가문비·짙은 참나무·맹그로브(붉은 기와빛) 나무 계단. 굴뚝 연기, 창 덧문·꽃상자, 매단 간판·깃발.
- 원점 = 앞 가운데 문 앞 땅 위 칸.
"""
import math
from kit2 import (Build, st, stairs, slab, log, lantern, chain, candle, name_of, FULL, foundation, fill, clear, walls,
                  band, door, opening, column, disk, ring, cylinder, M, win, banner, hang_sign, chimney, frame_walls,
                  cook_spot, forge, smith_tools, alchemy_table, barrels, crates, paste, rot_xz)

STONE = {'cobblestone': 3, 'stone_bricks': 2, 'mossy_cobblestone': 1, 'andesite': 1}
PAVE = {'cobblestone': 4, 'stone': 2, 'andesite': 2, 'mossy_cobblestone': 1, 'gravel': 1}
WATER = st('water', level=0)

STYLE_SHIFT = 0   # 시가지에서 같은 건물을 여러 번 쓸 때 색 조합을 바꾼다
GRASS = 'grass_block[snowy=false]'
STYLES = [  # (뼈대, 회벽, 1층 판자, 지붕)
    ('dark_oak_log', 'white_terracotta', 'oak_planks', 'spruce'),
    ('spruce_log', 'calcite', 'spruce_planks', 'dark_oak'),
    ('dark_oak_log', 'white_terracotta', 'spruce_planks', 'mangrove'),
    ('stripped_dark_oak_log', 'pale_oak_planks', 'oak_planks', 'dark_oak'),
    ('spruce_log', 'white_terracotta', 'oak_planks', 'mangrove'),
    ('dark_oak_log', 'calcite', 'oak_planks', 'spruce'),
]


# ---------------- 지붕(옆으로 처마가 나가지 않게) ----------------
def roof(b, x0, z0, x1, z1, y, mat, axis='z', ends=1, eaves=0, gable_mat=None):
    """axis='z': 용마루가 앞뒤(박공 삼각형이 길 쪽). axis='x': 용마루가 옆으로(처마가 길 쪽).
    ends: 박공 쪽 내밈, eaves: 처마 쪽 내밈. 반환 = 용마루 높이."""
    if axis == 'z':
        lo0, hi0, a0, a1 = x0 - eaves, x1 + eaves, z0 - ends, z1 + ends
    else:
        lo0, hi0, a0, a1 = z0 - eaves, z1 + eaves, x0 - ends, x1 + ends
    k = 0
    gm = M(b, gable_mat) if gable_mat else None
    while lo0 + k <= hi0 - k:
        lo, hi, yy = lo0 + k, hi0 - k, y + k
        for a in range(a0, a1 + 1):
            if lo == hi:
                pts = [(lo, slab(mat))]
            else:
                f_lo, f_hi = ('east', 'west') if axis == 'z' else ('south', 'north')
                pts = [(lo, stairs(mat, f_lo)), (hi, stairs(mat, f_hi))]
            for c, s_ in pts:
                b.set(*((c, yy, a) if axis == 'z' else (a, yy, c)), s_)
        if gm:
            for c in range(max(lo + 1, x0 if axis == 'z' else z0), min(hi - 1, x1 if axis == 'z' else z1) + 1):
                for a in ((z0, z1) if axis == 'z' else (x0, x1)):
                    b.set(*((c, yy, a) if axis == 'z' else (a, yy, c)), gm())
        k += 1
    return y + k - 1


# ---------------- 기본 집 ----------------
def townhouse(name, seed, W, D, floors=(5, 4, 4), style=0, jetty=1, ground='planks', roof_axis='z', door_x=None,
              shop=None, win_every=3, chim=True, back_door=True, jmax=2, deco=True):
    """붙여 짓는 목조 집. 반환 (b, info). b는 아직 원점 이동 전(땅 x 0..W-1, z 0..D-1, 앞 z=D-1)."""
    b = Build(name, seed)
    frame, plaster, planks, rmat = STYLES[(style + STYLE_SHIFT) % len(STYLES)]
    foundation(b, 0, 0, W - 1, D - 1, 2, STONE, planks)
    ys, z1s = [], []
    y = 0
    for i, h in enumerate(floors):
        e = min(i, jmax) * jetty
        z1 = D - 1 + e
        ys.append(y); z1s.append(z1)
        if i == 0:
            if ground == 'stone':
                walls(b, 0, 0, W - 1, z1, y, y + h - 1, STONE, corner=log(frame))
            else:
                frame_walls(b, 0, 0, W - 1, z1, y, y + h - 1, frame, planks, every=3)
                band(b, 0, 0, W - 1, z1, y, STONE)
        else:
            frame_walls(b, 0, 0, W - 1, z1, y, y + h - 1, frame, plaster, every=3, sill=False)
            # 내민 층 받침: 아래층 앞벽 위 들보 끝 + 까치발
            if e > (min(i - 1, jmax) * jetty):
                for x in range(0, W):
                    b.set(x, y - 1, z1, log(frame, 'z'))
                for x in range(0, W, 3):
                    b.set(x, y - 2, z1, stairs('spruce', 'north', 'top'))
                b.set(W - 1, y - 2, z1, stairs('spruce', 'north', 'top'))
        # 층 바닥(다음 층)
        fill(b, 1, y + h - 1, 1, W - 2, y + h - 1, z1 - 1, planks)
        y += h
    top = y - 1
    info = dict(W=W, D=D, ys=ys, z1s=z1s, top=top, frame=frame, plaster=plaster, planks=planks, rmat=rmat)
    # 문
    dx = W // 2 if door_x is None else door_x
    if shop:
        sx0, sx1 = shop
        clear(b, sx0, 1, D - 1, sx1, 2, D - 1)
        for x in range(sx0, sx1 + 1):
            b.set(x, 0, D - 1, planks)
            b.set(x, 3, D, st(f'{rmat}_trapdoor', facing='south', half='top', open=False, powered=False, waterlogged=False))
        for x in (sx0 - 1, sx1 + 1):
            if 0 <= x < W:
                b.set(x, 1, D - 1, log(frame)); b.set(x, 2, D - 1, log(frame))
    door(b, dx, 0, D - 1, 'south', 'spruce' if rmat != 'dark_oak' else 'dark_oak')
    if back_door:
        door(b, max(1, W // 2 - 1), 0, 0, 'north', 'spruce')
    # 창(앞·뒤만)
    for i, (y0, z1) in enumerate(zip(ys, z1s)):
        h = floors[i]
        wy = y0 + 1 if i == 0 else y0 + 1
        wh = 2 if h >= 4 else 1
        for x in range(2, W - 2, win_every):
            if i == 0 and (abs(x - dx) <= 1 or (shop and shop[0] - 1 <= x <= shop[1] + 1)):
                continue
            if (x, wy, z1) in b.b and name_of(b.b[(x, wy, z1)]).endswith('_log'):
                pass
            win(b, x, wy, z1, 'south', h=wh, shutter='spruce' if (i and deco) else None, box=('spruce' if (i and deco) else None))
            if (x, wy, 0) in b.b and not (back_door and abs(x - max(1, W // 2 - 1)) <= 1 and i == 0):
                win(b, x, wy, 0, 'north', h=wh)
    # 지붕
    if roof_axis == 'z':
        ridge = roof(b, 0, 0, W - 1, z1s[-1], top + 1, rmat, 'z', ends=1, eaves=0, gable_mat=plaster)
        # 박공 창
        if W >= 7:
            win(b, W // 2, top + 2, z1s[-1], 'south', h=2 if ridge - top > 4 else 1)
    else:
        ridge = roof(b, 0, 0, W - 1, z1s[-1], top + 1, rmat, 'x', ends=0, eaves=1, gable_mat=plaster)
    info['ridge'] = ridge
    # 사다리(서쪽 벽 안)
    for yy in range(0, top):
        b.set(1, yy, 2, st('ladder', facing='east', waterlogged=False))
    if chim:
        chimney(b, W - 2, 1, 0, ridge + 1, STONE)
    return b, info


def lamp(b, x, y, z, face):
    """벽 등: 벽에서 튀어나온 짧은 들보 + 매단 등."""
    ox, oz = {'south': (0, 1), 'north': (0, -1), 'east': (1, 0), 'west': (-1, 0)}[face]
    b.set(x + ox, y, z + oz, st('spruce_fence'))
    b.set(x + ox, y - 1, z + oz, lantern(True))


def fin(b, info, extra_front=0):
    b.connect()
    b.shift(-(info['W'] // 2), -(info['D'] + extra_front))
    return b


# ================= 필수 기능 5종 =================
def l1_trade(seed=201):
    """무역소(상단 교역관): 폭 17 4층. 1층은 짐 들이는 큰 문 2과 계산대, 박공 위 짐 올리는 들보·도르래·사슬,
    앞 짐 더미, 길드 깃발."""
    W, D = 17, 15
    b, I = townhouse('로비 상단 교역관', seed, W, D, floors=(6, 5, 4, 4), style=0, roof_axis='z', door_x=8, win_every=4)
    for x0 in (2, 12):
        clear(b, x0, 0, D - 1, x0 + 2, 3, D - 1)
        door(b, x0, 0, D - 1, 'south', 'spruce'); door(b, x0 + 2, 0, D - 1, 'south', 'spruce', hinge='right')
    # 계산대·장부
    for x in range(3, 14):
        b.set(x, 0, 7, 'spruce_planks' if x % 4 else 'cartography_table')
    b.set(5, 1, 7, 'lectern[facing=south,has_book=false,powered=false]') if False else None
    b.set(8, 0, 4, 'lectern[facing=south,has_book=false,powered=false]')
    crates(b, 2, 2, n=5); crates(b, 12, 2, n=5); crates(b, 6, 2, n=3)
    # 짐 들보·도르래
    zt = I['z1s'][-1]
    yb = I['ridge'] - 1
    for k in range(0, 3):
        b.set(8, yb, zt + 1 + k if k else zt + 1, log('dark_oak_log', 'z'))
    for y in range(yb - 6, yb):
        b.set(8, y, zt + 3, chain())
    b.set(8, yb - 7, zt + 3, st('barrel', facing='up', open=False))
    clear(b, 7, I['ys'][3] + 1, zt, 9, I['ys'][3] + 2, zt)
    door(b, 8, I['ys'][3] + 1, zt, 'south', 'spruce')
    # 앞 짐 더미 + 깃발
    crates(b, 0, D + 1, n=4); crates(b, 14, D + 1, n=4)
    for x in (1, 15):
        banner(b, x, I['ys'][1] + 2, I['z1s'][1] + 1, 'south', 'blue')
    hang_sign(b, 6, 4, D - 1, 'south')
    return fin(b, I)


def l2_shop(seed=202):
    """상점(잡화점): 1층 넓은 판매 창구(위 덧판 차양), 안 진열 선반(통·상자), 매단 간판, 2층 살림집."""
    W, D = 10, 12
    b, I = townhouse('로비 잡화점', seed, W, D, floors=(5, 4, 4), style=2, roof_axis='z', door_x=7, shop=(1, 5))
    for x in range(1, 6):
        b.set(x, 1, D - 2, st('barrel', facing='up', open=True) if x % 2 else 'spruce_planks')
    for x in range(1, W - 1):
        b.set(x, 0, 2, 'barrel[facing=up,open=false]' if x % 3 else 'chest[facing=south,type=single,waterlogged=false]')
        b.set(x, 1, 2, 'spruce_slab[type=bottom,waterlogged=false]')
    banner(b, 0 + 6, 3, D, 'south', 'yellow') if False else None
    hang_sign(b, 8, 4, D - 1, 'south')
    return fin(b, I)


def l3_kitchen(seed=203):
    """요리 공간(솥단지 식당): 1층 앞이 열린 부엌(모닥불 위 가마솥 3, 훈연기·화덕), 바깥 긴 탁자와 걸상, 2층 식당."""
    W, D = 14, 13
    b, I = townhouse('로비 솥단지 식당', seed, W, D, floors=(5, 4, 4), style=4, roof_axis='x', door_x=11, shop=(1, 8))
    for x in (2, 5, 8):
        cook_spot(b, x, 0, 4)
        b.set(x, 3, 4, 'cobblestone'); b.set(x, 2, 4, None)
    for x in range(1, W - 1):
        b.set(x, 0, 1, 'smoker[facing=south,lit=true]' if x % 4 == 1 else 'furnace[facing=south,lit=false]' if x % 4 == 3 else 'cobblestone')
    for x in range(1, 9):
        b.set(x, 1, D - 1, 'spruce_slab[type=bottom,waterlogged=false]')
    # 바깥 탁자
    for x in range(2, 12):
        b.set(x, 0, D + 2, 'spruce_fence'); b.set(x, 1, D + 2, slab('spruce'))
        if x % 2 == 0:
            b.set(x, 0, D + 1, stairs('spruce', 'south')); b.set(x, 0, D + 3, stairs('spruce', 'north'))
    hang_sign(b, 11, 4, D - 1, 'south')
    barrels(b, [(12, 0, 2), (12, 0, 3), (12, 1, 2)])
    return fin(b, I)


def l4_smithy(seed=204):
    """대장간: 돌 1층(앞 반이 열린 작업장) + 목조 2층. 화덕(모닥불)·큰 돌 굴뚝, 모루·숫돌·대장장이 작업대·물통,
    벽 연장 걸이(사슬), 앞 석탄·쇠 더미."""
    W, D = 13, 13
    b, I = townhouse('로비 대장간', seed, W, D, floors=(6, 4, 4), style=1, ground='stone', roof_axis='x', door_x=10,
                     shop=None, chim=False)
    clear(b, 1, 0, D - 1, 7, 4, D - 1)
    for x in (1, 7):
        fill(b, x, 0, D - 1, x, 4, D - 1, log('spruce_log'))
    for x in range(1, 8):
        b.set(x, 5, D - 1, log('spruce_log', 'x'))
    forge(b, 3, 0, 3, mat='cobblestone', fire='campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    for y in range(2, I['ridge'] + 3):
        for dx in (-1, 0, 1):
            if y < 6 or dx == 0:
                b.set(3 + dx, y, 2, M(b, STONE)())
    b.set(3, I['ridge'] + 3, 2, 'hay_block[axis=y]')
    b.set(3, I['ridge'] + 4, 2, st('campfire', facing='north', lit=True, signal_fire=True, waterlogged=False))
    smith_tools(b, 4, 0, 8)
    b.set(9, 0, 2, 'blast_furnace[facing=south,lit=true]'); b.set(10, 0, 2, 'blast_furnace[facing=south,lit=false]')
    for x in range(8, 12):
        b.set(x, 3, 1, chain()); b.set(x, 4, 1, 'spruce_planks')
    for (x, z, s_) in [(0, D + 1, 'coal_block'), (1, D + 1, 'iron_block'), (0, D + 2, 'coal_block'), (11, D + 1, 'raw_iron_block')]:
        b.set(x, 0, z, s_)
    hang_sign(b, 9, 4, D - 1, 'south')
    return fin(b, I)


def l5_alchemy(seed=205):
    """연금술 연구소: 좁고 높은 4층 집 + 모서리 둥근 망루(뾰족 지붕), 보라색 색유리 돌출창, 양조대·가마솥·책장·자수정."""
    W, D = 10, 13
    b, I = townhouse('로비 연금술 연구소', seed, W, D, floors=(5, 4, 4, 4), style=3, roof_axis='z', door_x=5)
    # 돌출창(2–3층 앞)
    zf = I['z1s'][1] + 1
    for y in range(I['ys'][1], I['ys'][3]):
        for x in range(3, 7):
            b.set(x, y, zf, 'purple_stained_glass_pane' if 3 < x < 6 and y % 4 else 'stripped_dark_oak_log[axis=y]')
    fill(b, 3, I['ys'][3], zf, 6, I['ys'][3], zf, slab(I['rmat']))
    fill(b, 3, I['ys'][1] - 1, zf, 6, I['ys'][1] - 1, zf, stairs('spruce', 'north', 'top'))
    alchemy_table(b, 2, 0, 3, 6)
    b.set(7, 0, 8, 'water_cauldron[level=3]'); b.set(2, 0, 8, 'cauldron')
    fill(b, 8, I['ys'][1], 1, 8, I['ys'][1] + 2, 9, 'bookshelf')
    b.set(4, I['ys'][1], 5, 'lectern[facing=south,has_book=false,powered=false]')
    b.set(5, I['ys'][2], 4, 'amethyst_block'); b.set(5, I['ys'][2] + 1, 4, 'amethyst_cluster[facing=up,waterlogged=false]')
    alchemy_table(b, 3, I['ys'][2], 2, 4)
    # 둥근 망루(뒤 동쪽 모서리 위)
    cx, cz = W - 2, 2
    top = I['top']
    for y in range(top - 3, top + 6):
        for (x, z) in ring(cx, cz, 2):
            b.set(x, y, z, I['plaster'] if y % 4 else log('dark_oak_log'))
    for (x, z) in ((cx, cz + 2), (cx + 2, cz)):
        b.set(x, top + 3, z, 'purple_stained_glass_pane')
    yy = top + 6
    for r in (3, 2, 2, 1, 1):
        for (x, z) in ring(cx, cz, r):
            b.set(x, yy, z, 'mangrove_planks' if r > 1 else 'mangrove_slab[type=bottom,waterlogged=false]')
        yy += 1
    b.set(cx, yy, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    for (x, z) in disk(cx, cz, 1):
        b.set(x, top + 5, z, 'mangrove_planks')
    b.set(cx, top + 6, cz, 'mangrove_planks')
    hang_sign(b, 2, 4, D - 1, 'south')
    return fin(b, I)


# ================= 나머지 15종 =================
def l6_bakery(seed=206):
    """빵집(상점): 판매 창구, 안 돌 화덕(훈연기) + 굴뚝, 밀 자루·빵 선반, 2층 살림집."""
    W, D = 9, 11
    b, I = townhouse('로비 빵집', seed, W, D, floors=(5, 4), style=5, roof_axis='x', door_x=6, shop=(1, 4))
    fill(b, 1, 0, 1, 3, 2, 3, 'cobblestone'); clear(b, 2, 0, 3, 2, 1, 3)
    b.set(2, 0, 3, 'smoker[facing=south,lit=true]')
    for (x, z) in [(6, 2), (7, 2), (7, 3)]:
        b.set(x, 0, z, 'hay_block[axis=y]')
    for x in range(1, 5):
        b.set(x, 1, D - 1, 'spruce_slab[type=bottom,waterlogged=false]')
    hang_sign(b, 6, 4, D - 1, 'south')
    return fin(b, I)


def l7_inn(seed=207):
    """여관: 폭 16 4층, 1층 큰 홀(벽난로·탁자), 2층 앞 나무 발코니, 큰 매단 간판, 지붕창 둘."""
    W, D = 16, 14
    b, I = townhouse('로비 여관', seed, W, D, floors=(6, 4, 4, 4), style=1, roof_axis='x', door_x=7, win_every=3)
    door(b, 8, 0, D - 1, 'south', 'dark_oak', hinge='right')
    for z in range(4, 11, 3):
        for x in range(3, 13, 4):
            b.set(x, 0, z, 'spruce_fence'); b.set(x, 1, z, 'spruce_pressure_plate[powered=false]')
    fill(b, 13, 0, 1, 14, 2, 1, 'cobblestone'); b.set(13, 0, 2, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    # 2층 발코니
    zb = I['z1s'][1] + 1
    for x in range(1, W - 1):
        b.set(x, I['ys'][1] - 1, zb, slab('spruce', 'top'))
        b.set(x, I['ys'][1], zb, 'spruce_fence')
    for x in (1, W - 2):
        for y in range(I['ys'][1] - 2, I['ys'][1] - 1):
            b.set(x, y, zb, stairs('spruce', 'north', 'top'))
    clear(b, 7, I['ys'][1], I['z1s'][1], 8, I['ys'][1] + 1, I['z1s'][1])
    door(b, 7, I['ys'][1], I['z1s'][1], 'south', 'spruce'); door(b, 8, I['ys'][1], I['z1s'][1], 'south', 'spruce', hinge='right')
    hang_sign(b, 4, 4, D - 1, 'south'); hang_sign(b, 11, 4, D - 1, 'south')
    for x in (2, 13):
        banner(b, x, I['ys'][2] + 2, I['z1s'][2] + 1, 'south', 'green')
    return fin(b, I)


def l8_tavern(seed=208):
    """선술집: 1층 돌, 통 줄과 탁자, 앞 바깥 통 탁자, 2층 목조, 붉은 맹그로브 지붕."""
    W, D = 12, 12
    b, I = townhouse('로비 선술집', seed, W, D, floors=(5, 4, 4), style=2, ground='stone', roof_axis='z', door_x=6)
    for z in range(2, 8):
        b.set(1, 0, z, st('barrel', facing='east', open=False)); b.set(1, 1, z, st('barrel', facing='east', open=False))
    for x in range(4, 10):
        b.set(x, 0, 2, 'spruce_planks')
    for (x, z) in [(5, 6), (8, 6), (5, 9), (8, 9)]:
        b.set(x, 0, z, 'spruce_fence'); b.set(x, 1, z, slab('spruce'))
    for x in (2, 9):
        b.set(x, 0, D + 1, st('barrel', facing='up', open=False))
        b.set(x - 1, 0, D + 1, stairs('spruce', 'east')); b.set(x + 1, 0, D + 1, stairs('spruce', 'west'))
    hang_sign(b, 3, 4, D - 1, 'south')
    lamp(b, 8, 4, D - 1, 'south')
    return fin(b, I)


def l9_tailor(seed=209):
    """재단사(옷감 가게): 좁은 3층, 진열창에 색 양털 두루마리, 창마다 색 깃발."""
    W, D = 8, 11
    b, I = townhouse('로비 재단사', seed, W, D, floors=(5, 4, 4), style=4, roof_axis='z', door_x=5, shop=(1, 3))
    for i, c in enumerate(['red', 'blue', 'yellow', 'green', 'cyan', 'white']):
        b.set(1 + i % 5, 0, 3 + i // 5, f'{c}_wool')
    b.set(1, 1, D - 2, 'red_wool'); b.set(3, 1, D - 2, 'blue_wool'); b.set(2, 1, D - 2, 'loom[facing=south]')
    for x, c in ((2, 'red'), (5, 'blue')):
        banner(b, x, I['ys'][2] + 2, I['z1s'][2] + 1, 'south', c) if (x, I['ys'][2] + 2, I['z1s'][2]) in b.b else None
    hang_sign(b, 6, 4, D - 1, 'south')
    return fin(b, I)


def l10_herbalist(seed=210):
    """약초상: 2층 집, 앞 창마다 꽃상자, 처마 밑 매단 화분·덩굴, 앞 화분 줄, 안 약초 말리는 선반(건초·잎)."""
    W, D = 8, 10
    b, I = townhouse('로비 약초상', seed, W, D, floors=(5, 4), style=3, roof_axis='x', door_x=4, shop=(1, 2))
    for x in range(0, W):
        if x not in (3, 4, 5):
            b.set(x, 0, D, b.rng.choice(['potted_fern', 'potted_red_tulip', 'potted_blue_orchid', 'potted_allium', 'flower_pot']))
    for x in range(1, W - 1):
        b.set(x, 3, 1, 'oak_leaves[distance=1,persistent=true,waterlogged=false]' if x % 2 else 'hay_block[axis=y]')
    b.set(5, 0, 2, 'composter[level=3]'); b.set(6, 0, 2, 'brewing_stand[has_bottle_0=true,has_bottle_1=false,has_bottle_2=false]')
    hang_sign(b, 6, 4, D - 1, 'south')
    return fin(b, I)


def l11_belltower(seed=211):
    """종탑: 돌 밑단(1층 아치로 골목이 지남) + 목조 탑신, 위 종루(종), 뾰족 지붕과 풍향 기둥. 광장 모서리용."""
    b = Build('로비 종탑', seed)
    S = 8
    foundation(b, 0, 0, S, S, 2, STONE, 'cobblestone')
    walls(b, 0, 0, S, S, 0, 9, STONE, corner='stone_bricks')
    for (x0, z0, x1, z1) in ((3, 0, 5, 0), (3, S, 5, S), (0, 3, 0, 5), (S, 3, S, 5)):
        clear(b, x0, 0, z0, x1, 3, z1)
    for z in (0, S):
        b.set(3, 4, z, stairs('stone_brick', 'west', 'top')); b.set(5, 4, z, stairs('stone_brick', 'east', 'top'))
    for x in (0, S):
        b.set(x, 4, 3, stairs('stone_brick', 'north', 'top')); b.set(x, 4, 5, stairs('stone_brick', 'south', 'top'))
    frame_walls(b, 0, 0, S, S, 10, 21, 'dark_oak_log', 'white_terracotta', every=4, sill=True)
    for y in (13, 17):
        for (x, z) in ((4, 0), (4, S), (0, 4), (S, 4)):
            b.set(x, y, z, 'glass_pane'); b.set(x, y + 1, z, 'glass_pane')
    fill(b, 1, 10, 1, S - 1, 10, S - 1, 'spruce_planks')
    for y in range(10, 22):
        b.set(1, y, 1, st('ladder', facing='east', waterlogged=False))
    clear(b, 1, 10, 1, 1, 10, 1); b.set(1, 10, 1, st('ladder', facing='east', waterlogged=False))
    # 종루
    fill(b, 0, 22, 0, S, 22, S, 'spruce_planks')
    for y in range(23, 27):
        for (x, z) in ((0, 0), (S, 0), (0, S), (S, S)):
            b.set(x, y, z, log('dark_oak_log'))
    for x in range(0, S + 1):
        for z in (0, S):
            if 0 < x < S:
                b.set(x, 23, z, 'spruce_fence'); b.set(z, 23, x, 'spruce_fence')
    fill(b, 0, 27, 0, S, 27, S, 'dark_oak_planks')
    b.set(4, 26, 4, 'bell[attachment=ceiling,facing=north,powered=false]')
    b.set(1, 22, 1, st('ladder', facing='east', waterlogged=False))
    # 뾰족 지붕
    y = 28
    for r in (5, 4, 4, 3, 3, 2, 2, 1, 1):
        for x in range(4 - r, 5 + r):
            for z in range(4 - r, 5 + r):
                if x in (4 - r, 4 + r) or z in (4 - r, 4 + r):
                    b.set(x, y, z, 'mangrove_planks')
        y += 1
    b.set(4, y, 4, 'mangrove_planks')
    for k in range(1, 4):
        b.set(4, y + k, 4, 'spruce_fence')
    b.set(4, y + 4, 4, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    b.connect()
    b.shift(-4, -(S + 1))
    return b


def l12_passage(seed=212):
    """아치 통로 집: 1층 가운데로 골목이 지나가는 둥근 문(폭 3), 위 2개 층은 통로 위에 걸친 목조 집."""
    W, D = 11, 11
    b, I = townhouse('로비 통로 집', seed, W, D, floors=(5, 4, 4), style=5, roof_axis='z', door_x=1, back_door=False)
    clear(b, 4, 0, 0, 6, 3, D - 1)
    for z in range(0, D):
        for x in (3, 7):
            for y in range(0, 4):
                b.set(x, y, z, M(b, STONE)())
        b.set(4, 3, z, stairs('stone_brick', 'west', 'top')); b.set(6, 3, z, stairs('stone_brick', 'east', 'top'))
        for x in (4, 5, 6):
            b.set(x, -1, z, M(b, PAVE)())
    b.set(5, 2, D // 2, lantern(True)); b.set(5, 3, D // 2, chain()) if False else b.set(5, 3, D // 2, 'stone_bricks')
    b.set(5, 2, D // 2, lantern(True))
    for y in range(0, 4):
        b.set(1, y, 2, st('ladder', facing='east', waterlogged=False))
    door(b, 9, 0, D - 1, 'south', 'spruce')
    return fin(b, I)


def l13_row_a(seed=213):
    """연립 집 A: 폭 7 좁은 3층, 박공이 길 쪽, 2층부터 내민 층."""
    b, I = townhouse('로비 연립 집 A', seed, 7, 11, floors=(5, 4, 4), style=0, roof_axis='z', door_x=3, win_every=3)
    lamp(b, 1, 3, 10, 'south')
    return fin(b, I)


def l14_row_b(seed=214):
    """연립 집 B: 폭 8 4층, 처마가 길 쪽, 지붕창, 짙은 참나무 지붕."""
    b, I = townhouse('로비 연립 집 B', seed, 8, 11, floors=(5, 4, 4, 4), style=3, roof_axis='x', door_x=2)
    zt = I['z1s'][-1]
    for x in (3, 4, 5):
        b.set(x, I['top'] + 1, zt + 1, None)
    for x in (3, 5):
        for y in range(I['top'] + 1, I['top'] + 3):
            b.set(x, y, zt + 1, log(I['frame']))
    b.set(4, I['top'] + 1, zt + 1, 'glass_pane'); b.set(4, I['top'] + 2, zt + 1, 'glass_pane')
    fill(b, 3, I['top'] + 3, zt + 1, 5, I['top'] + 3, zt + 1, slab(I['rmat']))
    return fin(b, I)


def l15_corner(seed=215):
    """모서리 집: 폭 11 3층 + 앞 동쪽 모서리에 2–3층 둥근 돌출 망루(퇴창)·뾰족 지붕. 길 모퉁이용."""
    W, D = 11, 11
    b, I = townhouse('로비 모서리 집', seed, W, D, floors=(5, 4, 5), style=4, roof_axis='x', door_x=3)
    cx, cz = W - 2, I['z1s'][1]
    for y in range(I['ys'][1], I['top'] + 2):
        for (x, z) in ring(cx, cz, 2):
            if x <= W - 1:
                b.set(x, y, z, I['plaster'] if (y - I['ys'][1]) % 4 else log(I['frame']))
        for (x, z) in ((cx, cz + 2), (cx - 2, cz + 1)):
            if y % 4 in (1, 2):
                b.set(x, y, z, 'glass_pane')
    for (x, z) in disk(cx, cz, 2):
        if x <= W - 1:
            b.set(x, I['ys'][1] - 1, z, 'spruce_planks')
    b.set(cx, I['ys'][1] - 2, cz + 1, stairs('spruce', 'north', 'top'))
    y = I['top'] + 2
    for r in (3, 2, 2, 1, 1):
        for (x, z) in ring(cx, cz, r):
            if x <= W - 1:
                b.set(x, y, z, 'mangrove_planks')
        y += 1
    b.set(cx, y, cz, 'mangrove_slab[type=bottom,waterlogged=false]')
    return fin(b, I)


def l16_stairhouse(seed=216):
    """계단 골목 집: 1층은 창고, 바깥 나무 계단으로 2층 현관에 오른다(계단참 지붕), 계단 밑 통 더미."""
    W, D = 10, 11
    b, I = townhouse('로비 계단 집', seed, W, D, floors=(5, 4, 4), style=2, roof_axis='z', door_x=2, jetty=0)
    y1 = I['ys'][1]
    for k in range(y1 - 1):
        x = 3 + k
        b.set(x, k, D, stairs('spruce', 'east'))
        for yy in range(0, k):
            b.set(x, yy, D, 'spruce_planks')
    fill(b, 7, y1 - 1, D, 9, y1 - 1, D + 1, 'spruce_planks')
    for (x, z) in ((9, D + 1), (7, D + 1)):
        for y in range(0, y1 - 1):
            b.set(x, y, z, log('spruce_log'))
    clear(b, 8, y1, D - 1, 8, y1 + 1, D - 1); door(b, 8, y1, D - 1, 'south', 'spruce')
    for y in range(y1, y1 + 3):
        b.set(9, y, D + 1, 'spruce_fence')
    fill(b, 7, y1 + 3, D, 9, y1 + 3, D + 1, slab(I['rmat']))
    barrels(b, [(5, 0, D + 1), (6, 0, D + 1), (5, 1, D + 1)])
    return fin(b, I, extra_front=1)


def l17_guard(seed=217):
    """경비 초소: 돌 1층(창살 창) + 목조 2층, 앞 깃발 둘과 무기 걸이, 지붕 위 작은 망대."""
    W, D = 10, 10
    b, I = townhouse('로비 경비 초소', seed, W, D, floors=(5, 4), style=1, ground='stone', roof_axis='x', door_x=5)
    for (x, y) in ((2, 1), (2, 2), (8, 1), (8, 2)):
        b.set(x, y, D - 1, 'iron_bars')
    for x in (3, 7):
        banner(b, x, 4, D, 'south', 'blue')
    for x in range(1, 9, 2):
        b.set(x, 0, 2, 'spruce_fence'); b.set(x, 1, 2, 'spruce_fence'); b.set(x, 2, 2, 'spruce_fence')
    for (x, z) in ((3, 3), (6, 3), (3, 6), (6, 6)):
        for y in range(I['top'] + 1, I['ridge'] + 3):
            b.set(x, y, z, log('spruce_log'))
    fill(b, 3, I['ridge'] + 3, 3, 6, I['ridge'] + 3, 6, 'spruce_planks')
    for x in range(3, 7):
        for z in range(3, 7):
            if x in (3, 6) or z in (3, 6):
                b.set(x, I['ridge'] + 4, z, 'spruce_fence')
    return fin(b, I)


def l18_library(seed=218):
    """서점·기록관: 3층, 1층 큰 창 진열(책장), 안 독서대와 책장 벽, 길 쪽 박공에 둥근 창."""
    W, D = 11, 13
    b, I = townhouse('로비 서점', seed, W, D, floors=(5, 5, 4), style=3, roof_axis='z', door_x=5, shop=(1, 3))
    for z in range(2, D - 2):
        b.set(W - 2, 0, z, 'bookshelf'); b.set(W - 2, 1, z, 'bookshelf'); b.set(W - 2, 2, z, 'chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]' if z % 3 == 0 else 'bookshelf')
    for (x, z) in ((3, 4), (6, 4), (3, 8)):
        b.set(x, 0, z, 'lectern[facing=south,has_book=false,powered=false]')
    for x in range(1, 4):
        b.set(x, 1, D - 2, 'bookshelf')
    fill(b, 1, I['ys'][1], 3, 1, I['ys'][1] + 3, 9, 'bookshelf')
    hang_sign(b, 8, 4, D - 1, 'south')
    return fin(b, I)


def l19_stable(seed=219):
    """마구간: 1층 말 칸 3(울타리 문), 건초 다락(2층 앞 열린 건초 문 + 도르래), 옆 물통."""
    W, D = 13, 11
    b, I = townhouse('로비 마구간', seed, W, D, floors=(5, 4), style=0, roof_axis='x', door_x=6, jetty=0, chim=False)
    for x0 in (1, 5, 9):
        clear(b, x0, 0, D - 1, x0 + 2, 2, D - 1)
        b.set(x0 + 1, 0, D - 1, st('spruce_fence_gate', facing='south', in_wall=False, open=False, powered=False))
        b.set(x0, 0, D - 1, 'spruce_fence'); b.set(x0 + 2, 0, D - 1, 'spruce_fence')
        for z in range(3, D - 1):
            b.set(x0 - 1, 0, z, 'spruce_fence') if x0 > 1 else None
        b.set(x0 + 1, 0, 2, 'hay_block[axis=y]'); b.set(x0 + 2, 0, 2, 'water_cauldron[level=3]')
    door(b, 4, 0, D - 1, 'south', 'spruce') if False else None
    fill(b, 1, I['ys'][1], 1, W - 2, I['ys'][1] + 1, 6, 'hay_block[axis=y]')
    clear(b, 5, I['ys'][1], D - 1, 7, I['ys'][1] + 2, D - 1)
    b.set(6, I['top'] + 1, D, log('spruce_log', 'z')); b.set(6, I['top'] + 1, D + 1, log('spruce_log', 'z'))
    for y in range(I['ys'][1] + 1, I['top'] + 1):
        b.set(6, y, D + 1, chain())
    b.set(6, I['ys'][1], D + 1, 'hay_block[axis=y]')
    return fin(b, I)


def l20_market(seed=220):
    """시장 노점 줄: 지붕 덮인 열린 목조 회랑(기둥·들보·가문비 지붕)에 노점 4칸(판매대·통·색 차양 깃발), 뒤 낮은 돌담."""
    b = Build('로비 시장 노점', seed)
    W, D = 19, 7
    foundation(b, 0, 0, W - 1, D - 1, 2, STONE, {'cobblestone': 2, 'stone': 1, 'andesite': 1})
    for x in range(0, W):
        b.set(x, 0, 0, M(b, STONE)()); b.set(x, 1, 0, M(b, STONE)())
    for x in range(0, W, 6):
        for z in (0, D - 1):
            for y in range(0, 5):
                b.set(x, y, z, log('spruce_log'))
    for x in range(0, W):
        for z in (0, D - 1):
            b.set(x, 5, z, log('spruce_log', 'x'))
    roof(b, 0, 0, W - 1, D - 1, 6, 'spruce', 'x', ends=0, eaves=1)
    for z in range(1, D - 1):
        b.set(0, 5, z, log('spruce_log', 'z')); b.set(W - 1, 5, z, log('spruce_log', 'z'))
    colors = ['red', 'yellow', 'blue', 'green']
    for i, x0 in enumerate((1, 7, 13)):
        for x in range(x0, x0 + 5):
            b.set(x, 0, D - 2, 'spruce_planks' if x % 2 else st('barrel', facing='up', open=True))
        crates(b, x0 + 1, 2, n=3)
        banner(b, x0 + 2, 4, D, 'south', colors[i]) if False else None
        for x in range(x0, x0 + 5):
            b.set(x, 4, D - 1, f'{colors[i]}_wool')
    b.connect()
    b.shift(-(W // 2), -D)
    return b


def fountain_small(seed=230):
    """광장 분수(개수 밖): 팔각 큰 물받이(지름 13), 가운데 2단 돌 그릇과 물기둥, 둘레 걸터앉는 턱, 네 모서리 등."""
    b = Build('로비 광장 분수', seed)
    R = 6
    for (x, z) in disk(0, 0, R + 1):
        b.set(x, -2, z, 'stone_bricks'); b.set(x, -1, z, M(b, PAVE)())
    for (x, z) in disk(0, 0, R):
        b.set(x, -1, z, WATER); b.set(x, -2, z, 'stone_bricks')
    for (x, z) in ring(0, 0, R + 1):
        b.set(x, -1, z, 'stone_bricks'); b.set(x, 0, z, slab('smooth_stone'))
    for (x, z) in disk(0, 0, 2):
        b.set(x, -1, z, 'stone_bricks'); b.set(x, 0, z, 'chiseled_stone_bricks' if (x, z) == (0, 0) else 'stone_bricks')
    for y in range(1, 4):
        b.set(0, y, 0, 'stone_bricks' if y < 3 else 'chiseled_stone_bricks')
    for (x, z) in ring(0, 0, 2):
        b.set(x, 1, z, slab('stone_brick'))
    for (x, z) in disk(0, 0, 1):
        if (x, z) != (0, 0):
            b.set(x, 3, z, slab('stone_brick', 'top'))
    for (x, z) in ring(0, 0, 1):
        b.set(x, 4, z, slab('stone_brick')) if False else None
    b.set(0, 4, 0, WATER)
    for (x, z) in ((R + 2, R + 2), (-R - 2, R + 2), (R + 2, -R - 2), (-R - 2, -R - 2)):
        b.set(x, -1, z, 'stone_bricks')
        for y in range(0, 3):
            b.set(x, y, z, 'cobblestone_wall')
        b.set(x, 3, z, lantern(False))
    b.connect()
    return b


# ================= 골목 구역 =================
def district(seed=240):
    """20종 + 분수를 붙여 세운 골목 구역 시안. 세 줄(뒷줄·가운데 줄·앞줄), 뒷골목(폭 3), 큰길(폭 7) 가운데 분수 광장,
    줄 사이 좁은 골목·통로 집 아치·골목 위 나무 다리."""
    D_ = Build('로비 골목 구역', seed)
    rows = {
        # (함수 목록, 앞 방향 돌림 k, 줄 앞선 z)
        'back': ([l13_row_a, l10_herbalist, l14_row_b, l5_alchemy, l9_tailor, l16_stairhouse, l19_stable], 0, -20),
        'mid': ([l17_guard, l8_tavern, l1_trade, None, l2_shop, l12_passage, l18_library], 0, 0),
        'front': ([l3_kitchen, l6_bakery, l7_inn, None, l4_smithy, l15_corner, l20_market], 2, 8),
    }
    PLAZA = 46
    placed = {}
    for key, (fns, k, zf) in rows.items():
        x = 0
        for i, f in enumerate(fns):
            if f is None:          # 광장 자리(두 줄 같은 x)
                assert x <= PLAZA, (key, x)
                x = PLAZA + 23
                continue
            b = f()
            pts = [(rot_xz(px, pz, k), py) for (px, py, pz) in b.b]
            xs = [p[0][0] for p in pts]
            mn, mx = min(xs), max(xs)
            # 이웃과 붙임: 몸통 폭(땅 위 y=0 칸) 기준
            body = [rot_xz(px, pz, k)[0] for (px, py, pz) in b.b if py == 0 and ((pz < 0) if k == 0 else True)]
            bm, bM = min(body), max(body)
            gap = 3 if (key == 'back' and i in (2, 5)) or (key == 'mid' and i == 1) else 0
            x += gap
            ox = x - bm
            paste(D_, b, ox, 0, zf, k, replace=True)
            placed[f.__name__] = (ox, zf, k)
            x += bM - bm + 1
    # 바닥 포장: 구역 전체 땅 위 빈 칸
    xs = [p[0] for p in D_.b]; zs = [p[2] for p in D_.b]
    X0, X1, Z0, Z1 = min(xs) - 2, max(xs) + 2, min(zs) - 2, max(zs) + 2
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if (x, -1, z) not in D_.b:
                D_.b[(x, -1, z)] = M(D_, PAVE)()
                D_.b[(x, -2, z)] = 'stone'
    # 광장 분수: 가운데 줄 빈 자리 가운데
    fx = PLAZA + 11
    paste(D_, fountain_small(), fx, 0, 4, 0)
    paste(D_, l11_belltower(), PLAZA + 18, 0, -3, 0)
    # 뒷골목 위 나무 다리 둘(뒷줄 2층 ↔ 가운데 줄 2층)
    for bx in (placed['l14_row_b'][0] + 2, placed['l16_stairhouse'][0] + 2):
        for z in range(-21, -12):
            for x in (bx, bx + 1):
                if (x, 4, z) not in D_.b:
                    D_.b[(x, 4, z)] = 'spruce_planks'
            for x in (bx - 1, bx + 2):
                if (x, 5, z) not in D_.b and (x, 4, z) not in D_.b:
                    D_.b[(x, 4, z)] = 'spruce_planks'
                    D_.b[(x, 5, z)] = 'spruce_fence'
    D_.connect()
    return D_


def fountain(seed=231):
    """광장 분수(개수 밖, 3차: 1차의 2배): 지름 25 물받이(깊이 2), 둘레 걸터앉는 턱, 안쪽 물 뿜는 돌기둥 4,
    가운데 3단 돌 그릇(맨 위에서 물이 흘러 그릇을 타고 내려옴), 바깥 포장 고리와 등 기둥 8."""
    b = Build('로비 광장 분수', seed)
    R = 12
    for (x, z) in disk(0, 0, 17):
        d = math.hypot(x, z)
        b.set(x, -2, z, 'stone')
        b.set(x, -1, z, 'polished_andesite' if int(d) % 4 == 0 else M(b, {'stone_bricks': 2, 'andesite': 1, 'cobblestone': 1})())
    for (x, z) in disk(0, 0, R):
        b.set(x, -3, z, 'stone_bricks'); b.set(x, -2, z, WATER); b.set(x, -1, z, WATER)
    for (x, z) in ring(0, 0, R + 1):
        b.set(x, -3, z, 'stone_bricks'); b.set(x, -2, z, 'stone_bricks'); b.set(x, -1, z, 'stone_bricks')
        b.set(x, 0, z, 'stone_bricks'); b.set(x, 1, z, slab('smooth_stone'))
    # 물 뿜는 기둥 4
    for (x, z) in ((8, 0), (-8, 0), (0, 8), (0, -8)):
        for y in (-2, -1, 0, 1):
            b.set(x, y, z, 'stone_bricks')
        b.set(x, 2, z, 'chiseled_stone_bricks'); b.set(x, 3, z, WATER)
    # 가운데 받침 + 3단 그릇
    for (x, z) in disk(0, 0, 2):
        for y in (-2, -1, 0):
            b.set(x, y, z, 'stone_bricks')
    for y in range(1, 13):
        for (x, z) in disk(0, 0, 1):
            b.set(x, y, z, 'stone_bricks' if y % 4 else 'chiseled_stone_bricks')
    for (yb, r) in ((3, 5), (7, 3), (10, 2)):
        for (x, z) in disk(0, 0, r):
            if (x, yb, z) not in b.b:
                b.set(x, yb, z, 'smooth_stone')
        for (x, z) in ring(0, 0, r):
            b.set(x, yb + 1, z, slab('stone_brick'))
    b.set(0, 13, 0, 'chiseled_stone_bricks'); b.set(0, 14, 0, WATER)
    # 등 기둥 8
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        x, z = int(round(16 * math.cos(a))), int(round(16 * math.sin(a)))
        for y in range(0, 3):
            b.set(x, y, z, 'cobblestone_wall')
        b.set(x, 3, z, lantern(False))
    b.connect()
    return b


# ================= 시가지 샘플(3차) =================
TALL = [l1_trade, l7_inn, l5_alchemy, l14_row_b, l4_smithy, l3_kitchen, l15_corner, l18_library]
MIDS = [l2_shop, l8_tavern, l12_passage, l16_stairhouse, l13_row_a, l9_tailor, l17_guard]
LOWS = [l6_bakery, l10_herbalist, l19_stable]
REQUIRED = [l1_trade, l2_shop, l3_kitchen, l4_smithy, l5_alchemy]


def _rotbox(b, k):
    pts = [rot_xz(x, z, k) for (x, y, z) in b.b]
    xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
    return min(xs), max(xs), min(zs), max(zs)


def _tree(D_, x, z, rng):
    h = rng.randint(4, 6)
    for y in range(0, h):
        D_.b[(x, y, z)] = 'oak_log[axis=y]'
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            for dy in range(h - 2, h + 2):
                if abs(dx) + abs(dz) + max(0, dy - h + 1) <= 3 and (x + dx, dy, z + dz) not in D_.b:
                    D_.b[(x + dx, dy, z + dz)] = 'oak_leaves[distance=1,persistent=true,waterlogged=false]'


def _garden(D_, x0, z0, x1, z1, rng):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, 0, z) in D_.b:
                continue
            if x in (x0, x1) or z in (z0, z1):
                D_.b[(x, 0, z)] = 'spruce_fence'
            elif rng.random() < 0.6:
                D_.b[(x, 0, z)] = rng.choice(['poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'short_grass'])
    D_.b[((x0 + x1) // 2, 0, z1)] = st('spruce_fence_gate', facing='south', in_wall=False, open=False, powered=False)


def town(seed=250, HALF=94):
    """로비 시가지 샘플(3차): 1차 골목 구역의 약 4배 넓이(지름 약 190). 가운데 분수 광장에서 멀어질수록 성기게.
    - 광장(반지름 30): 2배 분수, 노점 4, 종탑
    - 안쪽(분수에서 58칸 안): 집이 빈틈없이 붙어 줄을 이루고(가끔 폭 2 틈 골목), 키 큰 집 위주, 길 폭 5, 뒷골목 2–5
    - 중간(58–80): 집 사이 1–4칸, 다섯에 하나꼴 빈 터, 길 폭 7, 뒷마당이 생김
    - 바깥(80–): 집 사이 8–18칸, 빈 터 절반 넘게(꽃밭·나무), 낮은 집 위주, 길 폭 9, 잔디와 흙길
    - 분수에서 HALF 넘는 모서리는 비워 둥근 마을 윤곽"""
    global STYLE_SHIFT
    import random
    rng = random.Random(seed)
    D_ = Build('로비 시가지 샘플', seed)
    RP = 30
    street = set()

    def zone(d):
        return 0 if d < 58 else 1 if d < 80 else 2
    # 집 몸통 폭(돌림과 상관없음)
    widths = {}
    for f in TALL + MIDS + LOWS:
        b = f()
        xs = [x for (x, y, z) in b.b if y == 0]
        widths[f] = max(xs) - min(xs) + 1
    cross = [(-72, 7), (-36, 3), (0, 5), (36, 3), (72, 7)]
    for (cx, w) in cross:
        for x in range(cx - w // 2, cx + w // 2 + 1):
            for z in range(-HALF - 4, HALF + 5):
                street.add((x, z))
    edges = [-HALF] + sum([[cx - w // 2 - 1, cx + w // 2 + 1] for cx, w in cross], []) + [HALF]
    segs = [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2)]
    rows = []
    z = -HALF
    while z < HALF:
        az = abs(z + 15)
        w = 5 if az < 50 else 7 if az < 72 else 9
        strip = 31 if az < 50 else 36 if az < 72 else 44
        for zz in range(z, z + w):
            for x in range(-HALF - 4, HALF + 5):
                street.add((x, zz))
        rows.append((z + w - 1, 2))
        if z + w + strip < HALF + 6:
            rows.append((z + w + strip, 0))
        z += w + strip
    placed, counts = [], {}
    for (zo, k) in rows:
        zc = zo + (7 if k == 2 else -7)
        for (xa, xb) in segs:
            x = xa
            while x < xb - 6:
                d = math.hypot(x + 6, zc)
                zn = zone(d)
                if d > HALF + 2:
                    x += 3
                    continue
                # 빈 터
                if zn and rng.random() < (0.2 if zn == 1 else 0.55):
                    gw = rng.randint(8, 14)
                    if x + gw < xb:
                        z0, z1 = (zo + 3, zo + 3 + rng.randint(5, 9)) if k == 2 else (zo - 3 - rng.randint(5, 9), zo - 3)
                        if zn == 2 and rng.random() < 0.5:
                            _garden(D_, x + 1, z0, x + gw - 1, z1, rng)
                        else:
                            _tree(D_, x + gw // 2, (z0 + z1) // 2, rng)
                    x += gw
                    continue
                room = xb - x + 1
                miss = [f for f in REQUIRED if not counts.get(f.__name__) and widths[f] <= room]
                if miss and zn == 0:
                    cand = miss[:]
                else:
                    wts = ((5, 2, 0.4), (1, 3, 2), (0.2, 1.5, 4))[zn]
                    cand = []
                    for _ in range(12):
                        cand.append(rng.choice(rng.choices([TALL, MIDS, LOWS], weights=wts)[0]))
                cand = [f for f in cand if widths[f] <= room]
                if not cand:
                    fit = [f for f in TALL + MIDS + LOWS if widths[f] <= room]
                    if not fit:
                        break
                    cand = [rng.choice(fit)]
                f = cand[0]
                STYLE_SHIFT = rng.randint(0, 5)
                b = f()
                STYLE_SHIFT = 0
                mnx, mxx, mnz, mxz = _rotbox(b, k)
                body = [rot_xz(px, pz, k)[0] for (px, py, pz) in b.b if py == 0]
                bm, bM = min(body), max(body)
                ox = x - bm
                cx0, cx1 = ox + mnx, ox + mxx
                cz0, cz1 = zo + mnz, zo + mxz
                nx = 0 if cx0 <= 0 <= cx1 else min(abs(cx0), abs(cx1))
                nz = 0 if cz0 <= 0 <= cz1 else min(abs(cz0), abs(cz1))
                if math.hypot(nx, nz) < RP:
                    x += 2
                    continue
                paste(D_, b, ox, 0, zo, k, replace=True)
                counts[f.__name__] = counts.get(f.__name__, 0) + 1
                placed.append((f.__name__, ox, zo, k, zn))
                if zn == 0:
                    gap = 0 if rng.random() < 0.88 else 2
                elif zn == 1:
                    gap = rng.randint(1, 4)
                else:
                    gap = rng.randint(8, 18)
                x = ox + bM + 1 + gap
    # 광장: 분수·노점·종탑
    paste(D_, fountain(), 0, 0, 0, 0)
    for (px, pz, k) in ((0, -20, 0), (0, 20, 2), (20, 0, 1), (-20, 0, 3)):
        paste(D_, l20_market(), px, 0, pz, k, replace=False)
    paste(D_, l11_belltower(), 21, 0, -16, 0, replace=False)
    # 땅
    for x in range(-HALF - 4, HALF + 5):
        for z in range(-HALF - 4, HALF + 5):
            if (x, -1, z) in D_.b:
                continue
            d = math.hypot(x, z)
            if d < RP:
                m = 'polished_andesite' if int(d) % 5 == 0 else M(D_, PAVE)()
            elif (x, z) in street:
                m = M(D_, PAVE)() if d < 72 else M(D_, {'dirt_path': 4, 'gravel': 1, 'coarse_dirt': 1})()
            elif d < 58:
                m = M(D_, PAVE)()
            elif d < 76 and rng.random() < 0.4:
                m = M(D_, PAVE)()
            else:
                m = GRASS
            D_.b[(x, -1, z)] = m
            D_.b[(x, -2, z)] = 'dirt' if m == GRASS else 'stone'
    D_.connect()
    D_.counts = counts
    D_.placed = placed
    return D_


# ================= 미로형 시가지(4차) =================
PARAM_FUNCS = ['집', '가게 집', '공방 집']


def p_house(rng, W, D, zone, allow, seed):
    """치수에 맞춰 짓는 목조 집(매번 다른 모양). allow = 앞으로 튀어나와도 되는 칸 수(골목 폭에 맞춤)."""
    global STYLE_SHIFT
    nfl = rng.choice(((3, 4, 4), (3, 3, 4), (2, 2, 3), (1, 2, 2))[zone])
    floors = (5,) + (4,) * (nfl - 1)
    style = rng.randint(0, 5)
    jetty = 1 if allow >= 2 else 0
    jmax = 2 if allow >= 3 else 1
    deco = allow >= 1 + jetty * min(nfl - 1, jmax)
    shop = None
    if allow >= 1 and W >= 8 and rng.random() < (0.45, 0.3, 0.15)[zone]:
        sx = rng.randint(1, max(1, W - 6))
        shop = (sx, sx + rng.randint(2, 3))
    roof_axis = rng.choice(['z', 'x', 'z'])
    door_x = rng.randint(1, W - 2)
    if shop and shop[0] - 1 <= door_x <= shop[1] + 1:
        door_x = W - 2 if shop[0] > 2 else W - 2
    STYLE_SHIFT = 0
    b, I = townhouse(rng.choice(PARAM_FUNCS), seed, W, D, floors=floors, style=style, jetty=jetty, jmax=jmax, deco=deco,
                     roof_axis=roof_axis, door_x=door_x, shop=shop, win_every=rng.choice((3, 3, 4)),
                     ground=rng.choice(['planks', 'planks', 'stone']), chim=rng.random() < 0.7)
    # 쓰임새 소품
    kind = rng.random()
    if kind < 0.15:
        b.set(2, 0, 3, st('anvil', facing='east')); b.set(3, 0, 3, 'smithing_table')
    elif kind < 0.3:
        cook_spot(b, W - 3, 0, 2)
    elif kind < 0.4:
        b.set(2, 0, 3, 'loom[facing=south]'); b.set(3, 0, 3, 'red_wool')
    elif kind < 0.5:
        b.set(W - 3, 0, 3, 'bookshelf'); b.set(W - 4, 0, 3, 'lectern[facing=south,has_book=false,powered=false]')
    if shop and allow >= 2:
        hang_sign(b, shop[1] + 1 if shop[1] + 1 < W - 1 else shop[0], 4, D - 1, 'south')
    # 지붕창(처마가 길 쪽일 때)
    if roof_axis == 'x' and W >= 8 and rng.random() < 0.6:
        zt = I['z1s'][-1]
        x0 = rng.randint(2, W - 5)
        for x in (x0, x0 + 2):
            for y in (I['top'] + 1, I['top'] + 2):
                b.set(x, y, zt, log(I['frame']))
        b.set(x0 + 1, I['top'] + 1, zt, 'glass_pane'); b.set(x0 + 1, I['top'] + 2, zt, 'glass_pane')
        for x in range(x0, x0 + 3):
            b.set(x, I['top'] + 3, zt, slab(I['rmat']))
    return fin(b, I)


def chapel(seed=260):
    """작은 예배당: 돌 신랑(폭 11·길이 19), 앞 종탑(뾰족 지붕), 뾰족 창, 안 의자 줄과 제단."""
    b = Build('로비 예배당', seed)
    W, D = 11, 19
    foundation(b, 0, 0, W - 1, D - 1, 2, STONE, 'stone_bricks')
    walls(b, 0, 0, W - 1, D - 1, 0, 8, {'stone_bricks': 4, 'cobblestone': 1, 'mossy_stone_bricks': 1}, corner='polished_andesite')
    for z in range(3, D - 3, 4):
        for x in (0, W - 1):
            for y in range(2, 7):
                b.set(x, y, z, 'glass_pane')
    roof(b, 0, 0, W - 1, D - 1, 9, 'dark_oak', 'z', ends=1, eaves=0, gable_mat='stone_bricks')
    for z in range(6, D - 4, 2):
        for x in list(range(1, 4)) + list(range(6, 9)):
            b.set(x, 0, z, stairs('spruce', 'north'))
    fill(b, 3, 0, 2, 7, 0, 3, 'polished_andesite'); b.set(5, 1, 2, candle(4)); b.set(5, 1, 3, candle(3))
    # 앞 종탑
    for y in range(0, 20):
        for (x, z) in ((3, D - 1), (7, D - 1), (3, D - 5), (7, D - 5)):
            pass
    walls(b, 3, D - 5, 7, D - 1, 9, 19, 'stone_bricks', corner='polished_andesite')
    for (x, z) in ((5, D - 1), (5, D - 5), (3, D - 3), (7, D - 3)):
        b.set(x, 16, z, 'iron_bars'); b.set(x, 17, z, 'iron_bars')
    b.set(5, 17, D - 3, 'bell[attachment=ceiling,facing=north,powered=false]')
    fill(b, 3, 18, D - 5, 7, 18, D - 1, 'stone_bricks'); b.set(5, 18, D - 3, 'stone_bricks')
    y = 20
    for r in (3, 2, 2, 1, 1, 0):
        for x in range(5 - r, 6 + r):
            for z in range(D - 3 - r, D - 2 + r):
                if r == 0 or x in (5 - r, 5 + r) or z in (D - 3 - r, D - 3 + r):
                    b.set(x, y, z, 'dark_oak_planks')
        y += 1
    b.set(5, y, D - 3, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    clear(b, 4, 0, D - 1, 6, 4, D - 1)
    door(b, 4, 0, D - 1, 'south', 'dark_oak'); door(b, 6, 0, D - 1, 'south', 'dark_oak', hinge='right')
    b.set(5, 2, D - 1, 'stone_bricks'); b.set(5, 0, D - 1, None); b.set(5, 1, D - 1, None)
    b.set(5, 3, D - 1, stairs('stone_brick', 'west', 'top')) if False else None
    b.connect()
    b.shift(-(W // 2), -D)
    return b


def windmill(seed=261):
    """풍차: 둥근 돌 몸통(반지름 4, 높이 13) + 원뿔 지붕, 남쪽 면 큰 날개 넷(울타리 뼈대·판자), 옆 곡식 자루."""
    b = Build('로비 풍차', seed)
    cx = cz = 0
    for (x, z) in disk(cx, cz, 4):
        b.set(x, -2, z, 'cobblestone'); b.set(x, -1, z, 'spruce_planks')
    for y in range(0, 13):
        cylinder(b, cx, cz, 4 if y < 6 else 3, y, y, {'cobblestone': 2, 'stone_bricks': 1} if y < 6 else 'white_terracotta')
    door(b, 0, 0, 4, 'south', 'spruce')
    for y in (3, 8):
        b.set(-4 if y < 6 else -3, y, 0, 'glass_pane')
    yy = 13
    for r in (4, 3, 2, 1, 0):
        for (x, z) in (ring(cx, cz, r) if r else [(cx, cz)]):
            b.set(x, yy, z, 'spruce_planks')
        yy += 1
    hub = (0, 10, 4)
    b.set(0, 10, 4, 'stripped_spruce_log[axis=z]'); b.set(0, 10, 5, 'spruce_log[axis=z]')
    for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k in range(1, 9):
            x, y = dx * k, 10 + dy * k
            b.set(x, y, 5, 'spruce_fence')
            if k > 2:
                ox, oy = (0, 1) if dx else (1, 0)
                b.set(x + ox, y + oy, 5, 'white_wool' if k % 2 else 'spruce_planks')
    for (x, z) in ((5, 2), (5, 3), (6, 2)):
        b.set(x, 0, z, 'hay_block[axis=y]')
    b.connect()
    b.shift(0, -5)
    return b


def _field(D_, x0, z0, x1, z1, rng):
    crop = rng.choice(['wheat[age=7]', 'carrots[age=7]', 'potatoes[age=7]', 'beetroots[age=3]'])
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                D_.b[(x, -1, z)] = GRASS
                D_.b[(x, 0, z)] = 'oak_fence'
            elif (x - x0) % 5 == 0:
                D_.b[(x, -1, z)] = WATER
            else:
                D_.b[(x, -1, z)] = 'farmland[moisture=7]'
                D_.b[(x, 0, z)] = crop
            D_.b[(x, -2, z)] = 'dirt'
    D_.b[((x0 + x1) // 2, 0, z1)] = st('oak_fence_gate', facing='south', in_wall=False, open=False, powered=False)


def _well_square(D_, x0, z0, x1, z1, rng):
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            D_.b[(x, -1, z)] = 'polished_andesite' if (x + z) % 5 == 0 else M(D_, PAVE)()
            D_.b[(x, -2, z)] = 'stone'
    for (x, z) in ring(cx, cz, 1):
        D_.b[(x, 0, z)] = 'cobblestone_wall'
    D_.b[(cx, -1, cz)] = WATER; D_.b[(cx, -2, cz)] = WATER
    for (x, z) in ((cx - 1, cz - 1), (cx + 1, cz + 1)):
        D_.b[(x, 1, z)] = 'spruce_fence'; D_.b[(x, 2, z)] = 'spruce_fence'
    for x in range(cx - 1, cx + 2):
        D_.b[(x, 3, cz)] = slab('spruce')
    D_.b[(cx, 2, cz)] = chain()
    if x1 - x0 > 8:
        _tree(D_, x0 + 2, z0 + 2, rng)
    for (x, z) in ((x1 - 1, cz), (cx, z1 - 1)):
        D_.b[(x, 0, z)] = stairs('spruce', 'north')


def _footprint(b):
    F = [(x, z) for (x, y, z) in b.b if y == -1 and z < 0]
    xs = [p[0] for p in F]; zs = [p[1] for p in F]
    front_out = max(z for (x, y, z) in b.b if y >= 0) - max(zs)
    return min(xs), max(xs), min(zs), max(zs), front_out


KFACE = {'s': 0, 'w': 1, 'n': 2, 'e': 3}


def _place_rect(D_, b, k, tx0, tz0):
    F = [rot_xz(x, z, k) for (x, y, z) in b.b if y == -1 and z < 0]
    mx = min(p[0] for p in F); mz = min(p[1] for p in F)
    paste(D_, b, tx0 - mx, 0, tz0 - mz, k, replace=True)


EXIST = [l1_trade, l2_shop, l3_kitchen, l4_smithy, l5_alchemy, l6_bakery, l7_inn, l8_tavern, l9_tailor, l10_herbalist,
         l12_passage, l13_row_a, l14_row_b, l15_corner, l16_stairhouse, l17_guard, l18_library, l19_stable]


def town_maze(seed=270, HALF=128):
    """로비 시가지 4차(미로형): 3차의 약 1.7배 넓이(지름 약 257). 가운데 분수 광장·노점 4·종탑은 3차 그대로.
    - 길: 구역을 들쭉날쭉한 비율로 거듭 나눠 만든 골목망. 나눈 선이 구역마다 어긋나 T자 갈림·꺾인 골목이 생긴다.
      처음 두 번 나눈 선만 큰길(폭 8), 나머지는 안쪽 골목 2–3, 중간 3–4, 바깥 5.
    - 막다른 골목(골목 끝을 낮은 돌담으로 막음), 골목 위를 건너지르는 2층 다리 방(지붕 덮인 통로)
    - 건물: 자리 폭·깊이에 맞춰 매번 새로 짓는 목조 집(층수·지붕 방향·가게·덧문·지붕창·쓰임새 소품이 다름) +
      기존 18종 + 예배당·풍차, 중간의 우물 광장, 바깥의 밭(물길·작물)·꽃밭·나무
    - 밀도: 분수에서 멀수록 구역이 커지고 빈 터·밭이 늘어난다."""
    import random
    rng = random.Random(seed)
    D_ = Build('로비 시가지 미로형', seed)
    RP = 30
    streets = []      # (x0,z0,x1,z1,폭,큰길)
    leaves = []

    def zone_of(d):
        return 0 if d < 64 else 1 if d < 100 else 2

    def split(r, sides, depth):
        x0, z0, x1, z1 = r
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        zn = zone_of(math.hypot(cx, cz))
        tmax = (26, 34, 46)[zn]
        Wd, Dp = x1 - x0 + 1, z1 - z0 + 1
        if max(Wd, Dp) <= tmax and depth >= 2:
            leaves.append((r, sides, zn))
            return
        main = depth < 2
        g = 8 if main else rng.choice(((2, 2, 3), (3, 3, 4), (5, 5, 5))[zn])
        if Wd >= Dp:
            c = int(x0 + Wd * rng.uniform(0.36, 0.64))
            streets.append((c, z0, c + g - 1, z1, g, main))
            split((x0, z0, c - 1, z1), dict(sides, e=g), depth + 1)
            split((c + g, z0, x1, z1), dict(sides, w=g), depth + 1)
        else:
            c = int(z0 + Dp * rng.uniform(0.36, 0.64))
            streets.append((x0, c, x1, c + g - 1, g, main))
            split((x0, z0, x1, c - 1), dict(sides, s=g), depth + 1)
            split((x0, c + g, x1, z1), dict(sides, n=g), depth + 1)
    split((-HALF, -HALF, HALF, HALF), dict(n=8, s=8, e=8, w=8), 0)

    def near_plaza(x0, z0, x1, z1, pad=0):
        nx = 0 if x0 <= 0 <= x1 else min(abs(x0), abs(x1))
        nz = 0 if z0 <= 0 <= z1 else min(abs(z0), abs(z1))
        return math.hypot(nx, nz) < RP + pad

    built = set()       # 건물 몸통 칸
    counts = {}
    need = [l1_trade, l2_shop, l3_kitchen, l4_smithy, l5_alchemy]
    specials = {'chapel': 2, 'windmill': 3}
    leaves.sort(key=lambda L: math.hypot((L[0][0] + L[0][2]) / 2, (L[0][1] + L[0][3]) / 2))
    seedn = [1000]

    def place_row(side, a0, a1, d0, d1, zn, gap):
        """side 쪽 길을 보는 집 줄. 길이 방향 a0..a1, 깊이 방향 d0..d1(구역 안쪽 좌표)."""
        allow = 3 if gap >= 8 else (gap - 1) // 2
        depth = d1 - d0 + 1
        a = a0
        while a <= a1 - 5:
            rem = a1 - a + 1
            if zn and rng.random() < (0, 0.22, 0.45)[zn]:
                a += rng.randint(5, 10)
                continue
            b = None
            if rem >= 9:
                cand = [f for f in need if f not in counts.values()] if zn == 0 else []
                pool = [f for f in need if not counts.get(f.__name__)] if zn == 0 else []
                if not pool and rng.random() < (0.3, 0.25, 0.15)[zn]:
                    pool = [rng.choice(EXIST)]
                for f in pool:
                    bb = f()
                    fx0, fx1, fz0, fz1, out = _footprint(bb)
                    if fx1 - fx0 + 1 <= rem and fz1 - fz0 + 1 <= depth and out <= max(allow, gap // 2 + 1 if gap >= 8 else allow):
                        b, w = bb, fx1 - fx0 + 1
                        counts[f.__name__] = counts.get(f.__name__, 0) + 1
                        break
            if b is None:
                wr = ((6, 10), (7, 12), (8, 12))[zn]
                w = rng.randint(*wr)
                if rem - w < 6:
                    w = rem if rem <= 14 else rem - 6
                w = max(5, min(w, rem))
                dd = min(depth, rng.randint(9, 15))
                seedn[0] += 1
                b = p_house(rng, w, dd, zn, allow, seedn[0])
                counts['치수 맞춤 집'] = counts.get('치수 맞춤 집', 0) + 1
            k = KFACE[side]
            # 몸통 자리(세계 좌표)
            if side in ('n', 's'):
                fp = _footprint(b)
                bd = fp[3] - fp[2] + 1
                tx0 = a
                tz0 = d0 if side == 'n' else d1 - bd + 1
                rect = (tx0, tz0, tx0 + w - 1, tz0 + bd - 1)
            else:
                fp = _footprint(b)
                bd = fp[3] - fp[2] + 1
                tz0 = a
                tx0 = d0 if side == 'w' else d1 - bd + 1
                rect = (tx0, tz0, tx0 + bd - 1, tz0 + w - 1)
            if near_plaza(*rect, pad=3):
                a += 3
                continue
            _place_rect(D_, b, k, rect[0], rect[1])
            for x in range(rect[0], rect[2] + 1):
                for z in range(rect[1], rect[3] + 1):
                    built.add((x, z))
            g2 = 0 if zn == 0 else (0 if rng.random() < 0.35 else rng.randint(2, 5)) if zn == 1 else rng.randint(5, 12)
            a += w + g2

    for (r, sides, zn) in leaves:
        x0, z0, x1, z1 = r
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        d = math.hypot(cx, cz)
        if d > HALF - 2 or near_plaza(x0, z0, x1, z1, pad=-6) and near_plaza(x0, z0, x1, z1, pad=-30):
            continue
        Wd, Dp = x1 - x0 + 1, z1 - z0 + 1
        if Wd < 6 or Dp < 6:
            continue
        roll = rng.random()
        if zn == 1 and roll < 0.12 and not near_plaza(x0, z0, x1, z1, pad=2):
            _well_square(D_, x0 + 1, z0 + 1, x1 - 1, z1 - 1, rng)
            counts['우물 광장'] = counts.get('우물 광장', 0) + 1
            continue
        if zn == 2 and roll < 0.35:
            _field(D_, x0 + 1, z0 + 1, x1 - 1, z1 - 1, rng)
            counts['밭'] = counts.get('밭', 0) + 1
            continue
        if zn == 2 and roll < 0.45 and specials['windmill'] and Wd >= 14 and Dp >= 14:
            specials['windmill'] -= 1
            counts['풍차'] = counts.get('풍차', 0) + 1
            paste(D_, windmill(), int(cx), 0, int(cz) + 4, 0)
            continue
        if zn == 1 and roll < 0.2 and specials['chapel'] and Wd >= 13 and Dp >= 21:
            specials['chapel'] -= 1
            counts['예배당'] = counts.get('예배당', 0) + 1
            side = max(('n', 's'), key=lambda s: sides.get(s, 0))
            b = chapel()
            _place_rect(D_, b, KFACE[side], int(cx) - 5 if side == 's' else int(cx) - 5, z1 - 18 if side == 's' else z0)
            continue
        if Wd >= Dp:
            short, sa, sb = Dp, 'n', 's'
            if short >= 18 and not (zn == 1 and rng.random() < 0.4):
                d1 = min(15, short // 2); d2 = min(15, short - d1)
                place_row('n', x0, x1, z0, z0 + d1 - 1, zn, sides['n'])
                place_row('s', x0, x1, z1 - d2 + 1, z1, zn, sides['s'])
            else:
                s_ = 'n' if sides['n'] >= sides['s'] else 's'
                place_row(s_, x0, x1, z0, z1, zn, sides[s_])
        else:
            short = Wd
            if short >= 18 and not (zn == 1 and rng.random() < 0.4):
                d1 = min(15, short // 2); d2 = min(15, short - d1)
                place_row('w', z0, z1, x0, x0 + d1 - 1, zn, sides['w'])
                place_row('e', z0, z1, x1 - d2 + 1, x1, zn, sides['e'])
            else:
                s_ = 'w' if sides['w'] >= sides['e'] else 'e'
                place_row(s_, z0, z1, x0, x1, zn, sides[s_])
        # 바깥 구역 빈 마당: 나무·꽃밭
        if zn == 2:
            for _ in range(2):
                tx, tz = rng.randint(x0 + 2, x1 - 2), rng.randint(z0 + 2, z1 - 2)
                if all((tx + dx, tz + dz) not in built for dx in range(-3, 4) for dz in range(-3, 4)):
                    _tree(D_, tx, tz, rng)
    # 골목 장치: 막다른 골목(돌담), 2층 다리 방
    bridges = deads = 0
    for (x0, z0, x1, z1, g, main) in streets:
        if main:
            continue
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        zn = zone_of(math.hypot(cx, cz))
        along_z = (x1 - x0 + 1) == g
        L = (z1 - z0 + 1) if along_z else (x1 - x0 + 1)
        if zn <= 1 and g <= 4 and rng.random() < 0.3 and L > 12:
            # 한쪽 끝 막기
            end = rng.choice((0, 1))
            for t in range(g):
                p = ((x0 + t, z0 if end == 0 else z1) if along_z else (x0 if end == 0 else x1, z0 + t))
                if not near_plaza(p[0], p[1], p[0], p[1]):
                    D_.b[(p[0], 0, p[1])] = 'mossy_cobblestone' if rng.random() < 0.3 else 'cobblestone'
                    D_.b[(p[0], 1, p[1])] = 'cobblestone_wall'
            deads += 1
        if zn == 0 and g <= 3:
            for _ in range(4):
                if rng.random() > 0.8 or L < 10:
                    continue
                s0 = rng.randint(2, L - 5)
                cells = []
                for t in range(s0, s0 + 3):
                    for u in range(g):
                        cells.append((x0 + u, z0 + t) if along_z else (x0 + t, z0 + u))
                # 양쪽 벽(y 5–7)이 있어야 함
                def wall_ok(xx, zz):
                    return all((xx, y, zz) in D_.b for y in (5, 6, 7))
                if along_z:
                    ok = all(wall_ok(x0 - 1, z0 + t) and wall_ok(x1 + 1, z0 + t) for t in range(s0, s0 + 3))
                else:
                    ok = all(wall_ok(x0 + t, z0 - 1) and wall_ok(x0 + t, z1 + 1) for t in range(s0, s0 + 3))
                if not ok or any(near_plaza(c[0], c[1], c[0], c[1], 4) for c in cells):
                    continue
                for (cxx, czz) in cells:
                    D_.b[(cxx, 4, czz)] = 'spruce_planks'
                    D_.b[(cxx, 8, czz)] = slab('mangrove')
                for t in (s0, s0 + 2):
                    for u in range(g):
                        c = (x0 + u, z0 + t) if along_z else (x0 + t, z0 + u)
                        for y in (5, 6, 7):
                            D_.b[(c[0], y, c[1])] = 'white_terracotta' if (y == 6 and u == g // 2) is False else 'glass_pane'
                        fac = ('north' if t == s0 else 'south') if along_z else ('west' if t == s0 else 'east')
                        D_.b[(c[0], 3, c[1])] = stairs('spruce', {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}[fac], 'top')
                bridges += 1
    # 광장: 분수·노점·종탑(3차 그대로)
    paste(D_, fountain(), 0, 0, 0, 0)
    for (px, pz, k) in ((0, -20, 0), (0, 20, 2), (20, 0, 1), (-20, 0, 3)):
        paste(D_, l20_market(), px, 0, pz, k, replace=False)
    paste(D_, l11_belltower(), 21, 0, -16, 0, replace=False)
    # 땅
    street_cells = set()
    for (x0, z0, x1, z1, g, main) in streets:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                street_cells.add((x, z))
    for x in range(-HALF - 6, HALF + 7):
        for z in range(-HALF - 6, HALF + 7):
            if (x, -1, z) in D_.b:
                continue
            d = math.hypot(x, z)
            if d < RP:
                m = 'polished_andesite' if int(d) % 5 == 0 else M(D_, PAVE)()
            elif (x, z) in street_cells or (x < -HALF or x > HALF or z < -HALF or z > HALF):
                m = M(D_, PAVE)() if d < 70 else M(D_, {'cobblestone': 1, 'dirt_path': 3, 'gravel': 1})() if d < 100 else M(D_, {'dirt_path': 4, 'coarse_dirt': 1})()
                if d > HALF + 2:
                    m = GRASS
            elif d < 64:
                m = M(D_, PAVE)()
            elif d < 90 and rng.random() < 0.35:
                m = M(D_, PAVE)()
            else:
                m = GRASS
            D_.b[(x, -1, z)] = m
            D_.b[(x, -2, z)] = 'dirt' if m == GRASS else 'stone'
    D_.connect()
    D_.counts = counts
    D_.stats = dict(골목=len(streets), 구역=len(leaves), 다리방=bridges, 막다른골목=deads)
    return D_

DESIGNS = [
    ('lob_l1_trade', '로비 1. 상단 교역관 — 무역', l1_trade),
    ('lob_l2_shop', '로비 2. 잡화점 — 상점', l2_shop),
    ('lob_l3_kitchen', '로비 3. 솥단지 식당 — 요리', l3_kitchen),
    ('lob_l4_smithy', '로비 4. 대장간 — 대장간', l4_smithy),
    ('lob_l5_alchemy', '로비 5. 연금술 연구소 — 연금술', l5_alchemy),
    ('lob_l6_bakery', '로비 6. 빵집 — 상점', l6_bakery),
    ('lob_l7_inn', '로비 7. 여관', l7_inn),
    ('lob_l8_tavern', '로비 8. 선술집', l8_tavern),
    ('lob_l9_tailor', '로비 9. 재단사', l9_tailor),
    ('lob_l10_herbalist', '로비 10. 약초상', l10_herbalist),
    ('lob_l11_belltower', '로비 11. 종탑', l11_belltower),
    ('lob_l12_passage', '로비 12. 아치 통로 집', l12_passage),
    ('lob_l13_row_a', '로비 13. 연립 집 A', l13_row_a),
    ('lob_l14_row_b', '로비 14. 연립 집 B', l14_row_b),
    ('lob_l15_corner', '로비 15. 모서리 집', l15_corner),
    ('lob_l16_stairhouse', '로비 16. 계단 집', l16_stairhouse),
    ('lob_l17_guard', '로비 17. 경비 초소', l17_guard),
    ('lob_l18_library', '로비 18. 서점', l18_library),
    ('lob_l19_stable', '로비 19. 마구간', l19_stable),
    ('lob_l20_market', '로비 20. 시장 노점', l20_market),
    ('lob_fountain', '로비 광장 분수(개수 밖, 2배)', fountain),
    ('lob_chapel', '로비 예배당', chapel),
    ('lob_windmill', '로비 풍차', windmill),
    ('lob_town_maze', '로비 시가지 미로형(4차)', town_maze),
]
