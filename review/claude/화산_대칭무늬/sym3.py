import numpy as np, os
D = os.path.dirname(os.path.abspath(__file__))
d = np.load(os.path.join(D, 'sym_volcano.npz')); T = d['T']
dark = np.isin(T, ['basalt', 'smooth_basalt', 'blackstone', 'tuff']).astype(float)
box = (slice(700, 1800), slice(450, 1850))   # volcano floor (Z, X)
f = dark[box]
print('dark frac', f.mean().round(3))
# local symmetry: windows w, best vertical mirror axis within window (search shifts)
def score(win, axis):
    a = win - win.mean()
    if a.std() < 0.2: return np.nan
    b = np.flip(win, axis) - win.mean()
    return (a * b).mean() / a.var()
res = {}
for w in (32, 48, 64):
    s_lr, s_ud, s_ctrl = [], [], []
    rng = np.random.default_rng(1)
    for z in range(0, f.shape[0] - w, w // 2):
        for x in range(0, f.shape[1] - w, w // 2):
            # best axis: shift window by -8..8 to center on a motif
            best = -1; bestu = -1
            for dx in range(-8, 9, 2):
                xs = x + dx
                if xs < 0 or xs + w > f.shape[1]: continue
                v = score(f[z:z+w, xs:xs+w], 1)
                if not np.isnan(v): best = max(best, v)
            for dz in range(-8, 9, 2):
                zs = z + dz
                if zs < 0 or zs + w > f.shape[0]: continue
                v = score(f[zs:zs+w, x:x+w], 0)
                if not np.isnan(v): bestu = max(bestu, v)
            if best > -1: s_lr.append(best)
            if bestu > -1: s_ud.append(bestu)
    s_lr, s_ud = np.array(s_lr), np.array(s_ud)
    print(f'w{w} windows {len(s_lr)} 좌우거울 상관 중앙 {np.median(s_lr):.2f} 0.8이상 {np.mean(s_lr>0.8):.2f} | 상하거울 중앙 {np.median(s_ud):.2f} 0.8이상 {np.mean(s_ud>0.8):.2f}')
# translation repeat: autocorrelation peaks
a = f - f.mean(); F = np.fft.rfft2(a, s=(2*f.shape[0], 2*f.shape[1])); ac = np.fft.irfft2(F * np.conj(F))[:f.shape[0], :f.shape[1]]
ac /= ac[0, 0]
ac[:6, :6] = 0
idx = np.dstack(np.unravel_index(np.argsort(ac.ravel())[::-1][:8], ac.shape))[0]
print('평행이동 반복 상위(dz,dx,상관):', [(int(z), int(x), round(float(ac[z, x]), 2)) for z, x in idx])
