"""숲 상자: 솎으며 이웃을 잃은 잎·줄기·유리 덩이 찾기(읽기만).
1) 면으로 이은 덩이(나무 갈래만)마다 26방으로 닿는 바깥 단단한 칸 수를 솎기 전과 지금으로 비교
2) 잎→줄기 면 걸음 수(마인크래프트 잎 규칙)를 솎기 전과 지금으로 비교, 새로 7 넘은 잎 덩이
→ 약한것.json, 약한것.txt"""
import sys, json, collections, time
sys.path.insert(0, '../../26-0')
from 공통 import *
t0 = time.time()
B = (600, 1420, 2500, 3240, -40, 230)
S = np.ones((3, 3, 3), bool)
A = C.load_box(Path('../솎기전'), *B); V = C.load_box(Path(L.AR), *B)
T = C.tables(); N = np.array(io.REG.names+['?']); n = len(N); g = lambda k: np.resize(T[k], n)
so = ~(g('air') | g('fluid') | g('plant')); so[-1] = 0
lf = np.array([a.endswith('_leaves') for a in N]); wd = np.array([a.endswith(('_log', '_wood')) for a in N])
gl = np.array([a.endswith('stained_glass') or a in ('glowstone', 'shroomlight', 'sea_lantern') or a.endswith('froglight') for a in N])
tr = lf | wd | gl
TV, TA, SV, SA = tr[V], tr[A], so[V], so[A]
gone = SA & ~SV
print('솎기 전 → 지금 사라진 단단한 칸', int(gone.sum()), '나무 갈래', int((TA & ~TV).sum()))
near = ndi.binary_dilation(gone & TA, S, iterations=2)
at = lambda s: [int(s[2].start+B[0]), int(s[0].start+B[4]), int(s[1].start+B[2])]
# 1) 면 덩이
l, k = ndi.label(SV)
an = np.zeros(k+1, bool); an[0] = 1
for e in (l[0], l[:, 0], l[:, -1], l[:, :, 0], l[:, :, -1]): an[np.unique(e)] = 1
sz = np.bincount(l.ravel(), minlength=k+1); tz = np.bincount(l[near], minlength=k+1); sl = ndi.find_objects(l)
out = []
for i in np.flatnonzero(~an & (tz > 0)):
    s = tuple(slice(max(q.start-1, 0), q.stop+1) for q in sl[i-1]); m = l[s] == i
    r = ndi.binary_dilation(m, S) & ~m
    a, v = int((r & SA[s]).sum()), int((r & SV[s]).sum())
    r6 = ndi.binary_dilation(m) & ~m
    if v < .5*a and a >= 3 or v <= 2 and sz[i] >= 6:
        out.append(dict(n=int(sz[i]), at=at(sl[i-1]), size=[sl[i-1][j].stop-sl[i-1][j].start for j in (2, 0, 1)], a=a, v=v, a6=int((r6 & SA[s]).sum()), new=int((~SA[s] & m).sum()), kind=dict(collections.Counter(N[V[s][m]].tolist()).most_common(3))))
out.sort(key=lambda e: -e['n'])
print('이웃 반 넘게 잃은 면 덩이', len(out), '칸', sum(e['n'] for e in out))
for e in out[:60]: print(e)
# 2) 잎→줄기 걸음
def steps(W, L_, cap=7):
    d = np.full(W.shape, 99, np.int8); d[W] = 0; r = W.copy()
    for i in range(1, cap+1):
        q = ndi.binary_dilation(r) & L_ & (d == 99); d[q] = i; r |= q
    return d
dA, dV = steps(wd[A], lf[A]), steps(wd[V], lf[V])
o = lf[V] & (dV > 6); w = lf[A] & (dA > 6); nw = o & lf[A] & ~w
print('줄기에서 6걸음 넘는 잎: 솎기 전', int(w.sum()), '지금', int(o.sum()), '새로 생긴 것', int(nw.sum()))
l2, k2 = ndi.label(nw, S); z2 = np.bincount(l2.ravel()); s2 = ndi.find_objects(l2); lst = []
for i in np.argsort(-z2[1:])[:40]+1:
    lst.append(dict(n=int(z2[i]), at=at(s2[i-1]), size=[s2[i-1][j].stop-s2[i-1][j].start for j in (2, 0, 1)])); print(lst[-1])
json.dump(dict(weak=out, orphan=lst), open('약한것.json', 'w', encoding='utf8'), ensure_ascii=False)
print(round(time.time()-t0), '초')
