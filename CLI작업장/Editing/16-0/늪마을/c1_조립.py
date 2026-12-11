"""16-0 늪마을 조립(읽기만, 세계 쓰기 0): 집 8채(b1_집 스냅숏) + 장대 + 물 사다리 + 나루 + 널판 길 10줄 + 길 등 → 바꿀 칸 목록.
결과: 늪마을_칸.json {'칸': [{x,y,z,전,후,부분}], '집': [...], '널판길': [...], '문제': {...}}, 늪마을_새블록.pkl(그림·검사용).
- 전 = 판독_늪마을.npz(정본) 블록. 물 칸은 장대·사다리(물 잠김)로만 바꾼다(공기로 바꾸지 않음).
- 기존 인공 블록(짙은 참나무 덩이 2곳·참나무 1그루: 둘레 3칸, 길 턱 반블록·돌벽돌 계단: 둘레 1칸)과 흙길 칸에는 놓지 않는다."""
import sys, json, pickle, math, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import m0_공통 as M
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude\07-2_마을건축')
from kit2 import st, name_of  # noqa: E402
W = M.World()
WATER_DECK = 2*70+1                                   # 물 위 널판 윗면 70.5(물 윗면 67에서 3.5칸)
SLAB = st('spruce_slab', type='bottom', waterlogged=False); PLANK = 'spruce_planks'
POST = st('spruce_log', axis='y'); FOOT = 'mossy_cobblestone'; LPOST = st('dark_oak_log', axis='y')
LAN = st('lantern', hanging=False, waterlogged=False)
def FENCE(**c): return st('spruce_fence', east=c.get('east', False), north=c.get('north', False), south=c.get('south', False), west=c.get('west', False), waterlogged=False)
def LADDER(f, wl): return st('ladder', facing=f, waterlogged=wl)
# ---------------------------------------------------------------- 집 배치(세계): 몸체 북서 모서리, 바닥 블록 Y, 물 사다리(바깥 칸, 붙는 방향)
HOUSES = {1: dict(ax=1984, az=4177, F=76, land=True, ladder=None),
          2: dict(ax=2029, az=4115, F=72, ladder=((2033, 4113), 'north')),
          3: dict(ax=2056, az=4161, F=73, ladder=((2067, 4165), 'east')),
          4: dict(ax=2046, az=4206, F=72, ladder=((2055, 4209), 'east'), dock=True),
          5: dict(ax=2070, az=4235, F=71, ladder=((2075, 4233), 'north')),
          6: dict(ax=2010, az=4297, F=72, ladder=((2008, 4300), 'west')),
          7: dict(ax=1993, az=4332, F=73, ladder=((2002, 4337), 'east')),
          8: dict(ax=2101, az=4294, F=72, ladder=((2108, 4297), 'east'))}
NAMES = {1: '필사 공방(장로 집, 2층)', 2: '북쪽 물가 집', 3: '먼 물 위 집', 4: '나루 집', 5: '섬 북쪽 집', 6: '남쪽 물굽이 집', 7: '학원 쪽 물굽이 집', 8: '그물 창고'}
OUT = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
NEW = {}; PART = {}; PROB = collections.defaultdict(list)
def put(x, y, z, s, part, force=False):
    k = (x, y, z)
    if k in NEW and not force and NEW[k] != s and NEW[k] != 'air':
        PROB['겹침'].append((k, NEW[k], s, part)); return
    NEW[k] = s; PART[k] = part
# ---------------------------------------------------------------- 막을 곳
v = W.v
ids_big = [i for i, n in enumerate(W.names) if n in ('dark_oak_planks', 'dark_oak_wood', 'oak_log', 'oak_leaves')]
ids_small = [i for i, n in enumerate(W.names) if n in ('mud_brick_slab', 'stone_brick_stairs')]
ART3 = nd.binary_dilation(np.isin(v, ids_big).any(0), np.ones((7, 7), bool))
ART1 = nd.binary_dilation(np.isin(v, ids_small).any(0), np.ones((3, 3), bool))
PATH = (W.topname == 'dirt_path')
def blocked(x, z):
    i, j = z-W.Z0, x-W.X0
    return bool(ART3[i, j] or ART1[i, j] or PATH[i, j])
