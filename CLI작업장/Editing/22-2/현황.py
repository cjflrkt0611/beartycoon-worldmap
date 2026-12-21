"""22-2 마을별 길·소품 현황(읽기만): 설치 기록 건물을 60칸 안끼리 묶어 마을로, 묶음 둘레 맨 위 블록 중 길 재질·소품 블록을 셈."""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/22-0'))
import numpy as np, b94_lib as L, b31_io as io, scan151
import 건물대조 as G
E = [d for d in G.log_entries() if d.get('box')]
P = []
for d in E:
    b = d['box']; P.append((min(b['x1'], b['x2']), min(b['z1'], b['z2']), max(b['x1'], b['x2']), max(b['z1'], b['z2']), d['label']))
# 묶기(상자 사이 거리 60 이하)
par = list(range(len(P)))
def f(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for i in range(len(P)):
    for j in range(i):
        a, b = P[i], P[j]
        dx = max(0, max(a[0], b[0]) - min(a[2], b[2])); dz = max(0, max(a[1], b[1]) - min(a[3], b[3]))
        if max(dx, dz) <= 60: par[f(i)] = f(j)
G_ = collections.defaultdict(list)
for i in range(len(P)): G_[f(i)].append(i)
PATH = ('dirt_path', 'cobblestone', 'mossy_cobblestone', 'gravel', 'cut_red_sandstone', 'smooth_sandstone', 'polished_basalt', 'smooth_basalt', 'stone_bricks', 'cobblestone_slab', 'mossy_cobblestone_slab', 'andesite_slab', 'polished_andesite', 'bricks', 'mud_bricks', 'packed_mud', 'end_stone_bricks', 'spruce_planks', 'oak_planks')
PROP = ('barrel', 'hay_block', 'composter', 'chest', 'farmland', 'cauldron', 'lantern', 'campfire', 'flower_pot', 'potted', 'bell', 'lectern', 'crafting_table', 'smoker', 'grindstone', 'anvil', 'fletching_table', 'loom', 'decorated_pot', 'scaffolding', 'bookshelf')
out = []
for g, idx in sorted(G_.items(), key=lambda t: -len(t[1])):
    x0 = min(P[i][0] for i in idx) - 15; z0 = min(P[i][1] for i in idx) - 15; x1 = max(P[i][2] for i in idx) + 15; z1 = max(P[i][3] for i in idx) + 15
    x0, z0 = max(x0, 0), max(z0, 0); x1, z1 = min(x1, 5999), min(z1, 5999)
    V, (ox, oz) = L.read_box(x0, z0, x1, z1); T = scan151.tables(); k = io.REG.keys
    inb = np.zeros((z1 - z0 + 1, x1 - x0 + 1), bool)
    for i in idx:
        a = P[i]; inb[max(a[1] - z0, 0):a[3] - z0 + 1, max(a[0] - x0, 0):a[2] - x0 + 1] = True
    sub = V[:, z0 - oz:z1 - oz + 1, x0 - ox:x1 - ox + 1]
    solid = ~(T['air'] | T['plant'] | T['fluid'] | T['leaf'])
    S = solid[sub]; top = S.shape[0] - 1 - np.argmax(S[::-1], axis=0)
    tb = np.take_along_axis(sub, top[None], 0)[0]
    names = np.array([s.split('[')[0].split(':')[-1] for s in k])
    tn = names[tb]
    outside = ~inb
    path = np.isin(tn, PATH) & outside
    # 소품: 상자 밖 땅 위 2칸 안 블록
    above = [np.take_along_axis(sub, np.minimum(top + d, sub.shape[0] - 1)[None], 0)[0] for d in (1, 2)]
    pr = sum(int((np.char.startswith(names[a].astype(str), PROP) if False else np.isin(names[a], PROP) | np.char.startswith(names[a].astype(str), 'potted')).__and__(outside).sum()) for a in above)
    labs = collections.Counter(P[i][4] for i in idx)
    out.append(dict(건물수=len(idx), 범위=[x0, z0, x1, z1], 바깥열=int(outside.sum()), 길열=int(path.sum()), 길몫=round(path.sum() / max(outside.sum(), 1), 3), 바깥소품=pr, 건물=[f'{a}×{c}' if c > 1 else a for a, c in labs.most_common(6)]))
for r in out: print(r)
json.dump(out, open('현황.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
