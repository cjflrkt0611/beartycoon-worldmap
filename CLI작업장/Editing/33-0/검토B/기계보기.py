"""기계무덤 9곳: 남은 구리·레드스톤·기계 조각, 땅속에 남은 것, 둘레와 견준 겉 재질, 위에서 본 전/후 그림"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
M = [(4742, 3158), (1838, 4454), (590, 1406), (3062, 3758), (4382, 1118), (350, 3134), (1646, 350), (5630, 1838), (5582, 4070)]
K = ('copper', 'redstone', 'piston', 'observer', 'iron_block', 'iron_bars', 'iron_chain', 'chain', 'lightning_rod', 'polished_deepslate', 'deepslate_tile', 'deepslate_brick', 'grindstone', 'anvil', 'dispenser', 'dropper', 'comparator', 'repeater', 'lever', 'crafter', 'heavy_core', 'chiseled_deepslate', 'gear'); I = []
for k, (x, z) in enumerate(M):
    bx = (x-75, x+75, z-75, z+75, -60, 160); V, A, ch, _, _ = two('기계철거', *bx); O = (bx[0], bx[4], bx[2]); N = LN(V); bad = np.array([any(q in n for q in K) and not n.endswith('_ore') for n in N.nm]); m = bad[V]; h, ha = hmap(V, O), hmap(A, O); c = ch.any(0)
    p = np.argwhere(m); print(f'\n기계 {k+1} ({x},{z}) 남은 기계 재질 {len(p)}', cnt(N.nm[V[m]], 8));
    if len(p):
        l, n = ND.label(ND.binary_dilation(m, iterations=2)); l = l*m; s = np.bincount(l.ravel());
        for i in np.argsort(-s[1:])[:5]+1:
            if s[i]: q = np.argwhere(l == i); print('    덩이', int(s[i]), P3(q.min(0), O), P3(q.max(0), O), cnt(N.nm[V[l == i]], 4), '땅 위' if (q[:, 0]+O[1] >= h[q[:, 1], q[:, 2]]).any() else '땅속')
    top = np.take_along_axis(N.nm[V], (h-O[1])[None], 0)[0]; ring = ND.binary_dilation(c, iterations=14) & ~ND.binary_dilation(c, iterations=2); print('   바뀐 열', int(c.sum()), '겉', cnt(top[c], 6), '| 둘레', cnt(top[ring], 6)); up = np.take_along_axis(N.nm[V], (h-O[1]+1)[None], 0)[0]; veg = lambda q: round(float((up[q] != 'air').mean()), 2); print('   풀 덮개 안', veg(c), '둘레', veg(ring), '| 새 턱 3칸↑', int(((np.abs(np.diff(h, axis=0)) >= 3) & c[1:]).sum()+((np.abs(np.diff(h, axis=1)) >= 3) & c[:, 1:]).sum()), '| 땅 높이 안', int(np.median(h[c])), '둘레', int(np.median(h[ring])), '빈 굴(덮인 빈칸)', int((TT['air'][V] & (np.arange(V.shape[0])[:, None, None]+O[1] < h[None]-1) & c[None]).sum()))
    s = 60; g = eyes(V, O, [(f'기계 {k+1} 자리 ({x},{z})', (x-30, h[75-38, 75-30]+24, z-38), (x+4, float(h[75, 75]), z+4), 75)], '_t검B기.png', cols=1, size=(620, 400)); I.append(g); sys.stdout.flush()
W_ = Image.new('RGB', (1860, 1200)); [W_.paste(i, ((q % 3)*620, (q//3)*400)) for q, i in enumerate(I)]; W_.save('../../Preview/33-0/_검토B_기계.png'); os.remove('../../Preview/33-0/_t검B기.png')