# ---------------------------------------------------------------- 집 놓기
houses = []; porch_rim = {}; house_box = {}
for hi in range(1, 9):
    d = pickle.load(open(HERE/'집스냅숏'/f'h{hi}.pkl', 'rb')); B = d['b']; meta = d['meta']; H = HOUSES[hi]
    ax, az, F = H['ax'], H['az'], H['F']
    xa, za, xb, zb = meta['box']
    house_box[hi] = (ax+xa, az+za, ax+xb, az+zb)
    for (x, y, z), s in B.items(): put(ax+x, F+1+y, az+z, s, f'집{hi}')
    rim = {(ax+x, az+z) for (x, z) in meta['rim']}; porch_rim[hi] = rim
    # 장대: 마루 바깥 상자 모서리 + 가장자리 3칸마다 + 몸체 모서리(땅 위 집은 몸체 둘레 3칸마다 이끼 낀 조약돌 받침)
    cols = set()
    for (x, z) in rim:
        lx, lz = x-ax, z-az
        on_x = lz in (za, zb); on_z = lx in (xa, xb)
        if (on_x and on_z) or (on_x and (lx-xa) % 3 == 0) or (on_z and (lz-za) % 3 == 0): cols.add((x, z))
    w, l = meta['w'], meta['l']
    piers = set()
    for x in range(w):
        for z in range(l):
            if (x in (0, w-1) and z in (0, l-1)) or (H.get('land') and (x in (0, w-1) or z in (0, l-1)) and (x+z) % 3 == 0):
                piers.add((ax+x, az+z))
    if H.get('ladder'): cols.add((H['ladder'][0][0]-OUT[H['ladder'][1]][0], H['ladder'][0][1]-OUT[H['ladder'][1]][1]))
    lens = []
    for (x, z) in sorted(cols | piers):
        g = W.ground(x, z)
        if g >= F-1: continue
        land = W.water(x, z) is None
        mat = 'mossy_cobblestone' if (x, z) in piers and H.get('land') else POST
        for y in range(g+1, F):
            put(x, y, z, FOOT if (y == g+1 and not land and mat == POST) else mat, f'집{hi} 장대')
        lens.append(F-1-g)
    # 물 사다리
    if H.get('ladder'):
        (lx_, lz_), f = H['ladder']
        y0 = W.ground(lx_, lz_)+1 if not H.get('dock') else 68
        for y in range(y0, F+1):
            wl = W.names[W.i(lx_, y, lz_)] == 'water'
            put(lx_, y, lz_, LADDER(f, wl), f'집{hi} 사다리')
        bx, bz = lx_-OUT[f][0], lz_-OUT[f][1]
        NEW.pop((bx, F+1, bz), None)                                     # 사다리 꼭대기에서 마루로 나갈 칸(울타리 걷음)
    if H.get('dock'):                                                     # 나루: 물 위 Y67 판자 + 모서리 기둥 + 등
        for x in range(2055, 2061):
            for z in range(4207, 4213):
                put(x, 67, z, PLANK, '나루')
        for (x, z) in ((2056, 4207), (2060, 4207), (2056, 4212), (2060, 4212), (2058, 4210)):
            for y in range(W.ground(x, z)+1, 67): put(x, y, z, POST, '나루 기둥')
        put(2060, 68, 4212, FENCE(), '나루'); put(2060, 69, 4212, LAN, '나루')
    houses.append(dict(번호=hi, 이름=NAMES[hi], 북서=[ax, az], 크기=f"{w}×{l}", 바닥Y=F, 지붕맨위Y=max(F+1+y for (x, y, z) in B),
                       장대=f"{min(lens) if lens else 0}–{max(lens) if lens else 0}", 마루=list(house_box[hi]), 물위=not H.get('land'),
                       블록=len(B), 제목=d['title']))
