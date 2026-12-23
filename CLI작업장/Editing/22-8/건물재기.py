"""22-8 건축물 검토(읽기만) 1·2·5번: 설치 기록 건물마다 문·계단·사다리·조명 재기.
걷기 그래프(서는 칸, 옆 칸 ±1, 사다리)에서 상자 바깥 둘레와 이어진 덩어리 = '밖에서 걸어 닿는 곳'(뛰어내림·헤엄은 뺌).
python -X utf8 건물재기.py → QA/22-8/건물재기.json"""
import sys, json, importlib.util, collections; from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
WS = Path(__file__).resolve().parents[2]
for p in ('Source', 'Editing/22-0'): sys.path.insert(0, str(WS/p))
import numpy as np, b31_io as io, b94_lib as L, 건물대조 as G
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
sp = importlib.util.spec_from_file_location('W', WS/'Source/12-20_걷기.py'); W = importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
D4 = {'north': (-1, 0), 'south': (1, 0), 'east': (0, 1), 'west': (0, -1)}; M = 10
def sh(A, dy, dz, dx):
    B = np.zeros_like(A); s = lambda n, d: (slice(max(d, 0), n+min(d, 0)), slice(max(-d, 0), n-max(d, 0)))
    a, b = zip(*(s(n, d) for n, d in zip(A.shape, (dy, dz, dx)))); B[b] = A[a]; return B          # B[p] = A[p+d]
