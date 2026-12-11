"""16-0 늪 개선 보정2(13-2): 지느러미 남쪽 뭍 흙벽(x1320–1323, z4451–4471, 폭 1–2칸, 윗면 Y75)을 낮춰 서쪽 마른 도랑(Y63–65)과
동쪽 땅(Y67–71) 사이를 굽은 비탈로 잇는다(세계 쓰기 0). k7_보정.py 의 흙벽 방법을 그대로 쓰되 바닥 높이 Y65, 손댈 곳 벽에서 6칸.
python -I -X utf8 k12_보정2.py → 늪보정2_칸.json, 늪보정2_수치.json"""
import sys, json, collections, itertools
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
HERE = Path(__file__).resolve().parent
AIR = io.AIR
GRASS = io.REG.get('minecraft:grass_block', snowy='false'); MUD = io.REG.get('minecraft:mud')
WATER = io.REG.get('minecraft:water', level='0')
ROOT = {w: io.REG.get('minecraft:mangrove_roots', waterlogged=w) for w in ('true', 'false')}
K = {}
def luts():
    n0 = len(io.REG.names)
    if K.get('n') == n0: return K
    N = io.REG.names
    K['A'] = np.array([n in ('air', 'cave_air') for n in N]); K['WAT'] = np.array([n == 'water' for n in N])
    K['WL'] = np.array([io.REG.props[i].get('waterlogged') == 'true' for i in range(n0)])
    K['LF'] = np.array([n.endswith('_leaves') for n in N])
    K['LOG'] = np.array([n.endswith(('_log', '_wood', '_fence')) or n in ('mangrove_roots', 'muddy_mangrove_roots') for n in N])
    K['ROOT'] = np.array([n == 'mangrove_roots' for n in N])
    K['PLANT'] = np.array([n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'moss_carpet', 'firefly_bush', 'bush', 'blue_orchid', 'lily_pad', 'vine', 'dandelion',
                                 'poppy', 'leaf_litter', 'pink_petals', 'wildflowers', 'sugar_cane', 'brown_mushroom', 'red_mushroom', 'dead_bush', 'glow_lichen',
                                 'short_dry_grass', 'tall_dry_grass', 'snow', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'red_tulip', 'white_tulip',
                                 'pink_tulip', 'orange_tulip', 'lily_of_the_valley', 'sweet_berry_bush') or n.endswith('_sapling') for n in N])
    K['SOLID'] = ~(K['A'] | K['WAT'] | K['PLANT'] | K['LF'] | K['LOG'])
    NAT = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'mud', 'clay', 'gravel', 'sand', 'stone', 'andesite', 'diorite',
           'granite', 'tuff', 'deepslate', 'packed_mud', 'muddy_mangrove_roots', 'calcite', 'cobblestone', 'mossy_cobblestone'}
    K['NAT'] = np.array([n in NAT or n.endswith('_ore') for n in N])
    K['n'] = n0; return K
CELLS = {}      # (x,y,z) -> [전 key, 후 key, 부분]
def put(x, y, z, before_id, after_id, part):
    k = (x, y, z)
    if k in CELLS: CELLS[k][1] = io.REG.keys[after_id]; return
    CELLS[k] = [io.REG.keys[before_id], io.REG.keys[after_id], part]
R = {}
# ---------------- ①③ 곧은 흙벽 ----------------
def ground(V, Kk):
    S = Kk['SOLID'][V]; HY = V.shape[0]
    return HY-1-np.argmax(S[::-1], 0)
def wall_stats(H, WTm, x0, z0, box):
    """트인 높이(땅·물 높은 쪽) 4방 이웃 차 ≥3 경계 칸 수와 같은 x·z 선 위 가장 긴 이음"""
    T = np.maximum(H, np.where(WTm, 66+64, 0))
    a, b, c, e = box; sub = T[b-z0:e-z0, a-x0:c-x0]
    edges = []; runs = 0
    for ax in (0, 1):
        d = np.diff(sub, axis=ax); m = np.abs(d) >= 3
        edges.append(int(m.sum()))
        M = m if ax == 0 else m.T            # 경계선이 같은 줄을 따라 잇닿은 길이
        for i in range(M.shape[0]):
            r = 0
            for v in M[i]:
                r = r+1 if v else 0; runs = max(runs, r)
    return dict(경계칸=sum(edges), 곧은이음최대=runs, 최고차=int(max(np.abs(np.diff(sub, axis=0)).max(), np.abs(np.diff(sub, axis=1)).max())))
