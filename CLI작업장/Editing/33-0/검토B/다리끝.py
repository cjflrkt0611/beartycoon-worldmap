"""다리 끝 끊김 자세히: 넓은 상자에서 다시 걷고, 다리 축을 따라 전/후 땅 높이, 가장 가까운 끊긴 자리와 그림"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
Q = {'서': ('서-가운데', (4560, 4800, 1800, 1990), (4692, 138, 1893), 'x', (4600, 4780), 1893, [(4590, 1893), (4760, 1893)]),
     '남': ('가운데-남', (4960, 5150, 1900, 2170), (5054, 141, 2060), 'z', (1935, 2130), 5054, [(5054, 1930), (5054, 2150)]),
     '동': ('가운데-남동', (5180, 5380, 1850, 2170), (5277, 145, 2010), 'z', (1870, 2150), 5277, [(5277, 1865), (5277, 2150)])}
t, bx, s0, ax, (p0, p1), fx, ends = Q[sys.argv[1]]
V, A, ch, _, _ = two('바람벽', *bx, 80, 215); O = (bx[0], 80, bx[2]); cl = lambda W: np.where(LN(W) == 'cave_air', AIR, W); R = {}
for n, W in (('전', cl(A)), ('후', cl(V))):
    D, S = walk(W, (s0[1]-80, s0[2]-O[2], s0[0]-O[0])); g = (D >= 0).any(0); R[n] = (D, S, g); h = hmap(W, O)
    print(t, n, '걷는 열', int(g.sum()), '목표', [(e, bool(g[e[1]-O[2]-4:e[1]-O[2]+5, e[0]-O[0]-4:e[0]-O[0]+5].any())) for e in ends])
    print('   축 높이', [(p, int(h[(fx-O[2], p-O[0]) if ax == 'x' else (p-O[2], fx-O[0])])) for p in range(p0, p1, 4)])
Dv, Sv, gv = R['후']; ga = R['전'][2]; edge = ND.binary_dilation(gv, iterations=1) & ga & ~gv; h = hmap(cl(V), O); ha = hmap(cl(A), O)
# 끊긴 곳: 지금 걷는 칸 바로 옆에서 전에는 걸었고 지금은 못 가는 열
e = np.argwhere(edge); d = np.hypot(e[:, 1]+O[0]-s0[0], e[:, 0]+O[2]-s0[2]) if len(e) else []
for k in np.argsort(d)[:14]: i, j = e[k]; print('   끊긴 자리', (int(j+O[0]), int(i+O[2])), '땅 전', int(ha[i, j]), '후', int(h[i, j]), nx(V[h[i, j]-80, i, j]), '옆 걷는 높이', sorted({int(h[a, b]) for a, b in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)) if gv[a, b]}))
im = np.clip(128+(np.roll(h, 1, 0)-h)*14+(np.roll(h, 1, 1)-h)*14, 40, 230).astype(np.uint8); im = np.stack([im]*3, -1); im[gv] = im[gv]//2+np.array([0, 110, 0], np.uint8); im[ga & ~gv] = im[ga & ~gv]//2+np.array([120, 0, 0], np.uint8); im[TT['art'][V].any(0)] = [230, 200, 80]
I = Image.fromarray(im).resize((im.shape[1]*4, im.shape[0]*4), 0); d_ = ImageDraw.Draw(I)
for x in range(O[0]//20*20+20, bx[1], 20): d_.text(((x-O[0])*4, 2), str(x), fill=(255, 255, 255))
for z in range(O[2]//20*20+20, bx[3], 20): d_.text((2, (z-O[2])*4), str(z), fill=(255, 255, 255))
I.save(f'../../Preview/33-0/_검토B_다리_{sys.argv[1]}.png')
