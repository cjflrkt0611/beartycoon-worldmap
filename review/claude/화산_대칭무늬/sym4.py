import numpy as np, os
from scipy import ndimage as ndi
D = os.path.dirname(os.path.abspath(__file__))
d = np.load(os.path.join(D, 'sym_volcano.npz')); T = d['T']
real = np.isin(T, ['basalt', 'smooth_basalt', 'blackstone', 'tuff']).astype(float)[700:1800, 450:1850]
rng = np.random.default_rng(3)
n = ndi.gaussian_filter(rng.standard_normal(real.shape), 3)
ctrl = (n > np.quantile(n, 1 - real.mean())).astype(float)
def stat(f, w=32):
    out = []
    for z in range(0, f.shape[0] - w, w // 2):
        for x in range(8, f.shape[1] - w - 8, w // 2):
            best = -1
            for dx in range(-8, 9, 2):
                win = f[z:z+w, x+dx:x+dx+w]; a = win - win.mean()
                if a.std() < 0.2: continue
                best = max(best, (a * (np.flip(win, 1) - win.mean())).mean() / a.var())
            if best > -1: out.append(best)
    return np.array(out)
for nm, f in (('화산 실제', real), ('대조(자연 노이즈 덩어리)', ctrl)):
    s = stat(f); print(f'{nm}: 창 {len(s)}, 좌우거울 상관 중앙 {np.median(s):.2f}, 0.6 이상 {np.mean(s>0.6):.1%}, 0.8 이상 {np.mean(s>0.8):.1%}')
