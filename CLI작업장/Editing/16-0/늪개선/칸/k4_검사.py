"""16-0 늪 개선 A·B 칸 목록 자기 검사(읽기만). 정본 창을 읽어 A → B 순서로 칸을 얹은 뒤 잰다.
→ 늪칸_검사.json"""
import sys, json, math, collections, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
HERE = Path(__file__).resolve().parent; UP = HERE.parent
A = json.load(open(HERE/'늪물길_칸.json', encoding='utf8'))['칸']; B = json.load(open(HERE/'늪숲_칸.json', encoding='utf8'))['칸']
nm = lambda k: k.split('[')[0].replace('minecraft:', '')
R = {}
# 1) 겹침
ka = {(c['x'], c['y'], c['z']) for c in A}; kb = {(c['x'], c['y'], c['z']) for c in B}
R['A_B_같은칸'] = len(ka & kb)
colA = {(c['x'], c['z']) for c in A}
near1 = {(x+dx, z+dz) for (x, z) in colA for dx in (-1, 0, 1) for dz in (-1, 0, 1)}
R['B칸_A열과둘레1칸안'] = sum(1 for c in B if (c['x'], c['z']) in near1)
R['B칸_A열과둘레1칸안_종류'] = dict(collections.Counter(nm(c['후']) for c in B if (c['x'], c['z']) in near1))
# 2) 창마다 얹어 3D 검사
allc = {}
for c in A: allc[(c['x'], c['y'], c['z'])] = ('A', c['전'], c['후'])
for c in B: allc[(c['x'], c['y'], c['z'])] = ('B', c['전'], c['후'])
tiles = sorted({(x//128, z//128) for (x, y, z) in allc})
st = collections.Counter(); ex = collections.defaultdict(list); t0 = time.time()
def gid(k): return io.REG.get(k.split('[')[0], **(dict(p.split('=') for p in k[k.index('[')+1:-1].split(',')) if '[' in k else {}))
for (tx, tz) in tiles:
    V0, (OX, OZ) = L.read_box(tx*128-8, tz*128-8, tx*128+135, tz*128+135)
    V = V0.copy(); SRC = np.zeros(V.shape, np.int8); HY, HZ, HX = V.shape
    for (x, y, z), (s, a, b) in allc.items():
        if OX <= x < OX+HX and OZ <= z < OZ+HZ:
            if io.REG.keys[int(V[y+64, z-OZ, x-OX])] != a: st['전다름'] += 1
            V[y+64, z-OZ, x-OX] = gid(b); SRC[y+64, z-OZ, x-OX] = 1 if s == 'A' else 2
    N = io.REG.names; n0 = len(N)
    AIR = np.array([n in ('air', 'cave_air') for n in N]); WAT = np.array([n == 'water' for n in N])
    WL = np.array([io.REG.props[i].get('waterlogged') == 'true' for i in range(n0)])
    LF = np.array([n.endswith('_leaves') for n in N]); LOG = np.array([n.endswith(('_log', '_wood')) or n in ('mangrove_roots', 'muddy_mangrove_roots') for n in N])
    PERS = np.array([io.REG.props[i].get('persistent') == 'true' for i in range(n0)])
    PLANT = np.array([n in ('short_grass', 'fern', 'large_fern', 'moss_carpet', 'firefly_bush', 'bush', 'blue_orchid', 'lily_pad', 'tall_grass', 'vine', 'dandelion', 'poppy',
                            'leaf_litter', 'pink_petals', 'wildflowers', 'sugar_cane', 'brown_mushroom', 'red_mushroom', 'dead_bush') or n.endswith('_sapling') for n in N])
    SOLID = ~(AIR | WAT | PLANT | LF)
    inner = np.zeros(V.shape, bool); inner[:, tz*128-OZ:tz*128-OZ+128, tx*128-OX:tx*128-OX+128] = True
    # A 물 샘: 새 물 칸 4방·아래가 물/물잠김/단단함
    nw = (SRC == 1) & WAT[V] & inner
    ok = WAT[V] | WL[V] | SOLID[V]
    leak = np.zeros_like(nw)
    for ax, sh in ((2, 1), (2, -1), (1, 1), (1, -1), (0, -1)):
        leak |= nw & ~np.roll(ok, -sh, ax)
    st['A_물샘칸'] += int(leak.sum())
    if leak.any(): ex['물샘'] += [(int(x+OX), int(y-64), int(z+OZ)) for y, z, x in zip(*np.nonzero(leak))][:5]
    # A 하늘 트임: 새 물 열 위가 모두 공기
    wz, wx = np.nonzero(nw.any(0))
    for z, x in zip(wz, wx):
        col = V[:, z, x]; top = 66+64
        if not AIR[col[top+1:]].all(): st['A_물위막힘열'] += 1; ex['물위막힘'].append((int(x+OX), int(z+OZ)))
    st['A_새물칸'] += int(nw.sum())
    # B 나무: 새 잎 persistent, 줄기 없는 잎(26방 덩어리에 원목 없음)
    nl = (SRC == 2) & LF[V] & inner
    st['B_새잎'] += int(nl.sum()); st['B_새잎_persistent아님'] += int((nl & ~PERS[V]).sum())
    TL = LOG[V] | LF[V]; lab, n = nd.label(TL, np.ones((3, 3, 3), bool))
    has = np.zeros(n+1, bool); has[np.unique(lab[LOG[V]])] = True
    orph = nl & ~has[lab]; st['B_줄기없는잎'] += int(orph.sum())
    # 뜬 칸: 새 원목·뿌리 덩어리 중 땅(단단·비나무)에 닿지 않는 것
    nlog = (SRC == 2) & LOG[V]
    if nlog.any():
        lab2, n2 = nd.label(LOG[V], np.ones((3, 3, 3), bool))
        ground = SOLID[V] & ~LOG[V]
        touch = np.zeros(n2+1, bool); gd = nd.binary_dilation(ground, np.ones((3, 3, 3), bool)) & LOG[V]; touch[np.unique(lab2[gd])] = True
        fl = nlog & inner & ~touch[lab2]; st['B_뜬줄기칸'] += int(fl.sum())
        if fl.any(): ex['뜬줄기'] += [(int(x+OX), int(y-64), int(z+OZ)) for y, z, x in zip(*np.nonzero(fl))][:5]
    # 맹그로브 뿌리 맨 아래 칸: 밑이 진흙·물 바닥(진흙/흙/점토)인지, 뿌리 기둥이 물을 지나거나 진흙에 닿는지
    rt = (SRC == 2) & (np.array([n == 'mangrove_roots' for n in N])[V]) & inner
    below = np.roll(V, 1, 0)
    bot = rt & ~np.array([n == 'mangrove_roots' for n in N])[below]
    for y, z, x in zip(*np.nonzero(bot)):
        bn = N[V[y-1, z, x]]; wet = WL[V[y, z, x]] or N[V[y-1, z, x]] == 'water'
        st['B_뿌리끝'] += 1
        if bn in ('mud', 'muddy_mangrove_roots', 'clay') or wet: st['B_뿌리끝_진흙물'] += 1
        else: st['B_뿌리끝_그밖_'+bn] += 1
    # 수련: 바로 밑 물 근원, 위 공기
    ly = (SRC == 2) & np.array([n == 'lily_pad' for n in N])[V] & inner
    for y, z, x in zip(*np.nonzero(ly)):
        st['B_수련'] += 1
        if not (N[V[y-1, z, x]] == 'water' and io.REG.props[V[y-1, z, x]].get('level') == '0' and AIR[V[y+1, z, x]]): st['B_수련_자리나쁨'] += 1
    # 덮개: 밑이 단단한 흙 계열, 원래 칸 공기
    cv = (SRC == 2) & PLANT[V] & ~np.array([n in ('lily_pad', 'vine') for n in N])[V] & inner
    for y, z, x in zip(*np.nonzero(cv)):
        st['B_덮개'] += 1
        b = N[V[y-1, z, x]]
        if b == 'large_fern': continue
        if b not in ('grass_block', 'mud', 'moss_block', 'podzol', 'dirt', 'coarse_dirt', 'rooted_dirt'): st['B_덮개_밑나쁨_'+b] += 1
        if not AIR[V0[y, z, x]]: st['B_덮개_원래공기아님'] += 1
    print(tx, tz, f'{time.time()-t0:.0f}s', flush=True)
R.update(dict(st)); R['예'] = {k: v[:10] for k, v in ex.items()}
# 3) 나무 간격(B1)·크기
P = json.load(open(HERE/'늪숲_그루.json', encoding='utf8'))
XY = np.array([[p['x'], p['z']] for p in P], float); dd, _ = cKDTree(XY).query(XY, 2)
R['그루_최근접'] = dict(최소=float(dd[:, 1].min()), 중앙=float(np.median(dd[:, 1])), 표준편차=round(float(dd[:, 1].std()), 2))
# 무리 안 R: 무리 = 12칸 안 이웃 이어진 덩어리(5그루↑), 볼록 껍질 넓이로
from scipy.spatial import ConvexHull
tr = cKDTree(XY); pairs = tr.query_pairs(12)
par = list(range(len(XY)))
def f(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for a, b in pairs: par[f(a)] = f(b)
grp = collections.defaultdict(list)
for i in range(len(XY)): grp[f(i)].append(i)
rs = []
for g in grp.values():
    if len(g) < 8: continue
    pp = XY[g]; ar = ConvexHull(pp).volume; d2, _ = cKDTree(pp).query(pp, 2)
    rs.append(float(d2[:, 1].mean()/(0.5/math.sqrt(len(g)/ar))))
R['무리수_8그루이상'] = len(rs); R['무리안_R_중앙'] = round(float(np.median(rs)), 2) if rs else None
R['외톨이(12칸안 이웃 없음)'] = sum(1 for g in grp.values() if len(g) == 1)
json.dump(R, open(HERE/'늪칸_검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False))
