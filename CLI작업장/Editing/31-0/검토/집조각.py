"""숲 상자: 치운 옛 건물·장식의 조각(울타리·판자·등·사다리 따위)이 외따로 남은 것(읽기만). 솎기 전 같은 덩이 크기와 견줌 → 집조각.json"""
import sys, json, collections
sys.path.insert(0, '../../26-0')
from 공통 import *
B = (600, 1420, 2500, 3240, -40, 230); S = np.ones((3, 3, 3), bool)
A = C.load_box(Path('../솎기전'), *B); V = C.load_box(Path(L.AR), *B); T = C.tables(); N = np.array(io.REG.names+['?']); n = len(N); g = lambda k: np.resize(T[k], n)
so = ~(g('air') | g('fluid') | g('plant')); so[-1] = 0
E = ('_fence', '_fence_gate', '_planks', '_slab', '_stairs', '_trapdoor', '_door', '_wall', 'lantern', 'chain', 'ladder', '_wool', '_carpet', 'campfire', 'barrel', '_button', 'torch', 'composter', '_sign', '_banner', 'bricks', 'candle', 'hay_block', '_bed', 'bookshelf', '_shelf', 'stripped_oak_log', 'stripped_spruce_log', '_pressure_plate', 'flower_pot', 'beehive', 'bell', 'lectern', '_pane')
art = np.array([a.endswith(E) and a not in ('moss_carpet', 'pale_moss_carpet') for a in N])
MV, MA = art[V], art[A]
print('사람이 만든 칸 솎기 전', int(MA.sum()), '지금', int(MV.sum()), '없어진 칸', int((MA & ~so[V]).sum()))
l, k = ndi.label(MV, S); la, ka = ndi.label(MA, S); za = np.bincount(la.ravel()); z = np.bincount(l.ravel()); sl = ndi.find_objects(l); out = []
SV = so[V]; AI = g('air')
for i, s0 in enumerate(sl, 1):
    if z[i] > 40: continue
    s = tuple(slice(max(q.start-1, 0), q.stop+1) for q in s0); m = l[s] == i
    old = la[s][m]; old = old[old > 0]
    if not len(old): continue
    b = int(max(za[np.unique(old)]))
    if b < 2*z[i] or b < z[i]+4: continue
    lost = b-sum(int(z[j]) for j in np.unique(l[la == np.bincount(old).argmax()]) if j) if b < 5000 else -1
    q = np.argwhere(m); below = [(int(p[0]), int(p[1]), int(p[2])) for p in q]
    W = SV[s]; stand = sum(1 for p in below if p[0] > 0 and W[p[0]-1, p[1], p[2]] and not m[p[0]-1, p[1], p[2]])
    r6 = ndi.binary_dilation(m) & ~m & W
    cells = [[int(p[2]+s[2].start+B[0]), int(p[0]+s[0].start+B[4]), int(p[1]+s[1].start+B[2]), str(N[V[s][tuple(p)]])] for p in q]
    out.append(dict(n=int(z[i]), old=b, lost=int(lost), lo=[int(s0[2].start+B[0]), int(s0[0].start+B[4]), int(s0[1].start+B[2])], size=[s0[j].stop-s0[j].start for j in (2, 0, 1)], kind=dict(collections.Counter(c[3] for c in cells).most_common(4)), stand=stand, face=int(r6.sum()), cells=cells))
json.dump(out, open('집조각.json', 'w', encoding='utf8'), ensure_ascii=False)
print('조각', len(out), '칸', sum(e['n'] for e in out))
for e in sorted(out, key=lambda e: (e['lo'][0]//24, e['lo'][2])): print(e['n'], '←', e['old'], '없어진', e['lost'], e['lo'], e['size'], e['kind'], '선 칸', e['stand'], '면', e['face'])
