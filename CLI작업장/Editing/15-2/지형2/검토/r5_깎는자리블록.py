"""독립 검토 5: (1) 가지 능선 둘레 경사 전/후 (npz), (2) 정본을 읽기만 해서 깎는 자리(새 지면 위 ~ 옛 지면+2)에 남게 될 블록,
메우는 자리(옛 지면 위 ~ 새 지면)에 막힌 블록을 센다. build()는 깎을 때 공기·풀·자연 땅만 걷으므로 그 밖 블록은 공중에 남는다."""
import json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import sys
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
E = WS/'Editing/15-2/지형2/엘프'; OUT = WS/'Editing/15-2/지형2/검토'
s = np.load(E/'설계.npz'); BX0, BZ0 = [int(v) for v in s['origin']]; G, NEW = s['G'].astype(int), s['NEW'].astype(int); D = NEW-G
js = json.load(open(E/'설계_수치.json', encoding='utf8')); SZ, SX = G.shape; T = 128
res = {}
# (1) 가지 능선 둘레: 가지 길 70칸 안 & 테 바깥(지금 지면 < 110)에서 바뀐 칸의 이웃 높이차
pm = np.zeros(G.shape, bool)
for pth in js['가지길']:
    p = np.array(pth); ix = (p[:, 0].astype(int)-BX0).clip(0, SX-1); iz = (p[:, 1].astype(int)-BZ0).clip(0, SZ-1); pm[iz, ix] = True
zone = (nd.distance_transform_edt(~pm) < 70) & (D > 0) & (G < 110)
def nb(H):
    a = np.abs(np.diff(H, axis=0))[zone[1:] | zone[:-1]]; b = np.abs(np.diff(H, axis=1))[zone[:, 1:] | zone[:, :-1]]; v = np.r_[a, b]
    return dict(칸=int(len(v)), 이상2=int((v >= 2).sum()), 이상3=int((v >= 3).sum()), 이상4=int((v >= 4).sum()), 이상6=int((v >= 6).sum()), 최대=int(v.max()))
res['가지둘레_이웃높이차'] = dict(전=nb(G), 후=nb(NEW), 올린열=int(zone.sum()), 올림최대=int(D[zone].max()))
# 5칸 평균 경사(기울기) 분포
Hs = nd.uniform_filter(NEW.astype(float), 5); gz, gx = np.gradient(Hs); sl = np.hypot(gz, gx)
res['가지둘레_5칸평균경사'] = {k: int((sl[zone] >= t).sum()) for k, t in (('≥0.45', .45), ('≥1', 1.), ('≥1.5', 1.5), ('≥2', 2.))}
print(json.dumps(res, ensure_ascii=False), flush=True)
# (2) 정본 읽기
names = io.REG.names
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud',
       'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'diorite', 'calcite'}
left = collections.Counter(); blk = collections.Counter(); where_left = collections.defaultdict(list); misG = 0
for z0 in range(BZ0, BZ0+SZ, T):
    for x0 in range(BX0, BX0+SX, T):
        sx, sz = min(T, BX0+SX-x0), min(T, BZ0+SZ-z0); sub = (slice(z0-BZ0, z0-BZ0+sz), slice(x0-BX0, x0-BX0+sx))
        if not (D[sub] != 0).any(): continue
        V, (X0, Z0) = L.read_box(x0, z0, x0+sx-1, z0+sz-1); nm = io.REG.names
        soft = np.array([n in ('air', 'cave_air') or n.endswith('_sapling') or n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass', 'tall_dry_grass', 'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'white_tulip', 'pink_tulip', 'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'snow', 'sweet_berry_bush', 'pale_moss_carpet', 'pale_hanging_moss', 'closed_eyeblossom', 'open_eyeblossom', 'torchflower', 'peony', 'rose_bush', 'lilac', 'sunflower', 'lily_pad') for n in nm])
        nat = np.array([n in NAT or n.endswith('_ore') for n in nm])
        tp = np.array([n.endswith(('_leaves', '_log', '_wood')) and 'stripped' not in n or n in ('vine', 'cocoa', 'bee_nest', 'glowstone') or n.endswith('_fence') or n.endswith('_stained_glass') for n in nm])
        v = V[:, z0-Z0:z0-Z0+sz, x0-X0:x0-X0+sx]; gy = 383-np.argmax(nat[v][::-1], 0)-64
        g, n_ = G[sub], NEW[sub]; misG += int(((gy != g) & (g != n_)).sum())
        for a, b in zip(*np.nonzero(n_ < g)):
            col = v[:, a, b]
            for y in range(n_[a, b]+1, g[a, b]+3):
                c = col[y+64]
                if not (soft[c] or nat[c] or tp[c]):
                    left[nm[c]] += 1
                    if len(where_left[nm[c]]) < 5: where_left[nm[c]].append([int(x0+b), int(y), int(z0+a)])
        for a, b in zip(*np.nonzero(n_ > g)):
            col = v[:, a, b]
            for y in range(g[a, b]+1, n_[a, b]+1):
                c = col[y+64]
                if not (soft[c] or tp[c]): blk[nm[c]] += 1
        print('타일', x0, z0, flush=True)
res['판독과_지금세계_다른_바뀔열'] = misG
res['깎는자리_남을블록'] = dict(left.most_common(20)); res['깎는자리_남을블록_자리예'] = {k: v for k, v in where_left.items()}
res['메우는자리_막힘블록(나무 아닌 것)'] = dict(blk.most_common(20))
json.dump(res, open(OUT/'r5_깎는자리블록.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
