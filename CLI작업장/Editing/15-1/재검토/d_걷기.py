"""길 걷기 검사(정본). python d_걷기.py 이름 x0 z0 x1 z1 sx sz gx gz [넓힘=0] [which=after]
길 열 = 지표가 길 재질인 열(넓힘 n 이면 그 둘레 n칸까지 허용). 서는 자리 = 단단한 블록 위 2칸 트임.
이동: 4방, 오르기 ≤1.0(반블록 0.5 단위), 내려가기 ≤3."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *
from scipy import ndimage as ndi
import scan151 as S
a = sys.argv; name = a[1]; x0, z0, x1, z1, sx, sz, gx, gz = map(int, a[2:10]); dil = int(a[10]) if len(a) > 10 else 0
which = a[11] if len(a) > 11 else 'after'
V, (X0, Z0) = read_box(x0, z0, x1, z1, which); T = S.tables(); nm = io.REG.names; keys = io.REG.keys
PATHM = ('dirt_path', 'coarse_dirt', 'rooted_dirt', 'gravel', 'dirt', 'mud', 'packed_mud', 'cobblestone', 'mossy_cobblestone', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'sandstone', 'smooth_sandstone', 'cut_sandstone', 'chiseled_sandstone', 'oak_planks', 'spruce_planks', 'podzol', 'mycelium', 'moss_block', 'polished_andesite', 'bricks', 'tuff', 'tuff_bricks', 'polished_tuff')
ispath = np.array([(n in PATHM) or n.endswith('_slab') or n.endswith('_stairs') for n in nm])
solid = T['ground'][V] & ~T['snow'][V]
LOGS = len(a) > 12 and a[12] == '1'
passable = T['air'][V] | T['plant'][V] | T['snow'][V]
isslab = np.array([n.endswith('_slab') and io.REG.props[i].get('type') == 'bottom' for i, n in enumerate(nm)])
NY, NZ, NX = V.shape
# 지표(맨 위 단단한 블록, 통나무 제외)
hg = np.where(solid.any(0), NY-1-np.argmax(solid[::-1], 0), 0)
top = np.take_along_axis(V, hg[None], 0)[0]
pm = ispath[top]
if LOGS: solid = solid | (T['tree'][V] & ~T['leaf'][V])          # 통나무 위에도 섬
if dil: pm = ndi.binary_dilation(pm, iterations=dil)
# 노드: (z,x,s) 서는 자리
stand = np.zeros(V.shape, bool); stand[:-2] = solid[:-2] & passable[1:-1] & passable[2:]
H = {}
for z in range(NZ):
    for x in range(NX):
        if not pm[z, x]: continue
        for s in np.nonzero(stand[:, z, x])[0]:
            if s < hg[z, x]-6: continue           # 지표 근처만(동굴 제외)
            H[(z, x, int(s))] = s+1-(0.5 if isslab[V[s, z, x]] else 0)
adj = collections.defaultdict(list)
byc = collections.defaultdict(list)
for (z, x, s) in H: byc[(z, x)].append(s)
for (z, x, s), h in H.items():
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for s2 in byc.get((z+dz, x+dx), []):
            h2 = H[(z+dz, x+dx, s2)]; d = h2-h
            if -3 <= d <= 1.0:
                # 오를 때 출발 자리 머리 위 한 칸 더(점프) 트임
                if d > 0.5 and not (s+3 < NY and passable[s+3, z, x]): continue
                adj[(z, x, s)].append((z+dz, x+dx, s2))
def near(px, pz):
    best = None
    for (z, x, s) in H:
        d = (x+X0-px)**2+(z+Z0-pz)**2
        if best is None or d < best[0]: best = (d, (z, x, s))
    return best
st = near(sx, sz); gl = near(gx, gz)
out = dict(이름=name, 상자=[x0, z0, x1, z1], 넓힘=dil, 판=which, 노드=len(H))
if st is None or gl is None:
    out['결과'] = '길 열 없음'
else:
    out['시작'] = [st[1][1]+X0, int(st[1][2]-64), st[1][0]+Z0, round(st[0]**.5, 1)]; out['끝'] = [gl[1][1]+X0, int(gl[1][2]-64), gl[1][0]+Z0, round(gl[0]**.5, 1)]
    prev = {st[1]: None}; q = collections.deque([st[1]])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in prev: prev[v] = u; q.append(v)
    out['닿음'] = gl[1] in prev; out['닿은노드'] = len(prev)
    if gl[1] in prev:
        p = []; u = gl[1]
        while u: p.append(u); u = prev[u]
        p = p[::-1]; hs = [H[u] for u in p]
        out['경로길이'] = len(p); out['최대오르기'] = max(np.diff(hs).max(), 0) if len(hs) > 1 else 0; out['최대내려가기'] = float(-np.diff(hs).min()) if len(hs) > 1 else 0
        out['경로표본'] = [[u[1]+X0, round(H[u]-64, 1), u[0]+Z0] for u in p[::max(1, len(p)//25)]]
    else:
        # 끝에 가장 가까이 간 곳
        best = min(prev, key=lambda u: (u[1]+X0-gx)**2+(u[0]+Z0-gz)**2)
        out['가장가까이'] = [best[1]+X0, round(H[best]-64, 1), best[0]+Z0]
        # 끝 쪽 덩어리
        prev2 = {gl[1]: None}; q = collections.deque([gl[1]])
        radj = collections.defaultdict(list)
        for u, vs in adj.items():
            for v in vs: radj[v].append(u)
        while q:
            u = q.popleft()
            for v in radj[u]:
                if v not in prev2: prev2[v] = u; q.append(v)
        best2 = min(prev2, key=lambda u: (u[1]+X0-best[1]-X0)**2+(u[0]-best[0])**2)
        out['끝쪽덩어리에서_가장가까운곳'] = [best2[1]+X0, round(H[best2]-64, 1), best2[0]+Z0]
        out['틈_거리'] = round(((best2[1]-best[1])**2+(best2[0]-best[0])**2)**.5, 1)
        # 틈 둘레 높이·재질
        bx, bz = best[1], best[0]
        sub = []
        for z in range(max(0, bz-3), min(NZ, bz+4)):
            sub.append(' '.join(f'{int(hg[z, x])-64:3d}{"P" if pm[z, x] else "."}{nm[top[z, x]][:4]}' for x in range(max(0, bx-3), min(NX, bx+4))))
        out['틈둘레(높이·길·재질)'] = sub
# 글 지도: 길 열(.)·닿은 열(o)·시작 S·끝 G
reach = {(u[0], u[1]) for u in (prev if st else [])}
rows = []
for z in range(NZ):
    r = ''
    for x in range(NX):
        c = 'o' if (z, x) in reach else ('.' if pm[z, x] else ' ')
        if st and (z, x) == st[1][:2]: c = 'S'
        if gl and (z, x) == gl[1][:2]: c = 'G'
        r += c
    rows.append(f'{z+Z0:5d} {r}')
open(ED/f'재검토/d_걷기_{name}.txt', 'w', encoding='utf8').write(f'x0={X0}\n'+'\n'.join(rows))
json.dump(out, open(ED/f'재검토/d_걷기_{name}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=float)
print(json.dumps(out, ensure_ascii=False, default=float))
