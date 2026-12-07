"""15-0 4번 삼각형 배치 설치(12/07 사용자 "권장안대로 설치"): 시안 17곳 가운데 16번을 뺀 16곳에 언덕을 솟게 하고 꼭대기에 경유 구조물.
권장안: 16번 뺌 / 8·9·17번은 자리·높이를 조금 옮겨 동선에서 보이게 / 7번은 새 설계도 무너진 봉화탑(bt_way3_beacon_tower) / 상자는 빈 상자 자리만.
자리마다:
 1. 언덕: 시안과 같은 삼각 봉우리(동선 쪽 완만, 반대쪽 가파름, 잡음 둘레). 물·인공 블록에서 12칸 안은 0으로 줄임.
 2. 꼭대기 판: 건물 발자국+2칸을 판 높이로(가운데값), 둘레 5칸에 걸쳐 언덕과 이음.
 3. 흙 채우기: 윗면 재질 그대로(잔디→잔디·흙 3·돌, 모래→모래 3·사암, 눈 블록→눈 1·돌, 돌·바위→같은 돌). 눈 층이 있던 열은 새 윗면에도 눈 층.
    언덕이 2칸 넘게 오르는 열의 나무는 줄기째 걷음(둘레 잎 4칸 포함, 8번 나무 단계에서 다시 심음). 풀 등 얇은 것은 걷고 잔디 윗면에 짧은 풀 25%.
 4. 건물: 정면이 동선 쪽. 블록 있는 열은 발 높이부터 열 꼭대기+2까지 설계도 그대로, 발 아래는 블록만.
 5. 상자 자리: 설계도에 상자가 없으면 정면 옆 판 위에 빈 상자 하나.
 6. 설치 기록: 메뉴 번호 있는 15채만(봉화탑은 메뉴에 없어 기록 안 함).
실행: python -I -X utf8 CLI작업장/Source/15-0_삼각설치.py [plan|write]"""
import sys, os, gzip, json, struct, subprocess, collections, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
SCH = Path(os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics'))
QA = WS/'QA/15-0'
# ------------------------------------------------ 설계도(15-0_도적입구설치.py와 같음)
def varints(b):
    a = np.frombuffer(b, np.uint8); end = (a & 0x80) == 0
    gid = np.r_[0, np.cumsum(end)[:-1]]; start = np.r_[0, np.nonzero(end)[0][:-1] + 1]; posin = np.arange(len(a)) - start[gid]
    return np.bincount(gid, weights=((a & 0x7f).astype(np.float64) * (2.0 ** (7 * posin))), minlength=int(end.sum())).astype(np.int64)
def parse_key(k):
    k = k.replace('minecraft:', '')
    if '[' not in k: return k, {}
    n, p = k[:-1].split('[', 1)
    return n, dict(kv.split('=', 1) for kv in p.split(','))
def load(path):
    name, r = io.parse(gzip.decompress(Path(path).read_bytes()))
    W, H, Lz = io.gint(r, 'Width'), io.gint(r, 'Height'), io.gint(r, 'Length')
    pal = {io.gint(r['Palette'][1], k): k for k in r['Palette'][1]}
    keys = [pal[i] for i in range(max(pal) + 1)]
    return keys, varints(r['BlockData'][1])[:W * H * Lz].reshape(H, Lz, W), struct.unpack('>3i', r['Offset'][1])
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
AIRN = ('air', 'cave_air', 'void_air', 'structure_void')
def cells_of(path, R):
    keys, V, off = load(path); H, Lz, W = V.shape
    ax, ay, az = -off[0], -off[1], Lz - 1
    ids = np.array([io.REG.get(parse_key(k)[0], **turn_props(parse_key(k)[1], R)) for k in keys])
    isair = np.array([parse_key(k)[0] in AIRN for k in keys]); haschest = any(parse_key(k)[0] in ('chest', 'barrel', 'trapped_chest') for k in keys)
    out = []
    ly, lz, lx = np.nonzero(np.ones_like(V, bool)); v = V[ly, lz, lx]
    keep = ~((ly < ay) & isair[v])
    for yy, zz, xx, vv in zip(ly[keep].tolist(), lz[keep].tolist(), lx[keep].tolist(), v[keep].tolist()):
        dx, dz = rot(xx - ax, zz - az, R)
        out.append((dx, yy - ay, dz, int(ids[vv]), bool(isair[vv])))
    return out, haschest
# ------------------------------------------------ 자리
MENU = {e['n']: e for e in json.load(open(WS/'Editing/08-0_설치팩/목록.json', encoding='utf8'))}
SI = [s for s in json.load(open(WS/'Editing/15-0/삼각_시안.json', encoding='utf8')) if s['no'] != 16]
J = json.load(open(WS/'Editing/15-0/삼각_조사.json', encoding='utf8'))
ROUTE = np.array([q for r in J['routes'].values() for q in r]); GAPS = np.array([(g[2], g[3]) for g in J['gaps']])
d = np.load(WS/'Editing/12-2/판독_전체_20261207.npz')
GRf = d['ground'].astype(np.int32); GRf[GRf == GRf.min()] = -64; FLf = d['fluid'].astype(np.int32); WETf = FLf > GRf
Hf = np.where(WETf, FLf, GRf); TOPV = np.maximum(d['top'].astype(np.int32), Hf)
SIZE = {'대': (35, 110), '중': (22, 75), '소': (10, 42)}
TUNE = {8: dict(크기='중', 높이=34), 9: dict(크기='중', 높이=32), 17: dict(크기='소', 높이=16)}   # 시선 약한 곳: 높이 올리고 자리 찾기
def nz(shape, sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), sig); return a / (a.std() + 1e-9)
def hill_add(cx, cz, size, hh, seed):
    _, R = SIZE[size]
    k = np.argmin(np.hypot(ROUTE[:, 0] - cx, ROUTE[:, 1] - cz)); vx, vz = cx - ROUTE[k, 0], cz - ROUTE[k, 1]; L_ = math.hypot(vx, vz) or 1; ux, uz = vx / L_, vz / L_
    r0 = int(R * 1.6); x0, z0 = cx - r0, cz - r0
    zz, xx = np.mgrid[z0:z0 + 2 * r0, x0:x0 + 2 * r0].astype(float)
    a = (xx - cx) * ux + (zz - cz) * uz; b = -(xx - cx) * uz + (zz - cz) * ux; sh = (2 * r0, 2 * r0)
    rr = np.hypot(np.where(a > 0, a / (R * 0.65), a / (R * 1.25)), b / (R * 0.85)) + 0.18 * nz(sh, R / 6, seed)
    add = hh * np.clip(1 - rr, 0, 1) ** 1.25 + 0.8 * nz(sh, 6, seed + 50) * (rr < 1)
    return x0, z0, np.clip(add, 0, None), (ux, uz)
