"""툰드라 안 풀밭 구간 길 → 둘레 자연 지면(읽기만 → 목록). 사용자 12/10 체크리스트 20번 권장안.
흙길(dirt_path) 윗면 → 길 밖 반지름 6 안 자연 지면 최빈(둘레 눈 덮개 따라), 진흙 벽돌 반블록 턱 → 눈 4켜(밑은 둘레 지면).
툰드라와 먼 덩어리(단풍 3칸, 숲 65칸)는 뺀다."""
import sys, os, json, collections, numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io, b94_lib as L
os.chdir(os.path.dirname(os.path.abspath(__file__)))
P = np.load('대상.npy')            # (z, x)
P = P[(P[:, 1] >= 3600) & (P[:, 1] <= 4000) & (P[:, 0] <= 1610)]
SRC = np.load(r'..\길지도.npz')['SRC'] > 0
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'stone', 'snow_block', 'podzol', 'gravel', 'andesite', 'moss_block'}
SOFT = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'snow', 'dandelion', 'poppy', 'large_fern')
out = []; cnt = collections.Counter()
z0, z1, x0, x1 = int(P[:, 0].min()) - 8, int(P[:, 0].max()) + 8, int(P[:, 1].min()) - 8, int(P[:, 1].max()) + 8
V, (OX, OZ) = L.read_box(x0, z0, x1, z1); N = io.REG.names
def topy(x, z):
    col = V[:, z - OZ, x - OX]
    for y in range(len(col) - 1, 0, -1):
        n = N[col[y]]
        if n not in SOFT and not n.endswith(('_leaves', '_log', '_wood')): return y
    return None
for z, x in P:
    x, z = int(x), int(z); y = topy(x, z)
    if y is None: continue
    t = N[V[y, z - OZ, x - OX]]
    ring = []; snowk = []
    for dz in range(-6, 7):
        for dx in range(-6, 7):
            xx, zz = x + dx, z + dz
            if SRC[zz, xx]: continue
            yy = topy(xx, zz)
            if yy is None: continue
            if N[V[yy, zz - OZ, xx - OX]] in NAT: ring.append(io.REG.keys[V[yy, zz - OZ, xx - OX]].split('[')[0])
            a = V[yy + 1, zz - OZ, xx - OX]
            snowk.append(int(io.REG.props[a].get('layers', 0)) if N[a] == 'snow' else 0)
    if len(ring) < 5: cnt['둘레 자연 지면 부족'] += 1; continue
    gnm = collections.Counter(ring).most_common(1)[0][0]
    sk = collections.Counter(snowk).most_common(1)[0][0] if snowk else 0
    gst = gnm + (('[snowy=true]' if sk else '[snowy=false]') if gnm == 'minecraft:grass_block' else '')
    if t == 'dirt_path':
        out.append(dict(x=x, y=y - 64, z=z, 전='minecraft:dirt_path', 후=gst, 왜='툰드라 풀밭 길 → 둘레 지면')); cnt['흙길→' + gnm.split(':')[1]] += 1
        if sk and N[V[y + 1, z - OZ, x - OX]] == 'air':
            out.append(dict(x=x, y=y - 63, z=z, 전='minecraft:air', 후=f'minecraft:snow[layers={sk}]', 왜='둘레 눈 덮개')); cnt['눈 덮개'] += 1
    elif t == 'mud_brick_slab':
        below = N[V[y - 1, z - OZ, x - OX]]
        out.append(dict(x=x, y=y - 64, z=z, 전=io.REG.keys[V[y, z - OZ, x - OX]], 후=f'minecraft:snow[layers={max(sk, 4)}]', 왜='툰드라 풀밭 턱 → 눈'))
        if below in ('dirt_path', 'dirt', 'mud'):
            out.append(dict(x=x, y=y - 65, z=z, 전=io.REG.keys[V[y - 1, z - OZ, x - OX]], 후=gst, 왜='턱 밑 → 둘레 지면'))
        cnt['턱 → 눈 4켜'] += 1
    else: cnt['윗면 ' + t] += 1
json.dump({'칸': out}, open('plan_툰드라풀밭길.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(out), dict(cnt))
