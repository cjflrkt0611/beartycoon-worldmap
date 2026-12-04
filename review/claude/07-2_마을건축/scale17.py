"""14-2(12/04 사용자 "현재 바람마을 건축물의 크기도 1.7배로", "유목천막의 크기를 2배정도"): 설계 블록 사전을 k배(1.7·2)로 키운다.

축마다 원래 칸 s → 새 칸 [f(s), f(s+1)), f(s) = floor(k·s). 기준점(앞 가운데 발 높이, z=-1이 앞 끝, y=0이 바닥)은 그대로 → 앞 끝·바닥 높이 유지.
블록마다 규칙(09-4 경유 2배 규칙을 소수 배율로 넓힘):
- 꽉 찬 블록·물·원목 = 칸 전부
- 반 블록: 높이 2칸으로 늘면 아래(위) 반 블록 → 아래(위) 칸 꽉 찬 같은 재료 + 나머지 빈칸, 1칸이면 그대로. 겹 반 블록 = 꽉 참
- 계단: 높이 2칸·깊이 2칸이면 아래 앞 = 계단, 아래 뒤 = 꽉 참, 위 뒤 = 계단(오름·지붕 경사 유지). 높이 2·깊이 1이면 아래 꽉 참 + 위 계단
- 문: 맨 아래 두 칸만 문(가로로 두 칸이면 짝문, 경첩 좌우), 문 위 남는 칸 = 원래 문 위 블록(상인방). 문 두께 쪽(앞뒤)은 바깥 칸만 문, 안쪽은 빈칸
- 침대: 머리 칸 한 곳 + 그 앞 발 칸 한 곳만
- 판유리·쇠창살·울타리·담: 칸 전부에 두고 이음(동서남북)을 새로 계산
- 사다리: 붙은 벽 쪽 칸만(높이는 늘어남). 덩굴도 같음
- 카펫·이끼 카펫·압력판·눈 층·꽃·풀·작은 식물: 맨 아래 층만
- 사슬·끝 막대·번개막대: 축 방향으로만 늘림
- 그 밖의 소품(등·횃불·상자·통·화로·화분·양초·종·모닥불·가마솥·간판 …): 한 칸(아래 층, 앞쪽 첫 칸). 매단 등은 위 층
"""
import math
import re

FACE = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
SLAB_FULL = {'polished_andesite_slab': 'polished_andesite', 'stone_brick_slab': 'stone_bricks', 'smooth_stone_slab': 'smooth_stone',
             'cobblestone_slab': 'cobblestone', 'mossy_cobblestone_slab': 'mossy_cobblestone', 'mossy_stone_brick_slab': 'mossy_stone_bricks',
             'andesite_slab': 'andesite', 'stone_slab': 'stone', 'tuff_slab': 'tuff', 'polished_tuff_slab': 'polished_tuff', 'tuff_brick_slab': 'tuff_bricks',
             'brick_slab': 'bricks', 'polished_blackstone_slab': 'polished_blackstone', 'polished_blackstone_brick_slab': 'polished_blackstone_bricks',
             'blackstone_slab': 'blackstone', 'deepslate_tile_slab': 'deepslate_tiles', 'deepslate_brick_slab': 'deepslate_bricks',
             'cobbled_deepslate_slab': 'cobbled_deepslate', 'polished_deepslate_slab': 'polished_deepslate', 'quartz_slab': 'quartz_block',
             'smooth_quartz_slab': 'smooth_quartz', 'sandstone_slab': 'sandstone', 'smooth_sandstone_slab': 'smooth_sandstone',
             'cut_sandstone_slab': 'cut_sandstone', 'mud_brick_slab': 'mud_bricks', 'calcite_slab': 'calcite', 'diorite_slab': 'diorite',
             'polished_diorite_slab': 'polished_diorite', 'granite_slab': 'granite', 'polished_granite_slab': 'polished_granite',
             'prismarine_slab': 'prismarine', 'dark_prismarine_slab': 'dark_prismarine', 'nether_brick_slab': 'nether_bricks',
             'red_sandstone_slab': 'red_sandstone', 'cut_red_sandstone_slab': 'cut_red_sandstone', 'purpur_slab': 'purpur_block',
             'end_stone_brick_slab': 'end_stone_bricks', 'resin_brick_slab': 'resin_bricks', 'petrified_oak_slab': 'oak_planks'}
