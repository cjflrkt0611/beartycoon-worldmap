# -*- coding: utf-8 -*-
"""16-0 평야 13절: 설계3_<들>.npz·나무3_<들>.json 을 사본 땅 위에 얹어 칸마다 전/후를 만든다(세계 쓰기 0, 정본 안 엶).
python -I -X utf8 e3_칸.py <들> <사본 region 폴더> <임시 폴더> → 칸3_<들>.npz(x,y,z,전,후,pal,읽은곳='사본'), 칸3_<들>_수치.json
땅높이나 윗면이 설계 때와 다른 열은 건너뜀. 깎은 자리 윗면 밑 2–3칸·쌓은 속은 윗면에 맞는 재질(잔디→흙, 모래→모래+사암, 붉은 모래→붉은 사암, 테라코타·현무암·응회암→같은 것)."""
import sys, json, importlib.util, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
HERE = Path(__file__).resolve().parent; WS = HERE.parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
F_, BASE, TMP = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); assert F_ != '2', '2번 들은 주 세션이 쓰는 중이라 다시 만들지 않음'; s = np.load(HERE/f'설계3_{F_}.npz'); BX0, BZ0 = [int(v) for v in s['origin']]
G, H, TB, WL, ROCK, BU, FL, PROT = [s[k] for k in ('G', 'H', 'TB', 'WL', 'ROCK', 'BU', 'FL', 'PROT')]; SZ, SX = G.shape; G = G.astype(int)
G0 = np.load(HERE/f'잠금3_{F_}.npz')['G'].astype(int)
spec = importlib.util.spec_from_file_location('s3', WS/'Editing/15-2/나무/s3_배정.py'); s3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s3)
Y0, NY = 48, 96                                        # Y48–143
B = lambda n, **p: io.REG.get('minecraft:'+n, **p)
AIR = io.AIR; GRASS = B('grass_block', snowy='false'); DIRT = B('dirt'); STONE = B('stone'); WATER = B('water', level='0'); SG = B('short_grass')
MAT = {1: GRASS, 2: STONE, 3: B('gravel'), 4: B('coarse_dirt'), 5: B('mud'), 6: B('mossy_cobblestone'), 7: B('andesite'), 8: B('tuff'), 9: B('basalt', axis='y'), 10: B('smooth_basalt'), 11: B('blackstone'), 16: B('granite'), 17: B('calcite'), 18: B('diorite'), 19: B('packed_mud'), 20: B('podzol', snowy='false'), 21: B('moss_block')}
BAND = [B(n) for n in ('terracotta', 'terracotta', 'orange_terracotta', 'red_sandstone', 'terracotta', 'brown_terracotta', 'orange_terracotta', 'white_terracotta', 'terracotta', 'red_terracotta')]
one_ = {1: 'cornflower', 2: 'oxeye_daisy', 3: 'azure_bluet', 4: 'poppy', 7: 'flowering_azalea', 8: 'fern', 10: 'dead_bush'}; FLW = {k: (B(v),) for k, v in one_.items()}
for k, v in {5: 'sunflower', 6: 'rose_bush', 9: 'large_fern'}.items(): FLW[k] = (B(v, half='lower'), B(v, half='upper'))
SOIL = ('grass_block', 'podzol', 'coarse_dirt', 'dirt', 'moss_block', 'mud', 'rooted_dirt'); ROCKN = ('stone', 'andesite', 'tuff', 'granite', 'diorite', 'gravel', 'deepslate', 'basalt', 'smooth_basalt', 'blackstone', 'sandstone')
UND = {'sand': ('sand', 'sandstone'), 'red_sand': ('red_sand', 'red_sandstone'), 'terracotta': ('terracotta', 'terracotta'), 'packed_mud': ('packed_mud', 'dirt'), 'gravel': ('gravel', 'stone'), 'tuff': ('tuff', 'tuff'), 'basalt': ('smooth_basalt', 'smooth_basalt'), 'smooth_basalt': ('smooth_basalt', 'smooth_basalt'), 'blackstone': ('blackstone', 'blackstone'), 'andesite': ('andesite', 'stone'), 'stone': ('stone', 'stone')}
UID = {k: tuple(B(n, axis='y') if n == 'basalt' else B(n) for n in v) for k, v in UND.items()}                  # 윗면 → (바로 밑 2칸, 그 아래 속)
chg = (H != G) | (TB != 0); need = nd.binary_dilation(chg | s['CAN'] | (BU > 0) | (FL > 0), iterations=3); D2 = nd.binary_fill_holes(nd.binary_closing(chg, iterations=3)); OUTD = nd.distance_transform_edt(~D2); need |= OUTD <= 30
V = np.memmap(TMP/f'e3_V_{F_}.dat', np.int16, 'w+', shape=(SZ, SX, NY)); V0 = np.memmap(TMP/f'e3_V0_{F_}.dat', np.int16, 'w+', shape=(SZ, SX, NY)); gy = np.zeros((SZ, SX), np.int16)-999; TL_ = [(a, b) for a in range(0, SZ, 256) for b in range(0, SX, 256) if need[a:a+256, b:b+256].any()]
for z0, x0 in TL_:
    z1, x1 = min(z0+256, SZ), min(x0+256, SX); v, (ox, oz) = L.read_box(BX0+x0, BZ0+z0, BX0+x1-1, BZ0+z1-1, base=BASE); q = v[Y0+64:Y0+64+NY, BZ0+z0-oz:BZ0+z1-oz, BX0+x0-ox:BX0+x1-ox]; K = s3.luts(); gy[z0:z1, x0:x1] = NY-1-np.argmax(K['G'][q][::-1], 0); V[z0:z1, x0:x1] = V0[z0:z1, x0:x1] = q.transpose(1, 2, 0); del v, q
