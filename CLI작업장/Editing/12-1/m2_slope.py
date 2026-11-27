import sys, importlib.util
import numpy as np
sp = importlib.util.spec_from_file_location('m2', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_M2_산록턱.py')
sys.argv = ['x', 'none']
M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
from scipy import ndimage as nd
B = M.B; MG = M.MG
h = B.g.astype(np.float32); gy, gx = np.gradient(h); sl = np.hypot(gx, gy)
g = M.step_grade(B.g, B.wet)
inner = np.s_[MG:-MG, MG:-MG]
for w in (64, 32, 16):
    msl = nd.uniform_filter(sl, w, mode='nearest')[inner]
    print(w, '분위', np.percentile(msl, [5, 25, 50, 75, 95]).round(2), '≤0.3 비율', round(float((msl <= 0.3).mean()), 3))
    for thr in (0.3, 0.4, 0.5, 0.6):
        f = msl <= thr
        gg = g[inner]
        print('   thr', thr, '칸', int(f.sum()), '2칸턱%', round(100 * float(((gg >= 1.5) & (gg <= 2) & f).sum()) / max(1, int(f.sum())), 2))
gg = g[inner]
print('전체 칸', gg.size, '2칸', int(((gg >= 1.5) & (gg <= 2)).sum()), '3칸↑', int((gg > 2).sum()), '1칸', int((gg == 1).sum()))
print('칸 기울기 분위', np.percentile(sl[inner], [25, 50, 75, 90, 95]).round(2))
print('--- 창 평균 높이의 기울기 ---')
for w in (64, 32):
    hs = nd.uniform_filter(h, w, mode='nearest'); gy2, gx2 = np.gradient(hs); s2 = np.hypot(gx2, gy2)[inner]
    print(w, '분위', np.percentile(s2, [5, 25, 50, 75, 95]).round(2))
    for thr in (0.3,):
        f = s2 <= thr
        print('   thr', thr, '칸', int(f.sum()), '2칸턱%', round(100 * float(((gg >= 1.5) & (gg <= 2) & f).sum()) / max(1, int(f.sum())), 2), '3칸%', round(100 * float(((gg > 2) & f).sum()) / max(1, int(f.sum())), 2))