WOODS = ('oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'bamboo', 'crimson', 'warped', 'pale_oak')
LINE = ('_pane', 'iron_bars', '_fence', '_wall')
FLOORISH = ('_carpet', 'pressure_plate', 'snow', 'short_grass', 'tall_grass', 'fern', 'dandelion', 'poppy', 'tulip', 'cornflower', 'oxeye_daisy',
            'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'pink_petals', 'wildflowers', 'leaf_litter', 'sweet_berry_bush',
            'dead_bush', 'bush', 'sapling', 'rail', 'redstone_wire', 'wheat', 'carrots', 'potatoes', 'beetroots', 'lily_pad', 'moss_carpet')
AXIAL = ('chain', 'end_rod', 'lightning_rod')
FULLISH_EXTRA = ('_log', '_wood', '_planks', '_bricks', '_block', 'stone', 'terracotta', 'concrete', 'wool', 'glass', 'leaves', 'water', 'lava',
                 'andesite', 'diorite', 'granite', 'calcite', 'tuff', 'dirt', 'grass_block', 'mud', 'gravel', 'sand', 'deepslate', 'basalt',
                 'blackstone', 'cobblestone', 'quartz', 'prismarine', 'copper', 'ice', 'clay', 'moss_block', 'podzol', 'hay_block', 'bookshelf',
                 'sponge', 'obsidian', 'netherrack', 'purpur', 'mushroom', 'shroomlight', 'sea_lantern', 'glowstone', 'pumpkin', 'melon',
                 'magma', 'bone_block', 'amethyst_block', 'dripstone_block', 'sandstone', 'tiles', 'pillar', 'smooth_stone', 'bricks')


def name_of(s):
    return s.split('{')[0].split('[')[0]


def props_of(s):
    s0 = s.split('{')[0]
    if '[' not in s0:
        return {}
    return dict(kv.split('=') for kv in s0[s0.index('[') + 1:-1].split(','))


def with_props(n, p):
    return n + ('[' + ','.join(f'{k}={v}' for k, v in sorted(p.items())) + ']' if p else '')


def kind(n):
    if n.endswith('_door'):
        return 'door'
    if n.endswith('_bed'):
        return 'bed'
    if n.endswith('_slab'):
        return 'slab'
    if n.endswith('_stairs'):
        return 'stairs'
    if n.endswith('_trapdoor'):
        return 'trapdoor'
    if n.endswith('_fence_gate'):
        return 'single'
    if n.endswith(LINE) or n == 'iron_bars':
        return 'line'
    if n in ('ladder', 'vine', 'glow_lichen'):
        return 'wallhang'
    if n.endswith(AXIAL) or n in AXIAL or n.startswith('iron_chain'):
        return 'axial'
    if n.endswith(FLOORISH) or n in FLOORISH:
        return 'floor'
    if n.endswith(('_glass', 'glass')) or n.endswith(FULLISH_EXTRA) or n in FULLISH_EXTRA:
        return 'full'
    return 'single'


def scale(B, k):
    f = lambda s: math.floor(k * s + 1e-9)
    rng = lambda s: range(f(s), f(s + 1))
    out = {}
    doors = []
    beds = []
    for (x, y, z), s in B.items():
        n = name_of(s); p = props_of(s); kd = kind(n)
        X, Y, Z = rng(x), rng(y), rng(z)
        if kd == 'line':
            ew = any(p.get(d) not in (None, 'false', 'none') for d in ('east', 'west'))
            ns = any(p.get(d) not in (None, 'false', 'none') for d in ('north', 'south'))
            XX = X if (ew or not ns) else X[:1]                           # 선 굵기 한 칸 유지(동서로 잇는 선은 남북 한 칸, 남북 선은 동서 한 칸)
            ZZ = Z if (ns or not ew) else Z[:1]
            if ew and ns:
                XX, ZZ = X[:1], Z[:1]                                       # 모서리·갈림: 한 칸 기둥(이음은 아래서 다시 계산)
            for a in XX:
                for c in ZZ:
                    for b_ in Y:
                        out[(a, b_, c)] = s
        elif kd == 'full':
            for a in X:
                for c in Z:
                    for b_ in Y:
                        out[(a, b_, c)] = s
        elif kd == 'slab':
            t = p.get('type', 'bottom')
            full = SLAB_FULL.get(n, n.replace('_slab', 's') if n.endswith('brick_slab') else n.replace('_slab', ''))
            for a in X:
                for c in Z:
                    if t == 'double' or (len(Y) > 1 and (B.get((x, y + 1, z)) if t == 'bottom' else B.get((x, y - 1, z)))):
                        for b_ in Y: out[(a, b_, c)] = full                  # 위(아래)에 블록이 얹힌 반 블록은 꽉 채움(틈 없이 받침)
                    elif len(Y) == 1:
                        out[(a, Y[0], c)] = s
                    else:
                        out[(a, Y[0] if t == 'bottom' else Y[-1], c)] = full
        elif kd == 'stairs':
            fc = p.get('facing', 'north'); half = p.get('half', 'bottom'); dx, dz = FACE[fc]
            full = SLAB_FULL.get(n.replace('_stairs', '_slab'), n.replace('_stairs', ''))
            if n.replace('_stairs', '') in ('stone_brick', 'mossy_stone_brick', 'polished_blackstone_brick', 'deepslate_brick', 'mud_brick', 'end_stone_brick', 'nether_brick', 'tuff_brick', 'resin_brick'):
                full = n.replace('_stairs', 's')
            if any(n.startswith(w + '_') for w in WOODS) and not n.endswith('brick_stairs'):
                full = n.replace('_stairs', '_planks')
            ys = list(Y) if half == 'bottom' else list(Y)[::-1]          # 계단 판 쪽부터
            # 깊이(올라가는 방향) 칸 차례: 앞(낮은 쪽) → 뒤(높은 쪽)
            for a in X:
                for c in Z:
                    depth_axis = (a if dx else c)
                    rr = X if dx else Z
                    i = list(rr).index(depth_axis)
                    back = (i == len(rr) - 1) if (dx + dz) > 0 else (i == 0)
                    front = not back
                    if len(ys) == 1:
                        out[(a, ys[0], c)] = s
                    elif len(rr) == 1:
                        out[(a, ys[0], c)] = full; out[(a, ys[1], c)] = s
                    else:
                        if front:
                            out[(a, ys[0], c)] = s
                        else:
                            out[(a, ys[0], c)] = full; out[(a, ys[1], c)] = s
        elif kd == 'door':
            if p.get('half') == 'lower':
                doors.append(((x, y, z), s, B.get((x, y + 2, z))))
        elif kd == 'bed':
            if p.get('part') == 'head':
                beds.append(((x, y, z), s))
        elif kd == 'trapdoor':
            yy = Y[-1] if p.get('half') == 'top' else Y[0]
            for a in X:
                for c in Z:
                    out[(a, yy, c)] = s
        elif kd == 'wallhang':
            fc = p.get('facing')
            for b_ in Y:
                if n == 'ladder' and fc in FACE:
                    dx, dz = FACE[fc]                                   # 사다리 facing = 벽에서 나오는 쪽 → 벽은 반대쪽
                    a = X[0] if dx > 0 else (X[-1] if dx < 0 else None)
                    c = Z[0] if dz > 0 else (Z[-1] if dz < 0 else None)
                    for aa in ([a] if a is not None else X):
                        for cc in ([c] if c is not None else Z):
                            out[(aa, b_, cc)] = s
                else:
                    out[(X[0], b_, Z[0])] = s
        elif kd == 'floor':
            for a in X:
                for c in Z:
                    out[(a, Y[0], c)] = s
            if p.get('half') == 'upper':                                  # 큰 풀 윗부분은 아래 층 바로 위만
                for a in X:
                    for c in Z:
                        out.pop((a, Y[0], c), None)
                        out[(a, f(y - 1) + 1 if len(rng(y - 1)) else Y[0], c)] = s
        elif kd == 'axial':
            ax = p.get('axis', None) or {'up': 'y', 'down': 'y', 'north': 'z', 'south': 'z', 'east': 'x', 'west': 'x'}.get(p.get('facing', 'up'), 'y')
            if ax == 'y':
                for b_ in Y: out[(X[0], b_, Z[0])] = s
            elif ax == 'x':
                for a in X: out[(a, Y[0], Z[0])] = s
            else:
                for c in Z: out[(X[0], Y[0], c)] = s
        else:                                                           # 소품 한 칸
            yy = Y[-1] if p.get('hanging') == 'true' or p.get('face') == 'ceiling' or p.get('attachment') == 'ceiling' else Y[0]
            fc = p.get('facing')
            if n.startswith('wall_') or n.endswith(('wall_torch', 'wall_sign', 'wall_banner', 'wall_head', 'wall_skull')) or p.get('face') == 'wall' or n.endswith('_button'):
                # 벽에 붙는 것: 벽 쪽(facing 반대) 칸
                if fc in FACE:
                    dx, dz = FACE[fc]
                    a = X[0] if dx > 0 else X[-1]
                    c = Z[0] if dz > 0 else Z[-1]
                    out[(a if dx else X[0], yy, c if dz else Z[0])] = s
                    continue
            out[(X[0], yy, Z[0])] = s
    # 문
    for (x, y, z), s, lintel in doors:
        n = name_of(s); p = props_of(s); fc = p.get('facing', 'south'); dx, dz = FACE[fc]
        X, Y, Z = list(range(f(x), f(x + 1))), list(range(f(y), f(y + 2))), list(range(f(z), f(z + 1)))
        thick = X if dx else Z
        outer = thick[-1] if (dx + dz) > 0 else thick[0]                 # 문 앞(바깥 = facing 쪽) 칸
        wide = Z if dx else X
        for i, w in enumerate(wide):
            for t in thick:
                a, c = (t, w) if dx else (w, t)
                for j, b_ in enumerate(Y):
                    if t != outer:
                        out.pop((a, b_, c), None)
                    elif j < 2:
                        q = dict(p); q['half'] = 'lower' if j == 0 else 'upper'
                        if len(wide) == 2:
                            q['hinge'] = 'left' if i == 0 else 'right'
                            if fc in ('south', 'west'):
                                q['hinge'] = 'right' if i == 0 else 'left'
                        out[(a, b_, c)] = with_props(n, q)
                    else:
                        if lintel and kind(name_of(lintel)) == 'full':
                            out[(a, b_, c)] = lintel
                        else:
                            out.pop((a, b_, c), None)
    # 침대: 머리 한 칸 + 그 앞 발 한 칸
    for (x, y, z), s in beds:
        p = props_of(s); fc = p.get('facing', 'north'); dx, dz = FACE[fc]
        n = name_of(s)
        fx, fz = x - dx, z - dz                                         # 원래 발 칸
        for cell in [(a, b_, c) for a in range(f(min(x, fx)), f(max(x, fx) + 1)) for b_ in range(f(y), f(y + 1)) for c in range(f(min(z, fz)), f(max(z, fz) + 1))]:
            if name_of(out.get(cell, 'air')) == n:
                out.pop(cell)
        hx = (f(x + 1) - 1) if dx > 0 else f(x)
        hz = (f(z + 1) - 1) if dz > 0 else f(z)
        q = dict(p); q['part'] = 'head'; out[(hx, f(y), hz)] = with_props(n, q)
        q = dict(p); q['part'] = 'foot'; out[(hx - dx, f(y), hz - dz)] = with_props(n, q)
    fix_lines(out)
    fix_ladders(out)
    bridge_diagonals(out)
    return out


def bridge_diagonals(out, rounds=4):
    """땅(y≤0)에 면으로 이어지지 않은 덩어리가 모서리로만 닿은 곳(병 모양 가마의 대각선 벽돌 등): 사이 빈칸 하나를 같은 재료로 메움."""
    import numpy as np
    from scipy import ndimage as nd
    for _ in range(rounds):
        ks = list(out); mn = [min(k[i] for k in ks) for i in range(3)]; mx = [max(k[i] for k in ks) for i in range(3)]
        a = np.zeros([mx[i] - mn[i] + 1 for i in range(3)], bool)
        for k in ks: a[tuple(k[i] - mn[i] for i in range(3))] = True
        lab, n = nd.label(a, nd.generate_binary_structure(3, 1))
        y0i = max(0, -mn[1])
        base = set(np.unique(lab[:, :y0i + 1, :])) - {0}
        if len(base) == n:
            return
        added = 0
        for c in range(1, n + 1):
            if c in base:
                continue
            for p in np.argwhere(lab == c):
                x, y, z = (int(p[i] + mn[i]) for i in range(3))
                s = out[(x, y, z)]
                if kind(name_of(s)) != 'full':
                    continue
                done = False
                for d1, d2 in (((1, 0, 0), (0, 1, 0)), ((1, 0, 0), (0, -1, 0)), ((-1, 0, 0), (0, 1, 0)), ((-1, 0, 0), (0, -1, 0)),
                               ((0, 0, 1), (0, 1, 0)), ((0, 0, 1), (0, -1, 0)), ((0, 0, -1), (0, 1, 0)), ((0, 0, -1), (0, -1, 0)),
                               ((1, 0, 0), (0, 0, 1)), ((1, 0, 0), (0, 0, -1)), ((-1, 0, 0), (0, 0, 1)), ((-1, 0, 0), (0, 0, -1))):
                    q = (x + d1[0] + d2[0], y + d1[1] + d2[1], z + d1[2] + d2[2])
                    if q not in out:
                        continue
                    qi = tuple(q[i] - mn[i] for i in range(3))
                    if lab[qi] == c:
                        continue
                    for mid in ((x + d1[0], y + d1[1], z + d1[2]), (x + d2[0], y + d2[1], z + d2[2])):
                        if mid not in out:
                            out[mid] = s; added += 1; done = True; break
                    if done:
                        break
                if done:
                    break
        if not added:
            return


def _solid(s):
    return s is not None and kind(name_of(s)) in ('full',)


def fix_lines(out):
    for pos, s in list(out.items()):
        n = name_of(s)
        if kind(n) != 'line':
            continue
        p = props_of(s)
        x, y, z = pos
        for d, (dx, dz) in FACE.items():
            if d not in p:
                continue
            nb = out.get((x + dx, y, z + dz))
            nn = name_of(nb) if nb else ''
            if n.endswith('_wall'):
                con = nb is not None and (nn.endswith('_wall') or _solid(nb) or nn.endswith('_fence_gate'))
                p[d] = 'low' if con else 'none'
            elif n.endswith('_fence'):
                con = nb is not None and (nn.endswith('_fence') or nn.endswith('_fence_gate') or _solid(nb)) and not (nn.endswith('_fence') and ('nether' in nn) != ('nether' in n))
                p[d] = 'true' if con else 'false'
            else:
                con = nb is not None and (kind(nn) == 'line' and (nn.endswith('_pane') or nn == 'iron_bars') or _solid(nb) or nn.endswith('_wall'))
                p[d] = 'true' if con else 'false'
        if n.endswith('_wall') and 'up' in p:
            ew = p.get('east') != 'none' and p.get('west') != 'none' and p.get('north') == 'none' and p.get('south') == 'none'
            ns = p.get('north') != 'none' and p.get('south') != 'none' and p.get('east') == 'none' and p.get('west') == 'none'
            p['up'] = 'false' if (ew or ns) and out.get((x, y + 1, z)) is None else 'true'
        out[pos] = with_props(n, p)


def fix_ladders(out):
    """사다리 뒤에 벽이 없으면 지움."""
    for pos, s in list(out.items()):
        if name_of(s) != 'ladder':
            continue
        fc = props_of(s).get('facing')
        if fc not in FACE:
            continue
        dx, dz = FACE[fc]
        if not _solid(out.get((pos[0] - dx, pos[1], pos[2] - dz))):
            out.pop(pos)
