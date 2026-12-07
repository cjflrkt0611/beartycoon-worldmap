"""15-1 D1 다리 독립 검토 결함 → 고칠 칸 목록(읽기만). 출력 Editing/15-1/고침_D1.json
1·6 갑판과 같은 높이 난간 담(옆 칸이 걷는 꽉 찬 칸) → 그 칸은 돌벽돌, 담·랜턴 기둥을 한 칸 위로, 담 이음 상태 다시 계산
2 강바닥 잔디·흙(물 밑 윗면) → 둘레 강바닥 재질, 3 둑 잔디 띠 z2754–2758 → 둘레 둑 재질, 4 옛 북쪽 다리 통나무 기둥 → 이웃 열 같은 높이 블록"""
import sys, json, collections
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L, scan151
cells = {}; note = collections.Counter()
x0, x1, z0, z1 = 3880, 4160, 2496, 2800
V, (X0, Z0) = L.read_box(x0, z0, x1, z1); T = scan151.tables(); nm = io.REG.names; keys = io.REG.keys
N = V.copy()
def g(x, y, z): return V[y+64, z-Z0, x-X0]
def setn(x, y, z, k, why):
    N[y+64, z-Z0, x-X0] = io.REG.get(*(lambda s: (s.split('[')[0], dict(kv.split('=') for kv in s[:-1].split('[')[1].split(','))) if '[' in s else (s, {}))(k)[:1], **((lambda s: dict(kv.split('=') for kv in s[:-1].split('[')[1].split(',')) if '[' in s else {})(k))); note[why] += 1
air = T['air']; wall = np.array([n.endswith('_wall') for n in nm]); full = np.array([(T['ground'][i] or T['art'][i]) and not any(s in n for s in ('slab', 'stairs', 'wall', 'fence', 'lantern', 'chain', 'torch')) and not T['air'][i] for i, n in enumerate(nm)])
# 1 난간
BX = (3925, 4125, 2740, 2760, 66, 85)
raise_cols = set()
for y in range(BX[4], BX[5]):
    for z in range(BX[2], BX[3]+1):
        for x in range(BX[0], BX[1]+1):
            b = g(x, y, z)
            if not wall[b] or wall[g(x, y-1, z)]: continue          # 담 줄의 맨 아래 칸만
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n_ = g(x+dx, y, z+dz)
                if full[n_] and air[g(x+dx, y+1, z+dz)] and air[g(x+dx, y+2, z+dz)]:
                    raise_cols.add((x, y, z)); break
for (x, y, z) in raise_cols:
    top = y
    while not air[g(x, top+1, z)]: top += 1
    if top - y > 8: note['기둥 너무 김 건너뜀'] += 1; continue
    if not air[g(x, top+1, z)]: continue
    for yy in range(top, y-1, -1): N[yy+1+64, z-Z0, x-X0] = V[yy+64, z-Z0, x-X0]
    N[y+64, z-Z0, x-X0] = io.REG.get('minecraft:stone_bricks'); note['1 난간·기둥 한 칸 올림(열)'] += 1
# 6 담 이음 상태 다시 계산(바뀐 칸 둘레)
wallN = lambda i: nm[i].endswith('_wall')
conn = lambda i: wallN(i) or full[i] or nm[i].endswith(('_fence_gate',))
changed = np.argwhere(N != V)
for (a, b, c) in changed:
    for (aa, bb, cc) in ((a, b, c), (a+1, b, c), (a-1, b, c), (a, b+1, c), (a, b-1, c), (a, b, c+1), (a, b, c-1)):
        i = N[aa, bb, cc]
        if not wallN(i): continue
        side = {}
        for k, (db, dc) in {'north': (-1, 0), 'south': (1, 0), 'west': (0, -1), 'east': (0, 1)}.items():
            side[k] = 'low' if conn(N[aa, bb+db, cc+dc]) else 'none'
        above = N[aa+1, bb, cc]
        straight = (side['north'] == side['south'] == 'low' and side['east'] == side['west'] == 'none') or (side['east'] == side['west'] == 'low' and side['north'] == side['south'] == 'none')
        up = 'false' if straight and not (wallN(above) or 'lantern' in nm[above] or 'torch' in nm[above]) else 'true'
        N[aa, bb, cc] = io.REG.get(nm[i], **side, up=up, waterlogged='false')
