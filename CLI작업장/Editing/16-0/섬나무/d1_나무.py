"""세 섬 나무 무리 설계(세계 쓰기 0). 울라울라 d2_나무.py 방식: 굽은 잡음 장(두 크기 섞음)으로 무리 땅을 고르고, 무리 안 6–9칸·무리 밖 드문드문 밑동,
15-2 나무 도감(자작·특수 뺌) 모양을 돌려 씀. 섬별 주 수종: 아칼라 정글, 멜레멜레 진달래(참나무 줄기+진달래 잎), 포니 아카시아(우산형 모양에 아카시아 원목·잎).
python -I -X utf8 d1_나무.py <아칼라|멜레멜레|포니>  → Vn_<섬>.npy, 나무_<섬>.json, 숲_<섬>.npz"""
import sys; sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\섬나무')
import n0, numpy as np, json, random, math, collections
from scipy import ndimage as nd
C = n0.C; io = n0.io; s3 = n0.s3; NM = sys.argv[1]
SEED = {'아칼라': 6101, '멜레멜레': 6202, '포니': 6303}[NM]
V, X0, Z0, BIO, bn = n0.load(NM); HY, SZ, SX = V.shape
r = np.load(C.HERE/f'길_{NM}.npz'); assert tuple(r['origin']) == (X0, Z0), '섬2 길 원점 다름'
info2 = json.load(open(C.HERE/f'수치_{NM}.json', encoding='utf8'))
s3.load_lib(); LIB = s3.LIB; N = io.REG.names; K = s3.luts(); rnd = random.Random(SEED)
# ---------- 층 ----------
natl = K['NATL'].copy()
for i, n in enumerate(N):
    if n in ('water', 'lava', 'dirt_path', 'farmland', 'cobblestone', 'mossy_cobblestone', 'netherrack'): natl[i] = False
watb = np.array([n in ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column') for n in N])
nat = natl[V]; gi = HY-1-np.argmax(nat[::-1], 0); gi[~nat.any(0)] = 0; G = gi+C.YLO
yy3 = np.arange(HY)[:, None, None]
solid = ~(K['A'] | K['LF'] | K['LOG'] | K['SOFT'] | K['EX'] | watb)[V]
si = HY-1-np.argmax(solid[::-1], 0); si[~solid.any(0)] = 0
wv = watb[V]; wi = HY-1-np.argmax(wv[::-1], 0); wi[~wv.any(0)] = -1
WATC = wi > si
ART = solid & ~nat & (yy3 > gi[None]-6); ARTC = ART.any(0)
LAND = ~WATC & (si+C.YLO >= 62)
lab, n_ = nd.label(nd.binary_dilation(LAND, iterations=10)); a2 = np.load(C.HERE/f'분석_{NM}.npz'); ISL = lab == np.bincount(lab[a2['ISL'] & (lab > 0)]).argmax(); LAND &= ISL
# 섬2가 쓴 칸(길 노면·등·담장) 열 → 길/등으로 따로 셈, 나머지 인공 = 건물·부두·협곡 구조물
S2 = np.zeros((SZ, SX), bool)
for c in json.load(open(C.HERE/f'{NM}_칸.json', encoding='utf8')): S2[c['z']-Z0, c['x']-X0] = True
PATH = r['PAINT'] | r['CENTER']
lampm = np.zeros((SZ, SX), bool)
for x, y, z in r['lamps']: lampm[z-Z0, x-X0] = True
LAMPC = lampm | (S2 & ~PATH)          # 등 기둥·담장
BLD = ARTC & ~nd.binary_dilation(S2, iterations=1)
DG = (ART & np.array([n.endswith('_door') or 'glass' in n for n in N])[V]).any(0)   # 문·창
PBOX = np.zeros((SZ, SX), bool); nbox = 0
MV = {m['섬']: m for m in json.load(open(C.WS/'QA/16-0/섬과높이_적용목록.json', encoding='utf8'))}.get(NM)   # 섬 옮기기(12/11 오전) 뒤 설치 상자 자리
def fwd(x, z):
    k, tx, tz = MV['k'], MV['tx'], MV['tz']
    return [(x+tx, z+tz), (-z+tx, x+tz), (-x+tx, -z+tz), (z+tx, -x+tz)][k]
BOXES = []
for p in C.placed():
    x1, z1, x2, z2 = p['box']; BOXES.append((x1, z1, x2, z2, '기록 그대로'))
    if MV:
        a = fwd(x1, z1); b = fwd(x2, z2); BOXES.append((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]), '섬 옮김 적용'))
