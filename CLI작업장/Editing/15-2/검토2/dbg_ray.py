import sys, math
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(Path(__file__).parent))
import h_read as H, b70_render as R
x0, z0, y0 = 3150, 2250, 15
A = H.read_crop(x0, z0, 3300, 2400, y0, 120)
im, dist = R.raycast(A, H.keys(), (3247.5, 84, 2327.5), 95, 41, W=80, H=45, fov=72, maxd=120, step=0.3, origin=(x0, y0, z0))
print(np.percentile(dist[np.isfinite(dist)], [0, 10, 50, 90, 100]))
print(A.dtype, A.shape, A[84-y0, 2327-z0, 3247-x0], H.keys()[A[84-y0, 2327-z0, 3247-x0]])
yaw, pit = math.radians(95), math.radians(41)
fwd = np.array([-np.sin(yaw)*np.cos(pit), -np.sin(pit), np.cos(yaw)*np.cos(pit)])
p0 = np.array([3247.5-x0, 84-y0, 2327.5-z0])
K = H.keys()
for t in np.arange(0.5, 6, 0.5):
    p = p0+fwd*t; xi, yi, zi = np.floor(p).astype(int)
    print(t, xi+x0, yi+y0, zi+z0, K[A[yi, zi, xi]])
print(R.short(K[A[69, 77, 97]]), [k for k in K[:5]])
