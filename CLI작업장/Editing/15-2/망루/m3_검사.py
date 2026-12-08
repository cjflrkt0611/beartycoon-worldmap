"""망루 시안 검사(세계 쓰기 0): 뜬 블록, 걸어서 오르기(문→2·3·4층), 계단 머리 위, 사다리, 랜턴 받침, 드러난 밑동 높이, 최고 Y.
python -I -X utf8 m3_검사.py [판번호]"""
import sys, json, collections
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/15-2/검토2/5판'))
import h_read as H
OUT = Path(__file__).parent; VER = sys.argv[1] if len(sys.argv) > 1 else '1'
D = np.load(OUT/f'설계_{VER}.npz') if (OUT/f'설계_{VER}.npz').exists() else np.load(OUT/'설계.npz'); POS, ST = D['pos'], D['st']
CX, CZ = 1962, 2172
x0, z0, x1, z1, y0, y1 = 1905, 2115, 2019, 2229, 100, 190
A = H.read_crop(x0, z0, x1, z1, y0, y1).astype(np.int32)
KEYS = list(H.keys()); idx = {k: i for i, k in enumerate(KEYS)}
def kid(s):
    if s not in idx: idx[s] = len(KEYS); KEYS.append(s)
    return idx[s]
PLACED = np.zeros(A.shape, bool)
for (x, y, z), s in zip(POS.tolist(), ST.tolist()):
    A[y-y0, z-z0, x-x0] = kid(s); PLACED[y-y0, z-z0, x-x0] = not s.endswith('air')
nm = [k.split('[')[0].split(':')[-1] for k in KEYS]
PL = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'oxeye_daisy',
      'azure_bluet', 'allium', 'lily_of_the_valley', 'sunflower', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'pink_petals', 'moss_carpet', 'snow'}
airk = np.array([n.endswith('air') for n in nm]); plantk = np.array([n in PL or 'tulip' in n for n in nm])
passk = airk | plantk | np.array([n in ('ladder', 'lantern') for n in nm])
solid = ~passk[A]
M = {}
# 1) 뜬 블록: 놓은 블록에서 시작해 단단한 칸(6이웃)으로 이어 원래 세계 블록(놓지 않은 단단한 칸)에 닿는지
from scipy import ndimage
lab, nl = ndimage.label(solid, structure=ndimage.generate_binary_structure(3, 1))
world_solid = solid & ~PLACED
ground_labels = set(np.unique(lab[world_solid]).tolist())
float_lab = set(np.unique(lab[PLACED & solid]).tolist())-ground_labels-{0}
fl = [int((lab == l).sum()) for l in float_lab]
M['뜬덩어리'] = len(fl); M['뜬칸'] = sum(fl)
if fl:
    zz, yy, xx = None, None, None
    pts = np.argwhere(np.isin(lab, list(float_lab)))[:10]
    M['뜬자리예'] = [[int(p[2])+x0, int(p[0])+y0, int(p[1])+z0] for p in pts]
# 2) 걷기: 설 수 있는 칸(발밑 단단함 또는 사다리, 발·머리 통과) BFS. 이동: 옆 4칸 dy -3..+1, 사다리 칸에서 위아래
Y, Zn, Xn = A.shape
lad = np.array([n == 'ladder' for n in nm])[A]
pas = ~solid
stand = np.zeros(A.shape, bool)
stand[1:-1] = pas[1:-1] & pas[2:] & (solid[:-2] | lad[:-2] | lad[1:-1])
start = (137-y0, CZ+9-z0, CX-x0)                      # 문 밖 남쪽
sy = start[0]
while not stand[sy, start[1], start[2]] and sy < Y-2: sy += 1
start = (sy, start[1], start[2])
seen = np.zeros(A.shape, bool); seen[start] = True; q = collections.deque([start])
while q:
    y, z, x = q.popleft()
    nb = []
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for dy in (1, 0, -1, -2, -3):
            nb.append((y+dy, z+b, x+a))
    if lad[y, z, x] or lad[y-1, z, x]: nb += [(y+1, z, x), (y-1, z, x)]
    for (yy, zz, xx) in nb:
        if 1 <= yy < Y-1 and 0 <= zz < Zn and 0 <= xx < Xn and stand[yy, zz, xx] and not seen[yy, zz, xx]:
            if yy > y and not pas[y+2, z, x] and not lad[y, z, x]: continue          # 머리 위 막혀 점프 불가
            seen[yy, zz, xx] = True; q.append((yy, zz, xx))
def reach(yf):
    s = seen[yf-y0, CZ-5-z0:CZ+6-z0, CX-5-x0:CX+6-x0]; return int(s.sum())
M['걷기_닿는칸'] = {f'{n}층Y{yf}': reach(yf) for n, yf in ((1, 137), (2, 146), (3, 155), (4, 164))}
M['걷기_시작'] = [CX, sy+y0, CZ+9]
# 3) 계단 머리 위·사다리·랜턴
P = {(int(x), int(y), int(z)): s for (x, y, z), s in zip(POS.tolist(), ST.tolist())}
bad = []
for (x, y, z), s in P.items():
    if 'stone_brick_stairs' in s and 'half=bottom' in s and abs(x-CX) <= 5 and abs(z-CZ) <= 5:
        for k in (1, 2):
            if solid[y+k-y0, z-z0, x-x0]: bad.append(('계단머리', x, y, z, k))
    if s.startswith('minecraft:ladder'):
        if not solid[y-y0, z-z0, x-1-x0]: bad.append(('사다리뒤', x, y, z))
    if 'lantern' in s and not solid[y-1-y0, z-z0, x-x0]: bad.append(('랜턴받침', x, y, z))
M['계단·사다리·랜턴_문제'] = bad[:20]; M['계단·사다리·랜턴_문제수'] = len(bad)
# 4) 드러난 밑동(탑 밑 Y<136 놓은 칸 중 옆이 공기인 열의 세로 길이)
exp = collections.Counter()
for (x, y, z), s in P.items():
    if y < 136 and not s.endswith('air'):
        if any(pas[y-y0, z+b-z0, x+a-x0] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): exp[(x, z)] += 1
M['드러난밑동_최대세로'] = max(exp.values()) if exp else 0
M['드러난밑동_열수'] = len(exp); M['드러난밑동_3칸이상열'] = sum(1 for v in exp.values() if v >= 3)
M['최고Y'] = max(y for (x, y, z), s in P.items() if not s.endswith('air'))
# 5) 블록 6이웃이 모두 공기인 외톨이(잔해 포함)
lone = 0
for (x, y, z), s in P.items():
    if s.endswith('air'): continue
    if all(pas[y+c-y0, z+b-z0, x+a-x0] for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))): lone += 1
M['외톨이칸'] = lone
json.dump(M, open(OUT/f'검사_{VER}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(M, ensure_ascii=False))
