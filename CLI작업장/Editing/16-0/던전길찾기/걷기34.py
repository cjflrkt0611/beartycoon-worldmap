r"""걷기 판정(읽기만): 블록 부피 V[y+64, z-Z0, x-X0] 위에서 사람 움직임을 거칠게 흉내 내 닿는 곳을 셈.
움직임: 옆 걸음, 한 칸 뛰어오름, 떨어짐(4칸 넘게 떨어지는데 물·가루눈·사다리로 받지 않으면 '다치는 낙하'로 막음),
사다리·물 위아래, 올림 거품 기둥은 위로만. 닫힌 철문·철 다락문은 벽, 나무문은 열고 지나감."""
import json, collections, numpy as np
def kinds(K):
    B = [k.split('[')[0].replace('minecraft:', '') for k in K]
    n = len(K); P = np.zeros(n, bool); WAT = np.zeros(n, bool); LAD = np.zeros(n, bool); SOFT = np.zeros(n, bool); UP = np.zeros(n, bool); TALL = np.zeros(n, bool)
    for i, (b, k) in enumerate(zip(B, K)):
        open_ = 'open=true' in k
        p = b in ('air', 'cave_air', 'void_air', 'water', 'bubble_column', 'powder_snow', 'snow', 'light', 'fire', 'soul_fire', 'scaffolding', 'cobweb') \
            or any(s in b for s in ('sign', 'banner', 'button', 'lever', 'torch', 'carpet', 'ladder', 'vine', 'rail', 'pressure_plate', 'flower', 'grass', 'fern', 'sapling', 'tripwire',
                                    'seagrass', 'kelp', 'coral_fan', 'roots', 'lichen', 'moss_carpet', 'sculk_vein', 'bush', 'dandelion', 'poppy', 'mushroom', 'dripleaf_stem', 'small_dripleaf', 'pale_hanging', 'spore', 'propagule', 'lily_pad', 'item_frame', 'painting'))
        if 'door' in b and 'iron' not in b: p = True                       # 나무문·나무 다락문: 손으로 엶
        if 'iron_door' in b or 'iron_trapdoor' in b: p = open_
        if b in ('hanging_roots', 'mangrove_roots'): p = b == 'hanging_roots'
        P[i] = p
        WAT[i] = b in ('water', 'bubble_column') or 'waterlogged=true' in k or b in ('seagrass', 'tall_seagrass', 'kelp', 'kelp_plant')
        LAD[i] = 'ladder' in b or b in ('vine', 'scaffolding', 'twisting_vines', 'weeping_vines', 'cave_vines', 'cave_vines_plant', 'twisting_vines_plant', 'weeping_vines_plant')
        SOFT[i] = WAT[i] or b in ('powder_snow', 'hay_block', 'slime_block', 'cobweb') or LAD[i]
        UP[i] = b == 'bubble_column' and 'drag=false' in k
        TALL[i] = any(s in b for s in ('fence', '_wall', 'iron_bars')) and 'sign' not in b and 'banner' not in b
    return P, WAT, LAD, SOFT, UP, TALL
def reach(V, K, X0, Z0, starts, box, maxfall=3, jumps=False):
    """starts: [(x,y,z)] 발 칸. box: (x0,x1,y0,y1,z0,z1). 돌려줌: 닿은 발 칸 집합, 막힌 다치는 낙하 목록"""
    P, WAT, LAD, SOFT, UP, TALL = kinds(K)
    x0, x1, y0, y1, z0, z1 = box
    def g(arr, x, y, z):
        if not (x0 <= x <= x1 and y0 - 1 <= y <= y1 + 2 and z0 <= z <= z1): return False if arr is not P else False
        return bool(arr[V[y + 64, z - Z0, x - X0]])
    def passable(x, y, z): return g(P, x, y, z)
    def body(x, y, z): return passable(x, y, z) and passable(x, y + 1, z)
    def supported(x, y, z):       # 그 칸에 머물 수 있음
        if g(WAT, x, y, z) or g(LAD, x, y, z): return True
        return not passable(x, y - 1, z)
    def settle(x, y, z):           # 떨어져서 머무는 칸, 떨어진 높이(받침 칸에서 초기화)
        h = 0
        while not supported(x, y, z):
            y -= 1; h += 1
            if y < y0: return None, h, False
        soft = g(SOFT, x, y, z) or g(WAT, x, y, z)
        return y, h, soft
    seen = set(); q = collections.deque(); bad = []
    for s in starts:
        y, h, soft = settle(*s)
        if y is not None: seen.add((s[0], y, s[2])); q.append((s[0], y, s[2]))
    while q:
        x, y, z = q.popleft(); cands = []
        inw = g(WAT, x, y, z) or g(LAD, x, y, z)
        upcol = g(UP, x, y, z) or g(UP, x, y - 1, z)
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            if body(nx, y, nz): cands.append((nx, y, nz, True))
            elif passable(x, y + 2, z) and body(nx, y + 1, nz) and not g(TALL, nx, y, nz): cands.append((nx, y + 1, nz, False))
            if jumps and not inw and body(nx, y, nz) and passable(nx, y + 2, nz) and passable(x, y + 2, z) and not supported(nx, y, nz):
                for k in (2, 3):                                   # 한두 칸 틈 뛰어넘기(같은 높이에 내려섬)
                    jx, jz = x + dx * k, z + dz * k
                    if body(jx, y, jz) and supported(jx, y, jz) and passable(jx, y + 2, jz): cands.append((jx, y, jz, False)); break
                    if not (body(jx, y, jz) and passable(jx, y + 2, jz)): break
        if (inw or upcol) and body(x, y + 1, z) and (g(WAT, x, y + 1, z) or g(LAD, x, y + 1, z) or g(WAT, x, y, z) or g(LAD, x, y, z)): cands.append((x, y + 1, z, False))
        if (g(WAT, x, y, z) or g(LAD, x, y, z)) and not g(UP, x, y, z) and passable(x, y - 1, z): cands.append((x, y - 1, z, True))
        for nx, ny, nz, fall in cands:
            if not (x0 <= nx <= x1 and y0 <= ny <= y1 and z0 <= nz <= z1): continue
            if fall:
                fy, h, soft = settle(nx, ny, nz)
                if fy is None: continue
                if h > maxfall and not soft: bad.append(((x, y, z), (nx, fy, nz), h)); continue
                ny = fy
            if (nx, ny, nz) not in seen: seen.add((nx, ny, nz)); q.append((nx, ny, nz))
    return seen, bad
