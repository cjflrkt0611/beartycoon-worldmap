"""검사: 문 앞뒤 통행·사다리·뜬 블록 (최종 사본 리전 판독)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
from scipy import ndimage as nd
from collections import Counter
old = json.load(open(E / '기록_전.json', encoding='utf8')); new = json.load(open(E / '기록_후.json', encoding='utf8'))
T = [('풍차1', old[7], 1), ('풍차2', old[16], 1), ('길드 회관', old[4], 0), ('우물', old[19], 1), ('발전소 새 자리', new[-1], 0)]
W = World(WD); rep = {}
PASS = ('air', 'carpet', 'torch', 'pressure_plate', 'button', 'short_grass', 'fern', 'flower', 'rail', 'sign', 'banner', 'lever', 'vine', 'ladder', 'snow', 'petals', 'leaf_litter', 'azure_bluet', 'dandelion', 'poppy', 'bush', 'lantern_NO')
def passable(k):
    b = k.split('[')[0][10:]; return b in ('air', 'cave_air') or any(p in b for p in PASS[1:]) or ('_door' in b) or ('trapdoor' in b and 'open=true' in k) or 'fence_gate' in b
DIR = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
for nm_, e, gd in T:
    P, K, _, _ = expected(e['n'], e['r'], e['gm'], e['x'], e['y'], e['z'], gd); A = world_keys(W, P); r = {}
    doors = [(tuple(P[i]), A[i]) for i in range(len(K)) if '_door[' in A[i] and 'half=lower' in A[i] and 'trapdoor' not in A[i]]
    bad = []
    for (x, y, z), k in doors:
        f = re.search(r'facing=(\w+)', k).group(1); dx, dz = DIR[f]
        for s in (1, -1):
            c = (x + s * dx, z + s * dz); feet, head, flo = W.get(c[0], y, c[1]), W.get(c[0], y + 1, c[1]), W.get(c[0], y - 1, c[1])
            if not (passable(feet) and passable(head)) or flo.split('[')[0][10:] in ('air', 'cave_air', 'water'):
                bad.append(dict(문=(x, y, z), 쪽=('앞' if s == 1 else '뒤'), 자리=(c[0], y, c[1]), 발=feet[10:40], 머리=head[10:40], 발밑=flo[10:40]))
    r['문(아래 칸) 수'] = len(doors); r['문 통행 막힘'] = bad; r['문 자리'] = [d[0] for d in doors]
    lad_e = int(sum('ladder' in k for k in K)); lad_w = [(tuple(P[i])) for i in range(len(K)) if 'ladder' in A[i]]
    cols = {}
    for x, y, z in lad_w: cols.setdefault((x, z), []).append(y)
    lb = []
    for (x, z), ys in cols.items():
        ys.sort(); runs = [[ys[0], ys[0]]]
        for y in ys[1:]:
            if y == runs[-1][1] + 1: runs[-1][1] = y
            else: runs.append([y, y])
        for a, b in runs:
            below = W.get(x, a - 1, z); above = W.get(x, b + 1, z)
            if below.split('[')[0][10:] in ('air', 'cave_air'): lb.append(dict(사다리=(x, a, z), 문제='밑이 공기', 길이=b - a + 1))
            if not passable(above): lb.append(dict(사다리=(x, b, z), 문제='위가 막힘: ' + above[10:40], 길이=b - a + 1))
    r['사다리 칸(설계/세계)'] = (lad_e, len(lad_w)); r['사다리 줄 수'] = len(cols); r['사다리 문제'] = lb
    # 뜬 블록: 상자(+2) 안에서 공기·물이 아닌 덩어리가 상자 바닥층이나 옆면에 닿지 않는 것
    b = e['box']; V = W.box(b['x1'] - 2, b['y1'] - 2, b['z1'] - 2, b['x2'] + 2, b['y2'] + 2, b['z2'] + 2); nmv = names()[V]
    occ = ~np.isin(nmv, ['air', 'cave_air', 'water']); lab, n = nd.label(occ, structure=np.ones((3, 3, 3)))
    edge = set(np.unique(np.r_[lab[0].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()]).tolist())
    fl_ = []
    for j in range(1, n + 1):
        if j in edge: continue
        yy, zz, xx = np.nonzero(lab == j); fl_.append(dict(칸=int(len(yy)), 자리=(int(xx[0]) + b['x1'] - 2, int(yy[0]) + b['y1'] - 2, int(zz[0]) + b['z1'] - 2), 블록=Counter(nmv[yy, zz, xx].tolist()).most_common(3)))
    r['뜬 덩어리'] = fl_
    grav = np.isin(nmv, ['gravel', 'sand', 'red_sand']) ; ga = np.zeros_like(grav); ga[1:] = grav[1:] & np.isin(nmv[:-1], ['air', 'cave_air']); r['받침 없는 자갈·모래'] = int(ga.sum())
    rep[nm_] = r
    print('##', nm_, {k: v for k, v in r.items() if k != '문 자리'})
json.dump(rep, open(Q / '통행_뜬블록.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
