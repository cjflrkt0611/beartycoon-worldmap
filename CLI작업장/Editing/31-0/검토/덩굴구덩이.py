"""고목의 남은 덩굴 상태(전/후)와, 솎은 나무 밑동 자리의 구덩이·흙기둥을 엄격히 셈 → 구덩이.json"""
import sys, json, collections
sys.path.insert(0, '../../26-0')
from 공통 import *
BK = WS/'백업/15-1/31-0_뜬것_전/region'; AR = Path(L.AR)
for x, y, z in ((999, 61, 2874), (997, 92, 2864), (995, 93, 2864), (997, 93, 2865), (1015, 101, 2836)):
    for nm, D in (('전', BK), ('후', AR)):
        V = C.load_box(D, x-1, x+2, z-1, z+2, y-1, y+3); K = lambda dy, dz, dx: io.REG.names[V[1+dy, 1+dz, 1+dx]]
        p = io.REG.props[V[1, 1, 1]]; print((x, y, z), nm, [k for k, v in p.items() if v == 'true'], '위', K(1, 0, 0), [k for k, v in io.REG.props[V[2, 1, 1]].items() if v == 'true'], '북', K(0, -1, 0), '남', K(0, 1, 0), '서', K(0, 0, -1), '동', K(0, 0, 1), '아래', K(-1, 0, 0))
B = (600, 1420, 2500, 3240, -40, 60); A = C.load_box(Path('../솎기전'), *B); V = C.load_box(AR, *B); T = C.tables(); N = np.array(io.REG.names+['?']); n = len(N); g = lambda k: np.resize(T[k], n)
tw = np.array([a.endswith(('_log', '_wood')) for a in N]); nat = np.isin(N, ['grass_block', 'dirt', 'podzol', 'coarse_dirt', 'rooted_dirt', 'moss_block', 'mud', 'stone', 'mycelium'])
s = ~(g('air') | g('plant') | g('fluid')); s[-1] = 0; G = nat[V]; h = np.where(G.any(0), 99-np.argmax(G[::-1], 0), 0); top = V[np.minimum(h+1, 99), np.arange(h.shape[0])[:, None], np.arange(h.shape[1])[None]]; open_ = ~s[top]
cutw = (tw[A] & ~s[V]); E = np.ones((3, 3), bool); out = dict(pit=[], pillar=[])
yy = np.arange(100)[:, None, None]
dug = (cutw & (yy <= ndi.median_filter(h, 7)[None])).any(0)  # 둘레 땅 높이보다 낮은 곳에 있던 줄기가 없어짐
for nm, sg in (('pit', 1), ('pillar', -1)):
    H = h*sg; f = ndi.grey_closing(H, footprint=np.array([[0, 1, 1, 1, 0], [1]*5, [1]*5, [1]*5, [0, 1, 1, 1, 0]])); d = f-H; m = (d >= 1) & open_
    m &= dug if nm == 'pit' else ndi.binary_dilation(cutw.any(0), E, iterations=1)
    l, k = ndi.label(m, E)
    for i, q in enumerate(ndi.find_objects(l), 1):
        w = l[q] == i; dd = int(d[q][w].max()); c = np.argwhere(w)
        if dd >= 2 and len(c) <= 24: out[nm].append(dict(n=len(c), depth=dd, x=int(c[:, 1].mean()+q[1].start+B[0]), z=int(c[:, 0].mean()+q[0].start+B[2]), y=int(h[q][w].min()+B[4])))
for nm in out: r = [e for e in out[nm]]; v = [e for e in r if np.hypot(e['x']-1028, e['z']-2864) < 170]; print(nm, '2칸 이상', len(r), '열', sum(e['n'] for e in r), '고목 170칸 안', len(v), '3칸 이상', sum(e['depth'] >= 3 for e in r)); print(sorted([(e['depth'], e['n'], e['x'], e['y'], e['z']) for e in r], reverse=True)[:40])
json.dump(out, open('구덩이.json', 'w', encoding='utf8'))