rng = np.random.default_rng(1618)
FLOOR = 65+64      # 서쪽 마른 도랑이 Y63–65라 바닥을 Y65까지 허용(물 샘은 검사로 확인)
WALLS = {'뭍벽': (1316, 4446, 1333, 4477)}
MOSS = io.REG.get('minecraft:moss_block')
for name, (a, b, c, e) in WALLS.items():
    V, (OX, OZ) = L.read_box(a-4, b-4, c+3, e+3); V0 = V.copy(); Kk = luts(); HY, HZ, HX = V.shape
    H = ground(V, Kk)
    WTm = (Kk['WAT'][V] | Kk['WL'][V]).any(0) & (Kk['WAT'][V[66+64]] | Kk['WL'][V[66+64]])
    before = wall_stats(H, WTm, OX, OZ, (a-3, b-3, c+3, e+3))
    # 고정 열: 물, 땅 위 원목·인공, 상자 밖
    fixed = np.ones((HZ, HX), bool); fixed[b-OZ:e-OZ, a-OX:c-OX] = False
    for z in range(HZ):
        for x in range(HX):
            if fixed[z, x]: continue
            col = V[:, z, x]; t = H[z, x]
            if WTm[z, x] or (Kk['LOG'][col[t+1:]]).any() or not Kk['NAT'][col[t]] or t-64 <= FLOOR-64 or not Kk['SOLID'][col[66+64:t+1]].all(): fixed[z, x] = True   # 속이 빈 열(처마)도 고정
    T = H.copy().astype(np.int32)
    T[WTm] = 66+64
    # 손댈 곳: 높이 차 3칸↑ 경계의 높은 쪽 칸에서 9칸 안(상자 안, 고정 아님)
    hi = np.zeros((HZ, HX), bool)
    for ax in (0, 1):
        d = np.diff(T, axis=ax)
        if ax == 0: hi[1:] |= d >= 3; hi[:-1] |= d <= -3
        else: hi[:, 1:] |= d >= 3; hi[:, :-1] |= d <= -3
    hi &= ~fixed
    noise = nd.gaussian_filter(rng.standard_normal((HZ, HX)), 1.6); noise /= noise.std()
    if name == '지느러미':
        # 물 위 2–3칸(윗면 Y68–69, 잡음)으로 낮춤. 상자 안 Y69 넘는 칸만 낮추고 둘레는 아래 settle 이 비탈로 잇는다
        fin0 = int(H[b-OZ:e-OZ, a-OX:c-OX].max())-64
        base = 68+64-(noise < -1.0).astype(np.int32)+(noise > 1.0).astype(np.int32)   # 등마루 Y68(물 위 2칸) 바탕, 잡음으로 군데군데 Y67·Y69(곧은 줄 끊기)
        T = np.where(~fixed & (T > base), base, T)
    else:
        fixed |= ~nd.binary_dilation(hi, np.ones((3, 3), bool), iterations=6)
    def nbr(TT, fn, fill):
        out = np.full_like(TT, fill)
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sh = np.roll(np.roll(TT, dz, 0), dx, 1)
            if dz == 1: sh[0] = fill
            if dz == -1: sh[-1] = fill
            if dx == 1: sh[:, 0] = fill
            if dx == -1: sh[:, -1] = fill
            out = fn(out, sh)
        return out
    nbig = nd.gaussian_filter(rng.standard_normal((HZ, HX)), 3.5); nbig /= nbig.std()
    nrow = nd.gaussian_filter(rng.standard_normal((HZ, HX)), (5, 1.5)); nrow /= nrow.std()
    cstep = np.clip(0.70+0.28*nrow, 0.40, 0.99)     # 칸마다 오르는 폭: 남북(벽 줄 방향)으로 크게 바뀌게 → 비탈 길이가 줄마다 달라 등고선이 굽음
    def settle(T):
        Tf = T.astype(np.float64)
        for it in range(120):
            T1 = np.where(fixed, Tf, np.minimum(Tf, np.maximum(nbr(Tf, np.minimum, 9999.0)+cstep, FLOOR)))
            if np.allclose(T1, Tf): break
            Tf = T1
        T = np.where(fixed, T, np.floor(Tf+1e-9).astype(np.int32))
        for it in range(40):      # 아래 한도: 이웃 최고 −2(깎기만이므로 H 넘지 않음)
            T1 = np.where(fixed, T, np.minimum(H, np.maximum(T, nbr(T, np.maximum, -9999)-2)))
            if (T1 == T).all(): break
            T = T1
        return T
    T = settle(T)
    # 마지막 확인: 깎은 칸이 낀 4방 경계에서 높이 차 3칸↑가 새로 생기면 그 깎은 칸을 1칸씩 되돌림
    def newsteps(T):
        bad = np.zeros_like(fixed)
        for ax in (0, 1):
            d1 = np.abs(np.diff(T, axis=ax)) >= 3; d0 = np.abs(np.diff(H, axis=ax)) >= 3; nw = d1 & ~d0
            if ax == 0: bad[1:] |= nw; bad[:-1] |= nw
            else: bad[:, 1:] |= nw; bad[:, :-1] |= nw
        return bad & (T < H)
    for it in range(30):
        bd = newsteps(T)
        if not bd.any(): break
        T = np.where(bd, np.minimum(H, T+1), T)
    def contour_run(TT, zone):
        best = 0
        for h in range(int(TT[zone].min()), int(TT[zone].max())+1):
            m = (TT >= h)
            for ax in (0, 1):
                e_ = (np.diff(m, axis=ax)) & (zone[:-1, :] if ax == 0 else zone[:, :-1])
                M = e_ if ax == 0 else e_.T
                for row in M:
                    r = 0
                    for v in row:
                        r = r+1 if v else 0; best = max(best, r)
        return best
    zone = nd.binary_dilation(T < H, iterations=3) & ~WTm
    cr0, cr1 = contour_run(H, zone), contour_run(T, zone)
    ncut = 0
    for z, x in zip(*np.nonzero(T < H)):
        col = V[:, z, x]; t, nt = H[z, x], T[z, x]
        topn = io.REG.names[col[t]]
        y2 = t
        while Kk['PLANT'][col[y2+1]]: y2 += 1          # 옛 윗면 위 풀·덮개(겹풀 포함)까지
        for y in range(nt+1, y2+1):
            if not Kk['A'][col[y]]: V[y, z, x] = AIR
        if topn == 'mud': V[nt, z, x] = MUD
        elif topn in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt'): V[nt, z, x] = GRASS
        elif name == '지느러미' and noise[z, x] > 0.4: V[nt, z, x] = MOSS      # 돌 윗면 일부 이끼
        # 그 밖(돌·안산암·응회암 등)은 드러난 칸 그대로. 드러난 칸이 흙이면 잔디(맨 흙 윗면 금지)
        if io.REG.names[V[nt, z, x]] in ('dirt', 'coarse_dirt', 'rooted_dirt'): V[nt, z, x] = MOSS if name == '지느러미' else GRASS
        ncut += 1
    Kk = luts(); H2 = ground(V, Kk)
    after = wall_stats(H2, WTm, OX, OZ, (a-3, b-3, c+3, e+3))
    # 물 샘 검사: 상자 둘레 Y66 물 칸의 4방·아래
    Wt = Kk['WAT'][V]; ok = Wt | Kk['WL'][V] | Kk['SOLID'][V] | Kk['LOG'][V]
    leak = 0
    for dy, dz, dx in ((0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (-1, 0, 0)):
        leak += int((Wt[1:-1, 1:-1, 1:-1] & ~ok[1+dy:HY-1+dy, 1+dz:HZ-1+dz, 1+dx:HX-1+dx]).sum())
    leak0 = 0; Wt0 = Kk['WAT'][V0]; ok0 = Wt0 | Kk['WL'][V0] | Kk['SOLID'][V0] | Kk['LOG'][V0]
    for dy, dz, dx in ((0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (-1, 0, 0)):
        leak0 += int((Wt0[1:-1, 1:-1, 1:-1] & ~ok0[1+dy:HY-1+dy, 1+dz:HZ-1+dz, 1+dx:HX-1+dx]).sum())
    for y, z, x in zip(*np.nonzero(V != V0)):
        put(int(x+OX), int(y-64), int(z+OZ), int(V0[y, z, x]), int(V[y, z, x]), '뭍벽')
    R['뭍벽'] = dict(상자=[a, b, c, e], 깎은열=ncut, 칸=int((V != V0).sum()), 전=before, 후=after, 물샘_전=leak0, 물샘_후=leak,
                        최대깎기=int((H-T)[T < H].max()) if ncut else 0, 등고선곧은이음_전=int(cr0), 등고선곧은이음_후=int(cr1),
                        상자최고Y_전=int(H[b-OZ:e-OZ, a-OX:c-OX].max())-64, 상자최고Y_후=int(H2[b-OZ:e-OZ, a-OX:c-OX].max())-64)
    print(name, R['뭍벽'], flush=True)
cells = [dict(x=x, y=y, z=z, 전=a, 후=b, 부분=p) for (x, y, z), (a, b, p) in sorted(CELLS.items(), key=lambda kv: (kv[0][2], kv[0][0], kv[0][1])) if a != b]
R['칸'] = len(cells); R['부분'] = dict(collections.Counter(c['부분'] for c in cells))
json.dump(dict(칸=cells), open(HERE/'늪보정2_칸.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
json.dump(R, open(HERE/'늪보정2_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False))
