"""호숫가·골짜기 산장: 불빛에 녹는 얼음(블록 빛 11↑인 ice), 이미 녹은 물, 날개 방 통로 시험"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
d = np.load('../32-0/_산장_호수.npz'); print('32-0 판 열쇠', d.files, [d[k].shape for k in d.files][:4])
for t, bx in (('산장호수', (3630, 3760, 440, 550, 35, 85)), ('산장골짜기', (3950, 4080, 268, 378, 5, 70))):
    V, A, ch, _, _ = two(t, *bx); O = (bx[0], bx[4], bx[2]); N = LN(V); L = light(V); ic = N.isin(['ice', 'frosted_ice']); nb = np.zeros_like(L);
    for ax in range(3):
        for s in (1, -1): nb = np.maximum(nb, np.roll(L, s, ax))
    lv = np.maximum(L, nb-1); r = ic & (lv >= 11); q = np.argwhere(r); print(t, 'ice 칸', int(ic.sum()), '녹을 것(빛 11↑)', len(q), [P3(p, O) for p in q[:12]]); w = N.isin(['water']) ; up = np.zeros_like(w); up[:-1] = TT['air'][V][1:]; m = w & up & (lv >= 9); q = np.argwhere(m); print('  불빛 가까운 트인 물', len(q), [P3(p, O) for p in q[:24]]); sn = N.isin(['snow']) & (lv >= 12); print('  녹을 눈 깔개', int(sn.sum())); print('  얼음 종류', cnt(N.nm[V[N.isin(['ice', 'packed_ice', 'blue_ice'])]]))
    F = np.argwhere(N.isin(['campfire'])); print('  모닥불', [(P3(p, O), '밑', N.nm[V[p[0]-1, p[1], p[2]]], bool(ch[tuple(p)])) for p in F])
    c, b, a = chg(t); k = (c[:, 0] == 3703) & (c[:, 2] == 522); print('  목록 속 낚시 불 둘레', [(tuple(int(v) for v in c[i]), nx(b[i]), nx(a[i])) for i in np.nonzero(k)[0]])
    if t == '산장골짜기':
        W = V.copy(); W[35-O[1], 318-O[2], 4009-O[0]:4011-O[0]] = AIR;
        for n, U in (('지금', V), ('(4009~4010,35,318) 두 칸 비움', W)):
            U = np.where(LN(U).isin(['cave_air']), AIR, U); D, S = walk(U, (29-O[1], 283-O[2], 4013-O[0])); print('  날개 방 닿는 칸', n, int((D[34-O[1], 319-O[2]:325-O[2], 4007-O[0]:4013-O[0]] >= 0).sum()))
