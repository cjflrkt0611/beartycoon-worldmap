"""산장 2·늪 마법 건축물 3: 문·걷기·오르내림·어두움·지붕 구멍·땅 맞닿음"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
for t in sys.argv[1:] or ['산장호수', '산장골짜기', '늪달문', '늪온실', '늪탑']:
    c, b, a = chg(t); lo, hi = c.min(0)-14, c.max(0)+15; hi[1] += 6; V, A, ch, _, _ = two(t, *[int(q) for q in (lo[0], hi[0], lo[2], hi[2], lo[1], hi[1])]); O = tuple(int(q) for q in (lo[0], lo[1], lo[2])); N = LN(V); W = np.where(N.isin(['cave_air']), AIR, V); art = TT['art'][V] & ch
    print('\n=====', t, '범위', lo+14, hi-15, '인공', int(art.sum())); H, Z, X = V.shape; h = hmap(V, O)
    # 시작: 상자 가장자리 땅에서 가장 넓게 걷는 자리
    best = None
    for i, j in ((3, X//2), (Z-4, X//2), (Z//2, 3), (Z//2, X-4), (3, 3), (Z-4, X-4), (3, X-4), (Z-4, 3)):
        y = int(h[i, j]-O[1]+1)
        if y >= H-3 or TT['fluid'][W[y, i, j]] or TT['fluid'][W[y-1, i, j]]: continue
        D, S = walk(W, (y, i, j)); n = int((D >= 0).sum())
        if best is None or n > best[0]: best = (n, D, S, (y, i, j))
        if n > .5*Z*X: break
    n, D, S, s = best; print('걷기 시작', P3(s, O), '닿은 칸', n)
    # 문
    dr = np.argwhere(N.end('_door') & N_lower if False else N.end('_door'));
    for y, i, j in dr:
        p = io.REG.props[V[y, i, j]]
        if p.get('half') != 'lower': continue
        dz, dx = dict(north=(-1, 0), south=(1, 0), west=(0, -1), east=(0, 1))[p['facing']]; f = [int(D[y-1:y+2, i+q*dz, j+q*dx].max()) for q in (1, 0, -1)]; print('  문', P3((y, i, j), O), N.nm[V[y, i, j]], p['facing'], '여닫음', p.get('open'), '안·문·밖 걸음', f, '좋음' if min(f) >= 0 else '**막힘**')
    # 사다리
    ld = N.isin(['ladder']); l, k = ND.label(ld);
    for i in range(1, k+1): q = np.argwhere(l == i); top_, bot = q[-1], q[0]; print('  사다리', P3(bot, O), '~', P3(top_, O), '닿음', int((D[l == i] >= 0).sum()), '/', len(q), '위 나갈 칸', bool((D[top_[0]:top_[0]+3, max(top_[1]-1, 0):top_[1]+2, max(top_[2]-1, 0):top_[2]+2] >= 0).any()))
    # 지붕 덮인 설 수 있는 칸(바뀐 자리 둘레)
    so = ~(TT['air'] | TT['fluid'] | TT['plant'])[W]; foot = ND.binary_closing(art.any(0), iterations=2); ab = np.cumsum(so[::-1], 0)[::-1]; cov = np.zeros_like(so); cov[:-3] = ab[3:] > 0; ins = S & cov & ND.binary_erosion(foot, iterations=1)[None] & (np.arange(H)[:, None, None]+O[1] >= int(c[:, 1].min())); un = ins & (D < 0)
    print('  안(지붕 덮인) 설 수 있는 칸', int(ins.sum()), '닿음', int((ins & (D >= 0)).sum()), '높이별', {int(y+O[1]): (int((ins[y] & (D[y] >= 0)).sum()), int(ins[y].sum())) for y in range(H) if ins[y].sum() >= 6}); l, k = ND.label(un, np.ones((3, 3, 3))); z = np.bincount(l.ravel()); print('  못 가는 덩이', [(int(z[i]), P3(np.argwhere(l == i)[0], O), N.nm[V[tuple(np.argwhere(l == i)[0]-[1, 0, 0])]]) for i in np.argsort(-z[1:])[:8]+1 if z[i] >= 2] if k else [])
    # 빛
    L = light(W); dk = ins & (L == 0); d2 = ins & (L < 4); l, k = ND.label(dk, np.ones((3, 3, 3))); z = np.bincount(l.ravel()); print('  어두운 칸(블록 빛 0)', int(dk.sum()), '| 4 미만', int(d2.sum()), [(int(z[i]), P3(np.argwhere(l == i)[len(np.argwhere(l == i))//2], O)) for i in np.argsort(-z[1:])[:6]+1] if k else []); print('  광원', cnt([n for n in N.nm[V[ch]].tolist() if n in LGT], 8))
    # 구멍: 문·유리·반블록 막고 안쪽 공기가 바깥과 이어지는지
    seal = so | N.end('_door') | N.end('_pane') | N.isin(['glass', 'white_stained_glass']); ai = ~seal; ext, n_ = ND.label(ai); sky = np.zeros(n_+1, bool); sky[np.unique(ext[-1])] = 1; sky[0] = 0; o = ins & sky[ext] & (D >= 0); print('  문·유리를 막아도 바깥 공기와 이어진 안쪽 칸', int(o.sum()), '/', int(ins.sum()))
    up = np.zeros((Z, X), bool);
    rf = np.zeros_like(foot); core = ND.binary_erosion(foot, iterations=2); op = np.zeros((Z, X), bool);
    for y, i, j in np.argwhere(S & (D >= 0)):
        if core[i, j] and not so[y+2:, i, j].any(): op[i, j] = 1
    l, k = ND.label(op); z = np.bincount(l.ravel()); print('  발자국 안에서 하늘이 보이는 열', int(op.sum()), [(int(z[i]), (int(np.argwhere(l == i)[0][1]+O[0]), int(np.argwhere(l == i)[0][0]+O[2]))) for i in np.argsort(-z[1:])[:6]+1] if k else [])
    # 땅 맞닿음: 인공 맨 아래 밑이 빈 열(처마 빼고 땅에서 5칸 안)
    lo_ = np.where(art.any(0), np.argmax(art, 0), 0); g = np.where(art.any(0))
    gap = []
    for i, j in zip(*g):
        y = lo_[i, j]; k_ = y-1
        while k_ > 0 and not so[k_, i, j]: k_ -= 1
        if 1 <= y-1-k_ <= 3 and N.nm[V[y, i, j]].endswith(('bricks', 'cobblestone', 'planks', '_log', 'andesite', '_wood', 'copper', 'stone')): gap.append((int(j+O[0]), int(y+O[1]), int(i+O[2]), N.nm[V[y, i, j]], int(y-1-k_), N.nm[V[y-1, i, j]]))
    print('  땅과 1~3칸 틈 있는 몸체 열', len(gap), gap[:10])
    # 둘레 새 턱
    h0 = hmap(A, O); m = ch.any(0); nn = 0; ex = []
    hh = np.where(art.any(0), -99, h)
    for ax in (0, 1):
        d = np.abs(np.diff(h, axis=ax)); d0 = np.abs(np.diff(h0, axis=ax)); w = (d >= 3) & (d0 < 3); aa_ = art.any(0); w &= ~(aa_[1:] | aa_[:-1]) if ax == 0 else ~(aa_[:, 1:] | aa_[:, :-1]); nn += int(w.sum()); ex += [(int(j+O[0]), int(i+O[2])) for i, j in np.argwhere(w)[:4]]
    print('  집 밖 새 턱 3칸↑', nn, ex); sys.stdout.flush()