# ---------------------------------------------------------------- 널판 길
WALKS = [  # 이름, 점들(세계, 칸 가운데=.5 / 칸 경계=.0), 끝 (집 번호 or None=길)
    ('1 들머리 1(북쪽 곧은길) → 북쪽 물가 집', [(1910.5, 4138.0), (1950, 4146), (1990, 4138), (2012, 4127), (2022.5, 4119.0), (2026.5, 4119.0)], 2),
    ('2 들머리 2(북쪽 곧은길) → 필사 공방', [(1910.5, 4202.0), (1940, 4199), (1966, 4190), (1977.5, 4183.0), (1981.5, 4183.0)], 1),
    ('3 북쪽 물가 집 → 먼 물 위 집', [(2034.0, 4124.5), (2034.0, 4128.5), (2043, 4138), (2053, 4149), (2060.0, 4154.5), (2060.0, 4158.5)], 3),
    ('4 필사 공방 → 나루 집', [(1999.5, 4184.0), (2003.5, 4184.0), (2018, 4194), (2033, 4205), (2039.5, 4210.0), (2043.5, 4210.0)], 4),
    ('5 먼 물 위 집 → 나루 집', [(2062.0, 4171.5), (2062.0, 4175.5), (2058, 4188), (2050.0, 4200.5), (2050.0, 4204.5)], 4),
    ('6 나루 집 → 섬 북쪽 집', [(2049.0, 4216.5), (2049.0, 4220.5), (2058, 4229), (2064.5, 4238.0), (2068.5, 4238.0)], 5),
    ('7 섬 북쪽 집 → 섬 → 그물 창고', [(2075.0, 4244.5), (2075.0, 4248.5), (2079, 4258), (2087, 4272), (2093.5, 4290), (2094.5, 4298.0), (2098.5, 4298.0)], 8),
    ('8 섬 → 남쪽 물굽이 집', [(2081.5, 4262.0), (2066, 4276), (2050, 4286), (2033, 4295), (2023.5, 4301.0), (2019.5, 4301.0)], 6),
    ('9 남쪽 물굽이 집 → 학원 쪽 물굽이 집', [(2014.0, 4305.5), (2014.0, 4309.5), (2006, 4318), (1997.0, 4326.5), (1997.0, 4330.5)], 7),
    ('10 들머리 3(학원 쪽 길) ← 학원 쪽 물굽이 집', [(1990.5, 4338.0), (1986.5, 4338.0), (1960, 4343), (1925, 4340), (1890, 4334), (1862, 4326), (1850, 4319), (1846.5, 4318.0)], None),
]
deck = {}                                              # (x,z) -> (h, 길 번호, 역)
PROF = {}
winfo = []
def poly(pts, step=0.25):
    P = np.array(pts, float); L = []
    for k in range(len(P)-1):
        n = max(1, int(np.hypot(*(P[k+1]-P[k]))/step)); L += [P[k]+(P[k+1]-P[k])*t/n for t in range(n)]
    L.append(P[-1]); return np.array(L)
def cell_hmin(x, z):
    g = W.ground(x, z)
    return WATER_DECK if W.water(x, z) is not None else 2*g+3
for wi, (nm, pts, end) in enumerate(WALKS):
    L = poly(pts)
    n = len(L); keep = 12*4                                            # 끝 12칸은 곧게(문·마루에 바로 닿게)
    mid = L.copy()
    if n > 2*keep+8:
        mid = nd.gaussian_filter1d(L, 14, axis=0, mode='nearest')
        T_ = np.gradient(nd.gaussian_filter1d(L, 20, axis=0, mode='nearest'), axis=0); T_ /= np.hypot(T_[:, 0], T_[:, 1])[:, None]+1e-9
        Nn = np.stack([-T_[:, 1], T_[:, 0]], 1)
        wv = nd.gaussian_filter1d(np.random.default_rng(1700+wi).standard_normal(n), 40); wv /= wv.std()+1e-9
        ramp = np.clip(np.minimum(np.arange(n), n-1-np.arange(n))/keep-1, 0, 1)
        mid = mid+Nn*(1.8*wv*ramp)[:, None]
        wgt = np.clip(np.minimum(np.arange(n), n-1-np.arange(n))/keep, 0, 1)[:, None]
        L = L*(1-wgt)+mid*wgt
    T_ = np.gradient(L, axis=0); T_ /= np.hypot(T_[:, 0], T_[:, 1])[:, None]+1e-9
    Nn = np.stack([-T_[:, 1], T_[:, 0]], 1)
    arc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(L, axis=0).T))])
    cells = {}
    for k in range(n):
        for o in (-0.5, 0.0, 0.5):
            c = (int(math.floor(L[k, 0]+Nn[k, 0]*o)), int(math.floor(L[k, 1]+Nn[k, 1]*o)))
            s = int(round(arc[k]))
            if c not in cells or s < cells[c]: cells[c] = s
    # 집·마루 상자 안, 막을 곳은 뺌
    drop = []
    for c in list(cells):
        x, z = c
        if any(b[0] <= x <= b[2] and b[1] <= z <= b[3] for b in house_box.values()) or blocked(x, z) or (x, z) in porch_rim:
            drop.append(c); cells.pop(c)
    ns = max(cells.values())+1
    hmin = np.full(ns, -999)
    for (x, z), s in cells.items():
        hmin[s] = max(hmin[s], deck[(x, z)][0] if (x, z) in deck else cell_hmin(x, z))
    for s in range(ns):
        if hmin[s] == -999: hmin[s] = hmin[s-1] if s else 0
    fixed_end = 2*(HOUSES[end]['F']+1) if end else None
    starth = None
    if wi in (2, 3, 4, 5, 6, 8):                                       # 집에서 나가는 쪽 끝: 마루 높이
        src = {2: 2, 3: 1, 4: 3, 5: 4, 6: 5, 8: 6}[wi]; starth = 2*(HOUSES[src]['F']+1)
    if wi == 9: starth = 2*(HOUSES[7]['F']+1)
    Hh = hmin.copy()
    if starth: Hh[0] = max(Hh[0], starth)
    if fixed_end: Hh[-1] = max(Hh[-1], fixed_end)
    for s in range(1, ns): Hh[s] = max(Hh[s], Hh[s-1]-1)
    for s in range(ns-2, -1, -1): Hh[s] = max(Hh[s], Hh[s+1]-1)
    if starth and Hh[0] != starth: PROB['끝높이'].append((nm, '시작', int(Hh[0]), starth))
    if fixed_end and Hh[-1] != fixed_end: PROB['끝높이'].append((nm, '끝', int(Hh[-1]), fixed_end))
    over = 0
    for (x, z), s in cells.items():
        if (x, z) in deck:
            if deck[(x, z)][0] != Hh[s]: PROB['길겹침높이'].append(((x, z), deck[(x, z)][0], int(Hh[s])))
            continue
        deck[(x, z)] = (int(Hh[s]), wi, s)
        over += W.water(x, z) is not None
    PROF[nm] = dict(hmin=[int(v) for v in hmin], H=[int(v) for v in Hh])
    winfo.append(dict(이름=nm, 칸=len(cells), 물위칸=over, 높이=[float(Hh.min())/2, float(Hh.max())/2], 길이=ns, 뺀칸=len(drop)))
