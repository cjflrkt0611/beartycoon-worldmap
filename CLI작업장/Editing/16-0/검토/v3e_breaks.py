"""길 띠 걷기 덩어리 그래프: 덩어리 사이 최소 턱을 간선으로, 주요 자리끼리 '가장 큰 턱이 가장 작은' 길(병목)을 찾는다."""
import sys, json, collections, heapq
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
import pathlib2 as PL
D = np.load('v1_판독.npz'); OX, OZ = 128, 128
K = np.array(json.load(open('v1_keys.json', encoding='utf8')))
Q = np.load('v3d.npz'); M = Q['M']; wl = Q['wl']
E = PL.eff_height(D['H_now'], K[D['TOP_now']])
sz = collections.Counter(wl[wl >= 0].tolist())
edge = {}
Z, X = wl.shape
for dz, dx in ((0, 1), (1, 0)):
    a = wl[:Z-dz, :X-dx]; b = wl[dz:, dx:]
    zz, xx = np.nonzero((a >= 0) & (b >= 0) & (a != b))
    for z, x in zip(zz, xx):
        k = tuple(sorted((int(a[z, x]), int(b[z, x])))); d = abs(E[z, x]-E[z+dz, x+dx])
        if k not in edge or d < edge[k][0]: edge[k] = (float(d), int(x+OX), int(E[z, x]), int(z+OZ))
G = collections.defaultdict(list)
for (a, b), v in edge.items(): G[a].append((b, v)); G[b].append((a, v))
def bottleneck(s, t):
    best = {s: 0.0}; prev = {}; h = [(0.0, s)]
    while h:
        w, u = heapq.heappop(h)
        if u == t: break
        if w > best.get(u, 1e9): continue
        for v, e in G[u]:
            nw = max(w, e[0])
            if nw < best.get(v, 1e9): best[v] = nw; prev[v] = (u, e); heapq.heappush(h, (nw, v))
    if t not in best: return None, []
    path = []; u = t
    while u != s: p, e = prev[u]; path.append(e); u = p
    return best[t], [e for e in path[::-1] if e[0] > 1.0]
def lab_at(x, z):
    zi, xi = z-OZ, x-OX
    for d in range(4):
        sub = wl[zi-d:zi+d+1, xi-d:xi+d+1]
        if (sub >= 0).any():
            a, b = np.nonzero(sub >= 0); i = np.argmin((a-d)**2+(b-d)**2); return int(sub[a[i], b[i]])
PTS = {'마을 큰길 시작': (1092, 1586), '중턱 성문 앞': (1222, 1251), '정상 길 끝': (1050, 1204), '온천3 끝': (927, 1471), '온천2 끝': (1301, 1411), '온천1 끝': (1072, 701),
       '미니화산 북 끝': (1131, 433), '미니화산 북동 끝': (1683, 582), '동쪽 둑길': (1340, 1080)}
L_ = {k: lab_at(*v) for k, v in PTS.items()}
out = {}
for a, b in (('마을 큰길 시작', '중턱 성문 앞'), ('중턱 성문 앞', '정상 길 끝'), ('마을 큰길 시작', '온천3 끝'), ('마을 큰길 시작', '온천2 끝'), ('중턱 성문 앞', '동쪽 둑길'),
             ('동쪽 둑길', '온천1 끝'), ('동쪽 둑길', '미니화산 북 끝'), ('동쪽 둑길', '미니화산 북동 끝')):
    w, br = bottleneck(L_[a], L_[b])
    out[f'{a}→{b}'] = dict(병목턱=w, 턱1칸넘음=[dict(턱=e[0], 자리=(e[1], e[2], e[3])) for e in br])
    print(a, '→', b, '병목 턱', w, ' 1칸 넘는 턱 자리', [(round(e[0], 1), e[1], e[2], e[3]) for e in br])
json.dump(out, open('v3e_끊김.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
