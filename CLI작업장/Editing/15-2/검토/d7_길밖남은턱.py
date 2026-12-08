"""15-2 독립검토 7: 길 지도(SRC) 밖이지만 길에 붙은(2칸 안) 칸에 남은 옛 길 턱·길 재질(읽기만, 정본)."""
import sys, json, collections
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
from scipy import ndimage as ndi
D = np.load(WS/'Editing/15-2/길지도.npz'); SRC = D['SRC'] > 0; BIO = D['BIO']
BN = json.load(open(WS/'QA/15-2/길재질조사.json', encoding='utf8'))['바이옴이름']
SNOWB = {i for i, n in enumerate(BN) if n.split(':')[1] in ('snowy_plains', 'snowy_taiga', 'snowy_slopes', 'frozen_peaks', 'frozen_river')}
DESB = {i for i, n in enumerate(BN) if n.split(':')[1] == 'desert'}
near = ndi.binary_dilation(SRC, np.ones((5, 5), bool)) & ~SRC
# 가장 가까운 길 칸 바이옴
idx = ndi.distance_transform_edt(~SRC, return_distances=False, return_indices=True)
STEP = {'mossy_cobblestone_slab', 'sandstone_slab', 'cobblestone_slab', 'tuff_brick_slab', 'stone_brick_slab', 'mossy_stone_brick_slab', 'smooth_sandstone_slab', 'mossy_cobblestone_stairs', 'sandstone_stairs', 'cobblestone_stairs', 'tuff_brick_stairs', 'mud_brick_slab'}
PATHM = {'dirt_path', 'coarse_dirt', 'gravel', 'rooted_dirt', 'mossy_cobblestone', 'cobblestone', 'tuff_bricks', 'packed_mud', 'stone_bricks'}
SK = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'snow', 'leaf_litter', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'bush', 'firefly_bush', 'wildflowers', 'pink_petals', 'dandelion', 'poppy'}
T = 128; R = collections.Counter(); S = collections.defaultdict(list)
tiles = sorted({(z//T, x//T) for z, x in zip(*np.nonzero(near))})
for n, (tz, tx) in enumerate(tiles):
    x0, z0 = tx*T, tz*T
    V, (X0, Z0) = L.read_box(x0, z0, x0+T-1, z0+T-1); nm = io.REG.names
    skip = np.array([k in SK or k.endswith('_leaves') for k in nm])
    for z, x in zip(*np.nonzero(near[z0:z0+T, x0:x0+T])):
        Z, X = z0+z, x0+x; c = V[:, Z-Z0, X-X0]
        nz = np.nonzero(~skip[c])[0]
        if not len(nz): continue
        a = nz[-1]; top = nm[c[a]]
        rz, rx = idx[0][Z, X], idx[1][Z, X]; bi = int(BIO[rz, rx])
        reg = '툰드라' if bi in SNOWB else '사막' if bi in DESB else '그밖'
        d = 1 if max(abs(rz-Z), abs(rx-X)) <= 1 else 2
        kind = '턱' if top in STEP else '길재질' if top in PATHM else None
        if kind is None: continue
        k = f'{reg} {kind} {top} 거리{d}'; R[k] += 1
        if len(S[f'{reg} {kind}']) < 300: S[f'{reg} {kind}'].append((int(X), int(a-63), int(Z), top))
    if n % 40 == 0: print(n, len(tiles), flush=True)
res = dict(통계=dict(sorted(R.items(), key=lambda t: -t[1])), 표본=dict(S))
json.dump(res, open(Path(__file__).with_name('d7_길밖남은턱.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res['통계'], ensure_ascii=False, indent=0))
