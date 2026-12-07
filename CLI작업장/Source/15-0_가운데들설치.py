"""15-0 가운데 들 소재 설치(12/07 사용자 "옛 성 터 자리에 큰 구멍, 그루터기와 뼈 위치 바꿈, 기계는 맵 곳곳 9곳에 땅에 묻힌 느낌으로 설치").
자리: Editing/15-0/가운데들_자리2.json (가운데들_자리2.py). 설계도: review/claude/07-2_마을건축/central.py(규칙 적용 = pipe09.build).
자리마다:
 1. 판: 설계도 블록이 있는 열(땅 윗면·땅 위) + 2칸을 가운데 높이로 고르고, 둘레 6칸에 걸쳐 원래 땅과 이음. 재질은 그 자리 윗면 재질.
 2. 나무: 판 + 4칸 안에 닿는 나무는 줄기·가지(울타리)째 걷고 둘레 잎 4칸도 걷음. 판 위 풀·꽃 걷음.
 3. 설계도: 앞(+Z)이 가까운 길 쪽(자리 파일 R). 땅 위 칸은 블록 열 꼭대기+2까지 설계도대로(빈칸=공기), 땅 밑 칸은 블록·'cave_air'(파기)만.
 4. 기계(묻힘 n): 발 높이를 n칸 낮춰 몸통·다리 밑동이 땅에 묻히게. 서쪽 깨진 판 입구는 파 두고 바깥으로 내려가는 골(폭 5)을 냄.
    몸통 둘레 2–5칸은 흙 둔덕(1–2칸)으로 덮어 묻힌 느낌.
 5. 막기: 판 칸 옆 물·용암은 돌로, 판 공기 칸 위에 걸린 모래·자갈은 사암·돌로.
 6. 설치 기록은 남기지 않음(메뉴에 없는 설계도, 봉화탑과 같음).
실행: python -I -X utf8 CLI작업장/Source/15-0_가운데들설치.py [plan|write] [key...]"""
import sys, json, shutil, subprocess, collections, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
RV = WS.parent/'review/claude/07-2_마을건축'; sys.path[1:1] = [str(RV), str(RV.parent/'07-1_경유구조물')]
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'; ONLY = set(sys.argv[2:])
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
import designs09, pipe09
ENT = {e[1]: e for e in designs09.all_designs()}
SITES = json.load(open(WS/'Editing/15-0/가운데들_자리2.json', encoding='utf8'))
QA = WS/'QA/15-0'; BK = WS/'백업/15-0/가운데들_전/region'
CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
def turn_props(p, R):
    p = dict(p)
    for _ in range(R % 4):
        q = dict(p)
        for a in ('north', 'east', 'south', 'west'):
            if a in p: q[CW[a]] = p[a]
        if p.get('facing') in CW: q['facing'] = CW[p['facing']]
        if p.get('axis') in ('x', 'z'): q['axis'] = 'z' if p['axis'] == 'x' else 'x'
        if 'rotation' in p: q['rotation'] = str((int(p['rotation']) + 4) % 16)
        p = q
    return p
def rot(x, z, R): return [(x, z), (-z, x), (-x, -z), (z, -x)][R % 4]
def parse(s):
    s = s.replace('minecraft:', '')
    if '[' not in s: return s, {}
    n, p = s[:-1].split('[', 1)
    return n, dict(kv.split('=', 1) for kv in p.split(','))
CACHE = {}
def design(key, R):
    if (key, R) in CACHE: return CACHE[(key, R)]
    b, _ = pipe09.build(ENT[key])
    out = []
    for (x, y, z), s in b.b.items():
        if s is None: continue
        n, p = parse(s); dx, dz = rot(x, z, R)
        out.append((dx, y, dz, n, io.REG.get(n, **turn_props(p, R))))
    CACHE[(key, R)] = out; return out