def one(a):
    i, d = a; b = d['box']; x0, x1 = sorted((b['x1'], b['x2'])); z0, z1 = sorted((b['z1'], b['z2'])); y0, y1 = b['y1'], b['y2']
    V, (ox, oz) = L.read_box(x0-M, z0-M, x1+M, z1+M); lo = max(y0-6, -64); V = V[lo+64:min(y1+8, 319)+65, z0-M-oz:z1+M+1-oz, x0-M-ox:x1+M+1-ox]; K = list(io.REG.keys); T = W.tables(K); N = T['b']
    f = lambda fn: np.array([bool(fn(n, K[j])) for j, n in enumerate(N)])[V]
    door = f(lambda n, k: n.endswith('_door')); low = f(lambda n, k: n.endswith('_door') and 'half=lower' in k)
    pas = T['nocol'][V] | door | f(lambda n, k: n.endswith('fence_gate') or n.endswith('trapdoor') and 'open=true' in k); sup = T['support'][V] & ~pas | f(lambda n, k: n in ('lantern',) and False)
    cl = f(lambda n, k: n in ('ladder', 'vine', 'scaffolding')); wat = T['water'][V]
    st = pas & sh(pas, 1, 0, 0) & (sh(sup, -1, 0, 0) | cl | sh(cl, -1, 0, 0)) & ~wat
    idx = np.full(V.shape, -1); idx[st] = np.arange(st.sum()); E = []
    def edge(m, dy, dz, dx):
        j = sh(idx+1, dy, dz, dx)-1; m = m & st & (j >= 0); E.append((idx[m], j[m]))
    for dz, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        edge(st, 0, dz, dx); edge(sh(pas, 2, 0, 0), 1, dz, dx)
    edge(cl, 1, 0, 0)
    r, c = (np.concatenate(q) for q in zip(*E)); n, lb = connected_components(coo_matrix((np.ones(len(r), bool), (r, c)), (st.sum(),)*2), directed=False)
    ring = np.zeros(V.shape, bool); ring[:, :3] = ring[:, -3:] = True; ring[:, :, :3] = ring[:, :, -3:] = True
    out = np.zeros(n, bool); ids, cnt = np.unique(lb[idx[ring & st]], return_counts=True); out[ids[cnt >= 40]] = True
    R = np.zeros(V.shape, bool); R[st] = out[lb]
    inn = np.zeros(V.shape, bool); inn[:, M:-M, M:-M] = True
    solid = ~pas & ~wat; roof = np.cumsum(solid[::-1], 0)[::-1] > 0; roof = sh(roof, 2, 0, 0)
    P = lambda p: [int(p[2]+x0-M), int(p[0]+lo), int(p[1]+z0-M)]
    res = dict(번호=i, 이름=d['label'], 자리=[(x0+x1)//2, y0, (z0+z1)//2], 크기=[x1-x0+1, y1-y0+1, z1-z0+1])
    # 1 문
    dd = []; ok = 0
    for p in np.argwhere(low & inn):
        k = K[V[tuple(p)]]; dz, dx = D4[k.split('facing=')[1].split(',')[0].rstrip(']')]; s = []
        for q in (1, -1):
            y, z, x = p[0], p[1]+dz*q, p[2]+dx*q; s.append(any(st[y+e, z, x] for e in (-1, 0, 1) if 0 <= y+e < V.shape[0]))
        if all(s) and R[tuple(p)]: ok += 1
        else: dd.append(dict(칸=P(p), 문제='앞뒤 한쪽 막힘' if not all(s) else '밖에서 못 닿음', 앞뒤=[N[V[p[0]+e, p[1]+dz*q, p[2]+dx*q]] for q in (1, -1) for e in (-1, 0, 1)]))
    res['문'] = dict(수=ok+len(dd), 정상=ok, 문제=dd)
    # 실내 바닥
    room = st & roof & inn & ~cl; res['실내'] = dict(칸=int(room.sum()), 닿음=int((room & R).sum()))
    # 2 사다리
    ld = f(lambda n, k: n == 'ladder'); lad = []
    for p in np.argwhere(ld & ~sh(ld, -1, 0, 0) & inn):
        y, z, x = p; h = 0
        while y+h < V.shape[0] and ld[y+h, z, x]: h += 1
        dz, dx = D4[K[V[y, z, x]].split('facing=')[1].split(',')[0].rstrip(']')]; miss = sum(not solid[y+q, z-dz, x-dx] for q in range(h))
        lad.append(dict(칸=P(p), 길이=h, 받침없음=miss, 닿음=bool(R[y, z, x]), 실내=bool(roof[y, z, x])))
    res['사다리'] = lad
    # 2 계단(걷는 것): 같은 방향으로 3단 넘게 이어 오르고, 위가 비고, 걸어 닿는 줄
    s_all = T['stair'][V]; fl = []
    for nm, (dz, dx) in D4.items():
        s = s_all & f(lambda n, k: n.endswith('_stairs') and f'facing={nm}' in k and 'half=bottom' in k) & sh(R, 1, 0, 0) & inn & roof
        for p in np.argwhere(s & ~sh(s, -1, -dz, -dx)):
            y, z, x = p; h = 0
            while 0 <= y+h < V.shape[0] and 0 <= z+dz*h < V.shape[1] and 0 <= x+dx*h < V.shape[2] and s[y+h, z+dz*h, x+dx*h]: h += 1
            if h < 3: continue
            hd = sum(not pas[min(y+q+3, V.shape[0]-1), z+dz*q, x+dx*q] for q in range(h)); wall = sum(solid[y+q+1, z+dz*q+dx, x+dx*q+dz] or solid[y+q+1, z+dz*q-dx, x+dx*q-dz] for q in range(h))
            fl.append(dict(칸=P(p), 단=h, 방향=nm, 머리낮음=hd, 벽붙음=round(wall/h, 2)))
    res['계단'] = fl
    # 5 조명
    em = T['emit'][V]*1; tr = ~T['opaque'][V]; BL = W.flood(em, tr); dark = room & R & (BL == 0) & sh(sup, -1, 0, 0)
    res['어두움'] = dict(칸=int(dark.sum()), 비율=round(float(dark.sum()/max(1, (room & R).sum())), 3), 보기=[P(p) for p in np.argwhere(dark)[::max(1, int(dark.sum())//3)][:3]])
    LT = f(lambda n, k: ('lantern' in n or 'torch' in n or n in ('glowstone', 'shroomlight', 'end_rod', 'campfire', 'soul_campfire') or n.endswith('froglight') or n.endswith('candle') and 'lit=true' in k or n.endswith('copper_bulb') and 'lit=true' in k) and 'redstone' not in n)
    lc = collections.Counter(); bad = []
    for p in np.argwhere(LT & inn):
        y, z, x = p; k = K[V[y, z, x]]; n = N[V[y, z, x]]; nb = [(y, z+a, x+b) for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0))]; same = sum(st[q] for q in nb)
        full = n in ('glowstone', 'shroomlight', 'sea_lantern', 'jack_o_lantern', 'redstone_lamp') or n.endswith(('froglight', 'copper_bulb'))
        if full:
            c = '벽·바닥 속(4면 막힘)' if sum(solid[q] for q in nb) >= 3 else '드러난 빛 블록'
        elif 'hanging=true' in k: c = '매단 등'
        elif 'wall_torch' in n: c = '벽 횃불'
        elif 'campfire' in n: c = '모닥불'
        elif n.endswith('candle'): c = '초'
        else: c = '바닥 가운데 놓인 등' if same >= 3 else '바닥 벽가 등' if same >= 1 else '받침 위 등'
        c = ('실내 ' if roof[y, z, x] else '실외 ')+c; lc[c] += 1
        if '바닥 가운데' in c: bad.append(P(p)+[n, '실내' if roof[y, z, x] else '실외', N[V[y-1, z, x]]])
    lp = np.argwhere(LT & inn); near = 0
    if len(lp) > 1:
        from scipy.spatial import cKDTree
        q = cKDTree(lp).query(lp, k=2)[0][:, 1]; near = int((q <= 2.3).sum())
    res['조명'] = dict(수=int(len(lp)), 갈래=dict(lc), 바닥가운데=bad, 이칸안짝=near, 실내칸당=round(float((room & R).sum())/max(1, sum(v for k, v in lc.items() if k.startswith('실내'))), 1))
    return res
if __name__ == '__main__':
    A = list(enumerate(G.log_entries())); sel = [int(v) for v in sys.argv[1:]]; A = [a for a in A if (a[0] in sel if sel else a[1]['label'] != '레아루카리아')]
    with ProcessPoolExecutor(6) as ex: R_ = list(ex.map(one, A))
    if sel: print(json.dumps(R_, ensure_ascii=False, indent=0)[:6000])
    else: json.dump(R_, open(WS/'QA/22-8/건물재기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0); print(len(R_))
