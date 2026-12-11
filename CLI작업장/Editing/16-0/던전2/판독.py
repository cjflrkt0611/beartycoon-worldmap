"""16-0 던전2 판독(읽기만): 고대 기계 1 둘레 x4670–4820, z3050–3190 → 판독_d2.npz, names_d2.json, d2_G.npy(지면 높이),
설치 기록 지금 상태(설치기록_지금.json, 상자 둘레 300칸 안 건물), 지은 것(기계) 칸 요약 출력."""
import sys, json, os, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '던전7'))
from 공용 import game_guard, records, L, io
HERE = os.path.dirname(os.path.abspath(__file__))   # 공용의 HERE(던전7)를 쓰지 않음
game_guard()
V, (X0, Z0) = L.read_box(4670, 3050, 4820, 3190)
keys = [str(k) for k in io.REG.keys]
base = [k.split('[')[0].replace('minecraft:', '') for k in keys]
np.savez_compressed(os.path.join(HERE, '판독_d2.npz'), V=V, X0=X0, Z0=Z0)
json.dump(keys, open(os.path.join(HERE, 'names_d2.json'), 'w', encoding='utf8'))
SOFT = ('air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'fern', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'cactus', 'cactus_flower', 'snow', 'water')
soft = np.array([b in SOFT or b.endswith(('_leaves', 'flower', '_sapling', 'bush')) for b in base])
hard = ~soft[V]
G = V.shape[0] - 1 - np.argmax(hard[::-1], axis=0) - 64
np.save(os.path.join(HERE, 'd2_G.npy'), G)
print(V.shape, X0, Z0, 'G 범위', G.min(), G.max())
NAT = {'sand', 'terracotta', 'red_sand', 'sandstone', 'stone', 'dirt', 'gravel', 'air', 'cave_air', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'cactus', 'cactus_flower',
       'orange_terracotta', 'red_terracotta', 'yellow_terracotta', 'brown_terracotta', 'white_terracotta', 'light_gray_terracotta', 'coarse_dirt', 'deepslate', 'bedrock', 'water'}
# 지은 것(자연 아님) 칸
built = np.array([b not in NAT for b in base])[V]
ys, zs, xs = np.nonzero(built)
c = collections.Counter(base[V[y, z, x]] for y, z, x in zip(ys, zs, xs))
print('지은 것 칸', len(ys), c.most_common(40))
if len(ys):
    print('지은 것 범위 x', xs.min() + X0, xs.max() + X0, 'z', zs.min() + Z0, zs.max() + Z0, 'y', ys.min() - 64, ys.max() - 64)
# 기계 둘레(4710–4780, 3100–3170) 지은 것 열 지도(최고 y)
top = np.full(V.shape[1:], -999)
for y, z, x in zip(ys, zs, xs): top[z, x] = max(top[z, x], y - 64)
np.save(os.path.join(HERE, 'd2_built_top.npy'), top)
for y in range(36, 76, 4):
    sl = V[y + 64, 3080 - Z0:3128 - Z0, 4712 - X0:4768 - X0]
    print(y, collections.Counter(base[i] for i in sl.ravel()).most_common(5))
log = records()
near = []
for e in log:
    b = e.get('box') or {}
    if not b: continue
    if b['x2'] >= 4400 and b['x1'] <= 5100 and b['z2'] >= 2800 and b['z1'] <= 3450:
        near.append(dict(n=str(e.get('n')), label=str(e.get('label')), box=[b[k] for k in ('x1', 'z1', 'x2', 'z2', 'y1', 'y2')]))
json.dump(dict(전체=len(log), 둘레=near), open(os.path.join(HERE, '설치기록_지금.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('설치 기록', len(log), '둘레', [(n['label'], n['box']) for n in near])
