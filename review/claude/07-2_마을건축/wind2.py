"""바람마을 건축물 20종 + 큰 수도원 1(가짓수 밖).

모티브: 사용자 세이브 「바람의 수도원」(겹처마 탑·자작 벽·껍질 벗긴 가문비 기둥·가문비 반블록 지붕·등불·휘어진 다리),
공중 사원(고원 꼭대기 원통 탑 + 청록 원뿔 지붕), 네팔·티베트 사원(흰 회벽 + 적갈색 띠, 검은 창틀, 금빛 꼭대기 장식,
초르텐(불탑), 마니차(경전 바퀴), 오색 깃발 줄, 다층 탑 냐타폴라).
→ 건물만 봐도 바람마을로 읽히게: 겹처마 + 오색 깃발 + 바람개비·풍경(처마 끝 등).

필수 5종: 교역소(무역)·향 가게·연 가게(상점)·공양간(가마솥 요리)·종 주조 대장간·약초 연구소(연금술).
좌표: +X 동, +Z 남(앞), y=-1 땅 윗면. 다 지은 뒤 원점을 앞쪽 가운데 땅 위로 옮긴다.
"""
import math
from kit2 import (Build, st, stairs, slab, log, lantern, chain, candle, trapdoor, name_of, FULL, foundation, fill, clear,
                  walls, band, door, opening, gable, flat_roof, column, disk, ring, cylinder, M, win, banner, hang_sign,
                  cook_spot, forge, smith_tools, alchemy_table, barrels, crates, chimney, frame_walls)

# ---------------- 재질 ----------------
STONE = {'tuff_bricks': 5, 'polished_tuff': 1, 'deepslate_bricks': 2}      # 받침돌(세이브 암반 = 심층암·응회암)
ROCK = {'deepslate[axis=y]': 3, 'tuff': 2, 'cobbled_deepslate': 1}                   # 암반 덩어리
PAVE = {'polished_tuff': 3, 'tuff_bricks': 1}                                # 마당 바닥
WALLW = 'birch_planks'                                                       # 세이브 벽
POST = 'stripped_spruce_log'                                                 # 세이브 기둥
ROOF = 'spruce'                                                              # 세이브 지붕(반블록 겹처마)
GOLDR = 'waxed_cut_copper'                                                   # 금빛 지붕(구리)
TEAL = 'waxed_oxidized_cut_copper'                                           # 청록 원뿔 지붕(공중 사원)
WHITE = {'calcite': 6, 'polished_diorite': 1}                                # 티베트 흰 회벽
MAROON = 'mangrove_planks'                                                   # 적갈색 띠
RAIL = 'spruce_fence'
FLAG = ['blue', 'white', 'red', 'green', 'yellow']                           # 오색 깃발
SW = 'tuff_brick_wall'

import schemlib as _sl  # 시안 그림 색(보라 = 색 없음 방지)
_sl.COL.update({'gold_block': (240, 200, 50), 'lightning_rod': (200, 120, 80), 'waxed_cut_copper': (200, 110, 70),
                'waxed_oxidized_cut_copper': (80, 160, 140), 'blue_stained_glass_pane': (50, 70, 200),
                'white_stained_glass_pane': (240, 240, 240), 'red_stained_glass_pane': (200, 50, 50),
                'green_stained_glass_pane': (70, 150, 60), 'yellow_stained_glass_pane': (240, 210, 50),
                'birch_planks': (214, 196, 140), 'stripped_spruce_log': (115, 85, 50), 'tuff_bricks': (98, 102, 92),
                'chiseled_tuff_bricks': (98, 102, 92), 'polished_tuff': (100, 106, 98), 'tuff_brick_wall': (98, 102, 92),
                'mangrove_planks': (118, 54, 48), 'mangrove_slab': (118, 54, 48), 'polished_diorite': (200, 200, 200),
                'orange_carpet': (230, 120, 30), 'red_carpet': (170, 40, 40), 'yellow_carpet': (240, 200, 60),
                'orange_bed': (230, 120, 30), 'yellow_bed': (240, 200, 60), 'packed_mud': (140, 106, 80), 'mud_bricks': (140, 106, 80),
                'white_concrete': (230, 232, 232), 'moss_block': (90, 120, 50), 'moss_carpet': (90, 120, 50), 'grass_block': (100, 140, 60), 'spruce_leaves': (50, 80, 50), 'spruce_log': (60, 42, 26), 'deepslate': (78, 78, 82), 'deepslate_bricks': (70, 70, 74), 'polished_deepslate': (72, 72, 76), 'deepslate_tiles': (58, 58, 62), 'deepslate_brick_stairs': (70, 70, 74), 'tuff': (108, 110, 100), 'stripped_mangrove_log': (120, 60, 50), 'smooth_stone': (160, 160, 160)})


def bed(b, x, y, z, facing, color='orange'):
    dx, dz = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[facing]
    b.set(x, y, z, st(f'{color}_bed', facing=facing, occupied=False, part='foot'))
    b.set(x + dx, y, z + dz, st(f'{color}_bed', facing=facing, occupied=False, part='head'))


