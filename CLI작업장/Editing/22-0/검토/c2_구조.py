"""22-0 산장 독립검토 2: 뜬 블록, 매달림, 문 앞뒤, 걸어서 닿기(사다리 포함) (읽기만)"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L, scan151 as S
H = Path(__file__).parent
X0, Z0, X1, Z1 = 3680, 300, 3839, 447
V, o = L.read_box(X0, Z0, X1, Z1); T = S.tables(); K = io.REG.keys; N = io.REG.names; PR = io.REG.props
exp = {tuple(map(int, k.split(','))): v for k, v in json.load(open(H/'_exp.json', encoding='utf8')).items()}
CH = np.zeros(V.shape, bool)
for (x, y, z) in exp: CH[y+64, z-o[1], x-o[0]] = True
C = {'오두막': (3744, 400), '헛간': (3770, 392), '훈제막': (3719, 404), '돌탑': (3734, 366), '곰굴': (3792, 350)}
def who(x, z): return min(C, key=lambda k: (C[k][0]-x)**2+(C[k][1]-z)**2)
nm = np.array(N); n_of = lambda i: N[i]
air = T['air']; fluid = T['fluid']
solid = ~(air | fluid)
out = {}
# 1 뜬 덩어리
lab, n = ndimage.label(solid[V], structure=ndimage.generate_binary_structure(3, 1))
sizes = np.bincount(lab.ravel())
chl = np.unique(lab[CH & solid[V]])
fl = []
for l in chl:
    if l == 0 or sizes[l] > 20000: continue
    pts = np.argwhere(lab == l)
    fl.append({'크기': int(sizes[l]), '건물': who(pts[0, 2]+o[0], pts[0, 1]+o[1]), '칸': [(int(p[2]+o[0]), int(p[0]-64), int(p[1]+o[1]), K[V[tuple(p)]]) for p in pts[:8]]})
out['뜬덩어리'] = fl
# 2 받침: 바뀐 칸 중 밑이 공기
thin = np.array([x in ('snow',) or x.endswith('carpet') or 'pressure_plate' in x for x in N])
under = collections.defaultdict(list)
for y, z, x in np.argwhere(CH):
    i = V[y, z, x]
    if air[i] or fluid[i]: continue
    b = V[y-1, z, x]; X, Y, Z = int(x+o[0]), int(y-64), int(z+o[1]); n_ = N[i]
    if n_ == 'snow' or n_.endswith('carpet'):
        if air[b] or N[b] in ('snow',) or N[b].endswith(('_leaves',)) and False: under['눈겹·깔개_밑공기'].append((X, Y, Z, n_, N[b]))
    elif n_ == 'lantern':
        h = PR[i].get('hanging') == 'true'
        nb = V[y+1, z, x] if h else b
        if air[nb]: under['등불_매달곳없음'].append((X, Y, Z, K[i]))
    elif n_ == 'iron_chain':
        if air[V[y+1, z, x]]: under['쇠사슬_위공기'].append((X, Y, Z))
    elif air[b] and not T['art'][i] and not T['tree'][i]:
        under['지형블록_밑공기'].append((X, Y, Z, n_, who(X, Z)))
# 기존 칸 중 밑이 바뀌어 공기가 된 것(받침을 잃은 기존 블록)
lost = []
for y, z, x in np.argwhere(CH & air[V]):
    a = V[y+1, z, x]
    if not air[a] and not CH[y+1, z, x]: lost.append((int(x+o[0]), int(y-64), int(z+o[1]), N[a]))
under['받침잃은_기존블록'] = lost
out['받침'] = {k: {'수': len(v), '예': v[:25]} for k, v in under.items()}
out['지형블록_밑공기_건물별'] = dict(collections.Counter(e[4] for e in under['지형블록_밑공기']))
# 3 문
passable = air | T['plant'] | np.array([x.endswith(('carpet', 'pressure_plate', '_door', 'ladder')) or x in ('snow', 'lantern') and False for x in N])
snowlv = np.array([int(PR[i].get('layers', '0')) if N[i] == 'snow' else 0 for i in range(len(N))])
passable &= ~(snowlv > 2)
dirs = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
doors = []
for (x, y, z), (b, a) in exp.items():
    if a.split('[')[0].endswith('_door') and 'half=lower' in a:
        f = PR[io.REG.idx[a]]['facing']; dx, dz = dirs[f]; res = {}
        for s in (-2, -1, 1, 2):
            cells = [K[V[y+dy+64, z+s*dz-o[1], x+s*dx-o[0]]] for dy in (0, 1)]
            ok = all(passable[io.REG.idx[c]] for c in cells)
            floor = K[V[y-1+64, z+s*dz-o[1], x+s*dx-o[0]]]
            res[s] = (ok, cells, floor)
        doors.append({'자리': (x, y, z), '건물': who(x, z), '방향': f, '앞뒤': res})
out['문'] = doors
# 4 걸어서 닿기
P = passable[V]; Sd = solid[V] & ~passable[V]
lad = np.array([x == 'ladder' for x in N])[V]
y0, y1 = 120+64, 185+64
stand = np.zeros(V.shape, bool)
stand[y0:y1] = P[y0:y1] & P[y0+1:y1+1] & (Sd[y0-1:y1-1] | lad[y0:y1])
stand |= lad
from collections import deque
seen = np.zeros(V.shape, bool); q = deque()
# 시작: 상자 가장자리 땅 위 (자연 지형)
for z in range(V.shape[1]):
    for x in (2, V.shape[2]-3):
        for y in range(y1, y0, -1):
            if stand[y, z, x]: seen[y, z, x] = True; q.append((y, z, x)); break
for x in range(V.shape[2]):
    for z in (2, V.shape[1]-3):
        for y in range(y1, y0, -1):
            if stand[y, z, x]: seen[y, z, x] = True; q.append((y, z, x)); break
SY, SZ, SX = V.shape
while q:
    y, z, x = q.popleft()
    for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        nz, nx = z+dz, x+dx
        if not (0 <= nz < SZ and 0 <= nx < SX): continue
        for dy in (1, 0, -1, -2, -3):
            ny = y+dy
            if dy == 1 and not P[y+2, z, x]: continue
            if dy < 0 and not all(P[y+k, nz, nx] for k in range(dy, 0)): continue
            if stand[ny, nz, nx]:
                if not seen[ny, nz, nx]: seen[ny, nz, nx] = True; q.append((ny, nz, nx))
                break
            if dy <= 0 and not P[ny, nz, nx]: break
    if lad[y, z, x] or lad[y-1, z, x]:
        for dy in (1, -1):
            if (lad[y+dy, z, x] or (dy == 1 and lad[y, z, x])) and P[y+dy, z, x] and P[y+dy+1, z, x] if dy == 1 else lad[y+dy, z, x]:
                if not seen[y+dy, z, x]: seen[y+dy, z, x] = True; q.append((y+dy, z, x))
        if lad[y, z, x] and not P[y+1, z, x]: pass
np.save(H/'_seen.npy', seen)
# 건물 안 서는 칸 중 못 닿는 것
reach = {}
for nm_, (cx, cz) in C.items():
    r = 9 if nm_ != '곰굴' else 16
    sub = stand[:, cz-r-o[1]:cz+r-o[1], cx-r-o[0]:cx+r-o[0]] & CH[:, cz-r-o[1]:cz+r-o[1], cx-r-o[0]:cx+r-o[0]]
    ss = seen[:, cz-r-o[1]:cz+r-o[1], cx-r-o[0]:cx+r-o[0]]
    pts = np.argwhere(sub & ~ss)
    byy = collections.Counter(int(p[0]-64) for p in pts)
    reach[nm_] = {'바뀐칸중_서는칸': int(sub.sum()), '못닿음': int(len(pts)), 'y별': dict(sorted(byy.items())), '예': [(int(p[2]+cx-r), int(p[0]-64), int(p[1]+cz-r)) for p in pts[:15]]}
out['걸어닿기'] = reach
# 사다리
lads = sorted((x, y, z) for (x, y, z), (b, a) in exp.items() if a.startswith('minecraft:ladder'))
out['사다리'] = lads
if lads:
    x, y, z = lads[-1]
    out['사다리_꼭대기_둘레'] = {f'{dx},{dy},{dz}': K[V[y+dy+64, z+dz-o[1], x+dx-o[0]]] for dy in (0, 1, 2) for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))}
    out['사다리_꼭대기_닿음'] = bool(seen[y+64, z-o[1], x-o[0]])
    # 다락: 사다리 꼭대기 옆에서 닿은 서는칸
    att = [(int(p[2]+o[0]), int(p[0]-64), int(p[1]+o[1])) for p in np.argwhere(seen[y+64-1:y+64+3, z-6-o[1]:z+6-o[1], x-6-o[0]:x+6-o[0]])]
    out['사다리위_닿는칸수'] = len(att)
json.dump(out, open(H/'c2_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(out, ensure_ascii=False, default=str)[:9000])
