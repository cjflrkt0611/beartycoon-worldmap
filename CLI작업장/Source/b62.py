"""06-2 공용 지표: 좌우 거울 상관(전역 축 IoU, sym4 창 방식), 해안 법선-중앙 각."""
import numpy as np
from scipy import ndimage as nd

def mirror_global(m, x_lo, x_hi):
    """m: 2D bool(잘라낸 창). 세로축(x=a) 거울 IoU 최대값과 축(창 안 열 번호, 0.5 단위)."""
    best = (0.0, None)
    for a2 in range(2*x_lo, 2*x_hi+1):          # 축 = a2/2
        xs = np.arange(m.shape[1]); xf = a2-xs
        ok = (xf >= 0) & (xf < m.shape[1])
        f = np.zeros_like(m); f[:, ok] = m[:, xf[ok]]
        inter = (m & f).sum(); uni = (m | f).sum()
        if uni and inter/uni > best[0]: best = (inter/uni, a2/2)
    return best

def sym4(f, w=32):
    """검토 세션 sym4.py 와 같은 계산: 32칸 창마다 좌우 뒤집은 창과의 상관(±8칸 이동 중 최대). 반환: 창 값 배열."""
    f = f.astype(float); out = []
    for z in range(0, f.shape[0]-w, w//2):
        for x in range(8, f.shape[1]-w-8, w//2):
            best = -1
            for dx in range(-8, 9, 2):
                win = f[z:z+w, x+dx:x+dx+w]; a = win-win.mean()
                if a.std() < 0.2: continue
                best = max(best, (a*(np.flip(win, 1)-win.mean())).mean()/a.var())
            if best > -1: out.append(best)
    return np.array(out)

def sym4_summary(s):
    return dict(창=int(len(s)), 중앙=round(float(np.median(s)), 3), 비율06=round(float(np.mean(s > 0.6)), 3), 비율08=round(float(np.mean(s > 0.8)), 3))

def control_field(shape, frac, seed=3):
    rng = np.random.default_rng(seed)
    n = nd.gaussian_filter(rng.standard_normal(shape), 3)
    return n > np.quantile(n, 1-frac)

def coast_normals(mask, sigma=10):
    """mask 의 해안 칸(땅, 물과 닿음)과 바깥 법선(단위)."""
    s = nd.gaussian_filter(mask.astype(float), sigma)
    gz, gx = np.gradient(s)
    coast = mask & nd.binary_dilation(~mask)
    zz, xx = np.nonzero(coast)
    nx, nz = -gx[zz, xx], -gz[zz, xx]; nn = np.hypot(nx, nz)+1e-9
    return zz, xx, nx/nn, nz/nn

def angle_to(nx, nz, px, pz, cx, cz):
    dx, dz = cx-px, cz-pz; dd = np.hypot(dx, dz)+1e-9
    return np.degrees(np.arccos(np.clip((nx*dx+nz*dz)/dd, -1, 1)))
