"""다리 끝 틈 네 곳: 32-0 목록의 '전' 값을 다리 축 둘레 열만 되살렸을 때 다시 걸어지는지(메모리에서만)"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
Q = {'서': ((4560, 4800, 1800, 1990), (4692, 138, 1893), [(4590, 1893), (4760, 1893)]), '남': ((4960, 5150, 1900, 2170), (5054, 141, 2060), [(5054, 1930), (5054, 2150)]), '동': ((5180, 5380, 1850, 2170), (5277, 145, 2010), [(5277, 1865), (5277, 2150)])}
# 틈: (이름, 다리, 축 방향, 축 자리, 시작, 끝)
G = [('① 서-가운데 다리 서쪽 끝', '서', 'x', 1893, 4640, 4662), ('② 가운데-남 다리 북쪽 끝', '남', 'z', 5054, 1992, 2010), ('③ 가운데-남동 다리 북쪽 끝', '동', 'z', 5277, 1904, 1928), ('④ 가운데-남동 다리 남쪽 끝', '동', 'z', 5277, 2089, 2106)]
hw = int(sys.argv[1]) if len(sys.argv) > 1 else 9
for key, (bx, s0, ends) in Q.items():
    V, A, ch, _, _ = two('바람벽', *bx, -40, 215); O = (bx[0], -40, bx[2]); W = V.copy(); h = hmap(V, O); ha = hmap(A, O); m = np.zeros(h.shape, bool)
    for n, k, ax, f, p, q in G:
        if k != key: continue
        r = np.arange(p, q+1); ln = [((f, t) if ax == 'x' else (t, f)) for t in r]; d = [(int(t), int(ha[a-O[2], b-O[0]]), int(h[a-O[2], b-O[0]])) for t, (a, b) in zip(r, ln)]; gap = [t for t in d if t[1]-t[2] >= 2]
        print(n, '축', '남북' if ax == 'z' else '동서', f, '| 꺼진 칸', gap[0][0], '~', gap[-1][0], '길이', len(gap), '가장 깊음', max(t[1]-t[2] for t in gap), '땅 전→후', gap[::3])
        zz, xx = np.mgrid[O[2]:O[2]+h.shape[0], O[0]:O[0]+h.shape[1]]; u, w = (xx, zz) if ax == 'x' else (zz, xx); m0 = (u >= p-2) & (u <= q+2) & (np.abs(w-f) <= hw); m |= m0; c = ch & m0[None]; print('   되살릴 범위', ('x', p-2, q+2, 'z', f-hw, f+hw) if ax == 'x' else ('x', f-hw, f+hw, 'z', p-2, q+2), '칸', int(c.sum()), 'y', int(np.nonzero(c.any((1, 2)))[0].min()-40), int(np.nonzero(c.any((1, 2)))[0].max()-40), cnt(names(A[c]), 6))
    c = ch & m[None]; W[c] = A[c]; cl = lambda U: np.where(LN(U) == 'cave_air', AIR, U)[120:]
    for n, U in (('지금', V), ('되살린 뒤', W)):
        D, _ = walk(cl(U), (s0[1]-80, s0[2]-O[2], s0[0]-O[0])); g = (D >= 0).any(0); print('   ', key, n, '걷는 열', int(g.sum()), [(e, bool(g[e[1]-O[2]-4:e[1]-O[2]+5, e[0]-O[0]-4:e[0]-O[0]+5].any())) for e in ends])
    f, _ = floats(W); f0, _ = floats(V); print('    되살린 뒤 새로 뜬 칸', int((f & ~f0).sum())); sys.stdout.flush()
    if key == '동': eyes(V, O, [('③ 가운데-남동 다리 북쪽 끝 (지금)', (5277.5, 163.6, 1936), (5277, 158, 1900), 75), ('④ 가운데-남동 다리 남쪽 끝 (지금)', (5277.5, 146.5, 2078), (5277, 138, 2106), 75)], '_검토B_다리틈1.png')
    if key == '서': eyes(V, O, [('① 서-가운데 다리 서쪽 끝 (지금)', (4674.5, 139.6, 1893.5), (4640, 134, 1893), 75), ('① 옆에서', (4655, 150, 1935), (4652, 130, 1893), 70)], '_검토B_다리틈2.png')
    if key == '남': eyes(V, O, [('② 가운데-남 다리 북쪽 끝 (지금)', (5054.5, 162, 2020), (5054, 156, 1990), 75), ('② 옆에서', (5095, 170, 2025), (5054, 150, 2000), 70)], '_검토B_다리틈3.png')
