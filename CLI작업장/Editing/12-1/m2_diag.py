import sys, importlib.util
import numpy as np
sp = importlib.util.spec_from_file_location('m2', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_M2_산록턱.py')
sys.argv = ['x', 'none']
M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
from scipy import ndimage as nd
B = M.B
new, h, fm, can = M.design(B)
fm2, L = M.field_mask(B)
zz, xx = np.mgrid[M.Z0:M.Z1, M.X0:M.X1]
inb = (xx >= M.BX[0]) & (xx < M.BX[1]) & (zz >= M.BX[2]) & (zz < M.BX[3])
g1 = M.step_grade(new, B.wet)
rem = fm & inb & (g1 >= 1.5) & (g1 <= 2)
print('남은 2칸 턱 칸', int(rem.sum()))
env = h.copy()
for _ in range(400):
    m = env.copy()
    m[1:] = np.minimum(m[1:], env[:-1] + 1); m[:-1] = np.minimum(m[:-1], env[1:] + 1)
    m[:, 1:] = np.minimum(m[:, 1:], env[:, :-1] + 1); m[:, :-1] = np.minimum(m[:, :-1], env[:, 1:] + 1)
    if (m == env).all(): break
    env = m
need = h - env
print(' 그중 need>2 (절벽 자체)', int((rem & (need > 2)).sum()))
print(' 절벽 2칸 둘레', int((rem & nd.binary_dilation(need > 2, iterations=2) & ~(need > 2)).sum()))
print(' 나무 잠금', int((rem & L['나무']).sum()), ' 나무 이웃', int((rem & nd.binary_dilation(L['나무'], iterations=1)).sum()))
print(' 인공 2칸', int((rem & nd.binary_dilation(L['인공'] | L['길'], iterations=2)).sum()))
print(' can 인데 남음', int((rem & can).sum()), ' can 이웃(낮은 쪽)', int((rem & ~can & nd.binary_dilation(can)).sum()))
# 남은 칸이 높은 쪽인지 낮은 쪽인지
hi = np.zeros_like(rem)
for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    hi |= (new - np.roll(np.roll(new, dz, 0), dx, 1)) >= 2
print(' 높은 쪽 칸', int((rem & hi).sum()), '낮은 쪽만', int((rem & ~hi).sum()))
print(' 높은 쪽 & need<=2 & ~can 이유: 들판아님', int((rem & hi & (need <= 2) & ~fm).sum()), '절벽권', int((rem & hi & (need<=2) & nd.binary_dilation(need > 2, iterations=2)).sum()), '나무', int((rem & hi & (need<=2) & L['나무']).sum()))
print(' 낮은 쪽만인데 높은 이웃이 들판 밖', int((rem & ~hi & nd.binary_dilation(~fm | ~inb)).sum()))
