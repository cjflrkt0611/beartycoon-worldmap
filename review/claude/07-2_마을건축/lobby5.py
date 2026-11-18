"""로비마을 5차: 여러 모양(ㄱ·ㄴ·ㄷ·ㅁ·T·십자·Z·H·E·ㅗ 등) 큰 건물 20종 + 고리·방사 길 시가지 + 마굿간·밀밭.

사용자 11/18: 작은 집이 많으면 NPC·실내 꾸미기가 어렵다 → 사각형이 아닌 다양한 모양의 큰 건물 20종으로 다시 구성.
골목 참고(분위기만): 하이랄 성 시내(빽빽한 목조 시가지·광장 분수), 구름시티(큰 건물 사이 좁은 뒷골목),
미로시티(가운데 광장에서 퍼지는 큰길 + 고리 길), 레전즈 Z-A(같은 도시를 구역별로 다시 짠 모습). 실제 지도는 옮기지 않았다.

모양 건물 공통
- 직사각형 날개 여러 개를 합친 바닥(날개마다 층수가 다를 수 있음). 둘레 벽은 층마다 계산해서 높은 날개의 위층 벽도 생긴다.
- 지붕은 날개마다 박공(용마루 = 긴 쪽)을 높이 지도로 겹쳐(높은 쪽 우선) ㄱ자 골·교차 지붕이 저절로 생긴다.
- 실내는 날개마다 넓은 방 한 칸(칸막이 없음, NPC·가구 넣기 쉽게), 층마다 바닥, 사다리.
- 앞(남쪽)이 큰길, 원점 = 몸통 남쪽 가운데 앞 칸.
"""
import math
import random as _random
from kit2 import (Build, st, stairs, slab, log, lantern, chain, candle, name_of, FULL, foundation, fill, clear, walls,
                  band, door, opening, column, disk, ring, cylinder, dome, M, win, banner, hang_sign, chimney,
                  cook_spot, forge, smith_tools, alchemy_table, barrels, crates, paste, rot_xz)
import lobby
from lobby import STYLES, STONE, PAVE, WATER, GRASS, fountain, l20_market, l11_belltower, windmill, _tree, _garden

DIR4 = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}


