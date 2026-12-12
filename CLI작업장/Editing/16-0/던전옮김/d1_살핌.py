"""새 칸 그림·걷기 검사(읽기만)."""
from b1_입구안 import *; import collections; HERE = Path(__file__).resolve().parent
d = np.load(HERE/'옮김_V.npz'); NN = d['N']; ID = np.array([ps(s) for s in NN]); NM = [s.replace('minecraft:', '').split('[')[0] for s in NN]
THIN = {'air','cave_air','ladder','candle','lever','stone_button','redstone_wire','comparator','repeater','cobweb','stone_pressure_plate','torch','redstone_torch','redstone_wall_torch'}
def walk(V, o, start, lim=400000):
    s = [str(x).replace('minecraft:', '') for x in NN]; pas = np.array([(n in THIN or n in PLANT or n.endswith(('carpet', 'sign'))) or (n.endswith('door') and 'open=true' in s[i]) for i, n in enumerate(NM)]); lad = np.array([n == 'ladder' for n in NM])
    Q = pas[V]; Ld = lad[V]; low = np.array([n.endswith(('stairs', 'slab')) for n in NM])[V]
    def st(y, z, x): return Q[y, z, x] and Q[y+1, z, x] and (not Q[y-1, z, x] or Ld[y, z, x])
    y, z, x = start[1]+64, start[2]-o[1], start[0]-o[0]; assert st(y, z, x), (start, NM[V[y, z, x]], NM[V[y-1, z, x]]); seen = {(y, z, x)}; q = collections.deque(seen); jump = 0
    while q and len(seen) < lim:
        y, z, x = q.popleft(); nb = []
        for dz, dx in ((0,1),(0,-1),(1,0),(-1,0)):
            for dy in (1, 0, -1, -2, -3):
                p = (y+dy, z+dz, x+dx)
                if not (1 < p[1] < Q.shape[1]-2 and 1 < p[2] < Q.shape[2]-2): break
                if dy == 1 and not Q[y+2, z, x]: continue
                if st(*p) and all(Q[yy, p[1], p[2]] for yy in range(y+dy, y+2)): nb.append(p); break
        if Ld[y, z, x] or Ld[y-1, z, x]:
            for dy in (1, -1):
                if Q[y+dy, z, x] and Q[y+dy+1, z, x]: nb.append((y+dy, z, x))
        for p in nb:
            if p not in seen: seen.add(p); q.append(p)
    return {(x+o[0], y-64, z+o[1]) for y, z, x in seen}
for no in (1, 2):
    V, o, D, g = d[f'V{no}'], d[f'o{no}'], d[f'D{no}'], d[f'g{no}']; T = {1: {'회랑': (2150, 59, 2722), '②철문 앞 레버': (2177, 45, 2710), '보물 묘실': (2165, 31, 2734), '다락문 밑 굴': (2134, 50, 2727), '다락문 위': (2134, 72, 2727)}, 2: {'들머리': (4742, 53, 3121), '회랑 출발': (4732, 53, 3106), '보물 묘실': (4730, 46, 3105), '2층': (4748, 46, 3107)}}[no]
    s0 = (int(g[0])-(12 if no == 1 else 0), int(g[1])+1, int(g[2])+(0 if no == 1 else 8))
    for dy in (0, 1, -1, 2, -2, 3, 4):
        try: R = walk(V, o, (s0[0], s0[1]+dy, s0[2])); break
        except AssertionError as e: er = e
    print(no, '출발', s0, '닿음', len(R))
    for k, (x, y, z) in T.items():
        q = (x+D[0], y+D[1], z+D[2]); print('  ', k, tuple(map(int, q)), any((q[0]+a, q[1]+b, q[2]+c) in R for a in (-1, 0, 1) for b in (0, 1) for c in (-1, 0, 1)))
ims = []
for no, cams in ((1, ((-30, 3, -13, -66, 0), (-17, 18, 22, -140, 32), (-9, 2, 0, -90, 8), (5, 1, 1, -90, 22))), (2, ((-9, 2, 24, -160, 0), (22, 18, 18, 135, 32), (0, 1.6, 9, 180, 12), (0, 0, 0, 180, 26)))):
    V = ID[d[f'V{no}']]; o = d[f'o{no}']; g = d[f'g{no}']
    for i, (a, b, c, yaw, pit) in enumerate(cams): ims.append(label(eye(V, o, (g[0]+a+.5, g[1]+b+1.6, g[2]+c+.5), yaw, pit, W=760, Hh=440, far=110), f"{'지하 왕묘' if no == 1 else '기계 무덤'} {['걸어오면서','위에서','문 앞','문 안'][i]}"))
grid(ims, 2).save(PRE/'던전옮김_설계.png')