nbox = collections.Counter()
for x1, z1, x2, z2, why in BOXES:
    if x2 < X0 or z2 < Z0 or x1 >= X0+SX or z1 >= Z0+SZ: continue
    PBOX[max(0, z1-Z0):min(SZ, z2-Z0+1), max(0, x1-X0):min(SX, x2-X0+1)] = True; nbox[why] += 1
nbox = dict(nbox)
EXMODE = sys.argv[2] if len(sys.argv) > 2 else '벼랑'
EXCL = np.zeros((SZ, SX), bool)
if NM == '포니' and EXMODE == '24': EXCL = r['EXCL'].copy()        # 섬2 길 규칙과 같은 협곡 둘레 24칸
elif NM == '포니':          # 협곡 바닥(Y78↓, 바다 12칸 밖, 800칸↑ 중 폭 20칸 안팎의 좁은 골) 둘레 4칸 + 벼랑 끝(4칸 안 낙차 7↑) 5칸
    dS0 = nd.distance_transform_edt(LAND | ~WATC); FL = LAND & (G <= 78) & (dS0 > 12)
    lf, nf = nd.label(FL); szf = nd.sum(FL, lf, range(1, nf+1)); FL = np.isin(lf, 1+np.nonzero(szf >= 800)[0])
    dr0 = G - nd.minimum_filter(np.where(LAND, G, 62), size=9)
    BROAD = nd.binary_opening(FL, iterations=10); FL &= ~nd.binary_dilation(BROAD, iterations=3)          # 넓은 낮은 풀밭(서·남쪽 Y65–78)은 협곡이 아님 → 좁은 골만
    EXCL = nd.binary_dilation(FL, iterations=4) | (nd.distance_transform_edt(~(LAND & (dr0 > 6))) <= 5)
    EXCL &= LAND
