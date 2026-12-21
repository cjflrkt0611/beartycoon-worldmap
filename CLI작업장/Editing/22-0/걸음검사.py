"""배치 후 세계(목록 얹음)에서 걸어서 닿기: 오두막 앞 땅에서 출발 → 건물 안 목표 칸. 1칸 오르기·문·사다리 통과, 3칸까지 내려감."""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b94_lib as L, b31_io as io, scan151
lst = json.load(open(WS/'QA/22-0/산장.json', encoding='utf8'))
X0, Z0, X1, Z1 = 3690, 320, 3825, 425
V, (ox, oz) = L.read_box(X0, Z0, X1, Z1); T = scan151.tables(); keys = io.REG.keys
S = {}
def st(x, y, z):
    if (x, y, z) in S: return S[(x, y, z)]
    return keys[V[y+64, z-oz, x-ox]]
for f in lst: S[(f['x'], f['y'], f['z'])] = f['후']
PASS = ('air', 'snow[layers=1', 'carpet', 'door', 'ladder', 'pressure_plate', 'chain', 'lantern', 'grass', 'fern', 'torch', 'vine', 'flower', 'bush')
def open_(s):
    n = s.split(':')[-1]
    return any(n.startswith(p) or p in n for p in PASS) and 'trapdoor' not in n
def floor(s):
    n = s.split(':')[-1]
    return not open_(s) or 'ladder' in n
def ok(x, y, z): return open_(st(x, y, z)) and open_(st(x, y+1, z)) and (floor(st(x, y-1, z)) or 'ladder' in st(x, y, z))
def climb(x, y, z): return 'ladder' in st(x, y, z)
start = None
for y in range(170, 130, -1):
    if ok(3744, y, 415): start = (3744, y, 415); break
print('출발', start)
seen = {start}; q = collections.deque([start])
while q:
    x, y, z = q.popleft()
    for dx, dz in ((1,0),(-1,0),(0,1),(0,-1)):
        nx, nz = x+dx, z+dz
        if not (X0 < nx < X1 and Z0 < nz < Z1): continue
        for dy in (1, 0, -1, -2, -3):
            ny = y+dy
            if ok(nx, ny, nz) and (dy < 1 or open_(st(x, y+2, z))):
                if (nx, ny, nz) not in seen: seen.add((nx, ny, nz)); q.append((nx, ny, nz))
                break
    if climb(x, y, z) or climb(x, y+1, z):
        for ny in (y+1, y-1):
            if open_(st(x, ny, z)) and open_(st(x, ny+1, z)) and (nx := x) is not None and (x, ny, z) not in seen:
                seen.add((x, ny, z)); q.append((x, ny, z))
print('닿는 칸', len(seen))
def find(name, near=None):
    out = [p for p, s in S.items() if name in s]
    return out
targets = {'오두막 침대 옆': 'red_bed', '오두막 다락 상자': 'chest', '훈제막 훈연기': 'smoker', '곰굴 벌집': 'bee_nest', '돌탑 종': 'bell', '헛간 상자(썰매)': 'chest'}
for t, nm in targets.items():
    ps = find(nm); hit = []
    for (x, y, z) in ps:
        nb = [(x+a, y+b, z+c) for a in (-1,0,1) for c in (-1,0,1) for b in (-1,0,1)]
        hit.append(any(n in seen for n in nb))
    print(t, nm, '개수', len(ps), '닿음', sum(hit))
for (x, y, z) in find('chest'):
    nb = [(x+a, y+b, z+c) for a in (-1,0,1) for c in (-1,0,1) for b in (-1,0,1)]
    print('상자', (x, y, z), any(n in seen for n in nb), [st(x, y+k, z).split(':')[-1] for k in (-1, 1, 2)])
lad = find('ladder'); print('사다리', sorted(lad)[:8], [p in seen for p in sorted(lad)])