def vis_count(px, pz, top):
    j = np.nonzero((np.hypot(GAPS[:, 0] - px, GAPS[:, 1] - pz) <= 320))[0]; n = 0
    for k in j:
        x_, z_ = GAPS[k]; ey = Hf[z_, x_] + 1.6; L_ = math.hypot(px - x_, pz - z_); t = np.linspace(0, 1, max(3, int(L_ / 2)))[1:]; t = t[t * L_ < L_ - 40]
        xs = (x_ + (px - x_) * t).astype(int); zs = (z_ + (pz - z_) * t).astype(int)
        n += bool((TOPV[zs, xs] < ey + (top - ey) * t).all())
    return n
ASSIGN = {1: 'b149', 2: 'b151', 3: 'b148', 4: 'b153', 5: 'b104', 6: 'b162', 7: 'way3', 8: 'b164', 9: 'b163', 10: 'b103', 11: 'b106', 12: 'b105', 13: 'b158', 14: 'b154', 15: 'b165', 17: 'b159'}
SITES = []
for s in SI:
    no = s['no']; size = s['크기']; hh = SIZE[size][0]; cx, cz = s['자리']
    stem = 'bt_way3_beacon_tower' if ASSIGN[no] == 'way3' else MENU[ASSIGN[no]]['stem']
    bh = 34 if ASSIGN[no] == 'way3' else MENU[ASSIGN[no]]['H']
    if no in TUNE:
        size = TUNE[no]['크기']; hh = TUNE[no]['높이']; best = None
        for ox in range(-64, 65, 16):
            for oz in range(-64, 65, 16):
                x_, z_ = cx + ox, cz + oz
                if WETf[z_ - 20:z_ + 20, x_ - 20:x_ + 20].mean() > 0.05 or d['art'][z_ - 60:z_ + 60, x_ - 60:x_ + 60].any(): continue
                if np.hypot(ROUTE[:, 0] - x_, ROUTE[:, 1] - z_).min() < 50: continue
                n = vis_count(x_, z_, Hf[z_, x_] + hh + bh)
                if not best or n > best[0]: best = (n, x_, z_)
        s['옮김'] = (best[1] - cx, best[2] - cz); s['보이는공백점'] = best[0]; cx, cz = best[1], best[2]
    SITES.append(dict(no=no, size=size, hh=hh, cx=cx, cz=cz, n=ASSIGN[no], stem=stem, bh=bh, 원래=s['자리'], 옮김=s.get('옮김')))
    print('자리', SITES[-1], flush=True)
