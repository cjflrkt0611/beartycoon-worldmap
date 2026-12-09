"""독립 검토 2: 고목 보호·고목 둘레 새 나무(B) 요청 충족. 세계 쓰기 0. 결과 → r2_결과.json, 그림 r2_*.png
상자 x790–1309, z2640–3119 한 번에 읽어 A→B 얹음.
잼: 고목 원목(09-2 elder_wood 516,677칸)·고목 덩어리(원목+붙은 잎·덩굴) 바뀜, 새 나무↔고목 거리, 새 나무↔기존 나무 거리,
    엘프 마을 설치 건물 상자 안/둘레, 조명 나무 비율·발광석, 수관 아래(머리 위 고목) 비율, 같은 설계 거리·되풀이, 창 경계 줄.
python -I -X utf8 r2_고목.py"""
import sys, os, json, re, glob, collections, importlib.util, time
import numpy as np, scipy.ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
t0 = time.time()
def P(*a): print(f'[{time.time()-t0:6.0f}s]', *a, flush=True)
def load(fs):
    out = []
    for f in fs: out += json.load(open(f, encoding='utf8'))['칸']
    return out
A = load([os.path.join(H, 'plan_엘프가는나무빼기.json')]); B = load(sorted(glob.glob(os.path.join(H, 'plan_고목_[0-9]*.json'))))
X0b, Z0b, X1b, Z1b = 790, 2640, 1309, 3119
V0, (OX, OZ) = L.read_box(X0b, Z0b, X1b, Z1b); HY, HZ, HX = V0.shape
P('읽음', V0.shape, OX, OZ)
V = V0.copy(); LB = np.zeros(V.shape, np.int8)
nA = 0
for c in A:
    x, z = c['x'] - OX, c['z'] - OZ
    if 0 <= x < HX and 0 <= z < HZ: V[c['y'] + 64, z, x] = S.pkey(c['후']); LB[c['y'] + 64, z, x] = 1; nA += 1
VA = V.copy()
TID = {}   # 칸 → 나무 번호
rx = re.compile(r'심음 (t\d+) .*\((-?\d+),(-?\d+)\)')
trees = collections.OrderedDict(); bcell = []
for c in B:
    x, z = c['x'] - OX, c['z'] - OZ
    assert 0 <= x < HX and 0 <= z < HZ, c
    V[c['y'] + 64, z, x] = S.pkey(c['후']); LB[c['y'] + 64, z, x] = 2
    m = rx.match(c['왜'])
    if m:
        k = (m.group(1), int(m.group(2)), int(m.group(3)))
        trees.setdefault(k, []).append((x, c['y'] + 64, z, c['후']))
