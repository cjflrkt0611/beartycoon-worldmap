"""틈 검사(11/19 사용자 "반블록 틈으로 밖에서 안이 보임").

- outside_reach(blocks, region): 바깥 공기에서 막히지 않은 칸을 따라 퍼져 region 칸에 닿는 목록.
- sub_solid(blocks): 블록을 2×2×2 작은 칸으로(반블록은 아래/위 절반, 계단은 아래 절반 + 오르막 쪽 위 1/4).
- leak_sub(blocks, region_blocks): 반 칸 해상도로 바깥에서 region 에 닿는 작은 칸.
- half_gaps(blocks): 건물 종류와 상관없이 쓰는 검사. 블록 단위로는 바깥과 막힌 '안쪽 공기'인데
  반 칸 단위로는 바깥과 통하는 칸 = 반블록·계단 사이 틈으로 밖에서 안이 보이는 자리. 반환: 그런 블록 칸 목록.
"""
from collections import deque


def outside_reach(blocks, region):
    xs = [p[0] for p in blocks]; ys = [p[1] for p in blocks]; zs = [p[2] for p in blocks]
    x0, x1, y0, y1, z0, z1 = min(xs) - 1, max(xs) + 1, min(ys) - 1, max(ys) + 1, min(zs) - 1, max(zs) + 1
    seen = set(); q = deque([(x0, y1, z0)])
    hit = []
    while q:
        c = q.popleft()
        if c in seen:
            continue
        x, y, z = c
        if not (x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1) or c in blocks:
            continue
        seen.add(c)
        if region is not None and c in region:
            hit.append(c)
        q.extend([(x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)])
    return hit if region is not None else seen


SKIP = ('_carpet', 'lantern', 'chain', 'torch', 'candle', 'flower', 'potted', 'rod', 'bush', 'grass', 'fern', 'vine',
        'banner', 'sign', 'button', 'campfire', 'rail', 'lever', 'tripwire', 'snow[', 'pressure_plate', 'ladder', 'cobweb', 'trapdoor')


