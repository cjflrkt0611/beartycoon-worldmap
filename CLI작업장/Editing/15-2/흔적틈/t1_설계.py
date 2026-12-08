"""15-2 ④ 땅 갈라진 틈 3곳 + ⑤ 작은 흔적 38곳 시안(세계 쓰기 0).
흔적 9종(창 무덤·돌무지·쓰러진 기둥·녹슨 투구·모닥불 자리·부서진 수레·무너진 벽·뼈 조각·묻힌 톱니), 하나 5–30칸, 간격 일부러 고르지 않게.
틈: 길이 40–60, 폭 3–6, 한쪽 끝은 걸어 내려가는 비탈, 깊은 끝에 지하 방(상자 없음, 랜턴 1).
'전'은 구역 칠(설계_<구역판>.npz)을 먼저 쓴 뒤의 지면을 기준으로 한다(쓰는 순서: 구역 칠 → 흔적·틈).
python -I -X utf8 t1_설계.py [판] [구역판] → plan_흔적틈_<판>.json, 자리_<판>.json, 수치_<판>.json"""
import sys, json, math, collections, zipfile, os
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(__file__).parent; ZO = OUT.parent / '구역칠'
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\검토2\5판')
import h_read as HR
VER = sys.argv[1] if len(sys.argv) > 1 else '1'; ZV = sys.argv[2] if len(sys.argv) > 2 else '7'
D = np.load(ZO / '판독.npz'); E = np.load(ZO / f'설계_{ZV}.npz')
OX, OZ = [int(v) for v in D['origin']]
KEYS = [str(k) for k in D['keys']]; NM = np.array([k.split('[')[0].split(':')[-1] for k in KEYS])
g, gid, up, wet, tree3, art = D['g'].astype(int), D['gid'], D['up'], D['wet'], D['tree3'], D['art']
H, W = g.shape
JAR = zipfile.ZipFile(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar'))
VALID = {p.split('/')[-1][:-5] for p in JAR.namelist() if p.startswith('assets/minecraft/blockstates/') and p.endswith('.json')} | {'air', 'cave_air'}
rng = np.random.default_rng(15204)
# 구역 칠 뒤 지면·위 블록 이름(설계)
gname = np.where(E['NG'] != '', E['NG'], NM[gid]); uname = np.where(E['NU'] != '', E['NU'], NM[up])
zone = E['zone_dec']
# ---------- 거리 지도
road = NM[gid] == 'dirt_path'
rd = nd.distance_transform_edt(~road); ad = nd.distance_transform_edt(~art); td = nd.distance_transform_edt(~tree3); wd = nd.distance_transform_edt(~wet)
gy, gx = np.gradient(nd.uniform_filter(g.astype(np.float32), 5)); slope = np.hypot(gx, gy)
ZZ, XX = np.mgrid[OZ:OZ + H, OX:OX + W]
hole = np.hypot(XX - 3230, ZZ - 2324) < 90
dense = nd.gaussian_filter(tree3.astype(np.float32), 14) > 0.05
# ---------- 상태 문자열
def F(n): return f'minecraft:{n}_fence[east=false,north=false,south=false,waterlogged=false,west=false]'
def ST(n, f, h='bottom'): return f'minecraft:{n}_stairs[facing={f},half={h},shape=straight,waterlogged=false]'
def SL(n): return f'minecraft:{n}_slab[type=bottom,waterlogged=false]'
def LOG(n, a): return f'minecraft:{n}[axis={a}]'
def B(n): return 'minecraft:' + n
TRAP = 'minecraft:spruce_trapdoor[facing=north,half=bottom,open=false,powered=false,waterlogged=false]'
LANT = 'minecraft:lantern[hanging=false,waterlogged=false]'
STONES = ['cobblestone', 'mossy_cobblestone', 'andesite', 'stone']
BRICKS = ['stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks']
def pick(a, p=None): return a[int(rng.choice(len(a), p=p))]
# ---------- 흔적 9종: {(dx,dy,dz): 상태}, dy 는 그 칸 지면 기준(0 = 지면 블록 바꿈)
def t_spear():
    c = {}
    mound = [(0, 0)] + [p for p in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1)] if rng.random() < 0.55]
    for dx, dz in mound: c[(dx, 0, dz)] = B(pick(['coarse_dirt', 'podzol', 'coarse_dirt']))
    for dx, dz in mound[:1 + int(rng.integers(0, 2))]: c[(dx, 1, dz)] = B('coarse_dirt')
    for _ in range(int(rng.integers(3, 6))):
        dx, dz = int(rng.integers(-2, 3)), int(rng.integers(-2, 3))
        base = 2 if (dx, 1, dz) in c else 1
        for k in range(int(rng.integers(1, 4))): c[(dx, base + k, dz)] = F(pick(['dark_oak', 'spruce']))
    dx, dz = int(rng.choice([-3, 3])), int(rng.integers(-2, 3))
    c[(dx, 1, dz)] = TRAP
    return c
