"""04-1B 시간표: 저장된 작업장 월드 기준. 고원 위·다리·저지는 열 단위 걷기 그래프(04-1A 실측과 같은 규칙: 8방, 오름 ≤1, 내림 ≤3),
동굴 안은 3D 걷기 그래프 결과(QA/04-1B_동굴1·2_검사_저장후.json)를 입구↔정상 출구 연결로 넣는다. 걷기 4.3, 달리기 5.6 블록/초.
출력: QA/04-1B_시간.json, Editing/04-1B_경로_시간.npz
실행: python -I Source/04-1B_시간.py"""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
ED = WS/'Editing'; QA = WS/'QA'
OX, OZ, N = 4104, 1054, 1792
WALK, RUN = 4.3, 5.6
D = np.load(ED/'04-1A_판독.npz')
g = D['ws_g'].astype(np.int32).copy(); fl = D['ws_fl'].astype(np.int32).copy()
P = None
# 편집 상자마다 저장된 월드에서 열 맨 위 고체(상판 포함, 식물 제외) 다시 읽어 덮어쓰기
for p_ in ['E1', 'E3', 'E4', '동굴1', '동굴2', '다리5', '다리3', '다리6', 'C다리']:
    Z = np.load(ED/f'04-1B_편집_{p_}.npz', allow_pickle=True)
    x0, z0, x1, z1, y0, y1 = map(int, Z['box'])
    V = load_box(x0, z0, x1, z1, y0, y1, src=REGION)
    P = props()
    sol = (P['solid'][V] & ~P['plant'][V]) | P['water'][V]
    top = V.shape[0]-1-np.argmax(sol[::-1], axis=0)+y0
    wtop = np.where(P['water'][V[np.clip(top-y0, 0, V.shape[0]-1), np.arange(V.shape[1])[:, None], np.arange(V.shape[2])[None, :]]], top, -999)
    e = Z['e']
    cols = np.unique(e[:, [0, 2]], axis=0)
    for (x, z) in cols:
        zi, xi = z-OZ, x-OX
        if not (0 <= zi < N and 0 <= xi < N): continue
        t = int(top[z-z0, x-x0])
        if wtop[z-z0, x-x0] > -999:   # 물 열: 지면은 물 아래 바닥, 수면 = fl
            fl[zi, xi] = t
            col = (P['solid'][V[:, z-z0, x-x0]] & ~P['plant'][V[:, z-z0, x-x0]])
            g[zi, xi] = int(np.nonzero(col)[0].max()+y0) if col.any() else t-3
        else:
            g[zi, xi] = t
            if fl[zi, xi] > g[zi, xi]: fl[zi, xi] = g[zi, xi]
def L(x, z): return (z-OZ)*N+(x-OX)
H, W = g.shape
idx = np.arange(H*W).reshape(H, W)
rows, cols_, data = [], [], []
water = fl > g
for dz, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (0, -1), (-1, 0), (-1, -1), (-1, 1)):
    zs = slice(max(0, -dz), H-max(0, dz)); xs = slice(max(0, -dx), W-max(0, dx))
    zt = slice(max(0, dz), H+min(0, dz)); xt = slice(max(0, dx), W+min(0, dx))
    dh = g[zt, xt]-g[zs, xs]
    ok = (dh <= 1) & (dh >= -3)
    dist = np.hypot(dz, dx)
    sp = np.where(water[zs, xs] | water[zt, xt], 2.0, WALK)
    rows.append(idx[zs, xs][ok]); cols_.append(idx[zt, xt][ok]); data.append((dist/sp)[ok])
# 동굴 연결(입구 ↔ 정상 출구), 걷기 기준 초
C1 = json.loads((QA/'04-1B_동굴1_검사_저장후.json').read_text(encoding='utf8'))
C2 = json.loads((QA/'04-1B_동굴2_검사_저장후.json').read_text(encoding='utf8'))
M1 = json.loads((ED/'04-1B_동굴1_meta.json').read_text(encoding='utf8')); M2 = json.loads((ED/'04-1B_동굴2_meta.json').read_text(encoding='utf8'))
links = []
def link(a, b_, up_s, down_s):
    links.append((L(*a), L(*b_), up_s, down_s))
link((M1['mouth'][0]-4, M1['mouth'][2]), (M1['summit_goal'][0], M1['summit_goal'][2]+1), C1['시간']['걷기']['정상'], C1['하강_달리기'].get('입구', 30)*RUN/WALK)
link((M2['mouth'][0], M2['mouth'][2]), (M2['summit_goal'][0]+1, M2['summit_goal'][2]), C2['시간']['걷기']['정상'], C2['하강_달리기'].get('입구', 30)*RUN/WALK)
for (a, b_, up_s, dn) in links:
    rows += [np.array([a]), np.array([b_])]; cols_ += [np.array([b_]), np.array([a])]; data += [np.array([up_s]), np.array([dn])]
