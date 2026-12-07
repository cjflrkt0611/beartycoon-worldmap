"""15-0 D1 다리 정본 설치(12/07 사용자 "시안대로 설치").
1) 옛 북쪽 짙은 참나무 다리(x4006–4135, z2537–2543, Y71–72 판자·울타리) 걷기: 땅 위에 얹힌 칸은 잔디, 물 위는 공기.
2) 옛 남쪽 돌벽돌 다리(x3880–4130, z2755–2765, Y66–83 통짜 덩어리) 걷기 → 그 밑 둑·강바닥을 남북 이웃 땅 높이로 이어 되살림(강 안은 Y62까지 물).
3) 새 석재 다리(QA/15-0/D1다리_설계.json, z2750 중심) 놓기. 둑 위 머리(x<3968, x>4068)는 설계도 밑이 뜨면 땅까지 돌로 받침, 갑판 위 5칸은 비움.
4) 물 막기: 바뀐 칸 근처 물 옆·아래가 공기면 그 공기를 물이 아닌 돌로(강바닥) 또는 그대로 둠(강 수면 위는 정상).
실행: python -I -X utf8 Source/15-0_D1다리설치.py [plan|write]  (write: 게임 꺼짐 확인, 리전 백업 백업/15-0/D1다리_전/region)"""
import sys, json, subprocess, shutil, collections, re
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
BK = WS/'백업/15-0/D1다리_전/region'
X0_, Z0_, X1_, Z1_ = 3860, 2500, 4220, 2790
V, (X0, Z0) = L.read_box(X0_, Z0_, X1_, Z1_); V0 = V.copy()
G = lambda n, **p: io.REG.get(n, **p)
AIR = G('air'); WATER = G('water', level='0'); GRASS = G('grass_block', snowy='false'); DIRT = G('dirt'); STONE = G('stone'); GRAVEL = G('gravel')
def names(): return [n.split('[')[0] for n in io.REG.names]
NATSET = {'stone', 'dirt', 'grass_block', 'gravel', 'andesite', 'diorite', 'granite', 'tuff', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'clay', 'sand', 'red_sand',
          'calcite', 'deepslate', 'mud', 'dirt_path', 'sandstone', 'red_sandstone', 'packed_mud'}
def isnat(b): return b in NATSET or b.endswith(('terracotta', '_ore'))
st = collections.Counter()
def I(x, z): return z - Z0, x - X0
# ---------------------------------------------------------------- 1) 북쪽 다리
nm = names()
for x in range(4000, 4141):
    for z in range(2530, 2551):
        i, j = I(x, z)
        for y in range(64 + 68, 64 + 76):
            b = nm[V[y, i, j]]
            if b in ('dark_oak_planks', 'dark_oak_fence', 'dark_oak_slab', 'lantern'):
                below = nm[V[y - 1, i, j]]
                V[y, i, j] = GRASS if (isnat(below) and y - 64 <= 71 and b == 'dark_oak_planks' and isnat(nm[V[y - 1, i, j]]) and nm[V[y - 2, i, j]] != 'water') else AIR
                st['북쪽다리_걷은칸'] += 1
