"""19-2 바람 고원 남쪽 들 돌벽돌 계단 줄 걷기 설계(정본 읽기만).
출처: 바람마을 B3 원본 맵의 진입로 A(SOUTH) 9칸 폭 흙길의 단차 계단. 09-2 정리에서 흙길만 걷고 계단은 남김 → 찌꺼기.
칸마다: 계단 둘레(8방, 다른 계단 칸 제외) 지면이 계단 높이 이상인 이웃이 절반 이상 → 그 자리를 둘레 맨 위 지면 블록으로 채움,
        아니면 → 공기로 두고 그 밑 칸을 둘레 지면 블록으로(흙이면 잔디로). 계단 위 풀·낙엽 등도 걷음.
모드: python s2_계단설계.py [전부|조각]   조각 = 굽은 조각(대각 가지) 몇 개만 남김(정할 것 선택지)
결과: 계단_칸.json(전부) / 계단_칸_조각.json, 계단_수치.json"""
import sys, json, gzip, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L, b31_io as io
from pathlib import Path
HERE = Path(__file__).parent
MODE = sys.argv[1] if len(sys.argv) > 1 else '전부'
X0_, Z0_, X1_, Z1_ = 4380, 2490, 5330, 2565
V, (X0, Z0) = L.read_box(X0_, Z0_, X1_, Z1_)
NM = io.REG.names; K = io.REG.keys
isst = np.array([n == 'stone_brick_stairs' for n in NM])
PLANT = lambda n: n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'leaf_litter', 'bush', 'firefly_bush', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'wildflowers', 'pink_petals', 'snow') or n.endswith('tulip')
SOFT = np.array([n in ('air', 'cave_air', 'void_air', 'water') or PLANT(n) for n in NM])
GROUND = np.array([n in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite', 'gravel', 'sand', 'red_sand', 'terracotta', 'rooted_dirt', 'moss_block', 'mud', 'packed_mud', 'snow_block', 'tuff', 'diorite', 'granite') for n in NM])
ys, zs, xs = np.nonzero(isst[V[64+60:64+90]]); ys = ys+60
stairs = sorted({(int(x+X0), int(y), int(z+Z0)) for y, z, x in zip(ys, zs, xs)})
S = {(x, z): y for x, y, z in stairs}
# 굽은 조각(대각 가지): x 4750-4815 z2495-2531, x5240-5290 z2505-2534, 5312 은 가지 끝
def diag(x, z): return (4750 <= x <= 4815 and z <= 2531) or (5240 <= x <= 5290 and z <= 2534) or (x == 5312)
# 보호: 설치 상자(+6), 고원밑 A-D 칸(+2)
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
boxes = []
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
    boxes.append((min(b[0], b[2])-6, min(b[1], b[3])-6, max(b[0], b[2])+6, max(b[1], b[3])+6))
gw = set()
for k in 'ABCD':
    for c in json.load(open(HERE.parent/f'설계시안/고원밑{k}_칸.json', encoding='utf8'))['칸']:
        if X0_-3 <= c['x'] <= X1_+3 and Z0_-3 <= c['z'] <= Z1_+3: gw.add((c['x'], c['z']))
def top(x, z):
    col = V[:, z-Z0, x-X0]; s = ~SOFT[col]; return int(383-np.argmax(s[::-1]))-64
st = collections.Counter(); cells = []; kept = []
for x, y, z in stairs:
    if MODE == '조각' and diag(x, z): kept.append((x, y, z)); continue
    if any(b[0] <= x <= b[2] and b[1] <= z <= b[3] for b in boxes): st['설치상자_건너뜀'] += 1; continue
    if any((x+dx, z+dz) in gw for dx in range(-2, 3) for dz in range(-2, 3)): st['고원밑칸_건너뜀'] += 1; continue
    nb = [(x+dx, z+dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if (dx or dz) and (x+dx, z+dz) not in S]
    hs = [top(a, b) for a, b in nb]; tops = []
    for a, b in nb:
        t = top(a, b); tb = NM[V[t+64, b-Z0, a-X0]]
        if GROUND[V[t+64, b-Z0, a-X0]]: tops.append(K[V[t+64, b-Z0, a-X0]])
    fillk = collections.Counter(tops).most_common(1)[0][0] if tops else 'minecraft:grass_block[snowy=false]'; fillb = fillk.split('[')[0].replace('minecraft:', '')
    hi = sum(1 for h in hs if h >= y)
    cur = K[V[y+64, z-Z0, x-X0]]
    if hi*2 >= len(hs):
        cells.append(dict(x=x, y=y, z=z, 전=cur, 후=fillk, 왜='계단→지면'))
        below = V[y-1+64, z-Z0, x-X0]
        if NM[below] == 'grass_block': cells.append(dict(x=x, y=y-1, z=z, 전=K[below], 후='minecraft:dirt', 왜='덮인 잔디→흙'))
        st['채움'] += 1
    else:
        cells.append(dict(x=x, y=y, z=z, 전=cur, 후='minecraft:air', 왜='계단→공기'))
        below = V[y-1+64, z-Z0, x-X0]
        if NM[below] in ('dirt', 'coarse_dirt') and fillb != NM[below]:
            cells.append(dict(x=x, y=y-1, z=z, 전=K[below], 후=fillk, 왜='드러난 흙→둘레 지면'))
        st['비움'] += 1
    st['채움재질_'+fillb] += 1
    up = V[y+1+64, z-Z0, x-X0]
    if PLANT(NM[up]) and NM[up] != 'air':
        cells.append(dict(x=x, y=y+1, z=z, 전=K[up], 후='minecraft:air', 왜='계단 위 풀'))
        st['위풀걷음'] += 1
# 자기 검사: 바꾼 뒤 높이 지도로 한 칸 구덩이·혹, 뜬 블록
Vn = V.copy()
for c in cells: Vn[c['y']+64, c['z']-Z0, c['x']-X0] = io.REG.idx[c['후']] if c['후'] in io.REG.idx else io.REG.get(c['후'].split('[')[0])
SOFTn = np.array([n in ('air', 'cave_air', 'void_air', 'water') or PLANT(n) for n in io.REG.names])
def topn(x, z):
    col = Vn[:, z-Z0, x-X0]; s = ~SOFTn[col]; return int(383-np.argmax(s[::-1]))-64
pit = bump = flo = 0; pits = []
for x, z in {(c['x'], c['z']) for c in cells}:
    t = topn(x, z); n4 = [topn(x+dx, z+dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    if all(h > t for h in n4): pit += 1; pits.append((x, t, z))
    if all(h < t for h in n4): bump += 1
    for y in range(t+1, t+6):
        if not SOFTn[Vn[y+64, z-Z0, x-X0]]: flo += 1
left = sum(1 for x, y, z in stairs if NM[Vn[y+64, z-Z0, x-X0]] == 'stone_brick_stairs')
# 남는 곧은 길 바닥 가장자리: z 줄을 따라 바닥 높이가 둘레와 다른 9칸 띠 테두리(정보)
st.update(계단=len(stairs), 바꿀칸=len(cells), 남은계단=left, 남긴조각계단=len(kept), 한칸구덩이=pit, 한칸혹=bump, 뜬블록=flo)
st['구덩이자리'] = pits[:20]
print(json.dumps(st, ensure_ascii=False))
tag = '' if MODE == '전부' else '_조각'
json.dump(dict(칸=cells), open(HERE/f'계단_칸{tag}.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(dict(st, 계단목록=stairs, 남긴조각=kept), open(HERE/f'계단_수치{tag}.json', 'w', encoding='utf8'), ensure_ascii=False)