PRE = [t for t in (sys.argv[4] if len(sys.argv) > 4 else '').split(',') if t]
for t in PRE:                                           # 먼저 쓰는 들의 칸을 얹은 땅을 '전'으로 봄
    q = np.load(HERE/f'칸3_{t}.npz'); idm = np.array([io.REG.get(p.split('[')[0], **(dict(kv.split('=') for kv in p[:-1].split('[')[1].split(',')) if '[' in p else {})) for p in map(str, q['pal'])]); a_, b_, c_ = q['z']-BZ0, q['x']-BX0, q['y'].astype(int)-Y0; k = (a_ >= 0) & (a_ < SZ) & (b_ >= 0) & (b_ < SX); a_, b_, c_, v_ = a_[k], b_[k], c_[k], idm[q['후'][k]]
    l_ = np.zeros((SZ, SX), bool)
    for z0, x0 in TL_: l_[z0:z0+256, x0:x0+256] = True
    k = l_[a_, b_]; a_, b_, c_, v_ = a_[k], b_[k], c_[k], v_[k]; V[a_, b_, c_] = v_; V0[a_, b_, c_] = v_; K = s3.luts(); cl_ = np.unique(a_.astype(np.int64)*SX+b_); u_ = np.asarray(V[cl_//SX, cl_%SX]); gy[cl_//SX, cl_%SX] = NY-1-np.argmax(K['G'][u_][:, ::-1], 1)
K = s3.luts(); N = [n for n in io.REG.names]; same = (gy+Y0 == G) | (~chg & (gy+Y0 == G0))
MODI = np.array([n in SOIL or n in UND for n in N]); SOFTN = K['SOFT']; DBLN = K['DBL']; rnd = np.random.default_rng(3100).random((SZ, SX)); skip = np.zeros((SZ, SX), bool); done = undert = 0; topc = collections.Counter()
PG = 0.20+0.15*np.clip(nd.distance_transform_edt(chg)/18, 0, 1)
def order(m):
    for a, b in TL_:
        zz, xx = np.nonzero(m[a:a+256, b:b+256])
        for z, x in zip((zz+a).tolist(), (xx+b).tolist()): yield z, x
SOILI = {i for i, n in enumerate(N) if n in SOIL}; ROCKI = {i for i, n in enumerate(N) if n in ROCKN}
for z, x in order(chg):
    if not same[z, x]: skip[z, x] = True; continue
    col = np.array(V[z, x]); g = int(gy[z, x]); t0 = int(col[g])
    if not MODI[t0]: skip[z, x] = True; continue
    up = int(col[g+1]); soft = bool(SOFTN[up] and not DBLN[up])
    if DBLN[up]:
        col[g+1] = AIR
        if DBLN[int(col[g+2])]: col[g+2] = AIR
    ny = int(H[z, x])-Y0; t = int(TB[z, x]); rk = int(ROCK[z, x]); wl = int(WL[z, x]); tn0 = N[t0]; dry = tn0 in UND; topm = (MAT[t] if t != 30 else BAND[0]) if t else (GRASS if tn0 == 'dirt' else t0); lh = ny-rk; tn = N[topm] if topm < len(N) else io.REG.names[topm]
    if lh > g:
        a, b = (UID[tn0] if dry else (DIRT, STONE)); col[g+1:lh+1] = a
        if lh-g > 4: col[g+1:lh-3] = b
        if not dry: col[g] = DIRT if tn0 in ('grass_block', 'podzol', 'moss_block') else t0
    elif lh < g: col[lh+1:g+2] = AIR
    if rk:
        if t == 30:
            for y in range(lh, ny+1): col[y] = BAND[(y+int(1.2*np.sin(x/19)+1.1*np.sin(z/15))) % len(BAND)]
        else: col[lh:ny+1] = topm
        if SOFTN[int(col[ny+1])]: col[ny+1] = AIR
    elif wl > -999: col[ny] = MAT[5]; col[ny+1:wl-Y0+1] = WATER; col[wl-Y0+1:max(g+2, wl-Y0+2)] = AIR
    else:
        col[ny] = topm
        if ny < g:                                       # 깎은 자리: 윗면 밑 2–3칸(모래·자갈은 밑이 비지 않게 단단한 것까지)
            for q in range(1, 3+int((z*7+x*13) % 5 < 2)):
                c = int(col[ny-q])
                if tn in UND: nw = UID[tn][0] if q < 2 else UID[tn][1]
                elif c in ROCKI: nw = DIRT
                else: break
                if c != nw: col[ny-q] = nw; undert += 1
        if ny != g or t:
            ok = tn in SOIL or (tn == tn0)
            if ny != g and soft and ok: col[ny+1] = up
            elif not ok and SOFTN[int(col[ny+1])]: col[ny+1] = AIR
            elif ny != g and col[ny+1] == AIR and tn == 'grass_block' and rnd[z, x] < PG[z, x]: col[ny+1] = SG
    V[z, x] = col; done += 1; topc[tn0] += 1
K = s3.luts(); fl = 0
for z, x in order(FL > 0):
    if skip[z, x] or not same[z, x]: continue
    g = int(H[z, x])-Y0; w = FLW[int(FL[z, x])]
    if K['DBL'][V[z, x, g+1]]: continue
    if all(V[z, x, g+1+i] == AIR or K['SOFT'][V[z, x, g+1+i]] for i in range(len(w))):
        for i, b in enumerate(w): V[z, x, g+1+i] = b
        fl += 1
s3.load_lib(); LIB = s3.LIB; trees = json.load(open(HERE/f'나무3_{F_}.json', encoding='utf8')); placed = blocked = gone = 0; LC = {}; BASEC = []; basefill = 0; basegap = collections.Counter(); LOWER = {}       # LOWER = 나무가 놓이기 전 블록
def leafp(b):
    n = io.REG.names[int(b)]
    if not n.endswith('_leaves'): return int(b)
    p = dict(io.REG.props[int(b)]); p['persistent'] = 'true'; return io.REG.get('minecraft:'+n, **p)
for t in trees:
    z, x = t['z']-BZ0, t['x']-BX0
    if skip[z, x] or not same[z, x]: gone += 1; continue
    vx, vz, vb = s3.variant(t['t'], t['rot']); g = int(H[z, x])-Y0; ys, zs, xs = LIB[t['t']]['y']+g+1, vz+z, vx+x; K = s3.luts(); cur = np.asarray(V[zs, xs, ys]); free = K['A'][cur] | K['SOFT'][cur]
    if free.mean() < 0.92 or not need[zs, xs].all(): blocked += 1; continue
    for b in set(vb.tolist()):
        if b not in LC: LC[b] = leafp(b)
    for a, b_, c, o, n in zip(zs[free].tolist(), xs[free].tolist(), ys[free].tolist(), cur[free].tolist(), [LC[int(b)] for b in vb[free]]): LOWER.setdefault((a, b_, c), o); V[a, b_, c] = n
    for a, b_, n in [(a, b_, n) for a, b_, c, n in zip(zs[free].tolist(), xs[free].tolist(), ys[free].tolist(), [LC[int(b)] for b in vb[free]]) if c == g+1 and io.REG.names[int(n)].endswith(('_log', '_wood', '_fence'))]:
        c = g; K = s3.luts()                             # 12/12 검토: 비탈에서 밑동 밑이 비면 같은 원목으로 땅까지
        while g-c < 6 and not K['G'][V[a, b_, c]]:
            if PROT[a, b_] or V[a, b_, c] == WATER: break
            LOWER.setdefault((a, b_, c), int(V[a, b_, c])); V[a, b_, c] = n; c -= 1; basefill += 1
        basegap[g-c] += 1
        if io.REG.names[int(V[a, b_, c])] in ('grass_block', 'podzol', 'moss_block') and not PROT[a, b_]: V[a, b_, c] = DIRT
        BASEC.append((a, b_, c+1))
    placed += 1
    if io.REG.names[int(V[z, x, g])] in ('grass_block', 'podzol', 'moss_block'): V[z, x, g] = DIRT
LF = B('oak_leaves', persistent='true', distance='7', waterlogged='false'); BUSH = set()
for z, x in order(BU > 0):
    if skip[z, x] or not same[z, x]: continue
    g = int(H[z, x])-Y0; K = s3.luts() if not BUSH else K
    if (z, x, g+1) in LOWER: continue
    for k in range(1, int(BU[z, x])+1):
        c = int(V[z, x, g+k])
        if not (K['A'][c] or K['SOFT'][c]): break
        V[z, x, g+k] = LF; BUSH.add((z, x, g+k))
K = s3.luts(); Garr = K['G']; floatfix = 0
def comps():
    P = np.array(list(LOWER)); key = (P[:, 0].astype(np.int64)*SX+P[:, 1])*NY+P[:, 2]; o = np.argsort(key); P, key = P[o], key[o]; A_, B_ = [], []
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                d_ = (dz*SX+dx)*NY+dy
                if d_ <= 0: continue
                j = np.searchsorted(key, key+d_); ok = (j < len(key)); ok[ok] = key[j[ok]] == (key+d_)[ok]; A_.append(np.nonzero(ok)[0]); B_.append(j[ok])
    a, b = np.concatenate(A_), np.concatenate(B_); n, lb = connected_components(coo_matrix((np.ones(len(a), np.int8), (a, b)), (len(P), len(P))), False); v = np.asarray(V[P[:, 0], P[:, 1], P[:, 2]]); u = np.asarray(V[P[:, 0], P[:, 1], P[:, 2]-1])
    lg = np.zeros(n, bool); lg[lb[K['LOG'][v]]] = True; tc = np.zeros(n, bool); tc[lb[Garr[u]]] = True; return P, lb, ~(lg & tc)
if LOWER:
    P, lb, bad = comps()
    for p in P[bad[lb]].tolist(): V[tuple(p)] = LOWER.pop(tuple(p)); floatfix += 1
    left = int(comps()[2].sum())
else: left = 0
K = s3.luts(); basebad = sum(not K['G'][V[a, b, c-1]] for a, b, c in BASEC if (a, b, c) in LOWER)
# 12/12 검토: 바뀐 땅 바깥 0–25칸 빈 잔디에 짧은 풀을 29% → 0(안쪽 테두리와 같은 양이 되게 맞춤) 으로 옅게
def nz(sig, sd): n = nd.gaussian_filter(np.random.default_rng(4500+sd).standard_normal((SZ, SX)).astype(np.float32), sig); return n/n.std()
K = s3.luts(); GRB = np.array([n == 'grass_block' for n in io.REG.names]); reach = 22+5*nz(12, 3); pg_ = 0.29*np.clip(1-OUTD/np.clip(reach, 8, 25), 0, 1)*np.clip(1+0.6*nz(4, 4), .1, 2); addg = (OUTD > 0) & (OUTD <= 25) & ~PROT & (np.random.default_rng(4502).random((SZ, SX)) < pg_); BOXD = np.zeros((SZ, SX), bool); ng = 0
for x0_, z0_, x1_, z1_ in json.load(open(HERE/'설치상자_1212d.json')): BOXD[max(z0_-8-BZ0, 0):max(z1_+9-BZ0, 0), max(x0_-8-BX0, 0):max(x1_+9-BX0, 0)] = True
BOXD[max(3068-BZ0, 0):max(3163-BZ0, 0), max(4698-BX0, 0):max(4778-BX0, 0)] = True      # 던전 2호 둘레 12칸
assert not (chg & BOXD).any()
PLN = (K['SOFT'] | K['DBL']) & ~np.array([n in ('snow', 'water') for n in io.REG.names]); cov0 = np.zeros((SZ, SX), bool); cov1 = cov0.copy(); isg = cov0.copy()
for z, x in order(need):
    c0, c1 = V0[z, x], V[z, x]; g0, g1 = int(gy[z, x]), int(NY-1-np.argmax(K['G'][c1][::-1]))
    if addg[z, x] and not BOXD[z, x] and GRB[c1[g1]] and c1[g1+1] == AIR and c1[g1+2] == AIR: V[z, x, g1+1] = SG; ng += 1
    isg[z, x] = GRB[V[z, x, g1]]; cov0[z, x] = PLN[c0[g0+1]]; cov1[z, x] = PLN[V[z, x, g1+1]]
INSD, near_out = nd.distance_transform_edt(D2, return_indices=True); near_in = nd.distance_transform_edt(~D2, return_distances=False, return_indices=True); ZI, XI = np.mgrid[0:SZ, 0:SX]; GC = {}
sd_ = lambda dz, dx: np.where(np.abs(dx) >= np.abs(dz), np.where(dx > 0, 1, 3), np.where(dz > 0, 2, 0)); so_, si_ = sd_(ZI-near_in[0], XI-near_in[1]), sd_(near_out[0]-ZI, near_out[1]-XI); ri, ro = (INSD > 0) & (INSD <= 10) & isg, (OUTD > 0) & (OUTD <= 10) & isg & ~PROT
for k, nm_ in enumerate(('북', '동', '남', '서')): GC[nm_] = [round(float(c[m].mean()), 3) if m.any() else None for c, m in ((cov0, ri & (si_ == k)), (cov0, ro & (so_ == k)), (cov1, ri & (si_ == k)), (cov1, ro & (so_ == k)))]
GC['전체'] = [round(float(c[m].mean()), 3) for c, m in ((cov0, ri), (cov0, ro), (cov1, ri), (cov1, ro))]
isup = np.array([p.get('half') == 'upper' for p in io.REG.props]); D_ = []; orphn = 0; leak = empty = bushempty = rockunder = floatgrass = gravempty = 0; names = np.array(io.REG.names); trk = np.zeros((SZ, SX), bool); ROCKA = np.isin(names, ROCKN); GRASSY = np.isin(names, ['grass_block', 'podzol', 'moss_block']); GRAV = np.isin(names, ['sand', 'red_sand', 'gravel']); PLANT = K['SOFT'] & (names != 'snow') | K['DBL']
BSH = np.array(list(BUSH)).reshape(-1, 3)
for z0, x0 in TL_:
    sl = (slice(z0, min(z0+256, SZ)), slice(x0, min(x0+256, SX))); v = np.array(V[sl]); v0 = V0[sl]; dbl = K['DBL'][v]; up = dbl & isup[v]; lo = dbl & ~isup[v]; orph = np.zeros(v.shape, bool); orph[..., 1:] = up[..., 1:] & ~lo[..., :-1]; orph[..., :-1] |= lo[..., :-1] & ~up[..., 1:]; orph &= nd.maximum_filter((v != v0).any(2), 1)[..., None]
    v[orph] = AIR; orphn += int(orph.sum()); V[sl] = v
for z0, x0 in TL_:
    a0, b0 = max(z0-1, 0), max(x0-1, 0); sl = (slice(a0, min(z0+257, SZ)), slice(b0, min(x0+257, SX))); v = np.asarray(V[sl]); v0 = np.asarray(V0[sl]); D = v != v0; cz, cx = z0-a0, x0-b0; core = np.zeros(v.shape[:2], bool); core[cz:cz+256, cx:cx+256] = True; wat = (v == WATER) & D; nb = np.zeros(v.shape, bool)
    for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): nb |= np.roll(wat, sh, ax)
    op = K['A'][v] | K['SOFT'][v]; leak += int((nb & op)[core].sum()+(wat[..., 1:] & K['A'][v[..., :-1]])[core].sum())
    cut = (v[..., 1:] != 0) & GRASSY[v[..., 1:]] & D.any(2)[..., None] & ROCKA[v[..., :-1]]; lowr = (H[sl] < G[sl])[..., None]; rockunder += int((cut & lowr)[core].sum())
    gr = GRAV[v[..., 1:]] & D[..., 1:] & (K['A'][v[..., :-1]] | K['SOFT'][v[..., :-1]]); gravempty += int(gr[core].sum())
    pl = PLANT[v[..., 1:]] & ~isup[v[..., 1:]] & D.any(2)[..., None] & K['A'][v[..., :-1]]; floatgrass += int((pl & ~K['LF'][v[..., 1:]])[core].sum())
    D &= core[..., None]; c = np.argwhere(D); D_.append(np.c_[c[:, 0]+a0, c[:, 1]+b0, c[:, 2], v0[D], v[D]])
E = np.concatenate(D_); zs, xs, ys, a, b = E.T; names = np.array(io.REG.names); ky = (zs*SX+xs)*NY+ys; kt = np.array([(p[0]*SX+p[1])*NY+p[2] for p in LOWER]); kb = np.array([(p[0]*SX+p[1])*NY+p[2] for p in BUSH]); T_, Bu = np.isin(ky, kt), np.isin(ky, kb); under = np.asarray(V[zs, xs, ys-1]); solid = ~T_ & ~Bu & ~K['A'][b]; empty = int((solid & K['A'][under]).sum()); bushempty = int((Bu & K['A'][under]).sum())
reg = collections.Counter(zip(((xs+BX0) >> 9).tolist(), ((zs+BZ0) >> 9).tolist())); ch = collections.defaultdict(set)
for X, Z in set(zip(((xs+BX0) >> 4).tolist(), ((zs+BZ0) >> 4).tolist())): ch[(X >> 5, Z >> 5)].add((X, Z))
ST = dict(들=F_, 읽은곳='사본 snap_1212d'+(' + 먼저 쓰는 들 '+','.join(PRE) if PRE else ''), 칸=len(E), 바꾼열=done, 건너뛴열=int(skip.sum()), 나무=dict(설계=len(trees), 놓음=placed, 막힘=blocked, 자리달라뺌=gone), 꽃풀=fl, 밑동채운칸=basefill, 밑동틈별={str(k): v for k, v in sorted(basegap.items())}, 뜬밑동_남음=int(basebad), 바깥풀더함=ng, 풀덮개_전안10_전밖10_후안10_후밖10=GC, 뜬나무조각_걷음=floatfix, 뜬나무덩어리_남음=left, 밑이빈땅칸=empty, 모래자갈밑빈칸=gravempty, 깎은자리_잔디밑돌=rockunder, 뜬풀=floatgrass, 밑재질바꿈=undert, 밑이빈덤불칸=bushempty, 물샘칸=leak, 반쪽식물_걷음=orphn,
          자작=int(sum('birch' in n for n in names[b].tolist())), 지킬곳바뀐칸=int(PROT[zs, xs].sum()), 높이범위=[int(ys.min()+Y0), int(ys.max()+Y0)], 원래윗면=dict(topc.most_common()), 종류별=dict(땅=int((~T_ & ~Bu).sum()), 나무칸=int(T_.sum()), 덤불칸=int(Bu.sum())), 리전={f'r.{k[0]}.{k[1]}.mca': dict(칸=v, 청크=len(ch[k])) for k, v in sorted(reg.items())}, 후블록=dict(collections.Counter(names[b].tolist()).most_common(24)))
used = np.unique(np.concatenate([a, b])); mp = np.zeros(len(names), np.int32); mp[used] = np.arange(len(used))
np.savez_compressed(HERE/f'칸3_{F_}.npz', x=(xs+BX0).astype(np.int32), y=(ys+Y0).astype(np.int16), z=(zs+BZ0).astype(np.int32), 전=mp[a].astype(np.int16), 후=mp[b].astype(np.int16), pal=np.array([io.REG.keys[i] for i in used]), 읽은곳='사본')
json.dump(ST, open(HERE/f'칸3_{F_}_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(json.dumps(ST, ensure_ascii=False))
