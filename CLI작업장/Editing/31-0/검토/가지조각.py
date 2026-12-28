"""숲 상자: 솎은 나무의 울타리·판자 가지 조각(읽기만). 울타리·판자 덩이마다 솎기 전 닿은 줄기·잎 수와 지금 수 → 가지조각.json"""
import sys, json, collections
sys.path.insert(0, '../../26-0')
from 공통 import *
B = (600, 1420, 2500, 3240, -40, 230); S = np.ones((3, 3, 3), bool)
A = C.load_box(Path('../솎기전'), *B); V = C.load_box(Path(L.AR), *B); T = C.tables(); N = np.array(io.REG.names+['?']); n = len(N); g = lambda k: np.resize(T[k], n)
so = ~(g('air') | g('fluid') | g('plant')); so[-1] = 0
wd = np.array([a.endswith(('_log', '_wood', '_leaves')) for a in N]); FN = np.array([a.endswith(('_fence', '_planks', '_slab', '_stairs', '_trapdoor', '_fence_gate')) for a in N])
NI = np.unique(N, return_inverse=True)[1]; M = FN[V]; l, k = ndi.label(M, S); z = np.bincount(l.ravel()); sl = ndi.find_objects(l); out = []; tot = collections.Counter()
for i, s0 in enumerate(sl, 1):
    s = tuple(slice(max(q.start-1, 0), q.stop+1) for q in s0); m = l[s] == i; r = ndi.binary_dilation(m, S) & ~m
    a, v = int((r & wd[A[s]]).sum()), int((r & wd[V[s]]).sum()); same = int((m & (NI[A[s]] == NI[V[s]])).sum())
    if z[i] > 60 or same < .8*z[i] or a < 3 or v > .34*a: continue
    W = so[V[s]]; q = np.argwhere(m); stand = sum(1 for p in q if p[0] > 0 and W[p[0]-1, p[1], p[2]] and not m[p[0]-1, p[1], p[2]]); lo = [int(s0[2].start+B[0]), int(s0[0].start+B[4]), int(s0[1].start+B[2])]
    # 면으로 이어 땅·다른 것에 닿은 칸
    f = m & ndi.binary_dilation(W & ~m); lm, nm = ndi.label(m); ok = np.unique(lm[f]); fl = int((m & ~np.isin(lm, ok[ok > 0])).sum())
    cells = [[int(p[2]+s[2].start+B[0]), int(p[0]+s[0].start+B[4]), int(p[1]+s[1].start+B[2]), str(N[V[s][tuple(p)]])] for p in q]
    out.append(dict(n=int(z[i]), lo=lo, size=[s0[j].stop-s0[j].start for j in (2, 0, 1)], a=a, v=v, stand=stand, float=fl, kind=dict(collections.Counter(c[3] for c in cells)), cells=cells)); [tot.update({c[3]: 1}) for c in cells]
json.dump(out, open('가지조각.json', 'w', encoding='utf8'), ensure_ascii=False)
print('조각', len(out), '칸', sum(e['n'] for e in out), '그중 면으로 어디에도 안 닿은 칸', sum(e['float'] for e in out), dict(tot))
for e in sorted(out, key=lambda e: -e['float']): print(e['n'], e['lo'], e['size'], e['kind'], '나무 닿음', e['a'], '→', e['v'], '받침 위', e['stand'], '뜬 칸', e['float'])
