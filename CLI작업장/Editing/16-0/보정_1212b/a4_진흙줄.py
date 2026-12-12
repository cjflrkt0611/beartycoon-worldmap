"""체크 30-2: 엘프 남쪽 들의 곧은 진흙 줄 셋을 잔디로(정본 읽기만, 칸 목록만 만듦). 얇은(남북 두께 3 이하) 진흙 줄만."""
import sys, json, collections; from pathlib import Path
import numpy as np; from scipy import ndimage as nd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import _쓰기공용 as W; io, L = W.io, W.L
x0, z0, x1, z1 = 1050, 3805, 1125, 3860; V, (ox, oz) = L.read_box(x0, z0, x1, z1); N = np.array(io.REG.names); zi, xi = np.indices((z1-z0+1, x1-x0+1)); U = V[:, z0-oz:z1-oz+1, x0-ox:x1-ox+1]
A = np.isin(N, [n for n in N if n in ('air','cave_air','short_grass','tall_grass','fern','vine','bush','dead_bush','firefly_bush','leaf_litter','pink_petals','wildflowers','mangrove_propagule','brown_mushroom','red_mushroom') or n.endswith(('_leaves','_log','_wood','_tulip','carpet')) or n in ('dandelion','poppy','blue_orchid','allium','azure_bluet','oxeye_daisy','cornflower')])
h = 383-np.argmax(~A[U][::-1], 0); top = N[U[h, zi, xi]]
mud = np.isin(top, ['mud','packed_mud','muddy_mangrove_roots']); thick = nd.binary_opening(mud, np.ones((4, 1))); thin = mud & ~thick
if len(sys.argv) > 1:
    for z in range(z1-z0+1): print(z+z0, ''.join('#' if thin[z, x] else 'M' if mud[z, x] else '~' if top[z, x] == 'water' else '.' if top[z, x] == 'grass_block' else 'o' for x in range(x1-x0+1)))
l, n = nd.label(thin, np.ones((3, 3))); keep = np.zeros_like(thin)
for k in range(1, n+1):
    zz, xx = np.nonzero(l == k)
    if np.ptp(xx) >= 12 and np.ptp(zz) <= 3: keep |= l == k; print('줄', xx.min()+x0, xx.max()+x0, zz.min()+z0, zz.max()+z0, len(xx))
c = [dict(x=int(x+x0), y=int(h[z, x]-64), z=int(z+z0), 전=io.REG.keys[U[h[z, x], z, x]], 후='minecraft:grass_block[snowy=false]') for z, x in np.argwhere(keep)]
print(len(c), collections.Counter(q['전'] for q in c), 'Y', collections.Counter(q['y'] for q in c), '위 블록', collections.Counter(N[U[q['y']+65, q['z']-z0, q['x']-x0]] for q in c))
json.dump(dict(칸=c), open(Path(__file__).parent/'진흙줄_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