# 2 강바닥 잔디·흙(물 밑 윗면)
bedmat = collections.Counter()
for x in range(3971, 4068):
    for z in list(range(2738, 2750)) + list(range(2771, 2783)):
        for y in range(61, 40, -1):
            if not air[g(x, y, z)] and nm[g(x, y, z)] != 'water':
                if nm[g(x, y+1, z)] == 'water': bedmat[keys[g(x, y, z)]] += 1
                break
mats = [k for k, _ in bedmat.most_common(8) if 'grass' not in k and 'dirt' not in k and not T['art'][io.REG.idx[k]]][:3] or ['minecraft:sand']
for x in range(3971, 4068):
    for z in range(2751, 2770):
        for y in range(61, 50, -1):
            b = g(x, y, z)
            if nm[b] in ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant'): continue
            if nm[b] in ('grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt') and nm[g(x, y+1, z)] in ('water', 'seagrass', 'tall_seagrass'):
                N[y+64, z-Z0, x-X0] = io.REG.get(mats[(x*31+z*17) % len(mats)]); note['2 강바닥 잔디·흙 → '+'/'.join(m.split(':')[1] for m in mats)] += 1
            break
# 3 둑 잔디 띠: z2754–2758 의 잔디 윗면 → 둘레(z2759–2764) 윗면 비잔디 재질 중 가장 흔한 것
def topy(x, z):
    for y in range(100, 50, -1):
        b = g(x, y, z)
        if not air[b] and not T['plant'][b]: return y
for (xa, xb) in ((3930, 3968), (4068, 4110)):
    for x in range(xa, xb+1):
        for z in range(2754, 2759):
            y = topy(x, z)
            if y is None or nm[g(x, y, z)] != 'grass_block': continue
            c = collections.Counter()
            for dx in range(-4, 5):
                for zz in range(2759, 2766):
                    yy = topy(x+dx, zz)
                    if yy is not None and nm[g(x+dx, yy, zz)] not in ('grass_block', 'water', 'dirt') and not T['art'][g(x+dx, yy, zz)]: c[keys[g(x+dx, yy, zz)]] += 1
            if not c: note['3 둑 둘레 재질 없음'] += 1; continue
            N[y+64, z-Z0, x-X0] = io.REG.get(*[c.most_common(1)[0][0].split('[')[0]]); note['3 둑 잔디 띠 → 둘레 재질'] += 1
            for yy in (y+1, y+2):
                if T['plant'][g(x, yy, z)]: N[yy+64, z-Z0, x-X0] = io.AIR
# 4 옛 통나무 기둥
for x in (4025, 4055, 4085, 4115):
    for z in (2537, 2543):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for y in range(50, 80):
                    if nm[g(x+dx, y, z+dz)] == 'oak_log':
                        ref = g(x+dx, y, z+dz+(3 if z == 2543 else -3))
                        N[y+64, z+dz-Z0, x+dx-X0] = ref if not nm[ref].endswith('_log') else io.REG.get('minecraft:water'); note['4 옛 통나무 기둥 걷기'] += 1
for (a, b, c) in np.argwhere(N != V):
    cells[(int(X0+c), int(a-64), int(Z0+b))] = dict(x=int(X0+c), y=int(a-64), z=int(Z0+b), 전=keys[V[a, b, c]], 후=keys[N[a, b, c]])
json.dump({'칸': list(cells.values())}, open(WS/'Editing/15-1/고침_D1.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(cells), dict(note))