def t_cairn():
    c = {}
    base = [(dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if not (abs(dx) == 1 and abs(dz) == 1 and rng.random() < 0.6)]
    for dx, dz in base: c[(dx, 1, dz)] = B(pick(STONES))
    l2 = [(0, 0)] + [p for p in [(1, 0), (0, 1), (-1, 0)] if rng.random() < 0.4]
    for dx, dz in l2: c[(dx, 2, dz)] = B(pick(STONES))
    top = 3
    if rng.random() < 0.6: c[(0, 3, 0)] = B(pick(STONES)); top = 4
    c[(0, top, 0)] = SL(pick(['cobblestone', 'stone', 'mossy_cobblestone']))
    for _ in range(int(rng.integers(1, 3))): c[(int(rng.choice([-3, 3, 2, -2])), 1, int(rng.integers(-3, 4)))] = B(pick(STONES))
    return c
def t_column():
    c = {}; ax = rng.random() < 0.5
    def P(u, v): return (u, v) if ax else (v, u)
    h = int(rng.integers(2, 4))
    for k in range(1, h + 1): x, z = P(0, 0); c[(x, k, z)] = B(pick(['stone_bricks', 'cracked_stone_bricks', 'chiseled_stone_bricks'], [0.5, 0.35, 0.15]))
    for u, v in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        if rng.random() < 0.6: x, z = P(u, v); c[(x, 1, z)] = SL('stone_brick')
    L = int(rng.integers(4, 8)); gap = int(rng.integers(2, L))
    for u in range(2, 2 + L):
        if u == 2 + gap: continue
        x, z = P(u, int(rng.integers(0, 2)) if u > 4 and rng.random() < 0.2 else 0); c[(x, 1, z)] = B(pick(BRICKS))
    return c
def t_helmet():
    if int(VER) >= 7:
        for _ in range(20):
            c = t_helmet6()
            if sum(1 for s in c.values() if not s.endswith(':air')) >= 8: return c
        return c
    if int(VER) >= 6: return t_helmet6()
    c = {}; R = rng.choice([1.6, 2.4])
    r = int(math.ceil(R))
    slit = (int(rng.choice([-r, r])), 0)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            for dy in range(0, r + 1):
                d = math.sqrt(dx * dx + dz * dz + (dy - 0.3) ** 2)
                if d <= R + 0.2:
                    if dy == 0: c[(dx, 0, dz)] = B('weathered_copper')
                    elif d > R - 1.0 or dy == r: c[(dx, dy, dz)] = B(pick(['oxidized_cut_copper', 'weathered_cut_copper', 'oxidized_copper'], [0.5, 0.3, 0.2]))
    if (slit[0], 1, slit[1]) in c: c[(slit[0], 1, slit[1])] = B('air')
    return c
def t_helmet6():
    """6판(검토 T6): 투구마다 크기·납작함·옆 기울기·묻힌 깊이·찌그러진 칸·볏이 다름"""
    c = {}; R = float(rng.uniform(1.5, 2.6)); sq = float(rng.uniform(0.7, 1.15)); tx, tz = rng.uniform(-0.35, 0.35, 2)
    sink = int(rng.integers(0, 2)); r = int(math.ceil(R)); dent = int(rng.integers(0, 4))
    Rb = float(rng.uniform(1.0, 2.6)); tx2, tz2 = rng.uniform(-0.8, 0.8, 2)
    for dx in range(-r - 1, r + 2):
        for dz in range(-r - 1, r + 2):
            for dy in range(0, r + 2):
                yy = dy + sink; ox, oz = dx - tx * yy, dz - tz * yy
                d = math.sqrt(ox * ox + oz * oz + ((yy - 0.3) / sq) ** 2)
                if d > R + 0.2: continue
                if dy == 0:
                    if int(VER) < 7 or (math.hypot(dx - tx2, dz - tz2) <= Rb and rng.random() < 0.8): c[(dx, 0, dz)] = B(pick(['weathered_copper', 'oxidized_copper', 'coarse_dirt'], [0.5, 0.3, 0.2]) if int(VER) >= 7 else 'weathered_copper')   # 7판(재검토 C4): 바닥 판 크기·자리·빠진 칸이 다름
                elif d > R - 1.0 or dy == r + 1 - sink: c[(dx, dy, dz)] = B(pick(['oxidized_cut_copper', 'weathered_cut_copper', 'oxidized_copper', 'exposed_copper'], [0.45, 0.3, 0.15, 0.1]))
    shell = [p for p in c if p[1] >= 1]
    for _ in range(dent):                                                                       # 찌그러져 빠진 칸
        if shell: p = shell[int(rng.integers(0, len(shell)))]; c[p] = B('air')
    if rng.random() < 0.5:                                                                      # 볏(한 줄)
        top = max(p[1] for p in c if not c[p].endswith(':air')); ax = rng.random() < 0.5
        for u in range(-int(rng.integers(0, 2)), int(rng.integers(1, 3))):
            c[(u, top + 1, 0) if ax else (0, top + 1, u)] = B('oxidized_copper')
    sx = int(rng.choice([-r, r])); sl_ = (sx, 1, 0) if rng.random() < 0.5 else (0, 1, sx)
    if sl_ in c: c[sl_] = B('air')
    return connect(c, B('oxidized_copper'))
def t_fire():
    if int(VER) >= 6: return t_fire6()
    c = {}
    for dx, dz in [(0, 0), (1, 0), (0, 1), (-1, 0), (0, -1), (1, 1)]:
        if rng.random() < 0.8: c[(dx, 0, dz)] = B('coarse_dirt')
    c[(0, 0, 0)] = B('coal_block')
    ax = pick(['x', 'z'])
    c[(1, 1, 0) if ax == 'z' else (0, 1, 1)] = LOG('dark_oak_log', ax)
    c[(-1, 1, 0) if rng.random() < 0.5 else (0, 1, -1)] = LOG('stripped_dark_oak_log', pick(['x', 'z']))
    for dx, dz in [(2, -1), (-2, 1), (1, -2), (-1, 2), (2, 2)]:
        if rng.random() < 0.45: c[(dx, 1, dz)] = B(pick(['cobblestone', 'mossy_cobblestone']))
    c[(int(rng.choice([3, -3])), 1, int(rng.integers(-1, 2)))] = SL('spruce')
    return c
def t_fire6():
    """6판(검토 T6): 재 자리 넓이·통나무 수·돌 둘레 고리 반지름·앉을 자리가 모닥불마다 다름"""
    c = {}; Rr = float(rng.uniform(1.0, 2.2))
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if math.hypot(dx, dz) <= Rr and rng.random() < 0.8: c[(dx, 0, dz)] = B(pick(['coarse_dirt', 'coarse_dirt', 'gravel', 'rooted_dirt']))
    c[(0, 0, 0)] = B('coal_block')
    if rng.random() < 0.5: c[(int(rng.choice([-1, 1])), 0, 0)] = B(pick(['coal_block', 'black_concrete_powder']))
    wood = pick(['dark_oak', 'spruce', 'oak'], [0.5, 0.3, 0.2])
    for _ in range(int(rng.integers(0, 3))):
        ax = pick(['x', 'z']); d = (int(rng.integers(-1, 2)), int(rng.integers(-1, 2)))
        c[(d[0], 1, d[1])] = LOG(pick([f'{wood}_log', f'stripped_{wood}_log']), ax)
    Rs = float(rng.uniform(2.0, 3.2)); n = int(rng.integers(3, 8)); a0 = float(rng.uniform(0, 2 * math.pi))
    for k in range(n):
        a_ = a0 + k * 2 * math.pi / n + rng.uniform(-0.3, 0.3)
        c[(int(round(Rs * math.cos(a_))), 1, int(round(Rs * math.sin(a_))))] = B(pick(['cobblestone', 'mossy_cobblestone', 'andesite']))
    for _ in range(int(rng.integers(0, 3))):
        a_ = rng.uniform(0, 2 * math.pi); r_ = Rs + 1.2
        c[(int(round(r_ * math.cos(a_))), 1, int(round(r_ * math.sin(a_))))] = SL(pick(['spruce', 'oak', 'cobblestone']))
    return c
def t_cart():
    """6판(검토 T6): 길이·폭·기울기·빠진 판·바퀴·짐이 수레마다 다름"""
    c = {}; ax = rng.random() < 0.5
    def P(u, v): return (u, v) if ax else (v, u)
    wood = pick(['spruce', 'dark_oak', 'oak'], [0.5, 0.3, 0.2])
    Lc, Wc = int(rng.integers(3, 5)), int(rng.integers(1, 3)); miss = []; tilt = rng.random() < 0.45    # 기울면 한쪽 판이 땅(dy 0)에 묻힘
    for u in range(Lc):
        for v in range(Wc):
            if rng.random() < 0.18 and (u, v) != (0, 0) and not miss: miss.append((u, v)); continue   # 빠진 판(하나까지)
            dy = 0 if (tilt and v == Wc - 1) else 1
            x, z = P(u, v); c[(x, dy, z)] = B(f'{wood}_planks') if rng.random() < 0.7 else SL(wood)
    for u in sorted({0, Lc - 1}):                                                         # 바퀴 자리(통나무), 하나는 빠지기도
        if u == 0 or rng.random() < 0.65:
            x, z = P(u, -1 if rng.random() < 0.5 else Wc); c[(x, 1, z)] = LOG(f'stripped_{wood}_log', 'z' if ax else 'x')
    for u in range(-1, -int(rng.integers(1, 4)), -1):                                     # 끌채 0–2칸
        x, z = P(u, int(rng.integers(0, Wc))); c[(x, 1, z)] = F(wood)
    if rng.random() < 0.6:
        x, z = P(int(rng.integers(0, Lc)), 0)
        if (x, 1, z) in c: c[(x, 2, z)] = B(pick(['hay_block[axis=y]', f'{wood}_planks', 'composter[level=0]'], [0.5, 0.3, 0.2]))
    return c
def t_wall():
    c = {}; ax = rng.random() < 0.5
    def P(u, v): return (u, v) if ax else (v, u)
    L = int(rng.integers(4, 8)); h = int(rng.integers(1, 3))
    for u in range(L):
        h = int(np.clip(h + rng.integers(-1, 2), 1, 3))
        for k in range(1, h + 1): x, z = P(u, 0); c[(x, k, z)] = B(pick(BRICKS + ['cobblestone'], [0.4, 0.25, 0.25, 0.1]))
        if rng.random() < 0.25: x, z = P(u, 0); c[(x, h + 1, z)] = SL(pick(['stone_brick', 'mossy_stone_brick']))
    for _ in range(int(rng.integers(2, 5))):
        x, z = P(int(rng.integers(0, L)), int(rng.choice([-1, 1, 2]))); c[(x, 1, z)] = B(pick(['cobblestone', 'mossy_cobblestone', 'cracked_stone_bricks']))
    return c
def t_bone():
    c = {}; ax = rng.random() < 0.5
    def P(u, v): return (u, v) if ax else (v, u)
    R = int(rng.integers(3, 7)); iend = int(rng.integers(7, 14)); sk = float(rng.uniform(-0.25, 0.25))     # 6판(검토 T6): 크기·부러진 끝·비틀림이 뼈마다 다름
    for i in range(0, iend):
        a = i / 12 * math.pi / 2
        u, y = int(round(R - R * math.cos(a))), int(round(R * math.sin(a))) + 1
        x, z = P(u, int(round(sk * y))); c[(x, y, z)] = 'minecraft:bone_block[axis=' + ('y' if i < 6 else ('x' if ax else 'z')) + ']'
    c[P(0, 0)[0], 0, P(0, 0)[1]] = 'minecraft:bone_block[axis=y]'
    for _ in range(int(rng.integers(1, 4))):                                                   # 흩어진 조각 1–3개
        u0, v0, n_ = int(rng.integers(-2, R - 1)), int(rng.choice([-3, -2, 2, 3])), int(rng.integers(1, 4))
        for u in range(n_):
            x, z = P(u0 + u, v0); c[(x, 1 if rng.random() < 0.8 else 0, z)] = 'minecraft:bone_block[axis=' + ('x' if ax else 'z') + ']'
    return connect(c, 'minecraft:bone_block[axis=y]')
def t_gear7():
    """7판(재검토): 톱니마다 크기·묻힌 깊이·두께·이 수·깨진 호가 다름"""
    c = {}; ax = rng.random() < 0.5
    def P(u, v): return (u, v) if ax else (v, u)
    R = float(rng.uniform(1.6, 3.4)); cy = float(rng.uniform(-0.8, 0.8)); thick = 2 if rng.random() < 0.35 else 1
    a0, a1 = (0, 180) if rng.random() < 0.5 else sorted(rng.uniform(-10, 190, 2).tolist())
    if a1 - a0 < 90: a0, a1 = 0, 180
    for u in range(-5, 6):
        for y in range(0, 6):
            d = math.hypot(u, y - cy); ang = math.degrees(math.atan2(y - cy, u))
            if abs(d - R) < 0.55 and (y == 0 or a0 <= ang <= a1) and rng.random() < 0.93:
                for v in range(thick):
                    if v and rng.random() < 0.4: continue
                    x, z = P(u, v); c[(x, y, z)] = B('weathered_copper') if y == 0 else B(pick(['oxidized_cut_copper', 'oxidized_copper', 'weathered_cut_copper'], [0.5, 0.35, 0.15]))
    for ang in rng.uniform(max(a0, 10), min(a1, 170), int(rng.integers(2, 6))):
        u, y = int(round((R + 1) * math.cos(math.radians(ang)))), int(round((R + 1) * math.sin(math.radians(ang)) + cy))
        if y >= 1: x, z = P(u, 0); c[(x, y, z)] = B('oxidized_copper')
    if cy + 0.5 >= 1 and rng.random() < 0.7: x, z = P(0, 0); c[(x, int(round(cy)) if cy >= 1 else 1, z)] = B('weathered_copper')
    return connect(c, B('oxidized_cut_copper'))
def t_gear():
    if int(VER) >= 7: return t_gear7()
    c = {}; ax = rng.random() < 0.5
    def P(u, v): return (u, v) if ax else (v, u)
    R = float(rng.choice([2.0, 3.0]))
    for u in range(-4, 5):
        for y in range(0, 5):
            d = math.hypot(u, y)
            if abs(d - R) < 0.55:
                x, z = P(u, 0); c[(x, y, z)] = B('weathered_copper') if y == 0 else B(pick(['oxidized_cut_copper', 'oxidized_copper']))
    for ang in (35, 90, 145):
        u, y = int(round((R + 1) * math.cos(math.radians(ang)))), int(round((R + 1) * math.sin(math.radians(ang))))
        x, z = P(u, 0); c[(x, y, z)] = B('oxidized_copper')
    x, z = P(0, 0); c[(x, 1, z)] = B('weathered_copper')
    return connect(c, B('oxidized_cut_copper'))
def connect(c, mat):
    """지면(dy<=0)이나 다른 칸과 6방향으로 이어지지 않은 칸 무리를 대각 이음 칸으로 잇는다"""
    for _ in range(20):
        S_ = {p for p, s in c.items() if not s.endswith(':air')}
        grounded = {p for p in S_ if p[1] <= 1}
        seen = set(grounded); st = list(grounded)
        while st:
            p = st.pop()
            for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                q = (p[0] + d[0], p[1] + d[1], p[2] + d[2])
                if q in S_ and q not in seen: seen.add(q); st.append(q)
        loose = S_ - seen
        if not loose: return c
        p = min(loose, key=lambda p: p[1])
        best = None
        if int(VER) >= 6:                                                                        # 6판: 가장 가까운 붙은 칸에서 한 축씩 걸어 다리를 놓음(세 축 대각에서 같은 칸만 되풀이하던 것 고침)
            pl = min(loose, key=lambda p: min(sum(abs(p[i] - q[i]) for i in range(3)) for q in seen) if seen else p[1])
            if not seen: c[(pl[0], pl[1] - 1, pl[2])] = mat; continue
            best = min(seen, key=lambda q: sum(abs(pl[i] - q[i]) for i in range(3))); cur = list(best)
            for a_ in (1, 0, 2):
                while cur[a_] != pl[a_] and sum(abs(cur[i] - pl[i]) for i in range(3)) > 1:
                    cur[a_] += 1 if pl[a_] > cur[a_] else -1; c[tuple(cur)] = mat
            continue
        for q in seen:
            if max(abs(p[0] - q[0]), abs(p[1] - q[1]), abs(p[2] - q[2])) == 1: best = q; break
        if best is None: c[(p[0], p[1] - 1, p[2])] = mat; continue
        c[(best[0], p[1], best[2]) if p[1] != best[1] else (p[0], p[1], best[2])] = mat
    return c
GEN = dict(창무덤=t_spear, 돌무지=t_cairn, 쓰러진기둥=t_column, 녹슨투구=t_helmet, 모닥불자리=t_fire, 부서진수레=t_cart, 무너진벽=t_wall, 뼈조각=t_bone, 묻힌톱니=t_gear)
QUOTA = {   # 구역: [(종류, 수)]
    '나': [('창무덤', 4), ('녹슨투구', 3), ('무너진벽', 3), ('모닥불자리', 2)],
    '가': [('뼈조각', 3), ('돌무지', 2), ('모닥불자리', 1), ('부서진수레', 1), ('쓰러진기둥', 1)],
    '다': [('묻힌톱니', 2), ('돌무지', 2), ('부서진수레', 1), ('쓰러진기둥', 1)],
    '들': [('돌무지', 3), ('쓰러진기둥', 3), ('부서진수레', 2), ('무너진벽', 2), ('모닥불자리', 2)],
}
# ---------- 틈 3곳(계획 자리 근처에서 맞는 곳을 찾음)
CRACK = [dict(이름='틈1 빈 굴', at=(1880, 2440), 방='빈굴'), dict(이름='틈2 영묘 쪽 굴', at=(2330, 2660), 방='영묘굴'), dict(이름='틈3 묻힌 기계', at=(1560, 2000) if int(VER) < 5 else (1700, 2110), 방='기계')]   # 구역 칠 8판에서 다가 남쪽으로 옮겨 감
ok_base = (~wet) & (rd > 10) & (ad > 35) & (td > 6) & (wd > 12) & ~hole & ~dense & (g > 60)
placed = []   # (x, z, 종류)
cells = {}    # (x,y,z) -> (후, 왜)
def gat(x, z): return int(g[z - OZ, x - OX])
def free_xz(x, z, r):
    if not (OX + r <= x < OX + W - r and OZ + r <= z < OZ + H - r): return False
    sl = (slice(z - OZ - r, z - OZ + r + 1), slice(x - OX - r, x - OX + r + 1))
    return ok_base[sl].all() and (g[sl].max() - g[sl].min() <= 1)
# 틈 먼저
crack_info = []
for cr in CRACK:
    best = None
    for _ in range(4000):
        x = int(cr['at'][0] + rng.integers(-120, 121)); z = int(cr['at'][1] + rng.integers(-120, 121))
        if not (OX + 60 <= x < OX + W - 60 and OZ + 60 <= z < OZ + H - 60): continue
        if int(VER) >= 5 and cr['방'] == '기계' and zone[z - OZ, x - OX] != '다': continue          # 5판: 묻힌 기계는 다(녹슨 기계 꽃들) 안에
        a = rng.uniform(0, math.pi)
        L = int(rng.integers(42, 61))
        dx, dz = math.cos(a), math.sin(a)
        pts = [(int(round(x + dx * (t - 0.5) * L)), int(round(z + dz * (t - 0.5) * L))) for t in np.linspace(0, 1, 30)]
        M_ = 14 if int(VER) >= 6 else 8                                                            # 6판: 비탈 벽·굽이로 넓어져 둘레 14칸 확인
        sl = [ok_base[pz - OZ - M_:pz - OZ + M_ + 1, px - OX - M_:px - OX + M_ + 1].all() for px, pz in pts]
        if not all(sl): continue
        gl = np.array([g[pz - OZ, px - OX] for px, pz in pts])
        if gl.max() - gl.min() > 6 or gl[:8].max() - gl[:8].min() > 2: continue                # 비탈 시작은 평평하게, 전체 높낮이 6칸 안
        d0 = math.hypot(x - cr['at'][0], z - cr['at'][1])
        if best is None or d0 < best[0]: best = (d0, x, z, a, L)
    if best is None: crack_info.append(dict(cr, 실패='자리 없음')); continue
    _, x, z, a, L = best
    crack_info.append(dict(cr, x=x, z=z, 각=round(math.degrees(a), 1), 길이=L))
# 흔적 자리: 구역별 후보에서 고르지 않은 간격(각 자리마다 최소 간격 75–160 무작위)
def zone_mask(zn):
    if zn == '들': return (zone == '') & (ZZ > 2150) & (ZZ < 2850) & (XX > 2250) & (XX < 3800)
    return zone == zn
mins = []
fz, fx = np.nonzero((zone_mask('들') & ok_base)[::3, ::3]); fallback = list(zip(fx * 3 + OX, fz * 3 + OZ)); rng.shuffle(fallback)   # 구역에 자리가 모자라면 들에
for zn, lst in QUOTA.items():
    zm = zone_mask(zn) & ok_base
    cz, cx = np.nonzero(zm[::3, ::3]); cand = list(zip(cx * 3 + OX, cz * 3 + OZ)); rng.shuffle(cand)
    if int(VER) >= 7: cand = [(x_ + int(rng.integers(0, 3)), z_ + int(rng.integers(0, 3))) for x_, z_ in cand]   # 7판(재검토): 3칸 격자 자국 없앰
    kinds = [k for k, n in lst for _ in range(n)]; rng.shuffle(kinds)
    for kd in kinds:
        got = False
        for (x, z) in cand + (fallback if zn != '들' else []):
            x, z = int(x), int(z)
            md = float(rng.uniform(75, 160))
            if any(math.hypot(x - px, z - pz) < md for px, pz, _ in placed): continue
            if any('x' in c and math.hypot(x - c['x'], z - c['z']) < 80 for c in crack_info): continue
            if not free_xz(x, z, 5): continue
            placed.append((x, z, kd)); mins.append(md); got = True; break
traces = []
for i, (x, z, kd) in enumerate(placed):
    c = GEN[kd]()
    rot = int(rng.integers(0, 4)); base = gat(x, z); colmin = {}
    for (dx, dy, dz), s in c.items():
        for _ in range(rot): dx, dz = -dz, dx
        if 'axis=x' in s or 'axis=z' in s:
            if rot % 2: s = s.replace('axis=x', 'axis=Q').replace('axis=z', 'axis=x').replace('axis=Q', 'axis=z')
        X, Z = x + dx, z + dz; Y = base + dy                                      # 한 흔적은 가운데 땅높이 하나에(모양이 갈라지지 않음)
        cells[(X, Y, Z)] = (s, f'흔적 {i + 1} {kd}')
        if not s.endswith(':air'): colmin[(X, Z)] = min(colmin.get((X, Z), 999), Y)
    for (X, Z), ym in colmin.items():                                             # 땅에 닿게 만든 칸(dy<=1)인데 땅이 낮으면 밑을 거친 흙으로 받침(아치 등 일부러 뜬 칸은 그대로)
        if ym > base + 1: continue
        for Y in range(gat(X, Z) + 1, ym): cells.setdefault((X, Y, Z), ('minecraft:coarse_dirt', f'흔적 {i + 1} {kd}'))
    traces.append(dict(번호=i + 1, 종류=kd, x=x, z=z, 땅=gat(x, z), 구역=str(zone[z - OZ, x - OX]) or '들', tp=f'/tp {x} {gat(x, z + 6) + 1} {z + 6}'))
# ---------- 틈 칸
def carve_crack(ci, seed):
    r2 = np.random.default_rng(seed)
    x, z, a, L = ci['x'], ci['z'], math.radians(ci['각']), ci['길이']
    dx, dz = math.cos(a), math.sin(a); px_, pz_ = -dz, dx
    S = np.arange(0, L + 1)
    wig = np.cumsum(r2.normal(0, 0.35, len(S))); wig -= np.linspace(wig[0], wig[-1], len(S))
    V6 = int(VER) >= 6
    if V6:                                                                                       # 6판(검토 T3): 3–5칸 굽이(한 번 또는 S자)
        sw = r2.uniform(3.5, 5) * np.sin(np.pi * S / L * r2.uniform(1.6, 2.4) + r2.uniform(0, 2 * np.pi)); sw -= np.linspace(sw[0], sw[-1], len(S)); wig = wig + sw
    cl = [(x + dx * (s - L / 2) + px_ * wig[k], z + dz * (s - L / 2) + pz_ * wig[k]) for k, s in enumerate(S)]
    wn = 1 + 0.35 * np.sin(S / 6.0 + r2.uniform(0, 6)) + r2.normal(0, 0.08, len(S))
    width = (2.5 + 3.0 * np.sin(np.pi * np.clip(S / L, 0, 1)) ** 0.7) * wn
    width[:6] = np.maximum(width[:6], 3.2)
    g_line = np.array([gat(int(round(p[0])), int(round(p[1]))) for p in cl])
    Dmax = int(r2.integers(10, 14))
    floor = np.array([int(g_line[k]) - min(Dmax, int(s * 0.8)) for k, s in enumerate(S)])        # 그 칸 땅 기준 깊이
    floor[2:] = np.minimum(floor[2:], g_line[2:] - 1)
    for _ in range(200):                                                                         # 이웃과 1칸 넘게 차이 나면 낮추기만(땅 위로 뜨지 않음)
        ch_ = False
        for k in range(1, len(floor)):
            if floor[k] > floor[k - 1] + 1: floor[k] = floor[k - 1] + 1; ch_ = True
            if floor[k - 1] > floor[k] + 1 and k - 1 > 0: floor[k - 1] = floor[k] + 1; ch_ = True
        if not ch_: break
    ex, ez = cl[-1]; fend = int(floor[-1])
    MG = 22 if V6 else 14
    x0, x1 = int(min(p[0] for p in cl)) - MG, int(max(p[0] for p in cl)) + MG; z0, z1 = int(min(p[1] for p in cl)) - MG, int(max(p[1] for p in cl)) + MG
    y0, y1 = fend - 6, int(g_line.max()) + 4
    A = HR.read_crop(x0, z0, x1, z1, y0, y1); K = HR.keys(); KN = np.array([k.split('[')[0].split(':')[-1] for k in K])
    carve = np.zeros(A.shape, bool); floorset = {}
    CLA = np.array(cl)
    SNf = nd.gaussian_filter(r2.normal(size=(z1 - z0 + 1, x1 - x0 + 1)), 2.0); SNf = np.clip(SNf / SNf.std() * 0.5, -1, 1)
    V7 = int(VER) >= 7
    if V7:                                                                                       # 7판(재검토 C1): 계단 높이·너비·기울기를 곳마다 다르게, 한쪽은 무너진 1:1 비탈
        N1 = nd.gaussian_filter(r2.normal(size=SNf.shape), 4.0); N1 = N1 / N1.std() * 1.3         # 돌출·홈(파장 약 15칸)
        N2 = nd.gaussian_filter(r2.normal(size=SNf.shape), 3.0); N2 = (N2 - N2.min()) / (N2.max() - N2.min() + 1e-9)   # 계단 높이 1–3
        N3 = nd.gaussian_filter(r2.normal(size=SNf.shape), 5.0); N3 = N3 / N3.std()                 # 가파른 쪽 기울기 흔들기
        gside = 1 if r2.random() < 0.5 else -1; ga = r2.uniform(0.1, 0.45); gb = ga + r2.uniform(0.3, 0.5)
        cap = {}; lint = {}; V8 = int(VER) >= 8
        N5 = nd.gaussian_filter(r2.normal(size=SNf.shape), 3.0); N5 = N5 / N5.std(); N6 = r2.uniform(0, 6.3, SNf.shape)   # 8판: 벽 돌 얼룩
        N4 = nd.gaussian_filter(r2.normal(size=SNf.shape), 3.0); N4 = (N4 - N4.min()) / (N4.max() - N4.min() + 1e-9)   # 7판: 턱 너비 1–2
        rx, ry, rz = r2.uniform(4, 6), r2.uniform(2.6, 3.2), r2.uniform(3, 4.5)                  # 7판: 방 크기를 먼저 뽑아 방 위는 넓히지 않음
        rcx, rcz = ex + dx * (rx - 1), ez + dz * (rx - 1)
    for k, (cx_, cz_) in enumerate(cl):
        w = width[k] / 2 + ((g_line[k] - floor[k]) / 2 + 1.5 if V6 else 0)                       # 6판(검토 T2·T4): 벽은 2칸 계단 비탈
        if V7: w = width[k] / 2 + (g_line[k] - floor[k]) + 2.5
        for ix in range(int(cx_ - w - 1), int(cx_ + w + 2)):
            for iz in range(int(cz_ - w - 1), int(cz_ + w + 2)):
                if (ix, iz) in floorset or math.hypot(ix - cx_, iz - cz_) > w: continue
                # 칸 바닥 = 가장 가까운 중심선 자리의 바닥(이웃 칸끼리 1칸 넘게 차이 나지 않음), 가장자리 +1은 비탈 시작 6칸 뒤부터
                dd = np.hypot(CLA[:, 0] - ix, CLA[:, 1] - iz); kk = int(np.argmin(dd))
                sp = (ix - x) * dx + (iz - z) * dz + L / 2                                          # 틈 축 따라 시작에서 거리
                if V8:                                                                                   # 8판(확인 검토 N1): 방 위는 입구 위 인방 1–3칸 뒤 1.6 기울기로 물러남, 방 바로 위는 지붕 3칸↑
                    uu8, vv8 = (ix - rcx) * dx + (iz - rcz) * dz, -(ix - rcx) * dz + (iz - rcz) * dx
                    fp8 = (uu8 / (rx + 1.5)) ** 2 + (vv8 / (rz + 1.5)) ** 2 <= 1; inr8 = (uu8 / rx) ** 2 + (vv8 / rz) ** 2 <= 1
                    fyl8 = fend + 5 + int(round(1.6 * max(0.0, uu8 + rx + 1.5) + 0.8 * N1[iz - z0, ix - x0]))
                    if inr8: fyl8 = max(fyl8, int(math.ceil(fend + 2 * ry)) + 3)
                if V7 and dd[kk] > width[kk] / 2:
                    uu, vv = (ix - rcx) * dx + (iz - rcz) * dz, -(ix - rcx) * dz + (iz - rcz) * dx
                    over_room = (uu / (rx + 1.5)) ** 2 + (vv / (rz + 1.5)) ** 2 <= 1                 # 7판(정할 것 1 권장안): 방 위(둘레 1.5칸)는 지붕 3칸 이상 남김
                    e = dd[kk] - width[kk] / 2; jz, jx = iz - z0, ix - x0
                    side = 1 if (ix - CLA[kk, 0]) * px_ + (iz - CLA[kk, 1]) * pz_ >= 0 else -1
                    gentle = side == gside and ga * L <= sp <= gb * L
                    slope = 1.0 if gentle else float(np.clip(2.1 + 0.6 * N3[jz, jx], 1.3, 3.0))
                    rise = max(0.0, slope * e + (0.5 if gentle else 1.0) * N1[jz, jx])
                    slope = 1.0 if gentle else float(np.clip(1.65 + 0.35 * N3[jz, jx], 1.25, 2.1))      # 7판: 이어진 기울기를 노이즈와 함께 반올림 → 계단 높이·너비가 저절로 고르지 않음
                    fy = int(floor[kk]) + int(round(max(0.0, slope * e + (0.8 if gentle else 1.2) * N1[jz, jx])))
                    if V8:
                        if gentle: fy = int(floor[kk]) + int(round(max(0.0, float(np.clip(1.0 + 0.25 * N3[jz, jx], 0.75, 1.3)) * e + 0.8 * N1[jz, jx])))
                        if fp8: fy = max(fy, fyl8)
                    elif over_room: fy = max(fy, int(math.ceil(fend + 2 * ry)) + 3)
                    if fy >= gat(ix, iz): continue
                    floorset[(ix, iz)] = fy; continue
                if V7 and sp > L - 2.5:                                                           # 방으로 들어가는 굴 입구(높이 3–5)
                    cap[(ix, iz)] = int(floor[kk]) + 3 + int(round(1 + SNf[iz - z0, ix - x0]))
                    if V8 and fyl8 < gat(ix, iz): lint[(ix, iz)] = max(fyl8, cap[(ix, iz)] + 1)
                if V6 and dd[kk] > width[kk] / 2:
                    fy = int(floor[kk]) + 2 * int(math.ceil(dd[kk] - width[kk] / 2 + 0.7 * SNf[iz - z0, ix - x0]))
                    if fy >= gat(ix, iz): continue
                    floorset[(ix, iz)] = fy; continue
                fy = int(floor[kk]) + (1 if kk > 6 and dd[kk] > width[kk] / 2 - 0.9 and r2.random() < 0.5 else 0)
                floorset[(ix, iz)] = fy
    if V7:                                                                                       # 7판(재검토 C2): 양쪽이 판 칸인 1칸 지느러미는 낮은 쪽 바닥으로 깎음
        for _ in range(3):
            add = {}
            for ix in range(x0 + 1, x1):
                for iz in range(z0 + 1, z1):
                    if (ix, iz) in floorset: continue
                    if V8:
                        if (((ix - rcx) * dx + (iz - rcz) * dz) / rx) ** 2 + ((-(ix - rcx) * dz + (iz - rcz) * dx) / rz) ** 2 <= 1: continue
                    elif (ix - x) * dx + (iz - z) * dz + L / 2 > L - 3.5: continue
                    nb = [floorset[q] for q in ((ix - 1, iz), (ix + 1, iz), (ix, iz - 1), (ix, iz + 1)) if q in floorset]
                    two = any(a1 in floorset and a2 in floorset for a1, a2 in (((ix - 1, iz), (ix + 1, iz)), ((ix, iz - 1), (ix, iz + 1))))
                    if two or len(nb) >= 3:                                                       # 양쪽이 판 칸이거나 네 이웃 중 셋이 판 칸
                        fy = sorted(nb)[-2] if len(nb) >= 2 else nb[0]
                        if fy < gat(ix, iz): add[(ix, iz)] = fy
            if not add: break
            floorset.update(add)
    for (ix, iz), fy in floorset.items():
        top_ = cap[(ix, iz)] if V7 and (ix, iz) in cap else gat(ix, iz) + 3
        carve[fy + 1 - y0:top_ + 1 - y0 if V7 and (ix, iz) in cap else top_ - y0, iz - z0, ix - x0] = True
        if V7 and (ix, iz) in lint: carve[lint[(ix, iz)] + 1 - y0:gat(ix, iz) + 3 - y0, iz - z0, ix - x0] = True   # 8판: 인방 위는 하늘로 열림
    # 깊은 끝 방(뒤틀린 타원체), 방향 = 틈 방향
    if not V7:
        rx, ry, rz = r2.uniform(4, 6), r2.uniform(2.6, 3.2), r2.uniform(3, 4.5)
        rcx, rcz = ex + dx * (rx - 1), ez + dz * (rx - 1)
    rcy = fend + ry - 0.2
    zz_, yy_, xx_ = np.mgrid[z0:z1 + 1, y0:y1 + 1, x0:x1 + 1].transpose(1, 0, 2, 3) if False else (None, None, None)
    Yg, Zg, Xg = np.mgrid[y0:y1 + 1, z0:z1 + 1, x0:x1 + 1]
    u = (Xg - rcx) * dx + (Zg - rcz) * dz; v = -(Xg - rcx) * dz + (Zg - rcz) * dx
    room = (u / rx) ** 2 + ((Yg - rcy) / ry) ** 2 + (v / rz) ** 2 <= 1.0
    room &= Yg > fend
    carve |= room
    extra = {}
    roomfloor = room & ~np.roll(room, 1, axis=0)       # 방 바닥 바로 위 칸
    fy_room = fend
    if ci['방'] == '영묘굴':
        # 방에서 영묘(2134,2722) 쪽으로 굴 14칸, 끝은 무너진 돌로 막힘
        tx, tz = 2134 - rcx, 2722 - rcz; n_ = math.hypot(tx, tz); tx, tz = tx / n_, tz / n_
        for s in range(0, 16):
            bx, bz = rcx + tx * (rx + s - 1), rcz + tz * (rx + s - 1)
            for o in (-1, 0, 1):
                ix, iz = int(round(bx - tz * o)), int(round(bz + tx * o))
                if x0 <= ix <= x1 and z0 <= iz <= z1:
                    for yy in range(fend + 1, fend + 4):
                        if s >= 13:
                            if yy <= fend + 3 - (s - 13): extra[(ix, yy, iz)] = B(pick(['cobblestone', 'mossy_cobblestone', 'gravel'], [0.45, 0.45, 0.1])) if yy == fend + 1 or s > 13 else B(pick(['cobblestone', 'mossy_cobblestone']))
                        else: carve[yy - y0, iz - z0, ix - x0] = True
    if V7:                                                                                       # 7판(재검토 C1④·C3): 벽 밑과 방 가장자리에 무너진 돌 무더기
        RUB = ['cobblestone', 'mossy_cobblestone', 'cobblestone', 'andesite', 'gravel']
        base_c = []
        for (ix, iz), fy in floorset.items():
            sp = (ix - x) * dx + (iz - z) * dz + L / 2
            if not (10 <= sp <= L - 6) or (ix, iz) in cap: continue
            if any(floorset.get((ix + a_, iz + b_), -999) >= fy + 2 for a_, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1))) and fy <= min(floorset.get((ix + a_, iz + b_), 999) for a_, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                base_c.append((ix, iz, fy))
        for _ in range((int(r2.integers(2, 4)) if V8 else int(r2.integers(1, 3))) if base_c else 0):
            cx2, cz2, cf = base_c[int(r2.integers(0, len(base_c)))]; n_ = int(r2.integers(4, 9)) if V8 else int(r2.integers(2, 7)); got = [(cx2, cz2)]
            while len(got) < n_:
                bx2, bz2 = got[int(r2.integers(0, len(got)))]; a_, b_ = [(1, 0), (-1, 0), (0, 1), (0, -1)][int(r2.integers(0, 4))]
                q_ = (bx2 + a_, bz2 + b_)
                if floorset.get(q_) == cf and q_ not in got: got.append(q_)
                elif r2.random() < 0.2: break
            for (gx2, gz2) in got: extra[(gx2, cf + 1, gz2)] = B(pick(RUB))
            if len(got) >= 4: extra[(cx2, cf + 2, cz2)] = B(pick(['cobblestone', 'mossy_cobblestone']))
        rf = np.argwhere(roomfloor & ~nd.binary_erosion(room.any(0), iterations=1)[None])          # 방 바닥 가장자리
        for _ in range(int(r2.integers(2, 4)) if len(rf) else 0):
            yy, zz, xx = rf[int(r2.integers(0, len(rf)))]; X, Y, Z = int(xx + x0), int(yy + y0), int(zz + z0)
            if yy == 0 or carve[yy - 1, zz, xx] or KN[A[yy - 1, zz, xx]] in ('air', 'cave_air', 'water', 'lava'): continue   # 밑이 빈 칸이면 두지 않음
            extra[(X, Y, Z)] = B(pick(RUB[:4]))
            if r2.random() < 0.5 and carve[yy + 1, zz, xx]: extra[(X, Y + 1, Z)] = B(pick(['cobblestone', 'mossy_cobblestone']))
    # 쓰기 목록
    out = {}
    KNc = KN[A]
    solid0 = ~np.isin(KNc, ['air', 'cave_air', 'water', 'lava', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'short_dry_grass', 'tall_dry_grass'])
    wat = np.isin(KNc, ['water', 'lava'])
    shell = nd.binary_dilation(carve, iterations=1) & ~carve
    res = dict(물닿음=int((shell & wat).sum() + (carve & wat).sum()), 굴뚫림_공기칸=int((shell & np.isin(KNc, ['air', 'cave_air']) & (Yg < np.array([[gat(min(max(ix, OX), OX + W - 1), min(max(iz, OZ), OZ + H - 1)) for ix in range(x0, x1 + 1)] for iz in range(z0, z1 + 1)])[None] - 1)).sum()))
    for yy, zz, xx in np.argwhere(carve):
        if solid0[yy, zz, xx] or KNc[yy, zz, xx] in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'short_dry_grass', 'tall_dry_grass'):
            out[(xx + x0, yy + y0, zz + z0)] = (B('air'), K[A[yy, zz, xx]])
    # 천장(방·굴) 위 모래·자갈 → 돌
    above = np.roll(carve, 1, axis=0) & ~carve           # 판 칸 바로 위(roll +1: [y] = carve[y-1])
    for yy, zz, xx in np.argwhere(above):
        if KNc[yy, zz, xx] in ('sand', 'gravel', 'red_sand', 'suspicious_sand', 'suspicious_gravel'):
            out[(xx + x0, yy + y0, zz + z0)] = (B('stone'), K[A[yy, zz, xx]])
    # 바닥이 빈칸이면 돌로 받침
    below = np.roll(carve, -1, axis=0) & ~carve          # 판 칸 바로 아래
    for yy, zz, xx in np.argwhere(below):
        if not solid0[yy, zz, xx]: out[(xx + x0, yy + y0, zz + z0)] = (B('stone'), K[A[yy, zz, xx]])
    # 테두리 거친 흙 조금(틈 둘레 1칸, 30%)
    rim = nd.binary_dilation(carve.any(0), iterations=1) & ~carve.any(0)
    if V6: rim[:] = False                                                                        # 6판(검토 T5): 테두리 거친 흙 점 없음
    for (ix, iz), fy in (floorset.items() if V6 else []):                                         # 6판: 땅 가까운 계단 위 맨흙은 잔디로
        if fy >= gat(ix, iz) - 4 and y0 <= fy <= y1 and KN[A[fy - y0, iz - z0, ix - x0]] == 'dirt': out[(ix, fy, iz)] = (B('grass_block[snowy=false]'), K[A[fy - y0, iz - z0, ix - x0]])
    for zz, xx in np.argwhere(rim):
        X, Z = xx + x0, zz + z0
        if r2.random() < 0.3 and OX <= X < OX + W and OZ <= Z < OZ + H and gname[Z - OZ, X - OX] == 'grass_block':
            Y = gat(X, Z); out[(X, Y, Z)] = (B('coarse_dirt'), K[A[Y - y0, zz, xx]])
            if KNc[Y + 1 - y0, zz, xx] not in ('air', 'cave_air'): out[(X, Y + 1, Z)] = (B('air'), K[A[Y + 1 - y0, zz, xx]])
    if V7 and V8:                                                                                 # 8판(확인 검토 C1): 드러난 벽 돌에 안산암·응회암 얼룩(가로 띠가 아니라 덩어리)
        for yy, zz, xx in np.argwhere(shell & (KNc == 'stone')):
            X, Y, Z = int(xx + x0), int(yy + y0), int(zz + z0)
            if (X, Y, Z) in out or Y >= gat(X, Z) - 1: continue
            pv = N5[zz, xx] + 0.5 * math.sin(0.8 * Y + 3 * N6[zz, xx])
            if pv > 0.75: out[(X, Y, Z)] = (B('andesite'), K[A[yy, zz, xx]])
            elif pv < -0.85: out[(X, Y, Z)] = (B('tuff'), K[A[yy, zz, xx]])
    for (X, Y, Z), s in extra.items(): out[(X, Y, Z)] = (s, K[A[Y - y0, Z - z0, X - x0]])
    # 방 안 내용과 랜턴
    lx, lz = int(round(rcx - dz * (rz - 1.5))), int(round(rcz + dx * (rz - 1.5)))
    def floor_at(X, Z):
        col = carve[:, Z - z0, X - x0]
        if not col.any(): return None
        return y0 + int(np.argmax(col)) - 1
    fl = floor_at(lx, lz)
    if fl is not None: out[(lx, fl + 1, lz)] = (LANT, K[A[fl + 1 - y0, lz - z0, lx - x0]])
    if ci['방'] == '기계':
        g_ = t_gear(); bx_, bz_ = int(round(rcx + dx * (rx - 2))), int(round(rcz + dz * (rx - 2)))
        fb = floor_at(bx_, bz_)
        if fb is not None:
            for (ddx, ddy, ddz), s in g_.items():
                X, Y, Z = bx_ + (ddz if abs(dx) > abs(dz) else ddx), fb + ddy, bz_ + (ddx if abs(dx) > abs(dz) else ddz)
                if x0 <= X <= x1 and z0 <= Z <= z1 and y0 <= Y <= y1 and carve[Y - y0, Z - z0, X - x0] or ddy == 0:
                    out[(X, Y, Z)] = (s if ddy > 0 else B('weathered_copper'), K[A[Y - y0, Z - z0, X - x0]])
    if ci['방'] == '빈굴':
        for _ in range(3):
            X, Z = int(round(rcx + r2.uniform(-2, 2))), int(round(rcz + r2.uniform(-2, 2)))
            f_ = floor_at(X, Z)
            if f_ is not None: out[(X, f_ + 1, Z)] = (pick(['minecraft:bone_block[axis=x]', 'minecraft:bone_block[axis=z]', B('cobblestone')]), K[A[f_ + 1 - y0, Z - z0, X - x0]])
    res.update(방중심=[round(rcx), round(rcy), round(rcz)], 비탈시작=[int(round(cl[0][0])), int(g_line[0]) + 1, int(round(cl[0][1]))], 바닥최저=int(floor.min()), 깊이최대=int(g_line.max() - floor.min()),
               랜턴=[lx, fl + 1 if fl is not None else None, lz], 파낸칸=int(carve.sum()))
    return out, res, (x0, y0, z0, carve)