# 옆 칸 높이차 2(반 칸 둘) 이상이면 낮은 칸을 올림(굽은 곳)
for _ in range(20):
    ch = 0
    for (x, z), (h, wi, s) in list(deck.items()):
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x+dx, z+dz)
            if q in deck and deck[q][0] < h-1:
                deck[q] = (h-1, deck[q][1], deck[q][2]); ch += 1
    if not ch: break
# 널판 블록·받침 기둥·머리 칸
def clear_plant(x, y, z, part):
    n = W.name(x, y, z); k = W.at(x, y, z)
    if n in M.SOFT or n.endswith('_sapling'):
        if (x, y, z) not in NEW: put(x, y, z, 'air', part)
        if 'half=lower' in k and M.nm(W.at(x, y+1, z)) == n and (x, y+1, z) not in NEW: put(x, y+1, z, 'air', part)
        if 'half=upper' in k and M.nm(W.at(x, y-1, z)) == n and (x, y-1, z) not in NEW: put(x, y-1, z, 'air', part)
for (x, z), (h, wi, s) in deck.items():
    Y = (h-1)//2 if h % 2 else h//2-1
    put(x, Y, z, SLAB if h % 2 else PLANK, f'널판길{wi+1}')
    k = W.at(x, Y, z)
    if 'half=lower' in k: clear_plant(x, Y+1, z, f'널판길{wi+1}')
    if 'half=upper' in k: clear_plant(x, Y-1, z, f'널판길{wi+1}')
    for y in (Y+1, Y+2):
        n = W.name(x, y, z)
        if n in M.SOFT: clear_plant(x, y, z, f'널판길{wi+1}')
        elif n not in ('air', 'water') and (x, y, z) not in NEW: PROB['머리칸막힘'].append(((x, y, z), n))
    g = W.ground(x, z)
    if Y-1 > g and s % 4 == 0:
        for y in range(g+1, Y):
            n = W.name(x, y, z)
            if n not in ('air', 'water', 'lily_pad') and n not in M.SOFT: PROB['기둥막힘'].append(((x, y, z), n)); break
            put(x, y, z, POST, f'널판길{wi+1} 기둥')
            if 'half=lower' in W.at(x, y, z): clear_plant(x, y+1, z, f'널판길{wi+1}')
