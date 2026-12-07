"""15-1 거인 뼈 독립 검토 결함 → 고칠 칸 목록(읽기만). 출력 Editing/15-1/고침_뼈.json
1·2 뼈 밑 1–2칸 틈 → 거친 흙·뿌리 흙·이끼 블록으로 메움(반쯤 묻힌 느낌)
4 동서로 곧은 1칸 턱(16칸↑) → 턱 줄을 3–8칸 마디마다 한 줄씩 엇갈리게(위 칸을 깎거나 아래 칸을 메워 턱 자리를 앞뒤로 옮김)
5 대각선으로만 닿은 이끼"""
import sys, json, collections
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L, scan151
x0, x1, z0, z1 = 2660, 2840, 1850, 2320
V, (X0, Z0) = L.read_box(x0, z0, x1, z1); T = scan151.tables(); nm = io.REG.names; keys = io.REG.keys
N = V.copy(); note = collections.Counter()
BONE = np.array([n in ('bone_block', 'calcite', 'dripstone_block', 'moss_block', 'diorite', 'polished_diorite') for n in nm])
NAT = np.array([n in ('grass_block', 'dirt', 'stone', 'coarse_dirt', 'rooted_dirt', 'gravel', 'tuff', 'podzol', 'andesite', 'granite', 'mud', 'moss_block') for n in nm])
air = T['air'] | T['plant']
FILL = ['minecraft:coarse_dirt', 'minecraft:rooted_dirt', 'minecraft:moss_block', 'minecraft:coarse_dirt']
H, W_ = V.shape[1], V.shape[2]
# 1·2
for zi in range(H):
    for xi in range(W_):
        col = V[:, zi, xi]
        ys = np.nonzero(BONE[col] & ~np.array([nm[i] == 'moss_block' for i in col]))[0]
        if not len(ys): continue
        # 아래에서 위로: 자연 땅 맨 위 g, 그 위 공기 1–2칸, 그 위 뼈
        for y in range(130+64, 60+64, -1):
            if BONE[col[y]] and nm[col[y]] != 'moss_block' and air[col[y-1]]:
                k = 1
                while k <= 3 and air[col[y-k]]: k += 1
                if k-1 <= 2 and NAT[col[y-k]] and not BONE[col[y-k]] or (k-1 <= 2 and nm[col[y-k]] == 'grass_block'):
                    for yy in range(y-k+1, y):
                        N[yy, zi, xi] = io.REG.get(FILL[((X0+xi)*7+(Z0+zi)*13+yy) % 4]); note['1·2 뼈 밑 틈 메움'] += 1
                    if nm[col[y-k]] == 'grass_block': N[y-k, zi, xi] = io.REG.get('minecraft:dirt')
                break
# 5 대각선으로만 닿은 이끼(6방 이웃이 모두 공기·풀)
for (x, y, z) in ((2740, 77, 2075), (2708, 91, 2280)):
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            for dy in range(-2, 3):
                a, b, c = y+dy+64, z+dz-Z0, x+dx-X0
                if nm[N[a, b, c]] in ('moss_block', 'moss_carpet') and all(air[N[a+p, b+q, c+r]] for p, q, r in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
                    N[a, b, c] = io.AIR; note['5 대각선 이끼 걷기'] += 1
# 4 곧은 동서 턱 엇갈리기 (뼈 블록이 없는 열만)
gnd = NAT & ~BONE
def tops(A):
    g = gnd[A]; t = np.where(g.any(0), A.shape[0]-1-np.argmax(g[::-1], 0), 0); return t
hasbone = BONE[V].any(0)
t = tops(N)
ch = 0
for zi in range(1, H-1):
    d = t[zi+1].astype(int)-t[zi].astype(int)
    for sgn in (1, -1):
        m = (d == sgn) & ~hasbone[zi] & ~hasbone[zi+1]
        run = 0
        for xi in range(W_+1):
            if xi < W_ and m[xi]: run += 1; continue
            if run >= 16:
                xs = range(xi-run, xi)
                rng = np.random.default_rng(zi*1000+xi)
                p = xi-run
                flip = False
                while p < xi:
                    L_ = int(rng.integers(3, 9))
                    if flip:
                        for xx in range(p, min(xi, p+L_)):
                            hi, lo = (zi+1, zi) if sgn == 1 else (zi, zi+1)     # 높은 칸 hi, 낮은 칸 lo: 낮은 칸을 한 칸 메워 턱을 한 줄 옮김
                            y = t[lo, xx]
                            if not air[N[y+1, lo, xx]] and not T['plant'][N[y+1, lo, xx]]: continue
                            top = N[t[hi, xx], hi, xx]
                            N[y, lo, xx] = io.REG.get('minecraft:dirt') if nm[N[y, lo, xx]] == 'grass_block' else N[y, lo, xx]
                            N[y+1, lo, xx] = top
                            if T['plant'][N[y+2, lo, xx]]: N[y+2, lo, xx] = io.AIR
                            ch += 1
                    flip = not flip; p += L_
            run = 0
note['4 곧은 턱 엇갈림 칸'] = ch
cells = []
for (a, b, c) in np.argwhere(N != V):
    cells.append(dict(x=int(X0+c), y=int(a-64), z=int(Z0+b), 전=keys[V[a, b, c]], 후=keys[N[a, b, c]]))
json.dump({'칸': cells}, open(WS/'Editing/15-1/고침_뼈.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(cells), dict(note))
