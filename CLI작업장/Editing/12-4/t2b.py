"""2-가. 가운데 발전소(기록 27) 걷기: 되돌리기 보관본이 없어, 설치 전 지형(작업장 월드)과 다른 칸만 되돌림.
 상자 안: 건물 칸 전부 → 설치 전 땅(자연 블록만, 풀·나무는 넣지 않음)·공기.  상자 밖 ex 안: 지표 높이가 달라진 자연 지형 열만 설치 전 높이로.
 단계: plan(계산·명령 파일) → run(서버에 넣기)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
from collections import Counter
log = json.load(open(E / '기록_전.json', encoding='utf8')); e = log[27]; bx, ex = e['box'], e['ex']
X1, X2, Z1, Z2, Y1, Y2 = ex['x1'], ex['x2'], ex['z1'], ex['z2'], ex['y1'], ex['y2']
if sys.argv[1] == 'plan':
    A = World(WD).box(X1, Y1, Z1, X2, Y2, Z2); Wk = World(WS / '월드/BearTycoon_W07_6000').box(X1, Y1, Z1, X2, Y2, Z2); nm = names()
    NATS = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite', 'diorite', 'granite', 'tuff', 'sand', 'gravel', 'clay', 'rooted_dirt', 'deepslate', 'calcite', 'mud', 'moss_block', 'terracotta', 'red_terracotta', 'brown_terracotta', 'orange_terracotta', 'white_terracotta', 'yellow_terracotta', 'light_gray_terracotta', 'red_sand', 'sandstone', 'red_sandstone', 'cobbled_deepslate', 'smooth_basalt'}
    PL = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'firefly_bush', 'allium', 'wildflowers', 'pink_petals', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'vine','lilac','peony','rose_bush','red_tulip','orange_tulip','white_tulip','pink_tulip','lily_of_the_valley','blue_orchid'}
    nat = np.array([n in NATS for n in nm]); air = np.array([n in ('air', 'cave_air') for n in nm]); pl = np.array([n in PL for n in nm]); tree = np.array([n.endswith(('_leaves', '_log', '_wood')) for n in nm])
    AIRI = io.AIR
    Wt = np.where(nat[Wk], Wk, AIRI)                       # 설치 전 땅(자연 블록만)
    H = A.shape[0]; yy = np.arange(Y1, Y2 + 1)[:, None, None]
    xs = np.arange(X1, X2 + 1); zs = np.arange(Z1, Z2 + 1)
    inb = ((zs >= bx['z1']) & (zs <= bx['z2']))[:, None] & ((xs >= bx['x1']) & (xs <= bx['x2']))[None]
    T = A.copy()
    # 상자 안: 건물 높이 범위(상자 y1..y2) 전부
    m = inb[None] & (yy >= bx['y1']) & (yy <= bx['y2']); T[m] = Wt[m]
    # 상자 밖: 다른 기록의 ex 안은 건드리지 않음
    other = np.zeros(inb.shape, bool)
    for j, o in enumerate(log):
        if j == 27: continue
        q = o['ex']; other |= ((zs >= q['z1']) & (zs <= q['z2']))[:, None] & ((xs >= q['x1']) & (xs <= q['x2']))[None]
    def top(V, ok):
        s = ok[V]; return np.where(s.any(0), H - 1 - np.argmax(s[::-1], 0), -1)
    ha = top(A, nat); hw = top(Wk, nat)
    cleanA = ((air | pl | nat)[A]).all(0); cleanW = ((air | pl | nat | tree)[Wk]).all(0)
    el = ~inb & ~other & cleanA & cleanW & (ha != hw) & (ha >= 0) & (hw >= 0)
    print('조건별 열 수: 상자 밖', int((~inb).sum()), '다른ex 아님', int((~inb & ~other).sum()), 'cleanA', int((~inb & ~other & cleanA).sum()), 'cleanW', int((~inb & ~other & cleanA & cleanW).sum()), '높이 다름', int((~inb & ~other & (ha != hw)).sum()))
    bad = Counter(nm[A[:, ~inb & ~other & ~cleanA]][~(air | pl | nat)[A[:, ~inb & ~other & ~cleanA]]].tolist()); print('cleanA 막는 블록', bad.most_common(10))
    lo = np.minimum(ha, hw) - 3
    m2 = el[None] & (np.arange(H)[:, None, None] >= lo[None]); T[m2] = Wt[m2]
    # 받침이 바뀐 풀·꽃은 공기로
    for _ in range(2):
        below = np.zeros(T.shape, bool); below[1:] = ~nat[T[:-1]]
        f = pl[T] & below; T[f] = AIRI
    d = T != A
    print('바꿀 칸', int(d.sum()), '상자 안', int(d[:, inb].sum()), '상자 밖(ex 안)', int(d[:, ~inb].sum()), '지형 되돌릴 열', int(el.sum()), '다른 기록 ex라 뺀 열', int((other & ~inb).sum()))
    print('전→후 상위', Counter((nm[A[d]] + '→' + nm[T[d]]).tolist()).most_common(14))
    np.savez_compressed(E / '2_걷기_목표.npz', T=T, A=A, x1=X1, y1=Y1, z1=Z1)
    keys = io.REG.keys; cm_air, cm_sol = [], []
    for yi in range(H):
        for zi in range(T.shape[1]):
            row = d[yi, zi]
            if not row.any(): continue
            xi = 0; W_ = T.shape[2]
            while xi < W_:
                if not row[xi]: xi += 1; continue
                v = T[yi, zi, xi]; xj = xi
                while xj + 1 < W_ and row[xj + 1] and T[yi, zi, xj + 1] == v: xj += 1
                c = f'fill {X1 + xi} {Y1 + yi} {Z1 + zi} {X1 + xj} {Y1 + yi} {Z1 + zi} {keys[v]}'
                (cm_air if v == AIRI else cm_sol).append((yi, c)); xi = xj + 1
    cm = [c for _, c in sorted(cm_air, key=lambda t: -t[0])] + [c for _, c in sorted(cm_sol, key=lambda t: t[0])]
    (E / '2_걷기_명령.txt').write_text('\n'.join(cm) + '\n', encoding='utf8'); print('명령 줄', len(cm), '(공기', len(cm_air), '블록', len(cm_sol), ')')
if sys.argv[1] == 'run':
    cm = (E / '2_걷기_명령.txt').read_text(encoding='utf8').splitlines(); cx, cz = (X1 + X2) // 2, (Z1 + Z2) // 2
    pre = ['forceload remove all', fl(cx - 100, cz - 100, cx + 100, cz + 100), '#wait 10', f'execute if loaded {X1} 98 {Z1} if loaded {X2} 98 {Z2} run say LOADED_OK', f'execute positioned {cx} 98 {cz} if entity @e[type=item,distance=..150] run say ITEMS_BEFORE', 'say PRE_DONE']
    for l in do(pre, 'PRE_DONE', 60): print(l[33:200])
    s = len(loglines()); send(cm + ['#wait 3', f'execute positioned {cx} 98 {cz} store result score #it bt_pt run kill @e[type=item,distance=..150]', 'scoreboard players get #it bt_pt', '#wait 3',
                                    f'execute positioned {cx} 98 {cz} store result score #it bt_pt run kill @e[type=item,distance=..150]', 'scoreboard players get #it bt_pt', 'save-all flush', '#wait 6', 'say T2B_SAVED'])
    ok, h, n = wait(r'\] T2B_SAVED\b', 1, 900, s); L = loglines()[s:]
    c = Counter(re.sub(r'\d+', 'N', l[33:]) for l in L if 'ThreadedAnvil' not in l)
    for k, v in c.most_common(15): print(v, k[:160])