def sub_solid(blocks):
    from kit2 import name_of
    out = set()
    for (x, y, z), s in blocks.items():
        nm = name_of(s)
        X, Y, Z = 2 * x, 2 * y, 2 * z
        if nm.endswith('_slab'):
            hy = [1] if 'type=top' in s else [0, 1] if 'type=double' in s else [0]
            cells = [(X + i, Y + j, Z + k) for i in (0, 1) for j in hy for k in (0, 1)]
        elif nm.endswith('_stairs'):
            top = 'half=top' in s
            base = 1 if top else 0
            cells = [(X + i, Y + base, Z + k) for i in (0, 1) for k in (0, 1)]
            f = s.split('facing=')[1].split(',')[0].split(']')[0]
            hy = 0 if top else 1
            sel = {'north': [(i, 0) for i in (0, 1)], 'south': [(i, 1) for i in (0, 1)],
                   'west': [(0, k) for k in (0, 1)], 'east': [(1, k) for k in (0, 1)]}[f]
            cells += [(X + i, Y + hy, Z + k) for (i, k) in sel]
        elif any(t in s for t in SKIP) or nm in ('snow', 'air', 'water', 'light'):
            continue
        else:
            cells = [(X + i, Y + j, Z + k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
        out.update(cells)
    return out


def leak_sub(blocks, region_blocks):
    solid = sub_solid(blocks)
    region = {(2 * x + i, 2 * y + j, 2 * z + k) for (x, y, z) in region_blocks for i in (0, 1) for j in (0, 1) for k in (0, 1)}
    region -= solid
    return outside_reach(solid, region)


def half_gaps(blocks):
    """블록 단위로 막힌 안쪽 공기인데 반 칸 단위로 바깥과 통하는 블록 칸."""
    from kit2 import name_of
    solid_blocks = {p for p, s in blocks.items() if not (any(t in s for t in SKIP) or name_of(s) in ('snow', 'air', 'water', 'light'))}
    out = outside_reach(solid_blocks, None)
    xs = [p[0] for p in solid_blocks]; ys = [p[1] for p in solid_blocks]; zs = [p[2] for p in solid_blocks]
    inner = {(x, y, z) for x in range(min(xs), max(xs) + 1) for y in range(min(ys), max(ys) + 1)
             for z in range(min(zs), max(zs) + 1) if (x, y, z) not in solid_blocks and (x, y, z) not in out}
    if not inner:
        return []
    hit = leak_sub(blocks, inner)
    return sorted({(h[0] // 2, h[1] // 2, h[2] // 2) for h in hit})


WOODS = ('oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'pale_oak', 'crimson', 'warped', 'bamboo')


def full_of(state):
    """반블록·계단 → 같은 재질의 꽉 찬 블록 이름."""
    from kit2 import name_of
    base = name_of(state).replace('_stairs', '').replace('_slab', '')
    if base in WOODS:
        return base + '_planks'
    if base.endswith('brick') or base.endswith('tile'):
        return base + 's'
    if base in ('quartz', 'purpur'):
        return base + '_block'
    if base == 'smooth_quartz':
        return 'smooth_quartz'
    return base


def repair_half_gaps(b, rounds=8):
    """반블록·계단 틈 보수(11/20 사용자 "막기만 했고 통일성 없음 → 지붕·박공 블록을 보고 자연스럽게").
    겉의 반블록·계단은 그대로 두고, 그 빈 반 칸 너머 '안쪽 빈칸'(다락·벽 속)을 같은 재질의 꽉 찬 블록으로 채운다.
    밖에서는 지붕·박공 두께로 보여 겉모양이 바뀌지 않는다. 그래도 남으면 마지막에만 예전 방식(겉 블록 바꿈).
    반환: (채운 수, 남은 틈 칸 수)."""
    from kit2 import name_of
    fixed = 0
    for rd in range(rounds):
        blocks = b.b
        solid_blocks = {p for p, s in blocks.items() if not (any(t in s for t in SKIP) or name_of(s) in ('snow', 'air', 'water', 'light'))}
        out = outside_reach(solid_blocks, None)
        xs = [p[0] for p in solid_blocks]; ys = [p[1] for p in solid_blocks]; zs = [p[2] for p in solid_blocks]
        inner = {(x, y, z) for x in range(min(xs), max(xs) + 1) for y in range(min(ys), max(ys) + 1)
                 for z in range(min(zs), max(zs) + 1) if (x, y, z) not in solid_blocks and (x, y, z) not in out}
        if not inner:
            return fixed, 0
        solid = sub_solid(blocks)
        R = set(outside_reach(solid, None))
        fill = {}
        for (x, y, z), s in blocks.items():
            nm = name_of(s)
            if not (nm.endswith('_slab') or nm.endswith('_stairs')):
                continue
            X, Y, Z = 2 * x, 2 * y, 2 * z
            for i in (0, 1):
                for j in (0, 1):
                    for k in (0, 1):
                        e = (X + i, Y + j, Z + k)
                        if e in solid or e not in R:
                            continue
                        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                            n = (e[0] + d[0], e[1] + d[1], e[2] + d[2])
                            nb = (n[0] // 2, n[1] // 2, n[2] // 2)
                            if nb in inner and n not in solid and nb != (x, y, z):
                                fill.setdefault(nb, full_of(s))
        if not fill:
            break
        for p, s in fill.items():
            b.b[p] = s
        fixed += len(fill)
    left = half_gaps(b.b)
    if left:
        fixed += _repair_replace(b)
    return fixed, len(half_gaps(b.b))


def _repair_replace(b, rounds=4):
    """(예비) 빈칸 채우기로 안 닫히는 틈만 겉 반블록·계단을 꽉 찬 블록으로."""
    from kit2 import name_of
    fixed = 0
    for _ in range(rounds):
        blocks = b.b
        solid_blocks = {p for p, s in blocks.items() if not (any(t in s for t in SKIP) or name_of(s) in ('snow', 'air', 'water', 'light'))}
        out = outside_reach(solid_blocks, None)
        xs = [p[0] for p in solid_blocks]; ys = [p[1] for p in solid_blocks]; zs = [p[2] for p in solid_blocks]
        inner = {(x, y, z) for x in range(min(xs), max(xs) + 1) for y in range(min(ys), max(ys) + 1)
                 for z in range(min(zs), max(zs) + 1) if (x, y, z) not in solid_blocks and (x, y, z) not in out}
        if not inner:
            return fixed, 0
        solid = sub_solid(blocks)
        R = set(outside_reach(solid, None))
        bad = set()
        for (x, y, z), s in blocks.items():
            nm = name_of(s)
            if not (nm.endswith('_slab') or nm.endswith('_stairs')):
                continue
            X, Y, Z = 2 * x, 2 * y, 2 * z
            for i in (0, 1):
                for j in (0, 1):
                    for k in (0, 1):
                        e = (X + i, Y + j, Z + k)
                        if e in solid or e not in R:
                            continue
                        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                            n = (e[0] + d[0], e[1] + d[1], e[2] + d[2])
                            if (n[0] // 2, n[1] // 2, n[2] // 2) in inner and n not in solid:
                                bad.add((x, y, z))
        if not bad:
            break
        for p in bad:
            b.b[p] = full_of(b.b[p])
        fixed += len(bad)
    return fixed
