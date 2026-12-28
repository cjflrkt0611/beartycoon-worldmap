"""고원 윗면(전 땅 높이 118↑)이 4칸 넘게 꺼진 열: 전 겉 재질, 길 재질, 인공물 옆 벼랑"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
R = []; P_ = []
for x in range(4270, 5640, 230):
    for z in range(1290, 2420, 230):
        V, A, ch, _, _ = two('바람벽', x-8, x+238, z-8, z+238, -40, 215)
        if not ch.any(): continue
        O = (x-8, -40, z-8); h, ha = hmap(V, O), hmap(A, O); dr = (ha >= 118) & (ha-h >= 4); top = np.take_along_axis(LN(A).nm[A], (ha-O[1])[None], 0)[0]
        inn = np.zeros_like(dr); inn[8:-8, 8:-8] = 1; dr &= inn; R += top[dr].tolist()
        # 윗면이 돌계단·석재 길·자갈인 열
        way = np.isin(top, ['gravel', 'dirt_path', 'stone_bricks', 'cobblestone', 'polished_andesite', 'stone_brick_stairs', 'cobblestone_slab', 'smooth_stone', 'coarse_dirt', 'packed_mud']) & dr; l, n = ND.label(ND.binary_dilation(way, iterations=2)); l = l*way; k = np.bincount(l.ravel())
        for i in np.nonzero(k[1:] >= 10)[0]+1: q = np.argwhere(l == i); P_.append((int(k[i]), (int(q[:, 1].min()+O[0]), int(q[:, 1].max()+O[0]), int(q[:, 0].min()+O[2]), int(q[:, 0].max()+O[2])), cnt(top[l == i], 4)))
        # 인공물에서 2칸 안에 새 벼랑(4칸↑)
        ar = TT['art'][V][118-O[1]:].any(0) & inn; nr = ND.binary_dilation(dr, np.ones((5, 5))) & ar; l, n = ND.label(ND.binary_dilation(nr, iterations=5)); l = l*nr; k = np.bincount(l.ravel())
        for i in np.nonzero(k[1:] >= 1)[0]+1:
            q = np.argwhere(l == i); nmV = LN(V); s = [nmV.nm[V[y, q[t, 0], q[t, 1]]] for t in range(len(q)) for y in range(118-O[1], len(V)) if TT['art'][V[y, q[t, 0], q[t, 1]]]]; print('인공물 옆 새 벼랑', int(k[i]), (int(q[:, 1].min()+O[0]), int(q[:, 1].max()+O[0]), int(q[:, 0].min()+O[2]), int(q[:, 0].max()+O[2])), cnt(s, 5))
        sys.stdout.flush()
print('꺼진 윗면 열', len(R), cnt(R, 14)); P_.sort(key=lambda t: -t[0]); [print('  길 재질이 꺼진 곳', *p) for p in P_[:16]]
