"""독립 검토 9: C 뒤 운석호 분지 숲 — 지운 가문비 자리 분포(눈 땅 포함 여부), 분지 수관 덮임 전/후, 위에서 본 전후 그림. 세계 쓰기 0.
python -I -X utf8 r9_황혼분지.py"""
import os, json, collections, importlib.util
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageDraw
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토'); TD = os.path.join(H, '..', '나무')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
C = json.load(open(os.path.join(H, 'plan_황혼가문비.json'), encoding='utf8'))['칸']
T = json.load(open(os.path.join(H, '지우는가문비나무.json'), encoding='utf8'))
d_ = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\모자이크_후.npz'); bn = [str(s).split(':')[-1] for s in d_['bnames']]; gb = d_['gbio']
M = np.load(os.path.join(TD, '마스크_황혼.npz')); MO = M['origin']; BAS = M['BASIN']
res = collections.OrderedDict()
def where(x, z):
    i, j = z - MO[1], x - MO[0]
    b = bool(0 <= i < BAS.shape[0] and 0 <= j < BAS.shape[1] and BAS[i, j])
    return ('분지' if b else '분지밖'), bn[gb[z // 4, x // 4]]
res['지운나무_자리'] = dict(collections.Counter(f'{a}/{b}' for a, b in (where(t['x'], t['z']) for t in T)))
res['지운나무_x3400넘음'] = [(t['x'], t['y'], t['z'], t['칸'], where(t['x'], t['z'])) for t in T if t['x'] > 3400][:20]
# 지운 칸의 밑동 땅: 눈 땅?
dl = [c for c in C if c['왜'] == '황혼 가문비 나무 지움']
X0, Z0, X1, Z1 = 2350, 1050, 3300, 1850
V0, (OX, OZ) = L.read_box(X0, Z0, X1, Z1); V1 = V0.copy()
n = 0
for c in C:
    x, z = c['x'] - OX, c['z'] - OZ
    if 0 <= x < V0.shape[2] and 0 <= z < V0.shape[1]: V1[c['y'] + 64, z, x] = S.pkey(c['후']); n += 1
K = S.luts(); N = io.REG.names
Hg = S.ground(V0, K); yy = np.arange(V0.shape[0])[:, None, None]
c0 = ((K['LF'][V0] | K['LOG'][V0]) & (yy > Hg[None])).any(0); c1 = ((K['LF'][V1] | K['LOG'][V1]) & (yy > Hg[None])).any(0)
B2 = np.zeros(c0.shape, bool)
a, b = max(X0, MO[0]), min(X1 + 1, MO[0] + BAS.shape[1]); cc, dd = max(Z0, MO[1]), min(Z1 + 1, MO[1] + BAS.shape[0])
B2[cc - OZ:dd - OZ, a - OX:b - OX] = BAS[cc - MO[1]:dd - MO[1], a - MO[0]:b - MO[0]] > 0
res['분지_수관덮임_전'] = round(float(c0[B2].mean()), 3); res['분지_수관덮임_후'] = round(float(c1[B2].mean()), 3)
new = c0 & ~c1
lab, k = nd.label(new); sz = np.bincount(lab.ravel())[1:]
res['분지상자_새로트인땅'] = int(new.sum()); res['무리'] = int(k); res['무리크기_최대'] = int(sz.max()) if k else 0
# 분지 안 남은 나무 종류(잎 기준 수관 칸)
top = np.take_along_axis(V1, (V1.shape[0] - 1 - np.argmax((~K['A'][V1])[::-1], 0))[None], 0)[0]
res['분지_위에서본_잎종류_후'] = dict(collections.Counter(N[i] for i in top[B2] if K['LF'][i]).most_common(6))
top0 = np.take_along_axis(V0, (V0.shape[0] - 1 - np.argmax((~K['A'][V0])[::-1], 0))[None], 0)[0]
res['분지_위에서본_잎종류_전'] = dict(collections.Counter(N[i] for i in top0[B2] if K['LF'][i]).most_common(6))
inv = K['A'] | K['SOFT']
i0 = Image.fromarray(S.top_arr(V0, inv)); i1 = Image.fromarray(S.top_arr(V1, inv)); i1b = i1.copy(); dr = ImageDraw.Draw(i1b)
ys, xs = np.nonzero(new)
for y, x in zip(ys, xs): dr.point((int(x), int(y)), fill=(230, 30, 30))
W, Hh = i0.size
can = Image.new('RGB', (W * 2 + 8, Hh), (255, 255, 255)); can.paste(i0, (0, 0)); can.paste(i1b, (W + 8, 0))
can.save(os.path.join(OUT, 'r9_황혼분지_전후.png'))
# 확대: 지운 나무 가장 많은 128칸
P = np.array([(t['x'], t['z']) for t in T])
best = None
for x in range(X0, X1 - 128, 32):
    for z in range(Z0, Z1 - 128, 32):
        m = ((P[:, 0] >= x) & (P[:, 0] < x + 128) & (P[:, 1] >= z) & (P[:, 1] < z + 128)).sum()
        if best is None or m > best[0]: best = (int(m), x, z)
_, bx, bz = best
cr0 = i0.crop((bx - OX, bz - OZ, bx - OX + 128, bz - OZ + 128)).resize((384, 384), Image.NEAREST)
cr1 = i1.crop((bx - OX, bz - OZ, bx - OX + 128, bz - OZ + 128)).resize((384, 384), Image.NEAREST)
c2 = Image.new('RGB', (774, 384), (255, 255, 255)); c2.paste(cr0, (0, 0)); c2.paste(cr1, (390, 0)); c2.save(os.path.join(OUT, f'r9_황혼분지_확대_{bx}_{bz}.png'))
res['확대자리'] = best
json.dump(res, open(os.path.join(OUT, 'r9_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str))
