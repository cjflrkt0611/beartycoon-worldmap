"""독립 검토 4: 고목 둘레 세부. 고목과 맞닿은 새 칸(무슨 블록·어느 나무), 기존 나무와 맞닿은 칸, 엘프 마을 상자 둘레 3칸 바뀜,
옛 고목 원목 자리(지금 공기)에 놓이는 칸, 수관 아래 어둠(가장 가까운 트인 하늘 거리·머리 위 잎 층 수). 세계 쓰기 0. → r4_결과.json
python -I -X utf8 r4_고목세부.py"""
import sys, os, json, re, glob, collections, importlib.util
import numpy as np, scipy.ndimage as nd
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
def load(fs):
    out = []
    for f in fs: out += json.load(open(f, encoding='utf8'))['칸']
    return out
A = load([os.path.join(H, 'plan_엘프가는나무빼기.json')]); B = load(sorted(glob.glob(os.path.join(H, 'plan_고목_[0-9]*.json'))))
V0, (OX, OZ) = L.read_box(790, 2640, 1309, 3119); HY, HZ, HX = V0.shape
V = V0.copy(); LB = np.zeros(V.shape, np.int8); WHY = {}
for c in A:
    x, z = c['x'] - OX, c['z'] - OZ
    if 0 <= x < HX and 0 <= z < HZ: V[c['y'] + 64, z, x] = S.pkey(c['후']); LB[c['y'] + 64, z, x] = 1; WHY[(x, c['y'] + 64, z)] = c['왜']
VA = V.copy()
for c in B:
    x, z = c['x'] - OX, c['z'] - OZ
    V[c['y'] + 64, z, x] = S.pkey(c['후']); LB[c['y'] + 64, z, x] = 2; WHY[(x, c['y'] + 64, z)] = c['왜']