V1 = V
K = S.luts(); N = io.REG.names
P('A 상자 안 칸', nA, 'B 칸', len(B), '나무', len(trees))
res = collections.OrderedDict(); res['A_상자안칸'] = nA; res['B칸'] = len(B); res['B_그루(왜 기준)'] = len(trees)
# ---- 고목
E = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\09-2\elder_wood.npy').astype(np.int64)
ex_, ey_, ez_ = E[:, 0] - OX, E[:, 1] + 64, E[:, 2] - OZ
inb = (ex_ >= 0) & (ex_ < HX) & (ez_ >= 0) & (ez_ < HZ); res['고목원목_상자안'] = int(inb.sum())
ex_, ey_, ez_ = ex_[inb], ey_[inb], ez_[inb]
e0 = V0[ey_, ez_, ex_]
res['고목원목_지금_종류'] = dict(collections.Counter(N[i] for i in e0).most_common(5))
res['고목원목_바뀜(A·B 뒤)'] = int((V1[ey_, ez_, ex_] != e0).sum())
VI = np.array([n in ('vine', 'cocoa', 'glow_lichen', 'moss_carpet') for n in N])
TL0 = K['LOG'][V0] | K['LF'][V0] | VI[V0]
lab, n = nd.label(TL0, structure=np.ones((3, 3, 3)))
el = np.unique(lab[ey_, ez_, ex_]); el = el[el > 0]
ELD = np.isin(lab, el); del lab
res['고목덩어리_칸'] = int(ELD.sum()); res['고목덩어리_조각수'] = len(el)
res['고목덩어리_종류'] = dict(collections.Counter(N[i] for i in V0[ELD]).most_common(8))
res['고목덩어리_바뀜(A·B 뒤)'] = int((ELD & (V1 != V0)).sum())
res['고목덩어리_바뀜_A'] = int((ELD & (LB == 1)).sum()); res['고목덩어리_바뀜_B'] = int((ELD & (LB == 2)).sum())
ey, ez, exx = np.nonzero(ELD)
P('고목덩어리', len(ey), 'y', ey.min() - 64, ey.max() - 64)
# ---- 새 나무 칸 vs 고목·기존 나무
NBm = (LB == 2) & (K['LOG'][V1] | K['LF'][V1] | ~K['A'][V1])
nb_y, nb_z, nb_x = np.nonzero(NBm)
kt = cKDTree(np.c_[exx, ey, ez])
dinf, _ = kt.query(np.c_[nb_x, nb_y, nb_z], p=np.inf); de, _ = kt.query(np.c_[nb_x, nb_y, nb_z])
res['새나무↔고목_최소거리(체비쇼프)'] = float(dinf.min()); res['새나무↔고목_최소거리(유클리드)'] = float(de.min())
res['새나무칸_고목과_맞닿음(체비쇼프1)'] = int((dinf <= 1).sum()); res['새나무칸_고목_2칸안'] = int((dinf <= 2).sum())
i = int(np.argmin(de)); res['가장가까운자리'] = (int(nb_x[i] + OX), int(nb_y[i] - 64), int(nb_z[i] + OZ))
# 위로 3칸: 새 칸 바로 위 1–3칸에 고목
up3 = 0
for dy in (1, 2, 3):
    yy = nb_y + dy; ok = yy < HY
    up3 += int(ELD[yy[ok], nb_z[ok], nb_x[ok]].sum())
res['새나무칸_바로위3칸안_고목'] = up3
# 기존(얹기 전, A 뒤) 나무 = A 뒤 원목·잎 중 고목 아님
OLD = (K['LOG'][VA] | K['LF'][VA]) & ~ELD & (LB != 2)
oy, oz, ox = np.nonzero(OLD)
if len(oy):
    ko = cKDTree(np.c_[ox, oy, oz]); d2, _ = ko.query(np.c_[nb_x, nb_y, nb_z], p=np.inf)
    res['새나무↔기존나무_최소거리(체비쇼프)'] = float(d2.min()); res['새나무칸_기존나무와_맞닿음'] = int((d2 <= 1).sum())
    if (d2 <= 1).any():
        j = np.nonzero(d2 <= 1)[0][:5]; res['맞닿음_예'] = [(int(nb_x[q] + OX), int(nb_y[q] - 64), int(nb_z[q] + OZ)) for q in j]
# 새 나무끼리(다른 그루) 맞닿음
own = np.zeros(V.shape, np.int32)
for ti, (k, cs) in enumerate(trees.items(), 1):
    for x, y, z, s in cs:
        if not s.endswith(':air'): own[y, z, x] = ti
oy2, oz2, ox2 = np.nonzero(own); ow = own[oy2, oz2, ox2]
kn = cKDTree(np.c_[ox2, oy2, oz2]); pairs = kn.query_pairs(1.0, p=np.inf, output_type='ndarray')
diff = pairs[ow[pairs[:, 0]] != ow[pairs[:, 1]]] if len(pairs) else pairs
res['새나무끼리_다른그루_맞닿은칸쌍'] = int(len(diff))
res['새나무끼리_맞닿은그루쌍'] = int(len({tuple(sorted((ow[a], ow[b]))) for a, b in diff}))
# ---- 엘프 마을 설치 건물
elfbox = [b for b in S.INST if 760 <= b['box'][0] <= 1320 and 2620 <= b['box'][1] <= 3140]
res['엘프마을상자'] = [(b['label'], b['box']) for b in elfbox]
bx = collections.Counter()
for b in elfbox:
    x1, z1, x2, z2, y1, y2 = b['box']
    sub = (slice(y1 + 64, y2 + 65), slice(z1 - OZ, z2 - OZ + 1), slice(x1 - OX, x2 - OX + 1))
    bx['상자안_바뀜'] += int((V1[sub] != V0[sub]).sum())
    sub3 = (slice(None), slice(z1 - 3 - OZ, z2 - OZ + 4), slice(x1 - 3 - OX, x2 - OX + 4))
    bx['상자둘레3칸(전체높이)_바뀜'] += int((V1[sub3] != V0[sub3]).sum())
    sub5 = (slice(None), slice(z1 - 6 - OZ, z2 - OZ + 7), slice(x1 - 6 - OX, x2 - OX + 7))
    bx['상자둘레6칸_새나무칸'] += int(NBm[sub5].sum())
