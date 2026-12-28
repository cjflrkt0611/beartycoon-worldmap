"""기계 자리 가장자리 턱 비율(가장자리 안쪽·바깥 견줌), 기계 2 맨땅·새 턱 자리, 기계 6 뜬 잎, 베른 남은 기둥 옆 길 폭"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
from 길재기 import route
M = [(4742, 3158), (1838, 4454), (590, 1406), (3062, 3758), (4382, 1118), (350, 3134), (1646, 350), (5630, 1838), (5582, 4070)]; J = []
for k, (x, z) in enumerate(M):
    bx = (x-60, x+60, z-60, z+60, -60, 160); V, A, ch, _, _ = two('기계철거', *bx); O = (bx[0], bx[4], bx[2]); h = hmap(V, O); c = ch.any(0); r = []
    for m in (c, ND.binary_dilation(c, iterations=8), ND.binary_erosion(c, iterations=5)):
        n = s = 0
        for ax in (0, 1): e = np.diff(m.astype(int), axis=ax) != 0; d = np.abs(np.diff(h, axis=ax)); n += int(e.sum()); s += int((e & (d >= 1)).sum())
        r.append(round(s/max(n, 1), 2))
    print(f'기계 {k+1} 가장자리에서 1칸↑ 턱 비율', r[0], '| 8칸 밖', r[1], '| 5칸 안', r[2])
    if k == 1:
        N = LN(V); up = np.take_along_axis(N.nm[V], (h-O[1]+1)[None], 0)[0]; q = np.argwhere(c); print('  기계 2 바뀐 열 범위', q.min(0)[::-1]+[O[0], O[2]], q.max(0)[::-1]+[O[0], O[2]], '전 풀', cnt(names(A)[(np.take_along_axis(LN(A).nm[A], (hmap(A, O)-O[1]+1)[None], 0)[0] != 'air')[None] & np.zeros_like(ch)], 1)); ring = ND.binary_dilation(c, iterations=14) & ~ND.binary_dilation(c, iterations=2); print('  둘레 풀 종류', cnt(up[ring], 10));
        for ax in (0, 1):
            d = np.abs(np.diff(h, axis=ax)) >= 3; e = np.argwhere(d & (c[1:] if ax == 0 else c[:, 1:])); print('  새 턱', len(e), [(int(b+O[0]), int(a+O[2]), int(h[a, b])) for a, b in e[:12]])
    if k == 5: f, l = floats(V); q = np.argwhere(f & ND.binary_dilation(ch, np.ones((3, 3, 3)), iterations=2)); print('  기계 6 뜬 잎', len(q), [P3(p, O) for p in q])
    topmap(V, O, '_t검B위.png', 4, 20); J.append(Image.open(PV/'_t검B위.png').copy())
W_ = Image.new('RGB', (1440, 1440)); [W_.paste(im, ((q % 3)*480, (q//3)*480)) for q, im in enumerate(J)]; W_.save(PV/'_검토B_기계위.png'); os.remove(PV/'_t검B위.png')
bx = (3180, 3340, 4960, 5110, -45, 90); V = rdw(*bx); O = (bx[0], bx[4], bx[2]); print('베른 남은 기둥 옆')
for a, b in (((3270, None, 5005), (3232, None, 5060)), ((3270, None, 5005), (3218, None, 5010)), ((3232, None, 5060), (3218, None, 5010))):
    try: route(V, O, a, b, rad=4)
    except Exception as ex: print(a, b, '재지 못함', repr(ex)[:120])
