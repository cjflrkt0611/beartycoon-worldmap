"""22-5 독립 검토 2: 놓은 칸 받침·덩굴 상태·케른 뜬 덩어리·길 위·종 틀(읽기만)."""
import sys, json, collections
from pathlib import Path
HERE = Path(__file__).parent; WS = HERE.parents[2]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
K = io.REG.keys
FX = json.load(open(WS/'QA/22-5/되돌림.json', encoding='utf8')); want = {(e['x'], e['y'], e['z']): e['후'] for e in FX}
cache = {}
def W(x, y, z):
    key = (x >> 4, z >> 4)
    if key not in cache: cache[key] = L.read_box(x & ~15, z & ~15, (x & ~15)+15, (z & ~15)+15)
    V, (ox, oz) = cache[key]; return K[V[y+64, z-oz, x-ox]]
def nm(s): return s.split('[')[0].split(':')[-1]
SOFT = ('air', 'cave_air', 'water', 'lava', 'short_grass', 'tall_grass', 'fern', 'snow', 'vine', 'cave_vines', 'cave_vines_plant', 'red_mushroom', 'brown_mushroom', 'moss_carpet', 'pink_petals', 'sugar_cane', 'dead_bush', 'glow_lichen', 'leaf_litter')
def full(s):
    n = nm(s); return n not in SOFT and not n.endswith(('_carpet', '_slab', '_stairs', 'torch', 'lantern', 'chain', '_button', 'pressure_plate', '_sign', '_banner', 'flower_pot', '_fence', '_wall', 'bars', 'pane', 'ladder', 'trapdoor', '_door', 'gate', 'bell', 'flower', 'sapling', 'petals'))
print('== 덩굴')
for (x, y, z), s in sorted(want.items()):
    if 'vines' not in s: continue
    up, dn = W(x, y+1, z), W(x, y-1, z)
    ok_up = full(up) or nm(up) == 'cave_vines_plant' or nm(up).endswith('leaves')
    tip_ok = (nm(s) == 'cave_vines') == (nm(dn) not in ('cave_vines', 'cave_vines_plant'))
    print((x, y, z), nm(s), s[s.find('['):], '위', nm(up), up[up.find('['):] if '[' in up else '', '아래', nm(dn), 'OK' if ok_up and tip_ok else '!!')
print('== 카펫·꽃잎·이끼·나무')
for (x, y, z), s in sorted(want.items()):
    n = nm(s)
    if n in ('moss_carpet', 'pink_petals', 'moss_block', 'dark_oak_wood'):
        print((x, y, z), s, '아래', W(x, y-1, z), '위', W(x, y+1, z), '옆', [nm(W(x+a, y, z+b)) for a, b in ((1,0),(-1,0),(0,1),(0,-1))])
print('== 종 틀')
for (x, y, z), s in sorted(want.items()):
    if nm(s) != 'stripped_spruce_log': continue
    print((x, y, z), s, '옆', [(a, b, W(x+a, y, z+b).replace('minecraft:', '')) for a, b in ((1,0),(-1,0),(0,1),(0,-1))], '아래', W(x, y-1, z).replace('minecraft:', ''), '위', nm(W(x, y+1, z)))
for x in range(4466, 4481):
    for z in range(1939, 1954):
        for y in range(120, 160):
            b = W(x, y, z)
            if nm(b) == 'bell': print('종', (x, y, z), b, '위', W(x, y+1, z), '옆x', nm(W(x-1, y, z)), nm(W(x+1, y, z)), '옆z', nm(W(x, y, z-1)), nm(W(x, y, z+1)))
# 케른
print('== 케른')
cairn = {k: s for k, s in want.items() if 2280 <= k[0] <= 2310}
path = set()
for x in range(2280, 2311):
    for z in range(2890, 2941):
        for y in range(-16, 4):
            if nm(W(x, y, z)) == 'dirt_path': path.add((x, y, z))
print('케른 칸', len(cairn), '흙길 칸', len(path))
pc = {(x, z) for x, y, z in path}
on_path = [k for k in cairn if (k[0], k[2]) in pc]
above_path = [(x, y, z) for (x, y, z) in path if (x, y+1, z) in cairn or (x, y+2, z) in cairn]
adj_path = [k for k in cairn if any((k[0]+a, k[2]+b) in pc for a in (-1,0,1) for b in (-1,0,1))]
print('길 열 위에 놓은 칸', on_path, '길 바로 위 1~2칸', above_path, '길 둘레 1칸 안', adj_path)
# 길 위 2칸 머리 공간이 막혔는지(전부)
blocked = [(x, y, z, W(x, y+1, z), W(x, y+2, z)) for (x, y, z) in path if full(W(x, y+1, z)) or full(W(x, y+2, z))]
print('길 위 머리공간 막힘(기존 포함)', len(blocked), blocked[:8])
# 뜬 덩어리: 새 칸에서 단단한 블록으로 6방향 이어 땅(y가 낮은 쪽, 지면 아래) 닿는지
def grounded(k):
    seen = {k}; st = [k]
    while st:
        x, y, z = st.pop()
        if (x, y, z) not in cairn and full(W(x, y, z)):
            # 기존 단단한 블록이면 그 밑이 단단한지 한 단계만 보지 않고 땅으로 봄
            return True
        for a, b, c in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            n = (x+a, y+b, z+c)
            if n not in seen and (n in cairn or full(W(*n))): seen.add(n); st.append(n)
    return False
fl = [k for k in cairn if not grounded(k)]
print('뜬 새 돌', fl)
under = collections.Counter(nm(W(x, y-1, z)) for (x, y, z) in cairn)
print('새 돌 바로 아래', under)
# 높이 범위
ys = [k[1] for k in cairn]; print('케른 새 칸 y', min(ys), max(ys))
