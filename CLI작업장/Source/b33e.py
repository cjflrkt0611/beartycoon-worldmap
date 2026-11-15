"""03-3E 공용: 곧은 물가 검사, 같은 폭 띠 검사."""
import numpy as np
from scipy import ndimage as nd

def straight_runs(water, sel=None, minlen=24):
    """water: 2D bool. 물가 칸(물이면서 4이웃에 땅) 중 가로·세로·대각 방향으로 이어진 직선 길이 ≥ minlen 인 줄.
    sel: 검사할 칸(bool, 물가 칸이 sel 안일 때만 셈). 반환: [(길이, 방향, 끝 칸 (iz, ix))]"""
    er = nd.binary_erosion(water, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
    edge = water & ~er
    if sel is not None: edge &= sel
    out = []
    H, W = edge.shape
    for (dz, dx, nm) in ((0, 1, '동서'), (1, 0, '남북'), (1, 1, '대각\\'), (1, -1, '대각/')):
        R = edge.astype(np.int32)
        for _ in range(400):
            sh = np.zeros_like(R)
            zs, ze = (dz, H) if dz >= 0 else (0, H+dz)
            if dx >= 0: sh[zs:ze, dx:] = R[zs-dz:ze-dz, :W-dx]
            else: sh[zs:ze, :W+dx] = R[zs-dz:ze-dz, -dx:]
            nR = np.where(edge, sh+1, 0)
            if (nR == R).all(): break
            R = nR
        m = R >= minlen
        if m.any():
            # 끝 칸만(다음 칸이 줄 밖)
            lab, n = nd.label(m, structure=np.ones((3, 3)))
            for i in range(1, n+1):
                zz, xx = np.nonzero(lab == i)
                k = np.argmax(R[zz, xx]); out.append((int(R[zz[k], xx[k]]), nm, (int(zz[k]), int(xx[k]))))
    return sorted(out, reverse=True)

def width_profile(mask, centerline, X0, Z0, step=4):
    """중심선 점마다 물 폭(수직 방향 연속 칸 수)."""
    C = np.asarray(centerline)
    d = np.gradient(C, axis=0); d /= np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-6)[:, None]
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    H, W = mask.shape; ws = []
    for i in range(0, len(C), step):
        c = C[i]; n = nrm[i]; cnt = 0
        for sgn in (1, -1):
            for t in range(0 if sgn == 1 else 1, 40):
                x = int(round(c[0]+sgn*t*n[0]))-X0; z = int(round(c[1]+sgn*t*n[1]))-Z0
                if not (0 <= x < W and 0 <= z < H) or not mask[z, x]: break
                cnt += 1
        ws.append(cnt)
    return np.array(ws)
