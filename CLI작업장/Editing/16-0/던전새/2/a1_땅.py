"""2호 자리 땅 읽기(읽기만): 정본 r.8.7 둘레 상자 → 높이·겉 재질·사람이 놓은 것 찾기, 옛 2호 칸 '후'와 지금 대조. 결과 a1_땅.npz, a1_땅.json"""
import sys, json, collections; from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
X0, Z0, X1, Z1 = 4352, 3584, 4543, 3759
V, (ox, oz) = L.read_box(X0, Z0, X1, Z1)
np.save(HERE/'a1_V.npy', V); json.dump([ox, oz], open(HERE/'a1_origin.json', 'w'))
names = np.array(io.REG.names); keys = io.REG.keys
air = L.lut(lambda i, n: n in ('air', 'cave_air', 'void_air'))
# 높이(가장 위 비공기 아닌 고체, 풀·꽃 제외)
soft = L.lut(lambda i, n: n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'dead_bush', 'cactus', 'short_dry_grass', 'tall_dry_grass', 'fern', 'snow') or 'flower' in n)
solid = ~soft[V]
H = 383 - np.argmax(solid[::-1], axis=0) - 64
top = V[H+64, np.arange(V.shape[1])[:, None], np.arange(V.shape[2])[None, :]]
np.save(HERE/'a1_H.npy', H)
# 옛 칸 대조
C = json.load(open(HERE.parents[1]/'던전옮김/옮김2_칸.json', encoding='utf8'))['칸']
bad = 0; ex = []
for c in C:
    k = keys[V[c['y']+64, c['z']-oz, c['x']-ox]]
    if k != c['후']:
        bad += 1; ex.append((c['x'], c['y'], c['z'], c['후'], k))
# 자연 아닌 블록(겉 Y60–110)
NAT = ('sand', 'sandstone', 'red_sand', 'terracotta', 'stone', 'dirt', 'gravel', 'water', 'air', 'cave_air', 'grass', 'dead_bush', 'cactus', 'coarse_dirt', 'granite', 'diorite', 'andesite', 'deepslate', 'tuff', 'ore', 'clay', 'dry_grass', 'grass_block', 'bedrock', 'lava', 'calcite', 'smooth_sandstone', 'cut_sandstone', 'chiseled_sandstone', 'magma', 'obsidian', 'moss', 'podzol', 'rooted_dirt', 'cobweb', 'mud')
nat = L.lut(lambda i, n: any(n == a or n.endswith('_'+a) or a in n for a in NAT))
old = {(c['x'], c['y'], c['z']) for c in C}
cnt = collections.Counter(); pos = collections.defaultdict(list)
for y in range(-20, 130):
    sl = V[y+64]
    zz, xx = np.nonzero(~nat[sl])
    for z, x in zip(zz, xx):
        p = (x+ox, y, z+oz)
        if p in old: continue
        n = names[sl[z, x]]; cnt[n] += 1
        if len(pos[n]) < 6: pos[n].append(p)
print('옛 칸', len(C), '후와 다름', bad, ex[:5])
print('높이 min/max', H.min(), H.max())
for n, c in cnt.most_common(40): print(n, c, pos[n][:4])
# 겉 재질
tc = collections.Counter(names[top].ravel()); print('겉', tc.most_common(12))
# 높이 지도 16칸 간격 출력
for z in range(Z0, Z1+1, 8):
    print(z, ' '.join(f'{H[z-oz, x-ox]:3d}' for x in range(X0, X1+1, 8)))
json.dump(dict(다름=bad, 예=ex[:20], 자연아님={n: [c, pos[n]] for n, c in cnt.most_common(60)}), open(HERE/'a1_땅.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