# 잔디 밑이 잔디면 흙으로
nm = names()
# ---------------------------------------------------------------- 2) 남쪽 다리
BR = {'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'stone_brick_slab', 'stone_brick_stairs', 'stone_brick_wall', 'mossy_stone_brick_wall', 'mossy_stone_brick_slab', 'lantern', 'chiseled_stone_bricks'}
SB0, SB1 = 3870, 4135
for x in range(SB0, SB1 + 1):
    for z in range(2754, 2767):
        i, j = I(x, z)
        for y in range(64 + 60, 64 + 90):
            if nm[V[y, i, j]] in BR: V[y, i, j] = AIR; st['남쪽다리_걷은칸'] += 1
nm = names()
def nat_top(i, j):
    col = V[:, i, j]
    for y in range(64 + 100, 0, -1):
        if isnat(nm[col[y]]): return y
    return 0
def water_top(i, j):
    col = V[:, i, j]
    for y in range(64 + 70, 64 + 50, -1):
        if nm[col[y]] == 'water': return y
    return None
for x in range(SB0, SB1 + 1):
    iN, j = I(x, 2752); iS, _ = I(x, 2768)
    gN, gS = nat_top(iN, j), nat_top(iS, j)
    tN, tS = V[gN, iN, j], V[gS, iS, j]
    wet = water_top(iN, j) is not None or water_top(iS, j) is not None
    for z in range(2753, 2768):
        i, _ = I(x, z); f = (z - 2752) / (2768 - 2752)
        tgt = int(round(gN + (gS - gN) * f))
        cur = nat_top(i, j)
        if cur < tgt:
            for y in range(cur + 1, tgt): V[y, i, j] = STONE if y < tgt - 3 else DIRT
            top = tN if f < 0.5 else tS
            V[tgt, i, j] = top if nm[top] not in ('grass_block', 'dirt_path') else (GRASS if tgt >= 64 + 63 else DIRT)
            st['되살린열'] += 1; st['채운칸'] += tgt - cur
        g2 = max(cur, tgt)
        if wet and g2 < 64 + 62:
            for y in range(g2 + 1, 64 + 63):
                if nm[V[y, i, j]] in ('air', 'cave_air'): V[y, i, j] = WATER; st['물채움'] += 1
# ---------------------------------------------------------------- 3) 새 다리
D = json.load(open(WS/'QA/15-0/D1다리_설계.json', encoding='utf8'))['블록']
def parse(s):
    m = re.match(r'([a-z_]+)(?:\[(.*)\])?$', s); p = dict(kv.split('=') for kv in m.group(2).split(',')) if m.group(2) else {}
    return G(m.group(1), **p)
cells = {}
for k, s in D.items():
    x, y, z = map(int, k.split(',')); cells[(x, y, z)] = parse(s)
nm = names()
cols = collections.defaultdict(list)
for (x, y, z) in cells: cols[(x, z)].append(y)
for (x, y, z), v in cells.items():
    i, j = I(x, z); V[y + 64, i, j] = v
st['다리칸'] = len(cells)
nm = names()
RIV0, RIV1 = 3968, 4068
for (x, z), ys in cols.items():
    i, j = I(x, z); lo, hi = min(ys), max(ys)
    if x < RIV0 or x > RIV1:                                       # 둑 위: 밑 받침
        g = nat_top(i, j) - 64
        for y in range(g + 1, lo):
            if (x, y, z) not in cells: V[y + 64, i, j] = STONE if y < lo - 1 else G('stone_bricks'); st['받침칸'] += 1
    for y in range(hi + 1, hi + 6):                                 # 갑판 위 비움(자연 블록·풀·물)
        if (x, y, z) in cells: continue
        b = nm[V[y + 64, i, j]]
        if b not in ('air', 'cave_air', 'water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant') and not b.startswith(('stone_brick', 'mossy_stone', 'cobble', 'lantern', 'chiseled')): V[y + 64, i, j] = AIR; st['갑판위비움'] += 1
# 아치 밑(강 위 Y63–) 남은 옛 물·블록: 설계도 밖이면 그대로. 둑 위 머리 끝 앞 1칸에 걸린 풀 걷기
nm = names()
# ---------------------------------------------------------------- 4) 검사: 바뀐 곳 둘레 물이 옆·아래 공기와 닿는지
Dm = V != V0
from scipy import ndimage as nd
zone = nd.binary_dilation(Dm, iterations=2)
air = np.array([n in ('air', 'cave_air') for n in nm])[V]; wat = np.array([n == 'water' for n in nm])[V]
side = np.zeros_like(air)
for a_, s_ in ((1, 1), (1, -1), (2, 1), (2, -1)): side |= np.roll(air, s_, a_)
side[1:] |= air[:-1]
leak = wat & side & zone
st['물샐자리'] = int(leak.sum())
lk = [(int(X0 + c), int(a - 64), int(Z0 + b)) for a, b, c in zip(*np.nonzero(leak))][:10]
st['바뀐열'] = int(Dm.any(0).sum())
regs = sorted({f'r.{(X0 + c) // 512}.{(Z0 + b) // 512}.mca' for b, c in zip(*np.nonzero(Dm.any(0)))})
print(json.dumps(dict(st), ensure_ascii=False), regs, lk)
for (x, y, z) in lk[:3]:
    i, j = I(x, z); y_ = y + 64
    print('  샐곳', (x, y, z), {k: nm[V[y_ + dy, i + dz, j + dx]] for k, (dy, dz, dx) in dict(아래=(-1, 0, 0), 북=(0, -1, 0), 남=(0, 1, 0), 서=(0, 0, -1), 동=(0, 0, 1)).items()})
if MODE == 'write':
    BK.mkdir(parents=True, exist_ok=True)
    for f in regs:
        if not (BK/f).exists(): shutil.copy2(L.AR/f, BK/f)
    L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
json.dump(dict(통계=st, 리전=regs, 샐곳=lk), open(WS/f'QA/15-0/D1다리설치_{MODE}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
