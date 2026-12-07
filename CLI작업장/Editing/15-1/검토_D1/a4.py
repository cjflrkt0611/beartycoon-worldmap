import json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_D1')
d = np.load(OUT/'cache.npz'); V, B, X0, Z0 = d['V'], d['B'], int(d['X0']), int(d['Z0'])
NM = json.load(open(OUT/'names.json', encoding='utf8')); N = [n.split('[')[0] for n in NM]
D = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\15-0\D1다리_설계.json', encoding='utf8'))['블록']
DC = {tuple(map(int, k.split(','))) for k in D}
DCOL = {(x, z) for x, y, z in DC}
R = {}
def g(A, x, y, z): return A[y + 64, z - Z0, x - X0]
def n_(x, y, z, A=None): return N[g(V if A is None else A, x, y, z)]
# 0 작은 바뀐 자리
for (x, z) in [(3869, 2738), (3893, 2748), (3918, 2748), (3871, 2754), (4180, 2762), (4061, 2767), (4027, 2768), (4009, 2769), (4012, 2769)]:
    ch = [(y - 64, N[B[y, z - Z0, x - X0]], N[V[y, z - Z0, x - X0]]) for y in range(384) if V[y, z - Z0, x - X0] != B[y, z - Z0, x - X0]]
    print('작은변경', (x, z), ch[:6])
# 1 지면 높이(자연 블록) 지금·백업
SOFT = {'air', 'cave_air', 'water', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'snow', 'lantern', 'bush', 'leaf_litter', 'wildflowers', 'firefly_bush', 'cactus', 'sugar_cane', 'lily_pad'}
soft = np.array([n in SOFT or n.endswith(('_leaves', '_log', 'flower', 'tulip', 'sapling')) for n in N])
bridge = np.array([n.startswith(('stone_brick', 'mossy_stone_brick', 'cracked_stone', 'chiseled', 'cobblestone', 'mossy_cobblestone', 'dark_oak')) for n in N])
def topmap(A):
    m = ~soft[A] & ~bridge[A]
    m[:64 + 30] = True
    return 383 - np.argmax(m[::-1], axis=0) - 64
HT, HB = topmap(V), topmap(B)
np.save(OUT/'HT.npy', HT); np.save(OUT/'HB.npy', HB)
col = (V != B).any(0)
for (x, z) in DCOL: col[z - Z0, x - X0] = False
# 다리 칸 둘레 2칸도 제외(받침)
dmask = np.zeros_like(col)
for (x, z) in DCOL: dmask[z - Z0, x - X0] = True
dmask2 = nd.binary_dilation(dmask, iterations=2)
area = col & ~dmask2
R['되살린열(다리밖 바뀐열)'] = int(area.sum())
# 3칸↑ 이웃 단차(바뀐 열이 낀 것), 백업에 같은 자리 단차가 있었는지
st3 = []
for dz, dx in ((0, 1), (1, 0)):
    a = HT[:HT.shape[0] - dz, :HT.shape[1] - dx]; b = HT[dz:, dx:]
    ab = HB[:HB.shape[0] - dz, :HB.shape[1] - dx]; bb = HB[dz:, dx:]
    inv = area[:area.shape[0] - dz, :area.shape[1] - dx] | area[dz:, dx:]
    bad = (np.abs(a - b) >= 3) & inv
    for i, j in zip(*np.nonzero(bad)):
        st3.append((int(X0 + j), int(Z0 + i), int(X0 + j + dx), int(Z0 + i + dz), int(a[i, j]), int(b[i, j]), int(ab[i, j]), int(bb[i, j])))
R['3칸이상단_수'] = len(st3)
# 강 둑 자연 경사(백업에서 다리 밖 같은 x 범위) 대비
R['3칸이상단_예'] = st3[:40]
# 덩어리로 묶기
m = np.zeros(HT.shape, bool)
for x, z, x2, z2, *_ in st3: m[z - Z0, x - X0] = True
lab, k = nd.label(m, structure=np.ones((3, 3)))
cl = []
for i in range(1, k + 1):
    zz, xx = np.nonzero(lab == i); cl.append((len(zz), int(X0 + xx.min()), int(X0 + xx.max()), int(Z0 + zz.min()), int(Z0 + zz.max())))
R['3칸이상단_덩어리'] = sorted(cl, reverse=True)[:20]
# 2 곧은 절단면: 되살린 구역 바깥 테두리(z2768/2769, z2752/2753 경계) 높이차
for zz in (2752, 2753, 2767, 2768, 2769, 2770):
    pass
edge = collections.Counter()
for x in range(3870, 4136):
    for z1, z2 in ((2768, 2769), (2769, 2770)):
        dd = HT[z2 - Z0, x - X0] - HT[z1 - Z0, x - X0]; edge[(z1, int(dd))] += 1