V1 = V; K = S.luts(); N = io.REG.names
res = collections.OrderedDict()
E = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\09-2\elder_wood.npy').astype(np.int64)
ex_, ey_, ez_ = E[:, 0] - OX, E[:, 1] + 64, E[:, 2] - OZ
VI = np.array([n in ('vine', 'cocoa', 'glow_lichen', 'moss_carpet') for n in N])
TL0 = K['LOG'][V0] | K['LF'][V0] | VI[V0]
lab, n = nd.label(TL0, structure=np.ones((3, 3, 3)))
el = np.unique(lab[ey_, ez_, ex_]); el = el[el > 0]; ELD = np.isin(lab, el); del lab
# 옛 고목 원목 자리에 놓인 칸
ch = V1 != V0
m = ch[ey_, ez_, ex_]
res['옛고목원목자리_바뀜'] = int(m.sum())
res['그자리_전종류'] = dict(collections.Counter(N[V0[a, b, c]] for a, b, c in zip(ey_[m], ez_[m], ex_[m])))
res['그자리_후종류'] = dict(collections.Counter(N[V1[a, b, c]] for a, b, c in zip(ey_[m], ez_[m], ex_[m])))
res['그자리_목록'] = dict(collections.Counter('AB'[LB[a, b, c] - 1] for a, b, c in zip(ey_[m], ez_[m], ex_[m])))
res['그자리_왜'] = dict(collections.Counter(WHY[(c, a, b)].split(' (')[0] for a, b, c in zip(ey_[m], ez_[m], ex_[m])).most_common(6))
res['그자리_예'] = [(int(c + OX), int(a - 64), int(b + OZ)) for a, b, c in list(zip(ey_[m], ez_[m], ex_[m]))[:5]]
# 고목과 맞닿은 새 칸
NB = (LB == 2) & ~K['A'][V1]
ED = nd.binary_dilation(ELD, structure=np.ones((3, 3, 3)))
tch = NB & ED
ys, zs, xs = np.nonzero(tch)
rows = []
for y, z, x in zip(ys, zs, xs):
    sub = ELD[max(y - 1, 0):y + 2, max(z - 1, 0):z + 2, max(x - 1, 0):x + 2]; vv = V0[max(y - 1, 0):y + 2, max(z - 1, 0):z + 2, max(x - 1, 0):x + 2][sub]
    six = any(ELD[y + dy, z + dz, x + dx] for dy, dz, dx in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
    rows.append(dict(자리=(int(x + OX), int(y - 64), int(z + OZ)), 새블록=N[V1[y, z, x]], 닿은고목=sorted({N[q] for q in vv}), 면으로닿음=six, 왜=WHY[(x, y, z)]))
res['고목맞닿음_칸'] = len(rows); res['고목맞닿음_면'] = sum(r['면으로닿음'] for r in rows)
res['고목맞닿음_닿은종류'] = dict(collections.Counter(q for r in rows for q in r['닿은고목']))
res['고목맞닿음_나무'] = dict(collections.Counter(r['왜'].split(' ')[1] + ' ' + r['왜'].split('(')[-1] for r in rows))
res['고목맞닿음_예'] = rows[:8]
# 위 3칸(대각 포함) 고목
up = np.zeros_like(NB)
for dy in (1, 2, 3):
    sh = np.zeros_like(ELD); sh[:-dy] = ELD[dy:]
    up |= sh
upd = nd.binary_dilation(up, structure=np.ones((1, 3, 3)))
res['새칸_위3칸(대각포함)_고목'] = int((NB & upd).sum())
# 기존 나무와 맞닿은 칸
OLD = (K['LOG'][VA] | K['LF'][VA]) & ~ELD & (LB != 2)
OD = nd.binary_dilation(OLD, structure=np.ones((3, 3, 3)))
t2 = NB & OD; ys, zs, xs = np.nonzero(t2)
rr = []
for y, z, x in zip(ys, zs, xs):
    sub = OLD[y - 1:y + 2, z - 1:z + 2, x - 1:x + 2]; vv = VA[y - 1:y + 2, z - 1:z + 2, x - 1:x + 2][sub]
    six = any(OLD[y + dy, z + dz, x + dx] for dy, dz, dx in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
    rr.append(dict(자리=(int(x + OX), int(y - 64), int(z + OZ)), 새블록=N[V1[y, z, x]], 닿은=sorted({N[q] for q in vv}), 면=six, 왜=WHY[(x, y, z)]))
res['기존나무맞닿음_칸'] = len(rr); res['기존나무맞닿음_면'] = sum(r['면'] for r in rr); res['기존나무맞닿음_예'] = rr[:11]
# 엘프 마을 상자 둘레 3칸 바뀜
elfbox = [b for b in S.INST if 760 <= b['box'][0] <= 1320 and 2620 <= b['box'][1] <= 3140]
bx = []
for b in elfbox:
    x1, z1, x2, z2, y1, y2 = b['box']
    for y, z, x in np.argwhere(ch[:, z1 - 3 - OZ:z2 - OZ + 4, x1 - 3 - OX:x2 - OX + 4]):
        Z, X = z + z1 - 3 - OZ, x + x1 - 3 - OX
        bx.append(dict(상자=b['label'], 자리=(int(X + OX), int(y - 64), int(Z + OZ)), 전=N[V0[y, Z, X]], 후=N[V1[y, Z, X]], 목록='AB'[LB[y, Z, X] - 1], 왜=WHY[(X, y, Z)][:40]))
res['마을상자둘레3칸_바뀜'] = bx
# 수관 아래 어둠: 2D 덮임(머리 위 고목 덩어리) → 트인 하늘까지 거리, 머리 위 잎 층
Hg = S.ground(V1, K)
yy = np.arange(HY)[:, None, None]
cov = (ELD & (yy > Hg[None])).any(0)
dist = nd.distance_transform_edt(cov)
layers = (ELD & (yy > Hg[None])).sum(0)
rx = re.compile(r'심음 (t\d+) .*\((-?\d+),(-?\d+)\)')
pts = {}
for c in B:
    mm = rx.match(c['왜'])
    if mm: pts[(mm.group(1), int(mm.group(2)), int(mm.group(3)))] = 1
info = []
for (t, x, z) in pts:
    info.append(dict(t=t, x=x, z=z, lit=t in S.LIT, 트인하늘까지=float(dist[z - OZ, x - OX]), 머리위고목칸=int(layers[z - OZ, x - OX])))
for nm, f in (('조명', lambda d: d['lit']), ('일반', lambda d: not d['lit'])):
    ds = [d for d in info if f(d)]
    res[f'{nm}_트인하늘16칸넘게(어두움)'] = sum(1 for d in ds if d['트인하늘까지'] > 16)
    res[f'{nm}_트인하늘8–16'] = sum(1 for d in ds if 8 < d['트인하늘까지'] <= 16)
    res[f'{nm}_트인하늘8칸안'] = sum(1 for d in ds if d['트인하늘까지'] <= 8)
res['머리위고목칸_중앙(덮인곳)'] = float(np.median([d['머리위고목칸'] for d in info if d['머리위고목칸'] > 0]))
res['고목범위안_덮인칸비율(원)'] = None
mk = np.load(os.path.join(H, '마스크_고목.npz')); M = mk['M']; mo = mk['origin']
MM = np.zeros((HZ, HX), bool); MM[mo[1] - OZ:mo[1] - OZ + M.shape[0], mo[0] - OX:mo[0] - OX + M.shape[1]] = M > 0
res['고목범위안_덮인칸비율(원)'] = round(float((cov & MM).sum() / MM.sum()), 3)
res['고목범위안_트인하늘16칸넘는땅비율'] = round(float(((dist > 16) & MM).sum() / MM.sum()), 3)
# 어두운 곳의 일반 나무 자리
res['어두운곳_일반나무_예'] = [(d['t'], d['x'], d['z'], d['트인하늘까지']) for d in info if not d['lit'] and d['트인하늘까지'] > 16][:10]
json.dump(res, open(os.path.join(OUT, 'r4_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str)[:9000])