crack_cells = {}; crack_masks = []
for k, ci in enumerate(crack_info):
    if '실패' in ci: continue
    out, res, mk = carve_crack(ci, 900 + k)
    ci.update(res); crack_masks.append(mk)
    for p, v in out.items(): crack_cells[p] = (v[0], v[1], ci['이름'])
# ---------- 흔적 칸의 '전' 읽기(흔적마다 작은 상자) + 위 식물 정리
plan = []; bad_names = collections.Counter(); tcount = collections.Counter()
for tr in traces:
    x, z = tr['x'], tr['z']
    mine = {p: v for p, v in cells.items() if abs(p[0] - x) <= 8 and abs(p[2] - z) <= 8 and v[1].startswith(f"흔적 {tr['번호']} ")}
    ys = [p[1] for p in mine]; y0, y1 = min(ys) - 1, max(ys) + 3
    A = HR.read_crop(x - 8, z - 8, x + 8, z + 8, y0, y1); K = HR.keys()
    def cur_state(X, Y, Z):
        s = K[A[Y - y0, Z - z + 8, X - x + 8]]
        # 구역 칠이 먼저 바꾸는 지면·위 칸이면 그 '후'를 전으로
        gz, gx_ = Z - OZ, X - OX
        if Y == g[gz, gx_] and E['NG'][gz, gx_] != '': s = 'minecraft:' + E['NG'][gz, gx_]
        if Y == g[gz, gx_] + 1 and E['NU'][gz, gx_] != '' and E['NU'][gz, gx_] != NM[up[gz, gx_]]: s = '*구역칠'
        return s
    cols = set()
    for (X, Y, Z), (s, why) in mine.items():
        nm_ = s.split('[')[0].split(':')[-1]
        if nm_ not in VALID: bad_names[nm_] += 1
        plan.append(dict(x=X, y=Y, z=Z, 전=cur_state(X, Y, Z), 후=s, 왜=why)); cols.add((X, Z)); tcount[tr['종류']] += 1
    # 지면을 바꾼 칸 위 식물, 놓은 블록 위 두 칸짜리 식물 윗부분 정리
    for (X, Z) in cols:
        gy_ = int(g[Z - OZ, X - OX])
        for Y in (gy_ + 1, gy_ + 2):
            if (X, Y, Z) in mine: continue
            s0 = K[A[Y - y0, Z - z + 8, X - x + 8]]; n0 = s0.split('[')[0].split(':')[-1]
            below_new = mine.get((X, Y - 1, Z))
            if n0 not in ('air', 'cave_air') and (below_new is not None or (X, gy_, Z) in mine):
                plan.append(dict(x=X, y=Y, z=Z, 전=cur_state(X, Y, Z), 후='minecraft:air', 왜=f"흔적 {tr['번호']} 위 식물 정리"))