R['남쪽테두리높이차'] = {f'{k[0]}→{k[0]+1}:{k[1]}': v for k, v in sorted(edge.items())}
# 3 윗면 재질 줄(z별) 서둑/동둑
def topmat(A, x, z):
    for y in range(64 + 100, 0, -1):
        n = N[A[y, z - Z0, x - X0]]
        if n not in SOFT: return n
rows = {}
for z in range(2740, 2776):
    for nmz, xr in (('서둑', range(3880, 3966)), ('동둑', range(4070, 4136))):
        c = collections.Counter(topmat(V, x, z) for x in xr if (x, z) not in DCOL)
        cb = collections.Counter(topmat(B, x, z) for x in xr if (x, z) not in DCOL)
        rows.setdefault(z, {})[nmz] = dict(지금=dict(c.most_common(4)), 전=dict(cb.most_common(4)))
R['윗면재질줄'] = rows
# 4 뜬 블록(새로 생긴 것): 고체 연결요소, y30~110, 바닥(y30) 안 닿는 2~500칸
ys, ye = 64 + 30, 64 + 110
solid = ~np.array([n in SOFT for n in N])
def floats(A):
    s = solid[A[ys:ye]]
    lab, k = nd.label(s)
    ground = set(np.unique(lab[0])) - {0}
    sizes = nd.sum(s, lab, range(1, k + 1))
    return lab, k, ground, sizes
lab, k, ground, sizes = floats(V)
chg = (V != B)[ys:ye]
fl = []
objs = nd.find_objects(lab)
for i in range(1, k + 1):
    if i in ground: continue
    sl = objs[i - 1]; mm = lab[sl] == i
    if not (chg[sl] & mm).any() and not (nd.binary_dilation(chg[sl], iterations=1) & mm).any(): continue
    zz = np.nonzero(mm)
    pts = [(int(X0 + sl[2].start + c), int(sl[0].start + a + 30), int(Z0 + sl[1].start + b)) for a, b, c in zip(*zz)]
    fl.append(dict(칸=len(pts), 예=pts[:3], 종류=dict(collections.Counter(n_(*p) for p in pts).most_common(3))))
R['뜬덩어리_바뀐곳'] = fl[:30]; R['뜬덩어리수'] = len(fl)
# 5 걸린 모래·자갈(밑이 공기/물) 새로
fall = np.array([n in ('sand', 'gravel', 'red_sand', 'suspicious_sand', 'suspicious_gravel') for n in N])
air_w = np.array([n in ('air', 'cave_air', 'water', 'short_grass', 'tall_grass', 'seagrass', 'tall_seagrass', 'fern') for n in N])
def hang(A):
    f = fall[A]; u = np.zeros_like(f); u[1:] = air_w[A][:-1]; return f & u
hv, hb = hang(V), hang(B)
newh = hv & ~hb
R['걸린모래자갈_새'] = int(newh.sum()); R['걸린모래자갈_새예'] = sorted({(int(X0 + c), int(a - 64), int(Z0 + b), N[V[a, b, c]]) for a, b, c in zip(*np.nonzero(newh))})[:20]
# 6 랜턴
lan = []
for (x, y, z) in DC:
    if n_(x, y, z) == 'lantern':
        s = NM[g(V, x, y, z)]; below = n_(x, y - 1, z); above = n_(x, y + 1, z)
        ok = ('hanging=false' in s and below not in SOFT) or ('hanging=true' in s and above not in SOFT)
        lan.append(dict(자리=(x, y, z), 밑=below, 뜸=not ok, 걷는칸=(2748 <= z <= 2752)))
R['랜턴수'] = len(lan); R['랜턴뜸'] = [l for l in lan if l['뜸']]; R['랜턴걷는칸'] = [l for l in lan if l['걷는칸']]
R['랜턴자리'] = [l['자리'] for l in lan]
# 7 뜬 풀(밑이 공기)
grass = np.array([n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'short_dry_grass', 'tall_dry_grass') for n in N])
gv = grass[V]; u = np.zeros_like(gv); u[1:] = np.array([n in ('air', 'cave_air', 'water') for n in N])[V][:-1]
R['뜬풀'] = int((gv & u & (V != B)).sum() + (gv & u & nd.binary_dilation(V != B, iterations=1)).sum())
json.dump(R, open(OUT/'a4.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
for k_, v in R.items():
    if k_ == '윗면재질줄': continue
    print(k_, ':', json.dumps(v, ensure_ascii=False, default=str)[:1200])
for z, v in rows.items(): print(z, json.dumps(v, ensure_ascii=False))