# ---------------- 모양 건물 ----------------
def shaped(name, seed, rects, style=0, ground='stone', towers=(), arcades=(), passages=(), balconies=(),
           shopfronts=(), doors=None, chim=2, roofmat=None):
    """rects: [(x0,z0,x1,z1,층수), ...] 날개들. 층 높이 1층 5, 위층 4.
    towers: [(cx,cz,r,더높이)], arcades: [(날개번호,'south'|...)] 1층 기둥 회랑,
    passages: [(날개번호,'x'|'z',가운데,폭)] 1층을 뚫는 통로, balconies: [(날개번호, 방향, 층)],
    shopfronts: [(날개번호, 방향)] 1층 진열창+차양, doors: [(x,z,방향)] 없으면 자동."""
    rng = _random.Random(seed)
    frame, plaster, planks, rmat = STYLES[style % len(STYLES)]
    rmat = roofmat or rmat
    b = Build(name, seed)
    b.rng = rng
    H = [5, 4, 4, 4, 4]
    ys = [0]
    for h in H:
        ys.append(ys[-1] + h)
    cells = {}                       # (x,z) -> 층수(가장 높은 날개)
    for (x0, z0, x1, z1, n) in rects:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                cells[(x, z)] = max(cells.get((x, z), 0), n)
    F = set(cells)
    for (x, z) in F:
        b.set(x, -2, z, M(b, STONE)()); b.set(x, -1, z, planks)
    N8 = [(dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if dx or dz]
    info = dict(F=F, cells=cells, ys=ys, frame=frame, plaster=plaster, planks=planks, rmat=rmat, rects=rects)
    perim_all = {}
    nmax = max(cells.values())
    for lv in range(nmax):
        FL = {c for c in F if cells[c] > lv}
        y0, y1 = ys[lv], ys[lv + 1] - 1
        P = {c for c in FL if any((c[0] + dx, c[1] + dz) not in FL for dx, dz in N8)}
        perim_all[lv] = (FL, P)
        for (x, z) in P:
            outs = [d for d, (dx, dz) in DIR4.items() if (x + dx, z + dz) not in FL]
            corner = (not outs) or (any(d in ('east', 'west') for d in outs) and any(d in ('north', 'south') for d in outs))
            post = corner or (x + z) % 4 == 0
            along = 'x' if any(d in ('north', 'south') for d in outs) else 'z'
            for y in range(y0, y1 + 1):
                if post:
                    s_ = log(frame, 'y')
                elif y == y1:
                    s_ = log(frame, along)
                elif lv == 0 and (ground == 'stone' or y == y0):
                    s_ = M(b, STONE)()
                elif lv == 0:
                    s_ = planks
                else:
                    s_ = plaster
                b.set(x, y, z, s_)
        # 바닥판(다음 층)
        for c in FL:
            if c not in P:
                b.set(c[0], y1, c[1], planks)
    # 창
    for lv in range(nmax):
        FL, P = perim_all[lv]
        y0 = ys[lv]
        for (x, z) in sorted(P):
            outs = [d for d, (dx, dz) in DIR4.items() if (x + dx, z + dz) not in FL]
            if len(outs) != 1 or (x + z) % 4 == 0:
                continue
            face = outs[0]
            sx, sz = (1, 0) if face in ('north', 'south') else (0, 1)
            if (x - sx, z - sz) not in P or (x + sx, z + sz) not in P:
                continue
            if (x + z) % 4 != 2:
                continue
            win(b, x, y0 + 1, z, face, h=2 if lv else 2, shutter='spruce' if lv else None, box='spruce' if lv and rng.random() < 0.5 else None)
    # 기둥 회랑(1층)
    for (ri, face) in arcades:
        x0, z0, x1, z1, n = rects[ri]
        FL, P = perim_all[0]
        for (x, z) in P:
            dx, dz = DIR4[face]
            if (x + dx, z + dz) in F or not (x0 <= x <= x1 and z0 <= z <= z1):
                continue
            if (x + z) % 3 == 0:
                for y in range(0, 4):
                    b.set(x, y, z, log(frame))
            else:
                for y in range(0, 4):
                    b.set(x, y, z, None)
                b.set(x, 3, z, stairs('spruce', face, 'top'))
    # 진열창
    for (ri, face) in shopfronts:
        x0, z0, x1, z1, n = rects[ri]
        FL, P = perim_all[0]
        dx, dz = DIR4[face]
        for (x, z) in P:
            if (x + dx, z + dz) in F or not (x0 <= x <= x1 and z0 <= z <= z1) or (x + z) % 4 == 0:
                continue
            outs = [d for d, (ax, az) in DIR4.items() if (x + ax, z + az) not in F]
            if len(outs) != 1:
                continue
            b.set(x, 1, z, 'glass_pane'); b.set(x, 2, z, 'glass_pane')
            b.set(x + dx, 3, z + dz, st(f'{rmat}_trapdoor', facing=face, half='top', open=False, powered=False, waterlogged=False))
    # 문
    if doors is None:
        doors = []
        FL, P = perim_all[0]
        for face in ('south', 'north', 'east', 'west'):
            cand = []
            for (x, z) in P:
                outs = [d for d, (ax, az) in DIR4.items() if (x + ax, z + az) not in F]
                if outs == [face] and (x + z) % 4 not in (0, 1, 3):
                    cand.append((x, z))
            if cand:
                cand.sort()
                picks = [cand[len(cand) // 2]] if face != 'south' else cand[len(cand) // 4::max(1, len(cand) // 2)][:2]
                for p in picks:
                    doors.append((p[0], p[1], face))
    for (x, z, face) in doors:
        door(b, x, 0, z, face, 'spruce' if rmat != 'dark_oak' else 'dark_oak')
        dx, dz = DIR4[face]
        b.set(x + dx, 0, z + dz, None)
        b.set(x + dx, 3, z + dz, lantern(True)) if False else None
    info['doors'] = doors
    # 통로(1층 관통)
    for (ri, ax, c, w) in passages:
        x0, z0, x1, z1, n = rects[ri]
        h = w // 2
        if ax == 'z':
            for z in range(z0, z1 + 1):
                for x in range(c - h, c + h + 1):
                    for y in range(0, 4):
                        b.set(x, y, z, None)
                    b.set(x, -1, z, M(b, PAVE)())
                for x in (c - h - 1, c + h + 1):
                    for y in range(0, 4):
                        b.set(x, y, z, M(b, STONE)())
                b.set(c - h, 3, z, stairs('stone_brick', 'west', 'top')); b.set(c + h, 3, z, stairs('stone_brick', 'east', 'top'))
        else:
            for x in range(x0, x1 + 1):
                for z in range(c - h, c + h + 1):
                    for y in range(0, 4):
                        b.set(x, y, z, None)
                    b.set(x, -1, z, M(b, PAVE)())
                for z in (c - h - 1, c + h + 1):
                    for y in range(0, 4):
                        b.set(x, y, z, M(b, STONE)())
                b.set(x, 3, c - h, stairs('stone_brick', 'north', 'top')); b.set(x, 3, c + h, stairs('stone_brick', 'south', 'top'))
    # 지붕(높이 지도)
    Hm = {}
    owner = {}
    for (x0, z0, x1, z1, n) in rects:
        base = ys[n]           # 꼭대기 도리 바로 위
        ex0, ez0, ex1, ez1 = x0 - 1, z0 - 1, x1 + 1, z1 + 1
        along_x = (x1 - x0) >= (z1 - z0)
        for x in range(ex0, ex1 + 1):
            for z in range(ez0, ez1 + 1):
                if cells.get((x, z), 0) > n:
                    continue
                d = min(z - ez0, ez1 - z) if along_x else min(x - ex0, ex1 - x)
                h = base - 1 + d
                if h > Hm.get((x, z), -99):
                    Hm[(x, z)] = h
    for (x, z), h in Hm.items():
        nb = {d: Hm.get((x + dx, z + dz), -99) for d, (dx, dz) in DIR4.items()}
        up = max(nb, key=nb.get)
        if nb[up] > h:
            b.set(x, h, z, stairs(rmat, up))
        else:
            b.set(x, h, z, slab(rmat))
        # 박공 벽(둘레 칸이면 지붕 밑까지 채움)
        if (x, z) in F:
            top_lv = cells[(x, z)]
            yb = ys[top_lv]
            FLt, Pt = perim_all[top_lv - 1]
            if (x, z) in Pt:
                for y in range(yb, h):
                    if (x, y, z) not in b.b:
                        b.set(x, y, z, plaster)
    info['Hm'] = Hm
    # 둥근 탑
    for (cx, cz, r, extra) in towers:
        top = ys[nmax] + extra
        for y in range(0, top):
            for (x, z) in ring(cx, cz, r):
                b.set(x, y, z, M(b, STONE)() if y < 5 else (plaster if y % 5 else log(frame)))
            for (x, z) in disk(cx, cz, r - 1):
                if y in ys[1:] or y == top - 1:
                    b.set(x, y, z, planks)
                elif y >= 0:
                    b.set(x, y, z, None)
        for (x, z) in disk(cx, cz, r):
            b.set(x, -1, z, planks); b.set(x, -2, z, M(b, STONE)())
        for y in range(5, top - 1, 5):
            for (x, z) in ((cx + r, cz), (cx - r, cz), (cx, cz + r)):
                b.set(x, y + 1, z, 'glass_pane'); b.set(x, y + 2, z, 'glass_pane')
        yy = top
        for rr in range(r + 1, -1, -1):
            for (x, z) in (ring(cx, cz, rr) if rr else [(cx, cz)]):
                b.set(x, yy, z, f'{rmat}_planks')
            yy += 1 if rr % 2 == 0 or rr <= 2 else 0
        b.set(cx, yy, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
        for y in range(0, top - 1):
            b.set(cx, y, cz - r, M(b, STONE)() if y < 5 else plaster)
            b.set(cx, y, cz - r + 1, st('ladder', facing='south', waterlogged=False))
    # 발코니
    for (ri, face, lv) in balconies:
        x0, z0, x1, z1, n = rects[ri]
        dx, dz = DIR4[face]
        y = ys[lv] - 1
        FL, P = perim_all[min(lv, nmax - 1)]
        for (x, z) in P:
            if not (x0 <= x <= x1 and z0 <= z <= z1) or (x + dx, z + dz) in F:
                continue
            q = (x + dx, z + dz)
            b.set(q[0], y, q[1], slab('spruce', 'top'))
            b.set(q[0], y + 1, q[1], 'spruce_fence')
    # 사다리(가장 높은 날개 안쪽 벽)
    best = max(rects, key=lambda r: r[4])
    x0, z0, x1, z1, n = best
    lx, lz = x0 + 1, z0 + 2
    for y in range(0, ys[n] - 1):
        b.set(lx, y, lz, st('ladder', facing='east', waterlogged=False))
    for y in range(0, ys[n] - 1):
        b.set(x0, y, lz, log(frame))
    # 굴뚝
    pts = sorted(F)
    for i in range(chim):
        x, z = rng.choice(pts)
        if all((x + dx, z + dz) in F for dx, dz in N8) and (x, 0, z) not in b.b:
            top = Hm.get((x, z), 10) + 2
            for y in range(0, top):
                b.set(x, y, z, M(b, STONE)())
            b.set(x, top, z, 'hay_block[axis=y]')
            b.set(x, top + 1, z, st('campfire', facing='north', lit=True, signal_fire=True, waterlogged=False))
    return b, info


def interior(b, info, items, lv=0):
    """날개 안쪽 칸(벽 안 2칸 이상)에 소품을 고르게 놓는다. items: 블록 상태 목록."""
    F = info['F']; cells = info['cells']
    y = info['ys'][lv]
    inner = sorted(c for c in F if cells[c] > lv and all((c[0] + dx, c[1] + dz) in F for dx in (-2, 0, 2) for dz in (-2, 0, 2))
                   and (c[0], y, c[1]) not in b.b)
    if not inner:
        return
    step = max(1, len(inner) // max(1, len(items)))
    for i, s_ in enumerate(items):
        x, z = inner[(i * step + step // 2) % len(inner)]
        if (x, y, z) not in b.b:
            if s_ == 'COOK':
                cook_spot(b, x, y, z)
            elif s_ == 'TABLE':
                b.set(x, y, z, 'spruce_fence'); b.set(x, y + 1, z, slab('spruce'))
            else:
                b.set(x, y, z, s_)


def finish(b, info):
    b.connect()
    F = info['F']
    xs = [c[0] for c in F]; zs = [c[1] for c in F]
    cx = (min(xs) + max(xs)) // 2
    b.shift(-cx, -(max(zs) + 1))
    return b


SHELF = 'bookshelf'
BARREL = 'barrel[facing=up,open=false]'
CHEST = 'chest[facing=south,type=single,waterlogged=false]'
LECTERN = 'lectern[facing=south,has_book=false,powered=false]'
BREW = 'brewing_stand[has_bottle_0=true,has_bottle_1=false,has_bottle_2=true]'


def s1_corner_shop(seed=301):
    """ㄱ자 상점(잡화·상점): 위 날개 3층·오른쪽 다리 2층, 안쪽 모퉁이 마당 쪽에 진열창과 차양, 넓은 매장."""
    b, I = shaped('로비 ㄱ자 상점', seed, [(0, 0, 22, 9, 3), (13, 0, 22, 21, 2)], style=0,
                  shopfronts=[(0, 'south'), (1, 'west')], balconies=[(0, 'south', 2)])
    interior(b, I, [BARREL, CHEST, BARREL, 'TABLE', CHEST, BARREL, 'crafting_table', 'TABLE'])
    hang_sign(b, 6, 4, 9, 'south')
    return finish(b, I)


def s2_l_inn(seed=302):
    """ㄴ자 여관: 왼쪽 날개 4층 + 아래 날개 3층, 1층 넓은 주점 홀(탁자·통), 2층 발코니, 모퉁이 둥근 계단탑."""
    b, I = shaped('로비 ㄴ자 여관', seed, [(0, 0, 9, 24, 4), (0, 15, 28, 24, 3)], style=1, ground='planks',
                  balconies=[(1, 'south', 1)], towers=[(9, 14, 3, 3)])
    interior(b, I, ['TABLE', 'TABLE', BARREL, 'TABLE', 'COOK', 'TABLE', BARREL, 'TABLE'])
    interior(b, I, ['TABLE', CHEST, 'TABLE', CHEST], lv=1)
    hang_sign(b, 20, 4, 24, 'south')
    return finish(b, I)


def s3_trade_u(seed=303):
    """ㄷ자 교역관(무역): 남쪽이 열린 ㄷ자 3층, 안뜰 쪽 1층 기둥 회랑, 안뜰 짐 더미와 저울대, 길드 깃발."""
    b, I = shaped('로비 ㄷ자 교역관', seed, [(0, 0, 32, 10, 3), (0, 0, 10, 26, 3), (22, 0, 32, 26, 3)], style=2,
                  arcades=[(0, 'south'), (1, 'east'), (2, 'west')])
    interior(b, I, ['cartography_table', CHEST, BARREL, LECTERN, CHEST, BARREL, 'cartography_table', BARREL, CHEST])
    for (x, z) in ((14, 16), (18, 18), (13, 21)):
        crates(b, x, z, n=4)
    b.set(16, 0, 14, 'smithing_table')
    for x in (4, 28):
        banner(b, x, 7, 27, 'south', 'blue')
    return finish(b, I)


def s4_guild_o(seed=304):
    """ㅁ자 길드 회관: 가운데 안뜰(우물)을 두른 3층, 남쪽 날개 가운데 1층 아치 통로, 네 모서리 중 하나에 높은 탑."""
    b, I = shaped('로비 ㅁ자 길드 회관', seed, [(0, 0, 30, 8, 3), (0, 22, 30, 30, 3), (0, 0, 8, 30, 3), (22, 0, 30, 30, 3)],
                  style=3, passages=[(1, 'z', 15, 5)], towers=[(4, 4, 4, 6)])
    interior(b, I, ['TABLE', LECTERN, 'TABLE', SHELF, CHEST, 'TABLE', SHELF, BARREL])
    for (x, z) in ring(15, 15, 1):
        b.set(x, 0, z, 'cobblestone_wall')
    b.set(15, -1, 15, WATER)
    for (x, z) in ((11, 11), (19, 19), (11, 19), (19, 11)):
        b.set(x, 0, z, 'potted_azalea_bush') if False else b.set(x, 0, z, 'flowering_azalea')
    return finish(b, I)


def s5_smithy_t(seed=305):
    """T자 대장간: 가로 날개 2층(창고·숙소) + 남쪽으로 뻗은 돌 작업장(1층, 화덕 둘·큰 굴뚝·모루·숫돌·담금질 물통)."""
    b, I = shaped('로비 T자 대장간', seed, [(0, 0, 26, 10, 2), (8, 0, 18, 22, 1)], style=4, ground='stone', chim=0,
                  arcades=[(1, 'east')])
    for (cx, cz) in ((11, 14), (15, 14)):
        forge(b, cx, 0, cz, mat='cobblestone', fire='campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    for y in range(2, 16):
        for x in (12, 13, 14):
            b.set(x, y, 12, M(b, STONE)())
    b.set(13, 16, 12, 'hay_block[axis=y]'); b.set(13, 17, 12, st('campfire', facing='north', lit=True, signal_fire=True, waterlogged=False))
    smith_tools(b, 11, 0, 18)
    interior(b, I, ['blast_furnace[facing=south,lit=true]', CHEST, 'iron_block', BARREL, 'coal_block', 'blast_furnace[facing=south,lit=false]'])
    return finish(b, I)


def s6_cross_hall(seed=306):
    """십자 시청: 십자 바닥 2–3층 + 가운데 높은 종탑(둥근 탑), 네 팔 끝마다 문, 1층 넓은 회의장."""
    b, I = shaped('로비 십자 시청', seed, [(9, 0, 19, 28, 3), (0, 9, 28, 19, 2)], style=5,
                  towers=[(14, 14, 4, 10)], balconies=[(0, 'south', 2)])
    interior(b, I, ['TABLE', 'TABLE', LECTERN, 'TABLE', 'TABLE', SHELF])
    banner(b, 12, 6, 29, 'south', 'red'); banner(b, 16, 6, 29, 'south', 'red')
    return finish(b, I)


def s7_z_row(seed=307):
    """Z자 연립: 세 동이 비스듬히 엇갈려 이어진 3–4층 연립, 엇갈린 자리마다 작은 앞마당이 생김."""
    b, I = shaped('로비 Z자 연립', seed, [(0, 0, 12, 11, 3), (9, 7, 23, 18, 4), (20, 14, 32, 25, 3)], style=0)
    interior(b, I, ['TABLE', CHEST, 'COOK', 'TABLE', BARREL, 'TABLE'])
    return finish(b, I)


def s8_step_house(seed=308):
    """엇갈린 두 동 큰 집: 높이가 다른 두 동(2층·4층)이 모서리를 겹쳐 붙음, 높은 동에 발코니."""
    b, I = shaped('로비 엇갈린 큰 집', seed, [(0, 0, 15, 15, 2), (10, 8, 25, 24, 4)], style=2, balconies=[(1, 'south', 2)])
    interior(b, I, ['TABLE', CHEST, 'COOK', SHELF, 'TABLE', BARREL])
    return finish(b, I)


def s9_alchemy_l(seed=309):
    """ㄱ자 연금술 연구소: ㄱ자 3층 + 바깥 모서리 높은 둥근 탑(관측실), 안 양조대·가마솥·책장 줄, 진열창."""
    b, I = shaped('로비 ㄱ자 연금술 연구소', seed, [(0, 0, 22, 9, 3), (0, 0, 9, 22, 3)], style=3,
                  towers=[(22, 4, 4, 8)], shopfronts=[(1, 'east')])
    interior(b, I, [BREW, 'water_cauldron[level=3]', SHELF, BREW, 'cauldron', SHELF, 'amethyst_block', BREW, LECTERN])
    interior(b, I, [SHELF, SHELF, LECTERN, BREW, 'amethyst_block'], lv=1)
    return finish(b, I)


def s10_market_u(seed=310):
    """ㄷ자 시장 회랑(상점): 긴 ㄷ자 2층, 안뜰 쪽 1층이 모두 기둥 회랑(노점 칸), 안뜰 노점 탁자와 깃발."""
    b, I = shaped('로비 ㄷ자 시장 회랑', seed, [(0, 0, 36, 8, 2), (0, 0, 8, 20, 2), (28, 0, 36, 20, 2)], style=4,
                  arcades=[(0, 'south'), (1, 'east'), (2, 'west')])
    interior(b, I, [BARREL, CHEST, 'TABLE', BARREL, 'TABLE', CHEST, BARREL, 'TABLE', BARREL, CHEST])
    for x in range(12, 26, 4):
        b.set(x, 0, 13, 'spruce_fence'); b.set(x, 1, 13, slab('spruce'))
        banner(b, x, 3, 9, 'south', ['red', 'yellow', 'blue', 'green'][(x // 4) % 4]) if False else None
    return finish(b, I)


def s11_h_library(seed=311):
    """H자 도서관: 두 긴 동(3층)을 가운데 낮은 동(2층)이 잇는 H, 책장 벽과 독서대, 앞뒤로 작은 마당."""
    b, I = shaped('로비 H자 도서관', seed, [(0, 0, 9, 26, 3), (19, 0, 28, 26, 3), (9, 9, 19, 17, 2)], style=5)
    interior(b, I, [SHELF, LECTERN, SHELF, SHELF, LECTERN, SHELF, SHELF, 'TABLE', SHELF, SHELF])
    interior(b, I, [SHELF, SHELF, LECTERN, SHELF, SHELF], lv=1)
    return finish(b, I)


def s12_kitchen_t(seed=312):
    """ㅗ자 큰 식당(요리): 남쪽 넓은 홀 2층 + 북쪽 부엌 날개(가마솥 넷·훈연기), 홀은 긴 탁자, 앞 진열창·차양."""
    b, I = shaped('로비 ㅗ자 큰 식당', seed, [(0, 12, 28, 23, 2), (9, 0, 19, 12, 1)], style=1, ground='planks',
                  shopfronts=[(0, 'south')])
    for (x, z) in ((11, 3), (14, 3), (17, 3), (14, 7)):
        cook_spot(b, x, 0, z)
    for x in range(10, 19):
        b.set(x, 0, 1, 'smoker[facing=south,lit=true]' if x % 3 == 0 else 'furnace[facing=south,lit=false]')
    for zz in (15, 19):
        for x in range(3, 26):
            b.set(x, 0, zz, 'spruce_fence'); b.set(x, 1, zz, slab('spruce'))
    hang_sign(b, 6, 4, 23, 'south')
    return finish(b, I)


def s13_e_workshops(seed=313):
    """E자 공방 거리: 긴 등 동(2층)에 세 공방 날개(1–2층)가 빗살처럼 붙음. 공방마다 베틀·석공 작업대·대장장이 작업대."""
    b, I = shaped('로비 E자 공방', seed, [(0, 0, 8, 28, 2), (8, 0, 22, 7, 2), (8, 11, 22, 17, 1), (8, 21, 22, 28, 2)], style=0,
                  shopfronts=[(1, 'south'), (2, 'south'), (3, 'south')])
    interior(b, I, ['loom[facing=south]', 'stonecutter[facing=north]', 'smithing_table', 'fletching_table', 'cartography_table',
                    'grindstone[face=floor,facing=north]', 'loom[facing=south]', BARREL])
    return finish(b, I)


def s14_keep(seed=314):
    """탑 본채: 네모 3층 본채 + 바깥 모서리 큰 둥근 탑(반지름 6, 본채보다 12칸 높음), 탑과 본채 1층이 이어짐."""
    b, I = shaped('로비 탑 본채', seed, [(0, 0, 16, 16, 3)], style=3, ground='stone', towers=[(17, 1, 6, 12)])
    interior(b, I, ['TABLE', CHEST, 'TABLE', SHELF, 'COOK', BARREL])
    return finish(b, I)


def s15_twin_bridge(seed=315):
    """쌍둥이 동과 2층 연결 복도: 두 동(3층) 사이를 2–3층 복도 날개가 잇고, 복도 아래는 길이 지나는 아치 통로."""
    b, I = shaped('로비 쌍둥이 동', seed, [(0, 0, 12, 18, 3), (18, 2, 30, 20, 3), (12, 7, 18, 13, 3)], style=4,
                  passages=[(2, 'z', 15, 5)])
    interior(b, I, ['TABLE', CHEST, BARREL, 'TABLE', 'COOK', SHELF])
    return finish(b, I)


def s16_gatehouse(seed=316):
    """ㄴ자 문루: 긴 가로 동(3층) 가운데를 큰길이 지나는 아치 통로가 뚫고, 서쪽에 ㄴ자로 꺾인 경비 날개(2층), 깃발."""
    b, I = shaped('로비 ㄴ자 문루', seed, [(0, 0, 28, 10, 3), (0, 0, 9, 22, 2)], style=5, ground='stone',
                  passages=[(0, 'z', 18, 5)])
    interior(b, I, ['TABLE', CHEST, 'spruce_fence', BARREL, 'TABLE'])
    for x in (14, 22):
        banner(b, x, 6, 11, 'south', 'blue')
    return finish(b, I)


def s17_mansion_o(seed=317):
    """ㅁ자 저택과 정원: 가운데 꽃 정원(나무·꽃밭)을 두른 2층 저택, 북쪽 날개만 3층."""
    b, I = shaped('로비 ㅁ자 저택', seed, [(0, 0, 26, 7, 3), (0, 19, 26, 26, 2), (0, 0, 7, 26, 2), (19, 0, 26, 26, 2)],
                  style=2, passages=[(1, 'z', 13, 3)])
    for x in range(9, 18):
        for z in range(9, 18):
            b.set(x, -1, z, GRASS)
            if (x + z) % 3 == 0 and (x, 0, z) not in b.b:
                b.set(x, 0, z, b.rng.choice(['poppy', 'cornflower', 'oxeye_daisy', 'allium']))
    _tree(b, 13, 12, b.rng)
    interior(b, I, ['TABLE', SHELF, CHEST, 'TABLE', LECTERN, 'TABLE'])
    return finish(b, I)


def s18_u_towers(seed=318):
    """ㄷ자 쌍탑 학당: 북쪽이 막힌 ㄷ자 2층, 남쪽 두 팔 끝에 둥근 탑, 안뜰 쪽 기둥 회랑."""
    b, I = shaped('로비 ㄷ자 쌍탑 학당', seed, [(0, 0, 28, 8, 2), (0, 0, 8, 22, 2), (20, 0, 28, 22, 2)], style=1,
                  towers=[(4, 23, 3, 6), (24, 23, 3, 6)], arcades=[(0, 'south')])
    interior(b, I, ['TABLE', 'TABLE', LECTERN, 'TABLE', 'TABLE', SHELF, 'TABLE'])
    return finish(b, I)


def s19_terrace(seed=319):
    """계단식 세 동: 2·3·4층으로 높아지는 세 동이 나란히 붙어 지붕선이 계단처럼 오름, 낮은 동 지붕 위 발코니."""
    b, I = shaped('로비 계단식 세 동', seed, [(0, 0, 10, 16, 2), (10, 0, 20, 17, 3), (20, 0, 30, 18, 4)], style=0,
                  balconies=[(2, 'south', 2)], shopfronts=[(0, 'south')])
    interior(b, I, [BARREL, 'TABLE', CHEST, 'COOK', SHELF, 'TABLE'])
    return finish(b, I)


def s20_warehouse_l(seed=320):
    """ㄱ자 상단 창고: 큰 ㄱ자 2층 창고(넓은 짐 칸), 짐 들이는 큰 문, 박공 끝 짐 들보와 도르래, 앞 마당 상자 더미."""
    b, I = shaped('로비 ㄱ자 창고', seed, [(0, 0, 30, 11, 2), (19, 0, 30, 24, 2)], style=4, ground='stone',
                  passages=[(1, 'x', 18, 5)])
    interior(b, I, [CHEST, BARREL, 'hay_block[axis=y]', BARREL, CHEST, 'hay_block[axis=y]', BARREL, CHEST])
    for (x, z) in ((3, 14), (8, 16), (13, 13)):
        crates(b, x, z, n=5)
    return finish(b, I)


SHAPES = [
    ('lob5_s1_corner_shop', '로비 모양 1. ㄱ자 상점 — 상점', s1_corner_shop),
    ('lob5_s2_l_inn', '로비 모양 2. ㄴ자 여관', s2_l_inn),
    ('lob5_s3_trade_u', '로비 모양 3. ㄷ자 교역관 — 무역', s3_trade_u),
    ('lob5_s4_guild_o', '로비 모양 4. ㅁ자 길드 회관', s4_guild_o),
    ('lob5_s5_smithy_t', '로비 모양 5. T자 대장간 — 대장간', s5_smithy_t),
    ('lob5_s6_cross_hall', '로비 모양 6. 십자 시청', s6_cross_hall),
    ('lob5_s7_z_row', '로비 모양 7. Z자 연립', s7_z_row),
    ('lob5_s8_step_house', '로비 모양 8. 엇갈린 큰 집', s8_step_house),
    ('lob5_s9_alchemy_l', '로비 모양 9. ㄱ자 연금술 연구소 — 연금술', s9_alchemy_l),
    ('lob5_s10_market_u', '로비 모양 10. ㄷ자 시장 회랑 — 상점', s10_market_u),
    ('lob5_s11_h_library', '로비 모양 11. H자 도서관', s11_h_library),
    ('lob5_s12_kitchen_t', '로비 모양 12. ㅗ자 큰 식당 — 요리', s12_kitchen_t),
    ('lob5_s13_e_workshops', '로비 모양 13. E자 공방', s13_e_workshops),
    ('lob5_s14_keep', '로비 모양 14. 탑 본채', s14_keep),
    ('lob5_s15_twin_bridge', '로비 모양 15. 쌍둥이 동(연결 복도)', s15_twin_bridge),
    ('lob5_s16_gatehouse', '로비 모양 16. ㄴ자 문루', s16_gatehouse),
    ('lob5_s17_mansion_o', '로비 모양 17. ㅁ자 저택', s17_mansion_o),
    ('lob5_s18_u_towers', '로비 모양 18. ㄷ자 쌍탑 학당', s18_u_towers),
    ('lob5_s19_terrace', '로비 모양 19. 계단식 세 동', s19_terrace),
    ('lob5_s20_warehouse_l', '로비 모양 20. ㄱ자 창고', s20_warehouse_l),
]


def rand_shape(rng, seed):
    """틈 채우기용 모양 집(ㄱ·ㄴ·T·ㄷ·Z·엇갈림 중 하나, 크기·층수·색 무작위)."""
    t = rng.choice(['L', 'J', 'T', 'U', 'Z', 'S2'])
    a = rng.randint(14, 24); c = rng.randint(14, 22); th = rng.randint(8, 10)
    n1, n2 = rng.randint(2, 3), rng.randint(2, 4)
    if t == 'L':
        rects = [(0, 0, a, th, n1), (0, 0, th, c, n2)]
    elif t == 'J':
        rects = [(0, 0, a, th, n1), (a - th, 0, a, c, n2)]
    elif t == 'T':
        rects = [(0, 0, a, th, n1), (a // 2 - th // 2, 0, a // 2 + th // 2, c, n2)]
    elif t == 'U':
        rects = [(0, 0, a, th - 1, n1), (0, 0, th - 1, c, n2), (a - th + 1, 0, a, c, n2)]
    elif t == 'Z':
        rects = [(0, 0, a // 2 + 3, th, n1), (a // 2 - 3, th - 2, a, th * 2, n2)]
    else:
        rects = [(0, 0, th + 3, c, n1), (th, 4, th * 2 + 4, c + 4, n2)]
    b, I = shaped('로비 모양 집', seed, rects, style=rng.randint(0, 5), shopfronts=[(0, 'south')] if rng.random() < 0.4 else ())
    interior(b, I, rng.sample(['TABLE', CHEST, BARREL, 'COOK', SHELF, 'TABLE', 'crafting_table', 'loom[facing=south]', LECTERN], 5))
    return finish(b, I)


def _pack(D_, rng, street, dist, occ, bands, required, HALF, RP, counts, placed):
    pool_named = list(SHAPES)
    fillers = [rand_shape(rng, 7000 + i) for i in range(28)]
    built = {}
    rot = {}

    def variants(key, f, sty):
        if (key, sty) not in built:
            built[(key, sty)] = recolor(f(seed=(__import__('zlib').crc32(key.encode()) + sty) % 10000), sty) if f else None
        return built[(key, sty)]

    def rotated(key, sty, b, k, g):
        kk = (key, sty, k, g)
        if kk not in rot:
            c0 = [(x, z) for (x, y, z) in b.b if y == -1]
            rc = [rot_xz(x, z, k) for (x, z) in c0]
            mx = sum(c[0] for c in rc) // len(rc); mz = sum(c[1] for c in rc) // len(rc)
            rc = [(x - mx, z - mz) for (x, z) in rc]
            rcs = set(rc)
            dil = set()
            for (x, z) in rc:
                for dx in range(-g, g + 1):
                    for dz in range(-g, g + 1):
                        dil.add((x + dx, z + dz))
            zmax = max(c[1] for c in c0)
            fr = [rot_xz(x, z, k) for (x, z) in c0 if z == zmax]
            fr = [(x - mx, z - mz) for (x, z) in fr]
            rot[kk] = (rc, dil, fr, mx, mz)
        return rot[kk]
    for (r0, r1, step, g, front_need) in bands:
        pts = []
        for x in range(-HALF, HALF + 1, step):
            for z in range(-HALF, HALF + 1, step):
                d = math.hypot(x, z)
                if r0 <= d < r1 and (x, z) not in street:
                    pts.append((x, z))
        # 20종 모두 한 번씩 먼저(필수 5종이 맨 앞): 광장 가까운 곳부터 들어가는 자리
        first = [s_ for s_ in pool_named if s_[0] in required] + [s_ for s_ in pool_named if s_[0] not in required]
        if True:
            for (key, title, f) in [s_ for s_ in first if not counts.get(s_[0])]:
                b = variants(key, f, 0)
                for (px, pz) in sorted(pts, key=lambda p: math.hypot(*p)):
                    hit = False
                    for k in range(4):
                        rc, dil, fr, mx, mz = rotated(key, 0, b, k, g)
                        if any((x + px, z + pz) in street or math.hypot(x + px, z + pz) < RP + 3 for (x, z) in rc):
                            continue
                        if any((x + px, z + pz) in occ for (x, z) in dil):
                            continue
                        if min(dist.get((x + px, z + pz), 99) for (x, z) in fr) > 6:
                            continue
                        paste(D_, b, px - mx, 0, pz - mz, k, replace=True)
                        occ.update((x + px, z + pz) for (x, z) in rc)
                        counts[key] = counts.get(key, 0) + 1
                        placed.append((key, px, pz, k))
                        hit = True
                        break
                    if hit:
                        break
        rng.shuffle(pts)
        for (px, pz) in pts:
            if (px, pz) in occ or (r0 >= 80 and rng.random() < 0.85):
                continue
            miss = [s for s in pool_named if s[0] in required and not counts.get(s[0])] if r0 < 80 else []
            cands = [(s[0], s[2]) for s in miss] + [(s[0], s[2]) for s in rng.sample(pool_named, len(pool_named)) if counts.get(s[0], 0) < 3]
            cands += [('filler%d' % i, None) for i in rng.sample(range(len(fillers)), 10)]
            done_ = False
            for (key, f) in cands:
                sty = rng.randrange(3)
                b = variants(key, f, sty) if f else fillers[int(key[6:])]
                for k in rng.sample(range(4), 4):
                    rc, dil, fr, mx, mz = rotated(key, sty, b, k, g)
                    ok = True
                    for (x, z) in rc:
                        q = (x + px, z + pz)
                        if q in street or math.hypot(q[0], q[1]) < RP + 3 or abs(q[0]) > HALF or abs(q[1]) > HALF or \
                                math.hypot(q[0], q[1]) > HALF + 2:
                            ok = False
                            break
                    if not ok:
                        continue
                    if any((x + px, z + pz) in occ for (x, z) in dil):
                        continue
                    fd = min(dist.get((x + px, z + pz), 99) for (x, z) in fr)
                    if fd > front_need and rng.random() < 0.75 and key not in required:
                        continue
                    # 붙여 넣기: rc 는 (몸통 무게중심 기준) → 원래 좌표 기준 이동
                    paste(D_, b, px - mx, 0, pz - mz, k, replace=True)
                    for (x, z) in rc:
                        occ.add((x + px, z + pz))
                    counts[key if f else '틈 채움 모양 집'] = counts.get(key if f else '틈 채움 모양 집', 0) + 1
                    placed.append((key, px, pz, k))
                    done_ = True
                    break
                if done_:
                    break


# ================= 시가지 5차: 고리·방사 큰길 + 큰 건물 사이 좁은 골목 =================
def _shape_cache():
    cache = {}
    return cache


def _body_cells(b):
    return [(x, z) for (x, y, z) in b.b if y == -1]


def town5(seed=500, HALF=128):
    """로비 시가지 5차(4차와 같은 257×257): 모양 건물 20종으로 다시 구성.
    - 가운데: 2배 분수 광장 + 노점 4 + 종탑(4차 그대로)
    - 큰길: 광장을 두른 고리 길 2겹(반지름 약 36·82, 폭 6) + 광장에서 퍼지는 방사 큰길(안쪽 4, 가운데 고리 밖은 사선 포함 8, 폭 6)
      → 큰길끼리 만나는 자리마다 작은 광장(우물·나무)
    - 큰길 사이 구역은 큰 모양 건물로 채우고, 건물 사이는 폭 2–3 뒷골목(안쪽) ~ 4–6(바깥) → 큰 건물 사이 좁은 골목·막다른 안마당
    - 안쪽 구역일수록 촘촘하고 높은 건물, 바깥으로 갈수록 건물 사이가 벌어지고 꽃밭·나무가 늘어남
    - 같은 건물이 여러 번 나오면 색 조합(6가지)과 돌림(4방향)을 바꿈"""
    rng = _random.Random(seed)
    D_ = Build('로비 시가지 5차', seed)
    RP = 31
    rings = [(36, 6), (82, 6)]
    rays = [i * math.pi / 4 for i in range(8)]
    street = set()
    for x in range(-HALF - 6, HALF + 7):
        for z in range(-HALF - 6, HALF + 7):
            d = math.hypot(x, z)
            if any(r <= d < r + w for r, w in rings):
                street.add((x, z))
                continue
            if RP <= d <= HALF:
                for a in (rays if d > 82 else rays[::2]):
                    ux, uz = math.cos(a), math.sin(a)
                    t = x * ux + z * uz
                    if t > 0 and abs(-x * uz + z * ux) <= 3.0:
                        street.add((x, z))
                        break
    # 작은 광장(방사 큰길 × 가운데 고리)
    squares = []
    for a in rays:
        sx, sz = int(round(85 * math.cos(a))), int(round(85 * math.sin(a)))
        squares.append((sx, sz))
        for (x, z) in disk(sx, sz, 9):
            street.add((x, z))
    # 거리 지도(가장 가까운 큰길까지)
    from collections import deque
    dist = {}
    dq = deque()
    for c in street:
        dist[c] = 0; dq.append(c)
    while dq:
        x, z = dq.popleft()
        if dist[(x, z)] >= 30:
            continue
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, z + dz)
            if q not in dist and -HALF - 6 <= q[0] <= HALF + 6 and -HALF - 6 <= q[1] <= HALF + 6:
                dist[q] = dist[(x, z)] + 1; dq.append(q)
    occ = set()
    counts, placed = {}, []
    required = {'lob5_s1_corner_shop', 'lob5_s3_trade_u', 'lob5_s5_smithy_t', 'lob5_s9_alchemy_l', 'lob5_s12_kitchen_t'}
    # (안 반지름, 밖 반지름, 훑는 간격, 건물 사이 최소 골목, 앞이 큰길에서 떨어져도 되는 칸)
    bands = [(RP + 6, 82, 2, 2, 7), (88, HALF + 2, 3, 15, 12)]
    _pack(D_, rng, street, dist, occ, bands, required, HALF, RP, counts, placed)
    # 광장: 분수·노점·종탑
    paste(D_, fountain(), 0, 0, 0, 0)
    for (px, pz, k) in ((0, -20, 0), (0, 20, 2), (20, 0, 1), (-20, 0, 3)):
        paste(D_, l20_market(), px, 0, pz, k, replace=False)
    paste(D_, l11_belltower(), 21, 0, -16, 0, replace=False)
    # 작은 광장: 우물 + 나무 + 등
    for (sx, sz) in squares:
        for (x, z) in ring(sx, sz, 1):
            D_.b[(x, 0, z)] = 'cobblestone_wall'
        D_.b[(sx, -1, sz)] = WATER; D_.b[(sx, -2, sz)] = WATER
        for (x, z) in ((sx - 1, sz - 1), (sx + 1, sz + 1)):
            D_.b[(x, 1, z)] = 'spruce_fence'; D_.b[(x, 2, z)] = 'spruce_fence'
        for x in range(sx - 1, sx + 2):
            D_.b[(x, 3, sz)] = slab('spruce')
        D_.b[(sx, 2, sz)] = chain()
        _tree(D_, sx + 5, sz + 5, rng)
        for (x, z) in ((sx - 6, sz), (sx + 6, sz)):
            for y in range(0, 3):
                D_.b[(x, y, z)] = 'cobblestone_wall'
            D_.b[(x, 3, z)] = lantern(False)
    # 고리 길 등
    for (r, w) in rings[:2]:
        n = int(2 * math.pi * (r + w / 2) / 14)
        for i in range(n):
            a = i * 2 * math.pi / n + 0.1
            x, z = int(round((r + w - 1) * math.cos(a))), int(round((r + w - 1) * math.sin(a)))
            if (x, 0, z) not in D_.b and (x, z) not in occ:
                for y in range(0, 3):
                    D_.b[(x, y, z)] = 'cobblestone_wall'
                D_.b[(x, 3, z)] = lantern(False)
    # 바깥 빈 터: 꽃밭·나무
    for _ in range(140):
        a = rng.random() * 2 * math.pi
        rr = rng.uniform(86, HALF)
        x, z = int(rr * math.cos(a)), int(rr * math.sin(a))
        area = [(x + dx, z + dz) for dx in range(-4, 5) for dz in range(-4, 5)]
        if any(c in occ or c in street for c in area) or any((c[0], 0, c[1]) in D_.b for c in area):
            continue
        if rng.random() < 0.55:
            _tree(D_, x, z, rng)
        else:
            _garden(D_, x - 3, z - 2, x + 3, z + 2, rng)
        for c in area:
            occ.add(c)
    # 땅
    for x in range(-HALF - 6, HALF + 7):
        for z in range(-HALF - 6, HALF + 7):
            if (x, -1, z) in D_.b:
                continue
            d = math.hypot(x, z)
            if d < RP:
                m = 'polished_andesite' if int(d) % 5 == 0 else M(D_, PAVE)()
            elif (x, z) in street:
                m = M(D_, PAVE)() if d < 100 else M(D_, {'cobblestone': 2, 'dirt_path': 2, 'gravel': 1})()
                if d > HALF + 4:
                    m = GRASS
            elif d < 80:
                m = M(D_, {'cobblestone': 3, 'stone': 2, 'andesite': 1, 'mossy_cobblestone': 1})()
            elif d < 112 and rng.random() < 0.4:
                m = M(D_, PAVE)()
            else:
                m = GRASS
            D_.b[(x, -1, z)] = m
            D_.b[(x, -2, z)] = 'dirt' if m == GRASS else 'stone'
    D_.connect()
    D_.counts = counts
    D_.placed = placed
    return D_


RECOLOR = [
    {},
    {'dark_oak_log': 'spruce_log', 'white_terracotta': 'calcite', 'oak_planks': 'spruce_planks', 'spruce_stairs': 'mangrove_stairs',
     'spruce_slab': 'mangrove_slab', 'spruce_planks': 'mangrove_planks'},
    {'dark_oak_log': 'stripped_dark_oak_log', 'white_terracotta': 'pale_oak_planks', 'dark_oak_stairs': 'spruce_stairs',
     'dark_oak_slab': 'spruce_slab', 'mangrove_stairs': 'dark_oak_stairs', 'mangrove_slab': 'dark_oak_slab'},
]


def recolor(b, sty):
    """같은 모양 건물의 색 조합 바꾸기(뼈대·회벽·지붕 나무)."""
    if not sty:
        return b
    m = RECOLOR[sty]
    nb = Build(b.name, 0)
    for p, s_ in b.b.items():
        nm = name_of(s_)
        if nm in m and not nm.endswith(('_door', '_trapdoor', '_sign', '_fence')):
            s_ = m[nm] + s_[len(nm):]
        nb.b[p] = s_
    return nb


# ================= 마굿간·밀밭 =================
def stable_u(seed=520):
    """ㄷ자 큰 마구간: 남쪽이 열린 ㄷ자 1–2층, 안뜰 쪽이 말 칸(울타리 문·건초·물통), 북쪽 날개 2층은 건초 다락."""
    b, I = shaped('마굿간 ㄷ자 마구간', seed, [(0, 0, 34, 9, 2), (0, 0, 8, 26, 1), (26, 0, 34, 26, 1)], style=0, ground='planks', chim=0)
    F = I['F']
    # 안뜰 쪽 벽을 말 칸 입구로(울타리 문)
    for (x, z) in sorted(F):
        for face, (dx, dz) in DIR4.items():
            q = (x + dx, z + dz)
            if q in F:
                continue
            inner = 9 <= q[0] <= 25 and 10 <= q[1] <= 26
            if inner and (x + z) % 4 == 2:
                b.set(x, 1, z, None); b.set(x, 2, z, None)
                b.set(x, 0, z, st('spruce_fence_gate', facing=face, in_wall=False, open=False, powered=False))
    for x in range(2, 33, 4):
        b.set(x, 0, 3, 'hay_block[axis=y]'); b.set(x + 1, 0, 3, 'water_cauldron[level=3]')
    for z in range(12, 26, 4):
        for x0 in (2, 28):
            b.set(x0, 0, z, 'hay_block[axis=y]'); b.set(x0 + 1, 0, z, 'water_cauldron[level=3]')
    for x in range(1, 34):
        for z in range(1, 9):
            if (x, 5, z) in b.b and name_of(b.b[(x, 5, z)]).endswith('planks') and (x * z) % 3 == 0:
                b.set(x, 5, z, 'hay_block[axis=y]')
    return finish(b, I)


def barn(seed=521):
    """큰 곡식 창고(ㄱ자 2층): 큰 문, 안 건초 더미, 박공 끝 짐 들보."""
    b, I = shaped('마굿간 곡식 창고', seed, [(0, 0, 20, 12, 2), (12, 0, 20, 24, 2)], style=2, ground='planks', chim=0,
                  passages=[(1, 'x', 19, 5)])
    for x in range(2, 19, 2):
        for z in range(2, 11, 3):
            b.set(x, 0, z, 'hay_block[axis=y]')
            if (x + z) % 4 == 0:
                b.set(x, 1, z, 'hay_block[axis=y]')
    return finish(b, I)


def farmhouse(seed=522):
    """ㄴ자 농가: 2층 살림채 + 1층 부엌 날개(가마솥), 앞 텃밭."""
    b, I = shaped('마굿간 농가', seed, [(0, 0, 10, 18, 2), (0, 10, 22, 18, 1)], style=4, ground='planks')
    interior(b, I, ['COOK', 'TABLE', CHEST, BARREL, 'TABLE'])
    return finish(b, I)


def ranch(seed=530, HALF=126):
    """마굿간·밀밭(로비 시가지와 비슷한 크기 약 253×253).
    - 서쪽 3분의 1: 마구간 단지 — ㄷ자 큰 마구간 2, 곡식 창고, 농가, 울타리 친 방목장 6(풀밭·물통·건초), 말 달리는 둥근 트랙
    - 나머지: 밀밭 — 흙길로 나뉜 큰 밭(약 30×40)들, 9칸마다 물길(밭 전체가 젖음), 둘레 울타리,
      허수아비, 풍차 3, 건초 더미 (8칸 중 7칸 밀, 1칸 당근)
    - 가운데 동서·남북 흙길(폭 5)"""
    rng = _random.Random(seed)
    D_ = Build('로비 마굿간·밀밭', seed)
    used = set()
    X0 = -HALF
    WX = -HALF + 84          # 마구간 단지 동쪽 끝
    # 흙길
    roads = set()
    for x in range(-HALF, HALF + 1):
        for z in range(-2, 3):
            roads.add((x, z))
    for z in range(-HALF, HALF + 1):
        for x in range(WX + 1, WX + 6):
            roads.add((x, z))
    for z in range(-HALF, HALF + 1):
        for x in range(46, 51):
            roads.add((x, z))
    for z in (-66, 64):
        for zz in range(z - 2, z + 3):
            for x in range(WX + 1, HALF + 1):
                roads.add((x, zz))
    # 밭
    xs = [(WX + 7, 44), (52, HALF - 2)]
    zs = [(-HALF + 2, -69), (-63, -4), (4, 61), (67, HALF - 2)]
    crops = ['wheat[age=7]'] * 5 + ['carrots[age=7]', 'potatoes[age=7]']
    fields = 0
    for (fx0, fx1) in xs:
        for (fz0, fz1) in zs:
            crop = 'carrots[age=7]' if fields == 5 else 'wheat[age=7]'   # 밀밭 위주, 한 칸만 당근
            for x in range(fx0, fx1 + 1):
                for z in range(fz0, fz1 + 1):
                    edge = x in (fx0, fx1) or z in (fz0, fz1)
                    if edge:
                        D_.b[(x, -1, z)] = GRASS
                        D_.b[(x, 0, z)] = 'oak_fence' if (x + z) % 9 else 'oak_log[axis=y]'
                    elif (x - fx0) % 9 == 0:
                        D_.b[(x, -1, z)] = WATER
                    else:
                        D_.b[(x, -1, z)] = 'farmland[moisture=7]'
                        D_.b[(x, 0, z)] = crop
                    D_.b[(x, -2, z)] = 'dirt'
                    used.add((x, z))
            for (gx, gz) in (((fx0 + fx1) // 2, fz1), ((fx0 + fx1) // 2, fz0)):
                D_.b[(gx, 0, gz)] = st('oak_fence_gate', facing='south', in_wall=False, open=False, powered=False)
            # 허수아비
            sx, sz = (fx0 + fx1) // 2 + 2, (fz0 + fz1) // 2
            if (sx - fx0) % 9 == 0:
                sx += 1
            D_.b[(sx, -1, sz)] = 'dirt'
            for y in (0, 1):
                D_.b[(sx, y, sz)] = 'oak_fence'
            D_.b[(sx, 2, sz)] = 'hay_block[axis=y]'
            D_.b[(sx, 3, sz)] = 'carved_pumpkin[facing=south]'
            D_.b[(sx - 1, 2, sz)] = 'oak_fence'; D_.b[(sx + 1, 2, sz)] = 'oak_fence'
            fields += 1
    # 풍차 3(길가)
    for (wx, wz) in ((WX + 12, -8), (60, 10), (HALF - 10, -8)):
        paste(D_, windmill(seed=wx), wx, 0, wz, 0 if wz > 0 else 2, replace=True)
    # 마구간 단지
    def put(b, cx, cz, k=0):
        cells = [rot_xz(x, z, k) for (x, y, z) in b.b if y == -1]
        mx = sum(c[0] for c in cells) // len(cells); mz = sum(c[1] for c in cells) // len(cells)
        paste(D_, b, cx - mx, 0, cz - mz, k, replace=True)
        for (x, z) in cells:
            used.add((x + cx - mx, z + cz - mz))
    put(stable_u(), X0 + 26, -40, 0)
    put(stable_u(seed=523), X0 + 26, 40, 2)
    put(barn(), X0 + 62, -30, 1)
    put(farmhouse(), X0 + 62, 28, 3)
    # 방목장 6
    for (px0, pz0, px1, pz1) in ((X0 + 4, -HALF + 4, X0 + 46, -70), (X0 + 50, -HALF + 4, WX - 2, -60),
                                 (X0 + 4, 70, X0 + 46, HALF - 4), (X0 + 50, 60, WX - 2, HALF - 4),
                                 (X0 + 4, -14, X0 + 22, 14), (X0 + 72, -14, WX - 2, 14)):
        for x in range(px0, px1 + 1):
            for z in range(pz0, pz1 + 1):
                if (x, z) in used:
                    continue
                if x in (px0, px1) or z in (pz0, pz1):
                    D_.b[(x, 0, z)] = 'spruce_fence' if (x + z) % 7 else 'spruce_log[axis=y]'
                elif rng.random() < 0.06:
                    D_.b[(x, 0, z)] = rng.choice(['short_grass', 'short_grass', 'dandelion', 'poppy'])
        D_.b[((px0 + px1) // 2, 0, pz1)] = st('spruce_fence_gate', facing='south', in_wall=False, open=False, powered=False)
        for (x, z) in (((px0 + px1) // 2, (pz0 + pz1) // 2), (px0 + 3, pz0 + 3)):
            D_.b[(x, 0, z)] = 'water_cauldron[level=3]'; D_.b[(x + 1, 0, z)] = 'hay_block[axis=y]'
    # 둥근 말 트랙(방목장 사이 가운데)
    tcx, tcz = X0 + 46, 0
    for (x, z) in ring(tcx, tcz, 18):
        D_.b[(x, 0, z)] = 'spruce_fence'
    for (x, z) in ring(tcx, tcz, 12):
        D_.b[(x, 0, z)] = 'spruce_fence'
    for (x, z) in disk(tcx, tcz, 17):
        if math.hypot(x - tcx, z - tcz) > 12.5:
            D_.b[(x, -1, z)] = 'coarse_dirt'
    for z in range(-2, 3):
        for x in (tcx - 18, tcx + 18, tcx - 12, tcx + 12):
            D_.b.pop((x, 0, z), None)
    # 건초 더미
    for _ in range(18):
        x, z = rng.randint(X0 + 4, WX - 4), rng.randint(-HALF + 4, HALF - 4)
        if all((x + dx, 0, z + dz) not in D_.b for dx in (-1, 0, 1, 2) for dz in (-1, 0, 1, 2)) and (x, z) not in used:
            for (dx, dz) in ((0, 0), (1, 0), (0, 1), (1, 1)):
                D_.b[(x + dx, 0, z + dz)] = 'hay_block[axis=y]'
            D_.b[(x, 1, z)] = 'hay_block[axis=y]'
    # 땅
    for x in range(-HALF - 3, HALF + 4):
        for z in range(-HALF - 3, HALF + 4):
            if (x, -1, z) in D_.b:
                continue
            if (x, z) in roads:
                m = M(D_, {'dirt_path': 5, 'coarse_dirt': 1})()
            else:
                m = GRASS
            D_.b[(x, -1, z)] = m
            D_.b[(x, -2, z)] = 'dirt'
    D_.connect()
    D_.counts = {'밭': fields}
    return D_


DESIGNS = list(SHAPES) + [
    ('lob5_stable_u', '마굿간 ㄷ자 마구간', stable_u),
    ('lob5_barn', '마굿간 곡식 창고', barn),
    ('lob5_farmhouse', '마굿간 농가', farmhouse),
    ('lob5_town', '로비 시가지 5차(모양 건물·고리 길)', town5),
    ('lob5_ranch', '로비 마굿간·밀밭(시가지 크기)', ranch),
]