res['엘프마을'] = dict(bx)
# ---- 조명·수관 아래·설계 되풀이
LIT = set(S.LIT)
GL = np.array([n == 'glowstone' for n in N])
info = []
solid_over = ~K['A'][V1]
for ti, (k, cs) in enumerate(trees.items(), 1):
    t, x, z = k
    a = np.array([(c[0], c[1], c[2]) for c in cs]); s = [c[3] for c in cs]
    nonair = np.array([not q.endswith(':air') for q in s])
    a = a[nonair]
    gl = sum(1 for q in s if q.split('[')[0].endswith('glowstone'))
    gl1 = int(GL[V1[a[:, 1], a[:, 2], a[:, 0]]].sum())
    cols = {}
    for X_, Y_, Z_ in a: cols[(X_, Z_)] = max(cols.get((X_, Z_), -1), Y_)
    cov = covE = 0; gaps = []
    for (X_, Z_), top in cols.items():
        colE = ELD[top + 1:, Z_, X_]; colS = solid_over[top + 1:, Z_, X_]
        if colS.any(): cov += 1
        if colE.any(): covE += 1; gaps.append(int(np.argmax(colE)) + 1)
    base = (x - OX, z - OZ)
    gy = int(min(c[1] for c in a)) if len(a) else 0
    info.append(dict(t=t, x=x, z=z, y=gy - 64, lit=t in LIT, 발광석계획=gl, 발광석후=gl1, 칸=int(len(a)), 덮임=cov / max(len(cols), 1),
                     고목덮임=covE / max(len(cols), 1), 고목까지틈=int(np.median(gaps)) if gaps else None))
res['조명나무_그루'] = sum(1 for d in info if d['lit']); res['일반나무_그루'] = sum(1 for d in info if not d['lit'])
res['조명나무_비율'] = round(res['조명나무_그루'] / len(info), 3)
res['발광석_계획칸'] = sum(d['발광석계획'] for d in info); res['발광석_얹은뒤칸'] = sum(d['발광석후'] for d in info)
res['조명나무중_발광석0그루'] = sum(1 for d in info if d['lit'] and d['발광석후'] == 0)
res['조명나무_발광석_그루당'] = sorted(collections.Counter(d['발광석후'] for d in info if d['lit']).items())
for nm, f in (('조명', lambda d: d['lit']), ('일반', lambda d: not d['lit'])):
    ds = [d for d in info if f(d)]
    res[f'{nm}_고목수관아래(90%↑덮임)'] = sum(1 for d in ds if d['고목덮임'] >= 0.9)
    res[f'{nm}_고목수관일부(10–90%)'] = sum(1 for d in ds if 0.1 <= d['고목덮임'] < 0.9)
    res[f'{nm}_트임(10%↓)'] = sum(1 for d in ds if d['고목덮임'] < 0.1)
gp = [d['고목까지틈'] for d in info if d['고목까지틈'] is not None]
res['수관아래_나무꼭대기→고목_틈_중앙'] = float(np.median(gp)) if gp else None
res['수관아래_틈_분포(사분위)'] = [float(np.percentile(gp, q)) for q in (10, 25, 50, 75, 90)] if gp else None
# 같은 설계 되풀이
byt = collections.defaultdict(list)
for d in info: byt[d['t']].append(d)
rep = []
for t, ds in sorted(byt.items(), key=lambda kv: -len(kv[1])):
    pts = np.array([(d['x'], d['z']) for d in ds], float)
    if len(pts) > 1:
        kk = cKDTree(pts); dd, _ = kk.query(pts, k=2); nn = dd[:, 1]
        rep.append(dict(t=t, 그루=len(ds), 같은설계_최소거리=round(float(nn.min()), 1), 같은설계_가까운거리_중앙=round(float(np.median(nn)), 1),
                        같은설계_12칸안_쌍=int(len(kk.query_pairs(12))), 같은설계_20칸안_쌍=int(len(kk.query_pairs(20)))))
    else: rep.append(dict(t=t, 그루=1))