NATN = ('grass_block', 'dirt', 'coarse_dirt', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'tuff', 'mud', 'moss_block', 'podzol', 'rooted_dirt', 'cobblestone',
        'mossy_cobblestone', 'clay', 'sand', 'red_sand', 'sandstone', 'red_sandstone', 'deepslate', 'calcite', 'packed_mud', 'snow_block', 'powder_snow', 'packed_ice', 'ice',
        'dripstone_block', 'pale_moss_block', 'mycelium', 'smooth_basalt', 'basalt', 'blackstone', 'magma_block', 'suspicious_sand', 'suspicious_gravel', 'dirt_path', 'farmland')
THINN = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'moss_carpet', 'wildflowers', 'dandelion', 'poppy', 'snow', 'sweet_berry_bush',
         'pink_petals', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'brown_mushroom', 'red_mushroom', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'allium',
         'blue_orchid', 'pale_moss_carpet', 'cactus', 'cactus_flower', 'pale_hanging_moss', 'vine', 'glow_lichen', 'sugar_cane', 'pitcher_plant', 'torchflower', 'open_eyeblossom', 'closed_eyeblossom')
for n_ in ('grass_block', 'dirt', 'stone', 'sand', 'sandstone', 'red_sandstone', 'snow_block', 'short_grass', 'snow', 'coarse_dirt', 'moss_block', 'cobblestone', 'cave_air', 'gravel'):
    io.REG.get(n_, snowy='false') if n_ == 'grass_block' else io.REG.get(n_, layers='1') if n_ == 'snow' else io.REG.get(n_)