for (X, Y, Z), (s, s0, why) in crack_cells.items():
    nm_ = s.split('[')[0].split(':')[-1]
    if nm_ not in VALID: bad_names[nm_] += 1
    if OX <= X < OX + W and OZ <= Z < OZ + H:
        if Y == g[Z - OZ, X - OX] and E['NG'][Z - OZ, X - OX] != '': s0 = 'minecraft:' + E['NG'][Z - OZ, X - OX]
        if Y == g[Z - OZ, X - OX] + 1 and E['NU'][Z - OZ, X - OX] != '' and E['NU'][Z - OZ, X - OX] != NM[up[Z - OZ, X - OX]]: s0 = '*구역칠'
    plan.append(dict(x=X, y=Y, z=Z, 전=s0, 후=s, 왜=why))
# 구역 칠 덮개를 이어받는 칸은 전 = 구역 칠의 '후' 상태 문자열(목록에서 찾음)
zp = {(c['x'], c['y'], c['z']): c['후'] for c in json.load(open(ZO / f'plan_구역칠_{ZV}.json', encoding='utf8'))['칸']}
for c in plan:
    if c['전'] == '*구역칠': c['전'] = zp.get((c['x'], c['y'], c['z']), '*')
    elif c['전'].startswith('minecraft:') and (c['x'], c['y'], c['z']) in zp and c['전'].split('[')[0] == zp[(c['x'], c['y'], c['z'])].split('[')[0]: c['전'] = zp[(c['x'], c['y'], c['z'])]
