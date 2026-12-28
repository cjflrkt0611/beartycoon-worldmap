"""1) 고목 덩굴: 붙은 면이 비어 이웃 갱신 때 떨어질 덩굴 전부(위에서 아래로 이어 셈), 전/후  2) y60 아래에서 새로 줄기와 6걸음 넘게 떨어진 잎 덩이  3) 되살릴 잎 48칸·지울 가지 조각 목록 저장 → 고칠것.json"""
import sys, json, collections
sys.path.insert(0, '../../26-0')
from 공통 import *
BK = WS/'백업/15-1/31-0_뜬것_전/region'; AR = Path(L.AR); fa = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
def vines(D, b):
    x0, x1, z0, z1, y0, y1 = b; V = C.load_box(D, *b); T = C.tables(); N = io.REG.names; n = len(N); so = ~(T['air'][:n] | T['fluid'][:n] | T['plant'][:n]); so = np.append(so, False)[V]; vn = np.append(np.array([k == 'vine' for k in N]), False)[V]; live = {}; bad = []
    for y, z, x in sorted(map(tuple, np.argwhere(vn)), key=lambda p: -p[0]):
        if not (0 < x < V.shape[2]-1 and 0 < z < V.shape[1]-1): continue
        p = io.REG.props[V[y, z, x]]; ok = set()
        for f, (dx, dz) in fa.items():
            if p.get(f) == 'true' and (so[y, z+dz, x+dx] or f in live.get((y+1, z, x), ())): ok.add(f)
        if p.get('up') == 'true' and y+1 < V.shape[0] and so[y+1, z, x]: ok.add('up')
        if ok: live[(y, z, x)] = ok
        else: bad.append((int(x+x0), int(y+y0), int(z+z0)))
    return int(vn.sum()), bad
b = (940, 1120, 2780, 2950, -14, 175)
for nm, D in (('전', BK), ('후', AR)): n, bad = vines(D, b); print('고목 덩굴', nm, n, '붙은 데 없는 것', len(bad), bad)
B = (600, 1420, 2500, 3240, -40, 62); A = C.load_box(Path('../솎기전'), *B); P = C.load_box(BK, *B); V = C.load_box(AR, *B); N = np.array(io.REG.names+['?']); lf = np.array([a.endswith('_leaves') for a in N]); wd = np.array([a.endswith(('_log', '_wood')) for a in N]); S = np.ones((3, 3, 3), bool)
def far(W, cap):
    r = wd[W].copy(); L_ = lf[W]
    for _ in range(cap): r |= ndi.binary_dilation(r, S) & L_
    return L_ & ~r
for cap in (6, 9):
    q = far(V, cap) & lf[A] & ~far(A, cap); q[:, :4] = 0; q[:, -4:] = 0; q[:, :, :4] = 0; q[:, :, -4:] = 0; q[-10:] = 0; l, k = ndi.label(q, S); z = np.bincount(l.ravel())[1:]; o = np.argsort(-z)[:12]
    print('y52 아래, 솎은 뒤 줄기에서', cap, '걸음(26방) 넘은 잎', int(q.sum()), '덩이', k, [(int(z[i]), tuple(int(v) for v in np.array(ndi.center_of_mass(q, l, i+1))[[2, 0, 1]]+[B[0], B[4], B[2]])) for i in o])
d = np.load('../합_뜬것.npz'); K = d['keys'].astype(str); c = d['c']; m = (c[:, 0] >= 600) & (c[:, 0] < 1420) & (c[:, 2] >= 2500) & (c[:, 2] < 3240) & (c[:, 1] >= 160) & np.isin(d['b'], [i for i, k in enumerate(K) if '_leaves' in k])
back = [[*map(int, p), K[i]] for p, i in zip(c[m], d['b'][m])]
fr = [e for e in json.load(open('가지조각.json', encoding='utf8')) if not all('cobblestone' in k for k in e['kind'])]
json.dump(dict(되살릴잎=back, 지울가지조각=[q for e in fr for q in e['cells']], 떨어질덩굴=bad), open('고칠것.json', 'w', encoding='utf8'), ensure_ascii=False)
print('되살릴 잎', len(back), '지울 가지 조각', len(fr), '덩이', sum(e['n'] for e in fr), '칸, 뜬 칸', sum(e['float'] for e in fr), dict(sum((collections.Counter(e['kind']) for e in fr), collections.Counter())))