# 길 등: 12–16칸 간격(흔들림), 길 바깥 옆 칸에 짙은 참나무 기둥 + 울타리 + 등
lamps = 0
for wi in range(len(WALKS)):
    cs = [(c, v_) for c, v_ in deck.items() if v_[1] == wi]
    if not cs: continue
    ns = max(v_[2] for _, v_ in cs)+1
    rng = np.random.default_rng(300+wi); s = int(rng.integers(5, 9)); side = 1
    while s < ns-3:
        row = [c for c, v_ in cs if v_[2] == s]
        if row:
            cx = np.mean([c[0] for c in row]); cz = np.mean([c[1] for c in row])
            nxt = [c for c, v_ in cs if v_[2] == min(ns-1, s+2)] or row
            tx, tz = np.mean([c[0] for c in nxt])-cx, np.mean([c[1] for c in nxt])-cz
            nx, nz = -tz, tx; nl = math.hypot(nx, nz) or 1; nx, nz = nx/nl*side, nz/nl*side
            for r_ in (1.6, 2.2, 2.8):
                lx, lz = int(math.floor(cx+0.5+nx*r_)), int(math.floor(cz+0.5+nz*r_))
                if (lx, lz) in deck or blocked(lx, lz) or any(b[0]-1 <= lx <= b[2]+1 and b[1]-1 <= lz <= b[3]+1 for b in house_box.values()): continue
                h = deck[row[0]][0]; Yd = (h-1)//2 if h % 2 else h//2-1
                g = W.ground(lx, lz)
                if g+1 > Yd+1: break
                ok = all(W.name(lx, y, lz) in ('air', 'water', 'lily_pad') or W.name(lx, y, lz) in M.SOFT for y in range(g+1, Yd+3))
                if not ok: break
                for y in range(g+1, Yd+1): put(lx, y, lz, LPOST, f'널판길{wi+1} 등')
                top = max(Yd, g)
                if top == g: put(lx, g+1, lz, FENCE(), f'널판길{wi+1} 등'); put(lx, g+2, lz, LAN, f'널판길{wi+1} 등')
                else: put(lx, top+1, lz, FENCE(), f'널판길{wi+1} 등'); put(lx, top+2, lz, LAN, f'널판길{wi+1} 등')
                if 'half=lower' in W.at(lx, g+1, lz): clear_plant(lx, g+2, lz, '등')
                lamps += 1; side = -side; break
        s += int(rng.integers(12, 17))
# 널판 길이 닿는 마루 가장자리 울타리 걷기
for hi, rim in porch_rim.items():
    F = HOUSES[hi]['F']
    for (x, z) in rim:
        if any((x+dx, z+dz) in deck for dx in (-1, 0, 1) for dz in (-1, 0, 1) if abs(dx)+abs(dz) == 1):
            if M.nm(NEW.get((x, F+1, z), '')) == 'spruce_fence' or M.nm(NEW.get((x, F+1, z), '')).endswith('_fence'):
                NEW.pop((x, F+1, z)); PART.pop((x, F+1, z), None)
# 울타리 이음 다시 계산(새 블록 + 정본 꽉 찬 블록)
FULLN = lambda s: s is not None and M.nm(s) not in ('air', 'water', 'lantern', 'ladder', 'cobweb', 'moss_carpet') and not M.nm(s).endswith(
    ('_slab', '_stairs', '_fence', '_door', '_trapdoor', '_carpet', 'glass_pane', 'candle', '_pressure_plate', 'potted_fern')) and M.nm(s) not in M.SOFT
for (x, y, z), s in list(NEW.items()):
    n = M.nm(s)
    if not n.endswith('_fence'): continue
    c = {}
    for d, (dx, dz) in OUT.items():
        q = (x+dx, y, z+dz); t = NEW.get(q)
        if t is None:
            t = W.at(*q) if (W.X0 <= q[0] <= W.X1 and W.Z0 <= q[2] <= W.Z1) else None
        c[d] = bool(t) and (M.nm(t).endswith('_fence') or FULLN(t))
    NEW[(x, y, z)] = st(n, waterlogged=False, **c)
# ---------------------------------------------------------------- 칸 목록(전 = 정본)
cells = []
for (x, y, z), s in sorted(NEW.items()):
    pre = W.at(x, y, z)
    if pre == s: continue
    cells.append(dict(x=x, y=y, z=z, 전=pre, 후=s, 부분=PART.get((x, y, z), '?')))
pickle.dump(dict(NEW=NEW, PART=PART, deck=deck, house_box=house_box, porch_rim=porch_rim, HOUSES=HOUSES), open(HERE/'늪마을_새블록.pkl', 'wb'))
json.dump(dict(칸=cells, 집=houses, 널판길=winfo, 길등=lamps, 문제={k: v[:30] for k, v in PROB.items()}, 문제수={k: len(v) for k, v in PROB.items()}),
          open(HERE/'늪마을_칸.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0, default=str)
json.dump(PROF, open(HERE/'_높이단면.json', 'w', encoding='utf8'), ensure_ascii=False)
print('칸', len(cells), '길등', lamps, '문제', {k: len(v) for k, v in PROB.items()})
for h in houses: print(h)
for w_ in winfo: print(w_)
for k, v in PROB.items(): print(k, v[:8])