G = csr_matrix((np.concatenate(data), (np.concatenate(rows), np.concatenate(cols_))), shape=(H*W, H*W))
# 고원② 사용자 정상점 (5433,2215)은 운석 천장 구멍 안이라 바로 옆 정상 지면(5426,2204)을 씀
PTS = {'R12끝(서쪽 저지)': (4303, 1977), 'R10끝(남동 사다리 자리)': (5335, 2265), '고원①정상': (4460, 1951), '고원②정상': (5426, 2204), '사원': (5039, 1749),
       'NW중심': (4699, 1491), 'NE중심': (5416, 1508), 'S중심': (5065, 2216), '중앙중심': (5045, 1791)}
keys = list(PTS); si = [L(*PTS[k]) for k in keys]
dist, pred = dijkstra(G, indices=si, return_predecessors=True)
def path(a, b_):
    p = []; v = si[b_]
    while v >= 0:
        p.append(v)
        if v == si[a]: break
        v = pred[a, v]
    return p[::-1]
T = {}; paths = {}
pairs = [('R12끝(서쪽 저지)', '고원①정상'), ('R10끝(남동 사다리 자리)', '고원②정상'), ('고원①정상', '사원'), ('고원②정상', '사원'), ('고원①정상', 'NW중심'),
         ('고원②정상', 'S중심'), ('S중심', '중앙중심'), ('NW중심', '중앙중심'), ('NE중심', '중앙중심'), ('고원②정상', '중앙중심'), ('고원①정상', '고원②정상')]
for ka, kb in pairs:
    a, b_ = keys.index(ka), keys.index(kb)
    d = dist[a, si[b_]]
    if not np.isfinite(d): T[f'{ka} → {kb}'] = None; continue
    p = path(a, b_); zz, xx = np.divmod(np.array(p), N)
    paths[f'{ka}__{kb}'] = np.stack([xx+OX, zz+OZ, g[zz, xx]], 1)
    T[f'{ka} → {kb}'] = dict(걷기초=round(float(d), 1), 달리기초=round(float(d)*WALK/RUN, 1), 수평길이=int(np.hypot(np.diff(zz), np.diff(xx)).sum()))
# 정상 → 사원 경로의 볼거리 간격(쉼터·C 다리·다리 끝·폭포 동굴 출구·사원 앞 광장)
POI = {'C다리 서끝': (4687, 1935), 'C다리 동끝': (4725, 1935), '다리5 쉼터': (4633, 1820), '다리3 쉼터': (5278, 2058), '다리1 남끝': (4775, 1681),
       '다리3 북끝': (5278, 1921), '광장': (5039, 1864), '사원': (5039, 1749), '동굴① 균열': (4420, 1958), '동굴② 운석 구멍': (5436, 2216),
       '서쪽 주거 부지': (4919, 1784), '동쪽 주거 부지': (5154, 1809), 'W 위성 부지': (4489, 1944), 'SE 위성 부지': (5429, 2129)}
gaps = {}
for kk in ('고원①정상__사원', '고원②정상__사원'):
    if kk not in paths: continue
    pth = paths[kk]; seg = np.r_[0, np.cumsum(np.hypot(np.diff(pth[:, 0]), np.diff(pth[:, 1])))]
    tt = seg/RUN
    hit = []
    for nm_, (x, z) in POI.items():
        d2 = np.hypot(pth[:, 0]-x, pth[:, 1]-z)
        if d2.min() <= 12: hit.append((round(float(tt[int(np.argmin(d2))]), 1), nm_))
    hit.sort()
    marks = [0.0]+[h[0] for h in hit]+[round(float(tt[-1]), 1)]
    gaps[kk] = dict(볼거리=hit, 최대간격_달리기초=round(float(np.max(np.diff(marks))), 1) if len(marks) > 1 else None)
R = dict(시간=T, 볼거리간격=gaps, 동굴=dict(동굴1=C1['시간'], 동굴2=C2['시간'], 하강1=C1['하강_달리기'], 하강2=C2['하강_달리기']),
         다리=json.loads((QA/'04-1B_다리검사_저장후.json').read_text(encoding='utf8')) if (QA/'04-1B_다리검사_저장후.json').exists() else None)
(QA/'04-1B_시간.json').write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding='utf8')
np.savez_compressed(ED/'04-1B_경로_시간.npz', **paths)
for k, v in T.items(): print(k, v)
print(gaps)
