"""윗층 길: 사다리와 계단 섞기(11/21 사용자 "건물 내부 윗층으로 올라가는 길은 사다리와 계단을 적절히 섞어서 사용할 것").

건물 안(머리 위가 지붕으로 덮인) 사다리 줄을 바닥 높이 순으로 놓고, 짝수 번째(맨 아래 = 큰 오르막부터)는 자리가 있으면
곧은 계단으로 바꾸고 홀수 번째(다락·좁은 위층)는 사다리로 둔다. 계단 자리는:
- 아래층 바닥에서 시작해 한 칸 갈 때마다 한 칸 오르고, 마지막 칸 다음은 위층 바닥(설 수 있음)
- 계단과 머리 위 3칸은 비었거나 위층 바닥(잘라 냄)뿐, 문·창·사다리·가구를 건드리지 않음
- 계단 밑은 꽉 채움(위층 바닥 재질), 사다리 자리 위층 바닥 구멍은 같은 재질로 메움
반환: (계단으로 바꾼 수, 사다리로 둔 수)
"""
from entrycheck import passable, nm, D4

STAIR_OF = {'spruce_planks': 'spruce', 'oak_planks': 'oak', 'dark_oak_planks': 'dark_oak', 'birch_planks': 'birch',
            'jungle_planks': 'jungle', 'acacia_planks': 'acacia', 'mangrove_planks': 'mangrove', 'cherry_planks': 'cherry',
            'bamboo_planks': 'bamboo', 'crimson_planks': 'crimson', 'warped_planks': 'warped', 'stone_bricks': 'stone_brick',
            'cobblestone': 'cobblestone', 'bricks': 'brick', 'sandstone': 'sandstone', 'smooth_sandstone': 'smooth_sandstone',
            'cut_sandstone': 'sandstone', 'polished_andesite': 'polished_andesite', 'deepslate_tiles': 'deepslate_tile',
            'polished_deepslate': 'polished_deepslate', 'mud_bricks': 'mud_brick', 'tuff_bricks': 'tuff_brick',
            'polished_tuff': 'polished_tuff', 'red_sandstone': 'red_sandstone', 'polished_blackstone_bricks': 'polished_blackstone_brick'}


def _covered(B, x, y, z, up=24):
    return any((x, yy, z) in B and not passable(B[(x, yy, z)]) for yy in range(y + 2, y + up))


def _runs(B):
    from passcheck import ladders
    out = []
    for (x, z, f, run) in ladders(B):
        if len(run) >= 3 and _covered(B, x, run[-1], z):
            out.append((x, z, f, run))
    out.sort(key=lambda r: r[3][0])
    return out


def _free(B, p):
    v = B.get(p) or ''
    return passable(B.get(p)) and 'ladder' not in v and '_door' not in v


def _solid(B, p):
    v = B.get(p)
    return v is not None and not passable(v)


def try_stairs(B, x, z, f, run, reach_rad=9):
    yb, yt = run[0], run[-1]
    E = yt + 1                                   # 위층 발 높이
    H = E - yb
    if H < 3 or H > 9 or not _solid(B, (x, yb - 1, z)):
        return False
    floor_mat = None
    for dx, dz in D4.values():
        v = B.get((x + dx, yt, z + dz))
        if v and not passable(v):
            floor_mat = v; break
    if floor_mat is None:
        return False
    best = None
    for sx in range(x - reach_rad, x + reach_rad + 1):
        for sz in range(z - reach_rad, z + reach_rad + 1):
            for fname, (dx, dz) in D4.items():
                ok = True; cut = []
                # 들어서는 칸(c_-1)
                p0 = (sx - dx, yb, sz - dz)
                if not (_free(B, p0) and _free(B, (p0[0], yb + 1, p0[2])) and _solid(B, (p0[0], yb - 1, p0[2]))):
                    continue
                for i in range(H):
                    cx, cz = sx + dx * i, sz + dz * i
                    if (cx, cz) == (x, z) or not _solid(B, (cx, yb - 1, cz)) and i == 0:
                        ok = False; break
                    for yy in range(yb + i, yb + i + 4):
                        v = B.get((cx, yy, cz))
                        if v is None or (passable(v) and 'ladder' not in v and '_door' not in v and 'banner' not in v):
                            continue
                        if yy in (yt, yt - 1) and not passable(v) and 'glass' not in v and '_door' not in v:
                            cut.append((cx, yy, cz)); continue      # 위층 바닥(두께 1–2)을 잘라 머리 공간
                        ok = False; break
                    if not ok:
                        break
                    # 계단 옆 한 칸은 벽이거나 빈칸(바깥으로 새지 않게: 머리 위 덮임)
                    if not _covered(B, cx, yb + i, cz):
                        ok = False; break
                if not ok:
                    continue
                lx, lz = sx + dx * H, sz + dz * H                   # 위층 내려서는 칸
                if not (_free(B, (lx, E, lz)) and _free(B, (lx, E + 1, lz)) and _solid(B, (lx, E - 1, lz))):
                    continue
                if any(c[0] == lx and c[2] == lz for c in cut):
                    continue
                score = abs(sx - x) + abs(sz - z) + len(cut) * 0.1
                if best is None or score < best[0]:
                    best = (score, sx, sz, fname, dx, dz, cut)
    if best is None:
        return False
    _, sx, sz, fname, dx, dz, cut = best
    mat = STAIR_OF.get(nm(floor_mat), 'stone_brick')
    for c in cut:
        B.pop(c, None)
    for i in range(H):
        cx, cz = sx + dx * i, sz + dz * i
        B[(cx, yb + i, cz)] = f'{mat}_stairs[facing={fname},half=bottom,shape=straight,waterlogged=false]'
        for yy in range(yb, yb + i):
            if B.get((cx, yy, cz)) is None or passable(B.get((cx, yy, cz))):
                B[(cx, yy, cz)] = floor_mat
    # 사다리 걷고 위층 바닥 구멍 메움
    for y in run:
        B.pop((x, y, z), None)
    B[(x, yt, z)] = floor_mat
    return True


def _first_exit(B, x, z, run):
    """사다리 줄이 처음 지나는 위층 바닥 높이(옆 칸이 바닥이고 그 위 두 칸이 빈 곳). 없으면 꼭대기."""
    for y in run:
        if y < run[0] + 3:
            continue
        for dx, dz in D4.values():
            n = (x + dx, y, z + dz)
            if _solid(B, n) and _free(B, (n[0], y + 1, n[2])) and _free(B, (n[0], y + 2, n[2])):
                return y
    return run[-1]


def mix(b):
    B = b.b
    runs = _runs(B)
    made = kept = 0
    for i, (x, z, f, run) in enumerate(runs):
        yt = _first_exit(B, x, z, run)
        seg = [y for y in run if y <= yt]
        if i % 2 == 0 and try_stairs(B, x, z, f, seg):
            made += 1
        else:
            kept += 1
    return made, kept