res['설계별'] = rep[:15]
# 같은 설계·같은 각도가 붙어 있는 쌍(눈에 띄는 쌍둥이)
tw = 0; twex = []
rot = collections.defaultdict(list)
for k in trees:
    pass
allp = np.array([(d['x'], d['z']) for d in info], float); kk = cKDTree(allp)
dd, ii = kk.query(allp, k=2); nnd = dd[:, 1]
res['모든새나무_가까운거리'] = dict(최소=float(nnd.min()), 중앙=float(np.median(nnd)), 평균=round(float(nnd.mean()), 2), 표준편차=round(float(nnd.std()), 2), 변동계수=round(float(nnd.std() / nnd.mean()), 3))
# 이웃 쌍 방향 분포(격자면 0°/90°에 몰림)
pr = kk.query_pairs(float(np.percentile(nnd, 75)) + 1, output_type='ndarray')
ang = (np.degrees(np.arctan2(allp[pr[:, 1], 1] - allp[pr[:, 0], 1], allp[pr[:, 1], 0] - allp[pr[:, 0], 0])) % 180).astype(int)
hist = np.histogram(ang, bins=12, range=(0, 180))[0]
res['이웃방향_분포(15°칸)'] = hist.tolist()
# 창 경계(128칸)에서 밑동 밀도
xm = allp[:, 0] % 128; zm = allp[:, 1] % 128
res['밑동_창경계4칸안_비율'] = round(float(((np.minimum(xm, 128 - xm) < 4) | (np.minimum(zm, 128 - zm) < 4)).mean()), 3)
res['기대비율(고르면)'] = round(1 - (120 / 128) ** 2, 3)
# 같은 설계·같은 각도 짝 중 20칸 안
rotk = collections.defaultdict(list)
for (t, x, z), cs in trees.items():
    pass
json.dump(dict(res=res, info=info), open(os.path.join(OUT, 'r2_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str))
# ---- 그림: 위에서 본 전/후, 새 나무 표시(노랑=조명, 하양=일반), 고목 덮임 빨강 테두리
inv = K['A'] | K['SOFT']; inv = inv & ~np.array([n == 'snow' for n in N])
ta, tb = S.top_arr(V0, inv), S.top_arr(V1, inv)
# 고목 걷은 지면 그림(고목·새 나무만 보이게): 지면 + 새 나무
im0 = Image.fromarray(ta).resize((HX * 2, HZ * 2), Image.NEAREST); im1 = Image.fromarray(tb).resize((HX * 2, HZ * 2), Image.NEAREST)
dr = ImageDraw.Draw(im1)
for d in info:
    cx, cz = (d['x'] - OX) * 2, (d['z'] - OZ) * 2
    col = (255, 230, 0) if d['lit'] else (255, 255, 255)
    dr.ellipse([cx - 4, cz - 4, cx + 4, cz + 4], outline=col, width=2)
    if d['고목덮임'] >= 0.9: dr.rectangle([cx - 7, cz - 7, cx + 7, cz + 7], outline=(255, 0, 0), width=1)
can = Image.new('RGB', (HX * 4 + 10, HZ * 2), (255, 255, 255)); can.paste(im0, (0, 0)); can.paste(im1, (HX * 2 + 10, 0))
can.save(os.path.join(OUT, 'r2_고목_위_전후.png'))
# 고목 걷은 그림: 고목 덩어리를 투명으로 보고 그 아래(수관 아래 숲)
inv2 = inv.copy()
V1n = V1.copy(); V1n[ELD] = io.AIR
tc = S.top_arr(V1n, inv)
im2 = Image.fromarray(tc).resize((HX * 2, HZ * 2), Image.NEAREST); dr = ImageDraw.Draw(im2)
for d in info:
    cx, cz = (d['x'] - OX) * 2, (d['z'] - OZ) * 2
    dr.ellipse([cx - 4, cz - 4, cx + 4, cz + 4], outline=(255, 230, 0) if d['lit'] else (255, 255, 255), width=2)
im2.save(os.path.join(OUT, 'r2_고목걷은_수관아래.png'))
P('끝')
