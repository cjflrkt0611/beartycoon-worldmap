"""고원 윗면: 벽을 깎아 섬처럼 끊긴 윗면 조각, 다리·길·계단이 끊겼는지 (전/후 걷기)"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
# 고원 윗면: 높이 지도에서 이웃 높이차 1 이하로 이어지는 가장 큰 덩이와 끊긴 조각
D = np.load('검토B/_벽지도.npz'); H = D['H']; X0, Z0 = [int(q) for q in D['o']]
import heapq
c, b, a = chg('바람벽'); m = np.zeros(H.shape, bool); m[c[:, 2]-Z0, c[:, 0]-X0] = 1
top = H >= 118
# 1칸 오르내림으로 이어진 덩이(내림 3칸까지는 한쪽만이라 1칸으로만 봄)
lab = np.zeros(H.shape, int); k = 0; from collections import deque
for i, j in np.argwhere(top):
    if lab[i, j]: continue
    k += 1; lab[i, j] = k; q = deque([(i, j)])
    while q:
        u, w = q.popleft()
        for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p, r = u+da, w+db
            if 0 <= p < H.shape[0] and 0 <= r < H.shape[1] and top[p, r] and not lab[p, r] and abs(int(H[p, r])-int(H[u, w])) <= 1: lab[p, r] = k; q.append((p, r))
z = np.bincount(lab.ravel()); z[0] = 0; big = np.argsort(-z)[:8]; print('큰 윗면', [(int(z[i]), tuple(int(v) for v in np.argwhere(lab == i).mean(0)[::-1]+[X0, Z0])) for i in big])
near = ND.binary_dilation(m, iterations=2); o = []
for i in np.nonzero((z >= 12) & (z < 6000))[0]:
    p = np.argwhere(lab == i)
    if near[tuple(p.T)].any(): o.append((int(z[i]), (int(p[:, 1].min()+X0), int(p[:, 0].min()+Z0)), (int(p[:, 1].max()+X0), int(p[:, 0].max()+Z0)), (int(H[tuple(p.T)].min()), int(H[tuple(p.T)].max()))))
o.sort(key=lambda t: -t[0]); print('바뀐 자리에 닿는 끊긴 윗면 조각', len(o), '칸', sum(t[0] for t in o)); [print('  ', t) for t in o[:16]]