def center(b):
    """원점을 앞쪽(남쪽) 가운데 땅 위로."""
    (x0, y0, z0), (x1, y1, z1) = b.bounds()
    b.shift(-(x0 + x1) // 2, -z1)
    return b


def done(b):
    b.connect()
    return center(b)


# ---------------- 지붕 ----------------
def hroof(b, x0, z0, x1, z1, y, mat=ROOF, over=2, pitch=1, rings=None, flick=True, chimes=False, cap=None, full=None, seal=True):
    """겹처마 모임지붕. pitch=1 반 칸씩(세이브처럼 완만), 2 = 한 칸씩(계단). rings: 처마 고리만 놓고 멈춤(탑 중간층).
    flick: 네 귀를 들어 올린 처마 끝, chimes: 귀 밑 풍경(매단 등). 반환: 맨 위 블록 높이."""
    full = full or (f'{mat}_planks' if mat in ('spruce', 'birch', 'oak', 'dark_oak', 'mangrove', 'jungle', 'acacia') else mat)
    k, last = 0, y
    while True:
        lx, hx, lz, hz = x0 - over + k, x1 + over - k, z0 - over + k, z1 + over - k
        if lx > hx or lz > hz or (rings is not None and k >= rings):
            break
        h = 2 * y + k * pitch
        yy, upper = h // 2, h % 2
        for x in range(lx, hx + 1):
            for z in range(lz, hz + 1):
                if not (x in (lx, hx) or z in (lz, hz)):
                    continue
                if pitch == 1:
                    s = slab(mat, 'top' if upper else 'bottom')
                elif x in (lx, hx) and z in (lz, hz):
                    s = full
                elif lx == hx or lz == hz:
                    s = slab(mat)
                elif z == lz:
                    s = stairs(mat, 'south')
                elif z == hz:
                    s = stairs(mat, 'north')
                elif x == lx:
                    s = stairs(mat, 'east')
                else:
                    s = stairs(mat, 'west')
                b.set(x, yy, z, s)
                if k == over:   # 벽 줄: 벽 윗면과 처마 사이 틈을 막는다
                    for y2 in range(y, yy):
                        if (x, y2, z) not in b.b:
                            b.set(x, y2, z, full)
        last = yy
        k += 1
    if rings is not None and rings <= over:   # 처마 고리가 벽 줄 안까지 안 오면 벽 줄을 봉한 높이까지 메운다
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    for y2 in range(y, last + 1):
                        if (x, y2, z) not in b.b:
                            b.set(x, y2, z, full)
    if rings is not None and seal:   # 위층 바닥이 될 안쪽을 막는다
        lx, hx, lz, hz = x0 - over + k, x1 + over - k, z0 - over + k, z1 + over - k
        for x in range(lx, hx + 1):
            for z in range(lz, hz + 1):
                b.set(x, last, z, full)
    if flick:
        for (cx_, cz_, sx, sz) in ((x0 - over, z0 - over, -1, -1), (x1 + over, z0 - over, 1, -1),
                                   (x0 - over, z1 + over, -1, 1), (x1 + over, z1 + over, 1, 1)):
            b.set(cx_, y, cz_, slab(mat, 'top'))
            b.set(cx_ + sx, y, cz_, slab(mat, 'top'))
            b.set(cx_, y, cz_ + sz, slab(mat, 'top'))
            if chimes:
                b.set(cx_, y - 1, cz_, lantern(True))
    if cap and rings is None:
        cxm, czm = (x0 + x1) // 2, (z0 + z1) // 2
        for i, s in enumerate(cap):
            b.set(cxm, last + 1 + i, czm, s)
        return last + len(cap)
    return last


FINIAL = [GOLDR, 'gold_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]']


def cone(b, cx, cz, y, r, mat=TEAL, steep=2, tip=True):
    """원뿔 지붕(공중 사원 탑). steep: 반지름 1 줄 때 오르는 칸 수."""
    yy = y
    for rr in range(r, 0, -1):
        for _ in range(steep):
            for (x, z) in ring(cx, cz, rr):
                dx, dz = x - cx, z - cz
                if abs(dx) == abs(dz):
                    s = mat
                elif abs(dx) > abs(dz):
                    s = stairs(mat, 'east' if dx < 0 else 'west')
                else:
                    s = stairs(mat, 'south' if dz < 0 else 'north')
                b.set(x, yy, z, s)
            for (x, z) in disk(cx, cz, rr - 1):
                if (x, yy, z) not in b.b and rr > 1:
                    pass
            yy += 1
    b.set(cx, yy, cz, mat)
    if tip:
        b.set(cx, yy + 1, cz, 'gold_block')
        b.set(cx, yy + 2, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
        return yy + 2
    return yy


# ---------------- 몸체 ----------------
def plinth(b, x0, z0, x1, z1, h, mat=STONE, top=PAVE, steps=('south',), sw=5, edge=True):
    """돌 받침단(y=-2..h-1, 윗면 h-1). steps: 계단을 낼 면. 반환: 윗면 위 칸 높이(h)."""
    fill(b, x0, -2, z0, x1, h - 2, z1, mat)
    fill(b, x0, h - 1, z0, x1, h - 1, z1, top)
    if edge:   # 가장자리 돌림띠(반블록 테)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    b.set(x, h - 1, z, 'chiseled_tuff_bricks' if (x + z) % 6 == 0 else 'polished_tuff')
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    for side in steps:
        stair_run(b, side, x0, z0, x1, z1, h, sw)
    return h


def stair_run(b, side, x0, z0, x1, z1, h, sw=5, mat='tuff_brick'):
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    for i in range(h):
        y = h - 1 - i
        for w in range(-(sw // 2), sw // 2 + 1):
            if side == 'south':
                p, f = (cx + w, y, z1 + 1 + i), 'north'
            elif side == 'north':
                p, f = (cx + w, y, z0 - 1 - i), 'south'
            elif side == 'east':
                p, f = (x1 + 1 + i, y, cz + w), 'west'
            else:
                p, f = (x0 - 1 - i, y, cz + w), 'east'
            edge = abs(w) == sw // 2
            b.set(*p, f'{mat}_wall' if edge and y >= 0 and False else stairs(mat, f))
            for yy in range(-2, y):
                b.set(p[0], yy, p[2], M(b, STONE)())


def hall(b, x0, z0, x1, z1, y0, h, wall=WALLW, post=POST, every=3, floor='spruce_planks', winbays=2, door_side='south',
         door_at=None, pane='glass_pane', doorw='spruce'):
    """목조 칸(세이브 벽): 기둥·들보 + 자작 벽, 칸마다 창, 바닥."""
    frame_walls(b, x0, z0, x1, z1, y0, y0 + h - 1, post, wall, every=every, sill=False)
    fill(b, x0 + 1, y0 - 1, z0 + 1, x1 - 1, y0 - 1, z1 - 1, floor)
    lattice(b, x0, z0, x1, z1, y0 + 1, min(2, h - 2), every, winbays, pane)
    if door_side:
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        if door_side == 'south':
            dx, dz = (door_at if door_at is not None else cx), z1
        elif door_side == 'north':
            dx, dz = (door_at if door_at is not None else cx), z0
        elif door_side == 'east':
            dx, dz = x1, (door_at if door_at is not None else cz)
        else:
            dx, dz = x0, (door_at if door_at is not None else cz)
        b.set(dx, y0 + 2, dz, log(post, 'x' if door_side in ('south', 'north') else 'z'))
        door(b, dx, y0, dz, door_side, doorw)


def lattice(b, x0, z0, x1, z1, y, h, every=3, bays=2, pane='glass_pane'):
    """기둥 사이 칸에 창(bays 칸마다 한 칸)."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not (x in (x0, x1) or z in (z0, z1)) or (x in (x0, x1) and z in (z0, z1)):
                continue
            t = (x - x0) if z in (z0, z1) else (z - z0)
            n = (x1 - x0) if z in (z0, z1) else (z1 - z0)
            if t % every == 0 or t >= n:
                continue
            if (t // every) % bays != bays // 2 % bays and bays > 1:
                continue
            for dy in range(h):
                if name_of(b.b.get((x, y + dy, z), 'air')) == WALLW or name_of(b.b.get((x, y + dy, z), 'air')) in ('calcite', 'polished_diorite'):
                    b.set(x, y + dy, z, pane)


def frame_c(b, cx, cz, hs, y0, y1, wall=WALLW, pane='glass_pane'):
    """탑 한 층 벽: 기둥을 탑 가운데 기준 3칸마다(층이 바뀌어도 기둥·창이 위아래로 줄 맞음), 위 도리·아래 깔도리 통나무,
    창은 가운데에서 대칭인 칸에 2칸 폭·2칸 높이."""
    x0, x1, z0, z1 = cx - hs, cx + hs, cz - hs, cz + hs
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not (x in (x0, x1) or z in (z0, z1)):
                continue
            alx = z in (z0, z1) and x not in (x0, x1)
            c = (x - cx) if alx else (z - cz)
            corner = x in (x0, x1) and z in (z0, z1)
            post = corner or c % 3 == 0
            bay = c // 3 if c >= 0 else -(c // 3) - 1 if c % 3 else 0
            for y in range(y0, y1 + 1):
                if post:
                    b.set(x, y, z, log(POST))
                elif y in (y0, y1):
                    b.set(x, y, z, log(POST, 'x' if alx else 'z'))
                elif y in (y0 + 1, y0 + 2) and bay % 2 == 0 and abs(c) < hs - 0 and y1 - y0 >= 4:
                    b.set(x, y, z, pane)
                else:
                    b.set(x, y, z, wall)


def tier_tower(b, cx, cz, sizes, y0, fh=5, roof=ROOF, over=2, chimes=True, wall=WALLW, cap=None, balcony=(),
               pane='glass_pane', door_side='south', ladder_core=True, top_pitch=1, record=None):
    """겹처마 탑(세이브 탑): sizes = 층마다 반폭. 층 위에 처마 고리, 맨 위는 모임지붕 + 꼭대기 장식.
    가운데 심주(통나무) 남쪽 면에 사다리. 반환: 맨 위 높이."""
    y = y0
    n = len(sizes)
    for i, hs in enumerate(sizes):
        x0, x1, z0, z1 = cx - hs, cx + hs, cz - hs, cz + hs
        frame_c(b, cx, cz, hs, y, y + fh - 1, wall, pane)
        if record is not None:
            record.append((y, hs))
        fill(b, x0 + 1, y - 1, z0 + 1, x1 - 1, y - 1, z1 - 1, 'spruce_planks')
        if i > 0:   # 아래 처마 반블록 위에 벽이 뜨지 않게: 벽 밑 한 줄을 통나무 깔도리로
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    if x in (x0, x1) or z in (z0, z1):
                        b.set(x, y - 1, z, log(POST, 'x' if z in (z0, z1) and x not in (x0, x1) else 'z' if x in (x0, x1) and z not in (z0, z1) else 'y'))
        if i == 0 and door_side:
            door(b, cx, y, z1 if door_side == 'south' else z0, door_side, 'spruce')
            b.set(cx, y + 2, z1 if door_side == 'south' else z0, log(POST, 'x'))
        if i in balcony:   # 층 둘레 발코니
            for (x, z) in [(x, z) for x in range(x0 - 2, x1 + 3) for z in range(z0 - 2, z1 + 3)
                           if not (x0 - 1 < x < x1 + 1 and z0 - 1 < z < z1 + 1)]:
                b.set(x, y - 1, z, slab('spruce', 'top'))
                if x in (x0 - 2, x1 + 2) or z in (z0 - 2, z1 + 2):
                    b.set(x, y, z, RAIL)
        last = i == n - 1
        if last:
            top = hroof(b, x0, z0, x1, z1, y + fh, roof, over, pitch=top_pitch, flick=True, chimes=chimes,
                        cap=cap or FINIAL)
        else:
            top = hroof(b, x0, z0, x1, z1, y + fh, roof, over, pitch=1, rings=over + 2, flick=True, chimes=chimes)
            y = top + 1
    if ladder_core:
        for yy in range(y0, top - 1):
            if (cx, yy, cz) not in b.b or name_of(b.b[(cx, yy, cz)]).endswith('planks') or name_of(b.b[(cx, yy, cz)]).endswith('slab'):
                b.set(cx, yy, cz, log(POST))
            q = (cx, yy, cz + 1)
            s = b.b.get(q)
            if s is None or name_of(s).endswith(('planks', 'slab')):
                if yy < top - 2:
                    b.set(cx, yy, cz + 1, st('ladder', facing='south', waterlogged=False))
    return top


def tibet(b, x0, z0, x1, z1, y0, floors, fh=4, gold=True, roof_mat='polished_tuff', door_side='south', win_every=4):
    """티베트식 흰 회벽 건물: 흰 벽 + 맨 위 적갈색 띠 2줄 + 금빛 장식, 검은 창틀 창, 평지붕. 반환: 지붕 위 칸 높이."""
    H = floors * fh + 2
    walls(b, x0, z0, x1, z1, y0, y0 + H - 1, WHITE)
    for y in (y0 + H - 2, y0 + H - 1):
        band(b, x0, z0, x1, z1, y, MAROON)
    for f in range(1, floors):
        fill(b, x0 + 1, y0 + f * fh - 1, z0 + 1, x1 - 1, y0 + f * fh - 1, z1 - 1, 'spruce_planks')
    fill(b, x0 + 1, y0 - 1, z0 + 1, x1 - 1, y0 - 1, z1 - 1, 'spruce_planks')
    flat_roof(b, x0, z0, x1, z1, y0 + H, roof_mat)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                b.set(x, y0 + H, z, slab(MAROON.replace('_planks', ''), 'bottom') if (x + z) % 2 else MAROON)
    if gold:
        for (x, z) in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
            b.set(x, y0 + H + 1, z, 'gold_block'); b.set(x, y0 + H + 2, z, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
        for x in range(x0 + 3, x1 - 2, 4):   # 띠의 금 장식 원
            for z in (z0, z1):
                b.set(x, y0 + H - 2, z, 'gold_block')
    # 검은 창틀 창
    for f in range(floors):
        y = y0 + f * fh + 1
        for x in range(x0 + 2, x1 - 1, win_every):
            for z, face in ((z0, 'north'), (z1, 'south')):
                tib_window(b, x, y, z, face)
        for z in range(z0 + 2, z1 - 1, win_every):
            for x, face in ((x0, 'west'), (x1, 'east')):
                tib_window(b, x, y, z, face)
    if door_side == 'south':
        cx = (x0 + x1) // 2
        for dx in (-1, 0, 1):
            for dy in (0, 1, 2):
                b.set(cx + dx, y0 + dy, z1, None)
        door(b, cx, y0, z1, 'south', 'dark_oak'); b.set(cx - 1, y0, z1, 'polished_blackstone'); b.set(cx + 1, y0, z1, 'polished_blackstone')
        b.set(cx - 1, y0 + 1, z1, 'polished_blackstone'); b.set(cx + 1, y0 + 1, z1, 'polished_blackstone')
        for dx in (-2, -1, 0, 1, 2):
            b.set(cx + dx, y0 + 3, z1 + 1, slab(MAROON.replace('_planks', ''), 'top'))
        b.set(cx, y0 + 2, z1, MAROON)
    return y0 + H + 1


def tib_window(b, x, y, z, face):
    ox, oz = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[face]
    sx, sz = (1, 0) if face in ('north', 'south') else (0, 1)
    if name_of(b.b.get((x, y, z), 'air')) not in ('calcite', 'polished_diorite'):
        return
    for dy in (0, 1):
        b.set(x, y + dy, z, 'glass_pane')
        for s in (-1, 1):
            if name_of(b.b.get((x + sx * s, y + dy, z + sz * s), 'air')) in ('calcite', 'polished_diorite'):
                b.set(x + sx * s, y + dy, z + sz * s, 'polished_blackstone')
    if (x + ox, y + 2, z + oz) not in b.b:
        b.set(x + ox, y + 2, z + oz, trapdoor('dark_oak', face, 'top', True) if False else st('dark_oak_trapdoor', facing=face, half='top', open=False, powered=False, waterlogged=False))


# ---------------- 바람·사원 소품 ----------------
def flags(b, x0, z0, x1, z1, y0, y1, sag=2, poles=True, start=0):
    poles = (poles, poles) if isinstance(poles, bool) else poles
    """축을 따라 늘어진 오색 깃발 줄(색유리 판). 양 끝 받침이 없으면 가문비 울타리 기둥."""
    if x0 != x1 and z0 != z1:
        raise ValueError('깃발 줄은 X 또는 Z 축으로만')
    n = max(abs(x1 - x0), abs(z1 - z0))
    prev = None
    for i in range(n + 1):
        t = i / max(1, n)
        x = round(x0 + (x1 - x0) * t); z = round(z0 + (z1 - z0) * t)
        y = round(y0 + (y1 - y0) * t - sag * 4 * t * (1 - t))
        if prev is not None and abs(y - prev) > 1 and 0 < i < n:   # 가파른 곳은 세로로 이어 늘어뜨림
            stp = 1 if y > prev else -1
            for yy in range(prev + stp, y, stp):
                if (x, yy, z) not in b.b:
                    b.set(x, yy, z, st(f'{FLAG[(i + start) % 5]}_stained_glass_pane', east=False, west=False, north=False, south=False, waterlogged=False))
        prev = y
        if (x, y, z) in b.b:
            continue
        if (i == 0 and poles[0]) or (i == n and poles[1]):
            if (x, y - 1, z) not in b.b:
                for yy in range(0, y):
                    if (x, yy, z) not in b.b:
                        b.set(x, yy, z, RAIL)
            b.set(x, y, z, RAIL)
            continue
        b.set(x, y, z, st(f'{FLAG[(i + start) % 5]}_stained_glass_pane', east=False, west=False, north=False, south=False, waterlogged=False))


def mast_flags(b, cx, cz, y_top, length, y_end, dirs=('north', 'south', 'east', 'west')):
    """가운데 꼭대기에서 네 방향으로 내려오는 깃발 줄(불탑 꼭대기에서 사방으로)."""
    for d in dirs:
        dx, dz = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[d]
        flags(b, cx + dx, cz + dz, cx + dx * length, cz + dz * length, y_top, y_end, sag=1, poles=(False, True),
              start={'north': 0, 'south': 2, 'east': 1, 'west': 3}[d])


def stupa(b, cx, cz, y0, r, base_steps=3):
    """초르텐(불탑): 계단 네모 기단(흰) → 반구(흰) → 금빛 상자 → 13 고리 탑신(구리) → 금 꼭대기. 반환: 꼭대기 높이."""
    y = y0
    for i in range(base_steps):
        hw = r + base_steps - i
        fill(b, cx - hw, y, cz - hw, cx + hw, y, cz + hw, WHITE)
        for x in range(cx - hw, cx + hw + 1):
            for z in (cz - hw, cz + hw):
                b.set(x, y, z, MAROON if i == base_steps - 1 else 'calcite')
        y += 1
    for dy in range(r + 1):
        rr = math.sqrt(max(0, (r + 0.4) ** 2 - dy ** 2))
        for (x, z) in disk(cx, cz, rr):
            b.set(x, y + dy, z, 'calcite' if dy < r - 1 else 'white_concrete')
    y += r + 1
    fill(b, cx - 1, y, cz - 1, cx + 1, y + 1, cz + 1, 'gold_block')
    b.set(cx, y + 1, cz - 2, 'polished_blackstone')   # 지켜보는 눈 자리(검은 점)
    b.set(cx, y + 1, cz + 2, 'polished_blackstone')
    y += 2
    rings_ = max(5, r)
    for i in range(rings_):
        b.set(cx, y + i, cz, GOLDR if i % 2 == 0 else 'gold_block')
        if i < rings_ // 2:
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                b.set(cx + dx, y + i, cz + dz, slab(GOLDR) if i % 2 == 0 else None)
    y += rings_
    b.set(cx, y, cz, 'gold_block'); b.set(cx, y + 1, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    return y + 1


def prayer_wheels(b, x0, z, x1, y, roof=True, face='south'):
    """마니차 줄: 구리 원통(2칸) + 금 띠, 위에 작은 처마."""
    for x in range(x0, x1 + 1):
        if (x - x0) % 2 == 0:
            b.set(x, y, z, 'polished_tuff')
            b.set(x, y + 1, z, GOLDR)
            b.set(x, y + 2, z, 'gold_block' if (x // 2) % 2 else GOLDR)
            b.set(x, y + 3, z, 'iron_chain[axis=y,waterlogged=false]')
        else:
            b.set(x, y, z, 'polished_tuff')
    if roof:
        for x in range(x0 - 1, x1 + 2):
            b.set(x, y + 4, z, 'spruce_planks')
            b.set(x, y + 4, z + 1, slab(ROOF))
            b.set(x, y + 4, z - 1, slab(ROOF))
        for x in (x0 - 1, x1 + 1):
            for yy in range(y, y + 4):
                b.set(x, yy, z, log(POST))


def stone_lantern(b, x, z, y=0):
    b.set(x, y, z, 'polished_tuff'); b.set(x, y + 1, z, SW); b.set(x, y + 2, z, 'chiseled_tuff_bricks')
    b.set(x, y + 3, z, lantern(False))


def pinwheel(b, x, y, z, colors=('orange', 'yellow', 'light_blue', 'white'), base=None):
    """바람개비(장대 끝, 남쪽 면). base: 장대 시작 높이."""
    for yy in range(y - 4 if base is None else base, y):
        b.set(x, yy, z, RAIL)
    b.set(x, y, z, log(POST, 'z'))
    for (dx, dy), c in zip(((0, 1), (1, 0), (0, -1), (-1, 0)), colors):
        b.set(x + dx, y + dy, z, f'{c}_wool')
        b.set(x + dx + dy, y + dy - dx, z, f'{c}_wool')


def wind_wheel(b, cx, cy, z, R, blades=4, colors=('white', 'orange'), axle=3):
    """세로 바람 바퀴(앞면 z+1): 십자 살(가문비) + 살마다 한쪽에 3칸 폭 천 날개(바람개비처럼 돌아가는 모양)."""
    for i in range(axle):
        b.set(cx, cy, z - i, log(POST, 'z'))
    b.set(cx, cy, z + 1, 'gold_block')
    arms = [((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1)), ((0, -1), (1, 0))]
    for n, ((ax, ay), (sx, sy)) in enumerate(arms):
        for k in range(1, R + 1):
            b.set(cx + ax * k, cy + ay * k, z + 1, log(POST, 'x' if ax else 'y'))
            if k >= 3:
                for w in (1, 2, 3):
                    b.set(cx + ax * k + sx * w, cy + ay * k + sy * w, z + 1, f'{colors[(n + (k % 2)) % len(colors)]}_wool')


def brazier(b, x, z, y=0):
    """향로(돌 받침 위 모닥불)."""
    b.set(x, y, z, 'chiseled_tuff_bricks')
    b.set(x, y + 1, z, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))


def rock_base(b, x0, z0, x1, z1, depth=5, rng_edge=2):
    """고원 끝에 얹을 때 쓰는 아래 암반 덩어리(땅 밑으로, 가장자리 울퉁불퉁)."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            e = min(x - x0, x1 - x, z - z0, z1 - z)
            d = depth - max(0, rng_edge - e) * 2 + b.rng.randint(-1, 0)
            for y in range(-2 - max(1, d), -1):
                b.set(x, y, z, M(b, ROCK)())


def tea_table(b, x, y, z):
    b.set(x, y, z, RAIL); b.set(x, y + 1, z, 'spruce_pressure_plate[powered=false]')
    for dx, dz, f in ((1, 0, 'west'), (-1, 0, 'east')):
        b.set(x + dx, y, z + dz, f'{"orange"}_carpet') if False else b.set(x + dx, y, z + dz, stairs('spruce', f))


def cushions(b, x0, z0, x1, z1, y, colors=('orange', 'red', 'yellow')):
    i = 0
    for x in range(x0, x1 + 1, 2):
        for z in range(z0, z1 + 1, 2):
            b.set(x, y, z, f'{colors[i % len(colors)]}_carpet'); i += 1


# =====================================================================
# 1. 교역소 — 무역
# =====================================================================
def w1_trade(seed=1):
    """바람 교역소: 받침단 위 ㄷ자 마당. 북쪽 2층 교역관(겹처마), 동서 창고 날개, 남쪽 문루. 마당에 짐·저울·야크 매는 줄,
    오색 깃발이 마당을 가로지름."""
    b = Build('바람 교역소', seed)
    W, L = 38, 32
    h = plinth(b, 0, 0, W - 1, L - 1, 2, steps=('south',), sw=7)
    # 북쪽 교역관 2층
    hall(b, 2, 2, W - 3, 11, h, 5, door_side='south')
    fill(b, 3, h + 4, 3, W - 4, h + 4, 10, 'spruce_planks')
    hall(b, 4, 3, W - 5, 10, h + 5, 4, door_side=None)
    hroof(b, 2, 2, W - 3, 11, h + 5, over=2, rings=3, chimes=True)
    hroof(b, 4, 3, W - 5, 10, h + 9, over=2, chimes=True, cap=FINIAL)
    for x in range(6, W - 6, 4):   # 남쪽 처마 밑 매단 간판·등
        b.set(x, h + 3, 13, lantern(True)) if (x, h + 4, 13) in b.b else None
    hang_sign(b, W // 2 - 6, h + 3, 11, 'south'); hang_sign(b, W // 2 + 6, h + 3, 11, 'south')
    # 교역 계산대(안쪽)
    for x in range(5, W - 5):
        b.set(x, h, 6, slab('spruce', 'top'))
    for x in range(5, W - 5, 3):
        b.set(x, h + 1, 6, 'lectern[facing=south,has_book=true,powered=false]' if x % 2 else 'barrel[facing=up,open=false]')
    barrels(b, [(3, h, 3), (4, h, 3), (3, h, 4), (W - 4, h, 3), (W - 5, h, 3), (W - 4, h, 4)])
    for x in range(8, W - 8, 5):
        b.set(x, h, 3, st('chest', facing='south', type='single', waterlogged=False))
    # 계단(2층)
    for i in range(5):
        b.set(W - 6, h + i, 9 - i, stairs('spruce', 'north'))
        b.set(W - 6, h + 4, 9 - i, None) if i < 4 else None
    # 동서 창고 날개
    for x0 in (2, W - 10):
        hall(b, x0, 13, x0 + 7, L - 6, h, 5, door_side='east' if x0 == 2 else 'west')
        hroof(b, x0, 13, x0 + 7, L - 6, h + 5, over=1, chimes=False, cap=['spruce_planks', GOLDR])
        crates(b, x0 + 2, 15, h, 5); crates(b, x0 + 2, L - 10, h, 4)
        barrels(b, [(x0 + 5, h, 16), (x0 + 5, h, 17), (x0 + 5, h + 1, 16)])
    # 남쪽 문루(기둥 4 + 겹처마)
    gx = W // 2
    for x in (gx - 3, gx + 3):
        for z in (L - 4, L - 1):
            column(b, x, z, h, 5, log(POST))
    for x in range(gx - 3, gx + 4):
        for z in (L - 4, L - 1):
            b.set(x, h + 5, z, log(POST, 'x'))
    for z in range(L - 4, L):
        b.set(gx - 3, h + 5, z, log(POST, 'z')); b.set(gx + 3, h + 5, z, log(POST, 'z'))
    hroof(b, gx - 3, L - 4, gx + 3, L - 1, h + 6, over=2, chimes=True, cap=[GOLDR, 'gold_block'])
    b.set(gx - 4, h + 4, L - 1, st('orange_wall_banner', facing='west'))
    b.set(gx + 4, h + 4, L - 1, st('orange_wall_banner', facing='east'))
    # 마당: 짐·저울·야크 줄
    crates(b, 12, 16, h, 5); crates(b, 24, 18, h, 5)
    b.set(gx, h, 18, 'chiseled_tuff_bricks'); b.set(gx, h + 1, 18, SW); b.set(gx, h + 2, 18, log(POST, 'x'))
    b.set(gx - 1, h + 2, 18, log(POST, 'x')); b.set(gx + 1, h + 2, 18, log(POST, 'x'))
    b.set(gx - 1, h + 1, 18, lantern(True)); b.set(gx + 1, h + 1, 18, lantern(True))   # 저울 접시
    for z in range(20, L - 6):
        b.set(13, h, z, RAIL) if z % 3 else b.set(13, h, z, 'hay_block[axis=y]')
    flags(b, 10, h + 7, 16, W - 11, h + 7, 16) if False else flags(b, 10, 16, W - 11, 16, h + 8, h + 8, sag=2)
    flags(b, gx, 12, gx, L - 5, h + 9, h + 6, sag=1, poles=False, start=2)
    return done(b)


# =====================================================================
# 2. 향·초 가게 — 상점
# =====================================================================
def w2_shop_incense(seed=2):
    """향·초 가게: 앞이 트인 가게(계산대), 2층 살림집, 겹처마. 앞에 큰 향로 둘."""
    b = Build('바람 향 가게', seed)
    W, L = 24, 20
    h = plinth(b, 0, 0, W - 1, L - 1, 2, sw=5)
    x0, x1, z0, z1 = 3, W - 4, 3, L - 6
    hall(b, x0, z0, x1, z1, h, 5, door_side=None)
    # 앞(남) 1층 열기: 기둥만 남기고
    for x in range(x0 + 1, x1):
        if (x - x0) % 3:
            for y in range(h, h + 4):
                b.set(x, y, z1, None)
    for x in range(x0 + 1, x1):
        b.set(x, h, z1 - 1, slab('spruce', 'top')) if x != (x0 + x1) // 2 else None
        if x % 2 and x != (x0 + x1) // 2:
            b.set(x, h + 1, z1 - 1, candle(b.rng.randint(2, 4)) if False else st('white_candle', candles=b.rng.randint(2, 4), lit=True, waterlogged=False))
    # 선반(뒷벽): 초·향 단지
    for x in range(x0 + 1, x1):
        for y in (h + 1, h + 2):
            b.set(x, y, z0 + 1, slab('spruce', 'top') if y == h + 1 else 'decorated_pot[cracked=false,facing=south,waterlogged=false]' if x % 3 == 0 else None)
        if x % 2:
            b.set(x, h + 2, z0 + 1, st(b.rng.choice(['yellow_candle', 'orange_candle', 'red_candle']), candles=3, lit=True, waterlogged=False))
    for y in range(h, h + 5):
        pass
    # 2층
    fill(b, x0 + 1, h + 4, z0 + 1, x1 - 1, h + 4, z1 - 1, 'spruce_planks')
    hall(b, x0, z0, x1, z1, h + 5, 4, door_side=None)
    for x in range(x0 - 1, x1 + 2):   # 2층 남쪽 발코니
        b.set(x, h + 4, z1 + 1, slab('spruce', 'top')); b.set(x, h + 5, z1 + 2 - 1 + 1, None)
        b.set(x, h + 4, z1 + 2, slab('spruce', 'top')); b.set(x, h + 5, z1 + 2, RAIL)
    bed(b, x0 + 2, h + 5, z0 + 2, 'south', 'orange'); bed(b, x1 - 2, h + 5, z0 + 2, 'south', 'yellow')
    for i in range(5):
        b.set(x1 - 1, h + i, z1 - 4 + i, stairs('spruce', 'south')) if False else None
    for y in range(h, h + 5):
        b.set(x1 - 1, y, z0 + 2, st('ladder', facing='west', waterlogged=False))
    b.set(x1 - 1, h + 4, z0 + 2, st('ladder', facing='west', waterlogged=False))
    hroof(b, x0, z0, x1, z1, h + 5, over=2, rings=2, chimes=True)
    hroof(b, x0, z0, x1, z1, h + 9, over=2, chimes=True, cap=FINIAL)
    # 향로·간판·깃발
    brazier(b, x0 + 2, L - 3, h - 0); brazier(b, x1 - 2, L - 3, h)
    hang_sign(b, x0, h + 3, z1, 'west') if False else hang_sign(b, (x0 + x1) // 2, h + 3, z1 + 0, 'south')
    banner(b, x0 - 1, h + 3, z1, 'west', 'orange'); banner(b, x1 + 1, h + 3, z1, 'east', 'orange')
    flags(b, 1, L - 2, W - 2, L - 2, h + 6, h + 6, sag=1)
    return done(b)


# =====================================================================
# 3. 연·바람개비 가게 — 상점
# =====================================================================
def w3_shop_kite(seed=3):
    """연·바람개비 가게: 3층 좁은 가게, 옥상 연 날리는 마루(연·바람개비 장대), 앞 줄무늬 차양 노점."""
    b = Build('바람 연 가게', seed)
    W, L = 22, 24
    h = plinth(b, 0, 0, W - 1, L - 1, 1, sw=5)
    x0, x1, z0, z1 = 4, W - 5, 3, 14
    for f in range(3):
        y = h + f * 5
        hall(b, x0, z0, x1, z1, y, 5, door_side='south' if f == 0 else None)
        if f < 2:
            fill(b, x0 + 1, y + 4, z0 + 1, x1 - 1, y + 4, z1 - 1, 'spruce_planks')
            hroof(b, x0, z0, x1, z1, y + 5, over=1, rings=1, flick=True, chimes=f == 1, seal=False)
    # 옥상 마루(평평) + 난간
    yt = h + 15
    fill(b, x0 - 1, yt - 1, z0 - 1, x1 + 1, yt - 1, z1 + 1, 'spruce_planks')
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1):
                b.set(x, yt, z, RAIL)
    # 옥상 작은 정자(북쪽 반)
    for (x, z) in ((x0, z0), (x1, z0), (x0, z0 + 4), (x1, z0 + 4)):
        column(b, x, z, yt, 4, log(POST))
    hroof(b, x0, z0, x1, z0 + 4, yt + 4, over=1, chimes=True, cap=FINIAL)
    # 연(장대 끝 마름모 양털) + 바람개비
    for (x, z, c1, c2) in ((x0 + 1, z1, 'red', 'yellow'), (x1 - 1, z1 - 2, 'light_blue', 'white')):
        for yy in range(yt, yt + 9):
            b.set(x, yy, z, RAIL)
        ky = yt + 10
        for dy, wdt in ((0, 0), (1, 1), (2, 2), (3, 1), (4, 0)):
            for dx in range(-wdt, wdt + 1):
                b.set(x + dx, ky + dy, z, f'{c1 if (dx + dy) % 2 else c2}_wool')
        b.set(x, ky - 1, z, RAIL)
    pinwheel(b, (x0 + x1) // 2, yt + 5, z1, ('orange', 'yellow', 'red', 'white'), base=yt)
    # 앞 노점 차양(줄무늬) + 진열
    for x in range(x0 - 2, x1 + 3):
        for z in range(z1 + 1, z1 + 5):
            pass
    for x in (x0 - 2, x1 + 2):
        column(b, x, z1 + 5, h, 4, RAIL)
    for x in range(x0 - 2, x1 + 3):
        for z in range(z1 + 1, z1 + 6):
            b.set(x, h + 4 - (1 if z >= z1 + 4 else 0), z, f'{"orange" if x % 2 else "white"}_wool')
    for x in range(x0, x1 + 1):
        b.set(x, h, z1 + 4, slab('spruce', 'top'))
        if x % 2 == 0:
            b.set(x, h + 1, z1 + 4, b.rng.choice(['white_banner[rotation=0]', 'orange_banner[rotation=0]', 'light_blue_banner[rotation=0]']))
    # 벽 진열 연(벽 깃발)
    for x in range(x0 + 1, x1, 2):
        banner(b, x, h + 7, z1 + 1, 'south', b.rng.choice(['red', 'yellow', 'light_blue', 'lime']))
    for y in range(h, h + 15):
        b.set(x0 + 1, y, z0 + 1, st('ladder', facing='south', waterlogged=False))
    b.set(x0 + 1, yt - 1, z0 + 1, st('ladder', facing='south', waterlogged=False))
    return done(b)


# =====================================================================
# 4. 공양간 — 가마솥 요리
# =====================================================================
def w4_kitchen(seed=4):
    """공양간: 큰 부엌 + 식당. 아궁이 줄 위 가마솥 셋(국·차), 훈제기, 굴뚝 둘(연기), 긴 상·방석. 뒷마당 우물·장독."""
    b = Build('바람 공양간', seed)
    W, L = 34, 26
    h = plinth(b, 0, 0, W - 1, L - 1, 2, sw=5)
    x0, x1, z0, z1 = 2, W - 3, 3, L - 5
    hall(b, x0, z0, x1, z1, h, 6, door_side='south', door_at=(x0 + x1) // 2)
    # 부엌(서쪽) 돌 아궁이 줄
    for x in range(x0 + 2, x0 + 11):
        b.set(x, h, z0 + 1, 'tuff_bricks'); b.set(x, h, z0 + 2, 'tuff_bricks')
    for i, x in enumerate((x0 + 3, x0 + 6, x0 + 9)):
        b.set(x, h, z0 + 2, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
        b.set(x, h + 1, z0 + 2, 'water_cauldron[level=3]')
        b.set(x, h + 1, z0 + 1, 'tuff_bricks')
    b.set(x0 + 4, h + 1, z0 + 2, 'smoker[facing=south,lit=true]'); b.set(x0 + 7, h + 1, z0 + 2, 'barrel[facing=up,open=false]')
    b.set(x0 + 10, h + 1, z0 + 2, 'smoker[facing=south,lit=true]')
    # 조리대·항아리
    for z in range(z0 + 5, z1 - 1):
        b.set(x0 + 1, h, z, slab('spruce', 'top'))
        if z % 2:
            b.set(x0 + 1, h + 1, z, 'decorated_pot[cracked=false,facing=east,waterlogged=false]')
    barrels(b, [(x0 + 2, h, z1 - 1), (x0 + 3, h, z1 - 1), (x0 + 2, h + 1, z1 - 1)])
    b.set(x0 + 5, h, z1 - 1, 'hay_block[axis=y]')
    # 칸막이 + 식당(동쪽) 긴 상 둘 + 방석
    for z in range(z0 + 1, z1):
        if z not in (z0 + 7, z0 + 8):
            b.set(x0 + 12, h, z, RAIL)
    for zt in (z0 + 5, z0 + 11):
        for x in range(x0 + 15, x1 - 2):
            b.set(x, h, zt, slab('spruce', 'top'))
            b.set(x, h, zt - 1, f'{"orange" if x % 2 else "red"}_carpet')
            b.set(x, h, zt + 1, f'{"orange" if x % 2 else "red"}_carpet')
            if x % 3 == 0:
                b.set(x, h + 1, zt, 'flower_pot')
    hroof(b, x0, z0, x1, z1, h + 6, over=2, chimes=True, cap=FINIAL)
    for x in (x0 + 4, x0 + 8):
        chimney(b, x, z0, h + 1, h + 13, 'tuff_bricks')
    for zb in (z0 + 4, z0 + 10):
        for x in range(x0 + 12, x1 + 1):
            b.set(x, h + 5, zb, log(POST, 'x'))
        for x in range(x0 + 15, x1, 4):
            b.set(x, h + 4, zb, lantern(True))
    # 뒷마당이 아니라 앞 마당: 큰 야외 가마솥(쌀죽) + 장독
    cook_spot(b, 6, h, L - 2)
    cook_spot(b, 9, h, L - 2)
    for x in range(W - 10, W - 3, 2):
        b.set(x, h, L - 2, 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    for x in range(W - 11, W - 2):
        b.set(x, h, L - 3, slab('tuff_brick')) if (x, h, L - 3) not in b.b else None
    flags(b, 3, L - 1, W - 4, L - 1, h + 5, h + 5, sag=2)
    return done(b)


# =====================================================================
# 5. 종 주조 대장간 — 대장간
# =====================================================================
def w5_smithy(seed=5):
    """종 주조 대장간: 돌 반벽 + 기둥의 트인 작업장(겹처마), 큰 화덕·용광로, 모루·숫돌, 주조 구덩이 위 걸린 큰 종,
    구리 덩이 더미, 돌 굴뚝 탑(연기). 옆 연장 창고."""
    b = Build('바람 대장간', seed)
    W, L = 32, 24
    h = plinth(b, 0, 0, W - 1, L - 1, 1, sw=5)
    x0, x1, z0, z1 = 2, 21, 3, L - 4
    # 돌 반벽 + 기둥
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                edge_post = (x - x0) % 4 == 0 and z in (z0, z1) or (z - z0) % 4 == 0 and x in (x0, x1) or (x in (x0, x1) and z in (z0, z1))
                if edge_post:
                    column(b, x, z, h, 6, log(POST))
                elif z != z1 or x < x0 + 6 or x > x1 - 6:
                    b.set(x, h, z, 'tuff_bricks'); b.set(x, h + 1, z, slab('tuff_brick'))
            if x in (x0, x1) or z in (z0, z1):
                b.set(x, h + 6, z, log(POST, 'x' if z in (z0, z1) else 'z'))
    fill(b, x0 + 1, h - 1, z0 + 1, x1 - 1, h - 1, z1 - 1, {'polished_tuff': 2, 'cobbled_deepslate': 1})
    hroof(b, x0, z0, x1, z1, h + 7, over=2, rings=3, chimes=True)
    hroof(b, x0 + 3, z0 + 3, x1 - 3, z1 - 3, h + 10, over=1, chimes=False, cap=FINIAL)
    for x in range(x0 + 3, x1 - 2):     # 위 지붕 받침 벽(통풍 창)
        for z in (z0 + 3, z1 - 3):
            b.set(x, h + 9, z, RAIL if x % 2 else 'spruce_planks')
    for z in range(z0 + 3, z1 - 2):
        for x in (x0 + 3, x1 - 3):
            b.set(x, h + 9, z, RAIL if z % 2 else 'spruce_planks')
    # 화덕 + 용광로 + 굴뚝 탑
    forge(b, x0 + 3, h, z0 + 3, mat='tuff_bricks')
    b.set(x0 + 6, h, z0 + 1, 'blast_furnace[facing=south,lit=true]'); b.set(x0 + 7, h, z0 + 1, 'blast_furnace[facing=south,lit=true]')
    smith_tools(b, x0 + 9, h, z0 + 6, 'north')
    smith_tools(b, x0 + 9, h, z0 + 11, 'south')
    # 주조 구덩이 + 걸린 큰 종(들보)
    bx, bz = x1 - 5, (z0 + z1) // 2
    for (x, z) in disk(bx, bz, 2):
        b.set(x, h - 1, z, 'polished_blackstone')
    b.set(bx, h - 1, bz, 'magma_block')
    for x in range(bx - 3, bx + 4):
        b.set(x, h + 5, bz, log(POST, 'x'))
    for x in (bx - 3, bx + 3):
        column(b, x, bz, h, 5, log(POST))
    b.set(bx, h + 4, bz, 'bell[attachment=ceiling,facing=north,powered=false]')
    b.set(bx - 1, h + 4, bz, 'iron_chain[axis=y,waterlogged=false]'); b.set(bx + 1, h + 4, bz, 'iron_chain[axis=y,waterlogged=false]')
    # 구리 덩이
    for (x, z) in ((x1 - 2, z0 + 1), (x1 - 3, z0 + 1), (x1 - 2, z0 + 2)):
        b.set(x, h, z, 'waxed_copper_block')
    b.set(x1 - 2, h + 1, z0 + 1, 'waxed_exposed_copper')
    b.set(x1 - 1, h, z1 - 1, 'water_cauldron[level=3]'); b.set(x1 - 2, h, z1 - 1, 'water_cauldron[level=3]')
    # 연장 창고(동쪽)
    hall(b, 23, 5, W - 3, L - 6, h, 5, door_side='west')
    hroof(b, 23, 5, W - 3, L - 6, h + 5, over=1, chimes=False, cap=['spruce_planks'])
    crates(b, 25, 7, h, 5); barrels(b, [(W - 4, h, L - 8), (W - 5, h, L - 8)])
    for z in range(7, L - 7, 2):
        b.set(W - 4, h + 1, z, 'grindstone[face=floor,facing=north]') if z % 4 == 1 else None
    hang_sign(b, (x0 + x1) // 2, h + 4, z1, 'south')
    for y in range(h, h + 16):
        for (x, z) in ((x0 + 2, z0 + 1), (x0 + 3, z0 + 1), (x0 + 4, z0 + 1)):
            if y > h + 1 or (x, y, z) not in b.b:
                b.set(x, y, z, 'deepslate_bricks' if y % 4 else 'chiseled_tuff_bricks')
    b.set(x0 + 3, h + 16, z0 + 1, 'hay_block[axis=y]'); b.set(x0 + 3, h + 17, z0 + 1, st('campfire', facing='north', lit=True, signal_fire=True, waterlogged=False))
    flags(b, 1, L - 1, W - 2, L - 1, h + 5, h + 5, sag=1)
    return done(b)


# =====================================================================
# 6. 약초 연구소 — 연금술
# =====================================================================
def w6_alchemy(seed=6):
    """약초·연금 연구소: 공중 사원식 원통 탑(반지름 6, 4층, 청록 원뿔 지붕) + 약초 말리는 회랑 + 약초밭.
    양조대·가마솥·책장·자수정, 꼭대기 별 관측 마루."""
    b = Build('바람 약초 연구소', seed)
    W, L = 30, 30
    h = plinth(b, 0, 0, W - 1, L - 1, 2, sw=5)
    cx, cz, R = 10, 11, 6
    for f in range(4):
        y = h + f * 5
        for yy in range(y, y + 5):
            cylinder(b, cx, cz, R, yy, yy, WHITE if yy < y + 4 else MAROON)
        for (x, z) in disk(cx, cz, R - 1):
            b.set(x, y - 1, z, 'spruce_planks' if f else 'polished_tuff')
        for (x, z) in ((cx, cz + R), (cx + R, cz), (cx - R, cz)):
            if not (f == 0 and z == cz + R):
                b.set(x, y + 1, z, 'glass_pane'); b.set(x, y + 2, z, 'glass_pane')
    door(b, cx, h, cz + R, 'south', 'dark_oak')
    for y in range(h, h + 19):
        b.set(cx, y, cz - R + 1, st('ladder', facing='south', waterlogged=False))
    # 층별 연구 소품
    alchemy_table(b, cx - 3, h, cz - 2, 5)
    b.set(cx + 3, h, cz + 1, 'water_cauldron[level=3]'); b.set(cx + 3, h, cz + 2, 'cauldron')
    for (x, z) in ring(cx, cz, R - 1):
        if abs(x - cx) > 1 or z > cz:
            b.set(x, h + 5, z, 'bookshelf'); b.set(x, h + 6, z, 'bookshelf' if (x + z) % 3 else 'chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]')
    b.set(cx, h + 5, cz + 1, 'lectern[facing=south,has_book=true,powered=false]')
    alchemy_table(b, cx - 2, h + 10, cz + 2, 4)
    b.set(cx + 2, h + 10, cz - 2, 'amethyst_block'); b.set(cx + 2, h + 11, cz - 2, 'amethyst_cluster[facing=up,waterlogged=false]')
    b.set(cx - 3, h + 10, cz - 2, 'brewing_stand[has_bottle_0=true,has_bottle_1=true,has_bottle_2=true]')
    for (x, z) in ((cx - 2, cz + 3), (cx + 2, cz + 3), (cx + 3, cz)):
        b.set(x, h + 15, z, 'flower_pot')
    b.set(cx, h + 15, cz + 2, 'cartography_table')
    # 처마 고리 + 원뿔 지붕
    yt = h + 20
    for (x, z) in ring(cx, cz, R + 2):
        b.set(x, yt - 1, z, slab(ROOF, 'top'))
    for (x, z) in ring(cx, cz, R + 1):
        b.set(x, yt - 1, z, slab(ROOF, 'top'))
    for (x, z) in disk(cx, cz, R):
        b.set(x, yt - 1, z, 'spruce_planks')
    cone(b, cx, cz, yt, R + 1, TEAL, steep=2)
    # 관측 발코니(3층 바깥 고리 + 난간)
    for (x, z) in ring(cx, cz, R + 1):
        b.set(x, h + 14, z, slab('spruce', 'top'))
    for (x, z) in ring(cx, cz, R + 2):
        b.set(x, h + 14, z, slab('spruce', 'top')); b.set(x, h + 15, z, RAIL)
    b.set(cx, h + 16, cz + R, None); b.set(cx, h + 16, cz + R, None)
    b.set(cx, h + 15, cz + R, None); b.set(cx, h + 16, cz + R, None)
    door(b, cx, h + 15, cz + R, 'south', 'dark_oak')
    # 약초 말리는 회랑(동쪽): 기둥 + 처마, 매단 약초(덩굴 대신 화분·건초)
    X0, X1, Z0, Z1 = cx + R + 2, W - 3, 5, 17
    for x in range(X0, X1 + 1, 3):
        for z in (Z0, Z1):
            column(b, x, z, h, 4, log(POST))
    for x in range(X0, X1 + 1):
        for z in (Z0, Z1):
            b.set(x, h + 4, z, log(POST, 'x'))
    for z in range(Z0, Z1 + 1):
        for x in (X0, X1):
            b.set(x, h + 4, z, log(POST, 'z'))
    hroof(b, X0, Z0, X1, Z1, h + 5, over=1, chimes=True, cap=['spruce_planks', GOLDR])
    for x in range(X0 + 1, X1):
        for z in range(Z0 + 2, Z1 - 1, 3):
            b.set(x, h + 4, z, 'spruce_planks' if False else log(POST, 'x'))
            b.set(x, h + 3, z, b.rng.choice(['hay_block[axis=x]', lantern(True), 'iron_chain[axis=y,waterlogged=false]']))
            if name_of(b.b[(x, h + 3, z)]) == 'iron_chain':
                b.set(x, h + 2, z, 'dried_kelp_block')
    for x in range(X0 + 1, X1, 2):
        b.set(x, h, Z0 + 1, 'barrel[facing=up,open=false]')
    # 약초밭(남쪽): 흙 + 꽃·고사리 + 물길
    for x in range(2, W - 2):
        for z in range(L - 9, L - 3):
            if z == L - 6:
                b.set(x, h - 1, z, st('water', level=0))
            else:
                b.set(x, h - 1, z, 'farmland[moisture=7]' if x % 4 else 'rooted_dirt')
                if x % 4:
                    b.set(x, h, z, b.rng.choice(['wheat[age=7]', 'potatoes[age=7]', 'beetroots[age=3]', 'carrots[age=7]']))
                else:
                    b.set(x, h, z, b.rng.choice(['fern', 'allium', 'azure_bluet', 'lily_of_the_valley']))
    flags(b, 2, L - 2, W - 3, L - 2, h + 4, h + 4, sag=1)
    return done(b)


# =====================================================================
# 7. 5층 탑 (냐타폴라)
# =====================================================================
def w7_pagoda(seed=7):
    """다섯 겹 지붕 탑: 다섯 단 계단 기단(층마다 수호 석상 한 쌍) 위 5층 탑, 처마 끝 풍경."""
    b = Build('바람 5층 탑', seed)
    W = 29
    c = W // 2
    for i in range(5):
        hw = c - i * 2
        fill(b, c - hw, -2 + 0 if i == 0 else i * 2 - 2, c - hw, c + hw, i * 2 + 1 - 1, c + hw, STONE) if False else None
    y = 0
    for i in range(5):
        hw = c - i * 2
        fill(b, c - hw, -2 if i == 0 else y - 2, c - hw, c + hw, y, c + hw, STONE)
        for x in range(c - hw, c + hw + 1):
            for z in (c - hw, c + hw):
                b.set(x, y, z, 'chiseled_tuff_bricks' if x % 4 == 0 else 'polished_tuff')
        for z in range(c - hw, c + hw + 1):
            for x in (c - hw, c + hw):
                b.set(x, y, z, 'chiseled_tuff_bricks' if z % 4 == 0 else 'polished_tuff')
        # 남쪽 계단 + 석상 한 쌍
        for w in range(-2, 3):
            b.set(c + w, y, c + hw, stairs('tuff_brick', 'north'))
            b.set(c + w, y - 1, c + hw + 1, stairs('tuff_brick', 'north')) if i == 0 else None
        for s in (-3, 3):
            b.set(c + s, y + 1, c + hw - 1, 'polished_tuff')
            b.set(c + s, y + 2, c + hw - 1, 'chiseled_tuff')
            b.set(c + s, y + 3, c + hw - 1, stairs('tuff_brick', 'south'))
        y += 2
    top = tier_tower(b, c, c, [5, 5, 4, 3, 2], y, fh=5, over=2, chimes=True, cap=FINIAL + [])
    # 탑 벽 밑 한 칸 띠(벽이 기단 위에 떠 있던 틈) 채우기 + 문 앞 계단(11/21 통행 검토)
    for (x, yy, z), v in list(b.b.items()):
        if yy == y and (x, y - 1, z) not in b.b and (x, y - 2, z) in b.b:
            b.set(x, y - 1, z, 'polished_tuff')
    # 남쪽 계단을 한 칸 바깥으로 옮겨 탑 문턱(y-1 윗면)까지 한 줄로 이어 오름(계단 밑은 꽉 채움)
    zd = c + 5 + 1                                       # 문 앞 칸
    for w in range(-2, 3):
        for k in range(-1, y):
            zz = zd + (y - 1 - k)
            b.set(c + w, k, zz, stairs('tuff_brick', 'north'))
            for yy in range(-2, k):
                v = b.b.get((c + w, yy, zz))
                if v is None or 'stairs' in v:
                    b.set(c + w, yy, zz, 'polished_tuff')
    flags(b, c, 0, c, c - 6, 1, top - 8, sag=0, poles=True) if False else None
    for s in (-1, 1):
        flags(b, c + s * (c - 1), c + c - 1, c + s * 6, c + c - 1, 4, 4, sag=0, poles=True) if False else None
    return done(b)


# =====================================================================
# 8. 큰 불탑(초르텐) + 마니차 고리
# =====================================================================
def w8_stupa(seed=8):
    """큰 초르텐: 세 단 흰 기단·반구·금빛 탑신, 둘레 마니차 회랑(동서남북), 꼭대기에서 사방 깃발 줄."""
    b = Build('바람 큰 불탑', seed)
    W = 33
    c = W // 2
    fill(b, 0, -2, 0, W - 1, -1, W - 1, PAVE)
    top = stupa(b, c, c, 0, 8, base_steps=3)
    for (z, x0, x1) in ((1, 4, W - 5), (W - 2, 4, W - 5)):
        prayer_wheels(b, x0, z, x1, 0)
    # 동서는 회랑을 옆으로(축 돌림)
    side = Build('_', 1)
    prayer_wheels(side, 4, 0, W - 5, 0)
    for (x, y, z), s in side.b.items():
        from kit2 import rot_state
        b.set(1, y, x, rot_state(s, 1)) if False else None
    for (x, y, z), s in side.b.items():
        from kit2 import rot_state
        b.set(1 + z, y, x, rot_state(s, 1))
        b.set(W - 2 - z, y, x, rot_state(s, 1))
    mast_flags(b, c, c, top - 2, c - 1, 6)
    for (x, z) in ((2, 2), (W - 3, 2), (2, W - 3), (W - 3, W - 3)):
        stone_lantern(b, x, z)
    for (x, z) in ((c - 4, W - 4), (c + 4, W - 4)):
        brazier(b, x, z)
    return done(b)


# =====================================================================
# 9. 승려 숙소
# =====================================================================
def w9_dorm(seed=9):
    """승려 숙소: 티베트식 흰 회벽 3층(적갈 띠·검은 창틀), 남쪽 나무 발코니, 옥상 금빛 지붕 정자. 방마다 주황 침대."""
    b = Build('바람 승려 숙소', seed)
    W, L = 36, 22
    h = plinth(b, 0, 0, W - 1, L - 1, 1, sw=5)
    x0, x1, z0, z1 = 2, W - 3, 2, L - 5
    top = tibet(b, x0, z0, x1, z1, h, 3, fh=4)
    # 방(칸막이 + 침대)
    for f in range(3):
        y = h + f * 4
        for xm in range(x0 + 6, x1 - 1, 6):
            for z in range(z0 + 1, z1):
                if z != (z0 + z1) // 2:
                    b.set(xm, y, z, 'spruce_planks'); b.set(xm, y + 1, z, 'spruce_planks'); b.set(xm, y + 2, z, 'spruce_planks')
        for xm in range(x0 + 2, x1 - 2, 6):
            bed(b, xm, y, z0 + 1, 'south', 'orange'); bed(b, xm + 2, y, z0 + 1, 'south', 'yellow' if f % 2 else 'orange')
            b.set(xm + 1, y, z0 + 1, 'barrel[facing=up,open=false]'); b.set(xm + 1, y + 1, z0 + 1, st('orange_candle', candles=2, lit=True, waterlogged=False))
        b.set(x1 - 1, y, z1 - 1, st('ladder', facing='west', waterlogged=False))
        for yy in range(y, y + 4):
            b.set(x1 - 1, yy, z1 - 2, st('ladder', facing='west', waterlogged=False))
    # 남쪽 발코니(2·3층)
    for f in (1, 2):
        y = h + f * 4 - 1
        for x in range(x0 + 1, x1):
            b.set(x, y, z1 + 1, slab('spruce', 'top')); b.set(x, y + 1, z1 + 1, RAIL if x % 6 else log(POST))
        for x in range(x0 + 1, x1, 6):
            b.set(x, y - 1, z1 + 1, stairs('spruce', 'south', 'top'))
            b.set(x, y + 1, z1, None); b.set(x, y + 2, z1, None)
            b.set(x, y + 1, z1, st('spruce_door', facing='south', half='lower', hinge='left', open=False, powered=False))
            b.set(x, y + 2, z1, st('spruce_door', facing='south', half='upper', hinge='left', open=False, powered=False))
    # 옥상 금빛 지붕 정자
    px0, px1 = (x0 + x1) // 2 - 4, (x0 + x1) // 2 + 4
    for (x, z) in ((px0, z0 + 3), (px1, z0 + 3), (px0, z1 - 3), (px1, z1 - 3)):
        column(b, x, z, top, 4, log(POST))
    walls(b, px0, z0 + 3, px1, z1 - 3, top, top + 3, WALLW, corner=log(POST))
    lattice(b, px0, z0 + 3, px1, z1 - 3, top + 1, 2, 3, 1)
    hroof(b, px0, z0 + 3, px1, z1 - 3, top + 4, mat=GOLDR, over=2, chimes=True, cap=['gold_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]'], full=GOLDR)
    for y in range(h + 8, top):
        b.set(x0 + 1, y, z0 + 1, st('ladder', facing='south', waterlogged=False))
    b.set(x0 + 1, top - 1, z0 + 1, None)
    flags(b, x0, z1 + 3, x1, z1 + 3, top - 2, top - 2, sag=3, poles=True)
    return done(b)


# =====================================================================
# 10. 경전 서고
# =====================================================================
def w10_library(seed=10):
    """경전 서고: 두 겹 지붕 2층 목조 서고, 1층 책장 줄·독서대, 2층 두루마리 선반(조각 책장), 앞 돌등 한 쌍."""
    b = Build('바람 경전 서고', seed)
    W, L = 28, 24
    h = plinth(b, 0, 0, W - 1, L - 1, 2, sw=5)
    x0, x1, z0, z1 = 3, W - 4, 3, L - 6
    hall(b, x0, z0, x1, z1, h, 6, door_side='south')
    for xr in range(x0 + 3, x1 - 1, 4):
        for z in range(z0 + 2, z1 - 2):
            for y in (h, h + 1, h + 2):
                b.set(xr, y, z, 'bookshelf')
    for x in range(x0 + 2, x1 - 1, 4):
        b.set(x, h, z1 - 1, 'lectern[facing=north,has_book=true,powered=false]')
    fill(b, x0 + 1, h + 5, z0 + 1, x1 - 1, h + 5, z1 - 1, 'spruce_planks')
    for y in range(h, h + 6):
        b.set(x0 + 5, y, z0 + 4, log(POST))
        b.set(x0 + 5, y, z0 + 5, st('ladder', facing='south', waterlogged=False))
    x2, z2 = x0 + 2, z0 + 2
    hall(b, x2, z2, x1 - 2, z1 - 2, h + 6, 5, door_side=None)
    for x in range(x2 + 1, x1 - 2):
        b.set(x, h + 6, z2 + 1, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=true,slot_3_occupied=false,slot_4_occupied=true,slot_5_occupied=true]')
        b.set(x, h + 7, z2 + 1, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=false]')
    cushions(b, x2 + 2, z2 + 4, x1 - 4, z1 - 4, h + 6)
    hroof(b, x0, z0, x1, z1, h + 6, over=2, rings=3, chimes=True)
    hroof(b, x2, z2, x1 - 2, z1 - 2, h + 11, over=2, chimes=True, cap=FINIAL)
    stone_lantern(b, x0 + 1, L - 3, h); stone_lantern(b, x1 - 1, L - 3, h)
    hang_sign(b, (x0 + x1) // 2, h + 4, z1, 'south')
    return done(b)


# =====================================================================
# 11. 종루
# =====================================================================
def w11_bell(seed=11):
    """종루: 돌 기단(4칸, 사방 아치), 위 목조 종각(두 겹 지붕), 큰 종 + 매단 당목(통나무)."""
    b = Build('바람 종루', seed)
    W = 19
    c = W // 2
    fill(b, 2, -2, 2, W - 3, 4, W - 3, STONE)
    for (dx, dz) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        for w in (-1, 0, 1):
            for y in (0, 1, 2):
                x = c + dx * (c - 2) + (w if dz else 0)
                z = c + dz * (c - 2) + (w if dx else 0)
                for k in range(0, c - 1):
                    xx = c + dx * k + (w if dz else 0); zz = c + dz * k + (w if dx else 0)
                    b.set(xx, y, zz, None)
    for x in range(2, W - 2):
        for z in range(2, W - 2):
            if x in (2, W - 3) or z in (2, W - 3):
                b.set(x, 4, z, 'chiseled_tuff_bricks' if (x + z) % 4 == 0 else 'polished_tuff')
    for i in range(5):   # 남쪽 계단(기단 위로)
        pass
    for k in range(5):
        for w in (-1, 0, 1):
            b.set(c + w, k, W - 2 + (4 - k) - 4 + 4 - 0, None)
    for k in range(5):
        for w in (-1, 0, 1):
            b.set(W - 2 + (4 - k), k, c + w, stairs('tuff_brick', 'west'))
            for yy in range(-2, k):
                b.set(W - 2 + (4 - k), yy, c + w, M(b, STONE)())
    # 종각
    y = 5
    for (x, z) in ((4, 4), (W - 5, 4), (4, W - 5), (W - 5, W - 5)):
        column(b, x, z, y, 7, log(POST))
    for x in range(4, W - 4):
        for z in (4, W - 5):
            b.set(x, y + 7, z, log(POST, 'x')); b.set(x, y, z, RAIL) if x not in (4, W - 5) else None
    for z in range(4, W - 4):
        for x in (4, W - 5):
            b.set(x, y + 7, z, log(POST, 'z')); b.set(x, y, z, RAIL) if z not in (4, W - 5) else None
    for x in range(4, W - 4):
        b.set(x, y + 7, c, log(POST, 'x'))
    b.set(c, y + 6, c, 'iron_chain[axis=y,waterlogged=false]')
    b.set(c, y + 5, c, 'bell[attachment=ceiling,facing=north,powered=false]')
    for x in range(c - 4, c - 1):   # 당목
        b.set(x, y + 4, c, log('stripped_oak_log', 'x'))
        b.set(x, y + 5, c, 'iron_chain[axis=y,waterlogged=false]') if x in (c - 4, c - 2) else None
        b.set(x, y + 6, c, 'iron_chain[axis=y,waterlogged=false]') if x in (c - 4, c - 2) else None
    hroof(b, 4, 4, W - 5, W - 5, y + 8, over=3, rings=3, chimes=True)
    hroof(b, 6, 6, W - 7, W - 7, y + 11, over=2, chimes=True, cap=FINIAL)
    for x in range(6, W - 6):
        for z in (6, W - 7):
            b.set(x, y + 10, z, RAIL)
    for z in range(6, W - 6):
        for x in (6, W - 7):
            b.set(x, y + 10, z, RAIL)
    return done(b)


# =====================================================================
# 12. 산문(사원 문)
# =====================================================================
def w12_gate(seed=12):
    """산문: 가운데 큰 통로(두 겹 지붕 문루) + 양옆 작은 통로, 담장 끝 마니차 감실, 수호 돌등, 위로 깃발 줄."""
    b = Build('바람 산문', seed)
    W, L = 35, 13
    c = W // 2
    fill(b, 0, -2, 0, W - 1, -1, L - 1, PAVE)
    # 담장(흰 회벽 + 적갈 띠)
    for x in range(0, W):
        for z in (4, 8):
            for y in range(0, 7):
                b.set(x, y, z, M(b, WHITE)() if y < 5 else MAROON)
        for z in range(5, 8):
            for y in range(0, 7):
                b.set(x, y, z, M(b, WHITE)() if y < 5 else MAROON)
    for x in range(0, W):
        for z in range(3, 10):
            b.set(x, 7, z, slab(ROOF, 'bottom') if z in (3, 9) else slab(ROOF, 'top'))
        b.set(x, 8, 6, slab(ROOF))
    # 통로 3
    for (gx, hw, hh) in ((c, 3, 8), (c - 9, 1, 4), (c + 9, 1, 4)):
        for x in range(gx - hw, gx + hw + 1):
            for z in range(3, 10):
                for y in range(0, hh):
                    b.set(x, y, z, None)
        for x in (gx - hw - 1, gx + hw + 1):
            for z in (3, 9):
                column(b, x, z, 0, hh + 1, log(POST))
        for x in range(gx - hw - 1, gx + hw + 2):
            for z in (3, 9):
                b.set(x, hh, z, log(POST, 'x'))
            if hh > 5:
                for z in range(3, 10):
                    b.set(x, hh, z, 'spruce_planks')
    # 가운데 문루
    hroof(b, c - 5, 2, c + 5, 10, 9, over=2, rings=3, chimes=True)
    walls(b, c - 3, 4, c + 3, 8, 11, 13, WALLW, corner=log(POST))
    lattice(b, c - 3, 4, c + 3, 8, 12, 1, 2, 1)
    hroof(b, c - 3, 4, c + 3, 8, 14, over=2, chimes=True, cap=FINIAL)
    banner(b, c - 4, 6, 10, 'south', 'orange'); banner(b, c + 4, 6, 10, 'south', 'orange')
    # 마니차 감실(담장 남쪽 면 끝)
    for gx in (3, W - 4):
        prayer_wheels(b, gx - 2, 11, gx + 2, 0, roof=True)
    stone_lantern(b, c - 6, 12); stone_lantern(b, c + 6, 12)
    flags(b, 0, 6, 0, 0, 0, 0) if False else None
    flags(b, c - 15, 6, c - 6, 6, 11, 15, sag=1, poles=False) if False else None
    for s in (-1, 1):
        flags(b, c + s * 17, 6, c + s * 6, 6, 10, 13, sag=1, poles=True, start=s + 1)
    return done(b)


# =====================================================================
# 13. 명상 정자
# =====================================================================
def w13_meditation(seed=13):
    """명상 정자: 벼랑 끝에 내민 마루(아래 버팀 기둥·까치발), 사방 트인 정자(겹처마), 방석·향, 둘레 난간·깃발."""
    b = Build('바람 명상 정자', seed)
    W, L = 23, 23
    rock_base(b, 0, 0, W - 1, 9, depth=6)
    fill(b, 0, -1, 0, W - 1, -1, 9, ROCK)
    # 내민 마루(남쪽 절반은 공중: 기둥으로 받침)
    y = 1
    fill(b, 1, y - 1, 1, W - 2, y - 1, L - 2, 'spruce_planks')
    for x in range(1, W - 1, 4):
        for z in range(11, L - 1, 4):
            for yy in range(-8, y - 1):
                b.set(x, yy, z, log(POST))
            b.set(x, y - 2, z + 1, stairs('spruce', 'north', 'top')) if z + 1 < L - 1 else None
    for x in range(1, W - 1):
        for z in range(1, L - 1):
            if x in (1, W - 2) or z in (1, L - 2):
                b.set(x, y, z, RAIL)
    for x in range(W // 2 - 1, W // 2 + 2):
        b.set(x, y, 1, None)
    # 정자
    x0, x1, z0, z1 = 5, W - 6, 6, L - 6
    for (x, z) in ((x0, z0), (x1, z0), (x0, z1), (x1, z1), ((x0 + x1) // 2, z0), ((x0 + x1) // 2, z1), (x0, (z0 + z1) // 2), (x1, (z0 + z1) // 2)):
        column(b, x, z, y, 5, log(POST))
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            b.set(x, y + 5, z, log(POST, 'x'))
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            b.set(x, y + 5, z, log(POST, 'z'))
    hroof(b, x0, z0, x1, z1, y + 6, over=3, rings=4, chimes=True)
    hroof(b, x0 + 2, z0 + 2, x1 - 2, z1 - 2, y + 8, over=2, chimes=True, cap=FINIAL)
    cushions(b, x0 + 2, z0 + 2, x1 - 2, z1 - 2, y, ('orange', 'yellow'))
    b.set((x0 + x1) // 2, y, (z0 + z1) // 2, 'chiseled_tuff_bricks')
    b.set((x0 + x1) // 2, y + 1, (z0 + z1) // 2, st('orange_candle', candles=4, lit=True, waterlogged=False))
    flags(b, 1, L - 2, W - 2, L - 2, y + 4, y + 4, sag=2, poles=True)
    flags(b, 1, 1, 1, L - 2, y + 4, y + 4, sag=2, poles=True, start=3)
    flags(b, W - 2, 1, W - 2, L - 2, y + 4, y + 4, sag=2, poles=True, start=1)
    return done(b)


# =====================================================================
# 14. 짐승 마구간
# =====================================================================
def w14_stable(seed=14):
    """짐승 마구간(야크·큰 날짐승): 높은 목조 외양간(지붕 밑 다락에 꼴), 칸막이 우리 8, 물통, 큰 앞문, 둘레 울타리 마당."""
    b = Build('바람 마구간', seed)
    W, L = 38, 26
    fill(b, 0, -2, 0, W - 1, -1, L - 1, {'coarse_dirt': 2, 'podzol[snowy=false]': 1, 'dirt': 1})
    x0, x1, z0, z1 = 2, W - 3, 2, 13
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, -1, z, 'spruce_planks' if not (x in (x0, x1) or z in (z0, z1)) else 'polished_tuff')
    frame_walls(b, x0, z0, x1, z1, 0, 8, POST, WALLW, every=4, sill=True)
    lattice(b, x0, z0, x1, z1, 5, 2, 4, 1, 'spruce_fence')
    for x in range(x0 + 1, x1):
        if (x - x0) % 4:
            for y in range(0, 5):
                b.set(x, y, z1, None)
    # 우리 칸
    for x in range(x0 + 4, x1, 4):
        for z in range(z0 + 1, z0 + 7):
            b.set(x, 0, z, RAIL); b.set(x, 1, z, RAIL)
    for x in range(x0 + 1, x1):
        b.set(x, 0, z0 + 7, RAIL if (x - x0) % 4 != 2 else st('spruce_fence_gate', facing='south', in_wall=False, open=False, powered=False))
    for x in range(x0 + 2, x1, 4):
        b.set(x, 0, z0 + 1, 'hay_block[axis=x]'); b.set(x + 1, 0, z0 + 1, 'water_cauldron[level=3]')
    # 다락(꼴)
    fill(b, x0 + 1, 5, z0 + 1, x1 - 1, 5, z0 + 6, 'spruce_planks')
    for x in range(x0 + 1, x1 - 1, 2):
        b.set(x, 6, z0 + 1, 'hay_block[axis=x]'); b.set(x + 1, 6, z0 + 1, 'hay_block[axis=x]'); b.set(x, 7, z0 + 1, 'hay_block[axis=x]')
    for y in range(0, 6):
        b.set(x0 + 1, y, z0 + 8, st('ladder', facing='east', waterlogged=False))
    hroof(b, x0, z0, x1, z1, 9, over=2, pitch=1, chimes=True, cap=['spruce_planks', GOLDR])
    # 앞 마당 울타리
    for x in range(1, W - 1):
        b.set(x, 0, L - 2, RAIL if x != W // 2 else st('spruce_fence_gate', facing='south', in_wall=False, open=False, powered=False))
    for z in range(z1 + 1, L - 1):
        b.set(1, 0, z, RAIL); b.set(W - 2, 0, z, RAIL)
    for x in range(5, W - 5, 7):
        b.set(x, 0, L - 5, 'hay_block[axis=y]'); b.set(x + 1, 0, L - 5, 'water_cauldron[level=3]')
    # 큰 날짐승 횃대(지붕 위 장대)
    for (x, z) in ((x0, z1 + 3), (x1, z1 + 3)):
        for y in range(0, 12):
            b.set(x, y, z, log(POST))
        for d in (-1, 1):
            b.set(x + d, 11, z, log(POST, 'x'))
        b.set(x, 12, z, st('orange_banner', rotation=0))
    flags(b, x0, z1 + 3, x1, z1 + 3, 11, 11, sag=3, poles=False)
    return done(b)


# =====================================================================
# 15. 바람 바퀴 탑
# =====================================================================
def w15_wind_tower(seed=15):
    """바람 바퀴 탑: 돌 아래층(곡식 빻는 방) + 목조 위층 2단, 남쪽 큰 여섯 날개 바람 바퀴(흰·주황 천),
    꼭대기 겹처마·풍경, 옆 깃발 장대."""
    b = Build('바람 바퀴 탑', seed)
    W, L = 23, 23
    c = W // 2
    fill(b, 0, -2, 0, W - 1, -1, L - 1, PAVE)
    walls(b, c - 5, c - 5, c + 5, c + 5, 0, 7, STONE, corner='chiseled_tuff_bricks')
    door(b, c, 0, c + 5, 'south', 'spruce')
    for (x, z) in ((c - 5, c), (c + 5, c)):
        b.set(x, 3, z, 'iron_bars'); b.set(x, 4, z, 'iron_bars')
    fill(b, c - 4, -1, c - 4, c + 4, -1, c + 4, 'polished_tuff')
    b.set(c - 2, 0, c + 2, 'grindstone[face=floor,facing=north]'); b.set(c - 2, 0, c - 3, 'hay_block[axis=y]'); b.set(c + 2, 0, c - 3, 'barrel[facing=up,open=false]')
    b.set(c + 3, 0, c - 3, 'barrel[facing=up,open=false]'); b.set(c - 3, 0, c - 3, 'composter[level=4]')
    fill(b, c - 4, 7, c - 4, c + 4, 7, c + 4, 'spruce_planks')
    hroof(b, c - 5, c - 5, c + 5, c + 5, 8, over=2, rings=2, chimes=True)
    top = tier_tower(b, c, c, [4, 3], 9, fh=6, over=2, chimes=True, door_side=None)
    for y in range(0, 9):
        b.set(c, y, c, log(POST)); b.set(c, y, c + 1, st('ladder', facing='south', waterlogged=False))
    wind_wheel(b, c, 16, c + 7, 9, colors=('white', 'orange'), axle=4)
    for (x, z) in ((1, 1), (W - 2, 1)):
        for y in range(0, 15):
            b.set(x, y, z, RAIL)
        b.set(x, 15, z, st('white_banner', rotation=0)); b.set(x, 14, z, RAIL)
    flags(b, 1, 1, W - 2, 1, 13, 13, sag=2, poles=False)
    return done(b)


# =====================================================================
# 16. 마니차 회랑
# =====================================================================
def w16_wheel_gallery(seed=16):
    """마니차 회랑: 긴 지붕 회랑 양쪽에 경전 바퀴 줄, 끝에 작은 법당(겹처마), 가운데 향로."""
    b = Build('바람 마니차 회랑', seed)
    W, L = 41, 15
    fill(b, 0, -2, 0, W - 1, -1, L - 1, PAVE)
    z0, z1 = 4, 10
    for x in range(1, 30):
        for z in (z0, z1):
            if (x - 1) % 4 == 0:
                column(b, x, z, 0, 5, log(POST))
            b.set(x, 5, z, log(POST, 'x'))
    for x in range(2, 29):
        b.set(x, 0, z0 + 1, 'polished_tuff')
        b.set(x, 0, z1 - 1, 'polished_tuff')
        if x % 2 == 0:
            for z in (z0 + 1, z1 - 1):
                b.set(x, 1, z, GOLDR); b.set(x, 2, z, 'gold_block' if x % 4 == 0 else GOLDR)
                b.set(x, 3, z, 'iron_chain[axis=y,waterlogged=false]'); b.set(x, 4, z, 'spruce_planks')
    for x in range(1, 30):
        for z in range(z0, z1 + 1):
            if (x, 4, z) not in b.b and z in (z0 + 1, z1 - 1):
                b.set(x, 4, z, 'spruce_planks')
    hroof(b, 1, z0, 29, z1, 6, over=2, chimes=True, cap=None)
    brazier(b, 15, (z0 + z1) // 2)
    # 끝 법당
    x0, x1 = 30, W - 2
    hall(b, x0, z0 - 2, x1, z1 + 2, 0, 6, door_side='west', door_at=(z0 + z1) // 2)
    for z in range(z0 - 1, z1 + 2):
        b.set(x1 - 1, 0, z, 'polished_tuff')
    b.set(x1 - 2, 0, (z0 + z1) // 2, 'chiseled_tuff_bricks'); b.set(x1 - 2, 1, (z0 + z1) // 2, 'gold_block')
    b.set(x1 - 2, 2, (z0 + z1) // 2, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    for z in (z0, z1):
        b.set(x1 - 2, 0, z, st('orange_candle', candles=4, lit=True, waterlogged=False))
    hroof(b, x0, z0 - 2, x1, z1 + 2, 6, over=2, rings=3, chimes=True)
    hroof(b, x0 + 2, z0, x1 - 2, z1, 9, over=1, chimes=True, cap=FINIAL)
    for x in range(x0 + 2, x1 - 1):
        for z in (z0, z1):
            b.set(x, 8, z, WALLW)
    for z in range(z0, z1 + 1):
        for x in (x0 + 2, x1 - 2):
            b.set(x, 8, z, WALLW)
    flags(b, 1, L - 1, 29, L - 1, 5, 5, sag=1)
    return done(b)


# =====================================================================
# 17. 바람마을 집
# =====================================================================
def w17_house(seed=17):
    """바람마을 집: 돌·흙벽 1층(가축·창고) + 목조 2층(조각 창) + 반 옥상 마루(곡식 말리기·깃발). 땔감 더미."""
    b = Build('바람마을 집', seed)
    W, L = 22, 18
    fill(b, 0, -2, 0, W - 1, -1, L - 1, {'coarse_dirt': 2, 'polished_tuff': 1})
    x0, x1, z0, z1 = 2, W - 3, 2, L - 5
    walls(b, x0, z0, x1, z1, 0, 3, {'packed_mud': 3, 'tuff_bricks': 2, 'mud_bricks': 1}, corner='tuff_bricks')
    door(b, x0 + 3, 0, z1, 'south', 'spruce')
    for x in (x0 + 7, x0 + 11):
        b.set(x, 1, z1, 'iron_bars')
    fill(b, x0 + 1, -1, z0 + 1, x1 - 1, -1, z1 - 1, 'packed_mud')
    b.set(x1 - 2, 0, z0 + 1, 'hay_block[axis=y]'); b.set(x1 - 3, 0, z0 + 1, 'composter[level=3]'); b.set(x1 - 1, 0, z0 + 2, 'water_cauldron[level=3]')
    fill(b, x0 + 1, 3, z0 + 1, x1 - 1, 3, z1 - 1, 'spruce_planks')
    # 2층 목조(동쪽 2/3만) + 옥상 마루(서쪽)
    xm = x0 + 6
    hall(b, xm, z0, x1, z1, 4, 4, door_side='west', door_at=z0 + 3)
    for x in range(xm + 2, x1, 3):
        win(b, x, 5, z1, 'south', h=2, pane='glass_pane', shutter='spruce', box='spruce')
    hroof(b, xm, z0, x1, z1, 8, over=2, chimes=True, cap=FINIAL[:2])
    for x in range(x0, xm):
        for z in range(z0, z1 + 1):
            if x == x0 or z in (z0, z1):
                b.set(x, 4, z, RAIL)
    for x in range(x0 + 1, xm - 1):
        for z in range(z0 + 1, z0 + 4):
            b.set(x, 4, z, 'hay_block[axis=x]') if (x + z) % 3 == 0 else None
    for y in range(0, 4):
        b.set(x0 + 1, y, z1 - 1, st('ladder', facing='north', waterlogged=False))
    b.set(x0 + 1, 3, z1 - 1, st('ladder', facing='north', waterlogged=False))
    flags(b, x0, z0, x0, z1, 7, 7, sag=1, poles=True)
    # 땔감 더미(서쪽 벽 밖)
    for z in range(z0 + 1, z1):
        for y in (0, 1):
            b.set(x0 - 1, y, z, log('spruce_log', 'z'))
    bed(b, xm + 2, 4, z0 + 1, 'south', 'red'); b.set(xm + 4, 4, z0 + 1, 'barrel[facing=up,open=false]')
    cook_spot(b, x1 - 2, 4, z0 + 2) if False else None
    b.set(x1 - 2, 4, z0 + 1, 'smoker[facing=south,lit=false]')
    return done(b)


# =====================================================================
# 18. 바람 전망대
# =====================================================================
def w18_lookout(seed=18):
    """바람 전망대: 돌 탑(9×9, 높이 20) 꼭대기에 사방으로 내민 나무 전망 마루(난간·풍경), 겹처마, 신호 종."""
    b = Build('바람 전망대', seed)
    W = 21
    c = W // 2
    fill(b, 0, -2, 0, W - 1, -1, W - 1, PAVE)
    for y in range(0, 20):
        walls(b, c - 4, c - 4, c + 4, c + 4, y, y, STONE if y % 6 else 'chiseled_tuff_bricks')
    door(b, c, 0, c + 4, 'south', 'spruce')
    for y in range(4, 19, 5):
        for (x, z) in ((c - 4, c), (c + 4, c)):
            b.set(x, y, z, 'iron_bars'); b.set(x, y + 1, z, 'iron_bars')
    for y in range(0, 21):
        b.set(c, y, c - 3, st('ladder', facing='south', waterlogged=False))
    # 내민 마루
    yd = 20
    for x in range(c - 8, c + 9):
        for z in range(c - 8, c + 9):
            b.set(x, yd, z, 'spruce_planks' if max(abs(x - c), abs(z - c)) <= 4 else slab('spruce', 'top'))
            if max(abs(x - c), abs(z - c)) == 8:
                b.set(x, yd + 1, z, RAIL)
    b.set(c, yd, c - 3, st('ladder', facing='south', waterlogged=False))
    for (sx, sz) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):   # 까치발
        for k in range(1, 4):
            b.set(c + sx * (4 + k), yd - k, c + sz * (4 + k) if False else c, None) if False else None
    for d in range(-8, 9, 4):
        for side in (-1, 1):
            for k in range(1, 4):
                b.set(c + side * (4 + k), yd - k, c + d if abs(d) <= 4 else c, log(POST, 'x')) if abs(d) <= 4 else None
                b.set(c + d if abs(d) <= 4 else c, yd - k, c + side * (4 + k), log(POST, 'z')) if abs(d) <= 4 else None
    for (x, z) in ((c - 4, c - 4), (c + 4, c - 4), (c - 4, c + 4), (c + 4, c + 4)):
        column(b, x, z, yd + 1, 4, log(POST))
    hroof(b, c - 4, c - 4, c + 4, c + 4, yd + 5, over=3, rings=3, chimes=True)
    hroof(b, c - 2, c - 2, c + 2, c + 2, yd + 7, over=2, chimes=True, cap=FINIAL)
    for x in range(c - 4, c + 5):
        for z in (c - 4, c + 4):
            b.set(x, yd + 5, z, log(POST, 'x')) if (x, yd + 5, z) not in b.b else None
    b.set(c + 2, yd + 4, c, 'bell[attachment=ceiling,facing=north,powered=false]')
    b.set(c + 2, yd + 5, c, 'spruce_planks') if (c + 2, yd + 5, c) not in b.b else None
    b.set(c - 2, yd + 1, c + 2, 'cartography_table')
    flags(b, 0, c, c - 9, c, 1, yd - 3, sag=1, poles=True) if False else None
    flags(b, c, W - 1, c, c + 9, 6, yd - 1, sag=2, poles=True)
    return done(b)


# =====================================================================
# 19. 곡물 창고·탈곡장
# =====================================================================
def w19_granary(seed=19):
    """곡물 창고: 돌 기둥 위 높은 마루 창고(습기 막이, 겹처마) + 둥근 탈곡 마당(돌판·건초) + 곡식 자루 더미."""
    b = Build('바람 곡물 창고', seed)
    W, L = 32, 24
    fill(b, 0, -2, 0, W - 1, -1, L - 1, {'coarse_dirt': 1, 'polished_tuff': 1})
    x0, x1, z0, z1 = 2, 19, 2, 13
    for x in range(x0, x1 + 1, 3):
        for z in (z0, z1, (z0 + z1) // 2):
            column(b, x, z, 0, 3, 'tuff_bricks')
            b.set(x, 3, z, 'polished_tuff')
    fill(b, x0, 4, z0, x1, 4, z1, 'spruce_planks')
    hall(b, x0, z0, x1, z1, 5, 5, door_side='south')
    for i in range(5):   # 오르는 계단
        b.set((x0 + x1) // 2, i, z1 + 5 - i, stairs('spruce', 'north'))
        for xx in ((x0 + x1) // 2 - 1, (x0 + x1) // 2 + 1):
            b.set(xx, i, z1 + 5 - i, stairs('spruce', 'north'))
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z0 + 5):
            b.set(x, 5, z, 'hay_block[axis=x]')
            if (x + z) % 2:
                b.set(x, 6, z, 'hay_block[axis=x]')
    barrels(b, [(x1 - 1, 5, z1 - 1), (x1 - 2, 5, z1 - 1), (x1 - 1, 6, z1 - 1)])
    hroof(b, x0, z0, x1, z1, 10, over=2, chimes=True, cap=['spruce_planks', GOLDR])
    # 탈곡 마당(둥근 돌판)
    tx, tz = 25, 10
    for (x, z) in disk(tx, tz, 5):
        b.set(x, -1, z, 'smooth_stone' if (x + z) % 2 else 'polished_tuff')
    for (x, z) in ring(tx, tz, 6):
        b.set(x, 0, z, slab('tuff_brick'))
    b.set(tx, 0, tz, log(POST)); b.set(tx, 1, tz, log(POST)); b.set(tx, 2, tz, log(POST, 'x'))
    b.set(tx + 1, 2, tz, log(POST, 'x')); b.set(tx + 2, 2, tz, log(POST, 'x'))
    for (x, z) in ((tx - 2, tz - 1), (tx + 1, tz + 2), (tx - 1, tz + 3)):
        b.set(x, 0, z, 'hay_block[axis=y]')
    # 곡식 자루 더미
    for x in range(22, 30):
        for z in (L - 4, L - 3):
            b.set(x, 0, z, 'hay_block[axis=x]' if x % 3 else 'barrel[facing=up,open=false]')
    flags(b, 21, L - 2, 30, L - 2, 4, 4, sag=1)
    pinwheel(b, 30, 7, 3, base=0)
    return done(b)


# =====================================================================
# 20. 활공 발판
# =====================================================================
def w20_glider(seed=20):
    """활공 발판: 벼랑 끝 돌 받침에서 남쪽으로 길게 내민 나무 발판(바람 타고 뛰어내리는 곳), 깃발 장대·바람 자루(깃발),
    활공 날개 거치 정자(베틀·흰 깃발)."""
    b = Build('바람 활공 발판', seed)
    W, L = 23, 31
    rock_base(b, 0, 0, W - 1, 11, depth=8)
    fill(b, 0, -1, 0, W - 1, -1, 11, PAVE)
    # 거치 정자(뒤)
    x0, x1, z0, z1 = 4, W - 5, 1, 8
    hall(b, x0, z0, x1, z1, 0, 5, door_side=None)
    for x in range(x0 + 1, x1):
        for y in range(0, 4):
            b.set(x, y, z1, None)
    for x in range(x0 + 1, x1, 2):
        b.set(x, 1, z0 + 1, st('white_banner', rotation=8)) if False else banner(b, x, 2, z0 + 1, 'south', b.rng.choice(['white', 'orange', 'light_blue']))
    b.set(x0 + 1, 0, z0 + 2, 'loom[facing=east]'); b.set(x1 - 1, 0, z0 + 2, 'loom[facing=west]')
    hroof(b, x0, z0, x1, z1, 5, over=2, chimes=True, cap=FINIAL)
    # 내민 발판(점점 좁아짐) + 아래 까치발
    for z in range(12, L):
        hw = 5 if z < 22 else 5 - (z - 21) // 2
        for x in range(W // 2 - hw, W // 2 + hw + 1):
            b.set(x, -1, z, 'spruce_planks' if z < 22 else slab('spruce', 'top'))
            if abs(x - W // 2) == hw and z < L - 1:
                b.set(x, 0, z, RAIL)
    for x in range(W // 2 - 5, W // 2 + 6):
        b.set(x, -1, 11, 'spruce_planks')
    for x in (W // 2 - 4, W // 2, W // 2 + 4):
        for k in range(1, 10):
            b.set(x, -1 - k, 11 + k, stairs('spruce', 'north', 'top') if k == 9 else log(POST, 'z'))
            for yy in range(-1 - k - 1, -1 - k):
                pass
    for x in range(W // 2 - 5, W // 2 + 6, 2):
        for k in range(1, 9):
            pass
    # 깃발 장대 + 바람 자루
    for (x, z) in ((W // 2 - 6, 13), (W // 2 + 6, 13)):
        for y in range(-1, 10):
            b.set(x, y, z, log(POST))
        b.set(x, 10, z, 'gold_block')
        b.set(x + (1 if x > W // 2 else -1), 9, z, st('orange_wall_banner', facing='east' if x > W // 2 else 'west'))
    flags(b, W // 2 - 6, 13, W // 2 + 6, 13, 8, 8, sag=2, poles=False)
    for (x, z) in ((2, 10), (W - 3, 10)):
        stone_lantern(b, x, z)
    return done(b)


# =====================================================================
# 큰 수도원 (가짓수 밖) — 가장 큰 고원 꼭대기
# =====================================================================
def _blob(b, cx, cz, R):
    """울퉁불퉁한 둥근 땅 모양: {(x,z): 가장자리까지 비율(0 가운데 … 1 끝)}"""
    p1, p2, p3 = (b.rng.random() * 6.28 for _ in range(3))
    out = {}
    for x in range(int(cx - R * 1.3) - 1, int(cx + R * 1.3) + 2):
        for z in range(int(cz - R * 1.3) - 1, int(cz + R * 1.3) + 2):
            dx, dz = x - cx, z - cz
            a = math.atan2(dz, dx)
            r = R * (1 + 0.12 * math.sin(3 * a + p1) + 0.07 * math.sin(5 * a + p2) + 0.04 * math.sin(9 * a + p3))
            d = math.hypot(dx, dz)
            if d <= r:
                out[(x, z)] = d / r
    return out


SURF = {'moss_block': 3, 'grass_block[snowy=false]': 3, 'deepslate[axis=y]': 2, 'cobbled_deepslate': 1}


def rock_island(b, cx, cz, R, top, depth, floating=True):
    """세이브의 떠 있는 암반 섬: 윗면(이끼·풀·심층암) + 아래로 뾰족하게 늘어진 암반(심층암·응회암 줄무늬).
    floating=False면 아래를 땅(y=-2)까지 채운 암반 단. 반환: 섬 칸 목록."""
    cells = _blob(b, cx, cz, R)
    for (x, z), d in cells.items():
        if floating:
            bot = top - max(2, int(depth * (1 - d) ** 0.75) + b.rng.randint(-2, 1))
        else:
            bot = -2
        for y in range(bot, top):
            b.set(x, y, z, 'tuff' if (y + (x * 3 + z) % 4) % 6 == 0 else M(b, ROCK)())
        b.set(x, top, z, M(b, SURF)() if d < 0.93 else M(b, ROCK)())
    if floating:   # 아래로 늘어진 뾰족 바위 몇 개
        ks = list(cells)
        for _ in range(max(3, R // 3)):
            x, z = b.rng.choice(ks)
            d = cells[(x, z)]
            if d > 0.75:
                continue
            bot = top - max(2, int(depth * (1 - d) ** 0.75))
            for k in range(1, b.rng.randint(3, 8)):
                b.set(x, bot - k, z, M(b, ROCK)())
    return cells


def deco_surface(b, cells, top, n_moss=0.12, trees=0):
    """윗면 이끼 깔개·작은 가문비."""
    ks = [p for p, d in cells.items() if d < 0.9]
    for (x, z) in ks:
        if (x, top + 1, z) not in b.b and b.rng.random() < n_moss and name_of(b.b.get((x, top, z), 'air')) in FULL:
            b.set(x, top + 1, z, 'moss_carpet')
    for _ in range(trees):
        x, z = b.rng.choice(ks)
        if any((x + dx, y, z + dz) in b.b for dx in range(-2, 3) for dz in range(-2, 3) for y in range(top + 1, top + 4)):
            continue
        spruce(b, x, top + 1, z, b.rng.randint(6, 9))


def spruce(b, x, y, z, h):
    leaf = st('spruce_leaves', distance=1, persistent=True, waterlogged=False)
    for i in range(h):
        b.set(x, y + i, z, 'spruce_log[axis=y]')
    for i in range(2, h + 1):
        r = max(0, (h - i) // 2) if i < h else 0
        r = min(r, 2)
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if abs(dx) + abs(dz) <= r + (1 if r >= 2 else 0) and (x + dx, y + i, z + dz) not in b.b:
                    b.set(x + dx, y + i, z + dz, leaf)
    b.set(x, y + h, z, leaf)


def sky_bridge(b, pts, s0, s1, w=2, sag=10, lamp=9):
    """세이브의 휘어진 다리: 베지어 곡선(평면) + 반 칸 단위로 내려갔다 올라오는 높이(바람 Y 곡선).
    s0·s1: 양 끝 발 딛는 높이(블록 윗면 y). 가문비 반블록 상판, 판자 테두리 + 울타리 난간, 아래 들보, 매단 등."""
    def bez(t):
        n = len(pts) - 1
        x = z = 0.0
        for i, (px, pz) in enumerate(pts):
            c = math.comb(n, i) * (1 - t) ** (n - i) * t ** i
            x += c * px; z += c * pz
        return x, z
    L = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))
    N = int(L * 3) + 2
    best = {}
    samples = []
    for i in range(N + 1):
        t = i / N
        x, z = bez(t)
        S = round(2 * (s0 + (s1 - s0) * t - sag * 4 * t * (1 - t))) + 1   # 반 칸 단위 윗면
        samples.append((x, z, S, t))
        for gx in range(int(x - w - 2), int(x + w + 3)):
            for gz in range(int(z - w - 2), int(z + w + 3)):
                d = math.hypot(gx - x, gz - z)
                if d <= w + 1.0 and (gx, gz) not in best or (gx, gz) in best and d < best[(gx, gz)][0]:
                    if d <= w + 1.0:
                        best[(gx, gz)] = (d, S)
    for (x, z), (d, S) in best.items():
        Y = (S - 1) // 2
        if d <= w:
            b.set(x, Y, z, slab(ROOF, 'bottom' if S % 2 else 'top'))
            for yy in (Y + 1, Y + 2):
                if b.b.get((x, yy, z), '').startswith(('moss_carpet', 'spruce_fence')):
                    b.set(x, yy, z, None)
        else:
            b.set(x, Y, z, 'spruce_planks')
            if (x, Y + 1, z) not in b.b:
                b.set(x, Y + 1, z, RAIL)
    for k, (x, z, S, t) in enumerate(samples):   # 아래 들보·매단 등
        Y = (S - 1) // 2
        if k % 6 == 0 and 0.03 < t < 0.97:
            cx_, cz_ = round(x), round(z)
            if (cx_, Y - 1, cz_) not in b.b:
                b.set(cx_, Y - 1, cz_, log(POST))
        if k % (lamp * 3) == 0 and 0.05 < t < 0.95:
            for (gx, gz), (d, S2) in best.items():
                if w < d <= w + 1.0 and abs(gx - x) + abs(gz - z) < 2.2:
                    Y2 = (S2 - 1) // 2
                    if (gx, Y2 - 1, gz) not in b.b:
                        b.set(gx, Y2 - 1, gz, lantern(True))
                    break


MCAP = ['stripped_spruce_log[axis=y]', 'spruce_fence', 'spruce_fence', 'lantern[hanging=false,waterlogged=false]']


def gallery(b, x0, z0, x1, z1, y0, h=5):
    """탑과 탑을 잇는 2층 목조 회랑(세이브 벽) + 겹처마."""
    hall(b, x0, z0, x1, z1, y0, h, door_side=None)
    hroof(b, x0, z0, x1, z1, y0 + h, over=2, chimes=True, cap=None)


from kit2 import rot_state as _rot


class _Floor:
    """큰 탑 한 층의 지역 좌표(u,v) → 세계 좌표. sgn=-1이면 180° 돌린 배치(도착 띠가 반대쪽)."""
    def __init__(self, b, cx, cz, F, sgn):
        self.b, self.cx, self.cz, self.F, self.s = b, cx, cz, F, sgn

    def xz(self, u, v):
        return self.cx + self.s * u, self.cz + self.s * v

    def put(self, u, v, dy, st_):
        x, z = self.xz(u, v)
        self.b.set(x, self.F + dy, z, st_ if (st_ is None or self.s > 0) else _rot(st_, 2))

    def get(self, u, v, dy):
        x, z = self.xz(u, v)
        return self.b.b.get((x, self.F + dy, z))


HS = 15   # 퍼즐 층 반폭(안쪽 u,v ∈ [-14, 14])


def _maze(fl, seed, gaps=0, exit_center=False):
    """미로 층: 남쪽 띠(v 13–14)로 들어와 9×8칸 미로(길 2칸·벽 1칸·높이 3)를 지나 북쪽 띠(v −14…−13)로 나간다.
    exit_center면 가운데 칸 사다리로 나간다. gaps: 정답 길 위 바닥 구멍(2칸 뛰어넘기, 빠지면 아래층으로) 수."""
    import random as _r
    rng = _r.Random(seed)
    C, Rr = 9, 8
    exit_cell = (4, 4) if exit_center else (8, 0)
    start = (0, 7)
    seen, stack, links = {start}, [start], set()
    while stack:
        i, j = stack[-1]
        nb = [(i + di, j + dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + di < C and 0 <= j + dj < Rr and (i + di, j + dj) not in seen]
        if not nb:
            stack.pop(); continue
        n = rng.choice(nb)
        links.add(frozenset(((i, j), n))); seen.add(n); stack.append(n)

    def cu(i):
        return -13 + 3 * i
    def cv(j):
        return -11 + 3 * j
    walls_ = set()
    for i in range(C + 1):
        for v in range(-12, 13):
            walls_.add((-14 + 3 * i, v))
    for j in range(Rr + 1):
        for u in range(-14, 14):
            walls_.add((u, -12 + 3 * j))
    for lk in links:
        (a, b_) = sorted(lk)
        if a[1] == b_[1]:      # 가로 이웃
            wu = -14 + 3 * max(a[0], b_[0])
            for v in (cv(a[1]), cv(a[1]) + 1):
                walls_.discard((wu, v))
        else:
            wv = -12 + 3 * max(a[1], b_[1])
            for u in (cu(a[0]), cu(a[0]) + 1):
                walls_.discard((u, wv))
    for u in (cu(start[0]), cu(start[0]) + 1):
        walls_.discard((u, 12))
    if not exit_center:
        for u in (cu(8), cu(8) + 1):
            walls_.discard((u, -12))
    for v in range(-12, 13):      # 동쪽 1칸 틈 막기
        walls_.add((14, v))
    fence_seg = {w for w in walls_ if rng.random() < 0.18}
    for (u, v) in walls_:
        junction = (u + 14) % 3 == 0 and (v + 12) % 3 == 0
        for dy in (1, 2, 3):
            if junction:
                fl.put(u, v, dy, log(POST))
            elif (u, v) in fence_seg and dy < 3:
                fl.put(u, v, dy, RAIL)
            else:
                fl.put(u, v, dy, WALLW)
    # 정답 길(바닥 구멍 자리 고르기)
    from collections import deque as _dq
    prev = {start: None}; q = _dq([start])
    while q:
        c = q.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + di, c[1] + dj)
            if n not in prev and frozenset((c, n)) in links:
                prev[n] = c; q.append(n)
    path = []
    c = exit_cell
    while c is not None:
        path.append(c); c = prev[c]
    path.reverse()
    cand = path[2:-2]
    rng.shuffle(cand)
    for (i, j) in cand[:gaps]:
        for du in (0, 1):
            for dv in (0, 1):
                fl.put(cu(i) + du, cv(j) + dv, 0, None)
    # 매단 등
    for (i, j) in path[1:-1:3]:
        fl.put(cu(i), cv(j), fl.d - 1, lantern(True))
    return exit_cell


def _stair_exit(fl, d, nxt):
    """북쪽 띠(v −14…−13)에서 서쪽으로 오르는 계단(u 10 → 2), 위층 바닥 구멍 2칸, 위층 u=1에 내림."""
    for k in range(1, d):
        u = 10 - (k - 1)
        for v in (-14, -13):
            fl.put(u, v, k, stairs('spruce', 'west'))
            for dy in range(1, k):
                fl.put(u, v, dy, 'spruce_planks') if dy == k - 1 else None
            if k >= d - 2:
                nxt.put(-u, -v, 0, None)   # 위층(180° 돌린 좌표)에서 같은 자리


def _parkour(fl, d, nxt, seed):
    """점프 층: 동쪽 벽(u=14) 따라 북쪽으로, 북서로 꺾여 북쪽 벽(v=−14) 따라 서쪽으로 벽에 붙은 발판을 뛰어 오른다.
    한 칸·두 칸 틈, 한 칸씩 오름, 중간 쉼턱(3칸 + 등), 끝 발판 위 천장 구멍."""
    path = [(14, v) for v in range(11, -15, -1)] + [(u, -14) for u in range(13, -15, -1)]
    pattern = [(2, 1), (2, 1), (3, 0), (2, 1), 'L', (2, 1), (3, 0), (2, 1), (2, 1), (3, 0), (2, 1), (3, 0), (2, 1)]
    idx, h = 0, 1
    mats = ['spruce_planks', 'stripped_spruce_log[axis=y]', 'spruce_planks', 'deepslate_bricks']
    fl.put(*path[idx], h, mats[0])
    k = 0
    while h < d - 1:
        m = pattern[k % len(pattern)]; k += 1
        if m == 'L':
            for t in (1, 2):
                fl.put(*path[idx + t], h, 'spruce_planks')
            fl.put(*path[idx + 1], h + 1, lantern(False))
            idx += 2
            continue
        sp, rise = m
        if h + rise > d - 1:
            rise = 0
        idx += sp; h += rise
        fl.put(*path[idx], h, mats[k % len(mats)])
    u, v = path[idx]
    nxt.put(-u, -v, 0, None)
    # 바닥은 그대로(떨어지면 다시) + 가운데 향로·방석
    fl.put(0, 0, 1, 'chiseled_tuff_bricks'); fl.put(0, 0, 2, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))


def tin_tower(b, cx, cz, y0):
    """방울탑 모티브 큰 탑: 1층 예배실(반폭 18) + 퍼즐 층 셋(반폭 15: 미로·점프·구멍 미로 → 가운데 사다리)
    + 맨 위 종각(반폭 12, 큰 종·발코니). 층마다 처마 고리, 층 높이 7, 층 사이 10."""
    rec = []
    top = tier_tower(b, cx, cz, [18, HS, HS, HS, 12], y0, fh=6, over=3, chimes=True, balcony=(4,),
                     cap=['stripped_spruce_log[axis=y]', 'spruce_fence', 'spruce_fence', 'gold_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]'],
                     ladder_core=False, record=rec)
    F = [y - 1 for (y, hs) in rec]
    d = F[1] - F[0]
    # ---- 1층 예배실 ----
    f1 = _Floor(b, cx, cz, F[0], 1)
    for u in range(-6, 7):
        for v in range(-17, -11):
            f1.put(u, v, 1, 'polished_deepslate')
    for (u, v, dy) in [(u, v, dy) for u in (-1, 0, 1) for v in (-15, -14) for dy in (2, 3, 4)] + [(0, -15, 5), (0, -15, 6)]:
        f1.put(u, v, dy, 'gold_block')
    for u in (-2, 2):
        f1.put(u, -14, 2, 'raw_gold_block')
    for u in range(-5, 6, 2):
        f1.put(u, -12, 2, st('orange_candle', candles=3, lit=True, waterlogged=False))
    for u in (-6, 6):
        f1.put(u, -13, 2, 'chiseled_tuff_bricks'); f1.put(u, -13, 3, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    for u in (-9, 9):
        for v in range(-12, 13, 4):
            for dy in range(1, 8):
                f1.put(u, v, dy, log(POST))
    for u in range(-7, 8):
        for v in range(-9, 11, 2):
            if abs(u) >= 1:
                f1.put(u, v, 1, f'{"orange" if (u + v) % 4 else "red"}_carpet')
    for u in (-13, -5, 5, 13):
        for v in (-6, 4):
            f1.put(u, v, 9, 'iron_chain[axis=y,waterlogged=false]'); f1.put(u, v, 8, lantern(True))
    f2 = _Floor(b, cx, cz, F[1], 1)
    for k in range(1, d):                     # 예배실 → 2층 계단(남쪽 안, 동쪽으로 오름)
        u = -11 + (k - 1)
        for v in (13, 14):
            f1.put(u, v, k, stairs('spruce', 'east'))
            if k >= 2:
                f1.put(u, v, k - 1, 'spruce_planks')
            if k >= d - 2:
                f2.put(u, v, 0, None)
    # ---- 퍼즐 층(높이 한계 때문에 셋: 미로 → 점프 → 구멍 미로·가운데 사다리) ----
    sg = [1, -1, 1]
    fls = [_Floor(b, cx, cz, F[i], sg[i - 1]) for i in range(1, 4)] + [_Floor(b, cx, cz, F[4], -1)]
    for f_ in fls:
        f_.d = d
    _maze(fls[0], 11)                                   # 2층 미로
    _stair_exit(fls[0], d, fls[1])
    _parkour(fls[1], d, fls[2], 12)                     # 3층 점프
    _maze(fls[2], 13, gaps=4, exit_center=True)         # 4층 구멍 미로 → 가운데 사다리
    f6 = fls[2]
    for dy in range(1, d):
        f6.put(0, 1, dy, log(POST))
        f6.put(0, 2, dy, st('ladder', facing='south', waterlogged=False))
    f6.put(0, 2, d, st('ladder', facing='south', waterlogged=False))
    # ---- 5층 종각 ----
    yb = rec[4][0]
    for u in range(-11, 12):
        b.set(cx + u, yb + 6, cz, log(POST, 'x'))
    b.set(cx, yb + 5, cz, 'iron_chain[axis=y,waterlogged=false]')
    b.set(cx, yb + 4, cz, 'bell[attachment=ceiling,facing=north,powered=false]')
    for (u, v) in ((-6, -6), (6, -6), (-6, 6), (6, 6)):
        b.set(cx + u, yb, cz + v, f'{"orange"}_carpet')
    return top


def w0_monastery(seed=100):
    """큰 수도원 3차(세이브 「바람의 수도원」을 크게, 2차의 약 2배 넓이·1.3배 높이). 흰 건물 없음.
    가운데 암반 단(지름 약 146) 위 둘째 단에 방울탑 모티브 큰 탑(1층 예배실 + 미로·점프 세 층 + 종각, 전체 높이 76 이하),
    둘레 겹처마 탑 일곱과 회랑, 남쪽 큰 계단·문루. 떠 있는 암반 섬 여섯(2차보다 높게, 가운데에서 1.7배 멀리)을 휘어진 다리로 잇는다."""
    b = Build('바람 큰 수도원 3차', seed)
    T, T2 = 6, 12                              # 높이 한계(고원 Y243 + 76 = 319) 안으로
    main = rock_island(b, 0, 0, 92, T, 0, floating=False)       # 옆 탑을 1.7배 멀리 두려고 넓힘
    inner = _blob(b, 0, -6, 38)
    for (x, z), d in inner.items():
        for y in range(T + 1, T2):
            b.set(x, y, z, 'deepslate_bricks' if d > 0.9 else M(b, ROCK)())
        b.set(x, T2, z, 'polished_deepslate' if d < 0.9 else 'deepslate_bricks')
        if d > 0.93:
            b.set(x, T2 + 1, z, RAIL)
    zs = max(z for (x, z) in main if x == 0)
    for i in range(T + 1):                     # 남쪽 큰 계단(폭 17)
        for w in range(-8, 9):
            y = T - i
            b.set(w, y, zs + 1 + i, stairs('deepslate_brick', 'north') if abs(w) < 8 else 'deepslate_bricks')
            for yy in range(-2, y):
                b.set(w, yy, zs + 1 + i, M(b, ROCK)())
            if abs(w) == 8:
                b.set(w, y + 1, zs + 1 + i, RAIL)
    zi = max(z for (x, z) in inner if x == 0)
    for i in range(T2 - T):                    # 둘째 단 계단(폭 11)
        for w in range(-5, 6):
            b.set(w, T2 - i, zi + 1 + i, stairs('deepslate_brick', 'north'))
            for yy in range(T, T2 - i):
                b.set(w, yy, zi + 1 + i, 'deepslate_bricks')
        for w in range(-5, 6):
            b.set(w, T2 + 1, zi, None)
    for z in range(zi + T2 - T + 1, zs + 1):  # 돌 길
        for w in range(-4, 5):
            b.set(w, T, z, 'polished_deepslate' if abs(w) < 4 else 'deepslate_tiles')
            if b.b.get((w, T + 1, z), '').startswith('moss'):
                b.set(w, T + 1, z, None)
    tin_tower(b, 0, -8, T2 + 1)
    old2 = [(-36, -22, [9, 8, 7, 6]), (36, -22, [9, 8, 7, 6]), (-38, 18, [8, 7, 6]), (38, 18, [8, 7, 6]),
            (-15, 40, [5, 4, 3]), (15, 40, [5, 4, 3]), (0, -44, [8, 7, 6, 5])]
    towers = [(round(1.7 * x), round(-8 + 1.7 * (z + 6)), sz) for (x, z, sz) in old2]   # 큰 탑과 거리 1.7배
    for (x, z, sz) in towers:
        tier_tower(b, x, z, sz, T + 1, fh=6, over=2, chimes=True, cap=MCAP, door_side='south' if z < 40 else 'north')
    for (a0, c0, a1, c1) in ((-68, -24, -56, 22), (56, -24, 68, 22)):
        gallery(b, a0, c0, a1, c1, T + 1, h=6)
    for x in (-8, 8):                           # 문루
        for z in (zs - 6, zs):
            column(b, x, z, T + 1, 9, log(POST))
    for x in range(-8, 9):
        for z in (zs - 6, zs):
            b.set(x, T + 10, z, log(POST, 'x'))
    for z in range(zs - 6, zs + 1):
        for x in (-8, 8):
            b.set(x, T + 10, z, log(POST, 'z'))
    hroof(b, -8, zs - 6, 8, zs, T + 11, over=3, rings=4, chimes=True)
    walls(b, -5, zs - 5, 5, zs - 1, T + 13, T + 16, WALLW, corner=log(POST))
    lattice(b, -5, zs - 5, 5, zs - 1, T + 14, 2, 3, 2)
    hroof(b, -5, zs - 5, 5, zs - 1, T + 17, over=2, chimes=True, cap=MCAP[:2])
    for (x, z) in ((-8, zi - 4), (8, zi - 4), (-26, -8), (26, -8)):
        stone_lantern(b, x, z, T2 + 1)
    deco_surface(b, main, T, 0.10, trees=0)
    edge = [p for p, dd in main.items() if 0.82 < dd < 0.92]
    for _ in range(46):
        x, z = b.rng.choice(edge)
        if abs(x) < 12 and z > 0:
            continue
        if not any((x + dx, y, z + dz) in b.b for dx in range(-2, 3) for dz in range(-2, 3) for y in range(T + 1, T + 4)):
            spruce(b, x, T + 1, z, b.rng.randint(7, 12))
    # ---- 떠 있는 섬(2차보다 높게, 1.7배 멀리) ----
    isl = [
        ('w1', -141, -13, 16, 34, 26, [7, 6, 5]),
        ('w2', -125, 32, 14, 31, 22, [7, 6, 5]),
        ('n', 0, -141, 21, 37, 30, [8, 7, 6]),
        ('e', 138, -22, 18, 35, 28, [8, 7, 6]),
        ('se', 106, 99, 16, 30, 22, None),
        ('sw', -93, 112, 14, 28, 20, None),
    ]
    tops = {}
    for (nm, cx, cz, R, top, dep, sz) in isl:
        cells = rock_island(b, cx, cz, R, top, dep)
        tops[nm] = (cx, cz, R, top)
        if sz:
            tier_tower(b, cx, cz, sz, top + 1, fh=6, over=2, chimes=True, cap=MCAP, door_side='south' if cz < 0 else 'north')
        deco_surface(b, cells, top, 0.15, trees=3 if R > 15 else 2)
    cx, cz, R, top = tops['se']                 # 정자 섬
    for (x, z) in ((cx - 6, cz - 6), (cx + 6, cz - 6), (cx - 6, cz + 6), (cx + 6, cz + 6)):
        column(b, x, z, top + 1, 7, log(POST))
    for x in range(cx - 6, cx + 7):
        for z in (cz - 6, cz + 6):
            b.set(x, top + 8, z, log(POST, 'x'))
    for z in range(cz - 6, cz + 7):
        for x in (cx - 6, cx + 6):
            b.set(x, top + 8, z, log(POST, 'z'))
    hroof(b, cx - 6, cz - 6, cx + 6, cz + 6, top + 9, over=3, rings=5, chimes=True)
    hroof(b, cx - 3, cz - 3, cx + 3, cz + 3, top + 12, over=2, chimes=True, cap=MCAP)
    brazier(b, cx, cz, top + 1)
    cx, cz, R, top = tops['sw']                 # 종각 섬
    for (x, z) in ((cx - 4, cz - 4), (cx + 4, cz - 4), (cx - 4, cz + 4), (cx + 4, cz + 4)):
        column(b, x, z, top + 1, 9, log(POST))
    for x in range(cx - 4, cx + 5):
        for z in (cz - 4, cz + 4, cz):
            b.set(x, top + 10, z, log(POST, 'x'))
    b.set(cx, top + 9, cz, 'bell[attachment=ceiling,facing=north,powered=false]')
    hroof(b, cx - 4, cz - 4, cx + 4, cz + 4, top + 11, over=2, chimes=True, cap=MCAP[:2])

    def edge_pt(tx, tz):
        a = math.atan2(tz, tx)
        best_ = max((p for p in main if abs(math.atan2(p[1], p[0]) - a) < 0.04), key=lambda p: math.hypot(*p))
        return (best_[0] - math.cos(a) * 4, best_[1] - math.sin(a) * 4)
    for nm, mid in (('w1', None), ('n', None), ('e', None), ('se', None), ('sw', 'curve')):
        cx, cz, R, top = tops[nm]
        ex, ez = edge_pt(cx, cz)
        L_ = math.hypot(cx - ex, cz - ez)
        ix, iz = cx - (cx - ex) / L_ * (R - 4), cz - (cz - ez) / L_ * (R - 4)
        pts = [(ex, ez), (ex - 15, ez + 25), (ix + 25, iz - 5), (ix, iz)] if mid else [(ex, ez), (ix, iz)]
        sky_bridge(b, pts, T, top, w=2, sag=2)
    cw1, cw2 = tops['w1'], tops['w2']
    sky_bridge(b, [(cw1[0] + 6, cw1[1] + 10), (cw2[0] - 4, cw2[1] - 8)], cw1[3], cw2[3], w=1, sag=2)
    return done(b)


DESIGNS = [
    ('wind_w1_trade', '바람 1. 교역소 — 무역', w1_trade),
    ('wind_w2_shop_incense', '바람 2. 향·초 가게 — 상점', w2_shop_incense),
    ('wind_w3_shop_kite', '바람 3. 연·바람개비 가게 — 상점', w3_shop_kite),
    ('wind_w4_kitchen', '바람 4. 공양간 — 가마솥 요리', w4_kitchen),
    ('wind_w5_smithy', '바람 5. 종 주조 대장간 — 대장간', w5_smithy),
    ('wind_w6_alchemy', '바람 6. 약초 연구소 — 연금술', w6_alchemy),
    ('wind_w7_pagoda', '바람 7. 5층 탑', w7_pagoda),
    ('wind_w8_stupa', '바람 8. 큰 불탑(초르텐)', w8_stupa),
    ('wind_w9_dorm', '바람 9. 승려 숙소', w9_dorm),
    ('wind_w10_library', '바람 10. 경전 서고', w10_library),
    ('wind_w11_bell', '바람 11. 종루', w11_bell),
    ('wind_w12_gate', '바람 12. 산문', w12_gate),
    ('wind_w13_meditation', '바람 13. 명상 정자', w13_meditation),
    ('wind_w14_stable', '바람 14. 짐승 마구간', w14_stable),
    ('wind_w15_wind_tower', '바람 15. 바람 바퀴 탑', w15_wind_tower),
    ('wind_w16_wheel_gallery', '바람 16. 마니차 회랑', w16_wheel_gallery),
    ('wind_w17_house', '바람 17. 바람마을 집', w17_house),
    ('wind_w18_lookout', '바람 18. 바람 전망대', w18_lookout),
    ('wind_w19_granary', '바람 19. 곡물 창고·탈곡장', w19_granary),
    ('wind_w20_glider', '바람 20. 활공 발판', w20_glider),
    ('wind_monastery', '바람 큰 수도원 3차(가짓수 밖)', w0_monastery),
]