# 같은 칸 중복 제거(마지막 것)
uniq = {}
for c in plan: uniq[(c['x'], c['y'], c['z'])] = c
plan = list(uniq.values())
json.dump({'칸': plan}, open(OUT / f'plan_흔적틈_{VER}.json', 'w', encoding='utf8'), ensure_ascii=False, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
if int(VER) >= 6: json.dump({'칸': plan}, open(OUT / f'plan_흔적틈_{VER}_정리전.json', 'w', encoding='utf8'), ensure_ascii=False, default=lambda o: o.item() if hasattr(o, 'item') else str(o))   # t1b_마무리.py 가 이것에서 다시 만듦
nn = []
for i, (x, z, _) in enumerate(placed):
    d = [math.hypot(x - a, z - b) for j, (a, b, _) in enumerate(placed) if j != i]; nn.append(min(d))
res = dict(흔적수=len(traces), 종류별=dict(collections.Counter(t['종류'] for t in traces)), 구역별=dict(collections.Counter(t['구역'] for t in traces)),
           가장가까운이웃=dict(최소=round(min(nn)), 중앙=round(float(np.median(nn))), 최대=round(max(nn)), 변동계수=round(float(np.std(nn) / np.mean(nn)), 2)),
           칸수=len(plan), 흔적칸=sum(1 for c in plan if c['왜'].startswith('흔적')), 틈칸=sum(1 for c in plan if c['왜'].startswith('틈')), 모르는블록이름=dict(bad_names), 틈=crack_info)
json.dump(dict(흔적=traces, 틈=crack_info), open(OUT / f'자리_{VER}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
json.dump(res, open(OUT / f'수치_{VER}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
np.savez_compressed(OUT / f'틈_{VER}.npz', **{f'm{k}': m[3] for k, m in enumerate(crack_masks)}, origins=np.array([m[:3] for m in crack_masks]))
print(json.dumps(res, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, 'item') else str(o))[:2500])
