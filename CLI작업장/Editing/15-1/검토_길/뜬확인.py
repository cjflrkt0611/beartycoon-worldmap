"""3차원 뜬 덩어리 검사 확인용: 한 상자에서 정본·백업 뜬 덩어리 수(새 것 아닌 것 포함)."""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
BK = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\백업\15-0\길_전\region')
x0, z0, x1, z1, ylo, yhi = [int(v) for v in sys.argv[1:7]]
OPEN = set('air cave_air void_air short_grass tall_grass fern large_fern bush snow leaf_litter wildflowers firefly_bush dandelion poppy vine glow_lichen moss_carpet dead_bush short_dry_grass tall_dry_grass pink_petals'.split())
FLU = set('water lava bubble_column kelp kelp_plant seagrass tall_seagrass'.split())
for base in (None, BK):
    V, (vx, vz) = L.read_box(x0, z0, x1, z1, base=base); N = io.REG.names
    op = np.array([n in OPEN or n.endswith(('_carpet', '_sapling')) for n in N]); fl = np.array([n in FLU for n in N])
    Vc = V[ylo+64:yhi+65]
    S = ~op[Vc] & ~fl[Vc]; lab, nl = nd.label(S); gr = np.zeros(nl+1, bool)
    for fc in (lab[0], lab[:, 0, :], lab[:, -1, :], lab[:, :, 0], lab[:, :, -1]): gr[np.unique(fc)] = True
    ids = [k for k in range(1, nl+1) if not gr[k]]
    sizes = nd.sum(np.ones_like(lab), lab, ids) if ids else []
    objs = nd.find_objects(lab)
    out = []
    for k, s in zip(ids, sizes):
        sl = objs[k-1]; m = lab[sl] == k; names = sorted({N[v] for v in np.unique(Vc[sl][m])})
        out.append((int(s), sl[2].start+vx, sl[0].start+ylo, sl[1].start+vz, names[:4]))
    print('정본' if base is None else '백업', '덩어리', nl, '뜬', len(ids), sorted(out, reverse=True)[:12])
