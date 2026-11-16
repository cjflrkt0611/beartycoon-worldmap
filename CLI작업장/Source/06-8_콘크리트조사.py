"""06-8 조사(읽기만): 사막 쪽 리전(r.7–11, 5–7)의 콘크리트 칸 위치·덩어리 → QA/06-8_콘크리트조사[_이름].json
실행: python -I Source/06-8_콘크리트조사.py [리전폴더] [이름]"""
import sys, json
from pathlib import Path
import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, payload, parse, chunk_volume
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
TAG = sys.argv[2] if len(sys.argv) > 2 else ''
pts = {}
for rx in range(7, 12):
    for rz in range(5, 8):
        p = SRC/f'r.{rx}.{rz}.mca'
        if not p.exists(): continue
        raw = p.read_bytes()
        for i in range(1024):
            pl = payload(raw, i)
            if pl is None: continue
            _, root = parse(pl); v = chunk_volume(root)
            nm = REG.names
            want = np.array([('concrete' in n and 'powder' not in n) for n in nm])
            m = want[v]
            if not m.any(): continue
            cx, cz = rx*32+i % 32, rz*32+i//32
            yy, zz, xx = np.nonzero(m)
            for y, z, x in zip(yy, zz, xx):
                pts.setdefault(nm[v[y, z, x]], []).append((cx*16+int(x), int(y)-64, cz*16+int(z)))
out = {}
for k, L in pts.items():
    a = np.array(L)
    t = cKDTree(a); pr = t.query_pairs(1.75, output_type='ndarray')
    if len(pr) == 0: pr = np.zeros((0, 2), int)
    g = sp.coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(a), len(a)))
    n, lab = connected_components(g, directed=False)
    comps = []
    for c in range(n):
        q = a[lab == c]
        comps.append(dict(칸=int(len(q)), x=[int(q[:, 0].min()), int(q[:, 0].max())], y=[int(q[:, 1].min()), int(q[:, 1].max())], z=[int(q[:, 2].min()), int(q[:, 2].max())]))
    comps.sort(key=lambda d: -d['칸'])
    out[k] = dict(합계=int(len(a)), 덩어리=len(comps), 목록=comps, 리전=sorted({f'r.{x//512}.{z//512}' for x, y, z in L}))
    print(k, len(a), '덩어리', len(comps), out[k]['리전'])
(WS/f'QA/06-8_콘크리트조사{TAG}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