def tables():
    nm = [n.split('[')[0].split(':')[-1] for n in io.REG.names]; f = lambda c: np.array([bool(c(n)) for n in nm])
    return dict(nm=nm, nat=f(lambda n: n in NATN or (n.endswith('terracotta') and 'glazed' not in n) or n.endswith('_ore')), air=f(lambda n: n in ('air', 'cave_air')),
                thin=f(lambda n: n in THINN or n.endswith(('tulip', '_sapling', '_flower'))),
                tree=f(lambda n: (n.endswith(('_log', '_wood', '_stem')) and 'stripped' not in n) or n in ('oak_fence', 'dark_oak_fence', 'spruce_fence', 'mangrove_roots', 'mushroom_stem', 'brown_mushroom_block', 'red_mushroom_block')),
                leaf=f(lambda n: n.endswith('_leaves') or n in ('vine', 'pale_hanging_moss', 'hanging_roots')),
                wet=f(lambda n: n in ('water', 'lava', 'bubble_column', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant')),
                fall=f(lambda n: n in ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel', 'concrete_powder') or n.endswith('concrete_powder')))
GRASS = io.REG.get('grass_block', snowy='false'); GRASS_S = io.REG.get('grass_block', snowy='true'); DIRT = io.REG.get('dirt'); STONE = io.REG.get('stone')
SAND = io.REG.get('sand'); SANDST = io.REG.get('sandstone'); RSANDST = io.REG.get('red_sandstone'); SNOWB = io.REG.get('snow_block'); SG = io.REG.get('short_grass')
SNOWL = io.REG.get('snow', layers='1'); CDIRT = io.REG.get('coarse_dirt'); MOSS = io.REG.get('moss_block'); COBB = io.REG.get('cobblestone'); CAVE = io.REG.get('cave_air')
rng = np.random.default_rng(1500)
per = []; regions = set()
for S_ in SITES:
    key = S_['key']; tag = key + (f"_{S_['번호']}" if S_.get('번호') else '')
    if ONLY and key not in ONLY and tag not in ONLY: continue
    R = S_['R']; cx, cz = S_['x'], S_['z']; sink = int(S_.get('묻힘', 0))
    cells = design(key, R)
    xs = [c[0] for c in cells]; zs = [c[2] for c in cells]
    M_ = 14
    x0, x1, z0, z1 = cx + min(xs) - M_, cx + max(xs) + M_, cz + min(zs) - M_, cz + max(zs) + M_
    V, (X0, Z0) = L.read_box(x0, z0, x1, z1); V0 = V.copy(); T_ = tables()
    SZ, SX = V.shape[1:]; ox, oz = cx - X0, cz - Z0
    nat = T_['nat']; S3 = nat[V]; G = (383 - np.argmax(S3[::-1], 0)).astype(int); G[~S3.any(0)] = 0
    # 판(설계도 블록 열)
    surf = np.zeros((SZ, SX), bool)
    for (dx, dy, dz, n, v) in cells:
        if dy >= -1 and n not in ('air', 'cave_air'): surf[oz + dz, ox + dx] = True
    pad = nd.binary_dilation(surf, iterations=2)
    if key == 'cen_machine':
        pad = nd.binary_dilation(surf, iterations=1)
    ph = int(np.median(G[pad])); dpad = nd.distance_transform_edt(~pad); w = np.clip(1 - dpad / 7.0, 0, 1)
    P = np.full((SZ, SX), ph, float)
    if key == 'cen_giant_bones':                                                               # 12/08 5차: 433칸 긴 몸이 골짜기에 누움 → 판 높이를 남북 줄마다 땅 따라 완만히(평평하게 깎지 않음)
        rows = np.array([np.median(G[i][pad[i]]) if pad[i].any() else np.nan for i in range(SZ)]); ok = ~np.isnan(rows)
        rows = np.interp(np.arange(SZ), np.nonzero(ok)[0], rows[ok]); rows = nd.gaussian_filter1d(rows, 18, mode='nearest')
        P = np.repeat(np.round(rows)[:, None], SX, 1)
    T = np.round(G * (1 - w) + P * w).astype(int); T[pad] = np.round(P[pad]).astype(int)
    # 기계 둔덕: 몸통 둘레 2–5칸 1–2칸 높임(다리·입구 골 뺌)
    door = None
    if key == 'cen_machine':
        rr = np.hypot(*np.mgrid[0:SZ, 0:SX] - np.array([oz, ox])[:, None, None])
        ddx, ddz = rot(-1, 0, R); door = (ddx, ddz)
        along = (np.mgrid[0:SX][None, :] - ox) * ddx + (np.mgrid[0:SZ][:, None] - oz) * ddz
        perp = np.abs((np.mgrid[0:SX][None, :] - ox) * ddz - (np.mgrid[0:SZ][:, None] - oz) * ddx)
        trench = (along >= 10) & (along <= 13 + 2 * sink + 2) & (perp <= 2)
        berm = (rr >= 12) & (rr <= 17) & ~trench
        add = np.round(np.clip(2.2 - (rr - 12) * 0.45, 0, 2) + 0.6 * np.sin(rr * 1.7 + np.arctan2(*np.mgrid[0:SZ, 0:SX] - np.array([oz, ox])[:, None, None]) * 3)).astype(int)
        T = np.where(berm, T + np.clip(add, 0, 2), T)
        tfloor = np.clip(ph - sink + ((along - 12) // 2).astype(int), ph - sink, ph)       # 골 바닥: 입구 발 높이-1에서 바깥으로 2칸마다 1칸
        T = np.where(trench, np.minimum(T, tfloor), T)
    footrow = np.round(P[:, ox]).astype(int) + 1 - sink; foot = ph + 1 - sink                                                                       # 설계도 y=0 이 놓이는 높이(배열 Y)
    # 나무 걷기
    zone = nd.binary_dilation(pad | (T != G), iterations=4)
    tm = T_['tree'][V] & (np.arange(384)[:, None, None] > G[None] - 1)
    lab, nl = nd.label(tm, structure=np.ones((3, 3, 3)))
    cutn = 0
    if nl:
        hit = np.unique(lab[:, zone][lab[:, zone] > 0])
        if len(hit):
            rm = np.isin(lab, hit); near = nd.binary_dilation(rm, structure=np.ones((3, 3, 3)), iterations=4)
            kill = rm | (near & T_['leaf'][V]); cutn = int(kill.sum()); V[kill] = io.AIR
    lv = T_['leaf'][V]; lv[:, ~pad] = False; V[lv] = io.AIR                                   # 판 위 남은 잎
    # 땅 고르기
    fill = cut = 0
    for i, j in zip(*np.nonzero((T != G) | pad)):
        g, t = int(G[i, j]), int(T[i, j]); col = V[:, i, j]; top = int(col[g]); tn = T_['nm'][top]
        if not nat[top]: continue
        snowy = T_['nm'][col[g + 1]] == 'snow'
        for y in range(g + 1, min(383, max(g, t) + 6)):
            if T_['thin'][col[y]]: col[y] = io.AIR
        if tn in ('grass_block', 'podzol', 'mycelium', 'moss_block', 'pale_moss_block'): newtop, sub, deep = GRASS if tn == 'grass_block' else top, DIRT, STONE
        elif tn in ('sand', 'suspicious_sand'): newtop, sub, deep = SAND, SAND, SANDST
        elif tn == 'red_sand': newtop, sub, deep = top, top, RSANDST
        elif tn in ('snow_block', 'powder_snow'): newtop, sub, deep = SNOWB, SNOWB, STONE
        elif tn in ('dirt', 'coarse_dirt', 'rooted_dirt', 'dirt_path'): newtop, sub, deep = top, DIRT, STONE
        else: newtop, sub, deep = top, top, top
        if t > g:
            for y in range(g, t + 1): col[y] = newtop if y == t else (sub if t - y <= 3 else deep)
            fill += t - g
        elif t < g:
            for y in range(g, t, -1): col[y] = io.AIR
            col[t] = newtop
            for y in range(t - 1, t - 4, -1):
                if nat[col[y]] and newtop == GRASS: col[y] = DIRT
            cut += g - t
        if snowy and T_['air'][col[t + 1]]: col[t + 1] = SNOWL; col[t] = GRASS_S if col[t] == GRASS else col[t]
        elif col[t] == GRASS and T_['air'][col[t + 1]] and not pad[i, j] and rng.random() < 0.2: col[t + 1] = SG
    # 기계 둔덕 윗면 섞기, 입구 골 바닥
    if key == 'cen_machine':
        for i, j in zip(*np.nonzero(berm & (T > G))):
            t = int(T[i, j]); V[t, i, j] = [GRASS, CDIRT, MOSS, GRASS][int(rng.integers(0, 4))] if V[t, i, j] in (GRASS, DIRT) else V[t, i, j]
        for i, j in zip(*np.nonzero(trench)):
            t = int(T[i, j]); V[t, i, j] = [CDIRT, COBB, CDIRT, GRASS][int(rng.integers(0, 4))]
            for y in range(t + 1, t + 6):
                if not T_['air'][V[y, i, j]]: V[y, i, j] = io.AIR
    # 설계도
    colmax = {}
    for (dx, dy, dz, n, v) in cells:
        if n not in ('air', 'cave_air') and dy >= 0: colmax[(dx, dz)] = max(colmax.get((dx, dz), -999), dy)
    placed = carved = 0; carvemask = np.zeros(V.shape, bool); designmask = np.zeros(V.shape, bool)
    for (dx, dy, dz, n, v) in cells:
        i, j = oz + dz, ox + dx; y = int(footrow[i]) + dy
        under = y <= T[i, j]                                                                   # 고른 땅 윗면 이하 = 땅 속
        if n in ('air', 'cave_air'):
            if under:
                if n == 'cave_air' or sink: V[y, i, j] = CAVE; carvemask[y, i, j] = True; carved += 1   # 땅 밑 파기(기계는 속 방 공기도)
            elif (dx, dz) in colmax and dy <= colmax[(dx, dz)] + 2: V[y, i, j] = io.AIR
            continue
        V[y, i, j] = v; designmask[y, i, j] = True; placed += 1
    if key == 'cen_machine':                                                                   # 깨진 판 입구(설계도에서 빈칸) 파기
        for a in range(-12, -9):
            for b_ in range(-2, 3):
                ddx, ddz = rot(a, b_, R)
                for y in range(foot, foot + 4):
                    if y <= T[oz + ddz, ox + ddx] + 1 and not designmask[y, oz + ddz, ox + ddx]: V[y, oz + ddz, ox + ddx] = CAVE; carvemask[y, oz + ddz, ox + ddx] = True
    # 막기: 판 공기 칸 옆 물·용암 → 돌, 공기 위 떨어지는 블록 → 사암/돌
    T_ = tables(); wetm = T_['wet'][V]; air3 = T_['air'][V]
    openm = carvemask | (air3 & (V != V0))
    sealed = 0
    nb = nd.binary_dilation(openm, structure=nd.generate_binary_structure(3, 1)) & wetm & ~designmask
    for y, i, j in zip(*np.nonzero(nb)): V[y, i, j] = STONE; sealed += 1
    fallen = 0
    fm = T_['fall'][V] & np.vstack([np.zeros((1,) + air3.shape[1:], bool), T_['air'][V][:-1]]) & ~designmask
    fm &= nd.binary_dilation((V != V0).any(0), iterations=2)[None]
    for y, i, j in zip(*np.nonzero(fm)):
        nmn = T_['nm'][V[y, i, j]]; V[y, i, j] = RSANDST if nmn == 'red_sand' else (SANDST if 'sand' in nmn else STONE); fallen += 1
    # 검사
    T_ = tables(); D = V != V0
    S3b = T_['nat'][V]; G2 = (383 - np.argmax(S3b[::-1], 0)).astype(int)
    dd = lambda Q: np.maximum.reduce([np.abs(Q - np.roll(Q, s_, a_)) for a_ in (0, 1) for s_ in (1, -1)])
    ring = (T != G) & ~pad
    if key == 'cen_machine': ring &= ~trench
    regs = sorted({f'r.{(X0 + j) >> 9}.{(Z0 + i) >> 9}.mca' for i, j in zip(*np.nonzero(D.any(0)))}); regions.update(regs)
    artold = ~(T_['nat'] | T_['air'] | T_['thin'] | T_['tree'] | T_['leaf'] | T_['wet'])[V0]
    rec = dict(자리=tag, x=cx, z=cz, 돌림=R, 묻힘=sink, 판Y=ph - 64, 발Y=foot - 64, 판열=int(pad.sum()), 바뀐열=int(D.any(0).sum()), 채움=fill, 깎음=cut, 설계도칸=placed, 판칸=carved,
               걷은나무칸=cutn, 물막음=sealed, 모래받침=fallen, 둘레3칸턱=int(((dd(G2) >= 3) & ring).sum()), 원래3칸턱=int(((dd(G) >= 3) & ring).sum()),
               기존인공칸변경=int((D & artold & ~designmask).sum()), 리전=regs, 확인tp=(f"/tp {cx} {int(G2[oz - 26, ox]) - 64 + 1} {cz - 26}" if key == 'cen_great_hole' else f"/tp {cx} {int(G2[oz, ox]) - 64 + 1} {cz}"))
    per.append(rec); print(json.dumps(rec, ensure_ascii=False), flush=True)
    if MODE == 'write':
        BK.mkdir(parents=True, exist_ok=True)
        for r in regs:
            if not (BK/r).exists(): shutil.copy2(L.AR/r, BK/r)
        L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
    del V, V0
out = dict(모드=MODE, 자리=per, 리전=sorted(regions))
QA.mkdir(parents=True, exist_ok=True)
json.dump(out, open(QA/f"가운데들설치{'' if MODE == 'write' else '_시험'}.json", 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('끝', MODE, len(per), '곳', sorted(regions))