dA = nd.distance_transform_edt(~BLD); dB = nd.distance_transform_edt(~PBOX); dP = nd.distance_transform_edt(~PATH); dL = nd.distance_transform_edt(~LAMPC); dD = nd.distance_transform_edt(~DG)
sea = WATC; dS = nd.distance_transform_edt(~sea)
Gf = G.astype(float); gz, gx = np.gradient(Gf); SL = np.hypot(gx, gz)
drop = G - nd.minimum_filter(np.where(LAND, G, 62), size=9)          # 4칸 안 낙차 = 벼랑 끝
TOP = np.array(N)[np.take_along_axis(V, gi[None], 0)[0]]
above = np.array(N)[np.take_along_axis(V, np.clip(gi+1, 0, HY-1)[None], 0)[0]]
FLOWERS = {'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'sunflower', 'lilac', 'rose_bush', 'peony', 'torchflower', 'pink_petals', 'wildflowers'}
flw = np.isin(above, list(FLOWERS)) | np.char.endswith(above.astype(str), '_tulip')
fden = nd.uniform_filter(flw.astype(float), 15)
POI = np.zeros((SZ, SX), bool)
for p in info2['볼거리']: POI[p['z']-Z0, p['x']-X0] = True
dPOI = nd.distance_transform_edt(~POI)
natland = LAND & ~ARTC & ~PATH
ELIG = natland & (TOP == 'grass_block') & (dA > 7) & (dB > 6) & (dP > 3.5) & (dL > 3) & (SL < 1.2) & (drop <= 3) & (dS > 10) & ~EXCL & (dPOI > 12)
GELIG = ELIG & (fden < 0.22)          # 꽃밭 한가운데는 무리로 덮지 않음(멜레멜레 꽃밭)
def field(sig, seed):
    f = nd.gaussian_filter(np.random.default_rng(seed).random((SZ, SX)), sig); return (f-f.min())/(f.max()-f.min())
F = 0.7*field(17, SEED+1)+0.3*field(7, SEED+2)
target = (0.27 if NM == '포니' else 0.19)*natland.sum();          # 포니는 협곡·벼랑 둘레(땅의 절반)를 비우므로 남은 고원에 무리를 더 둠
vals =np.sort(F[GELIG])[::-1]; k_ = int(min(len(vals)-1, target)); thr = vals[k_]
GROVE = GELIG & (F > thr); GROVE = nd.binary_opening(GROVE, iterations=2)
lb, nl = nd.label(GROVE); sz_ = nd.sum(GROVE, lb, range(1, nl+1)); GROVE &= np.isin(lb, 1+np.nonzero(sz_ >= 150)[0])
core = np.clip((F-thr)/(F[GELIG].max()-thr), 0, 1)
print(NM, '땅', int(natland.sum()), '심을 수 있는', int(ELIG.sum()), '무리', int(GROVE.sum()), f'{100*GROVE.sum()/natland.sum():.1f}%', '설치상자', nbox)
# ---------- 도감 수종 ----------
def bset(t): return {N[int(i)] for i in np.unique(LIB[t]['b'])}
BAD = ('jungle', 'acacia', 'mangrove', 'cherry', 'pale_oak', 'birch', 'crimson', 'warped', 'azalea', 'spruce')
OAKSET = {'oak_log', 'oak_wood', 'oak_leaves'}; JSET = {'jungle_log', 'jungle_wood', 'jungle_leaves', 'cocoa'}
POOL = collections.defaultdict(list)
for t, d in LIB.items():
    if d['special']: continue
    b = bset(t); cl = d['cls']
    if d['fam'] in ('oak', 'dark') and d['shape'] in ('둥근형', '우산형(넓게 퍼짐)') and cl in ('소', '중', '대') and not any(any(x in n for x in BAD) for n in b):
        POOL[(d['fam'], cl)].append((t, None))
    if d['fam'] == 'dead' and cl in ('소', '중', '대') and d['h'] <= 20: POOL[('dead', cl)].append((t, None))
    if d['fam'] == 'jungle' and cl in ('소', '중', '대') and b <= JSET and d['h'] <= 20: POOL[('jungle', cl)].append((t, None))
    # 아카시아: 넓게 퍼진 모양(참나무 우산형 대, 정글 우산형 중)과 작은 참나무에 아카시아 원목·잎
    if d['shape'] == '우산형(넓게 퍼짐)' and ((d['fam'] == 'oak' and cl == '대' and b <= OAKSET and d['h'] <= 20) or (d['fam'] == 'jungle' and cl == '중' and b <= JSET)): POOL[('acacia', cl)].append((t, 'acacia'))
    if d['fam'] == 'oak' and cl == '소' and b <= OAKSET: POOL[('acacia', '소')].append((t, 'acacia')); POOL[('azalea', '소')].append((t, 'azalea'))
    # 진달래: 둥근 참나무 소·중(높이 12 이하)에 진달래·꽃 진달래 잎
    if d['fam'] == 'oak' and d['shape'] == '둥근형' and cl == '중' and b <= OAKSET and d['h'] <= 12: POOL[('azalea', '중')].append((t, 'azalea'))
print({f'{k[0]}·{k[1]}': len(v) for k, v in sorted(POOL.items())})
def leafst(name, i):
    pr = dict(io.REG.props[i]); pr['persistent'] = 'true'; pr.setdefault('distance', '7'); pr.setdefault('waterlogged', 'false'); return io.REG.get('minecraft:'+name, **pr)
def keep(name, i): return io.REG.get('minecraft:'+name, **dict(io.REG.props[i]))
CV = {}
def conv(i, mode, rr):
    i = int(i); n = N[i]
    if mode is None:
        return leafst(n, i) if n.endswith('_leaves') else i
    if mode == 'acacia':
        if n == 'cocoa': return io.AIR
        for a, b in (('oak_log', 'acacia_log'), ('oak_wood', 'acacia_wood'), ('jungle_log', 'acacia_log'), ('jungle_wood', 'acacia_wood')):
            if n == a: return keep(b, i)
        if n.endswith('_leaves'): return leafst('acacia_leaves', i)
        return i
    if mode == 'azalea':
        if n.endswith('_leaves'): return leafst('flowering_azalea_leaves' if rr < 0.33 else 'azalea_leaves', i)
        return i
SP = {'아칼라': dict(main='jungle', g=[('jungle', .55), ('oak', 1.0)], o=[('jungle', .5), ('oak', 1.0)]),
      '멜레멜레': dict(main='azalea', g=[('azalea', .5), ('oak', .9), ('dark', 1.0)], o=[('azalea', .6), ('oak', 1.0)]),
      '포니': dict(main='acacia', g=[('acacia', .55), ('oak', .9), ('dead', 1.0)], o=[('acacia', .45), ('dead', .8), ('oak', 1.0)])}[NM]
def pick(lst):
    x = rnd.random()
    for f, c in lst:
        if x < c: return f
    return lst[-1][0]
# ---------- 밑동 자리 ----------
pts = []; grid = {}
def far(i, j, dmin):
    c = (i//10, j//10)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            for (pi, pj) in grid.get((c[0]+di, c[1]+dj), ()):
                if math.hypot(pi-i, pj-j) < dmin: return False
    return True
cand = list(zip(*np.nonzero(GROVE))); rnd.shuffle(cand)
for i, j in cand:
    if far(i, j, 9.5-3.5*core[i, j]+rnd.uniform(-1, 1.5)): pts.append((i, j, True)); grid.setdefault((i//10, j//10), []).append((i, j))
cand = list(zip(*np.nonzero(ELIG & ~nd.binary_dilation(GROVE, iterations=4)))); rnd.shuffle(cand); n_out = 0; NOUT = max(30, int(0.22*len(pts)))
for i, j in cand[::5]:
    if n_out < NOUT and far(i, j, 24+rnd.uniform(0, 30)): pts.append((i, j, False)); grid.setdefault((i//10, j//10), []).append((i, j)); n_out += 1
print('밑동 후보', len(pts), '무리 밖', n_out)
# 잎·가지가 들어가면 안 되는 열
NOCAN = (dA <= 3) | (dB <= 3) | (dL <= 3) | PATH | (dD <= 5) | ~LAND | WATC | EXCL
SOIL = np.array([n in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt') for n in N])
DIRT = io.REG.get('minecraft:dirt')
Vp = V.copy(); placed = []; st = collections.Counter(); USE = collections.Counter(); base_cells = []
for (i, j, ingrove) in pts:
    K = s3.luts(); SOIL = np.array([n in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt') for n in N])
    fam = pick(SP['g'] if ingrove else SP['o'])
    c_ = rnd.random(); cls = ('소' if c_ < 0.25 else '중' if c_ < 0.80 else '대') if ingrove and core[i, j] > 0.25 else ('소' if c_ < 0.35 else '중')
    cands = POOL.get((fam, cls)) or POOL.get((fam, '중')) or POOL[('oak', '중')]
    cands = sorted(rnd.sample(cands, min(6, len(cands))), key=lambda t: USE[t[0]]); ok = False
    for t, mode in cands[:4]:
        dl = LIB[t]; rr = rnd.randrange(4); vx, vz, vb = s3.variant(t, rr); islog = K['LOG'][vb]
        gy = gi[i, j]; Xl = vx+j; Zl = vz+i; Yl = dl['y']+gy+1
        if (Xl < 0).any() or (Xl >= SX).any() or (Zl < 0).any() or (Zl >= SZ).any() or (Yl >= HY).any(): st['상자밖'] += 1; continue
        if NOCAN[Zl, Xl].any(): st['건물·길·등·물 가까움'] += 1; continue
        cur = V[Yl, Zl, Xl]
        if (K['LF'][cur] | K['LOG'][cur]).sum() > 0.04*len(cur): st['나무겹침'] += 1; continue
        if (islog & ~(K['A'][cur] | K['SOFT'][cur] | K['LF'][cur])).any(): st['줄기막힘'] += 1; continue
        free = K['A'][cur] | K['SOFT'][cur] | (K['LF'][cur] & islog)
        if (~free & ~islog).sum() > 0.15*max(1, (~islog).sum()): st['잎막힘'] += 1; continue
        bl = (dl['y'] == 0) & islog; fill = []; soil = []; bad = False
        for xx, zz, bb in zip(Xl[bl], Zl[bl], vb[bl]):
            yy = gy; n__ = 0
            while yy > 0 and not K['G'][V[yy, zz, xx]] and n__ < 3:
                if not (K['A'][V[yy, zz, xx]] or K['SOFT'][V[yy, zz, xx]]): bad = True; break
                fill.append((yy, zz, xx, bb)); yy -= 1; n__ += 1
            if bad or not SOIL[V[yy, zz, xx]]: bad = True; break
            soil.append((yy, zz, xx))
        if bad: st['밑동 밑 흙 아님'] += 1; continue
        Yi, Zi, Xi, Bi = Yl[free], Zl[free], Xl[free], vb[free]
        dbl = K['DBL'][V[Yi, Zi, Xi]]
        for yy, zz, xx in zip(Yi[dbl], Zi[dbl], Xi[dbl]):
            for oy in (-1, 1):
                y2 = yy+oy
                if 0 <= y2 < HY and K['DBL'][V[y2, zz, xx]] and N[V[y2, zz, xx]] == N[V[yy, zz, xx]]: V[y2, zz, xx] = io.AIR
        V[Yi, Zi, Xi] = np.array([conv(b, mode, rnd.random()) for b in Bi])
        for (yy, zz, xx, bb) in fill: V[yy, zz, xx] = conv(bb, mode, 0)
        for (yy, zz, xx) in soil:
            if N[V[yy, zz, xx]] == 'grass_block': V[yy, zz, xx] = DIRT; base_cells.append((yy, zz, xx))
        USE[t] += 1; kind = {'acacia': 'acacia', 'azalea': 'azalea'}.get(mode, dl['fam'])
        placed.append(dict(x=int(j+X0), y=int(G[i, j]+1), z=int(i+Z0), t=t, 수종=kind, cls=dl['cls'], h=dl['h'], 숲=bool(ingrove))); ok = True; break
    if not ok: st['못심음'] += 1
K = s3.luts(); SOIL = np.array([n in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt') for n in N]); newm = V != Vp
# 줄기에 이어지지 않은 새 잎 걷기 → 뜬 잎 검사
def holds(V):
    TL = K['LOG'][V] | K['LF'][V]; lab, n = nd.label(TL, np.ones((3, 3, 3), bool)); hl = np.zeros(n+1, bool); hl[np.unique(lab[K['LOG'][V]])] = True; hl[0] = True; return K['LF'][V] & ~hl[lab]
orph = holds(V) & newm; V[orph] = Vp[orph]; newm = V != Vp
# 이웃 나무 잎에 막혀 이음 칸이 빠진 가지 조각(밑이 흙이 아닌 작은 덩어리)은 통째로 걷음
lb3, n3 = nd.label(newm & ~K['A'][V] & (V != DIRT), np.ones((3, 3, 3), bool)); cut = 0
for i3, sl in enumerate(nd.find_objects(lb3)):
    m = lb3[sl] == i3+1; lg = m & K['LOG'][V[sl]]
    if lg.any():
        yy, zz, xx = np.nonzero(lg); k = np.argmin(yy); by, bz, bx = yy[k]+sl[0].start, zz[k]+sl[1].start, xx[k]+sl[2].start
        if SOIL[V[by-1, bz, bx]]: continue
    if m.sum() <= 120: sub = V[sl]; sub[m] = Vp[sl][m]; cut += int(m.sum())
orph = orph | False; newm = V != Vp
orph2 = holds(V) & newm; V[orph2] = Vp[orph2]; newm = V != Vp; cut += int(orph2.sum())
float_leaf_new = int((holds(V) & newm).sum()); float_leaf_all = int(holds(V).sum()); float_leaf_before = int(holds(Vp).sum())
logm = K['LOG'][V] & newm; ll, ln = nd.label(newm & ~K['A'][V] & (V != DIRT), np.ones((3, 3, 3), bool)); float_tree = 0
for sl_i, sl in enumerate(nd.find_objects(ll)):
    m = (ll[sl] == sl_i+1) & K['LOG'][V[sl]]
    if not m.any(): continue
    yy, zz, xx = np.nonzero(m); k = np.argmin(yy); by, bz, bx = yy[k]+sl[0].start, zz[k]+sl[1].start, xx[k]+sl[2].start
    if not SOIL[V[by-1, bz, bx]]: float_tree += 1
treecol = ((K['LOG'][V] | K['LF'][V]) & newm).any(0)
birch = int(K['BIR'][V[newm]].sum())
canopy = (K['LF'][V] & (yy3 > gi[None])).any(0); canopy0 = (K['LF'][Vp] & (yy3 > gi[None])).any(0)
nl_ = natland
ti = np.array([(p['x']-X0, p['z']-Z0) for p in placed])
info = dict(섬=NM, 협곡제외=EXMODE if NM == '포니' else '-', 협곡제외칸=int(EXCL.sum()), 협곡밖땅덮개=round(100*float(canopy[natland & ~EXCL].mean()), 1), 그루=len(placed), 수종=dict(collections.Counter(p['수종'] for p in placed)), 크기=dict(collections.Counter(p['cls'] for p in placed)), 숲안=sum(p['숲'] for p in placed), 숲밖=sum(not p['숲'] for p in placed),
            쓴도감나무=len(USE), 덮개전=round(100*float(canopy0[nl_].mean()), 1), 덮개후=round(100*float(canopy[nl_].mean()), 1), 무리안덮개=round(100*float(canopy[GROVE].mean()), 1), 무리땅비율=round(100*float(GROVE.sum()/nl_.sum()), 1),
            줄기없는잎걷음=int(orph.sum()), 끊긴가지걷음칸=cut, 새뜬잎=float_leaf_new, 뜬잎_전=float_leaf_before, 뜬잎_후=float_leaf_all, 밑빈나무=float_tree, 자작=birch,
            길위나무열=int((treecol & PATH).sum()), 등3칸안나무열=int((treecol & (dL <= 3)).sum()), 문창5칸안나무열=int((treecol & (dD <= 5)).sum()), 건물3칸안나무열=int((treecol & (dA <= 3)).sum()), 설치상자3칸안=int((treecol & (dB <= 3)).sum()),
            협곡둘레나무열=int((treecol & EXCL).sum()), 물위나무열=int((treecol & WATC).sum()),
            밑동최소거리=dict(건물=round(float(dA[ti[:, 1], ti[:, 0]].min()), 1), 설치상자=round(float(dB[ti[:, 1], ti[:, 0]].min()), 1), 길=round(float(dP[ti[:, 1], ti[:, 0]].min()), 1), 등=round(float(dL[ti[:, 1], ti[:, 0]].min()), 1), 물=round(float(dS[ti[:, 1], ti[:, 0]].min()), 1), 볼거리=round(float(dPOI[ti[:, 1], ti[:, 0]].min()), 1)),
            밑동_최대낙차4칸=int(drop[ti[:, 1], ti[:, 0]].max()), 밑동아래흙으로=len(base_cells), 건너뜀이유=dict(st), 바뀐칸=int(newm.sum()),
            바뀐블록=dict(collections.Counter(np.array(N)[V[newm]]).most_common(10)), 설치상자수=nbox)
print(json.dumps(info, ensure_ascii=False))
json.dump(dict(수치=info, 나무=placed), open(n0.HERE/f'나무_{NM}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(n0.HERE/f'숲_{NM}.npz', GROVE=GROVE, canopy=canopy, ELIG=ELIG, G=G.astype(np.int16), LAND=LAND, PATH=PATH, BLD=BLD, PBOX=PBOX, EXCL=EXCL, origin=np.array([X0, Z0]))
n0.saveVn(NM, V)
