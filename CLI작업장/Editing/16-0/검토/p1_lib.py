import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from common import *
DIRT = ('dirt', 'coarse_dirt', 'rooted_dirt')
def tile(args):
    stage, tx, tz = args
    x0, z0 = tx*128, tz*128
    V, (X0, Z0) = state_box(stage, x0-1, z0-1, x0+128, z0+128)
    N = np.array(io.REG.names); nm_ = N[V]
    air = np.isin(nm_, AIRS) | np.isin(nm_, PLANTS)
    dirt = np.isin(nm_, DIRT)
    side = np.zeros_like(dirt)
    for ax in (1, 2):
        for s in (1, -1): side |= np.roll(air, s, ax)
    ex = dirt & side
    sx, sz = x0-X0, z0-Z0
    ex = ex[:, sz:sz+128, sx:sx+128]
    # 윗면
    ground = ~(air | np.isin(nm_, ('water',)) | np.char.endswith(nm_.astype(str), '_leaves') | np.char.endswith(nm_.astype(str), '_log'))
    g = ground[:, sz:sz+128, sx:sx+128]; has = g.any(0)
    H = np.where(has, 383-np.argmax(g[::-1], 0)-64, -999)
    zz, xx = np.indices(H.shape)
    top = np.where(has, nm_[:, sz:sz+128, sx:sx+128][np.clip(H+64, 0, 383), zz, xx], '')
    wat = (nm_[:, sz:sz+128, sx:sx+128] == 'water').any(0)
    # 드러난 옆 흙: 윗면에서 몇 칸 아래인지(1–3)
    yy, z_, x_ = np.nonzero(ex)
    depth = H[z_, x_]-(yy-64)
    return stage, tx, tz, H.astype(np.int16), top, wat, np.stack([x_+x0, yy-64, z_+z0, depth], 1)