# ------------------------------------------------ 설치
NATN = ('grass_block', 'dirt', 'coarse_dirt', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'tuff', 'mud', 'moss_block', 'podzol', 'rooted_dirt', 'cobblestone',
        'mossy_cobblestone', 'clay', 'sand', 'red_sand', 'sandstone', 'red_sandstone', 'deepslate', 'calcite', 'packed_mud', 'snow_block', 'powder_snow', 'packed_ice', 'ice', 'dripstone_block')
THINN = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'moss_carpet', 'wildflowers', 'dandelion', 'poppy', 'snow', 'sweet_berry_bush',
         'pink_petals', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'brown_mushroom', 'red_mushroom', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'allium',
         'blue_orchid', 'pale_moss_carpet', 'cactus', 'cactus_flower')
for n in ('grass_block', 'dirt', 'stone', 'sand', 'sandstone', 'snow_block', 'short_grass', 'snow', 'chest'):
    io.REG.get(n, snowy='false') if n == 'grass_block' else io.REG.get(n, layers='1') if n == 'snow' else io.REG.get(n)
def tables():
    nm = [n.split('[')[0].split(':')[-1] for n in io.REG.names]; f = lambda c: np.array([bool(c(n)) for n in nm])
    return nm, f(lambda n: n in NATN or (n.endswith('terracotta') and 'glazed' not in n) or n.endswith('_ore')), f(lambda n: n in ('air', 'cave_air')), \
        f(lambda n: n in THINN or n.endswith(('tulip', '_sapling'))), f(lambda n: n.endswith(('_log', '_wood', '_stem')) and 'stripped' not in n), \
        f(lambda n: n.endswith('_leaves')), f(lambda n: n in ('water', 'lava', 'bubble_column', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant'))
GRASS = io.REG.get('grass_block', snowy='false'); GRASS_S = io.REG.get('grass_block', snowy='true'); DIRT = io.REG.get('dirt'); STONE = io.REG.get('stone')
SAND = io.REG.get('sand'); SANDST = io.REG.get('sandstone'); SNOWB = io.REG.get('snow_block'); SG = io.REG.get('short_grass'); SNOWL = io.REG.get('snow', layers='1')
rng = np.random.default_rng(415)
st = collections.OrderedDict(); per = []; logs = []
F = L.AW/'data/bt_place/command_storage.dat'
for S_ in SITES:
    no = S_['no']
    x0, z0, add, (ux, uz) = hill_add(S_['cx'], S_['cz'], S_['size'], S_['hh'], no)
    sz = add.shape[0]
    # 정면 방향(동선 쪽) → 돌림
    fx, fz = -ux, -uz
    R = (0 if fz > 0 else 2) if abs(fz) >= abs(fx) else (1 if fx < 0 else 3)
    cells, haschest = cells_of(SCH/f"{S_['stem']}.schem", R)
    V, (X0, Z0) = L.read_box(x0, z0, x0 + sz - 1, z0 + sz - 1); V0 = V.copy()
    nm, nat, air, thin, logm, leaf, wetm = tables()
    oz, ox = z0 - Z0, x0 - X0; SZ, SX = V.shape[1:]
    def win(A): return A[oz:oz + sz, ox:ox + sz]
    S3 = nat[V]; G = (383 - np.argmax(S3[::-1], 0)).astype(int); G[~S3.any(0)] = 0
    WATc = (wetm[V] & (np.arange(384)[:, None, None] > G[None])).any(0)
    yy3 = np.arange(384)[:, None, None]
    ARTc = ((~(nat | air | thin | logm | leaf | wetm)[V]) & (yy3 >= G[None] - 2)).any(0)   # 지면 근처·위 인공 블록만(땅속 동굴 장식 뺌)
    keep = nd.distance_transform_edt(~(WATc | ARTc)); fade = np.clip((keep - 4) / 30.0, 0, 1) ** 1.5
    A = np.zeros((SZ, SX)); A[oz:oz + sz, ox:ox + sz] = add; A *= fade
    # 꼭대기 자리
    pk = np.unravel_index(np.argmax(A + G * 0.001), A.shape); pz, px = int(pk[0]), int(pk[1])
    xs = [c[0] for c in cells if not c[4]]; zs = [c[2] for c in cells if not c[4]]
    fx0, fx1, fz0, fz1 = px + min(xs), px + max(xs), pz + min(zs), pz + max(zs)
    T = G + np.round(A).astype(int)
    pad = np.zeros((SZ, SX), bool); pad[max(0, fz0 - 2):fz1 + 3, max(0, fx0 - 2):fx1 + 3] = True
    ph = int(np.median(T[pad])); dpad = nd.distance_transform_edt(~pad); w = np.clip(1 - dpad / 6.0, 0, 1)
    T = np.round(T * (1 - w) + ph * w).astype(int); T[pad] = ph
    T = np.where(fade > 0, T, G)
    # 올린 칸은 이웃보다 2칸 넘게 높지 않게(원래 땅보다 낮추지는 않음)
    for _ in range(40):
        mn = np.minimum.reduce([np.roll(T, s_, a_) for a_ in (0, 1) for s_ in (1, -1)])
        T2 = np.where(T > G, np.maximum(G, np.minimum(T, mn + 2)), T); T2[pad] = ph
        if (T2 == T).all(): break
        T = T2
    foot = ph + 1 - 64
    # 나무 걷기: 오르는 칸 2↑ 열의 줄기와 둘레 잎
    up = (T - G) >= 2
    lg = logm[V]; lab, nl = nd.label(lg, structure=np.ones((3, 3, 3)))
    if nl:
        hit = np.unique(lab[:, up][lab[:, up] > 0]) if up.any() else []
        rm = np.isin(lab, hit) if len(hit) else np.zeros_like(lg)
        if rm.any():
            near = nd.binary_dilation(rm, structure=np.ones((3, 3, 3)), iterations=4)
            V[rm | (near & leaf[V])] = io.AIR
            st[f'{no}번 걷은 나무칸'] = int((rm | (near & leaf[V0])).sum())
    nm, nat, air, thin, logm, leaf, wetm = tables()
    cut = fill = 0
    for i, j in zip(*np.nonzero(T != G)):
        g, t = int(G[i, j]), int(T[i, j]); col = V[:, i, j]; top = int(col[g]); tn = nm[top]
        if not nat[top]: continue
        snowy = nm[col[g + 1]] == 'snow'
        for y in range(g + 1, g + 4):
            if thin[col[y]]: col[y] = io.AIR
        if tn in ('grass_block', 'podzol', 'mycelium', 'moss_block'): newtop, sub, deep = GRASS, DIRT, STONE
        elif tn in ('sand',): newtop, sub, deep = SAND, SAND, SANDST
        elif tn in ('snow_block', 'powder_snow'): newtop, sub, deep = SNOWB, SNOWB, STONE
        elif tn in ('dirt', 'coarse_dirt', 'rooted_dirt'): newtop, sub, deep = top, DIRT, STONE
        else: newtop, sub, deep = top, top, top
        if t > g:
            ok = t
            for y in range(g + 1, t + 1):
                if not (air[col[y]] or thin[col[y]] or leaf[col[y]] or logm[col[y]]): ok = y - 1; break
            t = ok
            for y in range(g, t + 1): col[y] = newtop if y == t else (sub if t - y <= 3 else deep)
            if newtop == SNOWB: col[t - 1] = STONE if t - 1 > g else col[t - 1]
            fill += t - g
        else:
            for y in range(g, t, -1):
                if not nat[col[y]]: t = y; break
                col[y] = io.AIR
            col[t] = newtop
            for y in range(t - 1, t - 4, -1):
                if nat[col[y]] and newtop in (GRASS,): col[y] = DIRT
            cut += g - t
        if snowy and air[col[t + 1]]: col[t + 1] = SNOWL; col[t] = GRASS_S if col[t] == GRASS else col[t]
        elif col[t] == GRASS and air[col[t + 1]] and rng.random() < 0.25 and not pad[i, j]: col[t + 1] = SG
    # 건물
    placed = 0; colmax = {}
    for (dx, dy, dz, v, a) in cells:
        if not a and dy >= 0: colmax[(dx, dz)] = max(colmax.get((dx, dz), -999), dy)
    for (dx, dy, dz, v, a) in cells:
        i, j, y = pz + dz, px + dx, foot + dy + 64
        if dy >= 0:
            if (dx, dz) in colmax and dy <= colmax[(dx, dz)] + 2: V[y, i, j] = io.AIR if a else v; placed += 1
        elif not a: V[y, i, j] = v; placed += 1
    # 상자 자리
    chest = None
    if not haschest:
        fdx, fdz = rot(0, 1, R); sdx, sdz = rot(1, 0, R)          # 정면·옆 방향
        bx, bz = (max(xs) + 2 if sdx > 0 else min(xs) - 2) if sdx else 0, (max(zs) + 2 if sdz > 0 else min(zs) - 2) if sdz else 0
        cj, ci = px + (bx if sdx else fdx * 0), pz + (bz if sdz else 0)
        if sdx: cj = px + bx; ci = pz + (max(zs) if fdz > 0 else min(zs))
        else: ci = pz + bz; cj = px + (max(xs) if fdx > 0 else min(xs))
        face = {(0, 1): 'south', (0, -1): 'north', (1, 0): 'east', (-1, 0): 'west'}[(fdx, fdz)]
        CH = io.REG.get('chest', facing=face, type='single', waterlogged='false')
        V[foot + 64, ci, cj] = CH; chest = (int(X0 + cj), foot, int(Z0 + ci))
    nm2 = [n.split('[')[0].split(':')[-1] for n in io.REG.names]
    D = V != V0
    S3b = np.array([n in NATN or n.endswith('terracotta') for n in nm2])[V]; G2 = (383 - np.argmax(S3b[::-1], 0)).astype(int)
    dd = lambda Q: np.maximum.reduce([np.abs(Q - np.roll(Q, s_, a_)) for a_ in (0, 1) for s_ in (1, -1)])
    zone = (T != G) & ~pad
    rec = dict(번호=no, 설계도=S_['n'], 건물=S_['stem'], 돌림=R, 원래자리=S_['원래'], 옮김=S_['옮김'], 꼭대기=(int(X0 + px), int(foot), int(Z0 + pz)),
               땅Y=int(G[pz, px] - 64), 언덕최고=int((T - G).max()), 판높이=int(ph - 64), 바뀐열=int((T != G).sum()), 채움=fill, 깎음=cut, 건물칸=placed, 상자=chest,
               언덕3칸턱=int(((dd(G2) >= 3) & zone).sum()), 원래3칸턱=int(((dd(G) >= 3) & zone).sum()), 새3칸턱=int(((dd(G2) >= 3) & (dd(G) < 3) & zone).sum()), 계획과다른열=int(((G2 != T) & (T != G) & ~pad).sum()), 인공칸변경=int((D & ~(nat | air | thin | logm | leaf | wetm)[V0]).sum()))
    per.append(rec); print(rec, flush=True)
    if MODE == 'write':
        L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
        if S_['n'] != 'way3':
            bc = [(px + c[0] + X0, foot + c[1], pz + c[2] + Z0) for c in cells if not c[4]]
            logs.append(dict(label=MENU[S_['n']]['label'], n=S_['n'], R=R, A=(int(X0 + px), int(foot), int(Z0 + pz)),
                             box=dict(x1=min(c[0] for c in bc), x2=max(c[0] for c in bc), z1=min(c[2] for c in bc), z2=max(c[2] for c in bc), y1=min(c[1] for c in bc), y2=max(c[1] for c in bc))))
    del V, V0
st['자리별'] = per
if MODE == 'write':
    fname, root = io.parse(gzip.decompress(F.read_bytes())); LOG = root['data'][1]['contents'][1]['s'][1]['log'][1]
    u = max(io.gint(e, 'u') for e in LOG[1]); t_ = max(io.gint(e, 't') for e in LOG[1]); I = lambda v: (3, struct.pack('>i', int(v)))
    for b in logs:
        u += 1; x, y, z = b['A']; px_, pz_ = {0: (x, z + 4), 1: (x - 4, z), 2: (x, z - 4), 3: (x + 4, z)}[b['R']]
        bx = b['box']; ex = dict(x1=bx['x1'] - 12, x2=bx['x2'] + 12, z1=bx['z1'] - 12, z2=bx['z2'] + 12, y1=bx['y1'] - 14, y2=bx['y2'] + 5)
        LOG[1].append({'gm': (8, 'a'), 'px': I(px_), 'box': (10, {k: I(v) for k, v in bx.items()}), 'pz': I(pz_), 'label': (8, b['label']), 'm': I(0), 'n': (8, b['n']),
                       'r': I(b['R']), 'ex': (10, {k: I(v) for k, v in ex.items()}), 'ym': I(0), 't': I(t_), 'u': I(u), 'v': I(3), 'x': I(x), 'y': I(y), 'z': I(z), 'gd': I(0), 's15': (1, b'\x01')})
    F.write_bytes(gzip.compress(io.serialize(fname, root)))
    st['기록 수'] = len(io.parse(gzip.decompress(F.read_bytes()))[1]['data'][1]['contents'][1]['s'][1]['log'][1][1])
json.dump(st, open(QA/f'삼각설치{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
json.dump(SITES, open(WS/'Editing/15-0/삼각_설치자리.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print('끝', json.dumps({k: v for k, v in st.items() if k != '자리별'}, ensure_ascii=False))
