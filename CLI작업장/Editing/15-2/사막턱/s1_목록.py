"""사막 길 1칸 턱 → 매끄러운 사암 반블록(사용자 12/10 시안 정할 것 3 ★). 읽기만 → 목록.
사막·모래밭 길 칸(길 지도 SRC, 윗면 모래·사암)에서 이웃 길 칸 윗면이 정확히 1칸 높으면, 낮은 칸 위(빈칸)에 반블록을 놓는다.
낮은 칸의 다른 이웃 길 칸 중 더 낮은(1칸↓) 칸이 있으면(계단처럼 연달아 오르는 곳) 반블록이 1.5칸 턱을 만들므로 놓지 않고 센다.
반블록 머리 위 2칸이 비어 있어야 한다."""
import sys, os, json, collections, numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io, b94_lib as L
HERE = os.path.dirname(os.path.abspath(__file__)); WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
D = np.load(WS+r'\Editing\15-2\길지도.npz'); SRC = D['SRC'] > 0; BIO = D['BIO']
BN = json.load(open(WS+r'\QA\15-2\길재질조사.json', encoding='utf8'))['바이옴이름']
SANDB = [i for i, n in enumerate(BN) if n.split(':')[1] in ('desert', 'savanna', 'badlands', 'wooded_badlands', 'eroded_badlands', 'beach')]
T = 128
cand = SRC & np.isin(BIO, SANDB)
tiles = sorted({(z//T, x//T) for z, x in zip(*np.nonzero(cand))})
SANDY = {'sand', 'sandstone', 'red_sand', 'smooth_sandstone', 'cut_sandstone', 'red_sandstone'}
SOFT = {'air', 'cave_air', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'short_grass', 'cactus_flower'}
out = []; cnt = collections.Counter(); seen = set()
SLAB = 'minecraft:smooth_sandstone_slab[type=bottom,waterlogged=false]'
for tz, tx in tiles:
    x0, z0 = tx*T, tz*T
    V, (X0, Z0) = L.read_box(x0-2, z0-2, x0+T+1, z0+T+1); nm = io.REG.names
    top = {}
    for z in range(z0-1, z0+T+1):
        for x in range(x0-1, x0+T+1):
            if not (0 <= z < 6000 and 0 <= x < 6000) or not SRC[z, x]: continue
            c = V[:, z-Z0, x-X0]
            for y in range(383, 0, -1):
                n = nm[c[y]]
                if n in SOFT or n.endswith(('_leaves', '_log')): continue
                top[(x, z)] = (y, n); break
    for (x, z), (y, n) in top.items():
        if not (x0 <= x < x0+T and z0 <= z < z0+T) or n not in SANDY: continue
        nb = [top.get((x+dx, z+dz)) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        hi = [q for q in nb if q and q[0] == y+1 and q[1] in SANDY]
        if not hi: continue
        cnt['1칸 턱 낮은 칸'] += 1
        if any(q and q[0] <= y-1 for q in nb): cnt['연달아 오르는 곳(놓지 않음)'] += 1; continue
        c = V[:, z-Z0, x-X0]
        if not all(nm[c[y+k]] in SOFT for k in (1, 2, 3)): cnt['머리 위 막힘(놓지 않음)'] += 1; continue
        out.append(dict(x=x, y=y+1-64, z=z, 전=io.REG.keys[c[y+1]].split('[')[0], 후=SLAB, 왜='사막 길 1칸 턱 → 반 칸 계단'))
        cnt['반블록'] += 1
        if nm[c[y+2]] != 'air':
            out.append(dict(x=x, y=y+2-64, z=z, 전=io.REG.keys[c[y+2]].split('[')[0], 후='minecraft:air', 왜='반블록 위 풀 걷기'))
    print(tx*T, tz*T, dict(cnt), flush=True)
json.dump({'칸': out}, open(os.path.join(HERE, 'plan_사막턱반블록.json'), 'w', encoding='utf8'), ensure_ascii=False)
print(len(out), dict(cnt))
